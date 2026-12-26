#!/bin/bash
# flow/farm/run.sh WHAT NAME MESH MINUTES [set-up options]: makes the case once (WHAT = engine or t50), goes on from where it stands for MINUTES on half as many processes as $FARM_CPUS processors (measured: with one on every processor a step takes ten times as long), reduces. Ask again with the same NAME to go on.
if [ -f ~/shop/env.sh ]; then . ~/shop/env.sh; fi; cd "$(dirname "$0")/.."; what=$1; name=$2; mesh=$3; min=$4; shift 4; D=runs/$name; s=$([ $what = t50 ] && echo validation/t50_case.py || echo engine_case.py)
if [ -n "$GIVE_WAY" ] && p=$(cat "runs/$GIVE_WAY/pid" 2>/dev/null) && tr '\0' ' ' < "/proc/$p/cmdline" 2>/dev/null | grep -q "march.py.*$GIVE_WAY"; then echo "HELD: $GIVE_WAY runs on this same machine, and two large runs slow each other through the memory; nothing done"; exit 0; fi
mkdir -p runs result state; [ -n "$FRESH" ] && rm -rf "runs/${name:?}"      # on the farm a folder found there may be of an older input or an older piece: always made anew
[ -f $D/last.npz ] || python3 $s $mesh $D "$@" | tail -1 || exit 1
[ $what = engine ] && { python3 check_mesh.py $D | tee runs/$name.check || true; [ ${PIPESTATUS[0]} = 0 ] || { echo "the mesh is not the engine: nothing run"; exit 1; }; }
[ -f state/$name.tgz ] && { python3 digest.py $D --unpack state/$name.tgz || exit 1; }                  # the state and the records this piece was sent
python3 -c "import os;print('load', os.getloadavg(), 'of', os.cpu_count(), 'processors; may use', len(os.sched_getaffinity(0)))"
export T_BEGAN=$(python3 -c "import numpy as np; print(float(np.load('$D/last.npz')['t']))"); python3 march.py $D -n ${N:-$(( (${FARM_CPUS:-2}+1)/2 ))} ${TRY:+--try $TRY} --minutes $min 2>&1 | tee -a runs/$name.march; mkdir -p result
if [ $what = t50 ]; then python3 validation/compare.py $D:$name --out result/$name.t50.json; else python3 reduce.py $D --name $name --to 480 > runs/$name.reduce; tail -n 45 runs/$name.reduce; python3 -c "import numpy as np,sys; sys.exit(0 if 120+612*float(np.load('$D/last.npz')['t']) > 510 else 1)" && python3 reduce.py $D --name $name-turn2 > /dev/null; fi      # the first turn is what the meshes are compared on; a second one shows what the guessed start matters
python3 - $D "${PIECE:-local}" $name $mesh <<'P'      # the piece signs what it hands back: its own name, the shapes it was cut from, from where to where it ran
import sys, json, hashlib, glob, os, time, numpy as np
D, piece, name, mesh = sys.argv[1:]; J = json.load(open(D+'/case.json')); e = J['engine']; what = 'engine' if J.get('fuel_kg_per_turn') else 't50'; h = hashlib.sha256()
for f in sorted(glob.glob(f'case/{what}/*.npz')+glob.glob(f'case/{what}/*.stl')+glob.glob(f'case/{what}/cycle_model.json')): h.update(open(f, 'rb').read())
at = lambda t: round(float(e['th0']+6*e['rpm']*t), 3)
open(D+'/pieces.txt', 'a').write(json.dumps(dict(piece=piece, run=name, mesh=mesh, cells=J['cells'], input=h.hexdigest()[:16], solids=(json.load(open('geometry_engine.json')).get('solids') if what == 'engine' else 'published test engine, no solids of ours'), began_deg=at(float(os.environ.get('T_BEGAN', 0))), ended_deg=at(float(np.load(D+'/last.npz')['t'])), finished=time.strftime('%Y-%m-%d %H:%M')))+'\n')
print('signed:', open(D+'/pieces.txt').read().splitlines()[-1])
P
python3 digest.py $D --pack state/$name.tgz; tail -n 3 $D/retries.txt 2>/dev/null; true
