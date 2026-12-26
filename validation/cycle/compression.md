# What compression ratio do the published pressures allow?

Written by `node analysis/cycle/compression.mjs`. The trial sheet (a specimen, RTA96C, 101 rpm) gives 119.3 bar of compression over 3.52 bar of scavenge air: 33.9 to one.

**The pressures fix a pair, not the ratio.** Every ratio from 15 to 22 meets them if the exhaust valve closes at the angle beside it: 8.7 degrees for one unit of ratio. The closing angle is not published in any source we opened. The other loads of the sheet and the air flow do not choose either: their errors change by less than what separates the model from the sheet.

| ratio | valve closes, deg | error of the pressure ratio at 47, 56, 64, 73, 83, 97 % load, % | BSFC 100 % | BSFC 50 % | air, kg/kWh |
|--:|--:|---|--:|--:|--:|
| 14 | 222 | 7.1, 1.6, -1.8, -4.9, -6.7, -6.5 | 174.7 | 175.2 | 6.36 |
| 15 | 224.2 | 14.9, 8.4, 4.6, 1.2, -0.6, 0 | 174.5 | 173.7 | 6.41 |
| 16 | 234.5 | 16.1, 8.6, 4.2, 0.4, -1.2, 0 | 173.4 | 172 | 6.52 |
| 17 | 246.6 | 16.4, 8.6, 4, 0.2, -1.4, 0 | 172.6 | 171 | 6.56 |
| 17.4 | 251.2 | 16.2, 8.5, 4, 0.2, -1.4, 0 | 172.4 | 170.7 | 6.58 |
| 18.37 | 259.8 | 13.6, 6.9, 2.9, -0.5, -1.8, 0 | 172 | 170 | 6.63 |
| 19 | 264 | 12.5, 6.1, 2.3, -0.9, -2, 0 | 171.9 | 169.6 | 6.65 |
| 20 | 269.5 | 12.2, 5.7, 1.9, -1.2, -2.1, 0 | 171.9 | 169.2 | 6.68 |
| 22 | 278.3 | 11.5, 5.2, 1.5, -1.5, -2.3, 0 | 172.5 | 169 | 6.76 |
| 25.6 | 288.8 | 8.3, 3, 0, -2.5, -2.9, 0 | 175 | 169.8 | 6.98 |

Uncertainty of the angle for a given ratio: about 1 degree (1 bar of reading, gauge or absolute, 30 % more or less wall heat).

**What we do:** the model takes the ratio of the solids as drawn, 18.37 (`params/engine.json`, the only home of the number), and closes the valve at 262.2 degrees. That angle was fitted when the ratio stood at 18.1 and the valve opening was still too large; it was not fitted again, so it may differ a little from the angle beside the ratio in the table. The crown is not moved to please the model. Consumption was not used to choose. **An indicator diagram with the valve lift marked, or a lead wire reading, would settle it.**
