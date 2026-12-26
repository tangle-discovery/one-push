// cycle.js - closed cycle of a uniflow two-stroke crosshead diesel, with its turbocharger.
// Dependency-free ES module. SI inside. See model/README.md.

// ---------------------------------------------------------------- units and parameters
const UNIT = { mm: 1e-3, bar: 1e5, 'bar abs': 1e5, kW: 1e3, 'MJ/kg': 1e6, '1/min': 1, 'g/kWh': 1, 'bar s/m': 1e5, 'mm2': 1e-6 };

/** Flatten one or more {key:{value,unit}} tables (later ones win) into {key: SI number}.
 *  Bare numbers are taken as SI. Angles stay in degrees, speed in 1/min, bsfc in g/kWh. */
export function loadParams(...tables) {
  const o = {};
  for (const t of tables) for (const k in t) {
    const e = t[k];
    if (k[0] === '_' || k === 'engine') continue;
    if (e && typeof e === 'object' && !Array.isArray(e) && 'value' in e) {
      const f = UNIT[e.unit] ?? 1;
      o[k] = typeof e.value === 'number' ? e.value * f : Array.isArray(e.value) ? e.value.map(v => typeof v === 'number' ? v * f : v) : e.value;
    } else o[k] = e;
  }
  o._flat = true;
  return o;
}

// ---------------------------------------------------------------- gas properties
// NASA 7-term polynomials (GRI-Mech 3.0 set). [low 200-1000 K], [high 1000-3500 K]
const NASA = {
  N2: [28.0134, [3.298677, 0.0014082404, -3.963222e-6, 5.641515e-9, -2.444854e-12], [2.92664, 0.0014879768, -5.68476e-7, 1.0097038e-10, -6.753351e-15]],
  O2: [31.998, [3.78245636, -0.00299673416, 9.84730201e-6, -9.68129509e-9, 3.24372837e-12], [3.28253784, 0.00148308754, -7.57966669e-7, 2.09470555e-10, -2.16717794e-14]],
  AR: [39.95, [2.5, 0, 0, 0, 0], [2.5, 0, 0, 0, 0]],
  CO2: [44.009, [2.35677352, 0.00898459677, -7.12356269e-6, 2.45919022e-9, -1.43699548e-13], [3.85746029, 0.00441437026, -2.21481404e-6, 5.23490188e-10, -4.72084164e-14]],
  H2O: [18.015, [4.19864056, -0.0020364341, 6.52040211e-6, -5.48797062e-9, 1.77197817e-12], [3.03399249, 0.00217691804, -1.64072518e-7, -9.7041987e-11, 1.68200992e-14]],
};
const RU = 8314.462, T0 = 298.15, DT = 5, NT = 681; // table 200..3600 K
const cpR = (a, T) => a[0] + T * (a[1] + T * (a[2] + T * (a[3] + T * a[4])));
const hRi = (a, T) => T * (a[0] + T * (a[1] / 2 + T * (a[2] / 3 + T * (a[3] / 4 + T * a[4] / 5))));
const hR = (a, T) => T <= 1000 ? hRi(a[1], T) - hRi(a[1], T0) : hRi(a[2], T) - hRi(a[2], 1000) + hRi(a[1], 1000) - hRi(a[1], T0);

/** Gas model for one fuel: tables of sensible internal energy u(T) = h(T)-h(298) - R T, per kg,
 *  for dry air, stoichiometric products and water vapour. */
export function makeGas(C, H) {
  const xair = { N2: 0.7808, O2: 0.2095, AR: 0.0097 };
  let Ma = 0; for (const s in xair) Ma += xair[s] * NASA[s][0];
  const o2 = C / 12.011 + H / 4.032;               // kmol O2 per kg fuel
  const AF = o2 / xair.O2 * Ma;                    // kg air per kg fuel
  const n = { CO2: C / 12.011, H2O: H / 2.016, N2: o2 * xair.N2 / xair.O2, AR: o2 * xair.AR / xair.O2 };
  let nt = 0, mt = 0; for (const s in n) { nt += n[s]; mt += n[s] * NASA[s][0]; }
  const xpr = {}; for (const s in n) xpr[s] = n[s] / nt;
  const Mp = mt / nt;
  const tab = (x, M) => {
    const u = new Float64Array(NT + 1);
    for (let i = 0; i <= NT; i++) { const T = 200 + i * DT; let h = 0; for (const s in x) h += x[s] * hR(NASA[s], T); u[i] = RU / M * (h - T); }
    return u;
  };
  return { AF, Ra: RU / Ma, Rp: RU / Mp, Rw: RU / 18.015, ua: tab(xair, Ma), up: tab(xpr, Mp), uw: tab({ H2O: 1 }, 18.015), xpr, Ma, Mp };
}
// u at T for mass fractions xb (stoich products), xw (water vapour), rest dry air
function uMix(g, T, xb, xw) {
  let f = (T - 200) / DT; if (f < 0) f = 0; else if (f > NT - 1) f = NT - 1;
  const i = f | 0; f -= i; const xa = 1 - xb - xw;
  const { ua, up, uw } = g;
  return xa * (ua[i] + f * (ua[i + 1] - ua[i])) + xb * (up[i] + f * (up[i + 1] - up[i])) + (xw ? xw * (uw[i] + f * (uw[i + 1] - uw[i])) : 0);
}
function cvMix(g, T, xb, xw) {
  let i = ((T - 200) / DT) | 0; if (i < 0) i = 0; else if (i > NT - 1) i = NT - 1;
  const { ua, up, uw } = g;
  return ((1 - xb - xw) * (ua[i + 1] - ua[i]) + xb * (up[i + 1] - up[i]) + xw * (uw[i + 1] - uw[i])) / DT;
}
function TofU(g, u, xb, xw, T) {
  for (let k = 0; k < 6; k++) { const d = (uMix(g, T, xb, xw) - u) / cvMix(g, T, xb, xw); T -= d; if (T < 210) T = 210; else if (T > 3580) T = 3580; if (d < 0.01 && d > -0.01) break; }
  return T;
}
const Rmix = (g, xb, xw) => g.Ra + xb * (g.Rp - g.Ra) + xw * (g.Rw - g.Ra);

// isentropic orifice flow, kg/s per m2; linear below 0.3 % pressure difference so the ODE stays smooth
function orifice(p1, T1, R, k, p2) {
  let r = p2 / p1; if (r >= 1) return 0;
  const rl = 0.997; let s = 1; if (r > rl) { s = (1 - r) / (1 - rl); r = rl; }
  const rc = 0.7083 - 0.1287 * k; if (r < rc) r = rc; // critical ratio, linear fit good to 2e-4 for k = 1.25..1.42
  const a = Math.exp(Math.log(r) / k);
  return s * p1 / Math.sqrt(R * T1) * a * Math.sqrt(2 * k / (k - 1) * (1 - r / a));
}
// turbine: stator and rotor in series share the expansion, so the swallowing still rises
// where a single nozzle would already be choked. p2 = pressure after the turbine.
// split = share of the expansion (log pressure) in the stator: 0.5 is equal halves, 1 a single nozzle.
const turbineFlow = (p1, T1, R, k, p2, split) => orifice(p1, T1, R, k, p1 * Math.pow(p2 / p1, split));
const lerp = (xs, ys, x) => { if (x <= xs[0]) return ys[0]; for (let i = 1; i < xs.length; i++) if (x <= xs[i]) return ys[i - 1] + (ys[i] - ys[i - 1]) * (x - xs[i - 1]) / (xs[i] - xs[i - 1]); return ys[ys.length - 1]; };
const clamp = (x, a, b) => x < a ? a : x > b ? b : x;
const D2R = Math.PI / 180, NZ = 16;

// ---------------------------------------------------------------- geometry
export function geometry(P) {
  const B = P.bore, S = P.stroke, r = S / 2, L = P.rod_length, A = Math.PI / 4 * B * B;
  const x = th => { const s = Math.sin(th * D2R); return r * (1 - Math.cos(th * D2R)) + L - Math.sqrt(L * L - r * r * s * s); };
  const Vc = A * S / (P.compression_ratio_geom - 1);
  return { B, S, r, L, A, Vc, Vs: A * S, x, V: th => Vc + A * x(th), xPort: x(P.scav_port_open) };
}

