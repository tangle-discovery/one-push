# Check of the dense engine, 07:28 UTC (out_final)

**167320 pieces, 5798 kinds, 15 of 15 subsystems there, 93.4 M triangles shown, about 2328 t.** 7751 overlaps (829 different); of the 59822 pieces of the slice 4784 float, in 1205 islands; 534 kinds outside their envelope. Of the floating pieces about 1683 are less than 1 mm away from something, which rule 4 of BUILDERS.md allows.
**Measured of the slice: 114024 of 114024 different close pairs (100 %), and 2608 of the 2608 overlap volumes that needed measuring.** Complete.
Checked in 757 s of work; 114024 different close pairs, every pair of the slice looked at, and its results counted wherever the same two kinds stand in the same way, 552 islands reach out of the slice or are not finished, and are left out. Rules: top of check.py. Coordinates in layout millimetres.

| subsystem | pieces | kinds | own k tri | t | not closed | overlaps | floating | outside | bolts without a hole |
|---|---|---|---|---|---|---|---|---|---|
| air | 13297 | 296 | 658 | 182.4 | 0 | 92 | 128 | 54 | 9 |
| bedplate | 10428 | 303 | 271 | 276.1 | 0 | 317 | 0 | 63 | 3 |
| block | 10666 | 176 | 226 | 383.0 | 0 | 1002 | 42 | 393 | 45 |
| cover | 9223 | 230 | 197 | 124.1 | 0 | 117 | 34 | 217 | 30 |
| exhaust | 10925 | 577 | 856 | 45.2 | 0 | 237 | 285 | 1315 | 113 |
| frame | 15228 | 228 | 211 | 252.9 | 0 | 246 | 515 | 0 | 36 |
| fuel | 15476 | 479 | 442 | 43.1 | 0 | 942 | 388 | 420 | 346 |
| gallery | 14898 | 637 | 673 | 67.6 | 0 | 1470 | 411 | 2272 | 35 |
| pipes | 20569 | 771 | 388 | 41.9 | 0 | 546 | 1336 | 677 | 245 |
| piston | 6688 | 110 | 344 | 80.4 | 0 | 364 | 2 | 204 | 0 |
| running | 9422 | 203 | 232 | 217.4 | 0 | 0 | 0 | 0 | 4 |
| shaft | 2619 | 237 | 306 | 525.1 | 0 | 17 | 436 | 141 | 34 |
| turbo | 11464 | 362 | 387 | 51.5 | 0 | 660 | 551 | 121 | 88 |
| valve | 6261 | 136 | 247 | 32.2 | 0 | 336 | 117 | 0 | 4 |
| wiring | 10156 | 1053 | 494 | 5.1 | 0 | 1405 | 539 | 1 | 148 |

## Declared joints (s.port), met or not

1355 of 1635 met.

- **air**: 117 of 117 met: exhaust_leg_seat with exhaust (30), ht_out_stand_seat with pipes (16), ht_in_stand_seat with pipes (13), gallery_bracket_pad with gallery (18), top_bracing_pad with gallery (2), receiver_drain with pipes (2), condensate_drain with pipes (4), cooler_water_in with pipes (4), cooler_water_out with pipes (4), blower_motor_cable with wiring (2), fire_sensor with wiring (14), cooler_alarm_box with wiring (4), condensate_level_alarm with wiring (4)
- **bedplate**: 99 of 103 met: column_seat with frame (32), bearing_oil_inlet with pipes (16), bearing_temp_head with wiring (16), oil_pan_drain with pipes (4), thrust_oil_in with pipes (1), thrust_oil_out with pipes (1), turning_gear_supply with wiring (1)
  - NOT met: `wall_seat` waits for frame, 4 of 32; nearest is `frame.wall_gear_bay_lower_panel`, 72 mm from the joint face; at (-2140, 11123, 470) cyl 7
- **block**: 353 of 413 met: platform_4990_bracket_pad with gallery (16), stuffing_box_seat with piston (14), liner_joint_face with cover (14), cover_stud_hole with cover (112), scavenge_opening with air (14), jacket_water_inlet with pipes (14), dirty_oil_drain with pipes (14), scavenge_drain with pipes (14), sensor_boss with wiring (56), lubricator_solenoid with wiring (28), sensor_terminal_box with wiring (14), servo_oil_to_lubricator with fuel (14), cylinder_oil_supply with pipes (1)
  - NOT met: `rail_bracket_pad` waits for fuel, 2 of 16; nearest is `fuel.bracket_backplate`, 25 mm from the joint face; at (-1168, -840, 6790) cyl 1
  - NOT met: `platform_7100_bracket_pad` waits for gallery, 2 of 16; nearest is `gallery.gallery_bracket_3`, 14 mm from the joint face; at (-1168, -610, 6592) cyl 1
  - NOT met: `water_transfer` waits for cover, 56 of 56; nearest is `cover.water_guide_jacket`, 1 mm from the joint face; at (543, 5583, 8564) cyl 4
- **cover**: 142 of 156 met: injector_pocket with fuel (42), cage_stud_hole with valve (56), water_outlet with pipes (14), cage_water with valve (28), control_air_in with pipes (1), sensor_duct with wiring (1)
  - NOT met: `valve_cage_seat` waits for valve, 14 of 14; nearest is `valve.valve_cage`, 6 mm from the joint face; at (0, 0, 8924) cyl 1
- **exhaust**: 4 of 5 met: receiver_pressure_tapping with pipes (1), thermocouple_conduit_end with wiring (1), soot_tank_drain with pipes (1), bypass_actuator_signal with wiring (1)
  - NOT met: `bypass_actuator_air` waits for pipes, 1 of 1; nothing of theirs within 600 mm; at (2366, 23634, 11638)
- **frame**: 224 of 226 met: frame_oil_inlet with pipes (16), gallery_pad_1_exhaust with gallery (16), column_foot with bedplate (32), column_top with block (32), guide_face with running (28), bedplate_seat with bedplate (28), crosshead_oil_inlet with pipes (14), toggle_oil_inlet with running (14), toggle_bearing_seat with running (14), oil_mist_sample with pipes (14), crankcase_vent with pipes (1), gear_case_top with fuel (1)
  - NOT met: `gallery_pad_1_fuel` waits for gallery, 2 of 16; nothing of theirs within 600 mm; at (-1775, 10920, 1942) cyl 7
- **fuel**: 33 of 124 met: leak_oil_from_tank with pipes (14), leak_oil_from_injectors with pipes (14), fuel_supply with pipes (1), fuel_return with pipes (1), servo_oil_in with pipes (1), heating_in with pipes (1), heating_out with pipes (1)
  - NOT met: `control_box_cable` waits for wiring, 84 of 84; nearest is `wiring.dropout_rail_3_b`, 1 mm from the joint face; at (-2060, 2047, 7268) cyl 2
  - NOT met: `servo_pump_box` waits for wiring, 6 of 6; nothing of theirs within 600 mm; at (-2736, 11807, 3520)
  - NOT met: `supply_wheel_bearings` waits for shaft, 1 of 1; nearest is `shaft.supply_wheel_shaft`, 0 mm from the joint face; at (-2150, 11375, 3300)
