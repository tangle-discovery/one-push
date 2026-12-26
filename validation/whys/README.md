# Do our reasons hold?

**Reading was not enough.** The rows on the smaller parts had been read three times by the one who wrote them, and three lots of twenty drawn by the same reader: 6 fell, then 5, then none. Then a reader who had built nothing drew sixty (seed 19181931) and held them against our own solids. 36 fell: 26 were false, 10 claimed too much (`lot_outside.md`). So up to seven in ten of all these rows may have had a fault. The third lot proved nothing: it looked only at the two sentences that had just been cut, not at how the part is made, how large it is and how many there are. The 36 are mended. The rows of that lot say "seen in our solids". The other plain rows were not held against the solids and still say "plain mechanics, read and judged, not tried"; expect faults in them. Work stopped there: what has no proof is to be cut from the page. These labels speak for the reason only, never for how a part is made.

Most sentences on the page that say WHY were written after the part had been drawn. A reason that comes afterwards can be false and still sound right. So each is tried in one of two ways: the named cause is taken out of our own model to see whether the effect goes with it, or the place is looked up in a source that was opened. Sounding right does not count.

What a test in the model can and cannot say: it speaks for our model, not for a real engine. Where the answer had been put in as an assumption, the text says so and a source decides.

The first 20: 3 wrong cause, 5 only partly, 2 not tested, 10 true.

How they were chosen: A: the eight questions that stand on the opening machine (sentences 1 to 11). B: the hints of the first controls touched, fuel lever and step by step (12 to 15). C: the first cards of the parts (16 to 20) by their share of the opening picture, wide and phone screen (validation/whys/rank.py).

Run again: `node validation/whys/first20.mjs` (ten seconds, writes `first20.json`), `python validation/whys/readme.py`. The share of each part in the opening picture: `python validation/whys/rank.py`. All reasons that changed because of this: `dense/know/WRONG.md`.

### 4. WRONG CAUSE: A shaft that spins drags oil in under itself. This one cannot. It stops twice in every turn, with N tonnes on it. So it gets its own oil.

Where: page/app/marks.js, question crosshead; also note crosshead_pin, "why". Named cause: the pin stops while the greatest load is on it.

It stops a quarter turn after the top and again a quarter turn before it, with 202 and 127 tonnes on it. The greatest load, 810 tonnes, comes 12 degrees after the top, when the pin swings at 98 percent of its greatest speed. What it lacks is speed: its surface then moves at 2.0 metres a second, the crankpin’s at 5.3. The maker gives it lifting oil and says what for.

Test: model: validation/whys/first20.mjs, "crosshead".
- RT-flex96C and RTA96C Technology Review, 2007, pdf p. 14: "lifts the crosshead pin off the shell during every revolution"
- Principles of Naval Engineering, 1970 (ERIC ED070580), pdf p. 118: "oil adhering to the surfaces of the journal is carried into the film"

Now, or proposed: It only rocks, twenty-five degrees each way. A spinning shaft drags oil in under itself, the better the faster it goes. When the hardest push comes, this pin moves less than half as fast as the crankpin.|So it gets its own oil, at higher pressure, which lifts the pin off its shell once in every turn. The maker calls that crucial.

Changed by: owner of marks.js; the note was changed here.

### 12. WRONG CAUSE: No fuel. She turns on by her own weight for a few seconds, then she stops.

Where: page/app/main.js line 41, hint at no fuel. Named cause: her weight.

Weight gives nothing over a whole turn: what goes down comes up again (0 joules). What carries her is motion: 83 megajoules in the turning parts, more than half of it in the propeller. With a tenth of that mass turning she would stop in 1.2 seconds instead of 12. That is for a ship that lies still. On a ship under way the water turns the propeller, and the manual warns of it.

Test: model: validation/whys/first20.mjs, "run_down".
- RT-flex50-D Operation Manual (a smaller sister engine), pdf p. 315: "the engine is ’dragged’ by the propeller"

Now, or proposed: No fuel. What is already turning, most of all the propeller, carries her on for some seconds, then she stops. On a moving ship the water would keep the propeller turning.

Changed by: owner of main.js; LIMITS.md: "about 17 seconds, which is our choice" may add "a rough sum gives 12 on a ship that lies still (validation/whys)".

### 13. WRONG CAUSE: She burns N grams more for every kilowatt hour now: the turbochargers starve.

Where: page/app/main.js line 42, hint under a third of the load. Named cause: too little air.

She does not lack air: at a quarter load there is 2.10 times what the fuel needs, the same as at full load. Better turbochargers win 0.9 grams, twice the air pressure 4.3. Friction does it: it hardly falls while the power falls, and takes 8.6 percent instead of 4.6. With friction at its full-load share she would burn 166.4 instead of 174.1, less than at full load. The friction terms are assumed in our model, so this is our model’s answer and not a measurement.

Test: model: validation/whys/first20.mjs, "starve".

Now, or proposed: She burns N grams more for every kilowatt hour now. By our model it is friction: it takes nearly as much as before, out of far less power.

Changed by: owner of main.js.

### 7. ONLY PARTLY: So the parts stay cool

Where: page/app/marks.js, question cooler, the guess "So the parts stay cool", which the page calls wrong. Named cause: (the page says: this is not the reason).

The guess is half right. Without the cooler the crown of the piston is 88 degrees hotter in our model and the valve 151. A visitor who picks it is told he is wrong. Our own note on the cooler says the crown stays cooler.

Test: model: validation/whys/first20.mjs, "cooler".

Now, or proposed: guess: ['So it makes less noise', 'So more of it fits in', 'So the fire is weaker'], and after "burn more fuel" add: " The parts gain too: without it the top of the piston would be nearly ninety degrees hotter, by our sum."

Changed by: owner of marks.js.

### 10. ONLY PARTLY: Four turns a minute, 98 instead of 102. The other thirteen work no harder than before.

