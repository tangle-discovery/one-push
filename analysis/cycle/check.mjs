// Recomputes the headline numbers in seconds; exits 1 when one has drifted.   node analysis/cycle/check.mjs [--update]
import fs from 'node:fs'; import { engine, simulate, root, json } from './lib.mjs'; import { scaleEngine, matchEngine } from '../../model/cycle.js';
const P = matchEngine(engine()), now = {}, put = (k, v, tol) => { now[k] = { value: +v.toPrecision(6), tol }; };
for (const load of [1, 0.75, 0.5, 0.25]) { const s = simulate(P, { load }).summary, a = `${load * 100}% `; put(a + 'bsfc', s.bsfc, 0.5); put(a + 'pmax_bar', s.pmax / 1e5, 1); put(a + 'pcomp_bar', s.pcomp / 1e5, 1); put(a + 'pscav_bar', s.pscav / 1e5, 0.03); put(a + 'texh_K', s.texh, 4); put(a + 'energy_error', s.energyBalance.error, 3e-4); if (!s.converged) put(a + 'converged', 0, 0); }
const v = simulate(P, { load: 0.85, faults: { valveLeak: 1 } }).summary; put('burnt valve pcomp_bar', v.pcomp / 1e5, 1); const c = simulate(P, { load: 0.25, faults: { nCut: 7 } }).summary; put('half cut lambda', c.lambda, 0.05);
const q = simulate(scaleEngine(engine(), { bore: 0.5, stroke: 2, n_cyl: 6, n_turbochargers: 1, rpm: 124, bmep: 19.5e5, p_max: 155e5 }), { load: 1 }).summary; put('50-bore bsfc', q.bsfc, 0.5);
const file = 'validation/cycle/headline.json'; if (process.argv.includes('--update')) { fs.writeFileSync(root + '/' + file, JSON.stringify(now, null, 1)); console.log('headline.json written'); process.exit(0); }
const ref = json(file); let bad = 0; for (const k of new Set([...Object.keys(ref), ...Object.keys(now)])) { const a = now[k]?.value, b = ref[k]?.value; if (!(Math.abs(a - b) <= (ref[k]?.tol ?? 0))) { bad++; console.log(`DRIFT ${k}: ${a} was ${b}`); } }
console.log(bad ? `cycle: ${bad} drifted` : `cycle: ${Object.keys(ref).length} headline numbers unchanged`); process.exit(bad ? 1 : 0);
