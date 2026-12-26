# Cycle model against outside data

Written by `node analysis/cycle/validate.mjs`; do not edit. What was fitted and what was held back: `holdout.md`.

**27 of 42 predictions fall inside the tolerance column.** The tolerances are ours, chosen as what an engineer would accept from a cycle model.

Not scored: 19 part-load rows for scavenge pressure, exhaust receiver pressure and turbocharger speed, because the turbine law was chosen after looking at such data; and the 12 exhaust temperatures of the trial sheet, which contradict its own turbocharger (`heat_balance.md`).

**Worst predictions first** (error over tolerance): air flow, RT-flex96C-B manual: 6.55 against 7.69 kg/kWh; BSFC at 25 %, 7K98MC shop trial: 179.2 against 186.4 g/kWh; exhaust before turbine at 25 %, 7K98MC shop trial: 633 against 577 K; crown 5 mm below the surface, Crown temperature: 286 against 400 degC; BSFC at 75 %, 7K98MC shop trial: 170.5 against 176.1 g/kWh; air flow, RTA96C manual: 6.63 against 7.38 kg/kWh; BSFC at 100 %, 7K98MC shop trial: 172.8 against 178 g/kWh; exhaust before turbine at 50 %, 7K98MC shop trial: 642 against 600 K.

## RT-flex96C, maker, R1

| quantity | unit | model | reference | error | tolerance | use | |
|---|---|--:|--:|--:|--:|---|---|
| BSFC | g/kWh | 171.8 | 171 | 0.8 (0.5 %) | 3 | prediction | hit |
| peak pressure | bar | 146.2 | 145 | 1.2 (0.8 %) | 3 | fitted | hit |

## RT-flex96C, maker, BSFC curve

| quantity | unit | model | reference | error | tolerance | use | |
|---|---|--:|--:|--:|--:|---|---|
| BSFC at 50 % | g/kWh | 170 | 167.5 | 2.5 (1.5 %) | 3 | prediction | hit |
| BSFC at 60 % | g/kWh | 168.6 | 165.8 | 2.8 (1.7 %) | 3 | prediction | hit |
| BSFC at 70 % | g/kWh | 167.7 | 165.2 | 2.6 (1.6 %) | 3 | prediction | hit |
| BSFC at 80 % | g/kWh | 167.9 | 165.4 | 2.5 (1.5 %) | 3 | prediction | hit |
| BSFC at 90 % | g/kWh | 169.6 | 166.8 | 2.8 (1.7 %) | 3 | prediction | hit |

## RTA/RT-flex96C, maker, rating corners

| quantity | unit | model | reference | error | tolerance | use | |
|---|---|--:|--:|--:|--:|---|---|
| BSFC at R2 | g/kWh | 165.6 | 163 | 2.6 (1.6 %) | 3 | prediction | hit |
| BSFC at R3 | g/kWh | 171.7 | 171 | 0.7 (0.4 %) | 3 | prediction | hit |
| BSFC at R4 | g/kWh | 166.5 | 164 | 2.5 (1.5 %) | 3 | prediction | hit |

## RTA96C trial sheet (specimen)

