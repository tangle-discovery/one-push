# Fits and running clearances

How tightly the parts of the machine sit in each other. Made by `python tolerances/fits.py`; every size is measured on the solids named at the end, every wanted range says where it comes from. Nothing here has been built.

**58 fits, 34 drawn inside their range, 24 outside.** Most of those outside have one cause: the solids were drawn with 0.3 to 1 mm of air between fitted faces because the drawing rule (dense/BUILDERS.md, rule 4) forbids pieces to run into each other. That is right for a picture and wrong for a bearing, a press fit or a pump plunger. The range is what a workshop would have to make; "drawn" is what the solids show today.

Clearance is hole minus shaft on the diameter, or the whole play of flat faces, in millimetres. A minus sign means the parts grip each other. "X92DF" is a younger engine of the same maker with a bore of 920: its printed figures stand in where nothing is printed for ours.

## Shaft

| fit | nominal | wanted | drawn | hot | verdict | too small | too large |
|---|---:|---:|---:|---:|---|---|---|
| main bearing: journal in its white metal, all 17 | 990 | 0.4 to 0.7 | 0.7 | 0.46 to 0.76 | inside | The oil film has no room, the metal runs hot and wipes. | The shaft pounds in its bearing and leaves its line; oil runs out at the sides and the next bearings starve. |
| main bearing shells in girder and cap | 1079.4 | -0.25 to 0 | 0.6 |  | **outside** | The shell is bent inward and pinches the shaft. | The shell moves in its seat, frets, blocks its own oil hole or turns with the shaft. |
| thrust collar between its pads, whole play along the shaft |  | 0.8 to 1.3 | 1.6 |  | **outside** | The pads tilt too little to draw in oil; collar and pads burn. | The whole shaft shuttles when the propeller changes direction, and the crank webs load the rod bearings from the side. |
| main journals shrunk into the crank webs | 990 | -1.94 to -1.15 | 0.6 |  | **outside** | The web stretches past its yield point and the grip is lost for good. | The journal creeps round in the web, the cranks lose their angles and the engine wrecks its own timing. |

Where the numbers come from:

- *main bearing: journal in its white metal, all 17*: published: WinGD X92DF Maintenance Manual, issue 002, 2020-10 (same maker, bore 920, a younger engine, not this one), table 3-4, p. 68: 0.4 to 0.7 when new, 0.9 worn out, 0.95 for the wide one. For this engine Wärtsilä RT-flex96C-B Marine Installation Manual, part 2, table 4.1, p. 21-21, prints 0.7 as the clearance of its alignment sum. Tolerance: shaft 990 h6 (0 / -0.056), bore +0.40 / +0.644: the grade of the shaft is assumed, the bore gets what is left of the play.
- *main bearing shells in girder and cap*: assumed: a thin shell is held by being a little longer than its seat, so it must press outward; outside 1080 published, Sulzer RTA96C Marine Installation Manual, issue V.04, p. K-4. Tolerance: seat H7, shell pressed by its two joint faces (amount assumed, the maker measures it as crush). Note: drawn loose, made to the drawing air of BUILDERS.md rule 4 (0.3 to 1 mm between fitted faces), not to a fit.
- *thrust collar between its pads, whole play along the shaft*: published: WinGD X92DF Maintenance Manual, issue 002, 2020-10 (same maker, bore 920, a younger engine, not this one), table 3-3 key 001, p. 66: 0.8 to 1.3, 2.5 worn out. Tolerance: set with the shims behind the pads.
- *main journals shrunk into the crank webs*: computed: least = what just carries the largest twist of the shaft with all cylinders firing (11.0 MNm, analysis/structure/results.json), most = where the web begins to yield; friction 0.2 and yield 350 MPa assumed (params/structure.json). Wanted 1.77 mm, 1/559 of the diameter, assumed. Tolerance: interference 1.77 +/- 0.10, each part ground to +/- 0.05 (assumed). Note: the solids show no grip at all: the hole is drawn wider than the journal.

## Running gear