// ---------------------------------------------------------------- another engine from this one
const bmepOf = w => w.bmep ?? Infinity;
/** A different uniflow two-stroke by similarity from a known one. Give what you know in `want` (SI, rpm in 1/min, bmep in Pa):
 *  bore, stroke, rpm, bmep, n_cyl, p_max, p_scav, or any other parameter by name. The rest is scaled:
 *  lengths across the cylinder with bore, along it with stroke, hole area with fuel per second, valve times with 1/rpm.
 *  Turbine area and injection timing are matched afresh on the first simulate(). Combustion and heat-transfer constants are kept:
 *  far from the parent engine (bore ratio beyond about 3) treat the answer as a first sketch. */
export function scaleEngine(P, want) {
  if (want.bore > 3 || want.stroke > 10 || (bmepOf(want) < 1e4)) throw new Error('scaleEngine: use SI units: bore 0.5 (m, not mm), bmep 19.5e5 (Pa, not bar)');
  const { bmep, ...w } = want, Q = { ...P, ...w, _flat: true }, b = Q.bore / P.bore, l = Q.stroke / P.stroke, n = Q.rpm / P.rpm;
  const V = P => Math.PI / 4 * P.bore ** 2 * P.stroke, m0 = P.power_cyl / V(P) / P.rpm * 60;
  if (!('power_cyl' in w)) Q.power_cyl = (bmep ?? m0) * V(Q) * Q.rpm / 60;
  const q = Q.power_cyl / P.power_cyl, mep = Q.power_cyl / V(Q) / Q.rpm * 60 / m0, set = (k, v) => { if (!(k in w)) Q[k] = v; };
  set('rod_length', P.rod_length * l); for (const k of ['exhaust_valve_d', 'exhaust_valve_lift', 'stem_d', 'valve_burn_width', 'valve_burn_depth', 'ring_stuck_gap']) set(k, P[k] * b);
  for (const k of ['exh_t_open', 'exh_t_close', 'inj_ramp', 'premix_tau', 'delay_phys', 'worn_drop_time']) set(k, P[k] / n);
  set('nozzle_area', P.nozzle_area * q); set('leak_area', P.leak_area * b * b); set('k_swirl', P.k_swirl * (l * n) ** 2);
  for (const k of ['R_crown', 'R_cover', 'R_liner_top', 'R_liner_low', 'R_valve']) set(k, P[k] * b);
  const vol = V(Q) * Q.n_cyl / V(P) / P.n_cyl; set('V_exh_rec', P.V_exh_rec * vol); set('V_scav_rec', P.V_scav_rec * vol);
  set('p_scav', P.p_scav * mep); const flow = q * Q.n_cyl / P.n_cyl * (P.n_turbochargers || 1) / (Q.n_turbochargers || 1); set('tc_wheel_d', P.tc_wheel_d * Math.sqrt(flow));
  set('fuel_limit', 2); set('turbine_area', null); set('vit_soi', null); return Q;
}

// ---------------------------------------------------------------- control settings against load
function settings(P, load, rpm) {
  const f = clamp((load - 0.25) / 0.75, 0, 1), degs = 6 * rpm;
  return {
    soi: lerp(P.vit_load, P.vit_soi, load), evc: P.exh_close - lerp(P.evc_load, P.evc_adv, load), evo: P.exh_open,
    rail: P.rail_p_low + f * (P.rail_p - P.rail_p_low), dOpen: P.exh_t_open * degs, dClose: P.exh_t_close * degs,
  };
}

// ---------------------------------------------------------------- exhaust valve
/** Geometric opening of the scavenge ports on the bore, m2, with `u` metres of them uncovered. With `scav_port_area` (a table of the drawn liner: uncovered_mm, area_m2, bore_mm, stroke_mm),
 *  width scaled with bore and height with stroke. Without it: a slot of constant width, `scav_port_width_frac` of the circumference. */
export function portOpening(P) {
  const t = P.scav_port_area;
  if (!t) { const w = P.scav_port_width_frac * Math.PI * P.bore; return u => w * u; }
  const b = P.bore * 1e3 / t.bore_mm, l = P.stroke * 1e3 / t.stroke_mm, U = t.uncovered_mm.map(v => v * l / 1e3), A = t.area_m2.map(v => v * b * l), n = U.length; let i = 1;
  return u => { while (i < n - 1 && u > U[i]) i++; while (i > 1 && u < U[i - 1]) i--; const f = (u - U[i - 1]) / (U[i] - U[i - 1]); return A[i - 1] + (f < 1 ? f : 1) * (A[i] - A[i - 1]); };
}
/** Geometric opening, m2, at a lift in m. With `exhaust_valve_area` (a table of the drawn valve: lift_mm, area_m2, disc_d_mm) the narrowest way between
 *  spindle, seat and cage, scaled by similarity to disc diameter dv. Without it: the smaller of curtain and disc area less stem, which is too large where the seat bore is narrower than the disc. */
export function valveOpening(P, dv = P.exhaust_valve_d) {
  const t = P.exhaust_valve_area;
  if (!t) { const curt = Math.PI * dv * Math.cos(P.valve_seat_angle * D2R), throat = Math.PI / 4 * (dv * dv - P.stem_d * P.stem_d); return l => Math.min(curt * l, throat); }
  const k = dv / (t.disc_d_mm / 1e3), L = t.lift_mm.map(v => v * k / 1e3), A = t.area_m2.map(v => v * k * k), n = L.length; let i = 1;
  return l => { while (i < n - 1 && l > L[i]) i++; while (i > 1 && l < L[i - 1]) i--; const f = (l - L[i - 1]) / (L[i] - L[i - 1]); return A[i - 1] + (f < 1 ? f : 1) * (A[i] - A[i - 1]); };
}

