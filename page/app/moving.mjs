// Does the pack carry every group that dense/motion.js moves, with the numbers of today's dense/motion.json? A list of faults, empty when all is well. build.mjs and test/data.mjs stop on any: a pump, a needle or a spring without its group would stand still, or move wrongly, and nobody would be told.
import fs from 'fs'; import path from 'path'; import { fileURLToPath } from 'url'; const D = path.join(path.dirname(fileURLToPath(import.meta.url)), '../../dense');
export async function moving(H, json = JSON.parse(fs.readFileSync(path.join(D, 'motion.json'), 'utf8'))) {
  const { createMotion } = await import('../../dense/motion.js'), bad = [], own = H.motion, now = json.numbers; if (!own) return ['the pack has no motion numbers'];
  // the shape of the numbers, and the gearing, are those of today; lengths may differ a little: the pack measures them on its own solids
  const shape = (a, b, at) => { if (b && typeof b === 'object') { const x = Object.keys(a ?? {}), y = Object.keys(b); for (const k of y) x.includes(k) ? shape(a[k], b[k], `${at}.${k}`) : bad.push(`number ${at}.${k} is not in the pack`); for (const k of x) if (!y.includes(k) && `${at}.${k}` !== 'motion.cyl_true') bad.push(`number ${at}.${k} is no longer in dense/motion.json`); } else if (/\.teeth\.|\.ratio$/.test(at) && Math.abs(a - b) > 1e-3 * Math.abs(b)) bad.push(`${at} is ${a} in the pack and ${b} in dense/motion.json`); };
  shape(own, now, 'motion'); if (bad.length) return bad;
  const M = createMotion({ numbers: own, kinds: {} }), has = new Set(H.groups.map(([g, c]) => `${g} ${c}`)), any = new Set(H.groups.map(g => g[0]));
  for (const g of M.moving) if (!M.perCylinder(g)) { if (!any.has(g)) bad.push(`moving group ${g} has no piece`); } else { const none = own.cyl_y.map((_, i) => i + 1).filter(c => !has.has(`${g} ${c}`)); if (none.length) bad.push(`moving group ${g} has no piece at place ${none.join(', ')}`); }
  for (const g of any) if (g !== 'still' && !M.moving.includes(g)) bad.push(`group ${g} of the pack is unknown to dense/motion.js`);
  for (const [g, c] of H.groups) if (any.has(g) && (g === 'still' || M.moving.includes(g))) for (const d of [0, 1, 90, 200, 311]) if (![...M.pose(g, c || 1, d)].every(Number.isFinite)) { bad.push(`group ${g} at place ${c} has no position at ${d} degrees`); break; }
  return bad;
}
