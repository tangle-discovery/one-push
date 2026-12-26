"""frame: 16 welded A-frames, sloping crankcase walls, guide rails, tie rods, one crankcase door a cylinder on each side, a relief valve in every one on the exhaust side, oil-mist detectors, end walls, gear-bay walls.
Run: python dense/subs/frame.py  -> dense/out/frame.npz
To open a bay for a picture: drop every piece whose name starts with 'door_' or 'relief_' (cyl = the bay, origin x < 0 for the fuel side); 'wall_' and 'weld_wall_' take the wall away as well.
Sizes without a remark are assumed: plate thicknesses, bolt sizes, hardware. Main dimensions come from layout.py."""
import sys, os, re, random; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kit import *; from layout import *
import kit, json, re
# ---------------- edges: all kinds are drawn square and broken at the end, by broken.py
def plate(shape, t, c=0, at=(0, 0, 0), to=(0, 0, 1), holes=()): return kit.plate(shape, t, 0, at, to, holes)      # square here: broken() below gives every plate its true chamfer after the holes are drilled
def xz(shape, y0, y1, c=0): return kit.xz(shape, y0, y1)
def yz(shape, x0, x1, c=0): return kit.yz(shape, x0, x1)
from broken import broken_by_size as broken
# ----------------
s = Sub('frame'); RND = random.Random(7)
def named(prefix, f):
    """kit hardware (bolts, plates, rivets) that f places gets this prefix: a door leaves a picture with all its bolts"""
    def g(*a, **k):
        o = s.kind; s.kind = lambda key, make, material, name=None: o(prefix+key, make, material, name)
        try: return f(*a, **k)
        finally: s.kind = o
    return g
TW = 33; SL = (wall_x(424)-wall_x(4770))/(4770-424); AL = math.degrees(math.atan(SL)); CA, SA = cos(AL), sin(AL)      # slope of the side walls, 11.7 degrees; wall 33 thick athwart, both scaled from the outline drawing
WT = 32.3                                                 # wall thickness square to the wall (33 athwart)
PG = 'paint_green'; IN = 'paint_cream'                    # outside, inside of the crankcase
FUEL, EXH = -1, 1
def W(side, y, z, off=0):
    """matrix on the outer face of the side wall: local x to the right as seen from outside, y up the slope, z outward"""
    u = np.array([-side*SA, 0, CA]); n = np.array([side*CA, 0, SA]); T = np.eye(4); T[:3, 0], T[:3, 1], T[:3, 2] = np.cross(u, n), u, n; T[:3, 3] = np.array([side*(wall_x(z)+TW), y, z])+n*off; return T
def bead(L, w=9, pitch=22, seed=1):
    """weld run along +Z, length L: scalloped, a little uneven, eight sides"""
    k = max(2, int(L/pitch)); r = random.Random(seed); P = [(0, 0)]
    for i in range(k): q = w*(.86+.2*r.random()); P += [(q*.80, i*L/k+.4), (q, (i+.55)*L/k)]
    return lathe(P+[(w*.7, L), (0, L)], 8)
def beadx(L, **k): return bead(L, **k).rotate((0, 90, 0))         # along +X
def beady(L, **k): return bead(L, **k).rotate((-90, 0, 0))        # along +Y
def slot(x, z, w, h): return rrect(w, h, min(w, h)/2-1, (x, z), 7)
def ringshape(w, h, r, b): return rrect(w+2*b, h+2*b, r+b)-rrect(w, h, r)
def cyl_of_plane(k): return k+1 if k < 7 else 7 if k == 7 else min(k, 14)

# ================================================================ A-frames
PO, PI, PT = 160, 132, 28                                 # leg plates: outer face, inner face, thickness
RO, RI = 126, 100                                         # the panel between the guides lies back so that the slippers (138 from the plane) pass clear
ZF, ZT = 474, 4720                                        # top of the foot flange, under side of the top flange
LEG_X = 758                                               # inner edge of the leg plates
LEG_HOLES = [(1440, 1180, 460, 640), (1135, 2330, 180, 415), (1130, 3230, 160, 415), (1100, 4300, 92, 200)]   # x, z, w, h ; the lowest is the manhole
IDLER_B = [(960, 2290), (960, 2840), (1180, 2900), (1430, 2860), (1480, 2250), (1310, 2080)]          # bolts M48 of the carrier of the intermediate wheel, |x| and z, as subs/shaft.py has them
def leg():
    o = [(818.5, ZF+1), (wall_x(ZF)-1, ZF+1), (wall_x(ZT)-1, ZT-1), (LEG_X, ZT-1), (LEG_X, 1980), (818.5, 1800)]          # the narrow part starts above the way of the bearing cap
    return xz(poly(o, [slot(*h) for h in LEG_HOLES]+[circ(x, GUIDE_Z[0]+(i+.5)*(GUIDE_Z[1]-GUIDE_Z[0])/12, 31, 10) for x in (868, 982) for i in range(12)]+[circ(1052, 1562, 22, 12)]), 0, PT, 2)
def collar(w, h, L, t=16): return xz(rrect(w-2.6, h-2.6, min(w, h)/2-1.5)-rrect(w-2*t, h-2*t, min(w, h)/2-t-1), -L/2, L/2, 2)
WEB_HOLES = [(0, 2640, 560, 800), (0, 3720, 946, 946)]          # the crosshead pin (900 across) is drawn sideways through the upper one to free a guide shoe: 912 clear in the collar
def web():
    o = [(-860, 2108), (-650, 2108), (-560, 1978), (560, 1978), (650, 2108), (860, 2108), (860, ZT-1), (-860, ZT-1)]
    return xz(poly(o, [rrect(w, h, 230 if w < h else w/2-.01, (x, z), 16) for x, z, w, h in WEB_HOLES]+[slot(sx*560, z, 170, 330) for sx in (-1, 1) for z in (2390, 3180, 4240)]), 0, RO-RI, 2)
def arch():                                               # flat bar bent round the bearing-cap opening, joins both sides
    p = [(807.5, ZF+2), (807.5, 1768), (560, 1965), (-560, 1965), (-807.5, 1768), (-807.5, ZF+2)]      # underside at Z 1953: the main bearing cap (925 high as published, 965 with its plug) can rise 980, above the backs of the crank webs (radius 974), then go sideways into the bay and out through the lower door
    return union([xz(CS.batch_hull([circ(*u, 24, 12), circ(*v, 24, 12)]), -RI+1, RI-1) for u, v in zip(p, p[1:])])
s.part('column_leg_plate', leg(), IN); s.part('column_leg_plate_gear_bay', cut(leg(), [cyl(48.7, 60, (x, -9, z), 'y', n=20) for x, z in IDLER_B]), IN, 'as the others, tapped M48 for the carrier of the intermediate gear wheel'); s.part('column_leg_plate_vent', cut(leg(), [cyl(102, 60, (870, -9, 4330), 'y', n=40)]), IN, 'as the others, open where the crankcase breathes out'); s.part('column_web_panel', web(), IN); s.part('column_bearing_arch', arch(), IN)
CN = [f'column_{"manhole" if k == 0 else "lightening"}_collar_{k}' for k in range(4)]
for k, h in enumerate(LEG_HOLES): s.part(CN[k], collar(h[2], h[3], 2*PO+12), IN)
for w, h, q in ((560, 800, 230), (946, 946, 472.9)): s.part(f'column_web_hole_collar_{w}', xz(rrect(w-1, h-1, q-.5, n=16)-rrect(w-34, h-34, q-17, n=16), -RO-5, RO+5, 2), IN)
def shelf(z):                                             # horizontal diaphragm in one leg, bored for the tie-rod tube
    a, b, c = LEG_X+4 if z > 2000 else 820, wall_x(z+20)-1.5, 862; q = [circ(TIE_X, 0, 204, 40)]
    if b-1090 > 260: q.append(rrect(b-1090-90, 120, 55, ((b+1070)/2, 0)))
    if z == 1620: q.append(circ(1052, 0, 40))                                       # the link pipe of the guide oil goes up through it
    return plate(poly([(a, 1-RI), (c, 1-RI), (c, 1-PI), (b, 1-PI), (b, PI-1), (c, PI-1), (c, RI-1), (a, RI-1)], q), 20, 1.5).translate((0, 0, z))
def ringweld(w, h, r, b=8, n=6):
    P = [(sx*(w/2-r)+r*cos(a), 0, sz*(h/2-r)+r*sin(a)) for sx, sz, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for a in np.linspace(a0, a0+90, n+1)]; return sweep(P+[(P[0][0], 0, P[0][2]-2)], b, 0, n=6)
for k, h in enumerate(LEG_HOLES): s.part(f'weld_leg_collar_{k}', ringweld(h[2]-2, h[3]-2, min(h[2], h[3])/2-2), IN)
for w, h, q in ((560, 800, 228), (946, 946, 471.9)): s.part(f'weld_web_collar_{w}', ringweld(w-2, h-2, q), IN)
SHELF = [820, 1620, 2060, 2800, 3640, 4470]
for z in SHELF: s.part(f'column_diaphragm_{z}', shelf(z), IN)
s.part('bearing_cap_lifting_lug', xz(poly([(-85, 1744.7), (85, 1744.7), (85, 1721), (42, 1637), (-42, 1637), (-85, 1721)], [circ(0, 1677, 40)]), -16, 16, 2.5), IN)
s.part('weld_bearing_cap_lug', sweep([(-85, -18, 1743), (85, -18, 1743), (85, 18, 1743), (-85, 18, 1743), (-85, -15, 1743)], 10, 6, n=7), IN)
s.part('bearing_cap_shackle_bow', union(sweep([(0, -34, 1677), (0, -34, 1617), (0, -26, 1555), (0, 26, 1555), (0, 34, 1617), (0, 34, 1677)], 24, 30, n=12), *[cyl(54, 22, (0, y-11, 1677), 'y', c=3, n=20) for y in (-34, 34)])-cyl(30.6, 200, (0, -100, 1677), 'y', n=20), 'galv')
s.part('bearing_cap_shackle_pin', union(cyl(30, 112, (0, -56, 1677), 'y', c=2, n=20), M.extrude(hexagon(46), 18).rotate((-90, 0, 0)).translate((0, 45.6, 1677)), cyl(46, 9, (0, -55, 1677), 'y', n=16)), 'zinc_bolt')
s.part('column_web_stiffener', box(1300, 2*RI-2, 18, c=1.5), IN)
FOOT_B = [(1010+i*118, q*187) for i in range(9) for q in (-1, 1)]
def foot():                                               # foot flange with holes; the machined strip under it is its own part
    o = [(836, -214), (1770, -214), (1800, -250), (2040, -250), (2040, 250), (1800, 250), (1770, 214), (836, 214)]
    return plate(poly(o, [circ(TIE_X, 0, 204, 40)]+[circ(x, y, 27, 12) for x, y in FOOT_B]), 43, 3).translate((0, 0, 431))