// ---------------------------------------------------------------- one cylinder, one revolution
// Starts at exhaust opening. st: state carried between revolutions. bc: receivers. Fc: cylinder faults. Fills traces tr.
// Every rate is evaluated at the half step, with pressure and temperature extrapolated from the last step (second order).
function runCylinder(P, G, gas, st, bc, set, rpm, mf, Fc, tr, N, sub) {
  const dth = 360 / N, w = 6 * rpm, i0 = Math.ceil(set.evo / dth - 1e-9);
  const cm = 2 * G.S * rpm / 60, { A, Vc, S } = G;
  const Lmax = P.exhaust_valve_lift, dv = P.exhaust_valve_d;
  const opening = valveOpening(P, dv);
  const ports = portOpening(P), xP = G.xPort;
  const Aleak = P.leak_area + Fc.ringArea, Avl = Fc.valveArea;
  const Acr = A * P.crown_area_factor, Avf = A * P.valve_area_frac, Acvo = A * P.cover_area_factor - Avf;
  const soi = set.soi + Fc.injTiming, rhoF = P.fuel_rho, Anoz = P.nozzle_area * P.nozzle_cd * Fc.nozzleArea, rail = set.rail * Fc.rail;
  const AF = gas.AF, k0 = P.k_swirl * (rpm / P.rpm) ** 2, mixC = P.mix_c * Fc.mix, hW = P.wall_h, wW = 0.8 * Math.log(cm + 1.4);
  const zlen = S / NZ, dAz = Math.PI * G.B * zlen, Tz = st.Tz, Tcr = st.Tcr, Tcv = st.Tcv, Tva = st.Tva;
  const dHfuel = P.LHV + 2000 * (373 - T0), TS = bc.TS + Fc.dTS, xbS = bc.xbS + Fc.xbS;
  const hSin = uMix(gas, TS, xbS, bc.xwS) + Rmix(gas, xbS, bc.xwS) * TS - bc.liq * 2.44e6;
  const { evo, evc, dOpen, dClose } = set, rp = bc.ripple;
  let m = st.m, mb = st.mb, mw = st.mw, U = st.U, T = st.T, mR = m, TR = T, xR = mb / m;
  let W = 0, mExh = 0, HExh = 0, mIn = 0, mLeak = 0, HLeak = 0, Qw = 0, qCr = 0, qCv = 0, qVa = 0, qRg = 0, seatP = 0, Hin = 0, Hf = 0, mbExh = 0, burnt = 0;
  const qz = tr.qz; qz.fill(0);
  let inj = 0, wet = 0, delay = 0, tIgn = NaN, Ek = 0, pre = 0, ignited = false, injEnd = 0;
  let V1 = 1, p1 = 1, trapped = m, purity0 = 0, pcomp = 0, pEvc = 0, pEvo = 0;
  let V = Vc + A * G.x(i0 * dth), p = m * Rmix(gas, mb / m, mw / m) * T / V, pmax = 0, thpm = 0, xa = G.x(i0 * dth);
  let gp = 0, gT = 0; // last pressure and temperature slope, per degree
  const mDrip = Fc.drip * mf, mMain = mf - mDrip, hHalf = [0, 0];
  pEvo = p; const TEvo = T;
  for (let n = 0; n < N; n++) {
    const io = (i0 + n) % N, th0 = io * dth, late = i0 + n >= N;
    const gx = !late && th0 <= evc + 1, fire = th0 > 345 || (late && th0 < 50), burn = fire || late;
    const ns = Math.max(1, Math.round(0.999 * dth * sub * (gx ? 2 : fire ? 2 : 1))), h = dth / ns, dt = h / w;
    const pSr = bc.pS + rp.S[io], pEr = bc.pE + rp.E[io];
    let aF = 0, aB = 0, aE = 0, aS = 0, q1 = 0, q2 = 0, q3 = 0;
    tr.p[io] = p; tr.T[io] = T; tr.V[io] = V; tr.x[io] = xa; tr.purity[io] = 1 - mb / m; tr.m[io] = m;
    for (let s = 0; s < ns; s++) {
      const th = th0 + s * h, thm = th + h / 2, a1 = thm * D2R, a2 = (th + h) * D2R;
      const s1 = Math.sin(a1), s2 = Math.sin(a2), rr = G.r, LL = G.L;
      const xm = rr * (1 - Math.cos(a1)) + LL - Math.sqrt(LL * LL - rr * rr * s1 * s1);
      const xe = rr * (1 - Math.cos(a2)) + LL - Math.sqrt(LL * LL - rr * rr * s2 * s2);
      const dV = A * (xe - xa), Vm = Vc + A * xm, sg = th >= 180 ? th - 360 : th;
      const pm = Math.max(p + 0.5 * h * gp, 0.5 * p), Tm = Math.max(T + 0.5 * h * gT, 0.7 * T);
      const xb = mb / m, xw = mw / m, R = Rmix(gas, xb, xw), kg = 1 + R / cvMix(gas, Tm, xb, xw);
      // ---- flows
      let dmE = 0, dHE = 0, dmbE = 0, dmRE = 0, dmS = 0, dHS = 0, dmbS = 0, dmwS = 0, dmL = 0, dHL = 0, lf = 0;
      if (gx) {
        const a = (thm - evo) / dOpen, b = (evc - thm) / dClose; let y = a < b ? a : b;
        if (y > 0) { if (y > 1) y = 1; lf = Lmax * y * y * (3 - 2 * y); }
        if (s === 0) tr.lift[io] = lf;
      } else tr.lift[io] = 0;
      const Aex = P.exh_cd * opening(lf) + Avl;
      if (Aex > 0) {
        if (pm > pEr) {
          const f = mR > 0 ? Math.min(mR / (0.03 * m), 1) : 0; // hand-over from residual zone to mixed zone
          let TM = Tm, xM = xb; if (f < 1) { const mM = m - mR; TM = clamp((m * Tm - mR * TR) / mM, Math.min(TS, 280), Math.max(TR, Tm)); xM = clamp((mb - mR * xR) / mM, 0, 1); }
          dmE = Aex * orifice(pm, f * TR + (1 - f) * TM, R, kg, pEr) * dt;
          const g = Math.min(f, mR / (dmE + 1e-12)), TE = g * TR + (1 - g) * TM, xE = g * xR + (1 - g) * xM; // never draw more residual than there is
          dHE = dmE * (uMix(gas, TE, xE, xw) + Rmix(gas, xE, xw) * TE); dmbE = dmE * xE; dmRE = dmE * g;
        } else { dmE = -Aex * orifice(pEr, bc.TE, R, kg, pm) * dt; dHE = dmE * bc.hE; dmbE = dmE * bc.xE; // back-flow joins the gas under the valve
          const mb2 = mR - dmE; if (mb2 > 1e-9) { TR = (mR * TR - dmE * bc.TE) / mb2; xR = (mR * xR - dmE * bc.xE) / mb2; } dmRE = dmE; }
      }
      const po = xm - xP;
      if (po > 0) {
        const As = P.scav_cd * ports(po);
        if (pSr >= pm) { dmS = As * orifice(pSr, TS, gas.Ra, 1.4, pm) * dt; dHS = dmS * hSin; dmbS = dmS * xbS; dmwS = dmS * bc.xwS; }
        else { dmS = -As * orifice(pm, Tm, R, kg, pSr) * dt; dHS = dmS * (uMix(gas, Tm, xb, xw) + R * Tm); dmbS = dmS * xb; dmwS = dmS * xw; }
      } else if (Aleak > 0) { dmL = Aleak * orifice(pm, Tm < 900 ? Tm : 900, R, kg, pSr) * dt; dHL = dmL * (uMix(gas, Tm, xb, xw) + R * Tm);
        if (Fc.ringArea > 0) { // gas past a stuck pack leaves part of its heat on the way: half to the piston's ring belt, half to the liner beside it (two zones, about the pack's height)
          const zr = Math.min(Math.floor(xm / zlen), NZ - 2), dq = P.ring_leak_heat * dmL * Fc.ringArea / Aleak * (cvMix(gas, Tm, xb, xw) + R) * (Tm - Tz[zr]);
          qRg += dq; qz[zr] += 0.25 * dq / dAz; qz[zr + 1] += 0.25 * dq / dAz;
        }
      }
      if (lf <= 0 && pm > pEr) seatP += Math.pow((pm - pEr) / 1e5, 0.95) * dt; // gas pressure holds the valve on its seat, and contact conducts as pressure^0.95
      // ---- fuel: injection from rail pressure and hole area, delay, prepared fuel, then mixing-controlled burning
      let dmB = 0;
      if (burn && mf > 0) {
        let dmF = 0, dEk = 0, dtb = dt; // dtb: burning time inside this step
        if (sg + h > soi && inj < mMain) {
          const part = sg < soi ? (sg + h - soi) / h : 1, v2 = 2 * Math.max(rail - pm, 0) / rhoF;
          const open = Math.min(((sg + h - soi) - 0.5 * part * h) / w / P.inj_ramp, 1); // needle and rail wave: the rate builds up
          dmF = Math.min(Anoz * open * Math.sqrt(v2) * rhoF * dt * part, mMain - inj); dEk = P.mix_ke * 0.5 * dmF * v2; injEnd = sg + h;
        } else if (mDrip > 0 && inj >= mMain && inj < mf) { dmF = Math.min(mDrip / (25 / w) * dt, mf - inj); injEnd = sg + h; }
        inj += dmF; aF += dmF;
        if (Fc.coarse > 0) wet = (wet + Fc.coarse * dmF) * Math.exp(-dt / P.worn_drop_time); // fuel still in big drops, not yet vapour: it burns on into the expansion
        if (inj > 0) {
          if (!ignited) {
            const live = delay === 0 && dmF > 0 && sg < soi ? (sg + h - soi) / h * dt : dt, dd = live / (P.delay_phys + 3.45e-3 * Math.pow(pm / 1e5, -1.02) * Math.exp(2100 / Tm));
            delay += dd;
            if (delay >= 1) { dtb = (delay - 1) / dd * live; ignited = true; pre = inj; p1 = p; V1 = V; tIgn = sg; }
          }
          if (ignited) {
            const Lc = Math.cbrt(Vm), mj = inj * (1 + P.mix_lambda * AF), k = (Ek + 0.5 * dEk) / mj, avail = inj - burnt;
            const rate = mixC * Math.sqrt(k + k0) / Lc * (1 - xb);
            let dP = 0; if (pre > 0) { dP = pre * (1 - Math.exp(-dtb / P.premix_tau)); pre -= dP; if (pre < 1e-9) pre = 0; }
            dmB = Math.min(dP + Math.max(avail - 0.5 * dmF - pre - dP - wet, 0) * (1 - Math.exp(-rate * dtb)), avail);
            Ek -= Math.min(P.mix_diss * k * Math.sqrt(k) / Lc * mj * dt, Ek + 0.5 * dEk);
          }
        }
        Ek += dEk; burnt += dmB; aB += dmB;
      }
      // ---- heat to walls: Hohenberg 1979. Woschni's combustion term, (p - motored p) / p1, was dropped: it grows threefold when
      // injection is advanced at part load, and the makers' jacket-water heat does not (validation/cycle/heat_balance.md)
      const hc = hW * Math.exp(0.8 * Math.log(pm * 1e-5) - 0.4 * Math.log(Tm) - 0.06 * Math.log(Vm) + wW);
      const fc = hc * (Tm - Tcr), fv = hc * (Tm - Tva), fo = hc * (Tm - Tcv), nzf = xm / zlen; let sumL = 0;
      for (let z = 0; z < nzf && z < NZ; z++) { const f = nzf - z, q = hc * (f < 1 ? f : 1) * (Tm - Tz[z]); qz[z] += q * dt; sumL += q; }
      qCr += fc * dt; qVa += fv * dt; qCv += fo * dt;
      const dQ = (fc * Acr + fv * Avf + fo * Acvo + sumL * dAz) * dt;
      // ---- balances
      const mN = m + dmS - dmE - dmL + dmB, mbN = mb + dmbS - dmbE - dmL * xb + dmB * (1 + AF), mwN = mw + dmwS - (dmE + dmL) * xw;
      const VN = V + dV, xbN = mbN / mN, xwN = mwN / mN, RN = Rmix(gas, xbN, xwN), dHf = dmB * dHfuel;
      const Ua = U + dHS - dHE - dHL + dHf - dQ;
      let TN = TofU(gas, (Ua - pm * dV) / mN, xbN, xwN, T), pN = mN * RN * TN / VN; const pa = 0.5 * (p + pN);
      U = Ua - pa * dV; TN = TofU(gas, U / mN, xbN, xwN, TN); pN = mN * RN * TN / VN; W += pa * dV;
      if (gx) { // residual zone: expands with the cylinder, leaves first, and is entrained by the fresh jet
        TR = clamp(TR * Math.exp((kg - 1) / kg * Math.log(pN / p)), 300, 2500);
        mR -= dmRE + (dmS > 0 ? 2 * P.scav_mix * dmS : -dmS) * mR / m; if (mR < 0) mR = 0;
      }
      mExh += dmE; HExh += dHE; mbExh += dmbE; mIn += dmS; Hin += dHS; mLeak += dmL; HLeak += dHL; Qw += dQ; Hf += dHf;
      aE += dmE; aS += dmS; q1 += fc * dt; q2 += hc * (Tm - Tz[0]) * dt; q3 += fo * dt;
      gp = (pN - p) / h; gT = (TN - T) / h;
      m = mN; mb = mbN; mw = mwN; T = TN; p = pN; V = VN; xa = xe;
      if (p > pmax) { pmax = p; thpm = sg + h; }
      if (th < evc && th + h >= evc) { trapped = m; purity0 = 1 - mb / m; pEvc = p; }
    }
    const DTs = dth / w;
    if (io === N - 1) pcomp = p;
    tr.mdotFuel[io] = aF / DTs; tr.hrr[io] = aB * P.LHV / DTs; tr.xb[io] = mf > 0 && (burn || !gx) ? burnt / mf : 0; tr.mdotExh[io] = aE / DTs; tr.mdotScav[io] = aS / DTs;
    tr.qCr[io] = q1 / DTs; tr.qLi[io] = q2 / DTs; tr.qCv[io] = q3 / DTs; tr.portArea[io] = P.scav_cd * ports(Math.max(tr.x[io] - xP, 0));
  }
  HLeak -= qRg; Qw += qRg; // out of the leaking gas, into the walls
  // compression pressure is the motored one: extrapolate from the state just before ignition if the charge lit before TDC
  if (ignited && tIgn < 0) pcomp = p1 * Math.pow(V1 / Vc, 1.35);
  const per = 60 / rpm, next = (Tw, q, Tc, R) => Tw + 0.7 * (Tc + q / per * R - Tw) / (1 + 0.7 * R * 300); // wall temperature from cycle-mean flux; the divisor damps the film feedback
  // the valve cools through its seat: part of the resistance is the contact, which carries less heat when lower cylinder pressure presses it less
  const Rv = P.R_valve * (1 + P.seat_contact_share * (Math.pow(P.seat_contact_p / 1e5, 0.95) / Math.max(seatP / per, 1) - 1));
  st.Tcr = next(Tcr, qCr, P.T_cool_crown + Fc.dTcrown, P.R_crown); st.Tcv = next(Tcv, qCv, P.T_cool_cover, P.R_cover); st.Tva = next(Tva, qVa, P.T_seat, Rv);
  for (let z = 0; z < NZ; z++) { const f = clamp((z + 0.5) / NZ / P.liner_cooled_frac - 0.5, 0, 1); Tz[z] = next(Tz[z], qz[z], P.T_cool_liner - Fc.dTliner, P.R_liner_top + f * (P.R_liner_low - P.R_liner_top)); }
  st.m = m; st.mb = mb; st.mw = mw; st.U = U; st.T = T;
  return { W, mExh, HExh, mbExh, mIn, Hin, mLeak, HLeak, Qw, Hf, pmax, thpm, pcomp, trapped, purity0, soi, injEnd, tIgn, burnt, pEvc, pEvo, TEvo, qCr: qCr / per, qCv: qCv / per, qVa: qVa / per, qRg: qRg / per, seatP: Math.pow(seatP / per, 1 / 0.95) };
}

