// 1917: "The outlet discharge from piston may feel quite cool, which is a sure sign that something is wrong." The pipe goes cold because the piston is burning.
// Ask our piston: with its cooling oil stopped at full load, how fast does the crown heat up while the pipe on the way out goes cold?
// One lump: the published 1420 kg piston head, heated by the cycle's own crown heat, which falls as the metal warms towards the temperature it would hold uncooled.
// The lump is a mean; the gas side is hotter and gets there sooner. Run: node analysis/frontier/cold_pipe.mjs
import { engine, simulate, json } from '../cycle/lib.mjs';
const m = json('params/engine.json').piston.value.head_mass_kg, c = 490, E = engine(), out = [];
for (const load of [1, 0.5]) {
  const a = simulate(E, { load }).summary, b = simulate({ ...E, R_crown: E.R_crown * 1.3 }, { load }).summary;   // a slightly worse-cooled crown shows how the gas heat falls as the metal warms
  const T0 = (a.crownSurfaceT + E.T_cool_crown) / 2, Q = a.pistonHeat * 1e3, Tinf = a.crownSurfaceT + a.pistonHeat * (b.crownSurfaceT - a.crownSurfaceT) / (a.pistonHeat - b.pistonHeat), tau = m * c * (Tinf - T0) / Q, at = T => -tau * Math.log((Tinf - T) / (Tinf - T0)) / 60;
  out.push({ load, crown_heat_kW: Math.round(Q / 1e3), gas_side_now_C: Math.round(a.crownSurfaceT - 273), mean_metal_now_C: Math.round(T0 - 273), uncooled_it_would_settle_at_C: Math.round(Tinf - 273), first_minute_K: +((Tinf - T0) * (1 - Math.exp(-60 / tau))).toFixed(0), minutes_until_mean_metal_is_300C: +at(573).toFixed(1), minutes_until_mean_metal_is_450C: Tinf > 723 ? +at(723).toFixed(1) : null });
}
console.log(JSON.stringify(out, null, 1));
