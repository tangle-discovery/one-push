// 1911: a bottom-end bolt broke in an early sea-going motor tanker, a crank jammed, the flywheel twisted the shaft, and the ship went on with five cylinders
// and her valves out of time. Ask it of our shaft: one crank stops dead at full speed. How far do the journals turn in their shrunk webs before the rest comes to rest?
// Lumped line of model/dynamics.js in time, each journal passing torque up to the slip torque of its shrink fit (analysis/structure/results.json), then sliding.
// Left out: gas and propeller torque, and the time the jam itself takes (a jam that gives way softens the blow). Run: node analysis/frontier/stopped_solid.mjs
import { readFileSync } from 'node:fs';
import { P } from '../torsion/load.mjs'; import { shaftLine } from '../../model/dynamics.js';
const S = JSON.parse(readFileSync(new URL('../structure/results.json', import.meta.url))).shrink, L = shaftLine(P), n = L.J.length, deg = 180 / Math.PI;
const slip = S.slip_torque_MNm ?? S.slip_torque; const yieldShaft = 350e6 / Math.sqrt(3) * L.Zshaft;            // forged line shaft, same assumed yield as the crank
export function stop(rpm, jam, cap) {
  const w0 = rpm * Math.PI / 30, x = new Float64Array(n), v = new Float64Array(n).fill(w0), s = new Float64Array(n - 1), T = new Float64Array(n - 1), dt = 4e-5; v[jam] = 0; let peak = 0;
  for (let t = 0; t < 2; t += dt) {
    for (let i = 0; i < n - 1; i++) { const c = i <= P.n_cyl ? cap : yieldShaft; let q = L.k[i] * (x[i + 1] - x[i] - s[i]); if (Math.abs(q) > c) { s[i] = x[i + 1] - x[i] - Math.sign(q) * c / L.k[i]; q = Math.sign(q) * c; } T[i] = q; peak = Math.max(peak, Math.abs(q)); }
    for (let i = 0; i < n; i++) if (i !== jam) { v[i] += dt * ((i < n - 1 ? T[i] : 0) - (i ? T[i - 1] : 0)) / L.J[i]; x[i] += dt * v[i]; }
  }
  return { peak, slips: [...s].map(a => a * deg) };
}
export const energy = rpm => L.J.reduce((a, j) => a + j / 2 * (rpm * Math.PI / 30) ** 2, 0);
const { engine, simulate } = await import('../cycle/lib.mjs');
const jams = [1, 7, 14], out = { line_energy_MJ: +(energy(P.rpm) / 1e6).toFixed(1), would_lift_the_engine_m: +(energy(P.rpm) / (P.engine_mass ?? 2.3e6) / 9.81).toFixed(2), slip_torque_MNm: slip, full_speed: [], least_speed_that_slips: [], late: [] };
for (const f of ['0.15', '0.2', '0.25']) out.full_speed.push({ friction: +f, turned_deg: Object.fromEntries(jams.map(j => { const a = stop(P.rpm, j, slip[f] * 1e6); return ['cyl ' + j, +Math.max(...a.slips.slice(0, 16).map(Math.abs)).toFixed(0)]; })) });
for (const j of jams) { const r = {}; for (const f of ['0.15', '0.2', '0.25']) { let n = 2; while (Math.max(...stop(n, j, slip[f] * 1e6).slips.map(Math.abs)) < 0.5 && n < 102) n += 1; r['friction ' + f] = n; } out.least_speed_that_slips.push({ jam: 'cyl ' + j, rpm: r }); }
const E = engine(); for (const d of [0, 2, 5, 10]) { const q = simulate(E, { load: 0.75, faults: { injTiming: d } }).summary; out.late.push({ this_cylinder_late_by_deg: d, its_peak_pressure_bar: +(q.pmax / 1e5).toFixed(1), its_exhaust_C: +(q.texhCyl - 273).toFixed(0) }); }
console.log(JSON.stringify(out, null, 1));