// ---------------------------------------------------------------- two-zone temperatures and NO (after the converged cycle)
// Energy taken up by dissociation of near-stoichiometric products, J/kg: fit to Cantera GRI-3.0 equilibrium,
// 1800-3000 K, 50-145 bar, lambda 1.0-1.3, rms 9 kJ/kg (analysis/cycle/fit_dissociation.py)
const hDiss = (T, p, lam) => 7.2186e8 * Math.exp(-22131.7 / T) * Math.pow(p / 1e7, -0.3075) * Math.pow(lam, -1.588);
function twoZone(P, G, gas, tr, r, N, rpm) {
  const dth = 360 / N, Tu = tr.Tunburnt, Tb = tr.Tburn, dt = dth / (6 * rpm), NP = 24;
  Tu.set(tr.T); Tb.set(tr.T); if (!(r.burnt > 0)) return { NO: 0, TbMax: 0 };
  const s0 = Math.round(((r.soi + 360) % 360) / dth) % N, xb0 = 1 - tr.purity[s0], ma0 = tr.m[s0];
  let tu = tr.T[s0], p0 = tr.p[s0], mfb = 0, TbMax = 0;
  const fl = Math.min(P.flame_loss * P.rpm / rpm, 0.4); // radiated while it burns: grows with residence time
  const pk = []; // parcels of burnt gas: {mf, lam, T, no (kmol)}
  const nEnd = Math.round((P.exh_open - r.soi) / dth), q = r.burnt / NP;
  const hAir = T => uMix(gas, T, xb0, 0) + Rmix(gas, xb0, 0) * T;
  let acc = 0;
  for (let n = 1; n < nEnd; n++) {
    const i = (s0 + n) % N, p = tr.p[i], cv = cvMix(gas, tu, xb0, 0), R = Rmix(gas, xb0, 0);
    tu = Math.max(tu * Math.pow(p / p0, R / (cv + R)), 300); 
    const dmf = tr.hrr[(i + N - 1) % N] * dt / P.LHV; mfb += dmf; acc += dmf;
    const ha = hAir(tu);
    if (acc >= q || (acc > 0 && mfb > 0.999 * r.burnt)) { // new parcel burns at lambda 1.0 against the unburnt charge
      pk.push({ mf: acc, lam: P.nox_lambda0, h: (P.LHV * (1 - fl) + P.nox_lambda0 * gas.AF * ha) / (1 + P.nox_lambda0 * gas.AF), T: 2500, no: 0 }); acc = 0;
    }
    // zone energy balance gives the reported burnt-gas temperature
    let sMf = 0, sLam = 0, sT = 0;
    for (const k of pk) {
      const mk0 = 1 + k.lam * gas.AF; // kg per kg fuel
      k.h += 0; const xz = (1 + gas.AF) / mk0; const Rg = Rmix(gas, Math.min(xz, 1), 0);
      k.h += Rg * k.T * Math.log(p / p0); // dh = v dp
      const lamN = k.lam * Math.exp(P.nox_entrain * dth * D2R), dm = (lamN - k.lam) * gas.AF;
      k.h = (k.h * mk0 + dm * ha) / (mk0 + dm); k.lam = lamN;
      const x2 = Math.min((1 + gas.AF) / (1 + k.lam * gas.AF), 1); let T = k.T;
      for (let j = 0; j < 8; j++) { const hd = hDiss(T, p, k.lam), f = uMix(gas, T, x2, 0) + Rmix(gas, x2, 0) * T + hd - k.h, d = f / (cvMix(gas, T, x2, 0) + Rg + hd * 22131.7 / T / T); T = clamp(T - d, 400, 3400); if (Math.abs(d) < 0.5) break; }
      k.T = T;
      if (T > 1700) { // extended Zeldovich with equilibrium O, forward rate and approach to equilibrium NO
        const vol = k.mf * (1 + k.lam * gas.AF) * Rmix(gas, x2, 0) * T / p, ntot = p / (RU * T) * 1e-3; // kmol/m3 -> mol/cm3
        const xO2 = 0.2095 * (k.lam - 1) / (k.lam + 0.06) + 0.00418 * Math.exp(-13500 * (1 / T - 1 / 2600)) / k.lam ** 3, N2 = 0.74 * ntot, O2 = Math.max(xO2, 1e-5) * ntot;
        const c = k.no / vol * 1e-3, ce = Math.sqrt(20.3 * Math.exp(-21650 / T) * O2 * N2);
        const dcdt = 6e16 / Math.sqrt(T) * Math.exp(-69090 / T) * Math.sqrt(O2) * N2 * (1 - Math.min((c / ce) ** 2, 4));
        k.no = Math.max(k.no + clamp(dcdt * dt, -0.5 * c, Math.max(ce - c, 0)) * 1e3 * vol, 0);
      }
      sMf += k.mf * (1 + k.lam * gas.AF); sLam += k.mf * k.lam; sT += k.mf * (1 + k.lam * gas.AF) * T;
    }
    Tu[i] = Math.min(tu, tr.T[i]); if (sMf > 0) { Tb[i] = Math.max(sT / sMf, tr.T[i]); for (const k of pk) if (k.T > TbMax) TbMax = k.T; }
    p0 = p;
  }
  let no = 0; for (const k of pk) no += k.no;
  return { NO: no * 46, TbMax }; // counted as NO2, kg per cycle
}

