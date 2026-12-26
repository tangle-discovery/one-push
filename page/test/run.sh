#!/bin/bash
# The whole test bench of the page.   bash page/test/run.sh [FILE.html]      (FILE: page/index.html)
#   CHROME=/path/to/chromium when none is on the PATH;  FAST=1 leaves the pictures out;  GPU=1 on a machine with a graphics card, for true times.  Pictures go to page/test/shots, to be LOOKED at: a program cannot see that something is ugly.
T=$(cd "$(dirname "$0")"; pwd); F=${1:-$T/../index.html}; [ -d $T/../node_modules/playwright-core ] || (cd $T/.. && npm install --no-audit --no-fund) || exit 1; bad=0
run() { echo "== $1"; shift; nice "$@" || bad=1; }
run "one file, no network, as its sources say" node $T/../app/check.mjs "$F"; [ -f $T/../app/out/places.bin ] && run "names, paths, numbers" node $T/data.mjs
G=$T/../../flow/view/cycle.bin; [ -f $G ] && run "solved gas: hand, pace, in the cylinder" node $T/gas.mjs $G
run "every button, in order and in no order" node $T/play.mjs "$F"
[ -f $T/../app/out/places.bin ] && run "numbers of the texts" node $T/figures.mjs $T/shots/figures.txt; run "every number says how it is known" node $T/naked.mjs "$F"
run "read aloud, and by keyboard alone" node $T/aloud.mjs "$F"; run "what is heard" node $T/sound.mjs "$F"
[ -n "$FAST" ] || { run "words can be read" node $T/read.mjs "$F"; for s in phone laptop; do run "opening, $s" node $T/look.mjs "$F" $s open 1,3,6; run "pictures, $s" node $T/pictures.mjs "$F" $s; done; }
[ -n "$GPU" ] && run "how evenly she moves on this card" node $T/frames.mjs "$F"
[ $bad = 0 ] && echo "all well" || echo "FAULTS above"; exit $bad