| fit | nominal | wanted | drawn | hot | verdict | too small | too large |
|---|---:|---:|---:|---:|---|---|---|
| bottom-end bearing on the crankpin, up and down | 990 | 0.65 to 0.95 | 0.7 | 0.71 to 1.01 | inside | No room for the oil film, the metal wipes and can weld to the pin. | The rod hammers on its pin every turn; white metal cracks and breaks out. |
| the same, across, at the joint of the two halves | 990 | 0.75 to 1.05 | 0.7 | 0.81 to 1.11 | **outside** | The joint edge scrapes the oil off the pin. | Oil escapes before it reaches the loaded side. |
| bottom-end shells in rod and cap | 1049.4 | -0.25 to 0 | 0.6 |  | **outside** | The shell buckles inward. | The shell works in its seat and turns. |
| crosshead bearing, up and down | 900 | 0.7 to 1 | 0.85 | 0.70 to 1.00 | inside | This bearing only rocks and never builds a full film: too tight and it wipes at once. | The pin is thrown from side to side of its bearing when the load changes, and knocks. |
| crosshead bearing, lower half, across | 900 | 0.5 to 0.85 | 0.5 | 0.50 to 0.85 | inside | The oil pocket at the joint is closed. | The load sits on a narrow strip of the metal. |
| crosshead bearing, upper half, across | 900 | 0.6 to 0.9 | 1.2 | 0.60 to 0.90 | **outside** | The cap pinches the pin. | Oil at high pressure escapes at the joint before it lifts the pin. |
| guide shoe on the end of the crosshead pin | 900 | 0.18 to 0.46 | 0.6 | 0.38 to 0.66 | **outside** | The shoe cannot follow the pin and tips in its guide. | The shoe knocks when the side push changes direction, twice a turn. |
| bush of the guide shoe in the shoe | 926 | -0.5 to 0 | 0.6 |  | **outside** | The bush closes on the pin after pressing in and must be bored again. | The bush turns or walks out sideways. |
| guide shoe between its rails, across the engine, both sides together |  | 0.2 to 1.35 | 0.8 |  | inside | The shoe seizes as soon as the frame warms unevenly. | The crosshead slaps from rail to rail and the piston rod rubs its gland. |
| guide shoes along the shaft, both ends together |  | 0.6 to 2 | 3.2 |  | **outside** | The strips bind when the shaft grows warm and moves its cranks along. | The rod may walk along the pin; its bearing loads one edge. |

Where the numbers come from:

- *bottom-end bearing on the crankpin, up and down*: published: WinGD X92DF Maintenance Manual, issue 002, 2020-10 (same maker, bore 920, a younger engine, not this one), table 3-9 key 004, p. 73; 1.15 worn out. Tolerance: shaft 990 h6 (0 / -0.056), bore +0.65 / +0.894: the grade of the shaft is assumed, the bore gets what is left of the play.
- *the same, across, at the joint of the two halves*: published: WinGD X92DF Maintenance Manual, issue 002, 2020-10 (same maker, bore 920, a younger engine, not this one), table 3-9 keys 005 and 006, p. 73. Tolerance: white metal of each half bored a little wider at its joint.
- *bottom-end shells in rod and cap*: assumed, as for the main shells; outside 1030 published, Sulzer RTA96C Marine Installation Manual, issue V.04, p. K-14. Tolerance: seat H7, shell pressed by its joint faces. Note: drawn loose, made to the drawing air of BUILDERS.md rule 4 (0.3 to 1 mm between fitted faces), not to a fit.
- *crosshead bearing, up and down*: published: WinGD X92DF Maintenance Manual, issue 002, 2020-10 (same maker, bore 920, a younger engine, not this one), table 3-9 key 001, p. 73; 1.15 worn out. Tolerance: shaft 900 h7 (0 / -0.090), bore +0.70 / +0.910: the grade of the shaft is assumed, the bore gets what is left of the play; h7 of the pin is what the same manual prints for its own, 920 0/-0.09 (table 3-5 key 007, p. 69).
- *crosshead bearing, lower half, across*: published: WinGD X92DF Maintenance Manual, issue 002, 2020-10 (same maker, bore 920, a younger engine, not this one), table 3-9 key 003, p. 73. Tolerance: bore of the lower half.
- *crosshead bearing, upper half, across*: published: WinGD X92DF Maintenance Manual, issue 002, 2020-10 (same maker, bore 920, a younger engine, not this one), table 3-9 key 002, p. 73. Tolerance: bore of the upper half; to keep the play up and down it must be bored off centre.
- *guide shoe on the end of the crosshead pin*: published: WinGD X92DF Maintenance Manual, issue 002, 2020-10 (same maker, bore 920, a younger engine, not this one), table 3-5 key 008, p. 69: 0.09 to 0.23 on the radius, so twice that on the diameter; 0.25 on the radius worn out. Tolerance: shaft 900 h7 (0 / -0.090), bore +0.18 / +0.370: the grade of the shaft is assumed, the bore gets what is left of the play.
- *bush of the guide shoe in the shoe*: assumed: a bronze bush pressed in, up to half a thousandth of the diameter. Tolerance: shoe H7, bush oversize. Note: drawn loose, made to the drawing air of BUILDERS.md rule 4 (0.3 to 1 mm between fitted faces), not to a fit.
- *guide shoe between its rails, across the engine, both sides together*: published: WinGD X92DF Maintenance Manual, issue 002, 2020-10 (same maker, bore 920, a younger engine, not this one), table 3-5 key 003, p. 69; 1.50 worn out; only with the tie rods tight. Tolerance: set with shims at assembly.
- *guide shoes along the shaft, both ends together*: published: WinGD X92DF Maintenance Manual, issue 002, 2020-10 (same maker, bore 920, a younger engine, not this one), table 3-5 key 005, p. 69; 2.5 worn out. Tolerance: set with the shims under the side strips.

