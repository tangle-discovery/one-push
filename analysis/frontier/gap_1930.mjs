// 1930, Sulzer: a liner ran a voyage with one cylinder's connecting rod, crosshead and piston out of action. Free force 20 tons, once a turn; "no vibration could be felt in the hull".
// His reason: her engine speed was far from the hull's own frequency. Set that beside our own gap, computed by analysis/edge2 (300 imagined ships, bridge motion in mm/s r.m.s.).
// Run: node analysis/frontier/gap_1930.mjs
import { json } from '../cycle/lib.mjs';
const e = json('analysis/edge2/result.json'), c = Object.values(e.cylinders), g = 9.80665, tons = c[0].free_force_MN * 1e3 / g, k = tons / 20, mid = i => c.map(x => x.bridge_mm_s[i]);
const span = a => [Math.min(...a), Math.max(...a)], s = i => span(mid(i));
console.log(JSON.stringify({ our_free_force_tonnes: Math.round(tons), times_his: +k.toFixed(1), our_bridge_mm_s: { low_ships: s(0), middle_ships: s(1), high_ships: s(2) }, same_ships_with_his_20_tonnes_mm_s: { low: +(s(0)[0] / k).toFixed(1), middle: +(s(1)[1] / k).toFixed(1), high: +(s(2)[1] / k).toFixed(1) },
  whole_engine_bridge_mm_s: e.whole_bridge_mm_s_98, same_gap_worst_speed_over_quietest_78_to_98_rpm: [e.speed_change['1'].worst_over_quietest, e.speed_change['8'].worst_over_quietest] }, null, 1));
