// 1926: "the rate of fuel consumption was not exactly the same watch after watch as indicated in the log book, and ... the watch engineers were faking figures". How did he know, before he laid his trap?
// Ask our engine how steady the fuel of a four-hour watch can be: change the speed by half a turn a minute (propeller law, power as the cube of speed), or the air that reaches the cylinders by 5 degrees, and see how far the tonnes move.
// And how much went missing in his hour? Assumed: 75 per cent load, 171 g/kWh corrected by the model. Run: node analysis/frontier/smooth_log_1926.mjs
import { engine, simulate } from '../cycle/lib.mjs';
const P = engine(), full = 14 * 5125, watch = (load, over = {}) => { const r = simulate(P, { load, faults: over }); const s = r.summary; return { s, t: 4 * full * load * s.bsfc / 1e6 }; };
const base = watch(.75), n = P.rpm * .75 ** (1 / 3), up = watch(.75 * ((n + .5) / n) ** 3), warm = watch(.75, { ambientT: P.T_amb + 5 });
const pc = x => +((x / base.t - 1) * 100).toFixed(2), out = { speed_rpm: +n.toFixed(1), bsfc: +base.s.bsfc.toFixed(1), tonnes_in_a_watch: +base.t.toFixed(1), half_a_turn_a_minute_more_percent: pc(up.t), hour_on_the_other_tank_tonnes: +(base.t / 4).toFixed(1), air_five_degrees_warmer_percent: pc(warm.t) };
console.log(JSON.stringify(out, null, 1));
