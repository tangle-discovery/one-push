# Our weights against the maker's

30 printed lines, 14 met, 16 missed. Made by `python tolerances/weights.py`; worst first, measured against the limit: 5 per cent for one body, 10 for an assembly, 1 for a length. Weight is the volume of our solids times a usual density.

Two warnings. The webs of the crankshaft were drawn to meet its printed total weight, so that line proves nothing about them. And a miss is a question, not an order: metal is not added only to meet a number.

| printed line | printed kg | ours kg | miss | printed length | ours | verdict |
|---|---:|---:|---:|---:|---:|---|
| round nut of the main bearing | 2.8 | 5.5 | +95.4 % |  |  | **weight +95.4 per cent, limit 5** |
| shell of the bottom end | 91 | 128 | +40.5 % |  |  | **weight +40.5 per cent, limit 5** |
| shell of the top-end bearing | 202 | 136 | -32.8 % |  |  | **weight -32.8 per cent, limit 5** |
| elastic stud of the bottom end | 70 | 50.2 | -28.2 % |  |  | **weight -28.2 per cent, limit 5** |
| elastic stud of the top end | 25.6 | 19.8 | -22.6 % |  |  | **weight -22.6 per cent, limit 5** |
| elastic stud of the cylinder cover | 166 | 146 | -11.9 % |  |  | **weight -11.9 per cent, limit 5** |
| main bearing shell | 247 | 222 | -10.2 % |  |  | **weight -10.2 per cent, limit 5** |
| lower bearing cover of the connecting rod | 1 095 | 1 016 | -7.2 % |  |  | **weight -7.2 per cent, limit 5** |
| thrust pad | 161 | 150 | -6.6 % |  |  | **weight -6.6 per cent, limit 5** |
| engine frame, complete (one welded block), free-end half | 106 000 | 93 206 | -12.1 % | 12390 | 12260 | **weight -12.1 per cent, limit 10; length -1.0 per cent, limit 1** |
| engine frame, complete (one welded block), driving-end half | 105 000 | 93 288 | -11.2 % | 12390 | 12260 | **weight -11.2 per cent, limit 10; length -1.0 per cent, limit 1** |
| exhaust valve, complete with its drive | 3 050 | 2 726 | -10.6 % |  |  | **weight -10.6 per cent, limit 10** |
| cylinder block, complete with studs | 260 400 | 233 748 | -10.2 % | 24780 | 24789 | **weight -10.2 per cent, limit 10** |
| cylinder liner | 9 620 | 9 153 | -4.9 % | 3240 | 3237 | met |
| main bearing shell, driving end | 185 | 178 | -3.7 % |  |  | met |
| nut of the cover stud | 13.2 | 12.7 | -3.7 % |  |  | met |
| cylinder cover without valves | 6 890 | 6 666 | -3.2 % |  |  | met |
| cylinder cover, complete with starting and fuel valve and the upper ring of the water guide | 10 250 | 9 719 | -5.2 % | 2660 | 2359 | **length -11.3 per cent, limit 1** |
| piston, complete with rod | 5 450 | 5 210 | -4.4 % | 4120 | 4137 | met |
| bedplate including bearing girders, driving-end half | 123 500 | 118 541 | -4.0 % | 13270 | 13417 | **length +1.1 per cent, limit 1** |
| tie rod | 1 220 | 1 197 | -1.9 % | 9550 | 9550 | met |
| connecting rod, complete | 7 900 | 7 602 | -3.8 % | 4170 | 4190 | met |
| main bearing cover | 1 001 | 1 020 | +1.9 % |  |  | met |
| bedplate including bearing girders, free-end half | 107 500 | 104 614 | -2.7 % | 12600 | 12647 | met |
| elastic bolt of the main bearing | 11.7 | 11.6 | -1.0 % |  |  | met |
| main bearing cover, driving end | 927 | 934 | +0.8 % |  |  | met |
| crankshaft, driving-end half | 214 600 | 211 628 | -1.4 % | 13990 | 13995 | met |
| upper half of the top-end bearing of the connecting rod | 854 | 860 | +0.7 % |  |  | met |
| crosshead, complete with guide shoes | 7 420 | 7 385 | -0.5 % | 1430 | 1402 | **length -2.0 per cent, limit 1** |
| crankshaft, free-end half | 200 000 | 200 479 | +0.2 % | 12950 | 12950 | met |

