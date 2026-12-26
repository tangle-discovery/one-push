"""The independent examiner of the order. It shares no geometry code with sweep.py, prove.py or meet.py and builds nothing.     . ~/shop/env.sh
  python dense/order/examine.py --plant                                       faults planted on copies: each must be caught, its right twin must pass
  python dense/order/examine.py --audit ORDER.json                            the books: every piece of dense/out against the file, forward against back, loads, tools, rules
  python dense/order/examine.py --sample 300 --seed 7 ORDER.json [--proof PROOF.json] [--steps a,b] [--rules] --out FILE     moves drawn by lot, judged here, compared with the verdicts of prove.py
  python dense/order/examine.py --support ORDER.json --out FILE               after every move: does what still stands hang together down to the bedplate?
STRAIGHT LEGS. The volume a piece sweeps on a leg is built as one closed solid, exactly: the piece itself, and over every patch of its skin that looks forward the prism from the patch to the patch moved by L. No sample along the way, so nothing lies between samples; the bound is 0.
That solid is cut with every piece whose box it can reach. What is left is a common body X. Counted is only the part of X that is deeper than DEEP along the way (X cut with X moved by DEEP), looked at along the way, and shrunk by WIDE/2 on every side: when something is left, a disc of WIDE goes through, and the way is blocked.
DEEP 0.3 and WIDE 0.6 mm are the two limits prove.py states; the same limits are used so that the verdicts can be compared. The width found is given, so that cases near the limit show.
A fastener on its thread may bite sideways by a tenth of its diameter (4 mm at most) and 0.3: here only in a piece on the SAME AXIS, or in the tapped part it stands in, never in a bystander that happens to lie parallel.
TURNING WAYS. The true distance between the solids (min_gap) is asked at a pose; the next pose lies so near that no point travels farther than that distance. Where they touch the pose goes on by STEP = 1 mm of travel, and a common body thicker than DEEP is a hit: there the bound is 1 mm of travel.
TOOLS. A hollow socket pushed over the head; else a combination spanner of published size (ISO 3318, ISO 7738), open end or ring, that must SWING through 30 degrees, the whole sector, not only its two ends."""
import argparse, collections, json, os, re, sys, time, hashlib, multiprocessing as mp
os.environ.setdefault('OMP_NUM_THREADS', '1'); os.environ.setdefault('TBB_NUM_THREADS', '1')
HERE = os.path.dirname(os.path.abspath(__file__)); DENSE = os.path.dirname(HERE); sys.path.insert(0, DENSE)
import numpy as np, manifold3d as m3
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from calm import calm
DEEP, WIDE, STEP = .3, .6, 1.; NOT_ENGINE = ('hall', 'works')
SOFT = ('rubber', 'lagging', 'hose', 'cable_black', 'cable_grey', 'gasket')
SCREW = re.compile(r'(^|_)(bolts?|nuts?|screws?|studs?|capscrews?|hex|cap_m\d+|locknuts?|plugs?|nipples?|union|gland|cock|sensor|probe|adapter)(_|$|\d)')
DENS = dict(white_metal=7400, bronze=8800, brass=8500, copper=8900, rubber=1200, gasket=1500, lagging=130, glass=2500, hose=1200, oil=900, plastic_red=1200, plastic_black=1200, cable_black=2500, cable_grey=2500, cast=7200, cast_paint=7200)
def mani(v, f):
    """closed solid from corners and triangles, turned outward; None when it is not closed"""
    v = np.ascontiguousarray(v, float); f = np.ascontiguousarray(f, np.uint64)
    try: s = m3.Manifold(m3.Mesh64(v, f))
    except Exception: return None
    if s.status() != m3.Error.NoError or s.num_tri() == 0: return None
    return m3.Manifold(m3.Mesh64(v, np.ascontiguousarray(f[:, ::-1]))) if s.volume() < 0 else s
def unrange(s): return [i for t in s.split(',') for i in range(int(t.split('-')[0]), int(t.split('-')[-1])+1)]
class Machine:
    """every piece of the solids, read here from the files themselves"""
    def __init__(s, folder=None):
        s.folder = folder or DENSE+'/out'; s.sha = {}; s.left_out = {}; s.name = []; s.mat = []; s.V = []; s.F = []; k, T, c = [], [], []
        for f in sorted(os.listdir(s.folder)):
            if not f.endswith('.npz'): continue
            q = f[:-4]; raw = open(f'{s.folder}/{f}', 'rb').read(); d = np.load(f'{s.folder}/{f}')
            if q in NOT_ENGINE: s.left_out[q] = len(d['part']); continue
            s.sha[q] = hashlib.sha256(raw).hexdigest()[:12]; b = len(s.name)
            for i, m in enumerate(json.loads(str(d['meta']))): s.name.append(f"{q}.{m['name']}"); s.mat.append(m['material']); s.V.append(d[f'v{i}'].astype(float)); s.F.append(d[f'f{i}'].astype(np.int64))
            k.append(d['part']+b); T.append(d['T'].astype(float)); c.append(d['cyl'])
        s.k, s.T0, s.cyl = np.concatenate(k), np.concatenate(T), np.concatenate(c); s.finish()
    def finish(s):
        s.n = len(s.k); s.T = s.T0.copy(); s.kind = {}; s.sol = {}
        for i, q in enumerate(s.name): s.kind.setdefault(q, []).append(i)
        s.at = {q: np.flatnonzero(np.isin(s.k, i)) for q, i in s.kind.items()}; s.ord = np.zeros(s.n, int)
        for w in s.at.values(): s.ord[w] = np.arange(len(w))
        s.m = np.array([(v.min(0)+v.max(0))/2 for v in s.V]); s.h = np.array([(v.max(0)-v.min(0))/2 for v in s.V]); s.vol = np.array([abs(np.einsum('ij,ij->i', v[f[:, 0]], np.cross(v[f[:, 1]], v[f[:, 2]])).sum())/6 for v, f in zip(s.V, s.F)]); s.kg = s.vol*np.array([DENS.get(q, 7850) for q in s.mat])*1e-9
        s.soft = np.array([q in SOFT for q in s.mat]); s.screw = np.array([bool(SCREW.search(q.split('.')[1])) for q in s.name]); s.G = None; s.boxes()
        s.dia = np.array([float(m[1]) if (m := re.search(r'(?:^|_)m(\d+)', q.split('.')[1]) or re.search(r'(?:hex|cap|bolt|nut|stud)_(\d+)(?:_|$)', q.split('.')[1])) else float(np.sort(2*h)[1])/1.6 for q, h in zip(s.name, s.h)])
    def boxes(s, w=slice(None)):
        A = s.T[w][:, :3, :3]; c = np.einsum('nij,nj->ni', A, s.m[s.k[w]])+s.T[w][:, :3, 3]; e = np.einsum('nij,nj->ni', np.abs(A), s.h[s.k[w]])
        if isinstance(w, slice): s.lo, s.hi = c-e, c+e
        else: s.lo[w], s.hi[w] = c-e, c+e
    def solid(s, k):
        if k not in s.sol:
            if len(s.sol) > 3000: s.sol.clear()
            s.sol[k] = mani(s.V[k], s.F[k])
        return s.sol[k]
    def id(s, i): return f'{s.name[s.k[i]]}#{s.ord[i]}'
    def unpack(s, p):
        got, lost = [], []
        for a, r in p.items():
            w = s.at.get(a, []); q = unrange(r); got += [int(w[j]) for j in q if j < len(w)]; lost += [f'{a}#{j}' for j in q if j >= len(w)]
        return got, lost
    def turn(s, cyl, a):
        """the crank of position cyl stands a degrees after its top dead centre (None: as drawn). Which piece follows which part: motion.py; asked by name here, not read from the list in motion.json, which may be older than the solids"""
        import motion; from layout import DEG
        if s.G is None:
            s.G = np.full(s.n, 'still', object)
            for q in ('shaft', 'running', 'piston', 'valve'):
                w = np.flatnonzero([s.name[k].startswith(q+'.') for k in s.k]); c = (s.lo[w]+s.hi[w])/2; g = [motion.group_of(q, s.name[s.k[i]].split('.')[1], int(s.cyl[i]), s.T0[i], c[n]) for n, i in enumerate(w)]; ok = np.array([x is not None for x in g])
                for n in np.flatnonzero(~ok):
                    near = np.flatnonzero(ok & (s.cyl[w] == s.cyl[w[n]]) & ((s.lo[w] < s.hi[w[n]]+1.5) & (s.hi[w] > s.lo[w[n]]-1.5)).all(1)); g[n] = g[near[np.argmax(s.vol[s.k[w[near]]])]] if len(near) else 'still'
                s.G[w] = g
        deg = motion.STORED+(a-DEG[cyl-1]) if a is not None else motion.STORED; P = {}; s.T = s.T0.copy()
        for i in np.flatnonzero(np.isin(s.G.astype(str), ['shaft', 'rod', 'crosshead', 'toggle_1', 'toggle_2'])):
            q = (s.G[i], int(s.cyl[i]) if s.G[i] != 'shaft' else 1)
            if q not in P: P[q] = motion.pose(q[0], q[1], deg)
            s.T[i] = P[q]@s.T0[i]
        s.boxes()
