# LOOK: what makes a large two-stroke marine diesel look real

**DECIDED FOR ALL (lead): one engine, one paint.** The whole engine outside is ONE pale grey-green, as in the works photographs. Use these names and no others for paint:
- `cast_paint`: that green on castings (block, cage, turbo cold side, pump and valve bodies). `paint_green`: the same green on plate, pipes, brackets, gallery frames, motors.
- `paint_cream`: inside of the crankcase and bedplate, pale. `paint_yellow`: top handrails and stair rails, toe edge of the top gallery. `paint_white`: the hydraulic arches to the exhaust valves.
- `paint_grey`: electric boxes and consoles only. `paint_red`: handwheels, emergency and fire things only.
- `cladding`: exhaust receiver, hot half of the turbochargers, hot pipes. Bare: `turned`, `ground`, `forged`, `steel`, `black_bolt`, `zinc_bolt` where it works, slides or is a fastener.
Everything else in bright colours is a mistake.

Read this before you model. All sizes in mm. **The shared layout beats this file on every main dimension**; this file is for look, density and small hardware.

**Tags.** [P] seen in a photograph. [R] seen in a maker's retouched or computer picture. [D] seen on a drawing; if it says "scaled" I measured it off the drawing, about +/-10 %. [T] number printed in a maker's table. [I] inferred from general knowledge; I opened no picture of it.

**Pictures opened (2026-12-24).** None of them is copied here.
| Code | What it is |
|---|---|
| ICU | Wärtsilä "FuelFlex injection control unit upgrade" leaflet, brandhub.wartsila.com. p1: photograph of a big RT-flex in the works (type not captioned). p2: maker's 3D pictures of the 96C-B injection unit and of a cylinder cover with its three fuel pipes |
| LUB | Wärtsilä Technical Journal 02.2010, cylinder lubrication article, wartsila.com. p39: RT-flex82C cross section, and photograph of a 7RT-flex82C on the test bed. p42: photograph of lubricator pumps. p46: two photographs into scavenge ports |
| CCM | Wärtsilä Technical Journal 02.2011, combustion control article, p52 Fig 1: retouched picture of a whole two-stroke, fuel side, with a man for scale |
| SLO | Wärtsilä Technical Journal 02.2010, slow steaming article, p52 Fig 3: maker's 3D picture of receiver and turbocharger |
| BRO | Wärtsilä marine solutions brochure 2016, wartsila.com. p75: photograph of a crankshaft lying in its bedplate. p88: computer picture, exhaust side |
| REC | Wärtsilä reconditioning services brochure, wartsila.com. p2: photograph of two valve spindles. p3: photograph of a cylinder cover, underside |
| CMD | Wärtsilä Engine Division presentation, 31 May 2005, slide 15: labelled 3D picture of an RT-flex |
| K98 | `sources/raw/dyn/k98full.pdf` (rival engine, 980 bore). PDF p34 cross section, p115 side view, p117 galleries, p123-124 flange table |

**Warning on K98:** its fuel side carries MAN's hydraulic units, not a common rail box. Take frame, doors, covers, pipes and galleries from it, never the fuel side. For ours use ICU, LUB, CCM and CMD.

No photograph of an RT-flex96C crankcase interior, running gear out of the engine, or turbocharger close-up could be opened. Those parts lean on drawings and [I].

## 1. Twenty things that make it look real

