"""python page/app/facts.py OUT.json: everything the page says or points at that the solids or dense/layout.py know, measured anew at every build. Nothing of this is typed into the page.
L      every plain number of dense/layout.py
lines  centre lines of the pipes, cables and hoses a visitor can follow: a pipe is walked from one end to the other along its own surface; slices at equal distance give the line. The piece of the first cylinder, or the only one
at     anchors.json: for each name the pieces that fit its pattern: how many (n) and the box of the one that belongs to the first cylinder. Up to 60 of them are listed one by one (all). A name that fits nothing is left out, and what points at it leaves the page
mains  long pipes along the engine: x and z of the axis, first and last y. Taken from the solids, not from layout.py, which runs ahead of them during a rebuild
toggle the two links that carry the piston's oil: fixed joint A, joint B on the crosshead (above its centre), lengths, from dense/motion.json
box    each subsystem from end to end; hall: the room
All in the workshop frame, like the tables of paths.js and marks.js that use them: real() converts both together, once."""
import os, json, re, sys
from pathlib import Path
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree
H = Path(__file__).resolve().parent; D = H.parents[1]/'dense'; SOLIDS = D/os.environ.get('SOLIDS', 'out'); sys.path.insert(0, str(D)); import layout
A = json.load(open(H/'anchors.json')); WANT = {k: re.compile(v) for k, v in A['lines'].items()}; MAIN = {k: re.compile(v) for k, v in A['mains'].items()}; AT = {k: re.compile(v) for k, v in A['at'].items()}
def line(v, f):
    # points spread evenly over the surface, joined to their neighbours; slices at equal distance from one end; the middle of each slice
    A = np.linalg.norm(np.cross(v[f[:, 1]]-v[f[:, 0]], v[f[:, 2]]-v[f[:, 0]]), axis=1); rng = np.random.default_rng(1); n = 5000; t = rng.choice(len(f), n, p=A/A.sum()); b = np.sort(rng.random((n, 2)), axis=1); S = v[f[t, 0]]*b[:, :1]+v[f[t, 1]]*(b[:, 1:]-b[:, :1])+v[f[t, 2]]*(1-b[:, 1:])
    w, q = cKDTree(S).query(S, 14); g = coo_matrix((w[:, 1:].ravel()+1e-3, (np.repeat(np.arange(n), 13), q[:, 1:].ravel())), shape=(n, n)).tocsr(); far = lambda i: (lambda d: np.where(np.isfinite(d), d, -1))(dijkstra(g, directed=False, indices=i)); a = int(far(0).argmax()); d = far(a); L = d.max()
    r = 2*A.sum()/2/np.pi/L/2; k = int(np.clip(L/max(r*.7, 9), 8, 70)); e = np.clip((d/L*k).astype(int), 0, k-1); P = np.array([S[(d >= 0) & (e == i)].mean(0) for i in range(k) if ((d >= 0) & (e == i)).sum() > 4])
    if len(P) > 3: P = np.vstack([P[1]+(P[1]-P[2])*1.5, P[1:-1], P[-2]+(P[-2]-P[-3])*1.5])   # the first and the last slice are cut crooked
    def rdp(P):
        if len(P) < 3: return P
        t = P[-1]-P[0]; t = t/(np.linalg.norm(t)+1e-9); o = np.linalg.norm(np.cross(P-P[0], t), axis=1); i = int(o.argmax())
        return np.vstack([rdp(P[:i+1])[:-1], rdp(P[i:])]) if o[i] > 7 else P[[0, -1]]
    return rdp(P)

def plain(v):
    if isinstance(v, (bool, int, float, str, np.integer, np.floating)): return v.item() if hasattr(v, 'item') else v
    if isinstance(v, (list, tuple, range)): return [plain(x) for x in v]
    if isinstance(v, dict): return {str(k): plain(x) for k, x in v.items()}
    raise TypeError
L = {}
for k, v in vars(layout).items():
    if k[0] == '_' or not k.isupper() and k not in ('N',): continue
    try: L[k] = plain(v)
    except TypeError: pass
lines, box, found, spool = {}, {}, {k: [] for k in AT}, {k: [] for k in MAIN}
for s in [*layout.SUBS, 'hall']:
    p = SOLIDS/f'{s}.npz'
    if not p.exists(): continue
    d = np.load(p); meta = json.loads(str(d['meta'])); part, cyl, T = d['part'], d['cyl'], d['T']; lo, hi = np.full(3, 1e9), np.full(3, -1e9)
    for i, q in enumerate(meta):
        j = np.flatnonzero(part == i); id_ = f"{s}.{q['name']}"
        if not len(j): continue
        v = d[f'v{i}'].astype(float); b0, b1 = v.min(0), v.max(0); m, e = (b0+b1)/2, (b1-b0)/2; c = np.einsum('nij,j->ni', T[j, :3, :3], m)+T[j, :3, 3]; h = np.einsum('nij,j->ni', np.abs(T[j, :3, :3]), e); lo = np.minimum(lo, (c-h).min(0)); hi = np.maximum(hi, (c+h).max(0))
        for k, r in AT.items():
            if r.search(id_): found[k] += [(int(cyl[a]) or 99, id_, *np.round(np.r_[c[x]-h[x], c[x]+h[x]], 1).tolist()) for x, a in enumerate(j)]
        for k, r in MAIN.items():
            if r.search(id_): spool[k] += [(c[x], h[x]) for x in range(len(j)) if h[x][1] > 300]
        if any(r.search(id_) for r in WANT.values()):
            a = j[np.argmin(np.where(cyl[j] > 0, cyl[j], 99))]
            try: lines[re.sub(r'_o\d+$', '', id_)] = np.round(line(v, d[f'f{i}'].astype(int))@T[a, :3, :3].T+T[a, :3, 3]).astype(int).tolist()
            except Exception as x: print('no line for', id_, x)
    box[s] = np.round(np.r_[lo, hi]).astype(int).tolist()
at = {k: dict(n=len(v), id=min(v)[1], lo=min(v)[2:5], hi=min(v)[5:8], **(dict(all=[[*x[2:8], x[1]] for x in sorted(v)]) if len(v) <= 60 else {})) for k, v in found.items() if v}
mains = {k: [*np.round(np.median([(c[0], c[2]) for c, _ in v], 0), 1).tolist(), round(float(min(c[1]-h[1] for c, h in v))), round(float(max(c[1]+h[1] for c, h in v)))] for k, v in spool.items() if v}
print('facts:', len(L), 'numbers of layout.py,', len(lines), 'pipes measured,', len(at), 'of', len(AT), 'anchors found; not found:', ', '.join([k for k in AT if k not in at]+[k for k in MAIN if k not in mains]) or 'none')
Path(sys.argv[1]).parent.mkdir(parents=True, exist_ok=True); json.dump(dict(L=L, toggle=json.load(open(D/'motion.json'))['numbers']['toggle'], lines=lines, mains=mains, at=at, box=box), open(sys.argv[1], 'w'), separators=(',', ':'))
