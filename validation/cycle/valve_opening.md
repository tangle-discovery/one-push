# The drawn valve and ports in the cycle model: before and now

Written by `node analysis/cycle/validate.mjs`; do not edit. Worst first. What changed is read from the solids by `analysis/cycle/valve_area.py`:

| | before | now |
|---|--:|--:|
| exhaust valve at full lift, m2 | 0.191 | 0.121 |
| compression ratio (published pressures allow 15 to 22) | 18.1 | 18.37 |
| scavenge ports, all of them, on the bore, m2 | 0.321 | 0.277 |
| scavenge ports open at bottom dead centre, m2 (the piston leaves the lowest part covered) | 0.255 | 0.228 |
| ports open at, degrees | 147 | 146.6 |

**Nothing else was changed or fitted again.** Inside the limit: 31 of 42 predictions before, 30 with the valve and the ratio, 27 of 42 now.

No published area of valve or ports of this engine was found. The valve agrees with the maker's section of the sister engine (RTA96C manual p. K-12); number and height of the ports come from that manual's section (p. B-1), their width is ours.

The 7K98MC is another maker's engine. Its own valve and ports are not known to us; it is given ours, scaled to its bore and stroke.

## Predictions

| | unit | published | miss before | with the drawn valve and ratio | with the drawn ports too, now | limit | use |
|---|---|--:|--:|--:|--:|--:|---|
| RT-flex96C-B manual, 14 cylinders: air flow | kg/kWh | 7.69 | -0.63 **out** | -0.99 **out** | -1.14 **out** | 0.4 | prediction |
| 7K98MC shop trial: BSFC at 25 % | g/kWh | 186.4 | -7.2 **out** | -7.4 **out** | -7.2 **out** | 3 | prediction |
| 7K98MC shop trial: exhaust before turbine at 25 % | K | 577 | +10 | +41 **out** | +57 **out** | 25 | prediction |
| Crown temperature, 50-bore research engine (DTU thesis: crown 5 mm below the surface | degC | 400 | -116 **out** | -116 **out** | -114 **out** | 50 | prediction |
| 7K98MC shop trial: BSFC at 75 % | g/kWh | 176.1 | -5 **out** | -5.6 **out** | -5.6 **out** | 3 | prediction |
| RTA96C manual, tropical heat balance (listed maxima): air flow | kg/kWh | 7.38 | -0.04 | -0.54 **out** | -0.74 **out** | 0.4 | prediction |
| 7K98MC shop trial: BSFC at 100 % | g/kWh | 178 | -4.2 **out** | -5.1 **out** | -5.2 **out** | 3 | prediction |
| 7K98MC shop trial: exhaust before turbine at 50 % | K | 600 | +3 | +29 **out** | +42 **out** | 25 | prediction |
| RTA96C manual, tropical heat balance (listed maxima): charge-air cooler heat / power | % | 34.1 | -3.4 | -5.5 **out** | -6.3 **out** | 4 | prediction |
| 7K98MC shop trial: BSFC at 50 % | g/kWh | 179.6 | -4.4 **out** | -4.8 **out** | -4.6 **out** | 3 | prediction |
| 7K98MC shop trial: compression pressure at 50 % | bar | 72.1 | -3.1 | -5.9 **out** | -7.5 **out** | 5 | prediction |
| 7K98MC shop trial: compression pressure at 75 % | bar | 99.7 | -1.2 | -4.4 | -6.3 **out** | 5 | prediction |
| RTA96C manual, tropical heat balance (listed maxima): heat to walls and friction / power | % | 27.5 | -5.2 **out** | -5.1 **out** | -5 **out** | 4 | prediction |
| 7K98MC shop trial: exhaust before turbine at 75 % | K | 614 | +6 | +21 | +30 **out** | 25 | prediction |
| 7K98MC shop trial: exhaust before turbine at 100 % | K | 664 | +12 | +23 | +29 **out** | 25 | prediction |
| 7K98MC shop trial: compression pressure at 25 % | bar | 47.3 | -3.5 | -4.3 | -4.8 | 5 | prediction |
| RT-flex96C, maker: BSFC at 60 % | g/kWh | 165.8 | +2.8 | +2.6 | +2.8 | 3 | prediction |
| RT-flex96C, maker: BSFC at 90 % | g/kWh | 166.8 | +3.5 **out** | +2.9 | +2.8 | 3 | prediction |
| RTA96C trial sheet (specimen): BSFC at 64 % | g/kWh | 167.6 | +2.7 | +2.4 | +2.7 | 3 | prediction |
| RT-flex96C, maker: BSFC at 70 % | g/kWh | 165.2 | +2.8 | +2.4 | +2.6 | 3 | prediction |
| RTA/RT-flex96C, maker: BSFC at R2 | g/kWh | 163 | +3 **out** | +2.5 | +2.6 | 3 | prediction |
| RT-flex96C, maker: BSFC at 50 % | g/kWh | 167.5 | +2.3 | +2.2 | +2.5 | 3 | prediction |
| RT-flex96C, maker: BSFC at 80 % | g/kWh | 165.4 | +3 **out** | +2.5 | +2.5 | 3 | prediction |
| RTA/RT-flex96C, maker: BSFC at R4 | g/kWh | 164 | +3 **out** | +2.5 | +2.5 | 3 | prediction |
| RTA96C trial sheet (specimen): BSFC at 73 % | g/kWh | 167 | +2.5 | +2.1 | +2.3 | 3 | prediction |
| Jacket heat against load, MAN K98ME-C guide (section 6.04: jacket heat at 25 % load / at full load | - | 0.444 | -0.042 | -0.039 | -0.037 | 0.05 | prediction |
| RTA96C manual, tropical heat balance (listed maxima): exhaust after turbine | degC | 314 | -18 | +5 | +17 | 25 | prediction |
| RTA96C trial sheet (specimen): BSFC at 56 % | g/kWh | 169.9 | +1.9 | +1.7 | +2 | 3 | prediction |
| RTA96C trial sheet (specimen): BSFC at 83 % | g/kWh | 168.5 | +2.3 | +1.8 | +1.8 | 3 | prediction |
| RTA96C heat balance at reference conditions (brochure, search excerpt): exhaust after turbine | % of fuel | 25.4 | +0.3 | +0.6 | +0.8 | 1.5 | prediction |
| RTA96C trial sheet (specimen): compression pressure at 73 % | bar | 88.9 | +1.2 | -0.4 | -2.6 | 5 | prediction |
| RTA96C trial sheet (specimen): compression pressure at 83 % | bar | 102.7 | +0.7 | 0 | -2.3 | 5 | prediction |
| RTA96C trial sheet (specimen): turbocharger speed at 97 % | 1/min | 10828 | -177 | -170 | -168 | 400 | prediction |
| RTA96C trial sheet (specimen): compression pressure at 64 % | bar | 76.7 | +2.2 | +0.6 | -1.5 | 5 | prediction |
| RT-flex96C, maker: BSFC | g/kWh | 171 | +1.6 | +0.9 | +0.8 | 3 | prediction |
| RTA/RT-flex96C, maker: BSFC at R3 | g/kWh | 171 | +1.3 | +0.8 | +0.7 | 3 | prediction |
| 7K98MC shop trial: turbocharger speed at 100 % | 1/min | 10914 | -106 | -77 | -74 | 400 | prediction |
| RTA96C heat balance at reference conditions (brochure, search excerpt): charge-air cooler | % of fuel | 14.1 | +0.7 | +0.1 | -0.2 | 1.5 | prediction |
| RTA96C trial sheet (specimen): compression pressure at 47 % | bar | 55.7 | +3.1 | +2 | +0.6 | 5 | prediction |
| RTA96C trial sheet (specimen): compression pressure at 56 % | bar | 66.7 | +2.7 | +1.2 | -0.6 | 5 | prediction |
| RTA96C trial sheet (specimen): BSFC at 97 % | g/kWh | 173 | +1 | +0.3 | +0.2 | 3 | prediction |
| RT-flex96C-B manual, 14 cylinders: exhaust after turbine | degC | 308 | -23 | -8 | 0 | 25 | prediction |

## Fitted, inputs and rows that are not scored

| | unit | published | miss before | with the drawn valve and ratio | with the drawn ports too, now | limit | use |
|---|---|--:|--:|--:|--:|--:|---|
| 7K98MC shop trial: exhaust after turbine at 25 % | K | 538 | +22 | +56 **out** | +73 **out** | 25 | used for turbocharger efficiency or flow area |
| 7K98MC shop trial: exhaust after turbine at 50 % | K | 513 | +14 | +43 **out** | +58 **out** | 25 | used for turbocharger efficiency or flow area |
| RTA96C trial sheet (specimen): exhaust after turbine at 47 % | degC | 304 | -15 | +22 | +43 **out** | 25 | not scored: the sheet contradicts its own turbocharger |
| RTA96C trial sheet (specimen): exhaust before turbine at 97 % | degC | 460 | -59 **out** | -45 **out** | -37 **out** | 25 | not scored: the sheet contradicts its own turbocharger |
| 7K98MC shop trial: exhaust after turbine at 100 % | K | 509 | +20 | +31 **out** | +37 **out** | 25 | used for turbocharger efficiency or flow area |
| 7K98MC shop trial: exhaust after turbine at 75 % | K | 494 | +10 | +27 **out** | +36 **out** | 25 | used for turbocharger efficiency or flow area |
| RTA96C trial sheet (specimen): exhaust before turbine at 47 % | degC | 366 | -17 | +16 | +35 **out** | 25 | not scored: the sheet contradicts its own turbocharger |
| RTA96C trial sheet (specimen): turbocharger speed at 56 % | 1/min | 8147 | -314 | -471 **out** | -549 **out** | 400 | used: the turbine law was chosen on part-load data |
| RTA96C trial sheet (specimen): turbocharger speed at 47 % | 1/min | 7124 | -250 | -441 **out** | -531 **out** | 400 | used: the turbine law was chosen on part-load data |
| RTA96C trial sheet (specimen): exhaust before turbine at 83 % | degC | 424 | -58 **out** | -41 **out** | -32 **out** | 25 | not scored: the sheet contradicts its own turbocharger |
| RTA96C trial sheet (specimen): turbocharger speed at 64 % | 1/min | 8768 | -269 | -390 | -452 **out** | 400 | used: the turbine law was chosen on part-load data |
| RTA96C trial sheet (specimen): exhaust after turbine at 97 % | degC | 309 | -51 **out** | -36 **out** | -28 **out** | 25 | not scored: the sheet contradicts its own turbocharger |
| 7K98MC shop trial: exhaust receiver pressure at 100 % | bar abs | 3.33 | -0.03 | -0.11 | -0.16 **out** | 0.15 | used for turbocharger efficiency or flow area |
| 7K98MC shop trial: compression pressure at 100 % | bar | 126.9 | -0.4 | -3.3 | -5.1 **out** | 5 | input |
| 7K98MC shop trial: exhaust receiver pressure at 75 % | bar abs | 2.61 | 0 | -0.1 | -0.15 | 0.15 | used: the turbine law was chosen on part-load data |
| RTA96C trial sheet (specimen): exhaust before turbine at 56 % | degC | 364 | -20 | +8 | +24 | 25 | not scored: the sheet contradicts its own turbocharger |
| RTA96C trial sheet (specimen): scavenge pressure at 47 % | bar abs | 1.87 | -0.06 | -0.12 | -0.14 | 0.15 | used: the turbine law was chosen on part-load data |
| 7K98MC shop trial: air after compressor at 50 % | K | 384 | -4 | -7 | -9 | 10 | used for turbocharger efficiency or flow area |
| RTA96C trial sheet (specimen): exhaust after turbine at 56 % | degC | 293 | -29 **out** | +4 | +22 | 25 | not scored: the sheet contradicts its own turbocharger |
| 7K98MC shop trial: turbocharger speed at 50 % | 1/min | 7785 | -98 | -243 | -322 | 400 | used: the turbine law was chosen on part-load data |
| 7K98MC shop trial: exhaust receiver pressure at 50 % | bar abs | 1.85 | +0.01 | -0.08 | -0.12 | 0.15 | used: the turbine law was chosen on part-load data |
| RTA96C trial sheet (specimen): scavenge pressure at 56 % | bar abs | 2.14 | -0.01 | -0.06 | -0.09 | 0.15 | used: the turbine law was chosen on part-load data |
| RTA96C trial sheet (specimen): exhaust before turbine at 73 % | degC | 397 | -47 **out** | -26 **out** | -15 | 25 | not scored: the sheet contradicts its own turbocharger |
| RTA96C trial sheet (specimen): exhaust after turbine at 83 % | degC | 286 | -43 **out** | -25 | -15 | 25 | not scored: the sheet contradicts its own turbocharger |
| RTA96C trial sheet (specimen): turbocharger speed at 73 % | 1/min | 9263 | -102 | -186 | -229 | 400 | used: the turbine law was chosen on part-load data |
| 7K98MC shop trial: turbocharger speed at 75 % | 1/min | 9668 | -159 | -197 | -227 | 400 | used: the turbine law was chosen on part-load data |
| Jacket heat against load, MAN K98ME-C guide (section 6.04: jacket heat at 50 % load / at full load | - | 0.629 | +0.013 | +0.02 | +0.024 | 0.05 | used to choose the wall-heat law |
| RTA96C trial sheet (specimen): scavenge pressure at 83 % | bar abs | 3.02 | +0.08 | +0.07 | +0.06 | 0.15 | used: the turbine law was chosen on part-load data |
| 7K98MC shop trial: air after compressor at 75 % | K | 425 | -2 | -3 | -4 | 10 | used for turbocharger efficiency or flow area |
| RT-flex96C, maker: peak pressure | bar | 145 | +1 | +1.1 | +1.2 | 3 | fitted |
| RTA96C trial sheet (specimen): scavenge pressure at 97 % | bar abs | 3.52 | +0.04 | +0.05 | +0.05 | 0.15 | input |
| 7K98MC shop trial: scavenge pressure at 100 % | bar abs | 3.62 | +0.03 | +0.05 | +0.05 | 0.15 | input |
| RTA96C trial sheet (specimen): exhaust before turbine at 64 % | degC | 374 | -30 **out** | -6 | +8 | 25 | not scored: the sheet contradicts its own turbocharger |
| RTA96C trial sheet (specimen): exhaust after turbine at 64 % | degC | 287 | -36 **out** | -8 | +8 | 25 | not scored: the sheet contradicts its own turbocharger |
| RTA96C trial sheet (specimen): scavenge pressure at 64 % | bar abs | 2.38 | +0.03 | -0.02 | -0.04 | 0.15 | used: the turbine law was chosen on part-load data |
| 7K98MC shop trial: scavenge pressure at 50 % | bar abs | 2.04 | +0.04 | -0.01 | -0.04 | 0.15 | used: the turbine law was chosen on part-load data |
| 7K98MC shop trial: exhaust receiver pressure at 25 % | bar abs | 1.23 | +0.01 | -0.03 | -0.04 | 0.15 | used: the turbine law was chosen on part-load data |
| RTA96C trial sheet (specimen): compression pressure at 97 % | bar | 119.3 | +1.3 | +1 | -1.2 | 5 | fitted (ratio to receiver pressure) |
| Jacket heat against load, MAN K98ME-C guide (section 6.04: jacket heat at 75 % load / at full load | - | 0.815 | +0.005 | +0.008 | +0.012 | 0.05 | used to choose the wall-heat law |
| RTA96C heat balance at reference conditions (brochure, search excerpt): shaft | % of fuel | 49.3 | -0.5 | -0.3 | -0.2 | 0.9 | same number as the BSFC above |
| 7K98MC shop trial: turbocharger speed at 25 % | 1/min | 4303 | +181 | +1 | -84 | 400 | used: the turbine law was chosen on part-load data |
| 7K98MC shop trial: scavenge pressure at 25 % | bar abs | 1.32 | +0.01 | -0.02 | -0.03 | 0.15 | used: the turbine law was chosen on part-load data |
| 7K98MC shop trial: air after compressor at 25 % | K | 324 | +2 | -1 | -2 | 10 | used for turbocharger efficiency or flow area |
| RTA96C trial sheet (specimen): exhaust after turbine at 73 % | degC | 283 | -40 **out** | -17 | -4 | 25 | not scored: the sheet contradicts its own turbocharger |
| RTA96C heat balance at reference conditions (brochure, search excerpt): jacket water | % of fuel | 6.3 | -0.2 | -0.1 | -0.1 | 0.7 | used to choose the wall-heat law |
| RTA96C heat balance at reference conditions (brochure, search excerpt): lubricating oil: friction and piston cooling | % of fuel | 4.3 | +0.1 | +0.1 | +0.1 | 0.7 | fitted: sets the friction |
| 7K98MC shop trial: scavenge pressure at 75 % | bar abs | 2.86 | +0.05 | +0.03 | +0.02 | 0.15 | used: the turbine law was chosen on part-load data |
| RTA96C trial sheet (specimen): turbocharger speed at 83 % | 1/min | 9850 | +2 | -27 | -47 | 400 | used: the turbine law was chosen on part-load data |
| 7K98MC shop trial: air after compressor at 100 % | K | 461 | -2 | -1 | -1 | 10 | used for turbocharger efficiency or flow area |
| RTA96C trial sheet (specimen): scavenge pressure at 73 % | bar abs | 2.67 | +0.07 | +0.03 | +0.01 | 0.15 | used: the turbine law was chosen on part-load data |
| RTA96C trial sheet (specimen): peak pressure at 47 % | bar | 102.4 | -0.1 | 0 | -0.1 | 5 | input |
| RTA96C trial sheet (specimen): peak pressure at 64 % | bar | 123.8 | 0 | -0.1 | -0.1 | 5 | input |
| RTA96C trial sheet (specimen): peak pressure at 73 % | bar | 133.3 | 0 | -0.1 | -0.1 | 5 | input |
| RTA96C trial sheet (specimen): peak pressure at 83 % | bar | 135.4 | 0 | -0.1 | -0.1 | 5 | input |
| 7K98MC shop trial: peak pressure at 100 % | bar | 139.6 | 0 | 0 | +0.1 | 5 | input |
| 7K98MC shop trial: peak pressure at 75 % | bar | 128.3 | 0 | 0 | -0.1 | 5 | input |
| 7K98MC shop trial: peak pressure at 50 % | bar | 98.3 | +0.1 | 0 | -0.1 | 5 | input |
| 7K98MC shop trial: peak pressure at 25 % | bar | 73.8 | +0.1 | 0 | +0.1 | 5 | input |
| RTA96C trial sheet (specimen): peak pressure at 56 % | bar | 112.5 | 0 | -0.1 | 0 | 5 | input |
| RTA96C trial sheet (specimen): peak pressure at 97 % | bar | 137.8 | 0 | 0 | 0 | 5 | input |
