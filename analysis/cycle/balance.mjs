// Where the fuel energy goes, term by term, against the makers' balances, and what the trial sheet's exhaust temperatures say about its own
// turbocharger. Writes validation/cycle/heat_balance.md.   node analysis/cycle/balance.mjs
import fs from 'node:fs'; import { pathToFileURL } from 'node:url'; import { engine, csv, simulate, root } from './lib.mjs'; import { matchEngine } from '../../model/cycle.js';
/** Shares of the fuel energy, %. Exhaust is measured after the turbine, above ambient. */
export function balance(s, Tamb = 298.15) {
  const Q = s.engine_kW * 1e3 / s.eta, n = s.engine_kW / s.power_kW, p = x => 100 * x / Q;
  const exhaust = s.exhFlow * 1065 * (s.texhAfterTurbine - Tamb), cooler = s.airflow * 1006 * (s.TcompOut - s.Tscav);
  const o = { shaft: 100 * s.eta, exhaust: p(exhaust), cooler: p(cooler), jacket: p(s.jacketHeat * 1e3 * n), oil: p(s.pistonHeat * 1e3 * n) + 100 * s.energyBalance.friction };
  o.rest = 100 - o.shaft - o.exhaust - o.cooler - o.jacket - o.oil; return o;
}
if (import.meta.url === pathToFileURL(process.argv[1] || '').href) {
  // the model as it stood at commit 3ee958d (Woschni wall heat, more friction, coolant 25 C)
  const OLD = { shaft: 48.2, exhaust: 25.7, cooler: 15.2, jacket: 5.9, oil: 4.8, rest: 0.2 }, OJ = { 0.75: 0.869, 0.5: 0.718, 0.25: 0.498 };
  const REF = { shaft: 49.3, exhaust: 25.4, cooler: 14.1, jacket: 6.3, oil: 4.3, rest: 0.6 }, NAME = { shaft: 'shaft', exhaust: 'exhaust after the turbine', cooler: 'charge-air cooler', jacket: 'jacket water (liner, cover, valve)', oil: 'oil (friction, piston cooling)', rest: 'radiation and the rest' };
  const P = matchEngine(engine()), r1 = simulate(P, { load: 1 }).summary, b = balance(r1), f = (x, d = 1) => x.toFixed(d);
  let md = `# Where the fuel energy goes

Written by \`node analysis/cycle/balance.mjs\`; do not edit.

## Full load, reference conditions, % of the fuel energy

| term | maker, RTA96C | model before | model now | gap now |
|---|--:|--:|--:|--:|
${Object.keys(REF).map(k => `| ${NAME[k]} | ${REF[k]} | ${f(OLD[k])} | ${f(b[k])} | ${f(b[k] - REF[k])} |`).join('\n')}

The maker's column is a brochure for a waste-heat boiler (Alfa Laval Aalborg, EMD00344EN), "RTA96C, ISO conditions, 100 % load". It was read as a search excerpt;
the page itself was not opened. Its terms add up to 100, and 49.3 % at 42.7 MJ/kg is ${f(3600 / 0.493 / 42.7)} g/kWh, the catalogue figure. The manuals' own heat tables are maxima for sizing coolers:
RT-flex96C-B manual, Table 7.1, 14 cylinders: jacket 12 628 kW and oil 8 741 kW, ${f(12628 / 80080 * 49.3)} and ${f(8741 / 80080 * 49.3)} % of the fuel, each about a fifth above the balance.

## Jacket heat against load, share of its full-load value

| load | MAN K98ME-C guide, section 6.04, kp = 0.742 P + 0.258 | before | now |
|--:|--:|--:|--:|
${[0.75, 0.5, 0.25].map(l => `| ${100 * l} % | ${f(0.742 * l + 0.258, 3)} | ${f(OJ[l], 3)} | ${f(simulate(P, { load: l }).summary.jacketHeat / r1.jacketHeat, 3)} |`).join('\n')}

Another maker's engine, 980 mm bore, propeller curve. The old wall-heat formula (Woschni) adds a gas speed proportional to the pressure rise by burning over the pressure at ignition.
With injection advanced at part load that ratio triples, and wall heat with it. The makers' water does not show it. Hohenberg's formula has no such term.

## The trial sheet's exhaust temperatures

The exhaust curves of the specimen sheet (RTA96C manual, Fig. L5; room temperature, power, turbocharger and fuel left blank) are held against the sheet's own turbocharger.
What the gas loses in the turbine must equal what the compressor gives the air. From the drop of temperature follows the compressor work, and from that and the charge pressure the compressor efficiency, taken here at 25 C.

| speed | drop in turbine, K | compressor work, kJ/kg | efficiency it asks for | room temperature it asks for at 0.84 | work / wheel speed squared, relative |
|--:|--:|--:|--:|--:|--:|
`;
  const T = csv('validation/data/rta96c_performance_curves.csv').filter(r => r[5] > 0 && r[6] > 0), k = [];
  for (const [n, l, , , ps, t1, t2, tc] of T) if ([79, 84, 88, 92, 96, 101].includes(n)) {
    const cp = 1.09 + ((t1 + t2) / 2 - 327) * 1.6e-4, w = 1.022 * cp * (t1 - t2) * 0.98, x = ((1 + ps + 0.025 * l / 100) / (1 - 0.01 * l / 100)) ** 0.2857 - 1; k.push([n, t1 - t2, w, 298.15 * 1.006 * x / w, w / 1.006 / x * 0.84 - 273.15, w / tc ** 2]); }
  const m = k.reduce((a, r) => a + r[5], 0) / k.length; md += k.map(r => `| ${r[0]} | ${f(r[1], 0)} | ${f(r[2], 0)} | ${f(r[3], 2)} | ${f(r[4], 0)} C | ${f(r[5] / m, 2)} |`).join('\n');
  md += `

No engine room goes from ${f(Math.min(...k.map(r => r[4])), 0)} to ${f(Math.max(...k.map(r => r[4])), 0)} C during one trial, and no compressor reaches ${f(Math.max(...k.map(r => r[3])), 2)}. On a compressor the last column stays nearly constant: on the 7K98MC's shop trial it moves by 4 %, here by ${f(100 * (Math.max(...k.map(r => r[5])) / Math.min(...k.map(r => r[5])) - 1), 0)} %.
So the two temperature curves do not belong to the pressure and speed curves printed above them, at least not as one steady engine. They are a drawn specimen. We show them and do not score them.
The 7K98MC's measured temperatures and the maker's own balance are the tests of the exhaust.
`;
  fs.writeFileSync(root + '/validation/cycle/heat_balance.md', md); console.log(md);
}
