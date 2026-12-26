#!/bin/bash
# bash dense/look.sh NAMES --cam x,y,z --at x,y,z ...     quick software picture, a few seconds, no queue worth speaking of (ras.py)
# add --cycles for a real render (shot.py; one at a time for the whole crew, so ask for it only when form is settled), --rich for the picture-maker's materials
[ -f ~/shop/env.sh ] && . ~/shop/env.sh; D=$(cd "$(dirname "$0")"; pwd); A=(); C=0; for a in "$@"; do case "$a" in --cycles) C=1;; --rich) C=1; A+=("$a");; *) A+=("$a");; esac; done
if [ $C = 1 ]; then bash $D/slot.sh timeout 300 blender -b -P $D/shot.py -- "${A[@]}" 2>&1 | grep -E "LOADED|MISSING|SHOT|Error|error|line |slot"
else L=${TMPDIR:-/tmp}/look-slots; mkdir -p $L; while :; do for k in r1 r2; do exec 9>$L/$k; flock -n 9 && { NUMBA_NUM_THREADS=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 timeout 200 nice -n 6 python3 $D/ras.py "${A[@]}"; exit $?; }; done; sleep .5; done; fi
