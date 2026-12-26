"""Reads diameters, lengths and places out of the solids (dense/out/*.npz). Nothing here knows a size.
A drawn circle has its corners ON the true circle (kit.py), so the radius is taken at the corners and not at the flat sides between them.
    from measure import S
    c = S.round('piston', 'piston_rod', 'z')       -> [Round(r, hollow, a, b, share, off)]  every round face about that axis, biggest surface first
    S.at('running', 'connecting_rod', 3)           -> matrices of the pieces of position 3 (counted from the free end; 0 = not of one cylinder)"""
import collections, datetime, fnmatch, functools, hashlib, json, os, tempfile
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.environ.get('FITS_OUT', HERE+'/../dense/out')
Round = collections.namedtuple('Round', 'r hollow a b share off centre')     # radius, bore or not, from and to along the axis, share of the full circle by surface, spread of the corners, centre in the part's own frame
CODE = hashlib.sha256(open(os.path.abspath(__file__), 'rb').read()).hexdigest()[:12]
AX = dict(x=(0, 1, 2), y=(1, 2, 0), z=(2, 0, 1))
class Solids:
    def __init__(s, out=None): s.out = out or OUT; s.used = set(); s.patch = {}                      # patch: {(sub, kind): function(v)}: the planted faults of check.py --test
    @functools.lru_cache(None)
    def sub(s, n):
        s.used.add(n); d = np.load(f'{s.out}/{n}.npz'); m = json.loads(str(d['meta'])); return dict(d=d, m=m, i={q['name']: i for i, q in enumerate(m)}, part=d['part'], T=d['T'].astype(float), cyl=d['cyl'])
    def mesh(s, n, k):
        q = s.sub(n)
        if k not in q['i']: raise KeyError(f'{n} has no part {k}')
        i = q['i'][k]; v = q['d'][f'v{i}'].astype(float); f = s.patch.get((n, k)); return (f(v.copy()) if f else v), q['d'][f'f{i}'].astype(int)
    def names(s, n, start): return [q['name'] for q in s.sub(n)['m'] if q['name'].startswith(start)]
    def note(s, n, k): q = s.sub(n); return q['m'][q['i'][k]]
    def at(s, n, k, cyl=None):
        q = s.sub(n); w = q['part'] == q['i'][k]
        if cyl is not None: w = w & (q['cyl'] == cyl)
        return q['T'][w]
    def round(s, n, k, axis='z', c=(0, 0), near=None, least=.02, tilt=.02): v, f = s.mesh(n, k); return rounds(v, f, axis, c, near, least, tilt)
    def box(s, n, k): v = s.mesh(n, k)[0]; return v.min(0), v.max(0)
    def world(s, n, k, j=0, cyl=None): v, f = s.mesh(n, k); T = s.at(n, k, cyl)[j]; return v@T[:3, :3].T+T[:3, 3], f
    def volume(s, n, k): v, f = s.mesh(n, k); return abs((v[f[:, 0]]*np.cross(v[f[:, 1]], v[f[:, 2]])).sum()/6)
    def stamps(s):
        r = {}
        for n in sorted(s.used):
            p = f'{s.out}/{n}.npz'; r[n] = dict(built=datetime.datetime.fromtimestamp(os.path.getmtime(p), datetime.timezone.utc).strftime('%Y-%m-%d %H:%M UTC'), sha256=hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16])
        return r
