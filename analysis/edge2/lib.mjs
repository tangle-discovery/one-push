// One or more cylinders without their running gear. Uses model/dynamics.js and model/cycle.js as they stood at the pinned commit.
import {execFileSync} from 'node:child_process'; import {readFileSync} from 'node:fs'; import {fileURLToPath} from 'node:url'; import path from 'node:path';
const HERE = path.dirname(fileURLToPath(import.meta.url)), ROOT = path.resolve(HERE, '../..');
export const PIN = globalThis.EDGE_PIN ?? JSON.parse(readFileSync(path.join(HERE, 'pin.json'))).commit;   // edge3 uses the same shaft sums at its own commit
const git = f => execFileSync('git', ['-C', ROOT, 'show', PIN + ':' + f], {encoding: 'utf8', maxBuffer: 1e8});
const load = f => import('data:text/javascript;base64,' + Buffer.from(git(f)).toString('base64')), js = f => JSON.parse(git('params/' + f));
export const D = await load('model/dynamics.js'), C = await load('model/cycle.js');
export const P = D.readParams(js('engine.json'), js('dynamics.json'));
const PC0 = C.loadParams(js('engine.json'), js('cycle.json')), PC = C.matchEngine(PC0) ?? PC0;   // turbine area matched on the whole engine
export const N = P.n_cyl, R = P.stroke / 2, NMAX = P.rpm, y = D.positions(P), phi = D.phases(P), W = rpm => rpm * Math.PI / 30, mag = D.mag;
export const mRec = P.m_reciprocating, mBig = (P.conrod?.mass_kg ?? 7900) * P.conrod_rot_fraction, mPiston = P.piston.assembly_mass_kg + P.piston.ring_set_kg;
export const KMAX = 28;
/** Fuel per stroke each of nf cylinders needs to drive the propeller at this speed, in units of the healthy full-load value (mean effective pressure). */
export const share = (rpm, nf) => N / nf * (rpm / NMAX) ** 2;
/** Highest speed at which nf cylinders carry the propeller with rated fuel per stroke. */
export const ratedSpeed = nf => NMAX * Math.sqrt(nf / N);

// ---- cycles: nf firing cylinders on the turbochargers of fourteen, along the propeller curve. A cylinder without gear passes no air (its valve stays shut).
const cache = new Map();
export function cycleGrid(rpm, nf) { const key = nf + '@' + rpm; if (!cache.has(key)) { const s = C.simulate({...PC, n_cyl: nf}, {load: N / nf * (rpm / NMAX) ** 3, rpm}); s.pScav = s.summary.pscav; cache.set(key, s); } return cache.get(key); }
const STEP = 3, G0 = 39;
/** Cycle at any speed: linear between grid speeds 39, 42, ... 108. */
export function cycleAt(rpm, nf) {
  const a = G0 + STEP * Math.min(Math.floor((rpm - G0) / STEP), 22), f = (rpm - a) / STEP, A = cycleGrid(a, nf); if (f < 1e-9) return A;
  const B = cycleGrid(a + STEP, nf), pa = D.resample(A), pb = D.resample(B), mix = (u, v) => u + (v - u) * f;
  const S = {...A.summary, pscav: mix(A.summary.pscav, B.summary.pscav), evo: mix(A.summary.evo, B.summary.evo), evc: mix(A.summary.evc, B.summary.evc)};
  return {theta: Array.from({length: 360}, (_, i) => i), p: Float64Array.from(pa, (v, i) => mix(v, pb[i])), V: A.V, Vc: A.Vc, summary: S, pScav: S.pscav};
}