## Cylinder

| fit | nominal | wanted | drawn | hot | verdict | too small | too large |
|---|---:|---:|---:|---:|---|---|---|
| edge of the piston crown in the liner | 949.4 | 2.54 to 14 | 10.6 | 0.70 to 12.16 | inside | The steel crown rubs the iron liner and both score within hours. | A deep ring of dead gas round the crown: unburnt fuel, soot and heat on the top ring. |
| edge of the crown in the antipolishing ring | 949.4 | 2.07 to 4 | 2.6 | 0.84 to 2.77 | inside | The crown strikes the ring at each top centre. | Coke builds up on the crown and polishes the oil off the liner. |
| bronze bands of the piston skirt in the liner | 959.3 | 0.7 to 0.94 | 0.7 | 0.44 to 0.68 | inside | Hot, the bands seize in the liner. | The piston leans, and the edge of the crown takes the side push. |
| gap between the ends of a piston ring, cold, in a new bore |  | 5 to 8 | 6.2 |  | inside | The ends meet, the ring bows outward, breaks and tears the liner. | Hot gas blows past and cuts a groove. |
| piston rings up and down in their grooves |  | 0.45 to 0.58 | 1.5 |  | **outside** | Coke jams the ring, it no longer follows the liner and gas blows by. | The ring is beaten up and down and hammers its groove wide. |
| cylinder liner through the deck of the block | 1172 | 1 to 4 | 3 | 0.42 to 3.42 | inside | The liner cannot grow and cracks under its collar. | The rubber rings are squeezed out and water runs into the scavenge space. |
| antipolishing ring in its recess in the liner | 977.2 | 0.5 to 1.6 | 0.8 | -0.12 to 0.98 | inside | The hot ring bursts the top of the liner. | Coke packs behind the ring and lifts it. |
| water guide jackets round liner collar and cover | 1288 | 0.7 to 1.4 | 1 to 2.6 |  | **outside** | The jacket sticks on the cover and does not come off at an overhaul. | The rubber rings are squeezed out and cooling water is lost. |
| piston rod through the box of the gland | 370 | 3 to 8 | 6 | 2.98 to 7.99 | inside | The steel rod rubs iron and scores along its whole length. | The rings have too little to rest on and tilt. |
| scraper and sealing rings on the piston rod | 370 | -0.05 to 0 | 0.6 |  | **outside** | The rod runs dry and hot. | Oil from the crankcase goes up into the scavenge air, soot comes down into the oil. |
| scraper rings up and down in their grooves |  | 0.1 to 0.17 | 0.1 to 0.9 |  | **outside** | The ring sticks and no longer follows the rod. | Oil is pumped past the ring at every stroke. |

Where the numbers come from:

