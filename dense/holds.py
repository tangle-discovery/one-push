"""Does every bolt, stud, screw, rivet and dowel hold in something? THE WHOLE ENGINE.
  . ~/shop/env.sh; python dense/holds.py [--only block,piston] [--folder dir] [--jobs 3] [--test]          exit 1 while one holds in nothing

A fastener in a hole that is too wide touches nothing, so no count of clashes sees it. Here a thin ring is laid round the shank and measured: how much of it is filled by other parts.
The shank is what lies below the seat (local Z under 0, as all of the kit's are drawn). It holds when, at one of six heights in the last third towards its end, at least 30 per cent of the ring is metal of another part (tapped or reamed hole, weld nut), or when a nut fills it anywhere.
The ring starts at the shank's skin; it is 0.45 mm wide, or 2 per cent of the shank's radius where that is more, because round parts are drawn with flat sides.
LOOSE: neither. NOT JUDGED: a shank under 6 mm, or none below the seat. METAL ONLY: what is no metal by the material table of parts.py (wool, gasket, rubber, hose, cable, plastic, glass, paper, wood) holds nothing. A screw whose last third finds no metal is measured once more every quarter of a millimetre: SHEET: it holds in a thin sheet behind the part it clamps, whose thickness is printed.
WELDED: a name with `weld` in it excuses nothing. A welded stud, nut, boss or flange must meet steel of another piece with an end or a face: gap at most 0.3 mm, over at least half of that face. A seam must do so over at least half of its length. Nuts, washers and other seams do not count as that piece. Cast iron, bronze and aluminium do not count; `cast iron or cast steel` is listed as material not known.
NAMES: a kind is a fastener when bolt, screw, stud, rivet, dowel, hex_m, cap_m or a thread size such as m12 stands in its name as a word of its own (cover_bolt_m12), unless a later word says that it is only a thing of the fastener (stud_washer, bolt_cover). What is passed over by its name and still looks like a fastener, or has such a word, is printed as NOT JUDGED, BY NAME: nothing is proven about it.
NUTS: a ring just inside the bore of every nut (nine heights) must be filled by the shank over at least 0.8 of the nut's height; EMPTY NUT: less. A nut without a bore along its own Z is counted apart and named.
What this does not say: whether the thread is long or strong enough; a hole drawn tight in a loose plate counts as metal too, so a bolt that should have a nut and has none can pass."""
import sys, os, re, json, time, argparse, fnmatch, collections, multiprocessing as mp
for _k in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS'): os.environ.setdefault(_k, '1')
import numpy as np, manifold3d as m3
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); from calm import calm; import kit
FAST = re.compile(kit.Sub.FAST); FILL = .3; NFILL = .8; NUT = re.compile(r'(^|_)nuts?(_|\d|$)'); NONUT = re.compile(r'washer|gasket|seal|caps?(_|$)|cover|bracket|plate|nipple|ring|bolt|stud|screw|pin(_|$)|sleeve|wire')
from parts import MAT
def metal(m):
    """'steel', 'other' (a metal one does not weld steel to), 'unknown' or '' (no metal), from the words of the material table"""
    w = MAT.get(m, (m.replace('_', ' '),))[0]
    if re.search(r'cable|rubber|rope', w): return ''
    if 'cast iron or cast steel' in w: return 'unknown'
    if 'steel' in w: return 'steel'
    return 'other' if re.search(r'iron|brass|bronze|copper|white metal|aluminium', w) else ''
WELD = re.compile('weld'); WPART = re.compile(r'welded|(^|_)weld_boss|weldneck|weldolet')      # pieces that are welded on; every other name with weld in it is a seam
GAP, HALF = .3, .5
SIZE = re.compile(r'm\d+(x\d+)?$'); THING = re.compile(r'(washer|nut|wire|gasket|seal|cap|cover|bracket|plate|sleeve|number|ring|mark|lock|guard|box|block|strap|clip|hole|boss|pad|chain|lockwire|locking|elastic)s?$'); VERSION = re.compile(r'[hv]\d+$')
def isfast(b):
    """is this name that of a fastener? the word for it counts wherever it stands, unless a later word names another thing"""
    w = [q for q in b.split('_') if not VERSION.match(q)]; w = w[:w.index('in')] if 'in' in w else w; at = [i for i in range(len(w)) if FAST.search(w[i]) or SIZE.match(w[i]) or w[i] in ('hex', 'cap') and i+1 < len(w) and SIZE.match(w[i+1])]
    if not at: return bool(FAST.search(b)) and not any(THING.match(q) for q in w)
    named = [i for i in at if not SIZE.match(w[i])]
    if not named: return at[-1] == len(w)-1 and not any(re.match('nut|washer', q) for q in w)
    return not any(THING.match(q) for q in w[named[-1]+1:])