s.part('column_foot_flange', foot(), IN)
s.part('column_foot_machined_strip', plate(poly([(830, -220), (1774, -220), (1804, -256), (2039, -256), (2039, 256), (1804, 256), (1774, 220), (830, 220)], [circ(TIE_X, 0, 204, 40)]+[circ(x, y, 27, 12) for x, y in FOOT_B]), 6, 1).translate((0, 0, 424.6)), 'turned')
TOP_B = [(k*x, q*200) for k in (1, -1) for x in (832, 930, 1028, 1086) for q in (-1, 1)]
def topfl(z0, z1, g=0):
    X1 = 1166+g; o = [(X1, -(250+g)), (X1, 250+g), (772-g, 250+g), (772-g, RO+g), (-772+g, RO+g), (-772+g, 250+g), (-X1, 250+g), (-X1, -250-g), (-772+g, -250-g), (-772+g, -RO-g), (772-g, -RO-g), (772-g, -250-g)]
    return plate(poly(o, [circ(q*TIE_X, 0, 204, 40) for q in (1, -1)]+[circ(x, y, 27, 12) for x, y in TOP_B]), z1-z0, 2).translate((0, 0, z0))
s.part('column_top_flange', topfl(ZT, 4763.5), IN); s.part('column_top_machined_strip', topfl(4763.7, 4769.6, 1.5), 'turned')
LB = lambda z0, z1: (z1-z0)/CA
s.part('weld_leg_foot', beadx(1180, w=10), IN); s.part('weld_leg_top', beadx(330, w=9), IN); s.part('weld_leg_wall', bead(LB(ZF, ZT)-20, w=9), IN); s.part('weld_edge_seam', bead(LB(ZF, ZT)-24, w=7, pitch=18, seed=5), PG)
# guide rails: cast bracket with ribs, bolted to the leg plates; ground liner screwed on its face
GZ0, GZ1 = GUIDE_Z; GL = GZ1-GZ0; NP = 12; GP = GL/NP
def rail():                                               # face towards -X at GUIDE_X+14, for the side y > 0
    a = GUIDE_X+14; b = [bx((a, PO+.6, 0), (a+48, 388, GL), 3), bx((a+40, PO+.6, 0), (1030, PO+34, GL), 3)]
    for i in range(NP+1): z = min(max(i*GP, 11), GL-11); b.append(plate([(a+40, PO+20), (1024, PO+20), (1024, PO+44), (a+110, 372), (a+40, 380)], 22, 1).translate((0, 0, z-11)))
    return cut(union(b), [cyl(33, 60, (x, PO-5, (i+.5)*GP), 'y', n=12) for i in range(NP) for x in (868, 982)]).translate((0, 0, GZ0))
s.part('guide_rail_bracket', rail(), IN); s.part('guide_rail_bracket_mirror', rail().mirror((0, 1, 0)), IN)
def liner_(): return cut(bx((GUIDE_X, 163, 0), (GUIDE_X+13.7, 387, GL), 1.5), [cyl(26, 9, (GUIDE_X-1, y, (i+.5)*GP), 'x', n=14) for i in range(0, NP, 2) for y in (205, 345)]).translate((0, 0, GZ0))
s.part('guide_rail_liner', liner_(), 'ground')
s.part('guide_liner_screw', cyl(24, 7, n=14)-M.extrude(hexagon(11), 9).translate((0, 0, 3)), 'black_bolt')
gb = s.kind('guide_rail_bolt', lambda: cut(hexbolt(30, 60), cyl(6.4, 80, (-40, 0, 15.8), 'x', n=10)), 'black_bolt')
SIDES = lambda k: [q for q in (-1, 1) if (k, q) not in ((0, -1), (7, 1), (8, -1), (15, 1))]      # frame sides that face a cylinder bay
fb = s.kind('column_foot_bolt', lambda: hexbolt(24, 74), 'black_bolt'); tb = s.kind('column_top_bolt', lambda: hexbolt(24, 90), 'black_bolt')
RIBZ = (1860, 2760, 3660, 4500)
for z in RIBZ: s.part(f'column_leg_rib_{z}', bx((1072, 0, z-8), (wall_x(z+8)-1, 52, z+8), 2), IN)
def taps(d, P, deep=30): n = 14; return [cyl((d+.1)/math.cos(math.pi/n), deep+1, (x, y, -deep), n=n) for x, y in P]          # tapped holes from the outer face, at the major diameter
def air_taps():
    """tapped holes for the brackets of scavenge receiver (M36) and coolers (M30), read from the bolts of subs/air.py as they stand: {plane: [(d, x, y)]} in the frame of the flange"""
    o = {k: [] for k in range(16)}; z = np.load(kit.OUT+'/air.npz'); nm = [q['name'] for q in json.loads(str(z['meta']))]; hit = {i: int(re.match(r'hex_m(\d+)', n)[1]) for i, n in enumerate(nm) if re.match(r'hex_m(30|36)_', n)}
    for p_, T in zip(z['part'], z['T']):
        if p_ not in hit: continue
        k = int(np.argmin([abs(T[1, 3]-y) for y in PLANES])); q = (np.linalg.inv(mat((0, PLANES[k], 0))@W(EXH, 0, ZM))@T.astype(float))[:3, 3]
        if abs(q[0]) < PO+15 and abs(q[1]) < LB(ZF, ZT)/2 and -5 < q[2] < 80: o[k].append((hit[p_], round(float(q[0])), round(float(q[1]))))
    return {k: tuple(sorted(v)) for k, v in o.items()}
EDGE = {}
def edge(k):                                              # exhaust side: equal rows of holes share one kind
    if not EDGE: EDGE.update(air_taps())
    P = EDGE[k]; free = [cyl(52, 200, (0, UP(1060)+100*SA, -100*CA), (0, -SA, CA), n=28)]; m = tuple(sorted({d for d, _, _ in P})); rows = sorted({v for v in EDGE.values() if tuple(sorted({d for d, _, _ in v})) == m}); n = rows.index(P)
    q = {(): '', (36,): '_receiver', (30, 36): '_receiver_and_cooler', (30,): '_cooler'}[m]+(f'_{n+1}' if n else '')
    return s.kind('column_edge_flange'+q, lambda: cut(box(2*PO+30, LB(ZF, ZT)-10, WT, (0, 0, -WT/2), 2), free+[c for d in m for c in taps(d, [(x, y) for e, x, y in P if e == d], 30 if d == 36 else 28)]), PG)
# the A-frame over main bearing 2: the fore thrust pads turn round behind the bearing, in a circle of 1010 from 100 aft of the plane on. Leg plate and foot of both legs keep clear of it
PADWAY = cyl(2020, 400, (0, 99.8, 0), 'y', n=160)
for q, m in (('exhaust', 0), ('fuel', 180)):
    H = PADWAY.rotate((0, 0, -m)) if m == 0 else cyl(2020, 400, (0, -499.8, 0), 'y', n=160)
    s.part('column_foot_flange_thrust_'+q, foot()-H, IN); v_, f_, m_, n_ = s.P['column_foot_machined_strip']; s.part('column_foot_strip_thrust_'+q, max((solid(v_, f_)-H).decompose(), key=lambda b: b.volume()), 'turned')
s.part('column_leg_plate_thrust', leg()-PADWAY.translate((0, -200, 0)), IN); s.part('weld_leg_foot_thrust', beadx(1112, w=10), IN)
def aframe(k):
    for g, m in ((1, 0), (-1, 180)):                      # two legs; g = sign of x
        R = mat(rot=(0, 0, m))
        for y in (PI, -PO): s.put('column_leg_plate'+('_gear_bay' if (k, g, y) in ((7, -1, -PO), (8, -1, PI)) else '_vent' if (k, g, y) == (0, -1, PI) else '_thrust' if k == 15 and (y > 0) == (g > 0) else ''), T=R@mat((0, y, 0)))
        for j, h in enumerate(LEG_HOLES): s.put(CN[j], T=R@mat((h[0], 0, h[1]))); [s.put(f'weld_leg_collar_{j}', T=R@mat((h[0], y, h[1]))) for y in (-PO-1, PO+1)]
        for z in SHELF: s.put(f'column_diaphragm_{z}', T=R)
        ft = ('thrust_exhaust' if g > 0 else 'thrust_fuel') if k == 15 else ''; s.put('column_foot_flange'+(ft and '_'+ft), T=R); s.put('column_foot_strip_'+ft if ft else 'column_foot_machined_strip', T=R)
        for x, y in FOOT_B:
            if (k, y*g > 0) not in ((0, False), (15, True)): s.put(fb, T=R@mat((x, y, 474.2), (0, 0, RND.random()*60)))
        for q in (-1, 1):
            th_ = k == 15 and q*g > 0; s.put('weld_leg_foot_thrust' if th_ else 'weld_leg_foot', T=R@mat((908 if th_ else 840, q*(PO+2), ZF+2))); s.put('weld_leg_top', T=R@mat((800, q*(PO+2), ZT-3)))
            s.put('weld_leg_wall', at=(g*(wall_x(ZF+10)-3), q*(PO+2), ZF+10), to=(-g*SA, 0, CA))
            for z in RIBZ if g*q in SIDES(k) or k in (7, 8) else (): (z == 1860 and g < 0 and (k, g*q) in ((7, 1), (8, -1))) or s.put(f'column_leg_rib_{z}', T=R@mat((0, PO if q > 0 else -PO-52, 0)))
    for y in (RI, -RO): s.put('column_web_panel', at=(0, y, 0))
    for x, z, w, h in WEB_HOLES: s.put(f'column_web_hole_collar_{w}', at=(x, 0, z)); [s.put(f'weld_web_collar_{w}', at=(x, y, z)) for y in (-RO-1, RO+1)]
    for z in (2150, 3180, 4310): s.put('column_web_stiffener', at=(0, 0, z))
    s.put('column_bearing_arch'); [s.put(q, at=(x, 0, z)) for x in (-462, 462) for q, z in (('bearing_cap_lifting_lug', 208), ('weld_bearing_cap_lug', 208), ('bearing_cap_shackle_bow', 203.4), ('bearing_cap_shackle_pin', 203.4))]; s.put('column_top_flange'); s.put('column_top_machined_strip')
    for x, y in TOP_B:
        if (k, y > 0) not in ((0, False), (15, True)): s.put(tb, at=(x, y, ZT-.2), rot=(180, 0, RND.random()*60))
    for q in SIDES(k):
        for g in (1, -1):
            m = 180 if g < 0 else 0
            s.put('guide_rail_bracket' if g*q > 0 else 'guide_rail_bracket_mirror', rot=(0, 0, m)); s.put('guide_rail_liner', T=mat(rot=(0, 0, m))@mat((0, 0 if g*q > 0 else -550, 0)))
            for i in range(NP):
                z = GZ0+(i+.5)*GP
                for x in (868, 982): s.put(gb, at=(g*x, q*(PO+34.2), z), rot=(-90*q, 0, 0))
                if i % 2 == 0:
                    for y in (205, 345): s.put('guide_liner_screw', at=(g*(GUIDE_X+.8), q*y, z), rot=(0, 90*g, 0))
    s.put('column_edge_flange_fuel_side', T=W(FUEL, 0, ZM)); s.put(edge(k), T=W(EXH, 0, ZM)); guide_oil(k)

