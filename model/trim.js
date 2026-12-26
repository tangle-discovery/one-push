// Uneven fuel for a shaft that has lost the running gear of a cylinder. Pure functions, no imports; study and limits: analysis/edge3/result.md. Our own calculation, tried on no engine.
const cm = (a, b) => [a[0] * b[0] - a[1] * b[1], a[0] * b[1] + a[1] * b[0]], ca = (a, b) => [a[0] + b[0], a[1] + b[1]], cd = (a, b) => { const d = b[0] * b[0] + b[1] * b[1]; return [(a[0] * b[0] + a[1] * b[1]) / d, (a[1] * b[0] - a[0] * b[1]) / d]; };
/** Fuel factor for every cylinder still firing, as {cylinder: factor}.
 *  angles: shaft angle (deg) at which cylinder 1..N fires, from dynamics.js phases(). out: the cylinder without gear. by: the change, 0.1 = 10 %.
 *  Rule: the half that fires nearest to the missing one gets more, the half that fires farthest gets less, the one left in the middle keeps its own.
 *  Nearest is counted from 15 degrees after the missing one's moment, because the extra fuel burns late. */
export function trim(angles, out, by = 0.1, turn = 15) {
  const off = i => Math.abs(((angles[i - 1] - angles[out - 1] - turn) % 360 + 540) % 360 - 180), ids = angles.map((_, i) => i + 1).filter(i => i !== out).sort((a, b) => off(a) - off(b)), n = ids.length, h = Math.floor(n / 2);
  return Object.fromEntries(ids.map((id, k) => [id, 1 + (k < h ? by : k >= n - h ? -by : 0)]).sort((a, b) => a[0] - b[0]));
}
/** overFuel for model/cycle.js that gives one of n firing cylinders this fuel factor: simulate() holds the power, so the others, and with them the common share, shrink a little. */
export const overFuel = (factor, n) => (factor - 1) * (1 + 1.13 / n);
/** Shaft stress over the continuous limit at one speed, every cylinder with its own pressure trace. Same shaft line, damping and summing as dynamics.js torsion().
 *  D: the dynamics module. o: {rpm, cycle: the even cylinder's cycle, cycles: {cylinder: cycle}, gone: [ids without gear], bare: [ids without piston and rod only]}. */
export function twist(D, P, o) {
  const { rpm, cycle, cycles = {}, gone = [], bare = [] } = o, TAU = 2 * Math.PI, w0 = rpm * TAU / 60, K = 28, NT = 180, S = D.shaftLine(P, { runningGearRemoved: gone, pistonRemoved: bare }), n = S.J.length, w1 = D.eigenChain(S.J, S.k).find(m => m.cpm > 1).omega, phi = D.phases(P);
  const ps = c => c.pScav ?? c.summary.pscav, tq = (p, c, x) => D.harmonics(D.forces(P, null, undefined, { rpm, p, pScav: ps(c), ...x }).torque, K), even = tq(D.resample(cycle), cycle), own = {}, seen = new Map();
  for (const [id, c] of Object.entries(cycles)) { if (!seen.has(c)) seen.set(c, tq(D.resample(c), c)); own[id] = seen.get(c); } for (const id of bare) own[id] = tq(D.motored(P, cycle), cycle, { pistonRemoved: true });
  const Qn = P.power_cyl * P.n_cyl / (P.rpm * TAU / 60) * (rpm / P.rpm) ** 2, eta = 2 * P.crank_damping_ratio, sh = new Float64Array(NT), once = [];
  for (let k = 1; k <= K; k++) {
    const w = k * w0, b = S.J.map(() => [0, 0]), d = S.J.map((J, i) => [-w * w * J, w * (i >= 1 && i <= S.N ? P.cyl_damping * J * w1 * 2 : i === S.prop ? P.propeller_damping_archer * Qn / w0 : 0)]), e = S.k.map((q, i) => { const z = [q, q * eta]; d[i] = ca(d[i], z); d[i + 1] = ca(d[i + 1], z); return [-z[0], -z[1]]; });
    for (let j = 0; j < S.N; j++) if (!gone.includes(j + 1)) { const t = -k * phi[j] * Math.PI / 180; b[1 + j] = cm((own[j + 1] ?? even)[k], [Math.cos(t), Math.sin(t)]); }
    if (k === P.propeller_blades) b[S.prop][0] += P.propeller_torque_ripple * Qn;
    for (let i = 1; i < n; i++) { const m = cd(e[i - 1], d[i - 1]), u = cm(m, e[i - 1]), v = cm(m, b[i - 1]); d[i] = [d[i][0] - u[0], d[i][1] - u[1]]; b[i] = [b[i][0] - v[0], b[i][1] - v[1]]; }
    const x = new Array(n); x[n - 1] = cd(b[n - 1], d[n - 1]); for (let i = n - 2; i >= 0; i--) { const u = cm(e[i], x[i + 1]); x[i] = cd([b[i][0] - u[0], b[i][1] - u[1]], d[i]); }
    let z = [0, 0]; for (let i = S.fly; i < S.prop; i++) { const q = [(x[i][0] - x[i + 1][0]) * S.k[i], (x[i][1] - x[i + 1][1]) * S.k[i]]; if (Math.hypot(...q) > Math.hypot(...z)) z = q; } if (k === 1) once.push(...z);
    for (let a = 0; a < NT; a++) { const t = TAU * k * a / NT; sh[a] += z[0] * Math.cos(t) - z[1] * Math.sin(t); }
  }
  const lim = D.permissible(S.ds, P.shaft_uts, rpm / P.rpm).continuous, s = (Math.max(...sh) - Math.min(...sh)) / 2 / S.Zshaft; return { ratio: s / lim, stress: s, limit: lim, onceATurn: Math.hypot(...once) / S.Zshaft / lim };
}
