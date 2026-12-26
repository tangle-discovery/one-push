"""The builders' kit. Closed solids in millimetres, Z up, in the frame of layout.py.  python with ~/shop/env.sh

    from kit import *;  from layout import *
    s = Sub('bedplate')
    s.part('main_stud', bolt_stud(64, 771), 'black_bolt')          # a kind: name, solid, material. Build it once
    for y in PLANES: s.put('main_stud', at=(640, y, 0))            # a piece: place it many times
    with s.frame(at=(0, CYL[3], 0), rot=(0, 20, 0)): s.put(...)    # frames nest; rot is degrees about X, then Y, then Z
    s.save()                                                        # writes out/bedplate.npz and prints the count

Solids are manifold3d objects:  a + b union, a - b cut, a ^ b common part, .translate((x,y,z)) .rotate((rx,ry,rz)) .mirror((1,0,0)) .volume()
Several solids at once: union(list), cut(a, list).  Never leave two pieces of ONE part unconnected."""
import math, json, os, sys
import numpy as np, manifold3d as m3
from contextlib import contextmanager
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = HERE+'/out'
M = m3.Manifold; CS = m3.CrossSection
sin = lambda d: math.sin(math.radians(d)); cos = lambda d: math.cos(math.radians(d))
MATERIALS = 'cast cast_paint paint_grey paint_green paint_cream paint_red paint_yellow paint_white paint_blue turned ground chrome forged steel stainless galv black_bolt zinc_bolt brass bronze copper white_metal rubber gasket cladding lagging glass dial plate_text cable_black cable_grey hose plastic_red plastic_black lamp_glow hot_steel oil'.split()

# ================================================================ transforms
def mat(at=(0, 0, 0), rot=(0, 0, 0), scale=None):
    rx, ry, rz = (math.radians(a) for a in rot); cx, sx, cy, sy, cz, sz = math.cos(rx), math.sin(rx), math.cos(ry), math.sin(ry), math.cos(rz), math.sin(rz)
    X = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]]); Y = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]); Z = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
    T = np.eye(4); T[:3, :3] = Z@Y@X; T[:3, 3] = at; return T
def aim(at, to, roll=0):
    """matrix that puts a part's origin at `at` and turns its +Z axis along the direction `to`"""
    z = np.array(to, float); z /= np.linalg.norm(z); h = np.array([0, 0, 1.]) if abs(z[2]) < .99 else np.array([1., 0, 0]); x = np.cross(h, z); x /= np.linalg.norm(x); y = np.cross(z, x)
    T = np.eye(4); T[:3, 0], T[:3, 1], T[:3, 2], T[:3, 3] = x, y, z, at; return T@mat(rot=(0, 0, roll))
def ring(n, r, z=0, a0=0):
    """n matrices round a circle about Z, each turned to face outward (local +X is radial)"""
    return [mat((r*cos(a0+360*i/n), r*sin(a0+360*i/n), z), (0, 0, a0+360*i/n)) for i in range(n)]
def move(s, at=(0, 0, 0), rot=(0, 0, 0)): return s.transform(mat(at, rot)[:3, :])
def aimed(s, at, to, roll=0): return s.transform(aim(at, to, roll)[:3, :])

# ================================================================ solids
def seg(r):  # facets of a circle by its size: small things stay light
    return 10 if r < 5 else 14 if r < 10 else 20 if r < 25 else 28 if r < 60 else 40 if r < 160 else 64 if r < 500 else 96
def union(*a):
    a = a[0] if len(a) == 1 and isinstance(a[0], (list, tuple)) else a; return M.batch_boolean(list(a), m3.OpType.Add)
def cut(a, *b):
    b = b[0] if len(b) == 1 and isinstance(b[0], (list, tuple)) else b; return M.batch_boolean([a]+list(b), m3.OpType.Subtract) if len(b) else a
def hull(*a): return M.batch_hull(list(a))
def box(x, y, z, at=(0, 0, 0), c=0):
    """box centred on `at`; c = chamfer on all edges"""
    if c <= 0: return M.cube((x, y, z), True).translate(at)
    p = [(sx*(x/2-a*c), sy*(y/2-b*c), sz*(z/2-d*c)) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1) for a, b, d in ((0, 1, 1), (1, 0, 1), (1, 1, 0))]
    return M.hull_points(np.array(p, float)).translate(at)
def bx(lo, hi, c=0): return box(*[b-a for a, b in zip(lo, hi)], at=[(a+b)/2 for a, b in zip(lo, hi)], c=c)
def lathe(prof, n=None, deg=360):
    """turned part about Z from a closed outline [(r, z), ...]"""
    p = np.array(prof, float); n = n or seg(p[:, 0].max()); a = CS([p]) if _area(p) > 0 else CS([p[::-1]]); return M.revolve(a, n, deg)
def _area(p): x, y = np.asarray(p, float).T; return .5*np.sum(x*np.roll(y, -1)-np.roll(x, -1)*y)
def cyl(d, h, at=(0, 0, 0), axis='z', c=0, n=None):
    """round bar of diameter d from its base at `at`, length h along the axis; c = chamfer at both ends"""
    r = d/2; s = lathe([(0, 0), (r-c, 0), (r, c), (r, h-c), (r-c, h), (0, h)] if c > 0 else [(0, 0), (r, 0), (r, h), (0, h)], n)
    return s.transform(aim(at, dict(x=(1, 0, 0), y=(0, 1, 0), z=(0, 0, 1))[axis] if isinstance(axis, str) else axis)[:3, :])
