// 1923: with one cylinder's piston, crosshead and connecting rod out, a ship shook too much; with crosshead and rod put back, no further trouble. Ask our engine the same.
// Reads analysis/edge2/result.json (98 rpm, bridge motion on 300 imagined ships). Run: node analysis/frontier/rod_back_1923.mjs
import { json } from '../cycle/lib.mjs';
const e = json('analysis/edge2/result.json'), t = x => Math.round(x * 1e3 / 9.80665), all = e.cylinders['1'].free_force_MN, some = e.piston_only_MN.F1v, r = e.remedies_at_98_rpm;
console.log(JSON.stringify({ rpm: 98.3, all_gear_out_tonnes: t(all), piston_and_rod_only_out_tonnes: t(some), share_left: +(some / all).toFixed(2), bridge_ratio_low_middle_high: { cylinder_1: r['1']['piston and rod only taken out'].bridge.ratio, cylinder_8: r['8']['piston and rod only taken out'].bridge.ratio },
  share_of_300_ships_calmer: r['1']['piston and rod only taken out'].bridge.calmer_in }, null, 1));
