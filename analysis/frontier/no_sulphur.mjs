// How much acid wear is left when the fuel has almost no sulphur? A maker (SL2018-659) says a controlled corrosion keeps the liner surface open. Run: node analysis/frontier/no_sulphur.mjs
import { P, cycle } from '../torsion/load.mjs'; import { wear } from '../../model/wear.js';
const r = x => +x.toPrecision(3), out = [];
for (const load of [0.25, 0.85]) { const c = cycle({ load }); for (const [sulphur, BN] of [[0.027, 70], [0.005, 40], [0.001, 25]]) { const w = wear(P, c, { sulphur, BN }); out.push({ load, sulphur, BN, corrosion_max: r(Math.max(...w.corrosion)), rubbing_top: r(w.rubbing[0]) }); } }
console.log(JSON.stringify(out, null, 1));
