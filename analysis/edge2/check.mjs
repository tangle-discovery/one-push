// node analysis/edge2/check.mjs : recomputes the headline from the pinned model, tests two laws, and fails if result.json has drifted
import {readFileSync} from 'node:fs'; import * as L from './lib.mjs'; import {headline} from './make_result.mjs';
const R = JSON.parse(readFileSync(new URL('./result.json', import.meta.url))), now = headline(); let bad = 0; const say = (ok, ...a) => { if (!ok) bad++; console.log(ok ? 'ok   ' : 'DRIFT', ...a); };
say(R.model_commit === L.PIN, 'model commit', L.PIN);
for (const [k, v] of Object.entries(R.headline)) say(Math.abs(now[k] - v) <= 2e-3 * Math.abs(v) + 1e-4, k, v, +now[k].toPrecision(5));
L.setNT(120); for (const c of [[], [1], [7, 8]]) { const T = L.shaft(99, L.N - c.length, c), a = L.stress(T), b = L.D.torsion(L.P, {cycleAt: r => L.cycleAt(r, L.N - c.length), runningGearRemoved: c, rpmMin: 99, rpmMax: 99, step: 1}).shaftStress[0]; say(Math.abs(a / b - 1) < 1e-3, 'own shaft solver = torsion(), out:', c.join('-') || 'none', (a / 1e6).toFixed(2), 'MPa'); }
const w = L.W(102), hand = (L.mRec + L.mBig) * L.R * w * w / 1e6, f = L.external(L.engineAt(102, [8])).F1v; say(Math.abs(f / hand - 1) < .015, 'free force by hand', hand.toFixed(3), 'MN, computed', f.toFixed(3));
const pg = JSON.parse(readFileSync(new URL('./page.json', import.meta.url))); say(pg.model_commit === R.model_commit && pg.rows.length === 14 && pg.rows.every(q => q[1] === R.cylinders[q[0]].free_force_MN && q[4] === R.cylinders[q[0]].shaft_over_limit && q[6] === R.cylinders[q[0]].partner.cylinder && q[11] === R.cylinders[q[0]].partner.bridge_same_speed.calmer_in), 'page.json agrees with result.json');
console.log(bad ? 'edge2: DRIFTED' : 'edge2: ok'); process.exit(bad ? 1 : 0);
