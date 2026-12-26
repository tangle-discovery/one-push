# What was held back, written before tuning

Written after the second version of `model/cycle.js` ran and before its constants were fixed. All the data below had
already been seen by the person tuning, so this is a promise about what the constants are *fitted to*, not a blind test.

**Fitted, at full load only**

| target | value | source |
|---|---|---|
| Pmax at R1 | 145 bar | Technology Review p.5 |
| scavenge pressure at R1 | 3.6 bar abs | trial-sheet curve |
| Pcomp / Pscav at full load | 33.8 | trial-sheet curve, 101 rpm |
| BSFC at R1 | 171 g/kWh | Technology Review p.23 |
| turbocharger efficiency against pressure ratio | compressor and turbine temperatures | 7K98MC shop trial |

**Held back: never used to choose a constant**

1. RTA96C trial sheet at every speed below 101 rpm: Pcomp, scavenge pressure, turbocharger speed, exhaust temperature
   before and after the turbine.
2. Shape of the BSFC curve from 50 to 95 % load (RT-flex96C Technology Review p.10).
3. Specific air flow (Marine Installation Manual heat balance).
4. BSFC at the other rating corners R2, R3, R4.
5. The 7K98MC, a different maker's engine: every quantity at 75, 50 and 25 % load, and BSFC and exhaust temperature at
   100 %. Its own Pmax, Pcomp and scavenge pressure at 100 % are inputs.

## Amendment, after the first tuning

The dynamics lead compared the guide-force harmonics of the computed diagram with the maker's table (guide moments per
cylinder at R1). Our diagram was too sharp near top dead centre. Two changes followed:

- a physical one: the injection rate now builds up over `inj_ramp` instead of starting at full flow (this alone changed almost nothing);
- one constant: `nozzle_area` went from 25.5 to 17 mm2, so injection lasts 22 deg instead of 14 at full load. It had been a
  guess. **The guide harmonics are therefore no longer an untuned check.** `scav_mix` and `compression_ratio_geom` were re-set
  to the same full-load targets as before.

Ratio of model to maker, H-moment orders 6, 7, 8, 9, 11, 12, 14: before 1.09, 1.14, 1.30, 1.72, 2.85, 1.88, 1.58.
After: 1.06, 1.07, 1.14, 1.36, 1.27, 0.66, 0.62 (`node validation/torsion/guide_harmonics.mjs`). Everything in the held-back list above stayed held back.

Order 10 was left out of that list and is the worst after the change: 1.96 (guide force). Since 25 December the connecting rod is a body of its own in `model/dynamics.js`: orders 6 to 14 move by 0.01 or less from that;
on the present cycle order 10 stands at 2.00, order 3 at 0.74 (it was 0.83) and order 2 at 1.06 (it was 1.20).

## Correction: part of the held-back data was used

A hostile survey (`faults.md`, F3) found this, and it is right. After the promise above was written, the single-nozzle turbine
was replaced by a stator and rotor in series because scavenge pressure at half load came out at 1.85 bar against about 2.03 on
the trial sheet and 2.04 on the 7K98MC. No constant moved, but choosing a law on data is tuning on that data. The turbocharger
efficiency shape had also been read from the 7K98MC at part load, as the first table says.

So these are **not** predictions, and `results.md` no longer scores them: scavenge pressure and turbocharger speed below full
load on the trial sheet; scavenge pressure, exhaust receiver pressure and turbocharger speed below full load on the 7K98MC.
Compression pressure and exhaust temperature at part load follow partly from the scavenge pressure, so they are weaker evidence
than they look. The part-load BSFC curve was not used, but it had been seen before the nozzle area was changed.

## Second amendment: the wall-heat constant is no longer tuned