| quantity | unit | model | reference | error | tolerance | use | |
|---|---|--:|--:|--:|--:|---|---|
| peak pressure at 47 % | bar | 102.3 | 102.4 | -0.1 (-0.1 %) | 5 | input | hit |
| compression pressure at 47 % | bar | 56.3 | 55.7 | 0.6 (1.1 %) | 5 | prediction | hit |
| scavenge pressure at 47 % | bar abs | 1.73 | 1.87 | -0.14 (-7.6 %) | 0.15 | used: the turbine law was chosen on part-load data | hit |
| exhaust before turbine at 47 % | degC | 401 | 366 | 35 (9.5 %) | 25 | not scored: the sheet contradicts its own turbocharger | **miss** |
| exhaust after turbine at 47 % | degC | 346 | 304 | 43 (14 %) | 25 | not scored: the sheet contradicts its own turbocharger | **miss** |
| turbocharger speed at 47 % | 1/min | 6593 | 7124 | -531 (-7.5 %) | 400 | used: the turbine law was chosen on part-load data | **miss** |
| peak pressure at 56 % | bar | 112.5 | 112.5 | 0 (0 %) | 5 | input | hit |
| compression pressure at 56 % | bar | 66.1 | 66.7 | -0.6 (-1 %) | 5 | prediction | hit |
| scavenge pressure at 56 % | bar abs | 2.05 | 2.14 | -0.09 (-4.2 %) | 0.15 | used: the turbine law was chosen on part-load data | hit |
| exhaust before turbine at 56 % | degC | 388 | 364 | 24 (6.6 %) | 25 | not scored: the sheet contradicts its own turbocharger | hit |
| exhaust after turbine at 56 % | degC | 315 | 293 | 22 (7.4 %) | 25 | not scored: the sheet contradicts its own turbocharger | hit |
| turbocharger speed at 56 % | 1/min | 7598 | 8147 | -549 (-6.7 %) | 400 | used: the turbine law was chosen on part-load data | **miss** |
| BSFC at 56 % | g/kWh | 171.9 | 169.9 | 2 (1.2 %) | 3 | prediction | hit |
| peak pressure at 64 % | bar | 123.6 | 123.8 | -0.1 (-0.1 %) | 5 | input | hit |
| compression pressure at 64 % | bar | 75.2 | 76.7 | -1.5 (-1.9 %) | 5 | prediction | hit |
| scavenge pressure at 64 % | bar abs | 2.34 | 2.38 | -0.04 (-1.8 %) | 0.15 | used: the turbine law was chosen on part-load data | hit |
| exhaust before turbine at 64 % | degC | 382 | 374 | 8 (2.1 %) | 25 | not scored: the sheet contradicts its own turbocharger | hit |
| exhaust after turbine at 64 % | degC | 295 | 287 | 8 (2.7 %) | 25 | not scored: the sheet contradicts its own turbocharger | hit |
| turbocharger speed at 64 % | 1/min | 8316 | 8768 | -452 (-5.2 %) | 400 | used: the turbine law was chosen on part-load data | **miss** |
| BSFC at 64 % | g/kWh | 170.3 | 167.6 | 2.7 (1.6 %) | 3 | prediction | hit |
| peak pressure at 73 % | bar | 133.2 | 133.3 | -0.1 (-0.1 %) | 5 | input | hit |
| compression pressure at 73 % | bar | 86.4 | 88.9 | -2.6 (-2.9 %) | 5 | prediction | hit |
| scavenge pressure at 73 % | bar abs | 2.67 | 2.67 | 0.01 (0.2 %) | 0.15 | used: the turbine law was chosen on part-load data | hit |
| exhaust before turbine at 73 % | degC | 382 | 397 | -15 (-3.7 %) | 25 | not scored: the sheet contradicts its own turbocharger | hit |
| exhaust after turbine at 73 % | degC | 279 | 283 | -4 (-1.4 %) | 25 | not scored: the sheet contradicts its own turbocharger | hit |
| turbocharger speed at 73 % | 1/min | 9034 | 9263 | -229 (-2.5 %) | 400 | used: the turbine law was chosen on part-load data | hit |
| BSFC at 73 % | g/kWh | 169.3 | 167 | 2.3 (1.4 %) | 3 | prediction | hit |
| peak pressure at 83 % | bar | 135.3 | 135.4 | -0.1 (-0.1 %) | 5 | input | hit |
| compression pressure at 83 % | bar | 100.4 | 102.7 | -2.3 (-2.2 %) | 5 | prediction | hit |
| scavenge pressure at 83 % | bar abs | 3.08 | 3.02 | 0.06 (2.1 %) | 0.15 | used: the turbine law was chosen on part-load data | hit |
| exhaust before turbine at 83 % | degC | 393 | 424 | -32 (-7.5 %) | 25 | not scored: the sheet contradicts its own turbocharger | **miss** |
| exhaust after turbine at 83 % | degC | 272 | 286 | -15 (-5.1 %) | 25 | not scored: the sheet contradicts its own turbocharger | hit |
| turbocharger speed at 83 % | 1/min | 9803 | 9850 | -47 (-0.5 %) | 400 | used: the turbine law was chosen on part-load data | hit |
| BSFC at 83 % | g/kWh | 170.3 | 168.5 | 1.8 (1.1 %) | 3 | prediction | hit |
| peak pressure at 97 % | bar | 137.8 | 137.8 | 0 (0 %) | 5 | input | hit |
| compression pressure at 97 % | bar | 118.1 | 119.3 | -1.2 (-1 %) | 5 | fitted (ratio to receiver pressure) | hit |
| scavenge pressure at 97 % | bar abs | 3.57 | 3.52 | 0.05 (1.4 %) | 0.15 | input | hit |
| exhaust before turbine at 97 % | degC | 423 | 460 | -37 (-8.1 %) | 25 | not scored: the sheet contradicts its own turbocharger | **miss** |
| exhaust after turbine at 97 % | degC | 281 | 309 | -28 (-9.1 %) | 25 | not scored: the sheet contradicts its own turbocharger | **miss** |
| turbocharger speed at 97 % | 1/min | 10660 | 10828 | -168 (-1.6 %) | 400 | prediction | hit |
| BSFC at 97 % | g/kWh | 173.2 | 173 | 0.2 (0.1 %) | 3 | prediction | hit |

