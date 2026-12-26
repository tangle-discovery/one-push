# Prediction, written before the study was run

24 Dec 2026. Committed before any run of the acid model. The cycle model has not been run by us either.
Do not edit; add dated notes underneath.

## Question

A 14-cylinder RT-flex96C steams at 25 % load on 2.7 % sulphur fuel. Everyone knows turbocharger cut-out saves fuel and feeds the
acid. **If instead we stop fuelling half the cylinders and let the other seven work twice as hard, does the engine as a whole collect less acid,
does the worst-hit cylinder collect less, and is it cheaper than hot liner water?**

The attraction: a firing cylinder has a hotter liner. The catch: it also holds twice the sulphur, and the idle cylinders are cold and breathe sea air.

## Model

- Gas state: `model/cycle.js`, commit hash recorded in the result, with a number of unfuelled cylinders allowed. Same ship speed, same total power.
- SO3: a fraction of burnt sulphur (1.5 %, range 0.5-5 %), appearing over 15-60° after TDC, plus what the residual gas carries over.
- Dew point: Verhoff-Banchero and Okkes, both.
- Condensation: heat/mass analogy on each of 16 or more liner bands, only while uncovered by the piston. Two limits: acid captured by the oil for good, and acid free to boil off again.
- Water condensation on the wall below the plain water dew point, with humid tropical scavenge air.
- Liner temperature: the cycle model's wall balance, recalibrated to published full-load figures, then compared with the published low-load figure.

## Numbers we expect

| # | Quantity | Prediction | Range |
|---|---|---|---|
| 1 | Loads from 10 to 100 % where some of the liner is below the acid dew point | all | none excepted |
| 2 | Peak acid dew point at 25 % load | 205 °C | 185-225 |
| 3 | Acid deposited at 25 % load, mg per cylinder per revolution | 5 | 1-15 |
| 4 | Acid per kWh at 25 % load over that at 100 % | 2.0 | 1.3-3.5 |
| 5 | One of four turbochargers cut out: engine acid | +10 % | +3 to +25 |
| 6 | The same: fuel | -2 g/kWh | -5 to 0 |
| 7 | Seven of 14 cylinders cut out: top-of-liner temperature of a firing cylinder | +25 K | +12 to +40 |
| 8 | The same: whole-engine acid | -20 % | -40 to 0 |
| 9 | The same: acid in each firing cylinder | +60 % | +20 to +100 |
| 10 | The same: fuel | -3 g/kWh | -8 to +3 |
| 11 | Idle cylinders in humid air | water condenses at the top of the liner near TDC | yes/no |
| 12 | Liner 35 K hotter at the top by hot liner water: engine acid | -40 % | -20 to -60 |
| 13 | Fuel at 0.5 % S instead of 2.7 %: engine acid | -85 % | -80 to -92 |

**Verdict we expect:** cutting cylinders out moves the acid rather than curing it. Less in total, more where it hurts. Hot liner water is the cheapest cure,
low-sulphur fuel the most thorough and dearest, turbocharger cut-out a fuel saving with an acid bill.

## What would prove us wrong

- Acid per *firing* cylinder falls under cylinder cut-out: then it is a cure, and the makers have left one unused.
- Whole-engine acid rises under cylinder cut-out.
- Hot liner water loses first place on dollars per gram of acid avoided within the range of assumed prices.
- The signs of 5, 8 or 9 flip in more than one in ten draws when the assumed inputs are varied: then the model cannot decide, and we say so.
