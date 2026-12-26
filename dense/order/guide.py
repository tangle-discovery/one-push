"""Moves that turn: the way of a big piece hung in chain hoists through a door, found and judged.     python dense/order/guide.py  (self-test)
A guided way is a list of poses [dx, dy, dz, degrees]: the body turned by so many degrees about `axis` through `pivot`, then shifted. Between two poses shift and angle run evenly.
HOW IT IS JUDGED. The skins of everything that stands are sampled closer than one cell (VOX = 10 mm) and marked in a grid; a distance transform gives for every cell the way to the nearest marked cell. The skin of the moving body is sampled so close that no point of it is farther than S = 8 mm from a sample.
Real distance between the skins >= distance read - VOX*(sqrt(3)+1/2) - S - 1: half a cell's diagonal on each side, half a cell between marks on the standing skin, and S for the farthest a point of the mover's skin lies from a sample. A pose is good for all poses nearer than its distance: so the poses tried lie so close that no point travels more than twice the proved distance between them. Nothing is guessed; where it says no, there may be room of up to 31 mm it cannot see.
Skins only: the way must begin where the two are apart, so straight legs (sweep.py, exact) first take the piece out of its seat."""
import numpy as np, heapq, sys, os, re
from scipy import ndimage
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from calm import calm
VOX, S = 10., 8.; ERR = VOX*(3**.5+.5)+S+1
def skin(V, F, s):
    """points on every triangle so that no point of the skin is farther than s/2*1.2 from one"""
    A, B, C = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]; L = np.sqrt(np.max([((A-B)**2).sum(1), ((B-C)**2).sum(1), ((C-A)**2).sum(1)], 0)); n = np.maximum(1, np.ceil(L/s)).astype(int); out = []
    for k in np.unique(n):
        w = n == k; i, j = np.meshgrid(np.arange(k+1), np.arange(k+1)); ok = i+j <= k; a, b = i[ok]/k, j[ok]/k; out.append((A[w][:, None]+a[None, :, None]*(B[w]-A[w])[:, None]+b[None, :, None]*(C[w]-A[w])[:, None]).reshape(-1, 3))
    return np.concatenate(out)
def cut(T, lo, hi, most=300.):
    """triangles halved at their longest side until none is longer than `most`; what lies outside the box is dropped on the way"""
    out = []
    while len(T):
        T = T[((T.max(1) > lo) & (T.min(1) < hi)).all(1)]; e = np.stack([((T[:, a]-T[:, b])**2).sum(1) for a, b in ((0, 1), (1, 2), (2, 0))], 1); big = e.max(1) > most*most; out.append(T[~big]); T = T[big]; q = e[big].argmax(1); r = np.arange(len(T)); A, B, C = T[r, q], T[r, (q+1) % 3], T[r, (q+2) % 3]; M = (A+B)/2; T = np.concatenate([np.stack([A, M, C], 1), np.stack([M, B, C], 1)])
    return np.concatenate(out) if out else np.zeros((0, 3, 3))
def key(P, s): k = np.floor(P/s).astype(np.int64); k -= k.min(0); n = k.max(0)+1; return (k[:, 0]*n[1]+k[:, 1])*n[2]+k[:, 2]
def thin(P, s): return P[np.unique(key(P, s), return_index=True)[1]] if len(P) else P
class Field:
    """distance to everything in J (piece numbers) inside the box lo..hi"""
    def __init__(f, E, J, lo, hi, vox=VOX, s=S):
        f.lo = np.asarray(lo, float); f.v = vox; f.n = np.ceil((np.asarray(hi, float)-f.lo)/vox).astype(int); lab = np.zeros(f.n, np.int32); f.J = list(map(int, J)); f.err = s+1+vox*(3**.5+.5)
        for q, j in enumerate(f.J):
            k = E.k[j]; V = E.V[k]@E.T[j][:3, :3].T+E.T[j][:3, 3]; T = cut(V[E.F[k]], f.lo, f.lo+f.n*vox)
            for a in range(0, len(T), 1500):
                t = T[a:a+1500]; P = np.floor((skin(t.reshape(-1, 3), np.arange(3*len(t)).reshape(-1, 3), vox*.8)-f.lo)/vox).astype(int); P = P[((P >= 0) & (P < f.n)).all(1)]; lab[P[:, 0], P[:, 1], P[:, 2]] = q+1
        f.d = ndimage.distance_transform_edt(lab == 0, sampling=vox).astype(np.float32); f.lab = lab
    def at(f, P):
        """distance at points; outside the box nothing is known to stand: the distance to the box's wall is not counted, so the box must hold all there is"""
        q = np.floor((P-f.lo)/f.v).astype(int); ok = ((q >= 0) & (q < f.n)).all(-1); q = np.clip(q, 0, f.n-1); r = f.d[q[..., 0], q[..., 1], q[..., 2]]; return np.where(ok, r, 1e4)
    def who(f, p):
        """the piece whose mark is nearest"""
        q = np.clip(np.floor((p-f.lo)/f.v).astype(int), 0, f.n-1); r = int(f.d[tuple(q)]/f.v)+2; a = np.maximum(0, q-r); w = f.lab[tuple(slice(x, y) for x, y in zip(a, q+r+1))]; m = np.argwhere(w > 0)
        return f.J[w[tuple(m[((m+a-q)**2).sum(1).argmin()])]-1] if len(m) else None
