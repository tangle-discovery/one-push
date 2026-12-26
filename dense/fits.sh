#!/bin/bash
# Do the frozen moving parts and the motion belong together?   bash dense/fits.sh [FOLDER with the frozen .npz]
# Only reads and prints: it starts nothing and writes nothing. Ends with 0 when a film may be drawn from that freeze, 1 when not.
D=$(cd "$(dirname "$0")"; pwd); F=${1:-${PICTURES:-$HOME/scratch/pic/w}/frozen/out}; bad=0
for s in shaft running piston valve fuel turbo bedplate; do if cmp -s "$F/$s.npz" "$D/out/$s.npz"; then echo "same     $s"; else echo "DIFFERS  $s"; bad=1; fi; done
if c=$(git -C "$D" status --porcelain -- motion.py motion.json 2>/dev/null); then [ -z "$c" ] && echo "motion   committed" || { echo "MOTION   has changes that are not committed"; bad=1; }; else echo "motion   no git here, not compared"; fi
python3 - "$F" "$D/motion.json" <<'PY' || bad=1
import sys, json, zipfile, collections
try: import numpy as np
except ImportError: print('table    not compared: no numpy'); sys.exit(1)
F, J = sys.argv[1:]; K = json.load(open(J))['kinds']; wrong = []                  # the table names every kind and counts every piece of the solids it was written from
for s in ('shaft', 'running', 'piston', 'valve', 'fuel', 'turbo', 'bedplate'):
    d = np.load(f'{F}/{s}.npz'); names = [q['name'] for q in json.loads(str(d['meta']))]; n = collections.Counter(d['part'].tolist()); k = K.get(s, {})
    bad = [names[i] for i, c in n.items() if names[i] not in k or isinstance(k[names[i]], list) and len(k[names[i]]) != c]
    if bad: wrong.append(s); print(f'TABLE    motion.json does not know {len(bad)} kinds of {s}, first', bad[0])
print('table    fits' if not wrong else 'TABLE    motion.json is older than these solids: python dense/motion.py --write'); sys.exit(bool(wrong))
PY
[ $bad = 0 ] && echo "they belong together" || echo "stop: a new freeze is needed first (shoot.sh ... solids), or the motion has to be written and committed"
exit $bad
