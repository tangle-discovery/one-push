// Acid and water condensing on a cylinder liner, from a cycle-model trace. SI units unless a name says otherwise.
const ATM = 101325, MMHG = 133.322;
// ---- dew points of the acid-water pair, K; pw, pa in Pa
export const dewVB = (pw, pa) => { const w = Math.log(pw / MMHG), a = Math.log(pa / MMHG); return 1000 / (2.276 - 0.0294 * w - 0.0858 * a + 0.0062 * w * a); };
export const dewOkkes = (pw, pa) => { const l = Math.log10(pa / ATM); return 273.15 + 203.25 + 27.6 * Math.log10(pw / ATM) + 10.83 * l + 1.06 * Math.max(l + 8, 0) ** 2.19; };
export const dewFns = { vb: dewVB, okkes: dewOkkes };
// ---- water saturation, IAPWS-IF97 region 4, Pa
export function psat(T) {
  const n = [1167.0521452767, -724213.16703206, -17.073846940092, 12020.82470247, -3232555.0322333, 14.91510861353, -4823.2657361591, 405113.40542057, -0.23855557567849, 650.17534844798];
  const t = T + n[8] / (T - n[9]), A = t * t + n[0] * t + n[1], B = n[2] * t * t + n[3] * t + n[4], C = n[5] * t * t + n[6] * t + n[7];
  return (2 * C / (-B + Math.sqrt(B * B - 4 * A * C))) ** 4 * 1e6;
}
export function Tsat(p) { let a = 275, b = 640; for (let i = 0; i < 40; i++) { const m = (a + b) / 2; psat(m) < p ? a = m : b = m; } return (a + b) / 2; }
// acid pressure in equilibrium with a wall at T when the gas holds water pressure pw
export function paWall(dew, T, pw) { let a = Math.log(1e-7), b = Math.log(3e3); if (dew(pw, 1e-7) > T) return 1e-7; for (let i = 0; i < 34; i++) { const m = (a + b) / 2; dew(pw, Math.exp(m)) < T ? a = m : b = m; } return Math.exp((a + b) / 2); }

// ---- liner surface temperature at full load, deg C, against share of stroke below the crown edge at top dead centre
// shape: 4T50ME-X measured at 5 mm depth (validation/edge/liner_temperature.json) + surface correction + shift to the 96-bore
export const refProfile = (f, shift = 5) => 250 + 15 + shift - 180 * 2.2 * f + 40 * 2.2 * 2.2 * f * f;

/** deposit for one cylinder over one revolution.
 *  tr: class traces, Tz-independent; Tw(f): wall temperature K at share f of stroke; g: gas model; o: options */
export function deposit(tr, g, mf, G, rpm, Tw, o) {
  const N = tr.p.length, dt = 60 / rpm / N, dth = 360 / N, nb = o.bands || 48, S = G.S, dew = dewFns[o.dew || 'vb'];
  const pwb = new Float64Array(N), pab = new Float64Array(N), Td = new Float64Array(N), Tws = new Float64Array(N);
  for (let i = 0; i < N; i++) {
    const th = i * dth, burnt = 1 - tr.purity[i], m = tr.m[i], fresh = Math.min(mf * tr.xb[i] * (1 + g.AF) / m, burnt);
    const inCyl = th < 180 ? th : 0, ramp = Math.min(Math.max((inCyl - o.so3a) / (o.so3b - o.so3a), 0), 1), old = Math.max(burnt - fresh, 0);
    const nTot = burnt / g.Mp + (1 - burnt) / g.Ma, nW = burnt / g.Mp * g.xpr.H2O + (1 - burnt) / g.Ma * o.xHum;
    const nA = (old + fresh * ramp) / (1 + g.AF) * o.S / 32.06 * o.conv;
    pwb[i] = tr.p[i] * nW / nTot; pab[i] = tr.p[i] * nA / nTot;
    Td[i] = pab[i] > 1e-7 ? dew(pwb[i], pab[i]) : 0; Tws[i] = Tsat(pwb[i]);
  }
  const out = { f: [], Tw: [], cap: [], net: [], water: [], marg: [], wmarg: [], pdew: 0 };
  let cap = 0, net = 0, wat = 0;
  for (let i = 0; i < N; i++) if (tr.x[i] > 0.01 * S) out.pdew = Math.max(out.pdew, Td[i]);
  for (let b = 0; b < nb; b++) {
    const f = (b + 0.5) / nb, z = f * S, T = Tw(f); let c = 0, n = 0, w = 0, mg = -1e3, wm = -1e3;
    for (let i = 0; i < N; i++) {
      if (tr.x[i] < z || (o.until && i * dth > o.until)) continue;
      const p = tr.p[i], Mg = 28.8, k = tr.hc[i] / (o.cp || 1150) / p / Mg * dt;
      const wet = Tws[i] - T; if (wet > wm) wm = wet; if (Td[i] - T > mg) mg = Td[i] - T;
      const kw = k * 18.015 / o.LeW ** (2 / 3), dw = kw * (pwb[i] - psat(T)); if (dw > 0) w += dw; else w = Math.max(0, w + dw);
      const paw = wet > 0 ? 0 : paWall(dew, T, pwb[i]), da = k * 98.08 / o.Le ** (2 / 3) * (pab[i] - paw);
      if (da > 0) c += da; n = Math.max(0, n + da);
    }
    out.f.push(f); out.Tw.push(T); out.cap.push(c); out.net.push(n); out.water.push(w); out.marg.push(-mg); out.wmarg.push(-wm);
    const A = Math.PI * G.B * S / nb; cap += c * A; net += n * A; wat += w * A;
  }
  return Object.assign(out, { capT: cap, netT: net, waterT: wat });   // kg per cylinder per revolution
}
