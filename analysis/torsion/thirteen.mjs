// Cylinder 1 out, thirteen fire. Two ways a crew does it (sources/cylinder_out.md): everything out down to the crankpin (runningGearRemoved, a broken crosshead or rod),
// or only the piston and its rod (pistonRemoved, a wrecked piston; crosshead and connecting rod keep moving). For five lever settings on the propeller curve:
//   healthy   all fourteen
//   held      fuel per stroke of each firing cylinder stays where it was: power falls, the propeller slows until it takes no more than the engine gives
//   governed  the governor holds the original speed: the thirteen burn more, up to the fuel limit
// Pressures: cycle.js with faults {nCut:1}. That cylinder still pumps air there; with the piston out and its valve shut it would not (small effect on the other thirteen).
// Shaft stress, limits and shaft line: dynamics.js torsion(). usage: node analysis/torsion/thirteen.mjs  -> thirteen.json
import {readFileSync, writeFileSync} from 'node:fs'; import {P, cycle} from './load.mjs'; import {torsion, engine, mag} from '../../model/dynamics.js';
const R = JSON.parse(readFileSync(new URL('../structure/results.json', import.meta.url))).shrink, slip = R.slip_torque_MNm[String(R.friction)] * 1e6, MCR = P.power_cyl * P.n_cyl / 1e3, gone = {runningGearRemoved: [1]}, bare = {pistonRemoved: [1]}, r = (x, n = 3) => +x.toPrecision(n);
const at = (c, n, o, Q = P) => { const t = torsion(Q, {cycleAt: () => c, rpmMin: n, rpmMax: n, ...o}); return {s: t.shaftStress[0], C: t.limitC[0], T: t.limitT[0], j: Math.max(...t.crankTorque[0])}; };
const names = {M1v: 'first order, pitching', M1h: 'first order, yawing', M2v: 'second order, pitching', M4v: 'fourth order, pitching'};
function row(c, o) {
  const s = c.summary, n = s.rpm, t = at(c, n, o), E = engine(P, c, {rpm: n, ...o}), m = ['M1v', 'M1h', 'M2v', 'M4v'].map(k => [k, E.external[k]]).reduce((a, b) => b[1] > a[1] ? b : a);
  let g = ['', 0]; for (const k of ['H', 'X']) for (let i = 1; i <= 14; i++) { const a = mag(E.harm[k][i]); if (a > g[1]) g = [k + i, a]; }
  return {rpm: r(n, 4), power_MW: r(s.engine_kW / 1e3, 4), fuel_g_per_stroke: r(s.fuelPerCycle * 1e3, 4), pmax_bar: r(s.pmax / 1e5, 4), fuel_limited: s.fuelLimited, shaft_MPa: r(t.s / 1e6), over_continuous: r(t.s / t.C), over_short_time: r(t.s / t.T),
    free_force_kN: r(E.external.F1v / 1e3), largest_free_moment_kNm: r(m[1] / 1e3), which: names[m[0]], first_order_pitching_kNm: r(E.external.M1v / 1e3), rolling_order_1_kNm: r(mag(E.harm.H[1]) / 1e3), largest_guide_moment_kNm: r(g[1] / 1e3), guide_which: g[0], crank_torque_MNm: r(t.j / 1e6), slip_margin: r(slip / t.j)};
}
const demand = n => MCR * (n / P.rpm) ** 3;
// speed at which the engine gives what the propeller takes, with the lever (fuel per stroke) fixed
function settle(load, fuel) { let a = P.rpm * Math.cbrt(load), f = n => { const c = cycle({load, rpm: n, fuel, faults: {nCut: 1}}); return [c.summary.engine_kW / demand(n) - 1, c]; }, n = a * Math.sqrt(13 / 14), c; for (let i = 0; i < 8; i++) { let e; [e, c] = f(n); if (Math.abs(e) < 2e-4) break; n *= 1 + e / 2; } return c; }
const rows = [25, 50, 75, 90, 100].map(L => { const load = L / 100, h = cycle({load}), a = settle(load, h.summary.fuelPerCycle); let b = cycle({load, faults: {nCut: 1}}); const short = b.summary.engine_kW / demand(b.summary.rpm) - 1; if (short < -2e-3) b = settle(load, b.summary.fuelPerCycle);
  return {lever: L, healthy: row(h, {}), held: row(a, gone), governed: row(b, gone), piston_only_held: row(a, bare), piston_only_governed: row(b, bare)}; });
