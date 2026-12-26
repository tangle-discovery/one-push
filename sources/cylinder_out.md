# Running with a cylinder out of action: what the makers' documents say

Read from the pages themselves. "OM" is the RT-flex50-D Operation Manual of Winterthur Gas & Diesel: the same maker and the same common-rail family as our engine, but 500 mm bore, not 960. No operation manual for the 96C itself was found. The 96C's own installation manuals say little about this, but they list the same tools under the same numbers. Links to all documents are in `knowledge.json`. PDF page numbers are given because the OM numbers its pages by chapter.

## Short answer for the page

- A wrecked piston or liner: the piston comes out with its rod. **The crosshead and connecting rod stay in and keep turning.**
- A broken crosshead, guide shoe or connecting rod: piston, rod, crosshead and connecting rod **all** come out.
- Hanging the piston, rod and crosshead in the engine and taking only the connecting rod is a third, real case.
- One cylinder of fourteen out: at most **96% of rated speed and 90% of rated power**. For ours that is 98 rpm and 72 100 kW.

## 1. The cases

Two chapters of the OM cover this. Chapter 0540-1 (2010-2011) sorts by what is broken. Chapter 0580-1 (2022) lists five procedures.

| Case | Out | Stays | Exhaust valve | Blanked or shut off | Where |
|---|---|---|---|---|---|
| Fuel cut only | nothing | everything, moving | keeps working | nothing; injector plugs pulled | 0510-1 p.1 (PDF 135); 0580-1 proc. 1 (PDF 181) |
| Compression off | nothing | everything, moving | locked open | starting air main and control pipe; cooling water closed, drained if needed | 0580-1 proc. 2 (PDF 181) |
| Valve shut, piston moving | nothing | everything, moving | closed | nothing: water and piston oil must stay on | 0580-1 proc. 3 (PDF 182) |
| Piston removed | piston, piston rod, gland | crosshead and connecting rod, moving | closed | starting air pipe; gland hole; top of the crosshead; cooling water if necessary | 0540-1 s.2, fig. A (PDF 165-166) |
| Hung | connecting rod | piston, rod, crosshead, hung still | closed | starting air main and control pipe; oil supply; cylinder oil to zero | 0580-1 proc. 4 (PDF 182-183) |
| All gear removed | piston, rod, gland, crosshead, connecting rod | crankshaft only | closed | the same, and the gland hole | 0540-1 s.3, fig. B (PDF 165, 167); 0580-1 proc. 5 (PDF 183-184) |

Exact words:

- When only the piston goes (PDF 165): "Piston cracked or leaking", "Serious damage to piston and/or cylinder liner", "Damage to piston rod gland and/or piston rod".
- When all the gear goes (PDF 165): "Defects to crosshead or guide shoes", "Connecting rod bearing badly damaged", "Defects on crosshead pin or on connecting rod".
- Exhaust valve (PDF 165): "The exhaust valve remains closed in the following emergency operation."
- Starting air (PDF 165): "Remove inlet bend 7 from starting air pipe 6 and fit blank flange 8 (tool 94831)". "Remove control signal plug 12 from the starting valve."
- Gland hole (PDF 165): "Fit cover plate 9 (tool 94345d) in place of the piston rod gland." In procedure 5 (PDF 183): "Blank off the stuffing box opening with two plates."
- Crosshead left turning (PDF 165): "Mount cover and lifting plate 10 (tool 94324) onto the crosshead."
- Oil, all gear out (PDF 165): "blank off oil supply 'OS' for piston cooling and for crosshead lubrication by means of flange 11 (tool 94337b)."
- Oil, bearings still in use (PDF 180): "If the cross-head and crank pin bearings are operative, the oil inlet to the cross-head must remain free."
- Hung (PDF 182): "Cylinder cut out while the piston, piston rod and cross-head are suspended in the engine and the connecting rod is out".

**Scavenge ports.** Neither chapter blanks them, and figures A and B show them open in the bare liner. Our reading: the shut exhaust valve keeps the air from going up and out, and the plate over the gland hole keeps it out of the crankcase.

**How the gear is hung.** The OM does not say. It only tells the crew to look at "the temporarily secured parts". The RTA96C installation manual lists four retaining pins, tool 94323, "to prop up crosshead guide shoes when removing or fitting a connecting rod or a crosshead" (p.J-18, PDF 294). That the same pins would hold the crosshead at sea is our guess.

**The 96C has the same kit.** RTA96C Marine Installation Manual, chapter J, standard tools:
- 94324 cover and lifting plate "to the crosshead", 146 kg (p.J-18, PDF 294)
- 94345d cover plate "for covering bore of the gland box in the cylinder jacket (when piston and gland box are removed)", 79 kg (p.J-23, PDF 299)
- 94831 blind flange "for blanking off starting air pipe during emergency operation" (p.J-38, PDF 314)
- 94832 nut and pin "for plugging starting valve control pipe during emergency operation" (p.J-38, PDF 314)

**Weight taken out of ours** (masses in `params/engine.json`): piston with rod 5.5 t; crosshead with shoes 7.5 t; connecting rod 7.9 t. Piston case 5.5 t, all gear 20.8 t.

## 2. Limits

**Load.** OM 0580-1 fig. 1, "Allowed load during cylinder cut out" (PDF 185), is an image; these figures were read by eye. It has rows for 4 to 14 cylinders. The row for 14:

| | Speed, % of rated | Power, % of rated | Ours, at 102 rpm and 80 080 kW |
|---|---|---|---|
| One out | 96 | 90 | 98 rpm, 72 100 kW |
| Two out, left table | 87 | 67 | 89 rpm, 53 700 kW |
| Two out, right table | 89 | 70 | 91 rpm, 56 100 kW |