// ---- forces and moments: the engine() of the model, plus point masses that may be hung on, or missing from, single crankpins
export const engineAt = (rpm, out = [], nf = N - out.length) => D.engine(P, cycleAt(rpm, nf), {rpm, runningGearRemoved: out});
const A1 = (() => { const a = new Float64Array(360); for (let i = 0; i < 360; i++) a[i] = D.kinematics(P, i, 60 / (2 * Math.PI)).a / R; return D.harmonics(a, 8); })();   // piston acceleration / (r w^2), per order
/** Same engine with rotating masses mb[cyl] (kg) hung on the crankpins and with extra reciprocating mass mr[cyl] (kg, negative = taken out). */
export function withMasses(E, {mb = {}, mr = {}}) {
  const w = W(E.rpm), c = R * w * w, h = {...E.harm}, add = (nm, k, z) => { h[nm] = h[nm] === E.harm[nm] ? h[nm].map(v => v.slice()) : h[nm]; h[nm][k][0] += z[0]; h[nm][k][1] += z[1]; };
  const rot = (k, j) => { const t = k * phi[j] * Math.PI / 180; return [Math.cos(t), -Math.sin(t)]; }, mul = (a, b) => [a[0] * b[0] - a[1] * b[1], a[0] * b[1] + a[1] * b[0]];
  for (const [id, m] of Object.entries(mb)) { const j = id - 1, u = rot(1, j), v = [m * c * u[0], m * c * u[1]], q = mul(v, [0, -1]); add('Fv', 1, v); add('Mv', 1, v.map(x => x * y[j])); add('Fh', 1, q); add('Mh', 1, q.map(x => x * y[j])); }
  for (const [id, m] of Object.entries(mr)) { const j = id - 1; for (let k = 1; k <= 8; k++) { const v = mul(rot(k, j), A1[k]).map(x => x * m * c); add('Fv', k, v); add('Mv', k, v.map(x => x * y[j])); } }
  return {...E, harm: h};
}
/** One cylinder has lost only piston and rod; its crosshead and connecting rod keep walking (the usual case in the manual). ballast: kg bolted to the crosshead instead. */
export function pistonOut(rpm, id, ballast = 0) {
  const E0 = engineAt(rpm, [id], N - 1), m = mRec - mPiston + ballast, f = D.forces({...P, m_reciprocating: m}, null, undefined, {rpm, p: new Float64Array(360).fill(101325), pScav: 101325}), j = id - 1, s = y[j] / E0.halfLength;
  const hg = D.harmonics(f.guide, 42), hh = D.harmonics(f.guide.map((g, i) => -g * f.zCrosshead[i]), 42), E = withMasses(E0, {mr: {[id]: m}, mb: {[id]: mBig}}), h = E.harm;
  const put = (nm, a, g) => { h[nm] = h[nm].map((z, k) => { const t = k * phi[j] * Math.PI / 180, c = Math.cos(t), q = -Math.sin(t), v = a[k]; return [z[0] + g * (v[0] * c - v[1] * q), z[1] + g * (v[0] * q + v[1] * c)]; }); };
  put('H', hh, 1); put('X', hg, y[j]); put('X2', hh, 1.5 * s * s - .5); return E;
}
/** The numbers a naval architect asks for, in MN and MN m. */
export const external = E => { const h = E.harm, f = x => mag(x) / 1e6; return {F1v: f(h.Fv[1]), F1h: f(h.Fh[1]), F2v: f(h.Fv[2]), M1v: f(h.Mv[1]), M1h: f(h.Mh[1]), M2v: f(h.Mv[2]), H1: f(h.H[1]), H2: f(h.H[2]), H3: f(h.H[3])}; };

