// Dynamics of a slow two-stroke crosshead engine. Dependency-free ES module (node + browser). SI units inside.
//
//   import {readParams, kinematics, forces, engine, torsion, shake} from './dynamics.js'
//   const P = readParams(engineJson, dynamicsJson)      // merges parameter files, converts to SI
//   const cyc = simulate(...)                           // {theta:[deg after firing TDC], p:[Pa]}
//   const one = forces(P, cyc)                          // arrays per degree 0..359 for one cylinder
//   const E0 = engine(P, cyc, {}), E1 = engine(P, cyc, {cutCylinders:[5]})
//   const T = torsion(P, {cycle:cyc, cutCylinders:[]})
//   const S = shake(P, {before:E0, after:E1, tCut:5, duration:20})
//
// Frame: +X exhaust side, Y along the shaft from cylinder 1 to the driving end, Z up.
// theta = 0 at firing TDC, crankpin moves toward +X after TDC.

const TAU = 2 * Math.PI, G0 = 9.81, PATM = 101325;
const UNIT = {mm: 1e-3, m: 1, cm: 1e-2, bar: 1e5, 'bar abs': 1e5, MPa: 1e6, GPa: 1e9, kW: 1e3, MW: 1e6, t: 1e3, kNm: 1e3, 'g/kWh': 1 / 3.6e9};

/** Merge engine.json-shaped objects into one flat object in SI. rpm stays in 1/min, angles in degrees. */
export function readParams(...files) {
  const P = {_si: true};
  for (const f of files) for (const [k, e] of Object.entries(f || {})) {
    if (k[0] === '_') { if (e === true) P[k] = e; continue; }
    if (e === null || typeof e !== 'object' || Array.isArray(e)) { P[k] = e; continue; }
    if (!('value' in e)) continue;
    const s = UNIT[e.unit] ?? 1, v = e.value;
    P[k] = Array.isArray(v) ? v.map(x => typeof x === 'number' ? x * s : x) : typeof v === 'number' ? v * s : v;
  }
  return P;
}
const need = P => P._si ? P : readParams(P);

/** Slider-crank with the crosshead as slider. x is piston travel below TDC (m, positive down). */
export function kinematics(params, thetaDeg, rpm) {
  const P = need(params), r = P.stroke / 2, l = P.rod_length, L = r / l;
  const w = (rpm ?? P.rpm) * TAU / 60, t = thetaDeg * Math.PI / 180;
  const s = Math.sin(t), c = Math.cos(t), sb = L * s, cb = Math.sqrt(1 - sb * sb), tb = sb / cb;
  const db = L * c / cb;                         // d(beta)/d(theta)
  const ddb = (-L * s + sb * db * db) / cb;
  return {
    x: r * (1 - c) + l * (1 - cb),
    v: w * r * (s + c * tb),
    a: w * w * (r * c + l * (cb * db * db + sb * ddb)),
    beta: Math.asin(sb), betaDeg: Math.asin(sb) * 180 / Math.PI, omegaRod: db * w, alphaRod: ddb * w * w,
    zCrosshead: r * c + l * cb,                  // above the crank axis
    zCrown: r * c + l * cb + P.crosshead_to_crown,
    pin: {x: r * s, z: r * c}, r, l, lambda: L, omega: w,
  };
}

/** Periodic linear interpolation of a cycle onto 0..359 deg. */
export function resample(cycle, n = 360) {
  if (cycle._rs && cycle._rs.length === n) return cycle._rs;
  const th = cycle.theta, p = cycle.p, m = th.length;
  const idx = Array.from({length: m}, (_, i) => [((th[i] % 360) + 360) % 360, p[i]]).sort((a, b) => a[0] - b[0]);
  const out = new Float64Array(n); let j = 0;
  for (let i = 0; i < n; i++) {
    const a = i * 360 / n;
    while (j < m && idx[j][0] <= a) j++;
    const A = j ? idx[j - 1] : [idx[m - 1][0] - 360, idx[m - 1][1]], B = j < m ? idx[j] : [idx[0][0] + 360, idx[0][1]];
    out[i] = A[1] + (B[1] - A[1]) * (B[0] > A[0] ? (a - A[0]) / (B[0] - A[0]) : 0);
  }
  return out;
}

/** Scavenge pressure under the piston: from the cycle if it says so, else the full-load value. */
const scavOf = (P, c) => c?.pScav ?? c?.summary?.pscav ?? P.p_scav;
/** Pressure of a cylinder without fuel: polytropic compression/expansion about the same trapped charge. */
export function motored(params, cycle, n = 360) {
  const P = need(params), p = resample(cycle, n), r = P.stroke / 2, A = Math.PI * P.bore ** 2 / 4;
  const Vc = cycle.Vc ?? (cycle.V ? Math.min(...cycle.V) : A * P.stroke / (P.compression_ratio_geom - 1)), S = cycle.summary ?? {}, ps = scavOf(P, cycle);
  const V = i => Vc + A * kinematics(P, i * 360 / n, 1).x, ang = (a, d) => Math.round((((a ?? d) % 360 + 360) % 360) / 360 * n), evc = ang(S.evc, P.exh_close), evo = ang(S.evo, P.exh_open);
  const k = 1.37, p1 = p[evc % n], V1 = V(evc), out = new Float64Array(n);
  for (let i = 0; i < n; i++) {
    if (i >= evc) out[i] = p1 * (V1 / V(i)) ** k;
    else if (i <= evo) out[i] = p1 * (V1 / V(i)) ** k * (1 - 0.06 * i / evo);   // small heat and ring loss
    else out[i] = ps * 0.97;
  }
  // blowdown ramp for the unfired cylinder: valve opens near scavenge pressure
  for (let i = evo + 1; i < evc; i++) { const f = Math.min(1, (i - evo) / (15 * n / 360)); out[i] = out[evo] * (1 - f) + Math.min(p[i], ps) * f; }
  return out;
}