Where: page/app/marks.js, question missing. Named cause: a propeller asks for less at lower speed.

True only because the page holds the fuel of the others. That is a choice put in, not a result. If the governor holds the speed instead, each of the others gets 9.9 percent more fuel. The 98 rests on the propeller law, also put in; the manual prints that law.

Test: model: validation/whys/first20.mjs, "missing_speed".
- RT-flex50-D Operation Manual (a smaller sister engine), pdf p. 51: "known as the propeller characteristic"

Now, or proposed: Four turns a minute, if each of the other thirteen keeps the fuel it had. Then they work no harder than before. Ask her for the old speed, and each has to burn a tenth more.

Changed by: owner of marks.js.

### 11. ONLY PARTLY: it was balanced by fourteen even pushes, and the gap twists it eight times as hard. Take a second one out, the one opposite, and by our sums it calms down again.

Where: page/app/marks.js, question missing; also the hint in main.js line 41. Named cause: the gap alone.

Two things. The figure belongs to another case: the page says "shut the fuel off" but reckons with piston and rod taken out (8.1 to 9.4 times). With only the fuel off it is 5.0 to 6.2 times, 6.2 for cylinder 6. And the gap needs a helper: it beats once a turn, 98 a minute, near the 139 at which this shaft likes to swing. With a shaft 1.6 times as thick the same gap makes 1.26 times, at 45 turns a minute 1.32 times. The one opposite does calm it: 2.0 times with 6 and 11 out.

Test: model: validation/whys/first20.mjs, "missing_twist" and "page_twist".

Now, or proposed: What changes is the shaft. Fourteen even pushes nearly cancel in it. One gap leaves a beat once in every turn, close to the pace at which this long shaft likes to swing, and it twists N times as hard. Take a second one out, the one opposite, and by our sums most of that goes away. (N must come from cutCylinders, not runningGearRemoved: in page/app/physics.js solve(), lines with b = D.engine(...) and lost.is, while the words say that only the fuel is off. Fallback word "eight" becomes "six".)

Changed by: owners of marks.js, main.js and physics.js.

### 16. ONLY PARTLY: It keeps the heat in the gas, because heat is what drives the turbocharger. It also keeps leaking oil from meeting hot steel.

Where: page/app/notes/upper.json, cladding (18 percent of the opening picture). Named cause: heat saved for the turbine.

Take the coat off and the bare shell gives off about 2 megawatts, by our assumed heat transfer. The gas would reach the turbine 6 degrees cooler and she would burn 0.3 grams more of 172. It is the engine room and the people that need the coat.

Test: model: validation/whys/first20.mjs, "coat".
- Wärtsilä Encyclopedia of Ship Technology, pdf p. 319: "exposed surfaces are to be insulated or shielded"
- NTSB, fire aboard Alliance St. Louis, DCA17FM005, web page: "fuel to spray directly onto the cylinder’s hot exhaust pipe and ignite"

Now, or proposed: It keeps the heat out of the engine room. Bare, this shell would give off about two megawatts, by our sum, and burn whoever touched it. And oil that leaks must never meet steel this hot.

Changed by: done here.

### 20. ONLY PARTLY: Without that choke, a quarter of a tonne of steel would hit the seat at full speed at every turn. A valve that lands softly can live for years.

Where: page/app/notes/lower.json, valve_actuator. Named cause: choked oil softens the landing.

A patent for such a valve describes the choke and the soft landing. That this maker does it the same way we have not read; his sister engine’s manual names springs as a damper for another case. The years are nobody’s figure and are cut.

Test: source opened.
- WO2006081829A1, large two-stroke with hydraulic exhaust valves, description: "out of the dampening chamber … lands gently on the valve seat"
- RT-flex50-D Operation Manual (a smaller sister engine), pdf p. 317: "disc springs 16 are provided as a damping element"

Now, or proposed: Without some brake the valve would slam into its seat at every turn. A patent for such valves uses this one: the oil has to squeeze out through a narrow gap, and the valve lands gently. That this maker did the same is our guess.

Changed by: done here.

### 17. NOT TESTED: That is on purpose. Heat goes up through it, oil does not make a puddle on it, and you can hear and smell what goes on below. | Where tools are used overhead the floor is ribbed plate instead.

Where: page/app/notes/upper.json, grating (17 percent of the opening picture). Named cause: what the designer wanted.

No page opened says why such floors are open, nor why some are closed. An encyclopedia only calls a grating a "light perforated platform". The reason is cut to what a floor with holes plainly does.

Test: no source found.
- Wärtsilä Encyclopedia of Ship Technology, pdf p. 283: "Light perforated platform or walkway built up of metal bars"

Now, or proposed: first: "Look down through it and you see the floors below. Warm air and dripping oil go through it too." why: "Some floors here are ribbed plate, which lets nothing fall through. Which floors are open and which are closed on a real one, we do not know."

Changed by: done here.

### 19. NOT TESTED: The bend is where the gas turns and cools a little. If the water keeps the iron too cold, acid from the sulphur settles there and eats it from inside.

Where: page/app/notes/lower.json, valve_cage, "fails". Named cause: cold iron in the bend.

No page we could open speaks of this part. Two that may are on hosts that refused us. The maker does warn of acid when the exhaust as a whole gets too cool.

Test: source for this part not found.
- Wärtsilä Technical Journal 02.2010, slow steaming, p. 53: "kept above 250ºC in order to reduce cold corrosion"

Now, or proposed: Run her very slowly for long, and the exhaust can get so cool that acid settles out of it and eats iron. The maker wants the gas behind the cylinders kept above 250 degrees.

Changed by: done here.

### 1. TRUE: Bolts pass that push on, and long steel rods carry it down past the shaft. Down there the piston’s push arrives too. The two meet inside the iron, so the ship’s floor hardly feels them.

Where: page/app/marks.js, question lid. Named cause: push on the lid and push on the piston cancel in the iron.