`woschni_h` had been lowered to 90, and `scav_mix` set with it, to meet 171 g/kWh. The survey showed the price: a crown far too cold
and too little heat in the walls (`faults.md`, F4). It is now the textbook 130 and **nothing was re-fitted**: BSFC at R1 is 174.8
g/kWh, a miss of 2.2 %. `scav_mix` keeps its old value, so R1 consumption is neither a fit nor a clean prediction and is not
scored. Predictions inside tolerance went from 23 to 19 of 51: the maker's consumption curve got worse, the 7K98MC's better.
Guide-moment ratios, orders 6, 7, 8, 9, 11, 12, 14: 1.05, 1.06, 1.12, 1.32, 1.17, 0.60, 0.58; order 10 (guide force) 1.86.

## Third amendment, 24 Dec 2026: why it burnt too much

What was used, and for what:

| data | used for |
|---|---|
| jacket heat against load, MAN K98ME-C guide 6.04, at 75 and 50 % | choosing Hohenberg's wall-heat formula over Woschni's (its constant is the textbook 130, not fitted) |
| oil heat 4.3 % of the fuel in the maker's balance | friction, all three terms times 0.8 |
| 7K98MC scavenge pressure at 50 and 25 % | `turbine_split` 0.75 |
| every printed peak pressure of both trials | now an input at every load, because it is a setting of the engine |

Consumption was seen all the time, but no constant was set to it, and `scav_mix`, nozzle area, compression ratio and valve angles stay as they were. The formula was picked among five
(Woschni with and without parts of its combustion term, Eichelberg, Hohenberg) on jacket heat alone; Hohenberg also gave the second lowest consumption of the five, so a suspicious reader may count the part-load curve as weak evidence.
Held back: consumption at every load and rating, exhaust and cooler heat, air flow, compression pressure below full load.

The exhaust temperatures of the trial sheet left the score: `heat_balance.md` shows that they contradict the sheet's own turbocharger. They were ten to twelve misses. The count went from 19 of 51 to 29 of 42 for three reasons:
better physics, those 12 rows out, and the 7K98MC's peak pressures now an input. Compare single rows, not the count.

## 24 December, noon: the compression ratio follows the solids

The ratio (17.4) and the valve's closing (258 degrees) had been tuned as a pair to one number of the trial sheet. `compression.md` shows that the sheet fixes the pair and not the ratio, so the ratio is now computed from the solids (18.1) and only the closing (262.2) is fitted, to the same number. The score goes from 29 to 31 of 42 because two consumption rows slip under their limit by 0.2 and 0.6 g/kWh; the change was not made for that and proves nothing about the ratio. The 7K98MC keeps the closing its own ratio was found with; it had inherited ours.

## 24 December, evening: the exhaust valve as drawn

The model took the smaller of curtain and disc area, 0.191 m2 at full lift. The seat bore is narrower than the disc: the solids give 0.121, and so does the maker's section of the sister engine. The opening against lift now comes from the solids
(`analysis/cycle/valve_area.py`), and so does the ratio, 18.37 in place of 18.1. **Nothing was fitted again**: the closing angle (262.2) still meets the number it was fitted to, 33.75 against 33.8, and the flow coefficient 0.90 stays, although it was set on the 7K98MC with the larger opening.

The scavenge ports followed the same evening. The model had a slot of assumed width, 0.321 m2 in all; the drawn ports have 0.277, and their rounded ends open slowly. The piston leaves the lowest 29 mm covered, so at most 0.227 m2 is ever open (0.255 before). They open at 146.6 degrees (147 before). The coefficient 0.85 stays.
With both in, the pressure ratio at full load of the trial sheet is 2.4 % under the number (33.1 against 33.9) the closing angle was fitted to; 259.8 degrees would meet it (`compression.md`). It was left at 262.2.
Every row, three times: `valve_opening.md`. The score goes from 31 to 30 with the valve and to 27 of 42 with the ports. All consumption rows of our own engine are inside; air flow and cooler heat are out, and the 7K98MC, which is given our openings because its own are not known, gets worse. The cycle model is closed with that.
