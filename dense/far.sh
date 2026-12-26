#!/bin/bash
# Builds and checks of the solids on the shared machine, results back in place. Needs the crew's `farm` command; without it use make.sh.
#   bash dense/far.sh build NAME [NAME ...]   builds these there, one job, one after the other in the order given; NAME.npz and its ports back in dense/out
#   bash dense/far.sh check                   ALL checks of the whole engine and engine room, side by side: meet, onepiece, seals, ends, maker, through, holds; their logs in dense/out/check; needs committed sources
#   bash dense/far.sh check NAME [NAME ...]   the same checks for these subsystems only, one after the other: the small version, to be run to its end before the whole one
#   bash dense/far.sh run NAME CPUS CMD       any command of this folder there, with today's solids; log only
# Every job works in a folder of its own name and prints the checksums of what it read. It never falls back to this computer: when the shared machine is full, it waits.
cd "$(dirname "$0")/.." || exit 1; export PATH=~/shop/bin:$PATH; ROOT=$PWD; W=$1; shift; N=dense-$W-$(echo "${1:-all}" | tr -c 'a-z0-9\n' '-')-$(date +%d%H%M%S); T=~/scratch/far; R=~/lane/farm/done/$N
mkdir -p $T/$N/dense/out; cp -r dense/*.py dense/*.sh dense/*.json dense/subs dense/know $T/$N/dense/; mkdir -p $T/$N/dense/order; cp dense/order/*.py dense/order/*.sh $T/$N/dense/order/; [ -d params ] && cp -r params $T/$N/; cp dense/out/*.json $T/$N/dense/out/; for f in dense/out/*.npz; do case $f in */works.npz) ;; *) cp $f $T/$N/dense/out/;; esac; done
H='cd '$N' && export MEET_MEMO=$PWD/memo.npz && md5sum dense/out/*.npz'
case $W in
build) S="$*"; C="$H"' && for s in '"$S"'; do f=dense/subs/$s.py; [ $s = hall ] && f=dense/hall.py; rm -f dense/out/$s.npz; echo "== $s"; python -u $f || exit 1; done; md5sum dense/out/*.npz'; G=(); for s in $S; do G+=("$N/dense/out/$s.npz" "$N/dense/out/$s.ports.json"); done; P=6;;
check) G=("$N/dense/out/check/*" "$N/dense/out/meet/*"); C="rm -f $N/dense/out/rig.npz; $H"' && mkdir -p dense/out/check && O=dense/out/check; md5sum dense/out/*.npz > $O/solids.md5
t() { n=$1; shift; "$@" > $O/$n.log 2>&1; echo "exit $?" >> $O/$n.log; }
'; if [ $# -gt 0 ]; then P=6; L=$(echo "$*" | tr ' ' ','); C="$C"'t onepiece python -u dense/onepiece.py --only '$L'; t seals python -u dense/seals.py '$*' --jobs 6; t through python -u dense/through.py --only '$L' --jobs 6; t holds python -u dense/holds.py --only '$L' --jobs 6; t ends python -u dense/ends.py --jobs 6; t maker python -u dense/maker.py; t meet python -u dense/meet.py '$*' --hall --jobs 6; tail -n 3 $O/*.log'
else git diff --quiet HEAD -- dense/subs dense/hall.py dense/kit.py dense/contacts.json || { echo "sources of the solids are changed and not committed: commit first"; exit 1; }
P=34; C="$C"'t meet python -u dense/meet.py --hall --jobs 10 & t onepiece python -u dense/onepiece.py & t seals python -u dense/seals.py --jobs 6 & t ends python -u dense/ends.py --jobs 4 & t maker python -u dense/maker.py & t through python -u dense/through.py --jobs 6 & t holds python -u dense/holds.py --jobs 6 & wait; tail -n 3 $O/*.log'; fi;;
run) N2=$1; P=$2; shift 2; G=("$N/dense/out/check/*"); C="$H && $*";;
*) sed -n 2,7p "$0"; exit 1;; esac
[ "$W" = build ] || C="$C"'; x=$?; rm -f dense/out/*.npz memo.npz; exit $x'     # the farm's disk is shared: the solids go again, the logs come home
(cd $T && farm run $N --cpus $P --hours 2 --send $N --get "${G[@]}" -- "$C") | tail -1; rm -rf "$T/$N"
until [ -f $R/exit ]; do sleep 3; done; X=$(tail -1 $R/exit); D=$(find $R -type d -path "*$N/dense/out" | head -1)
if [ "$W" = build ]; then grep -A3 "^== " $R/log.txt | cut -c1-200; [ "$X" = 0 ] || { tail -8 $R/log.txt; echo "$N failed, nothing replaced"; exit 1; }
  for f in "$D"/*; do cp "$f" "dense/out/.$(basename "$f").new" && mv "dense/out/.$(basename "$f").new" "dense/out/$(basename "$f")"; done; ls -l --time-style=+%H:%M $(for s in $S; do echo dense/out/$s.npz; done) | awk '{print $6,$7}'
elif [ "$W" = check ]; then mkdir -p dense/out/check; cp "$D"/check/* dense/out/check/; mkdir -p dense/out/meet; cp "$D"/meet/* dense/out/meet/ 2>/dev/null; tail -n 2 dense/out/check/*.log | cut -c1-400
else tail -40 $R/log.txt; fi; exit $X