One cylinder alone does shake the floor, with 4 MN, and all of it comes from the moving iron: with weightless iron nothing is left. Fourteen together leave 0.11 MN of the 10.3. This is a sum of forces through rod and bearing; a sideways rocking stays and the sentence does not speak of it.

Test: model: validation/whys/first20.mjs, "lid".

### 2. TRUE: Oil. A push of it at 200 bar runs through the curved pipe and drives the valve down. Squeezed air under a small piston lifts it shut again. A computer picks the moment, and can change it from one turn to the next.

Where: page/app/marks.js, question valve. Named cause: oil opens, air shuts, a computer times.

All three stand in the maker’s papers.

Test: source opened.
- RT-flex96C and RTA96C Technology Review, 2007, pdf p. 8: "a servo oil rail at 200 bar pressure"
- RT-flex96C and RTA96C Technology Review, 2007, pdf p. 8: "full flexibility in timing for valve opening and closing"
- RT-flex50-D Operation Manual (a smaller sister engine), pdf p. 317: "is pressed upwards by the pressure in the air spring"

### 3. TRUE: Its own grip. The hole was bored a little too small, the crank was heated until it slipped over, and it has squeezed ever since. Two painted marks show if it ever slips.

Where: page/app/marks.js, question crank. Named cause: shrink fit.

The maker prints "shrunk". That heating and cooling make such a joint is a general description of shrink fits, not a page on this engine. The manual speaks of marks, not of paint.

Test: source opened.
- RT-flex96C and RTA96C Technology Review, 2007, pdf p. 14: "the journal pins then shrunk into the crank web"
- RT-flex50-D Operation Manual (a smaller sister engine), pdf p. 171: "If the marks are not in line, the crank has turned"
- Wikipedia, Shrink-fitting, first section: "After cooling, the tyre contracts, binding tightly in place"
- Wikipedia, Interference fit, first sentence: "held together by friction after the parts are pushed together"

### 5. TRUE: Nothing runs through a cold pipe. Carbon has blocked it, and the oil it should carry is lying under that piston. One spark past a worn ring can light it.

Where: page/app/marks.js, question cold. Named cause: blocked drain, oil collects, spark past the rings.

Every link stands in the manual of the sister engine.

Test: source opened.
- RT-flex50-D Operation Manual (a smaller sister engine), pdf p. 97: "the line must have been blocked by carbon deposits"
- RT-flex50-D Operation Manual (a smaller sister engine), pdf p. 127: "blocked drain pipes … will lead to an accumulation … major fire risk"
- RT-flex50-D Operation Manual (a smaller sister engine), pdf p. 127: "sparks which have bypassed the piston rings"

### 6. TRUE: Cold air takes less room. At 38 degrees half as much again fits into a cylinder, and with more air she can burn more fuel.

Where: page/app/marks.js, question cooler; also note charge_air_cooler, "why". Named cause: cooling makes the air dense.

With the cooler taken out of the model, at the same pressure and fuel, 3.45 kg stay in the cylinder instead of 5.01: 1.45 times. That denser air weighs more is built into any gas model; that the ports let in as much of it is what the run adds.

Test: model: validation/whys/first20.mjs, "cooler".
- Wärtsilä Encyclopedia of Ship Technology, pdf p. 22: "used to cool and, therefore, increase the specific density of air"

### 8. TRUE: The damp in the air turns to water in there, by the tonne, and has to be caught before it reaches the pistons.

Where: page/app/marks.js, question cooler. Named cause: water harms the oil film.

Two makers say it. The tonnes are the page’s own sum and were not repeated here.

Test: source opened.
- RT-flex96C and RTA96C Technology Review, 2007, pdf p. 19: "imperative for satisfactory piston-running behaviour"
- Service Letter SL2011-542, a rival maker, p. 1: "may damage the oil film between the piston rings and the cylinder liner"

### 9. TRUE: Wait, at least twenty minutes. An open door gives the mist air while the hot spot is still hot, and it can explode.

Where: page/app/marks.js, question door. Named cause: fresh air lights the mist.

The manual gives the time and the reason.

Test: source opened.
- RT-flex50-D Operation Manual (a smaller sister engine), pdf p. 131: "at least 20 minutes, to prevent ignition by access to fresh air"

### 14. TRUE: Half the power, and she still does 81 turns a minute. The last bit of speed is what costs.

Where: page/app/main.js line 42, hint at half load. Named cause: power grows with the cube of the speed.

Our model has this law put in, so it cannot test it. The maker prints it as an approximation, "sufficient for conventional vessels".

Test: source opened.
- RT-flex50-D Operation Manual (a smaller sister engine), pdf p. 51: "an approximate result, which is sufficient for conventional vessels"
- K98ME-C7 Project Guide, a rival maker, pdf p. 37: "P = c x n3 (propeller law)"

### 15. TRUE: Fuel goes in. Nothing lights it: the squeezed air is hot enough.

Where: page/app/main.js line 163, step by step. Named cause: heat of compression.

609 degrees in our model when the fuel comes, from 38 after the cooler. That fuel lights at such heat is put into the model; the source says it.

Test: model: validation/whys/first20.mjs, "ignition".
- Wärtsilä Encyclopedia of Ship Technology, pdf p. 180: "ignited by the heat of compressed air"

### 18. TRUE: A fine spray of hot fuel on a hot exhaust pipe is how engine rooms burn. So a leak must never reach the open air.

Where: page/app/notes/lower.json, hp_pipes. Named cause: fuel spray on hot exhaust.

It has happened, with this very cause. "Is how engine rooms burn" sounded like the only way; the sentence now names one fire.

Test: source opened.
- NTSB, fire aboard Alliance St. Louis, DCA17FM005, web page: "fuel spray onto the engine’s hot exhaust gas pipe manifold"
- K98ME-C7 Project Guide, a rival maker, pdf p. 175: "alarm in case of leakage in a high pressure pipe"