// ---- torsion, written again here so that every cylinder may have its own fuel. Same lumped line, damping and summing rule as torsion().
const add = (a, b) => [a[0] + b[0], a[1] + b[1]], sub = (a, b) => [a[0] - b[0], a[1] - b[1]], mul = (a, b) => [a[0] * b[0] - a[1] * b[1], a[0] * b[1] + a[1] * b[0]], div = (a, b) => { const d = b[0] * b[0] + b[1] * b[1]; return [(a[0] * b[0] + a[1] * b[1]) / d, (a[1] * b[0] - a[0] * b[1]) / d]; };
let NT = 180; export const setNT = n => { NT = n; };
const TQ = new Map();
/** Torque harmonics of one firing and one unfuelled cylinder. */
export function torques(rpm, nf) { const key = nf + '@' + rpm; if (!TQ.has(key)) { const c = cycleAt(rpm, nf), h = p => D.harmonics(D.forces(P, null, undefined, {rpm, p, pScav: c.pScav}).torque, KMAX); TQ.set(key, [h(D.resample(c)), h(D.motored(P, c))]); } return TQ.get(key); }
/** Transfer: for every order and cylinder, twist torque (N m, complex) in the worst shaft piece per unit cylinder torque. Q: parameter object. */
export function shaft(rpm, nf, out = [], Q = P, opt = {}) {
  const S = D.shaftLine(Q, {runningGearRemoved: out}), n = S.J.length, w0 = W(rpm), w1 = opt.w1 ?? D.eigenChain(S.J, S.k).find(m => m.cpm > 1).omega;
  if (opt.dJ) for (const [id, v] of Object.entries(opt.dJ)) S.J[id] += v;
  const Qn = Q.power_cyl * N / W(NMAX) * (rpm / NMAX) ** 2;
  const [hf, hd] = torques(rpm, nf);
  const gone = new Set(out), rows = [];
  for (let k = 1; k <= KMAX; k++) {
    const w = k * w0, d = S.J.map((J, i) => [-w * w * J, w * (i >= 1 && i <= N ? Q.cyl_damping * J * w1 * 2 : i === S.prop ? Q.propeller_damping_archer * Qn / w0 : 0)]), e = [], eta = 2 * Q.crank_damping_ratio;
    S.k.forEach((q, i) => { const z = [q, q * eta]; d[i] = add(d[i], z); d[i + 1] = add(d[i + 1], z); e.push([-z[0], -z[1]]); });
    // both sweeps of the tridiagonal elimination give the twist anywhere for a torque anywhere: solve once per right-hand side set
    const m = [], dd = d.map(z => z.slice()); for (let i = 1; i < n; i++) { m[i] = div(e[i - 1], dd[i - 1]); dd[i] = sub(dd[i], mul(m[i], e[i - 1])); }
    const solve = b => { b = b.map(z => z.slice()); for (let i = 1; i < n; i++) b[i] = sub(b[i], mul(m[i], b[i - 1])); const x = new Array(n); x[n - 1] = div(b[n - 1], dd[n - 1]); for (let i = n - 2; i >= 0; i--) x[i] = div(sub(b[i], mul(e[i], x[i + 1])), dd[i]); return x; };
    const unit = [], tq = x => { const o = []; for (let i = S.fly; i < S.prop; i++) o.push(sub(x[i], x[i + 1]).map(v => v * S.k[i])); return o; };
    for (let j = 0; j < N; j++) { if (gone.has(j + 1)) { unit.push(null); continue; } const b = S.J.map(() => [0, 0]); b[1 + j] = [1, 0]; unit.push(tq(solve(b))); }
    let pr = null; if (k === Q.propeller_blades) { const b = S.J.map(() => [0, 0]); b[S.prop] = [Q.propeller_torque_ripple * Qn, 0]; pr = tq(solve(b)); }
    rows.push({k, unit, pr, hf: hf[k], hd: hd[k]});
  }
  return {rpm, S, rows, limit: D.permissible(S.ds, Q.shaft_uts, rpm / NMAX), Z: S.Zshaft};
}
/** Shaft stress amplitude (Pa). fuel: per-cylinder factors on the fuel part; own: cylinder id -> its own torque harmonics. */
export function stress(T, {fuel = {}, own = {}} = {}, detail) {
  const sh = new Float64Array(NT), per = [0];
  for (const r of T.rows) {
    const np = (r.unit.find(Boolean)).length, z = Array.from({length: np}, () => [0, 0]);
    r.unit.forEach((u, j) => { if (!u) return; const f = fuel[j + 1] ?? 1, h = own[j + 1] ? own[j + 1][r.k] : [r.hd[0] + (r.hf[0] - r.hd[0]) * f, r.hd[1] + (r.hf[1] - r.hd[1]) * f], t = -r.k * phi[j] * Math.PI / 180, q = mul(h, [Math.cos(t), Math.sin(t)]); for (let i = 0; i < np; i++) z[i] = add(z[i], mul(q, u[i])); });
    if (r.pr) for (let i = 0; i < np; i++) z[i] = add(z[i], r.pr[i]);
    let b = z[0]; for (const v of z) if (mag(v) > mag(b)) b = v; per.push(mag(b) / T.Z);
    for (let a = 0; a < NT; a++) { const t = 2 * Math.PI * r.k * a / NT; sh[a] += b[0] * Math.cos(t) - b[1] * Math.sin(t); }
  }
  const s = (Math.max(...sh) - Math.min(...sh)) / 2 / T.Z; return detail ? {stress: s, per, wave: sh.map(v => v / T.Z)} : s;
}
/** Torque harmonics of a cylinder that has lost only its piston and rod: crosshead and connecting rod keep walking, no gas. */
export const walking = rpm => D.harmonics(D.forces({...P, m_reciprocating: mRec - mPiston}, null, undefined, {rpm, p: new Float64Array(360).fill(101325), pScav: 101325}).torque, KMAX);

