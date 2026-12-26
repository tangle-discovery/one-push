"""The checker. Loads every dense/out/*.npz and writes dense/report.md and dense/pieces.csv.
  . ~/shop/env.sh; python dense/check.py [names ...] [--all] [--budget 70] [--folder dir] [--quiet]
names: only these subsystems are reported (all are loaded, because the neighbours matter). --all: no time limit, every pair of the engine. --budget: seconds

HOW IT JUDGES
Overlap. Two pieces whose volumes run into each other by more than 2 % of the smaller piece or more than 20 cm3 are reported. Exact volumes (manifold3d), found through boxes first.
  Allowed, because the real thing does it or because it cannot be seen:
  - a fastener (bolt, stud, nut, screw, washer, rivet, dowel, small pin) in the work it holds, as long as it is not buried whole (over 90 % inside one other piece): a thread in its hole overlaps. Fastener against fastener up to 40 %.
    But a fastener that runs through a pipe, cable or hose is reported like anything else. Bolts standing in solid metal without a hole are only counted ("no hole"): it shows as soon as somebody cuts there.
  - weld beads: they are meant to be fused to both plates. Oil and the glow of a lamp: not bodies.
  - the pieces of one kit instrument or valve among themselves (gauge_case_100, thermo_glass_160, valve_body_60, handwheel_60 and their like), and gaskets and seals up to 20 % (they are squeezed).
Who moves. A finding between two subsystems stands once, with the one that has to move: the later in RANK (heavy structure stays, pipes, galleries and wiring go round it), unless its piece is over 8 times heavier than the other.
Sweep. A cylinder of radius 1785, +-610 about every cylinder's Y, is what the turning crank needs: anything but shaft, running gear and pistons in there is reported as an overlap with SWEEP.crank.
Floating. Contact = less than 0.6 mm of air. Looked at in the slice only: cylinder 3 with its two planes, the first turbocharger with its cooler and gas pipes, both ends, the gear bay with the supply unit (in_slice). In there every contact is measured; pieces without a chain of contacts to the bedplate are listed as islands. An island that reaches out of the slice may be held outside and is left out. --all looks at the whole engine.
Declared joints. Each s.port() in out/*.ports.json is met when a face of the neighbour lies within 2 mm of it and looks back at it: on the middle, or on 7 of 12 points of a ring at the pipe wall, just outside it, or up to 85 mm outside it (flange faces); from 300 mm diameter also when the neighbour closes round it (5 of 12 points on the diameter: bearings).
Envelope. ENV below, read out of layout.py; more than 25 mm outside is reported.
Ports. For each flange face named in layout.py: on each side, the piece of the owner whose flat face with the right radius is nearest to the plane, how far off it is, and how many bolts stand on the bolt circle.
Speed. Every pair of kinds in the same relative position is computed once (touch.py finds what crosses or touches, manifold3d measures the volume) and remembered in ~/scratch/check/cache.pkl; what is found in the slice is counted wherever the same two kinds stand in the same way.
A builder's own run, `bash dense/build.sh --run python3 dense/check.py cover`: only pairs with that subsystem, result on the screen, report.md stays; floating then means: touches no neighbour."""
import sys, os, json, math, time, re, glob, pickle, hashlib, csv, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('NUMBA_CACHE_DIR', os.path.expanduser('~/scratch/check/numba'))
import numpy as np, manifold3d as m3
from collections import defaultdict
from layout import *
HERE = os.path.dirname(os.path.abspath(__file__)); CACHE = os.path.expanduser('~/scratch/check/cache.pkl'); TOL = 0.6; KEEP = .35; EDGE = 300
DENS = dict(cast=7.2, cast_paint=7.2, bronze=8.8, brass=8.5, copper=8.9, white_metal=7.4, rubber=1.2, gasket=1.8, lagging=.15, glass=2.5, dial=2.7, plate_text=2.7, cable_black=2.5, cable_grey=2.5, hose=2.5, plastic_red=1.2, plastic_black=1.2, lamp_glow=0, oil=.9, cladding=7.85)      # g/cm3; everything else is steel 7.85. Cables and hoses: mean of copper or wire and rubber, assumed
ENV = dict(  # subsystem: X, Y, Z that the layout gives it
  bedplate=((-2300, 2300), (-2060, 25760), (-2650, 1300)), frame=((-2650, 2650), (-2060, 25760), (-2300, 7900)), shaft=((-1950, 1950), (-2100, 25800), (-1950, 1950)), running=((-2100, 2100), (-840, 23600), (-1960, 4906)),
  block=((-1300, 1300), (-1000, 23750), (4300, 8600)), piston=((-600, 600), (-500, 23240), (1900, 8640)), cover=((-1300, 1000), (-1000, 23750), (6700, 9750)), valve=((-900, 1400), (-700, 23450), (8600, 11200)),
  fuel=((-3300, 700), (-1200, 24000), (2700, 11000)), turbo=((2900, 5250), (-100, 23000), (6900, 13200)), air=((1100, 5200), (-1100, 24000), (3700, 8300)), exhaust=((1200, 5000), (-1400, 24200), (7000, 12200)),
  gallery=((-3500, 5500), (-3500, 27500), (-1900, 13500)), pipes=((-3500, 5400), (-3000, 27000), (-2650, 11600)), wiring=((-3500, 5400), (-3000, 27000), (-2650, 11600)))
FAST = re.compile(r'(^|_)(bolts?|studs?|nuts?|screws?|capscrews?|setscrews?|washers?|rivets?|dowels?|hydnuts?|(hex|cap|nutted)_?m?\d+|(taper|split|lock|locking|cotter|dowel|hinge|locating)_?pins?|cotters?|eyebolts?|lockwire|tab_?washers?|circlips?)(_|$|\d)')
WELD = re.compile(r'(weld|bead|fillet)'); SOFT = re.compile(r'(gasket|seal|o_?ring|packing|joint_ring)'); RUN = re.compile(r'(pipe|cable|hose|conduit|tubing)'); NOTRUN = re.compile(r'(flange|bracket|clamp|foot|clip|support|saddle|tray|hanger|box|gland|union)'); KIT = re.compile(r'^(gauge_(case|dial|needle|glass|stem)|thermo_(pocket|case|glass)|valve_(body|bonnet|spindle)|handwheel)_\d'); NOTFAST = re.compile(r'(seat|nozzle|box|cover|housing|casing)$')
M = m3.Manifold
RANK = {s: i for i, s in enumerate('SWEEP shaft bedplate frame block running piston cover valve air turbo exhaust fuel pipes gallery wiring'.split())}      # who moves when two subsystems run into each other: the later one shapes itself round the earlier one (order of JOINTS.md)
def mover(a, b, va=1., vb=1.):
    """the later subsystem moves, unless its piece is over 8 times heavier (then the small thing goes); the running parts never"""
    m, o, vm, vo = (a, b, va, vb) if RANK.get(a, 99) > RANK.get(b, 99) else (b, a, vb, va); return o if vm > 8*vo and o not in ('SWEEP', 'shaft', 'running', 'piston') else m