def tube(od, id, h, at=(0, 0, 0), axis='z', c=0, n=None):
    r, q = od/2, id/2; s = lathe([(q, c), (q+c, 0), (r-c, 0), (r, c), (r, h-c), (r-c, h), (q+c, h), (q, h-c)] if c > 0 else [(q, 0), (r, 0), (r, h), (q, h)], n)
    return s.transform(aim(at, dict(x=(1, 0, 0), y=(0, 1, 0), z=(0, 0, 1))[axis] if isinstance(axis, str) else axis)[:3, :])
def sphere(d, at=(0, 0, 0)): return M.sphere(d/2, seg(d/2)).translate(at)
def poly(pts, holes=()): 
    """2D outline with holes; circles for holes: circ(x, y, d)"""
    a = CS([np.array(pts if _area(pts) > 0 else pts[::-1], float)]); 
    for h in holes: a = a-(h if isinstance(h, CS) else CS([np.array(h if _area(h) > 0 else h[::-1], float)]))
    return a
def circ(x, y, d, n=None): return CS.circle(d/2, n or seg(d/2)).translate((x, y))
def rrect(w, h, r, at=(0, 0), n=8):
    """rounded rectangle outline"""
    return CS.batch_hull([CS.circle(r, 4*n).translate((at[0]+sx*(w/2-r), at[1]+sy*(h/2-r))) for sx in (-1, 1) for sy in (-1, 1)])
def plate(shape, t, c=0, at=(0, 0, 0), to=(0, 0, 1), holes=()):
    """plate cut from a 2D shape (points or CrossSection), thickness t from Z=0 up, both edges chamfered by c; then its Z aimed along `to`"""
    s = shape if isinstance(shape, CS) else poly(shape)
    for h in holes: s = s-h
    if c > 0:
        k = 2; b = M.extrude(s, t-2*c).translate((0, 0, c))
        for j in range(k): q = s.offset(-c*(j+1)/k, m3.JoinType.Miter, 2., 0); h = t-2*c+2*c*(j+1)/k; b = b+M.extrude(q, h).translate((0, 0, (t-h)/2))
    else: b = M.extrude(s, t)
    return aimed(b, at, to) if tuple(at) != (0, 0, 0) or tuple(to) != (0, 0, 1) else b
def xz(shape, y0, y1, c=0):
    """a plate whose outline is given in (X, Z), standing from y0 to y1"""
    return plate(shape, y1-y0, c).transform(np.array([[1, 0, 0, 0], [0, 0, -1, y1], [0, 1, 0, 0]], float))
def yz(shape, x0, x1, c=0):
    """a plate whose outline is given in (Y, Z), standing from x0 to x1"""
    return plate(shape, x1-x0, c).transform(np.array([[0, 0, 1, x0], [1, 0, 0, 0], [0, 1, 0, 0]], float))
def reads(shape):
    """every written or engraved outline goes through this: the workshop frame is the mirror image of the real engine (real.py), so writing is drawn reversed here, about the middle of its own width, and reads right in everything that is published"""
    b = shape.bounds(); return shape.mirror((1, 0)).translate((b[0]+b[2], 0))
def bend(pts, r):
    """centre line with rounded corners: list of points -> dense points"""
    P = [np.array(p, float) for p in pts]; o = [P[0]]
    for a, b, c in zip(P, P[1:], P[2:]):
        u, v = a-b, c-b; lu, lv = np.linalg.norm(u), np.linalg.norm(v); u, v = u/lu, v/lv; w = math.acos(max(-1, min(1, float(u@v))))
        if abs(math.pi-w) < .02: o.append(b); continue
        t = min(r/math.tan(w/2), .49*lu, .49*lv); q = t*math.tan(w/2); e = (u+v)/np.linalg.norm(u+v); ce = b+e*(q/math.sin(w/2)); s0, s1 = b+u*t-ce, b+v*t-ce; k = max(3, int((math.pi-w)/.20)); om = math.pi-w
        o += [ce+(math.sin((1-i/k)*om)*s0+math.sin(i/k*om)*s1)/math.sin(om) for i in range(k+1)]
    o.append(P[-1]); f = [o[0]]
    for p in o[1:]:
        if np.linalg.norm(p-f[-1]) > .01: f.append(p)
    return np.array(f)
