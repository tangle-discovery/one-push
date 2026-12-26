# Cutting out cylinders: model against a 7S65ME-C

## Prediction, written 2026-12-24 02:53 UTC, before we tried to open the paper

**What we already knew.** One sentence from an independent reader, seen before the run: cutting one and two cylinders at 10 to 50 % load,
"Fuel use rose about 3 to 15 per cent, and scavenge pressure and exhaust temperature rose." So the signs, and the span of the fuel penalty, are not blind.
Nothing else from the paper was known: not which load gave which figure, nor where the temperature was measured.

**The engine.** `scaleEngine` from the RT-flex96C: 650 x 2730 mm, 7 cylinders, 95 1/min (handed to us as published; the maker's guide could not be
reached). Mean effective pressure 20 bar and peak pressure 165 bar are from memory, one turbocharger is a guess. Nothing was tuned.
Loads on the propeller law, governor holding the power, cut cylinders unfuelled with their valves still working (`analysis/cycle/cutout.mjs`).

| load | cylinders cut | fuel per kWh | scavenge pressure | exhaust before turbine | exhaust of a firing cylinder |
|--:|--:|--:|--:|--:|--:|
| 10 % | 1 | +2 % | +0.03 bar | not steady | not steady |
| 10 % | 2 | +4.7 % | +0.06 | not steady | not steady |
| 25 % | 1 | +1.6 % | +0.05 | -5 K | +27 K |
| 25 % | 2 | +4.0 % | +0.10 | -4 K | +71 K |
| 35 % | 1 | +1.7 % | +0.07 | -3 K | +31 K |
| 35 % | 2 | +4.2 % | +0.15 | -3 K | +78 K |
| 50 % | 1 | +1.9 % | +0.09 | +3 K | +38 K |
| 50 % | 2 | +5.0 % | +0.23 | +8 K | +92 K |

Changing the assumed inputs one at a time (mean pressure 18 to 21 bar, peak pressure 150 to 180, friction half as much again, turbine efficiency 0.80, blowers
on or off) moves the fuel figure between 1.4 and 2.3 % for one cylinder and 3.5 and 5.7 % for two. At 10 % load the healthy engine does not settle: its air flow swings with the
blowers, so only the fuel figure is worth reading there, to about half a point.

**What we expect to find.** Signs right for fuel and scavenge pressure. Exhaust temperature right only if it was measured at the firing cylinders.
Fuel penalty too small: nothing in the model gives anything near 15 %. The model has the penalty growing slightly with load above 25 %.

## Result, written after the prediction was committed (34bbf7b)

**We could not open the paper.** *Marine Engineering* (Japan), vol. 49 no. 6, 2014, pp. 800-805, doi 10.5988/jime.49.800; its host refuses the connection from here. The title and
abstract we read ourselves in the OpenAlex record: one and two cylinders cut on a 7S65ME-C on a factory test bed, hoping that a harder-worked
cylinder would burn better. The abstract gives no numbers. The numbers below are one sentence, opened by an independent reader, not by us.

| quantity | measured, 1 and 2 cylinders, 10-50 % load | model | verdict |
|---|---|---|---|
| fuel per kWh, sign | up | up | hit |
| fuel per kWh, smallest rise | about 3 % | 1.6 % | miss, half |
| fuel per kWh, largest rise | about 15 % | 5.0 % | **miss, a third** |
| scavenge pressure, sign | up | up, 0.03 to 0.23 bar | hit |
| exhaust temperature, sign | up | firing cylinders +27 to +92 K from 25 % load; before the turbine -5 to +8 K | cannot say: we do not know where it was measured |

**Not counted in the score.** By our rule a held-back figure is one never used to choose a constant, and these were not. But no figure can be tied to a load, and two rows are only
signs. Counted anyway, the two fuel rows would be misses.

**What is missing.** In the model a cut cylinder costs little by itself: its piston squeezes air and gets nearly all the work back, a loss of 0.2 to 0.3 bar of
mean pressure. The penalty comes from the firing cylinders, which burn longer with less air, and it is largest at 50 % load. We asked what
would have to be wrong to reach 3 to 15 % (`cutout.mjs --gap`):

- *Poorer burning* in the firing cylinders cannot do it. Slowing the mixing to 0.35 of its value gives 9 % at half load but 3 % at 10 %.
- *More drag* from the cut cylinders can. With 1 to 1.5 bar more loss in each cut cylinder the span becomes 3.0 to 11 % and 3.7 to 16 %, largest at 10 % load
  with two cut. Leakage past rings and valve and heat lost from the squeezed air act this way (friction and valve drive
  of an idle cylinder are already charged). We have no measurement of them and know of nothing that would add a whole bar. So this gives a direction, not a cause.

The paper itself can decide: if its 15 % is at 10 % load, the missing thing looks like drag; if at 50 %, like burning. Nothing was tuned.

**What it does to the seven-of-fourteen study** (`analysis/edge`, 25 % load; `node analysis/cycle/cutout_edge.mjs`). The same errors put into that study:

| | acid, each firing cylinder | acid, whole engine | fuel | air excess, firing |
|---|--:|--:|--:|--:|
| as published by us | +70 % | -12 % | +30 g/kWh | 1.02 |
| cut cylinders drag 1 to 1.5 bar more | +75 to +77 % | -10 to -9 % | +50 to +62 | 0.98 to 0.95 |
| mixing at 0.45 to 0.35 | +59 to +55 % | -18 to -20 % | +48 to +58 | 0.99 to 0.96 |

- These errors do not move the acid result out of the study's own range of 49 to 103 %. That holds only for the study's first assumption on how
  the share of sulphur turning to SO3 grows with peak pressure. The edge lead has since found a measured, steeper slope, which gives +110 to +125 % for each firing cylinder and
  +8 to +16 % for the engine, with the share unmeasured at so little air (`analysis/edge/result.md`, weak point 10). The table above was not rerun with it.
- The fuel figure does not: +30 g/kWh is more likely too low than too high, and becomes about 50 to 60 if errors of this size carry over.
- Below an air excess of 1 the fuel cannot all burn. So seven of fourteen at 25 % load is probably past what the real engine could hold, not on the edge of it.
- One or two cylinders of seven is a much milder cut than seven of fourteen. The step from one to the other is ours.
