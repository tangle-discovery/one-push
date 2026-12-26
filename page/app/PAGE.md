# The page: the whole machine, running, in one file

`page/index.html` is one file under 7 000 000 bytes that asks the network for nothing. Everything in it is made by one command from the files of this repository:

    bash page/app/pack.sh          # dense/out, dense/order/order.json, dense/know, page/app/notes, model/ -> page/index.html
    bash page/test/run.sh          # the test bench: data, every button in order and in no order, pictures at both sizes

Needs what `make.sh` needs, and for the tests a Chromium (`CHROME=/path/to/it` when it is not on the PATH).

## What a visitor has
A picture of the machine at once. It is taken from the page itself (`page/test/poster.mjs`), so the live machine takes over from it without a jump, and only when every fine shape of that view has arrived. Then: drag turns, two fingers or the wheel come closer, a touch asks a part. Four words at the bottom, one control open at a time: **Run** (dial, freeze, slow motion, one step, fuel), **Cut** (across, lengthwise, level), **Take apart** (the steps of `dense/order`, forwards and backwards), **Follow** (what flows and pushes). Up to eight questions sit on the machine.

What must stay true in any order of presses (`page/test/play.mjs` checks it): nothing runs, flows or shows a gauge while a piece is off; whoever wants to run her while she is apart sees her put together first; a cylinder is named by the maker's number, counted from the propeller (`NO` in `paths.js`), while places in the files count from the free end.

## Files
| | |
|---|---|
| `pack.py`, `front.py` | npz -> plain arrays; which piece is in front in the opening picture; the step, turn and way of every piece from `order.json` |
| `facts.py`, `anchors.json` | what the page points at and counts, measured at every build: all numbers of `dense/layout.py`, the centre lines of the pipes, the piece that carries each question, the size of the engine. Nothing of this is typed into the page |
| `sight.py` | for a question: the place nearest to the wished one from which no solid hides the piece |
| `pack.mjs` | arrays -> `out/places.bin` (where pieces stand) and `out/shapes.bin` (every kind in three finenesses that share their corners; `MB=4.3` is the size aimed at) |
| `build.mjs`, `virtual.mjs` | one file out of all; the first solved cycle, the notes, the rows of `dense/know` matched to the kinds |
| `honest.mjs` | what the page says about itself, read at every build: numbers that miss (`validation/`), the flow (`flow/`), whether the order is proven (the proof file of `dense/order`), `dense/LIMITS.md` |
| `figures.mjs`, `refs.js`, `figures-list.mjs` | finds the numbers in a sentence and the statement each rests on; what the page's own numbers rest on; the list of numbers in the texts that rest on nothing |
| `view.js`, `view.worker.js`, `shaders.js`, `surfaces.js`, `view.ambient.js`, `motion-view.js` | geometry and light, WebGL 2, no library |
| `main.js`, `rig.js`, `paths.js`, `marks.js`, `style.css`, `index.src.html` | hands and words |
| `physics.js`, `worker.js`, `sound.js` | the tested cycle and dynamics of `model/`, in a worker; the sound made from them |
| `notes/*.json` | the long stories of the parts with their sources; `notes/check.py` |

## How the view keeps up
- **Frame.** The page lives in the true frame of `dense/real.py`: y from cylinder 1 at the driving end, exhaust side at +x and on the right seen from there, crank clockwise. The workshop's solids are its mirror image. Four places convert, each once: `pack.py` (solids through `real.load`, ways of the order), `motion-view.js` (poses), `real()` in `paths.js` (its tables and those of `marks.js`), `gas.js`. `page/test/data.mjs` checks hand, direction and writing in the pack itself.
- **The gas in the cylinder** (`gas.js`) is offered only when `flow/view/cycle.bin` exists; `page/test/gas.mjs` checks the reader on a flow whose answer is known.
- **Bearings and twist** come from `analysis/engine/turn.json`, solved for full power with all fourteen firing, and are shown only then; the twist is drawn 20 times too large and says so.
- One texture holds all corners, one the pieces. Six draw calls a frame, each a list of (piece, chunk of 8, 32 or 128 triangles).
- **Only what the eye sees is drawn.** Now and then all pieces are drawn, a slice each frame, into a small picture of piece numbers. A piece that does not show up there is left out of the large picture. So the triangles (phone up to 2.4 million, desktop 4 million) go to what is in front, in the finest shape that makes a difference of a pixel.
- `govern()` lowers fineness, then resolution, on a slow machine and raises them again.
- A piece that has been taken off goes first along the way that `dense/order` gives it (proven or not: the page says which, `honest.mjs`), then it is set aside in the air at its place of the exploded view (`dense/explode.py`), so that it stays in sight. It keeps the pose it had when the crank is turned later. It is never cut.