# ==================================================================== the swept volume of one straight leg
def frame(d): d = np.asarray(d, float)/np.linalg.norm(d); a = np.eye(3)[int(np.argmin(np.abs(d)))]; u = np.cross(a, d); u /= np.linalg.norm(u); return np.stack([u, np.cross(d, u), d])
def patches(P, F, L):
    """prisms over the triangles that look forward (+z), one closed solid for each connected patch that does not cover itself, else one for each triangle"""
    a, b, c = P[F[:, 0]], P[F[:, 1]], P[F[:, 2]]; nz = (b[:, 0]-a[:, 0])*(c[:, 1]-a[:, 1])-(b[:, 1]-a[:, 1])*(c[:, 0]-a[:, 0]); F = F[nz > 1e-7]; nz = nz[nz > 1e-7]; n = len(F); out = []
    if not n: return out
    N = len(P); e = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); t = np.tile(np.arange(n), 3); key = e[:, 0]*N+e[:, 1]; rev = e[:, 1]*N+e[:, 0]; o = np.argsort(key, kind='stable'); p = np.minimum(np.searchsorted(key[o], rev), len(key)-1); has = key[o][p] == rev; double = len(np.unique(key)) != len(key); lab = connected_components(coo_matrix((np.ones(has.sum()), (t[has], t[o][p][has])), shape=(n, n)), directed=False)[1]
    def single(w):
        for f in F[w]: q = P[f]; m = m3.Manifold.hull_points(np.concatenate([q, q+[0, 0, L]])); m.is_empty() or out.append(m)
    for g in range(lab.max()+1):
        w = np.flatnonzero(lab == g)
        if double: single(w); continue
        area = nz[w].sum()/2; flat = m3.CrossSection([P[f][:, :2] for f in F[w]]).area()
        if area-flat > 1e-3+1e-4*area: single(w); continue
        side = e[np.isin(t, w) & ~has]; u, inv = np.unique(F[w], return_inverse=True); f = inv.reshape(-1, 3); j = np.searchsorted(u, side); k = len(u)
        V = np.concatenate([P[u], P[u]+[0, 0, L]]); W = np.concatenate([f+k, f[:, ::-1], np.c_[j[:, 0], j[:, 1], j[:, 1]+k], np.c_[j[:, 0], j[:, 1]+k, j[:, 0]+k]]); m = m3.Manifold(m3.Mesh64(V, W.astype(np.uint64)))
        if m.status() != m3.Error.NoError or m.is_empty(): single(w)
        else: out.append(m)
    return out
def width(X, need=0.):
    """diameter of the widest disc that goes through X seen along z, counted only where X is deeper than DEEP; 0 when below `need`"""
    if X.is_empty(): return 0., None
    Y = X ^ X.translate((0, 0, DEEP))
    if Y.is_empty(): return 0., None
    C = Y.project(); lo = max(WIDE, need); g = lambda w: C.offset(-w/2, m3.JoinType.Miter)
    q = g(lo)
    if q.is_empty() or q.area() < 1e-6: return 0., None
    hi = lo
    while hi < 4000 and not (r := g(hi*1.6)).is_empty() and r.area() > 1e-6: hi *= 1.6; q = r
    b = q.bounds(); z = Y.bounding_box(); return hi, ((b[0]+b[2])/2, (b[1]+b[3])/2, (z[2]+z[5])/2)
def leg(A, FA, solA, B, d, L, allow=0.):
    """A = corners in the frame of the engine before the leg, FA triangles, solA its solid in that place, B the standing solid there. -> (width, place) or (0, None); None: cannot be judged"""
    if solA is None or B is None: return None
    R = frame(d); P = A@R.T; o = np.r_[P.min(0)]; P = P-o; M = np.c_[R, -o]; b = B.transform(M); q = b.bounding_box(); hi = P.max(0); x0, y0, x1, y1 = max(0, q[0]), max(0, q[1]), min(hi[0], q[3]), min(hi[1], q[4])
    if x1-x0 < WIDE or y1-y0 < WIDE or q[5] < DEEP or q[2] > hi[2]+L-DEEP: return 0., None
    box = m3.Manifold.cube((x1-x0+2, y1-y0+2, hi[2]+L+2)).translate((x0-1, y0-1, -1)); b = b ^ box
    if b.is_empty(): return 0., None
    q = b.bounding_box(); t = P[FA]; w = (t[:, :, 0].max(1) >= q[0]) & (t[:, :, 0].min(1) <= q[3]) & (t[:, :, 1].max(1) >= q[1]) & (t[:, :, 1].min(1) <= q[4]) & (t[:, :, 2].min(1) < q[5])
    S = m3.Manifold.batch_boolean([solA.transform(M) ^ box]+patches(P, FA[w], float(L)), m3.OpType.Add); r = width(S ^ b, allow); return r if r[1] is None else (r[0], R.T@(np.array(r[1])+o))
