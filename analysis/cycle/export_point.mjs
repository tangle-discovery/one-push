// Writes the boundary conditions and the answer of model/cycle.js at one load, for second_code.py.
import { engine, simulate, root } from './lib.mjs'; import { matchEngine, geometry } from '../../model/cycle.js'; import fs from 'node:fs';
const load = +(process.argv[2] || 1), P = matchEngine(engine()), r = simulate(P, { load, stepDeg: 0.5, sub: 2, tol: 1e-6, maxCycles: 300 }), s = r.summary;
const { linerHeights, acid, ...rest } = s;
fs.writeFileSync(root + `/validation/cycle/point_${Math.round(load * 100)}.json`, JSON.stringify({ params: P, summary: rest, xPort: geometry(P).xPort,
  trace: { theta: [...r.theta].filter((_, i) => i % 4 === 0), p: [...r.p].filter((_, i) => i % 4 === 0).map(v => Math.round(v)), T: [...r.T].filter((_, i) => i % 4 === 0).map(v => +v.toFixed(1)) } }));