## When the solids change
`pack.sh` works on one state of the solids (`out/solids`, second names of the same files), so others may go on building. `moving.mjs` stops the build when a group that `dense/motion.js` moves has no piece, or when the gearing or the names of the numbers in the pack are not those of `dense/motion.json`; `page/test/data.mjs` also turns the engine once and looks that every group moves. A piece whose place is no number stops the pack.

A way, question, gauge or note whose piece is gone, or a way, stop or question more than 350 mm from any piece it speaks of, leaves the page by itself: `pack.sh` runs `page/test/data.mjs --gate` before the build and prints what is left out. Without `--gate` the same test fails until somebody has decided. A new thing to point at is one line in `anchors.json`. In the notes `{{word main_cap}}`, `{{Word N}}`, `{{n quill}}` or `{{word quill/N}}` stand for a count of pieces or a number of `dense/layout.py`.

## One file or a delivery in pieces
`SPLIT=1` builds a page of 1.4 MB with `shapes.bin` beside it, 12 MB when packed with room for finer shapes. Both were tried on a server with a graphics card, over a line held at a fixed speed; middle of five, the server was busy with other work, so differences of a second or two mean nothing.

| | shape error allowed | line | first picture | alive (laptop, phone) | every shape (laptop, phone) |
|---|---|---|---|---|---|
| one file, 6.9 MB | about 5 mm | 20 Mbit/s | 0.3, 0.4 s | 4.8, 5.4 s | 6.5, 7.4 s |
| in pieces, 13.4 MB | about 1.4 mm | 20 Mbit/s | 0.4, 0.6 s | 5.3, 7.9 s | 8.5, 19.8 s |
| one file | | 100 Mbit/s | 0.4, 0.4 s | 5.2, 5.8 s | 7.4, 9.2 s |
| in pieces | | 100 Mbit/s | 0.5, 0.4 s | 13.3, 10.8 s | 20.5, 16.2 s |

`page/delivery.webp`: left the one file, right the pieces. The opening picture is in the first bytes of both, so neither opens sooner. The finer shapes show in the seams of the receiver and the rims of the webs close by, and cost more work before the page is alive. Proposal: deliver the one file; it also works from a disk, without a server. The pieces are worth it only for a page meant for looking closely on a large screen.

## Numbers, reasons, mistakes
- **Every number carries one small word**: measured, published, calculated or assumed; a touch on the word opens the source or the sum (`#src`). A number in a text gets its word only when a claim of that note, the size of that row, or a printed value of `params/engine.json` named in `refs.js` holds the same number with the same unit. No match, no word: nothing is guessed. `page/test/naked.mjs` walks through every view and fails for a number without a word; `node page/app/figures-list.mjs` lists those of the notes and rows; `node page/test/figures.mjs LIST.txt` asks every text without a browser.
- **A line of `dense/LIMITS.md` or `dense/know/WRONG.md`** covers its numbers with `[calculated: file]` or `[published: title, page]` behind them (back to the tag before, so one line can hold several); the page does not show the brackets.
- **Reasons**: `why_kind` (`tested`, `source`, `calculated`, `measured`, `assumed`, `after`) and `why_ref` in a row or a note stand under the reason. Without them the page says "written after the part was drawn, not tested".
- **Taking a reason or a number off the page by data alone**: `page/app/cut.json`. `why_kind`: every reason of these kinds goes (`["plain mechanics", "written after"]`); `sentences`: these exact sentences go, wherever they stand in notes and rows. `node page/test/figures.mjs LIST.txt` writes `LIST-cut.json`, a ready `cut.json` with every sentence that holds a number without a source.
- **What we got wrong** reads `validation/recount/recount.json` (`{"rows": [{"what", "unit", "ours", "recount", "how", "source", "note"}]}`, `recount` null when it could not be counted), `dense/know/WRONG.md` (one `- ` line each), `dense/LIMITS.md` and the misses. A file that is not there is said to be a check that has not been made.

## A note
`{"id":"crosshead_pin","sub":"running","match":"^pin","title":"Crosshead pin","first":"one or two sentences: what surprises","does":"","why":"","made":"","fails":"","learned":"","claims":[{"text":"...","kind":"published|calculated|assumed","source":"title","url":"https://..."}],"see":["other ids"],"path":"oil_main"}`
Each field at most 45 words, plain English for somebody of fifteen who is curious; numbers only where they help. Every claim a stranger could doubt has a source from `sources/knowledge.json`, `frontier.jsonl`, `params/*.json` or an analysis file, or says calculated or assumed. Nothing invented. `match` is a regular expression on the kind names in `dense/out/SUB.npz`.
