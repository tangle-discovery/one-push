// What the page says about itself, read at every build and never typed in:  misses of the calculation (validation/), of the solved flow (flow/), whether the order of taking apart is proven (dense/order), known limits (dense/LIMITS.md).
import fs from 'fs'; import path from 'path'; import { fileURLToPath } from 'url';
const top = path.join(path.dirname(fileURLToPath(import.meta.url)), '../..'), F = f => path.join(top, f), json = f => JSON.parse(fs.readFileSync(F(f), 'utf8')), num = v => Math.abs(v).toLocaleString('en', { maximumFractionDigits: 3 });
const plain = s => s.replace(/`([^`]*)`/g, '$1').replace(/\*\*([^*]*)\*\*/g, '$1').trim(), unit = u => ({ degC: '°C', '-': '', '%': 'percentage points' }[u] ?? u), shown = u => u === '%' ? '%' : unit(u), cap = s => s[0].toUpperCase() + s.slice(1);
const named = q => cap(q.replace(/^BSFC/, 'fuel burnt').replace(/^crown 5 mm.*/, 'temperature of the piston crown, 5 mm below the surface').replace(/ at (\d+) %$/, ' at $1 % load'));

/** predictions outside the limit we chose, worst first, measured in limits; and what validation/CHECKED.md lists besides them */
export function tested() {
  const r = json('validation/cycle/results.json'), P = r.rows.filter(x => x.use === 'prediction'), hits = P.filter(x => x.hit).length; if (P.length !== r.predictions || hits !== r.hits) throw new Error('validation/cycle/results.json does not add up');
  const part = fs.readFileSync(F('validation/CHECKED.md'), 'utf8').split(/^## /m).find(s => s.startsWith('What misses')) ?? '', table = part.split('\n').filter(l => l.startsWith('| ')).slice(1).map(l => l.split('|').slice(1, -1).map(s => plain(s)));
  const miss = P.filter(x => !x.hit).sort((a, b) => Math.abs(b.error) / b.tolerance - Math.abs(a.error) / a.tolerance).map(x => { const t = table.find(t => t[0].includes(`(${x.set})`) && parseFloat(t[1]) === x.model && parseFloat(t[2]) === x.reference), u = shown(x.unit);
    return { what: named(x.quantity), ours: `${num(x.model)} ${u}`.trim(), printed: `${num(x.reference)} ${u}`.trim(), off: `${num(x.error)} ${unit(x.unit)} too ${x.error > 0 ? 'high' : 'low'}`.replace('  ', ' '), allow: `${num(x.tolerance)} ${unit(x.unit)}`.trim(), against: x.set, why: t?.[4] ?? '' }; });
  const more = table.filter(t => !P.some(x => t[0].includes(`(${x.set})`))).map(t => ({ what: cap(t[0]), ours: t[1], printed: t[2], off: t[3], why: t[4] }));
  const sect = h => fs.readFileSync(F('validation/CHECKED.md'), 'utf8').split(/^## /m).find(s => s.startsWith(h)) ?? '', near = sect('What was not fitted').split('\n').filter(l => l.startsWith('| ')).slice(1).map(l => l.split('|').slice(1, -1).map(plain)).map(t => ({ what: cap(t[0]), ours: t[1], printed: t[2], off: t[3] })), fitted = sect('What was fitted').split('\n').filter(l => l.startsWith('- ')).map(l => plain(l.slice(2)));
  return { of: P.length, hits, miss, more, near, fitted };
}
/** the solved flow in one cylinder against the published experiment: nothing while its README says that runs are under way */
export function flow() {
  if (/^RESULTS_PENDING/m.test(fs.readFileSync(F('flow/README.md'), 'utf8'))) return { pending: true };
  const d = F('flow/result'), all = fs.readdirSync(d).filter(f => /\.t50\.json$/.test(f) && !/\.first\./.test(f)).flatMap(f => Object.values(json('flow/result/' + f))).filter(r => r.miss).sort((a, b) => b.cells - a.cells), r = all[0]; if (!r) return { pending: true };
  const list = [['axial', 'Speed of the gas along the cylinder', 'm/s'], ['tangential', 'Speed of the gas round the cylinder', 'm/s'], ['pressure_bar', 'Pressure while the cylinder empties', 'bar']].filter(([k]) => r.miss[k]).map(([k, what, u]) => ({ what, rms: `${r.miss[k].rms.toFixed(2)} ${u}`, worst: `${r.miss[k].worst.toFixed(2)} ${u} at ${r.miss[k].at}° after the top` })); return { cells: r.cells, list };
}
/** proven only when the proof file itself says so, for the whole engine, on named solids. The page needs one plain line and gets it from here */
export function proof(pack) {
  const t = pack?.test?.moves; if (t && pack.moves !== undefined) { const no = pack.moves - pack.passed - pack.blocked; return { proven: false, why: ['one test, not a proof'], short: `This order does not work yet. In one test ${num(pack.passed)} of ${num(pack.moves)} moves passed, and only those are played. The other ${num(pack.moves - pack.passed)}, the piston, the liner and the connecting rod among them, vanish with no way shown.`, line: `This order does not work yet. One test swept the way of every piece against all that still stands. ${num(pack.passed)} of ${num(pack.moves)} moves passed, and only those are played. ${num(pack.blocked)} ran into another piece${no > 0 ? ` and ${num(no)} could not be judged` : ''}, among them the piston, the liner and the connecting rod: those pieces vanish here, with no way shown. A move that passed takes for granted that everything before it is gone, those pieces too. Tools, hands and hoists were not part of the test.` }; }
  const f = ['dense/order/PROOF.json', 'dense/order/proof.json'].find(f => fs.readdirSync(F('dense/order')).includes(path.basename(f))); if (!f) return { proven: false, line: 'This order is not proven: no check of it is finished.' };
  const j = json(f), s = j.summary ?? {}, old = typeof (j.solids ?? s.solids) !== 'object', none = ['blocked', 'share_space_at_rest', 'not_judged', 'tools_without_room', 'hang_in_the_air', 'no_way_out', 'named_twice', 'names_without_piece', 'one_without_reason'], left = none.filter(k => s[k]), unsaid = none.filter(k => s[k] === undefined);
  const why = [old && 'older', s.part && 'a part only', s.not_judged_yet?.length && 'steps not judged', s.order_made_on_other_solids?.length && 'other solids', (s.crane ?? []).length && 'crane', !(s.bad_cases ?? []).length && !old && 'no bad cases', (s.bad_cases ?? []).some(c => !c.caught) && 'a wrong order was not caught', (j.refused ?? []).length && 'refused', (pack?.lost || pack?.far) && 'the order in the page is not of these solids', ...left, ...unsaid].filter(Boolean);
  if (!why.length) return { proven: true, why, line: `A program moved every piece out along its way, and back: nothing stands in the way in any of ${num(s.moves)} moves. It is a proof on this model, not on a ship.` };
  const on = String(j.solids ?? '').match(/made on (\d+) (\w+)/), month = { Dec: 'December', Jan: 'January' }[on?.[2]] ?? on?.[2];
  return { proven: false, why, line: `This order is not proven. ${old ? `The last finished check${on ? `, of ${on[1]} ${month},` : ''} was made on older shapes` : 'The check of it is not finished'}${s.blocked ? `, and it refused ${num(s.blocked)} of ${num(s.moves)} moves` : ''}.` };
}
/** dense/LIMITS.md as it stands: [heading, [lines]] */
export const limits = () => fs.readFileSync(F('dense/LIMITS.md'), 'utf8').split(/^## /m).slice(1).map(s => { const [h, ...l] = s.split('\n'); return [h.trim(), l.filter(x => x.startsWith('- ')).map(x => plain(x.slice(2)))]; }).filter(s => s[1].length);
const bullets = s => s.split(/\n(?=- |\d+\. )|\n\n+/).map(x => plain(x.replace(/^(- |\d+\. )/, '').replace(/\s*\n\s*/g, ' '))).filter(x => x && !x.startsWith('#'));
/** dense/know/WRONG.md: what stood on the page or in the model and was false. null: nobody has made that check yet */
export const wrong = () => fs.existsSync(F('dense/know/WRONG.md')) ? bullets(fs.readFileSync(F('dense/know/WRONG.md'), 'utf8').replace(/^#.*$/gm, '')) : null;
/** validation/recount/recount.json (made by recount.py): what the page said, the same number by another route, how far apart. Largest miss first; the numbers stay those of the day of the recount */
export function recount() {
  if (!fs.existsSync(F('validation/recount/recount.json'))) return null; const { rows } = json('validation/recount/recount.json'); if (!rows?.length) throw new Error('validation/recount/recount.json: no rows');
  return rows.map(r => { if (!Number.isFinite(r.page_value) || !r.page_text || !('other_value' in r)) throw new Error('validation/recount/recount.json: a row needs page_text, page_value and other_value: ' + r.id); return { id: r.id, text: r.page_text, unit: r.unit, ours: r.page_value, again: r.other_value, band: r.other_band, miss: r.miss_percent, how: r.other_route, source: r.source, cause: r.cause ?? '', verdict: r.verdict ?? '' }; }).sort((a, b) => Math.abs(b.miss ?? 1e9) - Math.abs(a.miss ?? 1e9));
}
export const honest = pack => ({ recount: recount(), wrong: wrong(), tested: tested(), flow: flow(), proof: proof(pack), limits: limits() });
if (process.argv[1] === fileURLToPath(import.meta.url)) console.log(JSON.stringify(honest(), null, 1));