def isnut(b):
    w = [q for q in b.split('_') if not VERSION.match(q) and not SIZE.match(q)]; return bool(w) and w[-1] in ('nut', 'nuts') or bool(NUT.search(b)) and not NONUT.search(b)
def looks(k):
    """a slender round shank along the local Z with a wider head at one end"""
    v = np.asarray(G['V'][k], float); lo, hi = v.min(0), v.max(0); L = hi[2]-lo[2]; c = (lo+hi)/2; r = np.hypot(v[:, 0]-c[0], v[:, 1]-c[1]); w = (hi-lo)[:2]
    if L < 10 or w.max() > 1.35*w.min() or L < 1.2*w.max(): return False
    for s in (1, -1):
        z = (v[:, 2]-lo[2])/L if s > 0 else (hi[2]-v[:, 2])/L; far = r[z < .5]
        if len(far) and 2 < far.max() < 80 and L > 5*far.max() and r[z > .7].max() > 1.25*far.max():
            q = solid(k).slice(lo[2]+(.25 if s > 0 else .75)*L); p = q.to_polygons()
            if len(p) == 1 and q.area() > 2.4*np.hypot(*(p[0]-p[0].mean(0)).T).max()**2: return True
    return False
OK = [            # kind, reason: what holds it is not metal round its end
    ('*.pipe_u_bolt_*', 'U-bolt: its two legs stand beside the local Z that is measured; its nuts are measured as nuts'),
    ('gallery.grating_clip_bolt', 'hook bolt: its shank stands beside the edge of the flange, its jaw grips under it. Measured on the solid at 60 of 1,730 places, pulled along its shank: the jaw meets at least 302 mm2 of steel, its head at least 29 mm2 of the clip; the gallery measures every jaw itself'),
    ('pipes.u_bolt_[0-9]*', 'U-bolt: its two legs stand beside the local Z that is measured. Measured on the solid of 24 Dec 21:39 at two places of every size, moved along its legs: one way its nuts meet at least 240 mm2 of the saddle, the other way it meets its pipe; its nuts are measured as nuts'),
    ('fuel.relief_union_nut', 'a union drawn without its thread (dense/LIMITS.md)'),
    ('bedplate.column_bolt', 'its shank points up from the head, so the head is what lies below Z 0. Measured on the solid: its nut stands on the M36 over its whole bore, 100 %'),
    ('bedplate.fitted_bolt', 'shank upwards from the head. Measured on the solid: 36.8 thick, fitted over 90 mm in the two flanges, ring filled 95 %; its nut on the M36 over its whole bore, 100 %'),
    ('bedplate.main_stud', 'its last 54 mm are a pilot of 52 without thread; the M64 above it holds in the girder over 68 mm, 1.06 d, with full metal round it to a quarter of d; its nut over 94 mm, 1.47 d (measured on the solid at 4 of 68 places)'),
    ('bedplate.tie_nut_seat', 'a ring under the nut of the tie rod, not a nut'),
    ('cover.cover_stud', 'its origin is the engine\'s, not its seat. Measured on the solid at 4 of 112 places: M105, in the block over 242 mm, 2.30 d, with full metal round it to a quarter of d; in the hydraulic nut over 123 mm, 1.17 d'),
    ('cover.relief_adjusting_screw', 'its thread stands above its seat. Measured on the solid at 5 of 14 places: M26 in the guard over 26 mm, 1.00 d, with full metal round it; its locknut besides'),
    ('*.rivet_5', 'number plates and labels: only the head is drawn'), ('fuel.port_plug_*', 'only the head is drawn, not the thread behind it (dense/LIMITS.md)'), ('cover.cable_gland_m20', 'screwed into the wall of the box, thread not drawn; carries a cable'),
    ('block.oil_main_u_bolt', 'U-bolt in one piece with a nut before and behind the plate on each leg. Measured on the solid of 24 Dec 23:22 at 3 of 14 places: moved 1 mm along its legs either way, its nuts meet 196 mm2 of the plate'),
]
G = {}
def load(folder):
    N, V, F, mat, k, T, cy = [], [], [], [], [], [], []
    for f in sorted(os.listdir(folder)):
        if not f.endswith('.npz') or f in ('works.npz', 'rig.npz'): continue     # surroundings and lifting gear, no part of the engine
        z = np.load(os.path.join(folder, f)); 
        if 'meta' not in z.files or 'T' not in z.files: continue
        M = json.loads(str(z['meta'])); b = len(N); s = f[:-4]
        for i, q in enumerate(M): N.append(f'{s}.{q["name"]}'); V.append(z[f'v{i}']); F.append(z[f'f{i}']); mat.append(q['material'])
        k.append(z['part'].astype(int)+b); T.append(z['T'].astype(float))
    pack(N, V, F, mat, np.concatenate(k), np.concatenate(T))