// The connecting rod as a body of its own: its weight, its balance point measured from the crankpin, its radius of gyration about that point. (m_reciprocating, which holds the crosshead end of the rod as well, serves
// the shaking forces and the inertia of the shaft only: there it is what the maker's printed moments ask for. It must never be put on the crosshead pin, because the rod hangs below that pin.)
const rodCentre = P => P.conrod_centre_from_crankpin ?? 0.5386 * P.rod_length, rodGyration = P => P.conrod_radius_of_gyration ?? 0.4543 * P.rod_length;
const rodMass = P => P.conrod?.mass_kg ?? 7900, big = P => rodMass(P) * P.conrod_rot_fraction, recip = P => P.m_reciprocating;      // big, recip: shaking forces and inertia of the shaft only
// piston, piston rod and rings: what a crew lifts out of a wrecked cylinder while crosshead and connecting rod go on moving
const pistonMass = P => (P.piston?.assembly_mass_kg ?? 5465) + (P.piston?.ring_set_kg ?? 59);
/** Cylinder positions along the shaft about mid-engine, with the gear bay of long engines. */
export const positions = params => { const P = need(params), N = P.n_cyl, y = Array.from({length: N}, (_, j) => j * P.cyl_pitch + (N >= 8 && j >= (P.gap_after_cyl ?? N / 2) ? P.gear_bay_length ?? 0 : 0)), m = y.reduce((a, b) => a + b, 0) / N; return y.map(v => v - m); };
export const masses = params => { const P = need(params); return {reciprocating: recip(P), rotating: big(P) + P.m_unbalance_r, rodBig: big(P)}; };

/**
 * One cylinder, one revolution. With thetaDeg returns the values at that angle, without it arrays per degree. Three stiff bodies: piston with its rod, crosshead with its shoes, connecting rod; no friction.
 * Down is positive for piston forces. What each force stands for (N):
 *   gas               gas on the piston, less the air under it
 *   pistonRodFoot     what is left of it at the foot of the piston rod, after piston and rod have been speeded up or slowed
 *   crossheadDown     the same below the crosshead: straight down on the crosshead pin (also called piston, its old name)
 *   crossheadBearing  whole load on the crosshead bearing, down and sideways together (also called rod, its old name)
 *   guide             sideways push on the guide
 *   crankpin          whole load on the crankpin bearing: tangential turns the crank, radial presses towards the shaft
 *   mainX, mainZ, main   load of this throw on its two main journals together, engine frame; without the weight of the throw
 */
export function forces(params, cycle, thetaDeg, opt = {}) {
  const P = need(params), n = opt.n ?? 360, rpm = opt.rpm ?? P.rpm, p = opt.p ?? resample(cycle, n);
  const A = Math.PI * P.bore ** 2 / 4, Ar = Math.PI * P.piston_rod_d ** 2 / 4, ps = opt.pScav ?? scavOf(P, cycle);
  const gearOut = !!opt.runningGearRemoved, noPiston = !!opt.pistonRemoved, w = rpm * TAU / 60;
  const mp = gearOut || noPiston ? 0 : pistonMass(P), mc = gearOut ? 0 : P.crosshead_mass ?? 7460, m = gearOut ? 0 : rodMass(P), g = rodCentre(P), I = m * rodGyration(P) ** 2;
  const mk = () => new Float64Array(n);
  const o = {theta: mk(), p, x: mk(), v: mk(), a: mk(), betaDeg: mk(), gas: mk(), inertia: mk(), weight: (mp + mc) * G0, pistonRodFoot: mk(), crossheadDown: mk(), crossheadBearing: mk(), guide: mk(),
    tangential: mk(), radial: mk(), crankpin: mk(), mainX: mk(), mainZ: mk(), main: mk(), torque: mk(), torqueGas: mk(), torqueInertia: mk(), zCrosshead: mk()};
  o.piston = o.crossheadDown; o.rod = o.crossheadBearing;            // the names these two had before
  for (let i = 0; i < n; i++) {
    const th = i * 360 / n, k = kinematics(P, th, rpm), t = th * Math.PI / 180, s = Math.sin(t), c = Math.cos(t), sb = Math.sin(k.beta), cb = Math.cos(k.beta), l = k.l;
    const Fg = gearOut || noPiston ? 0 : (p[i] - ps) * A + (ps - PATM) * Ar, foot = Fg + mp * (G0 - k.a), V = foot + mc * (G0 - k.a);
    // the rod: acceleration of its balance point (x to the exhaust side, z up), then moments about that point give the push on the guide
    const ax = -w * w * k.r * s * (1 - g / l), az = -w * w * k.r * c * (1 - g / l) - k.a * g / l, lift = m * (az + G0);
    const N = V * sb / cb + (g * (sb * lift + cb * m * ax) - I * k.alphaRod) / (l * cb), X = N - m * ax, D = V + lift;      // X, D: push on the crankpin, towards +x and down
    const T = X * c + D * s, R = D * c - X * s;                      // along the crank's path; towards the middle of the shaft
    o.theta[i] = th; o.x[i] = k.x; o.v[i] = k.v; o.a[i] = k.a; o.betaDeg[i] = k.betaDeg; o.zCrosshead[i] = k.zCrosshead;
    o.gas[i] = Fg; o.inertia[i] = -(mp + mc) * k.a; o.pistonRodFoot[i] = foot; o.crossheadDown[i] = V; o.crossheadBearing[i] = Math.hypot(V, N); o.guide[i] = N;
    o.tangential[i] = T; o.radial[i] = R; o.crankpin[i] = Math.hypot(T, R);
    const st = s + c * sb / cb; o.torque[i] = T * k.r; o.torqueGas[i] = Fg * st * k.r; o.torqueInertia[i] = (T - Fg * st) * k.r - (((mp + mc + m * g / l) * st + m * (1 - g / l) * s) * G0) * k.r;      // what is left when gas and weight are taken off
    const Rm = R - P.m_unbalance_r * k.r * w * w;                   // whole throw on its journals
    o.mainX[i] = T * c - Rm * s; o.mainZ[i] = -T * s - Rm * c; o.main[i] = Math.hypot(o.mainX[i], o.mainZ[i]);
  }
  o.meanTorque = mean(o.torque); o.power = o.meanTorque * w;
  if (thetaDeg === undefined) return o;
  const q = ((thetaDeg % 360) + 360) % 360 * n / 360, i0 = Math.floor(q) % n, i1 = (i0 + 1) % n, f = q - Math.floor(q), one = {thetaDeg};
  for (const [k, a] of Object.entries(o)) if (a?.length === n && k !== 'theta') one[k] = a[i0] * (1 - f) + a[i1] * f;
  return one;
}
const mean = a => a.reduce((s, x) => s + x, 0) / a.length;
const rms = a => Math.sqrt(a.reduce((s, x) => s + x * x, 0) / a.length);

