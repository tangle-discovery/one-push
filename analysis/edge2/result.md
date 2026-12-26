# One cylinder out of fourteen: which one, how fast, and what helps

24 December 2026. Prediction in `prediction.md`, committed (c4357d2) before the first run. Everything here is computed; no engine test exists to compare it with. Numbers in `result.json`, the few the page needs in `page.json`, model pinned at commit 5d048a2, drift check `node analysis/edge2/check.mjs` (4 s).

## Answer

**Which cylinder hardly matters to the shaft or to an average ship. In one given ship it can matter a great deal, and nobody can say beforehand which way. How much of it you take out matters in all of them.**

*Corrected 24 December, 03:37 UTC, after the third review (F31). We had written "It hardly matters which cylinder", from the middles of 300 ships.*

1. **Which one.** With all its moving gear out, every cylinder leaves the same free force: 2.8 MN up and down, once a turn, at 98 rpm. Only the lever changes. The rocking moment runs from 3.6 MNm (7 and 8) to 32 MNm (1 and 14), nine to one. Comparing the middle of 300 imagined ships for each cylinder, the motion at the bridge differs by only 1.2 to 1. **Inside one ship the spread is far wider:** the worst cylinder shakes the bridge 1.8 times as much as the calmest in the middle case, 5.7 times or more in one ship in ten, 12 times in the worst.
   The ends are the gamble. An end cylinder (1 or 14) was the calmest choice in half of the ships and the worst in 299 of 300, because its rocking moment can cancel the plain force at the bridge or add to it. Going along the engine from 1 to 14, the motion falls and then rises like a bowl in every one of the 300 ships; each hull only puts the bottom of the bowl somewhere else. So the worst is at an end almost by arithmetic. The middle ones, 7 and 8, are seldom the best (8 in 17 ships of 300) and never the worst: 1.2 times the calmest choice in the middle case, 2.5 times in one ship in ten, against 4.2 times for an end one.
2. **How fast.** 98 rpm and 71.7 MW on the usual fuel per stroke. The table in the manual of a smaller engine of the same family allows the same: 96 % speed, 90 % power. Our assumed shaft is just inside its limit there (0.87 to 1.00 of it) and outside at 102 rpm for all fourteen (1.00 to 1.27). To hold 102 rpm the thirteen would each need 10 % more fuel.
3. **The band to avoid** is at the top, not in the middle (`band.svg`). It starts where the speed reaches about 0.72 of the shaft's own frequency (0.65 to 0.80 over 40 shaft lines). For ours that is 98 to 102 rpm. In about half of the 40 lines the shaft, not the fuel, sets the speed. In 15 % it does so below 89 rpm.
4. **What helps**

| Change | Shaft | Free force once a turn | Bridge motion against all gear out |
|---|---|---|---|
| Take out only piston and rod, leave the crosshead and connecting rod walking | 0.74 to 0.92 of the limit at 98 rpm (five cylinders tried) | 0.72 MN, a quarter | 0.29 times in the middle; 0.26 to 0.36 in most; 0.77 at worst (14 cylinders, 300 ships) |
| The same, with 5.5 t bolted to the crosshead in the piston's place | not run | 0.01 MN | about 0.06 times |
| Uneven fuel, +/-10 % at the same power | ~~down 31 to 39 %~~ **down 23 to 32 %** (corrected 24 December, 04:25 UTC, by `analysis/edge3`: we had scaled the gas push in a straight line with the fuel). Still inside the limit up to 102 rpm for every cylinder: 0.96 at worst | unchanged | no change at the bridge |
| 6 t hung on the empty crankpin | unchanged | 2.8 down to 2.0 MN; sideways force stays near 0.4 | 0.8 times, sideways motion not modelled |
| Look for a quieter speed between 78 and 98 rpm | easier | falls with speed squared | 0.41 times at the ship's best speed; from no gain to 0.13 |
| Take out the opposite cylinder as well | down to 0.11 to 0.23 | 0.04 to 0.09 MN | **undecided, see below** |

That the bridge is calmer with the rod left in, in every ship, is arithmetic and not evidence: the once-a-turn force falls to 0.26 and the twice-a-turn force to 0.31 of what they were, whatever the hull. Three hundred imagined ships are not three hundred witnesses.

So: do not lift out what is not broken. The maker's manual already leaves the crosshead and rod in for a wrecked piston. When everything must come out, two things help by our sums: uneven fuel for the shaft and a quieter speed for the ship. No engine has tried the first; the maker asks to be called.