## RTA96C manual, tropical heat balance (listed maxima)

| quantity | unit | model | reference | error | tolerance | use | |
|---|---|--:|--:|--:|--:|---|---|
| air flow | kg/kWh | 6.63 | 7.38 | -0.74 (-10.1 %) | 0.4 | prediction | **miss** |
| exhaust after turbine | degC | 331 | 314 | 17 (5.3 %) | 25 | prediction | hit |
| charge-air cooler heat / power | % | 27.8 | 34.1 | -6.3 (-18.4 %) | 4 | prediction | **miss** |
| heat to walls and friction / power | % | 22.5 | 27.5 | -5 (-18.2 %) | 4 | prediction | **miss** |

## RT-flex96C-B manual, 14 cylinders, tropical (Table 7.1, listed maxima)

| quantity | unit | model | reference | error | tolerance | use | |
|---|---|--:|--:|--:|--:|---|---|
| air flow | kg/kWh | 6.55 | 7.69 | -1.14 (-14.8 %) | 0.4 | prediction | **miss** |
| exhaust after turbine | degC | 308 | 308 | 0 (0.1 %) | 25 | prediction | hit |

## RTA96C heat balance at reference conditions (brochure, search excerpt)

| quantity | unit | model | reference | error | tolerance | use | |
|---|---|--:|--:|--:|--:|---|---|
| shaft | % of fuel | 49.1 | 49.3 | -0.2 (-0.5 %) | 0.9 | same number as the BSFC above | hit |
| exhaust after turbine | % of fuel | 26.2 | 25.4 | 0.8 (3.1 %) | 1.5 | prediction | hit |
| charge-air cooler | % of fuel | 13.9 | 14.1 | -0.2 (-1.2 %) | 1.5 | prediction | hit |
| jacket water | % of fuel | 6.2 | 6.3 | -0.1 (-1.7 %) | 0.7 | used to choose the wall-heat law | hit |
| lubricating oil: friction and piston cooling | % of fuel | 4.4 | 4.3 | 0.1 (2.1 %) | 0.7 | fitted: sets the friction | hit |

## Jacket heat against load, MAN K98ME-C guide (section 6.04, propeller curve)

| quantity | unit | model | reference | error | tolerance | use | |
|---|---|--:|--:|--:|--:|---|---|
| jacket heat at 75 % load / at full load | - | 0.827 | 0.815 | 0.012 (1.5 %) | 0.05 | used to choose the wall-heat law | hit |
| jacket heat at 50 % load / at full load | - | 0.653 | 0.629 | 0.024 (3.9 %) | 0.05 | used to choose the wall-heat law | hit |
| jacket heat at 25 % load / at full load | - | 0.407 | 0.444 | -0.037 (-8.3 %) | 0.05 | prediction | hit |

## 7K98MC shop trial