/** Complex Fourier amplitudes c_k (k=0..K): f = c0 + sum Re(c_k e^{i k theta}). */
export function harmonics(a, K = 42) {
  const n = a.length, out = [];
  for (let k = 0; k <= K; k++) {
    let re = 0, im = 0;
    for (let i = 0; i < n; i++) { const t = TAU * ((k * i) % n) / n; re += a[i] * Math.cos(t); im -= a[i] * Math.sin(t); }
    const s = k ? 2 / n : 1 / n; out.push([re * s, im * s]);
  }
  return out;
}
export const mag = z => Math.hypot(z[0], z[1]);

/** The maker's order when it is known, otherwise the computed one (params: firing_order_computed). */
export const firingOrder = params => { const P = need(params); return P.firing_order_published ?? P.firing_order_computed ?? P.firing_order; };
/** Shaft angle (deg) at which cylinder 1..N fires. Uses the uneven angles found from the maker's moment table when they fit P.n_cyl. */
export const phases = (params, opt = {}) => { const P = need(params), a = P.firing_angles_published ?? P.firing_angles_computed;
  return opt.phases ?? (!opt.firingOrder && a?.length === P.n_cyl ? a : firingAngles(opt.firingOrder ?? firingOrder(P), opt.intervals)); };
/** Crank angle (deg) at which each cylinder fires, from the firing order; `intervals` for uneven engines. */
export function firingAngles(firingOrder, intervals) {
  const n = firingOrder.length, ang = new Array(n); let a = 0;
  firingOrder.forEach((c, i) => { ang[c - 1] = a; a += intervals ? intervals[i] : 360 / n; });
  return ang;
}

/**
 * Whole engine. cutCylinders: fuel off, compression only. pistonRemoved: piston and its rod out, crosshead and connecting rod still moving.
 * runningGearRemoved: piston, rod, crosshead and connecting rod all out.
 * faults: {pressureScale:{cyl:factor}, cycles:{cyl:cycle}} gives single cylinders their own indicator diagram.
 * compensate:true raises the firing cylinders' fuel part to hold mean torque (governor), limited by maxBoost.
 */