# ==================================================================== the order, read here
class Order:
    def __init__(s, E, O):
        s.E = E; s.O = O; s.M = []; s.gone = np.full(E.n, np.inf); s.count = np.zeros(E.n, int); s.lost = []; s.bench = {}; s.on = {}; state = None; hang = (); s.bgone = {}; pos = O.get('unit', {}).get('position', 0)
        for n, st in enumerate(O['steps']):
            if st.get('crank') is not None: state = (st.get('crank_of') or st.get('unit') or pos, st['crank'])
            b = (st.get('bench'), st.get('unit'), st.get('alone')) if st['id'].startswith('bench_') and st.get('unit') else st['id'] if st['id'].startswith('bench_') else None
            for j, m in enumerate(st['moves']):
                idx, lost = E.unpack(m['pieces']); s.lost += lost; t = len(s.M); s.M.append(dict(t=t, step=n, id=st['id'], j=j, idx=np.array(idx, int), legs=[tuple(map(float, l)) for l in m['out']], guide=m.get('guide'), rule=m.get('rule'), blocked=m.get('blocked'), stays=bool(m.get('stays')), state=state, hang=hang, bench=b))
                if b is not None: s.bgone.setdefault(b, np.full(E.n, -1.))[idx] = t; s.count_b = getattr(s, 'count_b', np.zeros(E.n, int)); s.count_b[idx] += 1; continue
                if m.get('stays'): hang = hang+(t,); continue
                s.count[idx] += 1; s.gone[idx] = t
    def stand(s, m):
        """the machine as it stands when move m begins -> what stands (mask)"""
        E = s.E; key = (m['state'], m['hang'], m['bench'] is not None)
        if key != getattr(s, 'now', 0):
            s.now = key; E.turn(*(m['state'] or (1, None))) if m['state'] else (setattr(E, 'T', E.T0.copy()), E.boxes())
            if m['bench'] is None:
                for t in m['hang']:
                    h = s.M[t]
                    if h['guide']: M = end_of(h)
                    else: M = np.eye(4); M[:3, 3] = sum(np.array(l[:3])/np.linalg.norm(l[:3])*l[3] for l in h['legs'])
                    if h['state'] != m['state']: E.turn(*(h['state'] or (1, None))); keep = M@E.T[h['idx']]; E.turn(*(m['state'] or (1, None))); s.fixed = getattr(s, 'fixed', {}); s.fixed.update(zip(h['idx'].tolist(), keep))
                    else: s.fixed = getattr(s, 'fixed', {}); s.fixed.update((int(i), M@s.fixed.get(int(i), E.T[i])) for i in h['idx'])
                    for i, T in s.fixed.items(): E.T[i] = T
                s.fixed = {}; E.boxes()
        return (s.bgone[m['bench']] if m['bench'] is not None else s.gone) > m['t']
def turned(axis, pivot, q):
    a = np.array(axis, float); a /= np.linalg.norm(a); t = np.radians(q[3]); K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]]); R = np.eye(3)+np.sin(t)*K+(1-np.cos(t))*K@K; p = np.array(pivot, float); M = np.eye(4); M[:3, :3] = R; M[:3, 3] = p-R@p+np.array(q[:3], float); return M
def end_of(m): g = m['guide'][-1]; M = turned(g['axis'], g['pivot'], g['way'][-1]); M[:3, 3] += sum((np.array(l[:3])/np.linalg.norm(l[:3])*l[3] for l in g.get('then', ())), np.zeros(3)); return M
def allowance(E, i, j, d):
    """a thread: both on one axis, or a fastener in the part it is screwed into; the way along that axis"""
    out = 0.
    for a, b in ((i, j), (j, i)):
        if not E.screw[E.k[a]]: continue
        z = E.T[a][:3, 2]
        if abs(z@d) < .999: continue
        v = min(4., .1*min(E.dia[E.k[a]], 160))+.3
        if E.screw[E.k[b]] or np.sort(E.h[E.k[b]])[1] < 1.6*E.dia[E.k[a]]:          # nut on stud and the like: one axis
            c = (E.lo[b]+E.hi[b])/2-(E.lo[a]+E.hi[a])/2; r = np.linalg.norm(c-z*(c@z)); out = max(out, v if r < 1.5 and abs(E.T[b][:3, 2]@z) > .99 else 0.)
        elif a == i: out = max(out, v)          # the mover is the fastener, the other is the part it leaves
    return out
def straight(E, idx, legs, stand):
    """[(mover, blocker, leg, width, place, bite at rest?, hidden by a loose allowance?)] and pairs that cannot be judged"""
    stand = stand.copy(); stand[idx] = False; J = np.flatnonzero(stand); out = []; bad = []; off = np.zeros(3); pairs = 0
    for g, (x, y, z, L) in enumerate(legs):
        d = np.array((x, y, z)); d = d/np.linalg.norm(d); a, b = np.minimum(0, d*L), np.maximum(0, d*L); lo, hi = E.lo[idx].min(0)+off+a, E.hi[idx].max(0)+off+b; near = J[((E.lo[J] < hi) & (E.hi[J] > lo)).all(1)]
        for i in idx:
            w = near[((E.lo[near] < E.hi[i]+off+b) & (E.hi[near] > E.lo[i]+off+a)).all(1)]
            if not len(w): continue
            T = E.T[i].copy(); T[:3, 3] += off; k = E.k[i]; A = E.V[k]@T[:3, :3].T+T[:3, 3]; s = E.solid(k); s = s and s.transform(T[:3]); F = E.F[k]
            if s is not None and np.einsum('ij,ij->i', E.V[k][F[:, 0]], np.cross(E.V[k][F[:, 1]], E.V[k][F[:, 2]])).sum()*np.linalg.det(T[:3, :3]) < 0: F = F[:, ::-1]
            for j in w:
                B = E.solid(E.k[j]); pairs += 1; al = allowance(E, i, j, d); r = leg(A, F, s, B and B.transform(E.T[j][:3]), d, L, al)
                if r is None: bad.append((int(i), int(j))); continue
                if r[1] is None: continue
                rest = g == 0 and leg(A, F, s, B.transform(E.T[j][:3]), d, .01, al)[0] > 0; out.append((int(i), int(j), g+1, round(float(r[0]), 2), np.round(r[1]).astype(int).tolist(), bool(rest)))
        off = off+d*L
    return out, bad, pairs