| quantity | unit | model | reference | error | tolerance | use | |
|---|---|--:|--:|--:|--:|---|---|
| scavenge pressure at 100 % | bar abs | 3.68 | 3.62 | 0.05 (1.5 %) | 0.15 | input | hit |
| exhaust receiver pressure at 100 % | bar abs | 3.17 | 3.33 | -0.16 (-4.9 %) | 0.15 | used for turbocharger efficiency or flow area | **miss** |
| exhaust before turbine at 100 % | K | 693 | 664 | 29 (4.4 %) | 25 | prediction | **miss** |
| exhaust after turbine at 100 % | K | 546 | 509 | 37 (7.3 %) | 25 | used for turbocharger efficiency or flow area | **miss** |
| air after compressor at 100 % | K | 460 | 461 | -1 (-0.2 %) | 10 | used for turbocharger efficiency or flow area | hit |
| turbocharger speed at 100 % | 1/min | 10840 | 10914 | -74 (-0.7 %) | 400 | prediction | hit |
| peak pressure at 100 % | bar | 139.7 | 139.6 | 0.1 (0.1 %) | 5 | input | hit |
| compression pressure at 100 % | bar | 121.8 | 126.9 | -5.1 (-4 %) | 5 | input | **miss** |
| BSFC at 100 % | g/kWh | 172.8 | 178 | -5.2 (-2.9 %) | 3 | prediction | **miss** |
| scavenge pressure at 75 % | bar abs | 2.88 | 2.86 | 0.02 (0.7 %) | 0.15 | used: the turbine law was chosen on part-load data | hit |
| exhaust receiver pressure at 75 % | bar abs | 2.46 | 2.61 | -0.15 (-5.7 %) | 0.15 | used: the turbine law was chosen on part-load data | hit |
| exhaust before turbine at 75 % | K | 644 | 614 | 30 (4.8 %) | 25 | prediction | **miss** |
| exhaust after turbine at 75 % | K | 530 | 494 | 36 (7.4 %) | 25 | used for turbocharger efficiency or flow area | **miss** |
| air after compressor at 75 % | K | 421 | 425 | -4 (-0.9 %) | 10 | used for turbocharger efficiency or flow area | hit |
| turbocharger speed at 75 % | 1/min | 9441 | 9668 | -227 (-2.3 %) | 400 | used: the turbine law was chosen on part-load data | hit |
| peak pressure at 75 % | bar | 128.2 | 128.3 | -0.1 (-0.1 %) | 5 | input | hit |
| compression pressure at 75 % | bar | 93.4 | 99.7 | -6.3 (-6.3 %) | 5 | prediction | **miss** |
| BSFC at 75 % | g/kWh | 170.5 | 176.1 | -5.6 (-3.2 %) | 3 | prediction | **miss** |
| scavenge pressure at 50 % | bar abs | 2 | 2.04 | -0.04 (-1.7 %) | 0.15 | used: the turbine law was chosen on part-load data | hit |
| exhaust receiver pressure at 50 % | bar abs | 1.73 | 1.85 | -0.12 (-6.7 %) | 0.15 | used: the turbine law was chosen on part-load data | hit |
| exhaust before turbine at 50 % | K | 642 | 600 | 42 (7.1 %) | 25 | prediction | **miss** |
| exhaust after turbine at 50 % | K | 572 | 513 | 58 (11.4 %) | 25 | used for turbocharger efficiency or flow area | **miss** |
| air after compressor at 50 % | K | 375 | 384 | -9 (-2.3 %) | 10 | used for turbocharger efficiency or flow area | hit |
| turbocharger speed at 50 % | 1/min | 7463 | 7785 | -322 (-4.1 %) | 400 | used: the turbine law was chosen on part-load data | hit |
| peak pressure at 50 % | bar | 98.2 | 98.3 | -0.1 (-0.1 %) | 5 | input | hit |
| compression pressure at 50 % | bar | 64.6 | 72.1 | -7.5 (-10.4 %) | 5 | prediction | **miss** |
| BSFC at 50 % | g/kWh | 175 | 179.6 | -4.6 (-2.6 %) | 3 | prediction | **miss** |
| scavenge pressure at 25 % | bar abs | 1.29 | 1.32 | -0.03 (-2.3 %) | 0.15 | used: the turbine law was chosen on part-load data | hit |
| exhaust receiver pressure at 25 % | bar abs | 1.19 | 1.23 | -0.04 (-3.2 %) | 0.15 | used: the turbine law was chosen on part-load data | hit |
| exhaust before turbine at 25 % | K | 633 | 577 | 57 (9.8 %) | 25 | prediction | **miss** |
| exhaust after turbine at 25 % | K | 611 | 538 | 73 (13.5 %) | 25 | used for turbocharger efficiency or flow area | **miss** |
| air after compressor at 25 % | K | 323 | 324 | -2 (-0.5 %) | 10 | used for turbocharger efficiency or flow area | hit |
| turbocharger speed at 25 % | 1/min | 4219 | 4303 | -84 (-1.9 %) | 400 | used: the turbine law was chosen on part-load data | hit |
| peak pressure at 25 % | bar | 73.9 | 73.8 | 0.1 (0.1 %) | 5 | input | hit |
| compression pressure at 25 % | bar | 42.5 | 47.3 | -4.8 (-10.1 %) | 5 | prediction | hit |
| BSFC at 25 % | g/kWh | 179.2 | 186.4 | -7.2 (-3.9 %) | 3 | prediction | **miss** |

