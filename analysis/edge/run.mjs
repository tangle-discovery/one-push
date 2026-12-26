// node analysis/edge/run.mjs table [load] : every way out at one load, and the load sweep
import { state, evaluate, base, ways, arrangement, compare, acidPerBase, HASH, air } from './study.mjs';
const p = (x, n = 1) => x.toFixed(n).padStart(7);
export function table(L0 = 0.25) {
  console.log('cycle', HASH);
  for (const load of [1, 0.75, 0.5, 0.35, 0.25, 0.15, 0.1]) { const r = evaluate({ load, par: air }), M = r.s.summary; console.log('load', load, 'pS', p(M.pscav / 1e5, 2), 'lam', p(M.lambda, 2), 'bsfc', p(r.bsfc), 'Ttop', p(r.Ttop, 0), 'pdew', p(r.pdew, 0), 'below', p(r.below, 2), 'wet', p(r.wetFire, 2), 'mg/rev', p(r.firing, 2), 'net', p(r.firingNet, 2), 'mg/kWh', p(r.acid / r.kW * 1e3, 2), 'eq/base', p(acidPerBase(r), 3), M.converged); }
  const r0 = evaluate({ load: L0, par: air });
  for (const w in ways) { const [c, o] = arrangement(w, L0, { par: air }), r = evaluate(c, { ...base, pmaxRef: r0.s.summary.pmax, ...o }), k = compare(w, r, r0), M = r.s.summary, q = x => p(100 * x, 0);
    console.log(w.padEnd(36), 'eng', q(k.engine), 'net', q(k.engineNet), 'fire', q(k.firing), 'net', q(k.firingNet), 'worst', q(k.worst), 'acid/base', q(k.load), 'dT', p(r.Ttop - r0.Ttop, 0), 'pS', p(M.pscav / 1e5, 2), 'lam', p(M.lambda, 2), 'pmax', p(M.pmax / 1e5, 0), 'dg', p(k.dg), '$', p(k.total, 0), 'P', (r.kW / r0.kW).toFixed(2), 'wetIdle', p(r.wetIdle, 2), M.converged); }
}
if (process.argv[2] === 'table') table(+process.argv[3] || 0.25);

// ---- Monte Carlo: node analysis/edge/run.mjs mc N seed out.json
function rng(a) { return () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
export function draw(u, P) {
  const U = (a, b) => a + (b - a) * u(), LU = (a, b) => Math.exp(U(Math.log(a), Math.log(b)));
  const o = { conv: LU(0.005, 0.05), so3a: U(5, 25), so3b: U(45, 80), xHumAmb: U(0.008, 0.036), dew: u() < 0.5 ? 'vb' : 'okkes', Le: U(2.0, 2.6), shift: U(-15, 25), coolT: U(343, 361), S: U(0.02, 0.035), convP: U(0, 1), partExp: U(0, 0.45), bands: 32 };
  const par = { woschni_h: P.woschni_h * U(0.8, 1.25), scav_mix: P.scav_mix * U(0.6, 1.4), eta_t: P.eta_t * U(0.97, 1.03), blower_dp: (air.blower_dp ?? P.blower_dp) * U(0.5, 1.75) };
  const m = { fuel: U(350, 700), spread: U(50, 250), oil: U(1400, 2600), bnPrem: U(100, 400), feed: U(0.7, 1.3), bn: 70, kitHot: U(150, 600), kitBypass: U(20, 100), kitDry: U(80, 400), kitCut: U(10, 60) };
  return { o, par, m };
}
export function sample(u, load, P, names = Object.keys(ways)) {
  const d = draw(u, P), o0 = { ...base, ...d.o }, r0 = evaluate({ load, par: d.par }, o0), res = { d, asis: { firing: r0.firing, Ttop: r0.Ttop, lam: r0.s.summary.lambda, perBase: acidPerBase(r0, d.m) } };
  for (const w of names) { const [c, o] = arrangement(w, load, { par: d.par }), s = o.S ? { S: o.S } : o.hotTop ? { hotTop: o.hotTop } : o.xHumAmb ? { xHumAmb: 0.005 } : {};
    const r = evaluate(c, { ...o0, pmaxRef: r0.s.summary.pmax, ...s }), k = compare(w, r, r0, d.m); res[w] = { eng: k.engine, engN: k.engineNet, fire: k.firing, fireN: k.firingNet, worst: k.worst, load: k.load, same: k.loadSameOil, dg: k.dg, usd: k.total, lam: r.s.summary.lambda, ok: r.kW > 0.98 * r0.kW && r.s.summary.converged, dT: r.Ttop - r0.Ttop }; }
  return res;
}
if (process.argv[2] === 'mc') { const { E } = await import('./study.mjs'), fs = await import('node:fs'), n = +process.argv[3], u = rng(+process.argv[4]), out = []; for (let i = 0; i < n; i++) { try { out.push(sample(u, 0.25, E.P)); } catch (e) { out.push({ err: String(e) }); } state.clear?.(); } fs.writeFileSync(process.argv[5], JSON.stringify(out)); }
