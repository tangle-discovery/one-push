// Ingredients against outside data: dew points, deposition rate, liner temperature against load.
import { dewVB, dewOkkes, deposit, psat, Tsat } from '../../analysis/edge/acid.mjs';
import { wall, state, E, base } from '../../analysis/edge/study.mjs';
const C = T => (T - 273.15).toFixed(0);
console.log('water saturation 100 C (Pa, expect 101418):', psat(373.15).toFixed(0));
console.log('dew points, K->C: pw Pa, pa Pa, Verhoff-Banchero, Okkes');
for (const [w, a] of [[1e4, 1], [1e4, 0.1], [1e5, 1], [3e5, 5], [6e5, 20]]) console.log(w, a, C(dewVB(w, a)), C(dewOkkes(w, a)));
// thesis S185 cases 1-4: constant wall, 2 % S; the published condensation windows are 15-40 deg (210 C, 100 %) and 5-70 deg (170 C, 25 %)
for (const [load, Tw, win] of [[1, 483, '15-40'], [0.25, 443, '5-70']]) {
  const s = state({ load }), c = s.cls[0], o = { ...base, S: 0.02, conv: load === 1 ? 0.027 : 0.0367, xHum: 0 }, g = s.gas, N = c.tr.p.length;
  const d = deposit(c.tr, g, c.mf, s.G, s.summary.rpm, () => Tw, o); let a = 0, b = 0;
  for (let i = 1; i < N / 2; i++) { const bu = 1 - c.tr.purity[i], fr = Math.min(c.mf * c.tr.xb[i] * (1 + g.AF) / c.tr.m[i], bu), r = Math.min(Math.max((i * 360 / N - o.so3a) / (o.so3b - o.so3a), 0), 1);
    const nT = bu / g.Mp + (1 - bu) / g.Ma, T = dewVB(c.tr.p[i] * bu / g.Mp * g.xpr.H2O / nT, c.tr.p[i] * (bu - fr + fr * r) / (1 + g.AF) * o.S / 32.06 * o.conv / nT); if (T > Tw) { if (!a) a = i * 360 / N; b = i * 360 / N; } }
  console.log(`load ${load}: dew above ${C(Tw)} C from ${a} to ${b} deg (thesis ${win}); peak dew ${C(d.pdew)} C (thesis: typically >200); captured ${(d.capT * 1e6).toFixed(1)} mg/rev (journal abstract: a few mg)`);
}
// thesis Fig. 6.11, read by eye (+-0.02 mg): peak acid on one 50-bore liner; scaled to this engine by bore x stroke (2.18)
console.log('expansion-stroke deposit, mg: ours against thesis x 2.18');
const dep = (load, Tw, xHum) => { const s = state({ load }), c = s.cls[0]; return deposit(c.tr, s.gas, c.mf, s.G, s.summary.rpm, () => Tw, { ...base, S: 0.02, conv: load === 1 ? 0.027 : 0.0367, xHum, until: 110 }).capT * 1e6; };
const d170 = dep(0.25, 443, 0), sat = psat(306) / 1.5e5;
for (const [n, v, t] of [['100 %, 210 C, dry (3-6 % residual)', dep(1, 483, 0), '0.03-0.09'], ['25 %, 170 C, dry (3-6 % residual)', d170, '0.52-0.68'], ['25 %, 160 C, dry', dep(0.25, 433, 0), '1.27'], ['25 %, 170 C, saturated air', dep(0.25, 443, sat), '1.09']]) console.log(' ', n.padEnd(38), v.toFixed(2), t);
for (const load of [1, 0.75, 0.5, 0.25]) { const s = state({ load }), w = wall(s, s.cls[0], base); console.log('wall C at', load, [0.03, 0.08, 0.2, 0.4, 0.7].map(f => C(w(f))).join(' ')); }
