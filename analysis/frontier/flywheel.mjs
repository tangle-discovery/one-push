// 1928-29: a heavy flywheel at the after end, and a changed crank order, broke into torsional trouble; the cure was to take the flywheel off.
// Ask the same of our own shaft line: how do the two lowest natural frequencies move with the flywheel, and what does swapping two cranks do
// to the drive of each order in the two-node mode? Run: node analysis/frontier/flywheel.mjs
import { P } from '../torsion/load.mjs'; import { torsion, firingOrder } from '../../model/dynamics.js';
const J0 = P.J_ends - P.J_front, out = { flywheel_now_t_m2: Math.round(J0 / 1e3), by_flywheel: [] };
for (const f of [0, 0.5, 1, 2, 4, 8]) { const m = torsion(P, { J_flywheel: Math.max(J0 * f, 1) }).modes; out.by_flywheel.push({ times: f, one_node_cpm: +m[0].cpm.toFixed(1), two_node_cpm: +m[1].cpm.toFixed(1) }); }
// their engine, stand-in: 4 cylinders in line with a flywheel aft and a propeller far away; J of one cylinder = 1, crank stiffness = 1
const { eigenChain } = await import('../../model/dynamics.js');
out.four_cylinder_stand_in = [0.5, 2, 5, 10, 20].map(Jf => { const m = eigenChain([1, 1, 1, 1, Jf, 3], [1, 1, 1, 1, 0.05]).filter(x => x.omega > 1e-6); return { flywheel_over_one_cylinder: Jf, two_node_relative: +(m[1].omega).toFixed(3) }; });
const four = eigenChain([1, 1, 1, 1, 10, 3], [1, 1, 1, 1, 0.05]).filter(x => x.omega > 1e-6)[1].shape;
const sum = (seq, k) => { let a = 0, b = 0; seq.forEach((c, i) => { const t = k * i * Math.PI / 2; a += four[c - 1] * Math.cos(t); b += four[c - 1] * Math.sin(t); }); return +Math.hypot(a, b).toFixed(2); };
out.two_node_vector_sum = Object.fromEntries([7, 8, 9, 10].map(k => ['order ' + k, { '1-3-2-4': sum([1, 3, 2, 4], k), '1-3-4-2': sum([1, 3, 4, 2], k) }]));
console.log(JSON.stringify(out, null, 1));