// ---- repeatable random numbers
export const rng = seed => () => { seed |= 0; seed = seed + 0x6D2B79F5 | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
export const quant = (a, q) => { const s = [...a].sort((u, v) => u - v), i = q * (s.length - 1), k = Math.floor(i); return s[k] + (s[Math.min(k + 1, s.length - 1)] - s[k]) * (i - k); };
/** Imagined ships. Every frequency, mass, damping and place that dynamics.json marks as assumed is drawn; nothing about the engine's forces is. */
export function ships(n, seed = 7) {
  const r = rng(seed), u = (a, b) => a + (b - a) * r();
  return Array.from({length: n}, () => ({...P, hull_f_v2: u(.33, .6), hull_f_v_exponent: u(.9, 1.15), hull_zeta0: P.hull_zeta0 * 2 ** u(-1, 1), hull_mass: P.hull_mass * u(.75, 1.2), hull_f_t1: u(.3, .6), hull_J: P.hull_J * u(.7, 1.3), engine_x_frac: u(.2, .42), deckhouse_x_frac: u(.25, .75),
    deckhouse_h: u(35, 55), deckhouse_f: u(4, 8), deckhouse_mass: P.deckhouse_mass * u(.7, 1.4), deckhouse_zeta: u(.015, .05), engine_f_H_free: u(3, 6), engine_f_X1_ratio: u(1.2, 1.8), engine_f_X2_ratio: u(2.5, 4.5), bracing_k: P.bracing_k * 2 ** u(-1, 1), engine_zeta: u(.02, .07), thrust_block_f: u(5, 9)}));
}
/** Motion in mm/s, r.m.s. of the three axes together at the bridge, the top gallery and the hull under the engine; bridgeW: worst axis, frequency-weighted as people feel it. */
export function motion(E, ship) { const L = D.shake(ship, {before: E, spread: false}).before, v = p => Math.hypot(...L[p].axes.map(a => a.rms)) * 1e3; return {bridge: v('deckhouse'), bridgeW: L.deckhouse.weighted * 1e3, gallery: v('gallery'), hull: v('hull')}; }
/** Shaft lines within what a yard might have built. */
export function shaftDraws(n, seed = 11) { const r = rng(seed), u = (a, b) => a + (b - a) * r(); return Array.from({length: n}, () => ({...P, shaft_line_length: u(50, 110), intermediate_shaft_d: u(.85, 1.05), propeller_mass: P.propeller_mass * u(.75, 1.25), propeller_damping_archer: P.propeller_damping_archer * u(.75, 1.25), shaft_uts: u(500e6, 700e6)})); }
