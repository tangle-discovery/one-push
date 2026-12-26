# Teeth of the gear wheels

Measured on the solids by `python analysis/engine/gears.py`; computed, nothing here has been built. Solids used, by the time of their build (UTC) and the beginning of their sha256: shaft 2026-12-24 20:09:45 36d706a389e4, fuel 2026-12-24 20:28:00 c1463c3d0e10, bedplate 2026-12-24 20:05:35 45ccb4824d2d. Each pair is turned through one tooth pitch in 48 steps, at three places of the shared face.
Overlap: largest area in which the teeth cut each other, seen along the shaft. Backlash: how far the second wheel can turn alone, measured along its pitch circle, smallest and largest over the pitch. Off the middle: how far the stored or moved wheel stands from the middle of that play.

| pair | teeth | module | teeth reach into each other, mm | overlap, mm2 | play along the pitch circle, mm | play between the flanks, mm | allowed between the flanks, mm | off the middle, mm | positions without any free place | verdict |
|---|---|--:|--:|--:|---|---|---|---|--:|---|
| crankshaft wheel and intermediate wheel | 183 / 99 | 20 | 38.8 | 0 | 0.47 to 0.48 | 0.44 to 0.45 | 0.38 to 0.61 | -0.00 to 0.00 | 0 of 144 | good |
| intermediate wheel and wheel of the supply unit | 99 / 69 | 20 | 38.8 | 0 | 0.36 to 0.37 | 0.34 to 0.35 | 0.28 to 0.47 | -0.00 to 0.00 | 0 of 144 | good |
| servo wheel and pinion of servo pump 1 | 98 / 26 | 10 | 19 | 0 | 0.23 to 0.24 | 0.22 to 0.23 | 0.16 to 0.30 | -0.00 to 0.00 | 0 of 144 | good |
| servo wheel and pinion of servo pump 2 | 98 / 26 | 10 | 19 | 0 | 0.23 to 0.24 | 0.22 to 0.23 | 0.16 to 0.30 | -0.00 to 0.00 | 0 of 144 | good |
| servo wheel and pinion of servo pump 3 | 98 / 26 | 10 | 19 | 0 | 0.23 to 0.24 | 0.22 to 0.23 | 0.16 to 0.30 | -0.00 to 0.00 | 0 of 144 | good |
| servo wheel and pinion of servo pump 4 | 98 / 26 | 10 | 19 | 0 | 0.23 to 0.24 | 0.22 to 0.23 | 0.16 to 0.30 | -0.00 to 0.00 | 0 of 144 | good |
| servo wheel and pinion of servo pump 5 | 98 / 26 | 10 | 19 | 0 | 0.23 to 0.24 | 0.22 to 0.23 | 0.16 to 0.30 | -0.00 to 0.00 | 0 of 144 | good |
| servo wheel and pinion of servo pump 6 | 98 / 26 | 10 | 19 | 0 | 0.23 to 0.24 | 0.22 to 0.23 | 0.16 to 0.30 | -0.00 to 0.00 | 0 of 144 | good |
| flywheel and turning pinion, pushed in | 222 / 33 | 17.997 | 36.3 | 0 | 1.17 to 1.18 | 1.10 to 1.11 | 1.00 to 2.00 | -0.01 to 0.01 | 0 of 144 | good |

Where the limits come from. Crankshaft wheel: printed for a younger engine with the same train: WinGD X92DF Maintenance Manual, table 3-11, p. 77, usual when new, key 005. Intermediate wheel: printed for a younger engine with the same train: WinGD X92DF Maintenance Manual, table 3-11, p. 77, usual when new, key 006. Servo wheel: printed for a younger engine with the same train: WinGD X92DF Maintenance Manual, table 3-11, p. 77, usual when new, key 004. Flywheel: assumed, a slow open drive; no printed figure found.

What the printed table is. It belongs to a younger engine, the X92DF, whose gear train is laid out in the same way; no figure for this engine was found. Fig. 3-11 (p. 76) points with 005 at the crankshaft wheel and the intermediate wheel, with 006 at the intermediate wheel and the wheel of the supply unit, with 004 at the wheel of the servo pump unit and a pump pinion. 007 (0.28 to 0.43) is the wheel of the supply unit with a small pinion in a housing beside it; the manual gives it no name there and this machine has no such pair. A second column (0.63, 0.50, 0.34, 0.45) has the same heading as the first; it is not used here.

How it is measured. The table notes: "The backlash must be measured longitudinally along the tooth crown." The procedure in the same manual (p. 583, fig. 9-1 on p. 584) puts a feeler gauge between the flanks, or runs three lead wires, set at equal distances across the width of the wheel, through the teeth and adds the thickness on both flanks. We read that as the play square to the flanks, looked at along the length of the tooth. So the play along the pitch circle is multiplied by cos 20 degrees, 0.940, before it is compared. Read as a length on the tip circle instead, it would be 1 to 3 % more than along the pitch circle for the large wheels and 8 % more for a pump pinion.

The turning pinion stands 50 mm clear of the flywheel along the shaft when it is withdrawn.
