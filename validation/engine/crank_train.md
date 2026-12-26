# The crank train of the dense machine, running

Made by `python analysis/engine/train.py`. Computed: no engine was built or measured. Masses, centres and inertias come from the solids (`solids.py`), the stiffness of the shaft too (`stiffness.py`), the cylinder pressure from `model/cycle.js`. Left out: friction, bending of the shaft, vibration along the shaft. Full load, 102 a minute, unless a line says otherwise.

## Against the maker's table of free forces and moments (Table 5.1, 14 cylinders), worst first

The crank angles were **fitted** to this table (`validation/torsion/infer_14.py`), so a row tests the masses and the pressure curve, not the angles. "Published masses" is the same machine with the maker's weights for piston, crosshead and rod.

| What | Solids | With published masses | Maker | Off |
|---|---|---|---|---|
| MLX3 | 3182 | 3229 | 4577 | -1395 (-30 %) |
| torque_variation | 1407 | 1403 | 1479 | -72 (-5 %) |
| MLH4 | 988 | 981 | 934 | +54 (+6 %) |
| MLX6 | 533 | 532 | 486 | +47 (+10 %) |
| MLX7 | 705 | 705 | 665 | +40 (+6 %) |
| MLX4 | 2096 | 2100 | 2056 | +40 (+2 %) |
| M4V | 552 | 569 | 588 | -36 (-6 %) |
| M2V | 35 | 36 | 11 | +24 (+216 %) |
| MLX11 | 401 | 401 | 378 | +23 (+6 %) |
| MLX9 | 139 | 139 | 126 | +13 (+10 %) |
| MLH6 | 84 | 85 | 73 | +11 (+16 %) |
| MLH5 | 184 | 184 | 173 | +11 (+6 %) |
| M1H (angles fitted to this table) | 54 | 53 | 46 | +8 (+17 %) |
| MLX10 | 139 | 139 | 133 | +6 (+4 %) |
| MLH3 | 30 | 29 | 36 | -6 (-16 %) |
| MLH7 | 144 | 144 | 138 | +6 (+4 %) |
| F4V | 81 | 83 | 86 | -5 (-6 %) |
| MLX1 | 29 | 29 | 24 | +5 (+20 %) |
| MLX8 | 42 | 42 | 37 | +5 (+13 %) |
| MLX2 | 5 | 6 | 1 | +4 (+434 %) |
| MLX12 | 20 | 20 | 16 | +4 (+22 %) |
| M1V (angles fitted to this table) | 47 | 51 | 44 | +3 (+8 %) |
| MLX5 | 719 | 722 | 716 | +3 (+0 %) |
| MLH8 | 70 | 70 | 67 | +3 (+4 %) |
| MLH9 | 44 | 44 | 42 | +2 (+5 %) |
| F2V | 23 | 24 | 21 | +2 (+10 %) |
| MLH10 | 169 | 169 | 167 | +2 (+1 %) |
| F1H (angles fitted to this table) | 17 | 16 | 15 | +2 (+10 %) |
| MLH1 | 23 | 23 | 22 | +1 (+6 %) |
| MLH2 | 1 | 2 | 2 | -1 (-61 %) |
| F1V (angles fitted to this table) | 14 | 16 | 15 | -1 (-4 %) |
| MLH12 | 3 | 3 | 2 | +1 (+32 %) |
| MLH11 | 21 | 21 | 21 | +0 (+0 %) |

kN for F, kN m for the rest; V upright, H lateral; MLH and MLX: moments of the guide forces, by order.

### Why MLX3 is short

| Order | Gas, kN | Moving masses, kN | Between them, degrees | Left over, kN | Maker's table needs, kN |
|---|---|---|---|---|---|
| 2 | 377 | 540 | 176 | 166 | 196 |
| 3 | 266 | 261 | 170 | 47 | 68 |
| 4 | 197 | 14 | 18 | 210 | 206 |
| 5 | 131 | 20 | 31 | 148 | 144 |

Guide force of one cylinder; what the table needs comes from its columns for 6 to 11 cylinders (`validation/torsion/infer_14.py`; the five columns agree on the third order within 0.02 kN). In third order gas and masses are almost equal and opposed, so a few per cent in either shows as a quarter of the rest. The same pressure curve one degree later would give 52 kN. Which part is off, only a pressure curve measured on this engine at full load could tell; nothing was changed for it.

### Why the first order is off: the counterweights

