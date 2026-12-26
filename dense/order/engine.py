"""The machine as the order sees it: every solid piece with its name, place and crank position, and one question answered fast and remembered: what stands in the way of this body on this leg?
Pieces have names that last:  SUB.KIND#n  (n counts the pieces of that kind in the order the builder placed them).  In files:  {"cover.cover_stud": "0-7,16"}.
The answer for two solids depends only on the two shapes, on how they lie to each other, and on the leg. It is kept under exactly these (as meet.py does), so the bays that are alike are proved by identical geometry, never by assumption;
a bay that differs by 0.05 mm or 0.0001 of a direction is measured again."""
import os, sys, re, json, hashlib, multiprocessing as mp
os.environ.setdefault('OMP_NUM_THREADS', '1'); os.environ.setdefault('NUMBA_NUM_THREADS', '1')
HERE = os.path.dirname(os.path.abspath(__file__)); DENSE = os.path.dirname(HERE); sys.path[:0] = [HERE, DENSE]
from calm import calm
import numpy as np
import meet, sweep
from layout import CYL, PLANES, DEG, N, SUBS
MEMO = os.environ.get('ORDER_MEMO', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cache', 'memo.npz')); RULE = int.from_bytes(hashlib.blake2b(open(sweep.__file__, 'rb').read().split(b"if __name__")[0], digest_size=6).digest(), 'big')      # a changed test forgets everything
SOFT = {'rubber', 'lagging', 'hose', 'cable_black', 'cable_grey', 'gasket'}; TURNS = re.compile(r'(^|_)(bolts?|nuts?|screws?|studs?|capscrews?|hex|cap|locknuts?|plugs?|nipples?|adapter|gland|union|cock|sensor|pocket|probe|stud_cap|thread)(_|$|\d)')
def ranges(q):
    q = sorted(q); out = []; a = None
    for x in q+[None]:
        if a is None: a = b = x
        elif x == b+1 if x is not None else False: b = x
        else: out.append(f'{a}-{b}' if b > a else f'{a}'); a = b = x
    return ','.join(out)
def unrange(s): return [i for t in s.split(',') for i in range(int(t.split('-')[0]), int(t.split('-')[-1])+1)]
def solids(folder=None):
    """which solids a result belongs to: the first 12 signs of the SHA-256 of every file"""
    import hashlib, glob
    return {os.path.basename(f)[:-4]: hashlib.sha256(open(f, 'rb').read()).hexdigest()[:12] for f in sorted(glob.glob((folder or DENSE+'/out')+'/*.npz'))}
def there(folder, got=None):
    """an engine with a subsystem missing would let every move past it: stop. got = the subsystems of the pieces that were read"""
    no = [q for q in SUBS if (not os.path.exists(f'{folder}/{q}.npz') if got is None else q not in got)]
    if no: raise SystemExit(f"ERROR: no solids of {', '.join(no)} in {os.path.basename(folder)}: nothing is judged on an engine that is not whole.")
class Engine:
    def __init__(s, folder=None, jobs=4):
        s.folder = folder or DENSE+'/out'; s.jobs = jobs; there(s.folder); meet.load(s.folder); there(s.folder, [q[0] for q in meet.K]); I, K = meet.I, meet.K; s.K = K; s.k, s.T0, s.cyl = I['k'], I['T'], I['c']; s.m, s.h = I['m'], I['h']; s.n = len(s.k); s.name = [f'{q[0]}.{q[1]}' for q in K]; s.mat = [q[2] for q in K]; s.fp = np.array([q[5] for q in K], np.int64)
        s.kind = {q: i for i, q in enumerate(s.name)}; s.at = {i: np.flatnonzero(s.k == i) for i in range(len(K))}; s.ord = np.zeros(s.n, int)
        for w in s.at.values(): s.ord[w] = np.arange(len(w))
        s.V = [np.asarray(q[3], float) for q in K]; s.F = [np.ascontiguousarray(q[4], np.int64) for q in K]; s._shape(); s.T = s.T0.copy(); s.vol = np.array([abs(np.einsum('ij,ij->i', v[f[:, 0]], np.cross(v[f[:, 1]], v[f[:, 2]])).sum())/6 for v, f in zip(s.V, s.F)]); s.boxes(); s.G = None; s.crank = {}; s.memo = {}; s.new = 0; s.thr = {}
        if os.path.exists(MEMO): z = np.load(MEMO); s.memo = dict(zip(z['key'].tolist(), map(tuple, z['res'].tolist())))
        s.allow_k = np.array([s._thread(i) for i in range(len(K))]); s.soft = np.array([q in SOFT for q in s.mat])
    def _shape(s):
        """closed and outward: every triangle list is turned so that the volume is positive"""
        for i, (v, f) in enumerate(zip(s.V, s.F)):
            if np.einsum('ij,ij->i', v[f[:, 0]], np.cross(v[f[:, 1]], v[f[:, 2]])).sum() < 0: s.F[i] = np.ascontiguousarray(f[:, ::-1])
    def _thread(s, i):
        """how deep the thread of this kind may bite sideways while it turns: a tenth of its diameter, 4 mm at most, plus the 0.3 mm of the many-sided circles. 0 for what does not turn"""
        n = s.name[i].split('.')[1]
        if not TURNS.search(n): return 0.
        m = re.search(r'(?:^|_)m(\d+)', n) or re.search(r'(?:hex|cap|bolt|nut|stud)_(\d+)(?:_|$)', n); d = float(m.group(1)) if m else float(np.sort(2*s.h[i])[1])/1.6; return round(min(4., .1*min(d, 160))+.3, 2)
    def allowed(s, i, J, u, d):
        """how far mover i, already shifted by u from where it sat, may bite sideways into each of J on a leg along d: only a thread, along its own axis, in the piece it is screwed into: the solids of these two already share the thread where they sit, and that is looked at.
        A screw that touches nothing there gets nothing. A stud beside the way, a head on its way through a clip, a cover shifted aside over its studs get nothing"""
        al = np.zeros(len(J)); ki = s.k[i]; ai = s.allow_k[ki] if abs(s.T[i][:3, 2]@d) > .999 else 0.; aj = np.where(np.abs(s.T[J][:, :3, 2]@d) > .999, s.allow_k[s.k[J]], 0.); u = np.asarray(u, float)
        for n in np.flatnonzero((aj > 0) | (ai > 0)):
            j = J[n]
            if np.linalg.norm(u-(u@d)*d) < .05 and ((s.lo[j] < s.hi[i]) & (s.hi[j] > s.lo[i])).all() and s._threaded(i, j, d): al[n] = max(ai, aj[n])
        return al
    def _threaded(s, i, j, d):
        A = np.linalg.inv(s.T[i]); B = A@s.T[j]; e = A[:3, :3]@d; k = (int(s.fp[s.k[i]]), int(s.fp[s.k[j]]), *np.round(B[:3].ravel()*20).astype(int).tolist(), *np.round(e*100).astype(int).tolist())
        if k not in s.thr: s.thr[k] = sweep.hit(s.V[s.k[i]], s.F[s.k[i]], np.eye(4), s.V[s.k[j]], s.F[s.k[j]], B, e, .01, 0.)[0] > 0
        return s.thr[k]
    def boxes(s, w=None):
        w = slice(None) if w is None else w; A = s.T[w][:, :3, :3]; c = np.einsum('nij,nj->ni', A, s.m[s.k[w]])+s.T[w][:, :3, 3]; e = np.einsum('nij,nj->ni', np.abs(A), s.h[s.k[w]])
        if isinstance(w, slice): s.c, s.lo, s.hi = c, c-e, c+e
        else: s.c[w], s.lo[w], s.hi[w] = c, c-e, c+e
        if not np.isfinite(c).all(): q = np.arange(s.n)[w][~np.isfinite(c).all(1)]; raise SystemExit(f'{len(q)} pieces have no place (not a number), first {[s.name[s.k[i]] for i in q[:5]]}: motion.py and the solids do not fit; nothing can be said on them')          # a search among such boxes would find nothing and call everything free
    def id(s, i): return f'{s.name[s.k[i]]}#{s.ord[i]}'
    def pack(s, idx):
        d = {}
        for i in idx: d.setdefault(s.name[s.k[i]], []).append(int(s.ord[i]))
        return {a: ranges(b) for a, b in d.items()}
    def unpack(s, p):
        """indices of the pieces, and the names that no longer exist"""
        out, lost = [], []
        for a, r in p.items():
            w = s.at.get(s.kind.get(a, -1), []); q = unrange(r); out += [int(w[j]) for j in q if j < len(w)]; lost += [f'{a}#{j}' for j in q if j >= len(w)]
        return out, lost
    def local(s, y=0): return np.c_[s.c[:, 0], s.c[:, 1]-y, s.c[:, 2]]
    # -------------------------------------------------------- turning the crank
    def turn(s, cyl, alpha):
        """turn the engine until the crank of cylinder position `cyl` (1..14) stands alpha degrees after its top dead centre; everything that hangs on the shaft follows (motion.py)"""
        import motion
        if s.G is None:
            s.G = np.full(s.n, None, object)
            for q in ('shaft', 'running', 'piston', 'valve'):
                w = np.flatnonzero(np.array([K[0] == q for K in s.K])[s.k]); g = motion.groups(q)
                if len(g) != len(w) or os.path.realpath(s.folder) != os.path.realpath(DENSE+'/out'):                                         # motion.json knows only the solids of dense/out
                    g = [motion.group_of(q, s.K[s.k[i]][1], int(s.cyl[i]), s.T0[i], s.c[i]) for i in w]; v = s.vol[s.k[w]]; known = np.array([x is not None for x in g])
                    for n in np.flatnonzero(~known):                                                        # rivets and plates: they move with the largest piece they lie on
                        i = w[n]; near = np.flatnonzero(known & (s.cyl[w] == s.cyl[i]) & ((s.lo[w] < s.hi[i]+1.5) & (s.hi[w] > s.lo[i]-1.5)).all(1)); g[n] = g[near[np.argmax(v[near])]] if len(near) else 'still'
                s.G[w] = g
        deg = motion.STORED+(alpha-DEG[cyl-1]) if alpha is not None else motion.STORED; P = {}
        for i in np.flatnonzero(np.isin(s.G.astype(str), ['shaft', 'rod', 'crosshead', 'toggle_1', 'toggle_2'])):
            q = (s.G[i], int(s.cyl[i]) if s.G[i] != 'shaft' else 1)
            if q not in P: P[q] = motion.pose(q[0], q[1], deg)
            s.T[i] = P[q]@s.T0[i]
        s.boxes()
    # -------------------------------------------------------- what stands in the way
    def ahead(s, i, J, d, L):
        """those of J whose boxes the swept box of piece i can touch, asked along the axes and then along d"""
        a, b = s.lo[i]+np.minimum(0, np.asarray(d)*L), s.hi[i]+np.maximum(0, np.asarray(d)*L); J = J[((s.lo[J] < b-.2) & (s.hi[J] > a+.2)).all(1)]
        if len(J) and (np.abs(d) < .999).all():
            R = sweep.basis(d); q = np.r_[i, J]; A = R@s.T[q][:, :3, :3]; c = np.einsum('nij,nj->ni', A, s.m[s.k[q]])+s.T[q][:, :3, 3]@R.T; e = np.einsum('nij,nj->ni', np.abs(A), s.h[s.k[q]]); l, u = c-e, c+e; J = J[(l[1:, 0] < u[0, 0]) & (u[1:, 0] > l[0, 0]) & (l[1:, 1] < u[0, 1]) & (u[1:, 1] > l[0, 1]) & (l[1:, 2] < u[0, 2]+L) & (u[1:, 2] > l[0, 2])]
        return J
    def _key(s, i, j, d, L, allow):
        A = s.T[i][:3, :3]; r = A.T@s.T[j][:3, :3]; t = A.T@(s.T[j][:3, 3]-s.T[i][:3, 3]); e = A.T@np.asarray(d, float); q = np.concatenate([[RULE, s.fp[s.k[i]], s.fp[s.k[j]]], np.round(r.ravel()*1e4), np.round(t*20), np.round(e*1e4), [round(min(L, 1e7)*10), round(allow*100)]]).astype(np.int64)
        return int.from_bytes(hashlib.blake2b(q.tobytes(), digest_size=8).digest(), 'little', signed=True)
    def ask(s, Q):
        """Q = [(i, j, d, L, allow)] -> [(width, reach, x, y, z, h)] in the frame of piece i's own coordinates; measured once, remembered"""
        key = [s._key(*q) for q in Q]; todo = {}
        for q, k in zip(Q, key):
            if k not in s.memo and k not in todo: todo[k] = q
        if todo:
            global _E; _E = s; it = sorted(todo.items(), key=lambda q: (s.k[q[1][0]], s.k[q[1][1]])); n = max(1, min(400, len(it)//(s.jobs*6)+1)); ch = [it[a:a+n] for a in range(0, len(it), n)]
            if len(it) < 60 or s.jobs < 2: R = map(_work, ch)
            else: pool = mp.get_context('fork').Pool(s.jobs, initializer=calm); R = pool.imap_unordered(_work, ch)
            for r in R: s.memo.update(r)
            if len(it) >= 60 and s.jobs > 1: pool.close(); pool.join()
            s.new += len(it)
        return [s.memo[k] for k in key]
    def save(s):
        if s.new: os.makedirs(os.path.dirname(MEMO), exist_ok=True); t = f'{MEMO}.{os.getpid()}.npz'; np.savez(t, key=np.array(list(s.memo), np.int64), res=np.array(list(s.memo.values()), float).reshape(-1, 6)); os.replace(t, MEMO); s.new = 0
    def leg_pairs(s, body, J, d, L, turns=True, u=0.):
        d = np.asarray(d, float); d = d/np.linalg.norm(d); Q = []
        for i in body:
            A = np.asarray(s.ahead(i, J, d, L), int)
            if turns and len(A): s.T[i][:3, 3] -= u; s.boxes(np.array([i])); al = s.allowed(i, A, u, d); s.T[i][:3, 3] += u; s.boxes(np.array([i]))
            else: al = np.zeros(len(A))
            Q += [(int(i), int(j), tuple(d), L, float(a)) for j, a in zip(A, al)]
        return Q
    def path(s, body, present, legs, turns=True):
        """body = indices, present = mask, legs = [(dx, dy, dz, L)]: what stands in the way, [(mover, blocker, leg number, width, reach, point)]. The pieces are left where they were."""
        body = np.asarray(body, int); J = present.copy(); J[body] = False; J = np.flatnonzero(J); bad = []; keep = s.T[body].copy(); gone = np.zeros(3)
        for n, (x, y, z, L) in enumerate(legs):
            Q = s.leg_pairs(body, J, (x, y, z), L, turns, gone)
            for q, r in zip(Q, s.ask(Q)):
                if r[0] > 0: bad.append((q[0], q[1], n, r[0], r[1], (s.T[q[0]][:3, :3]@np.array(r[2:5])+s.T[q[0]][:3, 3]).round().astype(int).tolist()))
            if n < len(legs)-1: u = np.array((x, y, z), float); s.T[body, :3, 3] += u/np.linalg.norm(u)*L; gone = gone+u/np.linalg.norm(u)*L; s.boxes(body)
        s.T[body] = keep; s.boxes(body); return bad
_E = None
def _work(ch):
    s = _E; out = []
    for k, (i, j, d, L, allow) in ch:
        A = np.linalg.inv(s.T[i]); B = A@s.T[j]; r = sweep.hit(s.V[s.k[i]], s.F[s.k[i]], np.eye(4), s.V[s.k[j]], s.F[s.k[j]], B, A[:3, :3]@np.asarray(d), L, allow); p = r[2] if r[2] is not None else (0, 0, 0); out.append((k, (r[0], r[1], *map(float, p), r[3])))
    return out
