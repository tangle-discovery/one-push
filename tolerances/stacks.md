# Does it go together?

Five chains of sizes, made by `python tolerances/stacks.py`. The drawn value and the air in the joints are measured on the solids. **All tolerances on lengths are assumed** (0.05 mm + 0.1 mm per metre, a good large machine tool); only the limits marked so are printed by the maker. "Worst case" adds everything at its bad end; "by chance" is the root of the sum of the squares.

| chain | drawn | middle, in use | worst case | by chance | allowed | verdict |
|---|---:|---:|---:|---:|---:|---|
| piston crown under the cover at top dead centre | 65.70 | 63.89 | 61.60 to 66.19 | 63.03 to 64.76 | 20 to any | closes |
| main bearings in line, read as the opening of a crank web during a turn | 0.00 | 0.00 | -0.08 to 0.08 | -0.03 to 0.03 | -0.17 to 0.17 | closes |
| guide shoe between its rails, whole play | 0.80 | 0.72 | 0.06 to 1.38 | 0.36 to 1.07 | 0.2 to 1.35 | closes by chance only, not at worst |
| guide shoes along the shaft, both ends together | 3.20 | 3.20 | 2.65 to 3.75 | 2.85 to 3.55 | 0.6 to 2 | **does not close** |
| play of the teeth, crankshaft wheel and intermediate wheel | 0.47 | 0.41 | -0.05 to 0.86 | 0.13 to 0.68 | 0.38 to 0.61 | **does not close** |
| play of the teeth, intermediate wheel and wheel of the supply unit | 0.36 | 0.19 | -0.19 to 0.56 | -0.02 to 0.39 | 0.28 to 0.47 | **does not close** |
| free way of the oil piston above the closed exhaust valve | 9.20 | 6.87 | 5.08 to 8.66 | 5.78 to 7.97 | 0.5 to any | closes |

## Piston crown under the cover at top dead centre

If this chain runs short the piston strikes the cover; if it runs long the engine compresses too little. The shims under the piston rod (5 and 2 mm) are there to take up what is left.

Limit: assumed: 20 mm keeps crown and cover apart when the engine races; no printed figure found.

- air at girder and column foot closes when the tie rods and cover studs are drawn tight: -0.60 (measured)
- air at column and block closes when the tie rods and cover studs are drawn tight: -0.40 (measured)
- air at block and support ring closes when the tie rods and cover studs are drawn tight: -1.00 (measured)
- air at support ring and liner closes when the tie rods and cover studs are drawn tight: -0.50 (measured)
- air at liner and joint ring closes when the tie rods and cover studs are drawn tight: -0.20 (measured)
- air at joint ring and cover closes when the tie rods and cover studs are drawn tight: -0.20 (measured)
- air at rod foot and shims closes: +1.00 (measured)
- air at crown and rod closes: +0.40 (measured)
- half the play of the main bearing, the running gear hangs low under load: +0.35 (measured)
- half the play of the bottom end, the running gear hangs low under load: +0.35 (measured)
- play under the crosshead pin, the running gear hangs low under load: +0.25 (measured)
- cold to warm: running gear 55 C, frame and block 45 C: -1.26 (computed on assumed temperatures)
- bearing line to the top of the girder: +/- 0.092 (assumed)
- column: +/- 0.484 (assumed)
- block and support ring: +/- 0.386 (assumed)
- liner, collar to top: +/- 0.094 (assumed)
- joint ring: +/- 0.050 (assumed)
- hollow of the cover: +/- 0.060 (assumed)
- crank radius: +/- 0.175 (assumed)
- connecting rod between centres: +/- 0.340 (assumed)
- crosshead pin, half: +/- 0.095 (assumed)
- piston rod: +/- 0.424 (assumed)
- piston crown: +/- 0.093 (assumed)

Compression ratio: 18.1 drawn, 18.04 to 18.59 at worst, allowed 15 to 22 (computed; allowed band: what the published pressures permit (params/engine.json)).

## Main bearings in line, read as the opening of a crank web during a turn

Four neighbouring bearings decide how far one crank opens. The gauge stands 848 from the shaft line, the bearings 1680 apart. A bearing may lie 0.17 off its line at worst, 0.34 by chance. The bend is taken as that of a jointed bar: the shaft is stiffer, so this is the unkind side. The table of planned sag (same manual, table L4) stops at 12 cylinders: for 14 nothing is printed.