def turn(axis, deg):
    a = np.asarray(axis, float); a = a/np.linalg.norm(a); t = np.radians(deg); K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]]); return np.eye(3)+np.sin(t)*K+(1-np.cos(t))*K@K
def pose(P, axis, pivot, q): return (P-pivot)@turn(axis, q[3]).T+pivot+np.asarray(q[:3], float)
def body(E, idx, s=S):
    """points on the skin of the moving pieces, none of the skin farther than s from one; long slivers are cut first, so they do not cost their length squared"""
    out = []; far = np.full(3, 1e9)
    for i in idx:
        T = cut((E.V[E.k[i]]@E.T[i][:3, :3].T+E.T[i][:3, 3])[E.F[E.k[i]]], -far, far, 12*s)
        for a in range(0, len(T), 20000): t = T[a:a+20000]; out.append(thin(skin(t.reshape(-1, 3), np.arange(3*len(t)).reshape(-1, 3), s*.8), s*.35))
    return thin(np.concatenate(out), s*.35)
def judge(f, P, axis, pivot, way):
    """(proved clearance in mm at the tightest place, pose there, piece there): the whole way, no gap between the poses tried. Negative: no proof"""
    R = float(np.linalg.norm(P-pivot, axis=1).max()); low = (1e9, None, None)
    for a, b in zip(way[:-1], way[1:]):
        a, b = np.array(a, float), np.array(b, float); go = np.linalg.norm(b[:3]-a[:3])+np.radians(abs(b[3]-a[3]))*R; t = 0.
        while True:
            q = a+(b-a)*t; X = pose(P, axis, pivot, q); d = f.at(X); m = int(d.argmin()); c = float(d[m])-f.err
            if c < low[0]: low = (c, q.round(1).tolist(), f.who(X[m]))
            if c <= 0: return low
            if t >= 1: break
            t = min(1., t+max(c, .5)/max(go, 1e-6))          # until then no point has gone farther than c
    return low