def pack(N, V, F, mat, k, T):
    lo = np.array([v.min(0) for v in V], float); hi = np.array([v.max(0) for v in V], float); c, h = (lo+hi)/2, (hi-lo)/2; c = np.einsum('nij,nj->ni', T[:, :3, :3], c[k])+T[:, :3, 3]; h = np.einsum('nij,nj->ni', np.abs(T[:, :3, :3]), h[k])
    G.update(N=N, V=V, F=F, mat=mat, k=k, T=T, lo=c-h, hi=c+h, S={}, memo={}, R={}, Q={}); o = np.argsort(G['lo'][:, 1]); G['o'] = o; G['y'] = G['lo'][o, 1]; G['ext'] = np.sort(h[:, 1]*2); big = 2*h[:, 1] > 400; G['big'] = np.flatnonzero(big); s = o[~big[o]]; G['o'] = s; G['y'] = G['lo'][s, 1]
def solid(k):
    if k not in G['S']: G['S'][k] = m3.Manifold(m3.Mesh(np.asarray(G['V'][k], np.float32), np.asarray(G['F'][k], np.uint32)))
    return G['S'][k]
def shank(k):
    """heights and radii to measure at, or None: six in the last third, nine over the whole length for a nut"""
    v = G['V'][k]; z0 = float(v[:, 2].min())
    if z0 > -6: return None
    out = []
    for i, t in enumerate((.04, .10, .16, .22, .27, .32, .12, .24, .36, .48, .60, .72, .84, .92, .97)):
        q = solid(k).slice(z0*(1-t)); p = q.to_polygons()
        if p: a = np.vstack(p); h = z0*(1-t); m = float(np.hypot(a[:, 0], a[:, 1]).max()); w = v[np.abs(v[:, 2]-h) <= .11*m]; c = float(np.hypot(w[:, 0], w[:, 1]).max()) if len(w) else 0.; out.append((h, c if m < c <= 1.15*m else m, i < 6))      # a drawn thread: its crest within one pitch, not the valley the cut may meet
    return out or None
def fills(k, j, R):
    """share of the ring that part j fills, height by height; R = j's place in the fastener's frame"""
    key = (k, j, tuple(np.round(R[:3].ravel(), 2)))
    if key not in G['memo']:
        b = solid(j).transform(np.ascontiguousarray(R[:3])); r = []
        for z, a, end in G['H'][k]:
            w = max(.45, .02*a); c = m3.CrossSection.circle(a+w, 48)-m3.CrossSection.circle(a+.01, 48); s = b.slice(z); r.append((s ^ c).area()/c.area() if not s.is_empty() else 0.)
        G['memo'][key] = r
    return G['memo'][key]
def judge(i):
    k = G['k'][i]; lo, hi = G['lo'][i]-1, G['hi'][i]+1; o, y = G['o'], G['y']; c = np.concatenate([o[np.searchsorted(y, lo[1]-400):np.searchsorted(y, hi[1], 'right')], G['big']]); c = c[((G['lo'][c] < hi) & (G['hi'][c] > lo)).all(1)]; I = np.linalg.inv(G['T'][i]); tot = np.zeros(len(G['H'][k])); nut = 0.
    for j in c:
        n = G['k'][j]
        if j == i or not metal(G['mat'][n]): continue
        f = np.array(fills(k, n, I@G['T'][j])); tot += f
        if re.search(r'nut', G['N'][n]): nut = max(nut, f.max())
    end = np.array([q[2] for q in G['H'][k]]); return max(float(tot[end].max()) if end.any() else 0., nut)
