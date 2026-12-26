// Single points: what thirteen and twelve give, fuel, heat; crank stress; bearings; piston-only and ballast; even firing order; hand check. node points.mjs <out.json>
import {writeFileSync} from 'node:fs'; import * as L from './lib.mjs';
const N = L.N, out = {pin: L.PIN, power: {}, crank: {}, ballast: {}, even: {}}, f = x => +x.toPrecision(5), save = () => writeFileSync(process.argv[2], JSON.stringify(out, null, 1));
for (const [nm, rpm, nf] of [['whole at 102', 102, 14], ['whole at 98.3', L.ratedSpeed(13), 14], ['thirteen, rated fuel share', L.ratedSpeed(13), 13], ['thirteen held at 102', 102, 13], ['twelve, rated fuel share', L.ratedSpeed(12), 12], ['twelve at 89', 89, 12], ['thirteen at 90', 90, 13], ['whole at 90', 90, 14]]) {
  const s = L.cycleGrid(rpm, nf).summary; out.power[nm] = {rpm: f(rpm), MW: f(s.engine_kW / 1e3), fuel_g_per_stroke: f(s.fuelPerCycle < 1 ? s.fuelPerCycle * 1e3 : s.fuelPerCycle), pmax_bar: f(s.pmax / 1e5), scav_bar: f(s.pscav / 1e5), exhaust_K: f(s.texh), after_cylinder_K: f(s.texhCyl ?? 0), bsfc: f(s.bsfc), lambda: f(s.lambda), limited: s.fuelLimited, converged: s.converged}; save();
}
console.log(JSON.stringify(out.power, null, 0));
for (const c of [[], [1], [7], [8], [7, 8], [1, 12], [6, 11]]) { const T = L.D.torsion(L.P, {cycleAt: r => L.cycleAt(r, N - c.length), runningGearRemoved: c, rpmMin: 92, rpmMax: 98, step: 6}), E = L.engineAt(92, c); out.crank[c.join('-') || 'whole'] = {rpm: T.rpm, crank_MPa: T.crankStress.map(v => f(v / 1e6)), shaft_MPa: T.shaftStress.map(v => f(v / 1e6)), bearing_max_MN: f(Math.max(...E.bearings.map(b => b.max)) / 1e6)}; }
save(); console.log(JSON.stringify(out.crank));
for (const c of [1, 5, 8]) for (const b of [0, 3000, L.mPiston]) out.ballast[`${c}, ${b / 1e3} t`] = L.external(L.pistonOut(98.3, c, b)); save(); console.log(JSON.stringify(out.ballast));
// an evenly spaced fourteen (the usual textbook order), to see whether opposite partners are special to this engine
const even = Array.from({length: N}, (_, i) => Math.round(((L.phi[i] % 360 + 360) % 360) / (360 / N)) * 360 / N % 360); out.even.angles = even; out.even.distinct = new Set(even).size;
out.even.partners = L.phi.map((a, i) => { const d = L.phi.map((b, k) => [Math.abs(((a - b) % 360 + 540) % 360), k + 1]).map(([v, k]) => [Math.min(v, 360 - v), k]).sort((u, v) => u[0] - v[0])[0]; return [i + 1, d[1], f(d[0])]; }); save(); console.log(JSON.stringify(out.even));
// hand check of the free force: 21.12 t x 1.25 m x w^2 times the first harmonic of a slider-crank (1 + lambda^2/8 or so)
const w = L.W(102); console.log('hand', (L.mRec + L.mBig) * L.R * w * w / 1e6, L.mRec * L.R * w * w * (L.R / L.P.rod_length) / 1e6);