def turning(E, idx, m, stand):
    """a way with turning parts, by true distances"""
    import motion; out = []; stand = stand.copy(); stand[idx] = False; keep = E.T.copy(); poses = 0; tight = (1e9, None); axis_out = 0
    if m['legs']: r = straight(E, idx, m['legs'], stand); out += [(*q, 'legs') for q in r[0]]
    for n, g in enumerate(m['guide']):
        W = [np.array(q, float) for q in g['way']]; pv = np.array(g['pivot'], float); far = max(np.linalg.norm(np.array([[a, b, c] for a in (E.lo[i][0], E.hi[i][0]) for b in (E.lo[i][1], E.hi[i][1]) for c in (E.lo[i][2], E.hi[i][2])])-pv, axis=1).max() for i in idx); ride = g.get('crank'); hinge = re.compile(g['hinge']) if g.get('hinge') else None
        for e, (a, b) in enumerate(zip(W[:-1], W[1:])):
            go = np.linalg.norm(b[:3]-a[:3])+np.radians(abs(b[3]-a[3]))*far; go = max(go, 1e-6); t = 0.
            while True:
                q = a+(b-a)*t; M = turned(g['axis'], pv, q); poses += 1
                if ride and m['state']: E.turn(m['state'][0], ride[e]+(ride[e+1]-ride[e])*t); T1 = E.T.copy(); E.T[:] = keep; w = E.G.astype(str) == 'shaft'; E.T[w] = T1[w]; E.boxes()
                gap = 30.
                for i in idx:
                    T = M@keep[i]; c = T[:3, :3]@E.m[E.k[i]]+T[:3, 3]; h = np.abs(T[:3, :3])@E.h[E.k[i]]; J = np.flatnonzero(stand & (E.lo < c+h+30).all(1) & (E.hi > c-h-30).all(1)); A = E.solid(E.k[i])
                    if A is None: continue
                    A = A.transform(T[:3])
                    for j in J:
                        if ride and E.G[j] == 'shaft' and re.search('crankpin|web', E.name[E.k[j]]) is None and False: continue
                        B = E.solid(E.k[j])
                        if B is None: continue
                        B = B.transform(E.T[j][:3]); x = A.min_gap(B, gap)
                        if x <= 0 or x < .02:
                            X = A ^ B; V = X.volume(); th = 2*V/max(X.surface_area(), 1e-9) if V > 1 else 0.
                            if th > DEEP: out.append((int(i), int(j), n+1, round(th, 2), np.round(c).astype(int).tolist(), False, f"{'hinge ' if hinge and hinge.search(E.name[E.k[j]]) else ''}pose {np.round(q, 1).tolist()}"))
                        gap = min(gap, x)
                        if x < tight[0]: tight = (x, E.id(j))
                if t >= 1: break
                t = min(1., t+max(gap, STEP)/go)
        E.T[:] = keep; E.boxes()
        if ride and m['state']: E.turn(m['state'][0], ride[-1]); T1 = E.T.copy(); E.T[:] = keep; w = E.G.astype(str) == 'shaft'; E.T[w] = T1[w]; E.boxes()
        if g.get('then'): M = turned(g['axis'], pv, W[-1]); E.T[idx] = M@keep[idx]; E.boxes(idx); r = straight(E, idx, [tuple(l) for l in g['then']], stand); out += [(*q, 'then') for q in r[0]]
        keep2 = E.T.copy(); keep2[idx] = keep[idx]; E.T[:] = keep2; E.boxes(); keep = keep2
    seen = {}
    for q in out: k = q[:2]; seen[k] = q if k not in seen or q[3] > seen[k][3] else seen[k]
    return list(seen.values()), poses, tight
# ==================================================================== the tool
ISO_S = (3.2, 4, 5, 5.5, 7, 8, 10, 11, 13, 16, 18, 19, 24, 30, 36, 46, 60); ISO_L = (54, 54, 64, 69, 79, 89, 109, 114, 134, 159, 179, 184, 230, 285, 335, 425, 595); ISO_E1 = (3.3, 3.5, 4, 4.2, 5, 5, 6, 6.5, 7, 8, 9, 9, 11, 13.5, 15.5, 19.5, 24); ISO_E2 = (5, 5.5, 6, 6.3, 7, 8, 9, 9.5, 11, 12.5, 14, 14.5, 17.5, 20, 23.5, 29.5, 35)
def combination(s):
    """a combination spanner for s across the flats: width of the open head, of the ring head, overall length, thickness of both heads. ISO 3318:2016 table 1 (2.1 s + 7 and 1.5 s + 2), ISO 7738:2015 table 1 (longest of the short series up to 19, above it the shortest of the medium one)"""
    g = lambda t: float(np.interp(s, ISO_S, t))*max(1., s/60); return 2.1*s+7, 1.5*s+2, g(ISO_L), g(ISO_E1), g(ISO_E2)
def flats(E, k):
    """width across the flats, on a cut through the solid just under each end, where a spanner grips; the smaller one. The box of the piece can show a round washer face instead, which is wider"""
    h, m = E.h[k], E.m[k]; a = 2*h[:2].min(); g = min(.36*a, 2*h[2]-1)/2; d = np.arange(0, np.pi, np.pi/180); d = np.stack([np.cos(d), np.sin(d)]); out = [a]; S = E.solid(k)
    for z in (m[2]+h[2]-g, m[2]-h[2]+g):
        q = S.slice(float(z)).to_polygons() if S is not None else []
        if len(q): w = np.concatenate(q)@d; w = float((w.max(0)-w.min(0)).min()); out += [w] if w > .6*a else []          # less is the shank of the screw, not its head
    return min(out)