# ================================================================ side walls and doors, in the wall's own frame (x right, y up the slope, z outward from the outer face)
ZM = (ZF+ZT)/2+4; UP = lambda z: (z-ZM)/CA                  # height -> distance up the slope from the panel's middle
BAYW = 1680-2*PO-32
LEAF = (DOOR['w'], (DOOR['exh'][1]-DOOR['exh'][0])/CA)      # leaf of a crankcase door, measured up the slope: 1080 x 1562; both sides alike, the fuel side stands 15 higher
OW, OL = LEAF[0]-60, LEAF[1]-60                             # opening behind it, 1020 x 1502: the leaf laps 30 all round, so that the 1410 wide foot of the connecting rod passes with air on both sides
ZDR = {EXH: sum(DOOR['exh'])/2, FUEL: sum(DOOR['fuel'])/2}
WALL_HOLES = [(0, 4300, 100), (330, 4230, 17)]          # x in the wall's frame, z, diameter: crosshead oil inlet, oil-mist sample
def panel(sd, t0=-24, t1=0, holes=(), pads=()):
    a = CS.square((BAYW, LB(ZF, ZT)-10), True)-rrect(OW, OL, 90, (0, UP(ZDR[sd])))
    for x, z, q in holes: a = a-circ(x, UP(z), q)
    return cut(plate(a, t1-t0, 1.5).translate((0, 0, t0)), list(pads))
s.part('wall_panel', panel(EXH), PG); s.part('wall_panel_fuel_side', panel(FUEL, holes=WALL_HOLES), PG)
s.part('wall_inner_plate', panel(EXH, -WT, -24.2), IN); s.part('wall_inner_plate_fuel_side', panel(FUEL, -WT, -24.2, WALL_HOLES), IN)
def vrib(L, d, t=16, e=40): return M.extrude(CS([np.array([(-L/2, 0), (L/2, 0), (L/2-e, d), (-L/2+e, d)], float)]), t).transform(np.array([[0, 0, 1, -t/2], [1, 0, 0, 0], [0, 1, 0, 0]], float))      # along local y
def hrib(L, d, t=16, e=30): return vrib(L, d, t, e).rotate((0, 0, -90))                                                                     # along local x
def outline(w, h, r, n=5):
    P = [(sx*(w/2-r)+r*cos(a), sy*(h/2-r)+r*sin(a), 0) for sx, sy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for a in np.linspace(a0, a0+90, n+1)]; return P+[(P[0][0], P[0][1]-3, 0)]
def leaf(holes=()):       # flat, 12 thick, corners cut 25
    a, b = LEAF[0]/2, LEAF[1]/2; return plate(poly([(a, b-25), (a-25, b), (-a+25, b), (-a, b-25), (-a, -b+25), (-a+25, -b), (a-25, -b), (a, -b+25)], list(holes)), 12)
def skin(hole=None, d=0):                                 # inner skin with pressed ribs, stands in the opening and stiffens the leaf
    a = rrect(OW-34, OL-34, 76); k = plate(a-circ(0, hole, d, 64) if d else a, 5).translate((0, 0, -22))+plate(a-rrect(OW-50, OL-50, 70), 25).translate((0, 0, -22))
    return union([k]+[box(OW-160, 40, 12, (0, y, -23), 5) for y in np.linspace(-OL/2+90, OL/2-90, 6) if not d or abs(y-hole) > d/2+22])
RV_Y = (RELIEF['z']-34-ZDR[EXH])/CA; SG_Y = 420; NR = 830          # the sheet gives Z 1313 for the circles of the hood; its middle stands 34 higher than its foot on the leaning wall. Relief valve and sight glass from the middle of the door; half length of the ring on the wall
s.part('wall_door_frame', plate(rrect(1200, 2*NR, 120)-rrect(OW+2, OL+2, 90), 21.7).translate((0, 0, .3)), PG); s.part('weld_wall_door_frame', sweep(outline(1200, 2*NR, 120), 9, 0, n=7), PG)
s.part('door_gasket', plate(rrect(OW+46, OL+46, 100)-rrect(OW+6, OL+6, 90), 5), 'rubber')
s.part('door_leaf_fuel', leaf([circ(0, SG_Y, 120)]), PG); s.part('door_leaf_exhaust', leaf([circ(0, RV_Y, 740, 96)]), PG); s.part('door_inner_skin_fuel', skin(SG_Y, 150), IN); s.part('door_inner_skin_exhaust', skin(RV_Y, 764), IN)
s.part('wall_door_drip_roof', M.extrude(poly([(-640, -85), (-350, 0), (350, 0), (640, -85), (640, -92), (349, -7), (-349, -7), (-640, -92)]), 118).translate((0, 0, .3)), PG, 'throws off oil and water that runs down the wall')
s.part('door_skin_distance_piece', tube(20, 10, 19.8, n=14), IN, 'welded between the leaf and its inner skin')
def skin_posts(): [s.put('door_skin_distance_piece', at=(a*(OW/2-60), b*(OL/2-60), 7.35)) for a in (-1, 1) for b in (-1, 1)]
# dogs: stud, forged clamp, wing-handled nut
s.part('door_dog_stud', stud(24, 79), 'zinc_bolt')
s.part('door_dog_clamp', cut(union(hull(cyl(58, 22, (0, 0, 17.4), c=2), box(36, 38, 17, (-58, 0, 26), 3)), box(18, 50, 19, (26, 0, 9.8), 2)), cyl(26, 60, (0, 0, -5), n=16)), 'forged')
s.part('door_dog_washer', washer(24, 48, 3), 'zinc_bolt')
s.part('door_dog_wing_nut', cut(union(lathe([(0, 0), (24, 0), (24, 4), (19, 9), (19, 32), (15, 37), (0, 37)], 16), *[hull(box(10, 15, 18, (q*16, 0, 18)), cyl(20, 12, (q*66, -6, 30), 'y', c=2, n=14)) for q in (-1, 1)]), cyl(24.4, 40, (0, 0, -1), n=14)), 'steel')
def dog(x, y, a):
    T = mat((x, y, 0), (0, 0, a)); s.put('door_dog_stud', T=T@mat((0, 0, 22))); s.put('door_dog_clamp', T=T@mat((0, 0, 22))); s.put('door_dog_washer', T=T@mat((0, 0, 61.5))); s.put('door_dog_wing_nut', T=T@mat((0, 0, 64.6), (0, 0, 90+RND.uniform(-9, 9))))
# hinges
s.part('door_hinge_bracket', cut(union(box(52, 150, 10, (-10, 0, 5), 2), *[hull(cyl(36, 17, (0, k*39.5-8.5, 26), 'y'), box(36, 17, 4, (0, k*39.5, 9))) for k in (-1, 1)]), cyl(18.5, 200, (0, -100, 26), 'y', n=16))-box(60, 60, 40, (6, 0, 12)), PG)
s.part('door_hinge_strap', cut(union(cyl(36, 58, (0, -29, 26), 'y'), box(142, 56, 11, (79, 0, 22.8), 2)), cyl(18.5, 200, (0, -100, 26), 'y', n=16)), PG)
s.part('door_hinge_pin', union(cyl(18, 112, (0, -62, 26), 'y', c=1.5, n=16), cyl(28, 8, (0, 48.2, 26), 'y', c=1.5, n=16)), 'steel')
s.part('door_hinge_pad', box(50, 150, 21.6, (-11, 0, 11)), PG)
def hinge(x, y):          # on the side towards the driving end on the exhaust side, towards the free end on the fuel side: local x + on both
    s.put('door_hinge_pad', T=mat((x, y, 0), (0, 0, 180))); T = mat((x, y, 22), (0, 0, 180)); [s.put(q, T=T) for q in ('door_hinge_bracket', 'door_hinge_strap')]; s.put('door_hinge_pin', T=mat((x, y, 22)))          # its head rests on the upper eye: drawn upwards
    s.bolted(12, [T@mat((-24, k*61, 10)) for k in (-1, 1)], L=24); s.bolted(12, [T@mat((q, 0, 28.4)) for q in (112, 136)], L=14)
s.part('door_grab_handle', union(sweep([(-90, 0, 4), (-90, 0, 62), (90, 0, 62), (90, 0, 4)], 18, 28, n=10), *[box(66, 34, 8, (k*98, 0, 4.2), 1.5) for k in (-1, 1)]), 'steel')
def handle(x, y, z, a=0):
    T = mat((x, y, z), (0, 0, a)); s.put('door_grab_handle', T=T); s.bolted(8, [T@mat((k*118, 0, 8.2)) for k in (-1, 1)], L=8)
s.part('door_sight_glass_flange', cut(lathe([(56, 0), (96, 0), (96, 16), (92, 20), (62, 20), (56, 14)], 40), [cyl(11, 40, (80*cos(a), 80*sin(a), -9), n=10) for a in range(0, 360, 60)]), 'steel')
s.part('door_sight_glass_pane', cyl(111.4, 12, (0, 0, 1)), 'glass'); s.part('door_sight_glass_ring', tube(131, 100, 5, (0, 0, 20.2), c=1), 'brass')
def sight(x, y, z):
    T = mat((x, y, z)); [s.put(q, T=T) for q in ('door_sight_glass_flange', 'door_sight_glass_pane', 'door_sight_glass_ring')]; s.bolted(10, [T@mat((0, 0, 20))@q for q in ring(6, 80)], L=24, head='cap')
# stencilled number plate
def arc_(cx, cy, r, a0, a1, ry=None, n=9): return [(cx+r*cos(a), cy+(ry or r)*sin(a)) for a in np.linspace(a0, a1, n)]
DIGIT = {0: [arc_(.5, 1.45, .5, 0, 180, .55)+arc_(.5, .55, .5, 180, 360, .55)+[(1, 1.45)]], 1: [[(.12, 1.55), (.6, 2), (.6, 0)]], 2: [arc_(.5, 1.48, .5, 170, -35, .52)+[(.02, .02), (1, .02)]], 3: [arc_(.48, 1.5, .47, 155, -90, .5)+arc_(.48, .5, .52, 90, -155, .5)], 4: [[(.72, 0), (.72, 2), (0, .55), (1.05, .55)]],
    5: [[(.95, 2), (.14, 2), (.08, 1.12)]+arc_(.46, .62, .54, 125, -145, .62)], 6: [arc_(.5, .58, .5, 0, 360, .58, 17), arc_(1.02, .58, 1.02, 180, 118, 1.6)], 7: [[(0, 2), (1, 2), (.38, 0)]], 8: [arc_(.5, 1.5, .43, 0, 360, .5, 17), arc_(.5, .5, .5, 0, 360, .5, 17)], 9: [arc_(.5, 1.42, .5, 0, 360, .58, 17), arc_(-.02, 1.42, 1.02, 0, -62, 1.6)]}
def digit(n, w=62, h=108, t=19):                          # stencil figure: round strokes, bridged where the stencil needs it
    q = [CS.batch_hull([circ((a[0]-.5)*w, (a[1]/2-.5)*h, t, 10), circ((b[0]-.5)*w, (b[1]/2-.5)*h, t, 10)]) for s_ in DIGIT[n] for a, b in zip(s_, s_[1:])]; o = q[0]
    for c in q[1:]: o = o+c
    if n in (0, 6, 8, 9): o = o-CS.square((4.5, 200), True)
    if n == 4: o = o-CS.square((4.5, 60), True).translate((-2, -26))
    return M.extrude(reads(o), 1.2)
