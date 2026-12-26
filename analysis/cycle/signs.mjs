// Direction of every sign the maker's fault lists give, against ours. node analysis/cycle/signs.mjs [--write]   writes validation/cycle/signs.md
// Manual: RT-flex50-D Operation Manual, the smaller sister engine. Pages opened: 0820-1 (PDF 243, 244, 247), 0840-1 (PDF 249), 0450-1 (PDF 128).
import fs from 'node:fs'; import { engine, simulate, root } from './lib.mjs';
const P = engine(), G = { // gauge: [name, value, unit, smallest change we call a sign]
  exh: ['exhaust, that cylinder', s => s.texhCyl, 'K', 1], tex: ['exhaust before turbocharger', s => s.texh, 'K', 1], ps: ['scavenge pressure', s => s.pscav / 1e5, 'bar', 0.005], pc: ['compression pressure', s => s.pcomp / 1e5, 'bar', 0.2],
  und: ['piston underside', s => s.TunderPiston, 'K', 1], oil: ['piston cooling oil', s => s.pistonHeat, 'kW', 1], jac: ['jacket water', s => s.jacketHeat, 'kW', 1], air: ['air per fuel (smoke when it falls)', s => s.lambda, '-', 0.01], sur: ['distance from surging', s => 100 * s.surgeMargin, 'points', 0.1] };
const T = [ // [fault, how we model it, options, [[gauge, manual direction, page], ...], note]
  ['piston rings leaking', 'ring 1', { faults: { ring: 1 } }, [['oil', '+', '0840-1'], ['jac', '+', '0840-1'], ['und', '+', '0840-1'], ['pc', '-', '0820-1 p.2 *']]],
  ['exhaust valve leaking', 'valveLeak 1', { faults: { valveLeak: 1 } }, [['exh', '+', '0820-1 p.1'], ['pc', '-', '0820-1 p.2 *']]],
  ['injection nozzles worn, one cylinder', 'nozzleWear 1', { faults: { nozzleWear: 1 } }, [['exh', '+', '0820-1 p.1']], 'direction set from this list'],
  ['injection nozzles worn, all', 'nozzleWear 1, all', { faults: { nozzleWear: 1, scope: 'all' } }, [['tex', '+', '0820-1 p.1']], 'direction set from this list'],
  ['nozzle in poor condition, tip broken', 'injector 1: dribble and coarse spray, same fuel', { faults: { injector: 1 } }, [['exh', '-', '0820-1 p.1']]],
  ['less fuel to one cylinder', 'overFuel -0.1', { faults: { overFuel: -0.1 } }, [['exh', '-', '0820-1 p.1']]],
  ['cylinder fails (no injection)', 'misfire', { faults: { misfire: true } }, [['sur', '-', '0820-1 p.5']]],
  ['fire under the piston', 'scavFire 1', { faults: { scavFire: 1 } }, [['exh', '+', '0450-1, 0820-1 p.1'], ['und', '+', '0450-1'], ['sur', '-', '0450-1']]],
  ['turbocharger fouled', 'fouledTC 1', { faults: { fouledTC: 1 } }, [['ps', '-', '0820-1 p.1'], ['tex', '+', '0820-1 p.1'], ['air', '-', '0820-1 p.2 *'], ['sur', '-', '0820-1 p.5 *']]],
  ['air cooler fouled on the air side', 'fouledCooler 1', { faults: { fouledCooler: 1 } }, [['ps', '-', '0820-1 p.1'], ['tex', '+', '0820-1 p.1'], ['air', '-', '0820-1 p.2 *'], ['sur', '-', '0820-1 p.5 *']]],
  ['hot air at the turbocharger intake', 'ambientT 318 K', { faults: { ambientT: 318 } }, [['ps', '-', '0820-1 p.1'], ['tex', '+', '0820-1 p.1']]],
  ['turbocharger nozzle ring partly choked', 'turbine area -10 %', { par: { turbine_area: 0.9 } }, [['ps', '+', '0820-1 p.1']]],
  ['scavenge ports dirty, all', 'port area -20 %', { par: { scav_cd: 0.8 } }, [['tex', '+', '0820-1 p.1'], ['air', '-', '0820-1 p.2 *']]],
  ['auxiliary blowers off at part load', 'blower off, 25 % load', { blower: false, load: 0.25 }, [['air', '-', '0820-1 p.2 *']]],
];
export function table(loads = [0.85, 0.5]) {
  const M = { ...P }, m1 = simulate(M, { load: 1 }).summary; M.turbine_area = m1.turbineArea; const rows = [];
  const base = {}, at = (load, o = {}) => simulate({ ...M, ...Object.fromEntries(Object.entries(o.par || {}).map(([k, f]) => [k, M[k] * f])) }, { load, faults: o.faults, ...(o.blower === false ? { blower: false } : {}) }).summary;
  for (const [fault, ours, o, list, note] of T) { const ls = o.load ? [o.load] : loads, S = ls.map(l => [base[l] ??= at(l), at(l, o)]);
    for (const [g, dir, page] of list) { const [name, f, unit, eps] = G[g], d = S.map(([a, b]) => f(b) - f(a)), sg = d.map(x => Math.abs(x) < eps ? '0' : x > 0 ? '+' : '-');
      rows.push({ fault, ours, gauge: name, manual: dir, page, unit, change: d.map(x => +x.toPrecision(3)), loads: ls, verdict: note ? 'set' : sg.every(x => x === dir) ? 'agrees' : sg.some(x => x === dir) ? 'in part' : 'DISAGREES', note, ok: S.every(([a, b]) => a.converged && b.converged) }); } }
  return rows;
}
const rows = table(), w = { '+': 'rises', '-': 'falls' }, n = v => rows.filter(r => r.verdict === v).length, star = rows.filter(r => r.page.endsWith('*') && r.verdict === 'agrees').length; console.table(rows.map(({ fault, gauge, manual, change, verdict, ok }) => ({ fault, gauge, manual, change: change.join(' / '), verdict, ok })));
if (process.argv.includes('--write')) { const notes = fs.readFileSync(root + '/analysis/cycle/signs_notes.md', 'utf8');
  fs.writeFileSync(root + '/validation/cycle/signs.md', `# Fault signs, direction by direction\n\nWritten by \`node analysis/cycle/signs.mjs --write\`; do not edit. The manual is the RT-flex50-D Operation Manual, a smaller sister engine; it gives directions, no sizes, "at the same load indication".\nChanges are ours at 85 and 50 % load.\n\n**${n('agrees')} of ${rows.length - n('set')} directions agree, ${n('in part')} in part, ${n('DISAGREES')} disagree.** ${n('set')} more were set from this very list and prove nothing.\n${star} of the ${n('agrees')} carry a star: there the manual names a cause of smoke or surging, not a gauge and a direction, and the gauge is our reading of it.\n\n| fault in the manual | how we model it | gauge | manual | ours | verdict | page |\n|---|---|---|---|--:|---|---|\n${rows.map(r => `| ${r.fault} | ${r.ours} | ${r.gauge} | ${w[r.manual]} | ${r.change.map(x => (x > 0 ? '+' : '') + x).join(' / ')} ${r.unit === '-' ? '' : r.unit} | ${r.verdict === 'DISAGREES' ? '**disagrees**' : r.verdict === 'set' ? 'set from the manual' : r.verdict} | ${r.page} |`).join('\n')}\n\n${notes}`); }
