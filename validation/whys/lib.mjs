// Shared by the tests of the WHY sentences. The model is only imported and given other parameters or options; no file of model/, params/ or analysis/ is changed.
import fs from 'node:fs'; import * as C from '../../model/cycle.js'; import * as D from '../../model/dynamics.js';
const j = f => JSON.parse(fs.readFileSync(new URL('../../params/' + f, import.meta.url)));
export const eng = j('engine.json'), cyc = j('cycle.json'), dyn = j('dynamics.json');
/** cycle parameters in SI, matched turbine kept: a change of `over` is a change of the engine, not a new match */
export const base = C.matchEngine(C.loadParams(eng, cyc)); export const params = over => ({ ...base, ...over });
/** the same, but the turbine is chosen again for the changed engine */
export const rematch = over => { const p = C.loadParams(eng, cyc); return C.matchEngine({ ...p, ...over }); };
export const run = (P, o) => { const r = C.simulate(P, o); if (!r.summary.converged) console.log('NOT CONVERGED', JSON.stringify(o)); return r; };
export const Q = D.readParams(eng, dyn); export { C, D };
export const f = (x, n = 3) => +(+x).toPrecision(n);
const out = {}; export const keep = (id, what, numbers) => { out[id] = { what, ...numbers }; console.log('\n' + id + ' ' + what + '\n' + JSON.stringify(numbers, null, 1)); };
export const save = name => fs.writeFileSync(new URL('./' + name, import.meta.url), JSON.stringify(out, null, 1) + '\n');