for n in range(10): s.part(f'door_stencil_digit_{n}', digit(n), 'plastic_black')
s.part('door_number_plate', plate(rrect(250, 180, 14), 3, .6), 'paint_white')
def number(i, x, y, z):
    T = mat((x, y, z)); s.put('door_number_plate', T=T); d = str(NO(i))[::-1]                      # the row runs the other way, each figure through reads()
    for j, c in enumerate(d): s.put(f'door_stencil_digit_{c}', T=T@mat(((j-(len(d)-1)/2)*88, 0, 3.1)))
    s.bolted(6, [T@mat((a*112, b*78, 3)) for a in (-1, 1) for b in (-1, 1)], L=8)
# relief valve: seat ring on the door, spider with bush, disc on its spring, spindle, stack of flame-trap plates, dished cap on stays
R16 = np.arange(11.25, 360, 22.5)
# circles of the drawing: hood 580, flame trap 522, raised middle 266, boss 101 (radii). The inside is ours
s.part('relief_valve_seat', cut(lathe([(370, 0), (488, 0), (488, 20), (484, 24), (424, 24), (414, 46), (386, 46), (370, 30)], 96), [cyl(19, 60, (446*cos(a), 446*sin(a), -9), n=10) for a in R16]+[cyl(16.4, 60, (472*cos(a), 472*sin(a), 6), n=10) for a in range(0, 360, 30)]), 'cast_paint')
s.part('relief_valve_seat_gasket', tube(976, 744, 3, n=96), 'gasket')
s.part('relief_valve_spider', union(tube(738, 700, 14, (0, 0, 8), n=96), cyl(92, 34, (0, 0, 4), c=2), *[move(box(320, 20, 13, (195, 0, 15)), rot=(0, 0, a)) for a in (0, 90, 180, 270)])-cyl(37, 90, (0, 0, -9), n=20), 'cast_paint')
s.part('relief_valve_disc', lathe([(21, 47), (410, 47), (410, 53), (270, 62), (150, 68), (60, 70), (60, 77), (21, 77)], 96), 'turned')
s.part('relief_valve_o_ring', lathe([(400+3*cos(a), 46.6+.35*sin(a)) for a in range(0, 360, 45)], 96), 'rubber')
s.part('relief_valve_spring', spring(230, 17, 104.7, 5).translate((0, 0, 69.1)), 'steel')
s.part('relief_valve_spindle', union(cyl(36, 205, (0, 0, 0), c=2, n=20), M.extrude(hexagon(54), 14).translate((0, 0, -11))), 'steel')
s.part('relief_flame_trap_plate', cut(tube(1044, 860, 2.4, n=96), [cyl(17, 9, (472*cos(a), 472*sin(a), -3), n=10) for a in range(0, 360, 30)]), 'steel')
s.part('relief_valve_hood', cut(lathe([(18.6, 214), (97, 214), (101, 210), (101, 197), (262, 197), (266, 193), (266, 187), (430, 178), (556, 152), (580, 132), (580, 118), (570, 118), (548, 141), (426, 166), (262, 174), (18.6, 174)], 96)+union([cyl(46, 24, (472*cos(a), 472*sin(a), 151.4), n=24) for a in range(0, 360, 30)]), [cyl(17, 190, (472*cos(a), 472*sin(a), 90), n=10) for a in range(0, 360, 30)]), PG)
s.part('relief_valve_hood_stay', cut(union(cyl(16, 190, (0, 0, 7), n=12), tube(30, 16.2, 33.4, (0, 0, 117.8), n=16)), []), 'zinc_bolt'); s.part('relief_valve_acorn_nut', union(M.extrude(hexagon(56), 22), sphere(54, (0, 0, 22))) ^ box(99, 99, 99, (0, 0, 49.6)), 'brass')
def relief(x, y, z):
    T = mat((x, y, z)); s.put('relief_valve_seat_gasket', T=T); T = T@mat((0, 0, 3))
    for q in ('relief_valve_seat', 'relief_valve_spider', 'relief_valve_disc', 'relief_valve_o_ring', 'relief_valve_spring', 'relief_valve_spindle', 'relief_valve_hood'): s.put(q, T=T)
    for j in range(13): s.put('relief_flame_trap_plate', T=T@mat((0, 0, 38.4+6.1*j)))
    s.bolted(16, [T@mat((0, 0, 24))@q for q in ring(16, 446, a0=11.25)], L=36)
    for q in ring(12, 472): s.put('relief_valve_hood_stay', T=T@q); s.put(s.kind('nut_m16', lambda: nut(16), 'zinc_bolt'), T=T@q@mat((0, 0, 178.6))); s.put(s.kind('washer_m16', lambda: washer(16), 'zinc_bolt'), T=T@q@mat((0, 0, 175.6)))
    s.put('relief_valve_acorn_nut', T=T@mat((0, 0, 214.3)))
relief = named('relief_', relief); hinge, handle, sight, number, door_label = [named('door_', f) for f in (hinge, handle, sight, number, s.label)]
DOGS = [(q*570, (z-ZDR[EXH])/CA, 0 if q > 0 else 180) for q in (-1, 1) for z in (583, 868, 1150, 1435, 1721, 2005)]+[(y, -LEAF[1]/2-30, -90) for y in (-420, -210, 0, 210, 420)]+[(y, LEAF[1]/2+28, 90) for y in (-240, 240)]          # places from the outline drawing
def bay_wall(i, sd):
    q = '_fuel_side' if sd == FUEL else ''; s.put('wall_panel'+q, T=W(sd, 0, ZM)); s.put('wall_inner_plate'+q, T=W(sd, 0, ZM))
    for q in (-1, 1): s.put('weld_edge_seam', T=W(sd, 0, ZM)@mat((q*(BAYW/2+1), -LB(ZF, ZT)/2+12, 0), (-90, 0, 0)))
    with s.frame(T=W(sd, 0, ZDR[sd])):
        s.put('wall_door_frame'); s.put('weld_wall_door_frame', at=(0, 0, 1)); s.put('door_gasket', at=(0, 0, 22.2)); nm = 'fuel' if sd == FUEL else 'exhaust'; s.put('door_leaf_'+nm, at=(0, 0, 27.3)); s.put('door_inner_skin_'+nm, at=(0, 0, 24.2)); skin_posts(); [dog(*d) for d in DOGS]; [hinge(624, (z-ZDR[EXH])/CA) for z in (728, 1866)]
        if sd == EXH: relief(0, RV_Y, 39.3); number(i, 0, 657, 39.3); [handle(a, -672, 39.4) for a in (-200, 200)]; s.put('wall_door_drip_roof', at=(0, (2208-ZDR[EXH])/CA, 0))
        else: sight(0, SG_Y, 39.3); number(i, 0, 120, 39.3); [handle(a, -150, 39.4, 90) for a in (-300, 300)]; door_label((260, 420, 39.3), (0, 0, 1), 120, 60)

# ================================================================ tie rods
# 9.55 m and 1.22 t are printed (part 2, p. 18-3): 144 from end to end; a shank turned thinner than the thread would miss that mass
def tierod(): L = TIE_Z[1]-TIE_Z[0]; d = TIE_D; t = 620; return union(thread(d, t, 12), cyl(d, L-2*t+2, (0, 0, t-1), c=6, n=48), thread(d, t, 12).translate((0, 0, L-t))).translate((0, 0, TIE_Z[0]))
s.part('tie_rod', tierod(), 'forged')
s.part('tie_rod_tube', tube(200, 170, 4770-424-3, (0, 0, 425.5), n=40), IN)
s.part('tie_rod_centring_ring', tube(168.5, 145, 60, c=3, n=40) ^ box(300, 150, 200, (0, 75.5, 0)), 'bronze')
s.part('tie_rod_washer', tube(330, 152, 40, c=4), 'turned')
s.part('tie_rod_nut', union(hydnut(144, 170, 270), tube(150, 137.5, 170)), 'forged')
s.part('tie_rod_cap', lathe([(0, 330), (84, 330), (100, 314), (100, 14), (128, 14), (128, 0), (90, 0), (90, 306), (0, 306)]), PG)
def ties(k):
    for q in (-1, 1):
        s.put('tie_rod', at=(q*TIE_X, 0, 0)); s.put('tie_rod_tube', at=(q*TIE_X, 0, 0))
        for z in (1400, 2600, 3800): [s.put('tie_rod_centring_ring', at=(q*TIE_X, 0, z), rot=(0, 0, a)) for a in (0, 180)]
        s.put('tie_rod_washer', at=(q*TIE_X, 0, 7020.4)); s.put('tie_rod_nut', at=(q*TIE_X, 0, 7060.6), rot=(0, 0, 17*k)); s.put('tie_rod_cap', at=(q*TIE_X, 0, 7231))
        s.put('tie_rod_washer', at=(q*TIE_X, 0, -1845.7)); s.put('tie_rod_nut', at=(q*TIE_X, 0, -1846), rot=(180, 0, 11*k))
# ================================================================ feet of the walls on the bedplate's column flange (top at 469.6, its studs at X 2204, pitch 210), top rail under the block
s.part('wall_foot_gusset', xz([(2041, 469.9), (2190, 469.9), (2190, 490), (2098, 600), (wall_x(600)+TW+1.5, 600)], -7, 7, 1.5), PG)
s.part('weld_wall_foot', beady(1160, w=9), PG)
s.part('wall_top_rail', cut(union(bx((1169.5, -839, 4719.7), (1222, 839, 4769.4)), bx((1112, -588, 4719.7), (1172, 588, 4769.4))), [cyl(42, 99, (1176, q*432, 4700), n=20) for q in (-1, 1)]), PG)
s.part('wall_lifting_lug', cut(union(yz(poly([(-95, 0), (95, 0), (95, 60), (48, 170), (-48, 170), (-95, 60)]), -22, 22, 3), box(80, 230, 14, (0, 0, 7), 2)), cyl(72, 200, (-100, 0, 108), 'x', n=28)), PG)
# inside: rungs, lamps, oil pipe to the guides, probes, locking wire, oil that runs down
RUNG = [(700, -200, 290), (1000, -190, 200), (1700, -190, 290), (2010, -180, 290), (2320, -180, 290), (2620, -175, 290), (2920, -165, 250), (3220, -150, 220), (3520, -150, 220), (3820, -135, 200), (4110, -106, 130)]
for z, dx, w in RUNG[2:]:
    if f'inside_rung_{w}' not in s.P: s.part(f'inside_rung_{w}', sweep([(-w/2, 0, 0), (-w/2, 72, 0), (w/2, 72, 0), (w/2, 0, 0)], 22, 30, n=8), 'steel'); s.part(f'weld_inside_rung_{w}', union([move(lathe([(10, 0), (17, 0), (16, 3), (11, 7), (10, 7)], 12), (q*w/2, 0, 0), (-90, 0, 0)) for q in (-1, 1)]), IN)