## The guess: a second gap to cancel the first

Every cylinder has one partner whose crank points almost straight away from its own: 1-12, 2-13, 3-14, 4-10, 5-9, 6-11, 7-8. (An evenly fired engine with an even number of cylinders always has such pairs.)

- **For the shaft it works, and better than I expected.** Two opposite gaps twist it hardly more than none. Over 40 shaft lines, up to 94 rpm, the pair 7-8 never passed 0.27 of the limit and the worst pair tried 0.65. Where the shaft is long and thin, twelve cylinders could therefore run faster than thirteen (15 to 28 % of our lines). A luck of the numbers helps: twice a turn the push of the gas and the pull of the iron on the crank are nearly equal and opposite at every speed on the propeller curve. What is left is 6 to 18 % of either. So the twice-a-turn twist I feared near 70 rpm never appears.
- **For the ship it fails my prediction.** I said the bridge would be calmer in at least 80 % of ships. It is calmer in 54 % for 7-8 and in 44 to 53 % for the other pairs. Weighted for what people feel, in about 30 %. The once-a-turn shove is gone, but the twice-a-turn shove has doubled to 2 MN, and a tall bridge answers to that one more readily.
- **That verdict hangs on the ship model.** If the hull has only its first five bending modes, instead of thirteen, the pair 7-8 is calmer in 80 % of ships (68 % as felt), as I had predicted. Changing the hull damping gives 48 to 62 %. For the pair 1-12 the answer stays near even in all of them, 47 to 59 % (29 to 52 % as felt). We cannot settle it. A measured hull could.
- What the pair does do is cut off the worst cases: the motion exceeded by one ship in ten falls from 36 to 22 mm/s.
- It costs a cylinder. Twelve can carry 94 rpm, 63.5 MW; the maker's table stops at 87 to 89 % of speed. And its manual says to call the maker as soon as two are misfiring.

**Found afterwards, not predicted.** Three gaps spread a third of a turn apart cancel both shoves. The trio 6-8-9 is calmer than 8 alone in 92 % of ships. It would cost two healthy cylinders, about 90 rpm. Nobody would do it, but it shows that the arithmetic of balance does not stop at two.

## Prediction against outcome

| # | Predicted | Came out | |
|---|---|---|---|
| 1 | force 2.9 to 3.1 MN at 102 rpm, equal within 3 % | 3.00 to 3.03 | hit (arithmetic) |
| 2 | moment ranks by distance; 3.5-4.5 and 33-35 MNm | 3.9 and 34.3 | hit (arithmetic) |
| 3 | 98.3 rpm, 71-72 MW | 98.3, 71.7 | hit |
| 4 | 102 rpm needs 7 to 10 % more fuel, exhaust +15 to 50 K | +10.2 %, +22 K | fuel just outside |
| 5 | shaft 0.6 to 1.15 of limit; worst over best 1.2 to 2 | 0.87 to 1.00; 1.15 | half: the cylinders differ less |
| 6 | shaft sets the speed for 1 to 7 cylinders | 1 (number 7), by a hair | not a real test: the margin is far below the doubt in the shaft |
| 7 | band only at the top | all 14 | hit |
| 8 | best is 8 or 7 | 8, by a hair | hit, but see point 1 |
| 9 | 12 t: 1.3 MN both ways; 3 to 6 t takes off 15 to 28 % | 1.29 and 1.2; 14 and 29 % | hit |
| 10 | uneven fuel takes 25 to 60 % off the shaft | 31 to 39 %; corrected later to 23 to 32 % | hit, barely after the correction |
| 11 | then none over the limit to 102 rpm | worst 0.86 | hit, on our shaft |
| 12 | pair 7-8: under 0.1 MN, 7-9 MNm, 2.1-2.3 MN twice a turn | 0.04, 7.8, 2.33 | last one just outside |
| 13 | pair calmer in 80 % of ships, 60 % as felt | 54 % and 31 % | **miss, the main one** |
| 14 | wide pairs calmer in 40 to 85 % | 44 to 48 %; 32 to 34 % as felt | hit plain, below as felt |
| 15 | pair twists the shaft hard near 70 rpm | nothing there | miss |
| 16 | best partner for the ship is the opposite, 11 of 14 | 2 of 14 | miss |

