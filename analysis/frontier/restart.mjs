// December 2004: a six-cylinder ship took one cylinder out in a gale and could not start the engine on the other five. Next day four of them were found with cracked piston rings.
// Two questions for a model. (1) With one cylinder out, can the shaft stop where no piston can take starting air? Six cylinders against our fourteen.
// (2) Turning on air alone, how hot does the air at the top of the stroke get when the rings leak? Fuel lights itself only if that air is hot enough.
// Our cylinder stands in for hers, which we do not have. Assumed: air valve open 5 to 105 degrees after top centre, walls 60 C, scavenge at the open air's pressure. Run: node analysis/frontier/restart.mjs
import { engine } from '../cycle/lib.mjs'; import { geometry } from '../../model/cycle.js'; import { P as D } from '../torsion/load.mjs';
const P = engine(), G = geometry(P), R = 287, from = 5, to = 105, order14 = D.firing_order ?? null;
const dead = (n, out) => { let k = 0; for (let a = 0; a < 3600; a++) { let ok = false; for (let i = 0; i < n; i++) if (!out.includes(i)) { const t = ((a / 10 + i * 360 / n) % 360); if (t >= from && t <= to) ok = true; } k += !ok; } return +(k / 36).toFixed(1); };
function squeeze(rpm, times) {                                               // air alone, exhaust valve shut to top centre; ring leak as an orifice into open air; heat to the walls by Woschni's form
  const w = rpm * 6, A = P.leak_area + times * Math.PI * P.bore * P.ring_stuck_gap, p0 = 1.013e5, Tw = 333, T0 = 318, cm = 2 * P.stroke * rpm / 60, h = 0.05; let V = G.V(P.exh_close), T = T0, m = p0 * V / (R * T), m0 = m, p = p0;
  for (let th = P.exh_close; th < 360; th += h) {
    const dt = h / w, cv = 700 + 0.11 * Math.max(T - 300, 0), g = 1 + R / cv, V2 = G.V(Math.min(th + h, 360)), pr = Math.max(p0 / p, (2 / (g + 1)) ** (g / (g - 1)));
    const dm = p > p0 ? 0.8 * A * p / Math.sqrt(R * T) * Math.sqrt(Math.max(2 * g / (g - 1) * (pr ** (2 / g) - pr ** ((g + 1) / g)), 0)) * dt : 0;
    const hc = 130 * P.bore ** -0.2 * (p / 1e5) ** 0.8 * T ** -0.53 * (2.28 * cm) ** 0.8, S = 2 * G.A + Math.PI * P.bore * V / G.A, Q = hc * S * (T - Tw) * dt;
    T += (-p * (V2 - V) - Q - dm * R * T) / (m * cv); m -= dm; V = V2; p = m * R * T / V;
  }
  return { rpm, ring_gap: times ? times + ' x our stuck pack' : 'sound rings', air_kept_percent: Math.round(100 * m / m0), top_of_stroke_C: Math.round(T - 273), top_of_stroke_bar: +(p / 1e5).toFixed(0) };
}
const out = { stop_positions_with_no_starting_air_percent: { 'six cylinders, all': dead(6, []), 'six, one out': dead(6, [2]), 'six, two next to each other out': dead(6, [2, 3]), 'fourteen, one out': dead(14, [0]), 'fourteen, three in a row out': dead(14, [0, 1, 2]) }, compression: [] };
for (const rpm of [15, 25]) for (const t of [0, 1, 3, 10]) out.compression.push(squeeze(rpm, t));
console.log(JSON.stringify(out, null, 1));
