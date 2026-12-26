# What did not make it into this version

One line each; the next version builds on this one. What is known and stays is in `dense/LIMITS.md`. Nothing here has been built.

- New main pictures of the final shapes, 3840 wide: `bash dense/finals.sh COMMIT` (about 70 minutes on one card, estimated).
- Film of one cylinder cut open, one turn: the script works on 60 small frames; the full film is not drawn (about 5 hours on four cards).
- Film of one cylinder coming apart: the script works on 6 small frames; needs an order proven on the final solids. Its nearer camera was never drawn.
- Film of the whole engine coming apart, and film into the running crankcase: never drawn.
- Pictures of the side, the lower part and the piston: left out, they look most like renders.
- Order of assembly, examined independently: in a random draw of 90 moves (seed 11) the examiner's own program and our judge agreed for all 90 on whether the way is clear; at 7 places they disagreed on room for the tool (the examiner was right at 6). The whole order was never examined that way, nor room for a hand.
- Bench work at position 4 of 14 (solids of 24 December): liner and expansion piece come apart and together, nothing blocked. Piston with rod (390 pieces) and cover with valve (434 pieces) were never swept with the present rules; the other 13 positions not at all. `python dense/order/bench.py --cyl 4`, a few minutes by estimate.
- 709 of the 845 cards of the parts gave a reason that nobody had tested. An outsider drew 60 of them: 26 were false, 10 claimed too much. The reasons and the lines on how a piece is made are off the page; next time each is held against the solids or a source first.
- Order, one cylinder first: prove it with the rewritten judge, tools included (`dense/order/far.sh` make / prove / home unit), then the whole engine. Main bearing cap past the rod: turn the cap on the way, as the maker's X92DF manual does. Test each reason in the steps by leaving the named piece in place.
- Connecting rod's way out: position 4 passes on the final parts (48 mm of room); the other 13 positions, and putting it back at all 14, not run. Positions 6 to 8 also need the pedestal's outer piece off, 14 the stair flight.
- Full turn of all fourteen cylinders on the final shapes: `python dense/turn.py --all 180 --min 0.3 --cyls 1,2,3 --part c1`, likewise 4,5,6 (c2), 7,8,9,10 (c3), 11,12,13,14 (c4), 0 (rest), then `--join dense/motion_part_*.json`. Estimate 64 processor-hours, about 3 hours as five jobs.
- Flow: first find why gas is lost at the two mesh joints, and run `flow/compare_shapes.py` on the final solids. Then the published experiment: coarse from 148.5 degrees (4 to 6 h, 16 processes), medium from 134.2 (12 to 18 h, 24 processes). Then the engine: rough from 192.5 degrees, coarse about 11 h, medium about 27 h. The states to start from are not in git: `flow/state` here and a second copy; do not clear them.
- Turbocharger oil vent goes down almost a metre to its outlet instead of rising; the display of the control panel stands on the door with no cut-out behind it.
- A program that prints for each card what the shapes say was begun; it fails its own test on liner and support ring and is not in this repository.
- Small breaks known and left: the turbochargers' three gauge pipes stop 2 mm under their dials, the washing pipe 2 mm from its vessel and its nozzle is drawn solid; their sealing-air pipe has no inlet at its lower end; under the exhaust thermometers hangs a gauge stem that leads nowhere; the drain branches of the air receiver stop 1 to 2 mm short.
- Main bearing caps: at bearing 12 no way past the connecting rod was found (straight legs, the cap never turned; that is no proof that there is none). With the rod out, and at the other 16 bearings: not tried.
- Lifting the shaft: the support has no proven way in and scrapes the girders by 0.1 mm when swung under it at cylinders 1, 7, 8 and 14 (shapes of 24 December). The upper casing at the free end does not come off forward and up.
- `dense/film.py apart` and `dense/freeze.sh` want `dense/order/order.json`, the whole engine's untested order, which is too large for the repository: make it first (command in `dense/order/README.md`).
- Order at position 4: 220 blocked moves to cure, first those of cover studs and wiring post (piston), O-rings (liner), one pipe flange (connecting rod), crankpin (guide shoes). The second search for other ways never got time to run.
