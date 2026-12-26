// 1924: how to try a big engine while the ship is still tied up. Turn it fast on air so that the fuel catches, then throttle down "before the propeller has overcome the inertia of the ship".
// How long is that? Our propeller's push at full power is taken as 3.9 MN (params/dynamics.json, assumed). At rest it pushes harder at the same speed: twice, assumed. Push goes with the square of the speed.
// Ship: 200 000 tonnes, a big container ship, and a tenth more for the water she drags along (both assumed). No rope pulls yet. How far has she moved, and how fast, after t seconds? And a cargo ship of 1924: 15 000 tonnes, 4000 horse-power, full push 0.3 MN (assumed).
// Run: node analysis/frontier/before_she_moves_1924.mjs
import { json } from '../cycle/lib.mjs';
const T = json('params/dynamics.json').propeller_thrust.value, out = {};
for (const [name, full, push, tonnes] of [['our_engine', 102, T, 200000], ['cargo_ship_1924', 100, 3e5, 15000]]) { out[name] = {};
  for (const [part, s] of [[.25, 10], [.4, 5], [.4, 10], [.4, 60]]) { const a = 2 * push * part ** 2 / (1.1 * tonnes * 1000); out[name][`${Math.round(full * part)} rpm for ${s} s`] = { moved_cm: +(50 * a * s * s).toFixed(1), cm_per_s: +(100 * a * s).toFixed(1), turns: +(full * part / 60 * s).toFixed(1) }; } }
console.log(JSON.stringify(out, null, 1));
