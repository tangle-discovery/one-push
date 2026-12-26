// 1923, Suez Canal: a Sulzer engine (stroke 1100 mm) ran six hours at about 30 rpm on two of its four cylinders, and those two pistons cracked. The reason given: above 40 rpm the cooling
// water is thrown about inside the piston; below, only a jet cools the crown. When should the water stop leaving the floor of the piston? When the piston slows at the top by less than gravity: r w^2 (1 + r/l) = g.
// Do it for that engine (rod ratio assumed 1/4 to 1/5) and for ours. Run: node analysis/frontier/splash_1923.mjs
import { json } from '../cycle/lib.mjs'; import { P } from '../torsion/load.mjs';
const g = 9.80665, rpm = (r, k) => Math.sqrt(g / (r * (1 + k))) * 30 / Math.PI, l = P.rod_length;
const ours = P.stroke / 2 / l;
console.log(JSON.stringify({ hers_rpm: [rpm(.55, 1 / 4), rpm(.55, 1 / 5)].map(x => +x.toFixed(0)), hers_long_rod_rpm: +rpm(.55, 0).toFixed(0), ours_rpm: +rpm(P.stroke / 2, ours).toFixed(0), our_rod_ratio: +ours.toFixed(3) }, null, 1));