- **gallery**: 65 of 136 met: lifting_frame_foot with turbo (8)
  - NOT met: `pipe_rack_seat` waits for pipes, 3 of 16; nearest is `pipes.u_bolt_114`, 0 mm from the joint face; at (-2160, 11150, 6836)
  - NOT met: `tray_seat_deck` waits for wiring, 18 of 32; nearest is `wiring.box_body_300x210_0`, 30 mm from the joint face; at (-2640, -610, 6836)
  - NOT met: `service_pipe_seat_deck` waits for pipes, 1 of 16; nearest is `pipes.bolt_m12x36`, 105 mm from the joint face; at (-2950, 23360, 6836)
  - NOT met: `pipe_hanger_deck` waits for pipes, 17 of 32; nearest is `pipes.bolt_m14x43`, 93 mm from the joint face; at (-2300, 23360, 6676)
  - NOT met: `tray_seat_deck_1_exhaust` waits for wiring, 16 of 16; nearest is `wiring.tray_riser_48`, 35 mm from the joint face; at (2950, 840, 1942)
  - NOT met: `pipe_hanger_deck_1_fuel` waits for pipes, 16 of 16; nearest is `pipes.drop_rail_post_low`, 435 mm from the joint face; at (-2470, -840, 1782)
- **pipes**: 1 of 12 met: deck_hole_crankcase_vent with gallery (1)
  - NOT met: `deck_hole_servo_oil` waits for gallery, 2 of 2; nearest is `gallery.grating_panel_cut_15`, 0 mm from the joint face; at (-2230, -1430, 4990)
  - NOT met: `deck_hole_control_air` waits for gallery, 2 of 2; nearest is `gallery.grating_panel_cut_14`, 0 mm from the joint face; at (-2400, -1430, 4990)
  - NOT met: `deck_hole_fuel_supply` waits for gallery, 2 of 2; nearest is `gallery.grating_panel_cut_15`, 0 mm from the joint face; at (-2080, -1560, 4990)
  - NOT met: `deck_hole_fuel_return` waits for gallery, 2 of 2; nearest is `gallery.grating_panel_cut_15`, 0 mm from the joint face; at (-2080, -1330, 4990)
  - NOT met: `deck_hole_leak_drain` waits for gallery, 2 of 2; nearest is `gallery.grating_panel_cut_16`, 0 mm from the joint face; at (-1300, -1430, 4990)
  - NOT met: `deck_hole_gland_drain` waits for gallery, 1 of 1; nearest is `gallery.grating_panel_cut_4`, 0 mm from the joint face; at (-1560, -1560, 2074)
- **piston**: 112 of 126 met: return_spout with running (14), gland_flange with block (14), drain_clamp_hole with block (56), funnel_bracket_hole with block (28)
  - NOT met: `rod_foot` waits for running, 14 of 14; nearest is `running.crosshead_pin`, 0 mm from the joint face; at (0, 14350, 3509) cyl 9
- **running**: 28 of 28 met: piston_rod_foot with piston (14), piston_oil_return with piston (14)
- **shaft**: 39 of 42 met: detuner_oil_in_fuel with pipes (1), detuner_oil_in_exhaust with pipes (1), damper_drain with pipes (1), crank_angle_box_fuel with wiring (1), crank_angle_box_exhaust with wiring (1), supply_wheel_shaft_free with fuel (1), supply_wheel_shaft_drive with fuel (1), gear_spray_oil_in with pipes (1), speed_pickup_box with wiring (1), main_journal with bedplate (16), crankpin with running (14)
  - NOT met: `gear_spray_oil_wall` waits for frame, 1 of 1; nearest is `frame.wall_gear_bay_lower_panel`, 0 mm from the joint face; at (-1922, 11475, 1011)
  - NOT met: `thrust_collar` waits for bedplate, 1 of 1; nearest is `bedplate.thrust_housing_lower`, 0 mm from the joint face; at (0, 24240, 0)
  - NOT met: `flywheel_teeth` waits for bedplate, 1 of 1; nearest is `bedplate.thrust_housing_lower`, 400 mm from the joint face; at (0, 25040, 0)
- **turbo**: 40 of 48 met: gas_in with exhaust (4), feet_compressor_end with air (4), feet_turbine_end with air (4), oil_in with pipes (4), oil_out with pipes (4), lifting_post_foot with gallery (8), speed_cable with wiring (4), vibration_cable with wiring (4), bearing_temperature_cable with wiring (4)
  - NOT met: `air_out` waits for air, 4 of 4; nearest is `air.diffuser_top_flange`, 3 mm from the joint face; at (4560, 1214, 7190)
  - NOT met: `casing_drain` waits for pipes, 4 of 4; nothing of theirs within 600 mm; at (4473, 3114, 7144)
- **valve**: 98 of 98 met: spring_air with pipes (14), actuator_oil with pipes (14), leak_oil with pipes (14), cooling_water_out with pipes (14), hydraulic_oil with fuel (14), exhaust_out with exhaust (14), stroke_sensor with wiring (14)
- **wiring**: 0 of 1 met
  - NOT met: `console_cable_opening` waits for gallery, 1 of 1; nearest is `gallery.cable_opening_rim`, 0 mm from the joint face; at (-1990, 14513, 4991)

## In the way of the turning crank (radius 1785, +-610 about each cylinder)

0 places, 0 different.


## Overlaps between different subsystems

769 places, 154 different.