def find(f, P, axis, pivot, start, goal, grid=(50., 50., 5.), free=(0, 2), box=None, need=6., most=400000):
    """a way from `start` to where goal(pose) is true: A* over two shifts (free = which of x, y, z) and the angle, on a grid. Returns poses or None and the nearest it came"""
    u, v = free; gx, gz, ga = grid; R = float(np.linalg.norm(P-pivot, axis=1).max()); P = P[np.unique(np.floor(P/30).astype(int), axis=0, return_index=True)[1]]; seen = {}
    def q(n): p = list(map(float, start)); p[u] += n[0]*gx; p[v] += n[1]*gz; p[3] += n[2]*ga; return p
    def ok(n):
        if n not in seen: p = q(n); seen[n] = box is not None and not all(l <= x <= h for x, (l, h) in zip((p[u], p[v], p[3]), box)) and -1. or float(f.at(pose(P, axis, pivot, p)).min())-f.err
        return seen[n]
    def edge(a, b):
        for t in (.25, .5, .75):
            p = [x+(y-x)*t for x, y in zip(q(a), q(b))]
            if float(f.at(pose(P, axis, pivot, p)).min())-f.err < need: return False
        return True
    s = (0, 0, 0); H = [(goal(q(s))[1], 0., s)]; best = {s: 0.}; back = {}; close = (goal(q(s))[1], s); step = [(a, b, c) for a in (-1, 0, 1) for b in (-1, 0, 1) for c in (-1, 0, 1) if (a, b, c) != (0, 0, 0)]
    while H and len(seen) < most:
        _, g, n = heapq.heappop(H)
        if g > best.get(n, 1e18): continue
        done, h = goal(q(n))
        if h < close[0]: close = (h, n)
        if done:
            W = [n]
            while n in back: n = back[n]; W.append(n)
            W = W[::-1]; out = [W[0]]; k = 0
            while k < len(W)-1:                                                   # straighten: the farthest pose that can be reached evenly
                j = len(W)-1
                while j > k+1 and judge(f, P, axis, pivot, [q(W[k]), q(W[j])])[0] < need: j = k+max(1, (j-k)//2)
                out.append(W[j]); k = j
            return [q(n) for n in out], None
        for d in step:
            m = (n[0]+d[0], n[1]+d[1], n[2]+d[2]); c = g+np.hypot(d[0]*gx, d[1]*gz)+abs(d[2])*ga*4
            if c >= best.get(m, 1e18) or ok(m) < need or not edge(n, m): continue
            best[m] = c; back[m] = n; heapq.heappush(H, (c+goal(q(m))[1], c, m))
    return None, (q(close[1]), close[0], len(seen))
class Close:
    """The same test in two sizes, for ways laid close to the metal: a coarse field (20 mm) says which parts of the body are far from everything; for the rest fine fields (3 mm, 400 mm cells, made when needed) read the distance. Proved distance = read - 11.7 mm, and never more than 35 there.
    wide = 3 for a body that only moves in one plane across the shaft (turning about Y, no shift along Y): everything is stretched three times along the shaft first. Such a move never changes a gap along the shaft, so nothing is lost, and between two crank webs the grid then errs by 4 mm instead of 11.7"""
    def __init__(c, E, idx, J, lo, hi, s=4., wide=1.):
        import types; c.wide = wide; k = np.array([1., wide, 1.]); c.k = k
        if wide != 1: T = E.T.copy(); T[:, :3] *= k[:, None]; E = types.SimpleNamespace(k=E.k, V=E.V, F=E.F, T=T, lo=E.lo*k, hi=E.hi*k); lo, hi = np.asarray(lo)*k, np.asarray(hi)*k
        c.E, c.J, c.s = E, np.asarray(J, int), s; c.f = Field(E, J, lo, hi, 20., s); c.cell = {}; P = body(E, idx, s); k = key(P, 100); o = np.argsort(k, kind='stable'); P, k = P[o], k[o]; new = np.r_[True, k[1:] != k[:-1]]; c.P = P; c.at = np.r_[np.flatnonzero(new), len(P)]; c.mid = np.array([P[a:b].mean(0) for a, b in zip(c.at[:-1], c.at[1:])]); c.rad = np.array([np.linalg.norm(P[a:b]-m, axis=1).max() for a, b, m in zip(c.at[:-1], c.at[1:], c.mid)])
    def fine(c, k):
        if k not in c.cell: lo = np.array(k)*400.-45; hi = lo+490; J = c.J[((c.E.lo[c.J] < hi) & (c.E.hi[c.J] > lo)).all(1)]; c.cell[k] = Field(c.E, J, lo, hi, 3., c.s) if len(J) else None; 
        return c.cell[k]
    def clear(c, axis, pivot, q, much=35.):
        """(proved distance, capped at `much`; point; piece)"""
        d = c.f.at(pose(c.mid, axis, pivot, q))-c.rad-c.f.err; w = np.flatnonzero(d < much); low = (much, None, None)
        if not len(w): return low
        X = pose(np.concatenate([c.P[c.at[i]:c.at[i+1]] for i in w]), axis, pivot, q); X = X[c.f.at(X)-c.f.err < much]
        if not len(X): return low
        K, inv = np.unique(np.floor(X/400).astype(int), axis=0, return_inverse=True); inv = inv.ravel()
        for n, k in enumerate(K):
            f = c.fine(tuple(int(v) for v in k))
            if f is None or not f.lab.any(): continue
            Y = X[inv == n]; d = f.at(Y); m = int(d.argmin()); r = min(float(d[m])-f.err, 45-f.err)
            if r < low[0]: low = (r, Y[m].round().tolist(), f.who(Y[m]))
        return low
    def judge(c, axis, pivot, way, jobs=1):
        """like judge: the whole way without a gap; goes on to the end and gives the tightest place"""
        if jobs > 1 and len(way) > 3*jobs:                                       # the way in pieces, side by side
            import multiprocessing as mp; global _C; _C = c; k = np.linspace(0, len(way)-1, 3*jobs+1).astype(int)
            with mp.get_context('fork').Pool(jobs, initializer=calm) as P: return min(P.map(_part, [(axis, pivot, way[a:b+1]) for a, b in zip(k[:-1], k[1:]) if b > a], chunksize=1), key=lambda r: r[0])
        R = float(np.linalg.norm(c.P-pivot, axis=1).max()); low = (1e9, None, None, None)
        for a, b in zip(way[:-1], way[1:]):
            a, b = np.array(a, float), np.array(b, float); go = np.linalg.norm(b[:3]-a[:3])+np.radians(abs(b[3]-a[3]))*R; t = 0.
            while True:
                q = a+(b-a)*t; r = c.clear(axis, pivot, q)
                if r[0] < low[0]: low = (r[0], q.round(1).tolist(), r[2], r[1])
                if t >= 1: break
                t = min(1., t+(max(r[0], .5) if r[0] > 0 else 4.)/max(go, 1e-6))          # between two poses no point goes farther than the room proved at the first; where there is none it only looks for the tightest place
        return low
def _part(a): return _C.judge(*a)
def lift(q, axis, pivot):
    """matrix of a pose"""
    M = np.eye(4); R = turn(axis, q[3]); p = np.array(pivot, float); M[:3, :3] = R; M[:3, 3] = p-R@p+np.array(q[:3], float); return M
def shift(legs): return sum((np.array(l[:3], float)*l[3] for l in legs), np.zeros(3))
def after(T, legs=(), guides=()):
    """where a piece stands at the end: T = its matrix before the move. Each turning part gives poses from the place before the move; its own `then` legs follow it"""
    M = np.eye(4)
    if guides: M = lift(guides[-1]['way'][-1], guides[-1]['axis'], guides[-1]['pivot']); M[:3, 3] += shift(guides[-1].get('then', ()))
    else: M[:3, 3] = shift(legs)
    return M@T
def parts(E, idx, legs, guides, stands, ask, turn=None):
    """a move with turning parts, part by part. stands = mask of what stands; ask(legs) = exact sweep with the body where E has it; turn(angle) turns the shaft when a part has `crank` (the angle of the crank at each pose). Gives [(leg number, clearance or None, [(mover, blocker, width, reach, point, note)])]
    A part with `crank` rides on its crank pin while the shaft turns: the shaft itself is left out there, for webs and pin lie to the rod as in some moment of every working turn, and that is tested in dense/meet.py"""
    out = []; keep = E.T[idx].copy(); now = np.r_[shift(legs), 0.]; n = len(legs)
    for g in guides:
        ax, pv, W = np.array(g['axis'], float), np.array(g['pivot'], float), g['way']; n += 1; w = stands.copy(); w[np.asarray(idx)] = False
        if g.get('crank'): w &= E.G.astype(str) != 'shaft'
        if g.get('hinge'): h_ = re.compile(g['hinge']); w &= ~np.array([bool(h_.search(q)) for q in E.name])[E.k]          # pin and hangers of the hinge it turns on touch it all the way: not judged, prove.py says so
        if not np.allclose(now, W[0], atol=1.): out.append((n, None, [(int(idx[0]), int(idx[0]), abs(now-np.array(W[0])).max(), 0., [0, 0, 0], 'the turning part does not begin where the last leg ended')])); break
        b = np.concatenate([E.lo[idx], E.hi[idx]]); C = np.array([[x, y, z] for x in (b[:, 0].min(), b[:, 0].max()) for y in (b[:, 1].min(), b[:, 1].max()) for z in (b[:, 2].min(), b[:, 2].max())]); X = np.concatenate([pose(C, ax, pv, np.array(a)+(np.array(e)-np.array(a))*t) for a, e in zip(W[:-1], W[1:]) for t in (0, .5, 1)]); lo, hi = X.min(0)-120, X.max(0)+120
        flat = abs(abs(ax[1])-1) < 1e-9 and max(q[1] for q in W)-min(q[1] for q in W) < 1e-6; c = Close(E, idx, np.flatnonzero(w & (E.lo < hi).all(1) & (E.hi > lo).all(1)), lo, hi, wide=3. if flat else 1.); r = c.judge(ax, pv*c.k, [[q[0], q[1]*c.wide, *q[2:]] for q in W], min(8, getattr(E, 'jobs', 1))); m = int(idx[0])
        out.append((n, round(r[0], 1), [] if r[0] > 0 else [(m, m if r[2] is None else r[2], -r[0], 0., [r[3][0], round(r[3][1]/c.wide), r[3][2]] if r[3] else [0, 0, 0], f'no proof of room at pose {[r[1][0], r[1][1]/c.wide, *r[1][2:]]}')]))
        if g.get('crank') and turn: turn(g['crank'][-1])
        now = np.array(W[-1], float)
        if g.get('then'):
            E.T[idx] = [lift(W[-1], ax, pv)@T for T in keep]; E.boxes(idx); h = ask([tuple(l) for l in g['then']]); E.T[idx] = keep; E.boxes(idx); out.append((n+1, None, [(q[0], q[1], q[3], q[4], q[5], '') for q in h])); n += len(g['then']); now[:3] += shift(g['then'])
    return out
def track(E, idx, poses, ref, then=()):
    """a way given as [x, z, lean] of the reference point `ref` (x, y, z), lean positive from up towards +X, as a turning part"""
    x, y, z = ref; return dict(axis=[0., 1., 0.], pivot=[float(x), float(y), float(z)], way=[[round(float(a-x), 1), 0., round(float(b-z), 1), float(l)] for a, b, l in poses], then=[list(map(float, l)) for l in then])
def rod_way(d, y, R=1250.):
    """dense/rodway.json (searched by the owner of the running parts) as two turning parts: on the pin while the crank turns from 180 to -54 degrees after top centre, lift off along the rod, then free. Between two poses the crank turns one degree at most, so the pin's arc is followed within 0.05 mm"""
    A = [(180. if a == 0 else a-180., l) for a, l in d['on_pin']]; A = [(180., 0.)]+A; W = [A[0]]
    for a, b in zip(A[:-1], A[1:]): n = max(1, int(np.ceil(abs(b[0]-a[0])))); W += [(a[0]+(b[0]-a[0])*k/n, a[1]+(b[1]-a[1])*k/n) for k in range(1, n+1)]
    pin = lambda a: (R*np.sin(np.radians(a)), R*np.cos(np.radians(a))); ref = (0., y, -R); g = track(None, None, [(*pin(a), l) for a, l in W], ref); g['crank'] = [round(a, 2) for a, _ in W]; l = np.radians(W[-1][1]); g['then'] = [[round(float(np.sin(l)), 6), 0., round(float(np.cos(l)), 6), 300.]]
    e = np.array(g['way'][-1]); e[:3] += shift(g['then']); F = [tuple(q) for q in d['off_pin']]; h = track(None, None, F, ref); h['way'] = [e.round(1).tolist()]+h['way']; return [g, h]
def given(key, ways, E, idx, y, legs=()):
    """(first legs, turning parts) of a way laid down beforehand: 'rodway' = dense/rodway.json, else an entry of dense/order/ways.json: {pieces: how many of a kind the body must hold, z: height of the reference point before the move (x = 0), legs, poses [[x, z, lean]...] of that point, then}"""
    import json
    if key == 'rodway': return [], rod_way(json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'rodway.json'))), y)
    if key == 'pedestal': return [[0., 0., 1., .5]], [dict(axis=[0., 1., 0.], pivot=[-4440., 11000., 2835.], way=[[0., 0., .5, float(a)] for a in range(0, 91, 5)], hinge=r'^gallery\.swing_(pin|hanger)$')]          # port `pedestal_swing` of the gallery
    if key == 'pedestal_lay': c = [float(E.lo[idx].min(0)[0]), 11000., float(E.lo[idx].min(0)[2])]; L = [list(map(float, l)) for l in legs]; s = np.round(shift(L), 1).tolist(); return L, [dict(axis=[0., 1., 0.], pivot=np.round(c, 1).tolist(), way=[[*s, float(a)] for a in range(0, -91, -5)])]          # hung upright off its pins, lowered, tipped over its lower outer edge to the fuel side
    if key == 'quarter': c = (E.lo[idx].min(0)+E.hi[idx].max(0))/2; L = [list(map(float, l)) for l in legs]; s = np.round(shift(L), 1).tolist(); return L, [dict(axis=[0., 0., 1.], pivot=c.round(1).tolist(), way=[[*s, float(a)] for a in range(0, 91, 5)])]          # a quarter turn about the upright
    door = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'doorways.json')
    if key not in ways and os.path.exists(door): d = json.load(open(door)); ways = {k: v for k, v in d.items() if isinstance(v, dict)}
    if key not in ways: return None
    w = ways[key]; L = [list(map(float, l)) for l in w.get('legs', legs)]; s = shift(L) if L else np.zeros(3); ref = (0., y, w['z']-(0. if 'legs' in w else float(s[2]))); n = w.get('pieces', {})          # z of ways.json: before the legs; of doorways.json: where the legs end
    if any(sum(E.name[E.k[i]].split('.')[1] == q for i in idx) != v for q, v in n.items()): return None          # laid down for another shape
    g = track(None, None, [tuple(q) for q in w['poses']], ref, w.get('then', ())); g['way'] = [[*np.round(s, 1).tolist(), 0.]]+g['way']; g['way'] = [[q[0], round(float(s[1]), 1), *q[2:]] for q in g['way']]; return L, [g]
