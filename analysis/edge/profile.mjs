// node analysis/edge/profile.mjs : does the answer survive the cycle model's own liner profile, which falls much faster below the top?
import { evaluate, base } from './study.mjs';
const pc = x => (100 * x).toFixed(0).padStart(5), S = 2.5;
for (const [name, o] of [['our profile', {}], ["the cycle model's profile", { cycleWall: true }]]) {
  const b = { ...base, bands: 192, ...o }, full = evaluate({ load: 1 }, b), r0 = evaluate({ load: 0.25 }, b), q = { ...b, pmaxRef: r0.s.summary.pmax };
  const dry = r => r.per[0].f[r.per[0].marg.findIndex(m => m < 0)] ?? 1, row = (n, r) => console.log('  ' + n.padEnd(26), 'engine', pc(r.acid / r0.acid - 1), '%  firing cylinder', pc(r.firing / r0.firing - 1), '%');
  console.log(name, '| dry share of stroke at 100 %:', dry(full).toFixed(3), `(${(dry(full) * S).toFixed(2)} m)`, '| 25 %: dry', dry(r0).toFixed(3), 'acid', r0.firing.toFixed(2), 'mg/rev | acid per kWh 25/100 %:', (r0.acid / r0.kW / (full.acid / full.kW)).toFixed(2));
  row('7 of 14 cylinders out', evaluate({ load: 0.25, nCut: 7 }, q)); row('4 of 14 cylinders out', evaluate({ load: 0.25, nCut: 4 }, q));
  row('1 of 4 turbochargers out', evaluate({ load: 0.25, area: 0.75 }, q)); row('wall +35 K everywhere', evaluate({ load: 0.25 }, { ...q, hotTop: 35 }));
}