def bore(k):
    """rings just inside the bore of a nut at nine heights, or None when it has no bore round its local Z"""
    v = G['V'][k]; lo, hi = float(v[:, 2].min()), float(v[:, 2].max()); out = []
    for t in np.linspace(.06, .94, 9):
        z = lo+t*(hi-lo); s = solid(k).slice(z)
        if s.is_empty() or (s ^ m3.CrossSection.circle(.3, 8)).area() > .01 or (s.hull() ^ m3.CrossSection.circle(.3, 8)).area() < .2: continue      # solid there, or the axis runs beside it
        r = min(float(np.hypot(*p.T).min()) for p in s.to_polygons()); out.append((z, .72*r, .93*r))
    return out if len(out) >= 4 else None
def nut_judge(i):
    """share of the nut's bored height that is filled by a shank"""
    k = G['k'][i]; lo, hi = G['lo'][i]-1, G['hi'][i]+1; o, y = G['o'], G['y']; c = np.concatenate([o[np.searchsorted(y, lo[1]-400):np.searchsorted(y, hi[1], 'right')], G['big']]); c = c[((G['lo'][c] < hi) & (G['hi'][c] > lo)).all(1)]; I = np.linalg.inv(G['T'][i]); tot = np.zeros(len(G['B'][k]))
    for j in c:
        n = G['k'][j]
        if j == i or not metal(G['mat'][n]): continue
        R = I@G['T'][j]; key = ('nut', k, n, tuple(np.round(R[:3].ravel(), 2)))
        if key not in G['memo']:
            b = solid(n).transform(np.ascontiguousarray(R[:3])); r = []
            for z, p, q in G['B'][k]: a = m3.CrossSection.circle(q, 32)-m3.CrossSection.circle(p, 32); s = b.slice(z); r.append((s ^ a).area()/a.area() if not s.is_empty() else 0.)
            G['memo'][key] = np.array(r)
        tot += G['memo'][key]
    return float((tot >= .5).mean())
def nut_work(kk): return kk, [(int(i), nut_judge(i)) for i in np.flatnonzero(G['k'] == kk)]
def sheet(i):
    """(part, thickness) of the deepest metal behind the clamped part that stands tight round the shank, or None"""
    k = G['k'][i]; v = G['V'][k]; z0 = float(v[:, 2].min()); a = max(q[1] for q in G['H'][k]); w = max(.45, .02*a); st = max(.25, -z0/160); I = np.linalg.inv(G['T'][i]); ring = m3.CrossSection.circle(a+w, 48)-m3.CrossSection.circle(a+.01, 48); best = None
    for j in np.flatnonzero(((G['lo'] < G['hi'][i]+1) & (G['hi'] > G['lo'][i]-1)).all(1)):
        n = G['k'][j]
        if j == i or not metal(G['mat'][n]) or re.search('washer', G['N'][n]): continue
        R = I@G['T'][j]; key = ('sheet', k, n, tuple(np.round(R[:3].ravel(), 2)))
        if key not in G['memo']: b = solid(n).transform(np.ascontiguousarray(R[:3])) ^ m3.Manifold.cylinder(-z0, a+w+1, a+w+1, 24).translate((0, 0, z0)); G['memo'][key] = [] if b.is_empty() else [q for q in np.arange(z0+st/2, 0, st) if (b.slice(q) ^ ring).area() > FILL*ring.area()]      # only what stands close round the shank is cut
        z = G['memo'][key]
        if z and max(z) < -.8 and (best is None or min(z) < best[2]): best = (G['N'][n], round(len(z)*st, 2), min(z))
    return best and best[:2]