- *edge of the piston crown in the liner*: computed: the crown grows 1.84 more than the liner, and must still leave the 0.7 of the bronze bands, so that these touch first; upper end assumed. Tolerance: liner bore 960 H8 (+0.14 / 0), crown 0 / -0.20, both assumed.
- *edge of the crown in the antipolishing ring*: computed: as for the crown, with the ring at 200 C: the crown grows 1.23 more; upper end assumed, the ring must stand inside the liner bore to scrape the coke off. Tolerance: ring bore H8, crown 0 / -0.20, assumed.
- *bronze bands of the piston skirt in the liner*: published: WinGD X92DF Maintenance Manual, issue 002, 2020-10 (same maker, bore 920, a younger engine, not this one), table 3-10 key 003, p. 74: skirt 919.3 0/-0.1 in a bore of 920; the bore tolerance (H8) is assumed. Tolerance: liner 960 H8 (+0.14 / 0), bands 959.3 0 / -0.1.
- *gap between the ends of a piston ring, cold, in a new bore*: computed: a ring at 190 C in a liner of 70 C at the ports closes by 4.0; one millimetre must be left (assumed), three more are allowed (assumed). Tolerance: +/- 1.5. Note: every millimetre worn off the radius of the liner opens the gap by 6.3 mm: seen through the ports it is a wear gauge.
- *piston rings up and down in their grooves*: published: WinGD X92DF Maintenance Manual, issue 002, 2020-10 (same maker, bore 920, a younger engine, not this one), table 3-10, p. 74 and 75: 0.50 to 0.58 for the top ring, 0.45 to 0.53 below; 0.80 to 1.00 worn out. Tolerance: groove +0.50 / +0.45, ring 0 / -0.03. Note: section 20 by 30 is published (Sulzer RTA96C Marine Installation Manual, issue V.04, p. K-17); the ring in the solids is 19.1 high.
- *cylinder liner through the deck of the block*: assumed: the liner hangs from its collar and must be free below it; rubber rings seal. Tolerance: as cast and turned, +/- 0.5.
- *antipolishing ring in its recess in the liner*: computed low end: ring at 200 C, liner at 175 C, ring steel grows 0.6 more; both assumed; high end assumed. Tolerance: recess H9, ring -0.6 / -0.8.
- *water guide jackets round liner collar and cover*: published: WinGD X92DF Maintenance Manual, issue 002, 2020-10 (same maker, bore 920, a younger engine, not this one), table 3-6 keys 001 to 004, p. 70: 0.70 to 1.40 at four places of the jacket on the cover; which place is which is not told apart here. Tolerance: set by the turned diameters.
- *piston rod through the box of the gland*: computed low end: twice the play of guide shoe and bands, 1.35 and 0.94, and a margin; high end assumed. Tolerance: box turned to +/- 0.2.
- *scraper and sealing rings on the piston rod*: assumed: springs press the segments on the rod, there is no play at all. Tolerance: rod 370 -0.062 / -0.119: the maker prints these two figures for his rod of 360 (WinGD X92DF Maintenance Manual, issue 002, 2020-10 (same maker, bore 920, a younger engine, not this one), table 3-10 key 004, p. 75). Note: drawn 0.3 off the rod all round.
- *scraper rings up and down in their grooves*: published: WinGD X92DF Maintenance Manual, issue 002, 2020-10 (same maker, bore 920, a younger engine, not this one), table 3-7 key 006, p. 71; 0.20 worn out. Tolerance: groove and ring ground together.

## Exhaust valve

| fit | nominal | wanted | drawn | hot | verdict | too small | too large |
|---|---:|---:|---:|---:|---|---|---|
| stem of the exhaust valve in its guide | 92 | 0.33 to 0.405 | 0.36 | 0.31 to 0.38 | inside | The hot stem grows fast in its bush and the valve hangs open. | Gas climbs the stem, burns the seal, and the valve sits crooked on its seat. |
| guide bush in the valve cage | 136 | -0.12 to 0 | 0 |  | inside | The bush closes on the stem. | The bush works loose and gas passes behind it. |
| piston of the air spring in its cylinder | 338.4 | 0.6 to 1.8 | 1.6 | 0.60 to 1.80 | inside | Piston and cylinder seize and the valve stays open. | The rings hang out of their grooves and break. |
| oil piston that opens the valve, in its liner | 159.8 | 0.1 to 0.25 | 0.2 | 0.10 to 0.25 | inside | It seizes and the valve does not open. | Oil leaks past and the valve opens late and too little. |
| valve seat ring in the cylinder cover | 634 | 0.1 to 0.7 | 0.4 |  | inside | The hot ring grips the cover and cannot be drawn. | Cooling water passes the rubber rings into the exhaust. |

Where the numbers come from:

- *stem of the exhaust valve in its guide*: published: WinGD X92DF Maintenance Manual, issue 002, 2020-10 (same maker, bore 920, a younger engine, not this one), table 3-8, p. 72: spindle 90 -0.33/-0.37 in a bush 90 +0.035/0. Worn out when the spindle is 89.40 or the bush 90.45 (91.45 at its other end). Tolerance: bush H7, spindle -0.33 / -0.37.
- *guide bush in the valve cage*: assumed: pressed in cold (dense/know/valve.json), up to 0.9 thousandths of the diameter. Tolerance: cage H7, bush oversize. Note: drawn loose, made to the drawing air of BUILDERS.md rule 4 (0.3 to 1 mm between fitted faces), not to a fit.
- *piston of the air spring in its cylinder*: assumed: the rings seal, the piston must never touch. Tolerance: cylinder H8, piston -0.8 / -1.5.
- *oil piston that opens the valve, in its liner*: assumed: a piston with two rings at 200 bar. Tolerance: liner H7, piston -0.10 / -0.20.
- *valve seat ring in the cylinder cover*: assumed: put in by hand, sealed by rubber rings; outside 634 published, Sulzer RTA96C Marine Installation Manual, issue V.04, p. K-12. Tolerance: cover H8, ring -0.1 / -0.4.

