// The cylinder pressure of model/cycle.js for the crank train: node analysis/engine/cycles.mjs 1 .75 .5  -> JSON. Speed follows the propeller law.
import {P, cycle} from '../torsion/load.mjs'; import {resample} from '../../model/dynamics.js';
console.log(JSON.stringify(process.argv.slice(2).map(Number).map(load => { const rpm = P.rpm * Math.cbrt(load), c = cycle({load, rpm}); return {load, rpm, pscav: c.pScav, p: Array.from(resample(c), x => Math.round(x))}; })));
