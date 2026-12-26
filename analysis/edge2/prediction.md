# Prediction, committed before the first run

24 December 2026. Nothing below has been computed by program. It is hand arithmetic on published masses and on the firing angles in `params/dynamics.json`, plus judgement. What I had already seen is listed in `prior.md`. This file is not edited after the run; any remark is added underneath with a date.

Cylinder numbers are those of our files (1 at the free end). The angles fit equally well read backwards, so the maker's number may be n or 15 - n.

## The arithmetic I start from

Take all the gear out of one cylinder at 102 rpm (w^2 = 114 /s2, crank 1.25 m).

- The healthy engine is balanced to about nothing, so the free force afterwards is what the lost gear used to supply. Up and down: 17.96 t of reciprocating plus 3.16 t of rod end that turns with the crank, together 21.1 t x 142.6 m/s2 = **3.0 MN**. Sideways: 3.16 t, **0.45 MN**. Twice per turn: 17.96 t x 0.431 x 142.6 = **1.1 MN**.
- That force is the same for every cylinder. Only its lever changes. The cylinders stand 1.3 to 11.4 m from mid-engine, so the first-order moment is **3.9 MNm for 7 and 8, 34 MNm for 1 and 14**.
- Two gaps cancel once per turn if their cranks point opposite ways. From the angle table, seven pairs lie within 3 degrees of opposite: **1-12, 2-13, 3-14, 4-10, 5-9, 6-11, 7-8**. Every cylinder has exactly one such partner. 7 and 8 are neighbours.
- Twice per turn those same pairs add up: 2.2 MN. So the second gap trades a slow push for a faster one.

## Claims, with ranges and what would refute them

| # | Claim | Range | Refuted if |
|---|---|---|---|
| 1 | Free force, once per turn, 102 rpm, any one cylinder | 2.9 to 3.1 MN, spread between cylinders under 3 % | outside |
| 2 | First-order moment ranks the cylinders by distance from the middle: 7 and 8 best, 1 and 14 worst | 3.5 to 4.5 against 33 to 35 MNm | another order |
| 3 | Thirteen at rated fuel per stroke, on the propeller curve | 98.3 rpm, 71 to 72 MW (the maker's 96 % and 90 %) | off by more than 1 rpm |
| 4 | Thirteen pushed by the governor | reach 102 rpm with 7 to 10 % more fuel per stroke each, exhaust 15 to 50 K hotter | they cannot, or exhaust rises less than 5 K |
| 5 | Shaft stress over its continuous limit at 98.3 rpm, by cylinder | 0.6 to 1.15; worst over best 1.2 to 2.0 | outside |
| 6 | The shaft, not the fuel, sets top speed for | 1 to 7 of the 14 cylinders | 0, or more than 9 |
| 7 | The speed band to avoid with one gap is at the top, from about 98 to 104 rpm upwards, with nothing barred lower down | for at least 11 of 14 | a barred band below 90 rpm for 4 or more |
| 8 | Best single cylinder to lose, all things counted | 8, or else 7 (75 % sure) | neither |
| 9 | Balance weight on the empty crankpin: 12 t cuts the vertical force to 1.3 MN and raises the sideways force from 0.45 to 1.3 MN; no weight does better on the larger of the two. What fits in the crankcase is 3 to 6 t and takes off 15 to 28 % | as stated | the best weight takes off more than 65 % |
| 10 | Uneven fuel, +/-10 % at unchanged power: shaft stress down by 25 to 60 % at the worst speed, free forces not changed at all | as stated | under 15 % |
| 11 | With that trim no cylinder's loss breaks the shaft limit up to 102 rpm | 65 % sure | any still over |
| 12 | Pair 7-8: once-per-turn force under 0.1 MN, moment 7 to 9 MNm, twice-per-turn force 2.1 to 2.3 MN | as stated | outside |
| 13 | **Bridge motion at the same speed, two gaps (7-8) against one (7 or 8), over ships drawn at random.** Unweighted: median ratio 0.3 to 0.7, smaller in at least 80 % of ships. Weighted as people feel it: median 0.45 to 1.0, smaller in 60 to 95 % | as stated | the pair is worse in more than half the ships, either way |
| 14 | For the wide pairs (1-12, 2-13, 3-14) the bargain is doubtful: smaller in 40 to 85 % of ships | as stated | outside |
| 15 | Shaft with a pair out: easier at the top (the once-per-turn twist cancels), harder near 70 rpm, where the twice-per-turn twist meets the shaft's own 139 per minute. Peak there 10 to 60 MPa against a limit near 50; a new barred band for at least one pair | 35 % sure of the band | no rise near 70 rpm |
| 16 | Best partner of every cylinder is its opposite in the list above | for at least 11 of 14 by ship motion | fewer than 9 |

**The guess itself.** Yes: removing a second, healthy cylinder shakes the ship less than one gap, for the right pair, in most of the ships we can imagine. 75 % sure. I expect it still not to be worth doing. It costs a second cylinder's power (the maker allows 87 to 89 % speed with two out against 96 % with one), and slowing down with one gap may buy the same quiet for less. I give 50 % that at the *same ship speed*, the pair's own limit, the pair is calmer in most ships and yet no captain would choose it.

## How it will be done

- `model/dynamics.js` and `model/cycle.js` as they stand, from a pinned commit. One cycle per speed on the propeller curve, thirteen (or twelve) cylinders carrying the whole load, on four turbochargers sized for fourteen.
- My own solver for the shaft, because `torsion()` cannot take a different fuel per cylinder. It must agree with `torsion()` to 0.1 % wherever both apply, or I stop.
- Forces and moments first. The ship enters only as a range: at least 200 imagined ships, frequencies of hull, deckhouse and engine frame, mass, damping and engine position all drawn, the same ships for every case.
- Shaft uncertainty: length 50 to 110 m, diameter 850 to 1050 mm, propeller inertia and damping +/-25 %, steel 500 to 700 MPa.
- Structure, not only size: maker's angles against an evenly spaced order, and the share of the rod that turns.

## Known weakness, before starting

`dynamics.js` has no sideways bending of the hull. It therefore flatters the balance weight, which turns up-and-down force into sideways force. I shall report sideways force beside it and not claim ship motion for the weight. Hull bending and frame movement are linear and small. Nothing here covers the main bearings or crankshaft strength beside an empty throw, the axial vibration of the crankshaft, or whether the makers would allow it.
