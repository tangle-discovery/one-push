// Torsional criticals of the 12- and 14-cylinder engines, and the one outside check: a 2009 study of a 12RT-flex96C-B (search excerpt, page not opened)
// says the significant resonance is the 9th order of the two-node mode, with the node in the crankshaft, and that a tuning damper was needed.
import {readFileSync} from 'node:fs'; import {P, cycle} from '../../analysis/torsion/load.mjs'; import {torsion, shaftLine, eigenChain} from '../../model/dynamics.js';
const I = JSON.parse(readFileSync(new URL('inferred.json', import.meta.url))), c = cycle({load: 1}), f = x => +x.toFixed(1);
for (const [N, o] of [[12, I.orders[12][0][2].split('-').map(Number)], [14, null]]) {
  const Q = {...P, n_cyl: N, gap_after_cyl: N / 2}, T = torsion(Q, {cycle: c, rpmMin: 30, rpmMax: 112, step: 1, ...(o ? {firingOrder: o} : {})});
  console.log(N, 'cyl modes cpm', T.modes.slice(0, 3).map(m => f(m.cpm)), 'peak shaft MPa', f(T.peak.stress / 1e6), '@', T.peak.rpm, 'crank stress max', f(Math.max(...T.crankStress) / 1e6), '@', T.rpm[T.crankStress.indexOf(Math.max(...T.crankStress))], 'barred', JSON.stringify(T.barred));
  const s = T.shaft = T.modes[1].shape, nodes = []; for (let i = 0; i + 1 < s.length; i++) if (s[i] * s[i + 1] < 0) nodes.push(T.line.label[i] + '/' + T.line.label[i + 1]); console.log('  second mode nodes between', nodes.join(', '));
  for (const m of [1, 2]) console.log('  mode', m, 'order@rpm (vector sum):', T.criticals.filter(x => x.mode === m && x.rpm > 25 && x.rpm < 112).map(x => x.order + '@' + f(x.rpm) + '(' + x.vectorSum.toFixed(2) + ')').join(' '));
}
