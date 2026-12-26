// How far the shaft verdict hangs on the shaft we assumed, and on what we assumed about the engine. node line.mjs <n shafts> <out.json>
import {writeFileSync} from 'node:fs'; import * as L from './lib.mjs';
const n = +process.argv[2], Qs = L.shaftDraws(n), N = L.N, out = {pin: L.PIN, n, speeds: [48, 60, 72, 84, 90, 92, 94, 96, 98, 100, 102], draws: []}, t0 = Date.now();
const opp = [[1, 12], [6, 11], [7, 8]];
for (const Q of Qs) {
  const o = {length: +Q.shaft_line_length.toFixed(1), d: +Q.intermediate_shaft_d.toFixed(3), uts: Math.round(Q.shaft_uts / 1e6), cpm: 0, ratio: {}}, w1 = L.D.eigenChain(...(S => [S.J, S.k])(L.D.shaftLine(Q))).find(m => m.cpm > 1); o.cpm = +w1.cpm.toFixed(1);
  for (const c of [[], ...Array.from({length: N}, (_, i) => [i + 1]), ...opp]) o.ratio[c.join('-') || 'whole'] = out.speeds.map(r => { const T = L.shaft(r, N - c.length, c, Q, {w1: w1.omega}); return +(L.stress(T) / T.limit.continuous).toFixed(3); });
  out.draws.push(o); writeFileSync(process.argv[3], JSON.stringify(out)); if (out.draws.length % 10 === 0) console.log(out.draws.length, ((Date.now() - t0) / 1e3).toFixed(0) + ' s');
}
