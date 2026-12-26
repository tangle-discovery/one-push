// Parameters and the computed cycle (model/cycle.js) for the dynamics checks.
import {readFileSync} from 'node:fs'; import {readParams} from '../../model/dynamics.js'; import {simulate, loadParams} from '../../model/cycle.js';
const j = f => JSON.parse(readFileSync(new URL('../../params/' + f, import.meta.url)));
export const P = readParams(j('engine.json'), j('dynamics.json')), C = loadParams(j('engine.json'), j('cycle.json'));
export const cycle = (opt = {load: 1}) => { const s = simulate(C, opt); return Object.assign(s, {pScav: s.summary.pscav}); };