## Crown temperature, 50-bore research engine (DTU thesis, Heat Transfer in Large Two-Stroke Marine Diesel Engines, 3.1.3: "in the order of 400 C")

| quantity | unit | model | reference | error | tolerance | use | |
|---|---|--:|--:|--:|--:|---|---|
| crown 5 mm below the surface | degC | 286 | 400 | -114 (-28.6 %) | 50 | prediction | **miss** |

## Reading the misses

**Why the model burnt too much.** Term by term in `heat_balance.md`. Four causes, none of them the fuel curve itself:

1. **Wall heat grew too fast as load fell.** The old formula (Woschni, made for four-strokes) adds a gas speed proportional to the pressure rise by burning over the pressure
   at ignition. With injection advanced at part load that ratio triples. At half load the walls took 72 % of their full-load heat; a maker of the same class of engine
   prints 63 %. Hohenberg's formula with its textbook constant gives 64 %, and 6.1 % of the fuel into the jacket at full load against 6.3. Worth 3 g/kWh at half load, 1 at 75 %, nothing at full load.
2. **Friction was too high.** Friction and piston cooling both end in the oil. They came to 4.8 % of the fuel; the maker's balance gives 4.3. All three friction terms are now 0.8 of what they were
   (0.89 bar at full load, mechanical efficiency 95.4 %). Worth 2.4 g/kWh at full load.
3. **The exhaust valve closed at the same angle at every load.** The maker says the RT-flex closes it earlier as load falls. Direction published, size assumed: 0.5 to 0.8 g/kWh.
4. **Too much charge pressure at part load.** The split of the turbine's expansion had been chosen while the injection of the 7K98MC was wrongly early at part load. With that engine's
   measured peak pressures as input the split comes out at 0.75, not 0.5. This, not the compression itself, was most of the excess compression pressure on the trial sheet: 10 bar too much at 47 % load is now 3.

Going the other way, coolant to the air cooler is 29 C at the maker's reference conditions, not 25: +0.4 g/kWh.

- **What is left of the fuel miss: +0.8 at full load, +2.5 to +2.8 from 50 to 90 %, +2.5 at R2 and R4.** At full load it was twice as large while valve and ports in the model were larger than the drawn ones (`valve_opening.md`).
  Each of these is assumed and moves full load by about 1 g/kWh: exhaust opening 5 deg later (-1.0), more nozzle area, less stirring of old and new gas, more peak pressure. We have not chosen among them, because consumption would then be the only judge.
  **An indicator diagram of this engine at two loads, with valve lift and injection marked, would settle it.**
- **The same model is 5 to 6 g/kWh too low, and 7 at quarter load, against the only engine with a real shop trial**, another maker's 7K98MC (178 g/kWh at full load, corrected to reference conditions). The model lies between the
  catalogue of one maker and the test bed of another. Before, it was 1 to 2.5 low there with the measured peak pressures as input. So the changes that help the catalogue curve hurt this one by 2 to 3.5 g/kWh, and by 6 at quarter load. Both cannot be met at once.
- **The trial sheet's exhaust temperatures are not a measurement we can use.** The model is up to 37 K below them at high load and 35 above at 47 %. But the drop across the turbine printed there would need a compressor efficiency of 0.97 at 84 rpm and 0.75 at 96, or an engine room
  that goes from -15 to +62 C. It is a specimen form with room temperature, power and turbocharger left blank. Against the maker's own balance the exhaust carries 25.8 % of the fuel where 25.4 is printed;
  the RT-flex96C-B manual's 308 C and the RTA96C manual's 314 C at tropical conditions, and the 7K98MC's measured temperatures, are met within 25 K. A trial sheet with the room temperature filled in would settle it.
