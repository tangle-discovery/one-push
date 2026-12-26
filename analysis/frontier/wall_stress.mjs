// Why the plain liner of the Nuremberg double-acting engine was stressed so hard, and what a thin water-cooled ring in front of it changes. Run: node analysis/frontier/wall_stress.mjs
// Restrained-plate thermal stress sigma = E alpha dT / (2 (1 - nu)) for the measured temperature drops through the wall
// (320 F two-stroke, 185 F four-stroke: "Motorship" Sept 1923 p.630), then the drop a ring 11/16 in thick at its thinnest would need for the same heat.
const F = 5 / 9, s = (E, a, nu, dT) => E * a * dT / (2 * (1 - nu)) / 1e6, k = 50; // grey iron: E 110 GPa, 11e-6/K, nu 0.26; k 50 W/mK; tensile strength about 200-250 MPa (assumed, handbook range)
// The builder's own article (Motorship, Dec 1923) gives 825 kg/cm2 = 81 MPa for a drop of 150 C, so about 96 MPa here: this fully restrained plate is an upper figure.
const out = { four_stroke_liner_MPa: +s(110e9, 11e-6, 0.26, 185 * F).toFixed(0), two_stroke_liner_MPa: +s(110e9, 11e-6, 0.26, 320 * F).toFixed(0) };
for (const t of [40, 50, 60]) { const q = k * 320 * F / (t / 1e3), dT = q * (11 / 16 * 0.0254) / 45; out[`liner_wall_${t}mm_assumed`] = { flux_kW_m2: +(q / 1e3).toFixed(0), drop_through_ring_K: +dT.toFixed(0), ring_stress_MPa: +s(206e9, 12e-6, 0.3, dT).toFixed(0) }; }
console.log(JSON.stringify(out, null, 1));
