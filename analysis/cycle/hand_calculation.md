# The governing point by hand

RT-flex96C, one cylinder, 100 % load, ISO. "Code" is `model/cycle.js` (`validation/cycle/point_100.json`). Inputs taken from
the code are marked *; everything else is worked here with constant properties.

| step | by hand | result | code | gap |
|---|---|--:|--:|--:|
| swept volume | pi/4 x 0.96^2 x 2.5 | 1.810 m3 | 1.810 | 0 |
| power | 18.6e5 x 1.810 x 1.70 /s | 5.72 MW | 5.72 | 0 |
| volume at valve closing, 262.2 deg | travel 1.697 m, clearance 1.810/17.1 = 0.106 m3 | 1.334 m3 | 1.334 | 0 |
| trapped charge | 3.63 bar x 1.334 / (287 x 339 K); 339 K assumed after heating and 2 % residual | 4.98 kg | 5.16 | -3 % |
| compression pressure | 3.63 x (1.334/0.106)^1.36 | 114 bar | 124.0 | -8 % |
| fuel per revolution | 172.8 g/kWh x 5720 kW / 6120 /h | 0.1615 kg | 0.1615 | 0 |
| injection rate at full lift | 0.72 x 17 mm2 x sqrt(2 x 850 x 860 bar) | 4.68 kg/s | | |
| injection duration | 0.1615/4.68 + half the 2 ms ramp = 35.5 ms at 612 deg/s | 21.7 deg | 21.8 | 0 |
| fuel heat | 0.1615 x 42.7 | 6.90 MJ | 6.90 | 0 |
| indicated work | (18.6 + 0.89*) bar x 1.810 | 3.53 MJ | 3.53 | 0 |
| exhaust temperature | (6.90 - 3.53 - 0.56*) MJ / 7.12* kg / 1.065 kJ/kgK + 312 K | 683 K | 687 | -1 % |
| compressor temperature rise | 298 x (3.65^0.2857 - 1) / 0.842* | 158 K | 160 | -1 % |
| compressor power | 165.4* kg/s x 1.006 x 158 | 26.3 MW | 26.7 | -1 % |
| turbine power | 169.1* x 1.09 x 679 x 0.832* x (1 - 3.15^-0.262) | 27.0 MW | 27.2 | -1 % |
| turbine flow area | stator with 0.75 of the expansion, pressure ratio 3.15^0.75 = 2.37, choked: 169.1* / (3.25 bar x 0.677 / sqrt(288 x 679)) | 0.340 m2 | 0.341 | 0 |

The compression pressure is the only gap above 3 %. The hand sum starts compressing at the moment the valve touches its seat,
from receiver pressure; in the code the valve is nearly shut for the last few degrees and the piston has already begun to
raise the pressure behind it.

## Second code

`second_code.py`: Cantera chemistry with dissociation, adaptive LSODA integrator, separate source. Same receivers, wall
temperatures, fuel and formula constants, so it checks arithmetic and gas properties, not the formulas. Largest gap at 100 %
and 50 % load is 0.9 % (end of injection at 100 %); peak pressure 0.3 and 0.7 %, mean pressure 0.2 %, exhaust temperature 0.3 %.

## Step size

`convergence.mjs` halves the step from 1 to 1/16 deg at fixed matching: peak pressure moves 0.3 bar, BSFC 0.14 g/kWh, exhaust
0.9 K. At the default 0.5 deg the largest remaining error is under 0.1 bar and 0.1 g/kWh.