/** Swing of a metal surface about its cycle mean, from the periodic heat flux into a semi-infinite solid. */
function surfaceSwing(q, rpm, k = 40, rc = 7850 * 500) {
  const N = q.length, st = Math.max(1, Math.round(N / 180)), M = Math.floor(N / st), dt = 60 / rpm / M, a = new Float64Array(M), out = new Float64Array(N); let mean = 0;
  for (let i = 0; i < M; i++) { for (let j = 0; j < st; j++) a[i] += q[i * st + j] / st; mean += a[i] / M; }
  const K = 8 * M, ker = new Float64Array(M), c = 2 / Math.sqrt(Math.PI * k * rc) * Math.sqrt(dt); for (let j = 0; j < K; j++) ker[j % M] += c * (Math.sqrt(j + 1) - Math.sqrt(j));
  const r = new Float64Array(M); let mm = 0; for (let i = 0; i < M; i++) { let s = 0; for (let j = 0; j < M; j++) s += ker[j] * (a[(i - j + M) % M] - mean); r[i] = s; mm += s / M; }
  for (let i = 0; i < N; i++) out[i] = r[Math.min(Math.floor(i / st), M - 1)] - mm;
  return out;
}

// ---------------------------------------------------------------- acid and water dew point
/** Sulphuric acid dew point, K (Verhoff & Banchero correlation, pressures in mmHg inside).
 *  conv = share of SO2 oxidised to SO3. The correlation was made for flue gas near 1 atm: at cylinder pressure it is an extrapolation. */
export function acidDewPoint(p, sulphur, lambda, AF, H = 0.133, conv = 0.03) {
  const nTot = (1 + lambda * AF) / 28.9, mm = p / 133.322, a = Math.log(mm * H / 2.016 / nTot), b = Math.log(Math.max(mm * sulphur / 32.06 * conv / nTot, 1e-12));
  return 1000 / (2.276 - 0.02943 * a - 0.0858 * b + 0.0062 * a * b);
}
export function waterDewPoint(pw) { const l = Math.log10(Math.max(pw, 1) / 133.322), t = 1730.63 / (8.07131 - l) - 233.426; return (t > 100 ? 1810.94 / (8.14019 - l) - 244.485 : t) + 273.15; }
const pSat = T => { const t = T - 273.15; return 133.322 * Math.pow(10, 8.07131 - 1730.63 / (233.426 + t)); };

// ---------------------------------------------------------------- faults
const NOFAULT = () => ({ ringArea: 0, valveArea: 0, injTiming: 0, nozzleArea: 1, rail: 1, drip: 0, mix: 1, fuel: 1, dTliner: 0, dTcrown: 0, scavQ: 0, dTS: 0, xbS: 0, coarse: 0 });
/** Turn fault severities (0..1 unless noted) into physical changes. Edit here to add your own. */
function cylFaults(P, f) {
  const c = NOFAULT(), circ = Math.PI * P.bore;
  c.ringArea = (f.ring || 0) * circ * P.ring_stuck_gap;                 // open area past a stuck pack
  c.valveArea = (f.valveLeak || 0) * P.valve_burn_width * P.valve_burn_depth; // guttered channel across the seat
  c.injTiming = f.injTiming || 0;                                       // degrees, + is late
  c.drip = 0.15 * (f.injector || 0); c.mix = 1 - 0.25 * (f.injector || 0); // dribble after the needle should have closed, coarse spray
  c.nozzleArea = 1 + 0.20 * (f.nozzleWear || 0);                        // hole diameter + 10 %
  c.coarse = P.worn_coarse_share * (f.nozzleWear || 0);                 // worn, trumpet-shaped holes: part of the fuel leaves as drops too big to burn in time
  c.fuel = f.misfire ? 0 : 1 + (f.overFuel || 0);
  c.dTliner = f.coldLiner || 0; c.scavQ = 1.0e6 * (f.scavFire || 0);    // W released below this cylinder: about 1.5 kg of sludge a minute
  return c;
}
const CYL_KEYS = ['ring', 'valveLeak', 'injTiming', 'injector', 'nozzleWear', 'misfire', 'overFuel', 'coldLiner', 'scavFire'];

function newState(gas, G, bc, evo) {
  const p = bc.pS * 2.6, T = 950, xb = 0.35, m = p * G.V(evo) / (Rmix(gas, xb, 0) * T);
  return { m, mb: m * xb, mw: 0, U: m * uMix(gas, T, xb, 0), T, Tcr: 620, Tcv: 560, Tva: 750, Tz: new Float64Array(NZ).fill(430) };
}
const KEYS = ['p', 'T', 'Tburn', 'Tunburnt', 'V', 'x', 'lift', 'portArea', 'mdotFuel', 'hrr', 'xb', 'mdotExh', 'mdotScav', 'purity', 'qCr', 'qLi', 'qCv', 'm'];
const newTrace = N => { const t = { qz: new Float64Array(NZ) }; for (const k of KEYS) t[k] = new Float64Array(N); return t; };

// ---------------------------------------------------------------- receivers: pressure ripple from all cylinders, evenly phased
// Relaxed from cycle to cycle and held inside +/-lim, 80 % of the scavenging drop: with very few cylinders on a small receiver the real
// swing is larger and this one-cylinder-at-a-time method cannot follow it.
function ripple(flow, n, mean, V, T, R, kg, p, rpm, N, out, lim) {
  const sum = new Float64Array(N), sh = N / n;
  for (let c = 0; c < n; c++) { const d = c * sh, j = Math.floor(d), f = d - j; for (let i = 0; i < N; i++) sum[i] += (1 - f) * flow[(i - j + N) % N] + f * flow[(i - j - 1 + 2 * N) % N]; }
  const dt = 60 / rpm / N, a = kg * R * T / V; let q = 0, avg = 0; const r = new Float64Array(N);
  for (let k = 0; k < 3; k++) { avg = 0; for (let i = 0; i < N; i++) { q = (q + dt * a * (sum[i] - mean)) / (1 + dt * a * Math.abs(mean) / p); r[i] = q; avg += q / N; } }
  for (let i = 0; i < N; i++) out[i] += 0.4 * (clamp(r[i] - avg, -lim, lim) - out[i]);
}

