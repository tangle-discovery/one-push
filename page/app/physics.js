// Runs the same modules a stranger would lift: model/cycle.js and model/dynamics.js. Used directly at build time and inside a worker on the page.
import * as C from '../../model/cycle.js'; import * as D from '../../model/dynamics.js'; import { trim as share, twist, overFuel } from '../../model/trim.js';
import eng from '../../params/engine.json'; import cyc from '../../params/cycle.json'; import dyn from '../../params/dynamics.json';
const P = C.matchEngine ? C.matchEngine(C.loadParams(eng, cyc)) ?? C.loadParams(eng, cyc) : C.loadParams(eng, cyc), Q = D.readParams(eng, dyn);
const Poff = { ...P, turbine_area: P.turbine_area * .75 }, mPin = 5465 + 59 + Q.crosshead_mass; // one of four turbochargers shut off; mass that must be thrown up to lift the pin (analysis/bearings/crosshead_lift.mjs)
const F32 = a => Float32Array.from(a);
const wave = (a, k) => { let x = 0, y = 0; const n = a.length; for (let i = 0; i < n; i++) { const t = 2 * Math.PI * k * i / n; x += a[i] * Math.cos(t); y += a[i] * Math.sin(t); } return [2 * x / n, 2 * y / n]; }, perTurn = (c, n) => c.summary.engine_kW * c.summary.bsfc / c.summary.rpm / n;
// k cylinders give nothing. gov false: every other cylinder keeps the fuel it had, so power and speed fall down the propeller curve. gov true: the governor adds fuel until the old speed is back.
function thirteen(PP, load, gov, k) { // k cylinders out
  const h = C.simulate(PP, { load }); let c; if (gov) c = C.simulate(PP, { load, faults: { nCut: k } }); else { const m0 = perTurn(h, 14); let L = load * (14 - k) / 14; for (let i = 0; i < 6; i++) { c = C.simulate(PP, { load: L, faults: { nCut: k } }); const m = perTurn(c, 14 - k); if (Math.abs(m / m0 - 1) < 3e-4) break; L *= (m0 / m) ** 1.5; } }
  if (gov && c.summary.fuelLimited) return [...thirteen(PP, load, false, k), true]; return [h, c, perTurn(c, 14 - k) / perTurn(h, 14)];
}
const shaft = (c, o) => { const r = c.summary.rpm, t = D.torsion(Q, { cycleAt: () => c, rpmMin: r, rpmMax: r, step: 1, ...o }); return t.shaftStress[0] / t.limitC[0]; };
export function solve({ load = 1, faults = {}, cut = [], tcOff = false, gone = false, gov = false, walk = false, gear = false, trim = false }) {
  // what is off in a cylinder: only its fuel (gone), piston, rod, crosshead and connecting rod taken out as well (gear), or the piston and its rod alone (walk)
  const idle = walk ? 'pistonRemoved' : gear ? 'runningGearRemoved' : 'cutCylinders';
  const PP = tcOff ? Poff : P, out = gone ? (cut.length ? cut : [1]) : [];
  const [h13, c13, more, limited] = gone ? thirteen(PP, load, gov, out.length) : [], c = gone ? c13 : C.simulate(PP, { load, faults }), healthy = gone ? h13 : Object.keys(faults).length ? C.simulate(PP, { load }) : c, rpm = c.summary.rpm;
  // fuel shared unevenly between the thirteen that are left: a tenth more for the six that fire nearest to the gap, a tenth less for the six farthest (analysis/edge3/result.md)
  const part = gone && trim && (gear || walk) && out.length === 1 ? share(D.phases(Q), out[0], .1) : null, sim = part && (x => C.simulate(PP, { load: c.summary.load, faults: { nCut: 1, overFuel: overFuel(1 + x, 13) } })), hi = part && sim(.1), lo = part && sim(-.1), mixed = part && Object.fromEntries(Object.entries(part).filter(([, x]) => x !== 1).map(([i, x]) => [i, x > 1 ? hi : lo]));
  const own = Object.keys(faults).length ? { cycles: { 1: c } } : {};
  const a = D.engine(Q, healthy, { rpm: healthy.summary.rpm }), b = gone ? D.engine(Q, c, { rpm, [idle]: out, ...(part ? { faults: { cycles: mixed } } : {}) }) : D.engine(Q, healthy, { rpm, cutCylinders: cut, faults: own, compensate: true }), S = D.shake(Q, { before: a, after: b, tCut: 0 });
  const dt = .01, n = 2400, sh = {}; for (const k of ['before', 'after']) { const s = D.shake(Q, { before: k === 'before' ? a : b, tCut: 0 }); sh[k] = { gallery: new Float32Array(n * 3), hull: new Float32Array(n * 3) }; for (let i = 0; i < n; i++) { const o = s.at(i * dt); for (const p of ['gallery', 'hull']) for (let d = 0; d < 3; d++) sh[k][p][i * 3 + d] = o[p].d[d]; } }
  const f = D.forces(Q, c, undefined, { rpm }), W = o => Object.fromEntries(['gallery', 'hull', 'deckhouse'].map(k => [k, { mms: o[k].weighted * 1000, band: o[k].band, axis: o[k].axis }]));
  const signs = !gone && Object.keys(faults).length ? C.firstSigns(healthy, c).slice(0, 4) : [], pin = F32(Array.from(f.gas, (g, i) => g - mPin * f.a[i] + mPin * 9.81));
  const pick = {}; for (const k of ['p', 'T', 'Tburn', 'hrr', 'lift', 'portArea', 'mdotFuel', 'mdotExh', 'mdotScav', 'xb', 'x']) pick[k] = F32(c[k]);
  const side = (c, e, o) => ({ kW: c.summary.engine_kW, rpm: c.summary.rpm, bsfc: c.summary.bsfc, f1: wave(e.Fv, 1), f2: wave(e.Fv, 2), m1: wave(e.Mv, 1), once: e.external.F1v, twice: e.external.F2v, rock: e.external.M1v, shaft: o ? shaft(c, o) : 0 });
  const lost = gone ? { was: side(healthy, a, {}), is: side(c, b, { [idle]: out }), one: out.length > 1 || walk ? side(c, D.engine(Q, c, { rpm, [walk ? 'runningGearRemoved' : idle]: [1] }), { [walk ? 'runningGearRemoved' : idle]: [1] }) : null, out, more, limited: !!limited } : null;
  if (part) { lost.even = lost.is.shaft; lost.is.shaft = twist(D, Q, { rpm, cycle: c, cycles: mixed, [walk ? 'bare' : 'gone']: out }).ratio; lost.part = part; lost.hot = [hi, lo].map(x => x.summary.texhCyl - c.summary.texhCyl); }
  return { load, faults, cut, tcOff, gone, gov, walk, gear, trim, lost, signs, pin, ...pick, sum: JSON.parse(JSON.stringify(c.summary)), force: { gas: F32(f.gas), rod: F32(f.rod), guide: F32(f.guide), torque: F32(f.torque), v: F32(f.v) }, torque: F32(b.torque), torque0: F32(a.torque), shake: sh, dt, level: { before: W(S.before), after: W(S.after) }, phi: D.phases ? D.phases(Q) : a.phi };
}
// A visitor's own two-stroke, scaled from this one: the same call as model/examples/own-two-stroke.mjs
export function own({ bore, stroke, n, rpm, bmep, pmax }) {
  const blown = bore < 200, tc = Math.max(1, Math.round(n * (bore / 960) ** 2 * (stroke * rpm / 255000) * 4 / 14)), M = C.scaleEngine(P, { bore: bore / 1000, stroke: stroke / 1000, n_cyl: n, n_turbochargers: tc, rpm, bmep: bmep * 1e5, p_max: pmax * 1e5, ...(blown ? { blown: true, p_scav: 1.45e5, eta_c: .65 } : {}) });
  const R = [1, .75, .5].map(load => C.simulate(M, { load })); return { tc, blown, p: F32(R[0].p), ok: R.every(r => r.summary.converged !== false), rows: R.map((r, i) => ({ load: [100, 75, 50][i], kW: r.summary.engine_kW, bsfc: r.summary.bsfc, pmax: r.summary.pmax / 1e5, pscav: r.summary.pscav / 1e5, texh: r.summary.texh - 273.15 })) };
}
