"""The stored states of a run. frames/<time>.npz holds every cell's p, T, U, shares and turbulence at one moment (single precision; last.npz double, for going on), collected from the processors by `collect`.
The motion is known, so the cylinder's cells are put in their place at any crank angle without reading a mesh back."""
import os, re, glob, json, shutil, numpy as np
from case import place, down
from mesher import volumes
import setup as S
NAMES = ('p', 'T', 'U', 'airN', 'airO', 'prod', 'k', 'epsilon')
def field(path, n):
    """internal field of one OpenFOAM file, text or binary"""
    b = open(path, 'rb').read(); i = b.index(b'internalField'); q = re.match(rb'internalField\s+(nonuniform\s+List<(\w+)>\s*(\d+)\s*\(|uniform\s+([^;]+);)', b[i:i+200])
    if q is None and re.match(rb'internalField\s+nonuniform\s+List<\w+>\s*0', b[i:i+200]): return np.zeros(0)
    if q[4] is not None: v = np.array([float(x) for x in q[4].decode().replace('(', ' ').replace(')', ' ').split()]); return np.full(n, v[0]) if len(v) == 1 else np.tile(v, (n, 1))
    N = int(q[3]); k = 3 if q[2] == b'vector' else 1
    if re.search(rb'format\s+ascii', b[:900]): a = b[i+q.end():b.index(b'\n)', i)]; a = np.array(a.translate(None, b'()').split(), float)
    else: a = np.frombuffer(b, '<f8', N*k, i+q.end())
    return a if k == 1 else a.reshape(-1, 3)
def labels(path):
    b = open(path, 'rb').read(); i = b.index(b'// * *') if b'// * *' in b else 0; q = re.search(rb'\n(\d+)\s*\(', b[i:]); N = int(q[1]); j = i+q.end()
    return np.frombuffer(b, '<i4', N, j) if re.search(rb'format\s+binary', b[:900]) else np.array(b[j:b.index(b')', j)].split(), int)
def isnum(d): return re.fullmatch(r'[0-9.]+(e[+-]?\d+)?', d) is not None
def collect(D, n, t0):
    """moves what the processors wrote after time t0 into frames/ ; returns the last time"""
    P = sorted(glob.glob(D+'/processor*'), key=lambda q: int(re.search(r'(\d+)$', q)[1])); os.makedirs(D+'/frames', exist_ok=True); last = None
    if not P: P = [D]
    ad = [np.arange(n)] if P == [D] else [labels(p+'/constant/polyMesh/cellProcAddressing') for p in P]; T = sorted((float(d), d) for d in os.listdir(P[0]) if isnum(d) and float(d) > t0+1e-9)
    for t, d in T:
        if not all(os.path.exists(f'{p}/{d}/uniform/time') and os.path.exists(f'{p}/{d}/{k}') for p in P for k in NAMES): continue
        F = {}
        for k in NAMES:
            a = np.zeros((n, 3) if k == 'U' else n)
            for p, i in zip(P, ad):
                if len(i): a[i] = field(f'{p}/{d}/{k}', len(i))
            F[k] = a
        np.savez(f'{D}/frames/{t:.9f}.npz', **{k: v.astype(np.float32) for k, v in F.items()}); last = (t, F)
    if last: np.savez(D+'/last_new.npz', t=last[0], **last[1]); os.replace(D+'/last_new.npz', D+'/last.npz')
    return last and last[0]
class Run:
    def __init__(s, D):
        s.D = D; s.J = json.load(open(D+'/case.json')); e = s.e = s.J['engine']; b = np.load(D+'/block.npz'); s.m = dict(P=b['P'], a=b['a'], Lk=b['Lk']); s.C = b['cells'][:s.J['cylinder'][1]]; s.om = 6*e['rpm']; s.scan()
    def scan(s): s.times = sorted((float(os.path.basename(f)[:-4]), f) for f in glob.glob(s.D+'/frames/*.npz'))
    def theta(s, t): return s.e['th0']+s.om*t
    def lift(s, th): e = s.e; return max(float(S.lift(np.array([th % 360]), e['evo'], e['evc'], e['dO'], e['dC'], e['Lmax'])[0]), s.m['Lk'][0])
    def cells(s, th): x = place(s.m, s.lift(th), down(th, s.e['r'], s.e['l'])); return x[s.C].mean(1), volumes(x, s.C)
    def get(s, name, f): return np.load(f)[name][:s.J['cylinder'][1]].astype(float)
    def points(s, th): return np.concatenate([place(s.m, s.lift(th), down(th, s.e['r'], s.e['l'])), np.load(s.D+'/mesh/fixed_points.npy')])