- wiring moves: `fuel.injector_clamp` and `wiring.injector_sensor` run 49.5 cm3 into each other (66 % of the smaller), 14 times; at (-438, 1931, 9226) cyl 2
- pipes moves: `bedplate.side_stopper` and `pipes.pipe_post_150_1764` run 632 cm3 into each other (18 % of the smaller), 1 time; at (-2465, 23225, -1804) cyl 14
- wiring moves: `fuel.bracket_backplate` and `wiring.bulkhead_union` run 5.55 cm3 into each other (100 % of the smaller), 98 times; at (-1192, 751, 6893) cyl 1
- wiring moves: `fuel.bracket_backplate` and `wiring.hose_plate` run 38.8 cm3 into each other (89 % of the smaller), 14 times; at (-1186, 766, 6851) cyl 1
- gallery moves: `fuel.casing_panel` and `gallery.tool_board` run 115 cm3 into each other (5 % of the smaller), 3 times; at (-3225, 4621, 7475) cyl 4
- wiring moves: `fuel.hp_pipe_1` and `wiring.pickup_clamp_half` run 17.6 cm3 into each other (41 % of the smaller), 14 times; at (-827, -437, 9651) cyl 1
- wiring moves: `fuel.hp_pipe_2` and `wiring.pickup_clamp_half` run 16.7 cm3 into each other (39 % of the smaller), 14 times; at (-828, 1864, 9650) cyl 2
- wiring moves: `fuel.hp_pipe_3` and `wiring.pickup_clamp_half` run 16.5 cm3 into each other (38 % of the smaller), 14 times; at (-834, 518, 9730) cyl 1
- pipes moves: `fuel.fuel_accumulator` and `pipes.sloped_bracket_850_300_90` run 97.1 cm3 into each other (3 % of the smaller), 2 times; at (-1725, 12130, 4273)
- pipes moves: `air.cooler_strut` and `pipes.condensate_hanger` run 31.3 cm3 into each other (4 % of the smaller), 6 times; at (2254, 2520, 3860) cyl 2
- wiring moves: `fuel.bracket_backplate` and `wiring.hose_clip` run 12 cm3 into each other (100 % of the smaller), 14 times; at (-1184, 766, 6740) cyl 1
- wiring moves: `fuel.bracket_backplate` and `wiring.air_supply_tube` run 11.2 cm3 into each other (31 % of the smaller), 14 times; at (-1195, 804, 6734) cyl 1
- wiring moves: `bedplate.foot_flange_385` and `wiring.box_post` run 150 cm3 into each other (7 % of the smaller), 1 time; at (-2196, -1107, -1770) cyl 1
- wiring moves: `bedplate.resin_chock` and `wiring.box_post` run 131 cm3 into each other (6 % of the smaller), 1 time; at (-2182, -1107, -1822) cyl 1
- wiring moves: `fuel.hp_yoke_arm` and `wiring.edge_connector_bracket` run 8.74 cm3 into each other (24 % of the smaller), 14 times; at (-812, 1798, 9142) cyl 2
- wiring moves: `bedplate.tank_top_plate` and `wiring.box_post` run 109 cm3 into each other (5 % of the smaller), 1 time; at (-2186, -1107, -1852) cyl 1
- gallery moves: `frame.wall_top_rail_end` and `gallery.end_beam_898` run 53.8 cm3 into each other (9 % of the smaller), 2 times; at (-1196, -1048, 4754) cyl 1
- gallery moves: `fuel.servo_rising_pipe_1` and `gallery.gallery_bracket_4` run 107 cm3 into each other (1 % of the smaller), 1 time; at (-1400, 11171, 6627)
- gallery moves: `fuel.valve_body_114` and `gallery.runner_100_1680` run 107 cm3 into each other (5 % of the smaller), 1 time; at (-1537, 12200, 4925)
- wiring moves: `bedplate.tank_top_plate` and `wiring.floor_transit` run 105 cm3 into each other (10 % of the smaller), 1 time; at (-2212, -1175, -1852) cyl 1
- gallery moves: `fuel.casing_panel` and `gallery.knee_rail_2950` run 30.9 cm3 into each other (5 % of the smaller), 3 times; at (-3262, 3779, 7637) cyl 3
- pipes moves: `air.cooler_strut` and `pipes.condensate_main_3273` run 30.7 cm3 into each other (1 % of the smaller), 3 times; at (2302, 2520, 3880) cyl 2
- gallery moves: `gallery.grating_clip` and `wiring.tray_foot` run 3.69 cm3 into each other (41 % of the smaller), 24 times; at (-1609, 690, 8586) cyl 1
- pipes moves: `air.cooler_strut` and `pipes.pipe_saddle_89` run 14.7 cm3 into each other (16 % of the smaller), 6 times; at (2271, 2520, 3856) cyl 2
- pipes moves: `fuel.servo_rising_pipe_1` and `pipes.sloped_bracket_850_300_90` run 78.5 cm3 into each other (3 % of the smaller), 1 time; at (-1470, 11199, 4301)
- wiring moves: `bedplate.foot_shelf_385` and `wiring.box_post` run 73.5 cm3 into each other (3 % of the smaller), 1 time; at (-2196, -1107, -1315) cyl 1
- pipes moves: `pipes.lever_grip` and `valve.water_outlet_pipe` run 5.94 cm3 into each other (7 % of the smaller), 11 times; at (950, 1295, 9112) cyl 2
- wiring moves: `fuel.bracket_backplate` and `wiring.air_hose_6_a` run 12.6 cm3 into each other (32 % of the smaller), 5 times; at (-1196, 781, 6738) cyl 1
- wiring moves: `fuel.bracket_backplate` and `wiring.air_hose_3_b` run 12.6 cm3 into each other (30 % of the smaller), 5 times; at (-1195, 23502, 6738) cyl 14
- wiring moves: `fuel.bracket_backplate` and `wiring.air_hose_1_b` run 12.5 cm3 into each other (28 % of the smaller), 5 times; at (-1196, 23482, 6738) cyl 14
- and 124 smaller ones, listed with their subsystem

## Ports

- exhaust branch, cage end (14x, first (493, 0, 9705)): valve: `cage_exhaust_branch` meets it; valve: `bellows_flange` meets it; 20 of 20 bolts
- exhaust branch, receiver end (14x, first (993, 0, 10087)): valve: `bellows_flange_outer` meets it; exhaust: `stub_flange` meets it; 20 of 20 bolts
- turbocharger gas inlet (4x, first (4015, 3914, 8154)): turbo: `gas_inlet_casing` meets it; exhaust: `flange_620_790` meets it; 20 of 20 bolts
- turbocharger receiver outlet (4x, first (3520, 4664, 10407)): exhaust: `flange_620_790` meets it; exhaust: `flange_620_790` meets it; 20 of 20 bolts
- turbocharger gas outlet (4x, first (4015, 3064, 9150)): turbo: `gas_outlet_casing` meets it; turbo: `uptake_flange` meets it; 28 of 28 bolts
- turbocharger air outlet (4x, first (4560, 1214, 7190)): air: `diffuser_top_flange` meets it; turbo: `compressor_volute_casing` meets it; 20 of 20 bolts
- injector tops: `cover` has nothing within 60 mm of (469, 271, 9376); 14 cylinders

## air