def sweep(pts, d, r=None, id=0, n=None, shape=None):
    """round bar, or pipe if id > 0, along points; r = bend radius on the centre line (default 1.5 d). shape: closed 2D points instead of a circle"""
    p = bend(pts, r if r is not None else 1.5*d); T = np.gradient(p, axis=0); T[0], T[-1] = p[1]-p[0], p[-1]-p[-2]; T /= np.linalg.norm(T, axis=1)[:, None]
    def tubeof(sec, grow=0):
        k = len(sec); h = np.array([0, 0, 1.]) if abs(T[0][2]) < .9 else np.array([1., 0, 0]); u = np.cross(h, T[0]); u /= np.linalg.norm(u); V = []
        for i, t in enumerate(T):
            u = u-t*(u@t); u /= np.linalg.norm(u); w = np.cross(t, u); q = p[i]-t*grow*(i == 0)+t*grow*(i == len(p)-1); V.append(q+sec[:, :1]*u+sec[:, 1:]*w)
        V = np.concatenate(V); L = len(p); F = []; i = np.arange(k); j = (i+1) % k
        for a in range(L-1): F += [np.c_[a*k+i, a*k+j, (a+1)*k+j], np.c_[a*k+i, (a+1)*k+j, (a+1)*k+i]]
        cap = np.array(m3.triangulate([sec.astype(float)])); F += [cap[:, ::-1], cap+(L-1)*k]
        return solid(V, np.concatenate(F))
    if shape is not None: sec = np.array(shape, float); return tubeof(sec if _area(sec) > 0 else sec[::-1])
    k = n or max(10, seg(d/2)*3//4); a = np.arange(k)*2*np.pi/k; c = np.c_[np.cos(a), np.sin(a)]; o = tubeof(c*d/2); return o-tubeof(c*id/2, 1) if id > 0 else o
def solid(v, f):
    try: s = M(m3.Mesh(np.asarray(v, np.float32), np.asarray(f, np.uint32)))
    except m3.ManifoldError as e: raise ValueError(f'not a closed solid: {e}')
    if s.status() != m3.Error.NoError: raise ValueError(f'not a closed solid: {s.status()}')
    return s if s.volume() > 0 else M(m3.Mesh(np.asarray(v, np.float32), np.asarray(f, np.uint32)[:, ::-1]))
def spring(d, wire, L, turns, n=14):
    k = int(turns*n); a = np.arange(k+1)*2*np.pi/n; return sweep(np.c_[d/2*np.cos(a), d/2*np.sin(a), np.linspace(wire/2, L-wire/2, k+1)], wire, 0, n=8)
def gear(rt, teeth, w, m=None, bore=0, depth=None):
    """spur wheel, tip radius rt, from Z=0 to w"""
    h = depth or 2.2*rt/teeth*2/1.0*.5*2; a = 360/teeth; P = []
    for i in range(teeth): P += [((rt-h)*cos(i*a-.30*a), (rt-h)*sin(i*a-.30*a)), (rt*cos(i*a-.13*a), rt*sin(i*a-.13*a)), (rt*cos(i*a+.13*a), rt*sin(i*a+.13*a)), ((rt-h)*cos(i*a+.30*a), (rt-h)*sin(i*a+.30*a))]
    return M.extrude(poly(P, [circ(0, 0, bore)] if bore else ()), w)
# ================================================================ standard hardware. All stand on Z=0 (the seat) and point up +Z
HEX = lambda d: 1.55*d if d > 12 else 1.7*d            # across flats
def hexagon(af): return poly([(af/math.sqrt(3)*cos(60*i), af/math.sqrt(3)*sin(60*i)) for i in range(6)])
def _dome(s, af, h): return s ^ lathe([(0, 0), (af*.62, 0), (af*.62, h-.09*af), (af*.47, h), (0, h)], 24)
def thread(d, L, p=None):
    """threaded length: visible ridges"""
    p = p or max(2, d*.1); k = max(1, int(L/p)); q = L/k; P = [(0, 0)]
    for i in range(k): P += [(d/2-.06*d, i*q), (d/2, (i+.5)*q)]
    return lathe(P+[(d/2-.06*d, L), (0, L)], 14 if d < 40 else 24)
def nut(d, h=None): h = h or .85*d; return _dome(M.extrude(hexagon(HEX(d)), h), HEX(d), h)-cyl(d*.98, h+2, (0, 0, -1), n=14)
def washer(d, od=None, t=None): return tube(od or 1.9*d, 1.06*d, t or max(2, .16*d), c=max(.4, .02*d), n=20)
def hexbolt(d, L=0, w=True):
    """head (with washer) on Z=0, shank L going down into the work"""
    t = max(2, .16*d) if w else 0; h = _dome(M.extrude(hexagon(HEX(d)), .65*d), HEX(d), .65*d).translate((0, 0, t)); h = h+cyl(1.9*d, t+.01, n=20) if w else h; return h+cyl(d, L+t+.1, (0, 0, -L), n=12) if L else h
def capscrew(d, L=0):
    h = lathe([(0, 0), (.75*d, 0), (.75*d, .92*d), (.68*d, d), (0, d)], 18)-M.extrude(hexagon(.8*d), d).translate((0, 0, .45*d)); return h+cyl(d, L+.1, (0, 0, -L), n=12) if L else h
def stud(d, L, below=0, tip=True):
    """a stud: L above the seat, `below` in the work, threaded where it shows"""
    t = min(L, 2.2*d); s = thread(d, t).translate((0, 0, L-t)); s = s+cyl(d*.94, L-t+.2, n=16) if L-t > .5 else s; return s+cyl(d*.94, below+.2, (0, 0, -below), n=16) if below else s
def nutted(d, up=None, below=0):
    """washer, nut and the stud end that sticks out, as one piece: for far places. Near the eye place washer, nut and stud separately"""
    return union(washer(d), nut(d).translate((0, 0, .15*d)), stud(d, up or 1.35*d, below))
def hydnut(d, h=None, od=None):
    """round hydraulic nut with tommy holes and a knurled protective cap"""
    od = od or 1.9*d; h = h or 1.15*d; b = lathe([(d*.5, 0), (od/2-4, 0), (od/2, 4), (od/2, h*.62), (od/2-5, h*.62+5), (od/2-5, h-6), (od/2-11, h), (d*.5, h)]); return cut(b, [cyl(.17*d, od, (0, 0, .3*h), (cos(a), sin(a), 0), n=10).translate((od*.36*cos(a), od*.36*sin(a), 0)) for a in range(0, 360, 60)])
def flange(od, id, t, pcd=0, n=0, d=0, rf=2):
    """flange with raised face and bolt holes, joint face at Z=0, body going down to -t"""
    s = lathe([(id/2, 0), (pcd/2-.9*d if pcd else od/2-2, 0), (pcd/2-.9*d if pcd else od/2-2, -rf), (od/2-1.5, -rf), (od/2, -rf-1.5), (od/2, -t+1.5), (od/2-1.5, -t), (id/2, -t)]); return cut(s, [cyl(d*1.12, t+4, (pcd/2*cos(a), pcd/2*sin(a), -t-2), n=12) for a in (360*(i+.5)/n for i in range(n))]) if n else s
def fl(pipe_od):
    """a sensible flange for a pipe of this outside diameter: dict(od, pcd, n, d, t)"""
    q = pipe_od; d = 12 if q < 60 else 16 if q < 170 else 20 if q < 300 else 24 if q < 500 else 27; e = 2.3*d; n = 4 if q < 100 else 8 if q < 200 else 12 if q < 360 else 16 if q < 500 else 20
    pcd = round(q+2*e); return dict(od=round(pcd+2*1.15*d*1.1), pcd=pcd, n=n, d=d, t=round(max(10, .05*q+10)))
def weld(pts, w=8, r=0):
    """weld bead along points, with the ripple of its runs"""
    p = bend(pts, r); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; k = max(2, int(L[-1]/max(w*1.1, L[-1]/160))); q = np.linspace(0, L[-1], k+1); q = np.c_[[np.interp(q, L, p[:, i]) for i in range(3)]].T
    return union([sphere(w*(1.35 if i % 2 else 1.2), tuple(x)) for i, x in enumerate(q)]+[sweep(q, w, 0, n=6)])

# ================================================================ the subsystem
class Sub:
    def __init__(s, name): s.name = name; s.P = {}; s.I = []; s.stack = [np.eye(4)]; s.cylno = 0; s.skin = {}; s.auto = {}; s.ports = []
    def part(s, name, body, material, note=''):
        """register one kind of part. body: a solid, or (vertices, faces) that are closed"""
        if material not in MATERIALS: raise KeyError(f'{material}: not in MATERIALS')
        if name in s.P: raise KeyError(f'{name} exists already')
        if isinstance(body, tuple): v, f = body
        else:
            if body.is_empty() or body.status() != m3.Error.NoError: raise ValueError(f'{name}: empty or broken ({body.status()})')
            q = body.to_mesh(); v, f = np.asarray(q.vert_properties)[:, :3], np.asarray(q.tri_verts)
        s.P[name] = (np.asarray(v, np.float32), np.asarray(f, np.uint32), material, note); return name
    def machined(s, name, *regions, material='turned'):
        """the faces of a casting, forging or welded part that a cutter has touched: every face whose middle lies inside one of the regions (solids in the part's own frame, a little proud of the face) gets this material; the rest
        keeps the part's own (cast skin, paint). Call it again for a second material ('ground', 'steel'). Survives drill(): it is worked out in save(), and the new kinds NAME_h2 .. inherit it. Stored as m{i}: 0 = the part's own, k = meta['faces'][k-1]"""
        if name not in s.P: raise KeyError(name)
        if material not in MATERIALS: raise KeyError(material)
        s.skin.setdefault(name, []).append((material, union(list(regions)) if len(regions) > 1 else regions[0]))
    def _faces(s, k):
        import re
        R = s.skin.get(k) or s.skin.get(re.sub(r'_h\d+$', '', k))
        if not R: return None
        v, f = s.P[k][:2]; c = v[f].mean(1).astype(float); out = np.zeros(len(f), np.uint8)
        for i, (_, r) in enumerate(R):
            q = r.to_mesh(); b = r.bounding_box(); near = np.where((c > np.array(b[:3])-.01).all(1) & (c < np.array(b[3:])+.01).all(1))[0]
            tri = np.asarray(q.vert_properties)[:, :3].astype(float)[np.asarray(q.tri_verts)]
            for n in np.array_split(near, max(1, len(near)*len(tri)//400000+1)):                                       # inside = the region's surface is seen under the whole solid angle
                if not len(n): continue
                A, B, C = (tri[None, :, j]-c[n][:, None] for j in range(3)); x, y, z = (np.linalg.norm(q_, axis=2) for q_ in (A, B, C)); w = 2*np.arctan2((A*np.cross(B, C)).sum(2), x*y*z+(A*B).sum(2)*z+(B*C).sum(2)*x+(C*A).sum(2)*y).sum(1); out[n[w > 2*np.pi]] = i+1
        return [m for m, _ in R], out
    def put(s, name, at=(0, 0, 0), rot=(0, 0, 0), T=None, to=None, roll=0):
        """place one piece: by position and rotation, by a matrix T, or aimed with its +Z along `to`"""
        if name not in s.P: raise KeyError(name)
        s.I.append((name, s.stack[-1]@(T if T is not None else aim(at, to, roll) if to is not None else mat(at, rot)), s.cylno)); return name
    def port(s, name, at, to, with_, od=0, what=''):
        """declare a joint: here (in the current frame) a neighbour's part must meet mine. at: centre of the joint face; to: outward direction; with_: the neighbour ('pipes'); od: pipe diameter. The checker tests it, the neighbour reads it with ports('mysub')"""
        T = s.stack[-1]; s.ports.append(dict(name=name, cyl=s.cylno, at=[round(float(q), 2) for q in (T@np.array([*at, 1.]))[:3]], to=[round(float(q), 5) for q in T[:3, :3]@(np.array(to, float)/np.linalg.norm(to))], sub=s.name, with_=with_, od=od, what=what))
    def many(s, name, Ts, at=(0, 0, 0), rot=(0, 0, 0)):
        for T in Ts: s.put(name, T=mat(at, rot)@T)
    @contextmanager
    def frame(s, at=(0, 0, 0), rot=(0, 0, 0), T=None, cyl=None):
        """everything placed inside is moved by this frame. cyl = cylinder number 1..14, kept for cutaway and exploded views"""
        s.stack.append(s.stack[-1]@(T if T is not None else mat(at, rot))); o = s.cylno; s.cylno = cyl or o
        try: yield s
        finally: s.stack.pop(); s.cylno = o
    def kind(s, key, make, material, name=None):
        """make a part only the first time this key is asked for; returns its name"""
        if key not in s.auto: s.auto[key] = s.part(name or key, make(), material)
        return s.auto[key]
    # ---------------- things that come with their hardware
    def bolted(s, d, Ts, L=0, mat_='zinc_bolt', head='hex'):
        """bolts with washers at every matrix (Z up from the seat)"""
        if head == 'nut':
            for w, k in (('washer', lambda: washer(d)), ('nut', lambda: nut(d)), ('stud', lambda: stud(d, 1.45*d, L))):
                n = s.kind(f'{w}_m{d}_{int(L) if w == "stud" else 0}', k, mat_)
                for T in Ts: s.put(n, T=T@mat((0, 0, .16*d if w == 'nut' else 0)))
        else:
            n = s.kind(f'{head}_m{d}_{int(L)}', lambda: hexbolt(d, L) if head == 'hex' else capscrew(d, L), mat_)
            for T in Ts: s.put(n, T=T)
    def joint(s, at, to, od, f=None, id=None, material='steel', hot=False, single=False):
        """a flange pair with gasket, bolts and nuts, its face at `at`, axis along `to`. single: only the flange on the side `to` comes from, with bolts"""
        f = f or fl(od); id = id or od; key = f"{od:g}_{f['od']}"; a = s.kind(f'flange_{key}', lambda: flange(f['od'], id, f['t'], f['pcd'], f['n'], f['d']), material); T = aim(at, to); g = s.kind(f'gasket_{key}', lambda: tube(f['pcd']-1.9*f['d'], id, 3, (0, 0, -1.5)), 'gasket')
        s.put(a, T=T@mat((0, 0, -1.5))); s.put(g, T=T); t = 2*f['t']+3+f['d']      # flanges, gasket and the nut with its tip
        if not single: s.put(a, T=T@mat((0, 0, 1.5), (180, 0, 0)))
        s.bolted(f['d'], [T@mat((0, 0, f['t']+1.5 if not single else 3))@q for q in ring(f['n'], f['pcd']/2, a0=180/f['n'])], L=t if not single else f['t']+4.5+f['d'], mat_='black_bolt' if hot else 'zinc_bolt')
        n = s.kind(f"nut_m{f['d']}", lambda: nut(f['d']), 'black_bolt' if hot else 'zinc_bolt'); s.many(n, [T@mat((0, 0, -f['t']-1.5), (180, 0, 0))@q for q in ring(f['n'], f['pcd']/2, a0=180/f['n'])]); return f
    def pipe(s, name, pts, od, material='steel', r=None, wall=None, joints=(), clamp=None, clamp_to=None, ends=True, f=None):
        """a pipe along pts with flange pairs at its two ends (ends=True, 'a', 'b' or False), at the fractions in `joints`, and clamps every `clamp` mm.
        clamp_to=(dx,dy,dz): direction from the pipe to what carries it; the clamp gets a foot 1.2 od long that way. Every piece is placed; returns the centre line"""
        w = wall or max(2, .045*od+1.5); s.put(s.part(name, sweep(pts, od, r, od-2*w), material)); p = bend(pts, r if r is not None else 1.5*od); D = np.diff(p, axis=0); ln = np.linalg.norm(D, axis=1); L = np.r_[0, np.cumsum(ln)]
        def pt(q): i = min(len(D)-1, max(0, int(np.searchsorted(L, q)-1))); return p[i]+D[i]/ln[i]*(q-L[i]), D[i]/ln[i], ln[i]
        if ends in (True, 'a'): s.joint(p[0], -D[0], od, f, material=material if material not in ('copper', 'cladding', 'lagging') else 'steel', single=True)
        if ends in (True, 'b'): s.joint(p[-1], D[-1], od, f, material=material if material not in ('copper', 'cladding', 'lagging') else 'steel', single=True)
        for q in joints: a, t, _ = pt(q*L[-1]); s.joint(a, t, od, f)
        if clamp:
            k = max(1, int(L[-1]//clamp))
            for i in range(k):
                a, t, l = pt(L[-1]*(i+.5)/k)
                if l > .6*od: s.clamp(a, t, od, clamp_to)
        return p
    def clamp(s, at, along, od, to=None):
        """two-half pipe clamp with its two bolts, and a foot towards `to`"""
        w = max(18, min(60, .3*od)); t = max(4, min(12, .05*od+2)); b = max(8, min(20, round(.06*od/2)*2+6)); e = od/2+t+1.1*b
        h = lambda: union(tube(od+2*t, od+.6, w, (0, 0, -w/2)) ^ box(3*od+99, 3*od+99, w+2, (0, (3*od+99)/2+1.5, 0)), *[box(2.6*b+t, t, w, (k*(e-.2*b), t/2+1.5, 0), 1) for k in (-1, 1)])-cyl(1.1*b, 99, (e, -9, 0), 'y', n=10)-cyl(1.1*b, 99, (-e, -9, 0), 'y', n=10)-cyl(od+.6, 2*w+4, (0, 0, -w-2), n=max(40, seg(od/2)))
        n = s.kind(f'clamp_half_{od:g}', h, 'galv'); a = np.array(along, float)/np.linalg.norm(along); y = np.array(to if to is not None else ((0, 0, -1) if abs(a[2]) < .8 else (1, 0, 0)), float); y = y-a*(y@a); 
        if np.linalg.norm(y) < 1e-6: y = np.cross(a, (0, 1, 0.3))
        y /= np.linalg.norm(y); x = np.cross(y, a); T = np.eye(4); T[:3, 0], T[:3, 1], T[:3, 2], T[:3, 3] = x, y, a, at; s.put(n, T=T); s.put(n, T=T@mat(rot=(0, 0, 180)))
        s.bolted(b, [T@mat((k*e, 1.5+t, 0), (-90, 0, 0)) for k in (-1, 1)], L=2*t+3+b)
        s.many(s.kind(f'nut_m{b}', lambda: nut(b), 'zinc_bolt'), [T@mat((k*e, -1.5-t, 0), (90, 0, 0)) for k in (-1, 1)])
        if to is not None:
            g = 1.2*od if np.linalg.norm(to) < 2 else np.linalg.norm(to); s.put(s.kind(f'clamp_foot_{od:g}_{g:.0f}', lambda: union(box(w*.7, g-od/2-t, t, (0, (g+od/2+t)/2, 0)), box(2.4*w, t, 1.6*w, (0, g-t/2, 0), 1)), 'galv'), T=T)
    def valve(s, at, along, od, up=(0, 0, 1), wheel='paint_red', body='cast_paint'):
        """flanged globe valve, bolted between two pipe ends, length 2.6 od+60: body, bonnet with bolts, yoke, spindle, handwheel"""
        f = fl(od); L = 2.6*od+60; k = f'{od:g}'; H = od*.75+20
        B = s.kind(f'valve_body_{k}', lambda: cut(union(sphere(1.55*od), cyl(1.05*od, L-2*f['t'], (0, 0, -L/2+f['t'])), cyl(1.15*od, H, (0, 0, 0), 'x'), cyl(1.75*od, .16*od+8, (H-.16*od-8, 0, 0), 'x'), *[flange(f['od'], od*.5, f['t'], f['pcd'], f['n'], f['d']).rotate((q, 0, 0)).translate((0, 0, z*L/2)) for q, z in ((0, 1), (180, -1))]), cyl(.8*od, L+4, (0, 0, -L/2-2))), body)
        Y = s.kind(f'valve_bonnet_{k}', lambda: union(cyl(1.75*od, .14*od+6, (0, 0, 0), 'x'), cyl(.55*od+10, .9*od, (0, 0, 0), 'x'), box(.95*od, .16*od+6, .22*od+6, (1.25*od, .3*od, 0)), box(.95*od, .16*od+6, .22*od+6, (1.25*od, -.3*od, 0)), cyl(.75*od, .14*od+6, (1.7*od, 0, 0), 'x')).translate((H, 0, 0)), body)
        Z = s.kind(f'valve_spindle_{k}', lambda: thread(.18*od+6, 1.5*od).rotate((0, 90, 0)).translate((H+.92*od, 0, 0)), 'stainless')
        R_ = .75*od+45; Wh = s.kind(f'handwheel_{k}', lambda: handwheel(2*R_).rotate((0, 90, 0)).translate((H+2.1*od, 0, 0)), wheel)
        a = np.array(along, float)/np.linalg.norm(along); x = np.array(up, float); x = x-a*(x@a); x /= np.linalg.norm(x); T = np.eye(4); T[:3, 0], T[:3, 1], T[:3, 2], T[:3, 3] = x, np.cross(a, x), a, at
        for q in (B, Y, Z, Wh): s.put(q, T=T)
        b = max(8, f['d']-4); s.bolted(b, [T@mat((H+.14*od+6, 0, 0), (0, 90, 0))@q for q in ring(8, .76*od, a0=22.5)], L=.2*od+10); return L
    def gauge(s, at, face, d=100):
        """pressure gauge on a short stem; `face` is where the dial looks; its connection hangs below"""
        k = f'{d:g}'; T = aim(at, face) if abs(face[2]) < .9 else aim(at, face); c = s.kind(f'gauge_case_{k}', lambda: union(lathe([(0, 0), (d/2, 0), (d/2, .33*d), (d/2+.05*d, .33*d), (d/2+.05*d, .4*d), (d/2-.04*d, .4*d), (d/2-.04*d, .30*d), (0, .30*d)])), 'stainless'); f = s.kind(f'gauge_dial_{k}', lambda: cyl(.9*d, 1.5, (0, 0, .3*d)), 'dial')
        h = s.kind(f'gauge_needle_{k}', lambda: union(box(.42*d, .025*d, .01*d, (.12*d, 0, .3*d+4)), cyl(.09*d, 4.5, (0, 0, .3*d+1.5))), 'plastic_black'); g = s.kind(f'gauge_glass_{k}', lambda: cyl(.91*d, 2, (0, 0, .36*d)), 'glass')
        for q in (c, f, h, g): s.put(q, T=T@(mat(rot=(0, 0, 140)) if q == h else np.eye(4)))
        s.put(s.kind(f'gauge_stem_{k}', lambda: union(cyl(.14*d, .32*d), M.extrude(hexagon(.22*d), .16*d).translate((0, 0, .1*d))), 'brass'), at=np.array(at)+np.array([0, 0, -.8*d])+T[:3, 2]*.15*d)
    def thermometer(s, at, to=(0, 0, 1), L=160):
        T = aim(at, to); s.put(s.kind(f'thermo_pocket_{L}', lambda: union(cyl(20, .35*L), M.extrude(hexagon(30), 16).translate((0, 0, 12))), 'brass'), T=T); s.put(s.kind(f'thermo_case_{L}', lambda: box(34, 14, .8*L, (0, 0, .75*L), 4)-box(12, 20, .62*L, (0, 0, .78*L)), 'brass'), T=T); s.put(s.kind(f'thermo_glass_{L}', lambda: cyl(7, .62*L, (0, 0, .47*L)), 'glass'), T=T)
    def label(s, at, face, w=140, h=70, roll=0, material='plate_text'):
        """data plate with four rivets, lying on a surface whose outward normal is `face`"""
        T = aim(at, face, roll); s.put(s.kind(f'data_plate_{w}x{h}', lambda: plate(rrect(w, h, 6), 2, .4), material), T=T); r = s.kind('rivet_5', lambda: sphere(8) ^ box(9, 9, 4, (0, 0, 2)), 'steel')
        for x in (-1, 1):
            for y in (-1, 1): s.put(r, T=T@mat((x*(w/2-9), y*(h/2-9), 2)))
    def cable(s, name, pts, d=14, material='cable_black', tie=400, r=None):
        """cable or hose along points with ties"""
        s.put(s.part(name, sweep(pts, d, r or 5*d, n=8), material)); 
        if tie:
            p = bend(pts, r or 5*d); D = np.diff(p, axis=0); ln = np.linalg.norm(D, axis=1); L = np.r_[0, np.cumsum(ln)]; k = int(L[-1]//tie); q = s.kind(f'cable_clip_{d:g}', lambda: tube(d+5, d-.4, 9, (0, 0, -4.5)), 'galv')
            for i in range(k): z = L[-1]*(i+.5)/k; j = min(len(D)-1, int(np.searchsorted(L, z)-1)); s.put(q, at=p[j]+D[j]/ln[j]*(z-L[j]), to=D[j])
    FAST = r'(^|_)(bolts?|studs?|screws?|capscrews?|setscrews?|rivets?|dowels?|(hex|cap|nutted)_?m?\d+\w*|eye_?bolts?|\w*bolts?_m\d+\w*|\w*screws?_m\d+\w*)(_|$|\d)'
    def drill(s, play=.05, fast=None, skip=(), work=None, axes=None, least=20.):
        """Cut a true hole wherever one of my fasteners stands in one of my other parts without one. Call it once, last, before save().
        A fastener is a kind whose name says so (or matches the regular expression `fast`), stands on Z=0 with its shank along local Z (all of kit's do); axes={'kind': (d, z0, z1)} names shanks that do not. The hole has the
        shank's greatest diameter plus 2*play and the shank's length plus 1 mm: with the usual play it is a tapped or reamed hole, contact without shared space; write play=.5 or more for through bolts.
        skip: globs of works or fasteners to leave alone; work: globs, only these are drilled. Pieces of one kind that need different holes become kinds of their own, NAME_h2, NAME_h3 ...  Heads and nuts sunk into a part are NOT cured here: that is a wrong seat. Prints what it did"""
        import re, fnmatch, collections
        rx = re.compile(fast or s.FAST); hit = lambda n, g: any(fnmatch.fnmatchcase(n, q) for q in g); isf = {n: bool(rx.search(n)) and not hit(n, skip) and not re.search('washer|nut$|(^|_)nut_|wire|gasket|cap$|cover|bracket|plate', n) for n in s.P}; axes = axes or {}; man = {}; sh = {}
        for n in s.P:
            if n in axes: isf[n] = True; sh[n] = axes[n]; continue
            if not isf[n]: continue
            v = s.P[n][0]; q = v[v[:, 2] < -.5]
            if len(q) < 6: isf[n] = False; continue
            sh[n] = (2*float(np.hypot(q[:, 0], q[:, 1]).max()), float(q[:, 2].min()), .2)
        def m(n):
            if n not in man: v, f = s.P[n][:2]; man[n] = solid(v, f)
            return man[n]
        B = {n: (v[0].min(0), v[0].max(0)) for n, v in s.P.items()}; lo, hi = [], []
        for n, T, _ in s.I: a, b = B[n]; c, h = (a+b)/2, (b-a)/2; c = T[:3, :3]@c+T[:3, 3]; h = np.abs(T[:3, :3])@h; lo.append(c-h); hi.append(c+h)
        lo, hi = np.array(lo), np.array(hi); wk = np.array([not isf[n] and not hit(n, skip) and (work is None or hit(n, work)) and s.P[n][2] not in ('oil', 'lamp_glow') for n, _, _ in s.I]); need = collections.defaultdict(dict); seen = {}
        W = np.where(wk)[0]; W = W[np.argsort(lo[W, 1])]; L = lo[W, 1]; ext = (hi[W, 1]-lo[W, 1]).max() if len(W) else 0
        for i, (n, T, _) in enumerate(s.I):
            if not isf[n]: continue
            d, z0, z1 = sh[n]; J = W[np.searchsorted(L, lo[i, 1]-ext):np.searchsorted(L, hi[i, 1], 'right')]
            for j in J[(lo[J] < hi[i]).all(1) & (hi[J] > lo[i]).all(1)]:
                k, U, _ = s.I[j]; R = np.linalg.inv(U)@T; key = (n, k, tuple(np.round(R[:3].ravel(), 2)))
                if key not in seen: x = m(k) ^ cyl(d*.96, z1-z0, (0, 0, z0), n=12).transform(R[:3]); seen[key] = not x.is_empty() and x.volume() > least and 2*x.volume()/x.surface_area() > .12
                if seen[key]: need[j][(round(d, 2), round(z0, 1), round(z1, 1), tuple(np.round(R[:3].ravel(), 2)))] = R
        sets = collections.defaultdict(lambda: collections.defaultdict(list))
        for j, h in need.items(): sets[s.I[j][0]][frozenset(h)].append(j)
        total = collections.Counter(n for n, _, _ in s.I); holes = 0; made = 0
        for k, g in sets.items():
            free = total[k]-sum(map(len, g.values()))
            for q, (h, js) in enumerate(sorted(g.items(), key=lambda e: -len(e[1]))):
                dm = max(x[0] for x in h); N = 8 if dm < 15 else max(12, seg(dm/2)); b = m(k); b = cut(b, [cyl((x[0]+2*play)/math.cos(math.pi/N), x[2]-x[1]+1.5, (0, 0, x[1]-1), n=N).transform(need[js[0]][x][:3]) for x in h]); parts = [w for w in b.decompose() if w.volume() > 30]; b = union(parts) if len(parts) > 1 else b; me = b.to_mesh(); body = (np.asarray(me.vert_properties)[:, :3].astype(np.float32), np.asarray(me.tri_verts).astype(np.uint32))
                t = k if q == 0 and not free else f'{k}_h{q+1+(free > 0)}'; holes += len(h); made += t != k; mat_, note = s.P[k][2:4]; s.P[t if t != k else k+'\0'] = (*body, mat_, note)
                for j in js: s.I[j] = (t if t != k else k+'\0', *s.I[j][1:])
            if k+'\0' in s.P:
                s.P[k] = s.P.pop(k+'\0')
                for j, (n, T, c) in enumerate(s.I):
                    if n == k+'\0': s.I[j] = (k, T, c)
        print(f'{s.name}: drilled {holes} holes into {len(sets)} kinds ({made} new kinds) for {sum(len(h) for h in need.values())} places')
    def save(s):
        os.makedirs(OUT, exist_ok=True); used = [k for k in s.P if any(i[0] == k for i in s.I)]; idx = {k: i for i, k in enumerate(used)}; lost = [k for k in s.P if k not in idx]
        d = {f'v{i}': s.P[k][0] for k, i in idx.items()}; d.update({f'f{i}': s.P[k][1] for k, i in idx.items()})
        sk = {k: s._faces(k) for k in used}; d.update({f'm{i}': sk[k][1] for k, i in idx.items() if sk[k]}); d['meta'] = np.array(json.dumps([dict(name=k, material=s.P[k][2], note=s.P[k][3], **({'faces': sk[k][0]} if sk[k] else {})) for k in used])); d['part'] = np.array([idx[i[0]] for i in s.I], np.int32); d['T'] = np.array([i[1] for i in s.I], np.float32); d['cyl'] = np.array([i[2] for i in s.I], np.int16)
        json.dump(s.ports, open(f'{OUT}/{s.name}.ports.json', 'w'))
        np.savez(f'{OUT}/{s.name}.tmp.npz', **d); os.replace(f'{OUT}/{s.name}.tmp.npz', f'{OUT}/{s.name}.npz'); tri = sum(len(s.P[i[0]][1]) for i in s.I)
        lo, hi = bounds(d); print(f'{s.name}: {len(s.I)} pieces of {len(used)} kinds, {sum(len(s.P[k][1]) for k in used)/1e3:.0f}k own triangles, {tri/1e6:.2f}M shown; X {lo[0]:.0f}..{hi[0]:.0f} Y {lo[1]:.0f}..{hi[1]:.0f} Z {lo[2]:.0f}..{hi[2]:.0f}'+(f'; never placed: {lost}' if lost else ''))
def ports(sub=None, with_=None):
    """joints declared by the neighbours: ports('valve') all of valve's, ports(with_='pipes') everything that waits for pipes"""
    import glob; q = []
    for f in sorted(glob.glob(OUT+'/*.ports.json')): q += json.load(open(f))
    return [x for x in q if (sub is None or x['sub'] == sub) and (with_ is None or x['with_'] == with_)]
def handwheel(D):
    r = D/2; k = D*.045+3; t = np.linspace(0, 2*np.pi, 33)[:-1]; a = np.arange(8)*2*np.pi/8; V = np.concatenate([np.c_[(r-k+k*np.cos(a))*np.cos(q), (r-k+k*np.cos(a))*np.sin(q), k*np.sin(a)] for q in t]); F = []; n = 8; i = np.arange(n); j = (i+1) % n
    for u in range(32): w = (u+1) % 32; F += [np.c_[u*n+i, w*n+i, w*n+j], np.c_[u*n+i, w*n+j, u*n+j]]
    return union([solid(V, np.concatenate(F)), cyl(.24*D, 2.6*k, (0, 0, -1.3*k))]+[sweep([(.1*D*cos(q), .1*D*sin(q), 0), ((r-k)*cos(q), (r-k)*sin(q), 0)], 1.4*k, 0, n=8) for q in range(0, 360, 72)])
def bounds(d):
    lo, hi = np.full(3, 1e9), np.full(3, -1e9); P = d['part']
    for i in range(len(json.loads(str(d['meta'])))):
        v = d[f'v{i}']; a, b = v.min(0), v.max(0); c = np.array([[x, y, z, 1] for x in (a[0], b[0]) for y in (a[1], b[1]) for z in (a[2], b[2])])
        T = d['T'][P == i]
        if len(T): q = np.einsum('nij,kj->nki', T, c)[..., :3].reshape(-1, 3); lo = np.minimum(lo, q.min(0)); hi = np.maximum(hi, q.max(0))
    return lo, hi
