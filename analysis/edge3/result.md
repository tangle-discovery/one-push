# Uneven fuel for a shaft with one cylinder missing

24 December 2026. Our own calculation, tried on no engine. Prediction in `prediction.md`, committed (2a53dea) before the first run. Numbers in `result.json`, models pinned at that commit, drift check `node analysis/edge3/check.mjs` (4 s). The function is `model/trim.js`.

## Answer

**With the gear out it helps on every shaft we tried, by about a quarter. It does not bring back the fourteenth cylinder.**

Cylinder 1's running gear is out, thirteen run at 98.3 rpm, and the total power is the same in every line. "Shaft" is the twist as a part of the continuous limit we assume.

| Largest change of any cylinder's fuel | Shaft | Extra fuel | Peak pressure | Exhaust, hottest and coldest cylinder against the mean |
|---|--:|--:|--:|--:|
| none | 0.93 | | 142 bar | |
| 5 % | 0.80 | 0.1 % | same | +21, -21 K |
| **10 %, our ordinary limit (assumed)** | **0.67** | 0.3 % | same | +41, -41 K |
| 12 %, where the exhaust alarm sounds | 0.62 | 0.4 % | same | +49, -49 K |
| 19 %, past the slow-down | 0.47 | 0.9 % | same | +75, -74 K |
| 32 % | 0.21 | 2.5 % | same | +125, -124 K, hottest 540 °C |
| fourteen cylinders at this speed | 0.19 | | | |

So a 10 % trim takes a quarter to a third off, whichever cylinder is missing (23 to 32 % with the best pattern). To get right back would need about 30 %, with the hottest exhaust above the maker's 515 °C and the spread far beyond the alarm at 50 °C and the slow-down at 70 °C. The exhaust stops us, not the peak pressure: the peak comes before the extra fuel is in. The alarm is on "one cylinder 50 °C off the others". We read that as off the mean. Against the coldest cylinder a 10 % trim is already 83 K.

## The rule of thumb

**The six cylinders that fire nearest to the missing one, before and after it, get more. The six farthest get less. The one in between keeps its own.** All by the same amount. It is nearly a half-turn split: within about a quarter turn of the gap, more; beyond, less.

For cylinder 1: more to 6, 7, 9, 10, 13, 14; less to 2, 3, 4, 8, 11, 12; 5 unchanged. (Numbers as in our files. The maker may count from the other end.)

It comes within 0.015 of the best pattern for all fourteen gaps. A smooth cosine, which I had predicted, gets only 72 % of the gain. "Nearest" is best counted from 15 degrees after the missing cylinder's moment, because extra fuel burns late.

**Why.** The missing cylinder leaves a hole in the pushes that go round once a turn. More push on that side and less on the other fills part of it.

## On a shaft we do not know

The trim worked out on our assumed shaft was put, unchanged, on 40 others, for three different gaps and three speeds: 360 cases.

- **It helped in all 360 and harmed in none.** The twist fell to between 0.68 and 0.88 of what it was, 0.73 in the middle.
- It also helped on five shafts softer than any of those, down to an own frequency of 58 a minute (0.74 to 0.82).
- **My reason beforehand was wrong.** I expected the shaft's lag to turn the pattern, and some shafts to be harmed. The gap and the fuel push on the same shaft at the same places. Whatever the shaft makes of the one, it makes of the other.
- **Helping is not the same as enough.** At 98 rpm 20 of the 40 shafts were over their limit with cylinder 1 out. With the trim 9 still were. On those she must go slower.
- One trim serves every speed from 70 to 102 rpm.

**If only the fuel is off and the piston still moves,** the commoner failure, the same rule works: on our shaft 0.63 to 0.50 for cylinder 1. Over the same 40 shafts, three cylinders and two speeds the twist fell in 238 of 240 cases, to 0.69 to 0.77 in the middle. In two, both at 84 rpm, it rose by about 1 %. (Run last, after the rest was written; not predicted.)

## What would settle it

Nobody need open a crankcase. One ship with a strain gauge on her shaft shuts off the fuel of one cylinder near full speed, as a crew may do anyway. Then six cylinders get 5 % more and six 5 % less, by the rule. **We predict that the twist falls by 6 to 24 %.** If it rises, either the firing order was read wrongly or we are wrong.

## What can go wrong

**This is not advice to a crew.** No engine has tried it, and the maker asks to be called before running with the gear out. What follows is what a test would have to watch.