- floating: 2 islands of 1 piece: `bundle_rail`; at (3480, 2214, 4570) cyl 2; nearest `air.cooler_floor`, under 1 mm
- floating: 2 islands of 1 piece: `casing_column`; at (3290, 1594, 5690) cyl 2; nearest `air.cooler_floor`, under 1 mm
- floating: 7 islands of 5 pieces: 4x `grating_clip`, `walkway_grating`; at (2305, 1120, 4745) cyl 2; nearest `air.walkway_beam`, under 4 mm
- floating: 2 islands of 1 piece: `port_stay_bar`; at (2725, 1884, 5550) cyl 2; nearest `air.cooler_port_frame`, under 2 mm
- floating: 6 islands of 1 piece: `separator_comb_bar`; at (2952, 2214, 5120) cyl 2; nearest `air.separator_frame`, under 2 mm
- floating: 3 pieces: `chain_hoist`, `hoist_chain`, `hoist_hook`; at (3800, 3894, 6624) cyl 2; nearest `air.beam_trolley`, under 8 mm
- floating: 1 piece: `relief_valve_disc`; at (2840, 560, 6060) cyl 1; nearest `air.relief_valve_cap`, under 2 mm
- overlap: `air.receiver_shell_4` and `air.receiver_joint_flange` run 1.34e+03 cm3 into each other (8 % of the smaller), 1 time; at (2012, 4224, 5714) cyl 4
- overlap: `air.receiver_shell_8` and `air.receiver_joint_flange` run 1.34e+03 cm3 into each other (8 % of the smaller), 1 time; at (2012, 11854, 5714) cyl 8
- overlap: `air.receiver_shell_3` and `air.receiver_joint_flange_fwd` run 1.34e+03 cm3 into each other (8 % of the smaller), 1 time; at (2012, 4176, 5714) cyl 4
- and 38 smaller things
- outside the box ENV in check.py (read out of the layout by the checker, may be too narrow): 2 kinds, most: ler_strut` by 774 mm on the -Z side, 6 pieces; origin (2286, 2520, 3668); _m30_60` by 752 mm on the -Z side, 48 pieces; origin (1602, 2400, 2976)
- parts made of several loose bodies: `ring_stiffener_cut_at_cooler` (2), `block_neck_stud` (2), `gauge_pipe_clip` (2)
- plain blocks (12 triangles or fewer): `bundle_seal_lower`, `separator_blank_lower`, `condensate_water`, `sight_glass_pane`

## bedplate

- overlap: `bedplate.tank_top_plate` and `bedplate.tank_top_plate` run 760 cm3 into each other (8 % of the smaller), 3 times; at (2053, -822, -1875) cyl 1
- overlap: `bedplate.gear_case_input` and `bedplate.turning_motor` run 402 cm3 into each other (2 % of the smaller), 1 time; at (-1897, 24212, 1109) cyl 14
- overlap: `bedplate.crankcase_grating` and `bedplate.grating_clip` run 1.41 cm3 into each other (12 % of the smaller), 224 times; at (422, 1480, -1964) cyl 2
- overlap: `bedplate.crankcase_rung` and `bedplate.inner_wall_1680_fuel` run 14.5 cm3 into each other (6 % of the smaller), 16 times; at (-1991, 10520, -985) cyl 8
- overlap: `bedplate.gear_case_ring` and `bedplate.turning_motor` run 159 cm3 into each other (1 % of the smaller), 1 time; at (-1897, 24258, 1117) cyl 14
- overlap: `bedplate.gear_case_input` and `bedplate.input_end_cover` run 155 cm3 into each other (14 % of the smaller), 1 time; at (-1897, 24026, 901) cyl 14
- overlap: `bedplate.gear_case_ring` and `bedplate.gear_case_foot` run 140 cm3 into each other (4 % of the smaller), 1 time; at (-1897, 24329, 636) cyl 14
- bedplate moves: `bedplate.earthing_cable` and `shaft.flywheel_coupling_bolt` run 31.9 cm3 into each other (8 % of the smaller), 1 time; at (639, 24747, 440) cyl 14
- bedplate moves: `bedplate.earthing_cable` and `shaft.flywheel_coupling_nut` run 27.5 cm3 into each other (7 % of the smaller), 1 time; at (640, 24746, 434) cyl 14
- overlap: `bedplate.cable_gland` and `bedplate.bearing_probe_cable` run 1.49 cm3 into each other (11 % of the smaller), 16 times; at (-1952, -600, -1215) cyl 1
- and 5 smaller things
- outside the box ENV in check.py (read out of the layout by the checker, may be too narrow): 6 kinds, most: e_stopper` by 290 mm on the +X side, 28 pieces; origin (0, 420, 0); _inlet_flange` by 280 mm on the -X side, 16 pieces; origin (-2470, -840, -178); ring_oil_elbow` by 227 mm on the -X side, 16 pieces; origin (0, -840, 0)
- parts made of several loose bodies: `bearing_number_10` (2), `bearing_number_outside_10` (2), `bearing_number_11` (2), `bearing_number_outside_11` (2), `bearing_number_12` (2), `bearing_number_outside_12` (2) and 11 more
- plain blocks (12 triangles or fewer): `carbon_brush`

## block

- floating: 8 islands of 1 piece: `window_cover_handle`; at (529, 2209, 7465) cyl 2; nearest `block.support_ring_window_cover`, under 4 mm
- floating: 2 islands of 2 pieces: `coupling_cap_chain`, `extinguishing_hose_coupling`; at (-1232, 1275, 6058) cyl 2; nearest `block.small_ball_valve`, under 2 mm
- floating: 4 islands of 1 piece: `door_hinge_pin`; at (-1211, 2101, 5314) cyl 2; nearest `block.piston_underside_door`, under 1 mm
- overlap: `block.deck_lifting_eye` and `block.block_end_closure` run 80.6 cm3 into each other (27 % of the smaller), 4 times; at (-640, -874, 6990) cyl 1
- floating: 2 islands of 1 piece: `extinguishing_elbow`; at (-1220, 1275, 6210) cyl 2; nearest `block.extinguishing_nozzle`, under 2 mm
- floating: 2 islands of 3 pieces: `thermo_case_160`, `thermo_glass_160`, `thermo_pocket_160`; at (1328, 1680, 8320) cyl 2; nothing within 30 mm
- floating: 2 islands of 1 piece: `oil_filter_element`; at (-1236, 1440, 6195) cyl 2; nearest `block.oil_filter_bowl`, under 4 mm
- floating: 2 islands of 2 pieces: `ball_valve_lever`, `small_ball_valve`; at (-1237, 1275, 6118) cyl 2; nearest `block.extinguishing_hose_coupling`, under 1 mm
- overlap: `block.dirty_oil_strainer` and `block.cylinder_block` run 13.4 cm3 into each other (13 % of the smaller), 14 times; at (-996, 505, 5043) cyl 1
- overlap: `block.cooling_bore_throttle` and `block.cylinder_liner` run 0.267 cm3 into each other (4 % of the smaller), 672 times; at (-141, 708, 8519) cyl 1
- and 26 smaller things
- outside the box ENV in check.py (read out of the layout by the checker, may be too narrow): 16 kinds, most: vo_feed_union` by 324 mm on the -X side, 14 pieces; origin (-1610, 330, 7312); vo_oil_feed` by 317 mm on the -X side, 14 pieces; origin (0, 0, 0); ket_water_flange` by 144 mm on the +X side, 42 pieces; origin (1330, 0, 7400)
- parts made of several loose bodies: `jacket_water_joint_nut` (2), `liner_temperature_sensor` (2)

## cover