## Fuel

| fit | nominal | wanted | drawn | hot | verdict | too small | too large |
|---|---:|---:|---:|---:|---|---|---|
| plunger of the fuel pump in its barrel | 45.94 | 0.05 to 0.076 | 0.06 | 0.05 to 0.08 | inside | The plunger seizes when the hot fuel arrives before the barrel is warm. | At 1000 bar the fuel leaks back, the rail loses pressure and the engine its power. |
| cam roller on its pin | 49 | 0.02 to 0.106 | 0.06 |  | inside | The roller stops turning and is ground flat by the cam. | The roller hammers its pin three times a turn of the camshaft. |
| camshaft of the fuel pumps and its wheel shaft in their bearings | 120 | 0.306 to 0.474 | 0.4 |  | inside | The bearing wipes. | The gear wheels leave their pitch line and the teeth knock. |
| shaft of a servo oil pump in its bearing | 69.7 | 0.28 to 0.504 | 0.5 |  | inside | The bearing wipes. | The small pinion tips and its teeth carry on one edge. |
| injector needle in the tip that guides it | 16 | 0.004 to 0.012 | 0.008 | 0.00 to 0.01 | inside | The needle sticks open and fuel burns the tip off. | The needle comes down beside its seat and dribbles. |
| fuel quantity piston in its sleeve | 45.96 | 0.02 to 0.06 | 0.04 |  | inside | It sticks and the cylinder gets no fuel. | Fuel passes the piston and the measured quantity is wrong. |

Where the numbers come from:

- *plunger of the fuel pump in its barrel*: published: WinGD X92DF Maintenance Manual, issue 002, 2020-10 (same maker, bore 920, a younger engine, not this one), table 3-13 key 001, p. 81: on the radius 0.025 to 0.028 below and 0.035 to 0.038 at the pressure end, plungers of 42, 44 and 46; twice that on the diameter; 0.045 on the radius worn out. Tolerance: lapped as a pair. Note: a leak goes with the third power of the play: drawn as it is, some 150 times the leak of the printed pair.
- *cam roller on its pin*: published: WinGD X92DF Maintenance Manual, issue 002, 2020-10 (same maker, bore 920, a younger engine, not this one), table 3-13 key 003, p. 81: 0.010 to 0.053 on the radius; 0.08 worn out. Tolerance: pin 0 / -0.013, bore +0.04 / +0.01.
- *camshaft of the fuel pumps and its wheel shaft in their bearings*: published: WinGD X92DF Maintenance Manual, issue 002, 2020-10 (same maker, bore 920, a younger engine, not this one), table 3-12 key 002, p. 79: 0.153 to 0.237 on the radius; 0.33 worn out. Tolerance: journals h6, bearings bored to what is left.
- *shaft of a servo oil pump in its bearing*: published: WinGD X92DF Maintenance Manual, issue 002, 2020-10 (same maker, bore 920, a younger engine, not this one), table 3-12 key 005, p. 79: 0.14 to 0.252 on the radius; 0.31 worn out. Tolerance: shaft h6, bearing bored to what is left.
- *injector needle in the tip that guides it*: assumed: lapped pairs of this kind are quoted at a few thousandths of a millimetre; no printed figure found. Tolerance: lapped as a pair.
- *fuel quantity piston in its sleeve*: assumed: a lapped piston at 1000 bar, taken between needle and plunger. Tolerance: ground and lapped.

## Gears

| fit | nominal | wanted | drawn | hot | verdict | too small | too large |
|---|---:|---:|---:|---:|---|---|---|
| intermediate gear wheel on its axle | 300 | 0.182 to 0.288 | 0.8 |  | **outside** | The bush wipes, the wheel stops and the teeth shear. | The wheel leans and the teeth carry on one end. |
| intermediate gear wheel along its axle, whole play |  | 0.6 to 1.1 | 1.2 |  | **outside** | The washers wipe. | The wheel walks to and fro and its teeth wear a step. |
| teeth: wheel on the crankshaft and intermediate wheel |  | 0.38 to 0.61 | 0.47 to 0.48 |  | inside | Teeth press on both flanks, heat up and pit. | The teeth knock at every firing and the pumps run out of step. |
| teeth: intermediate wheel and wheel of the supply unit |  | 0.28 to 0.47 | 0.36 to 0.37 |  | inside | Teeth press on both flanks, heat up and pit. | The teeth knock at every firing and the pumps run out of step. |
| teeth: servo wheel and its six pinions |  | 0.16 to 0.3 | 0.23 to 0.24 |  | inside | Teeth press on both flanks, heat up and pit. | The teeth knock at every firing and the pumps run out of step. |

