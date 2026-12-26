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
