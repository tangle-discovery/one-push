// What compression ratio do the published pressures allow? For each ratio the exhaust valve's closing angle is found that gives the trial sheet's compression pressure over scavenge pressure;
// then every pair is tried on what the sheet and the manual say besides.   node analysis/cycle/compression.mjs   writes validation/cycle/compression.json and .md
import fs from 'node:fs'; import { engine, csv, simulate } from './lib.mjs'; import { matchEngine } from '../../model/cycle.js';
const bar = 1e5, rows = csv('validation/data/rta96c_performance_curves.csv').filter(r => [79, 84, 88, 92, 96, 101].includes(r[0])), hb = csv('validation/data/rta96c_heat_balance.csv').at(-1), out = [];
const E0 = engine(), full = rows.at(-1), want = r => r[3] / (r[4] + 1);                    // sheet: bar in the cylinder over bar absolute in the receiver
const at = (cr, evc, p = {}) => matchEngine({ ...E0, compression_ratio_geom: cr, exh_close: evc, evc_adv: [0, 0, 0], p_max: 138e5, ...p });
const ratio = (Q, r) => { const s = simulate(Q, { load: r[1] / 100 }).summary; return s.pcomp / s.pscav; };
function close(cr, target = want(full), p) { let a = 222, b = 290, x; for (let k = 0; k < 11; k++) { x = (a + b) / 2; ratio(at(cr, x, p), full) > target ? a = x : b = x; } return (a + b) / 2; }      // the later it closes, the less is squeezed
for (const cr of [14, 15, 16, 17, 17.4, E0.compression_ratio_geom, 19, 20, 22, 25.6]) {
  const evc = close(cr), Q = at(cr, evc), e = rows.map(r => 100 * (ratio(Q, r) / want(r) - 1)), F = matchEngine({ ...E0, compression_ratio_geom: cr, exh_close: evc }), s = simulate(F, { load: 1 }).summary, t = simulate({ ...F, T_amb: 318.15, T_cw: 309.15, n_cyl: 12 }, { load: 1 }).summary;
  out.push({ ratio: cr, exh_close_deg: +evc.toFixed(1), sheet_ratio_error_pct: e.map(x => +x.toFixed(1)), bsfc_100: +s.bsfc.toFixed(1), bsfc_50: +simulate(F, { load: .5 }).summary.bsfc.toFixed(1), air_kg_per_kWh: +t.airPerKWh.toFixed(2) }); console.log(JSON.stringify(out.at(-1)));
}
const c0 = E0.compression_ratio_geom, w0 = want(full), lim = { plotted_bar_is_gauge: close(c0, (full[3] + 1) / (full[4] + 1)), reading_1_bar_low: close(c0, (full[3] - 1) / (full[4] + 1)), reading_1_bar_high: close(c0, (full[3] + 1) / (full[4] + 1)), no_wall_heat_scatter_plus_30_pct: close(c0, w0, { wall_h: E0.wall_h * 1.3 }), wall_heat_minus_30_pct: close(c0, w0, { wall_h: E0.wall_h * .7 }) };
const g = r => out.find(o => o.ratio === r).exh_close_deg, slope = (g(19) - g(17)) / 2, doc = { made_by: 'analysis/cycle/compression.mjs', kind: 'computed', published: { bar_compression: full[3], bar_scavenge_gauge: full[4], rpm: full[0], pcomp_over_pscav: +w0.toFixed(2) }, pairs: out, degrees_of_closing_per_unit_of_ratio: +slope.toFixed(2), closing_at_the_models_ratio_if: Object.fromEntries(Object.entries(lim).map(([k, v]) => [k, +v.toFixed(1)])), air_published_kg_per_kWh: +(hb[4] / hb[1]).toFixed(2) };
fs.writeFileSync('validation/cycle/compression.json', JSON.stringify(doc, null, 1)); console.log(doc.published, slope, doc.closing_at_the_models_ratio_if, doc.air_published_kg_per_kWh);
const md = `# What compression ratio do the published pressures allow?

Written by \`node analysis/cycle/compression.mjs\`. The trial sheet (a specimen, RTA96C, 101 rpm) gives ${full[3]} bar of compression over ${(full[4] + 1).toFixed(2)} bar of scavenge air: ${w0.toFixed(1)} to one.

**The pressures fix a pair, not the ratio.** Every ratio from 15 to 22 meets them if the exhaust valve closes at the angle beside it: ${slope.toFixed(1)} degrees for one unit of ratio. The closing angle is not published in any source we opened. The other loads of the sheet and the air flow do not choose either: their errors change by less than what separates the model from the sheet.

| ratio | valve closes, deg | error of the pressure ratio at 47, 56, 64, 73, 83, 97 % load, % | BSFC 100 % | BSFC 50 % | air, kg/kWh |
|--:|--:|---|--:|--:|--:|
${out.map(o => `| ${o.ratio} | ${o.exh_close_deg} | ${o.sheet_ratio_error_pct.join(', ')} | ${o.bsfc_100} | ${o.bsfc_50} | ${o.air_kg_per_kWh} |`).join('\n')}

Uncertainty of the angle for a given ratio: about 1 degree (1 bar of reading, gauge or absolute, 30 % more or less wall heat).

**What we do:** the model takes the ratio of the solids as drawn, ${E0.compression_ratio_geom} (\`params/engine.json\`, the only home of the number), and closes the valve at ${E0.exh_close} degrees. That angle was fitted when the ratio stood at 18.1 and the valve opening was still too large; it was not fitted again, so it may differ a little from the angle beside the ratio in the table. The crown is not moved to please the model. Consumption was not used to choose. **An indicator diagram with the valve lift marked, or a lead wire reading, would settle it.**
`; fs.writeFileSync('validation/cycle/compression.md', md);
