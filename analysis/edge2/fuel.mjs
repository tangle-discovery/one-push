// Uneven fuel: split the same power unequally over the thirteen so that the shaft twists least. node fuel.mjs <out.json>
import {writeFileSync} from 'node:fs'; import * as L from './lib.mjs';
const N = L.N, NT = 180;
/** Convex problem: half the swing of a wave that is linear in the 13 fuel changes; box |e| <= lim, sum zero. Smoothed peak, projected gradient, best seen kept. */
export function trim(T, id, lim, cap = Infinity) {
  const ids = Array.from({length: N}, (_, i) => i + 1).filter(i => i !== id), zero = L.stress(T, {}, true), hi = Math.min(lim, cap);
  const cols = ids.map(i => { const w = L.stress(T, {fuel: {[i]: 1.05}}, true).wave; return w.map((v, a) => (v - zero.wave[a]) / .05 / 1e6); }), base = zero.wave.map(v => v / 1e6);
  const proj = e => { let a = -1, b = 1; for (let k = 0; k < 40; k++) { const m = (a + b) / 2, s = e.reduce((t, v) => t + Math.min(hi, Math.max(-lim, v - m)), 0); if (s > 0) a = m; else b = m; } return e.map(v => Math.min(hi, Math.max(-lim, v - (a + b) / 2))); };
  const wave = e => { const w = Float64Array.from(base); e.forEach((v, j) => { for (let a = 0; a < NT; a++) w[a] += v * cols[j][a]; }); return w; }, half = w => (Math.max(...w) - Math.min(...w)) / 2;
  let e = ids.map(() => 0), best = {e, s: half(base)};
  for (const beta of [.5, 1.5, 5]) for (let it = 0; it < 500; it++) {
    const w = wave(e), M = Math.max(...w), m = Math.min(...w), g = ids.map(() => 0); let su = 0, sl = 0; const u = w.map(v => { const x = Math.exp(beta * (v - M)); su += x; return x; }), l = w.map(v => { const x = Math.exp(-beta * (v - m)); sl += x; return x; });
    cols.forEach((c, j) => { for (let a = 0; a < NT; a++) g[j] += c[a] * (u[a] / su - l[a] / sl) / 2; }); const q = Math.hypot(...g) || 1; e = proj(e.map((v, j) => v - .02 / Math.sqrt(1 + it) * g[j] / q)); const s = half(wave(e)); if (s < best.s) best = {e, s};
  }
  return {before: +(zero.stress / T.limit.continuous).toFixed(4), after: +(L.stress(T, {fuel: Object.fromEntries(ids.map((i, j) => [i, 1 + best.e[j]]))}) / T.limit.continuous).toFixed(4), e: Object.fromEntries(ids.map((i, j) => [i, +best.e[j].toFixed(3)]))};
}
if (process.argv[2]) { const out = {pin: L.PIN, cases: {}}; for (const [rpm, lim, capped] of [[98.3, .1, false], [102, .1, false], [98.3, .05, false], [96, .1, true]]) for (let id = 1; id <= N; id++) { const T = L.shaft(rpm, N - 1, [id]); (out.cases[`${rpm} rpm, +/-${lim * 100} %${capped ? ', none above rated' : ''}`] ??= {})[id] = trim(T, id, lim, capped ? 1 / L.share(rpm, N - 1) - 1 : Infinity); }
  writeFileSync(process.argv[2], JSON.stringify(out, null, 1)); for (const [k, v] of Object.entries(out.cases)) console.log(k, Object.entries(v).map(([i, x]) => `${i}: ${x.before.toFixed(2)}>${x.after.toFixed(2)}`).join('  ')); console.log(JSON.stringify(Object.values(out.cases)[0][7].e)); }