Where the numbers come from:

- *intermediate gear wheel on its axle*: published: WinGD X92DF Maintenance Manual, issue 002, 2020-10 (same maker, bore 920, a younger engine, not this one), table 3-11 key 003, p. 77. Tolerance: shaft 300 h6 (0 / -0.032), bore +0.18 / +0.256: the grade of the shaft is assumed, the bore gets what is left of the play.
- *intermediate gear wheel along its axle, whole play*: published: WinGD X92DF Maintenance Manual, issue 002, 2020-10 (same maker, bore 920, a younger engine, not this one), table 3-11 key 001, p. 77; 1.5 worn out. Tolerance: set by the thrust washers.
- *teeth: wheel on the crankshaft and intermediate wheel*: published: printed for a younger engine with the same train: WinGD X92DF Maintenance Manual, table 3-11, p. 77, usual when new, key 005. Tolerance: tooth thickness. Note: measured by analysis/engine/gears.py on the solids of 2026-12-24 18:51 UTC, not here: run that first.
- *teeth: intermediate wheel and wheel of the supply unit*: published: printed for a younger engine with the same train: WinGD X92DF Maintenance Manual, table 3-11, p. 77, usual when new, key 006. Tolerance: tooth thickness. Note: measured by analysis/engine/gears.py on the solids of 2026-12-24 18:51 UTC, not here: run that first.
- *teeth: servo wheel and its six pinions*: published: printed for a younger engine with the same train: WinGD X92DF Maintenance Manual, table 3-11, p. 77, usual when new, key 004. Tolerance: tooth thickness. Note: measured by analysis/engine/gears.py on the solids of 2026-12-24 18:51 UTC, not here: run that first.

## Bolts

| fit | nominal | wanted | drawn | hot | verdict | too small | too large |
|---|---:|---:|---:|---:|---|---|---|
| tie rod in the rings that steady it | 144 | 0.5 to 2.5 | 1 |  | inside | The rod hangs in the ring and its lower half stays slack. | The rod swings and can break from it. |
| thread of the tie rods and their nuts | 140.766 | -6.5 to 0 | 3.23 |  | **outside** | The nut cannot be turned on. | Nothing holds: the nut would slide over the thread. |
| thread of the cover studs and their hydraulic nuts | 105 | -6.5 to 0 | -3.5 |  | inside | The nut cannot be turned on. | Nothing holds: the nut would slide over the thread. |
| lower end of the cover studs in the block | 105 | -6.5 to 0 | -3.5 |  | inside | The nut cannot be turned on. | Nothing holds: the nut would slide over the thread. |
| main bearing studs, their nuts and the tapped girder | 64 | -6.5 to 0 | 0.3 to 0.4 |  | **outside** | The nut cannot be turned on. | Nothing holds: the nut would slide over the thread. |
| studs of the bottom end and their nuts | 110 | -6.5 to 0 | 0 |  | inside | The nut cannot be turned on. | Nothing holds: the nut would slide over the thread. |
| studs of the crosshead cap and their nuts | 80 | -6.5 to 0 | -1.6 |  | inside | The nut cannot be turned on. | Nothing holds: the nut would slide over the thread. |
| studs of the piston rod foot and their nuts | 68 | -6.5 to 0 | 0 |  | inside | The nut cannot be turned on. | Nothing holds: the nut would slide over the thread. |
| studs of the valve cage and their nuts | 72 | -6.5 to 0 | 0 |  | inside | The nut cannot be turned on. | Nothing holds: the nut would slide over the thread. |
| holding-down bolts and their nuts | 64 | -6.5 to 0 | 0.3 |  | **outside** | The nut cannot be turned on. | Nothing holds: the nut would slide over the thread. |
| bolts of the shaft couplings and their nuts | 100 | -6.5 to 0 | 0.6 to 1 |  | **outside** | The nut cannot be turned on. | Nothing holds: the nut would slide over the thread. |
| fitted bolts that join the two halves of the crankshaft | 106 | -0.022 to 0.035 | 0.4 |  | **outside** | The bolt has to be driven with force and scores its hole. | A few bolts carry all the twist and shear one after the other. |
| fitted bolts of flywheel and propeller shaft | 94.8 | -0.022 to 0.035 | 0.6 to 0.8 |  | **outside** | As above. | As above. |
| fitted bolts between the cylinder blocks | 36 | -0.016 to 0.025 | 1 |  | **outside** | The bolt has to be driven with force. | The blocks slide on each other and the row of cylinders loses its line. |
| thrust sleeves in the foot of the bedplate | 120 | 0 to 0.057 | 0.4 |  | **outside** | The sleeve does not go in. | The push of the propeller moves the engine before the sleeve takes it. |
| dowels of bottom end, rod foot and piston crown | 24.6 | -0.02 to 0.05 | 0.3 to 0.8 |  | **outside** | The parts cannot be put together by hand. | The dowel locates nothing: a bearing bored in one piece goes back together with a step. |
| studs and bolts through plain holes, air in per cent of the thread | 108 | 2 to 16 % | 8.33 to 15.8 % |  | inside | The bolt bends when the parts shift. | The nut sinks into the hole. |

