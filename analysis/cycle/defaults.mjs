// model/defaults.js: the parameters the three models read, copied from params/ so that model/ runs on its own.
// node analysis/cycle/defaults.mjs --write   writes it.   Without --write: fails if it has drifted from params/, then copies
// model/ to an empty folder and runs its example there, with early Node 20's rules for modules.
import fs from 'node:fs'; import os from 'node:os'; import path from 'node:path'; import { spawnSync } from 'node:child_process';
import { root, json } from './lib.mjs';
const src = ['cycle', 'dynamics', 'wear'].map(f => fs.readFileSync(`${root}/model/${f}.js`, 'utf8')).join('\n'), words = new Set(src.match(/[A-Za-z_]\w*/g));
const table = f => { const t = json(`params/${f}.json`), o = {}; for (const k in t) if (k[0] !== '_' && words.has(k)) { const e = t[k]; o[k] = e && typeof e === 'object' && 'value' in e ? { value: e.value, unit: e.unit, kind: e.kind } : e; } return o; };
const show = (n, t) => `export const ${n} = {\n${Object.keys(t).map(k => `  ${k}: ${JSON.stringify(t[k])},`).join('\n')}\n};\n`;
const text = `// Written by analysis/cycle/defaults.mjs from params/; do not edit. Where each value comes from is said in params/*.json.
// kind: published, measured, computed or assumed.   loadParams(engine, cycle) for cycle.js; readParams(engine, dynamics) for dynamics.js and wear.js.
${show('engine', table('engine'))}${show('cycle', table('cycle'))}${show('dynamics', table('dynamics'))}`;
const file = `${root}/model/defaults.js`;
if (process.argv.includes('--write')) { fs.writeFileSync(file, text); console.log(`model/defaults.js written, ${text.length} bytes`); process.exit(0); }
if (!fs.existsSync(file) || fs.readFileSync(file, 'utf8') !== text) { console.log('model/defaults.js has drifted from params/: run node analysis/cycle/defaults.mjs --write'); process.exit(1); }
const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'alone-'));
try {
  fs.cpSync(`${root}/model`, `${dir}/model`, { recursive: true });
  const old = process.allowedNodeEnvironmentFlags.has('--experimental-detect-module') ? ['--no-experimental-detect-module'] : [];
  const r = spawnSync(process.execPath, [...old, 'model/examples/own-two-stroke.mjs'], { cwd: dir, encoding: 'utf8' });
  if (r.status || !/First signs/.test(r.stdout) || /NOT CONVERGED/.test(r.stdout)) { console.log('model/ does not run on its own:\n' + r.stdout + r.stderr); process.exit(1); }
  console.log('model/ runs on its own and matches params/');
} finally { fs.rmSync(dir, { recursive: true, force: true }); }
