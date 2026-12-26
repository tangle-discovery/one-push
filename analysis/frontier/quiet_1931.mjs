// 1931: "one of the most alarming indications is the sudden cessation of noise which almost invariably accompanies the heating of a large bearing."
// A loose bearing knocks because the shaft can move in it. How hot must the shaft get, beside the shell round it, before there is no room left to move?
// Room on the diameter c, steel that grows a = 12 millionths per degree: the shaft fills the bearing when it is c / (a D) hotter. The size drops out if c is a fixed share of D.
// Main bearing: the maker prints 0.7 mm on a shaft of 990 (Marine Installation Manual, Table 4.1, p. 21-21; params/engine.json, main_bearing_support). Assumed: the other two from params/structure.json (0.6 and 0.5 per mille; usual practice 0.5 to 0.8), a stiff shell that stays cool. Run: node analysis/frontier/quiet_1931.mjs
import { json } from '../cycle/lib.mjs';
const e = json('params/engine.json'), c = json('params/structure.json'), a = 12e-6, share = k => c[k + '_share'].value, D = k => e[k].value, out = {}, printed = { main_clear: e.main_bearing_support.value.shaft_drop_mm };
for (const [n, d, k] of [['main bearing', 'main_journal_d', 'main_clear'], ['bottom end', 'crankpin_d', 'pin_clear'], ['crosshead', 'crosshead_pin_d', 'xh_clear']]) { const room = printed[k] ?? share(k) * D(d); out[n] = { shaft_mm: D(d), room_mm: +room.toFixed(2), room_is: printed[k] ? 'published' : 'assumed', gone_when_hotter_by_C: Math.round(room / D(d) / a) }; }
out.usual_practice = { 'room 0.5 per mille': Math.round(5e-4 / a), 'room 0.8 per mille': Math.round(8e-4 / a) };
console.log(JSON.stringify(out, null, 1));