def selftest():
    """a bar 1000 long that stands behind a wall with a door 300 high must lie down to go out; with a door of 60 it cannot"""
    import types
    def box(lo, hi):
        x = np.array([[a, b, c] for a in (lo[0], hi[0]) for b in (lo[1], hi[1]) for c in (lo[2], hi[2])], float); return x, np.array([[0, 1, 3], [0, 3, 2], [4, 6, 7], [4, 7, 5], [0, 4, 5], [0, 5, 1], [2, 3, 7], [2, 7, 6], [0, 2, 6], [0, 6, 4], [1, 5, 7], [1, 7, 3]])
    r = []
    for h, want in ((300, True), (60, False)):
        M = [box((-50, -50, 0), (50, 50, 1000)), box((-900, -300, -880), (-860, 300, 200)), box((-900, -300, 200+h), (-860, 300, 1500))]; E = types.SimpleNamespace(k=[0, 1, 2], V=[m[0] for m in M], F=[m[1] for m in M], T=np.array([np.eye(4)]*3)); f = Field(E, [1, 2], (-2300, -320, -900), (600, 320, 1900)); P = body(E, [0]); piv = np.array([0, 0, 500.])
        W, no = find(f, P, (0, 1, 0), piv, (0, 0, 0, 0), lambda p: (p[0] < -1500, max(0, p[0]+1500)), box=((-1600, 300), (-600, 900), (-180, 180)), most=60000 if want else 9000); ok = (W is not None) == want
        if W: c = judge(f, P, (0, 1, 0), piv, W); ok &= c[0] > 0; straight = judge(f, P, (0, 1, 0), piv, [(0, 0, 0, 0), (-1600, 0, 0, 0)]); ok &= straight[0] <= 0; print('  way', [[round(x) for x in p] for p in W], 'clear by', round(c[0]), '| straight out:', 'refused' if straight[0] <= 0 else 'LET THROUGH')
        print('PASS' if ok else 'FAIL', f'door of {h} mm:', 'way found' if W else f'no way, came as near as {no}'); r.append(ok)
    return all(r)
if __name__ == '__main__': sys.exit(0 if selftest() else 1)
