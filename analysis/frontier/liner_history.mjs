// Three claims about liner wear, put to model/wear.js. The two calibrated constants come from ONE modern point; nothing is tuned here.
//  1955: one man measured 83 liners in nine ships: wear per 1000 h = 10x + 4 thousandths of an inch, x = share of time on boiler oil. Ratio boiler/diesel = 3.5.
//  1953-56: alkaline emulsion oil cut wear by about 70 %.   1949: hold the outlet water hot when running slow.
// Assumed, not found in the papers: sulphur 0.7 % in diesel oil, 3 % in boiler oil; base number 2 for plain oil, 70 for the emulsion.
// The 1955 ships used "detergent cylinder oils" of unstated base number, so the 1955 case is run over a range (by_BN); BN 2 is its worst end.
// The law has a ceiling on corrosion (0.34 mm per 1000 h, params/dynamics.json: assumed) chosen so that BN 2 gives the 1955 boiler-oil figure. by_BN_no_ceiling is the
// same model without it. liner_history_before.json is the first run, from commit b185f01, with an older wall heat and no ceiling: history, not current.
// Run: node analysis/frontier/liner_history.mjs
import { P, cycle } from '../torsion/load.mjs'; import { wear } from '../../model/wear.js';
const r = x => +x.toPrecision(3), w = (pt, o) => { const a = wear(P, pt, o); return { max_mm_per_1000h: r(a.max), rubbing_top: r(a.rubbing[0]), corrosion_max: r(Math.max(...a.corrosion)) }; };
const full = cycle({ load: 0.85 }), slow = cycle({ load: 0.25 }), out = {};
const D = w(full, { BN: 2, sulphur: 0.007 }), B = w(full, { BN: 2, sulphur: 0.03 }), E = w(full, { BN: 70, sulphur: 0.03 });
out.boiler_against_diesel = { load: 0.85, diesel: D, boiler: B, ratio: r(B.max_mm_per_1000h / D.max_mm_per_1000h), measured_1955: { diesel: r(4 * 0.0254), boiler: r(14 * 0.0254), ratio: 3.5 } };
out.boiler_against_diesel.by_BN = [2, 5, 10, 20, 30].map(BN => ({ BN, diesel: w(full, { BN, sulphur: 0.007 }).max_mm_per_1000h, boiler: w(full, { BN, sulphur: 0.03 }).max_mm_per_1000h }));
const free = { ...P, wear_corrosion_limit: 1e9 }, wf = o => r(wear(free, full, o).max);
out.boiler_against_diesel.by_BN_no_ceiling = [2, 5, 10, 20, 30].map(BN => ({ BN, diesel: wf({ BN, sulphur: 0.007 }), boiler: wf({ BN, sulphur: 0.03 }) }));
out.alkaline_oil = { load: 0.85, plain: B, alkaline: E, cut: r(1 - E.max_mm_per_1000h / B.max_mm_per_1000h), claimed_1956: 0.7 };
out.so3_and_BN_spread = [0.005, 0.007, 0.01].flatMap(sd => [1, 2, 5, 10].map(BN => ({ diesel_sulphur: sd, BN, ratio: r(wear(P, full, { BN, sulphur: 0.03 }).max / wear(P, full, { BN, sulphur: sd }).max) })));
out.hot_water_when_slow = { load: 0.25, by_liner_shift_K: [0, 10, 20, 30, 40].map(dTliner => ({ dTliner, ...w(slow, { dTliner, sulphur: 0.03, BN: 70 }), plain_oil: w(slow, { dTliner, sulphur: 0.03, BN: 2 }).max_mm_per_1000h })) };
console.log(JSON.stringify(out, null, 1));