def rounds(v, f, axis='z', c=(0, 0), near=None, least=.02, tilt=.02):
    """every round face about the line through c along the axis. least: smallest share of a full circle's surface that counts"""
    i, a, b = AX[axis]; t = v[f]; n = np.cross(t[:, 1]-t[:, 0], t[:, 2]-t[:, 0]); A = np.linalg.norm(n, axis=1); ok = A > 1e-9; t, n, A = t[ok], n[ok], A[ok]; n = n/A[:, None]; A = A/2
    p = t[:, :, [a, b]]-np.array(c, float); r = np.hypot(p[..., 0], p[..., 1]); m = p.mean(1); mr = np.hypot(m[:, 0], m[:, 1])+1e-9; rad = (n[:, a]*m[:, 0]+n[:, b]*m[:, 1])/mr
    side = (np.abs(n[:, i]) < tilt) & (np.abs(rad) > .97) & (r.max(1)-r.min(1) < .02+2e-4*r.max(1))          # a cylinder: normal square to the axis and through it, all three corners at one radius
    if near: side &= (r.max(1) > near[0]) & (r.max(1) < near[1])
    if not side.any(): return []
    R, H, z, A, P = r[side].max(1), rad[side] < 0, t[side][:, :, i], A[side], p[side]; out = []
    for h in (False, True):
        j = np.flatnonzero(H == h)
        if not len(j): continue
        j = j[np.argsort(R[j])]; cuts = np.flatnonzero(np.diff(R[j]) > .03)+1
        for g in np.split(j, cuts):
            q = np.concatenate(P[g]); x = np.concatenate(z[g]); L = x.max()-x.min(); rr = float(np.median(R[g])); full = 2*np.pi*rr*max(L, 1e-9); sh = float(A[g].sum()/full)
            if sh < least: continue
            M = np.c_[2*q, np.ones(len(q))]; s = np.linalg.lstsq(M, (q**2).sum(1), rcond=None)[0] if len(q) > 5 else (0, 0, 0)
            out.append(Round(round(rr, 3), h, round(float(x.min()), 2), round(float(x.max()), 2), round(sh, 3), round(float(R[g].max()-R[g].min()), 3), (round(float(s[0]+c[0]), 3), round(float(s[1]+c[1]), 3))))
    return sorted(out, key=lambda q: -q.share*q.r*(q.b-q.a))
def frame(axis):
    """columns: the axis, then the two directions across it, in the order rounds() uses"""
    return np.eye(3)[list(AX[axis])]
def planes(v, f, d, tilt=.004):
    """flat faces looking along d (a unit vector): [(place along d, lowest corner, highest corner across, surface)], surfaces in one plane together"""
    t = v[f]; n = np.cross(t[:, 1]-t[:, 0], t[:, 2]-t[:, 0]); A = np.linalg.norm(n, axis=1); ok = A > 1e-6; t, n, A = t[ok], n[ok]/A[ok, None], A[ok]/2; w = n@d > 1-tilt
    if not w.any(): return []
    t, A = t[w], A[w]; h = (t@d).mean(1); o = np.argsort(h); out = []
    for g in np.split(o, np.flatnonzero(np.diff(h[o]) > .02)+1):
        p = t[g].reshape(-1, 3); out.append((float(np.average(h[g], weights=A[g])), p.min(0), p.max(0), float(A[g].sum())))
    return out
Mate = collections.namedtuple('Mate', 'shaft hole length off a b share')           # diameters of shaft and hole, length they share, distance between their two axes, from, to, share of the circle (the smaller of the two)
def mate(va, fa, vb, fb, axis, c=(0, 0), loose=.03, near=None, Ra=None, Rb=None):
    """the pair of round faces, shaft of A and hole of B, about one axis, that share most surface. A hole may be up to `loose` of the diameter (at least 4 mm) wider or 1 % smaller; wider than that is no fit and is not found"""
    R = rounds(va, fa, axis, c, tilt=.03) if Ra is None else Ra; H = rounds(vb, fb, axis, c, tilt=.03) if Rb is None else Rb; best = None
    for s in R:
        if s.hollow: continue
        for h in H:
            if not h.hollow or (near and not near[0] <= 2*s.r <= near[1]): continue
            L = min(s.b, h.b)-max(s.a, h.a); g = 2*(h.r-s.r)
            if L < 1 or not -max(.01*2*s.r, 2) <= g <= max(loose*2*s.r, 4): continue
            q = min(s.share, h.share)*L*s.r/(1+.15*abs(g))
            if best is None or q > best[0]: best = (q, Mate(round(2*s.r, 3), round(2*h.r, 3), round(L, 1), round(float(np.hypot(s.centre[0]-h.centre[0], s.centre[1]-h.centre[1])), 3), round(max(s.a, h.a), 1), round(min(s.b, h.b), 1), min(s.share, h.share)))
    return best and best[1]
