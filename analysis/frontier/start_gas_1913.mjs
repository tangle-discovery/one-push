// 1913 to 1936: when the starting air is gone, what else will turn a diesel engine? Oxygen kills. Carbon dioxide from a bottle, or from the fire extinguisher, works.
// (1) Why oxygen needs no flame: let gas at pressure p suddenly into a closed pipe and it squeezes the gas already there, from 1 bar to p, with no time to lose heat. How hot does that gas get?
// (2) 1919: when the carbonic acid bottle has fallen from 750 to 300 lb per sq in, pour hot water on it and it comes back. Liquid boiling in a bottle has one pressure for each temperature, so the gauge is a thermometer.
// (3) 1936: 50 lb of it let into a tank of 28 by 88 inches gave 175 lb per sq in. Does that add up?
// (4) Would a fire bottle turn our engine? Fill each of the fourteen cylinders once a turn from 5 to 105 degrees after top centre, to 10 bar.
// Assumed: ideal gas in (1), heat capacity rising with temperature; 120 bar for a bottle; gas at 20 C to begin with; 10 bar and the valve angles in (4). Run: node analysis/frontier/start_gas_1913.mjs
import { engine } from '../cycle/lib.mjs'; import { geometry } from '../../model/cycle.js';
const G = geometry(engine());
const cp = { oxygen: T => 29.4 + 7.4e-3 * (T - 300) - 1.3e-6 * (T - 300) ** 2 + 1.0 * Math.min(1, Math.max(0, (T - 350) / 300)), air: T => 29.1 + 5.2e-3 * Math.max(0, T - 350) };   // J/mol K, fitted by eye to the usual tables: oxygen 29.4 at 300 K, 32.1 at 600, 34.9 at 1000; air 29.1, 30.4, 33.0
function squeeze(gas, bar) { let T = 293.15; const n = 20000, dl = Math.log(bar / 1.013) / n; for (let i = 0; i < n; i++) T *= Math.exp(8.314 / cp[gas](T) * dl); return Math.round(T - 273.15); }
const psat = T => { const Tc = 304.1282, t = 1 - T / Tc; return 73.773 * Math.exp(Tc / T * (-7.0602087 * t + 1.9391218 * t ** 1.5 - 1.6463597 * t ** 2 - 3.2995634 * t ** 4)); };   // bar; Span and Wagner's vapour-pressure curve for carbon dioxide
const boils = bar => { let a = 217, b = 304; for (let i = 0; i < 60; i++) { const m = (a + b) / 2; psat(m) < bar ? a = m : b = m; } return +(a - 273.15).toFixed(1); };
const psi = 0.0689476, V = Math.PI / 4 * (28 * 0.0254) ** 2 * 88 * 0.0254, m = 50 * 0.45359, Tg = 293.15, v = V / (m / 0.04401), B = -128e-6;                 // second virial coefficient of carbon dioxide near 20 C, m3/mol
const p = 8.314 * Tg / v * (1 + B / v) / 1e5, out = {
  trapped_gas_C: Object.fromEntries([30, 120].map(b => [b + ' bar', { oxygen: squeeze('oxygen', b), air: squeeze('air', b) }])),
  bottle_1919: { full_750_psi_C: boils(750 * psi), fallen_300_psi_C: boils(300 * psi) },
  tank_1936: { volume_m3: +V.toFixed(3), gas_kg: +m.toFixed(1), worked_out_psi_if_tank_was_empty: Math.round(p / psi - 14.7), worked_out_psi_if_it_held_plain_air: Math.round(p / psi), written_psi: 175 },
  our_engine: { cylinder_at_105_deg_m3: +G.V(105).toFixed(2), kg_for_one_turn_at_10_bar: Math.round(14 * 10e5 * G.V(105) / (188.9 * Tg)) } };
console.log(JSON.stringify(out, null, 1));