Where the numbers come from:

- *tie rod in the rings that steady it*: assumed: free to stretch, too tight to swing. Tolerance: +/- 0.5. Note: the shank is drawn 144 thick and the rod weighs 1197 kg; the maker prints 1220 kg (Wärtsilä RT-flex96C-B Marine Installation Manual, part 2, p. 18-3), which wants a shank of about 146.
- *thread of the tie rods and their nuts*: computed: the hole must lie between the root and the crest of the thread; a metric thread of pitch 6 is 1.0825 x 6 deep on the diameter (pitch 6 published for the rod studs, Sulzer RTA96C Marine Installation Manual, issue V.04, p. K-14; assumed for the others). Tolerance: 6g in 6H. Note: crest measured on the drawn ridges, after their edges are broken.
- *thread of the cover studs and their hydraulic nuts*: computed: the hole must lie between the root and the crest of the thread; a metric thread of pitch 6 is 1.0825 x 6 deep on the diameter (pitch 6 published for the rod studs, Sulzer RTA96C Marine Installation Manual, issue V.04, p. K-14; assumed for the others). Tolerance: 6g in 6H. Note: crest measured on the drawn ridges, after their edges are broken.
- *lower end of the cover studs in the block*: computed: the hole must lie between the root and the crest of the thread; a metric thread of pitch 6 is 1.0825 x 6 deep on the diameter (pitch 6 published for the rod studs, Sulzer RTA96C Marine Installation Manual, issue V.04, p. K-14; assumed for the others). Tolerance: 6g in 6H. Note: crest measured on the drawn ridges, after their edges are broken.
- *main bearing studs, their nuts and the tapped girder*: computed: the hole must lie between the root and the crest of the thread; a metric thread of pitch 6 is 1.0825 x 6 deep on the diameter (pitch 6 published for the rod studs, Sulzer RTA96C Marine Installation Manual, issue V.04, p. K-14; assumed for the others). Tolerance: 6g in 6H. Note: crest measured on the drawn ridges, after their edges are broken.
- *studs of the bottom end and their nuts*: computed: the hole must lie between the root and the crest of the thread; a metric thread of pitch 6 is 1.0825 x 6 deep on the diameter (pitch 6 published for the rod studs, Sulzer RTA96C Marine Installation Manual, issue V.04, p. K-14; assumed for the others). Tolerance: 6g in 6H. Note: crest measured on the drawn ridges, after their edges are broken.
- *studs of the crosshead cap and their nuts*: computed: the hole must lie between the root and the crest of the thread; a metric thread of pitch 6 is 1.0825 x 6 deep on the diameter (pitch 6 published for the rod studs, Sulzer RTA96C Marine Installation Manual, issue V.04, p. K-14; assumed for the others). Tolerance: 6g in 6H. Note: crest measured on the drawn ridges, after their edges are broken.
- *studs of the piston rod foot and their nuts*: computed: the hole must lie between the root and the crest of the thread; a metric thread of pitch 6 is 1.0825 x 6 deep on the diameter (pitch 6 published for the rod studs, Sulzer RTA96C Marine Installation Manual, issue V.04, p. K-14; assumed for the others). Tolerance: 6g in 6H. Note: crest measured on the drawn ridges, after their edges are broken.
- *studs of the valve cage and their nuts*: computed: the hole must lie between the root and the crest of the thread; a metric thread of pitch 6 is 1.0825 x 6 deep on the diameter (pitch 6 published for the rod studs, Sulzer RTA96C Marine Installation Manual, issue V.04, p. K-14; assumed for the others). Tolerance: 6g in 6H. Note: crest measured on the drawn ridges, after their edges are broken.
- *holding-down bolts and their nuts*: computed: the hole must lie between the root and the crest of the thread; a metric thread of pitch 6 is 1.0825 x 6 deep on the diameter (pitch 6 published for the rod studs, Sulzer RTA96C Marine Installation Manual, issue V.04, p. K-14; assumed for the others). Tolerance: 6g in 6H. Note: crest measured on the drawn ridges, after their edges are broken.
- *bolts of the shaft couplings and their nuts*: computed: the hole must lie between the root and the crest of the thread; a metric thread of pitch 6 is 1.0825 x 6 deep on the diameter (pitch 6 published for the rod studs, Sulzer RTA96C Marine Installation Manual, issue V.04, p. K-14; assumed for the others). Tolerance: 6g in 6H. Note: crest measured on the drawn ridges, after their edges are broken.
- *fitted bolts that join the two halves of the crankshaft*: published in words: hole H7, bolt with "a medium fit, but not requiring heavy hammer blows", Wärtsilä RT-flex96C-B Marine Installation Manual, part 2, p. 18-114, for the coupling to the ship; the figures are computed from ISO 286 table of standard tolerances, as printed in the Wikipedia article "IT Grade" (the standard itself was not opened). Tolerance: hole H7 (+0.035 / 0), bolt made to its hole.
- *fitted bolts of flywheel and propeller shaft*: published: 95 across, hole H7, Wärtsilä RT-flex96C-B Marine Installation Manual, part 2, p. 18-115 and 18-114; figures from ISO 286 table of standard tolerances, as printed in the Wikipedia article "IT Grade" (the standard itself was not opened). Tolerance: hole H7 (+0.035 / 0), bolt made to its hole.
- *fitted bolts between the cylinder blocks*: assumed H7 with a medium fit, as the part is called fitted; figures from ISO 286 table of standard tolerances, as printed in the Wikipedia article "IT Grade" (the standard itself was not opened). Tolerance: hole H7, bolt made to its hole.
- *thrust sleeves in the foot of the bedplate*: published: the sleeve is fitted in the foot, Wärtsilä RT-flex96C-B Marine Installation Manual, part 2, p. 18-42 to 18-60; H7 with h6 assumed, figures from ISO 286 table of standard tolerances, as printed in the Wikipedia article "IT Grade" (the standard itself was not opened). Tolerance: hole H7, sleeve h6.
- *dowels of bottom end, rod foot and piston crown*: assumed: reamed H7, pin h6 or m6; figures from ISO 286 table of standard tolerances, as printed in the Wikipedia article "IT Grade" (the standard itself was not opened). Tolerance: hole H7, pin h6 or m6.
- *studs and bolts through plain holes, air in per cent of the thread*: assumed: at least 1 to 2 mm; at most what the washer still covers. The largest printed one is 74 for the M64 holding-down bolts, 16 per cent, Wärtsilä RT-flex96C-B Marine Installation Manual, part 2, p. 18-112. Tolerance: drilled.

