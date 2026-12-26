# Cutting cylinders out probably does not cure acid. By our sums it concentrates it.

Our own calculation, tested on no engine.

**Question.** A 14-cylinder RT-flex96C steams at 25 % load on 2.7 % sulphur fuel. If seven cylinders stop burning and the other seven work twice
as hard, does the liner suffer less acid, and is that cheaper than the usual cures?

## Where it stands: probably no

*Third correction, 24 December, 03:42 UTC, after the third review (`faults.md`, F27). It replaces the figures further down.*

We had found our doubts one at a time and never run them together. Now they are in one run of 220 draws, with the choices committed before the first draw (`together.mjs`, 9a44845; draws in `together.json`).

| Seven of 14 out, 25 % load | middle | nine draws in ten |
|---|--:|--:|
| Acid, each firing cylinder | **+95 %, about double** | -14 to +162 % |
| Acid, whole engine | +3 % | -54 to +34 % |

- **More acid on each firing cylinder in 204 draws of 220, less in 16.** We had said "more in all". What divides them is whether the oil takes up the acid as it lands. If it does: +60 to +166 %, more in all 120. If the acid can boil off again before that: -27 to +128 %, less in 16 of 100, every one of them with the steep liner of weak point 5.
- **For the whole engine we cannot give the direction:** less in 103 draws, more in 117.
- **The open point is not in these figures.** The firing cylinders have almost no spare air (1.02 at the centre, below 1 in half of the draws), and we found no measurement of how much sulphur turns to acid in such a fire. If the share falls to about half, the extra acid is gone in the middle draw.
- In 30 draws of 220 the engine could not hold the ship's power. That and the smoke rule the arrangement out at 25 % load, whatever the acid does.

## What we first printed

**Answer: no.** Each firing cylinder collects 70 % more acid (49 to 103 % more in nine of ten draws; more in all 220). Its liner top does run about 80 K hotter,
and the top seventh of the stroke now stays dry, but two thirds of the stroke still lies 50 K or more below the dew point, and the gas holds over twice the sulphur. The whole engine collects about the same (-12 %; -23 to +4 %).
The firing cylinders also run at an air excess of 1.02, which is black smoke; in 8 % of draws they could not hold the ship's power at all (the ranges leave those draws out). At 25 % load this arrangement is not usable, whatever the acid does.
**Correction, 24 December, 03:05 UTC:** the 8 % and the fuel penalty of +30 g/kWh are probably both too low (weak point 9).
**Second correction, same hour:** the +70 % rests on how much sulphur turns to SO3, and we had not used all that our own source measured. With its slope the figure is +110 to +125 % for each firing cylinder and +8 to +16 % for the engine. Against that, we found no measurement of the share in a fire as short of air as this one; if it falls by more than 38 % there, the extra acid is gone. For four cylinders out, inside the measured range of air, each firing cylinder collects 35 to 61 % more (weak point 10).