def inside(n, P):
    """which points, in the frame of part n, lie in its metal: crossings of a slanted ray"""
    if n not in G.setdefault('R', {}):
        q = np.linalg.qr(np.array([[.31, .67, .12], [.05, -.42, .88], [.71, .23, .35]]))[0]; v = np.asarray(G['V'][n], float)@q; G['R'][n] = (q, v[np.asarray(G['F'][n], int)])
    q, T = G['R'][n]; P = P@q; lo, hi = P.min(0), P.max(0); T = T[(T[:, :, 0].max(1) >= lo[0]) & (T[:, :, 0].min(1) <= hi[0]) & (T[:, :, 1].max(1) >= lo[1]) & (T[:, :, 1].min(1) <= hi[1]) & (T[:, :, 2].max(1) >= lo[2])]; c = np.zeros(len(P), int)
    for m in range(0, len(T), 20000):
        A, B, C = (T[m:m+20000, e] for e in range(3)); x, y = P[:, None, 0], P[:, None, 1]; e = lambda U, W: (W[:, 0]-U[:, 0])*(y-U[:, 1])-(W[:, 1]-U[:, 1])*(x-U[:, 0])
        a, b, d = e(B, C), e(C, A), e(A, B); s = a+b+d; h = ((a > 0) & (b > 0) & (d > 0)) | ((a < 0) & (b < 0) & (d < 0))
        with np.errstate(all='ignore'): c += (h & ((a*A[:, 2]+b*B[:, 2]+d*C[:, 2])/s > P[:, None, 2])).sum(1)
    return c % 2 == 1
def probes(k):
    """groups of points 0.3 mm outside the skin: for a welded piece one group for each end or face, for a seam sixteen stations along it"""
    if k in G.setdefault('Q', {}): return G['Q'][k]
    v = np.asarray(G['V'][k], float); t = v[np.asarray(G['F'][k], int)]; n = np.cross(t[:, 1]-t[:, 0], t[:, 2]-t[:, 0]); a = np.linalg.norm(n, axis=1)/2; t, n, a = t[a > 1e-9], n[a > 1e-9], a[a > 1e-9]; n = n/(2*a[:, None]); g = np.random.default_rng(5); b = G['N'][k].split('.', 1)[1]
    def pick(m, c): i = g.choice(np.flatnonzero(m), c, p=a[m]/a[m].sum()); u = np.sort(g.random((c, 2)), 1); s = t[i]; return s[:, 0]*u[:, :1]+s[:, 1]*(u[:, 1:]-u[:, :1])+s[:, 2]*(1-u[:, 1:])+n[i]*GAP
    if not (WPART.search(b) or isfast(b) or NUT.search(b)):
        p = pick(a > 0, 480); c = [0]; d = np.linalg.norm(p-p[0], axis=1)
        while len(c) < 16: c.append(int(d.argmax())); d = np.minimum(d, np.linalg.norm(p-p[c[-1]], axis=1))
        w = np.linalg.norm(p[:, None]-p[None, c], axis=2).argmin(1); G['Q'][k] = ('seam', p, w); return G['Q'][k]
    z = t[:, :, 2]; M = [(n[:, 2] < -.5) & (z.min(1) < v[:, 2].min()+1), (n[:, 2] > .5) & (z.max(1) > v[:, 2].max()-1)]
    if not isfast(b):
        M += [n[:, e]*s > .5 for e in range(3) for s in (1, -1)]; key = np.c_[n.round(2), (n*t[:, 0]).sum(1).round(1)]; u, w = np.unique(key, axis=0, return_inverse=True); w = np.ravel(w); A = np.bincount(w, a); M += [w == e for e in np.argsort(-A)[:14] if A[e] > .02*a.sum()]
    M = [m for m in M if m.any()]; G['Q'][k] = ('face', np.vstack([pick(m, 80) for m in M]), np.repeat(np.arange(len(M)), 80)); return G['Q'][k]
def weld_judge(i):
    """(share of the best end or face, or of the seam's length, that meets steel; the same with metal of unknown kind; with any metal; name of what it meets)"""
    k = G['k'][i]; what, P, w = probes(k); I = np.linalg.inv(G['T'][i]); hit = {q: np.zeros(len(P), bool) for q in ('steel', 'unknown', 'other')}; who = {}
    for j in np.flatnonzero(((G['lo'] < G['hi'][i]+1) & (G['hi'] > G['lo'][i]-1)).all(1)):
        n = G['k'][j]; m = metal(G['mat'][n]); b = G['N'][n].split('.', 1)[1]
        if j == i or not m or re.search('washer', b) or NUT.search(b) or WELD.search(b) and not WPART.search(b): continue
        R = np.linalg.inv(I@G['T'][j]); key = ('weld', k, n, tuple(np.round(R[:3].ravel(), 2)))
        if key not in G['memo']: G['memo'][key] = inside(n, P@R[:3, :3].T+R[:3, 3])
        h = G['memo'][key]; hit[m] |= h; who[G['N'][n]] = h
    c = w.max()+1; share = lambda h: float((np.bincount(w[h], minlength=c) > 0).mean()) if what == 'seam' else float((np.bincount(w[h], minlength=c)/np.bincount(w, minlength=c)).max())
    s = hit['steel']; u = s | hit['unknown']; o = u | hit['other']; return share(s), share(u), share(o), max(who, key=lambda q: share(who[q])) if who else 'nothing'