export function engine(params, cycle, opt = {}) {
  const P = need(params), n = 360, rpm = opt.rpm ?? P.rpm, w = rpm * TAU / 60, r = P.stroke / 2;
  const N = P.n_cyl, phi = phases(P, opt), cut = new Set(opt.cutCylinders ?? []), out = new Set(opt.runningGearRemoved ?? []), bare = new Set(opt.pistonRemoved ?? []), F = opt.faults ?? {};
  const pf = resample(cycle, n), pm = motored(P, cycle, n), nDead = new Set([...cut, ...out, ...bare]).size;
  const base = forces(P, cycle, undefined, {rpm, p: pf}), dead = forces(P, cycle, undefined, {rpm, p: pm}), gone = out.size ? forces(P, cycle, undefined, {rpm, p: pm, runningGearRemoved: true}) : null, walk = bare.size ? forces(P, cycle, undefined, {rpm, p: pm, pistonRemoved: true}) : null;
  let boost = 1;
  if (opt.compensate && nDead && nDead < N) boost = Math.min(opt.maxBoost ?? 1.1, 1 + (nDead * (base.meanTorque - dead.meanTorque)) / ((N - nDead) * (base.meanTorque - dead.meanTorque)));
  const firing = boost === 1 ? base : forces(P, cycle, undefined, {rpm, p: pf.map((v, i) => pm[i] + (v - pm[i]) * boost)});
  const cyl = [];
  for (let j = 0; j < N; j++) {
    const id = j + 1; let f = out.has(id) ? gone : bare.has(id) ? walk : cut.has(id) ? dead : firing;
    if (F.cycles?.[id]) f = forces(P, F.cycles[id], undefined, {rpm});
    else if (F.pressureScale?.[id]) f = forces(P, cycle, undefined, {rpm, p: pf.map((v, i) => pm[i] + (v - pm[i]) * F.pressureScale[id])});
    cyl.push(f);
  }
  const y = positions(P), mk = () => new Float64Array(n);
  const R = {rpm, N, halfLength: Math.max(...y.map(Math.abs)), phi, y, cyl, boost, theta: base.theta, torque: mk(), H: mk(), X: mk(), X2: mk(), Mv: mk(), Mh: mk(), Fv: mk(), Fh: mk(), power: 0};
  const half = Math.max(...y.map(Math.abs));
  for (let j = 0; j < N; j++) {
    const f = cyl[j], g = out.has(j + 1), mrec = g ? 0 : recip(P) - (bare.has(j + 1) ? pistonMass(P) : 0), mro = P.first_order_net_rotating * recip(P) - (g ? big(P) : 0);
    for (let i = 0; i < n; i++) {
      const q = ((i - phi[j]) % 360 + 360) % 360, i0 = Math.floor(q) % n, fr = q - Math.floor(q), i1 = (i0 + 1) % n, L = a => a[i0] * (1 - fr) + a[i1] * fr;
      const T = L(f.torque), t = q * Math.PI / 180;
      // vertical external force on the frame is minus the moving masses' momentum rate; gas forces close inside the frame
      const fv = mrec * L(f.a) + mro * r * w * w * Math.cos(t), fh = mro * r * w * w * Math.sin(t);
      const H = -(f.guide ? L(f.guide) * L(f.zCrosshead) : 0);      // guide-force couple on the frame; differs from -torque by what the rod's own swinging takes and gives
      const s = y[j] / half, Ng = L(f.guide);
      R.torque[i] += T; R.H[i] += H; R.X[i] += Ng * y[j]; R.X2[i] += H * (1.5 * s * s - 0.5);
      R.Fv[i] += fv; R.Fh[i] += fh; R.Mv[i] += fv * y[j]; R.Mh[i] += fh * y[j];
    }
  }
  R.meanTorque = mean(R.torque); R.power = R.meanTorque * w; R.uniformity = (Math.max(...R.torque) - Math.min(...R.torque)) / R.meanTorque;
  R.harm = {torque: harmonics(R.torque), H: harmonics(R.H), X: harmonics(R.X), X2: harmonics(R.X2), Mv: harmonics(R.Mv, 8), Mh: harmonics(R.Mh, 8), Fv: harmonics(R.Fv, 8), Fh: harmonics(R.Fh, 8)};
  R.external = {M1v: mag(R.harm.Mv[1]), M1h: mag(R.harm.Mh[1]), M2v: mag(R.harm.Mv[2]), M4v: mag(R.harm.Mv[4]), F1v: mag(R.harm.Fv[1]), F2v: mag(R.harm.Fv[2])};
  // main bearings: each journal carries half of the throw on either side (statically determinate estimate)
  R.bearings = [];
  for (let b = 0; b <= N; b++) {
    const X = mk(), Z = mk();
    for (const j of [b - 1, b]) if (j >= 0 && j < N) for (let i = 0; i < n; i++) { const q = Math.round(((i - phi[j]) % 360 + 360) % 360) % n; X[i] += cyl[j].mainX[q] / 2; Z[i] += cyl[j].mainZ[q] / 2; }
    let m = 0; for (let i = 0; i < n; i++) m = Math.max(m, Math.hypot(X[i], Z[i]));
    R.bearings.push({x: X, z: Z, max: m});
  }
  return R;
}