Limit: published: Sulzer RTA96C Marine Installation Manual, issue V.04, table L6, p. L-11: +/-0.17 for the inner cranks, up and down, when the engine is aligned; WinGD X92DF Maintenance Manual, issue 002, 2020-10 (same maker, bore 920, a younger engine, not this one), table 8-2 allows 0.76 before a repair.

- bore of the girder off the common line: +/- 0.013, 4 times (assumed)
- thickness of the lower shell: +/- 0.003, 4 times (assumed)
- journal out of round and out of line: +/- 0.005, 4 times (assumed)

## Guide shoe between its rails, whole play

Below the range the shoe seizes, above it the crosshead slaps.

Limit: published: WinGD X92DF Maintenance Manual, issue 002, 2020-10 (same maker, bore 920, a younger engine, not this one), table 3-5 key 003, p. 69, tie rods tight.

- rails and shoe warm up together with the frame at 45 C, shoe at 55 C, width 700 (assumed): -0.08 (computed on assumed temperatures)
- distance of the two rails, over their length: +/- 0.300 (assumed)
- rail liners, thickness, two: +/- 0.060 (assumed)
- shoe with its white metal, thickness: +/- 0.100 (assumed)
- columns out of square after tightening the tie rods: +/- 0.150 (assumed)
- shims, one step: +/- 0.050 (assumed)

## Guide shoes along the shaft, both ends together

The shims under the side strips set this play. As drawn it is too wide before any tolerance is counted.

Limit: published: WinGD X92DF Maintenance Manual, issue 002, 2020-10 (same maker, bore 920, a younger engine, not this one), table 3-5 key 005, p. 69.

- distance of the rails: +/- 0.300 (assumed)
- strips and shims: +/- 0.100 (assumed)
- length of the crosshead pin and shoes: +/- 0.150 (assumed)

## Play of the teeth, crankshaft wheel and intermediate wheel

Every 0.1 mm of centre distance is worth 0.073 of play. The crank sinks by about the size of the whole printed range, so wheel and axle must be set with the shaft lying in its bearings. No tolerance on drawings closes this chain: the centre is found at assembly, with a feeler between the teeth, and only then is the axle fixed.

Limit: published: WinGD X92DF Maintenance Manual, issue 002, 2020-10 (same maker, bore 920, a younger engine, not this one), table 3-11, p. 77.

- the crankshaft lies on the bottom of its bearing, 0.35 low: +0.23 (measured)
- wheels at 55 C, frame at 45 C: -0.30 (computed on assumed temperatures)
- tooth thickness of both wheels: +/- 0.060 (assumed)
- wheels out of true: +/- 0.050 (assumed)
- centres of the two shafts, bored in place: +/- 0.242 (assumed)
- half the play of the wheel on its axle: +/- 0.105 (published range, X92DF table 3-11)

## Play of the teeth, intermediate wheel and wheel of the supply unit

The supply unit stands on the outside of the frame; its shims set this play at assembly, for the tolerances alone do not.

Limit: published: WinGD X92DF Maintenance Manual, issue 002, 2020-10 (same maker, bore 920, a younger engine, not this one), table 3-11, p. 77.

- wheels at 55 C, frame at 45 C: -0.18 (computed on assumed temperatures)
- tooth thickness of both wheels: +/- 0.060 (assumed)
- wheels out of true: +/- 0.050 (assumed)
- centres of the two shafts, bored in place: +/- 0.159 (assumed)
- half the play of the wheel on its axle: +/- 0.105 (published range, X92DF table 3-11)

## Free way of the oil piston above the closed exhaust valve

If no way were left the oil piston would hold the hot valve off its seat; the gas would cut the seat within hours.

Limit: assumed: half a millimetre must stay free. No printed figure is used.

- the hot spindle grows: stem at 140 C, head at 500 C: -3.65 (computed on assumed temperatures)
- cage and actuator grow at 80 C: +1.32 (computed on assumed temperatures)
- length of the spindle: +/- 0.236 (assumed)
- seat, cage, actuator, stacked height: +/- 0.350 (assumed)
- two joints pressed by their studs: +/- 0.100 (assumed)
- oil piston and its cover: +/- 0.100 (assumed)
- regrinding of the seats, set by new shims: +/- 1.000 (assumed)