def weld_work(kk): return kk, [(int(i), weld_judge(i)) for i in np.flatnonzero(G['k'] == kk)]
def loose_work(q): return q[0], [(i, f, sheet(i)) for i, f in q[1]]
def plant():
    """a small world: four welded studs and three screws, each case must be judged as it is meant"""
    box = lambda x, y, z, s=(60, 60, 20): m3.Manifold.cube(s, True).translate((x, y, z)); cyl = lambda r, a, b: m3.Manifold.cylinder(b-a, r, r, 32).translate((0, 0, a)); P = []; put = lambda n, m, s, at=(0, 0, 0): P.append((n, m, s, at))
    stud = cyl(8, -12, 20); screw = cyl(7, 0, 5)+cyl(4, -20, .1)
    for q, (case, mat, dz, hole) in enumerate((('good', 'steel', 0, 0), ('short', 'steel', 2, 0), ('hole', 'steel', 0, 7.5), ('cast', 'cast_paint', 0, 0))):
        x = 100*q; put(f'stud_{case}_welded', 'steel', stud, (x, 0, dz)); put(f'plate_{case}', mat, box(0, 0, -22)-cyl(hole, -40, 0) if hole else box(0, 0, -22), (x, 0, 0))
    for q, (case, mat, body) in enumerate((('wool', 'lagging', box(0, 0, -15)-cyl(4.05, -30, 0)), ('sheet', 'galv', box(0, 0, -11, (60, 60, 1.5))-cyl(4.05, -30, 0)), ('steel', 'steel', box(0, 0, -15)-cyl(4.05, -30, 0)))):
        x = 100*q; put(f'screw_{case}', 'zinc_bolt', screw, (x, 200, 0)); put(f'cover_{case}', 'steel', box(0, 0, -2.5, (60, 60, 4.8))-cyl(4.05, -30, 5), (x, 200, 0)); put(f'body_{case}', mat, body, (x, 200, 0))
    put('cover_bolt_m12', 'zinc_bolt', cyl(10, 0, 8)+cyl(6, -40, .1), (400, 200, 0)); put('body_bolt', 'steel', box(0, 0, -25, (60, 60, 50))-cyl(8, -60, 5), (400, 200, 0))
    N, V, F, mat, T = [], [], [], [], []
    for n, m, s, at in P: q = s.to_mesh(); N.append('test.'+n); V.append(np.asarray(q.vert_properties)[:, :3]); F.append(np.asarray(q.tri_verts)); mat.append(m); M = np.eye(4); M[:3, 3] = at; T.append(M)
    pack(N, V, F, mat, np.arange(len(N)), np.array(T)); G['H'] = {}; G['B'] = {}; ok = True
    for case, want in (('good', True), ('short', False), ('hole', False), ('cast', False)):
        s, u, o, w = weld_judge(N.index(f'test.stud_{case}_welded')); r = (s >= HALF) == want; ok &= r; print('planted: welded stud,', dict(good='flat on steel', short='2 mm short', hole='over a hole', cast='on cast iron')[case]+f': {s:.0%} of its end on steel, {o:.0%} on any metal;', 'as meant' if r else 'WRONG')
    for case, want in (('wool', False), ('sheet', 1.5), ('steel', True)):
        i = N.index(f'test.screw_{case}'); G['H'][i] = shank(i); f = judge(i); q = sheet(i) if f < FILL else None; r = (f >= FILL) if want is True else (q is None and f < FILL) if want is False else (q is not None and abs(q[1]-want) < .3); ok &= r; print('planted: screw', dict(wool='through a cover into wool', sheet='through a cover into a sheet of 1.5', steel='through a cover into steel')[case]+f': ring filled {f:.0%},', f'sheet {q[1]} thick,' if q else 'no sheet,', 'as meant' if r else 'WRONG')
    i = N.index('test.cover_bolt_m12'); G['H'][i] = shank(i); f = judge(i); r = isfast('cover_bolt_m12') and f < FILL and sheet(i) is None and not isfast('stud_washer') and not isfast('nut_m12'); ok &= r; print(f'planted: cover_bolt_m12 in a hole 4 mm too wide: ring filled {f:.0%},', 'as meant' if r else 'WRONG')
    return ok