gbore = lambda e: union(sweep([(1052, 0, 4630), (1052, 0, 1690)], 12, 0, n=8), *[sweep([(1052, 0, z), (1052, 52*e, z), (838, 52*e, z)], 6, 16, n=7) for z in (4300, 3320, 2340)])          # the oil's way inside
s.part('guide_oil_pipe', union(sweep([(1052, 0, 4640), (1052, 0, 1693)], 18, 0, n=8), *[sweep([(1052, 0, z), (1052, 52, z), (840, 52, z)], 10, 16, n=7) for z in (4300, 3320, 2340)])-gbore(1), 'copper')
s.part('guide_oil_pipe_mirror', union(sweep([(1052, 0, 4640), (1052, 0, 1693)], 18, 0, n=8), *[sweep([(1052, 0, z), (1052, -52, z), (840, -52, z)], 10, 16, n=7) for z in (4300, 3320, 2340)])-gbore(-1), 'copper')
s.part('guide_oil_pipe_clip', union(tube(26, 18.4, 16, (0, 0, -8), n=16), box(34, 3, 16, (16, -14.3, 0)), box(4, 14, 16, (11, -8, 0))), 'galv')
s.part('guide_oil_nozzle', union(cyl(16, 26, (0, 0, 0), 'x', n=12), M.extrude(hexagon(20), 9).rotate((0, 90, 0)).translate((5, 0, 0)))-cyl(6, 30, (-2, 0, 0), 'x', n=10), 'brass')
s.part('guide_bolt_locking_wire', union(*[sweep([(e*16, 0, 0), (e*8+2, .5*e, 1.2), (-10, 1.6*e, 0), (-30, -1.6*e, 0), (-50, 1.6*e, 0), (-62, -.5*e, 0), (-72, 0, 0)] if e > 0 else [(16, 0, 1.2), (4, -.8, -1), (-10, -1.6, 0), (-30, 1.6, 0), (-50, -1.6, 0), (-62, .5, 1), (-72, 0, 1.2)], 2.2, 0, n=5) for e in (1, -1)]), 'stainless')
s.part('inside_lamp_body', union(hull(cyl(150, 40, (-55, 0, 0), n=32), cyl(150, 40, (55, 0, 0), n=32)), hull(cyl(170, 9, (-55, 0, 40), n=32), cyl(170, 9, (55, 0, 40), n=32)), cyl(34, 40, (128, 0, 20), 'x', n=14)), 'cast')
s.part('inside_lamp_glass', hull(cyl(134, 14, (-55, 0, 49.4), n=28), cyl(134, 14, (55, 0, 49.4), n=28), cyl(90, 52, (-50, 0, 49.4), n=28), cyl(90, 52, (50, 0, 49.4), n=28)), 'lamp_glow')
s.part('inside_lamp_guard', union(*[sweep([(x, -80, 50), (x, -66, 117), (x, 66, 117), (x, 80, 50)], 7, 24, n=7) for x in (-90, -30, 30, 90)], sweep([(-134, 0, 50), (-114, 0, 117), (114, 0, 117), (134, 0, 50)], 7, 24, n=7), cut(hull(cyl(182, 5, (-55, 0, 49.6), n=32), cyl(182, 5, (55, 0, 49.6), n=32)), hull(cyl(140, 9, (-55, 0, 47), n=28), cyl(140, 9, (55, 0, 47), n=28)))), 'galv')
s.part('inside_lamp_cable', sweep([(170, 0, 20), (320, 0, 20), (366, 0, 50), (400, 0, 50), (400, 0, 22)], 14, 18, n=8), 'cable_black'); s.part('inside_cable_gland', cut(union(M.extrude(hexagon(28), 12), cyl(22, 24, n=14)), cyl(15, 40, (0, 0, -5), n=14)), 'brass')
def lamp(T):
    for q in ('inside_lamp_body', 'inside_lamp_glass', 'inside_lamp_guard', 'inside_lamp_cable'): s.put(q, T=T)
    s.put('inside_cable_gland', T=T@mat((168.2, 0, 20), (0, 90, 0))); s.put('inside_cable_gland', T=T@mat((400, 0, .2))); s.bolted(8, [T@mat((x*(55+84*.7071), y*84*.7071, 54.7)) for x in (-1, 1) for y in (-1, 1)], L=12)
s.part('crosshead_temperature_probe_bracket', union(box(150, 8, 110, (75, 4, 0), 1.5), box(52, 44, 10, (26, 22, -20), 1.5), box(52, 44, 10, (26, 22, 20), 1.5)), 'galv')
s.part('crosshead_temperature_probe', union(cyl(30, 96, (-36, 0, 0), 'x', c=2, n=20), cyl(20, 14, (-50, 0, 0), 'x', c=3, n=16), M.extrude(hexagon(30), 14).rotate((0, 90, 0)).translate((38, 0, 0))), 'stainless')
GLY, GLZ = 206, 1770          # the cable leaves the crankcase through a screwed gland in the wall beside the A-frame
def gland_in(): T = W(EXH, 0, GLZ)@mat((0, 0, -WT-9.2)); return T[0, 3]-814, T[2, 3]-1590
for q, e in (('', 1), ('_mirror', -1)): gx, gz = gland_in(); s.part('crosshead_temperature_probe_cable'+q, sweep([(60, 0, 0), (110, 0, 0), (150, -14*e, -60), (290, -14*e, -60), (330, -14*e, -20), (330, -14*e, 220), (390, -14*e, 235), (gx-110, -14*e, 235), (gx-45, (GLY-PO-26.4)*e, gz-45*SA/CA), (gx, (GLY-PO-26.4)*e, gz)], 9, 30, n=7), 'cable_grey')
s.part('probe_wall_gland', union(cyl(19.9, WT+9.4, (0, 0, -WT-9), n=24), M.extrude(hexagon(30), 9).translate((0, 0, .3)), cyl(26, 3, (0, 0, 9), n=20), M.extrude(hexagon(27), 13).translate((0, 0, 11.9)), cyl(17, 5, (0, 0, 24.8), n=18)), 'brass', 'M20, tight against oil; the cable is potted in it'); s.part('probe_wall_gland_nut', M.extrude(hexagon(30), 6)-cyl(20, 20, (0, 0, -5), n=24), 'brass')
s.part('frame_cable_clip', cut(union(box(26, 2.5, 14, (0, 1.4, 0)), box(12, 17, 17, (0, 9.5, 0), 2)), cyl(9.6, 40, (-20, 11.6, 0), 'x', n=14)), 'galv')
def inside(k):
    for q in SIDES(k):
        for g in (1, -1):
            R = mat() if g > 0 else mat(rot=(0, 0, 180)); e = g*q              # in R the frame side looks towards e in y
            pass
            for z, dx, w in RUNG[2:]:
                if g < 0 and q < 0 and z in (3220, 3520): continue          # the wall bearing and hoses of the toggle lever are here
                T = R@mat((wall_x(z)+dx, e*PO, z), (0, 0, 0 if e > 0 else 180)); s.put(f'inside_rung_{w}', T=T); s.put(f'weld_inside_rung_{w}', T=T)
            F = R@mat((0, e*(PO+16), 0))
            s.put('guide_oil_pipe' if e > 0 else 'guide_oil_pipe_mirror', T=F)
            for z in (4560, 4000, 3500, 3000, 2620, 2000, 1740): s.put('guide_oil_pipe_clip', T=F@mat((1052, 0, z), (0 if e > 0 else 180, 0, 0)))
            for z in (4300, 3320, 2340): s.put('guide_oil_nozzle', T=F@mat((814.5, e*52, z)))
            for i in range(NP):
                if i % 2: s.put('guide_bolt_locking_wire', T=R@mat((965, e*(PO+50), GZ0+(i+.5)*GP)))
            B = R@mat((792, e*(PO+.4), 1590), (0, 0, 0)); s.put('crosshead_temperature_probe_bracket', T=B@mat(rot=(0 if e > 0 else 180, 0, 0)))
            s.put('crosshead_temperature_probe', T=B@mat((22, e*26, 0))); s.put('crosshead_temperature_probe_cable'+('' if e > 0 else '_mirror'), T=B@mat((22, e*26, 0)))
            s.bolted(10, [B@mat((x, e*8, z), (-90*e, 0, 0)) for x in (90, 134) for z in (-34, 34)], L=16)
            y_ = PLANES[k]+q*GLY; Tg = np.linalg.inv(mat((0, PLANES[k], 0)))@W(EXH if g > 0 else FUEL, y_, GLZ); s.put('probe_wall_gland', T=Tg); s.put('probe_wall_gland_nut', T=Tg@mat((0, 0, -WT-6.2))); s.put(s.kind('guest_bolt_gland', lambda: cyl(20, 40, (0, 0, -40), n=24), 'steel'), T=Tg@mat((0, 0, 4)))
            s.port(f'probe_wall_gland_{k}_{"fuel" if g < 0 else "exhaust"}_{"aft" if q > 0 else "fore"}', Tg[:3, 3]+Tg[:3, 2]*29.8, Tg[:3, 2], 'wiring', 9, 'cable of the temperature probe at the crosshead guide leaves the crankcase here')
            for x, z in ((242, -60), (352, 120), (560, 235), (755, 235)): s.put('frame_cable_clip', T=B@mat((x, 0, z), (0 if e > 0 else 180, 90 if x == 352 else 0, 0)))
# ================================================================ joints in the fuel wall: crosshead oil from `pipes` to the feed pipe of `running`, oil-mist sample, seat of the toggle bearing
s.part('crosshead_oil_wall_sleeve', tube(99.6, 80, WT-.6, (0, 0, -WT+.3), c=1.5, n=36), 'steel')
s.part('oil_mist_suction_funnel', union(tube(16.6, 11, WT+10, (0, 0, -WT-9), n=16), lathe([(5.5, -WT-9), (14, -WT-9), (14, -WT-40), (52, -WT-86), (52, -WT-90), (48, -WT-90), (10, -WT-44), (5.5, -WT-40)], 28), M.extrude(hexagon(34), 9).translate((0, 0, -WT-9.3)))-cyl(11, WT+60, (0, 0, -WT-55), n=16), 'stainless')
s.part('oil_mist_splash_shield', union(box(190, 5, 120, (0, 62, -WT-62), 1), box(190, 64, 4, (0, 32, -WT-120), 1), box(190, 70, 3, (0, 98, -WT-1.7), .5)), IN)
def wall_joints(i):
    T = W(FUEL, 0, 4300); s.put('crosshead_oil_wall_sleeve', T=T); n = T[:3, 2]
    s.port('crosshead_oil_inlet', T[:3, 3], (-1, 0, 0), 'pipes', 114, 'crosshead and piston-cooling oil: weld pad of the pipe lands on the wall round a hole of 100')
    s.port('toggle_oil_inlet', T[:3, 3]-n*(WT+.2), -n, 'running', 88.9, 'feed pipe flange of the toggle lever sits on the inner face of the wall')
    U = W(FUEL, 496, 3357); s.port('toggle_bearing_seat', U[:3, 3]-n*(WT+.2), -n, 'running', 0, 'wall bearing of the toggle lever, plain inner wall plate')
    V = W(FUEL, -330, 4230); s.put('oil_mist_suction_funnel', T=V); s.put('oil_mist_splash_shield', T=V); s.bolted(8, [V@mat((x, 118, -WT-3.4), (180, 0, 0)) for x in (-70, 70)], L=8)
    s.port('oil_mist_sample', V[:3, 3], (-1, 0, 0), 'pipes', 12, 'socket of the sampling tube on the wall, hole 17')