- overlap: `cover.cover_insulation_side` and `cover.cover_insulation_side_2` run 84.2 cm3 into each other (1 % of the smaller), 12 times; at (371, 840, 8906) cyl 2
- floating: 9 islands of 2 pieces: `ball_cock`, `ball_cock_lever`; at (-775, 790, 8700) cyl 1; nearest `cover.junction_box`, under 4 mm
- floating: 8 islands of 2 pieces: `buckle_lever`, `buckle_wire`; at (861, 1317, 8805) cyl 2; nearest `cover.buckle_base`, under 1 mm
- overlap: `cover.cock_spindle` and `cover.cock_handwheel` run 2.85 cm3 into each other (18 % of the smaller), 14 times; at (0, 493, 9357) cyl 1
- overlap: `cover.tension_hose_coil` and `cover.hose_hook` run 12 cm3 into each other (8 % of the smaller), 2 times; at (-875, 3073, 9034) cyl 3
- overlap: `cover.indicator_cock` and `cover.cock_spindle` run 1.4 cm3 into each other (9 % of the smaller), 14 times; at (0, 535, 9302) cyl 1
- overlap: `cover.nut_m6` and `cover.flank_pipe_arm` run 0.137 cm3 into each other (43 % of the smaller), 56 times; at (-786, -545, 9060) cyl 1
- cover moves: `cover.bolt_m16_in_cover` and `fuel.injector_leak_ring_a` run 0.471 cm3 into each other (2 % of the smaller), 14 times; at (387, 511, 9167) cyl 1
- overlap: `cover.pipe_socket_34` and `cover.pipe_end_plug_34` run 6.51 cm3 into each other (22 % of the smaller), 1 time; at (-900, 23560, 8010) cyl 14
- overlap: `cover.duct_socket` and `cover.pipe_end_plug_34` run 5.23 cm3 into each other (23 % of the smaller), 1 time; at (-1146, 23410, 7494) cyl 14
- and 2 smaller things
- outside the box ENV in check.py (read out of the layout by the checker, may be too narrow): 32 kinds, most: encer` by 646 mm on the +Y side, 1 piece; origin (-1030, 24310, 8201); encer_pipe` by 581 mm on the +Y side, 1 piece; origin (-1030, 24200, 8071); t_m20x83` by 561 mm on the +Y side, 12 pieces; origin (-1206, 24295, 7767)
- parts made of several loose bodies: `relief_valve_guard` (2), `flank_nipple` (2)
- plain blocks (12 triangles or fewer): `insulation_blanket`

## exhaust

- floating: 4 islands of 8 pieces: 3x `foot_roller`, 3x `roller_axle`, 2x `roller_keeper`; at (1880, -780, 7133) cyl 1; nearest `exhaust.roller_plate`, under 1 mm
- floating: 9 pieces: 8x `hex_m12_20`, `actuator_housing`; at (2396, 23532, 11710) cyl 14; nearest `exhaust.butterfly_shaft`, under 1 mm
- floating: 64 pieces: 28x `cladding_rivet`, 8x `box_handle`, 6x `latch_hook`, 6x `latch_base`; at (722, 1680, 10200) cyl 2; nearest `exhaust.bellows_box_wool_lower`, under 1 mm
- floating: 2 islands of 1 piece: `wool_mat_942`; at (3071, 1689, 10100) cyl 2; nearest `exhaust.cladding_screw`, under 2 mm
- floating: 14 pieces: 8x `cladding_rivet`, 4x `box_handle`, `bellows_box_upper`, `bellows_box_edge_upper`; at (3420, 11381, 7364) cyl 9; nearest `exhaust.bellows_box_wool_upper`, under 1 mm
- floating: 2 islands of 1 piece: `manhole_shield_plate`; at (2396, -918, 10407) cyl 1; nearest `exhaust.manhole_shield_wool`, under 2 mm
- floating: 1 piece: `wool_mat_cut_199`; at (2703, 1689, 11082) cyl 2; nearest `exhaust.cladding_screw`, under 2 mm
- floating: 1 piece: `wool_mat_cut_204`; at (2703, 3369, 11082) cyl 3; nearest `exhaust.wool_mat_942`, under 2 mm
- floating: 1 piece: `wool_mat_cut_206`; at (2089, 3369, 9732) cyl 3; nearest `exhaust.wool_mat_942`, under 2 mm
- floating: 1 piece: `wool_mat_cut_201`; at (2089, 1689, 9732) cyl 2; nearest `exhaust.cladding_screw`, under 2 mm
- and 56 smaller things
- outside the box ENV in check.py (read out of the layout by the checker, may be too narrow): 50 kinds, most: lows_box_upper` by 890 mm on the -X side, 12 pieces; origin (0, 0, 9328); lows_box_edge_upper` by 886 mm on the -X side, 12 pieces; origin (0, 0, 9328); lows_box_wool_upper` by 877 mm on the -X side, 12 pieces; origin (0, 0, 9328)
- plain blocks (12 triangles or fewer): `saddle_rib_3`, `saddle_rib_4`

## frame

- floating: 7 islands of 11 pieces: 4x `weld_web_collar_800`, 2x `column_web_hole_collar_800`, 2x `weld_web_collar_620`, 2x `column_web_panel`; at (0, -727, 2982) cyl 1; nearest `frame.column_diaphragm_1620`, under 1 mm
- floating: 14 islands of 1 piece: `tie_rod_tube`; at (-920, -840, 2597) cyl 1; nearest `frame.tie_rod_centring_ring`, under 1 mm
- floating: 7 islands of 5 pieces: 2x `bearing_cap_lifting_lug`, 2x `weld_bearing_cap_lug`, `column_bearing_arch`; at (0, -840, 854) cyl 1; nearest `frame.column_web_panel`, under 4 mm
- floating: 21 islands of 1 piece: `column_web_stiffener`; at (0, -840, 2100) cyl 1; nearest `frame.column_web_panel`, under 2 mm
- floating: 136 pieces: 19x `door_dog_clamp`, 19x `door_dog_stud`, 19x `door_dog_washer`, 19x `door_dog_wing_nut`; at (1628, 11375, 2598) cyl 7; nearest `frame.column_leg_rib_1860`, under 2 mm
- floating: 14 islands of 1 piece: `column_diaphragm_820`; at (1388, -840, 830) cyl 1; nearest `frame.column_edge_flange`, under 2 mm
- floating: 14 islands of 1 piece: `column_diaphragm_1620`; at (1278, -840, 1630) cyl 1; nearest `frame.column_edge_flange`, under 2 mm
- floating: 14 islands of 1 piece: `column_diaphragm_2060`; at (1234, -840, 2070) cyl 1; nearest `frame.column_edge_flange`, under 2 mm
- floating: 14 islands of 1 piece: `column_diaphragm_2800`; at (1160, -840, 2810) cyl 1; nearest `frame.column_edge_flange`, under 2 mm
- floating: 14 islands of 1 piece: `column_diaphragm_3640`; at (1076, -840, 3650) cyl 1; nearest `frame.tie_rod_tube`, under 2 mm
- and 19 smaller things
- parts made of several loose bodies: `door_stencil_digit_0` (2), `door_stencil_digit_6` (3), `door_stencil_digit_8` (2), `door_stencil_digit_9` (3), `engine_name_board_lettering` (10), `wall_gear_case_skin` (2)
- plain blocks (12 triangles or fewer): `wall_rib_vertical`, `wall_rib_horizontal_1240`, `wall_rib_horizontal_1070`, `wall_rib_horizontal_880`, `wall_rib_vertical_fuel_side`, `end_wall_rib_1700`, `end_wall_rib_2600`, `end_wall_rib_2480` and 7 more