def spanner(E, i, stand):
    """'' when a socket goes on, or a combination spanner swings through 30 degrees, the whole sector: with its open end, or with its ring, which must also go on and off from above, past the thread that stands out. Else the names in the best try.
    The width of the shank is not published: it is taken as wide as the ring head over its whole length, which no common spanner exceeds. The hand is not looked at"""
    k = E.k[i]; T = E.T[i]; h, m = E.h[k], E.m[k]; a = flats(E, k); b1, b2, L, e1, e2 = combination(a); R = T.copy(); R[:3, 3] = T[:3, :3]@m+T[:3, 3]; c = R[:3, 3]; r = L+260; J = np.flatnonzero(stand & (E.lo < c+r).all(1) & (E.hi > c-r).all(1)); J = J[J != i]; best = None; z = R[:3, 2]
    axis = lambda j: abs(E.T[j][:3, 2]@z) > .99 and np.linalg.norm((q := (E.lo[j]+E.hi[j])/2-c)-z*(q@z)) < 2 and np.sort(E.h[E.k[j]])[1] < 1.4*a
    on = [j for j in J if axis(j)]; B = [(j, E.solid(E.k[j]).transform(E.T[j][:3])) for j in J if E.solid(E.k[j]) is not None and j not in on]; grip = min(.36*a, 2*h[2]-1)
    def meets(tool, G): t = tool.transform(G[:3]); q = t.bounding_box(); return [E.id(j) for j, b in B if (E.lo[j] < q[3:]).all() and (E.hi[j] > q[:3]).all() and (X := t ^ b).volume() > 20 and 2*X.volume()/X.surface_area() > .25]
    def fan(head, high, z0): one = m3.Manifold.cylinder(high, head/2, head/2, 32)+m3.Manifold.cube((L-head/2, b2, high)).translate((0, -b2/2, 0)); return m3.Manifold.batch_boolean([one.rotate((0, 0, w)) for w in (0, 7.5, 15, 22.5, 30)], m3.OpType.Add).translate((0, 0, z0))
    for s in (1, -1):
        G = R.copy(); G[:3, :3] = R[:3, :3]@np.diag([1, s, s]); z0 = h[2]-grip; bore = m3.Manifold.cylinder(400, .32*a, .32*a, 24).translate((0, 0, z0-1)); W = meets(m3.Manifold.cylinder(grip+210, .65*a+2, .65*a+2, 32).translate((0, 0, z0))-bore, G)
        if not W or not meets(m3.Manifold.cylinder(grip+150, .7*a, .7*a, 32).translate((0, 0, z0))-bore, G): return ''
        best = W if best is None or len(W) < len(best) else best; u = G[:3, 2]; out = max([0.]+[float(((E.V[E.k[j]]@E.T[j][:3, :3].T+E.T[j][:3, 3]-c)@u).max())-h[2] for j in on])
        for tool in (fan(b1, e1, z0)-bore, fan(b2, e2+grip+out+2, z0)-bore):          # the ring's room holds its way up over the thread as well
            for q in range(0, 360, 15):
                W = meets(tool.rotate((0, 0, q)), G)
                if not W: return ''
                best = W if len(W) < len(best) else best
    return ', '.join(best[:4])
# ==================================================================== the books
def audit(E, O, P=None):
    """[(grave?, text)]"""
    o = Order(E, O); out = []; say = lambda bad, t: out.append((bool(bad), t)); unit = 'unit' in O; S = O['steps']; N = lambda L, n=6: ', '.join(f'{v}x {k}' for k, v in collections.Counter(L).most_common(n)); kd = lambda w: N([E.name[E.k[i]] for i in w])
    say(0, f'pieces in the files: {E.n} in {len(E.sha)} files of the engine; left out by name: {E.left_out}'); made = O.get('solids'); old = [q for q in E.sha if not isinstance(made, dict) or made.get(q) != E.sha[q]]; say(old, f'made on other solids than those in the folder: {", ".join(old) or "none"}')
    never = np.flatnonzero(o.count == 0); say(len(never) and not unit, f'never leave: {len(never)}' + ('' if unit else f' ({kd(never)})')); tw = np.flatnonzero(o.count > 1); say(len(tw), f'leave twice: {len(tw)} ({kd(tw)})'); say(o.lost, f'names without a piece: {len(o.lost)} ({", ".join(o.lost[:5])})')
    ids = collections.Counter(q['id'] for q in S); say(any(v > 1 for v in ids.values()), f'step names used twice: {[k for k, v in ids.items() if v > 1][:8]}'); bl = [m for m in o.M if m['blocked']]; say(bl, f'moves the search itself wrote down as blocked: {len(bl)} in {len({m["id"] for m in bl})} steps')
    cb = getattr(o, 'count_b', np.zeros(E.n, int)); g = np.zeros(E.n, bool); g[[i for q in O.get('made', ()) for i in E.unpack(q['pieces'])[0]]] = True; lump = [i for m in o.M if len(m['idx']) > 1 and not m['stays'] and m['bench'] is None for i in m['idx'] if not g[i] and not cb[i]]; say(lump, f'leave as one with others, never stripped, and not said to be made one: {len(lump)} ({kd(lump)})')
    w = np.flatnonzero(cb > 0); say((o.count[w] == 0).any(), f'stripped on a bench but never brought there: {int((o.count[w] == 0).sum())}'); say((cb > 1).sum(), f'taken off twice on benches (hung pieces are named twice by intent): {int((cb > 1).sum())}')
    hung = {i for m in o.M if m['stays'] and m['bench'] is None for i in m['idx'].tolist()}; say(any(o.count[i] == 0 for i in hung) and not unit, f'only shifted, never taken away: {sum(o.count[i] == 0 for i in hung)}')
    B = [q['back'] for q in O.get('together', ()) if 'back' in q]; f = [q['id'] for q in S if q['moves']]; say(sorted(B) != sorted(f), f'putting together: {len(B)} steps backwards of {len(f)} with moves; missing {[q for q in f if q not in set(B)][:6]}, twice {[k for k, v in collections.Counter(B).items() if v > 1][:6]}, unknown {[q for q in B if q not in ids][:6]}')
    r = [q for q in B if not q.startswith('bench_')]; want = [q for q in f if not q.startswith('bench_')][::-1]; say(r != want, 'putting together runs in the opposite order'+('' if r == want else f': NO, first difference at {next((a, b) for a, b in zip(r+["end"], want+["end"]) if a != b) if r != want else ""}'))
    ru = [m for m in o.M if m['rule']]; say(0, f'judged by rule, not swept: {len(ru)} moves ({N([E.name[E.k[m["idx"][0]]] for m in ru if len(m["idx"])])})'); un = [q['id'] for q in S if q.get('unjudged')]; say(0, f'steps whose every hit counts as "not judged": {un[:20]}')
    ha = [m for m in o.M if len(m['idx']) and re.search(r'(^|[._])(bolt|nut|screw|hex|cap_m\d)', E.name[E.k[m['idx'][0]]].split('.')[1]) and not re.search('washer|lock|nipple', E.name[E.k[m['idx'][0]]]) and not S[m['step']].get('tool', '').startswith(('socket', 'jack', 'ring', 'spanner', 'key', 'tube'))]; say(ha, f'bolts, nuts and screws that leave in a step without a tool that is tested: {len(ha)} ({N([(m["id"], S[m["step"]].get("tool")) for m in ha])})')
    heavy = collections.defaultdict(list)
    for m in o.M:
        if m['bench'] is None and len(m['idx']):
            q = S[m['step']]; kg = float(E.kg[E.k[m['idx']]].sum())
            if kg > 25*q.get('people', 1) and not (q.get('lift') or q.get('hoist')): heavy['no hoist named'].append((round(kg), m['id']))
            if kg > 11500 and 'yard' not in str(q.get('lift')): heavy['over 11.5 t, not the yard\'s crane'].append((round(kg), m['id']))
            if kg > 100 and not q.get('hook') and not q.get('hoist'): heavy['over 100 kg and the height of the hook is never compared'].append((round(kg), m['id']))
    for k, L in heavy.items(): say(k != 'over 100 kg and the height of the hook is never compared', f'{k}: {len(L)} loads, heaviest {sorted(set(L), reverse=True)[:5]}')
    return out, o