| Shaft | F1V | F1H | M1V | M1H |
|---|---|---|---|---|
| as drawn: 7689, 7635, 7627, 7689, 7689, 7689, 7689, 7689, 7689, 7689, 7689, 7475, 7640, 7689 kg too much at crank radius, free end first | 14 | 17 | 47 | 54 |
| no counterweights at all | 52 | 21 | 169 | 68 |
| the drawn pair on every throw | 51 | 20 | 167 | 66 |
| every throw balanced for half of what goes up and down (-11870 kg) | 15 | 16 | 50 | 51 |
| maker | 15 | 15 | 44 | 46 |

The crank angles already cancel the first order when all throws are alike. Weights on only some of them undo that. The last row is close, but the angles were fitted on that very assumption, so it does not prove it.

## Masses from the solids, worst first

| What | Solids | Published | Off |
|---|---|---|---|
| turning inertia of the engine, flywheel in, damper out | 608.9 t m2 | 565.6 | +7.7 % |
| piston with rod | 5.2 t | 5.5 | -4.7 % |
| connecting rod | 7.6 t | 7.9 | -3.7 % |
| crankshaft alone | 411.8 t | 414.6 | -0.7 % |
| crosshead with shoes | 7.4 t | 7.5 | -0.7 % |

The webs weigh 250 t together, 8.94 t each. Rod: its centre stands 1562 mm above the crankpin, so 46 % of it counts as turning (assumed 40 % before).

## Loads round the turn

| What | 100 % | 75 % | 50 % |
|---|---|---|---|
| speed, a minute | 102.0 | 92.7 | 81.0 |
| peak pressure, bar | 146 | 145 | 124 |
| most gas force, MN | 10.34 | 10.32 | 8.83 |
| mass force at top dead centre, MN | 3.91 | 3.23 | 2.46 |
| crosshead pin, most, MN | 8.02 | 8.41 | 7.41 |
| guide, most, kN (at degrees after top) | 996 (103) | 901 (19) | 694 (17) |
| guide, most on the other side, kN | 754 | 635 | 505 |
| crankpin, most, MN | 6.81 | 7.42 | 6.67 |
| main bearing, most, MN (journal from the free end) | 4.92 (3) | 4.96 (4) | 4.36 (2) |
| torque handed to the flywheel, mean, kN m | 7858 | 6540 | 5041 |
| most torque in any journal, kN m (journal) | 10764 (14) | 10467 (14) | 8134 (12) |
| free end ahead of the flywheel, degrees: mean, largest | 1.08, 1.37 | 0.90, 1.31 | 0.70, 1.33 |
| tie rod, rest and swing, kN | 6514, 581 to 1018 | 6514, 506 to 886 | 6514, 402 to 703 |
| propeller thrust (assumed law), kN; on each loaded pad, MPa | 3900; 3.36 | 3219; 2.77 | 2457; 2.11 |

Main bearings share each throw half and half; a shaft bending on its bearings shares otherwise. Oil films are not given (`dense/LIMITS.md`). Tie rods: preload 400 MPa (assumed), frame stiffness from slices of the solids, taken whole and halved. The joints between bedplate, columns and block open when the gas force on one frame passes 15.2 MN; the most is 8.2 MN.

Standing still, each throw shared half and half: the bearings carry 279 to 572 kN, the running gear included; from the driving end 572, 450, 471. The first is too high because the whole flywheel end is put on it and none on the next shaft bearing. The maker's alignment guide asks for more than 90 on every bearing, 10 to 140 on the first and 350 to 550 on the second and third from the driving end (RT-flex96C-B manual part 2, Table 4.2).

## Twisting of the shaft line

| | |
|---|---|
| one throw, from the solids | 3.28e9 N m per rad (three-dimensional elements, three meshes: 3.287, 3.287, 3.283; slices of the earlier, thicker webs gave 3.70e9) |
| natural frequencies, a minute | 135.7, 571, 1025 |
| same with the inertia the maker prints | 139.2, 593, 1057 |
| damper: spring from its leaves, ring | 6.6e6 N m per rad, 1989 kg m2; on its own 551 a minute; its oil damping is assumed |
| critical speeds below 110 a minute, strongest sum of phases first | order 11, 2-node, 52 (sum 6.9); order 17, 2-node, 34 (sum 5.2); order 22, 3-node, 47 (sum 4.4); order 24, 3-node, 43 (sum 4.1); order 17, 3-node, 60 (sum 3.2); order 10, 3-node, 103 (sum 3.0) |
| most vibration stress, line shaft, with the damper | 5.3 MPa at 103 a minute; 5.1 at 102 |
| most vibration stress, crankshaft journals, with the damper | 28.9 MPa at 110 a minute; 25.7 at 102 |
| most vibration stress, line shaft, damper dead | 5.5 MPa at 103 a minute; 5.3 at 102 |
| most vibration stress, crankshaft journals, damper dead | 32.2 MPa at 82 a minute; 25.9 at 102 |