1. **Fuel side, top level, is five layers deep.** From outside in: handrail; walkway; rail unit as a long panelled box; a forest of pipes rising out of its top; then covers, studs and valve actuators, with the silver exhaust receiver behind it all. [P ICU p1, LUB p39]
2. **Exhaust side is five layers deep.** Handrail; turbocharger; receiver supports and cooling-water mains; cylinder jackets; covers. You never see a jacket whole. Three water mains run stacked beside the covers, about 365, 380 and 540 outside diameter. [D K98 p34, scaled; R BRO p88]
3. **One big white arch per cylinder.** The exhaust valve's hydraulic pipe leaves the rail unit vertically, sweeps over and enters the actuator top. About 70 outside diameter with a single quarter bend of radius about 1300 on the RT-flex82C; 100 and 1100 on the K98. Fourteen identical arches in a row are the signature of this engine. [P ICU p1, LUB p39; sizes D LUB p39 and K98 p34, scaled roughly]
4. **Two bend rules.** Low-pressure welded pipe: centreline radius about 1.4 to 1.5 x outside diameter, elbow then straight, flange close by. [D K98 p34 scaled] High-pressure bent tube: radius 2.5 to 4 x diameter, no elbows, one continuous tube. [R ICU p2 and D K98 p34, scaled] Never a sharp mitre.
5. **Small pipes run in ranks.** At the engine end 6 or more vertical pipes run parallel from bottom to top level, all bending together at the same height, gripped by two rows of block clamps. [R CCM] Pitch about 2 x diameter; clamps every 600 to 1000, and within 300 of each bend. [I]
6. **Clamps are blocks, not rings.** Split block or saddle, two bolts, on a small bracket or a flat bar welded to the structure. The three fuel pipes on a cover share one painted cross-bar with one clamp per pipe. [R ICU p2] Lubricator pipes run 4 to 6 in a flat bundle through small two-bolt clips, about 7 clips round a cylinder. [D LUB p42 Fig 5]
7. **Real flange sizes (outside dia / bolt circle / thickness / bolts).** Jacket water main 430/390/22, 12 x M20. Cooler water 540/495/24, 16 x M22. Lube oil inlet 720/665/26, 20 x M24. Starting air 370/320/64 (thick, high pressure), 12 x M24. Fuel 225/185/34, 8 x M20. Drains 115/90/12, 4 x M12. [T K98 p123-124, 14-cylinder values] Always a mating pair, 2 to 3 gasket gap, bolts through both, nut and 1 to 3 threads showing. [I]
8. **Trimmed flanges and corners.** The cylinder cover's outer flange is a circle with flats cut so neighbours fit side by side. [P REC p3, R ICU p2] Gallery corners are cut 800 x 45 deg and 1000 x 45 deg. [D K98 p117] Crank webs have big straight chamfers, not a smooth oval. [P BRO p75]
9. **Walls are plate, not blocks.** Vertical ribs, one per bay, tapering outward to the bedplate foot; end openings with rounded corners show dark inside. [R CCM, BRO p88] Fillet welds 8 to 15 leg along every rib, with stop-start ripple. [I]
10. **Rungs inside the crankcase.** Bent-bar steps welded to the cross walls: about 290 wide, 300 pitch, 8 up each side of the bedplate and 5 or more up each column. Unpainted-bright against the grey. [P BRO p75; D K98 p34 scaled] Nobody models these; do it.
11. **Three metal finishes side by side.** Cast or flame-cut (dark, matt, fine pitting); milled face (light grey with parallel cutter bands about 100 to 200 wide, clearly visible on the bedplate top); ground journal (mirror with vertical streaks). [P BRO p75]
12. **Crank webs show swirling tool marks** and are dark brown-grey (about #47443b), much darker than the journals. [P BRO p75]
13. **Bolts are long and stand proud.** Main bearing cap studs rise well above their nuts, two pairs per cap, with a second thread on top for the hydraulic jack. [P BRO p75] Cover nuts wear domed or conical protective caps, about 250 dia x 200 high. [D K98 p34 scaled]
14. **Locking.** Small bolts inside the crankcase: wire through drilled heads, in pairs, twisted, or tab washers with one tab bent up the flat. Large hydraulic nuts carry no lock; their tension holds them. [I]
15. **Numbers and marks.** Red tag with a number on a main bearing cap. [P BRO p75] Hand-written crayon marks on a liner beside a port. [P LUB p46] Small brass plate on each motor, about 80 x 50. [P LUB p42] Dark name board at the engine's end. [P ICU p1, not readable] Stencilled cylinder numbers 1 to 14, 150 high, on rail unit, doors and covers. [I]
16. **Paint.** Whole engine in ONE pale green: grey-green (about #a4c290 under warm hall light, ICU p1) or blue-green (about #85c9c8 columns, CCM; #cff3ed on lubricator motor, LUB p42). Pipes, brackets, motors, stanchions all in the same colour. Top rails and stair rails yellow; toe edge of upper gallery yellow or red. [P ICU p1; R CCM, CMD] Bedplate inside: pale grey-white (#bab6b3). [P BRO p75]
17. **What is never painted.** Exhaust receiver and turbocharger casing in bright sheet metal; hydraulic arches white or bare; fuel pipes bare steel; flywheel teeth, coupling flange and bolts bare steel. [P ICU p1, LUB p39; R CCM, BRO p88] Hot patches: straw to brown colour on bare steel near exhaust flanges, dull chalky paint beside them. [I]
18. **Cladding is sheet work.** Rolled strips about 900 to 1000 wide, seam at each joint, and the flat end made of pie-slice sheets meeting in the middle. [P ICU p1, LUB p39] Overlap 30, screws every 150. [I] Slight dents make the reflection wobble; a perfect mirror cylinder looks false. [P ICU p1]
19. **Light comes from inside the machine.** Tube lamps under each gallery flood the walls below; the shadows are between ribs, and the green looks far more vivid there (#0d925d) than up in the hall light. [P LUB p39, ICU p1] Tube lamps 1200 to 1300 long, one per cylinder or every second one. [I]
20. **Oil tells the truth.** Wet amber film on port edges, brown lacquer between rings, runs going straight down. [P LUB p46] Outside: a dark sheen below pump joints and door bottoms, clean above; polish on rail tops, stair nosings and door handles. Little rust. [I]

## 2. What is there, by subsystem

**Bedplate**
- Cross girders with bearing saddles, one between every pair of throws, pale grey sides, top edge flame-cut in a long shallow curve [P BRO p75]
- Milled top face with cutter bands and a row of bolt holes along each edge, pitch about 150 to 200 [P BRO p75]
- Round holes for the tie rods, two per girder, close beside the bearing cap, about 150 to 200, red primer in the bore [P BRO p75; purpose I]
- Bearing caps, white-painted curved top, 2 pairs of studs [P BRO p75]
- 8 rungs each side of every girder, 290 wide [D K98 p34]
- Outside ribs, one per bay, flaring to a foot; between them holding-down bolts about 65 dia, long, with a sleeve under the nut [D K98 p34; R CCM]
- Lifting lugs outside: triangular plate, one hole about 90 [D K98 p34; R CCM]
- Oil pan below: thin plate, about 2600 wide, 680 deep, sloping sides, and big round blanked flanges at the end [D K98 p34; R CCM]
- Oil main beside it with 12-bolt flanges [D K98 p34]

**A-frames and doors**
- Leaning outer wall; walls hold oval holes about 180 x 415 and 5+ rungs [D K98 p34]
- Fuel-side doors, one per cylinder, almost the full bay, rounded top corners, dogs or bolts all round: about 4 to 5 top and bottom, 8 to 9 each side [R CCM]
- Door about 1900 tall, two skins, held by wing-handled dogs at about 300 pitch [D K98 p34 scaled]
- Exhaust side: one large round cover per cylinder, about 60 % of the pitch across [R BRO p88]
- Relief valves on the exhaust side: a stack of thin flame-trap plates under a dished cap, about 700 across and 210 deep, two heights [D K98 p34 scaled]
- Hinges two per door, lifting handle bars, small round peephole [I]
- Lifting lugs bolted at column joints, plate about 60 thick, hole about 90 [D K98 p34]
- A row of studs along the bed-to-column joint, both sides, whole length [R CMD, CCM]
- Oil mist sampling pipe, one tee per bay, 20 dia [I]

**Crankshaft**
- 14 throws, each two thick webs with a dark gap between and a bright pin [P BRO p75]
- Pin bored through, hole about a third to 40 % of the pin [P BRO p75, D K98 p34]
- Webs with chamfered outer corners and swirl marks [P BRO p75]
- Journals shrunk into the webs: a fine dark ring line, and a scribed mark across the joint [I]
- Fillet undercut at pin edge, seen as a dark groove [P BRO p75]
- Flywheel with a toothed rim, fine teeth against the wheel size, upper half hidden by a painted guard [R CCM, CMD]
- Coupling flange with a ring of large bolts, about 16 to 24 [R CCM]
- Turning gear motor beside the wheel, valve and gauges next to it [R CMD; P LUB p39]
- Oil holes, plugs, thrust collar, tuning damper disc at the free end [I; damper space marked D K98 p115]

**Connecting rods, crossheads, guides**
- Rod shank round, about 360, with a long tapered flare to both ends [D K98 p34 scaled]
- Big-end cap: 2 bolts showing in section, nuts about 225 across, studs about 110 [D K98 p34 scaled]
- Crosshead pin with end cover plate and small bolts [D K98 p34]
- Guide shoes four per cylinder, white-metal faces, bolted strips with bolts at about 340 pitch [D K98 p34 scaled]
- Oil pipe to the crosshead with a bolted elbow, telescopic or swinging, about 140 dia [D K98 p34; two hinged links D LUB p39]
- Piston rod foot held by 4 studs with nuts [D K98 p34; count I]
- Guide rails machined bright on a painted column [I]
- Wire-locked small bolts, dowels, shims at the big-end joint 2 to 5 thick [I]

**Cylinder frame, liners, jackets**
- Frame joined cylinder to cylinder by a vertical row of bolts, pitch about 230, heads about 106 across [D K98 p34 scaled]
- Side covers and inspection openings on the fuel side, one per cylinder [P ICU p1; R CCM]
- Liner wall thick at the top, thinner below; outside cooled only in the upper part, jacket in two or three rings [D K98 p34]
- Scavenge ports: rounded slots, wide funnel chamfer on the outside, thin bridges, tool lines visible [P LUB p46]
- Eight lubricator quills round each liner, each a round flange with bolts and a pipe [D LUB p42 Fig 5]
- Lubricator pump row: motor about 300 dia with fins, a row of plungers, 20+ thin pipes curving over together [P LUB p42]
- Tie rod nuts on the frame top under tall tapered caps, about 200 wide x 330 high [D K98 p34 scaled]
- Drain pipe from under the frame, two flange pairs, to a main [D K98 p34]

**Pistons, rods, rings, stuffing boxes**
- Crown, 5 or so rings, short skirt; bright chrome ring faces with brown lands between [P LUB p46; D K98 p34]
- Crown top: soot-black centre, lighter rim [I]
- Underneath: ring of studs and nuts holding crown to rod [D K98 p34]
- Rod about 360, mirror-ground, with a central oil tube inside [D K98 p34]
- Stuffing box about 660 across, 300 high, a stack of rings with garter springs [D K98 p34 scaled; springs I]
- Its flange bolted from below, small bolts all round [D K98 p34]
- Cooling bores in the crown underside, sprayed by nozzles [I]
- Oil film on the rod below the box, dry above it [I]
- Ring gaps staggered, ring edges just rounded [I]

**Covers with studs and hydraulic nuts**
- Thick steel ring, flats on the sides, about 8 stud holes on the flange [P REC p3; R ICU p2]
- Underside bright, dished, with large valve hole and three injector holes with worn-looking pockets [P REC p3]
- Green paint on the flange only; joint faces bare with two machined rings [P REC p3]
- Ring of many small drilled cooling holes below the cover, 30 or more visible [R ICU p2; purpose I]
- Studs through the full cover, conical caps on top [D K98 p34]
- Three injectors with orange-brown clamps and bolts [R ICU p2]
- Starting-air valve, indicator cock with a handwheel, relief valve [R CCM article Fig 3 shows the cock; rest I]
- Water outlet elbow with flange and thermometer pocket [I]

**Exhaust valves and actuators**
- Cage with a curved gas duct leaving toward the receiver, duct about 610 outside [D K98 p34 scaled]
- Actuator: lower barrel about 530 dia, upper about 310, together about 940 tall [D K98 p34 scaled]
- Big eye bolt on the very top, outside about 180 [D K98 p34]
- Spindle: long bright stem, trumpet-shaped head, bolted-on spinner with angled vanes, grooves near the top [P REC p2]
- Valve seat ring, water-cooled [D K98 p34]
- Hydraulic arch joint: heavy round coupling with bolts at the actuator [D K98 p34; P ICU p1]
- Air spring pipe, sealing oil pipe, drain pipe: three small ones per valve [D K98 p34 shows small pipes; names I]
- Side cover on the cage with 4 to 6 bolts [D K98 p34]

**Injectors, high-pressure pipes, common rail, supply unit**
- Rail unit: a long box with a row of flat panels, each with bolts, in two halves of 7 cylinders [P ICU p1, LUB p39; halves: read in a search extract of a Wärtsilä release, 12 Sept 2006, page not opened]
- Three fuel pipes per cylinder, together out of the box, spread to three injectors, each a hairpin at the top [R ICU p2]
- Fuel pipe about 50 to 70 over its sleeve, end blocks with four bolts [R ICU p2, scaled]
- Injection control unit: steel block, 3 cylinders with tie bolts at the back, 3 small electric valves in front, ribbed coupling to the rail [R ICU p2]
- Control boxes under or in front of the rail, cable glands below, three per box [D K98 p34]
- Supply unit at mid-length: slanted rows of fuel pumps on a cast gear casing, servo pumps low down beside [R CMD]
- Doubled supply lines from pumps to rail: two fuel, two servo oil, bending in parallel [R CMD]
- Accumulators, drain funnels, leak-off pipe about 20 dia [I]

**Turbochargers, air coolers, scavenge receiver**
- Drum-like silencer, compressor casing, box-shaped gas casing with a studded rectangular frame [R SLO]
- Gas inlet from above through a bellows with 3 to 5 folds [R SLO]
- Rectangular outlet flange, for a large frame about 2000 x 850, 28 bolts of 22 dia holes [T K98 p125, MAN TCA88]
- Compressor outlet elbow down into the cooler [R SLO; D K98 p115]
- Cooler as a deep box hanging through the galleries, water pipes with 16-bolt flanges on its end [R BRO p88; D K98 p34]
- Scavenge receiver about 2150 dia, dished ends, a manhole about 750 with 3 inner clamps [D K98 p34 scaled]
- Auxiliary blower, about one per cooler, motor horizontal with fan casing [D K98 p115]
- Foot brackets, eye lugs, oil in and out pipes, speed sensor cable [R SLO for the first three; last I]

**Exhaust receiver with cladding**
- Drum about 2450 over cladding [D K98 p34 scaled], split mid-length with a dark flange gap and a bellows [R SLO]
- One branch per cylinder at 45 deg, bellows about 770 dia, double flanges [D K98 p34 scaled]
- Eye bolts along the top, about one per 1500 to 2000, and larger lugs [R SLO, BRO p88]
- Seams and pie-slice ends [P ICU p1]
- Round blank flange on the end with a ring of bolts [R BRO p88]
- Saddle supports on tall columns, some flexible [R SLO, CMD; D K98 p34]
- White lagging blankets wrapped and tied at bends, stained [P ICU p1]
- Narrow clamps on small branches, gauges with long capillaries [I]

**Galleries**
- Floor plate 6 thick, toe edge 70 high, handrail top at 1000, mid rail at half height, stanchion bolted through the edge with a nut below [D K98 p117, printed]
- Three levels on the fuel side, wider at the top; upper about 4550 from the centreline, lower about 3750 [D K98 p117; D LUB p39; layout governs]
- Beams under the floor: one bracket per cylinder, depth about 180 to 250, diagonal strut below [D K98 p34 scaled; P ICU p1]
- Stanchions every 1000 to 1500, slim against the pipe rails [R CCM, scaled on the man]
- Stairs steep, about 60 to 70 deg, treads about 250 apart, rails both sides, 2 to 4 flights showing [P ICU p1; D K98 p34]
- Six holes for spare pistons in the upper floor [D K98 p117]
- Pipes slung under the outer edge: 4 to 5 in a row, flange joints, a spring-loaded valve [D K98 p34]
- Extinguisher, signs, a cable tray 200 wide under the edge, lamps every bay [a small red object at the stair head P ICU p1; rest I]
- Open grating near the exhaust, chequer plate elsewhere [I; dark flat floors seen R BRO p88]

**Pipework, valves, gauges, wiring**
- Large mains under the upper gallery run the full engine length, about 300 to 500 dia, blank flange at the end [P ICU p1; R CCM]
- Drop pipes in pairs with several flanges each [D LUB p39]
- Valve: body, bonnet, wheel 150 to 300 dia, rising spindle; wheels red or black [I]
- Butterfly valve with a box actuator on top [R SLO]
- Gauge board, 6 to 10 dials 100 dia, copper pipes looping behind [I]
- Cables: black, in bundles of 5 to 10, sagging a little between ties, into grey boxes from below [P LUB p42]
- Handrail tube is thick: 40 to 50 dia, bends radiused, joints welded and painted over [P LUB p42]
- Thin tubes 6 to 15 dia in copper or steel, never straight for more than 1000 [I]
- Coloured bands on pipes: brown oil, green water, blue air [I]; red pipes seen low down at the works [P ICU p1]

## 3. Five mistakes that make it a toy

1. **One smooth surface.** A clean box or cylinder larger than 600 with no seam, rib, bolt row, weld or fitting. Real walls are broken every 150 to 300 by something. [R CCM, SLO]
2. **Everything the same thickness and size.** The real thing runs from 6 tube to a 2450 drum in one glance. Handrails too fat and bolts too big are what make a model look small: rail 40 to 50, M20 nut 30 across. [P LUB p42, ICU p1; T K98]
3. **Pipes that start and stop nowhere.** No clamp, no flange, a bend like a paper fold, or one lonely pipe where ten should run together. [R CCM; P LUB p42]
4. **Too many colours, too shiny.** Colour-coded parts, chrome everywhere, clean plastic green. The real engine is one satin green, silver lagging, yellow rails, and bare steel only where it works. [P ICU p1, LUB p39] The bright colours in CMD and SLO are the maker's labels, not paint.
5. **Perfect repetition and hollow gaps.** Fourteen identical bays with sky showing between. Break it: mid-length gear and supply unit, control box on some bays only, a stair here, a hose there, labels all different; and fill the space behind with the next layer. [P ICU p1, LUB p39]