## fuel

- floating: 79 pieces: 24x `hex_m6_8`, 12x `casing_latch`, 8x `casing_hinge_pin`, 8x `casing_handle`; at (-2128, 11375, 7237) cyl 7; nearest `fuel.casing_sill_rail`, under 8 mm
- floating: 26 pieces: 5x `gauge_case_110`, 5x `gauge_dial_110`, 5x `gauge_glass_110`, 5x `gauge_needle_110`; at (-2574, 11375, 4553); nearest `fuel.data_plate_90x24`, under 2 mm
- floating: 4 islands of 3 pieces: 2x `injector_disc_springs`, `injector_clamp`; at (436, 1932, 9222) cyl 2; nearest `fuel.injector_holder`, under 1 mm
- floating: 2 islands of 11 pieces: 4x `cap_m12_34`, 2x `cap_m8_38`, `control_oil_rail_end_pipe`, `control_oil_rail_end_plug`; at (-1784, 10920, 7600) cyl 7; nearest `fuel.small_rail_post`, under 2 mm
- floating: 2 islands of 1 piece: `filter_candles`; at (-1770, 12530, 4205); nearest `fuel.filter_body`, under 8 mm
- floating: 12 islands of 2 pieces: `injector_stud`, `nut_m24_i`; at (386, 2000, 9181) cyl 2; nearest `fuel.injector_disc_springs`, under 1 mm
- overlap: `fuel.supply_casing` and `fuel.servo_drive_gear` run 304 cm3 into each other (9 % of the smaller), 6 times; at (-2632, 10488, 3308)
- floating: 15 pieces: 14x `hex_m8_14`, `casing_top_bay`; at (-1830, 11602, 8432) cyl 7; nearest `fuel.casing_top_bay`, under 2 mm
- overlap: `fuel.pump_tappet` and `fuel.fuel_pump_housing` run 206 cm3 into each other (4 % of the smaller), 8 times; at (-2327, 10357, 3916)
- floating: 4 islands of 7 pieces: 3x `return_tube`, 3x `tube_nut`, `return_header`; at (-1989, 1679, 7397) cyl 2; nearest `fuel.rail_valve_block`, under 2 mm
- and 161 smaller things
- outside the box ENV in check.py (read out of the layout by the checker, may be too narrow): 61 kinds, most: h_crown_coupling_5_upper` by 177 mm on the +Z side, 1 piece; origin (-984, 6767, 11090); h_crown_coupling_11_upper` by 177 mm on the +Z side, 1 piece; origin (-984, 17783, 11090); h_crown_coupling_2_upper` by 177 mm on the +Z side, 1 piece; origin (-984, 1755, 11090)
- parts made of several loose bodies: `arch_clamp_band` (2), `arch_tie_turnbuckle` (3), `arch_deck_collar` (2), `leak_tank` (3), `wheel_shaft_bush` (2), `header_bracket` (2) and 10 more

## gallery

- floating: 6 islands of 5 pieces: 4x `post_bolt`, `post_120_8607`; at (4870, -840, 2443); nearest `gallery.draw_beam_1390`, under 4 mm
- floating: 6 islands of 5 pieces: 4x `post_bolt`, `post_90_3641`; at (3880, -840, -40); nearest `gallery.gallery_bracket_2`, under 4 mm
- floating: 4 islands of 5 pieces: 4x `post_bolt`, `post_90_3681`; at (-3960, 3531, -20); nearest `gallery.landing_beam_1030`, under 2 mm
- floating: 4 pieces: `pump_block`, `pump_handle`, `pump_tank`, `pump_tank_filler`; at (-794, -1296, 8946); nearest `gallery.data_plate_160x80`, under 1 mm
- floating: 2 islands of 4 pieces: `extinguisher_body`, `extinguisher_hose`, `extinguisher_label`, `extinguisher_valve`; at (-2920, 700, 2398); nearest `gallery.extinguisher_bracket`, under 2 mm
- floating: 2 islands of 3 pieces: 2x `kick_strip_2100`, `kick_strip_1825`; at (4966, 3150, 7061); nearest `gallery.grating_panel_359x836`, under 2 mm
- floating: 12 pieces: 2x `lamp_bolt`, 2x `lamp_channel_120`, 2x `lamp_end_cap`, `end_beam_898`; at (1180, -1451, 6908); nearest `gallery.post_60_1859`, under 1 mm
- floating: 2 islands of 7 pieces: 4x `runner_bolt`, 2x `runner_cleat`, `runner_100_2000`; at (-2300, -1037, 4909); nearest `gallery.grating_panel_cut_14`, under 2 mm
- floating: 7 pieces: 6x `chequer_screw`, `chequer_panel_896x836`; at (-1950, 3780, 4988); nearest `gallery.runner_100_1680`, under 2 mm
- floating: 2 islands of 1 piece: `end_beam_900`; at (-760, 24050, 8392); nearest `gallery.runner_100_1300`, under 2 mm
- and 289 smaller things
- outside the box ENV in check.py (read out of the layout by the checker, may be too narrow): 195 kinds, most: cing_hull_seat` by 1612 mm on the +X side, 2 pieces; origin (6802, 4900, 6150); _m24_60` by 1322 mm on the +X side, 8 pieces; origin (6762, 4790, 5980); cing_hull_eye` by 1250 mm on the +X side, 2 pieces; origin (6700, 4900, 6150)
- parts made of several loose bodies: `draw_flange_bolt` (2), `bracing_friction_bolt` (2), `mast_cable_tie` (2), `extinguisher_bracket` (3), `extinguisher_valve` (2), `sign_lettering_200x200` (25) and 7 more
- plain blocks (12 triangles or fewer): `ladder_hoop_strap_1460`, `ladder_hoop_strap_760`

## pipes

