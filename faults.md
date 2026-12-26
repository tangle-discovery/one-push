# Faults found by a hostile survey

**Most of these findings are about the older, coarser model that was replaced on 24 December; its files, such as those in `cad/`, are no longer in the repository. What is open now is in `NEXT.md`, what stays in `dense/LIMITS.md`.**

Survey of 24 Dec 2026 at commit 807dc70 to b185f01, by someone who built none of it. Nothing here was fixed by the surveyor.
Every number was run or worked by hand on that day. Where an owner changed something during the survey, a **Retest** says what I found after commits 84b128f and 85a0d3f; the text above it describes the state I attacked. "Page" is `page/src`; "model" is `model/`.
Severity: **breaks a claim** (something we say is false), **misleads** (true-looking, but a reader draws the wrong conclusion), **cosmetic**.

F18 to F24 come from a second survey the same day, at commits 8b6e872 to 266209b. F25 onwards come from a third, from commit 4c0e1bb; see the end.

## Faults and their status

| id | severity | file | owner | status |
|---|---|---|---|---|
| F1 crosshead pin on the page | breaks a claim | page/src/physics.js, model/dynamics.js | lead, dynamics | closed on the page (second survey); the silent fallback for a bare pressure trace remains |
| F2 the missing cylinder does not shake the engine | breaks a claim | model/dynamics.js, params/dynamics.json | dynamics, lead | closed as F21; every frame and hull frequency is still assumed, and says so |
| F3 held-back data was used | breaks a claim | validation/cycle/holdout.md, results.md | cycle | closed, 85a0d3f |
| F4 crown far too cold | misleads | params/cycle.json (`R_crown`, `woschni_h`) | cycle | open, reduced in ab5eea2 and stated on the page |
| F5 exhaust valve trend is backwards at low load | breaks a claim | model/cycle.js, sources/knowledge.json | cycle, sources | open, reduced in 0fd0b77: the valve now heats from 449 C at full load to 519 at 26 %; one of the two published engines still disagrees near full load, stated |
| F6 lift speed error bar too small | misleads | knowledge.md, sources/knowledge.json, frontier.jsonl | sources, history | closed, d50e9d9 and 29ce79d |
| F7 two different engines in params | misleads | params/engine.json, model/dynamics.js | dynamics, sources | closed, ab5eea2 |
| F8 two liner temperatures and two acid answers | misleads | model/cycle.js, model/wear.js, analysis/edge | cycle, dynamics, edge | closed on dry or wet; two wall temperatures remain, stated |
| F9 the firing-order search, as shipped, can miss the answer | cosmetic | validation/torsion/infer_14.py | dynamics, sources | open, not retested |
| F10 one of the three firing-angle hold-outs is not a hold-out | misleads | validation/torsion/holdout_14.py, decisions.jsonl | dynamics, sources | closed, f8d66a1 |
| F11 K98 check runs with a stale nozzle | misleads | validation/cycle/k98mc_shop.json | cycle | closed, 85a0d3f |
| F12 NOx breaks the limit it was tuned to | misleads | params/cycle.json (`flame_loss`) | cycle | open, reduced in 85a0d3f |
| F13 a forbidden speed band that the model does not have | misleads | knowledge.md, sources/knowledge.json (`silent-twist`) | sources, dynamics | closed, 29ce79d |
| F14 water in the air saves fuel | misleads | model/cycle.js (`waterCarryover`) | cycle | open, reduced in 85a0d3f |
| F15 air flow jumps between 5 and 15 % load | misleads | model/cycle.js (blower) | cycle | open, flagged in 85a0d3f |
| F16 wrong units give a wrong diagnosis | cosmetic | model/cycle.js (`scaleEngine`) | cycle | closed, 85a0d3f |
| F17 the worst guide harmonic is left out of the text | cosmetic | validation/cycle/holdout.md | cycle | closed, 85a0d3f |
| F18 tie rods tightened too little | breaks a claim | tolerances/fits.py, cad/bom.py, cad/drawings.py | CAD | closed: one preload, 6.51 MN, from params/structure.json; tolerances/fits.py:54, cad/bom.py:42, cad/drawings.py:147 |
| F19 the page says the crosshead oil film is never renewed | breaks a claim | page/src/places.js | lead | closed: page/src/places.js, the crankcase line that begins "The iron no longer lifts it" |
| F20 the shrink-fit margin 1.78 is not a slip margin | misleads | tolerances/fits.py, analysis/structure/crank_fatigue.py | CAD, dynamics | closed as a contradiction: 1.62 (1.21 to 2.02) in tolerances/fits.md, validation/dynamics.md:55 and results.json. The joint itself is still below the class factor of 2, stated |
| F21 cylinder 1 out: numbers and silence | misleads | page/src/places.js, page/src/physics.js | lead, dynamics | closed: page/src/physics.js `thirteen()` runs the cycle on thirteen; places.js prints tonnes, not mm/s, and `gov` names the shaft limit |
| F22 sentences on the page that our own files contradict | breaks a claim | page/src/places.js, page/src/evidence.json, README.md | lead | closed: 90 % in both files (f09049a), 36-63 K in validation/cycle/results.md:138 |
| F23 a stranger gets stuck in four places | breaks a claim | README.md, page/src/proof.js, page/index.html | lead, CAD | closed: four paths committed; model/ copied out alone runs, and so do the pasted lines (page/src/proof.js), both tried; page/build/check.mjs:10 rebuilds and compares, but see F33 |
| F24 a stuck ring is hardly felt, and cools the liner | misleads | params/cycle.json (`ring_stuck_gap`), model/cycle.js | cycle | closed: model/cycle.js:192, all three of the manual's signs now point the right way; params/cycle.json calls the area a guess |
| F25 the crew is told to put back a cracked rod | breaks a claim | page/src/main.js, page/src/places.js (`walk`) | lead | closed (819797d): "Something has broken in cylinder 1"; the button now says the rod goes back and the piston stays out, and that a crew can only do it with a sound rod |
| F26 "and had no more trouble" | breaks a claim | frontier.jsonl (put-the-rod-back-1923), knowledge.md | history, lead | closed (0e451a3): the row, its page line and knowledge.md tell of the second broken frame |
| F27 the two acid corrections were never added together | breaks a claim | analysis/edge/result.md, README.md, page, knowledge.md, frontier.jsonl | edge, lead | closed (20853a0, a516a1e, 3a66c86): one run with every doubt; I recounted together.json: middle +95 %, less in 16 of 220, engine less in 103. README, page, drawer, row and knowledge.md say the same |
| F28 a worn nozzle shows the wrong sign | misleads | model/cycle.js (`nozzleWear`), page/src/places.js | cycle, lead | closed (1c994a8): exhaust +11 K at full load, +12 at half, peak pressure hardly moved; the page says that the share burning late is assumed |
| F29 five cylinders in 2004: the cracked rings are left out | misleads | frontier.jsonl (five-cylinders-2004) | history | closed (0e451a3): the cracked rings are in the claim and the page line |
| F30 the dribble was another kind of engine | misleads | frontier.jsonl (oil-dribble-1949), knowledge.md | history | closed (0e451a3): both kinds of engine are named in the row, the page line and knowledge.md |
| F31 "It hardly matters which cylinder" | misleads | analysis/edge2/result.md, README.md, page/src/evidence.json | edge, lead | closed (fcdbe5c, 4418de2, a516a1e). My own 80 ships agree: an end cylinder calmest in 35, one of the two ends worst in all 80, number 7 or 8 never |
| F32 small words | cosmetic | page/src/places.js | lead | closed (819797d): the page prints the percentage; "the control system" |
| F33 the page check fails on another Node | misleads | page/build/check.mjs, page/build/build.mjs | lead | closed (819797d): blobs compared after unpacking. A clean clone of ade0174 passes with the Node that used to fail; 6.95 million bytes |
| F34 the engine is started on the bearing that just ran hot | breaks a claim | page/src/places.js (`wait20`, `start`) | lead | closed (62a87df): "Renew the bearing and start her" |
| F35 cylinder 1 is at the wrong end | breaks a claim | page/src/main.js, page/src/places.js | lead | closed (62a87df): both places now say that the maker counts from the propeller and we from the other end |
| F36 the piston rod cannot pass the gland | breaks a claim | build.json, cad/erection.py | CAD | closed (352b240): piston and rod at step 14 through the bare hole, the gland after them in halves |
| F37 the engine's weight in the README | breaks a claim | README.md:53 | lead | closed (a0b6c41): 2 268 t in both |
| F38 "about 290" at every load | breaks a claim | page/src/places.js:93 | lead | closed (62a87df) |
| F39 whose engine the 19 hits are | misleads | README.md, page/src/proof.js | lead, cycle | closed: README and page say 12 of the 19 are on another maker's engine and none of 8 on this one |
| F40 the main-bearing clearance is published | misleads | tolerances/fits.py, frontier.jsonl (sudden-quiet-1931) | CAD, history | history closed (6d2daf0): 0.7 mm, 59 degrees in the sum, the row and the line. CAD closed (ff4754f): 0.7 mm in `fits.md`, which says that our shells are still bored for 0.59 |
| F41 "112 liners had worn oval" | breaks a claim | frontier.jsonl (wet-side-1950) | history | closed (6d2daf0): "112 liners had worn on average 30 per cent more across the ship than along it" |
| F42 58 of 128 parts are in no building step | misleads | build.json, cad/README.md | CAD | closed (352b240, 40cec09): all but the six hanging tools have a step |
| F43 small words, second list | cosmetic | page, README.md, parts.csv | lead, CAD | closed (40cec09 for the valve spindle's weight), see the end |

### F1. The page shows the pin lifting when our own model says it does not

`forces()` takes the under-piston pressure from `cycle.pScav`, and falls back without a word to the full-load `P.p_scav`, 3.6 bar.
`simulate()` never sets `pScav`; only the helper `analysis/torsion/load.mjs` does. The page calls `D.forces(Q, c)` and `D.engine(Q, healthy)`
without it, so at every part load it puts 3.6 bar under the piston.

By hand: the term is (bore area - rod area) x error = 0.616 m2, or 62 kN for each bar. At 68 rpm the receiver holds 1.5 to 1.8 bar, so the
error is about 110 to 130 kN, against a margin of a few tens of kN.

Running the page's own `solve()`, and the same sum with the right pressure:

| rpm | page, all four | page, one off | right pressure, all four | right pressure, one off |
|--:|--:|--:|--:|--:|
| 55 | about -106 kN | about -66 | +43 | +75 |
| 60 | -149 | -93 | -6 | +39 |
| 65 | -192 | -106 | -57 | +14 |
| 70 | -226 | -110 | -102 | -6 |

"Shut off a turbocharger" sets 30 % load, 68.3 rpm. The page then finds -110 kN and says "There. The pin lifts". The lesson is the opposite:
near that speed the lift is on the edge of vanishing. On the page it is still present at 15 % load. The sentence cites
`analysis/bearings/crosshead_lift.mjs`, which does it right and disagrees. Rod, guide and bearing forces at part load carry the same error.
The silent fallback is the trap: a stranger who follows the README will fall into it too.

**Retest.** The model now reads the pressure from `simulate()`, and the page's `solve()` agrees with the bearing script: at 68 rpm -87 kN with all four, -0.5 to 0 with one off.
Two things remain. The button lands exactly on the threshold, so the page can still say "There. The pin lifts" on a force of nearly nothing; at 20 % load the contrast is clean (-3 against +41 kN).
And a bare `{theta, p}` trace still falls back without a word.

### F2. Take one cylinder away and the gallery hardly notices

The page's promise is to feel the ship shake. The page says "One cylinder away, and the engine rocks", then prints the numbers.
At full load, cylinder 5 cut, governor holding power: **39.9 to 41.0 mm/s**, 3 % more. Cut 1, 7 or 14 and it *falls*, to 39.1, 37.8 and 36.1.
The deckhouse stays at 0.20 mm/s. Only at half load is there a small rise at the gallery (12.5 to between 12.9 and 15.3) and one on the bridge (0.22 to 0.51).

The healthy 39.9 mm/s is itself the problem. Our own band for a work space ends at 8 mm/s. Of it, 33.9 mm/s is order 8 at 13.6 Hz, sitting on
"engine X2" at 13.05 Hz, a mode whose place is three assumptions multiplied together (`engine_f_H_free`, `engine_f_X2_ratio`, `bracing_k`). Move them:
X2 ratio 1.6 / 2.6 / 3.0 gives 51.5 / 24.9 / 15.7; bracing halved or up by half gives 50.4 / 18.9 mm/s. No yard would brace an engine onto its own eighth order.
The forces are sound (see "Attacks that failed"). The cut cylinder does bring a new first-order rocking moment, about 1000 kNm at 1.7 Hz against 24 healthy.
It is drowned by an assumed resonance, and below 1 Hz-ish the weighting removes most of the rest. The honest sentence is about the moment, not the mm/s.

**Retest.** Four stays instead of 14, answers averaged over a band of frequencies, X2 moved to 3.5 times the H mode. Its author says that ratio was estimated after reading this finding, so it cannot count as support.
Weighted, governor on, full load: healthy 19.8 mm/s, still 2.5 times our own limit; fuel off 5, 24.4; off 1, 24.7; off 14, 17.0, so one cylinder still makes it *better*. Bridge unchanged at 0.22.
What does shake the ship is taking the piston and rod out: free force 15 to about 3000 kN, first-order moment 44 to 14 000 kNm (cylinder 5) or 34 000 (cylinder 1), bridge r.m.s. 0.28 to 3.4 or 7.1 mm/s.
The jump in force and moment is plain arithmetic and robust; the mm/s are assumptions. The page should say which of the two it shows, "no fuel" or "running gear out".

### F3. "Never used to choose a constant" is not what the log says

`holdout.md` holds back the trial sheet below 101 rpm, including scavenge pressure and turbocharger speed, and the 7K98MC at part load.
But:
- commit a98bc80, made three minutes after that promise, is titled "part load settled against the trial sheet";
- `decisions.jsonl` gives the reason for the two-stage turbine: "1.85 bar scavenge pressure against about 2.03 measured", at half load. The K98 value is 2.04;
- `making/moments.md`: the new turbine "fixed scavenge pressure and turbo speed at part load together";
- the efficiency shape is read from the K98 trial at part load.

Choosing the turbine law on part-load data is tuning, even though no "constant" moved. The scavenge-pressure and turbocharger-speed rows at part load
(16 rows, 13 of them hits) should not be called predictions. "39 of 69" also leaves out six peak-pressure misses as "not comparable" while
keeping the other rows from the same sheet. Without the 16, the score is 26 of 53.

What is left of the fuel curve: the model is 2.8 to 3.2 g/kWh high at all five loads, always the same sign, against a tolerance of 3. It reproduces
about two thirds of the published dip (3.9 of 5.8 g/kWh). Simply writing 171 everywhere gives an r.m.s. error of 5.0; the model gives 3.0. There is skill, but at 50 %
load almost none (3.1 against 3.5).

**Retest.** Closed. Nineteen rows are no longer scored (my 16 and three receiver pressures), the crown is scored as a miss, and the result is given as 23 of 51. "39 of 69" must not be quoted anywhere.

### F4. The crown is about 150 K too cold

Model, full load: mean crown surface 254 C. A maker's measurement in a 50-bore research engine, about 5 mm *below* the surface, cycle mean: "in the order of 400 C"
(thesis, Heat Transfer in Large Two-Stroke Marine Diesel Engines, DTU, section 3.1.3; already cached at `sources/raw/dyn/dtu.txt`).
A different bore, so not a proof, but the surface must be hotter still. `results.md` says crown temperature has no measurement behind it; there was one in the repository.
It fits the heat balance: walls plus friction take 18 to 19 % of power, the maker lists 26.7 % for 14 cylinders and 27.5 % for 12.
Do not explain all of that gap by "listed maxima". Summed by hand, the maker's 14-cylinder table overshoots the fuel by about 12 %; that covers a third or so of the gap.
`R_crown` went from 0.00036 to 0.0009 m2K/W between commits, still an "engineering estimate", so it is being used to steer the answer.
No glowing crown can be shown as computed until this is settled.

**Owner's answer, not checked by me.** The wall-heat constant was tuned down from the textbook 130 to 90 to reach 171 g/kWh. At 130 the crown warms by 56 K, the liner top reaches 241 C and
consumption rises by about 3 g/kWh. That moves four things the right way (crown, liner, heat balance, K98 fuel) at the price of one catalogue number with a +5 % tolerance. As a surveyor I would take it.

### F5. The exhaust valve cools when the maker says it heats

Model valve temperature: 408 C at 75 % load, 394 at 50 %, 349 at 25 %, 303 at 15 %. The maker's letter SL2013-573 p.2, which we cite in `valve-hot-when-slow`,
says of an 8K90MC-C without cut-out: "the temperature increases when the load decreases". The entry is marked `our_model: not tested`. It is now: **disagrees**.
The page would tell the visitor one thing and compute the other. (The same letter shows a fall below 25 % on another engine, with the blowers on.)

### F6. The lift speeds are good to more than "about five rpm either way"

The compression pressure that decides lift depends on the exhaust closing angle, which is assumed (258 deg). I moved it, refitting the compression ratio to the same
Pcomp/Pscav of 33.8 each time:

| closing, deg | all four: lifts above | one off: lifts above |
|--:|--:|--:|
| 250 | 63.9 rpm | never, up to 102 |
| 258 (ours) | 59.5 | 68.5 |
| 266 | 56.8 | 61.9 |
| 272 | 53.4 | 57.1 |

Our own JSON already says that 10 % less mass moves the second from 68 to "never". The direction is robust in all of these. The second number is not: say 57 rpm to never.
The model also over-compresses at part load (65.4 bar against 55.7 on the sheet at 79 rpm), which pushes its lift speeds up.

### F7. `engine.json` and `cycle.json` describe different engines

| | engine.json | cycle.json |
|---|--:|--:|
| compression ratio | 16.5 | 17.4 |
| exhaust closes | 262 | 258 |
| exhaust opens | 115 | 120 |

TEAM.md calls `engine.json` the one source. `dynamics.js` is loaded without `cycle.json`, both on the page and in `load.mjs`, so its `motored()` uses the left column.
A cylinder with its fuel cut then peaks at **108 bar in dynamics and 127 bar in the cycle model**, same engine, same load (60 against 71 at half load).
Effect on the cut-cylinder rocking moments: orders 1 to 5 are 4, 13, 18, 6 and 14 % too large. Passing the cycle model's own misfire trace removes it.
`cad/params.py`, `sources/crosshead_lift.py` and `standin.mjs` also read the left column.

**Retest.** `motored()` now takes the valve angles from the cycle: 122 bar against 127 for a cylinder with no fuel at full load, 68 / 71 at half. Good enough. The two sets of numbers in the parameter files remain.

### F8. Is the top of the liner dry or wet at full load? Both

The claim that part of the liner lies below the acid dew point at full load **stands** (see below). But the repository answers differently at the place that matters, the top ring:
- `cycle.js`: wall 200 C, dew point 228 C with 3 % SO3: 28 K *below*, wet;
- the study in `analysis/edge`: about 270 C falling along the stroke, 1.5 % SO3, peak dew point about 200 C: dry;
- `validation/edge/liner_temperature.json` carries 240 C at the top ring for this very engine (search excerpt).

The page paints acid from the first and quotes the second. `wear.js` takes the 200 C wall, so its "third corrosion at full load" is a calibration on a wall 40 to 70 K too cold.
The page should also carry the maker's opposite statement: a manual for this engine type is quoted as keeping the liner above the dew point throughout the stroke, with
mid-stroke insulation (search excerpt, page not opened). The Technology Review p.18 says the insulation was later dropped and lower liner temperatures allowed. That change is the story.

### F9. Run as shipped, the firing-order search can miss its own answer

`infer_14.py` stops after 50 s by default. With 45 s on a busy machine, two seeds of mine (4 and 11) ended at chi2 17442 and 795 and never saw the published 3.4. A reader would think we made it up.
With 390 s, two other seeds (21 and 22) both found chi2 3.4 and the same four orders, which the script says are one solution read forwards, backwards and mirrored; the next was 7255.
So I tried to break the inference and mostly confirmed it. Say how long to run it. One caution stays: every start is even slots plus a 3 degree fourth-order ripple, so a very different kind of unevenness was not searched.

### F10. The best-looking hold-out was in the fit

H4 (943 predicted, 934 in the table) is offered as held out. The fit includes F4V, which fixes the same quantity, the length of the fourth-order phase sum: 86 / 59.3 = 1.45.
H4 is that times our own fourth harmonic per cylinder. It tests the slider-crank, not the angles. H3 (37 / 36) and H5 (178 / 173) are real hold-outs. Say two, not three.

### F11. The K98 check uses a nozzle we no longer believe

`k98mc_shop.json` sets 26.5 mm2 "as RTA96C, scaled with fuel per cycle". The RTA96C is now 17 mm2, so the scaled value is about 19. The K98 therefore injects for 14 deg instead of 19.
Rerun at 19.2: consumption moves by about -1 g/kWh at part load (further from the shop test: 169.7 against 176.1 at 75 %), and peak pressure at 25 % load goes from 84.1 to 89.2 bar against 73.8 measured.

### F12. The engine would fail its certificate

`flame_loss` was set so that NOx lands near the Tier I limit of 17 g/kWh. Weighted over the propeller-law test cycle (0.2, 0.5, 0.15, 0.15; weights from memory), the model gives **18.1**.
It peaks near 20 at half and three-quarter load. With a scavenge fire at 25 % load it reports 73 g/kWh for that cylinder: not a number to show.

**Retest.** The weighted figure is now 15.3, by retuning `flame_loss` from 0.18 to 0.19. One hundredth moves it by 2.7 g/kWh: NOx is a fitted number, never a prediction. The fire still gives 71 g/kWh.

### F13. "A band of speed you must not linger in"

`knowledge.md` tells the visitor to climb through one, and `silent-twist` is placed at "speed passing through the barred range". Our torsion model finds none, from 20 to 110 rpm:
shaft stress peaks at 7 MPa healthy and 27 MPa with cylinder 5 cut, against limits of 34 MPa and more. Plausible for 14 cylinders on assumed shafting. But then this engine has no such band, and the text should say so.

### F14 to F17

- **F14.** (Retest: now 170.7, 1.1 g/kWh better than dry air. Still the suspicious sign.) `waterCarryover: 0.02` improves consumption from 171.8 to 167.4 g/kWh and lowers peak pressure 5 bar. A flooded air cooler as a 2.6 % fuel saving will be laughed at. I found no opened source for the true size; check the enthalpy of the incoming water.
- **F15.** Air is 8.7, 6.6 and 8.9 kg/kWh at 5, 10 and 15 % load, and the exhaust is hotter at 10 % than at 15 %. The README does warn below 15 %. The page slider should stop there or say it.
- **F16.** Bore given as 500 instead of 0.500 answers "turbocharger too inefficient". It is the first mistake a stranger will make, since `engine.json` is in millimetres.
- **F17.** `holdout.md` lists harmonic ratios for orders 6, 7, 8, 9, 11, 12, 14. Order 10 is missing, and it is the worst: 1.96 (`guide_harmonics.mjs`).

## Attacks that failed

- **Evenly spaced cranks.** Excluded by arithmetic. Fourteen even intervals give exactly zero fourth-order free force and H moment; the maker prints 86 kN and 934 kNm (table 5.1, p.5-2, opened; every row matches our file).
- **The uneven angles.** About 350 refined solutions from two long, independently seeded runs: one answer in its four readings, next best 795 against 3.4 over everything I ran (F9).
- **Moment table.** From our own cycle and angles: M4V 595 against 588, H4 982 / 934, X4 2139 / 2056, X7 691 / 665, torque variation 1409 / 1479. The one real miss is X3, 3639 / 4577, 20 % low.
- **Rod length 2900 mm.** Four engines in the table agree at 2905 to 2909.
- **Mean pressure and power.** 1.810 m3 x 1.70 /s x 18.6 bar = 5.72 MW.
- **Mechanical efficiency.** 94.3 % at full load, 92 % at half, 90 % at quarter. Nothing to object to for a crosshead engine, though it is assumed.
- **Energy balance of the model.** Closes to 1e-4 or better at every load and fault I ran, 5 to 115 %, up to ten cylinders cut. Nothing diverged.
- **Second code.** Agrees within 1 %. It shares the formulas, as its author says.
- **Shaft mode.** By hand, two inertias and one shaft: k = 8.1e7 Nm/rad, 147 per minute; the model says 139.5 with a flexible crank. Throw stiffness 3.64e9 against 3.70 to 3.78e9 Nm/rad in finite elements.
- **Bearing loads.** Crosshead 7.9 MN on 900 x 875 = 10 MPa; main 4.7 MN on 990 x 425 = 11 MPa. Ordinary, in my judgement. Bottom end 7.0 MN on 990 x 370 = 19 MPa: high, but the shell size is the maker's (K-14, opened).
- **Liner below the dew point at full load.** The formula has the right units (137 C for 10 % water and 10 ppm acid at 1 bar). Mid stroke the published 50-bore profile gives about 100 C at 1.1 m, 5 mm deep, and the dew point there is near 200 C. No plausible SO3 yield closes 100 K. True, except at the very top (F8).
- **Citations.** All 22 knowledge entries: every quotation, or for multi-column pages nearly all its words, is on the page cited. Also opened and correct: Technology Review pp. 5, 17, 18, 21, 23; RTA96C manual D-10 and K-14; RT-flex96C-B manual 5-2, 7-2, 11-2 and 18-3; *Motorship* Sept 1920 and July 1924. No false citation found.
- **As a stranger.** `node model/examples/own-two-stroke.mjs` ran at once, 8 s. Four other engines (30, 35, 60 and 95 cm bore) took five lines and gave 168 to 175 g/kWh at full load, all converged. This part is good.

## Second survey

Same surveyor, 24 Dec 2026, commits 8b6e872 to 266209b, cycle model as of ab5eea2. Nothing was fixed by me. No CAD was rebuilt.

### F18. With the preload we print, the engine opens at every firing

| | preload per rod | stress | stretch |
|---|--:|--:|--:|
| `analysis/structure/tierod.py`, `params/structure.json` | 6.51 MN | 400 MPa | 17.1 mm |
| `tolerances/fits.py`, `cad/bom.py`, tie-rod drawing sheet | 3.94 MN | 242 MPa | 10.3 mm |

Both are assumed, but they are not two opinions. `fits.py` divides the gas force by four, because four rods stand round a cylinder. Each is shared with the neighbour, so there are two per cylinder; the parts list says two.
By hand: 0.7238 m2 x 145.7 bar = 10.5 MN, or 5.24 MN a rod. With the frame taking its share the joint needs 0.944 x 5.24 = **4.94 MN (304 MPa)** to stay shut. 3.94 MN is 80 % of that.
The rod alone then carries the difference: (5.24 - 3.94) / 380 MN/m, so the columns lift about **3.4 mm at every firing**. `fits.md` names that very thing as the limit, and `structure.json` says anything under 304 MPa opens the joint.
Closes when: one preload in `params/`, read by the structure sum, the fits, the parts list and the drawing, with two rods per cylinder.

### F19. "The oil film is never renewed"

In the crankcase the page says "Once a turn it must lift off its bearing, so oil can run under", and with a turbocharger off, "It does not lift ... the oil film is never renewed".
For this engine that is false. Its maker's Technology Review (PDF page 14, opened) says a separate raised-pressure supply "provides hydrostatic lubrication which lifts the crosshead pin off the shell during every revolution".
`knowledge.md` says so too: "it pumps oil in hard enough to lift the pin on every turn". The cracked bearings were a rival's. The computed part is right: inertia alone no longer lifts the pin.
The gap is also not computed. "We draw the gap 25 times larger" scales 0.9 mm by the net force (`main.js`), so there is no true gap to enlarge.
Closes when: the line says the weight of the iron no longer lifts the pin, that a rival's engines cracked bearings that way, and that this maker pumps oil in against it; and the gap is called a drawing, not a size.

### F20. The shrink fit: 1.78 and 1.17

| | interference | hub | friction | slip torque | compared with | ratio |
|---|--:|--:|--:|--:|---|--:|
| `tolerances/fits.py` | 1.77 mm | 1934 mm | 0.15 | 13.3 MNm | **mean** torque 7.5 | 1.78 |
| `crank_fatigue.py` | 1.70 mm | 1660 mm | 0.20 | 15.0 MNm | **largest** torque 12.8 | 1.17 |

The gap is mostly the torque. Against the largest torque the first is **1.04**. Give the second the first's friction and it is **0.88: the crank turns in its web**. The kindest mix of both gives 1.39. So the margin is 0.9 to 1.4, and friction, which is assumed, decides it.
From memory the class rule asks for 2; I could not open it (two hosts blocked), so check before quoting. The web already stands at 313 to 319 MPa against 350 yield, so more interference is not a free cure.
`fits.md` does warn that the peak is higher, but prints 1.78 all the same. Closes when: one interference, hub, friction and torque, one ratio with its range, and the rule opened.

### F21. Cylinder 1 taken away

- **The bridge number.** At full load the page says 0.2 to 3.2 mm/s; the README says the size means nothing. I moved the three assumed ship frequencies together by 10 and 20 % each way: 3.2 becomes 4.2, 1.1, 7.4 and 6.7. At 75 % load, 1.0 to 6.5. It rises in every case. Print the free force and the rocking moment, or "several times more"; not millimetres.
- **The shaft.** The page lets you do this at 102 rpm and up to 106. Our torsion model puts the shaft at **1.20 times its continuous limit at 102 rpm** with cylinder 1 out, 1.35 at 106, over the limit from 100. The page is silent. `validation/dynamics.md` and `knowledge.md` say "from 102 rpm"; that is cylinder 5, not the one the page removes.
- **The gauges.** "The governor works the other thirteen harder", yet peak pressure, fuel and power on the page do not move, because `solve()` never tells the cycle model. By arithmetic each of the thirteen needs 7.7 % more work.

Closes when: the line drops the mm/s, names the shaft limit or slows the engine, and the cycle runs with one cylinder missing.

### F22. Sentences our own files contradict

| the visitor reads | our own file says |
|---|---|
| "The crosshead passes at up to 13 metres a second" | 14.6 m/s at full load (`solve().force.v`); by hand 13.35 x sqrt(1 + 0.431^2) = 14.5 |
| "two makers' curves turn upward" (valve, evidence drawer) | one maker, one letter, two engines; the second cools from 100 to 50 % first (`validation/cycle/results.md`) |
| worn nozzles: "More fuel goes in late" | injection ends 3.5 degrees *earlier* (20.5 against 24.0) and peak pressure rises 10 bar |
| "Two of our other guesses were wrong" | `analysis/edge/result.md` lists three misses (5, 7, 10), and "hot liner water is cheapest" as a fourth |
| README and button: "four storeys" in one stroke | the piston moves 2.5 m; the camera falls from 8.9 to 1.6 m, two and a half storeys |
| README: "slowed a thousand times" | a thousand near the top, 200 after 90 degrees, about 465 on average; the page itself shows the running figure |
| "Healthy steel does not glow in here" | our finite elements give 672 C at the valve face, a dull red in the dark; the maker's figure, seen as a search excerpt, is below 585 |
| README: the page "cannot quote something that has no source" | 11 of 17 hand-written spoken lines carry none, "cooling oil is thrown at its back" and "a nozzle is wearing out" among them |
| exhaust "40 to 60 C colder" (page), "40 to 65" (README) | 36 to 63 (`validation/cycle/results.json`) |
| alkaline oil cuts wear by 90 % (`frontier.jsonl`) | 85 % (`validation/dynamics.md`), same question |

### F23. As a stranger

I had read the repository before, so I am a poor stranger. Machine time 35 s: clone 1, rebuild 10, `check.sh` 9 (all passed), example engine 4, one place renamed and rebuilt 10. Elapsed, about a minute and a quarter.
A 620 x 2658 mm six-cylinder engine took one call and gave 171.5 g/kWh, 179 bar, converged from 25 to 100 % load. Where it went wrong:

1. "What is here" lists `drawings/`, `parts.csv`, `tolerances/` and `build.json`. **None is in the repository** at 266209b; they exist only, uncommitted, on the author's machine. The page's evidence drawer promises the drawings too.
2. "`model/` has no dependencies: copy the folder out." Copied out, its example stops: it reads `../params/engine.json`. Copy `params/` as well.
3. *Make it yours* "hands you the lines to paste ... in a file next to model/". Pasted, they stop at "scaleEngine is not defined": the import and `big` are missing.
4. "Needs Node 20 or later." With module detection off, as I understand early Node 20 to behave, the example fails on a named export. A one-line `package.json` in `model/` would cure it. I tested with the switch, not with an old Node.

Also: the committed `page/index.html` is not what its committed sources build (5 335 608 against 5 387 592 bytes; two rebuilds are identical; several film frames differ), and `check.sh` does not notice.

### F24. First signs of a stuck ring

- **Too faint.** `ring_stuck_gap` is 0.02 mm, 60 mm2 for a wholly stuck pack, an estimate. At 85 % load that gives +18 K under the piston, -1.4 bar compression, -1.6 bar peak. The page's setting (0.6, full load) shows only +10 K, under our own alarm step of 15 K. Three times the area gives +54 K and -4.1 bar; ten times, +168 K and -13 bar. The size of the sign is the assumption.
- **Wrong sign on the liner.** With more blow-by the model's liner top gets *colder* (-3 K at three times, -10 K at ten). A maker's manual for the smaller sister engine lists, for ring blow-by, jacket water *hotter*, piston cooling oil hotter and piston underside hotter (0840-1, PDF page 249, opened). We get one of the three.

Closes when: hot gas passing the rings heats the ring belt, and the area is called a guess where its effect is shown.

### Retests

- **F1.** The page's own `solve()` at 26 % load, 65 rpm: -57 kN with all four, +13 kN with one off. The contrast is clean. A bare `{theta, p}` trace still gets 3.6 bar silently.
- **F2.** Free force and moment now carry the story. Healthy gallery 19.6 mm/s is still 2.5 times our own limit of 8. The rest is F21.
- **F4.** Crown 310 C, liner top 241 C at full load. Our finite elements say 427 and 318. Stated on the page, in the README and in `validation/`.
- **F5.** 474 C at 75 % load, 466 at 50, 423 at 26, 317 at 10. Still backwards, and now said plainly.
- **F6.** 53 to 64 rpm, and 57 to never, in every file I read.
- **F7.** The two parameter files share no key. One engine: 17.4, closing 258, opening 120.
- **F8.** At full load the top band is 13 K above the dew point and the other 15 of 16 are below it; the edge study also has the top dry. Acid per kWh at quarter load is 2.19 or 1.73 times full load, by profile; "about twice" is fair.
- **F10.** Two hold-outs everywhere. **F13.** No band from 20 to 112 rpm with all cylinders, at most 0.23 of the limit, also with the shaft line at 60 or 100 m, or 850 or 1050 mm thick.
- **F12.** Weighted NOx 16.1 g/kWh; still a fit. **F14.** Water still saves 1.1 g/kWh. **F15.** Air 8.3, 6.2 and 6.7 kg/kWh at 12, 10 and 8 % load; the page slider starts at 10.

### What stood up the second time

- **Scavenge fire.** The model releases up to 1 MW, 1.5 kg of sludge a minute. By hand 0.7 MW into 12 kg/s of air is 58 K; the model says 64, with the cylinder's exhaust 94 K hotter. Same order of signs as the manual (0450-1). At 26 % load, +249 K and +289 K.
- **Burnt valve.** Compression -4.8 bar, peak -5.2 bar, exhaust +29 K: the right way round.
- **Edge study.** +70 % (49 to 103), -12 % (-23 to +4), +30 g/kWh: the page, `knowledge.md` and `frontier.jsonl` all quote it correctly, with the steeper profile's +106 % covered by "perhaps double". *Since then (24 December, 03:10) the study corrected itself: +110 to +125 % for each firing cylinder with the slope its own source measured. The page, README, knowledge and row now say "from half as much again to a little over double".*
- **Tie-rod sum in `analysis/structure`.** Reworked by hand: 144 mm shank, 5.24 MN a rod, margin 1.32.
- **Lines that survived.** A thousand tonnes (1 051); a third of a second (0.327 s); 19 to 31 degrees between firings; twenty-seven metres; walls about eighty degrees too hot for steam (55 to 93 K between the two dew points); five centimetres of iron at the top of the liner (42 mm to the nearest water in our solids, itself assumed).
- **`check.sh`** passes from a clean clone, and the score on the page is the score in the file.

## Third survey, words and sums

24 Dec 2026, 03:15 UTC, commit 4c0e1bb and the working tree beside it. Nothing fixed by me.

### F25. The crew is told to put back a cracked rod

The act begins "A connecting rod is cracked" and takes the rod out through the side. The next button is "Put the crosshead and rod back". That is the broken rod.
The manual the page cites draws the line exactly there (0540-1, PDF page 165, opened). Piston cracked, liner or piston rod damaged: the piston comes out, crosshead and connecting rod stay. "Defects on crosshead pin or on connecting rod": piston, crosshead and rod all come out.
Also, the crosshead was never away: the page has just said it hangs at the top. And the hung piston has to come out before anything walks; the page does not say so.
The sum behind the button is right: 5 524 kg x 1.25 m x (10.27 rad/s)^2 = 0.73 MN, 74 tonnes; the page finds 76 against 285, because the rest of the engine leaves 2.
Closes when: the story starts from a wrecked piston, or the button says a sound rod goes in and the piston comes out.
*03:31 UTC: the lead's working copy, not yet committed, now opens "Something has broken in cylinder 1". That answers the cracked rod. What becomes of the hanging piston is still not said.*

### F26. "And had no more trouble"

That was true in May 1923. The December letter, which our own row cites, says that No. 1 of the same engine was "also out of commission, the A frame having broken the same as No. 6", with the pipes and camshafts lifted two feet. The row's `how` tells it; the page line and `knowledge.md` stop at the happy end.
Closes when: both say that they ran on without further shaking trouble, and that later a second frame broke in the same way.

### F27. The acid corrections were never added together

I ran `evaluate()` again. The corrected figure is right as far as it goes: peak pressure in a firing cylinder rises from 100 to 118 bar, inside the range the thesis measured, and the powers 1.67 and 2.04 give +110 and +125 %. The thesis says what we say it says, about air as well (PDF pages 40 to 46, opened).
But `result.md` holds two corrections, and each was run alone. The steeper liner profile (weak point 5) gave +106 % at the old power. Both together:

| seven of fourteen out, 25 % load | each firing cylinder | whole engine |
|---|--:|--:|
| our profile, power 0.5 (first printed) | +70 % | -12 % |
| our profile, 1.67 to 2.04 (now printed) | +110 to +125 % | +8 to +16 % |
| **steep profile, 1.67 to 2.04** | **+152 to +168 %** | **+29 to +37 %** |

So "from half as much again to a little over double" is too narrow, and "the engine about as much as before" and "within about a fifth" do not hold at the top. The low end is +34 % if acid boils off again (weak point 4). The honest words: *from a third more to more than two and a half times as much; the engine as a whole, from somewhat less to a third more.*
The proposed ship test moves too: four out at 12 % load gives +95 % with both, not "up to 90".
README, page, evidence drawer, `knowledge.md` and the row all agree with each other, so one change of words fixes all five. The verdict, no cure, only gets stronger.

### F28. A worn nozzle shows the wrong sign

"The holes have grown. The fuel goes in too fast and the peak pressure climbs." Our model gives +10 bar and the cylinder's exhaust 8 K *cooler*. The manual (0820-1, PDF page 243, opened) lists "Injection nozzles worn" as a cause when the exhaust temperature of that cylinder *rises*, and trumpet-shaped holes as a cause of smoke.
The model only makes the holes bigger; it does not spoil the spray. A chief engineer looks at the exhaust thermometer first, and will see ours move the wrong way.
Closes when: wear also slows the mixing until the exhaust rises, or the line says that our sum counts only the size of the hole.

### F29. Five cylinders, 2004

The page: "The engine would not start on the other five." The same source goes on: next morning they found cracked piston rings in four of the cylinders. The row knows it; the visitor, who has just taken a cylinder out, is left to think that one missing cylinder did it. Our own sum says that only about 5 % of stopping positions are dead on six cylinders. Add the rings.

### F30. The dribble of 1949

The "continuous dribble" came from a test under conditions "closely simulating those in a four-stroke **trunk** engine running at 135 r.p.m." On the page before, the same man says that in crosshead engines "a timing effect can be obtained". We say the line beside a crosshead engine's liner and leave both out; so does `knowledge.md`. Name the kind of engine.

### F31. Which cylinder

The free force is right. By hand: (17 960 + 3 270) kg x 1.25 x (98 rpm)^2 = 2.80 MN; piston and rod alone, 0.73. So is the 0.29: with 80 ships of my own seed the middle is 0.29. So, within its luck, is the 54 in a hundred: 80 ships of mine give 60 in a hundred, and a draw of 300 is good to about 6 either way.
The answer is honest about resting on the ship: it gives the hull-mode count that turns the verdict over. Two sentences are not:
- **"It hardly matters which cylinder."** The 1.2 to 1 compares the middles of 300 ships. Inside *one* ship the worst cylinder shakes the bridge 1.6 times as much as the best in the middle case and 4.9 times in one ship of ten (my 80). `result.json` has it too: cylinder 1 against 8 runs from 0.72 to 2.63. It matters; nobody can say beforehand which.
- **"In every ship we drew the bridge moves about 0.3 times as much"** (README, evidence drawer). It was calmer in every ship, but not by 0.3 in every ship: the middle is 0.29, `result.json` gives 0.26 to 0.40 as the usual range, and the worst of my 80 ships was 0.67. And it could hardly have come out otherwise: the shove once a turn falls to 0.26 and the shove twice a turn to about 0.31 in all of them. That is arithmetic, not three hundred witnesses.

### F32. Small words

- "She has lost an eighth of her power": 71 180 of 80 080 kW is a loss of 11 %, a ninth.
- "more fuel than the pumps are allowed to give": on a common-rail engine the pumps do not measure the fuel. The control system limits it.

### F33. The page check fails on another Node

`page/build/check.mjs` rebuilds the page and compares the text. The solids and the engineer are stored gzipped, and gzip gives different bytes with a different zlib. Two copies of Node v22.24.0 on this machine, zlib 1.3.2 and 1.4: same sources, different page, "FAIL the page is what its sources build". Unpacked, the solids and the engineer are identical (md5 compared).
So a stranger with his own Node can be told that the page is false when it is true. Compare what is inside after unpacking, or say so in the message.
Apart from that, on a copy of the repository taken at 03:25 UTC the check failed honestly, with the right Node too: the page was 7.20 MB against its own limit of 7, and the film pictures in it were not the ones committed beside it. The lead was still building; at 03:29 the page on disk was 6.80 MB. Run it once more on a clean copy of the last commit.

### Rows opened again at the source text

*half-the-cylinders-1923*, *shaft-twisted-1912*, *warm-sea-knock-1917*, *keep-from-the-doors-1950*, *sulphur-acquitted*, *gap-not-felt-1930*: the page line stays inside the words. For *keep-from-the-doors* I read the whole page of the journal: it is the same engine both times, and a man was burned the first time. It was a power station on land; the line could say so.
*put-the-rod-back-1923*, *five-cylinders-2004*, *oil-dribble-1949*: see F26, F29, F30.

### Spoken lines that stood

14.6 m/s at the crosshead; two metres of push before the valve opens (2.08 by hand at 120 degrees); 1 051 tonnes; three storeys (the ride's eye goes from 8.9 m above the shaft to 0.15 m below it); 96 % speed and 90 % power, read from the maker's table itself (0580-1, PDF page 185, the row for 14 cylinders); the rod taken out with piston and crosshead hung (0580-1, procedure 4); the case-by-case sum asked for (procedures B, D and E).

## Third survey, the finished page and the solids

24 Dec 2026, 04:05 to 04:25 UTC, on a clean copy of commit ade0174. The false sentences went to the lead at once, and commit 62a87df answered most of them; I read its new words too. `./check.sh` on a clean clone of ade0174: seven of seven ok.

### F34. Started on the ruined bearing

"There is a bearing to renew, and nobody to bury." The next button was "Give her starting air".

### F35. Which end is cylinder 1

The picture of all fourteen says "The propeller is to the left" and has cylinder 1 at the right. This engine's own manual draws it the other way: main bearing 1 and cylinder 1 stand next to the flywheel (RT-flex96C-B Marine Installation Manual, Fig. 4.1, p.21-21, PDF page 295, opened). `params/engine.json` knew it: "real cylinder number = n_cyl + 1 - index".
The numbers in `result.json`, `parts.csv` and the drawings still count from the free end. That is allowed, as long as it is said.

### F36. The piston rod cannot pass the gland

`build.json` fits the stuffing box in step 13, "in place before the rod that has to pass through it", and lowers piston and rod "through the gland" in step 15. Both steps say "Follows from the model geometry: the part cannot pass otherwise".
From the same solids: the rod foot is 570 by 420 mm (`cad/parts/running.py`), the housing is bored 386 mm (`cad/parts/frame.py`, `stuffing_box`). The foot does not go through. It does go through the empty hole in the block floor, 682 mm, with 7 mm to spare at its corners.
So the gland goes round the rod first and comes down with it, or its two halves are closed round the rod afterwards. `parts.csv` has it right already: "comes up with the piston rod".

### F37. The weight

README: "Whole engine, dry, from the solids: 2 318 t". `analysis/clearance/masses.md` says 2 267 t, and `parts.csv` adds up to 2 267 t. Still a hit against 2 300, 1 % light instead of 1 % heavy. `check.sh` did not notice; the number is typed in.

### F38. "About 290" at every load

The line on the 1930 gap was meant to print the computed push, but it searched the row for words that are no longer there. So it said 290 tonnes at every load, one line after the page had said 285 at full load, 177 at half and 114 at a quarter.

### F39. Whose engine the 19 hits are

"19 of 51 predictions that were never tuned fall inside our tolerance." I sorted them by engine:

| | hits | of |
|---|--:|--:|
| 7K98MC, a rival's engine | 12 | 15 |
| RTA96C trial sheet, the camshaft sister | 3 | 23 |
| RTA96C manual, heat balance | 4 | 4 |
| this engine's own fuel curve and rating corners | **0** | **8** |
| crown of a small research engine | 0 | 1 |

A reader takes "19 of 51" for this engine. On its own published fuel, not one of eight. Say so in one sentence, in the README and in the drawer; it costs nothing, and the next surveyor will count.

### F40. The main-bearing clearance is published

`tolerances/fits.md` gives 0.59 mm, "assumed: 0.6 per mille of diameter; the service manual page would settle it". Table 4.1 of this engine's installation manual (the same page 21-21) prints bearing clearance **0.7 mm** for 8 to 14 cylinders of the RT-flex96C-B on a journal of 990. `params/engine.json` quotes it in the note to `main_bearing_support`.
It is the figure for the alignment sum, so it may be rounded, but it is the maker's. Our tolerance ends at 0.69. With 0.7 the shaft of *sudden-quiet-1931* must be 59 degrees hotter to grip, not 50.

### F41. "112 liners had worn oval"

My remark about four-strokes was answered with a new sentence: "In fourteen ships' engines, all four-strokes, 112 liners had worn oval". The source: 112 liners were *gauged*, and the average was 1.3 to 1. In the same paper the oil-cooled engines came out at 1.0 and below. "112 liners had worn, on average, more across the ship than along it" is true.

### F42. Parts with no step

`cad/README.md`: "every part, and the order it goes together". 58 of the 128 parts in `parts.csv` appear in no step of `build.json`. Most are small. These are not: supply unit casing 27 t, thrust block housing 24 t, driving-end wall 14 t, vibration damper 13 t, the end columns and girders, the drive bay.

### F43. Small words, second list

Closed in 62a87df and d9e2412: the title "the largest engine that ever turned a ship" (nothing in the repository supports "ever"); "1912 to 2026", with a first row of 1878; "6 to 20 bar", which is 8 to 20; the ring worn opposite its gap, shown only beside a *stuck* ring although the source's rings were all free; the journal's own reason for the bearing that goes quiet.
Open:
- "Five centimetres of iron with fire on one side and water on the other." On our sheet D02 the wall you stand before is 105 mm thick, and there is no water behind it. Only in the collar, higher up, does a cooling bore come within 42 mm of the fire.
- "The lower wall is wet even at full load." In our model all of it is, except the top 15 cm or so. "All but the top hand's breadth or two."
- `parts.csv`: valve spindle 234 kg. Sheet D06 and `masses.md`: 239, at 8.19 g/cm3. The parts list used 8.0.

### Is the acid paint honest?

Yes. It takes the wall and the dew point from the cycle model at 16 heights, and it paints nothing where the wall is the hotter. At full load the model has the top 13 K above the dew point and the rest 43 to 84 K below; at a quarter load all of it is below, by 57 to 99 K. The pattern of patches is drawn, and they close up as the wall gets colder. So a half-bare wall at mid height is still a wet wall in our sums; the sentence could say "the greener, the further below".

### Numbers worked by hand

| what | ours | by hand |
|---|--:|--:|
| tie-rod preload, 144 mm at 400 MPa | 6.51 MN | 6.51 |
| its stretch over 8 820 mm (D07) | 17.1 mm | 17.1 |
| firing force on each tie rod | 5.25 MN | 5.25 |
| cover-stud preload, 1.4 times 145 bar on 1.305 m, eight studs | 3.4 MN | 3.39 |
| shrink pressure, 1.77 mm on 990, ring formula, solid shaft | 134.5 MPa | 136 |
| slip torque at friction 0.2, 430 mm long | 17.9 MNm | 17.9 |
| web heating for 1 mm to spare | 233 K | 233 |
| ring gap, ring at 190 and liner at 70 C | 2.26 mm | 2.26 |
| connecting and piston rod squeezed at peak pressure | 3.09 mm | 3.10 |
| piston at the top edge of the ports, 147 degrees | 2 379 mm (D02: 2 343 + 36) | 2 379 |
| crosshead pin (D04) | 5 097 kg | about 5 060 |
| pin, webs and journal against the cylinder pitch (D05) | 1 680 mm | 380 + 2 x 430 + 440 |
| connecting rod from its parts | 7 338 kg | 7 338 |
| building time along the critical path | 1 280 h | 1 280 |

All stand. The CAD is the soundest part of the repository; what is wrong in it is the order, not the sizes.

### The README, as a stranger with five minutes

False: the weight (F37). Missing: that the 19 hits are mostly another maker's (F39); that `all.sh` fetches two packages from the net the first time; that `check.sh` needs Python 3 too.
Boring: the tables "What is here" and "How far to believe it" come before the best of what was found. The three things I would repeat at dinner are not in the README at all: a hot bearing that goes *quiet*, a crew that put an idle rod back to calm the ship, and an acid that eats a wall eighty degrees too hot for water. Put one of them in the first ten lines.
