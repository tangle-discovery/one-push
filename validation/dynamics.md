# Dynamics, structure and wear against outside numbers

**The shaft and what runs on it are in `validation/engine/crank_train.md`** (`python analysis/engine/train.py`, checked by `analysis/engine/check.py`): forces, masses, the stiffness of a throw, twisting speeds and the press fits, all from the present solids. No strength of the fillets, no oil film and no wall temperature is given; `dense/LIMITS.md` says why. Below is the rest: the guide moments, the ship, the wear. The ship and failure studies use the published and assumed masses in `params/`, not the solids.

Every row says whether the number was free, fitted or shared. Run `node analysis/check_dynamics.mjs` for the drift check (5 s).

## Corrected on 25 December 2026: what lies on the crosshead

`model/dynamics.js` used to put all 17,960 kg that go up and down on the crosshead pin. About five tonnes of that are the upper end of the connecting rod, which hangs below the pin. An outsider's recount found it (`validation/recount`). The rod is now a body of its own, with the printed weight and the balance point and inertia of our solid. At full load, tonnes:

| | before | now | recount | from the solids (`crank_train.md`) |
|---|--:|--:|--:|--:|
| gas on the piston, most | 1055 | 1055 | | |
| foot of the piston rod, most | not given | 950 | about 940 | |
| crosshead bearing, most | 716 | 810 | 809 | 818 |
| guide, most | 113 | 104 | 105 | 102 |
| crankpin, most | 672 | 683 | | |
| most loaded main bearing | 472 | 476 | | |

The guide is 2.3 % above the sum from the solids, because the maker's weights used here are 3 to 6 % above those of our solids; with the weights of the solids both codes agree to better than 0.001 % (`analysis/engine/check.py`). At 75 % load more lies on the crosshead bearing than at full load, 852 t, because the peak pressure is held and the iron moves more slowly.
Mean torque, power, free forces and free moments did not change. The third-order guide moment of the 14 cylinders fell from 3.59 to 3.23 MN m and is now further below the printed 4.58; the frame's shaking changed by 1 % or less, the twist of the line shaft by less than 1 %.
The shaking forces still use 17.96 t and 40 % of the rod turning, because that is what the maker's printed moments ask for. Our own rod would give 17.24 t and 46 %: 4 % less second-order force, 1 % less for a cylinder taken out. That difference is not explained.

## Never used to choose anything

| What | Ours | Outside | Where from | Verdict |
|---|---|---|---|---|
| Crosshead pin lift stops when one of four turbochargers is cut out | lifts above 61 rpm with all four, above 67 with one off; with a tenth less or more mass 65 and 59, 100 and 62 (`node analysis/frontier/crosshead_reversal.mjs`) | rival maker's letter SL2016-613: the pin stops lifting under cut-out | read by the sources lead | hit in direction; no published speed |
| Lateral stays needed on 14 cylinders | without stays 41 mm/s r.m.s., worst order in zone II; with, 23 and zone I | RT-flex96C-B manual Table 5.3: "needed" | same | agrees, but the frame frequencies are assumed and one was re-estimated after a survey hit it |
| Diesel-oil liner wear, 1955 engines | 0.19 mm/1000 h at BN 2, 0.072 at BN 5, 0.028 at BN 10 (0.7 % S assumed) | 0.10 | The Engineer, 4 Feb 1955, through the history lead | cannot say: the oil's BN and the sulphur are not printed, and they decide the answer |
| Cut in wear from alkaline oil, 1956 | 90 % (`analysis/frontier/liner_history.json`) against plain oil taken as BN 2 | 70 % claimed | same | too strong, with the same doubt |

## Fitted, so not evidence

- Crank angles of the 14-cylinder engine: 13 angles on 24 table numbers, chi2 3.4; the next different order found scored 794. H4 is not a hold-out: it shares its phase sum with F4V, which is in the fit.
- Guide-force harmonics of orders 6 to 14. The cycle lead used them to slow the injection, so they no longer test the cycle model. Order 10 (2.0 times the table) was left out of that fit.
- Liner wear at full load: 0.030 mm per 1000 h of rubbing at the top ring, where the wall is above the acid dew point, and at most 0.010 of corrosion just below it (both numbers assumed inside published bands).
- The ceiling on corrosion, 0.34 mm per 1000 h. It was set on the 1955 boiler-oil figure with an oil of BN 2 assumed. The source says only "detergent cylinder oils". Without the ceiling that case gives 4.1 mm at BN 2, 2.2 at BN 5, 1.1 at BN 10, 0.42 at BN 20 and 0.20 at BN 30, against 0.36 measured. So the ceiling is needed only if the oil was weak, and that is not known.
- Rod length 2900 mm and reciprocating mass 17.96 t come from the moment tables. The section drawing reads 2870 mm and disagrees.

## Weak points, with the number

- **Crown temperature is not to be shown as a real one.** The oil side rests on one assumed number, 2500 W/m2K for the oil thrown up the bores (`crown_oil_h` in `params/structure.json`), and the cycle model on one assumed resistance for the whole wall (`R_crown`, 0.0009 m2K/W). Neither knows the drawn jets, their length or their distance from the crown. A measured crown temperature together with the piston-oil heat of the same engine would settle both.
- **Tie rods**: the published 1220 kg rod is 144 mm thick, so joints open below about 304 MPa of preload. We assume 400 (margin 1.32). The joint opens if the rods run 160 K hotter than the frame, or lose 4.4 mm of 18.1 mm total stretch.
- **Ship**: every hull, deckhouse and frame frequency is assumed. Responses are averaged over +/-10 % and +/-20 %.
- **Wear at part load**: 0.23 mm per 1000 h at 50 % load and 0.24 at 25 % on 2.7 % sulphur, BN 70. A maker's guide calls 0.03 to 0.10 normal, so this is too much corrosion for an engine that is looked after. It is also fragile: before the wall heat changed, the same law gave 0.10 and 0.11. Trust the direction (cold wall, more sulphur, less oil are worse), not the size.
- **Cylinder numbers**: the table cannot tell the crank angles from their mirror image, end for end or in time. No opened source prints the firing order.
- Axial vibration of the crankshaft, which every one of these engines has a damper for, is not modelled.