MEMO = os.environ.get('FITS_MEMO', os.path.join(tempfile.gettempdir(), f'machine-fits-{os.getuid()}', 'memo.json'))           # what was measured before on the very same files; may be missing or deleted
def kept(fn):
    """a measurement is made once for each pair of files, told apart by their contents. Never used when a fault is planted"""
    def g(s, a, b, *q, **k):
        if any(p == e[0] and any(fnmatch.fnmatchcase(w, g) for g in ([e[1]] if isinstance(e[1], str) else e[1])) for p, w in s.patch for e in (a, b)): return fn(s, a, b, *q, **k)
        if s.memo is None: s.memo = json.load(open(MEMO)) if os.path.exists(MEMO) else {}
        key = json.dumps([fn.__name__, CODE, a, b, s.sha(a[0]), s.sha(b[0]), q, k]); s.used |= {a[0], b[0]}
        if key not in s.memo: s.memo[key] = fn(s, a, b, *q, **k); s.fresh = True; s.keep()
        return [tuple(Mate(*x) if isinstance(x, (list, tuple)) and len(x) == 7 else x for x in r) for r in s.memo[key]]
    return g
class Pairs(Solids):
    memo = None; fresh = False
    @functools.lru_cache(None)
    def sha(s, n): return hashlib.sha256(open(f'{s.out}/{n}.npz', 'rb').read()).hexdigest()[:16]
    def keep(s):
        if s.fresh: os.makedirs(os.path.dirname(MEMO), exist_ok=True); now = {s.sha(n) for n in s.used}; json.dump({k: v for k, v in s.memo.items() if json.loads(k)[1] == CODE and set(json.loads(k)[4:6]) <= now}, open(MEMO, 'w')); s.fresh = False
    def kinds(s, n, globs): globs = [globs] if isinstance(globs, str) else globs; return [q['name'] for q in s.sub(n)['m'] if any(fnmatch.fnmatchcase(q['name'], g) for g in globs)]
    def boxes(s, n, k):
        lo, hi = s.box(n, k); T = s.at(n, k); m, h = (lo+hi)/2, (hi-lo)/2; C = T[:, :3, :3]@m+T[:, :3, 3]; H = np.abs(T[:, :3, :3])@h; return C-H, C+H, T
    def neighbours(s, a, b, room=1.):
        """every piece of a with every piece of b whose boxes meet: (kind a, kind b, where b stands in a's own frame, how many such places, matrix of the first a)"""
        out = {}
        for ka in s.kinds(*a):
            la, ha, Ta = s.boxes(a[0], ka)
            for kb in s.kinds(*b):
                lb, hb, Tb = s.boxes(b[0], kb)
                for i in range(len(Ta)):
                    for j in np.flatnonzero((lb < ha[i]+room).all(1) & (hb > la[i]-room).all(1)):
                        R = np.linalg.inv(Ta[i])@Tb[j]; key = (ka, kb, tuple(np.round(R[:3].ravel(), 2)+0.))
                        if key in out: out[key][3] += 1
                        else: out[key] = [ka, kb, R, 1, Ta[i]]
        return list(out.values())
    @kept
    def fit(s, a, b, axis='z', own='a', c=(0, 0), **k):
        """a = (subsystem, kinds) of the shaft, b of the hole; the axis is that of `own` in its own frame. -> [(kind a, kind b, places, Mate or None)]"""
        out, still = [], {}
        for ka, kb, R, n, _ in s.neighbours(a, b):
            va, fa = s.mesh(a[0], ka); vb, fb = s.mesh(b[0], kb); w = ka if own == 'a' else kb
            if w not in still: still[w] = rounds(*((va, fa) if own == 'a' else (vb, fb)), axis, c, tilt=.03)
            if own == 'a': vb = vb@R[:3, :3].T+R[:3, 3]
            else: Q = np.linalg.inv(R); va = va@Q[:3, :3].T+Q[:3, 3]
            out.append((ka, kb, n, mate(va, fa, vb, fb, axis, c, Ra=still[w] if own == 'a' else None, Rb=None if own == 'a' else still[w], **k)))
        return out
    @kept
    def screw(s, a, b, axis='z', own='a'):
        """a thread and its nut or tapped hole: crest of the thread inside the hole against the bore of the hole. The bore must be the smaller of the two"""
        out = []
        for ka, kb, R, n, _ in s.neighbours(a, b):
            va, fa = s.mesh(a[0], ka); vb, fb = s.mesh(b[0], kb); Q = R if own == 'a' else np.linalg.inv(R)
            if own == 'a': vb = vb@R[:3, :3].T+R[:3, 3]
            else: va = va@Q[:3, :3].T+Q[:3, 3]
            i, p, q = AX[axis]; r = np.hypot(va[:, p], va[:, q]); top = r.max(); best = None
            for h in rounds(vb, fb, axis, tilt=.03):
                if not h.hollow or not .8*top < h.r < 1.1*top or h.share < .3: continue
                w = (va[:, i] > h.a) & (va[:, i] < h.b)
                if w.sum() < 6: continue
                L = min(h.b, va[:, i].max())-max(h.a, va[:, i].min())
                if best is None or L*h.share > best[0]: best = (L*h.share, Mate(round(2*float(r[w].max()), 3), round(2*h.r, 3), round(L, 1), round(float(np.hypot(*h.centre)), 3), h.a, h.b, h.share))
            if best: out.append((ka, kb, n, best[1]))
        return out
    @kept
    def gap(s, a, b, d, limit=30, own='a', least=.05):
        """air between a face of a that looks along d and the face of b that looks back at it, d in the frame of `own`. Negative: they run into each other. -> [(kind a, kind b, places, air, shared surface)]"""
        d = np.array(d, float); out, still = [], {}
        for ka, kb, R, n, _ in s.neighbours(a, b, limit):
            va, fa = s.mesh(a[0], ka); vb, fb = s.mesh(b[0], kb); w = ka if own == 'a' else kb
            if w not in still: still[w] = planes(va, fa, d) if own == 'a' else planes(vb, fb, -d)
            if own == 'a': vb = vb@R[:3, :3].T+R[:3, 3]
            else: Q = np.linalg.inv(R); va = va@Q[:3, :3].T+Q[:3, 3]
            PA = still[w] if own == 'a' else planes(va, fa, d); PB = planes(vb, fb, -d) if own == 'a' else still[w]; best = None; across = np.abs(d) < .5
            for h, l0, h0, A in PA:
                for g, l1, h1, B in PB:
                    e = -g-h
                    if abs(e) > limit: continue
                    w = np.minimum(h0, h1)[across]-np.maximum(l0, l1)[across]
                    if (w < 1).any(): continue
                    q = min(A, B, float(np.prod(w)))
                    if best is None or q/(1+.2*abs(e)) > best[1]/(1+.2*abs(best[0])): best = (round(e, 3), q)
            out.append((ka, kb, n)+(best or (None, 0)))
        big = max([q[4] for q in out], default=0); return [q for q in out if q[4] >= least*big and q[4] > 0]
S = Pairs()
if __name__ == '__main__':
    import sys                                                                    # python tolerances/measure.py SUB KIND [x|y|z] [c1,c2]   prints the round faces
    n, k, ax = sys.argv[1], sys.argv[2], (sys.argv+['z'])[3]; c = tuple(map(float, sys.argv[4].split(','))) if len(sys.argv) > 4 else (0, 0)
    lo, hi = S.box(n, k); print(n, k, 'box', lo.round(2).tolist(), hi.round(2).tolist(), 'pieces', len(S.at(n, k)), 'first at', S.at(n, k)[0].round(3).tolist())
    for q in S.round(n, k, ax, c): print(f"  {'bore ' if q.hollow else 'shaft'} d {2*q.r:9.3f}   {q.a:9.2f} .. {q.b:9.2f}   surface {q.share:.2f}   spread {q.off}   centre {q.centre}")