# ==================================================================== what still stands must hang together
def contacts(E, jobs, gap=.6):
    """pairs of pieces nearer than `gap`, in the place as drawn"""
    lo, hi = E.lo-gap/2, E.hi+gap/2; o = np.argsort(lo[:, 1]); end = np.searchsorted(lo[o, 1], hi[o, 1], 'right'); P = []
    for a in range(E.n):
        i = o[a]; J = o[a+1:end[a]]; J = J[((lo[J][:, [0, 2]] <= hi[i][[0, 2]]) & (hi[J][:, [0, 2]] >= lo[i][[0, 2]])).all(1)]
        if len(J): P.append(np.c_[np.full(len(J), i), J])
    P = np.concatenate(P); R = np.einsum('nji,njk->nik', E.T[P[:, 0]][:, :3, :3], E.T[P[:, 1]][:, :3, :3]); t = np.einsum('nji,nj->ni', E.T[P[:, 0]][:, :3, :3], E.T[P[:, 1]][:, :3, 3]-E.T[P[:, 0]][:, :3, 3])
    for a, b in ((0, 1), (1, 0)): A = E.T[P[:, a]][:, :3, :3]; S = np.einsum('nji,njk->nik', A, E.T[P[:, b]][:, :3, :3]); c = np.einsum('nij,nj->ni', S, E.m[E.k[P[:, b]]])+np.einsum('nji,nj->ni', A, E.T[P[:, b]][:, :3, 3]-E.T[P[:, a]][:, :3, 3]); h = np.einsum('nij,nj->ni', np.abs(S), E.h[E.k[P[:, b]]]); ok = (np.abs(c-E.m[E.k[P[:, a]]]) <= h+E.h[E.k[P[:, a]]]+gap).all(1); P, R, t = P[ok], R[ok], t[ok]
    key = np.c_[E.k[P], np.round(R.reshape(-1, 9)*1e4), np.round(t*20)].astype(np.int64); _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); print(f'{len(P)} pairs of boxes, {len(first)} different', flush=True); global _E; _E = E; ch = np.array_split(first[np.argsort(E.k[P[first, 0]])], max(1, jobs*40)); global _P; _P = (P, R, t, gap)
    with mp.get_context('fork').Pool(jobs, initializer=calm) as pool: r = dict(q for L in pool.imap_unordered(_near, ch) for q in L)
    return P[np.array([r[int(q)] for q in first])[inv.ravel()]]
def _near(ch):
    E = _E; P, R, t, gap = _P; out = []
    for n in ch:
        A, B = E.solid(E.k[P[n, 0]]), E.solid(E.k[P[n, 1]]); out.append((int(n), True if A is None or B is None else A.min_gap(B.transform(np.c_[R[n], t[n]]), gap*1.01) < gap))
    return out
def support(E, o, jobs):
    """read backwards: every body that comes must touch something that already hangs together with the bedplate's feet. -> [(kg, step, body, how long it hangs, moves)]"""
    P = contacts(E, jobs); up = np.arange(E.n+1); G = E.n; foot = [i for i in range(E.n) if E.name[E.k[i]].startswith('bedplate.') and re.search(r'chock|holding_down|tank_top|foundation', E.name[E.k[i]])]
    def root(i):
        while up[i] != i: up[i] = up[up[i]]; i = up[i]
        return i
    N = [[] for _ in range(E.n)]; [(N[a].append(b), N[b].append(a)) for a, b in P.tolist()]; for_ = {}; here = np.zeros(E.n, bool); wait = {}; done = []
    def put(idx, tag):
        for i in idx: here[i] = True; up[root(i)] = root(int(idx[0]))
        for i in idx:
            for j in N[i]:
                if here[j]: up[root(i)] = root(j)
    for i in foot: up[root(i)] = root(G)
    rest = np.flatnonzero(o.count == 0); [put([i], None) for i in rest]
    for m in reversed([m for m in o.M if m['bench'] is None and not m['stays'] and len(m['idx'])]):
        put(m['idx'].tolist(), m); i = int(m['idx'][0])
        if root(i) != root(G): wait[i] = m
        for q in [q for q in wait if root(q) == root(G)]: w = wait.pop(q); done.append((float(E.kg[E.k[w['idx']]].sum()), w['id'], E.id(q), w['t']-m['t'], m['id']))
    done += [(float(E.kg[E.k[w['idx']]].sum()), w['id'], E.id(q), -1, 'never') for q, w in wait.items()]; return sorted(done, reverse=True)
# ==================================================================== a sample of moves
_E = _O = _T = None
def _judge(t):
    calm(2); E, o = _E, _O; m = o.M[t]; t0 = time.time(); idx = m['idx']
    try:
        stand = o.stand(m); r = dict(t=t, step=m['id'], move=m['j'], body=E.id(idx[0]), parts=len(idx), kg=round(float(E.kg[E.k[idx]].sum()), 2), rule=m['rule'])
        if m['guide']: h, r['poses'], g = turning(E, idx, m, stand); r['tightest'] = [round(float(g[0]), 2), g[1]]; bad = []; r['pairs'] = 0; o.now = 0
        else: h, bad, r['pairs'] = straight(E, idx, m['legs'], stand)
        r['hits'] = [dict(mover=E.id(q[0]), blocker=E.id(q[1]), leg=q[2], wide=q[3], at=q[4], rest=q[5], note=q[6] if len(q) > 6 else '') for q in sorted(h, key=lambda q: -q[3])[:30]]; r['open_solids'] = [(E.id(a), E.id(b)) for a, b in bad[:5]]
        if _T and re.search(r'(^|_)(bolt|nut|screw|hex)', E.name[E.k[idx[0]]].split('.')[1]) and str(o.O['steps'][m['step']].get('tool')) == 'socket' and not re.search('washer|lock|nipple|u_bolt|captive', E.name[E.k[idx[0]]]): stand[idx] = False; r['tool'] = spanner(E, int(idx[0]), stand)
    except Exception as e: r = dict(t=t, step=m['id'], move=m['j'], error=repr(e))
    r['s'] = round(time.time()-t0, 1); return r
def verdicts(files):
    """what prove.py wrote (its --out file, not the journal, which may hold older verdicts): (step, move) -> [(verdict, why, blockers)]; the steps it judged; pieces without room for a tool"""
    d = {}; steps = set(); tools = set()
    for f in files:
        r = json.load(open(f)); h = r['summary']; steps |= set((h.get('part') or {}).get('steps') or ['*']); steps -= {q.split(' (')[0] for q in h.get('not_judged_yet', ())}; [d.setdefault((q['step'], q['move']), []).append((q['verdict'], q.get('why'), [x['blocker'] for x in q['by']])) for q in r['refused']]; tools |= {(q['step'], q['piece']) for q in r['tools']}
    return d, steps, tools
