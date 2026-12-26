"""The long solves of the shaft, in three steps, each small enough to find room on the farm:
   throw            the throw on three meshes and the stress it leaves in the fillet (minutes)
   cases A B        every B-th case of bend.py from the A-th: the bent shaft on its oil films (hours)
   join             here, when all cases are back: bend.json, films_LOAD.npz, then fillet.py
   python analysis/engine/solids.py; python analysis/engine/throw.py shape          here first, after every change of the shaft"""
import os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
H = os.path.dirname(os.path.abspath(__file__)); py = [sys.executable, '-u']; cpus = int(os.environ.get('FARM_CPUS', 8)); each = 6
def go(*c, **k): print('==', *c, flush=True); return subprocess.run([*py, H+'/'+c[0], *c[1:]], **k)
def case(k): r = go('bend.py', 'case', str(k), capture_output=True, text=True, env=dict(os.environ, FARM_CPUS=str(each))); print(f'case {k}: {r.returncode}', r.stdout[-400:], r.stderr[-600:], flush=True); return r.returncode
if sys.argv[1] == 'throw': go('throw.py', '3', check=True)
elif sys.argv[1] == 'cases':
    n = int(subprocess.run([*py, H+'/bend.py', 'count'], capture_output=True, text=True, check=True).stdout.split()[-1]); K = range(int(sys.argv[2]), n, int(sys.argv[3]))
    with ThreadPoolExecutor(max(1, cpus//each)) as P: bad = [k for k, c in zip(K, P.map(case, K)) if c]
    sys.exit(f'cases that failed: {bad}' if bad else 0)
else: go('bend.py', 'join', check=True); go('fillet.py', check=True)
