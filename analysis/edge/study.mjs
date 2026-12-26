// The edge study: acid on the liners at slow steaming, and what each way out does to it.
// Library only. Entry point: node analysis/edge/run.mjs
import fs from 'node:fs';
import { execFileSync } from 'node:child_process';
import { loadEngine, ROOT } from './engine.mjs';
export { ROOT };
import { deposit, refProfile, psat } from './acid.mjs';
export const HASH = JSON.parse(fs.readFileSync(ROOT + '/analysis/edge/pin.json')).cycle;
export const E = await loadEngine(HASH);
const NC = E.P.n_cyl, clamp = (x, a, b) => Math.min(Math.max(x, a), b);
const interp = (a, f) => { const x = clamp(f * a.length - 0.5, 0, a.length - 1), i = Math.min(x | 0, a.length - 2); return a[i] + (x - i) * (a[i + 1] - a[i]); };

// inputs of the acid model; every one is assumed or a measured range, see prediction.md / result.md
export const base = { S: 0.027, conv: 0.015, so3a: 15, so3b: 60, xHumAmb: 0.034, dew: 'vb', Le: 2.3, LeW: 0.85, bands: 48, shift: 5, coolT: 351, hotTop: 0, hScale: 1, partExp: 0.22, convP: 0.5, pmaxRef: 0 }; // convP: SO3 yield grows as (peak pressure)^convP against 'as is'; measured to rise with pressure, exponent assumed 0-1
// air at part load: null = cycle model as committed. An override is recorded in result.json.
export const air = JSON.parse(fs.readFileSync(ROOT + '/analysis/edge/pin.json')).air || {};
// prices are assumed round figures with the ranges run.mjs draws from; they settle only by a quotation
export const money = { fuel: 500, spread: 120, oil: 2000, bnPrem: 250, feed: 1.0, bn: 70, kitHot: 300, kitBypass: 40, kitDry: 150, kitCut: 20 }; // $/t fuel; $/t extra for 0.5 % S; $/t oil; $/t extra for BN 100; g/kWh; mg KOH/g; $/day of equipment over its life

const cache = new Map(), refs = new Map();
/** engine state for one arrangement (cached): load, nCut idle cylinders, area = share of turbine area open, evc = later closing deg, TS = scavenge air K, dT = liner water K */
export function state(c) {
  const key = JSON.stringify(c); if (cache.has(key)) return cache.get(key);
  const P = { ...E.matchEngine({ ...E.P, ...(c.par || {}) }) }; // turbine and injection timing matched once at full load, as built
  P.exh_close += c.evc || 0; if (c.dT) P.T_cool_liner += c.dT;
  const f = {}; if (c.nCut) f.nCut = c.nCut; if (c.TS) f.scavAirT = c.TS;
  const r = E.simulate(P, { load: c.load, rpm: c.rpm, faults: f, stepDeg: c.step || 1, maxCycles: 400, turbineAreaFactor: c.area ?? 1 });
  const s = { ...r, G: E.geometry(P), gas: E.makeGas(P.fuel_C, P.fuel_H) }; s.per = 60 / s.summary.rpm; s.par = c.par; cache.set(key, s); return s;
}
state.clear = () => { cache.clear(); refs.clear(); };
/** wall temperature function (K) of a cylinder class: conductance fixed at full load from the outside profile, flux from the cycle model */
export function wall(s, cl, o) {
  if (o.cycleWall) return f => interp(Array.from(cl.st.Tz), f) + o.hotTop; // the cycle model's own, steeper liner profile (a sensitivity, not the base case; use without dT)
  const pk = JSON.stringify(s.par || 0); if (!refs.has(pk)) { const r = state(s.par ? { load: 1, par: s.par } : { load: 1 }); refs.set(pk, Array.from(r.cls[0].tr.qz, q => q / r.per)); }
  const ref = refs.get(pk);
  const q = Array.from(cl.tr.qz, x => x / s.per);
  return f => { const T100 = Math.max(refProfile(f, o.shift) + 273.15, o.coolT + 8), R = (T100 - o.coolT) / Math.max(interp(ref, f), 1);
    const r0 = Math.max(interp(ref, f), 1), k = clamp(interp(q, f) / r0, 0.05, 3) ** -o.partExp; // part-load wall runs hotter than flux alone says, see result.md
    return o.coolT + interp(q, f) * R * k + o.hotTop * (f < 0.35 ? 1 : Math.max(0.3, 1 - (f - 0.35) * 2)); };
}
/** acid and water of the whole engine for one arrangement and one set of inputs */
export function evaluate(c, o = base) {
  const s = state(c), M = s.summary, TS = M.Tscav, psS = psat(TS), xHum = Math.min(o.xHumAmb, psS / M.pscav);
  const conv = o.conv * (o.pmaxRef ? (M.pmax / o.pmaxRef) ** o.convP : 1);
  const per = s.cls.map(cl => deposit(cl.tr, s.gas, cl.mf, s.G, M.rpm, wall(o.wallOf || s, o.wallOf ? o.wallOf.cls[0] : cl, o), { ...o, xHum, conv }));
  const n = s.cls.map(cl => cl.n), rev = M.rpm * 60, kWh = M.engine_kW;
  const gph = k => per.reduce((a, d, i) => a + d[k] * n[i], 0) * rev * 1e3;
  return { s, per, n, bsfc: M.bsfc, kW: kWh, acid: gph('capT'), acidNet: gph('netT'), firing: per[0].capT * 1e6, firingNet: per[0].netT * 1e6, worst: Math.max(...per[0].cap) * rev * 1e3, worstNet: Math.max(...per[0].net) * rev * 1e3,
    waterFire: per[0].waterT * 1e3, waterIdle: per[1] ? per[1].waterT * 1e3 : 0, wetIdle: per[1] ? per[1].wmarg.filter(x => x < 0).length / per[1].f.length : 0,
    wetFire: per[0].wmarg.filter(x => x < 0).length / per[0].f.length, below: per[0].marg.filter(x => x < 0).length / per[0].f.length, Ttop: per[0].Tw[Math.round(0.08 * per[0].f.length)] - 273.15, pdew: per[0].pdew - 273.15, xHum };
}