# oil to the guide rails: from the main-oil branch of `pipes` at every frame (Z 1060, exhaust side) through the hollow of the frame to both legs
s.part('column_edge_flange_fuel_side', box(2*PO+30, LB(ZF, ZT)-10, WT, (0, 0, -WT/2), 2), PG)
xi = wall_x(1060)
obl = lambda x, d, up: [cyl(d, 36, (x, 0, 1545), n=20), cyl(up, 24, (x, 0, 1570), n=12), cyl(12, 64, (x, -32, 1562), 'y', n=10)]          # inside of the distributor block: room, way up, ways to both guides
s.part('guide_oil_inlet_pipe', cut(union(sweep([(-xi-30, 0, 1060), (-1745, 0, 1060), (-1745, 0, 1562), (-1052, 0, 1562)], 48.3, 72, n=16), cyl(60, 60, (-1052, 0, 1532), n=20)), [sweep([(-xi-32, 0, 1060), (-1745, 0, 1060), (-1745, 0, 1562), (-1052, 0, 1562)], 40, 72, n=16)]+obl(-1052, 44, 18)), 'steel')
LINK = [(-1052, 115.6, 2010), (-770, 115.6, 2010), (-600, 0, 2010), (600, 0, 2010), (770, 115.6, 2010), (1052, 115.6, 2010), (1052, 0, 2010)]
s.part('guide_oil_link_pipe', cut(union(sweep([(-1052, 0, 1592.3), (-1052, 0, 2010), (-1052, 115.6, 2010), (-770, 115.6, 2010), (-600, 0, 2010), (600, 0, 2010), (770, 115.6, 2010), (1052, 115.6, 2010), (1052, 0, 2010), (1052, 0, 1590)], 26, 34, n=10), cyl(60, 60, (1052, 0, 1532), n=20)), [sweep([(-1052, 0, 1590), (-1052, 0, 2010), *LINK, (1052, 0, 1575)], 18, 34, n=10)]+obl(1052, 36, 18)), 'steel')
s.part('guide_oil_cross_pipe', cut(union(cyl(18, 146, (0, 30, 0), 'y', n=10), sweep([(0, 150, 0), (0, 176, 0), (0, 176, 120)], 18, 16, n=8), M.extrude(hexagon(28), 14).rotate((-90, 0, 0)).translate((0, 30.3, 0)), M.extrude(hexagon(28), 12).translate((0, 176, 118))), [sweep([(0, 28, 0), (0, 176, 0), (0, 176, 132)], 12, 16, n=8)]), 'steel')
def guide_oil(k):
    s.put('guide_oil_inlet_pipe', rot=(0, 0, 180)); s.put('guide_oil_link_pipe', rot=(0, 0, 180)); [s.put('guide_oil_cross_pipe', at=(g*1052, 0, 1562), rot=(0, 0, 0 if q > 0 else 180)) for g in (1, -1) for q in SIDES(k)]
    s.port('frame_oil_inlet', (wall_x(1060)+TW, 0, 1060), (CA, 0, SA), 'pipes', 89, 'guide-rail oil: pad of the lube riser lands here round a hole of 52')
# ================================================================ gear bay (Y 10920..11830): exhaust wall with two doors, fuel side with the case of the intermediate wheel
YG = 11375; GW = 556
IX, IZ, IR = GEARS['idler']; IR += 25; ZW = IZ+IR+45; ZC0, ZC1 = 690, 2806.5; XO = IX-IR-45; CW = (DOOR_GEAR['y'][1]-DOOR_GEAR['y'][0])/2          # gear case: 40 of air outside the tooth tips; as wide as the door of the drawing
def gearbay():
    gp = lambda z0, z1, on, t0, t1: plate(CS.square((GW, LB(z0, z1)), True)-(rrect(460, LB(812, 2958), 20, (0, (1885-(z0+z1)/2)/CA)) if on else CS()), t1-t0).translate((0, 0, t0))
    s.part('wall_gear_bay_panel', gp(ZF+5, ZT-5, True, -24, 0), PG); s.part('wall_gear_bay_inner_plate', gp(ZF+5, ZT-5, True, -WT, -24.2) ^ box(GW-64, 9999, 99), IN)
    for q in ('wall_gear_bay_panel', 'wall_gear_bay_inner_plate'): s.put(q, T=W(EXH, 0, ZM))
    # exhaust side: the whole wall of the bay is one bolted panel; the intermediate wheel comes out through the opening under the cover, as the outline drawing shows it hanging outside: with the upper half of the crank wheel off its rim passes Z 855 to 2916 here, the opening is 812 to 2958
    s.part('wall_gear_bay_ledge', cut(box(32, LB(ZF, ZT)-20, 36, (0, 0, -WT-18.2)), [box(40, 36, 50, (0, (z-ZM)/CA+9.6, -WT-18.2)) for z in RIBZ]+[box(60, 60, 60, (0, q*(LB(ZF, ZT)/2-15), -WT-18.2)) for q in (-1, 1)]), IN, 'bar welded to the column behind each edge of the panel; the bolts of the panel hold in it')
    for q in (-1, 1): s.put('wall_gear_bay_ledge', T=W(EXH, 0, ZM)@mat((q*(GW/2-14.2), 0, 0)))
    s.bolted(12, [W(EXH, 0, z)@mat((q*(GW/2-13.5), 0, .2)) for q in (-1, 1) for z in (530, 585, 640, 705, 3060, 3150, 3300, 3450, 4120, 4240, 4360, 4480, 4560, 4640)], 52)
    s.part('wall_gear_bay_sill', bx((wall_x(474)+2, -203, 469.8), (wall_x(474)+30, 203, 476.5)), 'rubber', 'packs the gap between the foot of the removable panel and the bedplate'); s.put('wall_gear_bay_sill')
    z0, z1 = DOOR_GEAR['exh']; L = LB(z0, z1); zi, Li, hw = (1088+1922)/2, LB(1088, 1922), 250; yi = (zi-(z0+z1)/2)/CA; C = W(EXH, 0, (z0+z1)/2)
    E = [(q*(CW-32), y) for q in (-1, 1) for y in np.linspace(-L/2+32, L/2-32, 13)]+[(x, q*(L/2-19)) for q in (-1, 1) for x in (-196, 0, 196)]; Eh = [(q*(hw-26), yi+y) for q in (-1, 1) for y in np.linspace(-Li/2+26, Li/2-26, 6)]+[(x, yi+q*(Li/2-26)) for q in (-1, 1) for x in (-75, 75)]
    s.part('door_gear_bay_gasket', plate(rrect(2*CW-4, L-4, 20)-rrect(474, LB(804, 2966), 20), 3), 'gasket'); s.put('door_gear_bay_gasket', T=C@mat((0, 0, .2)))
    s.part('door_gear_bay_panel', union(plate(rrect(2*CW, L, 22)-rrect(2*hw-110, Li-110, 40, (0, yi)), 14), *[box(420, 14, 40, (0, y, 33)) for y in (yi+Li/2+170, yi+Li/2+520, yi+Li/2+870)]), PG, 'over the gear bay, exhaust side; outline from the outline drawing'); s.put('door_gear_bay_panel', T=C@mat((0, 0, 3.3))); s.bolted(16, [C@mat((x, y, 17.3)) for x, y in E], L=40)
    s.part('door_gear_window_gasket', plate((rrect(2*hw-4, Li-4, 20)-rrect(2*hw-106, Li-106, 40)).translate((0, yi)), 3), 'gasket'); s.put('door_gear_window_gasket', T=C@mat((0, 0, 17.4))); s.part('door_gear_window_cover', plate((rrect(2*hw, Li, 22)-circ(0, 180, 120)).translate((0, yi)), 10), PG); s.put('door_gear_window_cover', T=C@mat((0, 0, 20.5))); s.bolted(12, [C@mat((x, y, 30.5)) for x, y in Eh], L=24)
    with s.frame(T=C@mat((0, yi, 30.5))): sight(0, 180, 0); handle(0, -160, .1)
    # fuel side: low panel, then the case that takes in the intermediate wheel; the maker's door lies on its front
    s.part('wall_gear_bay_lower_panel', gp(ZF+8, ZC0+22, False, -WT, 0)-cyl(60, 200, (-100, (590-(ZF+ZC0+30)/2)/CA, -100), n=28), PG); s.put('wall_gear_bay_lower_panel', T=W(FUEL, 0, (ZF+ZC0+30)/2))
    zt = ZC1+8; s.part('wall_gear_bay_upper_panel', gp(zt, ZT-5, False, -WT, 0)-M.extrude(rrect(520, 2*(ZW-zt)/CA, 60, (0, (zt-(zt+ZT-5)/2)/CA)), 200).translate((0, 0, -100)), PG); s.put('wall_gear_bay_upper_panel', T=W(FUEL, 0, (zt+ZT-5)/2))        # opening for the intermediate wheel; the gear hood of `fuel` closes it outside
    s.part('weld_wall_foot_gear_bay', beady(540, w=9), PG); s.part('weld_edge_seam_gear_bay_low', bead(LB(ZF+8, ZC0+16), w=7, pitch=18, seed=5), PG); s.part('weld_edge_seam_gear_bay_high_0', bead(LB(zt+4, ZT-8), w=7, pitch=18, seed=6), PG)
    m = mat(rot=(0, 0, 180)); s.put('weld_wall_foot_gear_bay', T=m@mat((wall_x(470)+TW, -270, 472))); [s.put('wall_foot_gusset', T=m@mat((0, y, 0))) for y in (-136, 0, 136)]
    for q in (-1, 1): s.put('weld_edge_seam_gear_bay_low', T=W(FUEL, 0, ZF+8)@mat((q*(GW/2+1), 0, 0), (-90, 0, 0))); s.put('weld_edge_seam_gear_bay_high_0', T=W(FUEL, 0, zt+4)@mat((q*(GW/2+1), 0, 0), (-90, 0, 0)))
    ox = lambda z: -wall_x(z)-TW-.4; P0, P1, P2, P3 = (ox(ZC0), ZC0), (-2110, ZC0), (XO, 2370), (XO, ZC1-31)          # front: leans out from the foot, upright from Z 2370
    S = poly([P0, P1, P2, P3, (ox(ZC1-31), ZC1-31)]); sk = (S-S.offset(-16, m3.JoinType.Miter, 3., 0))-poly([(ox(ZC0)-.1, ZC0+16.1), (ox(ZC1)-.1, ZC1), (0, ZC1), (0, ZC0+16.1)])-poly([(ox(ZC0+16)-.1, ZC0+16), (XO+16, ZC1-47.1), (XO+16, ZC1), (0, ZC1), (0, ZC0+16)])
    d = np.array([P2[0]-P1[0], 0, P2[1]-P1[1]]); d /= np.linalg.norm(d); n = np.array([-d[2], 0, d[0]]); g0, g1 = DOOR_GEAR['fuel']; L = (g1-g0)/d[2]; o = np.array([P1[0], 0, P1[1]])+d*(((g0+g1)/2-ZC0)/d[2]); G = np.eye(4); G[:3, 0], G[:3, 1], G[:3, 2], G[:3, 3] = np.cross(d, n), d, n, o          # on the front plate
    s.part('wall_gear_case_side_plate', xz(S, -9, 9), PG); [s.put('wall_gear_case_side_plate', at=(0, q*(CW-9), 0)) for q in (-1, 1)]
    s.part('wall_gear_case_skin', xz(sk, -CW+18.4, CW-18.4)-M.extrude(rrect(590, L-170, 60), 200).translate((0, 0, -100)).transform(G[:3]), PG); s.put('wall_gear_case_skin')
    x1 = ox(ZC1-31)-.5; f = CS.square((x1-XO+46, 2*CW+20)).translate((XO-46, -CW-10)); hole = CS.square((900, 470)).translate((XO+20, -235)); s.part('wall_gear_case_top_flange', plate(f-hole, 30, holes=[circ(x, y, 22, 10) for x, y in GC_B]).translate((0, 0, ZC1-30.5)), PG); s.put('wall_gear_case_top_flange')
    g = CS.square((x1-XO+40, 550)).translate((XO-43, -275)); s.part('wall_gear_case_top_gasket', plate(g-hole, 3.2, holes=[circ(x, y, 22, 10) for x, y in GC_B]).translate((0, 0, ZC1)), 'gasket'); s.put('wall_gear_case_top_gasket')
    s.port('gear_case_top', (XO-22, 75, ZC1+3.2), (0, 0, 1), 'fuel', 0, 'joint of the gear hood; its studs M20 stand in the 17 holes GC_B of my flange')
    F = [(q*(CW-32), y) for q in (-1, 1) for y in np.linspace(-L/2+32, L/2-32, 7)]+[(x, q*(L/2-32)) for q in (-1, 1) for x in (-196, 0, 196)]
    s.part('door_gear_case_gasket', plate(rrect(2*CW-4, L-4, 20)-rrect(600, L-160, 60), 3), 'gasket'); s.put('door_gear_case_gasket', T=G@mat((0, 0, .2))); s.part('door_gear_case_panel', plate(rrect(2*CW, L, 22)-circ(0, 260, 120), 12), PG, 'over the gear bay, fuel side; outline from the side view of the pipe plan'); s.put('door_gear_case_panel', T=G@mat((0, 0, 3.3))); s.bolted(16, [G@mat((x, y, 15.3)) for x, y in F], L=34)
    with s.frame(T=G@mat((0, 0, 15.3))): sight(0, 260, 0); [handle(a, -120, .1, 90) for a in (-220, 220)]
    for z in (2470, 2690):
        for q in (-1, 1): s.put(s.kind('wall_gear_case_side_rib', lambda: vrib(420, 40, 12, 24), PG), T=mat((XO+270, q*(CW+.2), z))@(mat(rot=(90, 0, 0))@mat(rot=(0, 0, 90)) if q < 0 else mat(rot=(-90, 0, 0))@mat(rot=(0, 0, 90))))
