// Does the crosshead pin leave its lower shell once per revolution, and does cutting out a turbocharger stop it?
// Frontier row "crosshead-lift". Prediction written first: prediction_crosshead.md. Run: node analysis/frontier/crosshead_reversal.mjs
// Force across the pin joint = gas on the piston + weight + inertia of what hangs on the pin (piston, rod, rings, crosshead), positive down.
// Negative = the pin is pulled to the upper shell. No friction. Pressure from model/cycle.js at the propeller law; one of four turbochargers
// out = turbine area x 0.75 (the compressor side has no map here, so surge is not checked).
import fs from 'node:fs';
import { engine, simulate, json } from '../cycle/lib.mjs';
import { readParams, kinematics } from '../../model/dynamics.js';
const D = readParams(json('params/engine.json'), json('params/dynamics.json')), C = engine();
const M = 5465 + 59 + D.crosshead_mass, A = Math.PI * D.bore ** 2 / 4, Ar = Math.PI * D.piston_rod_d ** 2 / 4, W = Math.PI * 2 / 60;
export function lift(rpm, area = 1, o = {}) {
  const load = (rpm / 102) ** 3, s = simulate(o.C ?? C, { load, rpm, turbineAreaFactor: area, maxCycles: 400, stepDeg: o.step ?? 1 }), ps = s.summary.pscav, n = s.p.length, m = M * (o.m ?? 1);
  let min = 1e9, at = 0, neg = 0, max = -1e9;
  for (let i = 0; i < n; i++) { const t = s.theta[i], k = kinematics(D, t, rpm), pu = o.under ?? ps, F = (s.p[i] - ps) * A + (ps - 101325) * Ar - m * k.a + m * 9.81;
    if (F < min) { min = F; at = t; } if (F > max) max = F; if (F < 0) neg += 360 / n; }
  return { rpm, load_pct: +(100 * load).toFixed(0), pscav_bar: +(ps / 1e5).toFixed(2), min_kN: Math.round(min / 1e3), at, deg_lifted: +neg.toFixed(1), max_MN: +(max / 1e6).toFixed(2), err: s.summary.err };
}
export function limit(area, o) { let lo = 40, hi = 102; if (lift(lo, area, o).min_kN < 0) return '<40'; if (lift(hi, area, o).min_kN > 0) return '>102';
  while (hi - lo > 0.25) { const m = (lo + hi) / 2; lift(m, area, o).min_kN < 0 ? hi = m : lo = m; } return +((lo + hi) / 2).toFixed(1); }
const out = { mass_on_pin_kg: M, all_four: [], one_of_four_cut_out: [] };
for (const r of [102, 92.7, 85, 80, 75, 70, 65, 60, 55, 50]) { out.all_four.push(lift(r)); if (r <= 85) out.one_of_four_cut_out.push(lift(r, 0.75)); }
out.lift_starts_at_rpm = { all_four: limit(1), one_cut_out: limit(0.75), step_half_degree: [limit(1, { step: 0.5 }), limit(0.75, { step: 0.5 })],
  mass_minus_10pct: [limit(1, { m: 0.9 }), limit(0.75, { m: 0.9 })], mass_plus_10pct: [limit(1, { m: 1.1 }), limit(0.75, { m: 1.1 })] };
fs.writeFileSync(new URL('./crosshead_reversal.json', import.meta.url), JSON.stringify(out, null, 1));
const f = a => a.map(x => `${x.rpm} rpm ${x.load_pct}% ps ${x.pscav_bar} min ${x.min_kN} kN at ${x.at} lifted ${x.deg_lifted} deg`).join('\n');
console.log('all four\n' + f(out.all_four) + '\none cut out\n' + f(out.one_of_four_cut_out)); console.log(out.lift_starts_at_rpm);
