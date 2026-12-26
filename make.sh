#!/bin/bash
# The dense machine again from its sources.   bash make.sh                everything that no longer fits its source, then the checks
#                                            bash make.sh shaft running   only these subsystems (and nothing else)
#                                            bash make.sh --all           everything, whether old or not
#                                            bash make.sh --what          only says what it would build
#                                            JOBS=4 bash make.sh          four at a time (each needs 1 to 2 GB; two are standard)
# What really happens when a size in dense/layout.py is changed: every subsystem reads that file, so all of them are built again. A part follows only if its builder uses that size.
#   Followed when tried: crankpin and journal diameter 990 to 960, with shaft and running built again (pins, journals and the white metal of the bottom end changed their outline, no other kind did); height of the top fuel-side platform 8584 to 8684, with fuel and gallery built again
#   (2049 pieces of the gallery and 126 of the fuel system went up 100 mm, its long posts grew by 100 mm, a few rails moved part of the way, the rest stayed). Not a sketch that solves itself: levels such as column top, cover joint or crosshead
#   height are numbers of their own, so a longer stroke needs R, STROKE and the levels above it changed together, and dense/check.py then says where parts meet or run into each other.
#   Nobody outside layout.py uses BED_X COOLER COOLER_TO_REC D_PROD FRAME_HALF FREE_END GIRDER_HALF HOLD_DOWN INJ_CTRL L_JOURNAL L_SHELL LADDER_Y QUILL_N RAIL_SUPPORT SLIP_Y SLIP_Z STUD_N VALVE_CTRL XH_PIN_L: changing those alone does nothing.
# Needs Python 3.10 or later with:  pip install numpy scipy manifold3d numba shapely matplotlib pillow     (STEP files also: build123d; the page: Node 20 with npm). Another Python: PYTHON=/path/to/python3 bash make.sh
# Only the page step downloads anything (two small npm packages, once). Results: dense/out/*.npz (geometry), dense/motion.json (what moves), dense/report.md (check), dense/parts.csv, page/index.html.
# What has been tried from a fresh clone, and what not, is said in README.md.
# Not made here: STEP files (python3 dense/step.py), pictures (Blender 4 or later). Caches go to ~/scratch and ~/engine/run in your home folder.
cd "$(dirname "$0")" || exit 1; ROOT=$PWD; [ -f ~/shop/env.sh ] && . ~/shop/env.sh; PY=${PYTHON:-python3}; case $PY in */*) export PATH=$(cd "$(dirname "$PY")" && pwd):$PATH;; esac; J=${JOBS:-2}; LOG=$ROOT/dense/out/log; mkdir -p "$LOG"; SLOT=$ROOT/dense/slot.py
$PY -c 'import numpy, scipy, manifold3d, numba, shapely, matplotlib' || { echo "Python packages are missing, see the top of make.sh"; exit 1; }
# Who reads whom. Joints are declared by one subsystem and met by another (dense/out/*.ports.json); some builders also look at the finished pieces of a neighbour:
#   bedplate, frame: holes that the others ask for; frame also the brackets of air. block: frame. air: bolts of gallery, pipes, wiring, exhaust, turbo that stand in it. turbo: air. exhaust: valve, pipes.
#   gallery: everything. pipes: air and all joints. wiring: exhaust, gallery and all joints. hall: everything, it cuts its floor round what stands in it.
# So: one round in which each sees what is there; gallery, pipes and wiring against each other until none of their joints moves (twice is enough); then once more those that take holes from them; the hall last.
R1="shaft running piston cover valve fuel air turbo exhaust"; R2="bedplate frame"; R3="block"; R4="gallery pipes wiring"; R5="air turbo exhaust bedplate frame"; R6="hall"; EVERY="$R1 $R2 $R3 $R4 $R6"
ALL=; WANT=; SAY=; for a in "$@"; do case $a in --all) ALL=1;; --what) SAY=1;; -*) sed -n 2,6p make.sh; exit 1;; *) WANT="$WANT $a";; esac; done
src() { [ "$1" = hall ] && echo dense/hall.py || echo "dense/subs/$1.py"; }
inputs() { $PY - "$1" "$(src "$1")" <<'P'
import sys, os, json, glob, hashlib, numpy as np; n, s = sys.argv[1:]; h = hashlib.md5(); O = 'dense/out/'
for f in [s, 'dense/kit.py', 'dense/layout.py']+(['dense/subs/fuel.py', 'dense/subs/wiring_ways.json'] if n == 'wiring' else []): h.update(open(f, 'rb').read())
if n in ('bedplate', 'frame', 'gallery', 'pipes', 'wiring'):
    for f in sorted(glob.glob(O+'*.ports.json')): h.update(json.dumps([q for q in json.load(open(f)) if q['with_'] == n], sort_keys=True).encode())
sees = dict(frame='air', block='frame', air='gallery pipes wiring exhaust turbo', turbo='air', exhaust='valve pipes', pipes='air', wiring='exhaust gallery').get(n, '').split()
if n in ('gallery', 'hall'): sees = sorted({os.path.basename(f)[:-4] for f in glob.glob(O+'*.npz')}-{n, 'hall', 'works', 'rig', *(['wiring'] if n == 'gallery' else [])})
for q in sees:          # names, places and outer sizes: a hole more in a neighbour does not count, or two that take holes from each other would never come to rest
    if not os.path.exists(f'{O}{q}.npz'): h.update(b'none'); continue
    d = np.load(f'{O}{q}.npz'); m = json.loads(str(d['meta'])); h.update(json.dumps([k['name'] for k in m]).encode()+d['part'].tobytes()+np.round(d['T'], 2).tobytes())
    for i in range(len(m)): v = d[f'v{i}']; h.update(np.round([v.min(0), v.max(0)], 1).tobytes())
print(h.hexdigest())
P
}
stale() { o=dense/out/$1.npz; [ -f "$o" ] || return 0; if [ -f "$LOG/$1.in" ] && [ ! "$o" -nt "$LOG/$1.in" ]; then [ "$(cat "$LOG/$1.in")" != "$(inputs "$1")" ]; else [ "$(src "$1")" -nt "$o" ] || [ dense/layout.py -nt "$o" ] || [ dense/kit.py -nt "$o" ]; fi; }
Q() { if [ -f $SLOT ]; then $PY $SLOT geo "$@"; else "$@"; fi; }
build() { t=$SECONDS; k=$(inputs "$1"); if Q $PY "$(src "$1")" > "$LOG/$1.log" 2>&1; then echo "$k" > "$LOG/$1.in"; echo "ok    $(grep -m1 "^$1:" "$LOG/$1.log" | cut -c1-110)  $((SECONDS-t)) s"; else echo "FAIL  $1, see dense/out/log/$1.log:"; tail -3 "$LOG/$1.log" | sed 's/^/      /'; touch "$LOG/failed"; fi; }
[ -n "$SAY" ] && { for s in $EVERY; do stale "$s" && echo "$s"; done; exit 0; }
rm -f "$LOG/failed"; did=
# one round: `free` runs J at a time, `row` one after the other (each sees the one before). With names given: each of them once, in this order
round() { how=$1; force=$2; shift 2; for s in "$@"; do
    if [ -n "$WANT" ]; then case " $WANT " in *" $s "*) ;; *) continue;; esac; elif [ -z "$ALL" ] || [ "$force" = look ]; then stale "$s" || continue; fi
    did="$did $s"; while [ "$(jobs -rp | wc -l)" -ge "$J" ]; do wait -n; done; build "$s" & [ $how = row ] && wait
  done; wait; [ -e "$LOG/failed" ] && { echo "stopped: a subsystem did not build"; exit 1; }; return 0; }
if [ -n "$WANT" ]; then round row all $EVERY
else round free all $R1; round row all $R2 $R3; round row all $R4; round row all $R4; round row look $R4; round row all $R5; round row look $R3; round row all $R6; fi
[ -n "$did" ] || echo "all subsystems fit their sources"
step() { n=$1; shift; t=$SECONDS; "$@" > "$LOG/$n.log" 2>&1; rc=$?; if [ $rc = 0 ]; then echo "ok    $n  $((SECONDS-t)) s: $(tail -1 "$LOG/$n.log" | cut -c1-140)"; else echo "FAIL  $n (exit $rc), see dense/out/log/$n.log:"; tail -4 "$LOG/$n.log" | sed 's/^/      /'; bad=1; fi; }
bad=; miss=; for s in $EVERY; do [ -f dense/out/$s.npz ] || miss="$miss $s"; done
if [ -z "$WANT" ]; then step meet Q $PY dense/meet.py --hall; else step meet Q $PY dense/meet.py $WANT; fi                                   # pieces in each other, loose pieces
[ -n "$miss" ] && { echo "not built yet:$miss. Without them no motion table, no parts list and no page"; exit ${bad:-0}; }
step motion Q $PY dense/motion.py --write --from out
step parts Q $PY dense/parts.py
if [ -z "$WANT" ]; then step maker Q $PY dense/maker.py; step ends Q $PY dense/ends.py; step onepiece Q $PY dense/onepiece.py; step holds Q $PY dense/holds.py; step seals Q $PY dense/seals.py --few; fi      # the maker's published numbers, open pipe ends, parts cut in two, gaskets without metal behind them
if [ -z "$WANT" ]; then
  if ! command -v node > /dev/null || ! command -v npm > /dev/null; then echo "no page: Node is not installed (node and npm, version 20 or later)"
  else [ -d page/node_modules/esbuild ] || (cd page && npm install --no-audit --no-fund > "$LOG/npm.log" 2>&1) || { echo "FAIL  npm install, see dense/out/log/npm.log"; exit 1; }; step page bash page/app/pack.sh; fi
fi
exit ${bad:-0}