- floating: 3 islands of 56 pieces: 10x `bolt_m10x34`, 9x `nut_m12`, 8x `bolt_m12x34`, 6x `bolt_m10x16`; at (-1080, -3190, -1295); nothing within 30 mm
- floating: 7 islands of 90 pieces: 24x `bolt_m16x49`, 24x `nut_m16`, 16x `nut_m10`, 4x `flange_weld_89`; at (-2470, -650, 344); nearest `pipes.valve_stem_89_0.7`, under 1 mm
- floating: 1 piece: `filter_drip_tray`; at (-2470, -3700, -1815); nearest `pipes.filter_leg`, under 15 mm
- floating: 2 islands of 1 piece: `filter_basket`; at (-3090, -3700, -805); nothing within 30 mm
- floating: 8 islands of 3 pieces: 2x `nut_m16`, `filter_leg`; at (-2833, -3443, -1604); nearest `pipes.filter_vessel`, under 8 mm
- floating: 2 islands of 1 piece: `gate_wedge_324`; at (3300, -2508, -300); nearest `pipes.gate_valve_body_324`, under 15 mm
- floating: 1 piece: `diff_gauge_stand`; at (-2470, -3960, -968); nearest `pipes.gauge_case_200`, under 1 mm
- floating: 4 islands of 5 pieces: 4x `nut_m12`, `tube_floor_stand`; at (-2720, 1180, -1146); nearest `pipes.tube_rail_1675`, under 15 mm
- floating: 2 islands of 3 pieces: `gear_shaft_273`, `gearbox_273`, `position_pointer_273`; at (3684, 981, 4261); nearest `pipes.handwheel_240_paint_red`, under 2 mm
- floating: 3 islands of 7 pieces: 6x `bolt_m10x16`, `floor_coaming_273`; at (1330, -2170, -1805); nearest `pipes.jacket_water_inlet_floor_pipe`, under 15 mm
- and 167 smaller things
- outside the box ENV in check.py (read out of the layout by the checker, may be too narrow): 104 kinds, most: or_coaming_273` by 2629 mm on the -Y side, 1 piece; origin (-2470, -5427, -1860); t_m10x16` by 2625 mm on the -Y side, 24 pieces; origin (-2470, -5616, -1851); ter_supply_pipe` by 2564 mm on the -Y side, 1 piece; origin (-2470, -5230, -1482)
- parts made of several loose bodies: `valve_gland_34` (4), `diff_gauge_stand` (2), `panel_gauge_ticks` (19)
- plain blocks (12 triangles or fewer): `post_arm_gusset`

## piston

- overlap: `piston.crown_forging` and `piston.skirt_casting` run 44.3 cm3 into each other (0 % of the smaller), 14 times; at (-0, 0, 8156) cyl 1
- overlap: `piston.inner_jet_long` and `piston.inner_jet_plate` run 0.488 cm3 into each other (4 % of the smaller), 336 times; at (94, 1774, 6155) cyl 2
- floating: 2 islands of 1 piece: `funnel_strainer`; at (-938, 1680, 4657) cyl 2; nearest `piston.sight_funnel`, under 2 mm
- overlap: `piston.crown_soot_layer` and `piston.crown_scorched_skin` run 9.1 cm3 into each other (3 % of the smaller), 14 times; at (-4, 2, 8580) cyl 1
- outside the box ENV in check.py (read out of the layout by the checker, may be too narrow): 11 kinds, most: nel_screw` by 445 mm on the -X side, 28 pieces; origin (-1021, 55, 4826); nel_bracket` by 430 mm on the -X side, 14 pieces; origin (0, 0, 0); ht_funnel` by 402 mm on the -X side, 14 pieces; origin (-938, 0, 4646)
- parts made of several loose bodies: `cooling_oil_pool_drum` (6)

## running

- nothing found

## shaft

- floating: 183 pieces: 24x `damper_spring_leaf_4`, 24x `damper_spring_leaf_3`, 24x `damper_spring_leaf_2`, 24x `damper_spring_leaf_1`; at (0, -1467, 0); nearest `shaft.damper_inner_star`, under 1 mm
- floating: 93 pieces: 28x `cable_clip_10`, 27x `hex_m10_22`, 9x `hex_m10_18`, 4x `rivet_5`; at (1361, 25253, 703); nearest `shaft.degree_pointer`, under 1 mm
- floating: 2 islands of 22 pieces: 10x `hex_m10_22`, 4x `hex_m16_40`, 3x `hex_m10_14`, 2x `guard_post`; at (1514, 25253, -926); nearest `shaft.hex_m10_22`, under 4 mm
- floating: 2 islands of 12 pieces: 10x `hex_m10_22`, `guard_frame_fore_side_exhaust`, `guard_wire_fore_side_exhaust`; at (1514, 24885, -926); nearest `shaft.guard_frame_fore_upper_a_exhaust`, under 8 mm
- floating: 2 islands of 9 pieces: 7x `hex_m10_22`, `guard_frame_aft_foot_exhaust`, `guard_wire_aft_foot_exhaust`; at (519, 25253, -963); nearest `shaft.guard_frame_aft_side_exhaust`, under 8 mm
- floating: 2 islands of 9 pieces: 7x `hex_m10_22`, `guard_frame_fore_foot_exhaust`, `guard_wire_fore_foot_exhaust`; at (519, 24885, -963); nearest `shaft.guard_frame_fore_side_exhaust`, under 8 mm
- floating: 2 islands of 7 pieces: 5x `hex_m10_22`, `guard_frame_fore_upper_b_exhaust`, `guard_wire_fore_upper_b_exhaust`; at (703, 24885, 1333); nearest `shaft.guard_frame_fore_upper_a_exhaust`, under 8 mm
- floating: 10 pieces: 7x `hex_m10_22`, `guard_frame_aft_upper_a_exhaust`, `guard_rim_sheet_5`, `guard_wire_aft_upper_a_exhaust`; at (-1361, 25253, 703); nearest `shaft.guard_rim_sheet_4`, under 2 mm
- floating: 6 pieces: 4x `rivet_5`, `data_plate_140x70`, `pinion_hood`; at (-1947, 25073, 829); nearest `shaft.guard_frame_aft_upper_a_exhaust`, under 15 mm
- floating: 9 pieces: 7x `hex_m10_22`, `guard_frame_fore_upper_a_fuel`, `guard_wire_fore_upper_a_fuel`; at (-1361, 24885, 703); nearest `shaft.guard_frame_fore_upper_b_exhaust`, under 8 mm
- and 9 smaller things
- outside the box ENV in check.py (read out of the layout by the checker, may be too narrow): 49 kinds, most: ply_gear_wheel` by 1850 mm on the +Z side, 1 piece; origin (-2150, 11375, 3300); ply_wheel_shaft` by 1460 mm on the +Z side, 1 piece; origin (-2150, 11375, 3300); ply_wheel_key` by 1437 mm on the +Z side, 1 piece; origin (-2051, 11375, 3355)
- plain blocks (12 triangles or fewer): `shrink_fit_witness_line`

## turbo

- floating: 66 pieces: 62x `chain_link`, `hoist_body`, `hoist_hook`, `hoist_top_shackle`; at (4765, 3334, 10894); nearest `turbo.hoist_hand_wheel`, under 2 mm
- floating: 46 pieces: 42x `chain_link`, `hoist_body`, `hoist_hook`, `hoist_top_shackle`; at (4015, 1164, 10653); nearest `turbo.hoist_hand_wheel`, under 2 mm
- floating: 28 pieces: 8x `cable_gland`, 4x `cap_m8_12`, 4x `rivet_5`, 3x `wiring.cable_plug_slim`; at (4386, 2344, 8714); nearest `turbo.bearing_casing`, under 2 mm
- floating: 1 piece: `gas_inlet_bullet`; at (4015, 3706, 8154); nearest `turbo.nozzle_inner_ring`, under 1 mm
- floating: 2 pieces: `bellows_sleeve_ring`, `uptake_bellows_sleeve`; at (4015, 3064, 9379); nearest `turbo.uptake_flange`, under 2 mm
- floating: 2 pieces: `bearing_heat_blanket`, `bearing_heat_shield`; at (4015, 2997, 8154); nearest `turbo.exhaust_diffuser_hub_wall`, under 15 mm
- floating: 4 islands of 11 pieces: 4x `washer_m30`, 4x `nut_m30`, 2x `bellows_tie_lug`, `bellows_tie_rod`; at (4457, 3506, 9195); nearest `turbo.uptake_flange`, under 4 mm
- floating: 1 piece: `sump_oil`; at (4015, 2084, 7471); nearest `turbo.bearing_casing`, under 2 mm
- floating: 2 islands of 6 pieces: 2x `nut_m24`, `spring_support_plate`, `spring_support_spindle`, `uptake_carrying_arm`; at (4015, 3678, 11620); nearest `turbo.uptake_duct_upper`, under 2 mm
- floating: 8 islands of 1 piece: `trolley_wheel`; at (4074, 1092, 10783); nearest `turbo.lifting_beam`, under 1 mm
- and 51 smaller things
- outside the box ENV in check.py (read out of the layout by the checker, may be too narrow): 7 kinds, most: ting_frame_post` by 460 mm on the +X side, 8 pieces; origin (5575, -36, 7040); _m20_40` by 449 mm on the +X side, 32 pieces; origin (5680, -166, 7065); ting_frame_arm` by 425 mm on the +X side, 8 pieces; origin (5675, -36, 10960)
- plain blocks (12 triangles or fewer): `warning_mark_stroke`

