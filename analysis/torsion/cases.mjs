// Shaft-line cases: cylinder cut out, shaft assumptions moved, and a tuned damper on the free end.
import {readFileSync} from 'node:fs'; import {P, cycle} from './load.mjs'; import {torsion, permissible} from '../../model/dynamics.js';
const c = cycle({load: 1}), f = x => +x.toFixed(1), run = (n, Q, o = {}) => { const T = torsion(Q, {cycle: c, rpmMin: 25, rpmMax: 110, step: 1, ...o}), i = T.crankStress.indexOf(Math.max(...T.crankStress)), r = T.shaftStress.map((s, j) => s / T.limitC[j]), k = r.indexOf(Math.max(...r));
  console.log(n.padEnd(34), 'modes', T.modes.slice(0, 2).map(m => f(m.cpm)).join('/'), '| shaft', f(T.shaftStress[k] / 1e6), 'MPa at', T.rpm[k], '=', f(r[k] * 100), '% of continuous limit | crank', f(T.crankStress[i] / 1e6), 'at', T.rpm[i], '| barred', JSON.stringify(T.barred)); };
run('14 cylinders', P); run('fuel cut in 5', P, {cutCylinders: [5]}); run('gear out of 5', P, {runningGearRemoved: [5]});
run('even firing 1-6-13-11-4-3-7-14...', P, {firingOrder: [1, 6, 13, 11, 4, 3, 7, 14, 9, 2, 5, 10, 12, 8]});
run('shaft 40 m', {...P, shaft_line_length: 40}); run('shaft 40 m, fuel cut in 5', {...P, shaft_line_length: 40}, {cutCylinders: [5]}); run('shaft 120 m, fuel cut in 5', {...P, shaft_line_length: 120}, {cutCylinders: [5]}); run('shaft 750 mm, fuel cut in 5', {...P, intermediate_shaft_d: .75}, {cutCylinders: [5]});
const I = JSON.parse(readFileSync(new URL('../../validation/torsion/inferred.json', import.meta.url))), Q = {...P, n_cyl: 12, gap_after_cyl: 6}, o = {firingOrder: I.orders[12][0][2].split('-').map(Number), rpmMax: 100};
run('12 cylinders', Q, o); const J = 25000, w = 9 * 75.1 * 2 * Math.PI / 60; run('12 cylinders, tuned damper 25 t m2', Q, {...o, damper: {J, k: J * w * w * .85, c: 2 * .15 * J * w}});