def union2(L):
    r = L[0]
    for q in L[1:]: r = r+q
    return r
GC_B = [(x, q*262) for q in (-1, 1) for x in np.linspace(XO-22, -wall_x(ZC1)-75, 7)]+[(XO-22, y) for y in (-150, 0, 150)]
# ================================================================ the two end walls
def endpoly(z0, z1, g=TW-2): return [(-wall_x(z0)-g, z0), (wall_x(z0)+g, z0), (wall_x(z1)+g, z1), (-wall_x(z1)-g, z1)]
def endface(y, sg):                                       # frame on an end wall: x to the right as seen from outside, y up, z outward
    T = np.eye(4); n = np.array([0, sg, 0.]); u = np.array([0, 0, 1.]); T[:3, 0], T[:3, 1], T[:3, 2] = np.cross(u, n), u, n; T[:3, 3] = (0, y, 0); return T
GLYPH = dict(R=[(0, 0, 0, 2), (0, 2, .8, 2), (.8, 2, 1, 1.75), (1, 1.75, 1, 1.25), (1, 1.25, .8, 1), (.8, 1, 0, 1), (.45, 1, 1, 0)], T=[(0, 2, 1, 2), (.5, 2, .5, 0)], f=[(.3, 0, .3, 1.7), (.3, 1.7, .55, 2), (.55, 2, .8, 2), (0, 1.25, .75, 1.25)], l=[(.4, 0, .4, 2)], e=[(0, .7, 1, .7), (1, .7, 1, 1), (1, 1, .75, 1.3), (.75, 1.3, .25, 1.3), (.25, 1.3, 0, 1), (0, 1, 0, .3), (0, .3, .25, 0), (.25, 0, .95, 0)], x=[(0, 0, .9, 1.3), (0, 1.3, .9, 0)], C=[(1, 1.7, .75, 2), (.75, 2, .25, 2), (.25, 2, 0, 1.7), (0, 1.7, 0, .3), (0, .3, .25, 0), (.25, 0, .75, 0), (.75, 0, 1, .3)])
GLYPH['9'] = [(1, 1.2, .75, .95), (.75, .95, .25, .95), (.25, .95, 0, 1.2), (0, 1.2, 0, 1.7), (0, 1.7, .25, 2), (.25, 2, .75, 2), (.75, 2, 1, 1.7), (1, 1.7, 1, .4), (1, .4, .7, 0), (.7, 0, .2, 0)]; GLYPH['6'] = [(1-a, 2-b, 1-c, 2-d) for a, b, c, d in GLYPH['9']]; GLYPH['-'] = [(.15, .95, .85, .95)]
def lettering(txt, h=120, t=15, d=5, gap=.55):
    k = h/2; x0 = 0; out = None
    for ch in txt:
        for a, b, c, e in GLYPH[ch]: q = CS.batch_hull([circ((x0+a)*k, b*k, t, 10), circ((x0+c)*k, e*k, t, 10)]); out = q if out is None else out+q
        x0 += (1.0 if ch not in 'lf' else .85)+gap
    w = (x0-gap)*k; return M.extrude(reads(out.translate((-w/2, -k))), d)
FE_Y, FE_RO, FE_RB = -190, 1860, 1960; FE_A = np.arange(18, 163, 8.)          # free end: outer face of the wall from the plane, opening for the casing of `shaft`, its bolt circle M20 and their angles
def endwalls():
    pl = poly(endpoly(ZF+1.5, ZT-1.5))-circ(0, 0, 2*FE_RO, 160); pl = cut(xz(pl, -7, 7), [cyl(20.4, 40, (FE_RB*cos(a), -20, FE_RB*sin(a)), 'y', n=14) for a in FE_A]+[cyl(102, 40, (-870, -20, 4330), 'y', n=40)]); s.part('free_end_wall_plate', pl, PG)
    ph = poly(endpoly(ZF+1.5, ZT-1.5))-circ(0, 0, 2024, 160)-rrect(1200, 1000, 60, (0, 1080)); s.part('driving_end_wall_plate', xz(ph, -11, 11), PG)
    B = [(q*(wall_x(z)+16.5), z) for q in (-1, 1) for z in np.arange(620, 4640, 200)]
    with s.frame(at=(0, PLANES[0], 0), cyl=1):
        s.put('free_end_wall_plate', at=(0, FE_Y+7, 0)); s.bolted(20, [aim((x, FE_Y-.2, z), (0, -1, 0)) for x, z in B], L=45)
        s.part('free_end_opening_gasket', cut(xz((circ(0, 0, 3990, 160)-circ(0, 0, 2*FE_RO+10, 160)) ^ CS.square((4200, 2100)).translate((-2100, ZF+3)), -1, 1), [cyl(22, 40, (FE_RB*cos(a), -20, FE_RB*sin(a)), 'y', n=12) for a in FE_A]), 'gasket'); s.put('free_end_opening_gasket', at=(0, FE_Y-1.1, 0)); F = endface(FE_Y-.2, -1); s.port('free_end_casing_seat', (0, FE_Y-2.2, FE_RB), (0, -1, 0), 'shaft', 2*FE_RB, 'upper half of the free-end casing: opening 3720 across, M20 on 3920 every 8 degrees from 18')
        for z, w in ((2250, 2900), (3080, 2600), (4150, 2200)): s.put(s.kind(f'end_wall_rib_{w}', lambda: hrib(w, 80), PG), T=F@mat((0, z, .2)))
        for x in (-800, 800): s.put(s.kind('end_wall_rib_vertical_800', lambda: vrib(800, 80), PG), T=F@mat((x, 2665, .2)))
        for x in (-300, 300): s.put(s.kind('end_wall_rib_vertical_1040', lambda: vrib(1040, 80), PG), T=F@mat((x, 3615, .2)))
        s.part('engine_name_board', plate(rrect(1180, 300, 30), 8, 1.5)+plate(ringshape(1130, 250, 20, 8), 11), 'plastic_black'); s.part('engine_name_board_lettering', lettering('RT-flex96C'), 'brass'); N = F@mat((0, 2665, 0)); s.put('engine_name_board', T=N@mat((0, 0, 30.3))); s.put('engine_name_board_lettering', T=N@mat((0, 0, 38.4)))
        for x in (-540, 540):
            for y in (-110, 110): s.put(s.kind('name_board_distance_piece', lambda: tube(30, 13, 30, n=16), 'steel'), T=N@mat((x, y, .2)))
        s.bolted(12, [N@mat((x, y, 38.4)) for x in (-540, 540) for y in (-110, 110)], L=52); s.label((F@np.array([-1080, 2700, 0, 1.]))[:3], (0, -1, 0), 220, 140)
        for q in (-1, 1): s.put(s.kind('end_wall_bracket', lambda: union(yz([(-217.4, 474.4), (-253, 474.4), (-253, 490), (-232, 585), (-217.4, 585)], -8, 8, 1.5), bx((-45, -255, 474.4), (45, -217.4, 484), 2)), PG), at=(q*2029, 217.2+FE_Y, 0)); s.put('wall_top_rail_end', at=(q*1195.7, 0, 0))
        # crankcase vent, bore 100 as the pipe plan has it: elbow out of the wall, riser
        s.part('crankcase_vent_pad', cut(lathe([(58, 0), (110, 0), (110, 22), (106, 26), (58, 26)], 48), []), 'cast_paint'); vx, vz = -870, 4330; ys = FE_Y-26.4; s.put('crankcase_vent_pad', T=F@mat((vx, vz, .2)))
        s.pipe('crankcase_vent_pipe', [(vx, ys-1.5, vz), (vx, -520, vz), (vx, -520, 4930)], 114, PG, None, ends=False); f = fl(114); s.kind('flange_114_vent', lambda: flange(f['od'], 114, f['t'], f['pcd'], f['n'], f['d']), PG); s.kind('gasket_114_vent', lambda: tube(f['pcd']-1.9*f['d'], 114, 3, (0, 0, -1.5)), 'gasket'); U = aim((vx, ys-1.5, vz), (0, 1, 0)); s.put('flange_114_vent', T=U@mat((0, 0, -1.5))); s.put('gasket_114_vent', T=U); s.bolted(f['d'], [U@mat((0, 0, -f['t']-1.5), (180, 0, 0))@q for q in ring(f['n'], f['pcd']/2, a0=180/f['n'])], L=f['t']+27); V = aim((vx, -520, 4930), (0, 0, 1)); s.put('flange_114_vent', T=V@mat((0, 0, -1.5))); s.put('gasket_114_vent', T=V); s.port('crankcase_vent', (vx, -520, 4931.5), (0, 0, 1), 'pipes', 219, 'flange fl(114), face up')
        for z in (4560,): s.clamp((vx, -520, z), (0, 0, 1), 114, (0, 329.8, 0))
    with s.frame(at=(0, PLANES[15], 0), cyl=14):
        s.put('driving_end_wall_plate', at=(0, 187, 0)); s.bolted(20, [aim((x, 198.2, z), (0, 1, 0)) for x, z in B if not 1980 < z < 2180], L=45); F = endface(198.2, 1)
        rg = (circ(0, 0, 2048, 160)-circ(0, 0, 2025, 160)) ^ CS.square((3000, 1100)).translate((-1500, ZF+2)); mid = CS.square((1310, 3000), True)
        s.part('driving_end_hood_collar', xz(rg-CS.square((1314, 3000), True), 0, 77, 1.5), PG); s.put('driving_end_hood_collar', at=(0, 198.4, 0))
        # bolted panel over the thrust bearing: without it the cap and the upper shell of main bearing 2, which reach 200 aft, could not rise past this wall
        cv = rrect(1310, 1080, 40, (0, 1100))-circ(0, 0, 2025, 160); CB = [(q*627, z) for q in (-1, 1) for z in (850, 1030, 1210, 1390, 1570)]+[(x, 1611) for x in (-470, -280, -95, 95, 280, 470)]
        s.part('thrust_bearing_cover', cut(union(xz(cv, 0, 12), xz(rg ^ mid, 0, 74.8), *[bx((x-4, 11, 1060), (x+4, 26, 1540)) for x in (-400, 0, 400)], *[sweep([(x-55, 10, 1330), (x-55, 40, 1330), (x+55, 40, 1330), (x+55, 10, 1330)], 13, 14, n=10) for x in (-200, 200)]), [cyl(17.5, 40, (x, -9, z), 'y') for x, z in CB]), PG, 'inspection cover of the thrust bearing; the manual names one, shape and place are assumed'); s.put('thrust_bearing_cover', at=(0, 200.6, 0))
        s.part('thrust_bearing_cover_gasket', xz(cv-rrect(1206, 1000, 60, (0, 1080)), 0, 2, 0)-union([cyl(18, 40, (x, -9, z), 'y') for x, z in CB]), 'gasket'); s.put('thrust_bearing_cover_gasket', at=(0, 198.4, 0)); s.bolted(16, [aim((x, 212.9, z), (0, 1, 0)) for x, z in CB], L=34)
        [s.put(s.kind('end_wall_rib_low', lambda: hrib(610, 27, 30, 14), PG), T=F@mat((x, 1500, .2))) for x in (-975, 975)]          # low ones where the hood of the thrust bearing has to pass: it goes up 1000 past them, then sideways
        for z, w in ((3900, 2360), (4400, 2200)): s.put(s.kind(f'end_wall_rib_{w}', lambda: hrib(w, 80), PG), T=F@mat((0, z, .2)))
        for x in (-900, 900): s.put(s.kind('end_wall_rib_vertical_1700', lambda: vrib(1720, 80), PG), T=F@mat((x, 3030, .2)))
        for x in (-1200, -720, 720, 1200): s.put(s.kind('end_wall_rib_vertical_low', lambda: vrib(346, 27, 30, 14), PG), T=F@mat((x, 1312, .2)))
        for q in (-1, 1): s.put('wall_top_rail_end', at=(q*1195.7, 0, 0), rot=(0, 0, 180)); s.put('end_wall_bracket', at=(q*2029, -19, 0), rot=(0, 0, 180))
        s.label((F@np.array([1050, 2700, 0, 1.]))[:3], (0, 1, 0), 220, 140)