Now, or proposed: In 2017 fuel sprayed onto the hot exhaust pipe of a car carrier’s main engine, and the engine room burned. So a leak must never reach the open air. It runs down between the two walls to an alarm.

Changed by: done here.

## The notes on the parts

135 notes. How each reason is known stands beside it in the note (`why_kind`, `why_ref`). Tests in the model: `node validation/whys/notes.mjs`.

### The cause was wrong: 4

- bellows_blanket: encyclopedia, pdf p. 319: surfaces people may touch not above 71 degrees, or "insulated or shielded"
- cladding: validation/whys/first20.mjs "coat"; the oil: NTSB, fire aboard Alliance St. Louis
- crosshead_pin: validation/whys/first20.mjs "crosshead"; the lifting oil: Technology Review p. 14 (was: "A shaft that keeps turning drags oil in under itself. A bearing that only swings stops twice in every turn, and the oil can creep out. So the pin is 90 centimetres thick, and the shell under it runs its full width.")
- crank_gear: that a sister engine has a wheel in one piece: Technology Review p. 11 (was: "A long shaft twists a little under load, and the pumps should not feel it. From the middle of the engine it is only half a shaft to either end.")

### Said too much, or was not shown; now says less: 45

- exhaust_valve: validation/whys/notes.json "exhaust_valve": 9.1 bar below, 3.1 above; the angle at which it opens is assumed (was: "At the moment it has to open, the gas below still holds it shut with about 20 tonnes. That is why oil at 200 bar does the pushing.")
- injector: Technology Review p. 17 (three valves "symmetrically distributed", one exhaust valve in the centre) and p. 10 (injectors shut off at very low speed) (was: "The exhaust valve sits in the middle, so the fuel comes from three places round it. At dead slow some are switched off, so that those left still make a fine spray.")
- hp_pipes: NTSB, fire aboard Alliance St. Louis, DCA17FM005: "fuel spray onto the engine’s hot exhaust gas pipe manifold" (was: "A fine spray of hot fuel on a hot exhaust pipe is how engine rooms burn. So a leak must never reach the open air. It runs down between the two walls to an alarm.")
- fuel_rail: Technology Review p. 10: pressure "at the optimum level irrespective of engine speed" (was: "On an older engine a cam pressed the fuel, so a slow engine pressed it slowly and smoked. Here the pressure does not depend on speed, and the maker promises no smoke even at dead slow.")
- control_box: Technology Review p. 8: "separate microprocessor control units for each cylinder", overall control "by duplicated" units (was: "One box for each cylinder means one can die and thirteen carry on. The computers that watch over them all come in twos.")
- cover_stud: validation/whys/notes.json "long_bolts": plain stretching of steel; the pull of 250 MPa is ours (was: "It is long and slim on purpose. A short thick bolt hardly stretches, and would lose its grip if anything settled by a hair. A long one has some to spare.")
- starting_valve: validation/whys/notes.json "starting": rubbing alone takes about 180 kW at 15 turns a minute, the turning motor has 22; friction is assumed in our model (was: "An electric motor can turn her in port, one round in many minutes. To throw her up to firing speed takes far more, all at once. Air can be saved up in a bottle, and it is still there when the lights are out.")
- cylinder_relief: validation/whys/notes.json "water": 275 litres a second can leave, the piston pushes 4660 (was: "It cannot save an engine from a cylinder full of water; the hole is far too small. Take it as a warning that something came close.")
- indicator_cock: validation/whys/notes.json "water": 104 litres of room over the piston at the top (was: "Water does not squeeze. If more of it lies on the piston than fits into the space at the top, about 110 litres, the piston stops dead and the shaft behind it does not.")
- turbo_rotor: validation/whys/notes.json "turbo_rotor": 1.09 kg of air left in a cylinder instead of 5.01, in our model (was: "Without it the same engine would get less than a third of the air, and could burn less than a third of the fuel.")
- exhaust_receiver: validation/whys/notes.json "receivers": pressure swings by 0.04 bar, with a tenth of the room by 0.12, in our model (was: "A turbine likes an even push. One narrow pipe from each cylinder would hit the blades with blows.")
- valve_seat: validation/whys/notes.json "valve_seat": 466 degrees, 642 if the seat takes only a quarter of the heat; how well it takes heat is assumed (was: "A valve head has water nowhere near it. It cools best in the moments when it sits on this ring, so the ring is drilled for water close under the face.")
- air_spring: sister engine's manual, pdf p. 317: after the valve closes the air spring space "fills up again". That a steel spring would do worse: not tested (was: "A steel spring has a favourite rhythm and tires until it snaps. Air has neither trouble, and a little more is let in whenever some leaks away.")
- valve_actuator: patent WO2006081829A1, a rival’s valve of the same kind: "lands gently on the valve seat"; not read for this maker (was: "Without that choke, a quarter of a tonne of steel would hit the seat at full speed at every turn. A valve that lands softly can live for years.")
- bellows: validation/whys/notes.json "skins": bending goes with the third power of the thickness, holding pressure with the first; plain mechanics (was: "Three thin skins bend more easily than one thick one, and hold the same pressure. If the inner one cracks, the next still keeps the gas in.")
- cylinder_cover: Technology Review p. 17: bore cooling is used "to control their temperatures, as well as thermal strains and mechanical stresses" (was: "It is more than half a metre thick, for strength. But thick steel cracks from heat. So holes are drilled close behind the hot face, and water runs through them.")
- cooling_plug: Technology Review p. 17: "solid forged steel, bore-cooled cylinder cover"; cracks: Wärtsilä brochure on reconditioned parts, p. 3, "cracking from the cooling bores" (was: "You cannot cast a passage that fine so near the flame, but you can drill it. A drill has to come in from outside, and what it leaves open somebody has to plug.")
- hydraulic_nut: Wikipedia, Bolted joint: of the turning effort about half goes into friction under the nut and 40 percent into the thread (was: "Turn a big nut with a hammer and most of the work goes into rubbing. You never know how tight it is. Oil pressure you can read on a gauge.")
- flame_arrester: Wärtsilä Encyclopedia of Ship Technology, pdf p. 254: a matrix of metal that "can cool a deflagration flame" (was: "A flame lives on its own heat. Force it past enough cold metal and it goes out. The miner's lamp works the same way.")
- start_air_main: Marine Installation Manual p. F-57: twelve starts, ahead and astern in turn, without refilling. Why twelve: not said there (was: "They must be good for twelve starts, ahead and astern in turn, without a compressor running. A harbour does not wait while you pump.")
- water_outlet_valve: validation/whys/notes.json "acid": 50 degrees colder, and the top of the wall falls below the point where acid settles; lower down acid settles anyway, and then water too. Installation Manual part 1, pdf p. 89: kept warm "To prevent corrosive liner wear" (was: "Fuel has sulphur in it. On a cold wall it turns to acid and eats the iron. So the water keeps the walls warm, just far enough from boiling.")
- uptake: Wärtsilä Technical Journal 02.2010, p. 53: gas kept warm "in order to reduce cold corrosion" (was: "The gas still has more than 200 degrees here. A boiler up there makes steam from it. But cool it too far and sulphur turns to acid.")
- scavenge_receiver: validation/whys/notes.json "receivers": pressure swings by 0.006 bar, with a tenth of the room by 0.56, in our model (was: "It is this big so that one cylinder can take a gulp and the next one not notice.")
- water_separator: Service Letter SL2011-542, p. 1: water "may damage the oil film between the piston rings and the cylinder liner" (was: "The oil film on a cylinder wall is thinner than a hair. A spray of water washes it off, and then iron rubs on iron.")
- aux_blower: K98ME-C7 project guide, section 14.02, and Technology Review p. 18: blowers help at starting and slow running (was: "The piston does not suck air in, as in a car. Somebody must push it through the ports. Without the first push there is no first fire.")
- exhaust_grid: K98ME-C7 project guide, section 15.01: "protective grating" before the turbocharger; what it is to catch is our reading (was: "A bit of iron the size of a coin would strip that wheel in a moment. The grid lets the gas through and stops the iron.")
- grating: a floor with holes lets air and oil through; why it is open: no source found (was: "Where tools are used overhead the floor is ribbed plate instead, because a dropped spanner does not care who is standing underneath.")
- engine_stay: Installation Manual part 2, pdf p. 152: the stays can "adapt the deformations of the ship's hull" (was: "A loaded ship is not the same shape as an empty one. A stiff arm would crack, or crack the hull. This one slips a little and grips again.")
- steam_tracing: Installation Manual part 2, p. 17-13: alarms when the fuel is too thick or too thin; part 1, p. 10-2: heated to reach it (was: "The spray in the cylinder depends on one thing, how thick the fuel is. So the engine watches that, and calls if it gets too thick or too thin.")
- cooling_water_main: Installation Manual part 1, p. 8-10: only water without salts; treated against rust (was: "The same water goes round for months. It is made as pure as a chemist's, then a little something is added against rust. Tap water is for emergencies only, and afterwards the whole system is flushed.")
- crankpin: a thicker pin spreads the push; that this set the size is not known (was: "It is as thick as the shaft itself, 99 centimetres. The push is about 700 tonnes, and white metal can only bear so much on each square centimetre. The hole through the middle, 37 centimetres wide, saves about a tonne where it is least missed.")
- thrust_pad: Principles of Naval Engineering, 1970, pdf p. 101: a wedge-shaped film "is more readily formed and maintained than a flat film" (was: "A flat plate pressed on a flat collar squeezes its oil out and burns. A pad that can lean finds its own angle for every speed.")
- crankcase_door: many clamps press a long rubber evenly (was: "Many small clamps instead of a few big bolts: they can be thrown off by hand, and they pull the rubber down evenly all round.")
- piston_crown: Technology Review p. 17: bore cooling "to control their temperatures, as well as thermal strains and mechanical stresses" (was: "The hollows bored up from below bring the oil close behind the hot face. Thin steel with oil behind it stays cool and bends little. The thick ribs between the bores carry the pressure.")
- cylinder_liner: Service Letter SL2018-659, p. 2: "high number of open graphite lamellas" (was: "Cast iron is full of small flakes of graphite. Where the surface is slightly eaten the flakes stay open and hold oil. Rub them shut and there is nothing left to hold it.")
- water_jacket: validation/whys/notes.json "acid": in our model the wall is above the point where acid settles only at its top; Technology Review p. 18 on liner temperature and corrosion (was: "The top of the liner meets the full fire. Bored holes bring the water near the face while thick iron stands behind to hold the pressure. Lower down the gas has cooled, and a cold wall collects acid.")
- main_stud: validation/whys/notes.json "long_bolts"; Technology Review p. 14 calls them "elastic holding down studs" (was: "The stud is long and slim on purpose. It stretches like a hard spring, and goes on pulling when the parts beneath it settle a little. That is why the maker calls these studs elastic.")
- bearing_temp_probe: the bearing is out of sight and hearing (was: "A bearing that runs hot tells nobody. It is deep inside, and the noise around it is enormous. By the time you can smell it, the white metal may be on its way out.")
- deflection_button: Wärtsilä Encyclopedia of Ship Technology, pdf p. 154: measured by a dial between the webs. That a crank breaks from it: not tested (was: "If the bearings lie on a curve, the crank opens and closes a little as it turns. The gauge shows it. Bent to and fro like that at every turn, a wire breaks. So does a crank.")
- counterweight: Marine Installation Manual p. D-2: counterweights at the ends "reduce the first order mass moments" (was: "Fourteen cranks balance one another nearly, but not along the length: one end wants to go up while the other goes down. That bends the shaft and rocks the engine. Weights near the two ends calm it.")
- coupling_bolt: a rival prints that such a shaft comes in two parts from nine cylinders on (K98ME-C7 guide, section 1.06); why, he does not say (was: "The bedplate is made in two pieces for the same reason. A crane can lift the halves. The gear that drives the pumps sits here too, between the halves.")
- flywheel: validation/whys/notes.json "flywheel": a wheel eight times as heavy lowers the shaft's second own speed from 595 to 495 a minute (was: "A shaft with weights on it has a note of its own, like a string. A heavier wheel makes the note deeper. Then the beat of the pistons may hit it.")
- crosshead_oil_pipe: Marine Installation Manual pp. C-10 and F-19: 10 to 12 bar, pumps interlocked (was: "The crosshead gets its oil at twice the pressure of the other bearings, from a pump of its own. The maker ties the pumps together: the crosshead pump can never run alone.")
- cylinder_block: Technology Review p. 13: "individual cast-iron cylinder blocks, bolted together"; that it saves patterns is our reading (was: "One casting for the whole engine would be 25 metres long and 260 tonnes. This way the maker pours the same box again and again and builds engines of six cylinders or fourteen.")
- lube_oil_main: Marine Installation Manual pp. F-38 and F-39: flushed until neither metal nor dirt is found (was: "A welder leaves beads and scale in every new pipe. One of them in a bearing scores the shaft. It is cheaper to find it in a cloth bag.")