- **The wrong cylinders.** The trim that belongs to another gap makes the shaft worse in 112 of 182 combinations, up to 1.28 times. With more and less swapped, 1.27 times. A mistake in the firing order, or in which end is number 1, is the real danger.
- **So a test must measure, before and after.** What would tell the engineer where he is: the once-a-turn twist of the shaft, from a strain gauge on the intermediate shaft. A test would begin with 5 %. In all 360 cases that alone took 6 to 16 % off the twist. **If it rises, the order is wrong: go back to even.** Only the measured size, against the class limit for his own shaft, says whether 10 % is enough.
- Do not use the measurement to turn the pattern. With 5 % and 5 degrees of error in each reading, that made the middle case worse (0.84 instead of 0.80 with the cosine).
- **Above rating.** At 98 rpm the even share is already the rated fuel per stroke, so six cylinders run 10 % above it. At 93.7 rpm nobody does; there the trim takes 0.74 down to 0.54. To hold 102 rpm all thirteen are above rating before any trim, and the shaft goes from 1.23 to 0.91; for the worst gap, 13, from 1.27 to 0.96.
- The shaft figure depends on what late fuel does. If its effect on the push is 0.6 to 1.4 times what our cycle says, 0.67 becomes 0.77 to 0.57.

## The ship

The once-a-turn shove is dead weight, 2.8 MN, and fuel does not touch it. The once-a-turn guide moment falls by a third (1.96 to 1.33 MNm). On the bridge that is lost: 1.00 times in the middle of 300 imagined ships, 0.99 in one of ten, no change at all as people feel it. The top gallery of the engine gets 2 % quieter. **It is a remedy for the shaft, not for the crew.**

## Prediction against outcome

| # | Predicted (range) | Found | |
|--|---|---|---|
| 1 | 10 %: 0.54 (0.48 to 0.62) | 0.67 | **miss**, and I had called it nearly known |
| 2 | below 0.30 needs 18 % (14 to 24) | 27 % | **miss** |
| 3 | within 0.05 of healthy needs 25 % (20 to 35) | about 31 % | hit |
| 4 | real cycles take up to a tenth off the gain | three tenths | **miss** |
| 5 | +0.2 % fuel (0 to 0.6) | +0.3 % | hit |
| 6 | peak +3 bar (0 to 7) | +0.0 | hit, at the edge |
| 7 | exhaust +35 K (25 to 50) | +41 K | hit |
| 8 | alarm stops us at 13 % (10 to 18) | 12 % | hit |
| 9 | best inside the alarm 0.43 (0.33 to 0.55) | 0.62 | **miss** |
| 10 | guide moment -40 % (25 to 55) | -32 % | hit |
| 11 | bridge 0.99 (0.95 to 1.03) | 1.00 | hit |
| 12 | calmer in 60 % of ships (45 to 80) | 86 %, nearly all by less than 2 % | **miss** |
| 13 | cosine gives 75 % of the gain (60 to 90) | 72 % | hit |
| 14 | helps on 38 of 40 (33 to 40) | 40 | hit |
| 15 | where it harms, by the twice-a-turn part | it harmed nowhere | **miss** |

**Why 1, 2, 4 and 9 missed together.** Our second study had scaled the whole gas push in a straight line with the fuel. With a cycle run for each setting, 10 % more fuel gives only about 8 % more work, because it is burnt late, and its push comes less at the right moment. The second study's "31 to 39 %" was therefore too good. It is corrected there.

## Weak points

- The shaft line, its limit and its damping are assumed. A real shaft has its own class approval.
- Injection is taken to start at the same moment for all. A crew could also shift the timing; not tried.
- The crankshaft itself was not checked with uneven fuel. Nor was how evenly the real injectors meter: an error of a few per cent per cylinder is of the size of the first step.
- The hot cylinders' piston crowns run about 16 K hotter at 10 %.
- With the crosshead and rod left in, the same trim works as well: 0.85 to 0.59 on the page's case.

## Who had this before

The idea is old. A Mitsubishi patent with priority of 1990 adjusts injection cylinder by cylinder near a torsional resonance, with a six-cylinder ship's engine as its example, and a six-cylinder power-plant engine was calmed that way in a paper of 2008. We know both from search excerpts only; the pages were closed to us. We did not find it used to fill the gap of a cylinder whose gear is out, after a short search in English (`prior.md`). The makers' vibration departments may well have.
