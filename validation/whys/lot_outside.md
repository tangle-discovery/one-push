# Sixty rows judged by an outsider

Sixty of the 710 rows marked "plain mechanics, read and judged, not tried" (gallery.json left out), drawn with seed 19181931. The seed was written down before the draw. The judge built nothing and wrote none of the texts. Each row was held against the solids in `dense/out` (counts, places, sizes, materials), and where it cites the installation manuals or the Technology Review, mostly against those.

**24 hold, 36 fall: 26 are false, 10 only claim too much.**

False means that our own solids, our parts list or the source named say otherwise. Four of the false rows (2, 19, 38, 50) are false only in the line on size. One row (5) falls only because of our rule that a test nobody names a source for does not count.

What this says about all 710, as they stood when drawn: at 95 percent confidence up to 70 percent (498 rows) could have a fault of either kind, and up to 54 percent (385 rows) could be false. Mending these 36 does not mend the rows that were not drawn.

This is one reader's judgement, and a strict one. Another would move some rows between the two kinds. Not checked: photographs, the WinGD manual cited in row 40, the pages K-12, K-15 and K-17 of the RTA96C manual, and whether the arrow in row 43 points the right way. `without` was judged by reading and by the solids; nothing was run.

The old and the new words of every fallen row are in `lot_outside.json`.