### Still not tested, and the page says so: 6

- vane_wheel: that the gas turns the valve is printed (K98ME-C7 project guide, section 1.06); why the maker wants it to turn, no page we opened says
- servo_pump: that these pumps give only what is asked for is usual; we read no drawing of them
- turbine_blade: that a wire is there and why: no page of the turbocharger's maker opened
- turbo_casing: that such a casing must hold a burst wheel: we did not open the rule
- quill: the number is printed (Marine Installation Manual p. K-6); why so many is our reading. Spreading oil round the wall: Wärtsilä Technical Journal 02.2010
- skirt: two bronze bands: Technology Review p. 17; how far they stand out and why bronze: ours

### Holds: 44

- hydraulic_arch: Technology Review p. 8: "full flexibility in timing for valve opening and closing"
- servo_rail: Technology Review p. 8: "full flexibility in timing"
- valve_cage: Wärtsilä Technical Journal 02.2010, p. 53: exhaust "kept above 250ºC in order to reduce cold corrosion"
- injection_unit: Technology Review p. 8: "integrated flow-out security". That it means one measure at most is our reading
- injector_leak: our sum: flow through a sharp-edged hole at 1000 bar for 22 of 360 degrees, about 0.2 litres in 24 minutes
- fuel_pump: Technology Review p. 8: "duplication in the supply pumps"
- charge_air_cooler: validation/whys/first20.mjs "cooler"
- condensate_box: K98ME-C7 project guide, section 14.05: a narrow hole "to prevent major losses of scavenge air"
- receiver_feet: our sum: length times warming times 13 millionths a degree; plain mechanics
- earth_lug: Installation Manual part 2, section 18.6: currents not led to earth can damage components and disturb instruments
- scavenge_drain: sister engine's manual, pdf pp. 97 and 127: blocked drains lead to a "major fire risk"
- slipper: Wikipedia, Crosshead: used "to eliminate sideways force on the piston"
- crank_web: grip: Technology Review p. 14, "shrunk into the crank web". That one piece would be too hard to forge: not found in a source
- witness_line: sister engine's manual, pdf p. 171: "If the marks are not in line, the crank has turned"
- tie_rod: validation/whys/first20.mjs "lid": the push on the lid and the push on the bearing cancel in the iron; how firmly: analysis/structure/tierod.py
- main_bearing: analysis/frontier/quiet_1931.mjs: 59 degrees fill a room of 0.7 mm, with a cool, stiff shell
- relief_valve: The Engineer, 2 May 1952: over fifty explosions, "slow rate of pressure drop below zero"
- piston_rings: analysis/frontier/ring_gap_1947.mjs: a ring that follows the wall opens its gap by 2 pi times the wear; geometry
- piston_rod: Journal of the American Society of Naval Engineers, August 1952: "no products of combustion can reach the lubricating oil"
- bearing_girder: Marine Installation Manual, 25.72.07.40: the load moves to bearing 1 as the ship is loaded
- bearing_oil: analysis/bearings/film.py: about 700 bar at the narrowest point; oil dragged into a wedge: Principles of Naval Engineering, 1970, pdf p. 118
- hold_down_bolt: validation/whys/notes.json "long_bolts": the longer the stud, the less pull it loses when something settles
- turning_pinion: Motorship, October 1926, p. 780: "interlocking device to prevent admission of starting air"
- slip_ring: Wärtsilä Encyclopedia of Ship Technology, pdf p. 557: the oil film insulates the propeller, and currents pit the bearings
- journal: Installation Manual part 2, pp. 20-16 and 20-27: not to be touched with bare hands. That a hand print starts rust is our reading
- detuner: Marine Installation Manual p. D-8: axial vibration causes "excessive stresses in the crankshaft if no countermeasures are taken"
- damper: Marine Installation Manual p. D-8: dampers reduce the stresses by absorbing part of the energy
- turning_gear_ring: Marine Engineering and Shipping Age, 1924, p. 669: "oscillate back and forth several times"
- crank_angle_pickup: our sum: 60 seconds over 102 turns over 360 degrees; doubled sensors: Technology Review p. 8
- thrust_shaft: Motorship, May 1919: friction "only about one twentieth of the ordinary multi-collar type"
- connecting_rod: analysis/frontier/rod_back_1923.mjs: 287 and 73 tonnes at 98 turns a minute
- bearing_shim: analysis/frontier/quiet_1931.mjs: 42 degrees for a room of 0.45 mm; that room is assumed
- bottom_end_stud: analysis/frontier/knock_1878.json: a pull of up to 225 kN for 38 thousandths of a second in each turn
- flow_sensor: analysis/frontier/cold_pipe.mjs: 19 degrees in the first minute, 300 after 6.8 minutes, the crown taken as one lump
- column: Marine Installation Manual pp. D-5 and D-6: sideways forces on the crosshead make the engine rock, stays reduce it
- oil_mist_detector: The Engineer, 2 May 1952, p. 597: one percent of the explosive strength looks like fog "with visibility about 30 to 40 yards"
- piston_jets: analysis/frontier/splash_1923.mjs: above about 22 turns a minute the oil is flung to and fro; Technology Review p. 17: "jet-shaker oil cooling"
- ring_grooves: analysis/frontier/wet_side_1950.json: 50 to 140 bar behind the top ring
- gland_drain: Marine Installation Manual p. F-60: led directly to the sludge tank
- antipolishing_ring: Technology Review p. 17: deposits can "damage the oil film on the liner and cause bore polishing"
- piston_underside_door: judging guide, version 5.0: first marks often on the lower rings; the manual on fires: pdf p. 128
- telltale: The Engineer, 11 September 1931: water past the first ring "is visible immediately at the tell-tale hole"
- extinguishing_nozzle: Marine Installation Manual p. H-98: steam may cause corrosion; 30 kg of carbon dioxide for a cylinder
- crosshead_oil_main: analysis/frontier/knock_1878.json: 7 thousandths of a second across an empty gap of 0.45 mm, 0.025 mm of movement in a full one; the gap is assumed

