// Third correction: every doubt we know of, in the same run. Seven of 14 cylinders out at 25 % load.
//   node analysis/edge/together.mjs               centre values, every combination (writes nothing)
//   node analysis/edge/together.mjs draws N seed f  N draws; choices below fixed and committed before the first run
//   node analysis/edge/together.mjs sum f1 f2     summary of the draws (the committed ones: together.json)
//   node analysis/edge/together.mjs trial         the proposed ship test, 12 % load with 4 of 14 out (added after the draws)
import fs from 'node:fs';
import { E, evaluate, state, base } from './study.mjs';
import { draw } from './run.mjs';
const load = .25, cut = { load, nCut: 7 }, pc = x => (100 * x).toFixed(0).padStart(5) + ' %';
// what a fuel penalty as large as the engine test's would take, from analysis/cycle/cutout_edge.mjs; in the cut-out engine only
const more = { none: () => ({}), drag: (P, x) => ({ fmep_a: P.fmep_a + x * .75e5 }), mix: (P, x) => ({ mix_c: P.mix_c * (1 - .65 * x) }) };
function pair(o, par, kind, x) {
  const P = { ...E.P, ...par }, M = E.matchEngine({ ...P }), a = evaluate({ load, par }, o), q = { ...o, pmaxRef: a.s.summary.pmax };
  const c = kind === 'none' ? { ...cut, par } : { ...cut, par: { ...par, turbine_area: M.turbine_area, vit_soi: M.vit_soi, ...more[kind](P, x) } };
  state(c).par = par; const r = evaluate(c, q), b = evaluate({ load, par }, q), n = b.kW / r.kW, m = r.s.summary;
  return { firing: r.firing / b.firing - 1, engine: r.acid * n / b.acid - 1, firingNet: r.firingNet / b.firingNet - 1, engineNet: r.acidNet * n / b.acidNet - 1, air: m.lambda, fuel: r.bsfc - b.bsfc, ok: r.kW > .98 * b.kW && m.converged };
}
const mode = process.argv[2];
if (!mode) for (const cycleWall of [false, true]) for (const kind in more) for (const convP of [.5, 1.67, 2.04]) { const r = pair({ ...base, convP, cycleWall }, undefined, kind, 1);
  console.log((cycleWall ? 'steep liner' : 'our liner').padEnd(12), ('fuel: ' + kind).padEnd(11), 'power', convP.toFixed(2), '| acid stays: firing', pc(r.firing), 'engine', pc(r.engine), '| boils off: firing', pc(r.firingNet), 'engine', pc(r.engineNet), '| air', r.air.toFixed(2), 'fuel +' + r.fuel.toFixed(0)); }
if (mode === 'draws') { // same 11 inputs and ranges as run.mjs, except: pressure power 0.5 (chemical equilibrium) to 2.2 (thesis slope and its error); liner ours or steep; acid stays or boils off; extra fuel need none, drag or mixing, 0 to full size
  let s = +process.argv[4] * 7919; const u = () => { s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
  const out = []; for (let i = 0; i < +process.argv[3]; i++) { const d = draw(u, E.P), o = { ...base, ...d.o, convP: .5 + 1.7 * u(), cycleWall: u() < .5 }, boils = u() < .5, kind = ['none', 'drag', 'mix'][3 * u() | 0], x = u();
    try { const r = pair(o, d.par, kind, x); out.push({ convP: o.convP, steep: o.cycleWall, boils, kind, x, ...r, f: boils ? r.firingNet : r.firing, e: boils ? r.engineNet : r.engine }); } catch (e) { out.push({ err: String(e) }); }
    state.clear(); fs.writeFileSync(process.argv[5], JSON.stringify(out)); } }
if (mode === 'trial') for (const h of [1, 1.2]) for (const cycleWall of [false, true]) for (const z of [{ convP: .5 }, { convP: 2.04 }, { convP: .5, conv: .005 }, { convP: .5, conv: .005, dew: 'okkes' }]) { const par = h === 1 ? undefined : { woschni_h: E.P.woschni_h * h }, o = { ...base, cycleWall, ...z }, a = evaluate({ load: .12, par }, o), r = evaluate({ load: .12, nCut: 4, par }, { ...o, pmaxRef: a.s.summary.pmax });
  console.log('heat to walls x' + h, cycleWall ? 'steep liner' : 'our liner  ', JSON.stringify(z).padEnd(44), 'acid stays', pc(r.firing / a.firing - 1), ' boils off', pc(r.firingNet / a.firingNet - 1), ' air', r.s.summary.lambda.toFixed(2)); }
if (mode === 'sum') { const all = process.argv.slice(3).flatMap(f => JSON.parse(fs.readFileSync(f))), g = all.filter(r => !r.err), q = (a, p) => { const b = [...a].sort((x, y) => x - y); return b[Math.round(p * (b.length - 1))]; };
  const show = (n, a) => a.length && console.log(n.padEnd(26), String(a.length).padStart(4), 'firing 5/50/95', [.05, .5, .95].map(p => pc(q(a.map(r => r.f), p))).join(''), ' engine', [.05, .5, .95].map(p => pc(q(a.map(r => r.e), p))).join(''), ' firing more in', a.filter(r => r.f > 0).length, ' engine more in', a.filter(r => r.e > 0).length);
  console.log('drawn', all.length, 'failed', all.length - g.length, 'could not hold the power', g.filter(r => !r.ok).length); show('all', g); show('power held', g.filter(r => r.ok)); for (const [n, f] of [['our liner', r => !r.steep], ['steep liner', r => r.steep], ['acid stays', r => !r.boils], ['acid boils off', r => r.boils], ['extra fuel: none', r => r.kind === 'none'], ['extra fuel: drag', r => r.kind === 'drag'], ['extra fuel: mixing', r => r.kind === 'mix']]) show(n, g.filter(f));
  console.log('air excess 5/50/95', [.05, .5, .95].map(p => q(g.map(r => r.air), p).toFixed(2)).join(' '), ' the extra acid is gone if shortage of air cuts the share to (5/50/95)', [.05, .5, .95].map(p => q(g.map(r => 1 / (1 + r.f)), p).toFixed(2)).join(' ')); }
