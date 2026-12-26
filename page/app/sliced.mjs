// For the page in a post: the sum of the cycle (model/cycle.js, physics.js) with places to stop, made from the same source at the build, so that there is one model and not two. Every change is looked for by its words; when the source no longer has them, the build stops.
import fs from 'fs';
const change = (s, list) => { for (const [a, b] of list) { if (s.split(a).length !== 2) throw new Error('sliced.mjs: not found exactly once: ' + a); s = s.replace(a, () => b); } return s; };
export const sliced = { name: 'sliced', setup(b) {
  b.onLoad({ filter: /model\/cycle\.js$/ }, a => ({ loader: 'js', contents: change(fs.readFileSync(a.path, 'utf8'), [
    ['export function matchEngine(P) {', 'export function* matchEngine(P) {'], ['m = run(Q,', 'm = yield* run(Q,'], ['const q = run(Q,', 'const q = yield* run(Q,'],
    ['export function simulate(params', 'export function* simulate(params'], ['return run(matchEngine(P0), opt, false);', 'return yield* run(yield* matchEngine(P0), opt, false);'],
    ['function run(P, opt, matching) {', 'function* run(P, opt, matching) {'], ['for (; it < maxIt; it++) {', 'for (; it < maxIt; it++) { yield;']]) }));
  b.onLoad({ filter: /app\/physics\.js$/ }, a => { let s = change(fs.readFileSync(a.path, 'utf8'), [
    ['const P = C.matchEngine ? C.matchEngine(C.loadParams(eng, cyc)) ?? C.loadParams(eng, cyc) : C.loadParams(eng, cyc), Q =', 'let P, Poff; const Q ='],                      // found on the first question, not while the page opens
    ['const Poff = { ...P, turbine_area: P.turbine_area * .75 }, mPin', 'const mPin'], ['function thirteen(', 'function* thirteen('], ['...thirteen(', '...yield* thirteen('], ['? thirteen(', '? yield* thirteen('],
    ['export function solve(', 'export function* solve('], ['  // what is off in a cylinder', '  if (!P) { P = yield* C.matchEngine(C.loadParams(eng, cyc)); Poff = { ...P, turbine_area: P.turbine_area * .75 }; }\n  // what is off in a cylinder'],
    ['part && (x => C.simulate(', 'part && (x => C["simulate"]('],                                                                  // uneven fuel is never asked for on the page
    ['  const a = D.engine(', '  yield; const a = D.engine('], [', b = gone ? D.engine(', '; yield; const b = gone ? D.engine('], [', S = D.shake(', '; yield; const S = D.shake('], ['was: side(healthy, a, {}), is: side(c, b, { [idle]: out }), one:', 'was: (yield, side(healthy, a, {})), is: (yield, side(c, b, { [idle]: out })), one:']]);
    const i = s.indexOf('  const dt = .01, n = 2400'), j = s.indexOf('\n', i), cut = s.indexOf('// A visitor\'s own two-stroke'); if (i < 0 || cut < 0) throw new Error('sliced.mjs: physics.js has changed');
    s = s.slice(0, i) + '  const dt = .01, sh = null; yield;' + s.slice(j, cut);                                                                               // the hull's path over 24 seconds is not shown on the page
    s = s.replace(/(= |: |\{ c = |let c; if \(gov\) c = )C\.simulate\(/g, '$1yield* C.simulate('); return { loader: 'js', contents: s }; }); } };
