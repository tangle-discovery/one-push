// Thirteen cylinders with a cycle of their own for every fuel setting. Shaft line, ships and stress sum are those of analysis/edge2/lib.mjs, at this study's own commit.
import { readFileSync } from 'node:fs';
globalThis.EDGE_PIN = JSON.parse(readFileSync(new URL('./pin.json', import.meta.url))).commit;
export const L = await import('../edge2/lib.mjs');
export const { D, C, P, N, KMAX, phi } = L;
const cy = await (async () => { const { execFileSync } = await import('node:child_process'), g = f => JSON.parse(execFileSync('git', ['-C', new URL('../..', import.meta.url).pathname, 'show', L.PIN + ':params/' + f + '.json'], { encoding: 'utf8', maxBuffer: 1e8 })); const p = C.loadParams(g('engine'), g('cycle')); return C.matchEngine(p) ?? p; })();
export const GRID = [.55, .65, .75, .8, .85, .9, .95, 1, 1.05, 1.1, 1.15, 1.2, 1.25, 1.35, 1.45];
const tabs = new Map();
/** One cylinder at each fuel setting among nf firing ones at the propeller's power for this speed. Columns are functions of its fuel over the even share. */
export function table(rpm, nf, grid = GRID) {
  const key = rpm + '@' + nf + grid.length; if (tabs.has(key)) return tabs.get(key);
  const load = N / nf * (rpm / P.rpm) ** 3, run = x => C.simulate({ ...cy, n_cyl: nf }, { load, rpm, ...(x === 1 ? {} : { faults: { overFuel: x - 1 } }) }), even = run(1).summary;
  const rows = grid.map(x => { const c = run(x), s = c.summary, p = D.resample(c), f = D.forces(P, null, undefined, { rpm, p, pScav: s.pscav }); return { f: s.fuelPerCycle / even.fuelPerCycle, p, h: D.harmonics(f.torque, KMAX), T: f.meanTorque, W: s.power_kW, pmax: s.pmax / 1e5, tex: s.texhCyl - 273.15, crown: s.crownSurfaceT - 273.15, lam: s.lambda, V: c.V, Vc: c.Vc, s, ok: s.converged && !s.fuelLimited }; });
  const t = { rpm, nf, rows, even, bad: rows.filter(r => !r.ok).length }; tabs.set(key, t); return t;
}
const mix = (a, b, u) => a + (b - a) * u;
/** Everything about one cylinder at fuel f (1 = even share): quadratic through the three nearest table rows. */
export function at(t, f) {
  const r = t.rows; let i = r.findIndex(x => x.f >= f); if (i < 0) i = r.length - 1; i = Math.max(1, Math.min(r.length - 2, i === 0 ? 1 : (f - r[i - 1].f < r[i].f - f ? i - 1 : i)));
  const [a, b, c] = [r[i - 1], r[i], r[i + 1]], la = (f - b.f) * (f - c.f) / ((a.f - b.f) * (a.f - c.f)), lb = (f - a.f) * (f - c.f) / ((b.f - a.f) * (b.f - c.f)), lc = (f - a.f) * (f - b.f) / ((c.f - a.f) * (c.f - b.f)), q = k => la * a[k] + lb * b[k] + lc * c[k];
  return { f, T: q('T'), W: q('W'), pmax: q('pmax'), tex: q('tex'), crown: q('crown'), lam: q('lam'), h: b.h.map((_, k) => [0, 1].map(m => la * a.h[k][m] + lb * b.h[k][m] + lc * c.h[k][m])), get p() { return b.p.map((v, j) => la * a.p[j] + lb * v + lc * c.p[j]); } };
}
/** Cylinder ids that fire. */
export const firing = out => Array.from({ length: N }, (_, i) => i + 1).filter(i => !out.includes(i));
/** Fuel factors e -> the same power as the even share: every factor is moved by the same small amount. */
export function balance(t, ids, e) { const goal = ids.length * at(t, 1).W; let s = 0; for (let k = 0; k < 6; k++) { const w = ids.reduce((a, i) => a + at(t, e[i] + s).W, 0), w1 = ids.reduce((a, i) => a + at(t, e[i] + s + .01).W, 0); s += (goal - w) / (w1 - w) * .01; } return Object.fromEntries(ids.map(i => [i, e[i] + s])); }
/** Shaft twist over the continuous limit for one set of fuel factors, each cylinder with its own cycle. */
export const twist = (S, t, fuel) => L.stress(S, { own: Object.fromEntries(Object.entries(fuel).map(([i, f]) => [i, at(t, f).h])) }) / S.limit.continuous;
/** Shaft for this speed and these gaps. The even-share torques inside it are not used once every firing cylinder has its own. */
export const shaft = (rpm, out, Q = P, opt) => L.shaft(rpm, N - out.length, out, Q, opt);
/** Best pattern: no factor further than lim from 1 before balancing. Convex in the straight-line law, so solve that, then solve again about the answer with the real cycles. */
export function best(S, t, out, lim, rounds = 2) {
  const ids = firing(out), NT = 180, h1 = at(t, 1).h, own = fu => Object.fromEntries(ids.map(i => [i, at(t, fu[i]).h])), wave = fu => L.stress(S, { own: own(fu) }, true).wave.map(v => v / 1e6), half = w => (Math.max(...w) - Math.min(...w)) / 2; void h1;
  let c = Object.fromEntries(ids.map(i => [i, 1])), win = { fuel: c, s: half(wave(c)) };
  for (let r = 0; r < rounds; r++) {
    const base = wave(c), cols = ids.map(i => { const d = c[i] > 1 ? -.05 : .05, w = wave({ ...c, [i]: c[i] + d }); return w.map((v, a) => (v - base[a]) / d); }), hi = ids.map(i => 1 + lim - c[i]), lo = ids.map(i => 1 - lim - c[i]);
    const proj = e => { let a = -2, b = 2; for (let k = 0; k < 40; k++) { const m = (a + b) / 2, s = e.reduce((u, v, j) => u + c[ids[j]] - 1 + Math.min(hi[j], Math.max(lo[j], v - m)), 0); if (s > 0) a = m; else b = m; } return e.map((v, j) => Math.min(hi[j], Math.max(lo[j], v - (a + b) / 2))); };
    let e = ids.map(() => 0), b0 = { e, s: Infinity };
    for (const beta of [.5, 1.5, 5]) for (let it = 0; it < 400; it++) {
      const w = Float64Array.from(base); e.forEach((v, j) => { for (let a = 0; a < NT; a++) w[a] += v * cols[j][a]; }); const s = half(w); if (s < b0.s) b0 = { e, s };
      const M = Math.max(...w), m = Math.min(...w); let su = 0, sl = 0; const u = w.map(v => { const x = Math.exp(beta * (v - M)); su += x; return x; }), l = w.map(v => { const x = Math.exp(-beta * (v - m)); sl += x; return x; });
      const g = cols.map(k => { let x = 0; for (let a = 0; a < NT; a++) x += k[a] * (u[a] / su - l[a] / sl) / 2; return x; }), q = Math.hypot(...g) || 1; e = proj(e.map((v, j) => v - Math.max(.02, lim / 4) / Math.sqrt(1 + it) * g[j] / q));
    }
    c = Object.fromEntries(ids.map((i, j) => [i, c[i] + b0.e[j]])); const f = balance(t, ids, c), s = half(wave(f)); if (s < win.s) win = { fuel: f, s };
  }
  return win.fuel;
}
/** The rule of thumb: fuel follows the cosine of the firing angle from the gap; turn (degrees) shifts the pattern; more than one gap adds up. */
export function cosine(t, out, lim, turn = 0) { const ids = firing(out), v = ids.map(i => out.reduce((a, g) => a + Math.cos((phi[i - 1] - phi[g - 1] - turn) * Math.PI / 180), 0)), m = v.reduce((a, b) => a + b, 0) / v.length, k = Math.max(...v.map(x => Math.abs(x - m))); return balance(t, ids, Object.fromEntries(ids.map((i, j) => [i, 1 + lim * (v[j] - m) / k]))); }
/** What a set of fuel factors costs. */
export function cost(t, fuel) { const a = Object.values(fuel).map(f => at(t, f)), z = at(t, 1), T = a.map(x => x.tex), m = T.reduce((u, v) => u + v, 0) / T.length; return { fuel_pct: 100 * (a.reduce((u, x) => u + x.f, 0) / a.length - 1), pmax: Math.max(...a.map(x => x.pmax)), pmax_even: z.pmax, tex_even: z.tex, tex_max: Math.max(...T), tex_over_mean: Math.max(...T) - m, tex_under_mean: m - Math.min(...T), crown_rise: Math.max(...a.map(x => x.crown)) - z.crown, lam_min: Math.min(...a.map(x => x.lam)), trim: Math.max(...a.map(x => Math.abs(x.f - 1))) }; }
/** Engine with the running gear of `out` gone and every other cylinder on its own diagram, for the ship. */
export function engine(rpm, out, t, fuel) { const z = t.rows.find(r => r.s === t.even) ?? t.rows.find(r => Math.abs(r.f - 1) < 1e-6), cyc = p => ({ theta: Array.from({ length: 360 }, (_, i) => i), p, V: z.V, Vc: z.Vc, summary: z.s, pScav: z.s.pscav }), base = cyc(z.p); return D.engine(P, base, { rpm, runningGearRemoved: out, faults: { cycles: Object.fromEntries(Object.entries(fuel).map(([i, f]) => [i, cyc(at(t, f).p)])) } }); }
