// node analysis/edge/check.mjs : recomputes the headline from the pinned cycle model and fails if it has drifted from result.json
import fs from 'node:fs';
import { headline } from './make_result.mjs';
import { ROOT, HASH, evaluate, base } from './study.mjs';
const stored = JSON.parse(fs.readFileSync(ROOT + '/analysis/edge/result.json')), now = headline(); let bad = stored.cycle_commit !== HASH ? 1 : 0;
const tol = { pdew25_C: 1, acid25_mg_rev: 0.05, acid_per_kWh_25_over_100: 0.03, cut7_lambda: 0.02, tc1_g_kWh: 0.2, field_ratio: 0.2 };
for (const k in stored.headline) { const ok = Math.abs(now[k] - stored.headline[k]) <= (tol[k] ?? 1); if (!ok) bad++; console.log(ok ? 'ok   ' : 'DRIFT', k, stored.headline[k], now[k]); }
// the third correction: steep liner and measured pressure slope together, at the centre
{ const o = { ...base, cycleWall: true, convP: 2.04 }, a = evaluate({ load: .25 }, o), r = evaluate({ load: .25, nCut: 7 }, { ...o, pmaxRef: a.s.summary.pmax }), t = [100 * (r.firing / a.firing - 1), 100 * (r.acid * a.kW / r.kW / a.acid - 1)];
  const ok = Math.abs(t[0] - 168) < 1.5 && Math.abs(t[1] - 37) < 1.5; if (!ok) bad++; console.log(ok ? 'ok   ' : 'DRIFT', 'together_firing_engine_pct', '168 37', t.map(x => x.toFixed(1)).join(' ')); }
console.log(bad ? 'edge: DRIFTED' : 'edge: ok, cycle model ' + HASH); process.exit(bad ? 1 : 0);