s.part('wall_top_rail_end', box(52.5, 250.7, 49.7, (0, -124.65, 4744.5)), PG)
def bay_feet(i):
    for q in (-1, 1): s.port('guide_face', (q*GUIDE_X, 520, min(max(zx(i), GZ0+60), GZ1-60)), (-q, 0, 0), 'running', 0, 'ground guide face at the height where the shoe stands now')
    for q in (-1, 1): s.port('bedplate_seat', (q*2140, 0, 470), (0, 0, -1), 'bedplate', 0, 'foot of the wall on the column flange of the bedplate')
    for sd in (FUEL, EXH):
        m = mat(rot=(0, 0, 0 if sd > 0 else 180)); s.put('wall_top_rail', T=m); s.put('weld_wall_foot', T=m@mat((wall_x(470)+TW-26.2, -580, 477.9)))          # closes the two plates of the wall along their lower edge
        for y in (-636, 636): s.put('wall_foot_gusset', T=m@mat((0, y, 0)))
    V = W(EXH, 0, 4290)@mat((0, 0, -WT-.3), (0, 180, 0)); lamp(V@mat((-100, 0, 0)))
def lugs(k):
    for q in (-1, 1): s.port('column_foot', (q*1480, 0, 424.6), (0, 0, -1), 'bedplate', 0, 'machined strip under the foot flange, bolts M24 at x 1010+118 i, y +-187'); s.port('column_top', (q*1090, 60 if k < 15 else -60, 4769.6), (0, 0, 1), 'block', 0, 'machined strip on the top flange')
    for sd in (FUEL, EXH):
        for z in ((586, 3700) if sd == FUEL else (590,)): s.put('wall_lifting_lug', T=W(sd, 0, z)@mat((0, 0, .3), (0, 0, 0)))
        z = 3090 if sd == FUEL and k == 8 else 2700; s.label(W(sd, 0, z)[:3, 3], W(sd, 0, z)[:3, 2], 140, 70)          # over the bracket of the servo end of the supply unit
def thrust_doors():
    """a plain bolted door on each half of the hood over the thrust bearing, outline from the side views; the seat and its tapped holes are the bedplate's (DTX, DTB there)"""
    for sg, n, y0, (z0, z1) in ((1, 'exhaust', 23822, (511, 1083)), (-1, 'fuel', 23849, (436, 1097))):
        yc, zc, L, H = (y0+24369)/2, (z0+z1)/2, 24369-y0, z1-z0; T = mat((sg*1120, yc, zc), (0, 0, 0 if sg > 0 else 180))          # on the fuel side local y runs backwards
        B = [(sg*(y-yc), z-zc) for y, z in [(y, z) for y in (23900, 23990, 24095, 24215, 24310) for z in (z0+22, z1-22)]+[(y, z) for y in (23872, 24346) for z in (620, 770, 920)]]
        s.part('door_thrust_gasket_'+n, cut(yz(rrect(24365-23856, H-4, 12, (sg*((23856+24365)/2-yc), 0))-rrect(332, 482, 6, (sg*(24155-yc), 800-zc)), .2, 2.8), [cyl(14, 20, (-5, y, z), 'x', n=14) for y, z in B]), 'gasket'); s.put('door_thrust_gasket_'+n, T=T)
        s.part('door_thrust_panel_'+n, cut(union(yz(rrect(L, H, 18), 3, 15, 1.5), *[sweep([(14.5, q*55, 60), (62, q*55, 60)], 14, 0, n=12) for q in (-1, 1)], sweep([(62, -62, 60), (62, 62, 60)], 14, 0, n=12)), [cyl(13.5, 40, (-5, y, z), 'x', n=14) for y, z in B]), PG, 'door at the thrust bearing, bolted'); s.put('door_thrust_panel_'+n, T=T)
        s.bolted(12, [T@aim((15.4, y, z), (1, 0, 0)) for y, z in B], L=28)
# ================================================================ put it together
if __name__ == '__main__':
    for k, y in enumerate(PLANES):
        with s.frame(at=(0, y, 0), cyl=cyl_of_plane(k)): aframe(k); ties(k); inside(k); lugs(k)
    for i, y in enumerate(CYL):
        with s.frame(at=(0, y, 0), cyl=i+1): bay_wall(i, FUEL); bay_wall(i, EXH); bay_feet(i); wall_joints(i)
    endwalls()
    with s.frame(cyl=14): thrust_doors()
    with s.frame(at=(0, YG, 0), cyl=7): gearbay()
    TAPPED = ['column_*', 'wall_panel*', 'wall_inner*', 'wall_gear*', 'wall_door_frame*', 'door_*_panel*', 'crankcase_vent_pad', 'inside_lamp_body', 'door_grab*', 'door_leaf*', 'door_gear*', 'door_hinge_pad', 'relief_valve_seat']
    n0 = len(s.I)
    for p in ports(with_='frame'):          # tapped holes that the neighbours name for their brackets
        m = re.match(r'tapped_m(\d+)', p['name'])
        if p['name'].startswith('alarm_TE22') or '_sensor_wall_gland' in p['name']: s.put(s.kind('guest_bolt_wall_20', lambda: cyl(20, 90, (0, 0, -45), n=24), 'steel'), T=aim(p['at'], p['to']))          # glands M20 of wiring's and running's sensors, through both plates of the wall
        if p['name'] == 'turbo_oil_return': s.put(s.kind(f'guest_bolt_oil_{p["od"]}', lambda: cyl(p['od'], 90, (0, 0, -90), n=40), 'steel'), T=aim(np.array(p['at'])-20*np.array(p['to']), -np.array(p['to'])))          # no bolt: the oil of a turbocharger comes back through both plates of the wall
        if p['name'] == 'supply_bracket_bolt': s.put(s.kind('guest_bolt_m24_40', lambda: cyl(24, 40, (0, 0, -40), n=20), 'steel'), T=aim(np.array(p['at'])+4*np.array(p['to']), p['to']))          # M24, right through both plates of the wall
        if m: d = int(m[1]); s.put(s.kind(f'guest_bolt_m{d}', lambda: cyl(d, 28, (0, 0, -28), n=16), 'steel'), T=aim(np.array(p['at'])+4*np.array(p['to']), p['to']))
    s.drill(play=.6, work=['wall_gear_bay_panel'], fast='^hex_m12_52$'); s.drill(work=['driving_end_wall_plate'], fast='^hex_m16_34$'); s.drill(work=['free_end_wall_plate'], fast='^hex_m12_52$'); s.drill(play=.6, skip=TAPPED+['guest_bolt*']); s.drill(skip=['probe_wall_gland']); s.I = [e for e in s.I if not e[0].startswith('guest_bolt')]; [s.P.pop(q) for q in list(s.P) if q.startswith('guest_bolt')]
    # what the cutter has touched on the A-frames: seats and holes of the foot and top flanges, bores for the tie-rod tubes, and the cast guide brackets where they bolt to the leg and where the liner lies
    hol = lambda P, z0, z1: [cyl(29, z1-z0, (x, y, z0), n=16) for x, y in P]; bore = lambda z0, z1, q=(1, -1): [cyl(208, z1-z0, (g*TIE_X, 0, z0), n=48) for g in q]
    for n in [q for q in s.P if q.startswith('column_foot_flange') and not re.search(r'_h\d+$', q)]: s.machined(n, *hol(FOOT_B, 425, 480), *bore(425, 480, (1,)))
    s.machined('column_top_flange', *hol(TOP_B, ZT-6, 4770), *bore(ZT-6, 4770))
    a = GUIDE_X+14; h = [(x, GZ0+(i+.5)*GP) for i in range(NP) for x in (868, 982)]
    for n, g in (('guide_rail_bracket', 1), ('guide_rail_bracket_mirror', -1)):
        q = union(bx((a-1.6, PO-2, GZ0-5), (a+1.6, 390, GZ1+5)), bx((a-1.6, PO-1, GZ0-5), (1040, PO+2.2, GZ1+5)), *[cyl(35, 40, (x, PO-3, z), 'y', n=16) for x, z in h]); s.machined(n, q if g > 0 else q.mirror((0, 1, 0)))
    broken(s); s.save()
