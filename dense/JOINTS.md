# Integration: who meets whom

This becomes ONE machine: every pipe ends in a port, every cable in a connector, everything is held by something, nothing floats, nothing passes through anything else. Where two sections disagree the real machine decides.

**How.** For every joint below, the side named first makes the seat, flange or bolt circle and declares it: `s.port('oil_in', at=(x,y,z), to=(nx,ny,nz), with_='pipes', od=60)` (inside the frame it belongs to; `at` is the joint face, `to` points out of your part). It is written to `dense/out/NAME.ports.json` when you save. The side named second reads `ports('bedplate')` or `ports(with_='pipes')` and ends its part exactly there: its face on that face, same bolt circle, gasket and bolts made by the second. The numbers in layout.py stay; a port only adds what the layout does not say. The checker tests every port.

| makes and declares | meets it | joint |
|---|---|---|
| bedplate | frame | top face Z 424, pads and stud holes in every PLANE and along both sides; frame brings studs and nuts |
| bedplate | shaft | main bearings (oil film 0.35 all round), thrust pads against the collar, turning-gear pinion in the flywheel teeth |
| bedplate | pipes | bearing oil inlet in every PLANE, oil-pan drains, thrust-block oil in and out |
| bedplate | wiring | bearing temperature heads |
| frame | block | top face Z 4770, bolt rows; block brings bolts |
| frame | running | guide faces X +-750; fixed inlet of the crosshead toggle pipe on the frame (frame makes the boss and declares it) |
| frame | pipes | crosshead-oil inlet into every bay (Z 4300), vent, oil-mist sampling, drains |
| frame | gallery | bracket pads of platforms 1 and 2, fuel and exhaust side: gallery brings the brackets, frame changes nothing |
| shaft | fuel | supply-unit gear wheel at (-2150, 11375, 3300) on the supply unit's shaft |
| shaft | running | crankpins; running fits its bearing round them |
| running | piston | crosshead pin's flat, piston-rod foot, oil passages |
| block | piston | stuffing-box opening and bolt circle; liner bore |
| block | cover | liner top Z 8564, joint ring groove; stud holes in the block deck (studs go down to Z 6780); transfer pipes for water |
| block | air | opening to the scavenge receiver, bolt circle; receiver brings bolts |
| block | fuel | bracket pads of the rail unit in every PLANE |
| block | pipes | jacket water inlet (1330, y, 7400), lubricator oil supply, scavenge and gland drains |
| block | wiring | liner temperature heads, lubricator solenoids |
| block | gallery | bracket pads of the platforms at 4990 and 7100 |
| cover | valve | cage bore and hold-down studs |
| cover | fuel | three injector pockets with stud pairs |
| cover | pipes | water outlet (1100, y+420, 8930); control air to the starting valves |
| valve | fuel | ACT_PORT, the big white arch lands here |
| valve | exhaust | bellows end flange at EXH_REC_S |
| valve | pipes | cage water outlet (1100, y-420, 8930); spring air, sealing air, leak oil |
| valve | wiring | stroke sensor |
| fuel | pipes | fuel supply and return, servo oil, leak oil, heating (positions in your orders) |
| fuel | wiring | one control box per cylinder, rail sensors: cables from the tray at (-2550, 6990) |
| turbo | exhaust | gas inlet TC_GAS_IN |
| turbo | air | air outlet TC_AIR_OUT; feet on the bracket Z 7190 |
| turbo | pipes, wiring | oil in and out; speed and vibration sensors |
| air | pipes | cooler water (3300, TC_Y-1300, 4300), (4500, TC_Y+1300, 4300); condensate drains |
| air | exhaust | feet of the receiver's legs on the scavenge receiver top, Z 6970 |
| air | gallery | bracket pads of the upper exhaust platform on coolers and receiver |
| gallery | pipes, wiring | hangers for mains and trays slung under the platforms: pipes and wiring clamp to the gallery's beams |
| exhaust | wiring, pipes | thermocouple heads; drain and pressure tapping |

When your own part is right, check your joints: slice through each with `look.sh A,B --cut`. Your report to the lead names each joint and says met or not met.