// ---------------------------------------------------------------- torsion
/** Lumped shaft line: front disc, N throws, flywheel, shaft pieces, propeller (+ optional damper on the free end). */
export function shaftLine(params, o = {}) {
  const P = need(params), N = P.n_cyl, r = P.stroke / 2, Ip = d => Math.PI * d ** 4 / 32, rho = 7850, G = P.shaft_G;
  const ds = o.intermediate_shaft_d ?? P.intermediate_shaft_d, Ls = o.shaft_line_length ?? P.shaft_line_length, nS = 8;
  const Jc = P.J_per_cylinder, Jbare = Jc - (big(P) + recip(P) / 2) * r * r;
  const kc = G * Ip(P.main_journal_d) / (P.web_equiv_factor * P.cyl_pitch);
  const gone = new Set(o.runningGearRemoved ?? []), bare = new Set(o.pistonRemoved ?? []);
  const J = [o.J_front ?? P.J_front], k = [kc * 1.3], label = ['free end'];
  for (let i = 1; i <= N; i++) { J.push(gone.has(i) ? Jbare : bare.has(i) ? Jc - pistonMass(P) / 2 * r * r : Jc); label.push('cyl ' + i); k.push(i === (P.gap_after_cyl ?? -1) && N >= 8 ? 1 / (1 / kc + (P.gear_bay_length ?? 0) / (G * Ip(P.main_journal_d))) : i < N ? kc : kc * 1.3); }
  J.push(o.J_flywheel ?? (P.J_ends - P.J_front)); label.push('flywheel');
  const ks = G * Ip(ds) / (Ls / (nS + 1)), Js = rho * Ip(ds) * Ls / nS;
  k.push(ks); for (let i = 0; i < nS; i++) { J.push(Js); label.push('shaft ' + (i + 1)); k.push(ks); }
  const Jp = P.propeller_mass * (P.propeller_gyr_frac * P.propeller_d) ** 2 * (1 + P.propeller_water_frac);
  J.push(o.J_propeller ?? Jp); label.push('propeller');
  return {J, k, label, N, first: 1, fly: N + 1, prop: J.length - 1, Jc, kc, Jprop: Jp, ds, Zshaft: Math.PI * ds ** 3 / 16, Zcrank: Math.PI * P.main_journal_d ** 3 / 16, damper: o.damper};
}
/** Eigenmodes of the free chain by Jacobi rotation. Returns ascending {omega, cpm, shape}. */
export function eigenChain(J, k) {
  const n = J.length, A = Array.from({length: n}, () => new Float64Array(n)), V = Array.from({length: n}, (_, i) => { const r = new Float64Array(n); r[i] = 1; return r; });
  k.forEach((s, i) => { A[i][i] += s / J[i]; A[i + 1][i + 1] += s / J[i + 1]; A[i][i + 1] -= s / Math.sqrt(J[i] * J[i + 1]); A[i + 1][i] = A[i][i + 1]; });
  for (let sweep = 0; sweep < 40; sweep++) {
    let off = 0; for (let i = 0; i < n; i++) for (let j = 0; j < i; j++) off += A[i][j] ** 2;
    if (off < 1e-10) break;
    for (let p = 0; p < n; p++) for (let q = p + 1; q < n; q++) if (A[p][q] !== 0) {
      const th = (A[q][q] - A[p][p]) / (2 * A[p][q]), t = Math.sign(th || 1) / (Math.abs(th) + Math.sqrt(th * th + 1)), c = 1 / Math.sqrt(t * t + 1), s = t * c;
      for (let i = 0; i < n; i++) { const a = A[i][p], b = A[i][q]; A[i][p] = c * a - s * b; A[i][q] = s * a + c * b; }
      for (let i = 0; i < n; i++) { const a = A[p][i], b = A[q][i]; A[p][i] = c * a - s * b; A[q][i] = s * a + c * b; }
      for (let i = 0; i < n; i++) { const a = V[i][p], b = V[i][q]; V[i][p] = c * a - s * b; V[i][q] = s * a + c * b; }
    }
  }
  return Array.from({length: n}, (_, j) => { let s = V.map((r, i) => r[j] / Math.sqrt(J[i])), m = s.reduce((a, x) => Math.abs(x) > Math.abs(a) ? x : a, 0); s = s.map(x => x / m); const om = Math.sqrt(Math.max(0, A[j][j])); return {omega: om, hz: om / TAU, cpm: om * 60 / TAU, shape: s}; }).sort((a, b) => a.omega - b.omega);
}
// complex helpers on [re, im]
const cm = (a, b) => [a[0] * b[0] - a[1] * b[1], a[0] * b[1] + a[1] * b[0]], cd = (a, b) => { const d = b[0] * b[0] + b[1] * b[1]; return [(a[0] * b[0] + a[1] * b[1]) / d, (a[1] * b[0] - a[0] * b[1]) / d]; }, cs = (a, b) => [a[0] - b[0], a[1] - b[1]];
/** Solve one order: tridiagonal complex system. T: complex torques per node, w: vibration frequency. */
function forced(S, T, w, cAbs, eta) {
  const n = S.J.length, d = [], e = [], b = T.map(x => x.slice());
  for (let i = 0; i < n; i++) d.push([-w * w * S.J[i], w * cAbs[i]]);
  S.k.forEach((k, i) => { const z = [k, k * eta]; d[i] = [d[i][0] + z[0], d[i][1] + z[1]]; d[i + 1] = [d[i + 1][0] + z[0], d[i + 1][1] + z[1]]; e.push([-z[0], -z[1]]); });
  if (S.damper) { const D = S.damper, z = [D.k ?? 0, w * D.c], y = cd(cm([-w * w * D.J, 0], z), [z[0] - w * w * D.J, z[1]]); d[0] = [d[0][0] + y[0], d[0][1] + y[1]]; }
  for (let i = 1; i < n; i++) { const m = cd(e[i - 1], d[i - 1]); d[i] = cs(d[i], cm(m, e[i - 1])); b[i] = cs(b[i], cm(m, b[i - 1])); }
  const x = new Array(n); x[n - 1] = cd(b[n - 1], d[n - 1]);
  for (let i = n - 2; i >= 0; i--) x[i] = cd(cs(b[i], cm(e[i], x[i + 1])), d[i]);
  return x;
}
/** IACS UR M68 style permissible vibratory torsional stress (Pa): continuous and transient. d in m, uts in Pa. */
export function permissible(d, uts, lambda, ck = 1) {
  const cdv = 0.35 + 0.93 * (d * 1000) ** -0.2, b = (Math.min(uts, 600e6) / 1e6 + 160) / 18 * ck * cdv;
  const c = lambda < 0.9 ? b * (3 - 2 * lambda * lambda) : b * 1.38;
  return {continuous: c * 1e6, transient: 1.7 * c / Math.sqrt(ck) * 1e6};
}
/**
 * Torsional vibration. opt: {cycle | cycleAt(rpm), cutCylinders, pistonRemoved, runningGearRemoved, firingOrder, intervals, rpmMin, rpmMax, step, orders, shaft-line overrides,
 * damper:{J,c,k}}. Gas load follows the propeller law (mep ~ n^2) unless cycleAt is given.
 */