def draw(o, n, seed, only=None):
    """by lot, but every step name gets its turn: first one move of each kind of step, then the rest at random"""
    rng = np.random.default_rng(seed); M = [m for m in o.M if len(m['idx']) and (only is None or m['id'] in only or re.sub(r'(_\d+)+$', '', m['id']) in only)]; by = collections.defaultdict(list); [by[re.sub(r'(_\d+)+$', '', m['id'])].append(m['t']) for m in M]; first = [int(rng.choice(v)) for v in by.values()]
    if len(first) > n: first = [int(q) for q in rng.choice(first, n, replace=False)]
    rest = np.setdiff1d([m['t'] for m in M], first); return sorted(first+[int(q) for q in rng.choice(rest, min(len(rest), n-len(first)), replace=False)])
def sample(E, O, a):
    global _E, _O, _T; o = Order(E, O); T = draw(o, a.sample, a.seed, a.steps and set(a.steps.split(',')))
    if a.rules: T = sorted(set(T) | {m['t'] for m in o.M if m['rule']})
    print(f'seed {a.seed}: {len(T)} moves of {len(o.M)}, {len({o.M[t]["id"] for t in T})} steps', flush=True); _E, _O, _T = E, o, True; [E.solid(k) for k in range(0)]; E.turn(1, None); T.sort(key=lambda t: (str(o.M[t]['state']), o.M[t]['hang'], str(o.M[t]['bench']))); R = []
    with (mp.get_context('fork').Pool(a.jobs, initializer=calm) if a.jobs > 1 else __import__('contextlib').nullcontext()) as P:
        for r in (P.imap(_judge, T, chunksize=2) if P else map(_judge, T)): R.append(r)
    d, steps, tools = verdicts(a.proof.split(',')) if a.proof else ({}, set(), set()); C = collections.Counter(); same = other = 0
    for r in R:
        if 'error' in r: C['error'] += 1; print('ERROR', r); continue
        mine = 'blocked' if any(not h['rest'] for h in r['hits']) else 'shares space' if r['hits'] else 'clear'; th = d.get((r['step'], r['move'])); r['mine'] = mine; r['theirs'] = None if r['step'] not in steps and '*' not in steps else 'clear' if not th else th[0][0]; r['their_by'] = th[0][2][:6] if th else []; C[(mine, r['theirs'])] += 1
        if r['theirs'] and mine != r['theirs']: print('DIFFER', r['step'], r['move'], r['body'], '| here:', mine, [(h['mover'], h['blocker'], h['wide'], h['at'], h['note']) for h in r['hits'][:3]], '| prove.py:', r['theirs'], r['their_by'][:3], flush=True)
        elif not r['theirs'] and mine != 'clear': print('HIT', r['step'], r['move'], r['body'], mine, [(h['mover'], h['blocker'], h['wide'], h['at'], h['note']) for h in r['hits'][:3]], 'search said', o.M[r['t']]['blocked'], flush=True)
        if r.get('tool') and (r['step'], r['body']) not in tools: print('TOOL', r['step'], r['body'], 'no room here:', r['tool'], '| prove.py had room' if r['theirs'] else '', flush=True)
        if r['open_solids']: print('OPEN SOLID, not judged:', r['open_solids'])
    print('here, prove.py:', {str(k): v for k, v in C.items()}); a.out and json.dump(dict(seed=a.seed, solids=E.sha, moves=R), open(a.out, 'w')); return R
# ==================================================================== faults planted here
class Toy(Machine):
    def __init__(s, parts):
        """[(name, material, manifold, place)]"""
        s.name, s.mat, s.V, s.F, T = [], [], [], [], []; s.sha = {}; s.left_out = {}
        for n, m, q, p in parts: g = q.to_mesh64(); s.name.append(n); s.mat.append(m); s.V.append(np.asarray(g.vert_properties)[:, :3].astype(float)); s.F.append(np.asarray(g.tri_verts).astype(np.int64)); M = np.eye(4); M[:3, 3] = p; T.append(M)
        s.k = np.arange(len(parts)); s.T0 = np.array(T); s.cyl = np.zeros(len(parts), int); s.finish()