def digest(v, f): return hashlib.blake2b(v.tobytes()+f.tobytes(), digest_size=10).hexdigest()
def manifold(v, f):
    """the closed solid, or None"""
    for k in range(3):
        try:
            if k == 0: q = m3.Mesh(v, f)
            elif k == 1: q = m3.Mesh(v, f); q.merge()
            else: u, i = np.unique(np.round(v, 2), axis=0, return_inverse=True); g = i.ravel()[f].astype(np.uint32); g = g[(g[:, 0] != g[:, 1]) & (g[:, 1] != g[:, 2]) & (g[:, 2] != g[:, 0])]; q = m3.Mesh(u.astype(np.float32), g)
            s = M(q)
            if s.status() == m3.Error.NoError and not s.is_empty(): return s
        except Exception: pass
    return None
def bodies(v, f):
    """separate outer shells of one part"""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as cc
    u, i = np.unique(np.round(v, 2), axis=0, return_inverse=True); f = i.ravel()[f]; n, l = cc(coo_matrix((np.ones(len(f)*2), (np.r_[f[:, 0], f[:, 1]], np.r_[f[:, 1], f[:, 2]])), (len(u), len(u))), False)
    if n == 1: return 1
    a, b, c = u[f[:, 0]].astype(float), u[f[:, 1]].astype(float), u[f[:, 2]].astype(float); return int((np.bincount(l[f[:, 0]], (a*np.cross(b, c)).sum(1)/6, n) > .5).sum())
def hullpts(v):
    if len(v) < 24: return v
    try: from scipy.spatial import ConvexHull; return v[np.unique(ConvexHull(v.astype(float)).vertices)] if len(v) > 0 else v
    except Exception: return v

class Part:
    def __init__(p, sub, name, mat, v, f, mem):
        p.sub, p.name, p.mat, p.v, p.f = sub, name, mat, v, f; p.h = digest(v, f); p.m = None; p.t = None
        if p.h not in mem:
            s = manifold(v, f); a, b, c = (v[f[:, i]].astype(float) for i in range(3)); vol = s.volume() if s is not None else abs((a*np.cross(b, c)).sum()/6)
            mem[p.h] = dict(closed=s is not None, vol=abs(vol), inside_out=s is not None and vol < 0, bodies=bodies(v, f), hull=hullpts(v).astype(np.float64)); p.m = s
        q = mem[p.h]; p.closed, p.vol, p.bad, p.bodies, p.hull = q['closed'], q['vol'], q['inside_out'], q['bodies'], q['hull']; p.lo, p.hi = v.min(0).astype(float), v.max(0).astype(float)
        n = name.lower(); p.weld = bool(WELD.search(n)) ; p.fast = bool(FAST.search(n)) and not p.weld and not NOTFAST.search(n); p.soft = bool(SOFT.search(n)) or mat in ('gasket', 'rubber'); p.run = bool(RUN.search(n)) and not NOTRUN.search(n) and not p.fast; p.air = mat in ('oil', 'lamp_glow'); p.kit = bool(KIT.search(n))
    def tiles(p):
        """the solid in boxes of under 3000 triangles, so that a bolt against a bedplate costs a bolt"""
        if p.t is None:
            m = p.m or manifold(p.v, p.f); p.m = m; p.t = []; todo = [(m, 0)]
            while todo:
                s, d = todo.pop()
                if s.is_empty(): continue
                b = np.array(s.bounding_box())
                if s.num_tri() < 3000 or d > 9: p.t.append((s, b[:3], b[3:])); continue
                k = int(np.argmax(b[3:]-b[:3])); n = [0, 0, 0]; n[k] = 1; todo += [(x, d+1) for x in s.split_by_plane(tuple(n), float((b[k]+b[k+3])/2))]
        return p.t

def load_cache():
    try: return pickle.load(open(CACHE, 'rb')) if os.path.exists(CACHE) else {}
    except Exception: return {}
def load(folder=None, only=None):
    """-> parts, instance arrays P (part), T (4x4), C (cylinder), S (subsystem names), and the memory of measured parts"""
    cache = load_cache(); cache = cache if cache.get('tol') == TOL else dict(parts=cache.get('parts', {}), trees=cache.get('trees', {}), tol=TOL); mem = cache.setdefault('parts', {}); parts, P, T, C, names, broken = [], [], [], [], [], []
    for p in sorted(glob.glob(f'{folder or HERE+"/out"}/*.npz')):
        s = os.path.basename(p)[:-4]
        if s not in SUBS or '.tmp' in p or (only and s not in only): continue
        try: d = np.load(p); meta = json.loads(str(d['meta'])); q = [Part(s, a['name'], a['material'], np.ascontiguousarray(d[f'v{i}'], np.float32), np.ascontiguousarray(d[f'f{i}'], np.uint32), mem) for i, a in enumerate(meta)]; P.append(d['part']+len(parts)); T.append(d['T'].astype(float)); C.append(d['cyl']); parts += q; names.append(s)
        except Exception as e: broken.append(f'{s}: {type(e).__name__} {e}')
    if not parts: sys.exit('nothing in out/ yet')
    return parts, np.concatenate(P), np.concatenate(T), np.concatenate(C), names, cache, broken

import numba as nb
@nb.njit(cache=True)
def sweep_pairs(o, lo, hi, tol):
    n = len(o); out = [(0, 0)]; out.pop()
    for a in range(n):
        i = o[a]
        for b in range(a+1, n):
            j = o[b]
            if lo[j, 1] > hi[i, 1]+tol: break
            if lo[j, 0] <= hi[i, 0]+tol and lo[i, 0] <= hi[j, 0]+tol and lo[j, 2] <= hi[i, 2]+tol and lo[i, 2] <= hi[j, 2]+tol: out.append((i, j))
    r = np.empty((len(out), 2), np.int64)
    for k in range(len(out)): r[k, 0], r[k, 1] = out[k]
    return r
class Memory:
    """what was measured before: sorted 64-bit keys (kind, kind, relative position) with verdict, share, volume, place"""
    def __init__(s, d): s.k = d.get('k', np.empty(0, np.uint64)); s.v = d.get('v', np.empty((0, 6), np.float32))
    def get(s, k):
        if not len(s.k): return np.zeros(len(k), bool), np.zeros((len(k), 6), np.float32)
        i = np.minimum(np.searchsorted(s.k, k), len(s.k)-1); ok = s.k[i] == k; return ok, np.where(ok[:, None], s.v[i], 0)
    def add(s, k, v): a = np.r_[k, s.k]; u, i = np.unique(a, return_index=True); s.v = np.r_[v.astype(np.float32), s.v][i]; s.k = u
    def dump(s): return dict(k=s.k, v=s.v)
def mix(cols):
    h = np.zeros(len(cols[0]), np.uint64)
    with np.errstate(over='ignore'):
        for c in cols: h = (h ^ c.astype(np.int64).astype(np.uint64))*np.uint64(0x9E3779B97F4A7C15); h ^= h >> np.uint64(29)
    return h

