"""Galleries, stairs, ladders, rails, lamps, tools, top bracing.   . ~/shop/env.sh; python dense/subs/gallery.py  -> dense/out/gallery.npz, gallery_lights.json
Levels, edges, stairs and landings are the maker's (dense/maker.json, from the outline of this engine, P2 p. 18-27; the pedestal along the engine and the two halves of the lid from the platform sheet of the
twelve-cylinder engine, p. 18-34). Ours: grating bars 30 x 4 at 34, stairs 60 degrees, rail tube 42.4, sections of beams, girders, brackets and posts, the place of the stair from the floor."""
import os, sys, math, json; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kit import *; from layout import *
from shapely.geometry import Polygon, box as sbox, LineString, Point
from shapely.ops import unary_union, linemerge; from shapely import affinity
s = Sub('gallery'); LIGHTS = []
def K(key, make, material, name=None):
    """a kind made once; two lengths that round to the same name get a letter"""
    if key not in s.auto:
        name = name or key; n = 0
        while name+('' if not n else '_'+'abcdefghijklmnop'[n]) in s.P: n += 1
        s.auto[key] = s.part(name+('' if not n else '_'+'abcdefghijklmnop'[n]), make(), material)
    return s.auto[key]
FR, RL, GR = 'paint_green', 'paint_yellow', 'galv'
tan = lambda d: math.tan(math.radians(d))
def bs(d, at=(0, 0, 0), n=12): return M.sphere(d/2, n).translate(at)
def dirT(p, d, z=None):
    """frame at p: local Y along the horizontal direction d, Z up, X to the right of travel"""
    d = np.array([d[0], d[1], 0], float); d /= np.linalg.norm(d); T = np.eye(4); T[:3, 0] = (d[1], -d[0], 0); T[:3, 1] = d; T[:3, 3] = (p[0], p[1], p[2] if z is None else z); return T
def parts_of(g, kind): return [q for q in (g.geoms if hasattr(g, 'geoms') else [g]) if isinstance(q, kind) and not q.is_empty]
def polys(g): return [q for q in parts_of(g, Polygon) if q.area > 1.5e4 and not q.buffer(-28).is_empty]
def _ccw(c): x, y = np.asarray(c).T; return np.sum(x*np.roll(y, -1)-np.roll(x, -1)*y) > 0
def csec(g):
    c = [np.array(r.coords[:-1]) for r in [g.exterior]+list(g.interiors)]; c = [CS([q if _ccw(q) else q[::-1]]) for q in c]; o = c[0]
    for h in c[1:]: o = o-h
    return o