## Which solids are counted, and why

- *round nut of the main bearing*: one piece. The same manual prints it 130 across and 95 high (p. K-4), as ours is drawn: steel of that size cannot weigh 2.8 kg, so its two figures disagree. 1 kinds, heaviest: bedplate.main_stud_nut 5.47 kg. Source: Sulzer RTA96C Marine Installation Manual, issue V.04, the camshaft sister of this engine, p. K-2.
- *shell of the bottom end*: one half with its lining. 2 kinds, heaviest: running.bottom_end_shell_lower 109, running.bottom_end_white_metal_lower 18.87 kg. Source: Sulzer RTA96C Marine Installation Manual, issue V.04, the camshaft sister of this engine, p. K-3 and K-14.
- *shell of the top-end bearing*: the lower half with its lining. 2 kinds, heaviest: running.crosshead_shell_lower 96.08, running.crosshead_white_metal_lower 39.61 kg. Source: Sulzer RTA96C Marine Installation Manual, issue V.04, the camshaft sister of this engine, p. K-3 and K-14.
- *elastic stud of the bottom end*: one piece. 1 kinds, heaviest: running.bottom_end_stud 50.23 kg. Source: Sulzer RTA96C Marine Installation Manual, issue V.04, the camshaft sister of this engine, p. K-3 and K-14.
- *elastic stud of the top end*: one piece. 1 kinds, heaviest: running.crosshead_stud_m80 19.82 kg. Source: Sulzer RTA96C Marine Installation Manual, issue V.04, the camshaft sister of this engine, p. K-3.
- *elastic stud of the cylinder cover*: the stud alone, the nut has its own line. 1 kinds, heaviest: cover.cover_stud 146 kg. Source: Sulzer RTA96C Marine Installation Manual, issue V.04, the camshaft sister of this engine, p. K-2 and K-9.
- *main bearing shell*: one half with its lining: a whole ring of this size would weigh twice as much. 2 kinds, heaviest: bedplate.main_shell_lower 205, bedplate.white_metal_lower 16.56 kg. Source: Sulzer RTA96C Marine Installation Manual, issue V.04, the camshaft sister of this engine, p. K-2 and K-4.
- *lower bearing cover of the connecting rod*: one piece. 1 kinds, heaviest: running.bottom_end_cap 1 016 kg. Source: Sulzer RTA96C Marine Installation Manual, issue V.04, the camshaft sister of this engine, p. K-3 and K-14.
- *thrust pad*: the pad with its lining. 2 kinds, heaviest: bedplate.thrust_pad 145, bedplate.thrust_pad_white_metal 5.37 kg. Source: Sulzer RTA96C Marine Installation Manual, issue V.04, the camshaft sister of this engine, p. K-2 and K-5.
- *engine frame, complete (one welded block), free-end half*: as above; length taken over column_*_flange*, over everything that stands out it is 13244. 204 kinds, heaviest: frame.column_web_panel 10 592, frame.column_leg_plate_h3 8 942, frame.column_leg_plate_h2 8 942, frame.guide_rail_bracket_mirror 6 594, frame.guide_rail_bracket 6 594 kg. The length runs from frame.flange_114_vent to frame.wall_gear_case_top_flange. Source: Wärtsilä RT-flex96C-B Marine Installation Manual, version a2, part 2, p. 18-3, column of 14 cylinders.
- *engine frame, complete (one welded block), driving-end half*: columns, walls, rails, doors and relief valves, for it says complete; left out: tie rods, which have their own line, and the lifting gear of the bearing caps; length taken over column_*_flange*, over everything that stands out it is 12964. 190 kinds, heaviest: frame.column_web_panel 10 592, frame.column_leg_plate_h3 8 942, frame.column_leg_plate_h2 8 942, frame.guide_rail_bracket_mirror 6 594, frame.guide_rail_bracket 6 594 kg. The length runs from frame.door_cap_m10_24 to frame.door_thrust_panel_fuel. Source: Wärtsilä RT-flex96C-B Marine Installation Manual, version a2, part 2, p. 18-3, column of 14 cylinders.
- *exhaust valve, complete with its drive*: cage, spindle, air spring, drive; left out: the bellows and the exhaust pipe joint behind the valve. The sister's drive is another one, and printed for one classification society only. 102 kinds, heaviest: valve.valve_cage 1 561, valve.actuator_cylinder 364, valve.valve_spindle 227, valve.seat_ring 163, valve.air_spring_cylinder 49.05 kg. Source: Sulzer RTA96C Marine Installation Manual, issue V.04, the camshaft sister of this engine, p. K-2 and K-12.
- *cylinder block, complete with studs*: the iron boxes, what closes them, their bolts and the studs of the covers; left out: liner_support_ring (a loose ring that comes in with the liner), liner, water jackets, lubricators. 34 kinds, heaviest: block.cylinder_block 171 157, cover.cover_stud 16 382, block.cylinder_block_drive_end 14 290, block.cylinder_block_free_end 14 290, block.gear_bay_box 7 303 kg. The length runs from block.end_closure_cover to block.end_closure_cover. Source: Wärtsilä RT-flex96C-B Marine Installation Manual, version a2, part 2, p. 18-3, column of 14 cylinders.
- *cylinder liner*: the bare liner. 1 kinds, heaviest: block.cylinder_liner 9 153 kg. Source: Wärtsilä RT-flex96C-B Marine Installation Manual, version a2, part 2, p. 18-3, column of 14 cylinders.
- *main bearing shell, driving end*: as above, the short one. 2 kinds, heaviest: bedplate.main_shell_lower_2 165, bedplate.white_metal_lower_2 13.25 kg. Source: Sulzer RTA96C Marine Installation Manual, issue V.04, the camshaft sister of this engine, p. K-2 and K-4.
- *nut of the cover stud*: one piece. 1 kinds, heaviest: cover.hydraulic_stud_nut 12.71 kg. Source: Sulzer RTA96C Marine Installation Manual, issue V.04, the camshaft sister of this engine, p. K-2.
- *cylinder cover without valves*: the cover with the plugs and bushes that stay in it. 5 kinds, heaviest: cover.cylinder_cover 6 649, cover.flank_bore_plug 6.24, cover.injector_bush 5.72, cover.cooling_bore_plug 5.51, cover.injector_bush_ring 0.02 kg. Source: Sulzer RTA96C Marine Installation Manual, issue V.04, the camshaft sister of this engine, p. K-2 and K-8.
- *cylinder cover, complete with starting and fuel valve and the upper ring of the water guide*: the words name only starting and fuel valve, but 2.66 m of length can only be cover and exhaust valve together, so the valve with its drive is in; left out: studs, insulation, pipes. 152 kinds, heaviest: cover.cylinder_cover 6 649, valve.valve_cage 1 561, valve.actuator_cylinder 364, valve.valve_spindle 227, valve.seat_ring 163 kg. Source: Wärtsilä RT-flex96C-B Marine Installation Manual, version a2, part 2, p. 18-3, column of 14 cylinders.
- *piston, complete with rod*: everything of the piston that moves, rings too; left out: oil inside, soot, shims, the gland, which stands still. Length from the foot of the rod to the top of the crown; the studs in the foot reach some 136 further down. 68 kinds, heaviest: piston.piston_rod 3 093, piston.crown_forging 1 479, piston.skirt_casting 331, piston.oil_tube 49.66, piston.foot_stud 43.78 kg. Source: Wärtsilä RT-flex96C-B Marine Installation Manual, version a2, part 2, p. 18-3, column of 14 cylinders.
- *bedplate including bearing girders, driving-end half*: everything welded or bolted into the bedplate itself; left out: what the ship gives (tank top, chocks, bolts, stoppers), turning gear, thrust pads, shells, caps and studs, which the table of spares lists alone, oil pan, gratings; length taken over thrust_housing_lower and section_joint_flange, over everything that stands out it is 13522. 235 kinds, heaviest: bedplate.bearing_girder 32 292, bedplate.cross_girder_plate 10 376, bedplate.thrust_housing_lower 9 514, bedplate.inner_wall_1680_exhaust 5 840, bedplate.bearing_girder_gear_bay_b 5 382 kg. The length runs from bedplate.fitted_bolt to bedplate.thrust_hood_fuel. Source: Wärtsilä RT-flex96C-B Marine Installation Manual, version a2, part 2, p. 18-3, column of 14 cylinders.
- *tie rod*: the bare rod; the sheet does not say whether the nuts (103 kg for two) are in it. 1 kinds, heaviest: frame.tie_rod 1 197 kg. Source: Wärtsilä RT-flex96C-B Marine Installation Manual, version a2, part 2, p. 18-3, column of 14 cylinders.
- *connecting rod, complete*: everything that moves with the rod (dense/motion.py, group rod): rod, both caps, shells, studs, nuts. 68 kinds, heaviest: running.connecting_rod 4 932, running.bottom_end_cap 1 016, running.crosshead_bearing_cap 860, running.bottom_end_shell_upper 109, running.bottom_end_shell_lower 109 kg. Source: Wärtsilä RT-flex96C-B Marine Installation Manual, version a2, part 2, p. 18-3, column of 14 cylinders.
- *main bearing cover*: one piece. 1 kinds, heaviest: bedplate.main_bearing_cap 1 020 kg. Source: Sulzer RTA96C Marine Installation Manual, issue V.04, the camshaft sister of this engine, p. K-2 and K-4.
- *bedplate including bearing girders, free-end half*: as above. 173 kinds, heaviest: bedplate.bearing_girder 37 675, bedplate.cross_girder_plate 10 376, bedplate.inner_wall_1680_exhaust 5 840, bedplate.inner_wall_1680_fuel 5 838, bedplate.bearing_girder_gear_bay_a 5 382 kg. The length runs from bedplate.free_end_wall to bedplate.fitted_bolt. Source: Wärtsilä RT-flex96C-B Marine Installation Manual, version a2, part 2, p. 18-3, column of 14 cylinders.
- *elastic bolt of the main bearing*: one piece. 1 kinds, heaviest: bedplate.main_stud 11.58 kg. Source: Sulzer RTA96C Marine Installation Manual, issue V.04, the camshaft sister of this engine, p. K-2.
- *main bearing cover, driving end*: one piece. 1 kinds, heaviest: bedplate.main_bearing_cap_2 934 kg. Source: Sulzer RTA96C Marine Installation Manual, issue V.04, the camshaft sister of this engine, p. K-2 and K-4.
- *crankshaft, driving-end half*: the forgings and the weights bolted on; left out: gear wheel, flywheel, damper, coupling bolts, which come on later. The webs were drawn to meet the total, so this line shows only how the weight is shared out. 14 kinds, heaviest: shaft.main_journal 45 749, shaft.thrust_shaft 18 727, shaft.crank_web_14 17 853, shaft.crank_web_8 17 853, shaft.crank_web_9 17 853 kg. The length runs from shaft.journal_with_coupling_flange to shaft.thrust_shaft. Source: Wärtsilä RT-flex96C-B Marine Installation Manual, version a2, part 2, p. 18-3, column of 14 cylinders.
- *upper half of the top-end bearing of the connecting rod*: one piece. 1 kinds, heaviest: running.crosshead_bearing_cap 860 kg. Source: Sulzer RTA96C Marine Installation Manual, issue V.04, the camshaft sister of this engine, p. K-2 and K-14.
- *crosshead, complete with guide shoes*: everything of the running gear that moves with the crosshead: pin, shoes, strips, oil arm. 50 kinds, heaviest: running.crosshead_pin 5 406, running.guide_shoe 1 551, running.guide_shoe_bush 132, running.guide_shoe_white_metal_l 52.65, running.guide_shoe_white_metal 52.65 kg. Source: Wärtsilä RT-flex96C-B Marine Installation Manual, version a2, part 2, p. 18-3, column of 14 cylinders.
- *crankshaft, free-end half*: as above. 14 kinds, heaviest: shaft.main_journal 45 749, shaft.crank_web_6 17 853, shaft.crank_web_4 17 853, shaft.crank_web_7 17 853, shaft.crank_web_1 17 853 kg. The length runs from shaft.free_end_shaft to shaft.journal_with_coupling_flange. Source: Wärtsilä RT-flex96C-B Marine Installation Manual, version a2, part 2, p. 18-3, column of 14 cylinders.

## Printed, but not compared

- scavenge air receiver: the table prints none for 14 cylinders (12 cylinders: 21.45 m, 36.15 t); nothing to compare with
- flywheel: prints 4.17 m across for all and no mass for 14 cylinders