## The shrink fits of the crankshaft

The journals are 990 thick and would be made 1.77 mm thicker than their holes (assumed). The web is heated by about 233 degrees, dropped over and shrinks on with 135.7 MPa over 404 mm. It would slip at 16.9 MNm; over the assumed range of friction that is 12.7 to 21.1. With all cylinders firing that is 1.54 times the largest twist. **In the worst case computed (running gear out of 13, full speed) it is 0.89 times: below one, the joint would turn.** Real crews slow down then. Lame's thick rings; the web counts as a ring of 1960 mm, found by finite elements on the older web (analysis/structure/shrink.py). The web would be stressed to 319 MPa. All computed on assumed friction, interference and yield: the maker's shrink record would settle it.

## The tie rods

Shank 144, drawn mass 1197 kg, printed mass 1220 kg. At the assumed 400 MPa a rod pulls 6.51 MN against 5.25 MN of firing force that wants to lift the frame: 1.24 times.

## Hot against cold

Computed from metal temperatures that are all assumed: crown 300, crown ring belt 160, antipolish 200, band 95, liner top 175, liner mid 115, liner ports 70, ring top 190, rod 60, bearing 60, journal 55, stem 140, stem bush 95, spring 70, pump 80, body 70, needle 160 C.

## The solids that were measured

| file | built | check sum (sha256, first 16) |
|---|---|---|
| bedplate | 2026-12-24 17:40 UTC | `21a3e40bf77fff64` |
| block | 2026-12-24 18:51 UTC | `b6fd8e5361d48ceb` |
| cover | 2026-12-24 18:50 UTC | `323d13f82915df24` |
| frame | 2026-12-24 18:43 UTC | `fe759e604d883b28` |
| fuel | 2026-12-24 18:55 UTC | `47b297394474fe9d` |
| piston | 2026-12-24 17:04 UTC | `0a3d529d8587420e` |
| running | 2026-12-24 18:43 UTC | `e7ec270611c1c7cc` |
| shaft | 2026-12-24 18:38 UTC | `62e2ab9215ed6a10` |
| valve | 2026-12-24 18:53 UTC | `c59e357fb3fe7a00` |
