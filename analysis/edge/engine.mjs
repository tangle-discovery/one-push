// Loads the pinned cycle model from git and adds two hooks it does not have:
//  - the gas-side heat transfer coefficient trace, - the traces of each cylinder group.
// The hooks are text patches that throw if the source no longer matches.
import { execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import path from 'node:path';
export const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../..');
const git = (...a) => execFileSync('git', ['-C', ROOT, ...a], { encoding: 'utf8', maxBuffer: 1e8 });
const once = (s, a, b) => { if (s.split(a).length !== 2) throw new Error('edge: cycle.js changed, hook not found: ' + a); return s.replace(a, () => b); };
export async function loadEngine(hash) {
  let s = git('show', hash + ':model/cycle.js');
  s = once(s, 'return Object.assign(out, { mass: tr.m,', 'return Object.assign(out, { cls, mass: tr.m,');
  s = once(s, "'qCv', 'm'];", "'qCv', 'm', 'hc'];");
  s = once(s, 'const fc = hc * (Tm - Tcr)', 'tr.hc[io] = hc; const fc = hc * (Tm - Tcr)');
  const mod = await import('data:text/javascript;base64,' + Buffer.from(s).toString('base64'));
  const js = f => JSON.parse(git('show', `${hash}:params/${f}`));
  return { ...mod, P: mod.loadParams(js('engine.json'), js('cycle.json')) };
}
