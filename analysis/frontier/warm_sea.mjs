// 1917: a ship ran into warm water and her engines began to knock, one after another. The cylinders had grown lengthwise, spread the columns, and pinched the guide shoes.
// Ask our engine: how far does the end cylinder move when the row of cylinders gets warmer than the bedplate under it, and how does that compare with the play a guide shoe has?
// Free growth of the row about its middle, nothing holding it. Run: node analysis/frontier/warm_sea.mjs
import { P } from '../torsion/load.mjs'; import { positions } from '../../model/dynamics.js'; import { json } from '../cycle/lib.mjs';
const y = positions(P), a = 11e-6, play = json('params/structure.json').guide_clear.value, half = y.at(-1);
console.log(JSON.stringify({ middle_to_end_cylinder_m: +half.toFixed(2), end_cylinder_moves_mm_per_10K: +(a * 10 * half * 1e3).toFixed(2), between_neighbours_mm_per_10K: +(a * 10 * P.cyl_pitch * 1e3).toFixed(2), guide_shoe_play_mm_assumed: play, warming_that_uses_half_the_play_at_the_end_cylinder_K: +(play / 2 / (a * half * 1e3)).toFixed(1) }, null, 1));