export function torsion(params, opt = {}) {
  const P = need(params), S = shaftLine(P, opt), modes = eigenChain(S.J, S.k), el = modes.filter(m => m.cpm > 1), K = opt.orders ?? 28;
  const phi = phases(P, opt), cut = new Set(opt.cutCylinders ?? []), out = new Set(opt.runningGearRemoved ?? []), bare = new Set(opt.pistonRemoved ?? []);
  // phase-vector sums of the first modes
  const vec = el.slice(0, 3).map(m => Array.from({length: K + 1}, (_, k) => { let a = 0, b = 0; for (let j = 0; j < S.N; j++) { const t = k * phi[j] * Math.PI / 180; a += m.shape[1 + j] * Math.cos(t); b += m.shape[1 + j] * Math.sin(t); } return Math.hypot(a, b); }));
  const criticals = []; el.slice(0, 3).forEach((m, i) => { for (let k = 1; k <= K; k++) { const n = m.cpm / k; if (n >= 10 && n <= P.rpm * 1.25) criticals.push({mode: i + 1, order: k, rpm: n, vectorSum: vec[i][k]}); } });
  const res = {line: S, modes: el.slice(0, 6), vectorSums: vec, criticals, rpm: [], shaftStress: [], crankStress: [], crankTorque: [], propAmp: [], frontAmpDeg: [], limitC: [], limitT: [], byOrder: [], syn: []};
  if (!opt.cycle && !opt.cycleAt) return res;
  const pr = opt.cycle && resample(opt.cycle), pmr = opt.cycle && motored(P, opt.cycle), w1 = el[0].omega;
  const Q0 = P.power_cyl * P.n_cyl / (P.rpm * TAU / 60);
  const lo = opt.rpmMin ?? 20, hi = opt.rpmMax ?? P.rpm * 1.08, st = opt.step ?? 0.5;
  for (let n = lo; n <= hi + 1e-9; n += st) {
    const w = n * TAU / 60, q = opt.loadLaw ? opt.loadLaw(n) : (n / P.rpm) ** 2;
    let ph, pd, ps;
    if (opt.cycleAt) { const c = opt.cycleAt(n); ph = resample(c); pd = motored(P, c); ps = c.pScav ?? c.summary?.pscav ?? PATM + (P.p_scav - PATM) * q; }
    else { ps = PATM + (P.p_scav - PATM) * q; const g = ps / P.p_scav; pd = pmr.map(v => v * g); ph = pr.map((v, i) => pd[i] + (v - pmr[i]) * q); }
    const hf = harmonics(forces(P, null, undefined, {rpm: n, p: ph, pScav: ps}).torque, K), hd = harmonics(forces(P, null, undefined, {rpm: n, p: pd, pScav: ps}).torque, K);
    const hw = bare.size ? harmonics(forces(P, null, undefined, {rpm: n, p: pd, pScav: ps, pistonRemoved: true}).torque, K) : null;
    const Qn = Q0 * q, cAbs = S.J.map((J, i) => i >= 1 && i <= S.N ? P.cyl_damping * J * w1 * 2 : 0); cAbs[S.prop] = P.propeller_damping_archer * Qn / w;
    const NT = 120, sh = new Float64Array(NT), cr = Array.from({length: S.N + 1}, () => new Float64Array(NT)), per = [0]; let prop = 0, front = 0; const propH = [[0, 0]];
    for (let k = 1; k <= K; k++) {
      const T = S.J.map(() => [0, 0]);
      for (let j = 0; j < S.N; j++) { if (out.has(j + 1)) continue; const h = bare.has(j + 1) ? hw[k] : cut.has(j + 1) ? hd[k] : hf[k], t = -k * phi[j] * Math.PI / 180; T[1 + j] = cm(h, [Math.cos(t), Math.sin(t)]); }
      if (k === P.propeller_blades) T[S.prop] = [T[S.prop][0] + P.propeller_torque_ripple * Qn, T[S.prop][1]];
      const x = forced(S, T, k * w, cAbs, 2 * P.crank_damping_ratio), tq = i => { const d = cs(x[i], x[i + 1]); return [d[0] * S.k[i], d[1] * S.k[i]]; };
      let best = 0, bz = null; for (let i = S.fly; i < S.prop; i++) { const z = tq(i), m = mag(z); if (m > best) { best = m; bz = z; } }
      per.push(best / S.Zshaft); prop += mag(x[S.prop]) ** 2; front += mag(x[0]) ** 2; propH.push(x[S.prop]);
      for (let a = 0; a < NT; a++) { const t = TAU * k * a / NT; sh[a] += bz[0] * Math.cos(t) - bz[1] * Math.sin(t); }
      for (let i = 0; i <= S.N; i++) { const z = tq(i); for (let a = 0; a < NT; a++) { const t = TAU * k * a / NT; cr[i][a] += z[0] * Math.cos(t) - z[1] * Math.sin(t); } }
    }
    // largest torque over a turn in the journal after cylinder i (index i; 0 = free end): mean handed on so far plus vibration there
    let on = 0; res.crankTorque.push(cr.map((a, i) => { if (i && !out.has(i)) on += (bare.has(i) ? hw : cut.has(i) ? hd : hf)[0][0]; return on + Math.max(...a); }));
    const amp = a => (Math.max(...a) - Math.min(...a)) / 2, L = permissible(S.ds, P.shaft_uts, n / P.rpm);
    res.rpm.push(n); res.shaftStress.push(amp(sh) / S.Zshaft); res.crankStress.push(Math.max(...cr.map(amp)) / S.Zcrank); res.byOrder.push(per); res.propAmp.push(propH); res.frontAmpDeg.push(Math.sqrt(front) * 180 / Math.PI);
    res.limitC.push(L.continuous); res.limitT.push(L.transient);
  }
  // barred range: where the continuous limit is exceeded
  res.barred = []; let s = null;
  res.rpm.forEach((n, i) => { const over = res.shaftStress[i] > res.limitC[i]; if (over && s === null) s = n; if (!over && s !== null) { res.barred.push([s, res.rpm[i - 1]]); s = null; } });
  if (s !== null) res.barred.push([s, res.rpm.at(-1)]);
  const im = res.shaftStress.indexOf(Math.max(...res.shaftStress)); res.peak = {rpm: res.rpm[im], stress: res.shaftStress[im], limitT: res.limitT[im]};
  return res;
}