### Plain mechanics: read and judged, not tried: 36

- scavenge_flap: a light thing is quicker to start and to stop; the maker lists 2 mm of steel (Marine Installation Manual p. K-26)
- lead_seal: a broken seal shows that somebody turned the screw
- cover_number: a number on the part needs no counting; the counting order: Marine Installation Manual p. B-4
- tension_hose: it leads oil from one pump to eight jacks
- pump_cam: the pump may lift at any moment, because the rail stores; Technology Review p. 8: multi-lobe cams
- rail_panel: a door in front of the pipes
- turning_interlock: an interlock does what a tired man may forget; that there is one: Marine Installation Manual p. G-5
- silencer: the way for the air has to stay open
- turbo_bearing: a shaft on oil; our drawing of a common arrangement
- receiver_door: the door opens outward against the pressure, so all of it hangs on the dogs
- receiver_relief: a lid on a spring opens when the pressure rises; the cooling of a flame in plates: Wärtsilä Encyclopedia of Ship Technology, pdf p. 254
- exhaust_thermometer: one thermometer behind each cylinder shows which one differs
- cable_tie: a tied cable cannot rub; the story of the stop is a warning and no case we know
- transmitter: with the tube shut, the instrument can be taken off
- extinguisher: a hand extinguisher cannot reach behind a closed steel door; the pipes: Installation Manual part 2, section 18.8
- tool_board: an empty hook shows a missing spanner
- flow_arrow: an arrow shows which way it flows
- handrail: a bar to hold, a strip that stops what rolls
- glass_thermometer: it needs no current
- crosshead_shell: the push comes from above, so the lower shell carries it; softness of white metal: Wikipedia, Babbitt
- big_end: a whole ring cannot pass over the webs
- stuffing_box: a ring in pieces can close up as it wears
- main_bearing_cap: a cap already bolted hard could not follow the frame; the order of work: Installation Manual part 2, p. 20-73
- resin_chock: a liquid fills whatever gap is there; the work: Installation Manual part 2, pp. 18-58 and 18-59
- side_stopper: a bracket stops what slides; how it is fitted: Installation Manual part 2, p. 18-59
- drain_strainer: holes let oil through and keep big things back
- bearing_number: one bearing on each side of every crank, and one more end because the shaft is in two halves; the counting: Marine Installation Manual p. L-10
- oil_pan: water is heavier than oil and sinks
- lock_plate: a plate against a flat stops the nut from turning; that shaking loosens nuts: NASA Fastener Design Manual, 1990, pp. 10 to 12
- piston_oil_return: two pipes that do not touch cannot wear on each other
- guide_rail: a bolted plate can be changed
- guide_wire: a wire that pulls tight when a bolt turns back
- compression_shim: less plate, lower piston, more room; our plates
- oil_tube: the rod is the only link to the piston that never swings
- lubricator: one piston pushes all the small pumps
- filter: one rod moves both cocks

