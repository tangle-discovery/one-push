# The flow in one cylinder: begun, not finished

A three-dimensional, compressible flow calculation with moving piston and moving exhaust valve, for one cylinder of the engine at full load (102 rpm). The shapes come from the solids in `dense/out`. The same solver, mesher and settings are tried on a published experiment. Nothing here has been built or measured by us.

**How far it got:**
- **The published experiment is through to the end on one mesh**, the rough one. Its misses are below, worst first.
- **The two finer meshes were not finished.** They reached 148.5 degrees (coarse) and 134.2 degrees (medium) of 280. So nobody knows how far the result depends on the mesh.
- **The engine itself ran on the rough mesh from 120 to 192.5 degrees only**: exhaust blow-down and about two thirds of the time the scavenge ports are open. No compression, no burning, no full turn. Its mass check **failed**: 38 g are missing, our limit is 5 g.
- There is therefore no moving gas on the page, no trapped mass, no scavenging or trapping efficiency and no comparison with the cycle model from this calculation.

The rest of this file says what was set up, what came out, and how to go on.

## What is solved
- **Equations:** mass, momentum, enthalpy and three gases (air that came in during this turn, air from before, burnt gas), Reynolds-averaged, with the k-epsilon model and wall functions. OpenFOAM 2412, solver `sprayDyMFoam` with its spray switched off; pressure and velocity coupled in 2 outer loops of 3 pressure steps; first order in time, second order limited in space for velocity, energy and gases, first order for turbulence. Ideal gas with heat capacities that change with temperature. Settings: `setup.py`.
- **Correction to the solver package.** As shipped, version 2412 gets friction wrong in flows with a z direction. Another crew found it; `validation/lid.py` shows it for our solver: a lid-driven box gives a back flow of 0.224 of the lid's speed in all three orientations when corrected, and 0.236 standing in x-z as shipped. All results here use the correction.
- **Burning would be prescribed, not computed** (set up, not reached with the shapes of today). The burning rate is the cycle model's. Fuel vapour appears as burnt gas and heat in three clouds at the injectors that drift round with the swirl. Total heat and its timing are given; where the gas is hot is therefore a guess in shape. No spray, flame chemistry, soot or radiation.
- **Movement.** The cells of the cylinder stretch with the piston and the valve; their number stays the same. The seat is closed by a wall and opened by swapping two meshes with the same cells (1 mm lift is "shut"; the timing is shifted to keep the lift's integral over time). Ports are covered by the piston cell by cell through a partly open interface.

## Shapes
`geometry.py` cuts the solids of liner, block, piston, valve, cage and cover and writes `geometry_engine.json`: 32 ports, 6068.6 to 6220.6 mm high, 18.1 degrees to the radius; scavenge space of one cylinder 3.13 m3; compression ratio over the full stroke 18.37. Run it again after a change to the machine, and the meshes follow.

**The gas way through the valve** follows the maker's section of the RTA96C (Marine Installation Manual, page K-12), the older sister engine of the same bore; it was measured there by the lead of the solids, to about 1 mm in radius or 1 % in area. Narrowest place at full lift: 0.121 m2 inside the cage. The lift of 140 mm is assumed, not printed. `geometry_engine.json` holds a mark of every solid that touches the gas; `check.py` says when one has changed since.

**One way for the gas and nothing else.** The moving mesh is round about the spindle and reaches up to 9037 mm; from there the cage leans over to the exhaust side and a fixed mesh follows its real shape. `geometry.py` stops if gas lies in the cooling-water space behind the wall or if the areas on both sides of the joint differ by more than 1 %. `check_mesh.py` then measures the finished mesh: areas at the joints, the volume of the cylinder through the turn against bore, stroke and compression ratio, and that the gas has no opening but the inlet and the outlet. The numbers are in `result/mesh-check-*.json`.

Left out: the vane wheel on the valve spindle, injector tips and small bores of the cover, the space under the piston inside the liner, leakage past the rings. The gap between piston top and liner is kept as volume only.

Coordinates are the workshop's, which are the **mirror image** of the real engine. `dense/real.py` converts; the sense of swirl turns with it. No source we opened states that sense for this engine family, so it is ours.

## Boundary values
| what | value | from |
|---|---|---|
| scavenge air | about 3.65 bar, varying over the turn, 311 K | cycle model in `model/`, through `boundary.mjs` |
| exhaust receiver | about 3.09 bar, varying, 699 K for back flow | same |
| state at exhaust opening | 9.15 bar, 996 K, swirl at 3 times engine speed (assumed) | same. The model used is the one of commit e916b48. The start is guessed; how much the guess matters is not known, because no second turn was run |
| valve timing and lift | opens at 120, closes at 262.2 degrees | same |
| fuel and burning rate | 0.1606 kg a turn | same |
| wall temperatures | crown, valve, cover and liner by height | same |
| turbulence of incoming air | k 4 m2/s2, epsilon 60 m2/s3 | assumed |

## The experiment
Research engine MAN 4T50ME-X (bore 500, stroke 2200 mm) at 25 % load, 77.5 rpm: cylinder pressure, and velocity along and round the cylinder from particle images at 195 mm radius. Source, opened: Nemati et al., SAE 2020-01-2012, accepted version, table 1 and figures 1 to 4. Read off the figures by `validation/digitise.py`; reading error 0.01 bar, 0.3 m/s (axial), 0.15 m/s (round), 0.3 degrees.

**Opening time of the exhaust valve: not published, fitted.** Neither paper on this engine that we could open prints a lift curve. `validation/fit_opening.py` fits the time to the measured pressure from 128 to 147 degrees and to nothing else: **27 ms, band 25 to 30 ms**. The fit starts from the measured pressure at the opening, 3.85 bar, which was read by hand off figure A.2a of Nemati et al., Applied Thermal Engineering 216 (2022) 119037 (reading error 0.03 bar, 0.3 degrees). The measured pressure curve was used for the fit, so **it is not counted among the curves that agree**, not even after 147 degrees, where the fit did not look; its miss there is given all the same. The test is what the fit never saw: velocity along and round the cylinder from 130 to 250 degrees. How much a wrong opening time within the band of 25 to 30 ms would move the misses is **not shown**: those runs were not made.

**The misses, worst first** (computed less measured, at the 13 measured angles from 130 to 250 degrees; picture `view/plots/validation.png`):

| rough mesh, 63,695 cells | worst | root mean square |
|---|---|---|
| velocity round the cylinder | +7.1 m/s at 250 degrees, -6.8 at 170 | 3.1 m/s |
| velocity along the cylinder | +5.8 m/s at 150 degrees, +5.7 at 240 | 3.5 m/s |
| pressure after 147 degrees (curve used for the fit, not counted as agreement) | -0.26 bar at 279 degrees | 0.10 bar |
| mass lost at two joints of the mesh | 1.4 g at the ports (0.15 % of the flow), 1.5 g in the cage (0.16 %) | |

What the unfinished meshes can add is little: velocity along the cylinder at 130 degrees is 3.8 (rough), 5.4 (coarse, 219,611 cells) and 5.1 m/s (medium, 506,714 cells) against 6.5 measured; at 140 degrees 53.6 (rough) and 51.9 (coarse) against 51.4. The hard part of the test, from 150 degrees on, neither of them reached.

- **Late in the turn the computed gas keeps turning too fast** (16 to 17 m/s where 10 to 11 were measured at 240 and 250 degrees). At 250 degrees that is just outside the printed scatter.
- **At 170 degrees the fresh, turning air reaches the measuring sheet later than measured**, the computed speed gets to the 16.2 m/s measured there only at 178 degrees. The authors' own calculation misses the same point by -7.4 m/s.
- **From 240 degrees on the pressure is 0.08 to 0.26 bar too low.** Cause not known. Not checked: the closing time of the exhaust valve, which is not published either and is our assumption (50 ms).
- For comparison, the authors' own calculation (read off the same figures): 4.3 m/s root mean square along the cylinder (140 to 250 degrees) and 3.8 round it (150 to 250). Ours over the same angles: 3.5 and 3.4. That is no proof of a better model: our valve opening was fitted.

Also not printed, and **assumed or worked out by us**: port width 32.5 mm, valve lift 65 mm (from the drawing), closing time 50 ms (assumed), clearance volume, gas temperature at exhaust opening 885 K (from the trapped mass), wall and inlet temperatures. The angle at which the measuring sheet stood round the bore is not given either: we show the mean round the bore and the range. The paper cited there for the measurements themselves (Hult et al., SAE 2014-01-1173) could not be opened, so its own error margins are missing here.

## Meshes
Same input and settings for all. Experiment: rough 63,695 cells (finished), coarse 219,611 (to 148.5 degrees), medium 506,714 (to 134.2 degrees); a mesh of 1.55 million cells was planned and not begun. Engine: rough 47,322 cells (to 192.5 degrees); the finer ones were not run. Cells across the open valve gap: 6, 8 and 11 on rough, coarse and medium.

## Mass lost at two joints of the mesh: a failed check
On the engine's rough mesh, from 120 to 192.5 degrees, **37.7 g of gas go missing; our limit, set before the run, is 5 g.** The cylinder itself keeps its mass to 0.014 g. The loss sits where the moving mesh meets the fixed ones: 19.0 g at the scavenge ports (0.66 % of all the gas that went through, both ways counted) and 18.7 g in the valve cage (0.57 %). The place is measured (`check_joints.py`), the cause is not known. Nothing is corrected for it.

## How well the energy closes
Tried on this computer with the earlier shapes, on the rough engine mesh from 300 to 420 degrees, compression and burning: the energy unaccounted for grows by 22 kJ, 0.33 % of the fuel's heat. Which pressure of a time step is counted for the work on the piston alone moves this by 14 kJ (with the pressure at the end of each step it stays within 8 kJ either way), so more than half of it depends on that choice. The rest was not traced.

An earlier version recorded the heat through the walls one step late, after the wall function had been evaluated again; it jumped by up to 8 MW for single steps and spoilt the same balance by 59 kJ. It is now taken with the values the energy equation used (`lib/flowEngine.C`). The first turn on the rough engine mesh (`result/e-rough-old-valve.json`, shapes of before 14:53 on 24 December, kept only for comparing the two valves) still has the old record.

## What a stranger needs
- **OpenFOAM 2412** and **the friction correction** (`lib/transpose.C`). `bash lib/build.sh` compiles the correction and our additions with any C++17 compiler; `FOAM_ENV` names the folder of the OpenFOAM installation. As shipped, version 2412 gives other results.
- `lib/foam` starts OpenFOAM the way our computers have it, inside a micromamba environment named `foam`; `SHOP` names the folder that holds it. With another installation, change the last line of that file: it has to run the command with the correction loaded first (`LD_PRELOAD`).
- Python 3 with numpy, scipy, matplotlib, shapely, Pillow and manifold3d, and Node. `~/shop/env.sh`, which our scripts load, is skipped where it does not exist.
- A machine with some tens of processors and days of time, see the next section.

## How to go on
The restart states are kept outside git, each in two places: `flow/state/` and a second copy. `farm/run.sh` takes a state up again.

| run | goes on from | still needs, estimated from the measured pace |
|---|---|---|
| experiment, coarse | 148.5 degrees | 4 to 6 hours on 16 processes |
| experiment, medium | 134.2 degrees | 12 to 18 hours on 24 processes |
| engine, rough, to a full turn | 192.5 degrees | not estimated afresh; its first 72 degrees took one hour on 4 processes |
| engine, coarse, one turn | from the start | about 11 hours on 16 processes |
| engine, medium, one turn | from the start | about 27 hours on 24 processes |

First find out why gas is lost at the joints. The engine's rough run used shapes cut on 24 December from the valve of 20:01; cut again from the valve of 21:10 the gas way was the same. For the later builds (valve 23:01, cover 23:02, block 23:22, piston 23:37) the owners of those parts report that its walls did not move; our own comparison, `compare_shapes.py`, has not been run on them.

## Files
`run.sh` is the whole plan, not all of it run; `check.py` checks the committed results in seconds and **fails today**, because the engine has no full turn and the mass check is not met. `breathing.py` (air against the cycle model) and `film.py` are written and have no result. `mesher.py`, `case.py` meshes; `march.py` runs and restarts; `reduce.py` curves and page files; `film.py` volumes for the film; `plots.py` pictures; `lib/` our additions to the solver (piston and valve motion, burning, wall heat record). Raw cases stay out of git.
