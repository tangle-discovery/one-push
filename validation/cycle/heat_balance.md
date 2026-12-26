# Where the fuel energy goes

Written by `node analysis/cycle/balance.mjs`; do not edit.

## Full load, reference conditions, % of the fuel energy

| term | maker, RTA96C | model before | model now | gap now |
|---|--:|--:|--:|--:|
| shaft | 49.3 | 48.2 | 48.8 | -0.5 |
| exhaust after the turbine | 25.4 | 25.7 | 25.7 | 0.3 |
| charge-air cooler | 14.1 | 15.2 | 14.8 | 0.7 |
| jacket water (liner, cover, valve) | 6.3 | 5.9 | 6.1 | -0.2 |
| oil (friction, piston cooling) | 4.3 | 4.8 | 4.4 | 0.1 |
| radiation and the rest | 0.6 | 0.2 | 0.2 | -0.4 |

The maker's column is a brochure for a waste-heat boiler (Alfa Laval Aalborg, EMD00344EN), "RTA96C, ISO conditions, 100 % load". It was read as a search excerpt;
the page itself was not opened. Its terms add up to 100, and 49.3 % at 42.7 MJ/kg is 171.0 g/kWh, the catalogue figure. The manuals' own heat tables are maxima for sizing coolers:
RT-flex96C-B manual, Table 7.1, 14 cylinders: jacket 12 628 kW and oil 8 741 kW, 7.8 and 5.4 % of the fuel, each about a fifth above the balance.

## Jacket heat against load, share of its full-load value

| load | MAN K98ME-C guide, section 6.04, kp = 0.742 P + 0.258 | before | now |
|--:|--:|--:|--:|
| 75 % | 0.815 | 0.869 | 0.820 |
| 50 % | 0.629 | 0.718 | 0.642 |
| 25 % | 0.444 | 0.498 | 0.402 |

Another maker's engine, 980 mm bore, propeller curve. The old wall-heat formula (Woschni) adds a gas speed proportional to the pressure rise by burning over the pressure at ignition.
With injection advanced at part load that ratio triples, and wall heat with it. The makers' water does not show it. Hohenberg's formula has no such term.

## The trial sheet's exhaust temperatures

The exhaust curves of the specimen sheet (RTA96C manual, Fig. L5; room temperature, power, turbocharger and fuel left blank) are held against the sheet's own turbocharger.
What the gas loses in the turbine must equal what the compressor gives the air. From the drop of temperature follows the compressor work, and from that and the charge pressure the compressor efficiency, taken here at 25 C.

| speed | drop in turbine, K | compressor work, kJ/kg | efficiency it asks for | room temperature it asks for at 0.84 | work / wheel speed squared, relative |
|--:|--:|--:|--:|--:|--:|
| 79 | 62 | 68 | 0.88 | 10 C | 0.99 |
| 84 | 70 | 77 | 0.97 | -15 C | 0.85 |
| 88 | 87 | 95 | 0.90 | 4 C | 0.91 |
| 92 | 114 | 125 | 0.79 | 43 C | 1.07 |
| 96 | 138 | 151 | 0.75 | 62 C | 1.15 |
| 101 | 151 | 166 | 0.79 | 42 C | 1.04 |

No engine room goes from -15 to 62 C during one trial, and no compressor reaches 0.97. On a compressor the last column stays nearly constant: on the 7K98MC's shop trial it moves by 4 %, here by 35 %.
So the two temperature curves do not belong to the pressure and speed curves printed above them, at least not as one steady engine. They are a drawn specimen. We show them and do not score them.
The 7K98MC's measured temperatures and the maker's own balance are the tests of the exhaust.