There are two tables side by side and nothing says how they differ. For one out of fourteen they agree. A small engine suffers far more: with one of four out it is 67% speed and 30% power on the left, 77% and 45% on the right.

Our check: if thirteen cylinders each keep their full mean pressure and the propeller takes power as speed cubed, speed is the square root of 13/14, 96.4%, and power 89.5%. That is the maker's row. So one lost cylinder does not ask more of the other thirteen. With two out the same sum gives 92.6% and 79.4%, and the maker allows less, so something else sets that limit. The page does not say what.

**The figure is not a blanket permit.** "For procedures B, D and E, always contact WinGD for a case specific calculation of allowable output and possible barred speed range." (PDF 180.) The five procedures carry no letters on the page; in list order B, D and E are compression off, hung, and all gear out.

**Compression off has its own limit** (PDF 181): "the engine speed must stay 55% of the maximum continuous rating speed. Additionally, the overspeed level of the engine must be lowered to 80% of the continuous rating speed." When manoeuvring "the engine speed can be raised for 10 minutes to 80%". The page gives no reason. Our reading: with no gas to push back, the connecting rod alone must stop the rising piston. For ours that pull at top dead centre is about 2 500 kN at 102 rpm and 670 kN at 55% (12.9 t of piston, rod and crosshead, crank 1.25 m, rod 2.9 m, gas forces left out).

**Time.** "Running the engine under special running conditions for more than 2-5 days can damage the engine." (PDF 179.) And "the engine can still be run as long as only 1 or 2 cylinders are not working".

**Exhaust temperature.** "may on no cylinder exceed the maximum limit of 515 C" (PDF 165). The 96C has the same figure of its own: RT-flex96C-B installation manual part 2, p.17-13 (PDF 13), after each cylinder: alarm at 515 °C, slow-down at 530 °C after 60 s; alarm if one cylinder is 50 °C off the others, slow-down at 70 °C off after 60 s. Our reading: a cylinder without fuel runs far colder than its neighbours, so this deviation guard will trip unless the crew deals with it. Neither manual mentions that.

**Vibration.** No limit in mm/s or MPa is given for a cylinder out, in any document opened.

## 3. Vibration, barred speeds, the worst cylinder

- OM (PDF 179) lists what gets worse: "Increase of torsional vibrations", "Increase of stress on the Crankshaft", exhaust temperature, thermal load, surging.
- OM 0500-1 (PDF 133): speed and power "have to be reduced under observation of any barred speed range where critical speeds exist."
- RT-flex96C-B installation manual part 1, section 5.4 (PDF 57): a dangerous resonance "has to be passed through rapidly (barred speed range)". It is about the whole engine; a cylinder out is not mentioned.
- "If 2 or more cylinders are misfiring, Contact WinGD immediately." (PDF 179.)
- **Which cylinder is worst to lose: not found.** The OM leaves it to the maker's calculation. Any ranking on our page comes from our own shaft model, on an assumed shaft line, and should say so.

## 4. What the hands know

- **Open the crankcase twice.** After 15 minutes of running, and again after 60: "The bearings", "The temporarily secured parts", "The oil flow through bearings", "The tightness of blanked-off openings" (PDF 181-184).
- **Cooling and the valve go together.** Valve shut and piston moving: "The cylinder cooling water and piston cooling oil must not be cut off." (PDF 182.) If the water has to be shut, because of a crack, the valve must be opened: "there is a risk of overheating the combustion chamber by compression heat." (0545-1, PDF 169.) Air squeezed every turn heats the chamber with no fire in it.
- **Keep the exhaust valve working if only the fuel is at fault.** "If possible the exhaust valve shall always remain in operation." (0510-1, PDF 135.) A dead valve "may cause the turbochargers to surge." (PDF 181.)
- **Pull the plugs too.** The screen command is not enough: "For safety reasons the plugs must be disconnected from the pre-control valves" (PDF 135).
- **Turn the cylinder oil down, and write down where it was.** "For a later restoring, the previous settings must be noted." (PDF 135.)
- **It may not start again.** The shaft can stop where no working piston can take starting air. Start it briefly the other way, or use the turning gear (PDF 133, 179). With fuel cut but starting air left on, "the engine remains fully maneuverable" (PDF 179). Warn the bridge that reversing will be poor (PDF 133).
- **The noise to listen for is surging,** "a loud sound", with the scavenge pressure gauge swinging; slow down (PDF 133).
- **After running with the valve open, check its seat** for "hard dirt deposits" before use (0520-1, PDF 156).
- **After an overpressure, check the crank marks** before deciding to run on (0546-1, PDF 171).
- **Cutting a cylinder can be a cure.** For a hot piston from ring blow-by: "Cut out injection of affected cylinder for a while" (0840-1, PDF 249).
- **The rival maker:** before running with a cylinder cut out and its valve fixed open, check the screws holding the piston crown to the rod. If one is bent or there is a gap, it "is NOT allowed" until the crown is replaced (MAN service letter SL2023-747, work card p.6, PDF 8). The risk is the crown breaking off its rod.

## Not found, not opened

- The 96C's own operation manual, and any text on hanging the gear.
- MAN's operation manual chapter 704-04. A search excerpt (page not opened, host blocked) shows the same cases, the same 55% speed and the same call to the builder for cases B, D and E. The letters in the OM's note probably come from there.
- MAN service letters: 34 were fetched and searched by word. Only SL2016-626 and SL2023-747 speak of running with a cylinder cut out; both carry the same work card, in two issues.