// ---------------------------------------------------------------- shake
/** ISO 6954:2000 / ISO 2631-2 combined weighting expressed for velocity. */
export const weightV = f => 1 / Math.sqrt(1 + (5.684 / Math.max(f, 1e-6)) ** 2);
/** crew, work, passenger: weighted r.m.s. of ISO 6954:2000 (from memory, text not opened; replaced by ISO 20283-5:2016). engine: peak of any single order, zones I/II/III of the
 *  K98ME-C7 project guide fig. 17.05.02 (acceptable / may annoy or harm connected structures / not acceptable). */
export const BANDS = {engine: [25e-3, 50e-3], crew: [3.2e-3, 6e-3], work: [4e-3, 8e-3], passenger: [2e-3, 4e-3]};
const band = (v, [a, b]) => v < a ? 'adverse comments not probable' : v <= b ? 'between the limits' : 'adverse comments probable';
// free-free beam mode with n nodes, value and slope*L at xi
function beam(n, xi) {
  const bl = n === 2 ? 4.730041 : (n - 0.5) * Math.PI, s = (Math.cosh(bl) - Math.cos(bl)) / (Math.sinh(bl) - Math.sin(bl));
  // exponentials written to stay finite for high modes
  const e1 = Math.exp(bl * (xi - 1)), e2 = Math.exp(-bl * xi), A = (1 - s) / 2 * Math.exp(bl), g = A * e1, h = (1 + s) / 2 * e2, c = Math.cos(bl * xi), si = Math.sin(bl * xi);
  return {w: (g + h + c - s * si) / 2, dw: bl * (g - h - si - s * c) / 2};
}
/** Small modal model: every number that is not from the engine forces is an assumption listed in params/dynamics.json. */
export function shakeModes(params, o = {}) {
  const P = need(params), L = P.engine_length, h = P.engine_gallery_z, mH = P.engine_mass / 3, brace = o.bracing === false ? 0 : P.bracing_n * P.bracing_k * (o.bracingFactor ?? 1);
  const wF = TAU * P.engine_f_H_free, kH = mH * wF * wF, fH = Math.sqrt((kH + brace) / mH) / TAU, kx = r => ((r * wF) ** 2 * mH + brace) / mH, M = [];
  M.push({name: 'engine H', f: fH, z: P.engine_zeta, m: mH, src: E => ['H', 1 / h], rec: {gallery: [1, 0, 0]}});
  M.push({name: 'engine X1', f: Math.sqrt(kx(P.engine_f_X1_ratio)) / TAU, z: P.engine_zeta, m: mH / 3, src: E => ['X', 0.97 * P.rod_length / h / E.halfLength], rec: {gallery: [0.9, 0, 0]}});
  M.push({name: 'engine X2', f: Math.sqrt(kx(P.engine_f_X2_ratio)) / TAU, z: P.engine_zeta, m: mH / 5, src: E => ['X2', 1 / h], rec: {gallery: [0.9, 0, 0]}});
  const xe = P.engine_x_frac, xd = P.deckhouse_x_frac, hd = P.deckhouse_h, zh = f => P.hull_zeta0 * Math.max(0.5, f);
  for (let n = 2; n <= 14; n++) {
    const f = P.hull_f_v2 * (n - 1) ** P.hull_f_v_exponent, e = beam(n, xe), d = beam(n, xd), m = P.hull_mass / 4;
    const g = 1 / (1 + 0); M.push({name: `hull vertical ${n}-node`, f, z: zh(f), m, src: () => ['Mv', e.dw / P.hull_length], src2: ['Fv', e.w], rec: {hull: [0, 0, e.w * g], deckhouse: [0, -d.dw / P.hull_length * hd, d.w], gallery: [0, -e.dw / P.hull_length * h, e.w]}});
  }
  for (let n = 1; n <= 8; n++) {
    const f = P.hull_f_t1 * n ** 1.05, c = x => Math.cos(n * Math.PI * x);
    M.push({name: `hull torsion ${n}-node`, f, z: zh(f), m: P.hull_J / 2, src: () => ['H', c(xe)], rec: {deckhouse: [c(xd) * hd, 0, 0], hull: [c(xe) * 10, 0, 0], gallery: [c(xe) * 12, 0, 0]}});
  }
  M.push({name: 'thrust block', f: P.thrust_block_f, z: 0.04, m: P.engine_mass * 1.6, src: () => ['Thrust', 1], rec: {gallery: [0, 1, 0], hull: [0, 0.15, 0]}});
  M.push({name: 'deckhouse fore-aft', f: P.deckhouse_f, z: P.deckhouse_zeta, m: P.deckhouse_mass, src: () => ['Thrust', 0.03], rec: {deckhouse: [0, 1, 0]}});
  return M;
}
/**
 * What a person feels. before/after: results of engine(). tCut: moment of the change. thrustBefore/After: complex thrust harmonics (N), from torsion.
 * Returns sampler at(t) -> {gallery, hull, deckhouse}[{d,v,a}] in m, m/s, m/s2 with components [X,Y,Z], time arrays, and weighted r.m.s. velocities.
 */