## The rows on the smaller parts

690 plain mechanics, read and judged, not tried, 75 source opened, 60 seen in our solids, 19 tested in the model, 2 written after the part was drawn, not tested. 824 rows were reworded; the old and the new words are in whys.json.

The rows called plain mechanics were read, not tried. To see how far that reading can be trusted, twenty were drawn by lot and attacked, three times (`lot.py`, `lot_look.py`, `lot3_look.py`, `count.py`):

- Lot 1 (seed 19011896): 6 of 20 fell. Frame 3 (the walls of a column are joined by more than their ribs), wiring 7 and 111 and fuel 11 (exaggerated), bedplate 15 (a purpose never tried), pipes 53 (a drain that is not in our solids). Many of the lines saying how a reason is known were also sorted wrongly. All these rows were then read a second time.
- Lot 2 (seed 25122026): 5 of 20 still fell, by a stricter rule. Cover 21 (there is a third thread for a hook), wiring 54, exhaust 53, turbo 45, frame 13 (a consequence, a place or a purpose nobody had tried). A third reading followed.
- Lot 3 (seed 1250): none of 20 fell by the same reader. An outside reader then found 36 of 60 at fault; this lot is worth nothing as a proof.

What was left after the third reading says in most rows only what would be missing if the piece were not there.

## The steps of taking her apart

All reasons in dense/order were read. 36 were looked up or found wanting: 4 wrong cause, 9 only partly, 18 not tested, 5 true. The new words for order.py, whole.py, together.py and lines.py are in, but the lists the page reads (order.json, unit.json) keep the old words until they are built again. All other reasons there say where a piece stands, what it joins or what comes next; they were read, not tried. The maker's pages opened are those of sister engines, not of this one.

