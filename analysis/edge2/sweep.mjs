// Forces, moments and shaft stress over speed, for the whole engine, every single gap and every pair. node sweep.mjs <single|pairs> <out.json>
import {writeFileSync} from 'node:fs'; import * as L from './lib.mjs';
const [, , what, file] = process.argv, N = L.N, r3 = x => +x.toPrecision(5);
const cases = what === 'single' ? [[], ...Array.from({length: N}, (_, i) => [i + 1])] : Array.from({length: N}, (_, i) => Array.from({length: N - 1 - i}, (_, k) => [i + 1, i + 2 + k])).flat();
const speeds = what === 'single' ? Array.from({length: 35}, (_, i) => 40 + 2 * i) : Array.from({length: 23}, (_, i) => 39 + 3 * i), fs = what === 'single' ? [40, 50, 60, 70, 80, 90, 98, 102] : [90, 102];
const out = {pin: L.PIN, speeds, forceSpeeds: fs, cases: []}, t0 = Date.now();
for (const c of cases) {
  const nf = N - c.length, o = {out: c, ext: {}, stress: [], byOrder: [], limitC: [], limitT: []};
  for (const r of fs) o.ext[r] = Object.fromEntries(Object.entries(L.external(L.engineAt(r, c, nf))).map(([k, v]) => [k, r3(v)]));
  for (const r of speeds) { const T = L.shaft(r, nf, c), s = L.stress(T, {}, true); o.stress.push(r3(s.stress / 1e6)); o.byOrder.push(s.per.slice(1, 9).map(v => +(v / 1e6).toFixed(2))); o.limitC.push(r3(T.limit.continuous / 1e6)); o.limitT.push(r3(T.limit.transient / 1e6)); }
  out.cases.push(o); writeFileSync(file, JSON.stringify(out)); if (c.length < 2) console.log(c.join('-') || 'whole', ((Date.now() - t0) / 1e3).toFixed(0) + ' s');
}
console.log('done', ((Date.now() - t0) / 1e3).toFixed(0) + ' s');