The question we were given, "at what load does the liner fall below the dew point?", has no answer: some of the liner is below it at every load. From 100 % to 25 % load
the share of the stroke that dips below goes from 83 % to all of it, and acid per kWh about doubles (x 2.19; x 1.73 with the cycle model's own liner profile, see weak point 5).

## The ways out, at 25 % load

Acid against oil at the worst-hit height; cost per day against doing nothing. Ranges cover nine of ten draws. Prices are assumed round figures.

| Way out | Acid per unit of base | Fuel, g/kWh | $/day | Side harm (judgement, not computed) |
|---|---|---|---|---|
| BN 100 oil instead of BN 70 | -30 % by definition | 0 | 50 to 200 | unused alkali leaves hard deposits; bore polish |
| Simple bypass, wall +20 K | -16 to -28 % | +0.2 | 60 to 140 | thinner oil film near full load |
| Liner water, wall +35 K | -26 to -42 % | +0.3 | 240 to 640 | same, more so; new pumps and controls |
| Half as much oil again | -33 % by definition | 0 | 300 to 680 | deposits |
| 0.5 % sulphur fuel | -80 to -88 % | 0 | 5 200 to 21 200 | needs low-BN oil; too little corrosion lets the liner polish (maker's letter SL2018-659, p. 2); may already be compulsory |
| Drier scavenge air | -1 to -3 % | 0 | 90 to 380 | |
| Warmer scavenge air; later exhaust closing | none | +1; +3 | 250 to 470; 420 to 880 | |
| One turbocharger of four out | -6 to +3 % | -3.8 | saves 610 to 1 320 | uneven air between cylinders, not modelled |
| Seven cylinders out | -13 to +27 % | +30, probably too low: perhaps 50 to 60 | 5 000 to 14 000, or twice that | smoke, vibration, idle cylinders wet at the top |

Cheapest per unit of relief: BN 100 oil in 65 % of draws, the simple bypass in 35 %. Prices decide it, so call it a near tie. The oil needs no work on the engine: try it first.

## Turbocharger cut-out: our model cannot settle the sign, but it questions the usual reason

The usual explanation is that higher scavenge pressure raises the acid's dew point. In a well-mixed cylinder it should not: the sulphur in the cylinder is unchanged,
and so is its volume, so the acid's own partial pressure barely moves. Extra air only dilutes it. With the wall temperature held fixed, one turbocharger out *lowers*
engine acid by 6 %. The colder wall gives back 3 points. The rest depends on whether higher pressure turns more sulphur into SO3: net -3 % if it does not, +6 % if yield rises in proportion to
peak pressure. Two turbochargers out: -3 % and +24 %. The yield exponent is unmeasured in these engines. **Correction, 24 December:** it is measured in a smaller four-stroke (weak point 10), about 2, twice the top of the range we drew from. With it, one turbocharger out gives +12 to +16 % and two give +46 to +60 %, the sign the ships report. We found this after the result, so it is not a prediction. Ships did report corrosion in this mode, so
if the model is right the cause is SO3 yield, the colder wall or starved cylinders, not dew-point pressure.

## Prediction against outcome

| # | Predicted (range) | Found | |
|---|---|---|---|
| 1 | Below dew point at every load | yes | right |
| 2 | Peak dew point 205 °C (185-225) | 197 | right |
| 3 | 5 mg per cylinder per turn (1-15) | 3.5 | in range |
| 4 | Acid per kWh, 25 % over 100 %: 2.0 (1.3-3.5) | 2.19 | right |
| 5 | One turbocharger out, engine acid +10 % (+3 to +25) | +2 % | **missed**; sign undecided |
| 6 | Its fuel -2 g/kWh (-5 to 0) | -3.8 | in range |
| 7 | Seven cylinders out, top of firing liner +25 K (+12 to +40) | +83 K | **wrong** |
| 8 | Engine acid -20 % (-40 to 0) | -12 % | in range, but the sign flips in 13 % of draws |
| 9 | Firing cylinder +60 % (+20 to +100) | +70 % | right |
| 10 | Fuel -3 g/kWh (-8 to +3) | +30 | **wrong**: we forgot the engine runs out of air |
| 11 | Water condenses in idle cylinders | yes, top 4 % of stroke | right |
| 12 | Wall +35 K: engine acid -40 % (-20 to -60) | -28 % | in range |
| 13 | 0.5 % S: -85 % (-80 to -92) | -84 % | right |

By our own test, the model cannot decide items 5 and 8. "Hot liner water is cheapest" is also wrong: the full system never won a draw, and the simple bypass wins only one draw in three.

## Checks

- Against a DTU thesis (S185, Fig. 6.11, read by eye, scaled by liner area): we deposit 1.80 mg where it has 0.5-0.7 (25 % load, 170 °C wall) and 2.87 against 1.27 (160 °C): **two to three and a half times too high.** **At 100 % load and a 210 °C wall we get almost none, where it has 0.03-0.09**, because our peak dew point there is only 211 °C.
- **Against a ship: nearly five times too low.** One trial (3 % S, about 39 % load) implies the oil lost about 0.83 meq of base per kWh. We compute 0.18 from acid. The two outside figures therefore disagree with each other by more than ten to one, and we sit between them.
- Two dew-point formulas agree within 5 K at the five conditions compared; every draw picks one at random. Finer bands change nothing; halving the crank step moves deposits under 1 % and no headline percentage.

## Weak points

1. The factor of five against the ship. An SO3 yield of 5 % instead of 1.5 % would explain most of it, but would put us further above the thesis. SO2 taken up by the oil, or gas trapped round the piston top, may be part of it. **Read ratios, not milligrams.** If the missing base goes to SO2, hot walls and cylinder cut-out would rank differently. An old accident points that way: water sprayed into the exhaust of an engine on 3 % sulphur oil ate about half a ton of steel in 35 days, by the history lead's estimate more than SO3 alone could do (`sources/history/silencer-1914.txt`). Our model has SO3 only.
2. No measured liner temperature for this engine at part load. The full-load shape comes from a 50-bore test engine shifted to a maker's figure we saw only as a search excerpt. How fast the wall cools with load was assumed (nine draws in ten put it between 127 and 163 °C near the top ring at 25 % load; the DTU thesis uses 170 °C for a smaller engine).
3. After the prediction was committed we added two uncertain inputs: that part-load cooling exponent, and SO3 yield rising with pressure. We also saw results from five earlier commits of the cycle model. The first (`c318d6f`) ran out of air and is not comparable; `a98bc80` gave +77 % per firing cylinder, and `eaafbba`, `0fe43b1` and `85a0d3f` gave +72 %. Everything here, the 220 draws included, is now from `ab5eea2`, where heat to the walls is 44 % stronger: absolute acid rose by half, the ratios hardly moved. The prediction itself was not touched.
4. Acid is assumed captured by the oil for good. If it can boil off again, seven cylinders out gives -29 % for the engine and +34 % per firing cylinder: same verdict. (Not always: with the steep liner of point 5 it can turn round. See point 12.)
5. **The shape of the liner temperature, which our 220 draws did not vary.** They shift our profile up and down but never make it steeper. The cycle model's own wall falls much faster below the top (241 °C at 0.08 m, 150 °C at 0.39 m, from assumed wall resistances). With it, seven cylinders out gives **+106 % per firing cylinder and +5 % for the engine**: the same verdict, stronger, but just outside our nine-in-ten range of 49 to 103 %. At full load the dry part reaches 0.45 m down with our profile and 0.16 m with theirs. SO3 yield hardly matters there: the cycle lead found that 1.5 % against 3 % moves the dew point by 5 to 7 K. A manual for this engine type is quoted as keeping the whole liner above the dew point (search excerpt, not opened; `faults.md` F8). One measured liner profile would settle it. Rerun: `profile.mjs`.
6. The gas is fully mixed and the liner is the same all round. A one-zone model cannot say how wear differs round the circumference, and real wear is patchy.
7. Below about 10 % load the cycle model is only indicative. Makers use cylinder cut-out there for steady firing, a benefit this model does not contain.
8. The CIMAC corrosion guideline and two Japanese papers on this subject were on blocked hosts. An independent reader has since opened three Japanese papers of 2014 and questioned the guideline: they discuss cutting out turbochargers, not cylinders, and that reader found no earlier answer. We have still not read them ourselves.
9. **The fuel penalty (added after the study, by the cycle lead).** The same reader reports a factory test of a 7S65ME-C with one and two cylinders cut, 10 to 50 % load: fuel up "about 3 to 15 per cent". Our cycle model gives 1.6 to 5.0 % for that case, a third to a half (`validation/cycle/cutout.md`; the paper itself is on a blocked host). Errors large enough to close that gap, put into this study, give:

   | | acid, each firing cylinder | acid, whole engine | fuel, g/kWh | air excess |
   |---|---|---|---|---|
   | as above | +70 % | -12 % | +30 | 1.02 |
   | idle cylinders drag 1 to 1.5 bar more | +75 to +77 % | -10 to -9 % | +50 to +62 | 0.98 to 0.95 |
   | fuel and air mix at 0.45 to 0.35 of the rate | +59 to +55 % | -18 to -20 % | +48 to +58 | 0.99 to 0.96 |

   In these cases the acid stays inside our range. Below an air excess of 1 the fuel cannot all burn, so the engine probably could not hold this arrangement at all. Going from one or two cylinders of seven to seven of fourteen is our step, not the paper's. Rerun here with `node analysis/cycle/cutout_edge.mjs`: same figures.
10. **How much sulphur becomes SO3 (added after the study).** An independent reader objected that we assume the same share when the fire has less air. We went back to the DTU thesis (S185, table 5.3 and p. 45 of the PDF), which measured it in a four-stroke diesel at 1050 to 1500 rpm:
    - *Air.* The thesis finds no effect of trapped air excess: "Neither does the trapped air fuel ratio seem to affect SO3 formation." The tests we used run from 1.5 to 2.1. Four cylinders out gives 1.49, so the assumption holds there. Seven out gives 1.02, far outside. We cannot say what happens there; chemistry points to less SO3.
    - *Pressure.* The share grows with peak pressure to the power 2.0 (1.7 without the lowest point). We drew the power between 0 and 1, so our 220 draws miss it. The results above follow. A slow two-stroke may differ.

    `node analysis/edge/yield.mjs` gives every figure in this point. `result.json` and the draws are left as they were.
11. **Half an engine has been run before, and its pistons cracked (found by the history lead after the study).** In 1923 a motor ship went through the Suez Canal at about 30 rpm with two of the four cylinders cut out on each of her Sulzer engines. Below 40 rpm the water in the firing pistons no longer splashed against the crown; the crowns overheated and cracked (*Motorship*, October 1923, p. 710; `sources/history/half-the-cylinders-1923.txt`). The history lead's sum puts that limit near 22 rpm for our engine, which turns at 64 rpm at 25 % load, so it is not the obstacle here. It is one at the very low loads where cut-out is used. This study does not compute the crown's temperature.
12. **All of it together (third correction).** The review found that the steep liner (point 5) and the measured pressure slope (point 10) had each been run alone. We get its figures exactly. Centre values:

    | liner | extra fuel need | acid stays: firing, engine | acid boils off: firing, engine |
    |---|---|---|---|
    | ours | none | +110 to +125, +8 to +16 % | +68 to +80, -12 to -5 % |
    | **steep** | none | **+152 to +168, +29 to +37 %** | +107 to +123, +7 to +15 % |
    | ours | idle drag, +62 g/kWh | +128 to +148, +18 to +28 % | +84 to +101, -3 to +5 % |
    | steep | idle drag | +185 to +207, +45 to +57 % | +112 to +135, +10 to +21 % |
    | ours | slow mixing, +58 g/kWh | +66 to +69, -15 to -13 % | +30 to +33, -32 to -30 % |
    | steep | slow mixing | +108 to +113, +6 to +9 % | +47 to +51, -24 to -22 % |

    The draws use the ranges of the first run, except: pressure power 0.5 (chemical equilibrium) to 2.2 (the measured slope and its error); either liner; acid stays or boils off; extra fuel need none, drag or slow mixing, up to full size. The even weights are our choice, and the ends of the range depend on them. The sixteen draws with less acid have hot walls and little SO3: much of the little that lands evaporates.

## What would settle it

Run one engine at 12 % load with four of 14 cylinders cut out for a day, then all firing for a day, same fuel and oil feed per cylinder. Take drain oil from the same
firing cylinder both days. We predict it loses about half as much base again (+48 % acid) with cylinders out; with the thesis's pressure slope, +78 to +89 % (added 24 December). With the liner, the slope, the heat to the walls and the SO3 share varied there too, it is more in all 16 cases tried, whether the acid stays or boils off: +23 to +95 % (`node analysis/edge/together.mjs trial`). The cut-out engine runs at an air excess of 1.79 there, inside the range where the sulphur share was measured, so this test avoids the gap in weak point 10. No rise would prove us wrong. SO3 sampled in the exhaust with
a turbocharger in and out would settle the other argument.

`node analysis/edge/check.mjs` recomputes the headline in seconds. The draws: `run.mjs mc 110 1 a.json`, `run.mjs mc 110 2 b.json`, then `make_result.mjs a.json b.json`. Outside checks: `validation/edge/validate.mjs`.
