// Does the crosshead pin lift off its lower shell once a turn, and does turbocharger cut-out stop it?
// Vertical load of the pin on the connecting-rod top end = gas on the piston - inertia of piston, rod and crosshead + their weight. Negative = pin lifts.
import {P, cycle} from '../torsion/load.mjs'; import {forces} from '../../model/dynamics.js';
const m = 5465 + 59 + P.crosshead_mass, A = P.crosshead_pin_d * .875, rows = [];
const run = (rpm, tc) => { const load = (rpm / P.rpm) ** 3, c = cycle({load, rpm, turbineAreaFactor: tc ? .75 : 1}), f = forces(P, c, undefined, {rpm}); let mn = 1e9, at = 0, mx = 0, n = 0;
  for (let i = 0; i < 360; i++) { const q = f.gas[i] - m * f.a[i] + m * 9.81; if (q < mn) { mn = q; at = i; } mx = Math.max(mx, q); if (q < 0) n++; }
  return {rpm, tc, load, pscav: c.summary.pscav / 1e5, pcomp: c.summary.pcomp / 1e5, pmax: c.summary.pmax / 1e5, min: mn / 1e6, at, lifted: n, max: mx / 1e6}; };
console.log('rpm load% | all turbochargers: scav bar, comp, max bar, min pin load MN at deg, degrees lifted | one of four cut out');
for (const rpm of [40, 45, 50, 55, 60, 65, 70, 80, 90, 102]) { const a = run(rpm, 0), b = rpm <= 80 ? run(rpm, 1) : null, s = q => q ? [q.pscav.toFixed(2), q.pcomp.toFixed(0), q.pmax.toFixed(0), q.min.toFixed(3), q.at, q.lifted].join(' ') : '-'; rows.push(a, b); console.log(rpm, (a.load * 100).toFixed(0), '|', s(a), '|', s(b)); }