- **Peak pressure is a setting.** Where a trial printed it, it is now an input and timing follows. For the RT-flex itself we hold 145 bar down to 75 % load: an assumed rule, no part-load RT-flex pressures were found.
- **Heat to walls and friction is 5 points of power below the manual's table**, whose figures are maxima for sizing coolers, about a fifth above the maker's own balance.
- **The engine breathes too little, and we do not know why:** air flow 15 % below the RT-flex96C-B table, 10 % below the older manual's. Valve and ports now have the drawn openings. Of the 0.7 to 1.1 kg/kWh missing, a coefficient of 1 at the ports in place of 0.85 gives 0.2,
  1.2 at the valve in place of 0.90 gives 0.3, both together 0.5 to 0.6; opening the valve 15 degrees earlier 0.3 at the price of 4 g/kWh; the closing angle almost nothing. Both coefficients were set on the 7K98MC's pressures while the openings were too large. Nothing was changed to hide the miss.
  An outsider's heat balance (`validation/recount`) gives 131 kg/s at full load, we have 153, the maker prints 171 as a tropical design figure. Fed with our gas temperature (426 C before the turbine; he took 460 from the specimen sheet) and our losses
  (10.6 % of the fuel; he took the printed 13.5 %, a figure for sizing coolers), his sum gives 155 (`analysis/cycle/air.py`). So we found no slip in our sum: the inputs differ, and that does not show that ours are right.
  The printed figures are listed maxima for the yard, so some of the gap may be theirs. A measured air flow with both receiver pressures, on one engine, would settle it.

## Weak points

- **The crown is probably 50 to 100 K too cold, and its temperature does not tell us which wall-heat constant is right.** Surface 319 C at full
  load. Outside: 375 +/-20 as the maker's design value (brochure, search excerpt, page not opened), and about 400 C
  5 mm below the surface of another maker's 50-bore engine, against 282 C here. 
  A measured crown temperature together with the piston-oil heat of the same engine would settle both. Do not show the crown as a real temperature.
- **The exhaust valve hardly heats as load falls; a maker's letter shows that it does.** Missing was the seat. The valve
  gives its heat to the cooled seat while it is shut, and only gas pressure presses the two together (40 bar on average while shut at full load, 18 at a
  quarter). Contact between metals conducts almost in proportion to pressure, so at low load the way out narrows faster than
  the heat coming in. The law is a textbook one, from memory; a hand sum gives the contact half of the valve's resistance at full load, uncertain by a factor of three
  (`seat_contact_share`). Any share above about 0.15 turns the curve between 75 % load and the blower switch, so the direction is not a fit; the size is a guess.
  Valve, C: 457 at full load, 462 at 75 %, 458 at 50, 446 at 35, then with the blowers on 415 at 25 and 335 at 10. With the old wall-heat formula it rose to 532 at 35 %, but for a wrong reason: too much heat at part load.
  Against MAN's SL2013-573 p.2 (curves without a temperature scale):
  - matches: a little hotter from 100 to 75 % load; cooler with the blowers on, falling to 10 % load;
  - misses: the 8K90MC-C keeps heating from 90 down to 25 % load and the 10S90ME-C9.2 from 50 to 25 %; ours cools below 75 %.
- **Worn nozzles: the direction is the manual's, not ours.** Bigger holes alone shortened the injection and cooled that cylinder's exhaust by 8 K. The sister engine's manual (0820-1)
  lists worn nozzles where the exhaust gets hotter. The model now lets a fifth of the fuel leave fully worn holes as 0.2 mm drops that burn late (`worn_coarse_share`,
  `worn_drop_time`, both assumed): +11 to +12 K from full to quarter load. Peak pressure hardly moves down to half load, and falls below it; that is not a sign to rely on.
  Every fault against the manual's lists: `validation/cycle/signs.md`.
- **A stuck ring: the signs are right, their size is a guess.** Gas leaking past a stuck pack now leaves half of its heat above wall temperature in the
  ring belt and the liner (`ring_leak_heat`, assumed). With that the model gives the three signs the sister engine's manual lists (0840-1, read by the
  surveyor, `faults.md` F24): piston oil, jacket water and piston underside all hotter. Before, the liner came out colder. The size
  rests on that share and on a leak area nobody has measured for us. With one to three times our area and a quarter to three
  quarters of the heat left behind, one wholly stuck pack at full load gives +6 to +39 K under the piston, +5 to +46 K at the
  liner top and +9 to +81 % heat in the piston oil; the values in the file give +10 K, +11 K and +19 %. These are averages round the bore: the streak where the gas passes is much hotter. Rubbing heat
  from the burnt oil film is left out.
- Wall resistances and valve timing are assumed; friction hangs on one brochure figure for the oil heat.
- NOx rests on `flame_loss`, set to pass the 17 g/kWh limit over the test cycle (16.7 now); 0.01 more or less moves it by 2.7 g/kWh.
- Acid dew point: a flue-gas correlation used far outside its pressure range.
- Compressor surge line is assumed, so the surge margin shows direction, not distance.
- Below about 15 % load, and above 100 % with cut-out cylinders, treat results as indicative.