export function shake(params, opt) {
  const P = need(params), E0 = opt.before, E1 = opt.after ?? E0, tc = opt.tCut ?? 0, M = shakeModes(P, opt), K = 28, places = ['gallery', 'hull', 'deckhouse'];
  const thr = E => { const T = P.propeller_thrust * (E.rpm / P.rpm) ** 2, a = Array.from({length: K + 1}, () => [0, 0]); a[P.propeller_blades] = [T * P.propeller_thrust_ripple, 0]; a[2 * P.propeller_blades] = [T * P.propeller_thrust_ripple * 0.25, 0]; return a; };
  const th0 = opt.thrustBefore ?? thr(E0), th1 = opt.thrustAfter ?? thr(E1);
  // expected response over the uncertainty of each natural frequency (opt.spread:false trusts the nominal one)
  const SP = opt.spread !== false, H = (m, x, W) => { const wn = TAU * m.f * x; return [m.m * (wn * wn - W * W), m.m * 2 * m.z * wn * W]; };
  const drive = (E, th, m) => { const [nm, g] = m.src(E), h = nm === 'Thrust' ? th : E.harm[nm], w = E.rpm * TAU / 60, out = [];
    for (let k = 1; k <= K; k++) { let f = h[k] ? [h[k][0] * g, h[k][1] * g] : [0, 0]; if (m.src2 && E.harm[m.src2[0]][k]) { const q = E.harm[m.src2[0]][k]; f = [f[0] + q[0] * m.src2[1], f[1] + q[1] * m.src2[1]]; }
      if (mag(f) < 1e-9) continue; const W = k * w; let q = cd(f, H(m, 1, W)); if (SP) { const s = /^engine/.test(m.name) ? P.mode_spread_engine : P.mode_spread_hull; let a = 0; for (let i = 0; i < 21; i++) a += 1 / mag(H(m, 1 + s * (i / 10 - 1), W)) / 21; const g = a * mag(H(m, 1, W)); q = [q[0] * g, q[1] * g]; } out.push({k, W, q}); } return out; };
  const D0 = M.map(m => drive(E0, th0, m)), D1 = M.map(m => drive(E1, th1, m));
  const steady = (D, t) => { let d = 0, v = 0, a = 0; for (const {W, q} of D) { const c = Math.cos(W * t), s = Math.sin(W * t), re = q[0] * c - q[1] * s, im = q[0] * s + q[1] * c; d += re; v -= W * im; a -= W * W * re; } return [d, v, a]; };
  const free = M.map((m, i) => { const a = steady(D0[i], tc), b = steady(D1[i], tc), wn = TAU * m.f, wd = wn * Math.sqrt(1 - m.z * m.z), A = a[0] - b[0]; return {A, B: (a[1] - b[1] + m.z * wn * A) / wd, s: m.z * wn, wd}; });
  const modal = (i, t) => { if (t < tc || E0 === E1) return steady(D0[i], t); const y = steady(D1[i], t), f = free[i], u = t - tc, e = Math.exp(-f.s * u); if (e < 1e-6) return y;
    const c = Math.cos(f.wd * u), s = Math.sin(f.wd * u), d = e * (f.A * c + f.B * s), dc = e * ((-f.s * f.A + f.wd * f.B) * c + (-f.s * f.B - f.wd * f.A) * s), wn2 = f.s * f.s + f.wd * f.wd; return [y[0] + d, y[1] + dc, y[2] - 2 * f.s * dc - wn2 * d]; };
  const at = t => { const o = {}; for (const p of places) o[p] = {d: [0, 0, 0], v: [0, 0, 0], a: [0, 0, 0]}; M.forEach((m, i) => { const q = modal(i, t); for (const p of places) { const r = m.rec[p]; if (r) for (let c = 0; c < 3; c++) if (r[c]) { o[p].d[c] += r[c] * q[0]; o[p].v[c] += r[c] * q[1]; o[p].a[c] += r[c] * q[2]; } } }); return o; };
  const levels = (D, E) => { const o = {}; for (const p of places) { const per = [0, 1, 2].map(c => { const byK = []; for (let k = 1; k <= K; k++) { let z = [0, 0]; M.forEach((m, i) => { const r = m.rec[p]?.[c]; if (!r) return; const e = D[i].find(x => x.k === k); if (e) { z[0] += e.q[0] * r * e.W; z[1] += e.q[1] * r * e.W; } }); byK.push(mag(z) / Math.SQRT2); }
      const f1 = E.rpm / 60; return {rms: Math.hypot(...byK), weighted: Math.hypot(...byK.map((v, i) => (i + 1) * f1 < 1 ? 0 : v * weightV((i + 1) * f1))), byOrder: byK}; });
    const w = Math.max(...per.map(x => x.weighted)), axis = per.findIndex(x => x.weighted === w); o[p] = {axes: per, weighted: w, axis: 'XYZ'[axis], band: band(w, p === 'gallery' ? BANDS.work : BANDS.crew)};
    if (p === 'gallery') { const all = per.flatMap(x => x.byOrder.map((v, i) => [v * Math.SQRT2, i + 1])).reduce((a, b) => b[0] > a[0] ? b : a), k = all[0]; Object.assign(o[p], {worstOrderPeak: k, worstOrder: all[1], engineZone: k < BANDS.engine[0] ? 'I acceptable' : k <= BANDS.engine[1] ? 'II may annoy or harm connected structures' : 'III not acceptable'}); } } return o; };
  const res = {modes: M.map(({name, f, z}) => ({name, f, z})), at, before: levels(D0, E0), after: levels(D1, E1)};
  if (opt.duration) { const dt = opt.dt ?? 0.01, n = Math.round(opt.duration / dt); res.t = Float64Array.from({length: n}, (_, i) => i * dt); for (const p of places) res[p] = {d: [], v: [], a: []}; for (let i = 0; i < n; i++) { const s = at(i * dt); for (const p of places) for (const q of ['d', 'v', 'a']) res[p][q].push(s[p][q]); } }
  return res;
}
export const _util = {rms, mean};