def plant():
    cy = lambda r, h, r0=0, n=48: m3.Manifold.cylinder(h, r, r, n)-(m3.Manifold.cylinder(h+2, r0, r0, n).translate((0, 0, -1)) if r0 else m3.Manifold()); bx = lambda x, y, z: m3.Manifold.cube((x, y, z), True); r = []
    def say(t, ok): r.append(bool(ok)); print('CAUGHT' if ok else 'MISSED', t, flush=True)
    go = lambda E, i, legs, gone=(): [E.id(q[1]) for q in straight(E, np.atleast_1d(i), legs, ~np.isin(np.arange(E.n), gone))[0]]; up = [(0, 0, 1, 200.)]
    bolt = cy(12, 8, n=6).translate((0, 0, 40))+cy(6, 41); plate = bx(100, 100, 40).translate((0, 0, 20))-cy(6.3, 42).translate((0, 0, -1)); E = Toy([('t.bolt_m12', 'steel', bolt, (0, 0, 0)), ('t.plate', 'steel', plate, (0, 0, 0)), ('t.lid', 'steel', bx(100, 100, 2), (0, 0, 65)), ('t.wool', 'lagging', bx(100, 100, 30), (0, 0, 90))])
    say('a bolt under a lid 2 mm thick, 16 mm above its head; the same bolt with lid and wool away goes', go(E, 0, up) == ['t.lid#0', 't.wool#0'] and not go(E, 0, up, [2, 3])); say('raised 15.9 mm only it stays under the lid', not go(E, 0, [(0, 0, 1, 15.9)]) and go(E, 0, [(0, 0, 1, 17.)]))
    s = np.r_[0:0]; ring = cy(30, 8, 20.2); shaft = cy(20, 300)+cy(26, 20)+cy(26, 20).translate((0, 0, 280)); E = Toy([('t.ring', 'steel', ring, (0, 0, 100)), ('t.shaft', 'steel', shaft, (0, 0, 0))]); say('a closed ring between two collars of a shaft: up, down, aside and slanting', all(go(E, 0, [(*d, 400.)]) for d in ((0, 0, 1), (0, 0, -1), (1, 0, 0), (.6, .3, .74)))); say('  and it slides 150 mm along the shaft', not go(E, 0, [(0, 0, 1, 150.)]))
    E = Toy([('t.plate_a', 'steel', bx(40, 40, 5), (0, 0, 0)), ('t.stud_m30', 'steel', cy(15, 100), (33, 0, -20))]); say('a plate that goes 2 mm deep into the side of a stud that only stands parallel beside it (prove.py allows 3.3)', go(E, 0, up) == ['t.stud_m30#0'])
    nut = cy(12, 10, 6.2, 6); W = lambda x: Toy([('t.nut_m12', 'steel', nut, (0, 0, 0)), ('t.stud_m12', 'steel', cy(5.9, 40), (0, 0, -20)), ('t.wall_a', 'steel', bx(4, 400, 400), (x, 0, 0)), ('t.wall_b', 'steel', bx(4, 400, 400), (-x, 0, 0)), ('t.roof', 'steel', bx(400, 400, 4), (0, 0, 60)), ('t.floor', 'steel', bx(400, 400, 4)-cy(7, 9).translate((0, 0, -4)), (0, 0, -2.3)), ('t.post', 'steel', bx(10, 10, 400), (0, 40 if x < 60 else 4000, 0)), ('t.post_b', 'steel', bx(10, 10, 400), (0, -40 if x < 60 else 4000, 0))]); w, v = spanner(W(20), 0, np.ones(8, bool)), spanner(W(300), 0, np.ones(8, bool)); say(f'a nut between two walls under a roof, no spanner turns ({w}); with room it does ({v or "room"})', w and not v)
    X = lambda roof, back: Toy([('t.nut_m12', 'steel', nut, (0, 0, 0)), ('t.stud_m12', 'steel', cy(5.9, 40), (0, 0, -20)), ('t.wall', 'steel', bx(4, 400, 400), (-back-2, 0, 0)), ('t.roof', 'steel', bx(600, 600, 4), (0, 0, roof+2)), ('t.floor', 'steel', bx(600, 600, 4)-cy(7, 9).translate((0, 0, -4)), (0, 0, -2.3))]); t = [spanner(X(*q), 0, np.ones(5, bool)) for q in ((58, 18), (28, 18), (58, 16), (28, 60))]; say(f'a nut 18 mm before a wall: too near for the open end (25.3), the ring (16.6) goes on; under a low roof it cannot be put on, 16 mm before the wall it has no room; 60 mm away the open end goes under the low roof ({t})', not t[0] and t[1] and t[2] and not t[3])
    hexa = cy(17/3**.5, 8, n=6).translate((0, 0, 2))+cy(9.5, 2.1)+cy(5, 30).translate((0, 0, -29)); w = flats(Toy([('t.hex_m10', 'steel', hexa, (0, 0, 0))]), 0); say(f'a head of 17 across the flats on a washer face of 19: the tool taken is for {w:.1f}', abs(w-17) < .1)
    # the books, on a small order
    P = [('t.bolt_m12', 'steel', bolt, (0, 0, 0)), ('t.plate', 'steel', plate, (0, 0, 0)), ('bedplate.chock', 'steel', bx(100, 100, 10), (0, 0, -5.)), ('t.lid', 'steel', bx(100, 100, 2), (0, 0, 60))]; E = Toy(P); st = lambda i, k, **q: dict(id=i, tool='socket', people=2, moves=[dict(pieces={k: '0'}, out=[[0, 0, 1, 200]], **q)]); S = [st('lid', 't.lid'), st('bolt', 't.bolt_m12'), st('plate', 't.plate'), st('chock', 'bedplate.chock')]; mk = lambda S: dict(steps=S, solids={}, together=[dict(back=q['id']) for q in S[::-1]])
    def runs(S, b=None):
        O = mk(S); O['together'] = b or O['together']; f, o = audit(E, O); g = [t for x, t in f if x]; return [t for m in o.M for t in [m['id']] if len(m['idx']) and go(E, m['idx'], m['legs'], np.flatnonzero(~(o.gone > m['t'])))], g
    b, g = runs(S); say('the right order passes', not b and not g); b, g = runs([S[1], S[0], S[2], S[3]]); say(f'the bolt taken before the lid it lies under: {b}', b == ['bolt']); b, g = runs(S[:2]+S[3:]); say(f'a piece that never leaves: {[q[:30] for q in g]}', any('never leave' in q for q in g)); b, g = runs(S+[st('again', 't.lid')]); say('a piece named twice', any('leave twice' in q for q in g)); b, g = runs(S, [dict(back=q['id']) for q in (S[3], S[1], S[2], S[0])]); say('back in another order than forward', any('opposite' in q for q in g)); b, g = runs(S, [dict(back=q['id']) for q in S[:0:-1]]); say('a step missing on the way back', any('putting together:' in q for q in g))
    o = Order(E, mk(S)); q = support(E, o, 1); say(f'the lid that hangs 11 mm above everything floats: {[(x[1], x[4]) for x in q]}', [x[1] for x in q] == ['lid'])
    # a door: a long bar that turns
    bar = bx(20, 20, 400); wall = bx(20, 600, 900)-bx(40, 200, 100); E = Toy([('t.bar', 'steel', bar, (0, 0, 0)), ('t.wall', 'steel', wall, (-100, 0, 0))]); G = lambda w: dict(legs=[], state=None, guide=[dict(axis=[0, 1, 0], pivot=[0, 0, 0], way=w)]); m = [turning(E, np.array([0]), G(w), np.ones(2, bool))[0] for w in ([[0, 0, 0, 0], [250, 0, 0, 0], [250, 0, 0, 90], [-500, 0, 0, 90]], [[0, 0, 0, 0], [-500, 0, 0, 0]], [[0, 0, 0, 0], [0, 0, 0, 90]])]; say('a bar laid down goes out by the door, upright it does not, and turned on the spot it strikes the wall', not m[0] and m[1] and m[2])
    print('all planted faults are caught' if all(r) else f'{r.count(False)} MISSED'); return all(r)
def main():
    p = argparse.ArgumentParser(); p.add_argument('order', nargs='?'); p.add_argument('--plant', action='store_true'); p.add_argument('--audit', action='store_true'); p.add_argument('--support', action='store_true'); p.add_argument('--sample', type=int); p.add_argument('--seed', type=int, default=1); p.add_argument('--steps'); p.add_argument('--rules', action='store_true'); p.add_argument('--proof'); p.add_argument('--folder'); p.add_argument('--jobs', type=int, default=1); p.add_argument('--out'); a = p.parse_args(); calm(2) if a.jobs == 1 else None
    if a.plant: sys.exit(0 if plant() else 1)
    E = Machine(a.folder); O = json.load(open(a.order)); print('solids:', ', '.join(f'{k} {v}' for k, v in E.sha.items()), '| order', hashlib.sha256(open(a.order, 'rb').read()).hexdigest()[:12], flush=True)
    if a.audit: [print('FAULT ' if b else 'ok    ', t) for b, t in audit(E, O)[0]]
    if a.sample: sample(E, O, a)
    if a.support:
        q = support(E, Order(E, O), a.jobs); print(f'{len(q)} bodies touch nothing that hangs together with the bedplate when they stand alone; heaviest:'); [print(f'{k:9.1f} kg {s}: {b}, for {n} moves, until {u}') for k, s, b, n, u in q[:60]]; a.out and json.dump(q, open(a.out, 'w'))
if __name__ == '__main__': main()
