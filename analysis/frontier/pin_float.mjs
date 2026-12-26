// 1928: a pump on each connecting rod, worked by its swing, forced oil under the crosshead pin at over 400 lb per sq. in. Our engine uses 10 to 12 bar from a separate supply. Is that enough to float the pin?
// The oil gets its chance when the pin is loaded least. Load on the pin: gas - inertia of piston, rod and crosshead + their weight, as in analysis/bearings/crosshead_lift.mjs. Run: node analysis/frontier/pin_float.mjs
import { P, cycle } from '../torsion/load.mjs'; import { forces } from '../../model/dynamics.js';
const m = 5465 + 59 + P.crosshead_mass, A = P.crosshead_pin_d * .875, out = {};
for (const rpm of [30, 40, 50]) { const f = forces(P, cycle({ load: (rpm / P.rpm) ** 3, rpm }), undefined, { rpm }); let lo = 1e9, hi = 0; for (let i = 0; i < 360; i++) { const q = f.gas[i] - m * f.a[i] + m * 9.81; lo = Math.min(lo, q); hi = Math.max(hi, q); }
  out[rpm + ' rpm'] = { least_load_MN: +(lo / 1e6).toFixed(3), greatest_load_MN: +(hi / 1e6).toFixed(2), share_of_pin_the_oil_must_reach: [12, 10].map(b => +(lo / (b * 1e5 * A)).toFixed(2)), bar_to_float_it_at_the_greatest_load_on_the_whole_pin: +(hi / A / 1e5).toFixed(0) }; }
console.log(JSON.stringify({ pin_shadow_m2: +A.toFixed(3), rod_swing_each_way_deg: +(Math.asin(P.stroke / 2 / P.rod_length) * 180 / Math.PI).toFixed(1), four_hundred_lb_in_bar: +(400 * .0689476).toFixed(1), ...out }, null, 1));
