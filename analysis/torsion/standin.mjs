// Stand-in indicator diagram for testing dynamics without model/cycle.js: polytropic compression, Wiebe-like heat release, blowdown.
import {readParams, kinematics} from '../../model/dynamics.js';
import {readFileSync} from 'node:fs';
export const load = () => { const j = f => JSON.parse(readFileSync(new URL('../../params/' + f, import.meta.url))); return readParams(j('engine.json'), j('dynamics.json')); };
export function standin(P, {load = 1} = {}) {
  const A = Math.PI * P.bore ** 2 / 4, Vc = A * P.stroke / (P.compression_ratio_geom - 1), V = d => Vc + A * kinematics(P, d, 1).x;
  const ps = 101325 + (P.p_scav - 101325) * load, k = 1.36, ke = 1.29, evc = P.exh_close, evo = P.exh_open;
  const run = Q => { const p = new Float64Array(721); let pr = ps, th = []; const f = x => x <= 0 ? 0 : 1 - Math.exp(-5 * (x / 48) ** 1.15), out = {theta: [], p: []};
    for (let i = (evc - 360) * 2; i <= evo * 2; i++) { const a = i / 2, V0 = V(a - .5), V1 = V(a), dq = Q * (f(a - 1) - f(a - 1.5)); if (i > (evc - 360) * 2) pr = pr * (V0 / V1) ** (a > 0 ? ke : k) + (ke - 1) * dq / V1; out.theta.push(a); out.p.push(pr); }
    const pe = pr; for (let a = evo + .5; a < evc; a += .5) { out.theta.push(a); out.p.push(ps * .97 + (pe - ps * .97) * Math.exp(-(a - evo) / 9)); } return out; };
  const work = c => { let w = 0; for (let i = 1; i < c.p.length; i++) w += (c.p[i] + c.p[i - 1]) / 2 * (V(c.theta[i]) - V(c.theta[i - 1])); return w; };
  const goal = P.power_cyl * load / (P.rpm / 60) / .95; let lo = 0, hi = 5e7; for (let i = 0; i < 40; i++) { const m = (lo + hi) / 2; work(run(m)) < goal ? lo = m : hi = m; }
  const c = run((lo + hi) / 2); c.pScav = ps; return c;
}