// ---------------------------------------------------------------- matching: turbine area and injection timing
const cache = new Map();
/** Fill in what is null in the parameters: turbine_area so that the receiver reaches p_scav at 100 % load,
 *  vit_soi so that peak pressure holds p_max from 100 % down to pmax_hold_load (timing stays fixed below). */
export function matchEngine(P) {
  if ((P.turbine_area || P.blown) && P.vit_soi) return P;
  const key = JSON.stringify(P); if (cache.has(key)) return cache.get(key);
  const Q = { ...P }; if (cache.size > 60) cache.clear();
  if (!Q.vit_soi) { Q.vit_load = [Q.pmax_hold_load, (1 + Q.pmax_hold_load) / 2, 1, 1.1]; Q.vit_soi = [0, 0, 1, 1]; }
  const o = { stepDeg: 2 }, m = run(Q, { ...o, load: 1, pmaxTarget: P.vit_soi ? 0 : P.p_max, tol: 5e-5 }, true); if (!Q.turbine_area && !P.blown) Q.turbine_area = m.area;
  if (!P.vit_soi) { Q.vit_soi[2] = m.soi; let warm = m.warm; for (const i of [1, 0]) { const q = run(Q, { ...o, load: Q.vit_load[i], pmaxTarget: P.p_max, tol: 2e-4, warm }, false); Q.vit_soi[i] = q.soi; warm = q.warm; } Q.vit_soi[3] = 2 * m.soi - Q.vit_soi[1] > 12 ? 12 : m.soi + 0.8 * (m.soi - Q.vit_soi[1]); }
  cache.set(key, Q); return Q;
}

// ---------------------------------------------------------------- the engine at one operating point
const NEED = ['bore', 'stroke', 'rod_length', 'rpm', 'n_cyl', 'power_cyl', 'nozzle_area', 'LHV', 'p_scav', 'p_max', 'exhaust_valve_d', 'compression_ratio_geom'];
/** One converged operating point. See model/README.md for the options and every output. */
export function simulate(params, opt = {}) {
  const P0 = params._flat ? params : loadParams(params);
  for (const k of NEED) if (!(P0[k] > 0)) throw new Error(`cycle: parameter "${k}" is missing or not positive. Pass loadParams(engine, cycle), with engine.json and cycle.json already parsed.`);
  return run(matchEngine(P0), opt, false);
}

function run(P, opt, matching) {
  const load = clamp(opt.load ?? 1, 0.05, 1.15), F = opt.faults || {}, N = Math.round(360 / (opt.stepDeg || 1)), sub = opt.sub || 1;
  const rpm = opt.rpm || P.rpm * Math.cbrt(load), G = geometry(P), gas = makeGasCached(P.fuel_C, P.fuel_H), per = 60 / rpm, nc = P.n_cyl;
  const set = settings(P, load, rpm), cylF = CYL_KEYS.some(k => F[k]), all = F.scope === 'all' || nc === 1;
  if (opt.soi != null) set.soi = opt.soi;
  const Tamb = F.ambientT ?? P.T_amb, foul = F.fouledTC || 0, foulC = F.fouledCooler || 0;
  // groups of identical cylinders on one turbocharger set: the faulty one (or all), the cut-out ones, the healthy rest
  const nCut = clamp(Math.round(F.nCut || 0), 0, nc - 1), cls = [];
  if (cylF) cls.push({ n: all ? nc - nCut : 1, F: cylFaults(P, F) });
  if (nc - nCut - (cylF ? 1 : 0) > 0 && !(cylF && all)) cls.push({ n: nc - nCut - (cylF ? 1 : 0), F: NOFAULT(), healthy: true });
  if (nCut) cls.push({ n: nCut, F: { ...NOFAULT(), fuel: 0 }, cut: true });
  const Ptarget = load * P.power_cyl * nc, mfMax = P.fuel_limit * P.power_cyl * P.bsfc_r1 / 3.6e9 * 60 / P.rpm, mRef = P.air_ref / 3.6e6 * P.power_cyl * nc;
  const w0 = opt.warm;
  let pS = opt.receivers?.pS ?? w0?.pS ?? P.p_amb + (P.p_scav - P.p_amb) * Math.pow(load, 1.1), pE = opt.receivers?.pE ?? w0?.pE ?? P.p_amb + (pS - P.p_amb) * 0.9, TE = w0?.TE ?? 640, area = P.turbine_area;
  let mf = opt.fuel ?? w0?.mf ?? Ptarget / nc * P.bsfc_r1 / 3.6e9 * per, xE = 0.3, limited = false, tc = {}, flow = mRef * load, it = 0, err = 1, gS = 0.5, dS0 = 0, gE = 0.8, dE0 = 0, l0 = 0, l1 = 0, l2 = 0;
  const bc = { pS, TS: 310, xbS: 0, xwS: 0, liq: 0, pE, TE, hE: 0, xE, ripple: { S: new Float64Array(N), E: new Float64Array(N) } };
  cls.forEach((c, i) => { const s = w0?.st?.[i]; c.st = s ? { ...s, Tz: Float64Array.from(s.Tz) } : newState(gas, G, bc, set.evo); c.tr = newTrace(N); });
  const maxIt = opt.maxCycles || 150, tol = opt.tol || 3e-4, blowerOn = opt.blower ?? load < P.blower_on;
  for (; it < maxIt; it++) {
    const phi = flow / mRef, TS = F.scavAirT ?? P.T_cw + P.cooler_dT * Math.max(phi, 0.2) + 25 * foulC;
    bc.pS = pS; bc.TS = TS; bc.liq = bc.xwS = evaporated(F.waterCarryover || 0, TS, pS); bc.pE = pE; bc.TE = TE; bc.xE = xE; bc.hE = uMix(gas, TE, xE, 0) + Rmix(gas, xE, 0) * TE;
    let mE = 0, HE = 0, mI = 0, mbE = 0, Wtot = 0;
    for (const c of cls) {
      c.mf = mf * c.F.fuel;
      const mI1 = c.r ? c.r.mIn : flow * per / nc; c.F.dTS = c.F.scavQ ? Math.min(c.F.scavQ * per / (mI1 * 1010), 300) : 0; c.F.xbS = Math.min(c.F.scavQ * per / 40e6 / mI1 * (1 + gas.AF), 0.3); // the fire runs short of air at low flow
      const r = c.r = runCylinder(P, G, gas, c.st, bc, set, rpm, c.mf, c.F, c.tr, N, sub);
      if (!(r.W === r.W)) throw new Error(`cycle: diverged at load ${load}; check geometry and timing`);
      r.imep = r.W / G.Vs; r.fmep = P.fmep_a + P.fmep_b * r.pmax + P.fmep_c * 2 * G.S * rpm / 60; r.bmep = r.imep - r.fmep;
      mE += c.n * r.mExh; HE += c.n * r.HExh; mI += c.n * r.mIn; mbE += c.n * r.mbExh; Wtot += c.n * r.bmep * G.Vs;
    }
    const mdotE = mE / per, mdotA = Math.max(mI / per, 0.02 * mRef); flow = mdotA;
    xE = clamp(mbE / mE, 0, 1); const TEn = TofH(gas, HE / mE, xE, TE) - P.T_exh_loss; TE += 0.6 * (TEn - TE);
    const Rg = Rmix(gas, xE, 0), cpg = cvMix(gas, TE, xE, 0) + Rg, kg = cpg / (cpg - Rg);
    const last = cls.find(c => c.healthy) || cls[0]; // receiver ripple from the healthy pattern
    if (it > 2) { ripple(last.tr.mdotExh, nc, mdotE, P.V_exh_rec, TE, Rg, kg, pE, rpm, N, bc.ripple.E, 0.8 * Math.abs(pS - pE)); ripple(last.tr.mdotScav, nc, mdotA, -P.V_scav_rec, TS, gas.Ra, 1.4, pS, rpm, N, bc.ripple.S, 0.8 * Math.abs(pS - pE)); }
    // ---- turbocharger
    const pB = P.p_amb + P.p_exh_back * phi * phi, dpF = P.dp_filter * phi * phi, dpC = P.dp_cooler * phi * phi * (1 + 3 * foulC);
    const cpa = 1006, ka = 0.4 / 1.4;
    if (matching && !P.turbine_area) {
      pS = P.p_scav; const pc = pS + dpC, dhc = cpa * Tamb * (Math.pow(pc / (P.p_amb - dpF), ka) - 1) / (P.eta_c * E1);
      const drop = Math.min(dhc * mdotA / P.eta_tc_mech / (mdotE * cpg * TE * P.eta_t * E1), 0.6), pi = Math.pow(1 - drop, -kg / (kg - 1));
      const dE = pB * pi - pE; gE = dE * dE0 < 0 ? Math.max(gE * 0.6, 0.05) : Math.min(gE * 1.03, 0.5); dE0 = dE; pE = Math.min(pE + gE * dE, 0.985 * pS); area = mdotE / turbineFlow(pE, TE, Rg, kg, pB, P.turbine_split); tc = { pi, pc, eta_c: P.eta_c * E1, eta_t: P.eta_t * E1, dhc };
    } else {
      const At = area * (1 - 0.10 * foul) * (opt.turbineAreaFactor ?? 1);
      const pi = Math.max(pE / pB, 1), eta_t = P.eta_t * (1 - 0.12 * foul) * effShape(pi, 0.92 * P.p_scav / P.p_amb), dht = cpg * TE * eta_t * (1 - Math.pow(pi, -(kg - 1) / kg));
      const dhc = dht * mdotE / mdotA * P.eta_tc_mech, eta_c = P.eta_c * (1 - 0.10 * foul) * effShape(Math.max(pS, P.p_amb) / P.p_amb, P.p_scav / P.p_amb);
      const pic = Math.pow(1 + eta_c * dhc / (cpa * Tamb), 1 / ka), pc = pic * (P.p_amb - dpF), blow = blowerOn ? P.blower_dp * Math.max(1 - (phi / 0.9) ** 2, 0) : 0;
      const dS = pc - dpC + blow - pS; gS = dS * dS0 < 0 ? Math.max(gS * 0.7, 0.1) : Math.min(gS * 1.05, 0.7); dS0 = dS; // shorten the step when it swings
      pS = Math.max(pS + clamp(gS * dS, -0.04 * pS, 0.04 * pS), 0.9 * P.p_amb);
      // engine flow goes with the square root of the scavenging drop, turbine flow with receiver pressure: solve both together
      let lo = pB, hi = Math.max(pS, pB * 1.001); const d0 = Math.max(pS - bc.pE, 0.01 * pS);
      for (let k = 0; k < 26; k++) { const mid = 0.5 * (lo + hi); if (At * turbineFlow(mid, TE, Rg, kg, pB, P.turbine_split) < mdotE * Math.sqrt((pS - mid) / d0)) lo = mid; else hi = mid; }
      const dE = lo - pE; gE = dE * dE0 < 0 ? Math.max(gE * 0.6, 0.08) : Math.min(gE * 1.03, 0.8); dE0 = dE; pE += gE * dE;
      tc = { pi, pc, eta_c, eta_t, dhc, blow };
    }
    if (opt.receivers) { pS = opt.receivers.pS; pE = opt.receivers.pE; if (opt.receivers.TE) TE = opt.receivers.TE; } // hold the receivers, for comparisons with another code
    if (P.blown) { // no turbocharger: a driven blower holds p_scav, exhaust to atmosphere, blower work comes off the shaft
      pS = P.p_scav; pE = pB; const dhc = cpa * Tamb * (Math.pow((pS + dpC) / (P.p_amb - dpF), ka) - 1) / P.eta_c; Wtot -= dhc * mI; tc = { pi: 1, pc: pS + dpC, eta_c: P.eta_c, eta_t: 0, dhc, shaft: dhc * mI };
    }
    // ---- governor holds total brake power inside the fuel limit; peak-pressure control when matching
    const Pnow = Wtot / per, ratio = clamp(Pnow > 0 ? Ptarget / Pnow : 1.2, 0.8, 1.25);
    let mfn = F.holdRack || opt.fuel ? mf : mf * (1 + 0.85 * (ratio - 1)); limited = mfn > mfMax; if (limited) mfn = mfMax;
    let es = 0; if (opt.pmaxTarget && it > 3) { const e = (cls[0].r.pmax - opt.pmaxTarget) / 1e5; es = Math.abs(e) / 500; set.soi = clamp(set.soi + 0.2 * e, -15, 12); }
    err = Math.max(Math.abs(mfn / mf - 1), Math.abs(TEn / TE - 1), Math.abs(l0 / pS - 1), Math.abs(l1 / pE - 1), Math.abs(l2 / cls[0].r.trapped - 1), es);
    l0 = pS; l1 = pE; l2 = cls[0].r.trapped;
    if (it > 5 && err < tol) break;
    mf = mfn;
  }
  if (matching && !P.turbine_area && !P.blown && pE > 0.975 * pS) throw new Error('cycle: turbocharger too inefficient (eta_c * eta_t) to reach p_scav: exhaust receiver pressure would exceed scavenge pressure');
  if (opt.pmaxTarget || matching) return { area, soi: set.soi, err, warm: { pS, pE, TE, mf, st: cls.map(c => c.st) } };
  return report(P, G, gas, { load, rpm, per, N, set, cls, bc, tc, pS, pE, TE, xE, flow, mf, area, limited, err, tol, it, Tamb, foul, mRef, F });
}