The line shaft (80 m, 950 mm) and propeller are assumed; no critical speed of a 14-cylinder engine was found in a source we could open. The pressure in this sweep is the full-load curve scaled with the square of the speed.

## Which end is number one

Places are counted from the free end here, cylinders by the maker from the driving end. The table of moments fits four ways: as used, end for end, turning the other way, and both. No opened source prints the firing order of a 14-cylinder engine; a web encyclopedia, seen only as a search excerpt, gives an order without a source, and it cannot be made to fit the table (sum of squares 197 000 against 3.4). So the order below is an assumption about which end and which way, and a finding about the sequence. As used, in the maker's numbers, it is 1-8-14-9-2-5-10-12-7-3-4-13-11-6.

## Which way she turns, and which side carries the guide force

The workshop frame (`dense/layout.py`: +X exhaust side, Y from the free end, Z up) is the mirror image of the real engine; `dense/real.py` turns it round for everything published, and x means the exhaust side in both. After top dead centre the crank swings towards the exhaust side (`layout.TURN` = +1; maker: clockwise seen from the driving end, exhaust side on the right, RTA96C manual p. B-1 and B-4), so while the gas pushes, the crosshead leans on the fuel side with up to 996 kN. Sizes of forces do not depend on the frame.

## One cylinder out: does the press fit hold the shaft?

Made by `python analysis/engine/outage.py`. Computed; nothing here was built or measured. Solids used: shaft 2026-12-24 23:53:19 3149668ab84f, running 2026-12-24 23:44:59 b2393087ab5a, piston 2026-12-24 23:37:32 31801c51681f, bedplate 2026-12-24 23:53:19 06514cfd69ff.

The journals hold in the webs by friction alone. On the solids they lie at full diameter in the web over 370 mm; the groove beside the bearing takes the rest. With 1.77 mm of interference and friction 0.2, both **assumed**, a joint slips at 15.5 MN m (11.6 to 19.3 for friction 0.15 to 0.25). Safety = that over the largest twist in any journal; below 1 the joint would turn.

| Case | Speed, a minute | Largest twist, MN m | Safety | for friction 0.15 to 0.25 |
|---|---|---|---|---|
| all gear out, worst cylinder (number 14), at the 96 % the maker allows | 97.9 | 16.80 | 0.92 | 0.69 to 1.15 |
| all gear out, worst cylinder (number 11), full speed, not allowed | 102.0 | 15.20 | 1.02 | 0.76 to 1.27 |
| no fuel, worst cylinder (number 14), full speed, not allowed | 102.0 | 12.94 | 1.19 | 0.90 to 1.49 |
| no fuel, worst cylinder (number 14), worst speed up to 96 % | 94.0 | 12.70 | 1.22 | 0.91 to 1.52 |
| no fuel, worst cylinder (number 9), at the 96 % the maker allows | 97.9 | 12.26 | 1.26 | 0.95 to 1.58 |
| all firing, full speed | 102.0 | 10.76 | 1.44 | 1.08 to 1.79 |
| all firing, worst speed from 60 up | 101.0 | 10.77 | 1.44 | 1.08 to 1.79 |

**Is the case real?** At full speed, no: the maker lets a 14-cylinder engine with one cylinder out run at no more than 96 % speed and 90 % power (published for a sister engine of the same maker, `sources/cylinder_out.md`). At that allowed speed our joint still comes to 0.92. A real engine is allowed to run there, so our joint as assumed is weaker than the real one, or our shaft line behind the engine shakes harder than a real one. It is not a finding about the real engine.

**What it hangs on.** The shaft line behind the engine is assumed (80 m). With other lengths the largest twist at 96 % speed with all gear of one cylinder out is 12.8 MN m at 40 m (safety 1.21), 16.8 MN m at 80 m (safety 0.92), 13.8 MN m at 120 m (safety 1.12).

**Rule.** A factor of 2 is asked for by IACS UR M53 according to a search excerpt; the rule itself could not be opened, so it is not used as a check here. With all cylinders firing ours is 1.44: under that factor. The maker's shrink record (interference) and a torsion report of a real ship would settle both halves.

Second code: `model/dynamics.js` with the older masses gives 11.0 MN m with all firing and 19.0 with the gear of one cylinder out at full speed (`analysis/structure/results.json`). With all firing the two agree. With the gear out they are 25 % apart: close to a resonance a small difference in stiffness changes the answer much, so take neither figure as firm.