PARTS = None; PAUSE = float(os.environ.get('PAUSE', 60))
class Turn:
    """takes one of the box's two geometry places, gives it back every 50 s of work and waits a minute (PAUSE) before asking again (HOLD=1: keeps it); counts only working time"""
    def __init__(s, on): s.on = on and not os.environ.get('SLOT_HELD'); s.done = 0.; s.cm = None; s.t = time.time(); s.take()
    def take(s):
        if s.on:
            sys.path.insert(0, HERE); from slot import slot; s.cm = slot('geo'); s.cm.__enter__()
        s.t = time.time()
    def used(s): return s.done+time.time()-s.t
    def end(s):
        s.done += time.time()-s.t; s.t = time.time()
        if s.cm: s.cm.__exit__(None, None, None); s.cm = None
    def breathe(s, save=None, after=50):
        if s.on and not os.environ.get('HOLD') and time.time()-s.t > after:
            if save: save()
            s.end(); time.sleep(PAUSE); s.take()
def near(A, B, R):
    ta, tb = A.tiles(), B.tiles(); r = R[:3, :4]
    if len(ta) > 1 or len(tb) > 1:
        moved = []; Q = np.linalg.inv(np.vstack([r, [0, 0, 0, 1]])); c = np.array([[A.lo, A.hi][i][0] for i in (0, 1)]); al, ah = box_of(A.hull, Q)
        for s, l, h in tb:
            if (l <= ah+TOL).all() and (h >= al-TOL).all(): s = s.transform(r); b = np.array(s.bounding_box()); moved.append((s, b[:3], b[3:]))
    else: s = tb[0][0].transform(r); b = np.array(s.bounding_box()); moved = [(s, b[:3], b[3:])]
    for a, l, h in ta:
        for b, q, w in moved:
            if (l <= w+TOL).all() and (h >= q-TOL).all(): yield a, b
def box_of(h, R): q = h@R[:3, :3].T+R[:3, 3]; return q.min(0), q.max(0)
def overlap(job):
    """volume in common (mm3), and where (in a's frame)"""
    k, pa, pb, R = job; A, B = PARTS[pa], PARTS[pb]; V = 0; c = np.zeros(3)
    for a, b in near(A, B, R):
        i = a ^ b; v = i.volume()
        if v > 1e-3: q = np.array(i.bounding_box()); c += v*(q[:3]+q[3:])/2; V += v
    return k, V, tuple(c/V) if V > 0 else None

def wants(A, B, share):
    """is the exact volume needed?"""
    if A.weld or B.weld or A.air or B.air or (A.kit and B.kit and A.sub == B.sub) or not (A.closed and B.closed): return False
    if A.fast and B.fast: return share > .5
    if A.fast or B.fast: O = B if A.fast else A; return O.sub == 'SWEEP' or O.run or share > .85
    return True
def allowed(A, B, v):
    """(is it a fault, word)"""
    small = min(A.vol, B.vol) or 1; q = v/small
    if A.weld or B.weld or A.air or B.air: return False, 'fused'
    if A.kit and B.kit and A.sub == B.sub: return False, 'kit'
    if A.fast and B.fast: return (q > .4 and v > 500), 'fastener in fastener'
    if A.fast or B.fast:
        F, O = (A, B) if A.fast else (B, A)
        if O.sub != 'SWEEP' and not (O.run and O.vol > 0): return (v > .9*F.vol and v > 500), 'buried' if v > .9*F.vol else 'no hole' if v > .3*F.vol else 'seated'
    if (A.soft or B.soft) and q < .2 and v < 2e5: return False, 'squeezed'
    return v > 100 and (q > .02 or v > 2e4), 'overlap'

def save(cache, parts, memo):
    keep = {p.h for p in parts}; old = load_cache(); m2 = Memory(old.get('memo', {}) if old.get('tol') == TOL else {}); m2.add(memo.k, memo.v)
    new = dict(tol=TOL, parts={k: v for k, v in {**old.get('parts', {}), **cache['parts']}.items() if k in keep}, trees={k: v for k, v in {**old.get('trees', {}), **cache.get('trees', {})}.items() if k in keep}, memo=m2.dump()); pickle.dump(new, open(CACHE+f'.{os.getpid()}', 'wb'), 5); os.replace(CACHE+f'.{os.getpid()}', CACHE)
ALSO = []
def island_gaps(floats, parts, P, T, lo, hi, sub, cache):
    """what is nearest to an island, and how far: {first piece of the island: (kind, 'under n mm')}; one island of each sort is measured, its 3 biggest pieces against the 30 nearest boxes, up to 30 mm"""
    import touch; want = {}; A, B, who = [], [], []; real = sub != 'SWEEP'
    for s, L in floats.items():
        for q in L: want.setdefault((s, len(q), tuple(sorted({parts[P[k]].name for k in q}))[:6]), q)
    for q in sorted(want.values(), key=lambda q: -sum(parts[P[k]].vol for k in q))[:500]:
        for m in sorted(q, key=lambda k: -parts[P[k]].vol)[:3]: o = np.setdiff1d(np.flatnonzero(real & (lo <= hi[m]+30).all(1) & (hi >= lo[m]-30).all(1)), q); o = o[np.argsort(np.maximum(lo[o]-hi[m], lo[m]-hi[o]).max(1), kind='stable')[:30]]; A += [m]*len(o); B += o.tolist(); who += [q[0]]*len(o)
    out = {}
    if A:
        A, B, who = np.array(A), np.array(B), np.array(who); used = np.unique(np.r_[P[A], P[B]]); num = np.full(len(parts), -1); num[used] = np.arange(len(used)); F = touch.Forest([parts[p] for p in used], cache.setdefault('trees', {})); rel = np.einsum('nij,njk->nik', np.linalg.inv(T[A]), T[B])
        for tol in (1., 2., 4., 8., 15., 30.):
            i = np.flatnonzero(~np.isin(who, list(out)))
            if not len(i): break
            r = F.judge(num[P[A[i]]], num[P[B[i]]], rel[i], tol)
            for k in i[r > 0]: out.setdefault(int(who[k]), (f'{parts[P[B[k]]].sub}.{parts[P[B[k]]].name}', f'under {tol:g} mm'))
    return {**{int(q[0]): ('', 'nothing within 30 mm') for q in want.values()}, **out}
def in_slice(lo, hi, e, whole=False):
    """does a piece reach into (whole: lie entirely in) the slice looked at: cylinder 3 with its two planes; the first turbocharger with its cooler and gas pipes; both ends; the gear bay with the supply unit"""
    r = np.zeros(len(lo), bool); B = [((-9e9, 9e9), (PLANES[2]-200-e, PLANES[3]+200+e)), ((2700-e, 9e9), (TC_Y[0]-2300-e, TC_Y[0]+2700+e)), ((-9e9, 9e9), (-9e9, -760+e)), ((-9e9, 9e9), (23510-e, 9e9)), ((-9e9, 9e9), (GAPY[0]-80-e, GAPY[1]+80+e)), ((-9e9, -1500+e), (SUPPLY['y'][0]-100-e, SUPPLY['y'][1]+100+e))]
    B += [((-9e9, 9e9), (q[0]-e, q[1]+e)) for q in ALSO]
    for x, y in B: r |= ((lo[:, 0] >= x[0]) & (hi[:, 0] <= x[1]) & (lo[:, 1] >= y[0]) & (hi[:, 1] <= y[1])) if whole else ((hi[:, 0] >= x[0]) & (lo[:, 0] <= x[1]) & (hi[:, 1] >= y[0]) & (lo[:, 1] <= y[1]))
    return r
