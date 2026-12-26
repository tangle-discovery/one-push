# The order: how the engine comes apart and goes together

A digital model; nothing here has been built. State on 25 December, 02:40: NOT PROVEN. `unit.json`, the overhaul at position 4, was tested once on the final solids (`once.py`, the judge of `prove.py`): 1,606 moves on the engine, 1,371 passed, 220 blocked, 15 not judged; 1,145 moves on the bench not judged. Each move carries its `verdict`, a blocked one the pieces in its way (`by`), and `test` at the top holds the sums. "Passed" is about the way only, with everything before it gone, blocked pieces too: no tools, hands, hoists or way out of the room. The ways came from a search of about 20 minutes, a few large pieces have a way written by hand; a second search for the blocked moves did not fit into the time. Run it again with `bash dense/order/far.sh once 32 45 38`. The whole engine is untested. `REFUSALS.md` and `proof.json` are of an older, milder test of older solids.

## Files
- `order.json`, the whole engine, is not in the repository: it is about 12 MB and nothing in it is tested. `bash dense/order/far.sh rule` makes it, or without the farm `python dense/order/whole.py --rule --jobs 8 --out dense/order/order.json`.
- `unit.json` the overhaul of the cylinder at position 4 (maker's number 11). Both files hold: `solids` (check sums of the files they were made on), `made` (what is welded or pressed together before), `steps`, `together` (the way back: `back` names the step whose moves run backwards; other entries are jobs without a move).
- A step: `id` (ends in the position where it is done per cylinder), `do`, `why`, `who` (manual and paragraph, or "ours"), `tool`, `lift`, `people`, `crank` (degrees), `due`, `moves`. A move: `pieces` {kind: numbers, "0-3,7"}, `out` = straight legs [x, y, z, mm] one after another, `guide` = parts that turn, `stays` = the piece is only shifted and is named again later, `blocked` = the search found no free way.
- Frame: X to the exhaust side, Y from the free end, Z up, mm. Number of a piece = its place among the pieces of that kind in `dense/out/<subsystem>.npz`.
- `PROOF.json` + `PROOF.steps.jsonl` (name from `--out`): journal, one line for each step: `rows` (moves not clear: `verdict`, `by` = mover, blocker, leg, width and depth of the bite in mm, place), `tools` (no room), `loose` (would drop when set), `crane`, `close`, `tally`, and `key` over the judging code, the step and every solid near its way.
- Rules: `order.py` (one cylinder), `lines.py` and `whole.py` (engine), `bench.py` (work on the bench), `ways.json`. Judges: `prove.py`, `sweep.py`, `guide.py`.

## Commands (first `. ~/shop/env.sh`)
| question | command |
|---|---|
| does the table name every piece once? | `python dense/order/whole.py --table /tmp/table.json` (stops and names what is missing) |
| find the order again | `python dense/order/whole.py --out FILE` ; one cylinder: `--unit 4` ; up to a step: `--to STEP` |
| prove a list | `python dense/order/prove.py --order FILE --out PROOF.json` ; share k of n: `--part k/n` ; single steps: `--step a,b` |
| put parts together | the same with `--known --also part1.steps.jsonl,part2...` : unjudged steps are named, never counted as clear |
| judge again without the journal | add `--fresh` |
| does the judge catch wrong orders? | `python dense/order/prove.py --bad` (bolt under a lid, closed ring outside its groove, cap under a main) |
| does the judge catch the faults an examiner found in it? | `python dense/order/prove_test.py` ; on the shared machine: `bash dense/order/far.sh test` |
| does the test of the way out work? | `python dense/order/wayout.py` |
| one question by hand | `sweep.hit(VA, FA, TA, VB, FB, TB, d, L)`: corners, triangles, place of mover and stander, direction, length |

`prove.py` leaves with 1, and says why, when a move is blocked or not judged, a tool has no room, a load has nothing that carries it, a piece is held by nothing or has no way out of the engine, the list for putting together is not the other one backwards, the order was made on other solids, only a part was asked, or a bad case is not caught. It reads only the list and the solids, not how the list was found.

## What counts as blocked
Depth over 0.3 mm along the way and 0.6 mm across. Round parts are many-sided and faces that lie on each other differ by up to that much. A fastener may bite sideways only along its own axis and only in the piece its thread already sits in. A stiff piece stopped by lagging, hose or cable is blocked. Backwards is the same swept space with the same pieces standing, so one sweep decides both; what is asked new is whether the piece is held, tools and hook.

## What the test does not see
- Way after the piece is clear: a small piece is moved clear by its own size and 30 mm, then it is carried. Only whether a way out exists at that moment is asked, in cubes of 40 mm (`wayout.py`), not the turns on it.
- Hand and arm of the fitter: room for a hand is tested on the benches only, not on the engine. Staging, wedges and jacks under the bedplate are named and not drawn. The sling; force, friction, bending, heat, dirt.
- Rubber, cable, hose and lagging that would have to bend as they are moved: listed as not judged, by name.
- An open spanner is tried in three places over 30 degrees, not over the whole sector.
- Rings and split parts that are sprung open: by a stated rule (`rule` in the move), not swept.
- Turning ways: poses close together, and a margin of 11.7 mm for what lies between.
- Tools are cylinders and bars of usual sizes, assumed; heights of the jacks scaled from pictures.
- Whether a man reaches the place, and whether a half-dismantled frame stands.
