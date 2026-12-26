// Cylinders cut out on a 7S65ME-C, model alone. node analysis/cycle/cutout.mjs [--write | --gap]
// --write: validation/cycle/cutout_model.json.   --gap: what would have to be missing to reach the measured span (a question to the model, not a tuning)
import fs from 'node:fs'; import { engine, simulate, root } from './lib.mjs'; import { scaleEngine, matchEngine, geometry } from '../../model/cycle.js';
// bore, stroke, speed: published figures of the type, handed to us, guide not reachable. bmep and p_max: from memory, assumed. One turbocharger: assumed.
export const S65 = { bore: 0.65, stroke: 2.73, n_cyl: 7, n_turbochargers: 1, rpm: 95, bmep: 20e5, p_max: 165e5 };
export const LOADS = [0.1, 0.25, 0.35, 0.5], CUTS = [1, 2];
export function table(over = {}, param = {}, opt = {}) {
  const P = matchEngine({ ...scaleEngine(engine(), { ...S65, ...over }), ...param }), out = [];
  for (const load of LOADS) {
    const run = nCut => simulate(P, { load, faults: { nCut }, tol: 1e-5, maxCycles: 500, ...opt }).summary, a = run(0);
    for (const n of CUTS) { const b = run(n), r = x => +x.toPrecision(4);
      out.push({ load, cut: n, bsfc0: r(a.bsfc), bsfc_pct: r(100 * (b.bsfc / a.bsfc - 1)), pscav0_bar: r(a.pscav / 1e5), pscav_bar: r((b.pscav - a.pscav) / 1e5), texh0_C: r(a.texh - 273.15), texh_K: r(b.texh - a.texh), texhCyl_K: r(b.texhCyl - a.texhCyl), texhAfter_K: r(b.texhAfterTurbine - a.texhAfterTurbine), tc_rpm_pct: r(100 * (b.tcSpeed / a.tcSpeed - 1)), lambda0: r(a.lambda), lambda: r(b.lambda), pmax_bar: r((b.pmax - a.pmax) / 1e5), fuelPerCycle_pct: r(100 * (b.fuelPerCycle / a.fuelPerCycle - 1)), limited: !!b.fuelLimited, converged: a.converged && b.converged }); }
  }
  return out;
}
if (process.argv[1]?.endsWith('cutout.mjs') && process.argv.includes('--gap')) {
  const P = matchEngine(scaleEngine(engine(), S65)), V = geometry(P).Vs, o = { maxCycles: 300, tol: 1e-4 }, A = {};
  for (const load of LOADS) { A[load] = simulate(P, { load, ...o }).summary; const b = simulate(P, { load, ...o, faults: { nCut: 2 } }).summary, cut = (b.cut.power_kW * 6e4 / b.rpm / V + P.fmep_a + P.fmep_b * b.cut.pmax + P.fmep_c * 2 * S65.stroke * b.rpm / 60) / 1e5; console.log(`${load * 100} %: a cut cylinder's gas work ${cut.toFixed(2)} bar`); }
  const row = f => LOADS.map(load => CUTS.map(k => (100 * (simulate({ ...P, ...f(k) }, { load, ...o, faults: { nCut: k } }).summary.bsfc / A[load].bsfc - 1)).toFixed(1)).join(' / ')).join('    ');
  console.log('fuel per kWh, %, one / two cut, at ' + LOADS.map(l => l * 100 + ' %').join(', ')); console.log('as it stands'.padEnd(30) + row(() => ({})));
  for (const x of [0.5, 1, 1.5, 2]) console.log(`cut cylinder drags +${x} bar`.padEnd(30) + row(k => ({ fmep_a: P.fmep_a + x * 1e5 * k / S65.n_cyl })));
  for (const m of [0.8, 0.45, 0.35]) console.log(`fuel and air mix x ${m}`.padEnd(30) + row(() => ({ mix_c: P.mix_c * m })));
} else if (process.argv[1]?.endsWith('cutout.mjs')) {
  const t = table(); console.table(t);
  if (process.argv.includes('--write')) fs.writeFileSync(root + '/validation/cycle/cutout_model.json', JSON.stringify({ engine: S65, note: 'model only; loads are share of rated power on the propeller law, governor holds the power', rows: t }, null, 1));
}