const gasCache = {}; const makeGasCached = (C, H) => gasCache[C + '_' + H] ||= makeGas(C, H);
// Efficiency against pressure ratio on a two-stroke's single operating line, x = head over design head. Peak near x = 0.6;
// shape read from the shop-trial temperatures of a 7K98MC (validation/cycle/k98mc_shop.json): about -6 % at full load.
// Droplets carried over from the cooler: the air takes up water only until it is saturated at the temperature that cooling leaves. The rest lands on the liner.
function evaporated(carry, T, p) { let lo = 0, hi = carry; if (!(carry > 0)) return 0; for (let i = 0; i < 24; i++) { const w = 0.5 * (lo + hi), ps = pSat(Math.max(T - w * 2.44e6 / 1010, 260)); if (w < 0.622 * ps / (p - ps)) lo = w; else hi = w; } return lo; }
const effShape = (pr, pr0) => { const x = (pr - 1) / (pr0 - 1); return x > 0.6 ? 1 - 0.19 * (x - 0.6) ** 2 : 1 - 0.20 * (x - 0.6) ** 2; };
const E1 = effShape(2, 2);
function TofH(gas, h, xb, T) { for (let i = 0; i < 12; i++) { const R = Rmix(gas, xb, 0), d = (uMix(gas, T, xb, 0) + R * T - h) / (cvMix(gas, T, xb, 0) + R); T = clamp(T - d, 250, 2500); if (Math.abs(d) < 0.01) break; } return T; }

