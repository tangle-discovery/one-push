// Turn the cycle model into your own two-stroke.   node model/examples/own-two-stroke.mjs
// Needs nothing but the model/ folder: copy it anywhere.
import { engine, cycle } from '../defaults.js';
import { loadParams, scaleEngine, simulate, firstSigns } from '../cycle.js';
const big = loadParams(engine, cycle);

// 1. Say what you know about your engine. Everything else is scaled from the big one. SI units; rpm in 1/min.
const mine = scaleEngine(big, {
  bore: 0.50, stroke: 2.00, n_cyl: 6, n_turbochargers: 1, // a 50-bore engine for a bulk carrier
  rpm: 124, bmep: 19.5e5, p_max: 155e5,
});
// 2. A much smaller one: 80 mm bore on a bench, with a driven blower instead of a turbocharger (blown: true).
//    Far outside the parent's size, so only a sketch.
const bench = scaleEngine(big, { bore: 0.08, stroke: 0.24, n_cyl: 3, n_turbochargers: 1, rpm: 900, bmep: 8e5, p_max: 90e5, p_scav: 1.45e5, blown: true, eta_c: 0.65 });

for (const [name, P] of Object.entries({ 'RT-flex96C': big, '50-bore': mine, '80 mm bench': bench })) {
  console.log(`\n${name}: ${(P.bore * 1e3).toFixed(0)} x ${(P.stroke * 1e3).toFixed(0)} mm, ${P.n_cyl} cylinders, ${P.rpm} 1/min`);
  for (const load of [1, 0.75, 0.5]) {
    const s = simulate(P, { load }).summary;
    console.log(`  ${(load * 100).toFixed(0).padStart(3)} %  ${s.engine_kW.toFixed(0).padStart(6)} kW  bmep ${(s.bmep / 1e5).toFixed(1)} bar  Pmax ${(s.pmax / 1e5).toFixed(0)} bar  Pscav ${(s.pscav / 1e5).toFixed(2)} bar  exhaust ${(s.texh - 273).toFixed(0)} C  BSFC ${s.bsfc.toFixed(0)} g/kWh${s.converged ? '' : '  NOT CONVERGED'}`);
  }
}
// 3. Break it: one leaking exhaust valve, and what the gauges show first.
const good = simulate(mine, { load: 0.85 }), bad = simulate(mine, { load: 0.85, faults: { valveLeak: 1 } });
console.log('\n50-bore, one exhaust valve burnt. First signs:');
for (const s of firstSigns(good, bad).slice(0, 4)) console.log(`  ${s.gauge}: ${s.change > 0 ? '+' : ''}${s.change.toFixed(1)} ${s.unit}`);