## valve

- floating: 2 islands of 19 pieces: 8x `nut_m16`, 8x `hex_m16_52`, 2x `flange_89`, `flange_gasket_89`; at (311, 1194, 9529) cyl 2; nearest `valve.water_outlet_elbow`, under 1 mm
- floating: 2 islands of 7 pieces: 3x `bellows_tie_nut`, 3x `bellows_tie_washer`, `bellows_tie_bar`; at (862, 2969, 9702) cyl 3; nearest `exhaust.stub_flange`, under 30 mm
- overlap: `valve.bellows_flange` and `valve.bellows_ply_3` run 25.1 cm3 into each other (1 % of the smaller), 14 times; at (523, 1680, 9728) cyl 2
- overlap: `valve.bellows_flange` and `valve.bellows_ply_2` run 24.9 cm3 into each other (1 % of the smaller), 14 times; at (523, 1680, 9728) cyl 2
- overlap: `valve.bellows_flange` and `valve.bellows_ply_1` run 24.7 cm3 into each other (1 % of the smaller), 14 times; at (523, 1680, 9728) cyl 2
- overlap: `valve.bellows_flange_outer` and `valve.bellows_ply_3` run 20.4 cm3 into each other (1 % of the smaller), 14 times; at (963, 1680, 10064) cyl 2
- overlap: `valve.bellows_flange_outer` and `valve.bellows_ply_2` run 20.3 cm3 into each other (1 % of the smaller), 14 times; at (963, 1680, 10064) cyl 2
- overlap: `valve.bellows_flange_outer` and `valve.bellows_ply_1` run 20.1 cm3 into each other (1 % of the smaller), 14 times; at (963, 1680, 10064) cyl 2
- overlap: `valve.air_spring_cylinder` and `valve.non_return_valve_cap` run 18.2 cm3 into each other (75 % of the smaller), 14 times; at (-162, 1494, 10068) cyl 2
- floating: 2 islands of 3 pieces: `thermo_case_170`, `thermo_glass_170`, `thermo_pocket_170`; at (480, 1194, 9618) cyl 2; nearest `valve.weldolet`, under 4 mm
- and 13 smaller things
- parts made of several loose bodies: `mattress_strap` (3)

## wiring

- floating: 4 islands of 51 pieces: 16x `cable_gland`, 13x `gland_locknut`, 4x `hex_m8_14`, 4x `rivet_5`; at (-1290, 1040, 5362) cyl 2; nearest `wiring.strut_channel_350_paint_green`, under 2 mm
- floating: 22 pieces: 4x `hex_m8_14`, 4x `rivet_5`, 3x `latch_quarter_turn`, 2x `hinge`; at (-1440, 23930, 8970); nearest `wiring.transit_frame_450`, under 2 mm
- floating: 2 islands of 13 pieces: 6x `relay_module`, 3x `din_rail_200`, 2x `terminal_block_row`, `box_back_plate_600x700_0`; at (-1440, -1036, 8970); nearest `wiring.box_body_600x700_0`, under 8 mm
- floating: 5 islands of 6 pieces: 2x `din_rail_200`, 2x `terminal_block_row`, `box_back_plate_300x380_13`, `terminal_bridge`; at (-1218, -640, 5362) cyl 1; nearest `wiring.box_body_300x380_13`, under 8 mm
- floating: 4 islands of 1 piece: `end_box_foot`; at (-1640, -1158, 8602); nearest `wiring.box_body_600x700_0`, under 4 mm
- floating: 52 pieces: 16x `cable_gland`, 13x `gland_locknut`, 4x `hex_m8_14`, 4x `rivet_5`; at (-1290, -640, 5362) cyl 1; nearest `wiring.strut_channel_350_paint_green`, under 2 mm
- floating: 6 pieces: 4x `lid_quarter_turn`, `trough_lid_1000_660`, `trough_lid_1000_660_edge`; at (-1465, 1530, 8876) cyl 3; nearest `wiring.lid_quarter_turn`, under 1 mm
- floating: 3 pieces: `bypass_actuator_cable`, `cable_plug_slim`, `exhaust.actuator_position_box`; at (2396, 23646, 11698) cyl 14; nearest `exhaust.actuator_housing`, under 4 mm
- floating: 27 pieces: 4x `rivet_5`, 4x `hex_m8_14`, 2x `din_rail_200`, 2x `hinge`; at (2950, 23445, 1880); nearest `wiring.transit_frame_200`, under 2 mm
- floating: 18 islands of 1 piece: `relay_lamp`; at (-1515, -1118, 9235); nearest `wiring.relay_module`, under 4 mm
- and 249 smaller things
- outside the box ENV in check.py (read out of the layout by the checker, may be too narrow): 1 kinds, most: le_plug_slim` by 38 mm on the +Z side, 1 piece; origin (2426, 23634, 11638)
- parts made of several loose bodies: `edge_connector` (2), `slim_sensor` (2), `screen_picture` (18), `key_switch` (2), `telegraph_sectors` (8), `lever_scale` (21) and 10 more
- plain blocks (12 triangles or fewer): `screen_glass`, `screen_panel`, `box_back_plate_360x320_12`, `box_back_plate_300x380_13`, `box_back_plate_300x320_13`, `box_back_plate_300x210_0`, `box_back_plate_200x300_0`, `box_back_plate_200x360_0` and 5 more
