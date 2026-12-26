// 1917: a chief engineer laid his hand on two shafts. The two-stroke's came out of its bearing dry however much oil he gave it; the four-stroke's did not.
// He put it down to a load that never lets go. Ask our main bearings: over a turn, how small does the load get and does it ever point up?
// Then give the same cylinders an idle turn (a four-stroke's exhaust and suction, open to the air) and ask again.
// One throw's load on its two journals, dead weight of the shaft added. Peak oil pressure comes from analysis/bearings/film.py. Run: node analysis/frontier/dry_journal.mjs
import { P, cycle } from '../torsion/load.mjs'; import { forces, engine } from '../../model/dynamics.js';
const W = 434348, atm = 101325, out = [];                                    // N on one main journal, as in analysis/bearings/film.py
const look = (x, z) => { let m = 0, l = 1e99, up = 0, n = x.length; for (let i = 0; i < n; i++) { const f = Math.hypot(x[i], z[i]); m = Math.max(m, f); l = Math.min(l, f); up += z[i] > 0; } return { most_MN: +(m / 1e6).toFixed(2), least_MN: +(l / 1e6).toFixed(2), least_over_most: +(l / m).toFixed(3), degrees_per_turn_pulling_up: +(up / n * 360).toFixed(0) }; };
for (const load of [1, 0.5, 0.25]) {
  const c = cycle({ load }), rpm = P.rpm * Math.cbrt(load), f = forces(P, c, undefined, { rpm }), n = f.mainX.length;
  const idle = forces(P, c, undefined, { rpm, p: new Float64Array(n).fill(atm), pScav: atm });
  const j = (...a) => [a.flatMap(q => [...q.mainX].map(v => v / 2)), a.flatMap(q => [...q.mainZ].map(v => v / 2 - W))];
  const E = engine(P, c, { rpm }).bearings.map(b => look(Array.from(b.x), Array.from(b.z, v => v - W)));
  out.push({ load, rpm: +rpm.toFixed(0), one_throw_two_stroke: look(...j(f)), one_throw_with_an_idle_turn: look(...j(f, idle)), our_15_journals: { any_that_pulls_up: E.filter(e => e.degrees_per_turn_pulling_up > 0).length, smallest_least_over_most: Math.min(...E.map(e => e.least_over_most)) } });
}
console.log(JSON.stringify(out, null, 1));