export const ways = { // [cycle change, acid-input change, oil change]
  'as is': [{}, {}],
  'liner water, wall +35 K': [{ dT: 35 }, { hotTop: 35 }],
  'bypass, wall +20 K': [{ dT: 20 }, { hotTop: 20 }],
  'BN 100 oil for BN 70': [{}, {}, { bn: 100 / 70 }],
  'half as much oil again': [{}, {}, { feed: 1.5 }],
  '1 of 4 turbochargers out': [{ area: 0.75 }, {}],
  '2 of 4 turbochargers out': [{ area: 0.5 }, {}],
  '4 of 14 cylinders out': [{ nCut: 4 }, {}],
  '7 of 14 cylinders out': [{ nCut: 7 }, {}],
  '7 cylinders and 1 turbocharger out': [{ nCut: 7, area: 0.75 }, {}],
  '7 cylinders and 2 turbochargers out': [{ nCut: 7, area: 0.5 }, {}],
  'exhaust closes 12 deg later': [{ evc: 12 }, {}],
  'scavenge air 10 K warmer': [{ warm: 10 }, {}],
  'dry scavenge air': [{}, { xHumAmb: 0.005 }],
  '0.5 % sulphur fuel': [{}, { S: 0.005 }],
};
export function arrangement(name, load, extra = {}) {
  const [c, o] = ways[name], k = { load, ...c, ...extra }; if (k.warm) { k.TS = state({ load, ...extra }).summary.Tscav + k.warm; delete k.warm; } return [k, o];
}
/** One way out against "as is": acid per base at the worst band of a firing cylinder (oil follows power, so a firing cylinder that works harder gets more), and $/day. */
export function compare(name, r, r0, m = money) {
  const oil = ways[name][2] || {}, kwh = r0.kW * 24, dg = r.bsfc - r0.bsfc, nFire = r.n[0], nIdle = r.n[1] || 0;
  const oilFiring = 14 / nFire * (oil.feed || 1) * (oil.bn || 1);         // base reaching one firing cylinder, relative
  const load = r.worst / r0.worst / oilFiring, loadSameOil = r.worst / r0.worst / ((oil.feed || 1) * (oil.bn || 1));
  const usd = { fuel: kwh * dg * 1e-6 * m.fuel, sulphur: name.includes('sulphur') ? kwh * r.bsfc * 1e-6 * m.spread : 0,
    oil: kwh * m.feed * 1e-6 * (((oil.feed || 1) - 1) * m.oil + (oil.bn ? m.bnPrem : 0) + 0.5 * nIdle / 14 * m.oil), // idle cylinders still get half feed
    kit: name.startsWith('liner water') ? m.kitHot : name.startsWith('bypass') ? m.kitBypass : name.startsWith('dry') ? m.kitDry : name.includes('turbocharger') ? m.kitCut : 0 };
  return { dg, usd, total: usd.fuel + usd.sulphur + usd.oil + usd.kit, engine: r.acid / r0.acid - 1, firing: r.firing / r0.firing - 1, worst: r.worst / r0.worst - 1, engineNet: r.acidNet / r0.acidNet - 1, firingNet: r.firingNet / r0.firingNet - 1, load: load - 1, loadSameOil: loadSameOil - 1 };
}
/** acid equivalents on the whole engine per base equivalent fed */
export const acidPerBase = (r, m = money) => r.acid / 98.08 * 2 / (r.kW * m.feed * m.bn / 1000 / 56.106);