def declared(parts, P, T, lo, hi, sub, names, folder):
    """every joint declared with s.port(): does the neighbour end on its face? -> [(port, met or not, nearest kind, how far)]"""
    import touch; L = []; out = []
    for f in sorted(glob.glob(f'{folder or HERE+"/out"}/*.ports.json')):
        try: L += json.load(open(f))
        except Exception: pass
    for q in L:
        c, n = np.array(q['at'], float), np.array(q['to'], float); u = np.cross(n, (0, 0, 1.) if abs(n[2]) < .9 else (1., 0, 0)); u /= np.linalg.norm(u); w = np.cross(n, u); r = q.get('od') or 0; best = (False, None, 999.)
        ang = np.arange(12)*np.pi/6; pts = np.concatenate([[c]]+[c+k*(np.cos(ang)[:, None]*u+np.sin(ang)[:, None]*w) for k in ([r*.47, r*.5+4, r*.5+15, r*.5+30, r*.5+50, r*.5+85] if r else [8., 25.])]); who = [x.strip() for x in str(q['with_']).split(',')]
        if not any(x in names for x in who): out.append((q, None, None, 0)); continue
        i = np.flatnonzero(np.isin(sub, who) & (lo < c+600).all(1) & (hi > c-600).all(1)); gap = np.maximum(np.maximum(lo[i]-c, c-hi[i]), 0); gap = np.linalg.norm(gap, axis=1); o = np.argsort(gap); hit = np.zeros(len(pts), bool); fit = np.zeros(12, bool)
        for k in i[o][:60]:
            p = parts[P[k]]; g = np.linalg.norm(np.maximum(np.maximum(lo[k]-c, c-hi[k]), 0))
            if g > max(best[2], r+20): break
            t = (p.v@T[k, :3, :3].T+T[k, :3, 3])[p.f]; near = ((t.min(1) < c+r+60).all(1) & (t.max(1) > c-r-60).all(1)); t = t[near] if near.any() else t; d, h = touch.faces(pts if r else pts[:1], t, n, 2.); hit[:len(h)] |= h
            if not r: hit |= touch.faces(pts, t, n, 2.)[1]
            if r >= 300: fit |= touch.faces(c+r/2*(np.cos(ang)[:, None]*u+np.sin(ang)[:, None]*w), t, n, 2., True)[1]
            if d < best[2]: best = (False, f'{p.sub}.{p.name}', d)
        met = any(hit[1+12*k:13+12*k].sum() >= 7 for k in range(len(pts)//12)) or hit[0] or fit.sum() >= 5; out.append((q, bool(met), best[1], best[2]))
    return out
def main():
    global PARTS
    ap = argparse.ArgumentParser(); ap.add_argument('names', nargs='*'); ap.add_argument('--all', action='store_true'); ap.add_argument('--budget', type=float, default=70); ap.add_argument('--folder'); ap.add_argument('--out', default=HERE); ap.add_argument('--quiet', action='store_true'); ap.add_argument('--until', help='HH:MM UTC: written out by then'); ap.add_argument('--joints', action='store_true', help='only the declared joints'); ap.add_argument('--also', help='y0,y1: this stretch too, and first'); ap.add_argument('--first', default='', help='subsystem whose pairs come first'); a = ap.parse_args(); keepit = not a.folder or 'out_final' in a.folder; turn = Turn(not a.names); t0 = time.time(); a.budget = min(a.budget, (time.mktime(time.strptime(time.strftime('%Y-%m-%d ', time.gmtime())+a.until, '%Y-%m-%d %H:%M'))-time.mktime(time.gmtime()))) if a.until else a.budget; left = lambda: 1e9 if a.all else a.budget-turn.used()
    parts, P, T, C, names, cache, broken = load(a.folder); n = len(P); real = n; t_load = time.time()-t0
    sw = M.cylinder(1220, 1785, 1785, 48, True).rotate((90, 0, 0)).to_mesh(); parts.append(Part('SWEEP', 'crank', 'oil', np.asarray(sw.vert_properties, np.float32)[:, :3], np.asarray(sw.tri_verts, np.uint32), cache['parts'])); parts[-1].air = False; P = np.r_[P, [len(parts)-1]*N]; Q = np.tile(np.eye(4), (N, 1, 1)); Q[:, 1, 3] = CYL; T = np.concatenate([T, Q]); C = np.r_[C, range(1, N+1)]; n = len(P); PARTS = parts
    lo, hi = np.empty((n, 3)), np.empty((n, 3))
    for p in range(len(parts)):
        i = np.flatnonzero(P == p)
        if len(i): q = np.einsum('nij,kj->nki', T[i, :3, :3], parts[p].hull)+T[i, None, :3, 3]; lo[i], hi[i] = q.min(1), q.max(1)
    sub = np.array([parts[p].sub for p in P]); IJ = np.array(sweep_pairs(np.argsort(lo[:, 1]), lo, hi, TOL), np.int64).reshape(-1, 2)
    sweepok = np.isin(sub, ['shaft', 'running', 'piston', 'SWEEP']); s0, s1 = sub[IJ[:, 0]] == 'SWEEP', sub[IJ[:, 1]] == 'SWEEP'; IJ = IJ[~((s0 & sweepok[IJ[:, 1]]) | (s1 & sweepok[IJ[:, 0]]))]
    if a.joints: out = []; show_joints(declared(parts, P, T, lo, hi, sub, names, a.folder), names, a, out); print('\n'.join(out)); turn.end(); return
    if a.also: ALSO.append(tuple(float(x) for x in a.also.split(',')))
    core, wide = in_slice(lo, hi, 0), in_slice(lo, hi, EDGE)
    if a.names: own_ = np.isin(sub, a.names); IJ = IJ[own_[IJ[:, 0]] | own_[IJ[:, 1]]]
    if not a.all: far_ = IJ[~(wide[IJ[:, 0]] & wide[IJ[:, 1]])]; IJ = IJ[wide[IJ[:, 0]] & wide[IJ[:, 1]]]
    print(' '.join(names), f'{turn.used():.0f} s', flush=True); turn.breathe()
    IJ = np.where((P[IJ[:, 0]] <= P[IJ[:, 1]])[:, None], IJ, IJ[:, ::-1]); I, J = IJ.T; inv = np.linalg.inv(T); rel = np.einsum('nij,njk->nik', inv[I], T[J])
    dig = np.array([int(p.h[:15], 16) for p in parts]); keyof = lambda I, J, rel: mix([dig[P[I]], dig[P[J]]]+[np.round(rel[:, i, k]*2e3) for i in range(3) for k in range(3)]+[np.round(rel[:, i, 3]*20) for i in range(3)]); key = keyof(I, J, rel); uk, first, which = np.unique(key, return_index=True, return_inverse=True); which = which.ravel(); t_box = time.time()-t0
    # ---- which pairs touch or cross (touch.py): cylinder 4 first, then the ends, the gear bay and the first turbocharger, then the rest
    up = np.full(len(uk), 9); np.minimum.at(up, which, np.where(core[I] & core[J], 1, np.where(wide[I] & wide[J], 2, 3))-np.where(core[I] & core[J] & ((sub[I] == a.first) | (sub[J] == a.first)), 1, 0))
    memo = Memory(cache.get('memo', {})); known, val = memo.get(uk); todo = np.flatnonzero(~known); todo = todo[np.argsort(up[todo], kind='stable')]; nb.set_num_threads(2); judged = 0; new = len(todo)
    if not a.quiet: print(f'{real} pieces, {len(parts)-1} kinds, {len(I)} close pairs, {len(uk)} different, {new} new; loaded {t_load:.1f} s, boxes {t_box:.1f} s', flush=True)
    if new:
        import touch; isfast = np.array([p.fast for p in parts]); n_ = 500
        for cls in range(4 if a.all else 3):                   # trees only for the kinds that this class needs
            mine = todo[up[todo] == cls]; k = 0
            if not len(mine) or left() < (0 if a.all else a.budget*KEEP): continue
            used = np.unique(np.r_[P[I[first[mine]]], P[J[first[mine]]]]); F = touch.Forest([parts[p] for p in used], cache.setdefault('trees', {})); num = np.full(len(parts), -1); num[used] = np.arange(len(used))
            if not a.quiet: print(f'class {cls}: {len(mine)} pairs of {len(used)} kinds, trees at {turn.used():.0f} s of work', flush=True)
            while k < len(mine) and left() > (0 if a.all else a.budget*KEEP):
                u = mine[k:k+n_]; t1 = time.time(); f = first[u]; pa, pb = num[P[I[f]]], num[P[J[f]]]; v = np.zeros((len(u), 6), np.float32); v[:, 0] = F.judge(pa, pb, rel[f], TOL); v[:, 2] = -1; c = np.flatnonzero((v[:, 0] == 2) & (isfast[P[I[f]]] | isfast[P[J[f]]])); fa = isfast[P[I[f[c]]]]
                if len(c): v[c, 1] = np.where(fa, F.share(pa[c], pb[c], rel[f[c]]), F.share(pb[c], pa[c], np.linalg.inv(rel[f[c]])))
                val[u] = v; known[u] = True; memo.add(uk[u], v); k += len(u); turn.breathe(lambda: save(cache, parts, memo)); n_ = int(np.clip(n_*6/max(.1, time.time()-t1), 100, 20000))
            judged += k
    # ---- volumes, only where surfaces cross and the rule wants to know
    need = [u for u in np.flatnonzero(known & (val[:, 0] == 2) & (val[:, 2] < 0)) if wants(parts[P[I[first[u]]]], parts[P[J[first[u]]]], val[u, 1]) and (a.all or up[u] < 3)]; need.sort(key=lambda u: (up[u], P[I[first[u]]])); jobs = [(u, int(P[I[first[u]]]), int(P[J[first[u]]]), rel[first[u]]) for u in need]; tested = 0
    if not a.quiet: print(f'{judged} judged by {time.time()-t0:.1f} s, {len(jobs)} volumes to measure', flush=True)
    if jobs:
        got = []
        for n_done, job in enumerate(jobs):
            if n_done % 1500 == 1499:
                for p in parts: p.t = p.m = None             # solids are made again when needed: keeps the process under 2 GB
            u, V, c = overlap(job); val[u, 2] = V; val[u, 3:] = c or (0, 0, 0); got.append(u); tested += 1; turn.breathe(lambda: (memo.add(uk[got], val[got]), save(cache, parts, memo)))
            if left() < (0 if a.all else a.budget*.12): break
        memo.add(uk[got], val[got])
    untested = int((~known & (up < 3)).sum()); unmeasured = len(need)-tested; vol = np.where((val[:, 0] == 2) & (val[:, 2] > 0), val[:, 2], 0.); pend = np.zeros(n, bool); q = ~known[which] & (up[which] < 3); pend[I[q]] = pend[J[q]] = True; t_pairs = time.time()-t0
    if keepit: save(cache, parts, memo)
    # ---- contact graph
    root = list(range(n))
    def find(i):
        while root[i] != i: root[i] = root[root[i]]; i = root[i]
        return i
    ok = known[which] & (val[which, 0] > 0) & (sub[I] != 'SWEEP') & (sub[J] != 'SWEEP')
    for i, j in zip(I[ok].tolist(), J[ok].tolist()): root[find(i)] = find(j)
    R = np.array([find(i) for i in range(real)]); floats = defaultdict(list); unknown = 0; full = a.all; look = np.ones(real, bool) if full else wide[:real]; held = np.zeros(n, bool); bed = sub[:real] == 'bedplate'; anchor = bed if bed.any() else np.zeros(real, bool)
    if a.names: anchor = ~np.isin(sub[:real], a.names)              # a builder's own run: held = touches a neighbour
    held[R[anchor & look]] = True; m = np.flatnonzero(look & ~held[R]); m = m[np.argsort(R[m], kind='stable')]; tested_pieces = int(look.sum())
    outer = wide[:real] & ~in_slice(lo[:real], hi[:real], EDGE, True)      # reaches out of the slice: may be held there
    for q in np.split(m, np.flatnonzero(np.diff(R[m]))+1) if len(m) else ():
        if pend[q].any() and untested or (not full and (outer[q].any() or not core[q].any())): unknown += 1; continue
        u, k = np.unique(sub[q], return_counts=True); floats[u[k.argmax()]].append(q)
    gapof = island_gaps(floats, parts, P, T, lo, hi, sub, cache) if floats else {}
    # ---- overlaps by pair of kinds
    faults = defaultdict(list); nohole = defaultdict(int); buried = 0
    order = np.argsort(which, kind='stable'); edge = np.r_[0, np.cumsum(np.bincount(which, minlength=len(uk)))]
    for u in np.flatnonzero(val[:, 0] == 2):
        f = first[u]; A, B = parts[P[I[f]]], parts[P[J[f]]]; m = order[edge[u]:edge[u+1]]
        if (A.fast != B.fast) and val[u, 1] > .4 and not (B if A.fast else A).weld: nohole[(A if A.fast else B).sub] += len(m)
        if vol[u] <= 0: continue
        bad, word = allowed(A, B, vol[u])
        if bad:
            for r in m: faults[(A.sub, A.name, B.sub, B.name)].append((vol[u], vol[u]/(min(A.vol, B.vol) or 1), T[I[r], :3, :3]@val[u, 3:]+T[I[r], :3, 3], max(C[I[r]], C[J[r]]) if sub[I[r]] != 'SWEEP' else C[I[r]], word))
    if not a.all and len(far_):               # the same two kinds in the same position elsewhere
        hot = np.zeros((len(parts), len(parts)), bool); bad = {}
        for u in np.flatnonzero(vol > 0):
            A, B = P[I[first[u]]], P[J[first[u]]]
            if allowed(parts[A], parts[B], vol[u])[0]: hot[A, B] = hot[B, A] = True; bad[int(uk[u])] = u
        far_ = far_[hot[P[far_[:, 0]], P[far_[:, 1]]]]; far_ = np.where((P[far_[:, 0]] <= P[far_[:, 1]])[:, None], far_, far_[:, ::-1]); I2, J2 = far_.T
        for r, k in enumerate(keyof(I2, J2, np.einsum('nij,njk->nik', inv[I2], T[J2])).tolist() if len(I2) else ()):
            u = bad.get(k)
            if u is not None: i, j = I2[r], J2[r]; A, B = parts[P[i]], parts[P[j]]; faults[(A.sub, A.name, B.sub, B.name)].append((vol[u], vol[u]/(min(A.vol, B.vol) or 1), T[i, :3, :3]@val[u, 3:]+T[i, :3, 3], max(C[i], C[j]) if sub[i] != 'SWEEP' else C[i], allowed(A, B, vol[u])[1]))
    # ---- envelopes
    outside = defaultdict(list)
    for s in names:
        i = np.flatnonzero(sub == s); e = np.array(ENV[s]); d = np.c_[e[:, 0]-lo[i], hi[i]-e[:, 1]]; w = d.max(1); by = defaultdict(list)
        for x in np.flatnonzero(w > 25): by[parts[P[i[x]]].name].append((w[x], '-X -Y -Z +X +Y +Z'.split()[d[x].argmax()], T[i[x], :3, 3]))
        outside[s] = sorted([(max(v)[0] if 0 else max(q[0] for q in v), k, len(v), max(v, key=lambda q: q[0])) for k, v in by.items()], key=lambda q: -q[0])
    ports = check_ports(parts, P, T, lo, hi, sub, names) if not a.names else ([], []); decl = declared(parts, P, T, lo, hi, sub, names, a.folder)
    write(a, decl, (tested_pieces, full, (lo+hi)/2, gapof), parts, P, T, C, sub, names, broken, real, faults, floats, outside, ports, nohole, (untested, unmeasured, int((up < 3).sum()), len(need)), unknown, len(uk), turn.used())
    if keepit: save(cache, parts, memo)
    turn.end()
    if not a.quiet: print(f'load {t_load:.1f} s, overlaps at {t_pairs:.1f} s ({tested} volumes), all {time.time()-t0:.1f} s')

def check_ports(parts, P, T, lo, hi, sub, names):
    L = []; d = np.array(EXH_DIR)
    for i in range(N): p0 = np.array(EXH_P0)+(0, CYL[i], 0); L += [(f'exhaust branch, cage end, cyl {i+1}', p0+d*EXH_CAGE_S, d, EXH_FL, 'valve', 'valve'), (f'exhaust branch, receiver end, cyl {i+1}', p0+d*EXH_REC_S, d, EXH_FL, 'valve', 'exhaust')]
    for k, y in enumerate(TC_Y):
        t = f'turbocharger {k+1}'; L += [(f'{t} gas inlet', np.array((TC_X, y+TC_GAS_IN['y'], TC_Z)), np.array((0, 1., 0)), TC_GAS_IN, 'turbo', 'exhaust'), (f'{t} receiver outlet', np.array((REC_OUT['x'], y+REC_OUT['y'], REC_OUT['z'])), np.array((math.sin(math.radians(REC_OUT.get('lean', 90))), 0, -math.cos(math.radians(REC_OUT.get('lean', 90))))), REC_OUT, 'exhaust', 'exhaust'),
              (f'{t} gas outlet', np.array((TC_X, y+TC_GAS_OUT['y'], TC_GAS_OUT['z'])), np.array((0, 0, 1.)), TC_GAS_OUT, 'turbo', 'turbo'), (f'{t} air outlet', np.array((TC_AIR_OUT['x'], y+TC_AIR_OUT['y'], TC_AIR_OUT['z'])), np.array((0, 0, 1.)), TC_AIR_OUT, 'air', 'turbo')]
    out = []; fast = np.array([p.fast for p in parts])
    for name, c, n, f, sa, sb in L:
        u = np.cross(n, (0, 0, 1.) if abs(n[2]) < .9 else (1., 0, 0)); u /= np.linalg.norm(u); w = np.cross(n, u); near = np.flatnonzero((lo < c+f['od']).all(1) & (hi > c-f['od']).all(1)); r = []
        for s, side in ((sa, -1), (sb, 1)):
            if s not in names: r.append((s, None, None)); continue
            best = None
            for i in near[(sub[near] == s) & ~fast[P[near]]]:
                v = parts[P[i]].v@T[i, :3, :3].T+T[i, :3, 3]-c; h = v@n; q = np.hypot(v@u, v@w); k = (np.abs(h) < 150) & (q > f['pcd']/2) & (q < f['od']/2+12); 
                if k.sum() < 12 or len(np.unique(np.round(np.degrees(np.arctan2(v[k]@w, v[k]@u))/45))) < 6: continue
                k2 = (np.abs(h) < 150) & (q > f['id']/2-15) & (q < f['od']/2+12); e = h[k2].max() if side < 0 else h[k2].min(); b = (h[k2].min()+h[k2].max())/2
                if (b < 20 if side < 0 else b > -20) and (best is None or abs(e) < abs(best[0])): best = (e, parts[P[i]].name)
            r.append((s, *(best or (None, None))))
        b = [i for i in np.flatnonzero((lo < c+f['od']/2+40).all(1) & (hi > c-f['od']/2-40).all(1)) if fast[P[i]] and 'nut' not in parts[P[i]].name]; m = 0
        for i in b: q = (lo[i]+hi[i])/2-c; m += abs(np.hypot(q@u, q@w)-f['pcd']/2) < 6 and lo[i]@np.abs(n)-c@np.abs(n) < 30 and hi[i]@np.abs(n)-c@np.abs(n) > -30
        out.append((name, c, r, m, f['n']))
    P3 = [(f'injection pipes start, cyl {i+1}', [np.array((x, CYL[i]+y, z)) for x, y, z in HP_START], ('fuel',)) for i in range(N)]+[(f'injector tops, cyl {i+1}', [np.array((q*math.cos(math.radians(a)), CYL[i]+q*math.sin(math.radians(a)), 9376)) for a, q in INJECTOR], ('fuel', 'cover')) for i in range(N)]+[(f'actuator oil port, cyl {i+1}', [np.array((ACT_PORT[0], CYL[i]+ACT_PORT[1], ACT_PORT[2]))], ('fuel', 'valve')) for i in range(N)]
    pts = []
    for name, cs, who in P3:
        for s in who:
            if s not in names: continue
            miss = []
            for c in cs:
                i = np.flatnonzero((sub == s) & (lo < c+60).all(1) & (hi > c-60).all(1)); d = min((np.linalg.norm(parts[P[k]].v@T[k, :3, :3].T+T[k, :3, 3]-c, axis=1).min() for k in i), default=999.); miss.append(d)
            if max(miss) > 45: pts.append((name, s, max(miss), cs[int(np.argmax(miss))]))
    return out, pts

def at(c): return f'({c[0]:.0f}, {c[1]:.0f}, {c[2]:.0f})'
def show_joints(decl, names, a, W):
    W += ['', '## Declared joints (s.port), met or not', '']; by = defaultdict(list)
    for q, met, k, d in decl: by[q['sub']].append((q, met, k, d))
    W.append(f'{sum(met is True for _, met, _, _ in decl)} of {len(decl)} met.' if decl else 'No joint is declared yet: no out/*.ports.json.')
    if decl and [s for s in names if s not in by]: W.append('Declared nothing so far: '+', '.join(s for s in names if s not in by)+'.')
    W.append('')
    for s in sorted(by):
        if a.names and s not in a.names and not any(x in str(q[0]['with_']) for q in by[s] for x in a.names): continue
        g = defaultdict(list)
        for q, met, k, d in by[s]: g[(re.sub(r'[_ ]?\d+$', '', q['name']), q['with_'])].append((q, met, k, d))
        W.append(f"- **{s}**: {sum(x[1] is True for x in by[s])} of {len(by[s])} met"+(': '+', '.join(f'{n} with {w} ({len(v)})' for (n, w), v in g.items() if all(x[1] for x in v)) if any(all(x[1] for x in v) for v in g.values()) else ''))
        for (n, w), v in g.items():
            bad = [x for x in v if not x[1]]
            if bad: x = min(bad, key=lambda y: y[3] if y[2] else 1e9); W.append(f'  - NOT met: `{n}` waits for {w}, {len(bad)} of {len(v)}; '+(f'{w}: file missing' if x[1] is None else f'nearest is `{x[2]}`, {x[3]:.0f} mm from the joint face' if x[2] else 'nothing of theirs within 600 mm')+f"; at {at(x[0]['at'])}"+(f" cyl {x[0]['cyl']}" if x[0]['cyl'] else ''))
def write(a, decl, looked, parts, P, T, C, sub, names, broken, real, faults, floats, outside, ports, nohole, untested, unknown, nkey, secs):
    show = [s for s in names if not a.names or s in a.names]; cnt = np.bincount(P[:real], minlength=len(parts)); W = []; mass = np.array([p.vol/1e6*DENS.get(p.mat, 7.85) for p in parts]); byF = defaultdict(list); crank, among, own = [], [], []
    vols = {(p.sub, p.name): p.vol for p in parts}
    for (s, x, s2, y), v in faults.items():
        mv = mover(s, s2, vols[(s, x)], vols[(s2, y)]) if s != s2 else s
        v.sort(key=lambda q: -q[0]); b = v[0]; one = (b[0]*len(v), f'- {"overlap" if s == s2 else mv+" moves"}: `{s}.{x}` and `{s2}.{y}` run {b[0]/1000:.3g} cm3 into each other ({min(1, b[1])*100:.0f} % of the smaller{", a fastener wholly buried" if b[4] == "buried" else ""}), {len(v)} time{"s" if len(v) > 1 else ""}; at {at(b[2])}'+(f' cyl {b[3]}' if b[3] else ''), len(v))
        byF[mv].append(one)
        (crank if 'SWEEP' in (s, s2) else among if s != s2 else own).append(one)
    nover = sum(len(v) for v in faults.values()); nfl = sum(len(m) for v in floats.values() for m in v)
    W += [f'# Check of the dense engine, {time.strftime("%H:%M", time.gmtime())} UTC', '', f'**{real} pieces, {int((cnt > 0).sum())} kinds, {len(names)} of {len(SUBS)} subsystems there, {sum(cnt[i]*len(parts[i].f) for i in range(len(parts)))/1e6:.1f} M triangles shown, about {sum(cnt*mass)/1000:.0f} t.** {nover} overlaps ({len(faults)} different); of the {looked[0]} pieces of the slice {nfl} float, in {sum(len(v) for v in floats.values())} islands; {sum(len(v) for v in outside.values())} kinds outside their envelope.']
    W.append(f'**Measured of the slice: {untested[2]-untested[0]} of {untested[2]} different close pairs ({100*(untested[2]-untested[0])/max(1, untested[2]):.0f} %), and {untested[3]-untested[1]} of the {untested[3]} overlap volumes that needed measuring.**'+(' Unfinished: overlaps are missing, and only islands with all their contacts measured are listed.' if untested[0] or untested[1] else ' Complete.'))
    if [s for s in SUBS if s not in names]: W.append('Missing: '+', '.join(s for s in SUBS if s not in names)+'.')
    if broken: W.append('BROKEN FILES: '+'; '.join(broken))
    W.append(f'Checked in {secs:.0f} s of work; {nkey} different close pairs'+(f', {untested[0]} of the slice not yet looked at' if untested[0] else ', every pair of the whole engine looked at' if looked[1] else ', every pair of the slice looked at, and its results counted wherever the same two kinds stand in the same way')+(f', {untested[1]} volumes not yet measured' if untested[1] else '')+(f', {unknown} islands reach out of the slice or are not finished, and are left out' if unknown else '')+'. Rules: top of check.py. Coordinates in layout millimetres.')
    W += ['', '| subsystem | pieces | kinds | own k tri | t | not closed | overlaps | floating | outside | bolts without a hole |', '|---|---|---|---|---|---|---|---|---|---|']
    from kit import MATERIALS
    rows = {}
    for s in names:
        i = [k for k in range(len(parts)) if parts[k].sub == s and cnt[k]]; op = [parts[k] for k in i if not parts[k].closed]; rows[s] = (i, op); W.append(f"| {s} | {sum(cnt[k] for k in i)} | {len(i)} | {sum(len(parts[k].f) for k in i)/1000:.0f} | {sum(cnt[k]*mass[k] for k in i)/1000:.1f} | {len(op)} | {sum(q[2] for q in byF[s])} | {sum(len(m) for m in floats[s])} | {sum(q[2] for q in outside[s])} | {nohole[s]} |")
    show_joints(decl, names, a, W)
    for head, L in (('In the way of the turning crank (radius 1785, +-610 about each cylinder)', crank), ('Overlaps between different subsystems', among)):
        L.sort(key=lambda q: -q[0]); W += ['', '## '+head, '', f'{sum(q[2] for q in L)} places, {len(L)} different.', '']+[q[1] for q in L[:30]]+([f'- and {len(L)-30} smaller ones, listed with their subsystem'] if len(L) > 30 else [])
    todo, hair = {}, {}; po, pts = ports; W += ['', '## Ports', '']; by = defaultdict(list)
    for name, c, r, m, nb_ in po:
        t = []
        for (s, e, k), side in zip(r, ('behind', 'before')):
            t.append(f'{s}: file missing' if e is None and s not in names else f'{s}: NO flange found {side} the face' if e is None else f'{s}: `{k}` meets it' if abs(e) <= 5 else f'{s}: `{k}` is {abs(e):.0f} mm off')
        t.append(f'{m} of {nb_} bolts'); by[(re.sub(r',? ?(cyl )?\d+', '', name) if 'cyl' in name else re.sub(r'turbocharger \d+', 'turbocharger', name), '; '.join(t))].append((name, c))
    for (g, t), v in by.items(): W.append(f'- {g} ({len(v)}x, first {at(v[0][1])}): {t}')
    for name, s, d, c in pts[:0]: pass
    g = defaultdict(list)
    for name, s, d, c in pts: g[(name.split(', cyl')[0], s)].append((d, c, name))
    for (nme, s), v in g.items(): q = max(v, key=lambda x: x[0]); W.append(f'- {nme}: `{s}` has nothing within {min(q[0], 60):.0f} mm of {at(q[1])}; {len(v)} cylinders')
    for s in show:
        i, op = rows[s]; L = []; W += ['', f'## {s}', '']
        L += [(9e12, f'- not closed: `{p.name}` ({len(p.f)} triangles)') for p in op]+[(8e12, f'- inside out: `{parts[k].name}`') for k in i if parts[k].bad]+[(7e12, f'- unknown material `{parts[k].mat}` on `{parts[k].name}`') for k in i if parts[k].mat not in MATERIALS]
        for m in floats[s]:
            u, c = np.unique([f'{parts[P[k]].sub}.{parts[P[k]].name}' if parts[P[k]].sub != s else parts[P[k]].name for k in m], return_counts=True); o = np.argsort(-c)
            L.append((sum(mass[P[k]] for k in m)*1.3e5+5e4, (len(m), tuple(u[o][:4]), c[o][:4], looked[2][m[0]], C[m[0]], looked[3].get(int(m[0])))))
        envl = []
        for w, k, n_, (d, side, c) in outside[s]: envl.append((d*2e4, f'- outside the envelope: `{k}` by {d:.0f} mm on the {side} side, {n_} piece{"s" if n_ > 1 else ""}; origin {at(c)}'))
        L += [(q[0], q[1]) for q in byF[s]]; G = {}
        for w, x in L:       # the same island in every cylinder is one line
            if isinstance(x, tuple):
                q = G.setdefault((x[0], x[1]), [0, 0, x]); q[0] += w; q[1] += 1
                if x[5]: q[2] = x
        hair[s] = sum(n_*x[0] for w, n_, x in G.values() if x[5] and x[5][1] == 'under 1 mm')
        L = [q for q in L if isinstance(q[1], str)]+[(w, f'- floating: '+(f'{n_} islands of {x[0]}' if n_ > 1 else f'{x[0]}')+f' piece{"s" if x[0] > 1 else ""}: '+', '.join(f'{c}x `{u}`' if c > 1 else f'`{u}`' for u, c in zip(x[1], x[2]))+f'; at {at(x[3])}'+(f' cyl {x[4]}' if x[4] else '')+((f'; nearest `{x[5][0]}`, {x[5][1]}' if x[5][0] else '; '+x[5][1]) if x[5] else '')) for w, n_, x in G.values()]
        L.sort(key=lambda q: -q[0])
        # half of the ten for overlaps at most when there are other things
        W += [q[1] for q in L[:10]] or ['- nothing found']; 
        if len(L) > 10: W.append(f'- and {len(L)-10} smaller things')
        if envl: W.append(f'- outside the box ENV in check.py (read out of the layout by the checker, may be too narrow): {len(envl)} kinds, most: '+'; '.join(q[1][28:] for q in envl[:3]))
        todo[s] = L
        lb = [f'`{parts[k].name}` ({parts[k].bodies})' for k in i if parts[k].bodies > 1 and not parts[k].weld]
        if lb: W.append(f'- parts made of several loose bodies: {", ".join(lb[:6])}'+(f' and {len(lb)-6} more' if len(lb) > 6 else ''))
        few = [k for k in i if len(parts[k].f) <= 12]
        if few: W.append(f'- plain blocks (12 triangles or fewer): {", ".join("`"+parts[k].name+"`" for k in few[:8])}'+(f' and {len(few)-8} more' if len(few) > 8 else ''))
    if a.names: print('\n'.join(W)); return
    W[2] += f' Of the floating pieces about {sum(hair.values())} are less than 1 mm away from something, which rule 4 of BUILDERS.md allows.'
    if a.folder: W[0] += f' ({os.path.basename(a.folder.rstrip("/"))})'
    open(a.out+'/report.md', 'w').write('\n'.join(W)+'\n')
    V = [f'# Who has to do what, {time.strftime("%H:%M", time.gmtime())} UTC', '', 'Made by check.py: every finding once, under the one who has to move. Measured in the slice: cylinder 3, first turbocharger, both ends, gear bay; "times" is for the whole engine. Rules: top of check.py.', W[3]]
    for s in names:
        J = defaultdict(list); fl = [q[1] for q in todo.get(s, []) if q[1].startswith('- floating')]; big = sorted(byF[s], key=lambda q: -q[0]); mine = [q for q in big if ' moves:' in q[1]]; own_ = [q for q in big if ' moves:' not in q[1]]
        for q, met, k, d in decl:
            if met is False and s in [x.strip() for x in str(q['with_']).split(',')]: J[(q['sub'], re.sub(r'[_ ]?\d+$', '', q['name']))].append((q, k, d))
        V += ['', f'## {s}', '', f'{sum(len(v) for v in J.values())} joints not met, {sum(q[2] for q in mine)} places where it runs into a neighbour, {sum(len(m) for m in floats[s])} floating pieces in the slice ({hair.get(s, 0)} of them less than 1 mm away from something, which BUILDERS.md allows), {sum(q[2] for q in own_)} overlaps inside itself.', '']
        for (o, n), v in sorted(J.items(), key=lambda q: -len(q[1])): x = min(v, key=lambda y: y[2] if y[1] else 1e9); V.append(f'- joint: {o} waits for you at `{n}`, {len(v)} not met; '+(f'your nearest is `{x[1].split(".")[1]}`, {x[2]:.0f} mm off' if x[1] else 'you have nothing within 600 mm')+f'; at {at(x[0]["at"])}'+(f' cyl {x[0]["cyl"]}' if x[0]['cyl'] else ''))
        V += [q[1] for q in mine[:12]]+([f'- and {len(mine)-12} smaller ones with neighbours'] if len(mine) > 12 else [])+fl+[q[1] for q in own_[:6]]+([f'- and {len(own_)-6} smaller ones inside itself'] if len(own_) > 6 else [])
    open(a.out+'/moves.md', 'w').write('\n'.join(V)+'\n')
    with open(a.out+'/pieces.csv', 'w', newline='') as h:
        c = csv.writer(h); c.writerow('subsystem kind material count closed mass_each_kg mass_all_kg size_x_mm size_y_mm size_z_mm triangles'.split())
        for s in names:
            for k in rows[s][0]: p = parts[k]; c.writerow([s, p.name, p.mat, cnt[k], 'yes' if p.closed else 'no', f'{mass[k]:.4g}', f'{mass[k]*cnt[k]:.4g}', *(f'{x:.0f}' for x in p.hi-p.lo), len(p.f)])
if __name__ == '__main__': main()