| | row | verdict | why |
|--|--|--|--|
| 1 | air[8] flap valves | holds | 600 tongues on 120 grids on the cylinder side of the wall, as said. |
| 2 | air[23] duct from the turbocharger | false | The duct is about 930 by 630 where it meets the cooler; the cooler is 2520 long. It does not widen to the length of the cooler. |
| 3 | air[24] seats of the turbochargers | holds | Four welded tables on the cooler roofs, the chargers bolted on them. |
| 4 | air[34] gauge boards of the coolers | false | All three pipes of each board start side by side on one wall at Z 4300, below the cooling tubes (Z 4461 to 5268), so all on the side where the air has already passed them. No tapping before the tubes, so no loss can be read. The water column has no pipe at all. |
| 5 | air[37] lifting beams of the coolers | overstatement | "load-tested": a test nobody did and no source names. |
| 6 | air[38] lifting eyes of motors and covers | false | The solids have three of these eyes, all on the three blower motors, none on a cover. |
| 7 | bedplate[23] resin chocks | overstatement | The manual it cites has the studs in place and tightened by hand before the resin is poured (part 2, fitting instruction, 4.1); test pieces are named nowhere we looked. 25 to 85 is two designs: 25 to 60, and another for 50 to 85. |
| 8 | bedplate[50] shaft voltage meter | overstatement | "checked against a hand meter": a check without source. No wire from the instrument to any brush is in the solids. |
| 9 | block[15] Window in the door | false | Each window has one gasket in the solids, on the inner side of the glass, not two. |
| 10 | block[19] Lifting eyes | false | 62 of the 90 eyes are screwed into the deck of the cylinder blocks. They cannot lift a cover, which has eyes of its own (cover_lifting_eye). "Tested with twice their load" has no source. |
| 11 | block[31] Block over the gear bay | holds | As tall as the blocks (Z 4770 to 7020), Y 10920 to 11830 is 910; "assumed" is said for the box. |
| 12 | cover[17] Funnels | false | Fourteen are cones; the other fourteen (tundish) are square boxes, 120 by 178. |
| 13 | cover[37] Flanges of the air main | holds | Twelve holes counted in both flanges. |
| 14 | cover[44] Small pipes of the cover | holds | Pipes, unions, rail and clips are there. |
| 15 | exhaust[2] stiffening rings | false | The drum also has two dished ends, two joint flanges and its feet, so not "only its own thin wall". The ring is a T of two bars, not one flat bar on edge. |
| 16 | exhaust[15] wool lining of the bellows covers | overstatement | No pin, disc or glass cloth of this lining is in the solids, and the row does not say that they are left out. |
| 17 | exhaust[21] lagging of the two ends | holds | Twelve sheets over wool at each end counted; outermost point Y -1441. |
| 18 | exhaust[25] covers over the receiver joints | false | "over each bellows", "the joints": the drum has one joint with one bellows, at Y 11830, and one set of four quarters. |
| 19 | exhaust[26] lifting lugs and shackles | false | A length weighs about 9 t in our solids by shell, end, flange and rings alone, not "some 5 t". "load-tested" has no source. |
| 20 | exhaust[37] gas pipes to the turbines | holds | One bend per charger; leans 25 degrees between its joints, as said. |
| 21 | exhaust[45] warning plates for heat | holds | Triangle, three waves and rivets are there; sits on the hot cladding. |
| 22 | frame[17] clamps, hinges and handles of the doors | holds | 532 clamps with studs and wing nuts, spacing 171 to 341, mostly 288; hinges carry the leaf. |
| 23 | fuel[24] Joints of the arch | false | Only the lowest of the four joints has a copper ring. The one at the valve has an O-ring; the joint at 8745 and the one at the crown have none. |
| 24 | fuel[40] Fuel pump plunger and barrel | overstatement | "a few thousandths" of what is not said, and no source. Our solids leave 0.03 mm all round, ten times as much if thousandths of a millimetre are meant. |
| 25 | fuel[56] Plates of the rail unit | overstatement | The plates carry rows of marks that cannot be read, no name and no pressure; so there are no "texts" either. |
| 26 | hall[4] Floor plates and tank top | holds | Plates at height 0, tank top at -1840; "two metres" is rounded. |
| 27 | pipes[9] tee pieces on the tubes | holds | One brass body with three hexagons, on the sampling tubes. |
| 28 | pipes[25] built-on valve of the jacket inlet | holds | Body, disc, lever and gaskets there; disc fits a bore of 106. |
| 29 | pipes[53] oil pipes of the thrust bearing | false | There is no drain pipe 168 (thrust_drain_pipe matches nothing; WRONG.md already says so) and no valve in the feed. |
| 30 | pipes[70] crankcase vent | false | The pipe is 114, not 219, and ends at a DN100 flange. No screen and no hood are in the solids (mist_outlet_* matches nothing). "To be changed" has been done. |
| 31 | pipes[84] bracket of the drip pipe | holds | Two plates, two webs, two studs, on the flange of the bedplate joint. |
| 32 | pipes[111] reducing valves of the control air | false | Only one of the two valves takes 30 bar, and that one is the reserve (connection 42). The other takes the 8 bar line (connection 43; dense/connections.json). Each has its own block, and no valve shuts one off so that it could be changed at work. |
| 33 | pipes[123] vent of the turbocharger oil | false | It does not rise to its outlet. The main falls 25 mm to the free end (Z 7570 to 7545), and from there the pipe goes down almost a metre to its outlet flange at Z 6567. The high end is blanked. |
| 34 | pipes[127] drip lines of the cylinder tops | overstatement | "Galvanised": the solids and our own parts list have steel, painted green. |
| 35 | piston[7] Oil jets | false | Our jets have a thread and a hexagon and are screwed into the plate, not flared or pressed. "checked with a wire and against the light" has no source. |
| 36 | piston[25] Outer ring of the gland | holds | 800 across, flange on the floor with its bolts, gland box on the inner lip. |
| 37 | running[7] Plugs of the lifting holes | false | 56 of the 308 are the brass drain plugs of the bottom end cap (cap_drain_plug). They have nothing to do with lifting. |
| 38 | running[9] Crosshead bearing cover | false | Ours weighs 860 kg in the present solids (at 7.85), not 869. |
| 39 | running[12] Locks of the crosshead nuts | holds | One plate, two screws, two bent washers and one line per nut. |
| 40 | running[15] Holding plates of the shoe | holds | Two bars on each shoe, in a slot of the pin, two bolts each. |
| 41 | turbo[6] diffuser | false | "from aluminium": our own parts list gives steel for vanes and ring (material "turned"), and no source is named. |
| 42 | turbo[25] plates | overstatement | The plates carry marks that cannot be read: no name, no limit, no direction. |
| 43 | turbo[26] arrow of rotation | false | In the solids the arrow is a separate piece of bare metal sheet, 2 thick, laid on the bearing casing. It is not cast on and not red. |
| 44 | valve[5] Round nuts of the cage | holds | Four nuts M72 to a cage with holes round the rim; 1500 bar stands in the Technology Review, p. 21. |
| 45 | valve[22] Liner of the oil cylinder | false | The housing is nowhere near the piston: its narrowest bore there is 196, the piston 160. Without the sleeve the piston would have nothing round it. |
| 46 | valve[42] Small pipes on the tower | false | "every hand or two": each of the two pipes has one clip in the solids, and one of the pipes is half a metre high. |
| 47 | valve[46] Stand of the water pipe | holds | Two M12, one bent clamp round the outlet pipe. |
| 48 | valve[49] Type plates | overstatement | The plates carry marks that cannot be read, no name, pressure or number. |
| 49 | wiring[1] splice of a tray | holds | Four M8, pitch 45 and 50, across the joint of two trays. |
| 50 | wiring[12] junction box, door | false | The door is 310 wide on a body of 300: five wider at each side. Only its face sheet stands out by three. |
| 51 | wiring[21] hinge | holds | Two hinges on each of 103 doors. |
| 52 | wiring[34] trunking at the block | false | Eight cables run in each trunking, in all fourteen. A lid is not in the solids: the channel is one closed piece. |
| 53 | wiring[35] sleeve over a trunking joint | false | 42 of the 57 sleeves sit on the trunkings at the block, and each of those is one piece 1218 long: no gap under them. Only the fifteen at the bedplate stand where two lengths meet. |
| 54 | wiring[52] pipe clamps of the rigid conduits | holds | Two halves, foot and two bolts on the thermometer conduits. |
| 55 | wiring[56] slim sensor of the block | holds | Two to a cylinder, screwed into the lower block. |
| 56 | wiring[62] control-air hoses | holds | Six hoses side by side, from the valves up to the plate, order kept. |
| 57 | wiring[75] cable of the emergency stop | false | Only the end at the valve has a gland. At the free-end box the cable goes through sealing blocks in a frame. |
| 58 | wiring[84] emergency stop | holds | Button, base, lid with hinge and seal wire there; the cable of the fuel stop valve exists. |
| 59 | wiring[92] display of the panel | false | The case is plastic in our solids, not metal, and it stands on the face of the door. There is no cut-out behind it. |
| 60 | wiring[114] conduits along the crankcase | overstatement | On the fuel side the hoses pass less than 100 mm over the doors (Z 2162; the door leaf ends at 2085, its topmost clamp studs at about 2137). Only the exhaust side is high. |