const groupOf = (c, G, per) => c ? { n: c.n, power_kW: c.r.bmep * G.Vs / per / 1e3, pmax: c.r.pmax, pcomp: c.r.pcomp, crownSurfaceT: c.st.Tcr, linerTopT: c.st.Tz[0], purity: c.r.purity0 } : null;
function report(P, G, gas, s) {
  const { load, rpm, per, N, set, cls, bc, tc, pS, pE, TE, flow, xE } = s, c0 = cls[0], r0 = c0.r, tr = c0.tr, nc = P.n_cyl;
  const sum = f => cls.reduce((a, c) => a + c.n * f(c), 0), nz = twoZone(P, G, gas, tr, r0, N, rpm);
  const theta = Float64Array.from({ length: N }, (_, i) => i * 360 / N), mfTot = sum(c => c.mf), Wb = sum(c => c.r.bmep * G.Vs) - (tc.shaft || 0), Ef = mfTot * P.LHV, Wi = sum(c => c.r.W), Qw = sum(c => c.r.Qw);
  const Hx = sum(c => c.r.HExh + c.r.HLeak - c.r.Hin), Hfs = sum(c => c.r.Hf), mE = sum(c => c.r.mExh) / per, kW = Wb / per / 1e3;
  const R = Rmix(gas, xE, 0), cp = cvMix(gas, TE, xE, 0) + R, tOut = TE * (1 - tc.eta_t * (1 - Math.pow(tc.pi, -R / cp))), dhs = 1006 * s.Tamb * (Math.pow(tc.pc / P.p_amb, 0.4 / 1.4) - 1);
  const lam = c0.mf > 0 ? r0.trapped * r0.purity0 / c0.mf / gas.AF : Infinity, lamD = Math.min(lam, 6);
  const swing = surfaceSwing(tr.qCr, rpm), swingL = surfaceSwing(tr.qLi, rpm);
  const acid = Array.from(c0.st.Tz, (Tw, z) => { // while the piston passes and just after: highest pressure this height sees
    const h = (z + 0.5) / NZ * G.S; let pk = 0; for (let i = 0; i < N; i++) if (tr.x[i] >= h && tr.p[i] > pk) pk = tr.p[i];
    const pw = pk * (P.fuel_H / 2.016) / ((1 + lamD * gas.AF) / 28.9), dew = acidDewPoint(pk, P.fuel_S, lamD, gas.AF, P.fuel_H, P.so3_conv);
    return { height: h, wallT: Tw, p: pk, acidDewT: dew, waterDewT: waterDewPoint(pw), margin: Tw - dew, waterMargin: Tw - waterDewPoint(pw) };
  });
  const dewAir = 0.622 * P.humidity * pSat(s.Tamb) / (P.p_amb - P.humidity * pSat(s.Tamb)), sat = 0.622 * pSat(bc.TS) / (pS - pSat(bc.TS));
  const mSurge = s.mRef * (1 - P.surge_margin) * Math.pow(Math.max(tc.pc / P.p_amb - 1, 1e-3) / (P.p_scav / P.p_amb - 1), 0.7) * (1 + 0.06 * s.foul);
  // heat this cylinder hands to the jacket water (liner, cover, valve) and to the piston cooling oil (crown, ring belt), kW
  const Af = G.A * P.valve_area_frac, jacketHeat = (tr.qz.reduce((a, q) => a + q, 0) * Math.PI * G.B * G.S / NZ / per + r0.qCv * (G.A * P.cover_area_factor - Af) + r0.qVa * Af) / 1e3, pistonHeat = (r0.qCr * G.A * P.crown_area_factor + r0.qRg / 2) / 1e3;
  const summary = {
    load, rpm, power_kW: r0.bmep * G.Vs / per / 1e3, engine_kW: kW, imep: r0.imep, bmep: r0.bmep, fmep: r0.fmep, pmax: r0.pmax, thetaPmax: r0.thpm, pcomp: r0.pcomp, pExpansionEVO: r0.pEvo, TEvo: r0.TEvo,
    pscav: pS, pexh: pE, Tscav: bc.TS, texh: TE, texhAfterTurbine: tOut, texhCyl: TofH(gas, r0.HExh / Math.max(r0.mExh, 1e-6), clamp(r0.mbExh / r0.mExh, 0, 1), TE), TunderPiston: bc.TS + c0.F.dTS + (r0.HLeak / Math.max(r0.mIn, 1e-6)) / 1010,
    bsfc: mfTot / Wb * 3.6e9, fuelPerCycle: c0.mf, airflow: flow, airPerKWh: flow * 3600 / kW, exhFlow: mE,
    tcSpeed: Math.sqrt(tc.dhc / P.tc_psi) / (Math.PI * P.tc_wheel_d) * 60, tcEff: flow * dhs / (mE * cp * TE * (1 - Math.pow(tc.pi, -R / cp))), etaCompressor: tc.eta_c, etaTurbine: tc.eta_t, TcompOut: s.Tamb + tc.dhc / 1006,
    tcPressureRatio: tc.pc / P.p_amb, turbineArea: s.area, surgeMargin: 1 - mSurge / flow, blowerHead: tc.blow || 0,
    eta: Wb / Ef, etaIndicated: Wi / Ef, etaMech: Wb / Wi, lambda: lam, purity: r0.purity0, trapped: r0.trapped, delivered: r0.mIn, ignition: r0.tIgn, injStart: r0.soi, injEnd: r0.injEnd, evc: set.evc, evo: set.evo, rail: set.rail,
    NOx_gkWh: nz.NO / (r0.bmep * G.Vs) * 3.6e9, TburnMax: nz.TbMax,
    energyBalance: { work: Wb / Ef, friction: (Wi - Wb) / Ef, exhaust: Hx / Ef, wall: Qw / Ef, unburnt: 1 - sum(c => c.r.burnt) / mfTot, error: (Hfs - Wi - Qw - Hx) / Ef },
    crownSurfaceT: c0.st.Tcr, crownSwing: Math.max(...swing) - Math.min(...swing), coverSurfaceT: c0.st.Tcv, valveTemp: c0.st.Tva, linerSurfaceT: Array.from(c0.st.Tz), linerHeights: acid.map(a => a.height), linerSwing: Math.max(...swingL) - Math.min(...swingL),
    acid, acidMarginTop: acid[0].margin, acidMarginMin: Math.min(...acid.map(a => a.margin)), condensate_gkWh: Math.max(dewAir - sat, 0) * flow * 3.6e6 / kW,
    waterOnLiner: Math.max((s.F.waterCarryover || 0) - bc.liq, 0) * flow, indicativeOnly: load < 0.15,
    jacketHeat, pistonHeat, seatPressure: r0.seatP * 1e5, blowBy: r0.mLeak / per, fuelLimited: s.limited, converged: s.err < s.tol, cycles: s.it + 1,
    others: groupOf(cls.slice(1).find(c => c.healthy), G, per), cut: groupOf(cls.find(c => c.cut), G, per),
  };
  const out = { theta }; for (const k of KEYS) if (k[0] !== 'q' && k !== 'm') out[k] = tr[k];
  return Object.assign(out, { mass: tr.m, qWall: { crown: tr.qCr, liner: tr.qLi, cover: tr.qCv }, crownT: swing.map(v => v + c0.st.Tcr), linerTopT: swingL.map(v => v + c0.st.Tz[0]),
    pScavRec: bc.ripple.S.map(v => v + pS), pExhRec: bc.ripple.E.map(v => v + pE),
    heatWall: { crown: r0.qCr, cover: r0.qCv, valve: r0.qVa, liner: Array.from(tr.qz, q => q / per) }, summary, warm: { pS, pE, TE, mf: s.mf, st: cls.map(c => c.st) } });
}

// ---------------------------------------------------------------- what the engine-room sees first
/** Compare a faulty point with a healthy one the way the instruments would; largest departure in alarm units first, metal temperatures last. */
export function firstSigns(good, bad) {
  const a = good.summary, b = bad.summary, o = b.others, bar = 1e5, L = [];
  const add = (gauge, d, unit, alarm) => { if (Number.isFinite(d) && Math.abs(d) >= 0.25 * alarm) L.push({ gauge, change: d, unit, alarm, level: Math.abs(d) / alarm }); };
  add('peak pressure, this cylinder', (b.pmax - a.pmax) / bar, 'bar', 5); add('compression pressure, this cylinder', (b.pcomp - a.pcomp) / bar, 'bar', 4);
  add('exhaust temperature, this cylinder', b.texhCyl - a.texhCyl, 'K', 40); add('scavenge space temperature', b.TunderPiston - a.TunderPiston, 'K', 15);
  add('turbocharger speed', b.tcSpeed - a.tcSpeed, '1/min', 300); add('scavenge air pressure', (b.pscav - a.pscav) / bar, 'bar', 0.15); add('exhaust temperature before turbine', b.texh - a.texh, 'K', 25);
  add('exhaust temperature after turbine', b.texhAfterTurbine - a.texhAfterTurbine, 'K', 25); add('fuel index', 100 * (b.fuelPerCycle > 0 ? bad.warm.mf / good.warm.mf - 1 : bad.warm.mf / good.warm.mf - 1), '%', 3);
  add('specific fuel consumption', b.bsfc - a.bsfc, 'g/kWh', 3); add('peak pressure, other cylinders', o ? (o.pmax - a.pmax) / bar : NaN, 'bar', 5);
  add('surge margin', 100 * (b.surgeMargin - a.surgeMargin), 'points', 5); add('crown surface temperature', b.crownSurfaceT - a.crownSurfaceT, 'K', 20); add('liner top temperature', b.linerSurfaceT[0] - a.linerSurfaceT[0], 'K', 10);
  add('heat to piston cooling oil, this cylinder', 100 * (b.pistonHeat / a.pistonHeat - 1), '%', 10); add('heat to jacket water, this cylinder', 100 * (b.jacketHeat / a.jacketHeat - 1), '%', 10);
  // crown and liner surfaces have no gauge on most engines: they come after what an engineer can read
  const hidden = x => /surface|liner top/.test(x.gauge) ? 1 : 0;
  return L.sort((x, y) => hidden(x) - hidden(y) || y.level - x.level);
}
