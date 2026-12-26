import fs from 'node:fs'; import { fileURLToPath } from 'node:url'; import path from 'node:path';
import { loadParams, simulate } from '../../model/cycle.js';
export const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../..');
export const json = f => JSON.parse(fs.readFileSync(path.join(root, f), 'utf8'));
export const engine = (...over) => loadParams(json('params/engine.json'), json('params/cycle.json'), ...over);
export const csv = f => fs.readFileSync(path.join(root, f), 'utf8').split('\n').filter(l => /^\d/.test(l)).map(l => l.split(',').map(v => v === '' ? NaN : +v));
export { simulate };