- order.py, pin_out, wrong cause: our solids: the crosshead pin is 900 mm thick, the crankpin 992. It is not the largest journal; the lathe has no source. Proposed: "Outside, the whole pin can be looked over."
- lines.py, receiver_sections, wrong cause: not weighed; the scavenge receiver on the same side comes later and carries it. Proposed: "It stands on the scavenge receiver, which leaves after it."
- lines.py, rail_risers, wrong cause: our solids have two rising pipes for fuel and two for servo oil. Proposed: "It joins the supply unit to the rail."
- lines.py, receiver_doors, wrong cause: the scavenge receiver holds air, not exhaust gas, while the engine runs. Proposed: "Nobody knows what gas stands inside until it is measured."
- order.py, safe_gas, only partly: X92DF Maintenance Manual, printed p. 50: "no fire extinguisher gases can be automatically released". That it suffocates is not said there. Proposed: "The maker of a younger sister engine asks that this gas cannot come by itself while people are in the engine room."
- order.py, tie_check, only partly: X92DF Maintenance Manual, printed p. 68: "All main bearing clearances are only applicable when the tie rod studs are tight." Main bearings, not every bearing. Proposed: "The clearances of the main bearings hold only with tight tie rods, so this comes before any measuring."
- order.py, look_cover, only partly: now or not at all is too much. Proposed: "With the cover on the engine these faces cannot be seen."
- order.py, look_guides, only partly: plain. Proposed: "Once the bearings are open, these gaps can no longer be measured."
- order.py, look_piston, only partly: X92DF Maintenance Manual, printed p. 561, for the sister engine: under 10 mm the burn is ground smooth, over 10 mm the crown is built up again by welding. Proposed: "On a younger sister engine a burn of less than ten millimetres is ground smooth and a deeper one is welded up; the limit of this engine we have not seen."
- order.py, shoe_1, only partly: renewed on the bench: not shown. Proposed: "Its sliding faces can be looked over on the bench."
- order.py, rod_out, only partly: one way was found with the crank turning (dense/rodway.json); that it is the only one was not shown. Proposed: "This is the way we found: the turning crank carries the foot of the rod past the shaft."
- lines.py, bracing, only partly: Marine Installation Manual part 1, section 5.3.1, pdf p. 56: the stays reduce "transmitted vibration and lateral rocking". Proposed: "The engine stands on its own bolts; the stays are there against vibration and rocking."
- whole.py, charger_cartridge, only partly: ours; never is too much. Proposed: "Rotor and bearing casing leave as one piece."
- order.py, safe_oil, not tested: ours; no source opened for gas from hot oil. Proposed: "People have to stand on that floor."
- order.py, cables, not tested: that they would tear is a guess. Proposed: "They cross from the cover, which leaves, to the platform, which stays."
- order.py, injectors, not tested: nothing shows that they break. Proposed: "Their tips stand out below the cover, and the cover is set down on that side."
- order.py, joint_ring, not tested: ours; no page opened that says so. Proposed: "It lies loose on the liner now that the cover is off."
- order.py, look_edge, not tested: X92DF Maintenance Manual, printed p. 533 asks for this look at this moment, but gives no reason. Proposed: "The maker of a younger sister engine asks for this look before the piston is drawn; he gives no reason."
- order.py, look_gland, not tested: X92DF Maintenance Manual, printed p. 281 says only to compare the wear with the limits and to replace worn parts. Proposed: "Worn parts of the gland can be changed now."
- order.py, quills, not tested: that they would be sheared off is a guess. Proposed: "They go through the support ring into the liner, which leaves."
- lines.py, mist_tubes, not tested: a guess. Proposed: "They are thin and can be bent."
- lines.py, sensors, not tested: a guess. Proposed: "They are small and can be broken."
- lines.py, alarm_sensors, not tested: a guess. Proposed: "They are small and stick out of the pipes."
- lines.py, oil_store_, not tested: heaviest: not weighed. Proposed: "They stand loose on the platform that goes next."
- lines.py, cover_studs, not tested: a guess. Proposed: "They stand up out of the block, which is lifted later."
- lines.py, receiver_walkway, not tested: a guess. Proposed: "It lies in the section that is lifted later."
- lines.py, lubricators, not tested: a guess. Proposed: "It hangs on the side of the block, which is lifted later."
- lines.py, cap_shackles, not tested: a guess. Proposed: "They hang loose under the column that is lifted."
- lines.py, pickups, not tested: set by hundredths: no source. Proposed: "They sit close to parts that are moved next."
- lines.py, gears, not tested: no source that the pumps of a common rail need a fixed timing to the crank. Proposed: "Mark two teeth that mesh before the first is moved, so that they can be put back as they were."
- together.py, run_in, not tested: no source that a warm bearing shows in the first minutes; the waiting time: RT-flex50-D Operation Manual, 0460-1, pdf p. 131. Proposed: "After this short run the bearings can be felt by hand."
- order.py, safe_stop, true: RT-flex50-D Operation Manual, 0460-1, pdf p. 131: "at least 20 minutes, to prevent ignition by access to fresh air". The manual says it for a stop because running gear is suspected of overheating; that we wait after every stop is our own, stricter rule
- order.py, safe_gear, true: X92DF Maintenance Manual, printed p. 87: "Water current (for instance if the ship is tugged) can cause the propeller shaft to turn"
- order.py, safe_air, true: X92DF Maintenance Manual, printed p. 204: "Poisonous gas can stay in the cylinder liner. There is a risk of suffocation."
- order.py, door_fuel_low, true: RT-flex50-D Operation Manual, 0460-1, pdf p. 131, the 20 minutes, there for suspected overheating, here after every stop; the rest is plain
- lines.py, crankcase_doors, true: RT-flex50-D Operation Manual, 0460-1, pdf p. 131, there for suspected overheating, here after every hot stop
