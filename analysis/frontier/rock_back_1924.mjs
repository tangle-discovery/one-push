// 1924: when an engine stops, air shut in the cylinders pushes it back, it rocks to and fro, and a skilful man opens the starting air just as it swings the way he wants.
// How big is that spring? Shut-in air as a loss-free spring (starts at 1 bar when the exhaust valve shuts, p V^1.3 constant); friction, leaks and the propeller in the water left out, so this is the most it can be.
// Hump = highest minus lowest energy over a turn. The engine cannot climb it, and rocks, once its spin holds less than that. Run: node analysis/frontier/rock_back_1924.mjs
import { json } from '../cycle/lib.mjs'; import { P, C } from '../torsion/load.mjs';
const rad = Math.PI / 180, p0 = 1e5, n = 1.3;
function hump({ bore, stroke, rod, cr, evc, evo, phases, J }) {
  const A = Math.PI / 4 * bore ** 2, r = stroke / 2, Vc = A * stroke / (cr - 1), x = t => r * (1 - Math.cos(t)) + rod - Math.sqrt(rod * rod - (r * Math.sin(t)) ** 2), V = t => Vc + A * x(t * rad), Vs = V(evc);
  // energy of one closed cylinder above that of the same volume at outside pressure
  const E = a => { a = ((a % 360) + 360) % 360; if (a > evo && a < evc) return 0; const v = V(a); return p0 * Vs / (n - 1) * ((Vs / v) ** (n - 1) - 1) + p0 * (v - Vs); };
  let lo = 1e99, hi = -1e99, tq = 0, last; for (let t = 0; t <= 360; t += .1) { const u = phases.reduce((s, f) => s + E(t + f), 0); if (u < lo) lo = u; if (u > hi) hi = u; if (last != null) tq = Math.max(tq, Math.abs(u - last) / (.1 * rad)); last = u; }
  return { one_cylinder_kJ: +(E(0) / 1e3).toFixed(0), hump_kJ: +((hi - lo) / 1e3).toFixed(1), torque_kNm: +(tq / 1e3).toFixed(0), stops_climbing_below_rpm: J ? +(Math.sqrt(2 * (hi - lo) / J) * 30 / Math.PI).toFixed(1) : undefined, share_of_one_cylinder: +((hi - lo) / E(0)).toFixed(2) };
}
const J = P.engine_inertia_14cyl + P.propeller_mass * (P.propeller_gyr_frac * P.propeller_d) ** 2 * (1 + P.propeller_water_frac), evc = C.exh_close, evo = C.exh_open;
const base = { bore: P.bore, stroke: P.stroke, rod: P.rod_length, cr: C.compression_ratio_geom, evc, evo };
const even = k => Array.from({ length: k }, (_, i) => i * 360 / k);
console.log(JSON.stringify({ valve_shuts_deg: evc, valve_opens_deg: evo, turning_mass_kgm2: Math.round(J), ours_14: hump({ ...base, phases: P.firing_angles_computed ?? json('params/dynamics.json').firing_angles_computed.value, J }),
  same_cylinders_but: Object.fromEntries([4, 6, 8].map(k => [k, hump({ ...base, phases: even(k), J: J * k / 14 })])) }, null, 1));