# ================================================================ the neighbours as they stand, so that floors, edges and clips go round them
WAIT = ()
class Near:
    """boxes of every piece of the other owners; foot(z0, z1) gives the outline of what crosses a slab, as polygons"""
    def __init__(o):
        o.M = {}; o.K = []; k_, T_ = [], []
        for n in SUBS:
            f = f'{OUT}/{n}.npz'
            if n in ('gallery', *WAIT) or not os.path.exists(f): continue
            d = np.load(f); b = len(o.K); m = json.loads(str(d['meta'])); o.K += [(n, q['name'], d[f'v{i}'], d[f'f{i}']) for i, q in enumerate(m)]; k_.append(d['part']+b); T_.append(d['T'].astype(float))
        o.k, o.T = np.concatenate(k_), np.concatenate(T_); B = np.array([[q[2].min(0), q[2].max(0)] for q in o.K], float); c, h = B.mean(1), (B[:, 1]-B[:, 0])/2
        C = np.einsum('nij,nj->ni', o.T[:, :3, :3], c[o.k])+o.T[:, :3, 3]; H = np.einsum('nij,nj->ni', np.abs(o.T[:, :3, :3]), h[o.k]); o.lo, o.hi = C-H, C+H; o.F = {}; o.B = {}
    def body(o, i):
        k = o.k[i]
        if k not in o.M:
            try: o.M[k] = solid(o.K[k][2], o.K[k][3])
            except Exception: o.M[k] = None
        return None if o.M[k] is None else o.M[k].transform(o.T[i][:3])
    def hits(o, lo, hi):
        """every piece whose box meets this one; looked up in slices of half a metre along the engine"""
        a, b = int(lo[1]//500), int(hi[1]//500); J = []
        for k in range(a, b+1):
            if k not in o.B: o.B[k] = np.where((o.lo[:, 1] < k*500+500) & (o.hi[:, 1] > k*500))[0]
            j = o.B[k]; J.append(j[((o.lo[j] < hi) & (o.hi[j] > lo)).all(1)])
        return np.unique(np.concatenate(J)) if len(J) > 1 else J[0]
    def foot(o, x0, x1, y0, y1, z0, z1, grow, skip=()):
        key = (x0, x1, y0, y1, z0, z1, grow, skip)
        if key in o.F: return o.F[key]
        out = []
        for i in o.hits(np.array([x0, y0, z0]), np.array([x1, y1, z1])):
            if any(q in f'{o.K[o.k[i]][0]}.{o.K[o.k[i]][1]}' for q in skip): continue
            b = o.body(i); g = None
            if b is None: g = sbox(*o.lo[i][:2], *o.hi[i][:2])
            else:
                c = b ^ bx((x0-50, y0-50, z0), (x1+50, y1+50, z1))
                if c.is_empty() or c.volume() < 5: continue
                P = [Polygon(np.asarray(p)).buffer(0) for p in c.project().simplify(.3).to_polygons() if len(p) > 2]; g = unary_union(P)                   # holes are filled: nobody floors the inside of a pipe
            if not g.is_empty: out.append(g.buffer(grow, 3))
        o.F[key] = unary_union(out).simplify(1.) if out else Polygon(); return o.F[key]
NB = Near()
ONBARS = ('fuel.casing_', )+tuple('wiring.'+q for q in ('box_post', 'mist_post', 'tray_foot', 'conduit_foot', 'hex_m10_', 'grating_bar_clamp', 'nut_m10', 'console_plinth', 'console_body', 'hex_m12_74'))+('pipes.deck_collar', 'pipes.riser_collar', 'fuel.arch_deck_', 'fuel.grating_plate_')      # stand or lie on the bars, their bolts go between them
def clear(region, z, grow=12):
    """the region of a floor less everything of the neighbours that comes up through it"""
    x0, y0, x1, y1 = region.bounds; return region.difference(NB.foot(x0, x1, y0, y1, z-31, z+1, grow, ONBARS)).difference(unary_union([Point(*NB.T[i][:2, 3]).buffer(175.5, 12) for i in ARCHES if abs(NB.T[i][2, 3]-z) < 25]))
ARCHES = [i for i in range(len(NB.k)) if NB.K[NB.k[i]][:2] == ('fuel', 'arch_deck_collar')]          # the hole round the riser of each hydraulic arch is ours, 351 wide: the collar of fuel lies on the plate round it and is held by clips under the plate
GRIPS = []; RUNS = []; PANELS = []; POSTS = []                    # edge channels, floor panels and wanted rail posts: clips and posts are placed at the end, where a channel really is
# ================================================================ floor
def grate(g):
    """a pressed-bar panel cut to the outline g: bearing bars 30 x 4 at 34 along X, cross rods 6 at 100, edge band 5; top at Z=0"""
    x0, y0, x1, y1 = g.bounds; inn = g.buffer(-4, join_style=2); b = []
    runs = lambda l: [u.coords for u in parts_of(l.intersection(inn), LineString) if u.length > 8]
    n = int((y1-y0-20)//34); y = y0+((y1-y0)-n*34)/2
    for k in range(n+1):
        for c in runs(LineString([(x0-9, y+34*k), (x1+9, y+34*k)])): a, e = sorted((c[0][0], c[-1][0])); b.append(box(e-a, 4, 30, ((a+e)/2, y+34*k, -15)))
    n = int((x1-x0-40)//100); x = x0+((x1-x0)-n*100)/2
    for k in range(n+1):
        for c in runs(LineString([(x+100*k, y0-9), (x+100*k, y1+9)])): a, e = sorted((c[0][1], c[-1][1])); b.append(box(6, e-a, 6, (x+100*k, (a+e)/2, -4.5)))
    q = g.buffer(-5, join_style=2); b.append(M.extrude(csec(g) if q.is_empty else csec(g)-union2([csec(u) for u in parts_of(q, Polygon)]), 30).translate((0, 0, -30))); return union(b)
def union2(a): return CS.batch_boolean(a, m3.OpType.Add) if len(a) > 1 else a[0]
def chequer(g, rim_=True):
    """tear plate 6 thick with raised lozenges"""
    x0, y0, x1, y1 = g.bounds; inn = g.buffer(-14, join_style=2); L = []
    for i in range(int((x1-x0)//42)+1):
        for j in range(int((y1-y0)//42)+1):
            p = (x0+21+42*i, y0+21+42*j)
            if inn.contains(Point(p)): L.append(M.hull_points(np.array([(15*q, 0, -.5) for q in (-1, 1)]+[(0, 4*q, -.5) for q in (-1, 1)]+[(10*q, 0, 1.6) for q in (-1, 1)], float)).rotate((0, 0, 45 if (i+j) % 2 else -45)).translate((*p, 0)))
    q = g.buffer(-8, join_style=2); rim = csec(g)-union2([csec(u) for u in parts_of(q, Polygon)]) if not q.is_empty else csec(g)
    return union([M.extrude(csec(g), 6).translate((0, 0, -6)), *([M.extrude(rim, 25).translate((0, 0, -30.5))] if rim_ else [])]+L)                        # flat bars on edge under the plate bring it to the height of the grating
SAD = lambda: union(box(70, 16, 4, (0, 0, 2)), box(4, 16, 12, (-33, 0, -3)), box(4, 16, 12, (33, 0, -3)))-cyl(9.5, 20, (0, 0, -9))      # bridge over two bars
JAW = lambda: union(cyl(8, 55, (0, 0, -50), n=8), M.extrude(hexagon(13), 5.5).translate((0, 0, 4.2)), box(46, 24, 6, (14, 0, -41.6)))      # the jaw reaches under the flange of the channel beside the bolt
FLAT = lambda: cut(box(61, 34, 4, (-15.5, 0, 2), 1), cyl(9.5, 20, (0, 0, -9)))      # on a floor plate: covers the slot 26 wide through which hook and strap are lifted out once they are slid off the flange
def deck(region, z, xs, ys, bars='x', cheq=()):
    """panels laid over the region in cells xs * ys. cheq: (i, j) cells of chequer plate"""
    region = clear(region, z).difference(unary_union([rc(x-w/2-8, x+w/2+8, y-w/2-8, y+w/2+8) for x, y, w, q in THRU if abs(q-z) < 1])); X_, Y_ = len(xs)-1, len(ys)-1
    for i, (x0, x1) in enumerate(zip(xs, xs[1:])):
        for j, (y0, y1) in enumerate(zip(ys, ys[1:])):
            for g in polys(region.intersection(sbox(x0+(2 if i else .4), y0+(2 if j else .4), x1-(2 if i < X_-1 else .4), y1-(2 if j < Y_-1 else .4)))):
                g = g.simplify(.5); q = affinity.translate(g, -x0, -y0); a = 0
                if bars == 'y': q = affinity.rotate(q, -90, origin=(0, 0)); a = 90
                u, v, U, W = q.bounds; q = affinity.translate(q, -u, -v); X, Y = U-u, W-v; full = q.area > .999*X*Y; ch = (i, j) in cheq; nm = ('chequer' if ch else 'grating')+'_panel'
                key = f'{nm}_{X:.0f}x{Y:.0f}' if full else nm+str(sorted(set((round(p[0]), round(p[1])) for p in q.exterior.coords)))+str([[(round(p[0]), round(p[1])) for p in h.coords] for h in q.interiors])
                name = key if full else f'{nm}_cut_{sum(k.startswith(nm+"_cut") for k in s.P)+1}'
                k = K(key, (lambda: chequer(q)) if ch else (lambda: grate(q)), 'steel' if ch else GR, name); T = mat((x0, y0, z), (0, 0, a))@mat((u, v, 0)); s.put(k, T=T); PANELS.append((T, q, X, Y, ch, z))
def gaps_of(X, Y):
    """where the bars of a panel are: first gap, number of gaps; first cross rod"""
    n = int((Y-20)//34); m = int((X-40)//100); return (Y-n*34)/2+17, n, (X-m*100)/2, m
def snap(x, y, z, r=6):
    """the nearest place between the bars and rods of the floor at height z where a bolt of radius r goes down"""
    for T, q, X, Y, ch, zp in PANELS:
        if abs(zp-z) > 1: continue
        I_ = np.linalg.inv(T); p = (I_@np.array([x, y, z, 1]))[:3]
        if not (0 < p[0] < X and 0 < p[1] < Y): continue
        if ch: return x, y
        g0, n, r0, m = gaps_of(X, Y); py = g0+34*min(max(round((p[1]-g0)/34), 0), n-1); px = p[0]; d = (px-r0+50) % 100-50
        if abs(d) < r+4.5: px += (r+4.5-abs(d))*(1 if d >= 0 else -1)
        w = (T@np.array([px, py, 0, 1]))[:3]; return float(w[0]), float(w[1])
    return x, y
def deckbolt(x, y, z, t, d=12):
    """a bolt through a foot t thick on the grating: down between two bars, a plate and a nut under them. The foot gets its hole where the bolt falls"""
    x, y = snap(x, y, z, d/2); s.put(K(f'deck_bolt_m{d}_{t}', lambda: hexbolt(d, t+39+d), 'zinc_bolt'), at=(x, y, z+t+.3)); s.put(K(f'deck_bolt_plate_m{d}', lambda: box(52, 52, 6, (0, 0, -3), .5)-cyl(d+1.4, 20, (0, 0, -9), n=12), 'zinc_bolt'), at=(x, y, z-30.8)); s.put(K(f'nut_m{d}', lambda: nut(d), 'zinc_bolt'), at=(x, y, z-37), rot=(180, 0, 0))
BEAR = []                                                        # flat bearers over the coolers (x of the middle, y from, y to, top): the clip's screw goes into them
def clips():
    """clips hold every panel to the steel it lies on, four where there is room. Beyond the open side of a channel a hook bolt goes down between two bars and its jaw reaches under the flange; on the side of the web a straight bolt goes through the flange, with a nut under it; into a flat bearer goes a screw"""
    OWN.clear(); n_ = 0; few = []; new = []; LOW = {'hook': [((-9, -12, -45.4), (37.5, 12, -38.6)), ((-4.5, -4.5, -50), (4.5, 4.5, -38.6))], 'through': [((-7.6, -7.6, -45.4), (7.6, 7.6, -38.5)), ((-4.2, -4.2, -47.6), (4.2, 4.2, -38.5))], 'screw': []}
    THR = lambda: union(cyl(8, 52.6, (0, 0, -47.6), n=8), M.extrude(hexagon(13), 5.5).translate((0, 0, 4.2))); SCR = lambda: union(cyl(8, 52.6, (0, 0, -47.6), n=8), M.extrude(hexagon(13), 5.5).translate((0, 0, 4.2)))
    for T, q, X, Y, ch, z in PANELS:
        I_ = np.linalg.inv(T); g0, n, r0, m = gaps_of(X, Y); mine = []; at_ = []; qi = q if ch else q.buffer(-5.1, join_style=2)
        W = [('run', R_['p'], R_['q'], R_['f'], R_['b']) for R_ in RUNS if abs(R_['zt']-(z-31)) < 1]+[('bear', np.array([x, a]), np.array([x, b]), np.array([1., 0.]), 0) for x, a, b, zt in BEAR if abs(zt-(z-31)) < 1.5]
        for k_, p_, q_, f_, b_ in W:
            a, b = ((I_@np.array([*e, 0, 1]))[:2] for e in (p_, q_)); f = I_[:2, :2]@f_
            if abs(f[0]) < .99 or not -90 < a[0] < X+90: continue                                                # only steel across the bars
            y0, y1 = max(0, min(a[1], b[1])), min(Y, max(a[1], b[1]))
            if y1-y0 < 60: continue
            for kind, x, e in (('screw', a[0], 12),) if k_ == 'bear' else (('hook', a[0]+f[0]*(b_+6.4), 13.3), ('through', next((x for x in (a[0]+f[0]*u for u in range(16, 41)) if 13.4 < x < X-13.4 and (ch or abs((x-r0+50) % 100-50) > 11.4)), -1), 13.3)):
                if e < x < X-e: at_.append((kind, x, f[0], y0, y1))
        for turn_ in (0, 1):
            for kind, x, fx, y0, y1 in at_:
                d = (x-r0+50) % 100-50
                if abs(d) < 11.6 and not ch:
                    if kind == 'hook': x += fx*11.6-d
                    else: x += (11.5 if d >= 0 else -11.5)-d
                for u in ((.22, .78) if y1-y0 > 420 else (.5,)) if turn_ == 0 else np.linspace(.04, .96, 14) if len(mine) < 4 else ():
                    for e in (0, 1, -1, 2, -2, 3, -3) if turn_ == 0 else (0,):
                        py = g0+34*(round((y0+(y1-y0)*u-g0)/34)+e)
                        if not (y0+16 < py < y1-16 and qi.contains(sbox(x-8.1, py-36, x+8.1, py+36))): continue
                        if len(mine) >= 4 and turn_ or any(math.hypot(x-c, py-d_) < 90 for c, d_ in mine): continue
                        w = (T@np.array([x, py, 0, 1]))[:3]; Q = T[:3, :3]*(np.array([1, 1, 1]) if fx > 0 else np.array([-1, -1, 1])); bs_ = [(w+np.array([-37, -37, 0]), w+np.array([37, 37, 9.7]))]
                        if abs(T[0, 0]) > .5: bs_ = [(w+np.array([-9, -36, .2]), w+np.array([9, 36, 9.7]))]
                        else: bs_ = [(w+np.array([-36, -9, .2]), w+np.array([36, 9, 9.7]))]
                        for lo, hi in LOW[kind]: c1, c2 = Q@(np.array(lo)*[-1, 1, 1]), Q@(np.array(hi)*[-1, 1, 1]); bs_.append((w+np.minimum(c1, c2), w+np.maximum(c1, c2)))
                        if ch and kind == 'hook':
                            u_ = -1 if fx > 0 else 1; x_ = sorted((x-46*u_, x+15*u_))
                            if not q.buffer(-9, join_style=2).contains(sbox(x_[0], py-17, x_[1], py+17)): continue
                            c1, c2 = (T[:3, :3]@np.array([a_*u_, b_, c_]) for a_, b_, c_ in ((-46, -17, .1), (15, 17, 9.7))); bs_[0] = (w+np.minimum(c1, c2), w+np.maximum(c1, c2))
                        if any((a_ < d_).all() and (b_ > c_).all() for a_, b_ in bs_ for c_, d_ in new if abs(c_[0]-w[0]) < 99 and abs(c_[1]-w[1]) < 99) or busy(bs_): continue
                        new += bs_; B = T@mat((x, py, .3))
                        if ch and kind == 'hook': s.put(K('grating_clip_flat', FLAT, GR), T=T@mat((x, py, .3), (0, 0, 180 if fx > 0 else 0)))
                        elif ch: s.put(K('floor_plate_washer', lambda: tube(26, 9.4, 2.4, (0, 0, 1.6)), 'zinc_bolt'), T=B)
                        else: s.put(K('grating_clip', lambda: SAD().rotate((0, 0, 90)), GR), T=B)
                        if kind == 'hook': s.put(K('grating_clip_bolt', JAW, 'zinc_bolt'), T=T@mat((x, py, .6), (0, 0, 180 if fx > 0 else 0)))
                        elif kind == 'through': s.put(K('panel_bolt_m8', THR, 'zinc_bolt'), T=T@mat((x, py, .6))); s.put(K('nut_m8_welded', lambda: nut(8), 'steel'), T=T@mat((x, py, -38.05), (180, 0, 0)))
                        else: s.put(K('panel_screw_m8', SCR, 'zinc_bolt'), T=T@mat((x, py, .6)))
                        n_ += 1; mine.append((x, py)); break
        if len(mine) < 4: few.append((len(mine), ch, *np.round((T@np.array([X/2, Y/2, 0, 1]))[:3]).astype(int).tolist(), round(X), round(Y), len(at_)))
    print(n_, 'grating clips on', len(PANELS), 'panels;', 'with 0, 1, 2, 3 clips:', [sum(f[0] == k for f in few) for k in range(4)])
    for f in sorted(few)[:60]: f[0] < 2 and print('  few clips', f)
def own_boxes(skip):
    B = {k: (v[0].min(0), v[0].max(0)) for k, v in s.P.items()}; lo, hi = [], []
    for n, T, _ in s.I:
        if n.startswith(skip): continue
        a, b = B[n]; c, h = T[:3, :3]@((a+b)/2)+T[:3, 3], np.abs(T[:3, :3])@((b-a)/2); lo.append(c-h); hi.append(c+h)
    return np.array(lo), np.array(hi)
def free_line(a, b, z0, z1, w=6, grow=4):
    """the stretches (from, to in mm) of a strip from a to b, w wide, between z0 and z1, where none of the neighbours stands"""
    a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b-a); lo, hi = np.minimum(a, b)-w, np.maximum(a, b)+w
    H = NB.foot(lo[0], hi[0], lo[1], hi[1], z0, z1, grow+w/2); l = LineString([a, b]).difference(H); return [tuple(sorted(np.linalg.norm(np.array(c)-a) for c in (u.coords[0], u.coords[-1]))) for u in parts_of(l, LineString) if u.length > 60]
def kick_edge(a, b, z, left_in, h=70, mat_=FR):
    """standing edge strip from a to b, welded to the edge of the grating. left_in: the platform lies to the left of travel"""
    a, b = np.array(a, float), np.array(b, float); d = (b-a)/np.linalg.norm(b-a); o = np.array([d[1], -d[0]])*(3.7 if left_in else -3.7)
    W = [affinity.affine_transform(q, [T[0, 0], T[0, 1], T[1, 0], T[1, 1], T[0, 3], T[1, 3]]) for T, q, X, Y, ch, zp in PANELS if abs(zp-z) < 1]; W = [g for g in W if g.intersects(LineString([a, b]).buffer(9))]
    for u0, u1 in free_line(a+o, b+o, z-28, z+h):
        for _ in range(12):                                                  # the flat flange of a rim round a pipe hole comes first
            if rimcl(z).is_empty or rimcl(z).distance(Point(a+d*(u0+u1)/2)) < 60: break
            if rimcl(z).distance(Point(a+d*u0)) < 24: u0 += 3
            if rimcl(z).distance(Point(a+d*u1)) < 24: u1 -= 3
        gap = min([g.distance(LineString([a+d*(u0+15), b-d*min(15, u1/9)])) for g in W], default=0); o = o/np.linalg.norm(o)*(3.5-(gap if gap < 5 else 0))
        u0, u1 = max(u0, 7.6), min(u1, np.linalg.norm(b-a)-7.6); m = max(1, math.ceil((u1-u0)/2600)); l1 = round((u1-u0)/m, 1)
        for i in range(m): s.put(K(f'kick_strip_{l1:.0f}_{h}_{mat_}', lambda: box(6, l1-.6, h+28, (0, l1/2, (h-28)/2), 1), mat_, f'kick_strip_{l1:.0f}'+('' if mat_ == FR else '_yellow')), T=dirT((*(a+o+d*(u0+l1*i)), z), d))
GAPS = []                                             # where a main crosses the edge above the grating: no post, no toe board
HOIST = []                                             # no lifting frames over the turbochargers: the crane of the engine room lifts there, as the maker marks it
def ingap(x, y, z): return any(a < x < b and c < y < d and abs(z-q) < 1 for a, b, c, d, q in GAPS)
def edges(region, z, openings=(), core=(), toe=FR, lift=()):
    """walk round the outline: handrail everywhere, but none at stair openings and only a kick strip on the engine side (inside `core`) and round every hole"""
    stop = unary_union([LineString(o).buffer(4) for o in openings]) if openings else Polygon(); core = unary_union(list(core)) if core else Polygon()
    for g in polys(region):
        ex = g.exterior.simplify(.5); ex = LineString(ex.coords if _ccw(ex.coords[:-1]) else list(ex.coords)[::-1]); free = ex.difference(stop); rail = free.difference(core); rail = linemerge(rail) if hasattr(rail, 'geoms') else rail
        for l in parts_of(rail, LineString):
            c = list(l.simplify(.5).coords)
            if l.length < 260: continue
            m = l.interpolate(20); m2 = l.interpolate(21); d = np.array([m2.x-m.x, m2.y-m.y])
            if not g.contains(Point(m.x-d[1]*15, m.y+d[0]*15)): c = c[::-1]
            handrail(c, z, toe, lift=lift)
        for l in parts_of(free.intersection(core), LineString)+[LineString(h.simplify(.5).coords) for h in g.interiors if h.length > 1500 and not any(Polygon(h).intersects(q.centroid) for q in HATS)]:
            c = list(l.simplify(.5).coords)
            for p, q in zip(c, c[1:]):
                if math.dist(p, q) < 90: continue
                d = (np.array(q)-p)/math.dist(p, q); md = (np.array(p)+q)/2; kick_edge(p, q, z, g.contains(Point(md[0]-d[1]*9, md[1]+d[0]*9)))
# ================================================================ handrails
RAIL_OUT = 22                                          # the rail stands this far outside the edge of the floor; its posts are bolted to the back of the edge channel (10 inside the edge) and leave the floor free
def stanchion(sock=False):
    """rail post on a side plate; local +X points away from the floor, x=0 is the edge, z=0 the floor. sock: the lift-out kind, its tube stands in a socket"""
    y = RAIL_OUT; p = [box(11.7, 130, 88, (-3.85, 0, -79), 1.5), box(8, 44, 80, (4, 0, -81))]
    if sock: p = [union(*p, tube(42.4, 34.6, 147, (y+1.2, 0, -122), n=14), tube(50, 42, 8, (y+1.2, 0, 25), n=14), box(30, 8, 80, (6.4, 0, -81)))-cyl(34.6, 400, (y+1.2, 0, -200), n=12)-cyl(9, 90, (y+1.2, -45, 0), 'y', n=8)]
    tube_ = cut(union(cyl(33.7, 1040+(121), (y+(1.2 if sock else 0), 0, -121), n=12), bs(58, (y, 0, 600)), hull(box(34, 60, 12, (y, 0, 1050)), box(24, 40, 4, (y, 0, 1028)))), cyl(27.3, 200, (y, -100, 600), 'y', n=12), cyl(43, 200, (y, -100, 1069), 'y', n=14), *([cyl(9, 90, (y+1.2, -45, 0), 'y', n=8)] if sock else []))
    if sock: return p[0], tube_
    return cut(union(*p, tube_), [cyl(16.8, 40, (-20, q*46, -83), 'x', n=12) for q in (-1, 1)])
def post(T, sock=False):
    if sock:
        a = K('post_socket', lambda: cut(stanchion(True)[0], [cyl(16.8, 40, (-20, q*46, -83), 'x', n=12) for q in (-1, 1)]), FR); s.put(a, T=T); s.put(K('lift_out_stanchion', lambda: stanchion(True)[1], RL), T=T)
        s.put(K('post_locking_pin', lambda: union(cyl(8, 64, (RAIL_OUT+1.2, -32, 0), 'y', n=10), tube(34, 26, 5, (RAIL_OUT+1.2, -44, 0), 'x', n=14).translate((-2.5, 0, 0))), 'zinc_bolt'), T=T)
    else: s.put(K('stanchion', stanchion, FR), T=T)
    for q in (-1, 1):
        B = T@mat((2.3, q*46, -83), (0, 90, 0)); s.put(K('stanchion_bolt', lambda: hexbolt(16, 42), 'zinc_bolt'), T=B); s.put(K('nut_m16', lambda: nut(16), 'zinc_bolt'), T=B@mat((0, 0, -20.1), (180, 0, 0)))
def posts():
    """rail posts at even places of every edge channel, clear of the angle cleats at its ends, and one near every end of a rail"""
    lost = 0
    for a, d, l, z, sock in POSTS:                                          # a: start of the straight piece on the floor's edge line, d its direction (floor to the left)
        f = np.array([-d[1], d[0]]); W = []
        for R_ in RUNS:
            if abs(R_['zt']-(z-31)) > 1 or R_['f']@f < .999 or abs((R_['p']-a)@f-10) > 1.5: continue
            u, v = sorted(((R_['p']-a)@d, (R_['q']-a)@d))
            if v > 60 and u < l-60: W.append((u, v))
        ok = lambda q, m=0: any(u+(141 if R_L(u, v) else 70) <= q <= v-(141 if R_L(u, v) else 70) for u, v in W) and (70 if sock else 45) <= q <= l-(70 if sock else 45) and not nbusy(*pbox(a+d*q, d, z)) and not nbusy(*fbox(a+d*q, d, z)) and not any(abs(c[2]-z) < 1 and math.dist(c[:2], a+d*q) < (c[3] if len(c) > 3 else 62) for c in GRIPS)
        P = []
        for u, v in W: n = max(1, round((v-u)/900)); P += [u+(v-u)*(k+.5)/n for k in range(n)]
        P = sorted(q for q in P if ok(q)); S = np.arange(45, l-44, 8)
        near_ = lambda c: next((q for q in sorted(S, key=lambda q: abs(q-c)) if ok(q)), None)
        for c, far in ((75 if sock else 60, lambda: not P or P[0] > 420), (l-(75 if sock else 60), lambda: not P or P[-1] < l-420)):
            if far():
                q = near_(c)
                if q is not None and all(abs(q-w) > 200 for w in P): P = sorted(P+[q])
        k = 0
        while k < len(P)-1:
            if P[k+1]-P[k] > 1400:
                q = near_((P[k]+P[k+1])/2)
                if q is not None and min(q-P[k], P[k+1]-q) > 200: P.insert(k+1, q); continue
            k += 1
        if not P: lost += 1; print('  rail without a post:', np.round(a), np.round(d, 2), round(l), z, 'channels', [tuple(np.round(w)) for w in W])
        for q in P: post(dirT((*(a+d*q), z), d), sock)
    print(len(POSTS), 'straight rails,', lost, 'without a post')
R_L = lambda u, v: v-u > 200                                                 # shorter channels have no cleats
def nbusy(lo, hi):
    """does a neighbour really stand in this box?"""
    b = bx(tuple(lo), tuple(hi)); return any(m is None or (m ^ b).volume() > 5 for m in map(NB.body, NB.hits(lo, hi)))
def pbox(p, d, z):
    c = np.array([*(p-np.array([-d[1], d[0]])*RAIL_OUT), z]); return c-[20, 20, 121.5], c+[20, 20, 1000]
def fbox(p, d, z):
    f = np.array([d[1], -d[0]]); q = [p+d*u+f*v for u in (-67, 67) for v in (-9, 45)]; return np.array([*np.min(q, 0), z-124]), np.array([*np.max(q, 0), z-34])
LUG = lambda: union(box(30, 40, 5, (-19, 0, 2.8)), box(5, 40, 44, (-6.8, 0, 22.3)))
def handrail(path, z, toe=FR, h=70, lift=()):
    """top rail, knee rail and toe board along a polyline (x, y); the platform lies to its left. Rails split at 4.8 m with sleeves, corners are bent tube; the posts come later, when the channels are known.
    lift: the places y where the rail is parted; the posts of such a rail all stand in sockets and lift out, stairheads too, for what the crane carries across"""
    P = [np.array(p, float) for p in path]
    while len(P) > 2 and np.linalg.norm(P[-1]-P[-2]) < 175: P.pop()
    while len(P) > 2 and np.linalg.norm(P[1]-P[0]) < 175: P.pop(0)
    n = len(P); D = [(b-a)/np.linalg.norm(b-a) for a, b in zip(P, P[1:])]; IN = -RAIL_OUT; C = 130; N_ = [np.array([-d[1], d[0]]) for d in D]; Q = []
    for i in range(n):
        if i == 0: Q.append(P[0]+N_[0]*IN+D[0]*30)
        elif i == n-1: Q.append(P[-1]+N_[-1]*IN-D[-1]*30)
        else: a, b = N_[i-1], N_[i]; Q.append(P[i]+(a+b)*IN/(1+a@b))
    if n > 3: C = max(92, min(C, *[np.linalg.norm(Q[k+1]-Q[k])/2-2 for k in range(1, n-2)]))
    for i in range(n-1):
        a, b, d = Q[i], Q[i+1], D[i]; c0 = C if i else 0; c1 = C if i < n-2 else 0; L = np.linalg.norm(b-a); a1 = a+d*c0; l = L-c0-c1
        if i:                                                                                                                   # bent tube before this segment
            u, v = D[i-1], d; ang = math.degrees(math.atan2(u[0]*v[1]-u[1]*v[0], u@v)); T = dirT((*Q[i], z), u); r = 90 if abs(ang) > 60 else 160
            for nm, D_, id_, zz, mt in (('top_rail', 42.4, 36, 1069, RL), ('knee_rail', 26.9, 21, 600, FR)): s.put(K(f'{nm}_bend_{ang:.0f}_{C:.0f}', lambda: sweep([(0, -C, zz), (0, 0, zz), (-C*sin(ang), C*cos(ang), zz)], D_, r, id_, n=12), mt), T=T)
        if l < 20: continue
        lift_ = [q for q in lift if not isinstance(q, tuple)]+[e for q in lift if isinstance(q, tuple) and q[0] == 'side' and abs(a1[0]-XE) < 60 for e in q[1:]]; cuts = [0]+sorted(q for y in lift_ for q in [(y-a1[1])*d[1]] if 300 < q < l-300)+[l] if abs(d[1]) > .99 else [0, l]
        for u0, u1 in zip(cuts, cuts[1:]):
            sock = any(not isinstance(y, tuple) for y in lift) or any(isinstance(y, tuple) and (y[0] == 'end' and abs(d[0]) > .99 and abs(a1[1]-y[1]) < 60 or y[0] == 'side' and abs(d[1]) > .99 and abs(a1[0]-XE) < 60 and y[1]-9 < a1[1]+d[1]*(u0+u1)/2 < y[2]+9) for y in lift); POSTS.append((a1-N_[i]*IN+d*u0, d, u1-u0, z, sock)); w = max(1, math.ceil((u1-u0)/4800)); q = (u1-u0)/w; qr = round(q)
            for k in range(w):
                T = dirT((*(a1+d*(u0+q*k)), z), d); s.put(K(f'top_rail_{qr}', lambda: tube(42.4, 36, qr-1, (0, .5, 1069), 'y', n=14), RL), T=T); s.put(K(f'knee_rail_{qr}', lambda: tube(26.9, 21, qr-1, (0, .5, 600), 'y', n=12), FR), T=T)
                if k or u0:
                    for nm, D_, zz, mt in (('rail_spigot', 35.4, 1069, 'galv'), ('knee_spigot', 20.4, 600, 'galv')): s.put(K(nm, lambda: cyl(D_, 120, (0, -60, zz), 'y', c=1, n=14 if D_ > 30 else 12), mt), T=T)
        A, B = P[i], P[i+1]                                                                                                       # toe board just inside the edge, on lugs
        for v0, v1 in free_line(A+N_[i]*7+d*8, B+N_[i]*7-d*8, z, z+h+4):
            if v1-v0 < 90: continue
            w = max(1, math.ceil((v1-v0)/2520)); tq = round((v1-v0)/w, 1)
            for k in range(w):
                if any(ingap(*(A+d*(8+v0+(k+u_)*tq)), z) for u_ in np.linspace(0, 1, 40)):
                    g_ = [u_ for u_ in np.linspace(0, 1, 400) if ingap(*(A+d*(8+v0+(k+u_)*tq)), z)]; st = [(0, g_[0]*tq), (g_[-1]*tq, tq)]
                else: st = [(0, tq)]
                for x0, x1 in st:
                    lb = round(x1-x0)
                    if lb < 90: continue
                    T = dirT((*(A+d*(8+v0+k*tq+x0)), z), d); s.put(K(f'toe_board_{lb}_{toe}', lambda: box(6, lb-2, h, (-1, lb/2, h/2+2), 1), toe, f'toe_board_{lb}'+('_yellow' if toe == RL else '')), T=T)
                    for y in (130, lb-130) if lb > 360 else (lb/2,): s.put(K('toe_board_lug', LUG, FR), T=T@mat((0, y, 0))); s.put(K('toe_board_bolt', lambda: hexbolt(8, 14, False), 'zinc_bolt'), T=T@mat((2.2, y, 28), (0, 90, 0)))
    if n > 2:                                                                                                                 # a stub beside a corner is part of the bend: the cap sits on the bend's end
        if np.linalg.norm(Q[1]-Q[0])-C < 20: Q[0] = Q[1]-D[0]*C
        if np.linalg.norm(Q[-1]-Q[-2])-C < 20: Q[-1] = Q[-2]+D[-1]*C
    for p, d in ((Q[0], -D[0]), (Q[-1], D[-1])):
        for nm, D_, zz, mt in (('top_rail_cap', 42.4, 1069, RL), ('knee_rail_cap', 26.9, 600, FR)): s.put(K(nm, lambda: union(cyl(D_, 6, (0, .3, zz), 'y', n=14), bs(D_*.96, (0, 5, zz))) ^ box(99, 99, 99, (0, 49.8, zz)), mt), T=dirT((*(p-d*.5), z), d))
def chainof(L):
    """safety chain across an opening, hanging a little, a hook at each end round the rail"""
    n = int(L*1.02/27); a = [sweep([(0, -28, 24), (0, -4, 24), (0, 6, 0), (0, -4, -6)], 6, 8, n=8), sweep([(0, L+28, 24), (0, L+4, 24), (0, L-6, 0), (0, L+4, -6)], 6, 8, n=8)]
    for i in range(n): u = (i+.5)/n; a.append(tube(24, 13, 6, (0, 0, -3), n=10).scale((1, 1.55, 1)).rotate((0, 90*(i % 2), 0)).rotate((math.degrees(math.atan(-.4*(1-2*u))), 0, 0)).translate((0, L*u, -.4*L*u*(1-u))))
    return union(a)
# ================================================================ steel under the floor
def usec(h, b, t=7): return [(0, 0), (b, 0), (b, t), (t, t), (t, h-t), (b, h-t), (b, h), (0, h)]
def runner(p, q, zt, h=100, b=50, flip=False, cleat=True):
    """edge channel from p to q (x, y) with its top at zt, its back to the right of travel (flip: left); angle cleats with bolts at both ends"""
    p, q = np.array(p, float), np.array(q, float); p, q = (q, p) if flip else (p, q); L = np.linalg.norm(q-p); d = (q-p)/L; f = np.array([-d[1], d[0]])
    strip = Polygon([p, q, q+f*b, p+f*b]); near_ = unary_union([w['g'].buffer(1.5) for w in RUNS if abs(w['zt']-zt) < 1 and w['g'].intersects(strip)]) if RUNS else Polygon()
    if not near_.is_empty and strip.intersection(near_).area > 30:                                                # stop short of a channel that lies there already
        u = [q_ for q_ in np.arange(0, L+.1, 2.) if near_.intersection(LineString([p+d*q_, p+d*q_+f*b])).length < .5]; run_ = []; 
        for w in u:
            if run_ and w-run_[-1][1] < 2.5: run_[-1][1] = w
            else: run_.append([w, w])
        if not run_: return
        a_, b_ = max(run_, key=lambda w: w[1]-w[0])
        if b_-a_ < 80: return
        p, q = p+d*a_, p+d*b_
    L = round(np.linalg.norm(q-p)); T = dirT((*p, zt-h), q-p); RUNS.append(dict(p=p, q=p+d*L, f=f, zt=zt, b=b, g=Polygon([p, q, q+f*b, p+f*b])))
    s.put(K(f'runner_{h:.0f}_{L}', lambda: xz([(-x, z_) for x, z_ in usec(h, b)], .5, L-.5), FR), T=T)
    if cleat and L > 200:
        rb = K('runner_bolt', lambda: union(hexbolt(12, 22), nut(12).rotate((180, 0, 0)).translate((0, 0, -16))), 'zinc_bolt')
        for y in (40, L-40):
            s.put(K('runner_cleat', lambda: cut(union(box(9, 60, 60, (0, 0, 30)), box(50, 60, 8, (-24, 0, 4))), cyl(13, 40, (-20, 0, 38), 'x', n=8)), FR), T=T@mat((-11.8, y, 7.3))); s.put(rb, T=T@mat((.3, y, 45.5), (0, 90, 0))); s.put(rb, T=T@mat((-38, y, 15.6)))
def edge_channels(region, zt, openings=(), core=()):
    """channels under every outer edge that has none yet, 10 inside it"""
    core = unary_union(list(core)) if core else Polygon()
    for g in polys(region):
        ex = list(g.exterior.simplify(.5).coords); ex = ex if _ccw(ex[:-1]) else ex[::-1]
        for a, b in zip(ex, ex[1:]):
            a, b = np.array(a), np.array(b); L = np.linalg.norm(b-a)
            if L < 100: continue
            d = (b-a)/L; f = np.array([-d[1], d[0]]); l = LineString([a, b]).difference(core)
            for w in RUNS:
                if abs(w['zt']-zt) < 1 and w['f']@f > .999 and abs((w['p']-a)@f-10) < 1.5: l = l.difference(LineString([w['p']-f*10-d*1, w['q']-f*10+d*1]).buffer(1.))
            for u in parts_of(l, LineString):
                if u.length > 110: runner(np.array(u.coords[0])+f*10, np.array(u.coords[-1])+f*10, zt)
def runners(x, zt, ys, h=100, flip=False):
    for a, b in zip(ys, ys[1:]): runner((x, a), (x, b), zt, h, flip=flip)
def tapped(T, d, deep, owner, th=18.3):
    """the neighbour's metal needs a tapped hole here: T is the bolt's matrix (Z out of the metal), its face is worked out by the owner"""
    p, n = T[:3, 3], T[:3, 2]; s.port(f'tapped_m{d}', p-n*th, n if owner != 'air' else -n, owner, d, f'tapped hole M{d}, {deep} deep, for a platform bolt')
def owner_at(x, z, y=0):
    if z < 4770: return 'frame'
    return 'air' if x > 2000 else 'block'
def cant(at, yaw, L, h=160, b=90, haunch=(500, 220), slope=0, holes=(), n=3, d=20, top=35, notch=(), skip=(), eye=None, ribs=(0,)*12):
    """welded cantilever bracket: X outward from the wall, top at Z=0. ribs: how far each stiffener stands aside, clear of a bolt in the flange. slope: degrees by which the wall leans out going down. Wall plate with 2n bolts, web stiffeners, haunch"""
    T = mat(at, (0, 0, yaw)); H = h+haunch[1]; t = tan(slope); PW = 190
    def mk():
        x0 = haunch[0]+40; web = xz(poly([(0, 0), (L, 0), (L, -h), (x0, -h), (40, -H), (0, -H)], [circ(x, z_, D) for x, z_, D in holes]), -4, 4)
        fl_ = [box(L, b, 10, (L/2, 0, -5), 1), box(L-x0+4, b, 10, ((L+x0)/2, 0, -h+5), 1), hull(box(10, b, 10, (25, 0, -H+5)), box(10, b, 10, (x0, 0, -h+5)))]+[box(8, b-4, h-12, (x, 0, -h/2)) for x in np.arange(x0, L-60, 620)+np.array(ribs)[:len(np.arange(x0, L-60, 620))]]+[box(10, b, h, (L-5, 0, -h/2), 1)]
        body = union([web]+fl_+[tube(D+16, D, 40, (x, -20, z_), 'y') for x, z_, D in holes]); w = [box(9, 9, H-60, (20, q*6, -H/2-20)) for q in (-1, 1)]; pl = box(18, PW, H+top+35, (9, 0, (top-H-35)/2), 1.5); R = lambda q: q.rotate((0, -slope, 0))
        g = cut(union(body-R(box(3000, 900, 6000, (-1500, 0, 0))), R(union(pl, *w))), *[bx(a, b_) for a, b_ in notch]); return union(g-cyl(128, 900, (eye, 0, -600)), tube(144, 128, 336, (eye, 0, -336))) if eye else g
    key = f'cant{L:.0f}_{h}_{haunch}_{slope:.1f}_{holes}_{top}_{notch}_{eye}_{ribs}'; s.put(K(key, mk, FR, f'gallery_bracket_{sum(k.startswith("gallery_bracket") for k in s.P)+1}'), T=T); R = T@mat(rot=(0, -slope, 0))
    for i in range(n):
        for q in (-1, 1): (i, q) in skip or (s.put(K(f'wall_bolt_m{d}', lambda: hexbolt(d, 40), 'zinc_bolt'), T=(B_ := R@mat((18.3, q*(PW/2-26), top-23-(H+top-13)*i/(n-1)), (0, 90, 0)))), tapped(B_, d, 24, owner_at(*at[::2])))
def cant2(at, yaw, L, cl=75, h=118, b=90):
    """bracket on the foot of the cylinder block: it must stay above the joint to the columns, so its plate stands up instead of down; two M20 (block's pad), the strut carries the rest"""
    T = mat(at, (0, 0, yaw))
    def mk():
        web = xz([(0, -82), (cl, -82), (cl+60, -h), (L, -h), (L, 0), (182, 0), (60, 106), (0, 106)], -4, 4); return union(web, box(L-178, b, 10, ((L+178)/2, 0, -5), 1), box(L-cl-60, b, 10, ((L+cl+60)/2, 0, -h+5), 1), hull(box(10, b, 10, (182, 0, -5)), box(10, b, 10, (62, 0, 100))), hull(box(8, b, 8, (14, 0, -78)), box(8, b, 8, (cl, 0, -78))), hull(box(8, b, 8, (cl, 0, -78)), box(8, b, 8, (cl+62, 0, -h+5))), *[box(8, b-4, h-12, (x, 0, -h/2)) for x in np.arange(400, L-60, 620)], box(10, b, h, (L-5, 0, -h/2), 1), box(18, 190, 194, (9, 0, 14), 1.5), *[box(9, 9, 170, (20, q*6, 14)) for q in (-1, 1)])
    s.put(K(f'cant2_{L:.0f}_{cl}', mk, FR, f'gallery_foot_bracket_{sum(k.startswith("gallery_foot_bracket") for k in s.P)+1}'), T=T)
    for q in (-1, 1): s.put(K('wall_bolt_m20', lambda: hexbolt(20, 40), 'zinc_bolt'), T=T@mat((18.3, q*69, 12), (0, 90, 0)))
def strut(w, wn, q, h=80, head_wide=False):
    """diagonal channel strut in an XZ plane from the wall point w (outward normal wn) to the underside q of a beam; eyes 90 off both, eye plates bolted to welded feet"""
    w, wn, q = np.array(w, float), np.array(wn, float)/np.linalg.norm(wn), np.array(q, float); p = w+wn*90.4; e = q-np.array([0, 0, 90.4]); d = e-p; L = np.linalg.norm(d); T = aim(p-d/L*60, d); r = round(L+120)
    s.put(K(f'strut_{r}'+(f'_{h}' if h != 80 else ''), lambda: union(box(46, h, r-200, (0, 0, r/2))-box(46, h-12, r, (6, 0, r/2)), *(lambda e: [e, e.mirror((0, 0, 1)).translate((0, 0, r))])(hull(box(10, h-10, 165, (-12, 0, 117.5), 1), box(10, max(h-70, 40), 200, (-12, 0, 100), 1))))-cyl(21, 60, (-40, 0, 60), 'x', n=12)-cyl(21, 60, (-40, 0, r-60), 'x', n=12), FR), T=T)
    for z_, n_ in ((60, wn), (r-60, np.array([0, 0, -1.]))):
        s.put(K('strut_bolt', lambda: union(hexbolt(20, 26), nut(20).rotate((180, 0, 0)).translate((0, 0, -18))), 'zinc_bolt'), T=T@mat((-17.2, 0, z_), (0, -90, 0)))
        c = (T@np.array([0, 0, z_, 1]))[:3]; F = np.eye(4); F[:3, 2] = n_; F[:3, 0] = T[:3, 0]; F[:3, 1] = np.cross(n_, T[:3, 0]); F[:3, 3] = c-n_*90
        if head_wide and n_ is not wn:                                                       # under an edge girder the foot lies along the girder and takes both its lengths
            s.put(K('strut_head', lambda: union(yz(poly([(-46, 8), (46, 8), (34, 118), (-34, 118)]), -6, 6), box(190, 96, 14, (0, 0, 7), 2), *[box(9, 80, 9, (k*7, 0, 16)) for k in (-1, 1)])-cyl(21, 60, (-30, 0, 90), 'x', n=12), FR), T=F)
            for k in (-1, 1):
                for m in (-1, 1): s.put(K('strut_foot_bolt', lambda: hexbolt(16, 34), 'zinc_bolt'), T=F@mat((m*72, k*27, 14.2)))
            continue
        s.put(K('strut_foot', lambda: union(yz(poly([(-70, 8), (70, 8), (34, 118), (-34, 118)]), -6, 6), box(104, 190, 14, (0, 0, 7), 2), *[box(9, 130, 9, (k*7, 0, 16)) for k in (-1, 1)])-cyl(21, 60, (-30, 0, 90), 'x', n=12), FR), T=F)
        for k in (-1, 1):
            for m in (-1, 1): s.put(K('strut_foot_bolt', lambda: hexbolt(16, 34), 'zinc_bolt'), T=(B_ := F@mat((k*33, m*76, 14.2)))); n_ is wn and tapped(B_, 16, 24, owner_at(w[0], w[2]), 14.6)
def leg(at, ztop, w=90, on=None):
    """square post from at to the underside ztop of a beam. on: None = it stands on the floor plates; 'x' or 'y' = on the top flange, 90 wide, of a beam that runs that way"""
    r = round(ztop-at[2]-.4, 1); g = [xz([(w/2-1, 13), (w/2+48, 13), (w/2+48, 26), (w/2-1, 120)], -4, 4).rotate((0, 0, a)) for a in ((0, 90, 180, 270) if not on else (0, 180))]
    base = box(w+130, w+130, 14, (0, 0, 7), 1.5) if not on else box(w+130, 90, 14, (0, 0, 7), 1.5)
    s.put(K(f'post_{w}_{r}_{bool(on)}', lambda: union(box(w, min(w, 88), r-8, (0, 0, r/2), 5), base, box(w+40, 88, 12, (0, 0, r-6), 1), *g), FR, f'post_{w}_{r:.0f}'+('_beam' if on else '')), at=(*at[:2], at[2]+.2), rot=(0, 0, 90 if on == 'y' else 0))
    T = mat((*at[:2], at[2]+14.4), (0, 0, 90 if on == 'y' else 0))
    for x in (-1, 1):
        for y in (-1, 1): s.put(K('post_bolt_beam', lambda: hexbolt(16, 40), 'zinc_bolt') if on else K('post_bolt', lambda: hexbolt(20, 42), 'zinc_bolt'), T=T@(mat((x*(w/2+48), y*27, 0)) if on else mat((x*(w/2+46), y*(w/2+46), 0)))); on or s.put(K('nut_m20', lambda: nut(20), 'zinc_bolt'), T=T@mat((x*(w/2+46), y*(w/2+46), -22.7), (180, 0, 0)))          # through the floor plate, nut under it
# ================================================================ stairs and ladders
def whole_(b): return union(*[q for q in b.decompose() if q.volume() > 2000])          # without the crumbs that a cut leaves
def bead(pts, d): return union(*[hull(bs(d, a), bs(d, b)) for a, b in zip(pts, pts[1:])])
def stair(x, y, z0, z1, sg=1, W=700, deg=60, ext=(240, 240), turn=None):
    """flight between X=x and x+W from (y, z0) climbing along sg*Y; returns the Y where it arrives. turn: the flight starts at the corner (x, y) and is turned by so many degrees instead"""
    H = z1-z0; t = tan(deg); run = H/t; n = round(H/235); rise = H/n; go = run/n; k = f'{H:.0f}'; T0 = mat((x if sg > 0 else x+W, y, z0), (0, 0, 0 if sg > 0 else 180)) if turn is None else mat((x, y, z0), (0, 0, turn)); u = np.array([0, cos(deg), sin(deg)])
    def stringer():
        w = yz([(-60, 0), (190, 0), (run-4, (run-194)*t), (run-4, H-38), (H/t-84, H-38)], 0, 8)+yz([(run-40, H-228), (run-1, H-228), (run-1, H-38), (run-40, H-38)], 0, 8)
        return union(w, hull(box(46, 10, 10, (23, -53, 5)), box(46, 10, 10, (23, run-78, H-43))), hull(box(46, 10, 10, (23, 184, 5)), box(46, 10, 10, (23, run-9, (run-195)*t+4))), box(110, 270, 12, (55, 65, 6), 1.5), box(110, 13.4, 190, (55, run+3, H-133), 1.5))
    for q in (0, 1): s.put(K(f'stair_stringer_{k}_{"ab"[q]}', (lambda: stringer().mirror((1, 0, 0))) if q else stringer, FR), T=T0@mat((q*W, 0, 0)))
    lips = lambda: union(*[hull(*[box(60, 16, 14, (q*(W/2-23), y_+z_/t, z_)) for z_ in (-120, 80)]) for q in (-1, 1) for y_ in (-65.9-45, 171.1-45)])                    # the flanges of the stringers, which the ends of a tread go between
    tr = K(f'stair_tread_{W}', lambda: whole_(union(*[box(W-18, 4, 28, (0, -100+29*j, -14)) for j in range(1, 7)], *[box(6, 206, 6, (q, 0, -4)) for q in np.linspace(-W/2+60, W/2-60, 7)], *[box(6, 230, 60, (q*(W/2-11.4), 0, -30), 1) for q in (-1, 1)], box(W-24, 26, 5, (0, -103, -1.5)), box(W-24, 5, 32, (0, -114, -16)), box(W-24, 5, 30, (0, 104, -15)), *[box(W-30, 3, 3, (0, -110+7*j, 2)) for j in range(3)])-lips()), GR)
    tb = K('stair_tread_bolt', lambda: union(hexbolt(12, 24), nut(12).rotate((180, 0, 0)).translate((0, 0, -20))), 'zinc_bolt')
    for i in range(1, n):
        c = T0@mat((W/2, go*i+10+45, rise*i)); s.put(tr, T=c)
        for q in (-1, 1):
            for yy in (-62, 62): s.put(tb, T=c@mat((q*(W/2-14.8), yy-(8 if yy > 0 else 0), -38), (0, -90*q, 0)))
    for q in (0, 1):
        for yy in (-35, 165):
            p = (T0@np.array([74 if not q else W-74, yy, 0, 1]))[:3]
            if z0 == ZR: s.put(K('stair_foot_bolt', lambda: hexbolt(16, 38), 'zinc_bolt'), at=(p[0], p[1], z0+12.3)); s.put(K('nut_m16', lambda: nut(16), 'zinc_bolt'), at=(p[0], p[1], z0-8.3), rot=(180, 0, 0))
            else: deckbolt(p[0], p[1], z0, 12, 16)
        for zz in (-166, -100):
            B = T0@mat(((78 if not q else W-78), run-4, H+zz+20), (90, 0, 0)); s.put(K('stair_head_bolt', lambda: hexbolt(16, 40), 'zinc_bolt'), T=B); s.put(K('nut_m16', lambda: nut(16), 'zinc_bolt'), T=B@mat((0, 0, -21.1), (180, 0, 0)))
    stand_ = {}
    def beside_treads(y_, z_, o):
        """a post slides along the flight, at most 90, until the nuts of its two bolts miss the ends of the treads and its foot plate the bolts of the treads"""
        def fits(y, z):
            for a, b in ((-24, -92), (24, -92)):
                if y+a > run-17 and H-241 < z+b < H-25 or z+b < 25: return False                              # head plate and foot plate of the stringer
            for j in range(1, n):
                yc, zc = go*j+55, rise*j
                if any(abs(y+a-yc) < 128 and -73 < z+b-zc < 13 for a, b in ((-24, -92), (24, -92))): return False
                for c_ in (-62, 54):                                                                         # nuts of the tread's bolts against foot plate and tube of the post
                    dy, dz = abs(yc+c_-y), zc-38-z
                    if dy < 49 and -129 < dz < 49 or dy < 30 and dz > -95: return False
            return all(abs(y-w) > 76 for u_, w in stand_.items() if u_ != y_)
        v = next((v for v in sorted(range(-90, 91, 3), key=abs) if fits(y_+o+v, z_+(o+v-40)*t)), None)
        if v is None: print('  a stair post stays beside a tread', k)
        stand_[y_] = y_+o+(v or 0); return o+(v or 0)
    m = max(1 if run < 520 else 2, math.ceil(run/760))                                                                      # posts on the outer face of the stringers, top rail about 1000 above the nosings
    for q in (0, 1):
        X = -26 if not q else W+26
        for i in range(m+1):
            f = .06+.86*i/m; f = max(f, 122/H) if z0 != ZR else f; o_ = beside_treads(run*f, H*f, min(40, run*(1-f)-28)); T = T0@mat((X, run*f+o_, H*f+(o_-40)*t)); s.put(K(f'stair_post_{"ab"[q]}', lambda: cut(union(cyl(33.7, 1046, (0, 0, -76), n=12), bs(56, (0, 0, 470)), box(12, 70, 150, (17 if not q else -17, 0, -40), 1)), [cyl(28.2, 200, tuple(np.array([0, 0, 470])-u*100), tuple(u), n=12), cyl(43.4, 200, tuple(np.array([0, 0, 985])-u*100), tuple(u), n=14)]), FR), T=T)
            for e_ in (-24, 24): s.put(K('stair_post_bolt', lambda: hexbolt(12, 26), 'zinc_bolt'), T=T@mat((11 if not q else -11, e_, -92), (0, -90 if not q else 90, 0)))
        e = ext[q]; s.put(K(f'stair_rail_{k}_{e}', lambda: sweep([(0, -90, 760), (0, -40, 985-80*t), (0, run-20, H+985-60*t), (0, run+110, H+1069), (0, run+e, H+1069)] if e > 150 else [(0, -90, 760), (0, -40, 985-80*t), (0, run+e, H+985+(e-40)*t)], 42.4, 90, n=12), RL), T=T0@mat((X, 0, 0)))
        s.put(K(f'stair_knee_rail_{k}', lambda: sweep([(0, 0, 470-40*t), (0, run-30, H+470-70*t)], 26.9, 0, n=10), FR), T=T0@mat((X, 0, 0)))
    return y+sg*run
def ladder(at, yaw, H, up=1090, foot=True):
    """vertical ladder standing at `at` (middle of its foot), climbed from local -Y; stringers 65 x 10, rungs at 300, hoops from 2250 up; H = height of the platform it serves"""
    T = mat(at, (0, 0, yaw)); r = round(H+up); lb = K('ladder_bolt', lambda: hexbolt(16, 30), 'zinc_bolt')
    for x in (-1, 1): s.put(K(f'ladder_stringer_{r}_{x}', lambda: union(box(10, 65, r, (0, 0, r/2), 2), box(70, 90, 12, (0, 0, 6), 1), box(12, 95, 60, (0, 50, H-81), 1), box(74, 8, 60, (0, 95.4, H-81), 1)), FR), T=T@mat((x*215, 0, 0))); p_ = (T@np.array([x*232, 26 if False else 0, 0, 1]))[:3]; foot and deckbolt(p_[0]+x*0, p_[1]+next((q for q in (-28, 28) if not any(abs(R_['zt']-at[2]+31) < 1 and LineString([R_['p'], R_['q']]).distance(Point(*snap(p_[0], p_[1]+q, at[2], 8))) < 24 for R_ in RUNS)), -28), at[2], 12, 16); B_ = T@mat((x*(215+24), 91.2, H-81), (90, 0, 0)); s.put(lb, T=B_); s.put(K('nut_m16', lambda: nut(16), 'zinc_bolt'), T=B_@mat((0, 0, -15.5), (180, 0, 0)))
    for i in range(int((r-300)//300)+1): s.put(K('ladder_rung', lambda: union(cyl(22, 420, (-210, 0, 0), 'x', n=8), *[cyl(27, 6, (x-3, 0, 0), 'x', n=8) for x in (-206, 206)]), 'steel'), T=T@mat((0, 0, 280+300*i)))
    zs = np.arange(2250, H-150, 460)
    for z_ in zs: s.put(K('ladder_hoop', lambda: sweep([(-223, 0, 0), (-330, -200, 0), (-330, -480, 0), (0, -700, 0), (330, -480, 0), (330, -200, 0), (223, 0, 0)], 1, 190, shape=[(-3, -22), (3, -22), (3, 22), (-3, 22)]), FR), T=T@mat((0, 0, z_)))
    if len(zs) > 1:
        l = zs[-1]-zs[0]+60
        for x, y, a in ((-324, -340, 90), (324, -340, 90), (0, -655, 0)): s.put(K(f'ladder_hoop_strap_{l:.0f}', lambda: box(30, 5, l, (0, 0, l/2)), FR), T=T@mat((x, y, zs[0]-30), (0, 0, a)))
# ================================================================ lamps
OWN = {}
def busy(boxes):
    """does anything, mine or the neighbours', really stand in one of these boxes (lo, hi)?"""
    if not OWN: OWN['lo'], OWN['hi'] = own_boxes(('grating', 'chequer')); OWN['i'] = [q for q in s.I if not q[0].startswith(('grating', 'chequer'))]; OWN['m'] = {}
    for lo, hi in boxes:
        lo, hi = np.array(lo, float), np.array(hi, float); b = bx(tuple(lo), tuple(hi))
        for i in NB.hits(lo, hi):
            m = NB.body(i)
            if m is None or (m ^ b).volume() > 5: return True
        for i in np.where((OWN['lo'] < hi).all(1) & (OWN['hi'] > lo).all(1))[0]:
            n, T, _ = OWN['i'][i]
            if n not in OWN['m']: OWN['m'][n] = solid(*s.P[n][:2])
            if (OWN['m'][n].transform(T[:3]) ^ b).volume() > 5: return True
    return False
def edge_lamp(xb, y, zt, s_, w=1.0):
    """lamp beside the edge channel whose back is at xb: s_ is the side on which its flanges and the lamp lie; a short lead comes down from the conduit in the channel. It goes to the nearest free place along the channel, and is left out where there is none"""
    X = lambda a, b: sorted((xb+s_*a, xb+s_*b))
    def free(v, m, D):
        for a, b in ((v-425, v-375), (v+375, v+425), (v-765, v-725)):
            if not any(abs(R_['p'][0]-xb) < 1 and abs(R_['q'][0]-xb) < 1 and abs(R_['zt']-zt) < 1 and min(R_['p'][1], R_['q'][1])+72 < a and b < max(R_['p'][1], R_['q'][1])-72 for R_ in RUNS): return False
        a, b = X(m-102, m+102); c, d = X(4, m+40); e, f = X(m-38, m+38); g, h = X(4, 52); w = [((a, v-790, zt-255-D), (b, v+655, zt-143-D)), ((e, v-785, zt-146-D), (f, v-705, zt-101-D)), ((e, v-755, zt-101-D), (f, v-735, zt-101))]
        for q in (-400, 400): w += [((c, v+q-24, zt-146-D), (d, v+q+24, zt-101-D)), ((g, v+q-24, zt-101-D), (h, v+q+24, zt-101))][:2 if D else 1]
        return not busy(w)
    y0, best = y, next(((y+q, m, D) for m, D in ((140, 0), (88, 0), (140, 130), (88, 130)) for q in sorted(range(-840, 841, 60), key=abs) if free(y+q, m, D)), None)
    if best is None: print('  no free place for a lamp', xb, round(y0), zt); return
    y, m, D = best; x = xb+s_*m; lamp(x, y, zt-100.4, arm=-s_*(m-28), w=w, drop=D); u_ = m-48.5
    s.put(K(f'lamp_lead_{s_}_{m}_{D}', lambda: sweep([(0, 0, 0), (0, 0, 71.4+D), (-s_*u_, 0, 71.4+D)], 14, 30, n=8), 'cable_black'), at=(x, y-745, zt-97.9-D)); s.put(K('conduit_tee', lambda: union(cyl(36, 60, (0, -30, 0), 'y', n=14), box(36, 40, 38, c=3))-cyl(26.6, 80, (0, -40, 0), 'y', n=10), 'cast_paint'), at=(xb+s_*29.5, y-745, zt-26.5)); GRIPS.append((xb-s_*10, y-745, round(zt+31), 95))
def lamp(x, y, zr, along='y', arm=0, w=1.0, side=1, drop=0):
    """tube lamp 1250 long, level, long side along the walkway, bolted under the flange of a runner whose underside is at zr by two short channels; conduit into its end. arm: how far the lamp stands off the runner in X"""
    for q in (-400, 400) if drop else (): s.put(K(f'lamp_drop_rod_{drop}'+('' if arm else '_beside'), lambda e=0 if arm else 24: union(cyl(20, drop-.2, (e, 0, 0)), box(60+e, 40, 6, (e/2, 0, 3)), box(60+e, 40, 6, (e/2, 0, drop-3.2))), 'galv'), at=(x+(q if along == 'x' else arm), y+(q if along == 'y' else 0), zr-drop+.1))
    zr -= drop; T = mat((x, y, zr-104))@mat(rot=(180, 0, 0 if along == 'y' else 90))
    s.put(K('lamp_housing', lambda: cut(hull(box(120, 1250, 16, (0, 0, -52)), box(190, 1250, 20, (0, 0, -8))), box(170, 1226, 40, (0, 0, 14)), hull(box(110, 1226, 6, (0, 0, -42)), box(170, 1226, 6, (0, 0, -8)))), 'galv'), T=T)
    for q in (-42, 42): s.put(K('lamp_tube', lambda: cyl(26, 1224, (0, -612, -14), 'y'), 'lamp_glow'), T=T@mat((q, 0, 0)))
    for q in (-1, 1): s.put(K('lamp_end_cap', lambda: box(200, 26, 66, (0, 0, -27), 5), 'plastic_black'), T=T@mat((0, q*638.5, 0)))
    s.put(K('lamp_guard', lambda: union(*[sweep([(-97, y, -14), (-97, y, 6), (-60, y, 34), (60, y, 34), (97, y, 6), (97, y, -14)], 4, 14, n=6) for y in np.linspace(-590, 590, 9)], *[cyl(4, 1200, (x, -600, z_), 'y', n=6) for x, z_ in ((-62, 33), (-20, 34), (20, 34), (62, 33), (-97, -10), (97, -10))]), 'zinc_bolt'), T=T)
    a = 90+abs(arm); sg = -1 if arm < 0 else 1
    for q in (-1, 1):
        A_ = T@mat((0, q*400, -103.4))@mat(rot=(180, 0, 0)); s.put(K(f'lamp_channel_{a}', lambda: cut(union(box(a, 41, 3, (a/2-45, 0, -1.5)), *[box(a, 3, 41, (a/2-45, k*19, -20.5)) for k in (-1, 1)], *[box(a, 11, 3, (a/2-45, k*15, -41.3)) for k in (-1, 1)]), cyl(13, 90, (0, 0, -60), n=8), cyl(13, 90, (a-90, 0, -60), n=8)) , 'galv'), T=A_@mat(rot=(0, 0, 180 if arm < 0 else 0)))
        if arm and not drop: B = A_@mat((sg*(a-90), 0, -3.2), (180, 0, 0)); s.put(K('lamp_hanger_bolt', lambda: hexbolt(12, 23), 'zinc_bolt'), T=B); s.put(K('nut_m12', lambda: nut(12), 'zinc_bolt'), T=B@mat((0, 0, -11.2), (180, 0, 0)))
        s.put(K('lamp_bolt', lambda: hexbolt(10, 60, False), 'zinc_bolt'), T=T@mat((0, q*400, -108.6), (180, 0, 0))); s.put(K('nut_m10', lambda: nut(10), 'zinc_bolt'), T=T@mat((0, q*400, -44.8)))
    s.put(K('lamp_gland', lambda: union(cyl(26, 34, n=10), M.extrude(hexagon(32), 12)), 'plastic_black'), T=T@mat((0, 651.8, -30), (-90, 0, 0)))
    s.put(K('lamp_conduit_drop', lambda: sweep([(0, 686.2, -30), (0, 745, -30), (0, 745, -63.4)], 20, 24, n=10), 'galv'), T=T); s.put(K('lamp_conduit_box', lambda: union(box(70, 70, 37, (0, 0, 21), 3), cyl(30, 6, (0, 0, -3), c=1)), 'cast_paint'), T=T@mat((0, 745, -103.4)))
    LIGHTS.append(dict(at=[float(q) for q in (x, y, zr-104-44)], to=[0., 0., -1.], y=[0., 1., 0.] if along == 'y' else [1., 0., 0.], size=[170, 1200], w=w))
def lampmast(at, yaw, H=2300, reach=800, w=1.2):
    """a mast bolted to the back of the edge channel like the rail posts, 80 outside the edge; its arm carries a cross channel with a level lamp, long side along Y. at: the edge, yaw: turns local +X to the inside"""
    GRIPS.append((at[0], at[1], round(at[2]), 190)); T = mat(at, (0, 0, yaw)); s.put(K(f'lamp_mast_{H}_{reach}', lambda: union(sweep([(-80, 0, -128), (-80, 0, H), (reach, 0, H+120)], 48, 260, 40, n=12), box(11.7, 230, 92, (3.85, 0, -81), 1.5), box(80, 10, 80, (-40, 0, -81)), box(60, 950, 40, (reach, 0, H+92), 2)), FR), T=T)
    for y in (-1, 1): B = T@mat((-2.3, y*85, -83), (0, -90, 0)); s.put('stanchion_bolt', T=B) if 'stanchion_bolt' in s.auto else s.put(K('stanchion_bolt', lambda: hexbolt(16, 42), 'zinc_bolt'), T=B); s.put(K('nut_m16', lambda: nut(16), 'zinc_bolt'), T=B@mat((0, 0, -20.1), (180, 0, 0)))
    p = T@np.array([reach, 0, H+71.7, 1]); lamp(p[0], p[1], p[2], w=w); s.put(K(f'lamp_mast_cable_{H}', lambda: sweep([(-48.6, 0, -34), (-48.6, 0, H-330), (40, 0, H-60), (reach-140, 0, H+50)], 12, 80, n=8), 'cable_black'), T=T)
    for q in (420, 900, 1400, 1900): s.put(K('mast_cable_tie', lambda: box(76, 62, 14, (10, 0, 0), 3)-cyl(48.6, 30, (0, 0, -15), n=12)-cyl(12.4, 30, (31.4, 0, -15), n=8), 'plastic_black'), T=T@mat((-80, 0, q)))
# ================================================================ things people need, and leave, on the galleries
def hexpts(af): return np.array([(af/math.sqrt(3)*cos(60*i), af/math.sqrt(3)*sin(60*i)) for i in range(6)])
def spanner(L, af):
    """combination spanner of forged steel standing along +Z, open jaw up, ring at Z = af"""
    t = max(6, .03*L); j = CS.circle(af*1.05, 20).translate((0, L-af))-CS([hexpts(af)]).translate((0, L-af*.8))-CS.square((af*1.02, af*2.2), True).translate((0, L+af*.5)); r = CS.circle(af*.95, 20).translate((0, af))-CS([hexpts(af)]).translate((0, af)); return M.extrude(j+r+CS.square((af*.62, L-af*3.2), True).translate((0, L/2-af*.05)), t).rotate((90, 0, 0)).translate((0, t/2, 0))
SPAN = ((520, 65), (470, 60), (420, 55), (380, 50), (340, 46), (300, 41), (270, 36), (240, 32), (210, 30), (190, 27))
def spn(i): L, af = SPAN[i]; return K(f'spanner_{af}', lambda: spanner(L, af), 'forged')
def toolrack(T):
    """board with ten spanners on pegs, hung over the top rail; T: on the rail's axis, local X along it, -Y towards the walkway"""
    grip(T, -530); grip(T, 530); T = T@mat((0, -42, 40)); W_ = [af*2.1+9 for _, af in SPAN]; X_ = [-sum(W_)/2+sum(W_[:i])+w/2 for i, w in enumerate(W_)]
    s.put(K('tool_board', lambda: cut(box(1100, 6, 620, (0, 0, 640), 1), [cyl(9.2, 30, (x, -15, 905), 'y', n=10) for x in X_]), FR), T=T)
    for x in (-530, 530): s.put(K('tool_board_hook', lambda: sweep([(0, 6.2, 700), (0, 6.2, 1053.6), (0, 67, 1053.6), (0, 67, 1010)], 1, 12, shape=[(-3, -15), (3, -15), (3, 15), (-3, 15)]), FR), T=T@mat((x, 0, 0)))
    for i, (L, af) in enumerate(SPAN): s.put(spn(i), T=T@mat((X_[i], -16, 905-af*.5+4.8), (180, 0, 0))@mat((0, 0, -af))); s.put(K('spanner_peg', lambda: union(cyl(9, 46, (0, -43, 0), 'y', n=10), cyl(15, 4, (0, -45, 0), 'y', n=10)), 'steel'), T=T@mat((X_[i], 0, 905)))
def extinguisher(T):
    """9 kg powder extinguisher in a bracket clamped to the knee rail; T: on the rail's axis, local -Y towards the walkway"""
    grip(T, -40); grip(T, 40); T = T@mat((0, -31, 0)); s.put(K('extinguisher_bracket', lambda: union(box(120, 6, 560, (0, -3, 330), 1), box(190, 190, 6, (0, -98, 60), 1), tube(184, 173.4, 26, (0, -98, 380), n=28), tube(184, 173.4, 26, (0, -98, 170), n=28), *[box(24, 34, 8, (x, 14, 600)) for x in (-40, 40)], *[tube(39, 27.4, 24, (x-12, 31, 600), 'x', n=14) for x in (-40, 40)])-union(*[cyl(27.4, 40, (x-20, 31, 600), 'x', n=14) for x in (-40, 40)]), 'plastic_black'), T=T); B = T@mat((0, -98, 63.3))
    s.put(K('extinguisher_body', lambda: lathe([(0, 0), (78, 0), (86, 10), (86, 420), (70, 470), (30, 498), (22, 504), (22, 520), (0, 520)], 28), 'paint_red'), T=B); s.put(K('extinguisher_valve', lambda: union(cyl(40, 60, (0, 0, 520.3), n=12), box(26, 130, 10, (0, -40, 572), 2), box(26, 120, 10, (0, -46, 0), 2).rotate((4, 0, 0)).translate((0, 4, 600)), box(26, 24, 60, (0, 4, 580), 2)), 'plastic_black'), T=B)
    s.put(K('extinguisher_hose', lambda: sweep([(13.4, -98, 610), (120, -98, 600), (112, -98, 420), (112, -98, 160)], 20, 60, n=8), 'hose'), T=T@mat((0, 0, 0))); s.put(K('extinguisher_label', lambda: tube(174, 172.6, 90, (0, 0, 220), n=28) ^ box(200, 200, 400, (0, -140, 300)), 'plate_text'), T=B)
def grip(T, x):
    """something holds on to the rail here: no post within 62"""
    p = (T@np.array([x, RAIL_OUT*-1. if False else 0, 0, 1]))[:3]; o = T[:3, :3]@np.array([0, -RAIL_OUT, 0]); GRIPS.append((p[0]+o[0], p[1]+o[1], round(p[2])))
def strap(T, x, h):
    """a band round the top rail that carries a sign; the sign's back is at local y = -29"""
    grip(T, x)
    s.put(K(f'sign_strap_{h:.0f}', lambda: union(tube(52, 42.8, 24, (-12, 0, 0), 'x', n=14), box(24, 6, h, (0, -26, -h/2)))-cyl(42.8, 60, (-30, 0, 0), 'x', n=14), 'galv'), T=T@mat((x, 0, 1069)))
def sign(T, w=300, h=200, mat_='paint_yellow'):
    """enamelled sign hung from a top rail; T: on the rail's axis, local -Y the face"""
    for x in (-1, 1): strap(T, x*w*.36, h*.6+40)
    T = T@mat((0, -29.3, 1069-40-h/2)); s.put(K(f'warning_sign_{w}x{h}_{mat_}', lambda: plate(rrect(w, h, 14), 3, .6).rotate((90, 0, 0)), mat_), T=T); L_ = (('CAUTION', 58, 62), ('HOT SURFACES', 32, -20), ('MIND YOUR HEAD', 27, -76)) if w > 300 else (('FIRE', 46, 42), ('EXTINGUISHER', 17, -18), ('POWDER 9 kg', 17, -56)); s.put(K(f'sign_lettering_{w}x{h}', lambda: M.extrude(union2([stencil(a, b, False).translate((0, c)) for a, b, c in L_]), .8).rotate((90, 0, 0)).translate((0, -3.02, 0)), 'plastic_black' if w > 300 else 'plate_text'), T=T)
def stencil(txt, h, bridge=True):
    """stencil lettering: bold letters with the bridges that hold a stencil together"""
    from matplotlib.textpath import TextPath; from matplotlib.font_manager import FontProperties
    P = [np.array(q)[:-1] for q in TextPath((0, 0), txt, size=h/.73, prop=FontProperties(family='DejaVu Sans', weight='bold')).to_polygons() if len(q) > 3]; b = [(p[:, 0].min(), p[:, 0].max(), p[:, 1].min(), p[:, 1].max()) for p in P]
    hole = [any(k != i and o[0] < b[i][0] and o[1] > b[i][1] and o[2] <= b[i][2] and o[3] >= b[i][3] for k, o in enumerate(b)) for i in range(len(P))]
    a = union2([CS([p if _ccw(p) else p[::-1]]) for p, q in zip(P, hole) if not q])-union2([CS([p if _ccw(p) else p[::-1]]) for p, q in zip(P, hole) if q]); x0, y0, x1, y1 = a.bounds()
    if not bridge: return reads(a.translate((-(x0+x1)/2, -h/2)))
    return reads((a-union2([CS.square((h*.055, 3*h), True).translate(((q[0]+q[1])/2, h/2)) for q, o in zip(b, hole) if not o])).translate((-(x0+x1)/2, -h/2)))
def levelplate(T, n):
    """plate with the number of the deck in stencil lettering, hung from the top rail"""
    for x in (-1, 1): strap(T, x*190, 170*.6+40)
    T = T@mat((0, -29.3, 1069-40-85)); s.put(K('deck_plate', lambda: plate(rrect(520, 170, 10), 3, .6).rotate((90, 0, 0)), 'plate_text'), T=T); s.put(K(f'deck_stencil_{n}', lambda: M.extrude(stencil(f'DECK {n}', 96), .8).rotate((90, 0, 0)).translate((0, -3.02, 0)), 'plastic_black'), T=T)
def chest(T):
    """steel tool chest with lid, hasp, hinges and handles, on feet; local -Y the front"""
    s.put(K('tool_chest', lambda: union(cut(box(1100, 460, 420, (0, 0, 260), 3), box(1090, 450, 420, (0, 0, 265))), *[box(60, 60, 54, (x, y, 27), 2) for x in (-500, 500) for y in (-180, 180)], *[box(1106, 6, 30, (0, y, 120), 1) for y in (-232, 232)]), FR), T=T); s.put(K('tool_chest_lid', lambda: union(box(1116, 476, 24, (0, 0, 482.4), 3), box(1116, 6, 40, (0, -238, 464.4)), box(900, 10, 10, (0, -100, 498.4)), box(900, 10, 10, (0, 100, 498.4))), FR), T=T)
    for x in (-380, 380): s.put(K('chest_hinge', lambda: union(cyl(16, 90, (-45, 0, 0), 'x', n=10), box(80, 5, 70, (0, -4, -30))), 'steel'), T=T@mat((x, 243, 474))); s.put(K('chest_hasp', lambda: union(box(40, 6, 110, (0, 0, 0), 1), cyl(24, 30, (0, -24, -30), 'y', n=12)), 'steel'), T=T@mat((x*.6, -245, 440)))
    for x in (-1, 1): s.put(K('chest_handle', lambda: sweep([(0, -70, 0), (44, -70, 0), (44, 70, 0), (0, 70, 0)], 14, 24, n=8), 'steel'), T=T@mat((x*550, 0, 330), (0, 0, 0 if x > 0 else 180)))
def drum(T, m='paint_green'):
    """200 litre steel drum with rolling hoops, two bungs; stands on a timberless steel tray"""
    s.put(K(f'oil_drum_{m}', lambda: lathe([(0, 12), (272, 12), (276, 0), (288, 0), (290, 6), (286, 12), (286, 280), (296, 292), (286, 304), (286, 575), (296, 587), (286, 599), (286, 868), (290, 874), (288, 880), (276, 880), (272, 868), (0, 868)], 40), 'steel' if m == 'steel' else m), T=T)
    for x, d in ((200, 62), (-200, 34)): s.put(K(f'drum_bung_{d}', lambda: union(cyl(d, 14, c=2), M.extrude(hexagon(d*.5), 22)), 'zinc_bolt'), T=T@mat((x, 0, 868.2)))
def tensionpump(T):
    """high-pressure pump for the hydraulic nuts on a two-wheeled cart: tank, air motor, block, gauge, coiled hose"""
    with s.frame(T=T):
        s.put(K('pump_cart', lambda: union(box(760, 480, 40, (0, 0, 210), 3), *[sweep([(-360, y, 210), (-420, y, 700), (-560, y, 980)], 34, 120, n=12) for y in (-200, 200)], cyl(34, 400, (-555, -200, 975), 'y', n=12), *[box(60, 40, 210, (320, y, 105.2), 3) for y in (-180, 180)], cyl(30, 620, (-250, -310, 130), 'y', n=12), *[box(60, 20, 90, (-250, y, 165), 2) for y in (-230, 230)]), FR))
        for y in (-1, 1): s.put(K('cart_wheel', lambda: union(tube(260, 200, 54, (0, -27, 0), 'y', c=10), tube(202, 60, 14, (0, -7, 0), 'y'), tube(64, 31, 60, (0, -30, 0), 'y')), 'rubber'), at=(-250, y*280, 130))
        s.put(K('pump_tank', lambda: cut(box(420, 360, 260, (0, 0, 131), 14), [box(300, 6, 8, (0, -180, z_)) for z_ in range(60, 230, 30)]), 'stainless'), at=(100, 0, 229.5)); s.put(K('pump_block', lambda: union(box(150, 150, 120, (0, 0, 60), 6), cyl(120, 210, (0, 0, 118), c=6), *[cyl(150, 24, (0, 0, z_), c=4) for z_ in (180, 240, 300)], cyl(40, 130, (70, 0, 60), 'x', c=3)), 'turned'), at=(60, 0, 490.7)); s.gauge((232, 23, 691.5), (0, -1, .3), 160)
        s.put(K('pump_tank_filler', lambda: union(cyl(60, 50, c=4), cyl(74, 18, (0, 0, 49), c=3)), 'plastic_black'), at=(240, 110, 490.7)); s.put(K('pump_handle', lambda: union(cyl(22, 420, n=10), cyl(34, 130, (0, 0, 300), c=5, n=12)), 'plastic_red'), at=(-10, 30, 560), to=(-.5, .2, .8)); a = np.arange(0, 360*4+1, 24)
        s.put(K('pump_hose', lambda: sweep(np.c_[-240+110*np.cos(np.radians(a)), 145*np.sin(np.radians(a)), 238.7+a*.05], 17, 0, n=8), 'hose')); s.label((100, -181, 350), (0, -1, 0), 160, 80)
def jack(T):
    """hydraulic stud tensioner for the cover studs, stored on the floor plates with its handle ring"""
    s.put(K('stud_tensioner', lambda: union(lathe([(56, 0), (118, 0), (124, 8), (124, 150), (112, 160), (112, 250), (100, 262), (56, 262)], 40), cyl(34, 60, (118, 0, 60), 'x', c=3)), 'turned'), T=T); s.put(K('tensioner_handle', lambda: sweep([(0, -90, 255), (0, -90, 340), (0, 90, 340), (0, 90, 255)], 14, 40, n=8), 'steel'), T=T)
# ================================================================================================================================ THE GALLERIES
def rc(x0, x1, y0, y1): return sbox(min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1))
def cc(pts): return Polygon(pts)
# ================================================================ the maker's platforms. Levels, edges, stairs and landings of this engine: P2 p. 18-27, read by the surveyor into dense/maker.json; what that sheet leaves open (pedestal along the engine, rail-unit platform in two halves, steps at the driving end): p. 18-34, twelve cylinders
MK = {e['id']: e['value'] for e in json.load(open(os.path.join(os.path.dirname(OUT), 'maker.json')))['entries']}
UP, LO, LE, RU, PED, ZR = MK['plat.upper.z'][0], MK['plat.lower.fuel.z'][0], MK['plat.lower.exh.z'][0], MK['plat.rail.z'][0], MK['plat.pedestal']['z'][1], float(MK['floor.top'])
XF, XE = MK['plat.upper.x']; YF, YDU = MK['plat.upper.y']; YDL = MK['plat.lower.exh.y'][-1][1]; YDS = MK['plat.lower.fuel.y'][1]; YFS = MK['plat.lower.free'][0][1]; YUS = MK['plat.upper.free'][1][1]
C14, C1 = CYL[0], CYL[-1]; GEAR = MK['supply.bay']; XB = -5590                               # the maker's cylinder 1 stands at the driving end; outer edge of the stair bays
YA, YB, YA2, YB2 = -1150, 23812, -1002, 23752                                               # inner edges at the ends: lower platform clear of the frame's end walls, upper one clear of the block's end closures
XIF, XIE, XJ, XC = -1800, 2580, 950, 5460                                                   # inner edges; XJ: where the two lower levels meet at the ends (maker 935 and 1000; one edge for both, so that no gap is left between them); XC: outer edge of the openings for the coolers (p. 18-34)
XRU, XBX, XCV, XRE = -2792, -1200, -870, MK['plat.rail.x'][1]; XUI, XUE = -2804, 2784         # rail unit's box: front and back; edge at the covers; upper platform's inner edges
YR0, YR1 = MK['plat.rail.y']; YL0, YL1 = -1043, 23795                                        # ends of the way beside the covers and of the box
GRID = [-840+840*i for i in range(15)]+[11830+840*i for i in range(15)]; tl = lambda H: H/tan(60); LS, LW = -5562, 700
BAYU = [tuple(b) for b in MK['stair.main.landing']['upper']]; BAYL = [tuple(MK['stair.main.landing']['lower'][0])]; BAYL.append(tuple(q+BAYU[1][0]-BAYU[0][0] for q in BAYL[0]))      # the second lower landing is hidden on the sheet; it stands to its stair as the first one does
YS2 = [b[1]+tl(UP-LO) for b in BAYU]; YS0 = BAYL[1][1]+tl(LO-ZR)                              # feet of the two stairs to the upper platform and of the one from the floor; its place along the engine is ours
XS1 = MK['stair.free']['head'][0]-28; PZ = 4588; XS0 = XS1+tl(UP-PZ); XP, XPE = MK['plat.lower.free'][0][0], 1540; YP = -1480; XSF = 665     # free end: podium 4588 on the exhaust side, where the short flight from 3840 and the stair to 7000 meet
XSV = -955; WRS = 600; XRS = -3498; RL_ = tl(RU-UP); LRU = [(8000, 9000), (15640, 16590)]; RS = [(a-RL_, 1) for a, _ in LRU]
PB = [y+(230 if y != PLANES[7] else 255) for y in PLANES[:-1]]+[PLANES[-1]-230]; QX = [y+300 for y in PLANES[:-1]]+[PLANES[-1]-300]      # beams: fuel side beside the bay joints; exhaust side clear of the receiver's brackets
COOL = lambda y, m=1450: any(abs(y-t) < m for t in TC_Y); QX = [next((t-1690 for t in TC_Y if abs(y-t+1900) < 200), y) for y in QX if not COOL(y)]; QX = [10620 if y == 11220 else y for y in QX]; FREE = [{PLANES[0]: PLANES[0]+200, PLANES[-1]: PLANES[-1]-200}.get(y, y) for y in PLANES if not COOL(y, 1500)]
SUPO = (GEAR-2585, GEAR+1835); XSO = -3410; YRG = GEAR+1170; YLD = GEAR+1555      # YRG: the suction ring of the servo pumps reaches down past the pedestal before this                                                  # opening of the lower platform round the supply unit (p. 18-34)
TX, TX1 = -4460, 5820; XE0, XE1 = (-4400, -2900, -1180, -700), (1090, 3400, 5800)              # posts between the two levels; beams under the ends of the upper platform. Between X 3467 and 5350 nothing stands beside a cooler: its insert is drawn along the engine there
TYF, TYD = (-2215, -1540), (24700, 24110); RUP = [(x, y) for x in (-700, 975) for y in (-1235, 23985)]      # clear of the rail unit's box and of the main starting valve
DC = (-900, -225, 900); PBL = PB[-1]; WAY = [(TC_Y[0]+3360, FREE[1:3]), (TC_Y[2]+3360, FREE[5:7])]; TXP = [min(QX, key=lambda w: abs(w-y)) for y in (FREE[0], FREE[3], FREE[4], FREE[7])]+[m+q for m, _ in WAY for q in (-1800, 1670)]; YST = -1519                                        # brackets on a cooler: the middle one beside the door of its casing; last bracket place: the pump lever's bearing stands on the wall there
THRU = [(TX, y, 90, LO) for y in PB]+[(XSO-90, y, 90, LO) for y in PB if SUPO[0] < y < SUPO[1]]+[(TX1, y, 90, LE) for y in TXP]+[(5700, t+d, 90, LE) for t in TC_Y for d in DC]+[(x, y, 90, LO) for x in XE0 for y in TYF+TYD]+[(-1900, PBL, 90, LO), (790, YST, 60, LO)]+[(1770, y, 60, LE) for y in (YFS+38, YF-38)]+[(x, y, 90, q) for x in XE1 for y in TYF+TYD for q in (LE, PZ)]+[(x, y, 90, UP) for x, y in RUP]
HATS = []; sqh = lambda x, y, d: rc(x-d/2, x+d/2, y-d/2, y+d/2); rnd = lambda x, y, d: Point(x, y).buffer(d/2, 6 if d < 250 else 12)
HOLES = [(*q['at'], q['od'], 'collar' in q['what']) for q in ports('pipes', 'gallery') if q['name'].startswith('deck_hole')]        # every hole pipes declares, read from its file; where it brings a collar the grating is cut to the collar and gets no rim
if not HOLES: print('no deck_hole_* ports from pipes: run it first')
LOWR = [q['at'][:2] for q in ports('pipes', 'gallery') if 'crosshead_inlet' in q['name']]                       # the pipe lies level just over this floor: a rim without an upright
RIMS = [h[:4] for h in HOLES if not h[4] and min(abs(h[2]-q) for q in (LO, LE, UP, RU)) < 25]
SLOTS = [tuple(q['at'][:2]) for q in ports('wiring', 'gallery') if q['name'] == 'console_cable_opening' and abs(q['at'][2]-LO) < 25]
def rimcl(z):
    """openings that get a rim: holes so near one another that their rims would meet share one"""
    q = unary_union([rnd(x, y, d+50) for x, y, z_, d in RIMS if abs(z_-z) < 25]); return unary_union([u.convex_hull for u in parts_of(q, Polygon)]).buffer(-25) if not q.is_empty else Polygon()
rims = lambda z: unary_union([rnd(x, y, d+2.4) for x, y, q, d, c_ in HOLES if c_ and abs(q-z) < 25]+[rimcl(z).buffer(8)]+[rc(x-125, x+155, -1900, y) for x, y in LOWR if abs(z-LE) < 25])
def cells(a, b, w=900): n = max(1, round(abs(b-a)/w)); return [a+(b-a)*i/n for i in range(n+1)]
SD = lambda y: max(g_+q for g_ in GRID for q in (0, 420) if g_+q <= y+2); SY = lambda y: min(g_+q for g_ in GRID for q in (0, 420) if g_+q >= y-2)
TCR = [(SD(max(y-2367, -840)), SY(y+1700)) for y in TC_Y]; P_ = MK['plat.lower.exh.y']; TCL = [(max(P_[k][1], YA), P_[k+1][0]) for k in range(4)]      # openings: upper platform round the turbochargers with their silencers, lower one for the coolers
OPEN = {}
# ---------------------------------------------------------------- lower platform, fuel side, with the fuel half of both ends
L3 = unary_union([rc(XF, XJ, YF, YDL).difference(rc(XIF, 9000, YA, YB)), cc([(-1813, YDL-1), (-963, YDS), (XJ, YDS), (XJ, YDL-1)])]+[rc(XB, XF+1, *b) for b in BAYL]).difference(rc(XSO, 0, *SUPO)).difference(rims(LO))
x3 = [XF, -3700, -2750, XIF]; y3 = [YA]+GRID[1:-1]+[YB]
deck(L3.intersection(rc(XF, XIF, YA, YB)), LO, x3, y3, cheq=[(0, j) for j, y in enumerate(y3[:-1]) if SUPO[0]-420 < y < SUPO[1]-420])                   # plates over the pedestal's outer strip: they lift out for work at the servo pumps
for b in BAYL: deck(rc(XB, XF, *b), LO, [XB, XF], cells(*b))
xef = cells(XF, XJ, 930); deck(L3.intersection(rc(XF, XJ, YF, YA)), LO, xef, [YF, YA], 'y'); deck(L3.intersection(rc(XF, XJ, YB, YDL)), LO, xef, [YB, YDL], 'y'); deck(L3.intersection(rc(-1813, XJ, YDL, YDS)), LO, cells(-1813, XJ, 930), [YDL, YDS], 'y')
OPEN[LO] = [[(LS-20, BAYL[1][1]), (LS+LW+45, BAYL[1][1])], [(LS-20, BAYL[0][0]), (LS+LW+45, BAYL[0][0])], [(LS-20, BAYL[1][0]), (LS+LW+45, BAYL[1][0])], [(XB, BAYL[1][1]-275), (XB, BAYL[1][1])], *[[(XB, b[0]), (XB, y+70)] for b, y in zip(BAYL, YS2)], [(XP-30, YF), (XJ, YF)], [(XJ, YF-9), (XJ, YA+9)], [(XJ, YB-9), (XJ, YDS+9)], [(XSO, YLD-280), (XSO, YLD+280)]]
edges(L3, LO, OPEN[LO], [rc(XIF-5, 9000, YA-5, YB+5)])
# ---------------------------------------------------------------- lower platform, exhaust side: openings for the coolers
POD = unary_union([cc([(XP, YFS), (2062, YFS), (3057, YF), (XP, YF)]), rc(XSF, XPE, YF-1, YP)])
L4 = unary_union([rc(XJ, XE, YF, YDL).difference(rc(-9000, XIE, YA, YB)), cc([(XJ, YDL-1), (XJ, YDS), (2132, YDS), (2982, YDL-1)])]).difference(unary_union([rc(XIE-9, XC, a, b) for a, b in TCL]+[POD.intersection(rc(-9000, XPE, YF, 0))])).difference(rims(LE))
x4 = [XIE, 3300, 4020, 4740, XC, XE]
deck(L4.intersection(rc(XIE, XE, YA, YB)), LE, x4, y3, cheq=[(4, j) for j in range(4, 30, 7)])
xee = [XJ, 1735]+cells(XIE, XE, 880); deck(L4.intersection(rc(XJ, XE, YF, YA)), LE, xee, [YF, YA], 'y'); deck(L4.intersection(rc(XJ, XE, YB, YDL)), LE, xee, [YB, YDL], 'y'); deck(L4.intersection(rc(XJ, 2983, YDL, YDS)), LE, cells(XJ, 2982, 1010), [YDL, YDS], 'y')
YSD = (YDL+YDS)/2; XSP = 2640                                                                # steps between the two lower levels on the driving end's strip; from the podium down to 4230
OPEN[LE] = [[(XJ, YSD-370), (XJ, YSD+370)], [(XJ, YB-9), (XJ, YB+70)], [(XJ, YF-9), (XJ, YP)], [(XPE, YF-9), (XPE, YP+1)], [(XJ, YP), (XPE, YP)], [(XPE, YF), (3057, YF)]]
edges(L4, LE, OPEN[LE], [rc(-9, XIE+5, YA-5, YB+5)]+[rc(XIE-20, XC+5, a-5, b+5) for a, b in TCL], lift=[('side', m-1365, m+1365) for m, _ in WAY])      # an insert drawn into the bay between two coolers goes out over the side: the rail there lifts out of its sockets
xpo = [XP, 804, 1310, 2062, 3057]; deck(POD.intersection(rc(XP, 3057, YFS, YF)), PZ, xpo, [YFS, YF], 'y'); deck(POD.intersection(rc(XSF, XPE, YF, YP)), PZ, [XSF, 1212, XPE], [YF, YP], 'y')
OPEN[PZ] = [[(XP, YFS+130), (XP, YFS+910)], [(XP-9, YF), (XSF+9, YF)], [(XSF, -2285), (XSF, YP-25)], [(2270, YF), (3057, YF)]]; edges(POD, PZ, OPEN[PZ])
# ---------------------------------------------------------------- upper platform, one floor round the engine
U = unary_union([rc(XF, XE, YF, YDU).difference(rc(XUI, XUE, YA2, YB2)), cc([(-2493, YF+1), (-1643, YUS), (XS1, YUS), (XS1, YF+1)])]+[rc(XB, XF+1, *b) for b in BAYU]).difference(unary_union([rc(XUE-9, 5012, a, b) for a, b in TCR]+[rims(UP)]+[rc(x-140, x+140, y-165, y+165) for x, y in HOIST]))
xu, xx = [XF, -3720, XUI], [XUE, 3500, 4218, 5014, XE]; y7 = [YA2]+GRID[1:-1]+[YB2]
deck(U.intersection(rc(XF, XUI, YA2, YB2)), UP, xu, y7, cheq=[(1, j) for j in range(3, 30, 9)]); deck(U.intersection(rc(XUE, XE, YA2, YB2)), UP, xx, y7, cheq=[(0, j) for j in range(4, 30, 7)])
for b in BAYU: deck(rc(XB, XF, *b), UP, [XB, XF], cells(*b))
xeu = cells(XF, XE, 890); deck(U.intersection(rc(XF, XE, YF, YA2)), UP, xeu, [YF, YA2], 'y'); deck(U.intersection(rc(XF, XE, YB2, YDU)), UP, xeu, [YB2, YDU], 'y'); deck(U.intersection(rc(-2493, XS1, YUS, YF)), UP, cells(-2493, XS1, 940), [YUS, YF], 'y')
OPEN[UP] = [[(LS-20, b[1]), (LS+LW+45, b[1])] for b in BAYU]+[[(XB, b[1]-275), (XB, b[1])] for b in BAYU]+[[(XS1, YUS-9), (XS1, YF-20)], [(XS1-275, YUS), (XS1, YUS)]]
edges(U, UP, OPEN[UP], [rc(XUI-5, XUE+5, YA2-5, YB2+5)]+[rc(XUE-20, 5017, a-5, b+5) for a, b in TCR])
# ---------------------------------------------------------------- rail-unit platform: the lid of the rail unit's box in two halves, and the way beside the covers
R8 = unary_union([rc(XRU, XBX+1, YL0, YL1).difference(rc(XRU-9, XBX, GEAR-250, GEAR+250)), rc(XBX, XCV, YR0, YR1), rc(XBX, XRE, YR0, -880), rc(XBX, XRE, 23630, YR1)]+[rc(XRS-60, XRU+1, a, b) for a, b in LRU]).difference(rims(RU)).difference(rc(XBX-1, XSV, YL1, YR1+1))
y8 = [YL0]+GRID[1:14]+[GEAR-250, GEAR+250]+GRID[16:-1]+[YL1]; x8 = [XRU, -1996, XBX, XCV]
deck(R8.intersection(rc(XRU, XBX, YL0, YL1)), RU, x8[:3], y8, cheq=[(i, j) for i in (0, 1) for j in range(40)])                                             # the lid is plate: nothing falls on the rails
deck(R8.intersection(rc(XBX, XCV, -880, 23630)), RU, x8[2:], [-880]+GRID[1:-1]+[23630]); [deck(rc(XRS-60, XRU, a, b), RU, [XRS-60, XRU], [a, b]) for a, b in LRU]
x9 = [XBX, -460, 280, XRE]; deck(R8.intersection(rc(XBX, XRE, YR0, -880)), RU, x9, [YR0, -880], 'y'); deck(R8.intersection(rc(XBX, XRE, 23630, YR1)), RU, x9, [23630, YR1], 'y')
OPEN[RU] = [[(XRS-55, a), (XRS+WRS+45, a)] for a, _ in LRU]
edges(R8, RU, OPEN[RU], [rc(XCV-5, XRE+.1, -885, 23635), rc(XBX-5, XBX+60, YR0+9, YR1-9).intersection(rc(-9e3, 0, -890, 23640)), rc(XRU+9, XBX+9, GEAR-255, GEAR+255)], RL, lift=PLANES[1:-1])       # every length of this rail lifts out: a piston on the hook clears the floor, not a rail
# ---------------------------------------------------------------- working pedestal before the supply unit: two strips, open at the gear
XPO, XPI = MK['plat.pedestal']['x'][0], -2500; ZPV = MK['supply.swing']['centre'][1]; YHI = [GEAR+q for q in (-2125, -1400, -350, 600, 1900)]      # the outer piece hangs on hinges along its outer edge and swings down, as on the sheet; places of the hinges
PO = rc(XPO, -3160, GEAR-2500, GEAR+2050).difference(rc(-4050, -3150, GEAR-450, GEAR+450)).difference(rc(-3430, -3150, GEAR+440, YRG)).difference(unary_union([rc(XPO-1, XPO+35, y-32, y+32) for y in YHI])); PI = unary_union([rc(-3140, XPI, GEAR-2500, GEAR-450), rc(-3140, XPI, YRG, GEAR+2700)])
yp = [GEAR-2500, GEAR-1475, GEAR-450, GEAR+450, GEAR+1250, GEAR+2050]; deck(PO, PED, [XPO, -4020, -3160], yp[:4]+[YRG, GEAR+2050]); deck(PI, PED, [-3140, XPI], [GEAR-2500, GEAR-1475, GEAR-450, GEAR+450, YRG, GEAR+1935, GEAR+2700])
[edges(q, PED, (), [rc(-9000, 0, 0, 2e4)]) for q in (PO, PI)]
def lowguard(p, d, L, at, z=PED):
    """guard bar 420 above the pedestal, whose edge has only 700 of height under the girder above it; posts bolted to the back of the edge channel"""
    T = dirT((*p, z), d); s.put(K(f'guard_bar_{L}', lambda: tube(33.7, 27, L-1, (RAIL_OUT+2.5, .5, 420), 'y', n=12), RL), T=T)
    for q in at:
        Q = T@mat((0, q, 0)); s.put(K('guard_post', lambda: cut(union(box(11.7, 130, 92, (-3.85, 0, -81), 1.5), box(8, 44, 80, (4, 0, -81)), cyl(33.7, 520, (RAIL_OUT+2.5, 0, -121), n=12), bs(58, (RAIL_OUT+2.5, 0, 420))), [cyl(34.1, 200, (RAIL_OUT+2.5, -100, 420), 'y', n=12)]+[cyl(16.8, 40, (-20, k*46, -83), 'x', n=12) for k in (-1, 1)]), FR), T=Q)
        for k in (-1, 1):
            B = Q@mat((2.3, k*46, -83), (0, 90, 0)); s.put(K('stanchion_bolt', lambda: hexbolt(16, 42), 'zinc_bolt'), T=B); s.put(K('nut_m16', lambda: nut(16), 'zinc_bolt'), T=B@mat((0, 0, -20.1), (180, 0, 0)))
GUARD = [((XPO, GEAR-2500), (1, 0), 1240, (190, 640, 1050)), ((-3165, GEAR+2050), (-1, 0), 1240, (190, 600, 1050)), ((-3135, GEAR-2500), (1, 0), 635, (180, 460)), ((-2505, GEAR+2700), (-1, 0), 640, (180, 460))]
for g_ in GUARD: lowguard(*g_)
lowguard((XP-20, YF), (1, 0), 683, (110, 340, 580), LO)                                             # edge of 3840 under the podium, where there is no height for a rail either
# ---------------------------------------------------------------- stairs, steps, ladder
stair(LS, YS0, ZR, LO, -1)
for y in YS2: stair(LS, y, LO, UP, -1)
stair(XS0, -3125, PZ, UP, turn=90); stair(XSF-tl(PZ-LO), -1550, LO, PZ, turn=-90)
for y, sg in RS: stair(XRS, y, UP, RU, sg, WRS)
def steps(x, y, z0, z1, a, yaw=0):
    """two treads between two near levels, three equal risers; x: the higher edge, a = 1 climbed towards +X, -1 towards -X"""
    h = (z1-z0)/3; T = mat((x, y, z0+.4), (0, 0, yaw))@mat((-.5*a, 0, 0), (0, 0, 0 if a > 0 else 180))
    s.put(K(f'level_steps_{z1-z0:.0f}', lambda: union(*[chequer(sbox(-400+200*i, -350, -203+200*i, 350), False).translate((0, 0, h*(i+1))) for i in (0, 1)], *[xz(poly([(-400, 0), (-6, 0), (-6, 2*h-6), (-200, 2*h-6), (-200, h-6), (-400, h-6)]), q*335-4, q*335+4) for q in (-1, 1)], *[box(70, 60, 8, (u, q*302, 4)) for u in (-360, -46) for q in (-1, 1)], *[box(6, 662, 60, (-396+200*i, 0, h*(i+1)-34)) for i in (0, 1)]), FR), T=T)
    for u in (-360, -46):
        for q in (-1, 1): deckbolt(*(T@np.array([u, q*296, 0, 1]))[:2], z0, 8)
steps(XJ, YSD, LO, LE, 1); steps(XSP, YF, LE, PZ, 1, -90)
ladder((XSO+90, YLD, PED+4), 90, LO-PED-4, foot=False)                                                  # it hangs from the edge above, so that the pedestal can swing away under it
# ================================================================ steel under the floors
SLOPE = math.degrees(math.atan((wall_x(1000)-wall_x(4000))/3000)); wo = lambda z: wall_x(z)+33.6; WN = np.array([cos(SLOPE), 0, sin(SLOPE)]); HG = 268.3
def isec(w, h, tf, tw): return poly([(-w/2, 0), (w/2, 0), (w/2, tf), (tw/2, tf), (tw/2, h-tf), (w/2, h-tf), (w/2, h), (-w/2, h), (-w/2, h-tf), (-tw/2, h-tf), (-tw/2, tf), (-w/2, tf)])
def beam(p, q, ztop, name='floor_beam', w=90, h=160, eyes=()):
    """rolled beam along X or Y, top at ztop"""
    p, q = np.array(p, float), np.array(q, float); L = round(np.linalg.norm(q-p)); s.put(K(f'{name}_{L}_{h}_{w}{eyes or str()}', lambda: cut(xz(isec(w, h, 16 if name == 'insert_runway' else 10, 8), 0, L), [cyl(d_, 60, (-30, u_, z_), 'x') for u_, z_, d_ in eyes]), FR, f'{name}_{L}'), T=dirT((*p, ztop-h), q-p))
def crossbolts(x, y, z, k=0):
    """four bolts where two beams cross, flange on flange at height z"""
    for a in (-1, 1):
        for b in (-1, 1): s.put(K('header_bolt' if not k else 'runway_bolt', lambda: union(hexbolt(16, 34+k), nut(16).rotate((180, 0, 0)).translate((0, 0, -21-k))), 'zinc_bolt'), at=(x+a*30, y+b*28, z+10.4))
def tie(x, y, z0, z1, a='x', b='x', w=90, rows=(2, 2)):
    """hanger or post between the top flange of a beam at z0 that runs along a and the bottom flange of the one at z1 that runs along b, bolted at both ends; rows: bolts beside one another at the foot and at the head, one row under a channel"""
    r = round(z1-z0-.6, 1); T = mat((x, y, z0+.3), (0, 0, 90 if a == 'y' else 0)); g = [xz([(w/2-1, 13), (w/2+48, 13), (w/2+48, 26), (w/2-1, 120)], -4, 4).rotate((0, 0, e)) for e in (0, 180)]; tw = 0 if a == b else 90; pl = box(w+130, 90, 14, (0, 0, 7), 1.5)
    s.put(K(f'tie_{w}_{r}_{tw}_{rows}', lambda: union(box(w, min(w, 88), r-8, (0, 0, r/2), 5), pl, *(g if rows[0] == 2 else []), *[q.mirror((0, 0, 1)).rotate((0, 0, tw)).translate((0, 0, r)) for q in [pl]+(g if rows[1] == 2 else [])]), FR, f'post_{w}_{r:.0f}_beam'), T=T)
    for z_, k, e in ((14.3, 0, 0), (r-14.3, 180, tw)):
        for u in (-1, 1):
            for v in (-1, 1) if rows[k > 0] == 2 else (0,): B = T@mat(rot=(0, 0, e))@mat((u*(w/2+48), v*27, z_), (k, 0, 0)); s.put(K('post_bolt_beam', lambda: hexbolt(16, 40), 'zinc_bolt'), T=B); s.put(K('nut_m16', lambda: nut(16), 'zinc_bolt'), T=B@mat((0, 0, -25.4), (180, 0, 0)))
def header(x, ya, yb, ztop):
    """short beam along Y under the bottom flange of a bracket at ya; the post or brace meets it at yb"""
    a, b = min(ya, yb)-120, max(ya, yb)+120; s.put(K(f'brace_header_{b-a}', lambda: xz(isec(100, 100, 10, 8), 0, b-a), FR), at=(x, a, ztop-100.3)); crossbolts(x, ya, ztop)
def runs(x, z, y0, y1, sup, flip=False, **k):
    """edge channels along Y from a to b, parted over the supports"""
    q = [y0]+[v for v in sorted(sup) if y0+250 < v < y1-250]+[y1]
    for u, v in zip(q, q[1:]): runner((x, u), (x, v), z, flip=flip, **k)
def runsx(y, z, a, b, sup, flip=False, **k):
    q = [a]+[v for v in sorted(sup) if a+250 < v < b-250]+[b]
    for u, v in zip(q, q[1:]): runner((u, y), (v, y), z, flip=flip, **k)
BX = lambda z: z-132                                                                       # top of the beams under a floor: grating 31, channel 100, 1 of paint
def ringrun(P, z, skip):
    """edge channels 10 inside an outline; skip(p, q) leaves a side out"""
    g = cc(P).buffer(-10, join_style=2); c = list(g.exterior.coords)[:-1]; c = c if _ccw(c) else c[::-1]
    for p, q in zip(c, c[1:]+c[:1]):
        if skip(p, q): continue
        d = (np.array(q)-p)/math.dist(p, q); m = 60 if abs(d[1]) > .1 else 4; runner(np.array(p)+d*m, np.array(q)-d*m, z)
def girder(x, z, a, b, sup, flip):
    """edge girder: a channel 268 deep whose struts come up from the edge of the bedplate; the floor beams lie in it on its lower flange"""
    runs(x, z, a, b, sup, flip, h=HG, b=100, cleat=False)
def ingirder(x, y, s_):
    """two bolts through a floor beam's lower flange and the girder's"""
    for q in (-1, 1): s.put(K('girder_bolt', lambda: union(hexbolt(16, 30), nut(16).rotate((180, 0, 0)).translate((0, 0, -17.6))), 'zinc_bolt'), at=(x+s_*62, y+q*27, zg+10.3))
def floorstrut(p, sx, zt):
    """strut from the edge of the bedplate, between two crankcase doors, to the edge girder"""
    zf = MK['strut.lower']['foot'][1]+(-2.5 if p == 13510 and sx < 0 else 2.5)                      # that one passes under the flange of connection 37a
    strut((sx*wo(zf), p, zf), WN*(sx, 1, 1), (XF+64 if sx < 0 else XE-64, p, zt-HG), 120, True)
def bay(b, z, zt_beam=None, foot=None):
    """frame of a bay outside the edge: channels round it on two or three short beams, bolted to the back of the edge girder, their outer ends on posts from the engine-room floor"""
    runner((XB+10, b[0]+10), (XB+10, b[1]-10), z, flip=True)
    for y, f in ((b[0]+10, False), (b[1]-10, True)): runner((XB+64, y), (XF+6, y), z, flip=f)
    for y in np.linspace(b[0]+230, b[1]-230, 2):
        while any(abs(y-q) < 132 for q in PB): y += 20
        s.put(K('bay_beam', lambda: union(yz(isec(90, 160, 10, 8), 0, XF+10-XB-6-.4), box(12, 190, 160, (XF+10-XB-12.4, 0, 80), 1)), FR), at=(XB+6, y, z-261)); leg((XB+130, y, ZR), z-261)
        for q in (-1, 1):
            for w in (-1, 1): B = mat((XF-2.7, y+q*70, z-181+w*45), (0, -90, 0)); s.put(K('stanchion_bolt', lambda: hexbolt(16, 42), 'zinc_bolt'), T=B); s.put(K('nut_m16', lambda: nut(16), 'zinc_bolt'), T=B@mat((0, 0, -20), (180, 0, 0)))
def landing(x0, x1, y0, y1, zt, inner, h=120):
    """frame of a bay outside an edge that has no girder: channels round it, two beams running back under the walkway"""
    n = max(2, math.ceil((y1-y0)/1700)+1); ys = [y0+260+(y1-y0-520)*i/(n-1) for i in range(n)]
    runner((x0+10, y0+10), (x0+10, y1-10), zt, flip=True)
    for y, f in ((y0+10, False), (y1-10, True)): runner((x0+64, y), (x1-4, y), zt, flip=f)
    for y in ys:
        while any(abs(y-q) < 132 for q in PB): y += 20
        s.put(K(f'landing_beam_{abs(inner-x0):.0f}', lambda: yz(isec(80, h, 9, 8), 0, abs(inner-x0)), FR), at=(x0+6, y, zt-100.3-h))
# lower platform, fuel side: brackets on the crankcase wall above the doors, their outer ends in the edge girder; beside the supply unit the walkway hangs from the upper platform
z = LO-31; zb = BX(LO); zg = zb-160
for y in PB:
    if SUPO[0] < y < SUPO[1]: beam((XF+22, y), (XSO-20, y), zb, 'hung_beam'); tie(XSO-90, y, zb, BX(UP)-160)
    elif y == PBL: beam((XF+22, y), (XIF-30, y), zb, 'hung_beam'); tie(-1900, y, zb, BX(UP)-160)
    else: cant((-wo(zb), y, zb), 180, -XF-22-wo(zb), slope=SLOPE)
    ingirder(XF+10, y, 1); tie(TX, y, zb, BX(UP)-160)
SF = [p for p in PLANES if not SUPO[0]-100 < p < SUPO[1]+100]; girder(XF+10, z, YF+10, YDL-10, SF, True); [floorstrut(p, -1, z) for p in SF]
for a, b in ((YA, SUPO[0]), (SUPO[1], YB)): runs(-2782, z, a, b, PB, True); runs(XIF-12, z, a, b, PB)
runs(-3732, z, YA, YB, PB, True); runs(XSO-10, z, *SUPO, PB); [runsx(q, z, XSO, XIF-14, (-2782,), f) for q, f in ((SUPO[0]-10, True), (SUPO[1]+10, False))]
cant((-wo(zb), SUPO[0]-110, zb), 180, -XF-22-wo(zb), slope=SLOPE); ingirder(XF+10, SUPO[0]-110, 1)      # one more bracket before the opening
for b in BAYL: bay(b, z)
# lower platform, exhaust side: brackets between the coolers only; past a cooler the walkway hangs from the brackets on the cooler above it
z4 = LE-31; zb4 = BX(LE); zg = zb4-160
for y in QX: cant((wo(zb4), y, zb4), 0, XE-22-wo(zb4), slope=SLOPE); ingirder(XE-10, y, -1)
LEGY = [y+110 if y != 10620 else 11790 for y in QX+list(TC_Y)]; girder(XE-10, z4, YF+10, YDL-10, LEGY, False); [floorstrut(p, 1, z4) for p in (-960, 23710)]      # struts at the two ends only, as on the sheet: between them both cooler water mains run under the platform
for y in LEGY: leg((XE-64, y, ZR), z4-HG)                                                   # so the edge stands on posts from the engine-room floor there; ours
for t in TC_Y:
    for d in DC: beam((XC+4, t+d), (XE-22, t+d), zb4, 'hung_beam'); ingirder(XE-10, t+d, -1); tie(5700, t+d, zb4, BX(UP)-120)
SQ = sorted(QX+[t+d for t in TC_Y for d in DC]); WL = [(a, b) for a, b in ((YA, TCL[0][0]), *[(TCL[k][1], TCL[k+1][0]) for k in range(3)], (TCL[3][1], YB)) if b-a > 200]
for x in (XIE+10, 3268, 3988, 4708):
    for a, b in WL: runs(x, z4, a, b, QX, True)
runs(XC+12, z4, YA, YB, SQ, True)
for a, b in WL:
    for q, f in (((a+10, False),) if a > YA else ())+(((b-10, True),) if b < YB else ()): runsx(q, z4, XIE+12, XC+10, (3268, 3988, 4708), f)
# both ends of the lower platform: two brackets a side on the frame's end wall, across them two broad beams each way to the edge girders
for u, w, yi, yo, ys, TY in ((-1, -1030, YA, YF, YFS, TYF), (1, 23788, YB, YDL, YDS, TYD)):
    f = u > 0; a_, b_ = sorted((yi+u*100, yo-u*14)); fuel_, exh_ = (-1180, -700), (1020, 1250); XO = 2080 if f else 1695            # at the free end beside the connection of the system oil
    for x, zt in [(x, zb) for x in fuel_]+[(x, zb4) for x in exh_]:
        far_ = ys if (x > 0 or u > 0) else yo; cant((x, w+u*.6, zt-160.3), 90*u, abs(far_-w)-14, haunch=(800, 340)); [crossbolts(x, y, zt-160) for y in TY]
        if far_ == ys: p, q = sorted((TY[0]+u*86, ys-u*14)); beam((x, p), (x, q), zt, 'rider_beam'); [crossbolts(x, c, zt-160) for c in (p+90, q-90)]
    for y in TY:
        beam((XF+22, y), (-640 if u < 0 and y == TY[0] else 950, y), zb, 'end_cross_beam', 160); beam((XJ-2, y), (XE-22, y), zb4, 'end_cross_beam', 160); zg = zb-160; ingirder(XF+10, y, 1); zg = zb4-160; ingirder(XE-10, y, -1)
    p, q = sorted((TY[1]-u*60, ys-u*14)); beam((XO, p), (XO, q), zb4-160.3, 'outrigger'); [crossbolts(XO, y, zb4-160) for y in TY]; p, q = sorted((TY[0]+u*90, ys-u*14)); beam((XO, p), (XO, q), zb4, 'rider_beam'); [crossbolts(XO, c, zb4-160) for c in (p+90, q-90)]
    for zt, a, b, sup in ((z, XF+20, XJ-4, (-2900, -1180, -700)), (z4, XJ+4, XE-20, (1250, XO, 3400, 4600))):
        if zt == z4 and u < 0: runsx(yo-u*10, zt, XPE+4, b, sup, f)
        else: runsx(yo-u*10, zt, a, b, sup, f)
        runsx(yi+u*12, zt, a, b, sup, not f)
    runner((XJ-10, a_), (XJ-10, b_), z); runner((XJ+10, a_ if u > 0 else YP+70), (XJ+10, b_), z4, flip=True)
    if u > 0:
        runsx(YDL+12, z, -1760, XJ-14, (-1180, -700), False); runsx(YDL+12, z4, XJ+14, 2920, (1250, 2080), False)
        for zt, P in ((z4, [(XJ, yo), (XJ, ys), (2132, ys), (2982, yo)]), (z, [(-1813, yo), (-963, ys), (XJ, ys), (XJ, yo)])): ringrun(P, zt, lambda p, q: abs(p[1]-q[1]) < 1 and abs(p[1]-yo) < 60)
# the podium at the free end stands on the beams of 4230
zp = PZ-31; o = [(XP, YFS), (2062, YFS), (3057, YF), (XPE, YF), (XPE, YP), (XSF, YP), (XSF, YF), (XP, YF)]; ringrun(o, zp, lambda p, q: False)
runsx(YF-48, zp, XP+20, XPE-60, (1250, ), False); st = lambda x, y, a, z_=None: tie(x, y, z_ or zb4, zp-100.4, a, 'x', 60, (2 if a == 'y' else 1, 1))
for x, y in ((1020, YFS+38), (1250, YFS+38), (1770, YFS+38), (1250, YF-20), (1770, YF-38)): st(x, y, 'y')
for x in (1303, 1496): st(x, YST, 'x')
st(790, YST, 'x', zb)                                                                       # the corner over the short flight stands on the beam of 3840
# upper platform, fuel side: brackets on the block, braces to its foot, the outer ends on the posts
z = UP-31; z3 = BX(UP)
for y in PB: cant((-BLOCK_X-.6, y, z3), 180, -XF-14-BLOCK_X, haunch=(400, 330), ribs=(0, 0, 20, 20, 20), holes=((67.4, 6490-z3, 60), ))           # the cylinder oil main goes through the haunch
for y, yb in zip(PLANES, PB): sy = {PLANES[7]: -55, PLANES[8]: 30}.get(y, 14); header(-2713, yb, y+sy, z3-160); strut((-BLOCK_X-.6, y+sy, 4941), (-1, 0, 0), (-2713, y+sy, z3-260.6), 80, True)
runs(XUI-12, z, YA2, YB2, PB); runs(-3752, z, YA2, YB2, PB, True); runs(XF+10, z, YA2, YB2, PB, True); [landing(XB, XF, *b, z, -3760) for b in BAYU]
# both ends of the upper platform: beams along the engine on two posts each, which stand on the broad beams of the lower platform
for u, yi, yo, TY in ((-1, YA2, YF, TYF), (1, YB2, YDU, TYD)):
    f = u > 0
    for x in XE0+XE1:
        e = YUS if u < 0 and x in (-1180, -700) else yo; p, q = sorted((yi+u*22, e-u*14)); beam((x if x != XE1[0] else 1025, p), (x if x != XE1[0] else 1025, q), z3, 'end_beam', 90 if x != XE1[0] else 200)      # the broad one carries the posts of 8516 beside its web, inside their floor's edge
        for y in TY: tie(x, y, zb if x < 0 else zb4, z3-160, 'x', 'y')
    runsx(yo-u*10, z, XF+4, XE-4, XE0+XE1, f); runsx(yi+u*12, z, XF+4, XE-4, XE0+XE1, not f)
    a, b = sorted((yi+u*80, yo-u*14)); runner((XF+10, a), (XF+10, b), z, flip=True); runner((XE-10, a), (XE-10, b), z)
runsx(YF-12, z, -2440, XS1-14, (-1180, -700), True)
ringrun([(-2493, YF), (-1643, YUS), (XS1, YUS), (XS1, YF)], z, lambda p, q: abs(p[1]-q[1]) < 1 and p[1] > YF-60)
# upper platform, exhaust side: a bracket on the receiver and a post at the edge between two coolers, brackets on the coolers' casings
for y in FREE:
    xr = 2774.4 if y in (FREE[0], FREE[-1]) else 2756; cant((xr, y, z3), 0, XE-22-xr, h=200, haunch=(420, 280), top=35 if xr < 2770 else 3); yq = min(QX, key=lambda w: abs(w-y)); (header(TX1, y, yq, z3-200), tie(TX1, yq, zb4, z3-300.6, 'x', 'y')) if not any(y in f_ for _, f_ in WAY) else None
for t in TC_Y:
    for dy in DC: cant((4935, t+dy, z3), 0, XE-22-4935, h=120, haunch=(330, 420))                                # on air's pads: receiver X 2755.6, coolers X 4934.6
SX = sorted(FREE+[t+d for t in TC_Y for d in DC]); WK = [(YA2, TCR[0][0]), *[(TCR[k][1], TCR[k+1][0]) for k in range(3)], (TCR[-1][1], YB2)]
runs(XE-10, z, YA2, YB2, SX); runs(4982, z, YA2, YB2, SX, True)
for x in (2794, 3520, 4250):
    for a, b in WK: e = [q for q in FREE if b < q < b+600]; c_ = [q for q in FREE if a-600 < q < a]; runs(x, z, c_[-1] if c_ else a, e[0] if e else b, FREE, x < 3000)
for a, b in WK:
    for y, f in (((a+10, False),) if a > 0 else ())+(((b-10, True),) if b < YB2-9 else ()): runsx(y, z, 2790, 4982, (3520, 4250), f)
RW = MK['cooler.runway']; ZRW = (6270, 6693); ZWM = lambda y: next((q['at'][2] for q in ports('pipes', 'gallery') if q['name'] == 'web_hole_turbo_wash' and abs(q['at'][1]-y) < 50), 6617)                                               # the maker's four beams athwart, two in each bay between two coolers (P2 p. 18-27): the insert of a cooler is drawn into the bay and then run out over the side, where the crane takes it. How they hang is ours: from two beams along the engine that go through the platform's brackets, the outer one on two posts beside the way
for m, (f0, f1) in WAY:
    for x, a, b in ((3400, m-915, f1-16.6), (TX1, m-1870, m+1740)):
        for u, v in ((a, f0-16.6), (f0+16.6, f1-16.6), (f1+16.6, b)):
            if v-u > 100: beam((x, u), (x, v), ZRW[1]+160.3, 'runway_carrier', 100, 160)
        for f_ in (f0, f1):
            for q in (-1, 1):
                if x == TX1 or (f_, q) != (f1, 1): s.put(K('runway_splice', lambda: box(100, 11.7, 158, (0, 0, 0), 1), FR), at=(x, f_+q*10.4, ZRW[1]+80.3))
            for u in (-1, 1):
                for w in (-1, 1): k_ = x == TX1 or f_ == f0; s.put(K('splice_bolt' if k_ else 'splice_bolt_short', lambda: union(hexbolt(16, 50 if k_ else 38), nut(16).rotate((180, 0, 0)).translate((0, 0, -33.4 if k_ else -21.2))), 'zinc_bolt'), at=(x+u*30, f_-16.7, ZRW[1]+80.3+w*42), to=(0, -1, 0))
    for q in (-1800, 1670): tie(TX1, m+q, zb4, ZRW[1]+.3, 'x', 'y')
for y in RW:
    beam((2960, y), (5889, y), ZRW[1], 'insert_runway', 180, ZRW[1]-ZRW[0], ((5480-2960, round(ZWM(y)-ZRW[0], 1), 100), )); [crossbolts(x, y, ZRW[1]+.3, 6) for x in (3400, TX1)]
    s.port('pipe_hole', (5480, y, ZWM(y)), (0, 1, 0), 'pipes', 100, 'hole in the web of a cooler runway for the washing main')
    s.port('insert_runway', (4408, y, ZRW[0]), (0, 0, -1), 'order', 0, 'bottom flange 180 wide, 16 thick: trolleys for the insert of a cooler, two on each of the two beams of the bay')
# rail-unit platform: posts on the upper brackets before the box, beams across over the rails, posts on the block behind it. The walls, doors and louvres of the box are fuel's and are bolted to these posts
z = RU-31; zt = BX(RU); HJ = 94; zj = z-HJ; XH = -2710                                       # the lid is one flat frame 125 deep, underside 8391 as printed: the joists across the box lie in the depth of the channels, nothing but the front posts stands in the box
PB4 = [{PB[7]: y-142, PBL: y+30}.get(y, y-70) for y in PB]                                 # joists clear of the starting-air pipe of each cover, which crosses here
def runsj(x, y0, y1, flip=False):
    """channels of the lid along the engine, from joist to joist, welded to them"""
    q = [y0]+[v for v in PB4 if y0+60 < v < y1-60]+[y1]
    for u, v in zip(q, q[1:]): runner((x, u+(30.4 if u in PB4 else 0)), (x, v-(30.4 if v in PB4 else 0)), z, h=HJ, flip=flip, cleat=False)
for y, yb in zip(PB4, PB):
    hd = y < yb; z_ = z3+(100.4 if hd else 0); TPL = zj-z_-.6
    if hd: s.put(K('post_header', lambda: xz(isec(100, 100, 10, 8), 0, 250), FR), at=(XH, yb-190, z3+.3)); crossbolts(XH, yb, z3)
    s.put(K(f'top_post_{TPL:.0f}', lambda: union(box(48, 56, TPL, (0, 0, TPL/2), 4), bx((-24, -42 if hd else -78, 0), (52, 42, 12), 1), bx((-24, -30, TPL-10), (66, 30, TPL), 1), yz(poly([(-42, 11), (42, 11), (27, 110), (-27, 110)]), 21, 27)), FR, f'top_post_{TPL:.0f}'), at=(-2720, y, z_+.3))
    for q in (-1, 1): s.put(K('post_foot_bolt', lambda: union(hexbolt(12, 34), nut(12).rotate((180, 0, 0)).translate((0, 0, -22.9))), 'zinc_bolt'), at=(-2681, y+(27*q if hd else -30+30*q), z_+12.5))
    u = 1 if y != PB4[-1] else -1; yp_ = PLANES[PB.index(yb)]+u*298; xp_ = -930 if u > 0 else -898; e_ = abs(yp_-y); hb = zj-.3-7020.3; hr = 1096      # 276 clear from the axis of the tie rod: the jack 94180 has a radius of 250; the head reaches back under the joist below the starting-air pipe
    s.put(K(f'lid_joist_{1 if u > 0 else 2}', lambda: yz(isec(60, HJ, 8, 6), 0, 1902)-union(*[cyl(14, 20, (xp_+16*q+2782, 18*u, HJ-12), n=16) for q in (-1, 1)]), FR), at=(-2782, y, zj))      # the holes in the upper flange let the key down to the two screws below
    a0, a1 = min(e_+6, 145), min(e_-45, 93); tong = [bx((-32, -e_-6, hb-20), (32, -a0+4, hb), 1)] if e_ > 139 else []      # beside the end of the rail unit's box the joist lies 113 from the rod: a tongue 20 thick reaches under it, just below the lid, 500 over the cap when that has come clear of its rod
    s.put(K(f'inner_post_{e_:.0f}', lambda: union(box(50, 44, hr, (0, 0, hr/2), 4), bx((-25, -22, 0), (25, 128, 16), 1), bx((-25, -a0, hr-36), (25, 22, hr), 2), bx((-32, -a0, hr-4), (32, -a1, hb), 1), *tong, yz(poly([(20, 15), (20, 110), (48, 15)]), -5, 5)), FR), at=(xp_, yp_, 7020.3), rot=(0, 0, 0 if u > 0 else 180))
    for q in (74, 108): s.put(K('inner_post_bolt', lambda: hexbolt(16, 38), 'zinc_bolt'), at=(xp_, yp_+u*q, 7036.5)); s.port('tapped_m16', (xp_, yp_+u*q, 7020), (0, 0, 1), 'block', 16, 'tapped hole M16, 22 deep, in the top of the block for the foot of a platform post')
    for q in (-1, 1): s.put(K('cap_m12_34', lambda: capscrew(12, 34), 'black_bolt'), at=(xp_+16*q, y+18*u, zj+8.3))          # both on the side away from the tie rod: the head ends beside the web of the joist, 153 from the axis of the rod, and lets its cap (radius 128) pass with 25 to spare. Load on it about 6.4 kN (assumed 4 kN on a square metre of lid, half the joist): 80 N a square mm in the arm, 4 kN in a foot bolt, reckoned by hand
    for q in (-1, 1): s.put(K('beam_bolt', lambda: union(hexbolt(12, 28), nut(12).rotate((180, 0, 0)).translate((0, 0, -18.9))), 'zinc_bolt'), at=(-2676, y+18*q, zj+8.3))
for a, b in ((YL0, GEAR-250), (GEAR+250, YL1)):
    for x, f in ((XRU+10, True), (-2028, True)): runsj(x, a, b, f)
runsj(XBX-32, YR0+10, YL1-24, True); runsj(XCV-12, -884, 23634)
for q, f in ((YL0+10, False), (GEAR-260, True), (GEAR+260, False), (YL1-10, True)): runsx(q, z, XRU+12, XBX-34, (-2028,), f, h=HJ, cleat=False)
for u, yi, yo in ((-1, -880, YR0), (1, 23630, YR1)):
    runsx(yo-u*10, z, XBX-20 if u < 0 else XSV+10, XRE-6, (-460,), u > 0)
    if u > 0: runsx(YL1-10, z, XBX-20, XSV-12, (), True); runner((XSV+10, YL1+4), (XSV+10, yo-14), z, flip=True)
    runsx(yi+u*10, z, XCV-10, XRE-6, (), u < 0); a, b = sorted((yi+u*14, yo-u*14)); runner((XRE-10, a), (XRE-10, b), z)
    for x in (-700, 975):
        p, q = sorted((yi+u*8, yo-u*8)); s.put(K(f'end_beam_low_{q-p}', lambda: xz(isec(90, 118, 9, 8), 0, q-p), FR), at=(x, p, zt-118.3))
        for y in [y_ for x_, y_ in RUP if x_ == x and (y_ < 0) == (u < 0)]: tie(x, y, z3, zt-118.3, 'y', 'y')                                            # one post of 90 in the middle of each short beam: the jack of the tie rods (500 across) needs the place beside the last rod
for a, b in LRU:                                                                             # landings of the two short stairs: joists back to the lid's edge channel, before the doors of the box; the stair carries one end, a post on the upper platform the other
    x0 = XRS-60; runner((x0+10, a+10), (x0+10, b-10), z, h=HJ, flip=True)
    for y, f in ((a+10, False), ((a+b)/2, False), (b-10, True)): runner((x0+64, y), (XRU+6, y), z, h=HJ, flip=f)
    H = zj-.4-UP-.4; s.put(K('landing_post', lambda: union(box(60, 60, H, (0, 0, H/2), 5), box(190, 190, 12, (0, 0, 6), 1.5), box(54, 120, 12, (0, 0, H-6), 1)), FR), at=(x0+37, b-110, UP+.4))
    for q in (-1, 1):
        for w in (-1, 1): deckbolt(x0+37+q*72, b-110+w*72, UP, 12, 16)
        s.put(K('landing_post_bolt', lambda: union(hexbolt(12, 36), nut(12).rotate((180, 0, 0)).translate((0, 0, -20.6))), 'zinc_bolt'), at=(x0+37, b-110+q*46, zj+7.4))
# working pedestal: the outer piece on hinges under the lower platform, the inner piece on brackets on the crankcase wall between the doors; nothing of it stands on the floor
z = PED-31; zq = BX(PED); zh_ = zb_ = BX(LO)-160
runs(XPO+10, z, GEAR-2500, GEAR+2050, (GEAR-450, GEAR+450), True); runs(-4052, z, GEAR-2490, GEAR+2040, (GEAR-450, GEAR+450), True)
for a, b in ((GEAR-2500, GEAR-450), (GEAR+450, GEAR+2050)): [runs(x_, z, c, d, ()) for x_, c, d in (((-3170, a, b), ) if a < GEAR else ((-3440, a, YRG), (-3170, YRG, b)))]; runsx(a+10, z, XPO+12, -3172 if a < GEAR else -3442, (-4052,), False); runsx(b-10, z, XPO+12, -3172, (-4052,), True)
runsx(YRG+10, z, -3436, -3172, (), False)
for y, x1 in ((GEAR-2325, -3180), (GEAR-560, -3180), (GEAR+560, -3450), (GEAR+1950, -3180)): s.put(K(f'pedestal_beam_{x1-XPO-14:.0f}', lambda: yz(isec(80, 120, 9, 8), 0, x1-XPO-14), FR), at=(XPO+14, y, zq-119.6))
beam((XPO, 9158), (XPO, 13830), zb_-.3, 'hinge_girder', 100, 100); [crossbolts(XPO, y, zb_) for y in PB+[SUPO[0]-110] if 9200 < y < 13800]
zg_ = zb_-100.6; s.port('pedestal_swing', (XPO, GEAR, ZPV), (0, 1, 0), 'order', 0, 'axis on which the outer pedestal swings down once its four latches are drawn')
for y in YHI:
    s.put(K('swing_hanger', lambda: cut(union(xz(poly([(-35, 0), (35, 0), (35, zg_-ZPV-8), (-35, zg_-ZPV-8)])+circ(0, 0, 53)+circ(0, PED+420-ZPV, 84), -8, 8), box(100, 170, 14, (0, 0, zg_-ZPV-7), 1.5), *[yz(poly([(q*7, zg_-ZPV-13), (q*70, zg_-ZPV-13), (q*7, zg_-ZPV-110)][::q]), -5, 5) for q in (-1, 1)]), [cyl(24.6, 60, (0, -30, 0), 'y'), cyl(34.1, 60, (0, -30, PED+420-ZPV), 'y')]), FR), at=(XPO, y, ZPV))
    s.put(K('swing_lug', lambda: union(*[xz(CS.batch_hull([poly([(-12, -26.2), (9.7, -26.2), (9.7, -25.6), (-12, -25.6)]), circ(0, 0, 46)])+poly([(-12, -95), (9.7, -95), (9.7, -20), (-12, -20)]), q*14-5, q*14+5) for q in (-1, 1)])-cyl(24.6, 60, (0, -30, 0), 'y'), FR), at=(XPO, y, ZPV))
    s.put(K('swing_pin', lambda: union(cyl(24, 50, (0, -24, 0), 'y'), cyl(36, 6, (0, -25.6, 0), 'y'), cyl(5, 34, (0, 22.5, -17), n=8)), 'turned'), at=(XPO, y, ZPV))
    for a in (-1, 1):
        for b in (-1, 1): s.put('header_bolt', at=(XPO+a*30, y+b*76, zg_+10.4))
s.put(K('guard_bar_4540', lambda: tube(33.7, 27, 4540, (0, .5, 0), 'y', n=12), RL), at=(XPO, GEAR-2495, PED+420))
for a, b in ((GEAR-2500, GEAR-450), (YRG, GEAR+2700)): runs(-3130, z, a, b, (), True); runs(XPI-10, z, a, b, ()); runsx(a+10, z, -3128, XPI-12, (), False); runsx(b-10, z, -3128, XPI-12, (), True)
for y in (9050, 13320, 13700): cant((-wo(zq), y, zq), 180, 3126-wo(zq), slope=SLOPE, h=120, haunch=(320, 180))
y = 10764; s.put(K('pedestal_arm', lambda: union(xz(poly([(0, 0), (690, 0), (690, -100), (0, -100)]), -4, 4), box(690, 90, 10, (345, 0, -5), 1), box(690, 90, 10, (345, 0, -95), 1), box(12, 108, 360, (683, 0, 70), 1.5), xz(poly([(610, -4), (678, -4), (678, 235)]), -4, 4)), FR), at=(-3116, y, zq))      # its other end is held by the nose of the supply unit's bracket, past Y 10700: the connecting rod of the cylinder beside it swings out through the door before that
for q in (-1, 1):
    for w in (60, 200): s.put(K('arm_bolt', lambda: hexbolt(16, 38), 'zinc_bolt'), at=(-2439.4, y+q*30, zq+w), to=(-1, 0, 0)); s.port('tapped_m16', (-2425, y+q*30, zq+w), (-1, 0, 0), 'fuel', 16, 'tapped hole M16, 22 deep, in the nose of the supply unit bracket for the arm of the working pedestal')
eye = K('lifting_eye_bolt_m16', lambda: union(cyl(16, 30.5, (0, 0, -30)), cyl(35, 10, c=1), tube(63, 35, 14, (0, 0, 0)).rotate((90, 0, 0)).translate((0, 7, 38))), 'zinc_bolt')
for y in (GEAR-1762, GEAR+1250):                                                             # for a connecting rod at position 7 or 8 the outer piece (506 kg on these solids) has to go altogether: let down on its hinges, taken over by two chain hoists of half a ton between these eyes, hinge pins drawn, lowered and laid flat on the floor plates
    for T, g_ in ((mat((-4430, y, PED-81), (0, -90, 0)), 7), (mat((XPO-28, y, zg_), (180, 0, 0)), 10)): s.put(eye, T=T@mat((0, 0, .3))); s.put(K('nut_m16', lambda: nut(16), 'zinc_bolt'), T=T@mat((0, 0, -g_-.3), (180, 0, 0)))
for y in (9250, 10560, 12750, 13120):                                                        # latches: a round bar under the inner edge of the outer piece, drawn back before that piece is let down
    runner((-3128, y), (XPI-12, y), z); s.put(K('latch_guide', lambda: box(200, 60, 44, (0, 0, -22), 1.5)-cyl(28.4, 300, (-150, 0, -14.5), 'x'), FR), at=(-3026, y+25, zq+.9)); s.put(K('latch_bar', lambda: union(cyl(28, 330, (-199, 0, -14.5), 'x', c=2), cyl(10, 60, (118, 0, -70))), 'turned'), at=(-3026, y+25, zq+.9))
GRIPS += [(x, y, PZ, 125) for x in XE1 for y in TYF]                                            # no rail post before a hanger of the upper platform
# rims and slots
FLR = {LO: L3, LE: L4, UP: U, RU: R8, PZ: POD}
for z_ in (LO, LE, UP, RU):
    for g in parts_of(rimcl(z_), Polygon):
        ds = [(x, y, d) for x, y, q, d in RIMS if abs(q-z_) < 25 and g.buffer(1).contains(Point(x, y))]; c = g.centroid; g0 = affinity.translate(g, -c.x, -c.y); one = len(ds) == 1; hi_ = 30 if any(math.dist(d[:2], q) < 1 for d in ds for q in LOWR) else 94
        if g.buffer(24).difference(g.buffer(9)).intersection(FLR[z_]).area < .2*g.buffer(24).difference(g.buffer(9)).area: continue            # it passes beside the floor
        if hi_ == 30: continue                                                    # nor has the hole the pipe leaves lying level: no room for a rim under it
        hol = [rnd(x-c.x, y-c.y, d) for x, y, d in ds]; fl_ = g0.buffer(22).difference(g0.buffer(5.5) if one else unary_union(hol)); band = g0.buffer(6).difference(g0)
        s.put(K(f'deck_rim_{ds[0][2]:g}'+('' if hi_ > 30 else '_flush') if one else f'deck_rim_group_{len(ds)}_{round(c.x)}_{round(c.y)}', lambda: union(union([M.extrude(csec(q), hi_) for q in parts_of(band, Polygon)]).translate((0, 0, -30.3)), union([M.extrude(csec(q), 4) for q in parts_of(fl_, Polygon)]).translate((0, 0, .6))), RL if ds[0][2] > 300 else FR), at=(c.x, c.y, z_))
for x, y in SLOTS: s.put(K('cable_opening_rim', lambda: box(84, 226, 70, (0, 0, 5), 1.5)-box(72, 214, 99, (0, 0, 5))+(box(120, 262, 4, (0, 0, 2.6), .5)-box(83, 225, 20)), FR), at=(x, y, LO))
def CS_slot(x, L, w): return hull(cyl(w, 200, (x-L/2+w/2, -100, 0), 'y', n=20), cyl(w, 200, (x+L/2-w/2, -100, 0), 'y', n=20))
# ================================================================ the service ladder: from the floor plates to the lower crankcase doors, leant against the upper flange of the bedplate where the next door has to be opened (the maker draws such a ladder, 2516 high: Marine Installation Manual, p. 18-7)
def service_ladder():
    a = 15.; H = 2516/cos(a); w = 70; f = lambda x: M.cube((25, w, H+60)).translate((x-12.5, 0, -30))
    g = union(f(-210), f(210), *[cyl(28, 420, (-210, w/2, 250+280*i), 'x', n=12) for i in range(9)]).rotate((-a, 0, 0)).rotate((0, 0, 90))      # climbs towards -X, y -> -x
    return g.trim_by_plane((0, 0, 1), 0.).trim_by_plane((0, 0, -1), -2516.)
LFX, LFZ = MK['ladder.service']['foot'][0], MK['ladder.service']['head']; YSL = PLANES[4]+330; LA = math.degrees(math.atan((LFX-LFZ[0])/LFZ[1]))      # foot and head as on the sheet; beside the oil inlet of the bearing, in front of a relief valve's hood; its place along the engine is ours. It is not fixed: lifted aside before that door is opened
def service_ladder():
    H = LFZ[1]/cos(LA); f = lambda x: M.cube((25, 70, H+60)).translate((x-12.5, 0, -30))
    g = union(f(-210), f(210), *[cyl(28, 420, (-210, 35, 250+280*i), 'x', n=12) for i in range(9)]).rotate((-LA, 0, 0)).rotate((0, 0, 90)).trim_by_plane((0, 0, 1), 0.).trim_by_plane((0, 0, -1), -LFZ[1])      # climbs towards -X
    return cut(g, [cyl(13, 600, (LAX, -300, 2450), 'y', n=12)])
LAX = LFZ[0]-LFX+(LFZ[1]-2450)*tan(LA)-35/cos(LA)
s.put(K('service_ladder', service_ladder, 'galv'), at=(LFX, YSL, ZR+.3))
for q in (-1, 1):                                                                            # two arms hold it off the wall, a bolt through each stringer
    r_ = LFX+LAX-wo(2415)-.3; s.put(K('service_ladder_arm', lambda: union(box(r_+28, 8, 50, ((r_+28)/2, 0, 0), 1), box(8, 70, 70, (4, 0, 0), 1))-cyl(13, 40, (r_, -20, 0), 'y', n=12), 'galv'), at=(wo(2415)+.3, YSL+q*226.9, ZR+2450.3))
    s.put(K('service_ladder_arm_bolt', lambda: union(hexbolt(12, 46), nut(12).rotate((180, 0, 0)).translate((0, 0, -33.8))), 'zinc_bolt'), T=mat((LFX+LAX, YSL+q*231.1, ZR+2450.3), (-90*q, 0, 0)))
# ================================================================ lateral stays, friction type: from the receiver to the ship's side, under the upper exhaust gallery
XS, XB = 6880, 7607.6                                                                           # face of the ship's side; underside of the room's edge beam that the seat is bolted to
def seatcheeks(): return union(box(30, 516, 516, (15, 0, 0), 3), *[xz([(29, 240), (29, -240), (330, -85), (375, -40), (375, 40), (330, 85)], q*72-10, q*72+10) for q in (-1, 1)], *[box(130, 124.5, 16, (94, 0, z_)) for z_ in (-120, 120)])-cyl(71, 400, (290, -200, 0), 'y')
def ring_(d, di, a, b): return tube(d, di, b-a, (0, a, 0), 'y', n=40)
for y in (4900, 17300):                                                                         # on air's pads; none at Y -520, where the bundle of cooler 1 is drawn, nor at Y 11060, where the stair and the bundles of coolers 2 and 3 pass
    with s.frame(at=(0, y, 6150)):
        xe = 2756.; x0, x1 = xe+290, XS-290; L = x1-x0; xm = (x0+x1)/2
        s.put(K('bracing_engine_seat', lambda: cut(seatcheeks(), [cyl(26, 60, (-10, a, b), 'x', n=16) for a in (-150, 150) for b in (-200, 0, 200)]), FR), at=(xe, 0, 0))
        for a in (-150, 150):
            for b in (-200, 0, 200): T = mat((xe+30.4, a, b), (0, 90, 0)); s.bolted(24, [T], L=46); s.port('tapped_m24', (xe-.4, a, b), (1, 0, 0), 'air', 24, 'tapped hole M24 through the pad')
        s.put(K('bracing_hull_seat', lambda: union(cut(seatcheeks().rotate((0, 0, 180)), [cyl(26, 60, (-40, a, b), 'x', n=16) for a in (-150, 150) for b in (-200, 0, 200)]), box(150, 300, XB-6150+270-20, (75.2, 0, (XB-6150-20-270)/2))-box(126, 276, XB-6150+220, (75.2, 0, (XB-6150-20-270)/2)), cut(box(190, 480, 20, (95, 0, XB-6150-10), 2), [cyl(26, 60, (95+u*60, v*195, XB-6150-40), n=16) for u in (-1, 1) for v in (-1, 1)])), FR), at=(XS, 0, 0))
        [(s.bolted(24, [B_], L=60), s.put(K('nut_m24', lambda: nut(24), 'zinc_bolt'), T=B_@mat((0, 0, -33.2), (180, 0, 0)))) for B_ in [mat((XS+95+u*60, v*195, XB-6150-20.4), (180, 0, 0)) for u in (-1, 1) for v in (-1, 1)]]
        for x in (x0, x1): s.put(K('bracing_pin', lambda: union(cyl(70, 192, (0, -96, 0), 'y', c=3), cyl(100, 14, (0, -96.4, 0), 'y', c=2)), 'turned'), at=(x, 0, 0)); s.put(K('bracing_pin_ring', lambda: ring_(100, 70.4, 82.4, 95.6), 'turned'), at=(x, 0, 0))
        m = L*.62
        s.put(K('bracing_inner_girder', lambda: cut(union(ring_(150, 60, -61, 61), box(m-40, 26, 220, (40+(m-40)/2, 0, 0), 4)), cyl(71, 200, (0, -100, 0), 'y'), *[CS_slot(xm-x0+q*170, 170, 40) for q in (-1, 1)]), FR), at=(x0, 0, 0))
        s.put(K('bracing_outer_girder', lambda: cut(union(*[ring_(150, 60, *((17, 61) if q > 0 else (-61, -17))) for q in (-1, 1)], *[box(m-40, 20, 220, (-40-(m-40)/2, q*27, 0), 4) for q in (-1, 1)], box(160, 34.4, 220, (-140, 0, 0), 3)), cyl(71, 200, (0, -100, 0), 'y'), *[cyl(39, 200, (xm-x1+q*170, -100, 0), 'y') for q in (-1, 1)]), FR), at=(x1, 0, 0))
        for q in (-1, 1): s.put(K('bracing_shim', lambda: cut(box(620, 3.4, 200, (0, 0, 0)), [cyl(39, 60, (r*170, -30, 0), 'y') for r in (-1, 1)]), 'brass'), at=(xm, q*15.05, 0))
        for q in (-1, 1):
            s.put(K('bracing_clamp_bolt', lambda: union(cyl(36, 205, (0, -88, 0), 'y', c=2), ring_(80, 35, -45.6, -37.6), M.extrude(circ(0, 0, 63.5, 6), 22).rotate((90, 0, 0)).translate((0, -45.4, 0))), 'black_bolt'), at=(xm+q*170, 0, 0))
            for n in range(4): s.put(K('bracing_disc_spring', lambda: lathe([(18.6, 0), (40, 3.4), (40, 7.4), (18.6, 4)], 40).rotate((-90, 0, 0)), 'turned'), at=(xm+q*170, 37.3+(n//2)*15+(0 if n % 2 == 0 else 15)+.2*n, 0), rot=(0, 0, 0 if n % 2 == 0 else 180))
            s.put(K('bracing_clamp_nut', lambda: union(ring_(80, 36.4, 0, 8), (M.extrude(circ(0, 0, 63.5, 6), 29)-cyl(36.4, 60, (0, 0, -5))).rotate((-90, 0, 0)).translate((0, 8, 0))), 'black_bolt'), at=(xm+q*170, 68.2, 0))
# ================================================================ lamps
for i, y in enumerate(CYL):                                                                   # one per cylinder beside the edge channel, clear of the brackets
    if not SUPO[0]-600 < y < SUPO[1]+600: edge_lamp(-3732, y, LO-31, 1)
    edge_lamp(XF+10, y, UP-31, 1)
for y in [q for a_, b_ in WL for q in cells(a_, b_, 1700)[1:-1]]: edge_lamp(3988, y, LE-31, 1)
for a_, b_ in WK[1:4]: edge_lamp(XE-10, (a_+b_)/2, UP-31, -1)
for y in TC_Y: edge_lamp(XE-10, y+450, UP-31, -1)
for t in TC_Y: lampmast((XE, t-1300, UP), 180, 2500, 800)
for y in (2500, 10600, 14300, 23300): lampmast((XF, y, UP), 0, 2500, 800)                   # the way before the rail unit's box
for x in (-2040, 2230, 4600):
    for ya, u in ((YF, 1), (YDU, -1)): lamp(x, ya+u*38, UP-31-100.4, 'x', drop=130)
# conduit along the galleries, clipped to the edge channels, feeding the lamps
SADDLES = []; P1 = [YA2]+PLANES[1:-1]+[YB2]
for x, zz in ((-3702.5, LO-57.5), (XF+39.5, UP-57.5), (4017.4, LE-57.5), (XE-39.5, UP-57.5)):
    for a, b in zip(P1, P1[1:]):
        if zz < LO and SUPO[0] < (a+b)/2 < SUPO[1] or abs(zz-LE) < 90 and not any(a_ <= a and b <= b_ for a_, b_ in WL): continue
        s.put(K(f'lamp_conduit_{b-a:.0f}', lambda: tube(25, 20, b-a-2, (0, 1, 0), 'y', n=10), 'galv'), at=(x, a, zz)); SADDLES += [(x, a, b-a, q, zz) for q in (.2, .5, .8)]
# ================================================================ tools and fittings
def R(x, y, z_, a=0):
    ch = any(c_ and abs(zp-z_) < 1 and 0 < (np.linalg.inv(T)@np.array([x, y, z_, 1]))[0] < X and 0 < (np.linalg.inv(T)@np.array([x, y, z_, 1]))[1] < Y for T, q, X, Y, c_, zp in PANELS); return mat((x, y, z_+(1.8 if ch else .4)), (0, 0, a))
# on a rail that runs along Y at the outer edge x: things hang on its inside. face = +1: engine lies towards +X
def onrail(x, y, z_, a): return mat((x+(-RAIL_OUT if a > 0 else RAIL_OUT), y, z_), (0, 0, a))
TAKEN = []
def spot(x, y, z_, a, w):
    """the nearest place along the edge where w mm of rail are free of the neighbours and of what hangs there already"""
    for q in sorted(np.arange(-5000, 5001, 60), key=abs):
        if not any(abs(a_[0]-x) < 1 and abs(d_[0]) < .01 and abs(z__-z_) < 1 and min(a_[1], (a_+d_*l_)[1])+40 < y+q-w/2 and y+q+w/2 < max(a_[1], (a_+d_*l_)[1])-40 for a_, d_, l_, z__, _ in POSTS): continue      # there must be a rail
        lo, hi = np.array([x+(0 if a > 0 else -260), y+q-w/2, z_+8]), np.array([x+(260 if a > 0 else 0), y+q+w/2, z_+1100])
        if len(NB.hits(lo, hi)) or any(abs(h[0]-x) < 340 and abs(h[3]-z_) < 1 and abs(h[1]-y-q) < w/2+70 for h in THRU) or any(abs(z_-u[1]) < 1 and (x < 0) == (u[0] < 0) and abs(y+q-u[2]) < (w+u[3])/2+30 for u in TAKEN): continue
        TAKEN.append((x, z_, y+q, w)); return onrail(x, y+q, z_, a)
    if x == -3300 and w > 400: return spot(LX[0], y, z_, a, w)                                                # then on the outer edge of a landing
    print('  no room at the rail', x, y, z_, w); return None
TAKEN += [(XF, UP, 20000, 1200), (XF, UP, 1700, 1200), (XF, UP, 9900, 1500), (XF, UP, 21400, 1450), (XF, UP, -1640, 700)]+[(XF, UP, q, 480) for q in (2500, 10600, 14300, 23300)]
for y in (3000, 12600, 22600):
    T = spot(XF, y, UP, 90, 1130)
    if T is not None: toolrack(T)
for x, y, z_ in ((XF, 1500, LO), (XF, 15500, LO), (XF, 1000, UP), (XF, 10500, UP), (XF, 18300, UP), (XRU, 4200, RU), (XRU, 20860, RU), (XE, 8000, LE), (XE, 20700, LE), (XE, 7300, UP), (XE, 20100, UP)):
    T = spot(x, y, z_, 90 if x < 0 else -90, 520)
    if T is not None: extinguisher(T@mat((-140, 0, 0))); sign(T@mat((120, 0, 0)), 200, 200, 'paint_red')
for x, y, z_ in ((XF, 3500, LO), (XF, 17000, LO), (XF, 11700, UP), (XRU, 3400, RU), (XRU, 12400, RU)):
    T = spot(x, y, z_, 90, 440)
    if T is not None: sign(T, 420, 260)
for n, (x, zl, ys) in enumerate(((XF, LO, (500, 22900)), (XF, UP, (7000, 22000)), (XRU, RU, (-300, 13400)))):
    for y in ys:
        T = spot(x, y, zl, 90, 560)
        if T is not None: levelplate(T, n+1)
tensionpump(R(-4180, 9900, UP, 80)); chest(R(-4350, 20000, UP, 90)); chest(R(-4350, 1700, UP, 90))
for i, (x, y) in enumerate(((-4400, -1800), (-4400, -1470), (-4060, -1800), (-4060, -1470))): jack(R(x, y, UP, 37*i))
s.put(K('spill_tray', lambda: cut(box(1320, 690, 130, (0, 0, 65), 3), box(1312, 682, 130, (0, 0, 70)))+union(*[box(1312, 40, 100, (0, q, 50)) for q in (-200, 0, 200)]), 'galv'), T=R(-4200, 21400, UP, 90))
for q, m in ((-320, 'steel'), (320, FR)): drum(R(-4200, 21400+q, UP+100.4), m)
# step along the covers on the exhaust side: footing for the shut-off valves of the cooling water; carried by the brackets that hold the water main (exhaust's block_bracket, X 1072..1160). Assumed; no room for a rail, the pipes cross 330 above it
SB = [PLANES[0]+150]+[y+150 for y in PLANES[1:-1]]+[PLANES[-1]-150]; ZS = 8521
for y in SB:
    for q in (-1, 1): s.put(K('step_arm', lambda: cut(box(346, 10, 70, c=1), [cyl(17, 40, (x, -20, 0), 'y', n=10) for x in (3.5, 119.5)]), FR), at=(1055, y+q*57.6, 8425))
    for x in (1058.5, 1174.5): s.put(K('step_clamp_bolt', lambda: union(cyl(16, 172, (0, 0, -150), n=12), hexbolt(16, 4), nut(16).rotate((180, 0, 0)).translate((0, 0, -125.6))), 'zinc_bolt'), at=(x, y+62.9, 8425), rot=(-90, 0, 0))
SE = [-872]+SB+[23592]
for a, b in zip(SE, SE[1:]):
    for x in (909, 1199): BEAR.append((x, a+10, b-10, ZS-31)); s.put(K(f'step_bearer_{b-a}', lambda: box(40, b-a-1, 29.6, (0, (b-a)/2, 14.8), 2), FR), at=(x, a, 8460.6))
    u, v = a+(0 if a == SE[0] else 66), b-(0 if b == SE[-1] else 66); n = max(1, round((v-u)/780)); l = round((v-u)/n)
    for i in range(n):
        for g in polys(clear(sbox(884, u+l*i, 1224, u+l*i+l-3), ZS)):                              # round the brackets, pipes and valves that come up through it
            gx, gy = g.bounds[:2]; g = affinity.translate(g, -gx, -gy).simplify(.5); PANELS.append((mat((gx, gy, ZS)), g, *g.bounds[2:], False, ZS)); s.put(K('step'+str(sorted(set((round(p[0]), round(p[1])) for p in g.exterior.coords)))+str(len(g.interiors)), lambda: grate(g), GR, f"step_grating_{sum(k.startswith('step_grating') for k in s.P)+1}"), at=(gx, gy, ZS))
for y in PB:
    s.port('tray_seat_deck_3', (-3300, y, z3), (0, 0, 1), 'wiring', 0, 'top flange 90 wide of a bracket under the upper platform, free from X -4300 to -2900'); s.port('pipe_hanger_deck_3', (-3300, y, z3-160), (0, 0, -1), 'pipes', 0, 'bottom flange 90 wide, 10 thick, X -4300 to -2850')
    s.port('rail_unit_seat', (-2000, y, z3), (0, 0, 1), 'fuel', 0, 'top flange 90 wide of the bracket under the rail unit, free from X -2690 to -1200, 132 below the floor'); s.port('rail_unit_wall_post', (-2744, PB4[PB.index(y)], 7600), (-1, 0, 0), 'fuel', 0, 'post 48 x 56 at the front of the box from Z 6868 to 8390: walls, louvres and doors are bolted to it')
    if not SUPO[0] < y < SUPO[1]: s.port('tray_seat_deck_2', (-2300, y, zb), (0, 0, 1), 'wiring', 0, 'top flange 90 wide of a bracket under the lower platform, free from X -4300 to -1500'); s.port('pipe_hanger_deck_2', (-3300, y, zb-160), (0, 0, -1), 'pipes', 0, 'bottom flange 90 wide, 10 thick, X -4400 to -2000')
for y in QX: s.port('tray_seat_deck_1_exhaust', (3000, y, zb4), (0, 0, 1), 'wiring', 0, 'top flange 90 wide of a bracket under the exhaust-side lower platform, free from X 2600 to 5700')
def boxes_now():
    B = {k: (v[0].min(0), v[0].max(0)) for k, v in s.P.items()}; lo, hi = [], []
    for n, T, _ in s.I: a, b = B[n]; c, h = T[:3, :3]@((a+b)/2)+T[:3, 3], np.abs(T[:3, :3])@((b-a)/2); lo.append(c-h); hi.append(c+h)
    return np.array(lo), np.array(hi)
def saddles():
    """conduit saddles in the edge channels, beside the nuts of the rail posts"""
    lo, hi = own_boxes(('grating', 'chequer', 'runner_', 'lamp_conduit_'))
    for x, a, L, q, zz in SADDLES:
        for e in sorted(range(-240, 241, 30), key=abs):
            y = a+L*q+e; l, h = np.array([x-23, y-13, zz-17]), np.array([x+23, y+13, zz+17])
            if a+20 < y < a+L-20 and not ((lo < h).all(1) & (hi > l).all(1)).any() and any(abs(R_['p'][0]-R_['q'][0]) < 1 and 20 < abs(R_['p'][0]-x) < 40 and abs(R_['zt']-zz-26.5) < 1 and min(R_['p'][1], R_['q'][1])+20 < y < max(R_['p'][1], R_['q'][1])-20 for R_ in RUNS): break
        else: continue
        s.put(K('conduit_saddle', lambda: union(tube(32, 26.6, 20, (0, -10, 0), 'y', n=10), box(8.4, 20, 5, (-18.2, 0, 0))), 'galv'), at=(x, y, zz), rot=(0, 0, 0 if x < 0 or x < 5000 else 180))
def prune():
    """an angle cleat stays only where nothing else stands in its place"""
    lo, hi = boxes_now(); M_ = {}; drop = set(); ids = [i for i, q in enumerate(s.I) if q[0] == s.auto['runner_cleat']]
    def sol(n):
        if n not in M_: M_[n] = solid(*s.P[n][:2])
        return M_[n]
    for i in ids:
        own_ = next(j for j in range(i, -1, -1) if s.I[j][0].startswith('runner_') and s.I[j][0] not in (s.auto['runner_cleat'], s.auto['runner_bolt'])); mine = {i, i+1, i+2, own_}; bad = False
        for k in (i, i+1, i+2):
            m = sol(s.I[k][0]).transform(s.I[k][1][:3])
            for j in np.where((lo < hi[k]).all(1) & (hi > lo[k]).all(1))[0]:
                n = s.I[j][0]
                if j in mine or j in drop or n.startswith(('grating', 'chequer', 'gallery_bracket', 'top_beam', 'lamp_conduit')) or (k > i and n.startswith(('end_', 'landing_', 'gallery_foot', 'draw_', 'stair_stringer'))): continue
                if (sol(n).transform(s.I[j][1][:3]) ^ m).volume() > 40: bad = True; break
            if not bad:
                for j in NB.hits(lo[k], hi[k]):
                    b = NB.body(j)
                    if b is not None and (b ^ m).volume() > 40: bad = True; break
            if bad: break
        if bad: drop |= {i, i+1, i+2}
    s.I = [q for i, q in enumerate(s.I) if i not in drop]; print(len(drop)//3, 'of', len(ids), 'cleats left out')
def cope(rules):
    """cut-outs in light steel where something heavier passes. rules: (globs of the light, globs of mine that pass, regular expression for what passes of the neighbours', air)"""
    import re, fnmatch, collections
    lo, hi = boxes_now(); M_ = {}; hit = lambda n, g: any(fnmatch.fnmatchcase(n, q) for q in g); need = collections.defaultdict(dict); nm = np.array([q[0] for q in s.I]); kinds = sorted(set(nm))
    def sol(n):
        if n not in M_: M_[n] = solid(*s.P[n][:2])
        return M_[n]
    for light, own_, nb, air in rules:
        L = [i for i in range(len(nm)) if hit(nm[i], light)]; hv = np.isin(nm, [k for k in kinds if own_ and hit(k, own_)])
        for i in L:
            a, R = sol(nm[i]), np.linalg.inv(s.I[i][1])
            C = [(nm[j], R@s.I[j][1], None) for j in np.where(hv & (lo < hi[i]).all(1) & (hi > lo[i]).all(1))[0] if j != i]
            if nb: C += [(f'{NB.K[NB.k[j]][0]}.{NB.k[j]}', R@NB.T[j], j) for j in NB.hits(lo[i], hi[i]) if re.search(nb, NB.K[NB.k[j]][0]+'.'+NB.K[NB.k[j]][1])]
            for n, Q, j in C:
                b = (sol(n) if j is None else NB.body(j).transform(np.linalg.inv(NB.T[j])[:3]) if NB.body(j) is not None else None)
                if b is None: continue
                b = b.transform(Q[:3]); x = a ^ b
                if x.is_empty() or x.volume() < 25 or 2*x.volume()/x.surface_area() < .12: continue
                need[i][(n, tuple(np.round(Q[:3].ravel(), 1)))] = (b, air)
    G = collections.defaultdict(list); made = 0
    for i, h in need.items(): G[(nm[i], frozenset(h))].append(i)
    for (n, h), js in sorted(G.items(), key=lambda q: -len(q[1])):
        c = [b.translate(d) for b, g in need[js[0]].values() for d in ((0, 0, 0), (g, 0, 0), (-g, 0, 0), (0, g, 0), (0, -g, 0), (0, 0, g), (0, 0, -g))]; b = cut(sol(n), c); V = sol(n).volume(); P = [w for w in b.decompose() if w.volume() > .04*V]
        if not P: print('  nothing left of', n); continue
        made += 1; q = 101
        while f'{n}_h{q}' in s.P: q += 1
        s.part(f'{n}_h{q}', union(P) if len(P) > 1 else P[0], s.P[n][2])
        for j in js: s.I[j] = (f'{n}_h{q}', *s.I[j][1:])
    print('coped', len(need), 'pieces,', made, 'new kinds')
def flanged():
    """a foot's bolt that comes down on a channel goes through its flange: no plate there, the nut sits under the flange; one that would meet the web is told"""
    out, n = [], 0
    for i, (k, T, *_) in enumerate(s.I):
        if not k.startswith('deck_bolt_plate_m'): continue
        x, y, z = T[:3, 3]; zt = z-.2
        for R_ in RUNS:
            if abs(R_['zt']-zt) > 1: continue
            d = R_['q']-R_['p']; L = np.linalg.norm(d); d = d/L; v = np.array([x, y])-R_['p']; a, f = v@d, v@R_['f']
            if not (-26 < a < L+26 and -26 < f < R_['b']+26): continue
            D = float(k.rsplit('m', 1)[1])
            if 0 < a < L and 7+D*.95 < f < R_['b']-D*.6: out.append(i); s.I[i+1][1][2, 3] = zt-7.3; n += 1; break
            print('  deck bolt beside a channel', np.round([x, y, z]), 'along', round(a), 'of', round(L), 'across', round(f, 1))
    for i in reversed(out): s.I.pop(i)
    print(n, 'deck bolts through a flange')
posts(); saddles(); flanged(); prune(); clips()
for T, q, X, Y, ch, z in PANELS:                                    # the short end piece of the step has no room for a saddle over two bars and its band: flat clips
    if abs(z-ZS) < 1 and 77 < Y < 116.2 and not any(k_[0] == 'grating_clip' and abs(k_[1][2][3]-z) < 5 and 0 < k_[1][0][3]-T[0, 3] < X and 0 < k_[1][1][3]-T[1, 3] < Y for k_ in s.I):
        for x in (31.5, X-31.5): py = gaps_of(X, Y)[0]+34; s.put(K('grating_clip_short', lambda: box(24, 56, 4.2, (0, 0, 2.1), .6)-cyl(9, 20, (0, 0, -5)), GR), T=T@mat((x, py, .3))); s.put(K('panel_screw_m8', lambda: None, 'zinc_bolt'), T=T@mat((x, py, .6)))
cope(((('runner_[0-9]*', ), ('post_[0-9]*', 'gallery_foot_bracket*', 'gallery_bracket*', 'end_beam*', 'rider_beam*', 'stair_head_bolt', 'post_bolt_beam', 'inner_post_[0-9]*'), r'wiring\.(cable|grating_bar|nut|conduit)|fuel\.valve|frame\.end_wall_rib', 1.),
      (('landing_beam*', 'spacer_post', 'landing_cross_beam*'), ('spacer_post', 'stair_tread*', 'stair_stringer*') , None, 1.), (('top_post', ), ('spacer_post', ), None, 1.),
      (('end_cross_beam*', 'rider_beam*'), ('gallery_bracket*', ), None, .8), (('hoist_seat_bearer*', ), ('runner_[0-9]*', 'lamp_conduit_[0-9]*', 'nut_m16'), r'wiring\.', 1.), (('step_bearer*', 'step_arm'), (), r'wiring\.|exhaust\.block', .8),
      (('stair_stringer*', ), ('runner_bolt', 'landing_beam*'), None, 1.), (('ladder_stringer*', 'kick_strip*', 'deck_rim*', 'cover_grab_rail', 'stair_post_[ab]'), ('deck_bolt_m*', 'stair_post_bolt'), None, .5),
      (('lamp_housing', ), ('lamp_bolt', 'nut_m10'), None, .5), (('knee_rail_bend*', ), ('stair_post_*', 'knee_rail_cap'), None, .5), (('top_rail_cap', ), ('top_rail_bend*', 'stair_rail*'), None, .4), (('stair_rail*', ), ('top_rail_bend*', ), None, .4),
      (('extinguisher_hose', ), ('extinguisher_valve', ), None, .3), (('pump_handle', ), ('pump_block', ), None, .3), (('stud_tensioner', ), ('tensioner_handle', ), None, .3), (('gauge_case*', ), ('gauge_stem*', ), None, .3),
      (('gallery_bracket*', ), (), r'fuel\.(riser_bracket|saddle|flange|servo|hex|cap)|frame\.(end_wall_rib|weld_|hex_m)', 3.), (('chequer_panel*', ), ('toe_board_lug', 'stair_stringer*'), None, .4), (('stair_rail*', ), ('stanchion', ), None, .4), (('tool_chest_lid', ), ('chest_hinge', ), None, .4), (('toe_board_*', ), ('post_socket', 'lift_out*', 'stanchion', 'lamp_mast_[0-9]*'), None, 1.), (('conduit_tee', ), ('lamp_lead*', 'nut_m16', 'runner_*'), None, .4)))
def drop_airy():
    """five screws behind which the block or the end wall has no metal for a thread are left out, with the holes asked for them: two of the six of one bracket at the gear bay (four hold: about 70 kN each with 4 kN on a square metre, reckoned by hand), one of the four of a strut foot, and one at the edge of an end wall on each of two brackets"""
    L = [('wall_bolt_m20', (-1186.9, 11244, 6880)), ('wall_bolt_m20', (-1186.9, 11106, 6880)), ('strut_foot_bolt', (-1183.2, 10832, 5017))]+[('wall_bolt_m20', (1319, y, 3950)) for y in (-1048.9, 23806.9)]; n = 0
    for k, p in L:
        g = [i for i, q in enumerate(s.I) if q[0].startswith(k) and (np.abs(q[1][:3, 3]-p) < (2.5, 9, 2.5)).all()]
        if len(g) != 1: print('  no such screw to leave out', k, p); continue
        a, z = s.I[g[0]][1][:3, 3], s.I[g[0]][1][:3, 2]; s.I.pop(g[0]); m = len(s.ports); n += 1
        s.ports[:] = [q for q in s.ports if not (q['name'].startswith('tapped') and np.linalg.norm(np.cross(np.array(q['at'])-a, z)) < 2 and abs((np.array(q['at'])-a)@z) < 40)]
        if len(s.ports) != m-1: print('  ports taken with it:', m-len(s.ports), k, p)
    print(n, 'screws without metal behind them left out')
UPPER = dict(cap_m12_34=(12, -34, -8.5), panel_screw_m8=(8, -47.6, -30.9))          # screws into my own steel: air round them down to the seam, below it a hole of their own size
APART = dict(stair_tread_bolt=(12, 20), girder_bolt=(16, 17.6), strut_bolt=(20, 18), runner_bolt=(12, 16), header_bolt=(16, 21), runway_bolt=(16, 22), splice_bolt=(16, 33.4), splice_bolt_short=(16, 21.2), post_foot_bolt=(12, 22.9), beam_bolt=(12, 18.9), landing_post_bolt=(12, 20.6), service_ladder_arm_bolt=(12, 33.8), step_clamp_bolt=(16, 125.6))
def bodies_():
    M_ = {}
    def body(i):
        n = s.I[i][0]
        if n not in M_: M_[n] = solid(*s.P[n][:2])
        return M_[n].transform(s.I[i][1][:3])
    return body
def off_the_web():
    """a hook bolt whose jaw meets the web or end of a channel is left out with its clip; a lug of a toe board whose bolt was cut to pass a rail post moves aside with it"""
    body = bodies_(); lo, hi = boxes_now(); drop = set(); m = 0
    for i, q in enumerate(s.I):
        if q[0] != 'grating_clip_bolt': continue
        for j in np.where((lo < hi[i]).all(1) & (hi > lo[i]).all(1))[0]:
            if s.I[j][0].startswith('runner_') and not s.I[j][0].startswith(('runner_bolt', 'runner_cleat')) and (body(j) ^ body(i)).volume() > 50:
                drop |= {i}|({i-1} if s.I[i-1][0].startswith(('grating_clip', 'floor_plate_washer')) else set())
    for i, q in enumerate(s.I):
        if not q[0].startswith('toe_board_bolt'): continue
        if not q[0].startswith('toe_board_bolt_h'):                                   # and the ones whose head could not be drawn past a post
            w_ = cyl(17.5, 24, (0, 0, .5)).transform(np.ascontiguousarray(q[1][:3])); b_ = w_.bounding_box()
            if not any(s.I[j][0].startswith(('post_socket', 'stanchion', 'lift_out')) and s.I[j][0] != 'stanchion_bolt' and (body(j) ^ w_).volume() > 15 for j in np.where((lo < np.array(b_[3:])).all(1) & (hi > np.array(b_[:3])).all(1))[0]): continue
        l = min((j for j, e in enumerate(s.I) if e[0].startswith('toe_board_lug')), key=lambda j: np.linalg.norm(s.I[j][1][:3, 3]-q[1][:3, 3])); d = s.I[l][1][:3, 1]; P_ = [e[1][:3, 3] for e in s.I if e[0].startswith(('post_socket', 'stanchion', 'lift_out')) and e[0] != 'stanchion_bolt']
        v = max((-60, 60), key=lambda v: min(np.linalg.norm((p-q[1][:3, 3]-v*d)[:2]) for p in P_)); M1 = np.eye(4); M1[:3, 3] = v*d
        for j in (i, l): e = s.I[j]; s.I[j] = (re.sub(r'(_h\d+)+$', '', e[0]) if j == i else e[0], M1@e[1], e[2])
        m += 1
    s.I = [q for i, q in enumerate(s.I) if i not in drop]; print(len(drop), 'pieces of clips on a web left out;', m, 'lugs of toe boards moved aside')
def slots():
    """in a floor plate every hook bolt stands at the end of a slot 26 wide and 48 long, wide enough for its jaw; under the strap that covers it the plate is flat"""
    lo, hi = boxes_now(); H_ = [q[1] for q in s.I if q[0].startswith('grating_clip_flat')]; n = 0; new = {}
    for i, q in enumerate(s.I):
        if not q[0].startswith('chequer_panel'): continue
        inv = np.linalg.inv(q[1]); P_ = [inv@h for h in H_ if (lo[i]-[0, 0, 5] < h[:3, 3]).all() and (hi[i]+[0, 0, 5] > h[:3, 3]).all()]
        if not P_: continue
        key = (q[0], tuple(sorted((round(m[0, 3], 1), round(m[1, 3], 1), round(m[0, 0])) for m in P_)))
        if key not in new: b = cut(solid(*s.P[q[0]][:2]), *[union(bx((-41, -13, -9), (7, 13, 9)), bx((-47, -18, .01), (16, 18, 9))).transform(np.ascontiguousarray(m[:3])).translate((0, 0, -.3)) for m in P_]); new[key] = K(f'{q[0]}_slot{len(new)+1}', lambda: b, *s.P[q[0]][2:3])
        s.I[i] = (new[key], q[1], q[2]); n += len(P_)
    print(n, 'slots for', len(H_), 'hook bolts in', len(new), 'kinds of floor plate')
def tie_runners():
    """both ends of every floor channel are tied. On a bracket or beam the bolt goes down through its flange, clear of web and stiffener. At an end that only meets another channel or a joist, a plate 10 thick under both lower flanges takes one bolt from each: the angle cleat that stood there had joined the channel to itself"""
    body = bodies_(); lo, hi = boxes_now(); nm = [q[0] for q in s.I]; n0 = len(nm); T_ = [q[1] for q in s.I]; drop = set(); add = []; say = {}; miss = {}
    tell = lambda k: say.__setitem__(k, say.get(k, 0)+1)
    RU = [i for i in range(n0) if re.match(r'runner_\d', nm[i])]; CL = [i for i in range(n0) if nm[i].startswith('runner_cleat')]; JO = [i for i in range(n0) if nm[i].startswith('lid_joist')]; at_c = np.array([T_[i][:3, 3] for i in CL])
    SOFT = r'grating|chequer|nut|runner_|lamp|conduit|floor_plate|toe|kick|cable|stanchion|\w*bolt|cap_m|hex_m|panel_screw|bead|\w*clip'
    near = lambda a, b, skip=(): [j for j in np.where((lo < b).all(1) & (hi > a).all(1))[0] if j not in skip and j not in drop]
    MADE = []                                                                        # what this step has put in so far: number, solid
    def blocked(m, skip, but=()):
        b = m.bounding_box(); a, e = np.array(b[:3]), np.array(b[3:])
        for w, g in MADE:
            if w in but: continue
            q = g.bounding_box()
            if all(q[k] < e[k] and q[k+3] > a[k] for k in range(3)) and (g ^ m).volume() > 15: return 'made before'
        return next((nm[j] for j in near(a, e, skip) if (body(j) ^ m).volume() > 15), None) or next(('.'.join(NB.K[NB.k[j]][:2]) for j in NB.hits(a, e) if (g := NB.body(j)) is not None and (g ^ m).volume() > 15), None)
    ring_ = tube(21, 13.8, 1, (0, 0, 0)); full = ring_.volume()
    def seat(j, p, z): return (body(j) ^ ring_.translate((p[0], p[1], z))).volume()/full
    LINES = []                                                                       # where a bolt may stand in a lower flange: piece, start, direction, length
    for j in RU: A = T_[j]; b = s.P[nm[j]][0]; LINES.append((j, A[:3, 3]-A[:3, 0]*(-b[:, 0].min()/2+4), A[:3, 1], b[:, 1].max(), 7.15))
    for j in JO: A = T_[j]; LINES += [(j, A[:3, 3]+A[:3, 1]*17.4*q, A[:3, 0], 1902., 8.15) for q in (-1, 1)]
    def bare(i, p, z0): add.append((s.auto['runner_bolt'], mat((p[0], p[1], z0+7.15)), 0)); done.append((p, i)); MADE.append((0, union(cyl(22, 8.5, (p[0], p[1], z0+7.6)), cyl(22, 12, (p[0], p[1], z0-28)))))
    done = []; plates = []; open_ = []; kept = set(); again = set(); angles = []; axes_ = []
    for turn, (i, p0, d, L, tf) in [(k_, l_) for k_ in (0, 1) for l_ in LINES[:len(RU)]]:
        if turn and not drop: drop = {c+k_ for c in CL if c not in kept for k_ in range(3)}
        if nm[i].startswith('runner_268'): continue                                     # the deep edge girders have their own bolts in brackets and posts
        A = T_[i]; z0 = A[2, 3]; got = 0; wide = s.P[nm[i]][0][:, 0].min()
        for end, sg in ((0., 1), (L, -1)):
            e = p0+d*end; k = next((c for c, q in zip(CL, at_c) if c not in drop and np.abs(q-(A@np.array([-11.8, end+sg*40, 7.3, 1]))[:3]).max() < 2), None); tri = () if k is None else (k, k+1, k+2)
            a_ = np.minimum(e-60, e+d*sg*90-60); b_ = np.maximum(e+60, e+d*sg*90+60); a_[2], b_[2] = z0-3, z0-.1; probe = (box(-wide, 90, 2.5, (wide/2, end+sg*45, -1.6))).transform(A[:3])
            S = [j for j in near(a_, b_, {i}) if not re.match(SOFT, nm[j]) and (body(j) ^ probe).volume() > 1500]
            if S and turn and (i, end) not in again: continue
            if turn: S = []
            if S:
                best = None
                for y in (22, 24, 20, 27, 31, 36, 41, 50, 60, 70, 80):
                    for dx in (0, 4, 8, 11, -2) if k is not None else (9, 5, 13, 1, 17, 20):
                        p = (A@np.array([-38+dx, end+sg*y, 0, 1]))[:3]
                        if max(seat(j, p, z0-5) for j in S) < .93 or seat(i, p, z0+3) < .93 and not nm[i].startswith('runner_100_h'): continue
                        if any((body(j) ^ cyl(24, 13, (p[0], p[1], z0-29.5))).volume() > 1 for j in S): continue
                        if k is None and blocked(union(cyl(22, 8.5, (p[0], p[1], z0+7.6)), cyl(23, 11, (p[0], p[1], z0-28))), {i, *S}): continue
                        c = y+9 if y < 31 else y; best = (p, c); break
                    if best: break
                if best and k is None: p = best[0]; bare(i, p, z0); tell('bolted down to its seat, no cleat')
                elif best:
                    p, c = best; M = T_[k].copy(); M[:3, 3] = (A@np.array([-11.8, end+sg*c, 7.3, 1]))[:3]; s.I[k] = (s.I[k][0], M, s.I[k][2]); s.I[k+1] = (s.I[k+1][0], A@mat((.3, end+sg*c, 45.5), (0, 90, 0)), s.I[k+1][2]); q = s.I[k+2]; B = q[1].copy(); B[:2, 3] = p[:2]; s.I[k+2] = (q[0], B, q[2]); got += 1; kept.add(k); tell('bolted down to its seat')
                else: again.add((i, end)); miss.setdefault('no place for the bolt on the seat, tied otherwise', []).append((nm[i], e.round().tolist(), nm[S[0]]))
                continue
            if not turn: continue
            if any(np.hypot(q[0]-e[0], q[1]-e[1]) < 75 and abs(q[2]-z0) < 1 and w == i for q, w in done): got += 1; drop |= set(tri); tell('tied by the plate of its neighbour'); continue
            best = None; why = {}
            for y in (28, 34, 42, 50, 60, 75, 90, 110, 130, 155):
                p1 = p0+d*(end+sg*y)
                if seat(i, p1, z0+3) < .93: why['own'] = 1; continue
                W = []
                for (j, r0, r, Lj, tj) in LINES:
                    if j == i or abs(r0[2]-z0) > 6.5: continue
                    for u in {float(np.clip((p1-r0)@r+v, 24, Lj-24)) for v in (0, 9, -9, 20, -20, 32, -32, 45, -45, 60, -60, 85, -85, 110, -110)}:
                        p2 = r0+r*u; g = np.linalg.norm((p2-p1)[:2])
                        if 26 < g < 185:
                            if seat(j, p2, r0[2]+3) > .93: W.append((g, j, p2, tj))
                            else: why['its '+nm[j]] = round(seat(j, p2, r0[2]+3), 2)
                for g, two, j, p2, tj in sorted(((w[0], u_, *w[1:]) for w in W for u_ in ((1, 0) if L < 400 else (0,))), key=lambda w: (-w[1], w[0])):
                    old = next((q for q in plates if q['j'] == j and np.linalg.norm(q['p2']-p2) < 52), None)
                    if old is not None: p2 = old['p2']; 
                    if np.linalg.norm((p2-p1)[:2]) < 26 or old is not None and any(np.linalg.norm((q-p1)[:2]) < 26 for q in old['P']): continue
                    if old and abs(min(old['P'][0][2], p2[2])-min(z0, p2[2])) > .3: continue
                    more = [p0+d*(end+sg*(y+52))] if L < 400 and two else []        # a stub that may end free is held by two bolts
                    pts = [*(old['P'] if old else [p2]), p1, *more]; zl = min(q[2] for q in pts); R_ = np.array([[d[0], -d[1], 0], [d[1], d[0], 0], [0, 0, 1.]]); sq = lambda q, h_, z_: box(50, 50, h_, (0, 0, 0), 1).transform(np.ascontiguousarray(np.column_stack([R_, [q[0], q[1], z_]])))
                    if any(seat(i, q, z0+3) < .93 for q in more): continue
                    pl = union(hull(*[sq(q, 10, zl-5.15) for q in pts]), *[sq(q, 9, zl-.65+(q[2]-zl-1)/2-(9-(q[2]-zl+1))/2+.5) for q in pts if q[2]-zl > 1])          # under the shallower channel the plate has a pad
                    room = union(pl, *[cyl(23, 19, (q[0], q[1], zl-29.4)) for q in pts], *[cyl(23, 9, (q[0], q[1], q[2]+7.6)) for q in (p1, *more, *(() if old else (p2,)))])
                    b_by = blocked(room, {i, j, *(old['own'] if old else ())}, (id(old),) if old else ())
                    if b_by: why[b_by] = why.get(b_by, 0)+1; continue
                    best = (j, p1, p2, tj, pl, old, more, room); break
                if best: break
            if best:
                j, p1, p2, tj, pl, old, more, room = best; got += 1; drop |= set(tri); done.append((e, i)); done += [(p2, j)]
                done += [(q, i) for q in more]
                if old: old['P'] += [p1, *more]; old['own'] |= {i}; old['B'] += [(q, tf) for q in (p1, *more)]; old['pl'] = pl; MADE[:] = [w for w in MADE if w[0] != id(old)]+[(id(old), room if room.volume() > 0 else pl)]
                else: plates.append(dict(j=j, p2=p2, P=[p2, p1, *more], own={i, j}, B=[(p2, tj), *[(q, tf) for q in (p1, *more)]], pl=pl)); MADE.append((id(plates[-1]), room))
                tell('tied by a plate')
                continue
            X = np.ascontiguousarray((A@mat((0, end, 0)))[:3]); inv = np.ascontiguousarray(np.linalg.inv(np.vstack([X, [0, 0, 0, 1]]))[:3]); pr = box(20, 104, 6, (-35, -sg*52, 45.5)).transform(X); b = pr.bounding_box(); F = []
            for j in near(np.array(b[:3]), np.array(b[3:]), {i}):
                if j not in RU and j not in JO: continue
                x = (body(j) ^ pr).transform(inv)
                if x.is_empty() or x.volume() < 400: continue
                b = x.bounding_box(); c, f = (-b[4], -b[1]) if sg > 0 else (b[1], b[4])
                for w, g in MADE:                                                     # an angle that lies against that web already is clamped with it
                    if w != -1: continue
                    y = (g ^ pr).transform(inv)
                    if y.is_empty(): continue
                    b = y.bounding_box(); c1, f1 = (-b[4], -b[1]) if sg > 0 else (b[1], b[4])
                    if 6 < f1-c1 < 9 and abs(f1-c) < .8: c = c1
                if f-c < 18: F.append((c, f-c, j))
            for c, th, j in sorted(F)[:1]:                                             # an angle inside both channels: one leg on its own web, the other on the web it meets
                y1, y2 = -(c-.3), -(c-.3)+8; q = lambda a, b: (min(sg*a, sg*b), max(sg*a, sg*b)); Z = d*sg
                for yc, xb, zb, zc in [(a_, b_, c_, e_) for a_ in (42, 70, 100, 130, 165, 200) if a_ < L-14 for b_ in ((-44, -36, -29) if s.P[nm[j]][0][:, 1].max() < 80 else (-36, -44, -29)) for c_ in (50, 36, 65) for e_ in (50, 38, 64)]:
                    (a1, a2), (b1, b2) = q(y1, yc+22), q(y1, y2)
                    an = union(bx((-15.3, a1, 22), (-7.3, a2, 80), .5), bx((-60, b1, 22), (-7.3, b2, 80), .5)); B = np.eye(4); B[:3, :3] = np.column_stack([[0, 0, 1.], np.cross(Z, [0, 0, 1.]), Z]); B[:3, 3] = (A@np.array([xb, end+sg*(y2+.15), zb, 1]))[:3]; C1 = A@mat((.3, end+sg*yc, zc), (0, 90, 0)); B_, C_ = (np.ascontiguousarray(q_[:3]) for q_ in (B, C1))
                    room = union(an.transform(X), cyl(23, 8.5).transform(B_), cyl(23, 12, (0, 0, -20.6-th)).transform(B_), cyl(23, 8.5).transform(C_), cyl(23, 12, (0, 0, -27.8)).transform(C_)); twin = [w for w, (_, D) in enumerate(axes_) if D is not None and np.linalg.norm(np.cross(D[:3, 3]-B[:3, 3], Z)) < 3 and np.linalg.norm(D[:3, 3]-B[:3, 3]) < 60]
                    own_ = union(an.transform(X), cyl(23, 8.5).transform(B_), cyl(23, 8.5).transform(C_), cyl(23, 12, (0, 0, -27.8)).transform(C_)); b_by = blocked(own_, {i, j}, tuple(-9-w for w in twin)) or (None if twin else blocked(room, {i, j}))
                    if not b_by: break
                if b_by: why['angle: '+b_by] = 1; continue
                angles.append((an, X, (round(c), sg, yc))); axes_.append((C1, None)); done += [((B[0, 3], B[1, 3], z0), j), (e, i)]; best = 1; tell('tied by an angle'); MADE += [(-1, an.transform(X)), (0, own_-an.transform(X))]
                if not any(D is not None and np.linalg.norm(np.cross(D[:3, 3]-B[:3, 3], Z)) < 3 and np.linalg.norm(D[:3, 3]-B[:3, 3]) < 60 for _, D in axes_): MADE.append((-9-len(axes_), cyl(23, 12, (0, 0, -20.6-th)).transform(B_))); axes_.append((B, B))
            for j in RU if not best else ():                                            # two channels in one line: a strap on their webs, inside or outside
                D = T_[j]; q = np.linalg.inv(X4 := np.vstack([X, [0, 0, 0, 1]]))@D; o_ = s.P[nm[j]][0][:, 1].max(); ys = sorted((q[1, 3], q[1, 3]+q[1, 1]*o_))
                if abs(q[1, 1]) < .999 or q[0, 0] < .999 and abs(q[0, 3]) > 1 or abs(q[0, 3]) > 1 or abs(q[2, 3]) > 6.5 or not (-30 < (ys[1] if sg > 0 else -ys[0]) < 1): continue
                if q[0, 0] < 0: continue
                for side in (0, 1, 2):                                                 # the third lies high outside, over the gusset of a post that stands between the two ends
                    st = bx((.3, -117, (32, 60)[side-1]), (8.3, 117, (82, 96)[side-1]), .5) if side else bx((-15.3, -117, 24), (-7.3, 117, 78), .5); V = (-95, -45, 45, 95); C2 = [A@mat((8.6 if side else .3, end+v, (50, 57, 77.5)[side]), (0, 90, 0)) for v in V]
                    room = union(st.transform(X), *[union(cyl(23, 8.5), cyl(23, 12, (0, 0, -27.8))).transform(np.ascontiguousarray(c_[:3])) for c_ in C2]); b_by = blocked(room, {i, j})
                    if not b_by: break
                if b_by: why['strap: '+b_by] = 1; continue
                fl_ = lambda c_, z_: np.array([c_[0, 3], c_[1, 3], z_]); angles.append((st, X, ('strap', side))); MADE.append((0, room)); axes_ += [(c_, None) for c_ in C2]; done += [(e, i)]+[(fl_(c_, z0), i) if (v > 0) == (sg > 0) else (fl_(c_, D[2, 3]), j) for c_, v in zip(C2, V)]; best = 1; tell('tied by a strap'); break
            if not best: open_.append((i, e, tri, why))
    for i, p0, d, L, tf in LINES[:len(RU)]:
        if nm[i].startswith('runner_268'): continue
        A = T_[i]; z0 = A[2, 3]; at_ = [float((np.array(q)-p0)[:2]@d[:2]) for q, w in done if w == i]
        for k in kept:
            v = A[:3, :3].T@(s.I[k+2][1][:3, 3]-A[:3, 3])
            if -52 < v[0] < 0 and -2 < v[1] < L+2 and 5 < v[2] < 30: at_.append(float(v[1]))
        ways = lambda: 1+sum(b_-a_ > 30 for a_, b_ in zip(sorted(at_), sorted(at_)[1:])) if at_ else 0
        if ways() > 1: continue
        pr = box(44, L, 2.5, (-26, L/2, -1.6)).transform(A[:3]); b = pr.bounding_box()
        for j in near(np.array(b[:3]), np.array(b[3:]), {i}):
            if ways() > 1: break
            if re.match(SOFT, nm[j]): continue
            x = body(j) ^ pr
            if x.is_empty() or x.volume() < 900: continue
            x = x.transform(np.ascontiguousarray(np.linalg.inv(A)[:3])).bounding_box()
            for y in np.arange(max(16, x[1]+13), min(L-16, x[4]-12.9), 4.):
                if any(abs(y-w) < 45 for w in at_): continue
                hit = 0
                for dx in (-29, -25, -33, -21, -37):
                    p = (A@np.array([dx, y, 0, 1]))[:3]
                    if seat(j, p, z0-5) < .93 or seat(i, p, z0+3) < .93 or blocked(union(cyl(22, 8.5, (p[0], p[1], z0+7.6)), cyl(24, 13, (p[0], p[1], z0-29.5))), {i}): continue
                    bare(i, p, z0); at_.append(float(y)); tell('bolted down to a beam further in'); hit = 1; break
                if hit: break
        if ways() < 2: print('    still', ways(), 'ties:', nm[i], p0.round().tolist(), 'long', round(L), 'at', [round(w) for w in at_], [nm[j] for j in near(np.array(b[:3]), np.array(b[3:]), {i}) if not re.match(SOFT, nm[j])])
    for i, e, tri, why in open_:
        drop |= set(tri)
        if any(np.hypot(q[0]-e[0], q[1]-e[1]) < 100 and abs(q[2]-e[2]) < 7 and w == i for q, w in done): tell('tied by the plate of its neighbour')
        else: miss.setdefault('end in the air', []).append((nm[i], e.round().tolist(), why))
    shapes = {}
    for q in plates:
        o = np.round(q['P'][0], 1); m = q['pl'].translate(tuple(-o)); key = tuple(np.round(m.bounding_box(), 0))+(round(m.volume(), -2),); c = shapes.setdefault(key, f'lap_plate_{len(shapes)+1}')
        add.append((K(c, lambda: m, FR), mat(tuple(o)), 0)); q['name'] = c
        zl = min(p[2] for p in q['P'])
        for p, t in q['B']: h_ = round(p[2]-zl+t); add += [(K(f'lap_bolt_{h_}', lambda: hexbolt(12, 23+h_), 'zinc_bolt'), mat((p[0], p[1], p[2]+t)), 0), (K('nut_m12', lambda: nut(12), 'zinc_bolt'), mat((p[0], p[1], zl-10.3), (180, 0, 0)), 0)]
    ang = {}
    for m, X, key in angles: c = ang.setdefault(key, f'lap_angle_{len(ang)+1}'); add.append((K(c, lambda: m, FR), np.vstack([X, [0, 0, 0, 1.]]), 0))
    add += [(s.auto['runner_bolt'], B, 0) for B, _ in axes_]
    s.I = [q for i, q in enumerate(s.I) if i not in drop]+add
    print('floor channels:', len(RU), ';', say, ';', len(plates), 'plates of', len(shapes), 'shapes;', len(angles), 'angles of', len(ang), 'shapes;', sum(nm[i].startswith('runner_cleat') for i in drop), 'cleats that held nothing taken away')
    for k, v in miss.items(): print('  ', k, len(v), v[:400 if FULL else 6])
FULL = 0
def nuts_apart():
    """every bolt through plates of mine gets a nut of its own behind the last plate, and the length that nut needs. Drawn in one piece the two could never be drawn out"""
    for k, (d, zn) in APART.items(): b = hexbolt(d, math.ceil(zn+.85*d+2)).to_mesh(); s.P[k] = (np.asarray(b.vert_properties, np.float32)[:, :3], np.asarray(b.tri_verts), *s.P[k][2:])
    D = {'strut_foot_bolt': 16, 'stair_post_bolt': 12, 'toe_board_bolt': 8, 'lamp_bolt': 10, **{k: v[0] for k, v in APART.items()}}; lo, hi = boxes_now(); body = bodies_(); N0 = [q[0] for q in s.I]; add = []; out = {}; none = {}; gone = []
    for i in range(len(N0)):
        k, T, c = s.I[i]; b = re.sub(r'(_h\d+)+$', '', k); d = D.get(b)
        if d is None or any(q['name'].startswith('tapped') and np.linalg.norm(np.array(q['at'])-T[:3, 3]) < 40 and np.linalg.norm(np.cross(np.array(q['at'])-T[:3, 3], T[:3, 2])) < 2 for q in PT): continue
        lamp = b == 'lamp_bolt'; V = T@mat((0, 0, -63.8), (180, 0, 0)) if lamp else T; deep = 76 if lamp else 46; inv = np.linalg.inv(V)[:3]; Z = []
        ring = tube(1.75*d, 1.15*d, deep+.3).translate((0, 0, -deep)); mast = 0
        for j in np.where((lo < hi[i]+25).all(1) & (hi > lo[i]-25).all(1))[0]:
            if j == i or re.search('bolt|nut_|screw|grating|bead|lamp_guard|lamp_tube', N0[j]): continue
            x = body(j).transform(inv) ^ ring
            if lamp and N0[j].startswith('lamp_mast_') and not x.is_empty() and x.volume() > 60: mast = 1; continue
            if not x.is_empty() and x.volume() > 12: Z += [(e.bounding_box()[5], e.bounding_box()[2]) for e in x.decompose() if e.volume() > 8]
        z = 0.
        for a, e in sorted(Z, reverse=True):
            if a > z-4.5 or lamp and a > -72: z = min(z, e)
        if mast:                                                                       # under a lamp mast the screw goes up from inside the lamp into the solid bar of the mast, 14 deep
            L = math.ceil(-z+.9+14); s.I[i] = (K('lamp_mast_screw', lambda: hexbolt(d, L), 'zinc_bolt'), V, c); UPPER['lamp_mast_screw'] = (d, -L*1., z-.4); out['lamp_mast_screw', L] = out.get(('lamp_mast_screw', L), 0)+1
            gone.append(next(j for j in range(len(N0)) if N0[j].startswith('nut_m10') and np.linalg.norm(s.I[j][1][:3, 3]-V[:3, 3]) < 3)); continue
        w = 'as drawn'
        if z > -4 or z < -deep+1.5:
            none[b] = none.get(b, 0)+1
            if none[b] < 4: print('  no last plate found', k, T[:3, 3].round().tolist(), round(z, 1))
            if b not in APART: continue
            z = -APART[b][1]+.15
        z = round(z-.15, 1); L = math.ceil(-z+.85*d+2); out[b, L] = out.get((b, L), 0)+1; w = K(f'{b}_{L}', lambda: hexbolt(d, L, b not in ('toe_board_bolt', 'lamp_bolt')), 'zinc_bolt')
        if lamp: s.I[i] = (w, V@mat((0, 0, z), (180, 0, 0)), c)          # its nut is there already, inside the lamp; the head goes against the last plate outside
        else: s.I[i] = (w, T, c); add.append((K(f'nut_m{d}', lambda: nut(d), 'zinc_bolt'), T@mat((0, 0, z), (180, 0, 0)), c))
    s.I = [q for i, q in enumerate(s.I) if i not in set(gone)]+add; print(len(add), 'nuts of their own;', out, '; no last plate:', none)
import re
PT = list(s.ports); drop_airy(); off_the_web(); slots(); tie_runners(); nuts_apart()
def shanks(): return {k: (d, z1+1., .2) for k, (d, z0, z1) in UPPER.items() if k in s.P}
def threads():
    for k, (d, z0, z1) in UPPER.items(): s.P[k+'~thread'] = s.P[k]; s.I += [(k+'~thread', q[1], q[2]) for q in s.I if q[0] == k]
    return {k+'~thread': (d-.9, z0, z1) for k, (d, z0, z1) in UPPER.items()}
NODRILL = ('grating_*', 'step_grating*', 'bracing_*')          # the hook bolts grip the edge of a flange with their jaw: drilled as a round bolt of the jaw's width they would saw that edge away
s.drill(play=.5, fast=s.FAST+'|clamp_bolt$', skip=NODRILL, least=8., axes={**threads(), **shanks(), 'grating_clip_bolt': (8, -30, .2)}); s.I = [q for q in s.I if '~thread' not in q[0]]; [s.P.pop(k) for k in list(s.P) if '~thread' in k]
def guests(work):
    """holes in my steel for the neighbours' bolts that are clamped to it: their bolts are borrowed, the holes cut as for my own, the bolts given back"""
    import re, fnmatch
    B = {k: (v[0].min(0), v[0].max(0)) for k, v in s.P.items()}; J = set(); n0 = len(s.I); names = {}
    for k in list(s.P):                                                         # drill numbers its variants from 2 each time: a kind that has some already gets a name of its own first
        if any(fnmatch.fnmatchcase(k, q) for q in work) and f'{k}_h2' in s.P: s.P[k+'_h99'] = s.P.pop(k); s.I = [(k+'_h99', *q[1:]) if q[0] == k else q for q in s.I]
    B = {k: (v[0].min(0), v[0].max(0)) for k, v in s.P.items()}
    for n, T, _ in s.I:
        if not any(fnmatch.fnmatchcase(n, q) for q in work): continue
        a, b = B[n]; c, h = T[:3, :3]@((a+b)/2)+T[:3, 3], np.abs(T[:3, :3])@((b-a)/2); J |= set(NB.hits(c-h, c+h).tolist())
    for i in sorted(J):
        k = NB.k[i]; nm = NB.K[k][1]
        if not re.search(s.FAST, nm) or re.search('u_bolt|washer|wing|_welded', nm): continue
        if k not in names: names[k] = f'{nm}~{len(names)}'; s.P[names[k]] = (NB.K[k][2], NB.K[k][3], 'steel', '')
        s.I.append((names[k], NB.T[i], 0))
    ax = shanks()
    for n in names.values():          # a neighbour's bolt with its nut in one piece: the same, its shank read just under the seat
        v = s.P[n][0]; q = v[v[:, 2] < -.5]
        if len(q) < 6 or q[:, 2].min() > -3: continue
        w = 2*float(np.hypot(q[:, 0], q[:, 1]).max()); a = 2*math.sqrt(solid(*s.P[n][:2]).slice(-1.).area()/math.pi)
        if 5 < a < w/1.3: ax[n] = (float(round(a/.977)), float(q[:, 2].min()), .2); print('  shank of', n, 'drilled as', ax[n][0], 'not', round(w, 1))
    s.drill(play=.6, least=8., work=work, skip=NODRILL, axes=ax)
    keep = set(names.values()); s.I = [q for q in s.I if q[0] not in keep]
    for n in keep: s.P.pop(n, None)
    assert len(s.I) == n0
guests(('gallery_bracket*', 'gallery_foot_bracket*', 'runner_[0-9]*', 'lid_joist*', 'landing_*beam*', 'end_*beam*', 'hung_beam*', 'rider_beam*', 'outrigger*', 'bay_beam*', 'pedestal_beam*', 'insert_runway*', 'chequer*', 'trench_cover*', 'hoist_seat*'))
json.dump(LIGHTS, open(OUT+'/gallery_lights.json', 'w')); s.save(); print(len(LIGHTS), 'lights')
if '-v' in sys.argv:
    n = {k: len(v[1]) for k, v in s.P.items()}; print(sorted(n.items(), key=lambda t: -t[1])[:45])
