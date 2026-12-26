# One push

**[Run it in your browser](https://disco.tangle.tools/posts/ff95a8ec580584d439528023ecec6a28)**

[![The top of the engine: a row of green exhaust valve housings under curved silver oil pipes, the exhaust pipe behind them, yellow handrails on the right](renders/engine.jpg)](https://disco.tangle.tools/posts/ff95a8ec580584d439528023ecec6a28)
*The top of our engine, rendered from our own solids. Not a photograph.*

A Wärtsilä RT-flex96C with fourteen cylinders: 960 mm bore, 2500 mm stroke, 80 080 kW at 102 rpm. Engines of this type drive container ships. This repository holds a digital model of one: every part as a closed solid, the forces and the pressures in it, the order in which it goes together, and one page on which you can touch it.

**Nothing here has been built.** The model is drawn, computed and checked on a computer, by people outside the maker. The main sizes follow the maker's published drawings and tables; brackets, clamps, cable runs, much of the pipework, the insides of the turbochargers and the engine room are our own design in the manner of such engines. Do not build or run an engine from it.

**State of 25 December 2026.** The shapes are final: 160,441 pieces of 6,730 kinds, 2,192 tonnes by our sum, and an engine room around them. At 163 places two pieces still share space, 3.7 mm deep at most (`dense/proofs/final/count.md`). The order of taking apart is not proven yet: tested once on one cylinder of fourteen, 1,371 of 1,606 moves passed, our checker refused 220 (the piston, the liner and the connecting rod among them) and 15 could not be judged. `dense/LIMITS.md` says what is wrong or missing, `NEXT.md` what would come next.

**Open `page/index.html`.** One file, no network. `page/disco.html` is the same page for a sealed frame in a post: no worker, no WebAssembly, nothing stored (`POST=1 node page/app/build.mjs`, test: `node page/test/post.mjs`). Touch any part and it tells you what it is, where its size comes from, and whether it is our own design. A reason is shown only when it was tested in the model, seen in the shapes by a second reader, or found in a source we opened.

## How far to believe it

| | ours | printed |
|---|--:|--:|
| Fuel at full power | 171.8 g/kWh | 171, the maker |
| Fuel at half power | 170 g/kWh | 167.5, the maker |
| Air through the engine, in a hot climate | 6.55 kg/kWh | 7.69, the maker's largest figure |
| Sideways twisting, three times a turn | 3182 kN m | 4577, the maker |
| Weight of a connecting rod | 7.6 t | 7.9, the maker |

27 of 42 predictions of the pressure and heat model fall inside limits that we chose ourselves; 15 miss. `validation/CHECKED.md` lists what misses, worst first, with the likely reason, and what was fitted and therefore proves nothing. The nearest thing to a real test is a published experiment on another engine, computed with the same flow solver: `flow/README.md`.

What is asked of the solids, and by which program:

| Question | Program |
|---|---|
| Do two pieces share space, does one hang in the air? | `dense/meet.py --hall` |
| Is every part one piece? | `dense/onepiece.py` |
| Does every bolt hold in metal or in a nut? | `dense/holds.py` |
| Has every flat gasket metal on both sides? | `dense/seals.py` |
| Does every pipe end somewhere, is every bore open? | `dense/ends.py`, `dense/through.py` |
| Do the sizes agree with the maker's sheets? | `dense/maker.py` |
| Does anything touch while she turns, all fourteen cylinders? | `dense/turn.py` |
| Is the way of a part free when it is taken out? Asked for one cylinder of fourteen, without tools, hands or hoists | `dense/order/once.py` |

Where a program can be started with `--test`, it is first given faults planted by us, which it must find. None of these checks says that the real engine would run.

## Make it again

    bash make.sh --all           # every solid from its source, the checks, the lists, the page
    bash make.sh                 # only what no longer fits its source
    bash make.sh --what          # only says what it would build

Tried from a fresh clone on 25 December: valve, cover, air and frame were built without an error, with as many pieces as in the final files (40,473). The job was then cut off at its time limit, so the shapes were not compared piece by piece. The whole of it in one go was never run.

It needs Python 3.10 with the packages named at the top of `make.sh`, and Node 20 for the page. The solids themselves are not in the repository, because they are made again from it. Sizes shared by several groups are in `dense/layout.py`; those that hang together, such as the stroke and the levels above it, have to be changed together. `dense/BUILDERS.md` explains how a group is written.

`./check.sh` recomputes the headline numbers of the calculations and fails if one has moved.

## Three things to repeat at dinner

- **A bearing that is about to fail can go quiet.** A journal of 1931 calls the sudden silence "one of the most alarming indications".
- **Losing a cylinder is not only about power.** Fourteen sets of iron cancel each other to 2 tonnes. Take one away and thirteen shove the hull with 287 tonnes, once a turn, at the 98 turns a minute she then still makes. Put its crosshead and rod back with no work to do, and by our sum it falls to 73. Then we found a ship's crew that had done exactly that in 1923.
- **Acid settles on a wall that is too hot for water.** In our model most of the cylinder wall is too hot for water to settle, and still cool enough for sulphuric acid. At a quarter of the power about twice as much acid settles for each unit of work.

## Work with the physics

`node model/examples/own-two-stroke.mjs`, then edit it: your own engine. `model/README.md` says which guesses to replace first. `model/` stands alone, with its own parameters: copy the folder out and use it elsewhere.

## What is here

| | |
|---|---|
| `dense/` | the machine: one layout, a file for every group of parts, the checks, the pictures |
| `dense/know/` | what every kind of part does and where its size comes from. The files also hold reasons and ways of making that nobody has tested; the page leaves those out (`page/app/cut.json`) |
| `dense/order/` | the order in which it comes apart and goes together, and the programs that judge it |
| `page/` | the page and its tests in a browser |
| `flow/` | the gas flow in three dimensions: first a published experiment, then our cylinder |
| `model/`, `analysis/` | pressures, forces, twisting and wear, in plain JavaScript and Python |
| `validation/` | the outside figures and our distance from them |
| `params/` | the inputs, each marked published, measured, computed or assumed |
| `tolerances/`, `drawings/` | fits, weights beside the maker's, ten dimensioned sheets |
| `dense/step.py` | writes STEP files by group: closed triangle meshes, not exact surfaces. The files are in `step/`, zipped, one for each of 16 groups |
| `sources/`, `frontier.jsonl`, `knowledge.md` | what we read, and what people learned by breaking such engines, 1878 to 2026 |
| `faults.md` | what hostile reviewers found, most of it on the older, coarser model that was replaced on 24 December |

## Three questions we took further

Our own calculations, tested on no engine. Each prediction was committed before its first run.

**At a quarter load, would cutting out half the cylinders spare the liners?** Our sum says probably not. In the middle of 220 runs each firing cylinder collects about twice the acid (nine in ten: 14 % less to 162 % more), for the engine as a whole we cannot say, and the firing cylinders run short of air. Corrected three times, on the day. `analysis/edge/result.md`.

**With one cylinder out, does taking out the opposite one calm the ship?** We expected so in four ships of five. It came out about even, and the answer hangs on the hull model. What did hold: lift out only the piston, leave the crosshead and rod walking, and the bridge moves about 0.3 times as much, 0.77 at worst, which is mostly arithmetic. And an end cylinder is a gamble to lose: in half of our ships number 1 or 14 was the calmest one to lose, and in 299 of 300 one of those two was the worst. `analysis/edge2/result.md`.

**With one cylinder out, can the others share the fuel unevenly and spare the shaft?** In part, and by a rule short enough to remember: a tenth more for the six cylinders that fire nearest to the gap, a tenth less for the six farthest. The twist falls from 0.91 to 0.66 of the limit we assume, for 0.3 % more fuel. It helped in all 360 cases we tried (40 shafts, three gaps, three speeds), and never brought back the fourteenth cylinder. Our main guess, 0.54, missed. Feed the wrong six and it can get worse. Trimming single cylinders is an older idea; we did not find it used for a missing one. One ship with a strain gauge on her shaft could test it. `analysis/edge3/result.md`, the function is `model/trim.js`.

## Where we started out wrong

"More than half the heat becomes work" is true only at part load. The maker's best figure, 165.2 g/kWh near 70 % load, is 51 %. At full power 171 g/kWh is 49 %.

## Licences

Our code, solids, drawings and words: MIT, see `LICENSE`. meshoptimizer: MIT. Barlow typeface: SIL Open Font Licence. Their licence texts are in `page/vendor/`. The makers' manuals are theirs and are not copied here; `sources/README.md` links them. Engine and company names belong to their owners, who have no part in this.