Why 13 went wrong: I compared forces and let the ship follow. Force is not motion. A slow shove moves the ship only if a mode sits on it; a shove twice as fast finds more modes to choose from.

## Checks

- My shaft solver and `torsion()` agree to rounding, with and without gaps. My piston-only case and the one the dynamics lead wrote the same hour agree to 1e-4 or better.
- Free force by hand 3.01 MN, computed 3.00.
- Cycles are computed every 3 rpm and interpolated: 0.2 % in shaft stress at worst against a cycle run at the speed itself (four cases).
- A second set of 100 ships gives 59 % and 37 % for the pair 7-8, against 54 and 31.

## Weak points

- **The ship is imagined.** Every hull and deckhouse number is drawn from a guessed range. No absolute motion here can be trusted; ratios better, and the ratio for the pair least.
- **The hull is not allowed to bend sideways** in the model, so the balance weight looks better than it is. 3.2 t on the pin is known to fit (it is the weight of the rod end just removed) and cancels the sideways force. 6 t was not checked against the crankcase, and nobody has said how to bolt it on.
- **The stress limit** is in the form of the class rule, from memory; the rule itself could not be opened. Shaft length, thickness and steel are assumed.
- **Ballast on the crosshead** is our idea, not in any manual we read. Bolting, clearance and guide load are unchecked.
- **Uneven fuel** (figures here are from the straight-line law; the corrected ones are in `analysis/edge3/result.md`) means about 35 K hotter exhaust on the cylinders given 10 % more at full load (cycle model). The maker's alarm is at 50 K off the mean. The best pattern leaves half the cylinders above rated fuel at 98 rpm; with none above rated, at 96 rpm, the gain is still 22 to 26 %.
- **Fuel (added 03:05 UTC).** Against one factory test of a seven-cylinder engine with cylinders cut, known to us only through an independent reader, our cycle model makes the fuel penalty two to three times too small (`validation/cycle/cutout.md`). If that carries over, the thirteen would need 13 to 15 % more fuel per stroke to hold 102 rpm, not 10 %, and on the usual fuel per stroke they would reach about 97 rpm, not 98. That test left the idle pistons moving; with the gear out nothing drags, so this is the pessimistic end. Forces and shaft verdicts do not depend on it.
- **Not computed:** crankshaft strength beside an empty throw, axial vibration, bearing loads beyond the simple split. The crank itself twists harder with 1 and 12 out (53 MPa at 92 rpm against 21 healthy).
- The firing angles are inferred from the maker's moment table and read equally well backwards: our cylinder n may be the maker's 15 - n. The pairs 7-8, 2-13 and 1-12 (as 3-14) survive that; the other three change names.

## What would settle it

One accelerometer on a bridge while an engineer cuts gear out, which nobody will do for us. Cheaper: the maker's own calculation for one ship with all the gear out of one cylinder, or a yard's exciter test of a hull at 1.5 and 3 times a second. The second gap pays only if the hull answers the faster push less than about 1.5 times as strongly as the slower one, per unit of force: it removes 2.8 MN of the one and adds 1.1 MN of the other to the 1.1 already there.

## Who had this before

**Two ships have sailed with a single gap** (found by the history lead after our result). In *The Engineer* of 25 April 1930, p. 469, a Sulzer engineer tells of a passenger liner that ran a voyage with the connecting rod, crosshead and piston of one cylinder out of action: "a free force of 20 tons of the Ist order, but in spite of that, no vibration could be felt in the hull", because her engine speed was far from the hull's own period. Our gap is fourteen times that force, so it does not test our figures. It does support the two things we learned late: force is not motion, and the choice of speed decides (`sources/history/gap-not-felt-1930.txt`).

The other did shake. *Motorship*, May 1923, p. 356: a crew took the piston, crosshead and connecting rod out of one cylinder of a four-stroke engine "but found that there was too much vibration. So they put back the connecting-rod and crosshead", and ran on "and experienced no further trouble whatever" (`sources/history/put-the-rod-back-1923.txt`). That is our advice above, found at sea a century earlier. It is a letter from an engineer who went aboard, with no measurement and no reason given. The rod-left-in case is not in our committed prediction: we ran it later, and the maker's manual already said to do it.

We found no published ranking of the cylinders and no ship's engine balanced by a second gap. Uneven fuel against shaft twist is known from power-plant engines, and opposed pairs from cars and compressors. How little we could search is in `prior.md`.
