// The ship as a range: every gap, every pair, the remedies, a third gap, and small changes of speed, all on the same imagined ships. node hull.mjs <n ships> <seed> <out.json>
import {writeFileSync} from 'node:fs'; import * as L from './lib.mjs';
const n = +process.argv[2], S = L.ships(n, +process.argv[3]), N = L.N, t0 = Date.now(), out = {pin: L.PIN, ships: n, seed: +process.argv[3], draws: S.map(s => Object.fromEntries(Object.entries(s).filter(([k, v]) => typeof v === 'number' && v !== L.P[k]).map(([k, v]) => [k, +v.toPrecision(4)]))), speeds: {}};
const opp = [[1, 12], [2, 13], [3, 14], [4, 10], [5, 9], [6, 11], [7, 8]], singles = Array.from({length: N}, (_, i) => [i + 1]), pairs = singles.flatMap(([i]) => Array.from({length: N - i}, (_, k) => [i, i + 1 + k])), trios = [[1, 2, 5], [1, 3, 4], [10, 12, 14], [6, 8, 9]];
const all = E => { const m = S.map(s => L.motion(E, s)); return Object.fromEntries(Object.keys(m[0]).map(k => [k, m.map(x => +x[k].toPrecision(4))])); };
for (const rpm of [90, 98, 94, 86, 82, 78, 70, 60]) {
  const o = out.speeds[rpm] = {}, put = (nm, E) => { o[nm] = all(E); };
  put('whole', L.engineAt(rpm)); for (const c of singles) put(c.join('-'), L.engineAt(rpm, c));
  for (const c of rpm === 90 ? [...pairs, ...trios] : opp) put(c.join('-'), L.engineAt(rpm, c));
  if (rpm === 98) for (const [c] of singles) { // remedies: piston and rod only; the same with their weight bolted to the crosshead; weights on the empty pin
    put(c + ' piston only', L.pistonOut(rpm, c)); put(c + ' piston only, ballast', L.pistonOut(rpm, c, L.mPiston)); for (const mb of [6e3, 12e3]) put(`${c} weight ${mb / 1e3} t`, L.withMasses(L.engineAt(rpm, [c]), {mb: {[c]: mb}}));
  }
  writeFileSync(process.argv[4], JSON.stringify(out)); console.log(rpm, ((Date.now() - t0) / 1e3).toFixed(0) + ' s');
}
