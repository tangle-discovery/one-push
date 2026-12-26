// Does a finer step change a headline? Halves every internal step up to eight times at fixed turbine area and timing.
import { engine, simulate } from './lib.mjs'; import { matchEngine } from '../../model/cycle.js'; import fs from 'node:fs'; import { root } from './lib.mjs';
const P = matchEngine(engine()), rows = [];
const g = { pmax_bar: s => s.pmax / 1e5, pcomp_bar: s => s.pcomp / 1e5, pscav_bar: s => s.pscav / 1e5, texh_K: s => s.texh, bsfc: s => s.bsfc, airflow: s => s.airflow, crown_K: s => s.crownSurfaceT, energy_error: s => s.energyBalance.error };
for (const load of [1, 0.5]) for (const sub of [0.5, 1, 2, 4, 8]) { const s = simulate(P, { load, sub, tol: 1e-6, maxCycles: 400 }).summary, r = { load, sub, fineStepDeg: 0.5 / sub, cycles: s.cycles }; for (const k in g) r[k] = +g[k](s).toPrecision(6); rows.push(r); }
console.table(rows); if (process.argv[2] === '--write') fs.writeFileSync(root + '/validation/cycle/convergence.json', JSON.stringify(rows, null, 1));
