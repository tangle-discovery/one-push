"""air: scavenge receiver with its flap valves, four charge-air coolers, diffusers, turbocharger seats, three auxiliary blowers.
Main dimensions: layout.py. Plate thicknesses, tube pitches, vane counts, blower sizes and bolt counts are ASSUMED (typical shop practice), not published."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from kit import *
from layout import *
def bx(lo, hi, c=0):
    a, b = [min(q) for q in zip(lo, hi)], [max(q) for q in zip(lo, hi)]; return box(*[v-u for u, v in zip(a, b)], at=[(u+v)/2 for u, v in zip(a, b)], c=c)
def _fl(a): return [q for x in a for q in (_fl(x) if isinstance(x, (list, tuple)) else [x])]
def union(*a): return M.batch_boolean(_fl(a), m3.OpType.Add)
def cut(a, *b): b = _fl(b); return M.batch_boolean([a]+b, m3.OpType.Subtract) if b else a
s = Sub('air'); OFF = {}; I4 = np.eye(4)
def P(name, body, m):
    """register a part modelled in place; its origin goes to its own middle"""
    b = body.bounding_box(); c = [(b[k]+b[k+3])/2 for k in range(3)]; s.part(name, body.translate([-q for q in c]), m); OFF[name] = mat(c); return name
def put(name, at=(0, 0, 0), rot=(0, 0, 0), T=None): s.put(name, T=(T if T is not None else mat(at, rot))@OFF.get(name, I4))
def K(name, make, m):
    if name not in s.P: P(name, make(), m)
    return name
def fr(x, y, z, at): T = np.eye(4); T[:3, 0], T[:3, 1], T[:3, 2], T[:3, 3] = x, y, z, at; return T
FX = lambda y, z, x: fr((0, 1, 0), (0, 0, 1), (1, 0, 0), (x, y, z))        # local Z outward = +X, local X = Y, local Y = Z
FXm = lambda y, z, x: fr((0, -1, 0), (0, 0, 1), (-1, 0, 0), (x, y, z))
FYm = lambda x, z, y: fr((1, 0, 0), (0, 0, 1), (0, -1, 0), (x, y, z))
FYp = lambda x, z, y: fr((-1, 0, 0), (0, 0, 1), (0, 1, 0), (x, y, z))
UP = lambda x, y, z: mat((x, y, z)); DN = lambda x, y, z: mat((x, y, z), (180, 0, 0))
def bead(pts, w=8, step=1.6):
    """light weld bead: six-sided, its ripple every `step` w"""
    p = np.array(pts, float); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; k = max(2, int(L[-1]/(w*step))); q = np.linspace(0, L[-1], k+1); p = np.c_[[np.interp(q, L, p[:, i]) for i in range(3)]].T
    T = np.gradient(p, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; h = np.array([0, 0, 1.]) if abs(T[0][2]) < .9 else np.array([1., 0, 0]); u = np.cross(h, T[0]); u /= np.linalg.norm(u); a = np.arange(6)*np.pi/3; V = []
    for i, t in enumerate(T): u = u-t*(u@t); u /= np.linalg.norm(u); v = np.cross(t, u); r = w*(.72 if i % 2 else .56); V.append(p[i]+r*(np.cos(a)[:, None]*u+np.sin(a)[:, None]*v))
    n = len(p); i = np.arange(6); j = (i+1) % 6; F = [np.c_[np.zeros(4, int), [2, 3, 4, 5], [1, 2, 3, 4]], np.c_[np.zeros(4, int), [1, 2, 3, 4], [2, 3, 4, 5]]+(n-1)*6]
    for b in range(n-1): F += [np.c_[b*6+i, b*6+j, b*6+6+j], np.c_[b*6+i, b*6+6+j, b*6+6+i]]
    return solid(np.concatenate(V), np.concatenate(F))
def along(poly_, pitch, closed=True):
    """points at about `pitch` along every edge of a polygon, corners included"""
    o = []; p = [np.array(q, float) for q in poly_]
    for a, b in zip(p, p[1:]+p[:1] if closed else p[1:]):
        k = max(1, round(np.linalg.norm(b-a)/pitch)); o += [tuple(a+(b-a)*i/k) for i in range(k)]
    return o
def _ar(p): x, y = np.asarray(p, float).T; return .5*np.sum(x*np.roll(y, -1)-np.roll(x, -1)*y)
def even(cs, n, ph=0):
    """n evenly spaced (point, outward angle) on the outside contour of a CrossSection"""
    c = np.array(max(cs.to_polygons(), key=lambda q: abs(_ar(q)))); c = c if _ar(c) > 0 else c[::-1]; d = np.r_[c, c[:1]]; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(d, axis=0), axis=1))]; o = []
    for i in range(n): q = (i+ph)/n*L[-1]; k = min(len(c)-1, int(np.searchsorted(L, q, 'right')-1)); e = (d[k+1]-d[k])/(L[k+1]-L[k]); x = d[k]+e*(q-L[k]); o.append(((x[0], x[1]), math.degrees(math.atan2(-e[0], e[1]))))
    return o
def holes(cs, pts, d): return cs-CS.batch_boolean([circ(x, y, d, 12) for x, y in pts], m3.OpType.Add)
def rect(x0, y0, x1, y1): return poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
def inset(pts, d):
    """polygon moved inward by d, corners mitred"""
    p = [np.array(q, float) for q in (pts if _ar(pts) > 0 else pts[::-1])]; n = len(p); o = []
    for i in range(n):
        a, b, c = p[i-1], p[i], p[(i+1) % n]; e, f = (b-a)/np.linalg.norm(b-a), (c-b)/np.linalg.norm(c-b); m, k = np.array([-e[1], e[0]]), np.array([-f[1], f[0]]); o.append(tuple(np.linalg.solve(np.array([m, k]), np.array([m@a+d, k@c+d]))))
    return o
G = 'paint_green'; C_ = 'cast_paint'

# ================================================================ 1. the scavenge receiver
T_SH = 14; YA, YB = -600, 23350                      # shell ends; the dished covers fill up to the envelope
CORN = [((1310, 6900), 350), ((1310, 5200), 300), ((1800, 4460), 300), ((2682, 4460), 500), ((2682, 6900), 500)]    # outside of the shell in (X, Z): corner, bend radius. Lower inner corner drawn in: clear of the crankcase wall and of the drain main at (1330, 4900)
def outline(off=0):
    p = [c for c, r in CORN]; cc = []
    for i, (c, r) in enumerate(CORN):
        a, b, d = (np.array(p[(i+k) % 5], float) for k in (-1, 0, 1)); u, v = (a-b)/np.linalg.norm(a-b), (d-b)/np.linalg.norm(d-b); w = math.acos(u@v); m = (u+v)/np.linalg.norm(u+v); q = b+m*r/math.sin(w/2); cc.append(CS.circle(r+off, 56).translate(tuple(q)))
    return CS.batch_hull(cc)
RO, RI = outline(), outline(-T_SH); XW, ZT, ZB = 2682, 6900, 4460        # outer wall, top, bottom faces of the shell
JOINTS = [4200, 11830, 18550]; MH = [CYL[k] for k in (2, 3, 6, 9, 10, 13)]; RV = [3920, 5600, 10640, 12110, 16590, 18270, 22190]; ZMH, ZRV = 5480, 6060
def tcnear(y, w): return any(abs(y-t) < w for t in TC_Y)
def blnear(y, w): return any(abs(y-t) < w for t in BLOWER['y'])
SHAPE = lambda w, h, r: rrect(w, h, r)
CUTS = [(y, 450, cyl(840, 260, (1240, y, 5700), 'x', n=72)) for y in CYL]+[(t, 700, box(260, 1200, 1500, (2682, t, 5550))) for t in TC_Y]
CUTS += [(y, 300, plate(SHAPE(400, 600, 190), 300).transform(FX(y, ZMH, 2540)[:3])) for y in MH]+[(y, 300, cyl(376, 300, (2540, y, ZRV), 'x')) for y in RV]
CUTS += [(y, 400, cyl(400, 300, (2330, y, 6700))) for y in BLOWER['y']]+[(y, 400, box(230, 220, 200, (1815, y+235, 6900))) for y in BLOWER['y']]
CUTS += [(y, 60, cyl(36, 80, (2300, y, 4430))) for y in CYL]+[(y, 200, cyl(16, 60, (1850, y-(200 if y == CYL[10] else 130), 6860))) for y in CYL]
def ring_line(off, y): c = np.array(max(outline(off).to_polygons(), key=len)); c = np.r_[c, c[:1]*.99+c[-1:]*.01]; return [(x, y, z) for x, z in c]
COURSE = [(i, CYL[i]-840 if i else YA, CYL[i]+840 if i < 13 else YB) for i in range(14)]; COURSE.insert(7, ('bay', 10920, 11830))
CY = lambda y: min(range(14), key=lambda k: abs(CYL[k]-y))+1
RINGY = sorted(({y+d for y in CYL for d in (-840, -280, 280)} | {10920, 11375})-{-840}-set(JOINTS))
for i, a, b in COURSE:
    y = CYL[i] if i != 'bay' else 11375; q = [c for yy, w, c in CUTS if a-w < yy < b+w+70]
    a1 = a+17 if a in JOINTS else a if a == YA else a+70.25; b1 = b-17 if b in JOINTS else b if b == YB else b+69.75     # the ring seams stand 70 beside the frames
    sh = xz(RO-RI, a1, b1)
    if b1 > b and b != YB: sh = sh+cut(bead(ring_line(1, b1-5), 7), [bx((XW, b1-30, z-14), (XW+20, b1+20, z+14)) for z in (5000, 5560, 6060, 6370)], [bx((x-14, b1-30, z), (x+14, b1+20, z+20)) for x, z in ((1720, ZT), (2060, ZT), (2050, ZB-20), (2170, ZB-20))])
    if not tcnear(y, 1500): sh = sh+cut(bead([(XW-1, a1+12, 6400), (XW-1, b1-12, 6400)], 8), [bx((XW, v-14, 6380), (XW+20, v+14, 6420)) for v in RINGY], [bx((XW, v-270, 6380), (XW+20, v+270, 6420)) for v in (4900, 17300)], [bx((XW, v-104, 6380), (XW+20, v+104, 6420)) for v in PLANES])
    sh = cut(sh, q); n = P(f'receiver_shell_{i+1 if i != "bay" else "gear_bay"}', sh.translate((0, -y, 0)), G)
    with s.frame(at=(0, y, 0), cyl=i+1 if i != 'bay' else 7): put(n)
# ---- ring stiffeners, T-shaped
def ring_(top, mid):
    r = rect(2660, 6000, 3000, 6560)+rect(1830, 4300, 3000, 6100)
    if top: r = r+rect(1420, 6000, 3000, 7100)
    if not mid: r = r-rect(2600, 4690, 3000, 6410)
    b = [bead(ring_line(3, k*7), 6) ^ xz(r, -20, 20) for k in (-1, 1)]; return union(xz((outline(58)-outline(.4)) ^ r, -6, 6), xz((outline(70)-outline(57.9)) ^ r, -35, 35), *b)-xz(outline(.4), -40, 40)
def ringkind(y):
    top, mid = not blnear(y, 420), not tcnear(y, 750); d = [1 if m > y else -1 for m in MH if abs(abs(y-m)-280) < 2]; n = 'ring_stiffener'+('' if mid else '_cut_at_cooler')+('' if top else '_under_blower')+(('_fore_of_door' if d[0] > 0 else '_aft_of_door') if d else '')
    if n not in s.P: q = ring_(top, mid); P(n, cut(q, bx((2684, d[0]*6.05, 5080), (2770, d[0]*40, 5880))) if d else q, G)
    return n
for y in RINGY:
    with s.frame(at=(0, y, 0), cyl=CY(y)): put(ringkind(y))
# ---- longitudinal flats between the rings
ALL = sorted([(y, 7) for y in RINGY]+[(y, 34) for y in JOINTS]+[(YA, 32), (YB, 32)])
BRACE = [4900, 17300]                   # where the gallery's top bracing takes hold, Z 6150
def blocked(y0, y1, z):
    if any(y1 > c-262 and y0 < c+262 and abs(z-6150) < 270 for c in BRACE): return True
    f = lambda c, h, zc, k: y1 > c-h and y0 < c+h and abs(z-zc) < k
    return any(f(t, 700, 5550, 850) for t in TC_Y) or any(f(y, 265, ZMH, 370) for y in MH) or any(f(y, 265, ZRV, 275) for y in RV)
TOPL = lambda x, m: fr((0, 0, 1), (0, 1, 0), (-1, 0, 0), (x, m, ZT)); BOTL = lambda x, m: fr((0, 0, -1), (0, 1, 0), (1, 0, 0), (x, m, ZB))
for (a, ha), (b, hb) in zip(ALL, ALL[1:]):
    L = round(b-a-ha-hb-24); m = (a+ha+b-hb)/2
    if L < 100: continue
    n = K(f'longitudinal_stiffener_{L}', lambda: union(hull(box(1, L, 10, (.9, 0, 0)), box(1, L, 10, (12, 0, 0)), box(1, L-60, 10, (50, 0, 0))), *[bead([(3, -L/2+6, k*6), (3, L/2-6, k*6)], 6)-box(6, L+9, 40, (-2.6, 0, 0)) for k in (-1, 1)]), G)
    with s.frame(cyl=CY(m)):
        for z in (5000, 5560, 6060, 6370):
            if not blocked(m-L/2, m+L/2, z): put(n, (XW, m, z))
        if not blnear(m, 700):
            for x in (1720, 2060): put(n, T=TOPL(x, m))
        for x in (2050, 2170): put(n, T=BOTL(x, m))
# ---- joint flanges with bolts
RJ = even(outline(40), 52); RJP = [p for p, _ in RJ]; FCS = holes(outline(70)-RI, RJP, 27)
for k, n in ((1, 'receiver_joint_flange'), (-1, 'receiver_joint_flange_fwd')): P(n, xz(FCS, min(k*1.5, k*31.5), max(k*1.5, k*31.5))+(bead(ring_line(3, k*34), 7)-xz(outline(.3), 31.6*k-9*(k < 0), 31.6*k+9*(k > 0))-xz(outline(.3), -99, 99) if True else 0), G)
P('receiver_joint_gasket', xz(holes(outline(66)-outline(-8), RJP, 27), -1.4, 1.4), 'gasket')
def boltring(d, pts, y0, dy, nut_y, m='zinc_bolt'):
    """bolts through a flange pair that stands across Y: heads on face y0, pointing dy; nuts on the far face"""
    a, b = (FYp, FYm) if dy > 0 else (FYm, FYp); s.bolted(d, [a(p[0], p[1], y0) for p in pts], L=abs(nut_y-y0)+1.35*d, mat_=m); s.kind(f'nut_m{d}', lambda: nut(d), m)
    for p in pts: s.put(f'nut_m{d}', T=b(p[0], p[1], nut_y))
for y in JOINTS:
    with s.frame(at=(0, y, 0), cyl=CY(y+1)):
        for n in ('receiver_joint_flange', 'receiver_joint_flange_fwd', 'receiver_joint_gasket'): put(n)
        boltring(24, RJP, 31.5, 1, -31.5)
# ---- end covers, dished, with a manhole
P('receiver_end_flange', xz(holes(outline(70)-outline(.5), RJP, 27), -30, -.5)+(bead(ring_line(3, 1), 6)-xz(outline(.5), -9, 40)), G)
dish = lambda g, k: hull(*[xz(outline(-o-g), -e-1+k, -e+k) for o, e in ((6, 62), (40, 100), (110, 128), (200, 138), (260, 139))])
def cover_():
    rb = union([bx((x-6, -152, 4300), (x+6, -61, 7000)) for x in (1600, 1800)]+[bx((1000, -152, z-6), (2800, -61, z+6)) for z in (4860, 5080, 5940, 6260, 6580)]+[bx((x-6, -152, 5940), (x+6, -61, 7000)) for x in (2060, 2330)]+[bx((x-6, -152, 4300), (x+6, -61, 5080)) for x in (2060, 2330)])
    d = union(xz(holes(outline(70)-outline(-20), RJP, 27), -62, -33), cut(dish(0, 0), [dish(12, 14), xz(outline(-18), -62.5, 0)]), bead(ring_line(-2, -64), 8), cut(rb ^ xz(outline(-8), -160, -60), dish(0, 0)))
    return cut(d, plate(SHAPE(400, 600, 190), 300).transform(FYm(2200, 5560, 0)[:3]))
P('cover_lug', cut(bx((-9, -56, .6), (9, 2.5, 62), 2), cyl(32, 60, (-30, -26, 32), 'x')), 'steel'); P('receiver_end_cover', cover_(), G); P('end_cover_gasket', xz(holes(outline(66)-outline(-8), RJP, 27), -32.8, -30.2), 'gasket')
for n in ('receiver_end_flange', 'receiver_end_cover', 'end_cover_gasket'):   # the far end is the mirror picture
    v, f, m, _ = s.P[n]; w = v.copy(); w[:, 1] *= -1; s.part(n+'_aft', (w, f[:, ::-1]), m); o = OFF[n].copy(); o[1, 3] *= -1; OFF[n+'_aft'] = o
for y, k, x, c in ((YA, 1, '', 1), (YB, -1, '_aft', 14)):
    with s.frame(at=(0, y, 0), cyl=c):
        for n in ('receiver_end_flange', 'receiver_end_cover', 'end_cover_gasket'): put(n+x)
        boltring(24, RJP, -62*k, -k, -.5*k); f = FYm if k > 0 else FYp; e = sorted(p[0] for p in RJP if p[1] > 6935)
        for x in ((e[0]+e[1])/2, (e[-2]+e[-1])/2): put('cover_lug', T=f(x, 6966, -63*k))
# ---- manhole door, hinged, with dogs. Local frame: Z out of the wall, the opening 400 x 600
D1, D2 = SHAPE(400, 600, 190), SHAPE(490, 690, 235)
P('manhole_frame', union(plate(SHAPE(428, 628, 204)-D1, 40).translate((0, 0, .4)), plate(D2-D1, 18, 2).translate((0, 0, 38)), bead([(*p, 6.5) for p, _ in even(SHAPE(434, 634, 206), 60)], 9)), G)
P('manhole_gasket', plate(SHAPE(470, 670, 225)-SHAPE(420, 620, 200), 3.4).translate((0, 0, 56.2)), 'rubber')
P('manhole_door', cut(union(plate(SHAPE(484, 684, 232), 14, 2), plate(SHAPE(330, 530, 160), 9, 4).translate((0, 0, 11)), box(26, 480, 22, (0, 0, 24), 4), box(300, 26, 22, (0, 0, 24), 4), cyl(118, 24, (0, 170, 4), c=3)), cyl(62, 99, (0, 170, -9)), cyl(112, 40, (0, 170, 28.1))).translate((0, 0, 60)), G)
P('door_hinge', cut(union(cyl(24, 90, (-258, -45, 68), 'y'), bx((-256, -34, 74.4), (-180, 34, 82), 2), bx((-268, -30, 40), (-245.6, 30, 60), 1)), cyl(12.8, 120, (-258, -60, 68), 'y')), G); P('hinge_pin', union(cyl(12, 116, (-258, -58, 68), 'y'), cyl(20, 8, (-258, 50, 68), 'y')), 'stainless')
P('dog_lug', bx((.4, -17, 30), (27, 17, 55), 3), G); P('dog_stud', stud(16, 74, 26).translate((14, 0, 55)), 'zinc_bolt')
P('dog_clamp', cut(union(bx((-46, -14, 82), (27, 14, 98), 3), bx((-46, -12, 74.4), (-28, 12, 84), 1)), cyl(19, 50, (14, 0, 60))), 'forged'); P('dog_wing_nut', union(lathe([(0, 98.3), (17, 98.3), (13, 125), (0, 125)], 14)-cyl(17, 40, (0, 0, 90)), *[bx((k*21-9, -4, 100), (k*21+9, 4, 125), 2) for k in (-1, 1)]).translate((14, 0, 0)), 'forged')
P('door_handle', sweep([(120, -80, 80.3), (120, -80, 126), (120, 80, 126), (120, 80, 80.3)], 20, 24), 'steel'); P('door_peephole_ring', tube(108, 56, 9, (0, 170, 88.4)), 'brass'); P('door_peephole_glass', cyl(61, 9, (0, 170, 79)), 'glass')
def door(T, label=True):
    for n in ('manhole_frame', 'manhole_gasket', 'manhole_door', 'door_handle', 'door_peephole_ring', 'door_peephole_glass'): put(n, T=T)
    for v in (-190, 190): put('door_hinge', T=T@mat((0, v, 0))); put('hinge_pin', T=T@mat((0, v, 0)))
    for (x, y), a in even(D2, 12, .5):
        if x < -200 and abs(abs(y)-190) < 75: continue
        for n in ('dog_lug', 'dog_stud', 'dog_clamp', 'dog_wing_nut'): put(n, T=T@mat((x, y, 0), (0, 0, a)))
    if label: plaque(T@mat((-80, -165, 80.2)), 110, 60)
def plaque(T, w=140, h=70):
    """data plate with rivets; T: Z out, X along the text, Y up"""
    s.put(s.kind(f'data_plate_{w}x{h}', lambda: plate(rrect(w, h, 6), 2, .4), 'plate_text'), T=T); r = s.kind('rivet_5', lambda: sphere(8) ^ box(9, 9, 4, (0, 0, 2)), 'steel')
    for x in (-1, 1):
        for y in (-1, 1): s.put(r, T=T@mat((x*(w/2-9), y*(h/2-9), 2)))
for y in MH:
    with s.frame(at=(0, y, 0), cyl=CY(y)): door(FX(0, ZMH, XW))
with s.frame(at=(0, YA, 0), cyl=1): door(FYm(2200, 5560, -139.4)); plaque(FYm(1700, 5560, -139.2), 150, 220)
with s.frame(at=(0, YB, 0), cyl=14): door(FYp(2200, 5560, 139.4)); plaque(FYp(1700, 5560, 139.2), 150, 220)
# ---- relief (explosion) valve. Local frame: Z out
RVB = range(15, 375, 30)
P('relief_valve_neck', cut(union(tube(404, 376, 62), tube(500, 376, 20, (0, 0, 44)), bead([(205*cos(a), 205*sin(a), 6.5) for a in range(0, 360, 6)], 8)), [cyl(19, 40, (226*cos(a), 226*sin(a), 40), n=12) for a in RVB]).translate((0, 0, .4)), G)
P('relief_valve_seat', tube(500, 340, 22, (0, 0, 67), c=2), 'turned'); P('relief_valve_gasket', tube(420, 378, 2.2, (0, 0, 64.6)), 'gasket')
P('relief_valve_disc', union(lathe([(0, 89.2), (184, 89.2), (184, 98), (60, 102), (40, 118), (0, 118)]), cyl(34, 126, (0, 0, 100))), 'turned'); P('relief_valve_spring', spring(100, 11, 78, 5, 14).translate((0, 0, 119.4)), 'forged')
P('flame_trap_plate', tube(470, 400, 2, n=48), 'steel'); P('flame_trap_spacer', tube(26, 13, 7.4, n=10), 'steel'); P('relief_valve_cap', cut(lathe([(0, 198), (215, 198), (250, 188), (250, 196), (218, 212), (120, 226), (0, 230)]), cyl(38, 60, (0, 0, 190))), G); P('relief_valve_tie', union(stud(12, 134).translate((0, 0, 89.2)), nut(12).translate((0, 0, 210))), 'zinc_bolt')
def relief(T):
    for n in ('relief_valve_neck', 'relief_valve_seat', 'relief_valve_gasket', 'relief_valve_disc', 'relief_valve_spring', 'relief_valve_cap'): put(n, T=T)
    for k in range(10): put('flame_trap_plate', T=T@mat((0, 0, 99+k*9.6)))
    for q in ring(6, 217, a0=0):
        put('relief_valve_tie', T=T@q)
        for k in range(10): put('flame_trap_spacer', T=T@q@mat((0, 0, 91.2+k*9.6)))
    s.bolted(16, [T@DN(0, 0, 44.2)@q for q in ring(12, 226, a0=15)], L=42)
for y in RV:
    with s.frame(at=(0, y, 0), cyl=CY(y)): relief(FX(0, ZRV, XW))
# ---- necks to the cylinder block: 20 M30 on a circle of 960, the block's own holes
NB = [360*(k+.5)/20 for k in range(20)]
P('block_neck', cut(union(tube(870, 840, 110, (1200, 0, 5700), 'x', n=72), cut(tube(1060, 840, 30, (1171, 0, 5700), 'x', n=72), [cyl(33, 40, (1166, 480*cos(a), 5700+480*sin(a)), 'x', n=12) for a in NB]), bead([(1303, 439*cos(a), 5700+439*sin(a)) for a in np.arange(0, 359, 3)], 8),
    *[bx((1200, -5, 434), (1312, 5, 520)).rotate((a, 0, 0)).translate((0, 0, 5700)) for a in range(0, 360, 36)]), xz(outline(.4), -700, 700)), G)
P('block_neck_gasket', tube(920, 842, 2.4, (1168.3, 0, 5700), 'x', n=72), 'gasket'); P('block_neck_stud', union(stud(30, 60, 68), washer(30), nut(30).translate((0, 0, 4.8))), 'zinc_bolt')
for i in range(14):
    with s.frame(at=(0, CYL[i], 0), cyl=i+1):
        put('block_neck'); put('block_neck_gasket')
        for a in NB: put('block_neck_stud', T=FX(480*cos(a), 5700+480*sin(a), 1201.2))
# ---- partition with the flap valves
XP = 1980; ROWS = (5060, 5680, 6300); COLS = (-560, 0, 560)
GB = [(x, v) for x in (-229, 229) for v in (-210, -70, 70, 210)]+[(x, v) for x in (-90, 90) for v in (-279, 279)]
def panel(a, b, cols, door_=None):
    p = rect(a+.5, 4475, b-.5, 6885)
    for c in cols:
        for z in ROWS: p = p-rrect(442, 522, 12, (c, z))          # the holes M12 of the grids are drilled at the end
    if door_ is not None: p = p-rrect(400, 600, 190, (door_, 5560))
    return yz(p, XP, XP+12)
P('partition_panel', panel(-840, 840, COLS), G); P('partition_panel_fore', panel(YA, 840, COLS[1:]), G); P('partition_panel_aft', panel(-840, 600, COLS[:2]), G); P('partition_panel_gear_bay', panel(-455, 455, (), 0), G)
P('partition_rib', union(bx((XP+12.4, -6, 4500), (XP+62, 6, 6850)), *[bead([(XP+17, k*7, 4510), (XP+17, k*7, 6840)], 6) for k in (-1, 1)]), G); P('partition_bar', union(bx((XP+12.4, -265, -5), (XP+50, 265, 5)), bead([(XP+17, -262, 5), (XP+17, 262, 5)], 5)), G)
P('partition_stay', union(cyl(48, 634, (1335, 0, 6480), 'x'), cyl(110, 12, (1324.5, 0, 6480), 'x'), cyl(110, 12, (XP-12.5, 0, 6480), 'x')), 'steel')
SL = [(k-2)*98 for k in range(5)]                    # one flap-valve grid, local frame: Z upstream (+X), the reeds on the -Z side open downstream
def grid_():
    g = union(plate(holes(rrect(482, 582, 14), GB, 14), 14, 1.5).translate((0, 0, .4)), plate(rrect(436, 516, 10), 41, 1).translate((0, 0, -40)))
    return cut(g, [hull(box(130, 62, 2, (x, v, -41)), box(130, 62, 2, (x, v, 2)), box(134, 74, 2, (x, v, 15))) for v in SL for x in (-141, 0, 141)])
def leaf(R_, L_, t, w, off):
    a = np.linspace(0, L_/R_, 9); p = [(-off, 46)]+[(-off-R_*(1-math.cos(x)), 30-R_*math.sin(x)) for x in a]; q = [(-off-t, 46)]+[(-off-R_+(R_-t)*math.cos(x), 30-(R_-t)*math.sin(x)) for x in a]; return yz(poly([(y, x) for x, y in p]+[(y, x) for x, y in q[::-1]]), -w/2, w/2)
P('flap_grid', grid_(), 'cast_paint'); P('flap_reed', leaf(210, 74, 1.4, 414, 40.4), 'stainless'); P('flap_stop_plate', cut(leaf(120, 70, 3.5, 414, 42.2), [box(80, 34, 60, (x, -8, -56)) for x in (-141, 0, 141)]), 'steel'); s.kind('flap_screw_m8', lambda: capscrew(8, 14), 'black_bolt')
def grid(y, z):
    T = FX(y, z, XP+12); put('flap_grid', T=T)
    for v in SL:
        put('flap_reed', T=T@mat((0, v, 0))); put('flap_stop_plate', T=T@mat((0, v, 0)))
        for x in (-150, 0, 150): s.put('flap_screw_m8', T=T@mat((x, v+39, -45.8), (180, 0, 0)))
    s.bolted(12, [T@mat((x, v, 14.7)) for x, v in GB], L=26)
for i in range(14):
    with s.frame(at=(0, CYL[i], 0), cyl=i+1):
        put('partition_panel_fore' if i == 0 else 'partition_panel_aft' if i == 13 else 'partition_panel')
        for y in (COLS[1:] if i == 0 else COLS[:2] if i == 13 else COLS):
            for z in ROWS: grid(y, z)
            for z in (5370, 5990, 6620): put('partition_bar', (0, y, z))
        for y in (-593 if i == 0 else -833, -280, 280): put('partition_rib', (0, y, 0))
        for y in (-280, 280): put('partition_stay', (0, y, 0))
with s.frame(at=(0, 11375, 0), cyl=7):
    put('partition_panel_gear_bay'); door(FX(0, 5560, XP+12), False)
    for y in (-448, -300, 300): put('partition_rib', (0, y, 0))
# ---- walkway inside the outer chamber
inner = xz(outline(-14.6), -900, 900)
P('walkway_beam', union(bx((XP+63, -5, 4665), (2700, 5, 4728)), bx((XP+63, -5, 4720), (2700, 45, 4728)), bx((XP+63, -4, 4476), (2140, 4, 4670)), bx((2420, -4, 4470), (2470, 4, 4670))) ^ inner, G)
def grating(Lx, Ly):
    n = round(Lx/38); g = [bx((-Lx/2+k*(Lx-5)/n, -Ly/2, -30), (-Lx/2+k*(Lx-5)/n+5, Ly/2, 0)) for k in range(n+1)]; m = round(Ly/90); return union(g+[bx((-Lx/2, -Ly/2+k*(Ly-6)/m, -10), (Lx/2, -Ly/2+k*(Ly-6)/m+6, -1)) for k in range(m+1)])
P('walkway_grating', grating(520, 556).translate((XP+63+262, 0, 4760)), 'galv'); P('grating_clip', union(bx((-22, -14, 0), (22, 14, 4)), capscrew(8, 30).translate((0, 0, 4))), 'galv')
for i, a, b in COURSE:
    with s.frame(at=(0, CYL[i] if i != 'bay' else 11375, 0), cyl=i+1 if i != 'bay' else 7):
        for v in ([-833, -280, 280] if i not in (0, 'bay') else [-560, -280, 280] if i == 0 else [-448, 0]): put('walkway_beam', (0, v, 0))
        for v in ([-560, 0, 560] if i not in (0, 'bay', 13) else [0, 560] if i == 0 else [-560, 0] if i == 13 else [0]):
            put('walkway_grating', (0, v, 0))
            for x in (2110, 2500):
                for e in (-240, 240): put('grating_clip', (x, v+e, 4760.3))
# ---- lamps, sensors
P('lamp_base', cut(cyl(150, 42, (0, 0, 0), c=4), cyl(120, 30, (0, 0, 16))), 'cast_paint'); P('lamp_glass', lathe([(0, 42.3), (58, 42.3), (58, 90), (44, 122), (0, 132)], 24), 'lamp_glow'); P('lamp_guard', union([tube(142, 128, 8, (0, 0, 42.4), n=24), tube(136, 124, 6, (0, 0, 86), n=24)]+[sweep([(66*cos(a), 66*sin(a), 44), (66*cos(a), 66*sin(a), 104), (30*cos(a), 30*sin(a), 142), (0, 0, 146)], 6, 18, n=6) for a in range(0, 360, 60)]), 'zinc_bolt')
P('fire_sensor', union(cyl(14, 180, (0, 0, -178)), cyl(34, 26, (0, 0, .4)), M.extrude(hexagon(36), 18).translate((0, 0, 26)), cyl(64, 60, (0, 0, 44), c=5), cyl(22, 34, (28, 0, 74), 'x')).translate((0, 0, 22.5)), 'brass'); P('sensor_boss', tube(60, 20, 22, (0, 0, .3), c=2), G)
for i in range(14):
    with s.frame(at=(0, CYL[i], 0), cyl=i+1):
        for n in ('lamp_base', 'lamp_glass', 'lamp_guard'): put(n, T=DN(2130, 440 if i < 13 else 300, 6885.6))
        v = -200 if i == 10 else -130; put('fire_sensor', (1850, v, ZT)); put('sensor_boss', (1850, v, ZT))                     # at the third blower it stands clear of the delivery flange

# ================================================================ 2. four charge-air coolers. Y relative to TC_Y; air: down through the flat insert, round in the belly, through the upright water separator, up the inner chamber and through the port into the receiver, as the Technology Review 2007 shows it, p. 19
CK = [CY(t) for t in TC_Y]; ZC = 5550
def cooler():
    """a frame at every cooler"""
    for k, t in enumerate(TC_Y):
        with s.frame(at=(0, t, 0), cyl=CK[k]): yield k
WAY = [1, -1, 1, -1]                                            # which way each insert is drawn: into the bay beside it, where the maker has two runways athwart; the free end's cooler and the third go towards the driving end
def insert(k):
    """the frame of an insert with its water boxes: turned half round where it leaves towards the driving end, so that the fixed tube sheet is always on the side of the bay"""
    return s.frame(at=(2*IX, 0, 0), rot=(0, 0, 180)) if WAY[k] > 0 else s.frame()
def split(k): return bx(*k)
def xy(shape, z0, z1): return M.extrude(shape, z1-z0).translate((0, 0, z0))
def flat(p0, p1, t, h, n):
    """flat bar from p0 to p1 standing h along n, thickness t"""
    p0, p1, n = (np.array(q, float) for q in (p0, p1, n)); d = (p1-p0)/np.linalg.norm(p1-p0); u = np.cross(n, d); T = fr(u, n, np.cross(u, n), p0); L = np.linalg.norm(p1-p0); return bx((-t/2, -.6, 0), (t/2, h, L)).transform((T if np.dot(np.cross(u, n), d) > 0 else fr(-u, n, d, p0))[:3])
def rib(p0, p1, t, h, n, w=7):
    """flat bar with a bead along both feet"""
    p0, p1, n = (np.array(q, float) for q in (p0, p1, n)); d = (p1-p0)/np.linalg.norm(p1-p0); u = np.cross(n, d); return [flat(p0, p1, t, h, n)]+[bead([p0+d*8+n*1.5+u*k*(t/2+1.5), p1-d*8+n*1.5+u*k*(t/2+1.5)], w, 2.4) for k in (-1, 1)]
# ---- the port to the receiver: welded frame on the receiver, flange pair, stays
PO_ = along([(-648, ZC-798), (648, ZC-798), (648, ZC+798), (-648, ZC+798)], 150)
def portframe():
    o = rrect(1370, 1670, 90, (0, ZC)); i = rrect(1200, 1500, 40, (0, ZC)); w = rrect(1228, 1528, 54, (0, ZC)); f = yz(holes(o-i, PO_, 27), 2736, 2765.4)
    g = [bx((2600, y-6, z-6), (2737, y+6, z+6)) for y, z in ()]; k = [hull(bx((2690, y-5, ZC+q*764), (2736.5, y+5, ZC+q*765)), bx((2735, y-5, ZC+q*764), (2736.5, y+5, ZC+q*828))) for y in [-576+144*i for i in range(9)] for q in (-1, 1)]+[hull(bx((2690, q*614-.5, z-5), (2736.5, q*614+.5, z+5)), bx((2735, q*614-.5, z-5), (2736.5, q*678+.5, z+5))) for z in [ZC-798+1596/11*(i+.5) for i in range(11)] for q in (-1, 1)]
    return cut(union(f, yz(w-i, 2600, 2737), *k), xz(outline(.4), -800, 800))
P('cooler_port_frame', portframe(), G); P('cooler_port_gasket', yz(holes(rrect(1360, 1660, 90, (0, ZC))-rrect(1204, 1504, 42, (0, ZC)), PO_, 27), 2765.7, 2768.2), 'gasket')
P('cooler_outlet_flange', yz(holes(rrect(1370, 1670, 90, (0, ZC))-rrect(1200, 1500, 40, (0, ZC)), PO_, 25), 2768.5, 2799.7), G); P('port_stay_bar', union(cyl(60, 1498, (2735, 0, ZC-749), 'z'), box(80, 90, 10, (2725, 0, ZC-744)), box(80, 90, 10, (2725, 0, ZC+744))), 'steel')
# ---- casing: welded box, one part per plate wall, ribs outside. Upper part under the turbocharger, step outwards for the insert, belly below in which the air turns. Outline of insert and belly scaled +-15 on the end view of the maker's outline p. 18-27
NX, NY, NZ = 4232, -330, 6560        # the corner notch in which the diffuser stands
CW, CWO = 1260, 1276                  # half length of the casing over the seats of the tube sheets, and over the outer faces of its end plates (32 thick, scaled on the maker's outline)
PO = [(2800, 6900), (2800, 2700), (3000, 2400), (4457, 2400), (5010, 2900), (5350, 3490), (5350, 5420), (4861, 5900), (4861, 6900)]; XO = 5350
PE = [(2820, 2400), (2631, 2400), (2340, 2900), (2240, 3490), (2240, 3880), (2820, 4211)]      # the inner third of the end plates, in under the receiver: lower corner and edge X 2240 scaled +-12 on the same view; the slope above 3880, under feet and drain header, is ours
OILM = circ(2230, 2780, 400)+circ(2520, 2655, 226)              # clear round the oil main and round the receiver's drain main with its flanges
WR = (3476, 4362, 5342, 5367); IX, IZ = 4409, 4864.5; IN = (IX-869, IZ-442.5, IX+869, IZ+442.5)       # frame round the opening for the insert; middle and outline of the insert, 1738 x 885 (printed)
WA = [(WR[0], WR[1]), (WR[2], WR[1]), (WR[2], WR[3]), (WR[0], WR[3])]; wab = along(inset(WA, 28), 132); OPN = rect(IN[0]-4, IN[1]-4, IN[2]+4, IN[3]+4)
SB = [(3474, y) for y in (-770, -560, -400, -200, 0, 200, 440)]+[(4554, y) for y in (-290, -100, 100, 300, 490)]+[(x, 516) for x in (3680, 3940, 4200, 4400)]+[(x, -786) for x in (3700, 3950, 4180)]+[(x, y) for x in (3640, 3890, 4130) for y in (-150, 200)]       # bolts of the turbocharger seat
STA = 200; DOPEN = (4300, -1090, 4800, -390); STB = [(q, z) for q in (-110, 110) for z in (3010, 3110, 3240, 3340)]       # opening under the diffuser; bolts of the struts
P_ = lambda g: poly(PO).offset(g, m3.JoinType.Miter)
notch = lambda g: bx((NX-g, -CW-1, NZ-g), (4862, NY+g, 6901))
V0 = xz(P_(0), -CW, CW)-notch(0); V1 = xz(P_(-16), -CW+16, CW-16)-notch(16)
CAS = cut(V0, V1, yz(rrect(1200, 1500, 40, (0, ZC)), 2790, 2830), xz(OPN, -CW-9, CW+9), bx((DOPEN[0], DOPEN[1], NZ-30), (DOPEN[2], DOPEN[3], NZ+9)), yz(rrect(400, 600, 190, (310, 6330)), 4800, 4900), bx((3210, -520, 2380), (3350, -320, 2430)),
    *[cyl(24.8, 40, (x, y, 6870)) for x, y in SB], *[cyl(16.8, 40, (x+589, CW-30, z), 'y') for x in (3755, 3885) for z in (6720, 6860)], *[cyl(31, 60, (2780, y+q, z), 'x') for y in (-420, CW-STA) for q, z in STB])
oy = (-1230, -900, -450, 0, 620, 900, 1230); ring_ribs = lambda ys, w, b: [xz((P_(b)-P_(-.3)) ^ w, y-7, y+7) for y in ys]
ribs = []
for y in oy: ribs += rib((4861, y, 5905), (4861, y, 6890 if y > NY else NZ-8), 14, 69.4, (1, 0, 0))+rib((XO, y, 3485), (XO, y, 5415), 14, 69.4, (1, 0, 0))
for z in (3900, 4700): ribs += [q for a, b in zip(oy, oy[1:]) for q in rib((XO, a+9, z), (XO, b-9, z), 12, 58, (1, 0, 0), 6)]
for z in (6330, 6700):
    for a, b in zip(oy, oy[1:]):
        if (z > NZ-20 and a < NY) or a == 0: continue             # there the inspection door's frame and the lifting lug hold the wall
        ribs += rib((4861, a+9, z), (4861, b-9, z), 12, 58, (1, 0, 0), 6)
ribs += ring_ribs(oy, rect(4861, 5405, 5500, 5915), 60)
SKIN = CAS-xz(P_(-16), -CW-1, CW+1)                             # the plates that run round; the end plates stand inside them
P('cooler_outer_wall', cut(union([SKIN ^ xz(rect(4844.6, 3480.3, 5360, 6883.7), -CW, CW)]+ribs), [cyl(20.8, 60, (4911, c+v, 6318), 'x', n=16) for c in (-900, -225, 900) for v in (-69, 69)]), G)
ribs = [cut(q, bx((3110, -590, 2300), (3410, -250, 2401))) for q in ring_ribs((-1120, -700, -140, 280, 700, 1120), rect(2830, 2300, 5500, 3470), 62)]
P('cooler_floor', union([SKIN ^ xz(rect(2816.3, 2390, 5360, 3480), -CW, CW)]+ribs+[q for x in (3700, 4300) for a, b in ((-1111, -709), (-691, -149), (-131, 271), (289, 691), (709, 1111)) for q in rib((x, a, 2400), (x, b, 2400), 12, 52, (0, 0, -1), 6)]), G)
ribs = [q for y, b in ((-1080, NX-22), (-850, NX-22), (620, 4855), (860, 4855), (1100, 4855)) for q in rib((2805, y, 6900), (b, y, 6900), 14, 69.4, (0, 0, 1))]+[q for x in (2860, 3130, 3400) for a, b in ((-1250, -1089), (-1071, -859), (-841, 611), (629, 851), (869, 1091), (1109, 1250)) for q in rib((x, a, 6900), (x, b, 6900), 12, 69.4, (0, 0, 1), 6)]
P('cooler_roof', union([SKIN ^ bx((2800, -CW, 6884), (4862, CW, 6901))]+ribs), G)
ribs = [q for y in (-1080, 1080) for a, b in ((2720, 2930), (3420, 6880)) for q in rib((2800, y, a), (2800, y, b), 14, 29, (-1, 0, 0), 6)]+[q for z in (3800, 4600, 6560, 6760) for q in rib((2800, -1065, z), (2800, 1065, z), 12, 29, (-1, 0, 0), 6)]
P('cooler_inner_wall', union([SKIN ^ xz(rect(2799, 2690, 2816, 6883.7), -CW, CW)]+ribs), G)
endin = xz(P_(-16.3), -CW-1, CW+1); OUTL = poly(PO)+(poly(PE)-OILM); REC_ = poly([(WA[0][0]-9, WA[0][1]-9), (WA[1][0]+9, WA[1][1]-9), (WA[2][0]+9, WA[2][1]+9), (WA[3][0]-9, WA[3][1]+9)])
def endwall(q):
    """one plate 32 thick: 16 inside the skins, 16 over their edges; sunk to 16 round the opening, where the tube sheet sits; without ribs, as drawn by the maker. Its inner third stands under the receiver, open on both sides: skins there are ours to add or leave, and are left out"""
    y = lambda a, b: (min(q*a, q*b), max(q*a, q*b)); o = OUTL ^ rect(2000, 2000, 5400, 6899)
    if q < 0: o = o-rect(NX-.3, NZ-.3, 4900, 6950)
    return cut(union(CAS ^ endin ^ bx((2700, y(CW-16, CW)[0], 2000), (5500, y(CW-16, CW)[1], 6883.7)), xz(o-REC_, *y(CW, CWO)), xz((o ^ rect(2000, 2000, 2799.6, 4400)), *y(CW-16, CWO))),
        [cyl(16.8, 60, (x+589, CW-30, z), 'y') for x in (3755, 3885) for z in (6720, 6860)] if q > 0 else [])
P('cooler_end_wall_fore', endwall(-1), G); P('cooler_end_wall_aft', endwall(1), G)
DB = along([(NX+30, -CW+28), (4833, -CW+28), (4833, NY-30), (NX+30, NY-30)], 145)
P('cooler_duct_shelf', cut((CAS ^ bx((NX-16, -CW+16.3, NZ-16), (4844.7, NY+16, 6883.7)))+bx((NX, -CW+16.3, NZ-46), (4844.7, -CW+52, NZ-15)), [cyl(20.8, 60, (x, y, NZ-40), n=12) for x, y in DB]), G)
CASP = ('cooler_outer_wall', 'cooler_floor', 'cooler_roof', 'cooler_inner_wall', 'cooler_end_wall_fore', 'cooler_end_wall_aft', 'cooler_duct_shelf')
P('cooler_strut_backing', bx((2816.3, -150, 2960), (2847, 150, 3390), 2), 'steel')          # tapped M30, one diameter thick
# ---- insert: a flat bundle, three water passes one above the other, 5 rows of 31 finned tubes each; the air falls through it. It slides on two rails and is drawn out into the bay beside it
TP1 = [(IX-793+52*k+26*(j % 2), 28+56*j) for j in range(5) for k in range(31)]; ZG0 = IZ-420; TP = [(x, ZG0+280*g+z) for g in range(3) for x, z in TP1]
th = lambda z0, d: CS.batch_boolean([CS.circle(d/2, 10).translate((x, z0+z)) for x, z in TP1], m3.OpType.Add)
TH = CS.batch_boolean([th(ZG0+280*g, 24.8) for g in range(3)], m3.OpType.Add); LB = 486
# the fins are drawn as closed blocks: the real copper in them is a few hundredths of the block
s.part('fin_block', cut(xz(rect(IX-819, 1, IX+819, 279)-th(0, 24.8), -LB/2, LB/2), [bx((3400, y, a), (5400, y+5, b)) for a, b in ((-1, 11), (269, 281)) for y in np.arange(-LB/2+4, LB/2-6, 11.5)]), 'copper', '[mass 77.5 kg: a fifteenth of what is left of the printed 4550 kg after our other parts of the insert, 3387 kg by their volumes] the closed block stands for a pack of thin fins')
P('cooler_tube', xz(circ(0, 0, 24, 10)-circ(0, 0, 21, 10), -1296, 1296), 'brass'); P('bundle_support_plate', xz(rect(IN[0]+12.4, IZ-430, IN[2]-12.4, IZ+430)-TH, -3, 3), 'steel')
P('tube_sheet_fore', xz(holes(poly(WA)-TH, wab, 22), -CW-30, -CW-.4), 'bronze')          # the far sheet floats: it is no larger than the opening, sealed in a frame, so that tubes may lengthen and the whole insert can be drawn out over its rails
FS = (IN[0]+3, IN[1]+3, IN[2]-3, IN[3]-3); FO = rect(FS[0]-6, FS[1]-6, FS[2]+6, FS[3]+6)
P('tube_sheet_aft', xz(rect(*FS)-TH, CW+.4, CW+30), 'bronze'); P('floating_sheet_frame', xz(holes(poly(WA)-FO, wab, 22), CW+.4, CW+30), G)
P('floating_sheet_seal', xz(rect(FS[0]-5.8, FS[1]-5.8, FS[2]+5.8, FS[3]+5.8)-rect(FS[0]-.2, FS[1]-.2, FS[2]+.2, FS[3]+.2), CW+6, CW+24), 'rubber')
LY = (-900, 900)                                                # four tapped blocks under the upper edges: the lifting points of the insert, for eye bolts M30 screwed in once it is out
P('bundle_side_plate', cut(union(bx((0, -CW+3, IN[1]), (6, CW-3, IN[3])), bx((0, -CW+3, IN[1]), (36, CW-3, IN[1]+9.6)), bx((0, -CW+3, IN[3]-9.6), (36, CW-3, IN[3]))), [cyl(31, 40, (24, y, IN[3]-20), n=16) for y in LY]), 'steel')
P('insert_lifting_block', cut(bx((6.3, -70, IN[3]-80), (47, 70, IN[3]-9.9), 1), cyl(26.6, 90, (24, 0, IN[3]-85), n=16)), 'steel')
P('bundle_rail', union(bx((-45, -CW+16.5, 4390), (45, CW-16.5, 4402)), bx((-7, -CW+16.5, 4170), (7, CW-16.5, 4391)), bx((-45, -CW+16.5, 4158), (45, CW-16.5, 4171))), 'steel'); P('rail_roller', union(cyl(18, 60, (-30, 0, 4412), 'x'), cyl(19.6, 38, (-19, 0, 4412), 'x')), 'ground')
P('bundle_seal_inner', union(bx((3368.3, -CW+17, 4440), (IN[0]-.4, CW-17, 4450)), *[bx((3368.3, y-5, 4421), (3500, y+5, 4441)) for y in (-800, 0, 800)]), 'steel'); P('bundle_seal_outer', union(bx((IN[2]+.4, -CW+17, 4440), (5333.8, CW-17, 4450)), *[bx((5307, y-5, 4390), (5333.8, y+5, 4441)) for y in (-800, 0, 800)]), 'steel')
P('roof_girder_fore', union(bx((2817, -5, 6780), (NX-17, 5, 6883.6)), bx((2817, -60, 6768), (NX-17, 60, 6780.5))), 'steel'); P('roof_girder_aft', union(bx((2817, -5, 6780), (4844, 5, 6883.6)), bx((2817, -60, 6768), (4844, 60, 6780.5))), 'steel')
GN = [bx((2700, y-64, 6765), (5000, y+64, 6890)) for y in (-470, 380)]
P('cooler_partition', cut(union(bx((3356, -CW+16.5, 4420.6), (3368, CW-16.5, 6883.5)), *[bx((3300, y-6, 4425), (3357, y+6, 6880)) for y in (-900, -200, 200, 900)], *[bx((3320, -CW+20, z-5), (3357, CW-20, z+5)) for z in (5200, 6000)]), GN), 'steel')          # keeps the air above the insert apart from the air that has passed the separator
for k in cooler():
    for n in ('cooler_port_frame', 'cooler_port_gasket', 'cooler_outlet_flange')+CASP+('bundle_seal_inner', 'bundle_seal_outer', 'cooler_partition'): put(n)
    for y in (-330, 330): put('port_stay_bar', (0, y, 0))
    s.bolted(24, [FXm(y, z, 2735.8) for y, z in PO_], L=60)
    with insert(k):
        for n in ('tube_sheet_fore', 'tube_sheet_aft', 'floating_sheet_frame', 'floating_sheet_seal'): put(n)
        put('bundle_side_plate', (IN[0], 0, 0)); put('bundle_side_plate', (IN[2], 0, 0), (0, 0, 180))
        for y in LY: put('insert_lifting_block', (IN[0], y, 0)); put('insert_lifting_block', (IN[2], y, 0), (0, 0, 180))
        for g in range(3):
            for y in (-1000, -500, 0, 500, 1000): put('fin_block', (0, y, ZG0+280*g))
        for y in (-750, -250, 250, 750): put('bundle_support_plate', (0, y, 0))
        for x, z in TP: put('cooler_tube', (x, 0, z))
    for x in (IN[0]+18, IN[2]-18):
        put('bundle_rail', (x, 0, 0))
        for y in range(-1125, 1126, 250): put('rail_roller', (x, y, 0))
    put('roof_girder_fore', (0, -470, 0)); put('roof_girder_aft', (0, 380, 0))
# ---- water boxes: cast rings with one division rib, flat covers with the nozzles. Water comes in below at the fore end and leaves above at the aft end, against the falling air
Y1, Y2 = CW+33, CW+115                                          # box from 1293 to 1375, cover to 1404.5: 2809 over all, as printed
def loft(a, z0, b, z1): return hull(M.extrude(a, 1).translate((0, 0, z0)), M.extrude(b, 1).translate((0, 0, z1-1)))
def ybox(q, a, b): return min(q*a, q*b), max(q*a, q*b)
def waterbox(q, zd):
    f = poly(WA)-poly(inset(WA, 74)); r = poly(inset(WA, 58))-poly(inset(WA, 74)); b = union(xz(f, *ybox(q, Y1, Y1+20)), xz(r, *ybox(q, Y1, Y2)), xz(f, *ybox(q, Y2-20, Y2)), xz(rect(WR[0]+70, zd-8, WR[2]-70, zd+8), *ybox(q, Y1, Y2)))
    return cut(b, [cyl(22, 300, (x, q*Y1-150, z), 'y') for x, z in wab], [cyl(20.8, 60, (x, q*1334, WR[3]-90)) for x in (3700, 4090)], cyl(27.6, 60, (3890, q*1334, WR[1]+40)))
WN = {-1: (3800, 4576), 1: (5000, 5153)}; ZP = [(4200, 4570), (4600, 5160)]
def cover(q):
    xn, zn = WN[q]; return cut(union(xz(holes(poly(WA), wab, 22), *ybox(q, Y2+2.8, 1404.5)), xz(circ(xn, zn, 273, 64), *ybox(q, 1400, 1494)), bead([(xn+141*cos(a), q*1406, zn+141*sin(a)) for a in range(0, 365, 6)], 9)), xz(circ(xn, zn, 254, 64), *ybox(q, 1300, 1600)), [cyl(41, 90, (x, q*1390-45, z), 'y') for x, z in ZP])
P('water_box_fore', waterbox(-1, IZ-140), C_); P('water_box_aft', waterbox(1, IZ+140), C_); P('water_box_cover_fore', cover(-1), C_); P('water_box_cover_aft', cover(1), C_)
for q, n in ((-1, 'fore'), (1, 'aft')):
    for a, b, m in ((CW+30.3, CW+32.7, 'tubesheet_gasket'), (Y2+.3, Y2+2.5, 'water_box_gasket')): P(f'{m}_{n}', xz(holes(poly(inset(WA, 3))-poly(inset(WA, 70)), wab, 22), *ybox(q, a, b)), 'gasket')
F3 = fl(273); P('water_nozzle_flange', union(flange(F3['od'], 255, F3['t'], F3['pcd'], F3['n'], F3['d']), bead([(142*cos(a), 142*sin(a), -F3['t']-1) for a in range(0, 360, 5)], 7)), G)
P('eye_bolt_m20', union(cyl(20, 26, (0, 0, -25.5), n=20), cyl(40, 7), move(union(*[sweep([(27*cos(a), 27*sin(a), 0), (27*cos(a+36), 27*sin(a+36), 0)], 13, 0, n=8) for a in range(0, 360, 36)]), (0, 0, 36), (90, 0, 0))), 'forged')
P('vent_cock', union(cyl(21, 34, (0, 0, .3)), M.extrude(hexagon(36), 30).translate((0, 0, 30)), cyl(16, 60, (0, 0, 45), 'x'), cyl(14, 40, (0, 0, 58)), box(70, 12, 6, (25, 0, 94), 1), cyl(12, 30, (52, 0, 18), n=10)), 'brass')
P('drain_cock', union(cyl(27, 40, (0, 0, .3)), M.extrude(hexagon(34), 48).translate((0, 0, 38)), cyl(27, 40, (0, 0, 80)), cyl(18, 34, (0, 0, 74), 'y'), box(90, 8, 14, (36, 0, 74), 2)), 'brass')
P('zinc_plug', union(M.extrude(hexagon(55), 26).translate((0, 0, 4)), cyl(74, 4.2), cyl(40, 90, (0, 0, -90))), 'brass')
for k in cooler():
  with insert(k):
    for q, f, g, n in ((-1, FYm, FYp, 'fore'), (1, FYp, FYm, 'aft')):
        for p in ('water_box_', 'water_box_cover_', 'tubesheet_gasket_', 'water_box_gasket_'): put(p+n)
        s.bolted(20, [f(x, z, q*(Y1+20.3)) for x, z in wab], L=69); s.bolted(20, [f(x, z, q*1404.8) for x, z in wab], L=68); s.kind('nut_m20', lambda: nut(20), 'zinc_bolt')
        for x, z in wab: s.put('nut_m20', T=g(x, z, q*(Y2-20.3)))
        put('water_nozzle_flange', T=f(*WN[q], q*1520))
        for x in (3700, 4090): put('vent_cock', (x, q*1334, WR[3]-57.7))
        put('drain_cock', T=DN(3890, q*1334, WR[1]+57.7))
        for x, z in ZP: put('zinc_plug', T=f(x, z, q*1404.7))
        plaque(f(4400, 4865, q*1404.7), 180, 90)
# ---- water separator, upright in the way from the belly to the inner chamber: curved vanes with hooks, comb bars, gutter, condensate box
def vane():
    x = np.linspace(0, 200, 21); y = 20*np.sin(x/200*2*math.pi*1.25); c = np.c_[x, y]; t = np.gradient(c, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; n = np.c_[-t[:, 1], t[:, 0]]; v = poly([tuple(p) for p in np.r_[c+n*.9, (c-n*.9)[::-1]]])
    hk = [poly([tuple(c[i]+n[i]*g*.6), tuple(c[i]+n[i]*g*12+t[i]*3), tuple(c[i]+n[i]*g*12+t[i]*14), tuple(c[i]+n[i]*g*10+t[i]*14), tuple(c[i]+n[i]*g*10+t[i]*4.6), tuple(c[i]+n[i]*g*.6+t[i]*1.8)]) for i, g in ((5, 1), (12, -1), (17, 1))]; o = v
    for h in hk: o = o+h
    return xy(o, 2561, 4399)
SY = CW-18
P('separator_vane', vane().translate((3260, 0, 0)), 'stainless')
P('separator_frame', cut(union(bx((3246, -SY, 2540), (3474, SY, 2560.6)), bx((3246, -SY, 4399.4), (3474, SY, 4420)), *[bx((3246, q*SY-(8 if q > 0 else 0), 2540), (3474, q*SY+(8 if q < 0 else 0), 4420)) for q in (-1, 1)], *[bx((x, -SY, 2500), (x+8, SY, 2560)) for x in (3238, 3474)]), [cyl(24, 60, (x, y, 2520)) for x in (3310, 3410) for y in range(-1200, 1201, 150)]), 'steel')
P('separator_comb_bar', cut(bx((0, -SY+1, -16), (6, SY-1, 16)), [bx((-1, 46*k-1.6, -20), (3, 46*k+1.6, 0)) for k in range(-26, 27)]), 'steel'); P('separator_blank_lower', bx((3474, -SY, 2416.5), (3482, SY, 2499.6)), 'steel')
P('separator_foot', bx((3246, -20, 2416.5), (3466, 20, 2499.6))-cyl(50, 60, (3350, -30, 2456), 'y'), 'steel'); P('casing_column', union(tube(89, 70, 4444, (0, 0, 2428)), box(150, 150, 12, (0, 0, 2422.6)), box(150, 150, 12, (0, 0, 6877.4))), 'steel')
P('condensate_box', cut(union(bx((2850, -148, 4190), (3092, 148, 4476), 4), bx((2836, -160, 4464), (3104, 160, 4479.6)), *[bx((2838, y-5, 4200), (3100, y+5, 4465)) for y in (-60, 60)]), bx((2858, -140, 4200), (3084, 140, 4500)), cyl(33, 24, (2838, 0, 4350), 'x', n=20)), G); P('condensate_water', bx((2859, -139, 4201), (3083, 139, 4262)), 'glass')
P('sight_glass_body', cut(union(box(52, 26, 190, (0, 0, 0), 3), cyl(24, 24, (0, 12.5, 78), 'y'), cyl(24, 24, (0, 12.5, -78), 'y')), box(20, 30, 130, (0, 0, 0))), 'brass'); P('sight_glass_pane', box(19.4, 8, 129), 'glass')
P('level_alarm', union(cyl(66, 12, c=1), cyl(40, 30, (0, 0, 11)), cyl(84, 74, (0, 0, 40), c=5), cyl(24, 34, (36, 0, 74), 'x'), cyl(10, 86, (0, 0, -86)), sphere(44, (0, 0, -92))), 'cast_paint')
CB = (290, -420, -2080)                                         # the condensate box hangs under the belly, midway between two cylinders: free of the crankcase doors and their relief valves
for k in cooler():
    for i in range(-26, 27): put('separator_vane', (0, 46*i, 0))
    for n in ('separator_frame', 'separator_blank_lower'): put(n)
    for x in (3239.8, 3474.2):
        for z in (3020, 3480, 3940): put('separator_comb_bar', (x, 0, z), (0, 0, 0))
    for y in (-900, 0, 300, 900): put('separator_foot', (0, y, 0))
    for y in (-640, 640): put('casing_column', (3130, y, 0))
    with s.frame(at=CB, cyl=CK[k]):
        put('condensate_box'); put('condensate_water'); put('sight_glass_body', (2920, -186.6, 4310)); put('sight_glass_pane', (2920, -186.6, 4310)); put('level_alarm', T=FYp(3000, 4300, 148.4)@mat(rot=(0, 0, 180)))
        s.bolted(12, [DN(x, y, 4463.7) for x in (2843, 3097) for y in (-110, 0, 110)], L=26)
    door(FX(310, 6330, 4861))
# ================================================================ 3. diffuser duct from the turbocharger's outlet: flange, bellows, transition with vanes
AX, AY = TC_AIR_OUT['x'], TC_AIR_OUT['y']; AF = dict(od=790, id=630, t=30, pcd=725, n=20, d=24)
P('diffuser_top_flange', flange(790, 630, 30, 725, 20, 24), G); P('bellows_flange', flange(760, 630, 28, 700, 20, 20), G); P('diffuser_flange_gasket', tube(660, 632, 2.4), 'gasket')
def bellows(z0, z1, r0, r1, n, t=2.2):
    p = (z1-z0-20)/n; o = [(r0, z0)]
    for i in range(n): z = z0+10+i*p; o += [(r0, z), (r0+3, z+.12*p), (r1-4, z+.25*p), (r1, z+.38*p), (r1, z+.62*p), (r1-4, z+.75*p), (r0+3, z+.88*p)]
    o += [(r0, z1-10), (r0, z1)]; return lathe(o+[(r-t, z) for r, z in o[::-1]], 72)
P('diffuser_bellows', bellows(7034.4, 7186.8, 314, 336, 6), 'stainless')
x0, y0, x1, y1 = DOPEN; dc = lambda r, z: M.extrude(circ(AX-0, AY, 2*r, 64), 1).translate((0, 0, z))
def tr(g, z0=6591, z1=7003): return hull(dc(322+g, z1-1), bx((x0-12-g, y0-12-g, z0), (x1+12+g, y1+12+g, z0+1)))
def transition2():
    """shell, two ribs, both flanges as one welded piece"""
    inn = hull(dc(309.9, 7004), bx((x0, y0, 6589), (x1, y1, 6591))); f1 = xy(holes(rect(NX+2, -CW+2, 4860, NY-2), DB, 22), 6563, 6591.5); f2 = xy(circ(AX, AY, 760, 64)-CS.batch_boolean([circ(AX+350*cos(a), AY+350*sin(a), 22, 12) for a in range(9, 369, 18)], m3.OpType.Add), 6975.4, 7003.2)
    r = [tr(34) ^ bx((NX+4, -1500, z-6), (5000, 0, z+6)) for z in (6740, 6870)]; b = bead([(p[0], p[1], 6594) for p in along([(x0-14, y0-14), (x1+14, y0-14), (x1+14, y1+14), (x0-14, y1+14)], 40)], 8)
    return cut(union(tr(0), f1, f2, b, *r), inn, xy(rect(*DOPEN), 6550, 6592), cyl(619.8, 60, (AX, AY, 6960), n=64) ^ bx((0, -9999, 7002), (9999, 9999, 7100)))
P('diffuser_transition', transition2(), G)
inn1 = hull(dc(307, 7002), bx((x0+2, y0+2, 6589), (x1-2, y1-2, 6591)))
def dvane(k):
    yt = AY-150+150*k; yb = -930+190*k; z = np.linspace(6620, 6960, 9); u = (z-6620)/340; y = yb+(yt-yb)*(3*u**2-2*u**3); c = [(a, b) for a, b in zip(y, z)]; return yz(poly([(a-3, b) for a, b in c]+[(a+3, b) for a, b in c[::-1]]), 4000, 5000) ^ inn1
for k in range(3): P(f'diffuser_vane_{k+1}', dvane(k), 'steel')
P('diffuser_shelf_gasket', xy(holes(rect(NX+4, -CW+4, 4858, NY-4)-rect(x0-2, y0-2, x1+2, y1+2), DB, 22), NZ+.3, NZ+2.7), 'gasket')
for k in cooler():
    put('diffuser_transition'); put('diffuser_shelf_gasket'); [put(f'diffuser_vane_{j+1}') for j in range(3)]
    s.bolted(20, [UP(x, y, 6591.8) for x, y in DB], L=52)
    c = (AX, AY); s.put('diffuser_top_flange', T=UP(*c, 7217.1)@OFF['diffuser_top_flange']); s.put('bellows_flange', T=DN(*c, 7006)@OFF['bellows_flange']); put('diffuser_flange_gasket', (*c, 7003.4)); put('diffuser_bellows', c+(0,))
    s.bolted(20, [UP(*c, 7034.3)@q for q in ring(20, 350, a0=9)], L=84); 
    for q in ring(20, 350, a0=9): s.put('nut_m20', T=DN(*c, 6975.1)@q)
    s.bolted(24, [DN(*c, 7186.9)@q for q in ring(20, 362.5, a0=9)], L=110)
# ================================================================ 4. seat of the turbocharger on the cooler roof
SX = TC_X; # its tapped holes for the feet of the turbocharger and the holes of the dowels are drilled at the end, where turbo's own bolts stand
def seat():
    pad = lambda a, b, c, d: bx((a, b, 7168), (c, d, 7219.6), 2); top = [pad(SX-515, -770, SX+515, -456), pad(SX-515, 338, SX+515, 488)]
    w = [xz(poly([(3500, 6924), (NX-22, 6924), (NX-22, 7000), (4525, 7130), (4525, 7169), (3500, 7169)], [rrect(170, 110, 45, (3640, 7030)), rrect(170, 110, 45, (3880, 7030)), rrect(110, 110, 45, (4100, 7030))]), y-9, y+9) for y in (-740, -480)]
    w += [xz(poly([(3500, 6924), (4525, 6924), (4525, 7169), (3500, 7169)], [rrect(170, 110, 45, (x, 7030)) for x in (3640, 3880, 4130, 4380)]), y-9, y+9) for y in (353, 473)]
    c = [yz(poly([(-755, 6924), (478, 6924), (478, 7169), (338, 7169), (218, 7070), (-330, 7070), (-450, 7169), (-755, 7169)], [circ(30, 6985, 70)]), x-8, x+8) for x in (3508, 3760, 4010)]+[yz(poly([(-320, 6924), (478, 6924), (478, 7169), (338, 7169), (218, 7070), (-320, 7070)], [circ(30, 6985, 70)]), x-8, x+8) for x in (4260, 4517)]
    base = xy((rect(3448, -814, NX-18, -320)+rect(3448, -321, 4582, 542)), 6900.4, 6925); bd = [bead([(3505, y+k*13, 6928), (NX-30 if y < 0 else 4520, y+k*13, 6928)], 8, 2.2) for y in (-740, -480, 353, 473) for k in (-1, 1)]
    return cut(union(*top, *w, *c, base, *bd), [cyl(27, 60, (x, y, 6890), n=12) for x, y in SB])
P('turbocharger_seat', seat(), G)
for k in cooler():
    put('turbocharger_seat'); s.bolted(24, [UP(x, y, 6925.3) for x, y in SB], L=40)

# ================================================================ 5. seats and pads on the receiver for the neighbours
def near(y): return [(r-y, 36.6) for r in RINGY if abs(r-y) < 420]+[(r-y, 58) for r in JOINTS if abs(r-y) < 420]
def shellcut(y, extra=()):
    """what a seat on the shell must leave free, in a frame at height y: shell, ring stiffeners, joint flanges with their bolts, end covers"""
    c = [xz(outline(.4), -500, 500)]+[xz(outline(70.4), d-h, d+h) for d, h in near(y)]
    for e in (YA, YB):
        if abs(e-y) < 420: k = 1 if e == YA else -1; a = sorted((e-y-90*k, e-y+30*k)); c.append(xz(outline(70.4), *a))
    return c+list(extra)
def seats(name, y, body, key=None):
    """place the pieces of a seat that the ring stiffeners cut apart, each as its own part; equal ones only once"""
    k = f'{name}|{key}|{sorted((round(d), h) for d, h in near(y))}|{YA-y if abs(y-YA) < 420 else YB-y if abs(y-YB) < 420 else 0}'
    if k not in SEAT:
        SEAT[k] = []
        for q in body().decompose():
            if q.volume() > 4e4: n = f'{name}_{sum(len(v) for a, v in SEAT.items() if a.startswith(name+"|"))+1}'; SEAT[k].append(P(n, q, G))
    with s.frame(at=(0, y, 0), cyl=CY(y)):
        for n in SEAT[k]: put(n)
SEAT = {}
LEGS = [y for y, k in REC_FEET]         # legs of the exhaust receiver, as they stand
def legseat(y):
    dome = [xz(outline(-46), YA-y-139, YA-y-88)] if y < 0 else [xz(outline(-46), YB-y+88, YB-y+139)] if y > 23000 else []
    f = [d for d, h in near(y)]; o = []
    for a, b in ((1742, 2052), (2447, 2750)):
        o += [bx((a, -122, 6938), (b, 122, 6969.8)), *[bx((a+4, v-7, 6560), (b-4, v+7, 6939)) for v in (-112, -45, 45, 112) if all(abs(v-d) > 52 for d in f)], *[bx((x-7, -118, 6560), (x+7, 118, 6939)) for x in (a+72, b-72)]]
    lon = [bx((x-8, -400, ZT-1), (x+8, 400, ZT+53)) for x in (1720, 2060)]
    return cut(union(*o), dome, shellcut(y, lon), xz(poly([(1700, 6570), (2800, 6570), (2800, 6500), (1700, 6500)]), -200, 200))
for y in LEGS:
    seats('exhaust_leg_seat', y, lambda: legseat(y))
    with s.frame(cyl=CY(y)):
        for x in (1897.5, 2602.5): s.port('exhaust_leg_seat', (x, y, 6970), (0, 0, 1), 'exhaust', 0, 'pad 300 x 240, 4 bolts M30')
HTO = [-610]+[CYL[k]+(-610 if k < 7 else -610) for k in range(1, 14)]; HTO = [-610, 1070, 2750, 4430, 6110, 7790, 9470, 11150, 12060, 13740, 15420, 17100, 18780, 20460, 22140, 23360]; HTI = [770, 2450, 4130, 5810, 7490, 9170, 11305, 13440, 15120, 16800, 18480, 20160, 21840]        # stands of the jacket-water mains, as pipes has them
def endfill(y):
    """the seat's corner in front of the end cover's rim, between two bolt heads: full metal under the stud that stands there"""
    return [bx((1678, min(k*66, k*91)+e-y, 6952), (1712, max(k*66, k*91)+e-y, 6970.6)) for e, k in ((YA, -1), (YB, 1)) if abs(e-y) < 100]
def stand1(y): return union(cut(union(bx((1325, -110, 6942), (1727, 110, 6970.6), 2), *[xz(poly([(1330, 6943), (1722, 6943), (1722, 6880), (1400, 6560), (1330, 6560)]), v-6, v+6) for v in (-82, 82, 30) if v != 30 or y in (HTO[0], HTO[-1])]), [cyl(18, 80, (x, v, 6920)) for x in (1527, 1692) for v in (-82, 82)] if False else [], shellcut(y, [bx((1712, -400, ZT-1), (1728, 400, ZT+53))])), *endfill(y))
def stand2(y): return cut(union(bx((1196, -54, 6942), (1464, 54, 6970.6), 2), xz(poly([(1200, 6943), (1460, 6943), (1460, 6700), (1330, 6560), (1300, 6560)]), -7, 7)), shellcut(y))
for y in HTO:
    seats('water_main_stand_seat', y, lambda: stand1(y))
    with s.frame(cyl=CY(y)): s.port('ht_out_stand_seat', (1525, y, 6970.6), (0, 0, 1), 'pipes', 0, 'pad 400 x 220')
for y in HTI:
    seats('water_inlet_stand_seat', y, lambda: stand2(y))
    with s.frame(cyl=CY(y)): s.port('ht_in_stand_seat', (1330, y, 6970.6), (0, 0, 1), 'pipes', 0, 'pad 260 x 108')
LON = [bx((2600, -400, z-9), (2734, 400, z+9)) for z in (5000, 5560, 6060, 6370)]
GBR, GBC = (6378, 6629, 6880), (6318, 6599, 6880)            # rows of the gallery's bolts M20 on the receiver and on the coolers, columns +-69: tapped here
ghole = lambda x0, x1, zs, c=0: [cyl(20.4, x1-x0, (x0, c+v, z), 'x', n=16) for v in (-69, 69) for z in zs]
def gpad(y): return cut(union(bx((2734, -100, 6334), (2755.6, 100, 6945), 2), *[bx((2300, v-6, 6388), (2735, v+6, 6941)) for v in (-64, 64)], *[bx((2300, -96, z-6), (2735, 96, z+6)) for z in (6480, 6700, 6900)]), shellcut(y, LON[:3]), bx((2600, -400, 6300), (2745, 400, 6383)), ghole(2720, 2800, GBR))
def epad(q): return cut(union(bx((2752.4, -100, 6334), (2774, 100, 6945), 2), *[bx((XW+.3, min(-q*82, -q*94), z0), (2753, max(-q*82, -q*94), z1)) for z0, z1 in ((6390, 6640), (6660, 6940))], bead([(2753, q*(-YE), 6400), (2753, q*(-YE), 6930)], 5)), ghole(2751, 2800, GBR))
YE = 48
def bpad(y): return cut(union(bx((2736, -258, 5892), (2755.6, 258, 6408), 2), *[bx((2600, v-7, 5896), (2737, v+7, 6404)) for v in (-210, -90, 90, 210)], *[bx((2600, -254, z-7), (2737, 254, z+7)) for z in (5930, 6370)]), shellcut(y))
for y in [q for q in PLANES if not any(t-1500 < q < t+1500 for t in TC_Y) and YA < q < YB]:
    seats('gallery_bracket_pad', y, lambda: gpad(y))
    with s.frame(cyl=CY(y)): s.port('gallery_bracket_pad', (2755.6, y, 6754), (1, 0, 0), 'gallery', 0, 'pad 200 wide, Z 6334..6945, six holes M20')
for q, y, n in ((-1, -640, 'fore'), (1, 23390, 'aft')):     # at the ends the pad lies on the edge of the end flange, one web back to the side wall
    P('gallery_bracket_pad_end_'+n, epad(q), G)
    with s.frame(at=(0, y, 0), cyl=CY(y)): put('gallery_bracket_pad_end_'+n); s.port('gallery_bracket_pad', (2774, 0, 6754), (1, 0, 0), 'gallery', 0, 'pad 200 wide, Z 6334..6945, six holes M20')
for y in BRACE:
    seats('top_bracing_pad', y, lambda: bpad(y))
    with s.frame(cyl=CY(y)): s.port('top_bracing_pad', (2755.6, y, 6150), (1, 0, 0), 'gallery', 0, 'pad 516 x 516')
P('cooler_bracket_pad', cut(union(bx((4914, -98, 6280), (4934.6, 98, 6945), 2), *[bx((4861.3, v-6, 6286), (4915, v+6, 6900)) for v in (-60, 60)]), bx((4850, -7.6, 6270), (4931.2, 7.6, 7000)), [bx((4850, -200, z-15), (4920, 200, z+15)) for z in (6330, 6700)], ghole(4911, 4990, GBC)), G)
P('cooler_bracket_pad_beside_duct', cut(union(bx((4914, -98, 6280), (4934.6, 98, 6945), 2), *[bx((4861.3, v-6, 6286), (4915, v+6, 6540)) for v in (-60, 60)], *[bx((4880, v-6, 6600), (4915, v+6, 6940)) for v in (-60, 60)]), bx((4850, -7.6, 6270), (4931.2, 7.6, 6561)), bx((4850, -200, 6315), (4920, 200, 6345)), (tr(35)+tr(1)).translate((0, 900, 0)), ghole(4911, 4990, GBC)), G)
P('cooler_bracket_pad_beside_door', cut(union(bx((4914, -98, 6280), (4934.6, 98, 6945), 2), *[bx((4861.3, v-6, 6286), (4915, v+6, 6900)) for v in (-60, 60)]), [bx((4850, -200, z-15), (4920, 200, z+15)) for z in (6330, 6700)], ghole(4911, 4990, GBC)), G)
for k in cooler():
    for y, n in ((-900, 'cooler_bracket_pad_beside_duct'), (-225, 'cooler_bracket_pad_beside_door'), (900, 'cooler_bracket_pad')): put(n, (0, y, 0)); s.port('gallery_bracket_pad', (4934.6, y, 6754), (1, 0, 0), 'gallery', 0, 'pad 196 wide, Z 6280..6945, six holes M20')
# ---- vertical stiffeners on the inner wall between the necks
P('inner_wall_stiffener', union(rib((1309.4, 0, 5330), (1309.4, 0, 6500), 12, 58, (-1, 0, 0)))-xz(outline(.35), -40, 40), G)
for y in PLANES:
    if YA < y < YB and y not in JOINTS:
        with s.frame(at=(0, y, 0), cyl=CY(y)): put('inner_wall_stiffener')
# ================================================================ 6. brackets to the A-frames, struts under the coolers, feet
fx = lambda z: wall_x(z)+33; SL_ = (wall_x(424)-wall_x(4770))/(4770-424); CA, SA = 1/math.hypot(1, SL_), SL_/math.hypot(1, SL_)
WALL = lambda z, y=0: fr((0, 1, 0), (-SA, 0, CA), (CA, 0, SA), (fx(z), y, z))
half = lambda z0, z1, g: poly([(fx(z0)+g, z0), (4000, z0), (4000, z1), (fx(z1)+g, z1)])
def bracket():
    o = xz(poly([(1000, 4341), (2425, 4341), (2425, 4285), (1500, 3760), (1000, 3760)], [circ(1640, 4120, 170), circ(1900, 4210, 120)]) ^ half(3700, 4400, 33), -8, 8)
    w = union(*[o.translate((0, v, 0)) for v in (-50, 50)], xz(rect(1000, 4340, 2430, 4358) ^ half(3700, 4400, 33), -150, 150), xz(poly([(1500, 3745), (2425, 4270), (2425, 4286), (1500, 3761)]) ^ half(3700, 4400, 33), -110, 110), *[bx((x, -43, 4290-(2425-x)*.5), (x+12, 43, 4341)) for x in (1760, 2060, 2400)])
    b = plate(holes(rrect(330, 640, 20), BB, 39), 32, 2).translate((0, 0, .8)).transform(WALL(4050)[:3]); return union(w, b, *[cyl(60, 16, (x, v, 4325)) for x in (1960, 2340) for v in (-80, 80)])        # four bosses under the plate, tapped M30
BB = [(q*135, v) for q in (-1, 1) for v in (-270, -100, 70, 235)]
P('receiver_bracket', bracket(), G)
def foot(): return cut(union(bx((1900, -150, 4358.5), (2400, 150, 4389.6)), *[bx((1930, v-7, 4380), (2370, v+7, 4600)) for v in (-118, 118)]), [cyl(33, 90, (x, v, 4330)) for x in (1960, 2340) for v in (-80, 80)], xz(outline(.4), -400, 400), xz(outline(70.3), -58, 58), [bx((x-8, -400, ZB-53), (x+8, 400, ZB+9)) for x in (2050, 2170)])
P('receiver_foot', foot(), G)
def strutc(d):
    """box arm from the A-frame to the inner wall of the casing, its far end shifted d along Y"""
    pl = plate(holes(rrect(300, 520, 20), SBB, 33), 32, 2).translate((0, 0, .8)).transform(WALL(3180)[:3])
    pan = lambda h: poly([(1300, -h), (2744, d-h), (2744, d+h), (1300, h)]); web = lambda q: M.extrude(poly([(1300, q-6), (2744, d+q-6), (2744, d+q+6), (1300, q+6)]), 186).translate((0, 0, 3087))
    arm = union(xy(pan(110), 3072, 3088), xy(pan(110), 3272, 3288), web(-60), web(60)) ^ xz(half(2600, 4381, 33), -900, 900)
    return cut(union(arm, pl, bx((2743, d-155, 2955), (2770.4, d+155, 3395), 2)), [cyl(33, 60, (2730, d+q, z), 'x') for q, z in STB])
SBB = [(q*120, v) for q in (-1, 1) for v in (-215, -72, 72, 215)]
P('cooler_strut', strutc(0), G); P('cooler_strut_aft', strutc(-STA), G)
for y in PLANES[1:-1]:
    with s.frame(at=(0, y, 0), cyl=CY(y)):
        put('receiver_bracket'); s.bolted(36, [WALL(4050)@mat((a, b, 33.1)) for a, b in BB], L=62); put('receiver_foot'); s.bolted(30, [UP(x, v, 4389.9) for x in (1960, 2340) for v in (-80, 80)], L=62)
        for o in [round(y-c) for c in TC_Y if round(y-c) in (-420, CW)]:
            d = 0 if o < 0 else -STA; put('cooler_strut' if o < 0 else 'cooler_strut_aft'); put('cooler_strut_backing', (0, d, 0)); s.bolted(30, [FXm(d+q, z, 2742.7) for q, z in STB], L=103)
            s.bolted(30, [WALL(3180)@mat((a, b, 33.1)) for a, b in SBB], L=60)
# ================================================================ 7. drains: receiver header with float traps, condensate from the separators
P('drain_boss', cut(tube(70, 30, 40, (2300, 0, 4442)), xz(outline(.4), -99, 99)), G); P('drain_branch', sweep([(2300, 0, 4441), (2300, 0, 4384), (2384, 0, 4300), (2448, 0, 4300)], 34, 50, 26), 'steel'); P('drain_branch_union', M.extrude(hexagon(52), 30)-cyl(34.6, 60, (0, 0, -9)), 'brass')
HZ = (2480, 4300)
for j, (a, b) in enumerate(((YA+40, 4183), (4217, 11813), (11847, 18533), (18567, YB-40))):
    L = b-a; c = (a+b)/2; hs = [y for y in CYL if a < y < b]
    P(f'receiver_drain_header_{j+1}', cut(tube(60, 52, L, (HZ[0], -L/2, HZ[1]), 'y'), [cyl(26, 40, (HZ[0]-40, y-c, HZ[1]), 'x') for y in hs]+[cyl(30, 40, (HZ[0], y-c, HZ[1]-40)) for y in (6500, 17400) if a < y < b]), 'steel')
    with s.frame(at=(0, c, 0), cyl=CY(c)): put(f'receiver_drain_header_{j+1}')
for y in JOINTS:
    with s.frame(cyl=CY(y)): s.joint((HZ[0], y, HZ[1]), (0, 1, 0), 60, dict(od=140, pcd=105, n=4, d=14, t=15))
P('header_blind_flange', cut(cyl(140, 14, c=1), [cyl(15, 40, (52.5*cos(a), 52.5*sin(a), -9)) for a in range(45, 405, 90)]), 'steel')
P('header_end_flange', tube(140, 60.4, 14, c=1), 'steel')
for y, f, c in ((YA+40, FYm, 1), (YB-40, FYp, 14)):
    with s.frame(cyl=c):
        T = f(*HZ, y); put('header_end_flange', T=T@mat((0, 0, -13))); put('header_blind_flange', T=T@mat((0, 0, 1.3))); s.bolted(14, [T@mat((0, 0, 15.4))@q for q in ring(4, 52.5, a0=45)], L=34)
P('header_hanger', cut(union(tube(74, 60.6, 24, (HZ[0], -12, HZ[1]), 'y'), bx((HZ[0]-4, -12, HZ[1]+34), (HZ[0]+4, 12, 4600))), xz(outline(70.5), -99, 99)), 'galv')
for y in RINGY:
    with s.frame(at=(0, y, 0), cyl=CY(y)): put('header_hanger')
for i in range(14):
    with s.frame(at=(0, CYL[i], 0), cyl=i+1):
        put('drain_boss'); put('drain_branch'); s.put('drain_branch_union', at=(2300, 0, 4407.5)); s.put('drain_branch_union', at=(2405, 0, 4300), rot=(0, 90, 0))
P('float_trap_body', cut(union(lathe([(0, 0), (70, 0), (78, 8), (78, 100), (64, 128), (40, 140), (0, 140)], 32).rotate((0, 90, 0)).translate((-70, 0, 0)), cyl(56, 104, (0, 0, 0)), cyl(56, 102, (0, 0, -102)), tube(110, 33, 12, (0, 0, 92)), tube(110, 33, 12, (0, 0, -102))), lathe([(0, -1), (62, -1), (66, 8), (66, 96), (56, 117), (36, 128), (0, 128)], 32).rotate((0, 90, 0)).translate((-70, 0, 0)), cyl(33, 220, (0, 0, -110), n=20)), 'cast_paint')      # hollow: the chamber of the float; the float and its needle are not drawn
P('float_trap_cover', union(cyl(196, 14, (-84.3, 0, 0), 'x', c=2), cyl(90, 16, (-100, 0, 0), 'x', c=3), M.extrude(hexagon(28), 14).rotate((0, -90, 0)).translate((-100, 0, 0))), 'cast_paint')
def trap(x, y, z):
    """float trap between a flange above and a drain flange below, which waits for pipes"""
    T = UP(x, y, z); put('float_trap_body', T=T); put('float_trap_cover', T=T); s.bolted(10, [T@mat((-84.6, 84*cos(a), 84*sin(a)), (0, -90, 0)) for a in range(0, 360, 45)], L=20)
P('trap_flange', flange(140, 48, 17, 105, 0, 14), 'steel')          # 15 thick over the raised face, tapped M14 where the bolts of pipes stand: the trap is right behind, no room for nuts
def outlet(x, y, z, name):
    s.put('trap_flange', T=DN(x, y, z)@OFF['trap_flange']); s.port(name, (x, y, z), (0, 0, -1), 'pipes', 60, 'flange 140/105, 4 tapped M14, 15 deep')
for y in (6500, 17400):
    with s.frame(cyl=CY(y)):
        trap(HZ[0], y, HZ[1]-138); put('trap_neck', T=UP(HZ[0], y, HZ[1])) if 'trap_neck' in s.P else put(P('trap_neck', tube(42, 32, 6, (0, 0, -33.6)), 'steel'), T=UP(HZ[0], y, HZ[1])); outlet(HZ[0], y, HZ[1]-138-104-15.2, 'receiver_drain')
P('condensate_pipe', sweep([(2849, 0, 4350), (2740, 0, 4350), (2740, 0, 4290)], 42, 40, 33), 'steel')
for k in cooler():
    with s.frame(at=CB, cyl=CK[k]): put('condensate_pipe'); trap(2740, 0, 4185.5); outlet(2740, 0, 4185.5-119.2, 'condensate_drain'); s.port('condensate_level_alarm', (3070, 222.4, 4300), (1, 0, 0), 'wiring', 18, 'cable gland')
    for q, n in ((-1, 'cooler_water_in'), (1, 'cooler_water_out')): s.port(n, (WN[q][0] if WAY[k] < 0 else 2*IX-WN[q][0], -q*1520*WAY[k], WN[q][1]), (0, -q*WAY[k], 0), 'pipes', 273, 'kit flange fl(273), 12 bolts M20')
# ================================================================ 8. three auxiliary blowers: suction from the outer chamber, delivery through a flap into the inner one. Motor upright
BX, BZ0, BZ1 = 2330, 7075, 7310; BA = np.linspace(90, 450, 49); LEG3 = [(BX+305*cos(a), 305*sin(a)) for a in (-135, -45, 60)]; BF = [(y, 7048) for y in (104, 235, 366)]+[(y, z) for y in (104, 366) for z in (7150, 7240)]; DF = along([(1675, 99), (1955, 99), (1955, 371), (1675, 371)], 135)
def scroll(g):
    a = poly([(BX+(250+95*(q-90)/360+g)*cos(q), (250+95*(q-90)/360+g)*sin(q)) for q in BA]); return a+rect(1950, 125-g, BX, 345+g)
SB_ = even(CS.batch_hull([scroll(22) ^ rect(2100, -500, 3000, 500)]), 22); BSC = [p for p, _ in SB_ if p[0] > 2110]+[(x, y) for x in (1980, 2050) for y in (103, 367)]
P('blower_volute', union(xy(scroll(8)-scroll(0), BZ0, BZ1), xy(scroll(34)-scroll(0), BZ1-10, BZ1), xy(scroll(8)-circ(BX, 0, 356, 48), BZ0-8, BZ0+.5), *[cut(xy(rrect(112, 112, 8, (x, y)), BZ0-8, BZ0), cyl(356, 40, (BX, 0, BZ0-20), n=48)) for x, y in LEG3], yz(holes(rect(85, BZ0-47, 385, BZ1)-rect(125, BZ0, 345, BZ1-10), BF, 13), 1950, 1962)), C_)
P('blower_cover', union(xy(holes(scroll(34), BSC, 11)-circ(BX, 0, 60, 24)-CS.batch_boolean([circ(BX+210*cos(a), 210*sin(a), 12.8, 12) for a in np.arange(22.5, 360, 45)], m3.OpType.Add), BZ1+.5, BZ1+10), *[bx((236, -4, -1), (276, 4, 20)).rotate((0, 0, a)).translate((BX, 0, BZ1+9.5)) for a in range(0, 360, 45)]), C_)
P('blower_inlet_neck', cut(union(tube(424, 400, 400, (BX, 0, 6574), n=64), tube(540, 400, 16, (BX, 0, 6974), n=64), bead([(BX+214*cos(a), 214*sin(a), 6972) for a in range(0, 360, 6)], 6)), xz(outline(.4), -400, 400)), G)
P('blower_inlet_cone', cut(lathe([(200, 0), (270, 0), (270, 14), (212, 14), (212, 76), (176, 76), (165, 100), (150, 128), (146, 128), (160, 98), (166, 72), (200, 38)], 64), [cyl(15, 60, (246*cos(a), 246*sin(a), -20)) for a in range(15, 375, 30)]).translate((BX, 0, 6990.6)), C_)
def impeller():
    bl = []
    for a in range(0, 360, 30):
        r = np.linspace(82, 218, 8); th_ = np.radians(a-52*((r-82)/136)); c = np.c_[r*np.cos(th_), r*np.sin(th_)]; t = np.gradient(c, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; n = np.c_[-t[:, 1], t[:, 0]]*2.5; bl.append(xy(poly([tuple(q) for q in np.r_[c+n, (c-n)[::-1]]]), 0, 100))
    sh = lathe([(152, 40), (158, 40), (176, 62), (220, 82), (220, 87), (174, 68), (152, 46)], 48); env = lathe([(0, 0), (220, 0), (220, 84), (175, 64.5), (155, 42), (60, 42), (0, 42)], 48); return union(cyl(440, 6, (0, 0, 0)), sh, *[b ^ env for b in bl]).mirror((0, 0, 1)).translate((0, 0, 0))+lathe([(24.2, -60), (46, -60), (62, -6), (62, 22), (24.2, 22)], 32)
P('blower_impeller', cut(impeller(), cyl(47.96, 200, (0, 0, -100), n=40)).translate((BX, 0, 7215)), 'steel'); P('blower_shaft', union(cyl(48, 280, (BX, 0, 7150), c=2, n=40), cyl(70, 20, (BX, 0, 7130.5), c=3)), 'ground'); P('blower_shaft_seal', tube(110, 49, 24, (BX, 0, BZ1+10.6), c=2), 'bronze')
P('blower_motor_stool', cut(union(tube(460, 330, 18, (BX, 0, BZ1+10.4)), tube(380, 356, 150, (BX, 0, BZ1+28)), tube(440, 330, 18, (BX, 0, 7478)), *[bx((BX+172, -6, BZ1+20), (BX+206, 6, 7480)).translate((-BX, 0, 0)).rotate((0, 0, a)).translate((BX, 0, 0)) for a in range(45, 405, 90)]), [cyl(17, 60, (BX+200*cos(a), 200*sin(a), 7460), n=12) for a in range(0, 360, 45)], [cyl(12.8, 60, (BX+210*cos(a), 210*sin(a), 7300), n=12) for a in np.arange(22.5, 360, 45)], [bx((-60, 100, 7360), (60, 260, 7460), 4).rotate((0, 0, a)).translate((BX, 0, 0)) for a in range(0, 360, 90)]), C_)
P('shaft_coupling', union(tube(120, 47.96, 44, (BX, 0, 7386), c=2, n=40), tube(120, 47.96, 44, (BX, 0, 7436), c=2, n=40), tube(100, 48.6, 8, (BX, 0, 7429))), 'steel')
def torus_(r, w, h): return lathe([(r-w/2+8, -h/2+26-26), (r+w/2-8, -h/2), (r+w/2, -h/2+10), (r+w/2, h/2), (r-w/2, h/2), (r-w/2, -h/2+10)], 60)      # end turns of a winding, taped and varnished
fins = union(cyl(336, 372, (0, 0, 0), n=60), *[bx((160, -2, 6), (200, 2, 366)).rotate((0, 0, a)) for a in range(0, 360, 9) if not 333 < a and not a < 27 and not 258 < a < 282], cyl(48, 20, (0, -158, 330), (0, -1, 0)), bx((120, -84, 60), (196, 84, 300), 3))
P('motor_frame', cut(fins, cyl(296, 372.4, (0, 0, -.2), n=60), cyl(20.04, 40, (0, -145, 330), (0, -1, 0), n=20)).translate((BX, 0, 7520)), G); P('motor_flange_shield', cut(union(lathe([(26.4, 0), (220, 0), (220, 16), (178, 20), (178, 23.5), (26.4, 23.5)], 48), tube(112, 90.04, 25, (0, 0, 23)), *[bx((60, -5, 16), (172, 5, 23)).rotate((0, 0, a)) for a in range(0, 360, 60)]), [cyl(17, 60, (200*cos(a), 200*sin(a), -20), n=12) for a in range(0, 360, 45)], [cyl(31, 40, (200*cos(a), 200*sin(a), 16.1), n=20) for a in range(0, 360, 45)]).translate((BX, 0, 7496.3)), G)
P('motor_rear_shield', union(lathe([(26.4, 0), (178, 0), (178, 26), (110, 40), (26.4, 40)], 48), tube(112, 90.04, 25, (0, 0, -24.8))).translate((BX, 0, 7892.3)), G)
# inside the motor: laminated core with its winding, rotor on the shaft, two ball bearings; the shaft carries the coupling half below and the fan above
P('motor_stator_core', cut(cyl(295.4, 220, n=60), cyl(190, 230, (0, 0, -5), n=60), [box(5, 24, 230, (103*cos(a), 103*sin(a), 110)).rotate((0, 0, 0)) if False else box(24, 5, 230, (103, 0, 110)).rotate((0, 0, a)) for a in range(0, 360, 10)]).translate((BX, 0, 7596)), 'steel'); P('motor_winding_head', union(torus_(118, 40, 52)), 'copper')
P('motor_rotor', union(tube(188, 51.96, 220, n=40), tube(180, 130, 14, (0, 0, -14)), tube(180, 130, 14, (0, 0, 220))).translate((BX, 0, 7596)), 'steel'); P('motor_shaft', union(cyl(48, 47, (BX, 0, 7435), c=2, n=40), cyl(52, 473, (BX, 0, 7481.4), n=40)), 'ground'); P('motor_bearing', union(tube(90, 78, 23), tube(64, 51.98, 23, n=40), *[sphere(12.4).translate((35.5*cos(a), 35.5*sin(a), 11.5)) for a in range(0, 360, 36)]), 'ground')
P('motor_fan_cowl', cut(union(lathe([(192, 0), (196, 0), (196, 128), (180, 146), (0, 146), (0, 142), (178, 142), (192, 126)], 48), *[bx((176, -14, -17.5), (194, 14, 30)).rotate((0, 0, a)) for a in (45, 135, 225, 315)]), [box(6, 2*math.sqrt(150**2-x**2), 40, (x, 0, 146)) for x in range(-140, 141, 14)]).translate((BX, 0, 7936)), G)
P('motor_fan', (union(cyl(330, 5, (0, 0, 0)), *[bx((60, -2, 4), (160, 2, 60)).rotate((0, 0, a)) for a in range(0, 360, 40)], cyl(70, 60))-cyl(51.98, 200, (0, 0, -100), n=40)).translate((BX, 0, 7950)), 'plastic_black')
P('motor_terminal_box', cut(union(bx((BX+196.4, -82, 7590), (BX+290, 82, 7800), 6), bx((BX+290, -88, 7584), (BX+302, 88, 7806), 3), *[cyl(40, 30, (BX+240, y, 7562)) for y in (-40, 40)], *[M.extrude(hexagon(48), 14).translate((BX+240, y, 7574)) for y in (-40, 40)]), [cyl(8.8, 40, (BX+280, a, b), 'x') for a in (-78, 78) for b in (7594, 7796)]), 'paint_grey')
P('delivery_elbow', cut(union(xz(poly([(1949.5, BZ1+8), (1812, BZ1+8), (1745, 7280), (1704, 7213), (1692, 7150), (1692, 6992), (1938, 6992), (1938, BZ0-9), (1949.5, BZ0-9)]), 117, 353), yz(rect(85, BZ0-47, 385, BZ1+8), 1937, 1949.5), xy(holes(rrect(320, 312, 12, (1815, 235)), DF, 15), 6991, 7003)), xz(poly([(1960, BZ1), (1815, BZ1), (1752, 7274), (1712, 7210), (1700, 7150), (1700, 6980), (1930, 6980), (1930, 7046), (1960, BZ0)]), 125, 345)), G)
P('delivery_seat', cut(union(xy(rrect(246, 236, 8, (1815, 235))-rrect(230, 220, 4, (1815, 235)), 6700, 6990), xy(rrect(320, 312, 12, (1815, 235))-rrect(230, 220, 4, (1815, 235)), 6974, 6988.4)), xz(outline(.4), -500, 500), cyl(26.3, 400, (1735, 60, 6950), 'y')), G)
P('delivery_flap', cut(union(plate(rect(-4, -106, 200, 106), 6).translate((0, 0, -3)), cyl(38, 208, (0, -104, 0), 'y')), cyl(26.02, 240, (0, -120, 0), 'y')).rotate((0, 58, 0)).translate((1735, 235, 6950)), 'stainless'); P('flap_spindle', cyl(26, 330, (1735, 84, 6950), 'y', c=2), 'stainless')
P('flap_counterweight_lever', union(tube(50, 26.02, 26, (0, 92, 0), 'y'), bx((-190, 98, -10), (-12, 112, 10), 2), cyl(90, 46, (-190, 82, 0), 'y', c=4)).rotate((0, 20, 0)).translate((1735, 0, 6950)), 'forged')
for k, (x, y) in enumerate(LEG3): P(f'blower_leg_{k+1}', cut(union(tube(60, 48, 500, (0, 0, 6560)), box(110, 110, 12, (0, 0, 7060.6)), *[bx((-4, q*29, 7000), (4, q*53, 7056)) for q in (-1, 1)]).translate((x, y, 0)), xz(outline(.4), -999, 999)), G)
P('blower_inlet_screen', union(tube(398, 384, 24, n=48), *[box(3, 2*math.sqrt(193**2-x**2), 14, (x, 0, 12)) for x in range(-180, 181, 24)], *[box(2*math.sqrt(193**2-y**2), 5, 6, (0, y, 5)) for y in (-100, 0, 100)]).translate((BX, 0, 6960)), 'steel')
for y in BLOWER['y']:
    with s.frame(at=(0, y, 0), cyl=CY(y)):
        for n in ('blower_volute', 'blower_cover', 'blower_inlet_neck', 'blower_inlet_cone', 'blower_impeller', 'blower_shaft', 'blower_shaft_seal', 'blower_motor_stool', 'shaft_coupling', 'motor_frame', 'motor_flange_shield', 'motor_rear_shield', 'motor_fan_cowl', 'motor_fan', 'motor_stator_core', 'motor_rotor', 'motor_shaft', 'motor_terminal_box', 'delivery_elbow', 'delivery_seat', 'delivery_flap', 'flap_spindle', 'flap_counterweight_lever', 'blower_leg_1', 'blower_leg_2', 'blower_leg_3', 'blower_inlet_screen'): put(n)
        s.bolted(10, [UP(a, b, BZ1+10.2) for a, b in BSC], L=20); s.bolted(14, [UP(BX+246*cos(a), 246*sin(a), 7004.8) for a in range(15, 375, 30)], L=30); s.bolted(16, [UP(BX+200*cos(a), 200*sin(a), 7512.6) for a in range(0, 360, 45)], L=40); s.bolted(12, [FX(a, b, 1962.2) for a, b in BF], L=25); s.bolted(14, [UP(a, b, 7003.3) for a, b in DF], L=36)
        s.bolted(12, [UP(BX+210*cos(a), 210*sin(a), BZ1+28.6) for a in np.arange(22.5, 360, 45)], L=22); s.bolted(8, [FX(a, b, BX+302.2) for a in (-78, 78) for b in (7594, 7796)], L=14)
        put('motor_winding_head', (BX, 0, 7570)); put('motor_winding_head', (BX, 0, 7842)); put('motor_bearing', (BX, 0, 7520.4)); put('motor_bearing', (BX, 0, 7868.8))
        put('eye_bolt_m20', (BX, -178.3, 7850), (90, 0, 0)); s.port('blower_motor_cable', (BX+240, 40, 7562), (0, 0, -1), 'wiring', 24, 'cable gland'); plaque(FYm(BX, 7200, -306.0), 120, 60)
# ================================================================ 9. gauges, lugs, lifting beam, sensors, numbers
P('gauge_board', cut(union(plate(rrect(430, 340, 16), 5, .8)), [cyl(9, 30, (x, y, -9)) for x in (-195, 195) for y in (-105, 105)]), G); P('gauge_board_bar', bx((4929.7, -893, -20), (4937, -457, 20), 1), 'steel'); P('manometer_board', bx((-34, -130, 5.3), (34, 130, 15), 2), 'paint_white')
P('manometer_tube', sweep([(-14, 110, 21), (-14, -100, 21), (14, -100, 21), (14, 110, 21)], 9, 14, 6), 'glass'); P('manometer_clip', union(bx((-24, -5, 15.3), (24, 5, 17)), bx((-24, -5, 25.8), (24, 5, 28)), *[bx((k*22-2, -5, 16), (k*22+2, 5, 27)) for k in (-1, 1)]), 'brass')
P('tapping_boss', union(cyl(36, 14, c=1), M.extrude(hexagon(27), 16).translate((0, 0, 13)), cyl(16, 12, (0, 0, 28)))-cyl(7, 60, (0, 0, -5), n=12), 'brass')
def cpipe(name, pts, d=10):
    if name not in s.P: P(name, sweep(pts, d, 3.2*d, d-3, n=8), 'copper')
    put(name)
P('lifting_lug', cut(union(bx((0, -11, -80), (68, 11, 60), 2), bx((0, -11, -80), (4, 11, 60))) ^ xz(poly([(-1, -80), (20, -80), (68, -20), (68, 40), (48, 60), (-1, 60)]), -20, 20), cyl(40, 60, (34, -30, 14), 'y')), G)
P('lifting_beam', union(bx((3780, 1158, 6850), (3860, 1880, 6860)), bx((3780, 1158, 6740), (3860, 1880, 6750)), bx((3816, 1158, 6749), (3824, 1880, 6851)), bx((3740, 1151, 6700), (3900, 1163, 6880)), bx((3780, 1870, 6740), (3860, 1880, 6860)), yz(poly([(1160, 6700), (1160, 6742), (1330, 6742)]), 3816, 3824))-union([cyl(17, 60, (x, 1130, z), 'y') for x in (3755, 3885) for z in (6720, 6860)]), 'paint_yellow')
P('beam_trolley', union(*[bx((3820+k*58-4, 1600, 6700), (3820+k*58+4, 1760, 6810), 2) for k in (-1, 1)], *[cyl(56, 18, (3820+(28 if k > 0 else -46), y, 6779), 'x', c=2) for k in (-1, 1) for y in (1640, 1720)], *[cyl(18, 14, (3820+(44 if k > 0 else -58), y, 6779), 'x') for k in (-1, 1) for y in (1640, 1720)], cyl(24, 124, (3758, 1680, 6718), 'x')), 'steel')
P('chain_hoist', union(cyl(150, 90, (3775, 1680, 6620), 'x', c=8), bx((3808, 1660, 6680), (3832, 1700, 6702), 2), cyl(120, 40, (3735, 1680, 6620), 'x', c=5)), 'paint_yellow')
P('hoist_chain', union(*[move(union(*[sweep([(11*cos(a), 17*sin(a), 0), (11*cos(a+45), 17*sin(a+45), 0)], 7, 0, n=6) for a in range(0, 360, 45)]), (3820, 1680, 6534-26*k), (90, 0, 90*(k % 2))) for k in range(9)]), 'forged')
P('hoist_hook', union(cyl(40, 40, (3820, 1680, 6266), c=4), sweep([(3820, 1680, 6270), (3820, 1680, 6236), (3820, 1650, 6206), (3820, 1650, 6176), (3820, 1680, 6156), (3820, 1712, 6178), (3820, 1716, 6206)], 20, 24, n=10)), 'forged')
SEG7 = ['abcdef', 'bc', 'abged', 'abgcd', 'fgbc', 'afgcd', 'afgedc', 'abc', 'abcdefg', 'abcdfg']; SGE = dict(a=(0, 66, 60, 16), d=(0, -66, 60, 16), g=(0, 0, 60, 16), b=(30, 33, 16, 82), c=(30, -33, 16, 82), f=(-30, 33, 16, 82), e=(-30, -33, 16, 82))
def number(T, n):
    """stencilled number, 150 high"""
    c = str(n); s.kind(f'stencil_number_{n}', lambda: M.extrude(reads(CS.batch_boolean([rrect(w, h, 4, (x+(k-(len(c)-1)/2)*100, y)) for k, ch in enumerate(c) for x, y, w, h in (SGE[q] for q in SEG7[int(ch)])], m3.OpType.Add)), .5), 'paint_white'); s.put(f'stencil_number_{n}', T=T@mat((0, 0, .3)))
for i in range(14):
    with s.frame(at=(0, CYL[i], 0), cyl=i+1):
        y = -560 if i not in (0,) else 140
        if not tcnear(CYL[i]+y, 1700) and not any(abs(CYL[i]+y-r) < 420 for r in RV+BRACE): number(FX(y, 5280, XW), NO(i))
        elif not tcnear(CYL[i], 1500) and not any(abs(CYL[i]-r) < 420 for r in BRACE): number(FX(0, 6180, XW), NO(i))
        s.port('fire_sensor', (1912, -200 if i == 10 else -130, 6996.5), (1, 0, 0), 'wiring', 22, 'cable gland')
for i in (0, 2, 4, 6, 7, 9, 11, 13):
    with s.frame(at=(0, CYL[i], 0), cyl=i+1):
        v = {13: -420, 9: -420, 6: 370}.get(i, 420); s.put(K('thermometer_boss', lambda: tube(44, 21, 26, (0, 0, .3), c=1), G), T=UP(1880, v, ZT)@OFF['thermometer_boss']); s.thermometer((1880, v, ZT+14.6), (0, 0, 1), 160)
for k in cooler():
    with s.frame(at=(XO-4861, 0, -330), cyl=CK[k]):          # on the step of the casing, at the height of a man on the platform 4230. Two tappings above the tubes, before the air has passed them, two below, behind them: one of each leads to a dial, one of each to a leg of the water column
        for z in (-105, 105): put('gauge_board_bar', (0, 0, 5480+z))
        T = FX(-675, 5480, 4937.4); put('gauge_board', T=T); s.bolted(8, [T@mat((x, v, 5.2)) for x in (-195, 195) for v in (-105, 105)], L=14); put('manometer_board', T=T@mat((150, 20, 0))); put('manometer_tube', T=T@mat((150, 20, 0))); [put('manometer_clip', T=T@mat((150, v, 0))) for v in (-50, 90)]
        for y in (-805, -675): s.gauge((4944, y, 5550), (1, 0, 0), 100)          # left: before the tubes, right: behind them
        for n, p in (('dial_before', [(4891, -740, 5680), (4959, -740, 5680), (4959, -740, 5420), (4959, -805, 5420), (4959, -805, 5469.7)]), ('dial_behind', [(4891, -675, 4630), (4959, -675, 4630), (4959, -675, 5469.7)]),
                     ('column_before', [(4891, -511, 5680), (4958.4, -511, 5680), (4958.4, -511, 5610.4)]), ('column_behind', [(4891, -604, 4630), (4958.4, -604, 4630), (4958.4, -604, 5680), (4958.4, -539, 5680), (4958.4, -539, 5610.4)])):
            cpipe(f'gauge_pipe_{n}', p); put('tapping_boss', T=FX(p[0][1], p[0][2], 4861.3))
        for y in (-539, -511): s.put(K('manometer_union', lambda: union(tube(11.8, 10.1, 8), tube(11.8, 9.1, 8, (0, 0, -8))), 'brass'), T=mat((4958.4, y, 5610.2)))
        for y in (-675, -604): put(K('gauge_pipe_clip', lambda: bx((4861.3, -10, 5172), (4970, 10, 5188), 1)-cyl(10.1, 40, (4958.6, 0, 5160)), 'steel'), (0, y, 0))
    for y, z in ((1010, 6800), (310, 6800), (-1010, 6460)): put('lifting_lug', T=mat((4861.3, y, z)))
    for y, z in ((-CWO-.3, 6720),): put('lifting_lug', T=fr((0, -1, 0), (1, 0, 0), (0, 0, 1), (2980, -CWO-.3, 6720)))
    with s.frame(at=(IX-3820, CWO-1150, 0), cyl=CK[k]):
        for n in ('lifting_beam', 'beam_trolley', 'chain_hoist', 'hoist_chain', 'hoist_hook'): put(n)
        s.bolted(16, [FYp(x, z, 1163.3) for x in (3755, 3885) for z in (6720, 6860)], L=46)
    plaque(FX(-220, 5270, XO+.3), 300, 180); plaque(FX(-220, 5060, XO+.3), 180, 90); number(FX(760, 6100, 4861), 4-k); plaque(FX(760, 5200, XO+.3), 200, 120)
    for x, y, z in ((4861.4, -220, 6120), (XO+.4, 760, 4340)): s.thermometer((x, y, z), (1, 0, 0), 160)
    P('alarm_junction_box', union(bx((4861.3, 720, 5080+130), (4866, 860, 5080+290)), bx((4866, 730, 5220), (4926, 850, 5360), 5), bx((4926, 724, 5214), (4934, 856, 5366), 2), *[cyl(26, 26, (4896, y, 5196)) for y in (765, 815)]), 'paint_grey') if k == 0 else None; put('alarm_junction_box', (XO-4861, 0, -330)); s.port('cooler_alarm_box', (4896+XO-4861, 765, 4866), (0, 0, -1), 'wiring', 20, 'cable gland')
from fit import seat, guests, land, wells, bores
land(s, [('gauge_case_100', ['gauge_dial*', 'gauge_needle*', 'gauge_glass*', 'gauge_stem*'], 'gauge_board', 4), ('walkway_grating', ['grating_clip'], 'walkway_beam', 4), ('thermo_pocket_160', ['thermo_case*', 'thermo_glass*'], ['thermometer_boss', 'cooler_outer_wall'], 14), ('chain_hoist', ['hoist_*'], 'beam_trolley', 6),
         ('sight_glass_body', ['sight_glass_pane'], 'condensate_box', 4), ('cover_lug', [], 'receiver_end_cover*', 4), ('eye_bolt_m20', [], ['water_box*', 'motor_frame'], 12), ('separator_comb_bar', [], 'separator_frame', 3), ('diffuser_vane_*', [], 'diffuser_transition', 4)])
with guests(s, dict(gallery=['*bolt*', 'hex_*'], wiring=['hex_m12*'], exhaust=['hex_m30*'], turbo=['hex_m30_90', 'hex_m24_80', 'foot_dowel_pin'], pipes=['bolt_m16x36', 'bolt_m14*'])): s.drill(skip=('walkway_grating', '*nut_*', 'eye_bolt*'))      # their bolts too: the metal is mine
seat(s, [('receiver_shell*', 'receiver_joint_flange*', 'body'), ('exhaust_leg_seat*', 'receiver_shell*', 'body'), ('exhaust_leg_seat*', 'gallery_bracket_pad*', 'body'), ('gallery_bracket_pad*', 'receiver_shell*', 'body'), ('water_inlet_stand_seat*', 'water_main_stand_seat*', 'body'), ('water_main_stand_seat*', 'cover_lug', 'body')]+
        [(a, b, 'body') for a in ('ring_stiffener*', 'receiver_joint_flange*') for b in ('relief_valve_neck*', 'relief_valve_seat*')]+[('relief_valve_neck*', 'hex_m24*', 1), ('relief_valve_neck*', 'nut_m24*', 1), ('relief_valve_cap*', 'relief_valve_tie', 'body'), ('flame_trap_plate*', 'relief_valve_tie', 'body')]+
        [('cooler_strut*', 'level_alarm', 'body'), ('cooler_strut*', 'sight_glass_body', 'body'), ('condensate_box*', 'level_alarm', 'body'), ('*', 'hex_m*', .5), ('*', 'nut_m*', .5), ('cooler_duct_shelf*', 'diffuser_transition*', 'body'), ('delivery_seat*', 'flap_counterweight_lever', 'body'), ('flap_counterweight_lever*', 'flap_spindle', 'body')]+
        [('partition_bar*', 'partition_rib*', 'body'), ('float_trap_body*', 'header_hanger*', 'body'), ('header_hanger*', 'trap_neck', 'body'), ('receiver_drain_header*', 'trap_neck', 'body'), ('drain_branch_union*', 'drain_branch', 'body'), ('tapping_boss', 'gauge_pipe_*', 'body'), ('separator_vane*', 'cooler_end_wall*', 'body'), ('separator_vane*', 'separator_frame*', 'body')]+
        [('blower_leg_*', 'blower_inlet_cone', 'body'), ('cooler_roof*', 'cooler_*wall*', 'body'), ('cooler_floor*', 'cooler_*wall*', 'body'), ('cooler_end_wall*', 'cooler_outer_wall*', 'body'), ('cooler_partition', 'separator_frame*', 'body'), ('longitudinal_stiffener*', 'receiver_foot*', 'body'), ('longitudinal_stiffener*', 'water_main_stand_seat*', 'body'), ('receiver_end_cover*', 'data_plate*', 'body'), ('receiver_bracket*', 'flange_60*', 'body')]+
        [('stencil_number*', 'manhole_frame*', 'body'), ('chain_hoist', 'hoist_chain', 'body'), ('gauge_case*', 'gauge_stem*', 'body'), ('cooler_port_frame*', 'receiver_shell*', 'body')], spare=('hex_m*', '*nut*', '*stud*', '*bolt*', '*tie*'))
wells(s, [('cooler_end_wall_aft*', None, 60, 20)])
bores(s, [('tapping_boss*', (0, 0, 0), (0, 0, 1), 7, 45, 50, ['cooler_outer_wall*', 'tapping_boss*'])])
s.save()