def work(kk): return kk, [(int(i), judge(i)) for i in np.flatnonzero(G['k'] == kk)]
def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--only', default=''); ap.add_argument('--folder', default=os.path.join(HERE, 'out')); ap.add_argument('--jobs', type=int, default=3); ap.add_argument('--test', action='store_true'); a = ap.parse_args(); t0 = time.time()
    if a.test and not plant(): sys.exit(1)
    load(a.folder); N = G['N']
    only = [q for q in a.only.split(',') if q]; used = set(G['k'].tolist()); W = [i for i, n in enumerate(N) if i in used and (not only or n.split('.')[0] in only) and isfast(n.split('.', 1)[1]) and not WELD.search(n)]; WE = [i for i, n in enumerate(N) if i in used and (not only or n.split('.')[0] in only) and WELD.search(n.split('.', 1)[1])]; G['H'] = {}; not_ = []
    for k in W:
        s = shank(k)
        if s: G['H'][k] = s
        else: not_.append(N[k])
    W = [k for k in W if k in G['H']]
    NU = [i for i, n in enumerate(N) if i in used and (not only or n.split('.')[0] in only) and isnut(n.split('.', 1)[1])]; G['B'] = {}; noB = []
    for k in NU:
        s = bore(k)
        if s: G['B'][k] = s
        else: noB.append(N[k])
    NU = [k for k in NU if k in G['B']]; seen = set(W) | set(WE) | set(NU); names = sorted(n for i, n in enumerate(N) if i in used and (not only or n.split('.')[0] in only) and i not in seen and n not in not_ and n not in noB and metal(G['mat'][i]) and not isnut(n.split('.', 1)[1]) and not re.search('washer', n) and (any(FAST.search(q) or SIZE.match(q) for q in n.split('.', 1)[1].split('_')) or looks(i)))
    if a.test:          # first: a bolt that fills its nut is cut short to the face of the nut; that nut must be found
        ok = None
        for k in NU:
            i = int(np.flatnonzero(G['k'] == k)[0])
            if nut_judge(i) < .99: continue
            for j in np.flatnonzero(((G['lo'] < G['hi'][i]) & (G['hi'] > G['lo'][i])).all(1)):
                f = G['k'][j]; M = np.linalg.inv(G['T'][i])@G['T'][j]; b = N[f].split('.', 1)[1]
                if isfast(b) and abs(M[2, 2]) > .999 and np.hypot(M[0, 3], M[1, 3]) < .1:
                    z = G['V'][k][:, 2]; face = max((z.min()-M[2, 3])*M[2, 2], (z.max()-M[2, 3])*M[2, 2]); old = G['V'][f]; v = np.array(old, float)
                    if face > -5 or v[:, 2].min() > face-2: continue
                    v[:, 2] = np.maximum(v[:, 2], face); G['V'][f] = v; G['S'].pop(f, None); G['memo'].clear(); q = nut_judge(i); ok = q < NFILL; print('planted:', N[f], 'cut short to the face of', N[k]+f': {q:.0%} of the nut filled,', 'found' if ok else 'NOT FOUND'); G['V'][f] = old; G['S'].pop(f, None); G['memo'].clear(); break
            if ok is not None: break
        if ok is None: print('no nut here to plant a short bolt in')
        elif not ok: sys.exit(1)
    if a.test:          # plant one: the shank of a fastener that holds is turned down by 8 mm, as if its hole were too wide; it must be found
        k = next(k for k in sorted(W, key=lambda k: -G['H'][k][0][1]) if min(q[1] for _, q in enumerate(work(k)[1]) if q)>= FILL); v = np.array(G['V'][k], float); d = v[:, 2] < -.5; r = np.hypot(v[d, 0], v[d, 1]); v[d, :2] *= ((np.maximum(r-4, 1))/np.maximum(r, 1e-6))[:, None]; G['V'][k] = v; G['S'].pop(k); G['memo'].clear(); G['H'][k] = shank(k); r = work(k)[1]; bad = sum(q < FILL for _, q in r); print('planted:', N[k], 'shank turned down 8 mm:', bad, 'of', len(r), 'found loose'); sys.exit(0 if bad == len(r) else 1)
    bad = {}; n = 0; nb = {}; nn = 0
    with mp.get_context('fork').Pool(a.jobs, initializer=calm, initargs=(1,)) as P:
        for k, r in P.imap_unordered(work, W):
            n += len(r); b = [(i, q) for i, q in r if q < FILL]
            if b: bad[k] = (b, len(r))
        for k, r in P.imap_unordered(nut_work, NU):
            nn += len(r); z = [(i, q) for i, q in r if q < NFILL]
            if z: nb[k] = (z, len(r))
        thin = {}; nw = 0; wb = {}; wu = {}
        for k, r in P.imap_unordered(loose_work, [(k, b) for k, (b, _) in bad.items()]):
            t = bad.pop(k)[1]; b = [(i, f) for i, f, s in r if not s]; s = [(i, *s) for i, f, s in r if s]
            if b: bad[k] = (b, t)
            if s: thin[k] = (s, t)
        for k, r in P.imap_unordered(weld_work, WE):
            nw += len(r); b = [(i, q) for i, q in r if q[1] < HALF]; u = [(i, q) for i, q in r if q[0] < HALF <= q[1]]
            if b: wb[k] = (b, len(r))
            if u: wu[k] = (u, len(r))
    loose = 0
    for k, (b, t) in sorted(bad.items(), key=lambda q: -G['H'][q[0]][0][1]):
        why = next((w for g, w in OK if fnmatch.fnmatchcase(N[k], g)), None); loose += not why; i = b[0][0]
        print('stated ' if why else 'LOOSE  ', N[k], f'{len(b)} of {t}; shank {2*G["H"][k][0][1]:.1f} thick; ring filled {max(q for _, q in b):.0%}; one at', [round(float(q)) for q in (G['lo'][i]+G['hi'][i])/2], why or '')
    for k, (b, t) in sorted(thin.items()): q = min(b, key=lambda q: q[2]); print('SHEET  ', N[k], f'{len(b)} of {t} hold only in a sheet, {q[2]:g} thick at least:', q[1])
    lw = 0
    for k, (b, t) in sorted(wb.items()):
        why = next((w for g, w in OK if fnmatch.fnmatchcase(N[k], g)), None); lw += not why; i, q = min(b, key=lambda q: q[1][0]); face = 'length' if probes(k)[0] == 'seam' else 'best end or face'
        print('stated ' if why else 'LOOSE  ', N[k], f'{len(b)} of {t}, welded; {q[0]:.0%} of its {face} on steel, {q[2]:.0%} on any metal, nearest {q[3]}; one at', [round(float(e)) for e in (G['lo'][i]+G['hi'][i])/2], why or '')
    for k, (b, t) in sorted(wu.items()): i, q = b[0]; print('material not known', N[k], f'{len(b)} of {t}, welded to', q[3])
    print(f'\n{len(WE)} kinds with weld in their name, {nw} pieces; {lw} kinds do not meet steel'); loose += lw
    empty = 0
    for k, (b, t) in sorted(nb.items()):
        why = next((w for g, w in OK if fnmatch.fnmatchcase(N[k], g)), None); empty += not why; i = b[0][0]
        print('stated ' if why else 'EMPTY NUT', N[k], f'{len(b)} of {t}; filled over {min(q for _, q in b):.0%} to {max(q for _, q in b):.0%} of its height; one at', [round(float(q)) for q in (G['lo'][i]+G['hi'][i])/2], why or '')
    print(f'\n{len(NU)} kinds of nut, {nn} pieces; {empty} kinds with too little shank in them; not judged (no bore along its own Z): {len(noB)} kinds', *(f'{q} x{int((G["k"] == N.index(q)).sum())}' for q in sorted(noB))); loose += empty
    print(f'\n{len(W)} kinds of fastener, {n} pieces; {loose-empty-lw} kinds hold in nothing; not judged (short or no shank below the seat): {len(not_)} kinds', *sorted(not_), *[f'\n   apart  {n}: {w}' for n in sorted(not_) for p, w in OK if fnmatch.fnmatch(n, p)], f'\nNOT JUDGED, BY NAME: {len(names)} kinds', *names, f'\n{time.time()-t0:.0f} s'); sys.exit(1 if loose else 0)
if __name__ == '__main__': main()
