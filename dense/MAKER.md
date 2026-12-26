# The maker's engine: what changes, who does it, in which order (lead, 24 December, 14:28)

The critic (`dense/CRITIC.md`, 35 findings) is right on every point the lead looked up on the drawings: P2 p. 18-27, P2 p. 18-19, P1 p. 16-139. P1, P2 = RT-flex96C-B Marine Installation Manual part 1 and 2 (`~/scratch/exhaust/src/FLEXA1.pdf`, `FLEXB2.pdf`; P1 p. 16-139 is sheet 369, P2 p. 18-27 is sheet 49), T = Technology Review 2007, S = Sulzer RTA96C manual. Our machine becomes the engine on those sheets. Nothing starts again: each subsystem keeps what is right.

## Rules
- `dense/maker.json` (from the surveyor, who builds nothing) holds every number read from the sheets, printed or scaled with its error. Owners take it from there or from `layout.py`, never from memory. Where the sheets are silent, the part is ours and its row says so.
- Two owners never move one thing twice: the lead puts the shared numbers into `layout.py` in one commit; its signal is a line `MAKER = 1`. Before that, do what needs no shared number.
- Turbochargers: the sheets of 14 cylinders show MET83; ours are TPL85-B, sheet P2 p. 18-19.
- `dense/maker.py` lays the solids over the sheets' numbers and fails on what is missing, wrong in number or out of place. Nobody but the surveyor changes it.

## Decisions
| finding | decision | owner |
|---|---|---|
| 1, 30 supply unit | rebuilt: eight fuel pumps in a Vee over cylinder 8, servo pumps on the other side of the gear, pointing along the shaft; actuators as in the alarm list | fuel; gear and shaft: shaft |
| 2, 3 doors, relief valves | one row, one door a cylinder a side; the exhaust-side door of every cylinder carries the round relief valve; upper doors go, plain wall | frame |
| 4 platforms | 3840 fuel, 4230 exhaust, 7000, rail-unit platform 8516, low pedestal at the supply unit; the floor at 2074 goes | gallery |
| 5 engine-room floor | at shaft height, with the pit for the lower engine; what the page wants to show below stays visible in the cut | hall |
| 6, 27 rails | side by side in a box that stands on the upper platform; oil arches lagged | fuel |
| 7 control oil | two electric pumps, automatic filter, common return; the unexplained pilot rail goes unless its owner finds it in print | fuel, pipes |
| 8 local control | flat wall cabinet beside filter and supply unit, gauge board; no levers, no telegraph desk | wiring |
| 9 oil main | leaves the fuel side. CHANGED 14:44 after P1 p. 16-140: the maker's inlet DN350 stands at X 2000, Z 3702, outside the crankcase on the exhaust side, so the main runs outside there, over the doors; no valve in the feed of a single main bearing. The line along the engine is ours and is named so. Servo oil crosses round the free end | pipes, bedplate, frame |
| 10, 11 holding down | 130 bolts, 26 in thrust sleeves, 16 side stoppers, as printed | bedplate |
| 12 free-end casing, 24 turning gear | as drawn | shaft, bedplate |
| 13, 21, 22 crosshead cover, swinging pipes, gland box | one-piece cover 1250 x 615 x 880, 854 kg; arms 980 and 590; gland box after S p. K-15 | running, piston |
| 14 extinguishing pipe | main, branches, inlet DN40; bottles in the hall | pipes, block, hall |
| 15, 16, 17 connections | the maker's list, line by line: size, end, place | pipes |
| 18, 19, 26 bandage, water guide ring, doors to the piston underside | as printed | block |
| 20 main bearing cap | 1350 x 925 x 405 | bedplate |
| 23 cylinder lubrication | Pulse system only: one row of quills, as T p. 18 has it | block |
| 25 cooler insert | SAC247F, 2809 x 1738 x 885; compare the way of the air first | air |
| 28, 31 valve | section and 3050 kg of S p. K-12; spring air below the alarm limit | valve |
| 29 rows | the right word for their proof | each owner |
| 32 to 35 order | rails emptied and gas shut off first, gear locked, tie rods checked and not loosened, measuring and new seals named, putting together with its own steps | order |

The maker draws the connecting rod's way out on the driving-end view of P2 p. 18-27 (thin dash-dot lines, fuel side, clear space at least 5100 from the middle): that is how it leaves. It was the largest open move.

## Order of building
1. no shared number needed: holding down, bearing cap, crosshead cover, bandage, water guide, quills, valve, rows, order's steps 32 to 35;
2. after `MAKER = 1` and the new turbocharger places: frame, shaft, bedplate; then fuel, air, exhaust; then gallery; then pipes; then hall and wiring;
3. then the whole-engine check, `maker.py`, `ends.py`, `pull.py`, the order proof, and only then final pictures.

**`MAKER = 1` stands in `layout.py`.** Step 2 begins: frame, shaft, bedplate, fuel now; air, turbo, exhaust with their own commit; then gallery; then pipes; then hall and wiring.