// Both states lie on the same propeller curve, so one speed bounds both. Scan upwards from 30 rpm.
const C13 = new Map(), cyc = n => { const k = n.toFixed(2); if (!C13.has(k)) C13.set(k, cycle({load: Math.min((n / P.rpm) ** 3, 1.1), rpm: n, faults: {nCut: 1}})); return C13.get(k); };
const bound = (Q, o, lim) => { const f = n => { const t = at(cyc(n), n, o, Q); return t.s / t[lim]; }; for (let n = 40; n <= 106; n += 2) if (f(n) > 1) { let lo = n - 2, hi = n; if (f(lo) > 1) return lo; for (let i = 0; i < 5; i++) { const m = (lo + hi) / 2; if (f(m) > 1) hi = m; else lo = m; } return r(lo, 4); } return null; };
const alt = {'as assumed: 80 m of 950 mm shaft': P, '40 m': {...P, shaft_line_length: 40}, '60 m': {...P, shaft_line_length: 60}, '120 m': {...P, shaft_line_length: 120}, '850 mm': {...P, intermediate_shaft_d: .85}, 'propeller entrained water 0.15': {...P, propeller_water_frac: .15}, 'propeller entrained water 0.40': {...P, propeller_water_frac: .4}};
const speed = {cylinder_1_out: bound(P, gone, 'C'), cylinder_1_out_short_time: bound(P, gone, 'T'), cylinder_1_piston_only: bound(P, bare, 'C'), by_cylinder_out: Object.fromEntries(Array.from({length: 14}, (_, i) => [i + 1, bound(P, {runningGearRemoved: [i + 1]}, 'C')])), cylinder_1_out_on_other_shafts: Object.fromEntries(Object.entries(alt).map(([k, Q]) => [k, bound(Q, gone, 'C')]))};
const slipBy = Object.fromEntries([60, 65, 70, 75, 80, 84, 86, 87, 88, 89, 90, 92, 94, 96, 98, 100, 102].map(n => [n, r(slip / at(cyc(n), n, gone).j)]));
const out = {_doc: 'made by analysis/torsion/thirteen.mjs; null = never up to 106 rpm. Moments about the middle of the engine, single amplitudes. Shaft line, propeller and stress limits are assumed or from memory (params/dynamics.json).', removed: 1, limit_note: 'limits in the form of IACS UR M68, from memory, not opened', slip_friction: R.friction, rows, slip_margin_by_rpm_cylinder_1_out: slipBy, stays_inside_continuous_limit_below_rpm: speed};
writeFileSync(new URL('./thirteen.json', import.meta.url), JSON.stringify(out, null, 1));
for (const x of rows) for (const k of ['healthy', 'held', 'governed', 'piston_only_held', 'piston_only_governed']) { const q = x[k]; console.log(String(x.lever).padStart(3), k.padEnd(20), q.power_MW.toFixed(1).padStart(5), 'MW', q.rpm.toFixed(1).padStart(5), 'rpm | pmax', q.pmax_bar.toFixed(0), q.fuel_limited ? 'LIM' : '', '| shaft', q.shaft_MPa, 'MPa', q.over_continuous, 'x cont', q.over_short_time, 'x short | F', q.free_force_kN, 'kN | M', q.largest_free_moment_kNm, 'kNm', q.which, '| H1', q.rolling_order_1_kNm, q.guide_which, q.largest_guide_moment_kNm, '| slip', q.slip_margin); }
console.log(JSON.stringify(speed)); console.log(JSON.stringify(slipBy));
