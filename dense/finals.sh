#!/bin/bash
# The published pictures, 3840 wide, all from ONE commit:   bash dense/finals.sh COMMIT      then, when the jobs are done:   bash dense/finals.sh COMMIT fetch
# It stops unless the present commit is the named one, nothing of the solids' sources is changed, and solids and motion belong together (fits.sh). One job on one card (G=1), about an hour. Not yet run at full size (25 December).
# TRY=1 goes the same way small (one picture, 640 wide) before the long run, past the two stops, with MOTION=1; its pictures land in the freeze's folder try/, never in renders/.
D=$(cd "$(dirname "$0")"; pwd); C=$1; [ -n "$C" ] || { sed -n 2,3p "$0"; exit 1; }; cd "$D/.." || exit 1
FULL=$(git rev-parse --verify --quiet "$C^{commit}") || { echo "no such commit: $C"; exit 1; }; S=$(git rev-parse --short=7 "$FULL")
export PICTURES=${PICTURES:-$D/out_cut/finals}/$S; mkdir -p "$PICTURES"; TAG=${TRY:+try-}; W=${W:-${TRY:+640}}; W=${W:-3840}; SPP=${SPP:-${TRY:+32}}; SPP=${SPP:-1024}; TO=renders; [ -n "$TRY" ] && { TO=$PICTURES/try; mkdir -p "$TO"; export MOTION=1; }
# The main pictures: bed shoes hero top turbo crankcase. Beside them, not among them: side (the only one of the whole engine), lower and piston; ALL=1 draws these too.
SETS=(all:bed${ALL:+,lower},shoes${ALL:+,piston},hero,top${ALL:+,side},turbo,crankcase); export HOURS=${HOURS:-3}
[ -n "$TRY" ] && SETS=(shaft:bed)                                     # one job, one card
if [ "$2" = fetch ]; then
  for s in "${SETS[@]}"; do N=pic-final-$TAG$S-${s%%:*}; if command -v farm > /dev/null; then F=${FARM_DONE:-~/lane/farm/done}/$N/$N/shots; else F=$PICTURES/$N/shots; fi
    for v in $(echo "${s#*:}" | tr , ' '); do [ -f "$F/$v.jpg" ] && cp "$F/$v.jpg" "$F/$v.data.json" "$TO/" && echo "$TO/$v.jpg" || echo "missing: $v"; done; done
  python3 -c "import json, sys, glob, os; T = sys.argv[1]; json.dump({os.path.basename(p)[:-10]: json.load(open(p)).get('caption') for p in sorted(glob.glob(T+'/*.data.json'))}, open(T+'/captions.json', 'w'), indent=1)" "$TO" && echo "$TO/captions.json"; exit 0; fi
[ -n "$TRY" ] || git diff --quiet "$FULL" -- dense/subs dense/layout.py dense/kit.py params dense/motion.py dense/motion.json || { echo "stop: the sources of the solids are not those of $S"; exit 1; }
[ -n "$TRY" ] || bash "$D/fits.sh" "$D/out" || exit 1
first=solids
for s in "${SETS[@]}"; do
  python3 -c "import json, sys; print(json.dumps([dict(view=v, name=v, w=int(sys.argv[2]), spp=int(sys.argv[3])) for v in sys.argv[1].split(',')]))" "${s#*:}" $W $SPP > "$PICTURES/${s%%:*}.json"
  ONLY="*.j*" bash "$D/shoot.sh" "pic-final-$TAG$S-${s%%:*}" "$PICTURES/${s%%:*}.json" ${G:-1} $first; first=
done
