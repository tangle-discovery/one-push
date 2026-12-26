// "Water cannot exist as such in an oil-engine cylinder during normal operation", so no acid either (1924). Is that so?
// Dew points from model/cycle.js at the model's own cylinder pressure and gas mixture, against the model's own liner surface, at every height the
// piston has uncovered and every crank angle from 5 degrees after top centre to exhaust opening. Run: node analysis/frontier/water_on_the_wall.mjs
// Assumed: air excess 2.2 in the gas by the wall, 2.7 % sulphur, 1.5 % of it to trioxide. The acid correlation is stretched far beyond its pressure range.
// Band 0 is the top sixteenth of the liner; its swing over the turn is used there, the mean surface temperature below it.
import { engine, simulate } from '../cycle/lib.mjs';
import { acidDewPoint, waterDewPoint } from '../../model/cycle.js';
const C = engine(), out = {}, lam = 2.2, AF = 14.5, H = 0.12, S = 0.027, conv = 0.015, yw = H / 2.016 / ((1 + lam * AF) / 28.9), c0 = x => Math.round(x - 273.15);
for (const load of [1, 0.5, 0.25, 0.1]) {
  const s = simulate(C, { load }), n = s.p.length, at = d => Math.round(d * n / 360) % n, z = s.summary.linerHeights, Tm = s.summary.linerSurfaceT;
  const wall = (i, j) => j === 0 ? s.linerTopT[i] : Tm[j], dews = i => [waterDewPoint(s.p[i] * yw), acidDewPoint(s.p[i], S, lam, AF, H, conv)];
  const row = { liner_top_C: [c0(Math.min(...s.linerTopT)), c0(Math.max(...s.linerTopT))] };
  for (const d of [15, 40, 90]) { const i = at(d), [w, a] = dews(i); row[`deg${d}`] = { p_bar: +(s.p[i] / 1e5).toFixed(1), water_dew_C: c0(w), acid_dew_C: c0(a), liner_top_C: c0(s.linerTopT[i]) }; }
  const best = [1e9, 1e9], where = [null, null], wet = [new Set(), new Set()];
  for (let d = 5; d <= 115; d++) { const i = at(d), D = dews(i); for (let j = 0; j < z.length; j++) { if (z[j] > s.x[i]) continue; const T = wall(i, j); D.forEach((t, k) => { const m = T - t; if (m < 0) wet[k].add(j); if (m < best[k]) { best[k] = m; where[k] = { deg: d, band: j, wall_C: c0(T), dew_C: c0(t) }; } }); } }
  row.closest_to_water = { margin_K: +best[0].toFixed(0), ...where[0], bands_below: wet[0].size }; row.deepest_in_acid = { margin_K: +best[1].toFixed(0), ...where[1], bands_below: wet[1].size, bands: z.length };
  out[load] = row;
}
console.log(JSON.stringify(out, null, 1));
