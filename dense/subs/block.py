"""Cylinder frame, liners, liner support rings, water jackets, cylinder lubrication.  Local frame of a cylinder: axis X=Y=0, layout heights.
Cast walls 45, ribs and pads: assumed, after the maker's cross-section. The plates carry the maker's number NO(i), counted from the driving end; positions and kinds count from the free end."""
import sys, os, re; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kit import *; from layout import *; from broken import broken
s = Sub('block')
H = 839.5; XB = BLOCK_X; SKIN = 1060; WALL = 45; XI = SKIN-WALL; YI = H-WALL   # half length of a block; outer skin of the panels, inside faces
ZF, ZF1 = 4940, 5030                                   # block floor: underside and top (gland seat). A
ZM0, ZM1 = 6350, 6440                                  # middle deck, seals the liner between scavenge air and the dry space above. A
ZT = Z_JACKET1; ZT0 = ZT-120                           # top deck
FY = 62                                                # thickness of the joint flanges between neighbours
FUEL = lambda u, v, d=0: aim((-XB-d, -u, v), (-1, 0, 0))    # on the fuel face: u to the right, v = height, local Z outward
EXH = lambda u, v, d=0: aim((XB+d, u, v), (1, 0, 0))
tf = lambda b, T: b.transform(T[:3, :])

# ================================================================ casting helpers (drawn on a face, Z=0 the machined face, material below)
def pocket(u0, u1, v0, v1, depth=XB-SKIN, r=46, dr=12):
    """cast recess with drafted sides and a rounded foot"""
    w, h, c = u1-u0, v1-v0, ((u0+u1)/2, (v0+v1)/2); L = []
    for z, k in ((6, 0), (-depth+34, dr), (-depth+12, dr+7), (-depth+3, dr+17), (-depth, dr+32)): L.append(M.extrude(rrect(w-2*k, h-2*k, max(8, r-k*.4), c, 5), .5).translate((0, 0, z)))
    return hull(*L)
def boss(u, v, d, top=0, depth=XB-SKIN):
    """round boss growing out of the skin, for subtracting from a pocket"""
    k = depth+top; return lathe([(0, -depth-3), (d/2+.10*k+22, -depth-3), (d/2+.10*k+22, -depth), (d/2+.10*k+7, -depth+5), (d/2+.10*k, -depth+22), (d/2+3, top-3), (d/2, top), (0, top)]).translate((u, v, 0))
def pad(u0, u1, v0, v1, top=0, r=30, depth=XB-SKIN):
    w, h, c = u1-u0, v1-v0, ((u0+u1)/2, (v0+v1)/2); k = depth+top
    return hull(M.extrude(rrect(w, h, r, c, 5), .5).translate((0, 0, top-.5)), M.extrude(rrect(w-6, h-6, r, c, 5), .5).translate((0, 0, top)), M.extrude(rrect(w+.2*k, h+.2*k, r, c, 5), 1).translate((0, 0, -depth-1)))
def rr(w, h, r, t, c=1.5, at=(0, 0), n=6): return plate(rrect(w, h, r, at, n), t, c)

QUILL_Z, QA = (7925,), [[33.75+45*i for i in range(8)]]    # Pulse system: ONE row of quills round the liner (Technology Review 2007, p. 18); eight, their height and angles are ours. A
DOORS = [dict(u=-100, v=5585, w=710, h=670, ow=590, oh=550, ov=5585), dict(u=-100, v=6205, w=710, h=450, ow=590, oh=310, ov=6180)]      # two doors over each other to the piston underside: leaves from the maker's outline drawing, dense/maker.json jacket.door (err 25; width 710 of 730, the neighbour's valve plate begins there); openings A
LUB = (0, 6710)                                        # lubricator unit (u, v)
CORE_F_ = [(-448, 6735), (448, 6735)]       # core holes into the dry space
BOT_Y = [-380, -127, 127, 380]                         # bottom flange bolts between the columns; over the columns the frame's own bolts come from below (832+98k, 640)
RBOLT = [(y, z) for y in (-85, 85, -168, 168) for z in (6640, 6790, 6940) if abs(y) > 100 or z != 6790]    # fuel's rail bracket
JZ = [4960, 5110, 5260, 5410, 5590, 5740, 5890, 6040, 6225, 6335, 6450]   # fitted bolts of the joint flanges
XJ, XF = 1118, 1062                                    # bolt rows of the joints between blocks and of the foot on the frame's side wall
XC = (832, 930, 1028, 1086)                            # frame: bolts of a column's top flange
TT = [(330, 6395), (405, 6235)]                          # tell-tale of the liner seal, extinguishing nozzle
SENS = [(-640, 5750), (640, 5750), (-495, 6440), (445, 6440)]     # heads of wiring; the upper two stand clear of the platform brackets
CORE_L = [(-615, 5250), (615, 5250)]                      # core holes into the scavenge space
GB = [(sg*(610+q), z) for sg in (1, -1) for q in (-69, 69) for z in (6848, 6592, 6336)]    # gallery: M20 of the brackets under the platform at 7100, 230 beside every plane
GP2 = [(sg*(H+.5-69), 4870) for sg in (1, -1)]            # gallery: M20 of the brackets under the platform at 4990, on the plane
GDR = (0, 4893)                                           # dirty oil from the space round the gland box leaves the block here, cast in as the maker's section has it (RTA96C manual V.04, p. K-15)
GLD = (-505, 4900)                                        # dirty oil from the floor of the scavenge space leaves the block here (u, v)
STUDS = [[(-328, y) for y in (-240, -80, 80, 240)]+[(328, y) for y in (-100, 100)]+[(x, q*308) for x in (-200, 0, 200) for q in (1, -1)], [(q*328, y) for y in (-110, 110) for q in (1, -1)]+[(x, q*198) for x in (-200, 0, 200) for q in (1, -1)]]
HX, HY = 355, (-230, 230)                                 # hinges of the lower door, at its free-end side

# holes for the neighbours' bolts: (owner's bolt, diameter, depth, way in, places). Places are taken from the owners' files; way F: in from the fuel face (y, z), E: from the exhaust face (y, z), D: down from the deck (x, y), S: along the shaft into a closure (x, z)
#FOREIGN
MIDDLE = [('cover.bolt_m10x20', 10, 11, 'D', [(-1055, -266), (-1055, -234), (-1055, 314), (-1055, 346)]), ('cover.bolt_m10x20', 10, 13, 'D', [(-682.6, 578.5), (-682.6, 686.5)]), ('cover.bolt_m12x30', 12, 15, 'D', [(-664.2, 536), (-664.2, 753)]), ('cover.hex_m24_75', 24, 44, 'F', [(-782, 6640), (-782, 6940), (782, 6640), (782, 6940)]), ('exhaust.hex_m20_50', 20, 24, 'D', [(1084, -584), (1084, 584), (1142, -584), (1142, 584)]), ('gallery.inner_post_bolt', 16, 22, 'D', [(-930, -468), (-930, -434)]), ('gallery.strut_foot_bolt', 16, 19, 'F', [(-843, 4865), (-843, 5017), (-793, 4865), (-793, 5017), (-777, 4865), (-777, 5017), (752, 4865), (818, 4865), (818, 5017), (821, 4865), (821, 5017)]), ('gallery.wall_bolt_m20', 20, 21, 'F', [(-679, 6368), (-679, 6624), (-679, 6880), (-541, 6368), (-541, 6624), (-541, 6880)]), ('wiring.hex_m12_26', 12, 23, 'F', [(-797, 5212), (-797, 5512), (477, 5877), (477, 6027), (797, 5180), (797, 5246), (797, 5877), (797, 6027)]), ('wiring.hex_m6_18', 6, 12, 'F', [(800, 6496)])]
FREE = [('cover.bolt_m10x20', 10, 11, 'D', [(-1055, -266), (-1055, -234), (-1055, 314), (-1055, 346)]), ('cover.bolt_m10x20', 10, 13, 'D', [(-682.6, 578.5), (-682.6, 686.5)]), ('cover.bolt_m12x30', 12, 15, 'D', [(-664.2, 536), (-664.2, 753)]), ('cover.hex_m24_75', 24, 44, 'F', [(-840, 6760), (-840, 6950), (-745, 6760), (-745, 6950), (782, 6640), (782, 6940)]), ('exhaust.hex_m20_50', 20, 24, 'D', [(1084, -584), (1084, 584), (1142, -584), (1142, 584)]), ('gallery.inner_post_bolt', 16, 22, 'D', [(-930, -468), (-930, -434)]), ('gallery.strut_foot_bolt', 16, 19, 'F', [(-793, 4865), (-793, 5017), (821, 4865), (821, 5017)]), ('gallery.wall_bolt_m20', 20, 21, 'F', [(-679, 6368), (-679, 6624), (-679, 6880), (-541, 6368), (-541, 6624), (-541, 6880)]), ('wiring.hex_m12_26', 12, 23, 'F', [(-797, 5212), (-797, 5512), (477, 5877), (477, 6027), (797, 5180), (797, 5246), (797, 5877), (797, 6027)]), ('wiring.hex_m6_18', 6, 12, 'F', [(800, 6496)])]
DRIVE = [('cover.bolt_m10x20', 10, 11, 'D', [(-1055, -266), (-1055, -234), (-1055, 314), (-1055, 346)]), ('cover.bolt_m10x20', 10, 13, 'D', [(-682.6, 578.5), (-682.6, 686.5)]), ('cover.bolt_m12x30', 12, 15, 'D', [(-664.2, 536), (-664.2, 753)]), ('cover.hex_m24_75', 24, 44, 'F', [(-782, 6640), (-782, 6940)]), ('exhaust.hex_m20_50', 20, 24, 'D', [(1084, -584), (1142, -584)]), ('exhaust.hex_m24_60', 24, 34, 'D', [(1112, 145), (1112, 305)]), ('gallery.inner_post_bolt', 16, 22, 'D', [(-930, -468), (-930, -434), (-898, 434), (-898, 468)]), ('gallery.strut_foot_bolt', 16, 19, 'F', [(-793, 4865), (-793, 5017), (821, 4865), (821, 5017)]), ('gallery.wall_bolt_m20', 20, 21, 'F', [(-679, 6368), (-679, 6624), (-679, 6880), (-541, 6368), (-541, 6624), (-541, 6880), (541, 6368), (541, 6624), (541, 6880), (679, 6368), (679, 6624), (679, 6880)]), ('wiring.hex_m12_26', 12, 23, 'F', [(-797, 5212), (-797, 5512), (477, 5877), (477, 6027), (797, 5180), (797, 5246), (797, 5877), (797, 6027)]), ('wiring.hex_m6_18', 6, 12, 'F', [(800, 6496)])]
BAY = [('cover.hex_m24_75', 24, 44, 'F', [(-397, 6640), (-397, 6940), (397, 6640), (397, 6940)]), ('exhaust.hex_m20_50', 20, 24, 'D', [(1084, -199), (1084, 199), (1142, -199), (1142, 199)]), ('gallery.inner_post_bolt', 16, 22, 'D', [(-930, -83), (-930, -49)]), ('gallery.strut_foot_bolt', 16, 19, 'F', [(452, 4865), (452, 5017)]), ('gallery.wall_bolt_m20', 20, 21, 'F', [(-269, 6368), (-269, 6624), (-131, 6368), (-131, 6624)])]
END_1 = [('cover.hex_m24_75', 24, 44, 'F', [(0.3, 6760), (0.3, 6950)]), ('gallery.strut_foot_bolt', 16, 19, 'F', [(-18.7, 4865), (-18.7, 5017)])]
END_14 = [('gallery.strut_foot_bolt', 16, 19, 'E', [(-46.7, 4865), (-46.7, 5017)])]
#END FOREIGN
# tapped holes of pipes and wiring: (owner's screw, bore, depth, way in, height of the seat, places). The build stops when one is not in full metal, see tapped()
W_ = [('wiring.hex_m12_50', 12.1, 25, 'F', -1142, [(-477, 5212), (-477, 5512), (477, 5180), (477, 5246)]), ('wiring.hex_m8_48', 8.1, 20, 'F', -1142, [(y, 5084.6) for y in (-344, -316, 86, 114, 406, 434)]), ('wiring.hex_m6_18', 6.1, 16, 'F', -XB, [(800, 6520)])]
TAP_1_13 = W_+[('pipes.stud_m12', 12.1, 24, 'D', ZT, [(-953.3, 532), (-953.3, 568)]), ('pipes.stud_m12', 12.1, 24, 'F', -XB, [(y, z) for y in (640, 704) for z in (6838, 6946)]+[(806, 6152), (806, 6248)])]
TAP_14 = W_+[('pipes.stud_m12', 12.1, 24, 'D', ZT, [(-953.3, 378), (-953.3, 414)]), ('pipes.stud_m12', 12.1, 24, 'F', -XB, [(y, z) for y in (422, 486) for z in (6838, 6946)])]
TAP_END = [('pipes.hex_m12', 12.1, 24, 'S', -151, [(x, z) for x in (-505, -95) for z in (5140, 5600)]), ('pipes.stud_m16', 16.1, 24, 'S', -151, [(x, z) for x in (-940, -800) for z in (5458, 5542)])]          # on bosses and a pad as high as the round of the tie rod
def tapped(b, L):
    """the holes of L; every one with 3 mm of metal round it and 5 mm behind its ground, or the build stops"""
    o = []
    for n, d, h, w, q, P in L:
        for a, c in P:
            at, to = {'F': ((q, a, c), (1, 0, 0)), 'D': ((a, c, q), (0, 0, -1)), 'S': ((a, q, c), (0, 1, 0)), 'E': ((q, a, c), (-1, 0, 0))}[w]; at, to = np.array(at, float), np.array(to, float); f = lambda d, L, back: cyl(d/cos(180/24), L, tuple(at-back*to), tuple(to), n=24)
            m = f(d+6, h+5, -.5); share = (m ^ b).volume()/m.volume()
            if share < .995: raise SystemExit(f'block: no full metal for {n} at {a}, {c}: {share:.2f}')
            if (f(d, 1, 1.5) ^ b).volume() > 1: raise SystemExit(f'block: {n} at {a}, {c} does not start at the face')
            o.append(f(d, h+5, 5))
    return o
def foreign(L):
    if os.environ.get('FOREIGN_OFF'): L = []
    o = []
    for _, d, h, w, P in L:
        for a, c in P: o.append(cyl(d+.3, h+(25.5 if w == 'S' else 6), *{'F': ((-XB-5, a, c), (1, 0, 0)), 'E': ((XB+5, a, c), (-1, 0, 0)), 'D': ((a, c, ZT+5), (0, 0, -1)), 'S': ((a, -FY-24, c), (0, 1, 0))}[w], n=12))
    return o
LV = (LUB[1]-140, LUB[1]+140)                           # its bolts
def block(end=0):
    """end: 1 at the free end, -1 at the driving end. There the last rail bracket stands 220 inside the plane, on a longer pad that takes the place of one core hole"""
    CORE_F = [q for q in CORE_F_ if not end or q[0] != 448*end]
    b = bx((-XB, -H, Z_COL1), (XB, H, ZT), 7)
    # ---- fuel face
    P = [pocket(-777, -485, 4850, 5480), pocket(-777, -485, 5520, 6100), pocket(485, 777, 4850, 5480), pocket(485, 777, 5520, 6100), pocket(-440, 440, 4850, 5010),
         pocket(-777, -500, 6140, 6530), pocket(370, 777, 6140, 6530), pocket(-576, -318, 6570, 6900), pocket(-285, 285, 6570, 6900), pocket(318, 576, 6570, 6900)]
    k = [boss(u, v, 236, -52) for u, v in CORE_F]+[boss(u, v, 78, 0) for u in (-235, 235) for v in LV]+[boss(u, v, 100, -20) for u, v in SENS+TT]+[boss(u, v, 236, -52) for u, v in CORE_L]+[boss(u, v, 48, 0) for u, v in GB]+[boss(*GLD, 90, 0), boss(*GDR, 124, 0)]+[pad(742, 900, 4700, 4912, 0, 20), pad(-900, -742, 4700, 4912, 0, 20)]+([pad(*sorted((end*412, end*900)), 6552, 7010, 0, 20)] if end else [])
    low = cut(M.extrude(rrect(1554, 2065, 40, (0, (4850+6915)/2)), 40).translate((0, 0, -26)), [pad(-478, 352, 5226, 6454, 0, 70, 26), pad(-900, -412 if end < 0 else -572, 6552, 7010, 0, 20, 26), pad(412 if end > 0 else 572, 900, 6552, 7010, 0, 20, 26), pad(742, 900, 4700, 4912, 0, 20, 26), pad(-900, -742, 4700, 4912, 0, 20, 26)]+[boss(u, v, 48, 0, 26) for u, v in GB]+[boss(*GLD, 90, 0, 26), boss(*GDR, 124, 0, 26)]+[boss(u, v, 78, 0, 26) for u in (-235, 235) for v in LV]+[boss(u, v, 100, -20) for u, v in SENS+TT])
    f = union(cut(union(P), k), low); b = b-tf(f, FUEL(0, 0))
    # ---- exhaust face: a broad boss round the scavenge opening, and the frame of the panel meets the receiver
    P = [pocket(a, c, d, e) for a, c in ((-777, -20), (20, 777)) for d, e in ((4850, 5680), (5720, 6510), (6550, 6900))]
    k = [boss(0, SCAVZ, 1120, 0)]+[boss(u, 6735, 236, -52) for u in (-440, 440)]
    low = cut(M.extrude(rrect(1554, 2065, 40, (0, (4850+6915)/2)), 40).translate((0, 0, -16)), [boss(0, SCAVZ, 1120, 0)])
    b = b-tf(union(cut(union(P), k), low), EXH(0, 0))
    # ---- spaces inside
    def room(x, y, z0, z1, r=95, fil=40):
        return hull(*[M.extrude(rrect(2*(x-q), 2*(y-q), r, n=6), .5).translate((0, 0, z)) for z, q in ((z0, fil), (z0+.3*fil, .3*fil), (z0+fil, 0), (z1-fil, 0), (z1-.3*fil, .3*fil), (z1-.5, fil))])
    tie = union([cyl(302, 2300, (x, y, 4760), n=48) for x in (-TIE_X, TIE_X) for y in (-H, H)])
    st = [(STUD_PCR*cos(STUD_A0+45*i), STUD_PCR*sin(STUD_A0+45*i)) for i in range(8)]
    sb = [lathe([(0, 6560), (60, 6560), (98, 6660), (98, ZT), (0, ZT)], 40).translate((x, y, 0)) for x, y in st]
    web = [bx((min(x*k, x*k+sgn*300), y-22, ZM1-5), (max(x*k, x*k+sgn*300), y+22, ZT0+5)) for x, y in st if abs(x) > 500 for sgn, k in ((1 if x > 0 else -1, .96),)]
    web += [bx((x-22, min(y*.95, y*1.2), ZM1-5), (x+22, max(y*.95, y*1.2), ZT0+5)) for x, y in st if abs(x) < 500]
    seat = lathe([(LINER_R['mid']+1.5, ZM1-2), (LINER_R['mid']+66, ZM1-2), (LINER_R['mid']+58, ZM1+34), (LINER_R['mid']+1.5, ZM1+34)])
    scav = cut(room(XI, YI, ZF1, ZM0), [tie, *[tf(M.extrude(rrect(d['ow']+80, min(d['oh']+80, 2*(ZM0-8-d['ov'])), 75, (d['u'], d['ov'])), 60).translate((0, 0, -190)), FUEL(0, 0)) for d in DOORS], tf(lathe([(0, -190), (505, -190), (520, -175), (530, -150), (530, -120), (0, -120)]).translate((0, SCAVZ, 0)), EXH(0, 0))])
    dry = cut(room(XI, YI, ZM1, ZT0), [tie, seat]+sb+web)
    below = cut((M.extrude(rrect(2060, 1150, 80), 200)+M.extrude(rrect(1500, 1420, 80), 200)).translate((0, 0, ZF-200)), [box(2100, 46, 80, (0, y, ZF-40)) for y in (-440, 440)]+[box(46, 1500, 80, (x, 0, ZF-40)) for x in (-640, 640)]+[tube(960, 780, 80, (0, 0, ZF-80)), box(200, 110, 80, (-980, 505, ZF-40))])
    below = cut(below+cyl(840, 120, (0, 0, ZF-120)), [tube(900, 2*GLAND_R-8, 140, (0, 0, 4812)), cylb((-380, GDR[1]+4), (-1130, GDR[1]), 104, 28), *[cyl(124, 250, (x, y, 4760), n=32) for x in (-XF, XF) for y in BOT_Y]])      # the deep bore of the gland and the way of its dirty oil
    T = [scav, dry, below, cyl(2*GLAND_R, 300, (0, 0, ZF-170), n=120), cylb((-300, GDR[1]+14), (-1190, GDR[1]), 50, 24), tf(cyl(61, 30, (*GDR, -26), n=24), FUEL(0, 0)), cyl(2*LINER_R['mid']+3, 200, (0, 0, ZM0-50), n=96), cyl(1200, 200, (0, 0, ZT0-50), n=96)]
    T += [cyl(2*106, 2300, (x, y, 4760), n=40) for x in (-TIE_X, TIE_X) for y in (-H, H)]+[cyl(101.5, 270, (x, y, 6775), n=48) for x, y in st]
    # ---- openings
    T += [*[tf(M.extrude(rrect(d['ow'], d['oh'], 60, (d['u'], d['ov'])), 220).translate((0, 0, -210)), FUEL(0, 0)) for d in DOORS], tf(cyl(840, 240, (0, SCAVZ, -200), n=80), EXH(0, 0))]
    T += [tf(cyl(150, 140, (u, v, -170), n=32), FUEL(0, 0)) for u, v in CORE_F+CORE_L]+[tf(cyl(150, 140, (u, 6735, -170), n=32), EXH(0, 0)) for u in (-440, 440)]
    T += [tf(cyl(30, 160, (u, v, -170), n=16), FUEL(0, 0)) for u, v in SENS]
    # ---- spot faces and bolt holes
    T += [cyl(23.9, 60, (373*cos(a), 373*sin(a), ZF1-58), n=20) for a in (22.5, 157.5, 202.5, 337.5)]+[cyl(24.1/cos(180/24), 100, (sx*x_, sy*640, 4760), n=24) for sx in (-1, 1) for sy in (-1, 1) for x_ in XC]
    T += [tf(cyl(37, 90, (sg*(-H-.5+abs(y)), z, -84), n=14), FUEL(0, 0)) for y, z in RBOLT if y > 0 for sg in (1, -1) if sg != -end]+[tf(cyl(37, 90, (end*620+y, z, -84), n=14), FUEL(0, 0)) for y, z in RBOLT if end]
    for x in (-XJ, XJ):
        T += [cyl(88, 160, (math.copysign(XF, x), y, 4850), n=24) for y in BOT_Y]+[cyl(43, 120, (math.copysign(XF, x), y, 4750), n=16) for y in BOT_Y]
        for sg in (-1, 1): T += [cyl(80, 50, (x, sg*(H-FY)-(50 if sg > 0 else 0), z), 'y', n=24) for z in JZ]+[cyl(36.02, 110, (x, sg*H-(75 if sg > 0 else 35), z), 'y', n=12) for z in JZ]
    T += [tf(cyl(17, 34, (480*cos(a), SCAVZ+480*sin(a), -194), n=10), EXH(0, 0)) for a in range(0, 360, 24)]
    dr = lambda F, d, L, P: [tf(cyl(d, L+4, (u, v, top-L), n=12), F) for u, v, top in P]                    # drilled holes: (u, v, face)
    T += [cyl(31, 70, (768*cos(45*i+q), 768*sin(45*i+q), 6956), n=14) for i in range(8) for q in (-9, 9)]+[cyl(43, 70, (x, y, ZT-64), n=18) for x in (-1096, 1096) for y in (-EYE_Y, EYE_Y)]
    T += dr(FUEL(0, 0), 23, 46, [(d['u']+x, d['v']+y, 0) for d, P_ in zip(DOORS, STUDS) for x, y in P_])+dr(FUEL(0, 0), 17, 36, [(DOORS[0]['u']+HX+50, DOORS[0]['v']+y+q, 0) for y in HY for q in (-80, 80)])+dr(FUEL(0, 0), 21, 40, [(u, v, 0) for u in (-235, 235) for v in LV]+[(u, v, 0) for u, v in GB+GP2+[(sg*610, z) for sg in (1, -1) for z in (6830, 6970)]])+dr(FUEL(0, 0), 17, 34, [(806, OZ+q, 0) for q in (-40, 40)])
    T += dr(FUEL(0, 0), 17, 30, [(u+96*cos(a), v+96*sin(a), -52) for u, v in CORE_F+CORE_L for a in range(0, 360, 45)])+dr(EXH(0, 0), 17, 30, [(u+96*cos(a), 6735+96*sin(a), -52) for u in (-440, 440) for a in range(0, 360, 45)])
    T += [tf(cyl(28, 200, (*GLD, -190), n=16), FUEL(0, 0)), cyl(28, 140, (SX_, 505, 4900), n=16), tf(cyl(47, 24, (*GLD, -20), n=20), FUEL(0, 0))]
    T += [cyl(49, 120, (DX, -250, ZF-20), n=20), cyl(56, 160, (1020, -250, 4894), 'x', n=20)]+[tf(cyl(30, 160, (u, v, -170), n=16), FUEL(0, 0)) for u, v in ((330, 6395), (405, 6235))]
    b = cut(b, T+foreign(FREE if end > 0 else DRIVE if end else MIDDLE)); return cut(b, tapped(b, (TAP_14 if end < 0 else TAP_1_13)+[('air.block_neck_stud', 28.4, 60, 'E', XB, [(480*cos(a), SCAVZ+480*sin(a)) for a in SCA])]))
OX, OZ, OD = -1236, 6490, 42                            # cylinder-oil main along the engine over the doors, a branch to every pump unit. A
DX = 925; SX_ = -936; EYE_Y = 500; SCAVZ = 5700; SCA = [360*(i+.5)/20 for i in range(20)]

# ================================================================ liner
LB, LL, LM, LC = LINER_R['bore'], LINER_R['low'], LINER_R['mid'], LINER_R['collar']; ZL0, ZL1 = LINER_Z; ZC = COLLAR_Z
LN, ZR = 644, (8288.3, 8538.3); ZJW = 8400            # neck of the liner and height of the water guide jacket round it: 1610 outside, 1290 inside, 250 high, one casting (RTA96C manual V.04, p. K-6)
GR_ = (8296, 8419, 8522); ZX = (ZL1-60, ZL1-58, 8484)      # its three O-rings; ends of the cooling bores
NB = 48                                                 # bored cooling holes in the collar. A
def zth(r): return ZX[1]+(ZX[2]-ZX[1])*(r-LB-44)/(LN+12-LB-44)
def liner():
    p0, p1 = PORTS['z']
    b = lathe([(LB+4, ZL0), (LB+38, ZL0), (LB+44, ZL0+6), (LB+44, ZL0+230), (LL-6, ZL0+330), (LL, ZL0+350), (LL, p1+60), (LL-6, p1+75), (LL-6, ZM0-30), (LM, ZM0-15),
               (LM, 6362), (LM-7, 6362), (LM-7, 6376), (LM, 6376), (LM, 6388), (LM-7, 6388), (LM-7, 6402), (LM, 6402), (LM, 6414), (LM-7, 6414), (LM-7, 6428), (LM, 6428),   # three ring grooves in the middle deck
               (LM, 6480), (LM-8, 6500), (LM-8, 7060), (LM, 7080), (LM, ZC-60), (LM+14, ZC-24), (LM+14, ZC), (LC-5, ZC), (LC, ZC+5), (LC, ZR[0]-5), (LC-5, ZR[0]-.3), (LN, ZR[0]-.3), *[q for z in GR_ for q in ((LN, z), (LN-5.5, z), (LN-5.5, z+8), (LN, z+8))], (LN, ZL1-3), (LN-3, ZL1), (LB+9, ZL1), (LB+9, ZL1-75), (LB, ZL1-75), (LB, ZL0+40)], 128)
    w = PORTS['w']; slot = plate([(-w/2, p0+14), (-w/2+14, p0), (w/2-14, p0), (w/2, p0+14), (w/2, p1-26), (w/2-9, p1-9), (w/2-26, p1), (-w/2+26, p1), (-w/2+9, p1-9), (-w/2, p1-26)], 260)
    slot = slot.transform(np.array([[0, 0, 1, -130], [1, 0, 0, 0], [0, 1, 0, 0]], float)).rotate((0, 0, 18)).translate((LB+50, 0, 0))
    T = [slot.rotate((0, 0, 360*i/32)) for i in range(32)]
    for i in range(NB):
        a = 360*(i+.5)/NB; T.append(union(cylb((LN+16, 8318), (LB+52, ZX[0]), 20), cylb((LB+44, ZX[1]), (LN+12, ZX[2]), 20.4, 16), cylb((LN-8.5, zth(LN-8.5)), (LN+12, ZX[2]), 30, 16)).rotate((0, 0, a)))
    for z, A in zip(QUILL_Z, QA):
        for a in A:
            T.append(cyl(18, 160, (LB-10, 0, z), 'x', n=12).rotate((0, 0, a))); T.append(cyl(48, 60, (LM-24, 0, z), 'x', n=16).rotate((0, 0, a)))
            T.append(hull(cyl(44, 1, (LB-1, 0, z), 'x', n=20), cyl(18, 1, (LB+9, 0, z), 'x', n=12)).rotate((0, 0, a)))      # room for the jets that leave the tip sideways
    return cut(b, T)
def cylb(a, b, d, n=12): v = (b[0]-a[0], 0, b[1]-a[1]); return cyl(d, math.hypot(v[0], v[2]), (a[0], 0, a[1]), v, n=n)
def cast_ring():
    """liner support ring: carries the collar, open windows show the liner"""
    z0, z1 = SUPPORT_Z; Ro = SUPPORT_R
    b = lathe([(604, z0+1), (Ro-2, z0+1), (Ro, z0+3), (Ro, z0+58), (Ro-3, z0+61), (Ro-14, z0+85), (Ro-16, z0+100), (Ro-16, z1-110), (Ro-8, z1-80), (Ro, z1-70), (Ro, z1-3), (Ro-3, z1-.5), (LM+18, z1-.5), (LM+18, z1-34), (LM+9, z1-60), (LM+9, z1-120), (662, z1-190), (668, z1-220), (668, z0+120), (655, z0+85), (604, z0+60)], 128)
    lug = [hull(cyl(76, 60, (762, 0, z0+1), n=24), box(20, 120, 60, (700, 0, z0+31))).rotate((0, 0, 45*i+q)) for i in range(8) for q in (-9, 9)]
    bs = [cyl(88, 74, (656, 0, z), 'x', n=28).rotate((0, 0, a)) for z, A in zip(QUILL_Z, QA) for a in A]
    ribs = [bx((640, -20, z0+70), (700, 20, z1-150)).rotate((0, 0, 22.5+45*i)) for i in range(8)]
    win = plate(rrect(270, 420, 75, (0, 7405), 8), 200).transform(np.array([[0, 0, 1, 600], [1, 0, 0, 0], [0, 1, 0, 0]], float))
    frame_ = plate(rrect(352, 502, 112, (0, 7405), 8), 74).transform(np.array([[0, 0, 1, 652], [1, 0, 0, 0], [0, 1, 0, 0]], float)) ^ cyl(2*Ro-2, 2000, (0, 0, 7000), n=128)
    b = union([b]+lug+bs+ribs+[frame_.rotate((0, 0, 45*i)) for i in range(8)])
    T = [win.rotate((0, 0, 45*i)) for i in range(8)]+[cyl(44, 160, (590, 0, z), 'x', n=20).rotate((0, 0, a)) for z, A in zip(QUILL_Z, QA) for a in A]
    T += [cyl(31, 80, (768, 0, z0-5), n=14).rotate((0, 0, 45*i+q)) for i in range(8) for q in (-9, 9)]+[cyl(61, 40, (768, 0, z0+56), n=24).rotate((0, 0, 45*i+q)) for i in range(8) for q in (-9, 9)]
    T += [cyl(26, 160, (590, 0, 8000), 'x', n=14).rotate((0, 0, a)) for a in (0, 90, 180, 270)]+[cyl(21, 60, (674, 0, 7820), 'x', n=12).rotate((0, 0, a)) for a in (0, 180)]+[cyl(147, 40, (STUD_PCR, 0, z0-5), n=36).rotate((0, 0, 22.5+45*i)) for i in range(8)]+[bx((580, -66, z1-126), (607, 66, z1+2))]      # way for the springs of the bandage
    return cut(b, T)

# ================================================================ hardware of one cylinder: kinds
ringf = lambda od, id, h, at=(0, 0, 0): tube(od, id, h, at)
def rpath(w, h, r, k):
    """k matrices evenly round a rounded rectangle (in the face plane), local +X pointing outward"""
    P = bend([(w/2, 0), (w/2, h/2), (-w/2, h/2), (-w/2, -h/2), (w/2, -h/2), (w/2, 0)] and [(w/2, 0, 0), (w/2, h/2, 0), (-w/2, h/2, 0), (-w/2, -h/2, 0), (w/2, -h/2, 0), (w/2, .01, 0)], r)
    D = np.diff(P, axis=0); l = np.linalg.norm(D, axis=1); L = np.r_[0, np.cumsum(l)]; o = []
    for q in k:
        z = q*L[-1]; j = min(len(D)-1, max(0, int(np.searchsorted(L, z)-1))); p = P[j]+D[j]/l[j]*(z-L[j]); o.append(mat(p, (0, 0, math.degrees(math.atan2(-D[j][0], D[j][1])))))
    return o
# ---- covers over the core holes
s.part('core_hole_gasket', ringf(224, 152, 2.5), 'gasket')
s.part('core_hole_cover', cut(union(lathe([(0, 0), (111, 0), (113, 2), (113, 13), (110, 16), (74, 16), (68, 22), (24, 22), (22, 30), (0, 30)]), *[box(48, 7, 7, (48, 0, 19)).rotate((0, 0, a)) for a in range(30, 390, 60)]), [cyl(18, 40, (96*cos(a), 96*sin(a), -5), n=12) for a in range(0, 360, 45)]), 'cast_paint')
def core_cover(T):
    s.put('core_hole_gasket', T=T); T = T@mat((0, 0, 2.6)); s.put('core_hole_cover', T=T); s.bolted(16, [T@mat((0, 0, 16))@q for q in ring(8, 96)], L=42)
# ---- inspection door under the piston
def door(k):
    d = DOORS[k]; w, h = d['w'], d['h']; o = rrect(w, h, 60, n=8); f = lambda q, r_, t, z: M.extrude(rrect(w-q, h-q, r_, n=8), t).translate((0, 0, z)); wy = 130
    b = [plate(o, 18, 3), M.extrude(rrect(w-110, h-110, 40, n=8)-rrect(w-140, h-140, 28, n=8), 14).translate((0, 0, 17)), hull(f(160, 40, 1, 17), f(200, 30, 1, 33))]
    b += [hull(box(w-130, 16, 1, (0, y, 33)), box(w-200, 11, 1, (0, y, 49))) for y in ((-265, -40, 265) if k == 0 else (-130, 130))]+[hull(box(16, h-130, 1, (x, 0, 33)), box(11, h-200, 1, (x, 0, 49))) for x in (-190, 190)]
    if k == 0: b += [cyl(250, 34, (0, wy, 16), n=48)]+[hull(cyl(46, 60, (HX+26, y-30, 37), 'y', n=20), box(30, 60, 22, (HX-22, y, 24))) for y in HY]
    T = [hull(f(200, 30, 1, -2), f(240, 24, 1, 14))-box(900, 14, 60, (0, -40, 0))-(cyl(250, 60, (0, wy, -10)) if k == 0 else M())]+[cyl(26, 40, (x, y, -10), n=14) for x, y in STUDS[k]]
    if k == 0: T += [cyl(156, 90, (0, wy, -10), n=40), cyl(186, 12, (0, wy, 39), n=40)]+[cyl(23, 70, (HX+26, y-35, 37), 'y', n=16) for y in HY]
    return cut(union(*b), T)
for k, n in enumerate(('lower', 'upper')):
    d = DOORS[k]; s.part(f'piston_underside_door_{n}', door(k), 'cast_paint'); s.part(f'door_gasket_{n}', cut(M.extrude(rrect(d['w']-10, d['h']-10, 55, n=8)-rrect(d['w']-100, d['h']-100, 30, n=8), 5), [cyl(27, 20, (x, y, -5), n=12) for x, y in STUDS[k]]), 'rubber')
s.part('door_window_glass', cyl(184, 11, c=1), 'glass')
s.part('door_window_gasket', ringf(185, 158, 2), 'rubber')
s.part('door_window_bezel', cut(lathe([(74, 0), (123, 0), (123, 8), (120, 11), (82, 11), (74, 5)], 48), [cyl(11, 30, (108*cos(a), 108*sin(a), -5), n=10) for a in range(0, 360, 45)]), 'brass')
s.part('door_handle', union(sweep([(-85, 0, 4), (-85, 0, 58), (85, 0, 58), (85, 0, 4)], 18, 26), box(34, 40, 8, (-85, 0, 4), 1), box(34, 40, 8, (85, 0, 4), 1)), 'galv')
s.part('door_stud', stud(24, 56, 42), 'zinc_bolt')
s.part('door_lever_nut', union(nut(24, 24), cut(sweep([(10, 0, 14), (62, 0, 26), (96, 0, 40)], 12, 30, n=8), cyl(30, 40, (0, 0, 0))), sphere(22, (98, 0, 41))), 'zinc_bolt')
s.part('door_hinge_bracket', cut(union(box(36, 194, 12, (-48, 0, 6), 1), *[hull(cyl(46, 22, (-26, y-11, 42.2), 'y', n=20), box(34, 22, 6, (-48, y, 6))) for y in (-43, 43)]), [cyl(23, 200, (-26, -100, 42.2), 'y', n=16)]+[cyl(18, 40, (-50, y, -5), n=12) for y in (-80, 80)]), 'cast_paint')
s.part('door_hinge_pin', union(cyl(21.5, 128, (0, 0, -64), c=2, n=16), cyl(30, 8, (0, 0, 63), c=2, n=16)), 'turned')
def the_door():
    for k, n in enumerate(('lower', 'upper')):
        d = DOORS[k]; F = FUEL(d['u'], d['v']); s.put(f'door_gasket_{n}', T=F@mat((0, 0, .3))); D = F@mat((0, 0, 5.6)); s.put(f'piston_underside_door_{n}', T=D)
        for u in ((-262, 262) if k == 0 else (-120, 120)): s.put('door_handle', T=D@mat((u, -150 if k == 0 else 0, 34.1), (0, 0, 90)))
        for i, (x, y) in enumerate(STUDS[k]): T = F@mat((x, y, 0)); s.put('door_stud', T=T); s.put('door_lever_nut', T=T@mat((0, 0, 24), (0, 0, (0 if x < 0 else 180) if k == 0 and (x, y) in ((-328, 80), (328, 100)) else (90 if y < 0 else -90) if abs(x) > 300 else (180 if x <= 0 else 0))))
        if k: continue
        W = D@mat((0, 130, 0)); s.put('door_window_gasket', T=W@mat((0, 0, 39.2))); s.put('door_window_glass', T=W@mat((0, 0, 41.4))); s.put('door_window_bezel', T=W@mat((0, 0, 52.8)))
        s.bolted(10, [W@mat((0, 0, 63.8))@q for q in ring(8, 108)], L=26, head='cap')
        for y in HY:
            T = F@mat((HX, y, 5.6), (0, 0, 180)); s.put('door_hinge_bracket', T=T@mat((0, 0, -5.2))); s.put('door_hinge_pin', T=T@mat((-26, 0, 37), (-90, 0, 0))); s.bolted(16, [T@mat((-50, q, 6.9)) for q in (-80, 80)], L=36)
# ---- liner
s.part('liner_o_ring', lathe([(579.5, 1), (586.6, 1), (587.4, 4), (587.4, 9), (586.6, 12), (579.5, 12)], 96), 'rubber')
s.part('antipolishing_ring', cut(lathe([(476, 1), (488.6, 1), (488.6, 74), (476, 74)], 128), [box(3, 1.6, 80, (476, 0, 38)).rotate((0, 0, 6*i)) for i in range(60)]), 'ground')
s.part('cooling_bore_throttle', cut(union(cyl(19.5, 16, (0, 0, -16), n=12), cyl(23, 2, n=20), M.extrude(hexagon(17), 7)), cyl(9, 40, (0, 0, -20), n=8)), 'brass')
JH = ZR; JF_PCD = fl(114)['pcd']
def guide_jacket():
    """one casting round the neck of the liner. Water comes in on the exhaust side into the lower channel, goes through the 48 bores of the liner, back into the upper channel and by four sleeves into the cover"""
    z0, z1 = ZR; b = [lathe([(LN+3, z0), (738, z0), (741, z0+3), (741, z1-3), (738, z1), (LN+3, z1), (LN+.6, z1-2), (LN+.6, z0+2)], 128)]
    for i in range(8):                                 # lugs between the cover studs
        w = 76 if i else 128; lo, hi = (z0, z1) if i % 2 == 0 else (z0+70, z1); b.append((hull(bx((700, -w, lo), (742, w, hi)), bx((742, -w+34, lo+(0 if i % 2 == 0 else 26)), (806, w-34, hi)))^cyl(1610, 900, (0, 0, 8000), n=128)).rotate((0, 0, 45*i)))
    b.append(cyl(222, 60, (701, 0, ZJW), 'x', n=48)); ch = lambda a, c: lathe([(600, a), (712, a), (718, a+6), (718, c-6), (712, c), (600, c)], 128)
    T = [bx((761, -129, z0-1), (840, 129, z1+1)), ch(8312, 8412), ch(8434, 8514), hull(cyl(105, 1, (762, 0, ZJW), 'x', n=32), bx((710, -62, 8318), (711, 62, 8406)))]+[tf(cyl(17, 34, (JF_PCD/2*cos(a), JF_PCD/2*sin(a), -28), n=10), aim((762, 0, ZJW), (1, 0, 0))) for a in np.arange(22.5, 360, 45)]
    T += [union(cyl(34, 60, (768, 0, z1-30), n=16), cyl(28, 60, (768, 0, z1-70), n=16), cyl(30, 72, (700, 0, z1-60), 'x', n=14), *[cyl(6.8, 18, (768+q, 0, z1-16), n=8) for q in (-26, 26)]).rotate((0, 0, a)) for a in (45, 135, 225, 315)]+[cyl(21, 40, (750 if a == 0 else 768, 0, z1-36), n=12).rotate((0, 0, a)) for a in (0, 90, 180, 270)]
    T += [hull(bx((748, -26, z0-1), (786, 26, z0)), bx((754, -20, z0+150), (780, 20, z0+151))).rotate((0, 0, a)) for a in (90, 180, 270)]      # cored from below
    return cut(union(*b), T)
s.part('water_guide_jacket', guide_jacket(), 'cast_paint'); s.part('guide_jacket_o_ring', lathe([(LN-5.2, 1), (LN+.1, 1), (LN+.6, 3), (LN+.6, 5), (LN+.1, 7), (LN-5.2, 7)], 96), 'rubber')
# ---- insulating bandage round the upper liner, 1183 across and 685 high, 15.4 kg (RTA96C manual V.04, p. K-6, item 7a); held by springs (X92DF manual, 7.1.2)
BZ = (7150, 7835)
s.part('insulating_bandage', cut(tube(2*(LM+4.7), 2*(LM+.2), BZ[1]-BZ[0], (0, 0, BZ[0]), n=128), bx((500, -13, 7000), (700, 13, 8000))), 'lagging', 'fibre mat under a steel sheet'); SPZ = (7200, 7340, 7480, 7620, 7785); s.part('bandage_sheet', cut(union(cut(tube(1183, 2*(LM+4.9), BZ[1]-BZ[0], (0, 0, BZ[0]), n=128), bx((500, -20, 7000), (700, 20, 8000))), *[bx((589, min(q*40, q*52), z-6), (592.4, max(q*40, q*52), z+6)) for z in SPZ for q in (1, -1)], *[cyl(5, 14.6, (589.4, q*46, z), 'x', n=14) for z in SPZ for q in (1, -1)]), []), 'stainless')      # pegs that point outwards
def spring(d=1.8, D=10, n=11, L=62):                  # each end is a hook round the back of its peg; the pull keeps it there, lifted straight outwards it is free
    t = np.linspace(0, n, n*8+1); hook = [(0, L/2-.6, D/2), (.6, L/2+2, D/2-.3), (3.6, L/2+7, .6)]+[(3.6*cos(a), 46+3.6*sin(a), 0) for a in range(0, 211, 15)]
    return union(sweep([(D/2*sin(360*q), -L/2+L*q/n, D/2*cos(360*q)) for q in t], d, 0, n=6), *[sweep([(x, k*y, z) for x, y, z in hook], d, 0, n=6) for k in (1, -1)])
s.part('bandage_spring', spring().transform(np.array([[0, 0, 1, 598], [0, 1, 0, 0], [-1, 0, 0, 0]], float)), 'stainless')      # across the slot, hooked over a peg on either edge
s.part('water_transfer_sleeve', tube(33, 24, 57, c=1), 'stainless'); s.part('transfer_sleeve_ring', tube(40, 33.2, 6, c=1), 'rubber')
s.part('transfer_sleeve_gland', cut(box(64, 40, 10, (0, 0, 5), 2)+cyl(48, 10, n=20), [cyl(41, 30, (0, 0, -5), n=20)]+[cyl(9, 30, (x, 0, -5), n=10) for x in (-26, 26)]), 'steel')
def the_liner():
    for z in (6363, 6389, 6415): s.put('liner_o_ring', at=(0, 0, z-1+.5))
    s.put('antipolishing_ring', at=(0, 0, ZL1-75))
    v = np.array([LN+12-LB-44, 0, ZX[2]-ZX[1]], float); v /= np.linalg.norm(v)
    for i in range(NB):
        a = 360*(i+.5)/NB
        with s.frame(rot=(0, 0, a)): s.put('cooling_bore_throttle', at=(LN-8.2, 0, zth(LN-8.2)), to=v)
    s.put('water_guide_jacket'); s.many('guide_jacket_o_ring', [mat((0, 0, z)) for z in GR_]); s.put('insulating_bandage'); s.put('bandage_sheet')
    for z in SPZ: s.put('bandage_spring', at=(0, 0, z))
    for a in (45, 135, 225, 315):
        with s.frame(rot=(0, 0, a)):
            s.put('water_transfer_sleeve', at=(768, 0, ZL1-55.4)); s.put('transfer_sleeve_ring', at=(768, 0, JH[1]+3)); s.put('transfer_sleeve_gland', at=(768, 0, JH[1]+.3)); s.bolted(8, [mat((768+x, 0, JH[1]+10.4)) for x in (-26, 26)], L=22, head='cap')
# ---- support ring: hold-down bolts, window covers, lifting eyes
s.part('support_ring_window_cover', cut(plate(rrect(334, 484, 104, n=8), 200).translate((0, 0, 620)).transform(np.array([[0, 0, 1, 0], [1, 0, 0, 0], [0, 1, 0, 0]], float)) ^ tube(2*SUPPORT_R+10, 2*SUPPORT_R-.6, 800, (0, 0, -400), n=128), []), 'cast_paint')
s.part('window_cover_handle', sweep([(0, -60, 0), (34, -60, 0), (34, 60, 0), (0, 60, 0)], 12, 16, n=8), 'galv')
def the_ring():
    s.bolted(30, [mat((768*cos(45*i+q), 768*sin(45*i+q), ZT+56)) for i in range(8) for q in (-9, 9)], L=110)
    for a in (45, 135, 225, 315):
        with s.frame(rot=(0, 0, a), at=(0, 0, 7405)):
            s.put('support_ring_window_cover'); s.put('window_cover_handle', at=(732.6, 0, 60))
            s.bolted(10, [aim((735*math.cos(math.asin(y/735)), y, z), (735*math.cos(math.asin(y/735)), y, 0)) for y, z in ((-155, 0), (155, 0), (-120, 200), (120, 200), (-120, -200), (120, -200))], L=16)
# ---- lubricating quills
s.part('lubricating_quill', union(cut(cyl(17, 112, (481.5, 0, 0), 'x', n=16), [aimed(cyl(1.6, 16, n=6), (489, 0, 0), (-math.cos(math.radians(q)), math.sin(math.radians(q)), .18)) for q in (-62, -31, 0, 31, 62)]+[cyl(6, 200, (488, 0, 0), 'x', n=8)]), cyl(38, 144, (590, 0, 0), 'x', n=20, c=2), cyl(43, 10, (700, 0, 0), 'x', n=20)), 'steel')
s.part('quill_o_ring', tube(43.5, 38, 6, (612, 0, 0), 'x', c=1.5), 'rubber')
s.part('quill_flange', cut(hull(cyl(56, 13, (730.6, 0, 0), 'x', n=24), cyl(24, 13, (730.6, 0, 38), 'x', n=14), cyl(24, 13, (730.6, 0, -38), 'x', n=14)), [cyl(39, 40, (720, 0, 0), 'x', n=20)]+[cyl(11, 40, (720, 0, z), 'x', n=10) for z in (-38, 38)]), 'forged')
s.part('quill_nonreturn_body', union(M.extrude(hexagon(40), 14).transform(aim((744, 0, 0), (1, 0, 0))[:3, :]), cyl(36, 58, (757, 0, 0), 'x', n=20, c=2), cyl(27, 26, (795, 0, -26), n=16), cyl(24, 6, (810.5, 0, 0), 'x', n=14)), 'stainless')
s.part('quill_union_nut', union(M.extrude(hexagon(24), 17), cyl(17, 24, n=12)).translate((795, 0, -50))-cyl(9.4, 60, (795, 0, -60), n=12)+cyl(9.4, 9, (795, 0, -35), n=12), 'brass')
def the_quills():
    for z, A in zip(QUILL_Z, QA):
        for a in A:
            with s.frame(at=(0, 0, z), rot=(0, 0, a)):
                for n in ('lubricating_quill', 'quill_o_ring', 'quill_flange', 'quill_nonreturn_body', 'quill_union_nut'): s.put(n)
                s.bolted(10, [aim((743.8, 0, q), (1, 0, 0)) for q in (-38, 38)], L=30, head='cap')

# ---- bolts of the casting
s.part('fitted_joint_bolt', hexbolt(36, 2*FY+44, w=False), 'black_bolt'); s.part('fitted_joint_nut', union(washer(36), nut(36).translate((0, 0, 5.7))), 'black_bolt'); s.part('joint_bolt_washer', washer(36), 'black_bolt')
s.part('block_foot_bolt', hexbolt(42, 158), 'black_bolt'); s.part('block_foot_nut', union(washer(42), nut(42).translate((0, 0, 6.6))), 'black_bolt')
s.part('crankcase_top_strip', cut(bx((1014, -588, 4729), (1110, 588, 4769.4), 3), [cyl(43, 80, (XF, y, 4710), n=16) for y in BOT_Y]), 'paint_grey')
def joint_bolts(sg=1):
    """fitted bolts through the flanges at this end; sg=1 the propeller side"""
    for x in (-XJ, XJ):
        for z in JZ:
            y = sg*(H+.5)-FY-.5; s.put('joint_bolt_washer', at=(x, y-.1, z), to=(0, -1, 0)); s.put('fitted_joint_bolt', at=(x, y-6, z), to=(0, -1, 0)); s.put('fitted_joint_nut', at=(x, y+2*FY+1.1, z), to=(0, 1, 0))
FRAME_BOLTS_ITS_OWN = os.path.exists(OUT+'/frame.npz') and 'column_top_bolt' in str(np.load(OUT+'/frame.npz')['meta'])          # until frame hands them over
if not FRAME_BOLTS_ITS_OWN: s.part('column_joint_bolt', hexbolt(24, 90), 'black_bolt')      # from under the columns' top flange (Z 4720) 40 deep into the block
def joints(i):
    """every joint with a neighbour, declared (JOINTS.md)"""
    P = s.port; r = STUD_PCR
    P('stuffing_box_seat', (0, 0, ZF1), (0, 0, 1), 'piston', 2*GLAND_R, 'flange face on top of the floor, bore 682, deep to Z 4812, 4 holes M24, 58 deep, on radius 373 at 22.5, 157.5, 202.5 and 337.5 deg'); P('liner_joint_face', (0, 0, ZL1), (0, 0, 1), 'cover', 1282, 'flat ground ring, radius 489 to 641')
    for k in range(8): a = STUD_A0+45*k; P(f'cover_stud_hole_{k+1}', (r*cos(a), r*sin(a), ZT), (0, 0, 1), 'cover', STUD_D, 'blind, bottom at Z 6775')
    for k in range(4): a = 45+90*k; P(f'water_transfer_{k+1}', (768*cos(a), 768*sin(a), ZL1+2), (0, 0, 1), 'cover', 33, 'sleeve 33/24 from the water guide jacket up to the cover')
    P('scavenge_opening', (XB, 0, SCAVZ), (1, 0, 0), 'air', 840, '20 x M30 on radius 480 from 9 deg, holes 40 deep')
    P('jacket_water_inlet', (1330, 0, 7400), (0, 0, -1), 'pipes', 114, f"loose face of the riser: flange {JF['od']}, {JF['n']} x M{JF['d']} on pcd {JF['pcd']}")
    P('dirty_oil_drain', (-XB, 505, 4900), (-1, 0, 0), 'pipes', 34, 'boss 90, socket bore 47, 20 deep: dirty oil from the floor under the piston ')
    P('gland_drain', (-XB, 0, GDR[1]), (-1, 0, 0), 'pipes', 48, 'boss 124, socket bore 61, 26 deep: dirty oil and leaking air from the space round the gland box; to the main gland_drain'); P('scavenge_drain', (1273, -250, 4894), (1, 0, 0), 'pipes', 48, 'cock and tail end on the flank of scavenge_drain_main')
    for k, (u, v) in enumerate(SENS): P(f'sensor_boss_{k+1}', (-XB+20, -u, v), (-1, 0, 0), 'wiring', 30, 'boss 100, bore 30 into the scavenge space')
    for k, u in enumerate((-70, 40)): P(f'lubricator_solenoid_{k+1}', (-XB-12.5-96, -u, 6642-51.4), (0, 0, -1), 'wiring', 14, 'cable leaves the plug downwards')
    P('sensor_terminal_box', (-1162.3, 349, 6536), (0, 0, 1), 'wiring', 14, 'free gland; both liner temperature sensors are wired into this box')
    P('servo_oil_to_lubricator', (-1660, 270, 7710), (0, 0, 1), 'fuel', 14, 'union against the underside of the servo-oil rail')
    if i == 0: P('cylinder_oil_supply', (OX, -H-.5, OZ), (0, -1, 0), 'pipes', OD, 'free end of the cylinder-oil main. The pump units fill X -1168..-1320, Z 6460..6900 at local y -390..320; the two doors under them (local y -255..455, Z 5250..6430) must stay clear, 500 deep')
    P('extinguishing_inlet', (-1232.2, -405, 6106.6), (0, 0, -1), 'pipes', 27, 'lower end of the ball valve at the nozzle in the piston underside; branch of the extinguishing main')
def plane_joints():
    for k, y in enumerate(PLANES):
        c = min(k+1, 14) if k < 7 else min(max(k, 7), 14)
        with s.frame(at=(0, y, 0), cyl=c):
            s.port('platform_4990_bracket_pad', (-XB, 0, 4840), (-1, 0, 0), 'gallery', 0, 'pad Z 4770..4912, two M20 at y +-69, Z 4870, 40 deep; no bolt on the joint at Z 4770')
            q = -230 if k == 15 else 230; s.port('platform_7100_bracket_pad', (-XB, q, 6336 if k in (0, 15) else 6592), (-1, 0, 0), 'gallery', 0, 'M20 at y +-69, Z 6848, 6592, 6336, 40 deep; at the two ends only the lower pair, the rail bracket stands above')
            if not FRAME_BOLTS_ITS_OWN:
                for sx in (-1, 1):
                    for j in range(4):
                        for sy in (-1, 1): s.put('column_joint_bolt', at=(sx*XC[j], sy*200, 4719.8), rot=(180, 0, 13*j)) if (k, sy) not in ((0, -1), (15, 1)) else None
def casting_hardware(i):
    for r in (0, 180): s.put('crankcase_top_strip', rot=(0, 0, r))
    for x in (-XF, XF):
        for y in BOT_Y: s.put('block_foot_bolt', at=(x, y, 4850.2)); s.put('block_foot_nut', at=(x, y, 4728.8), rot=(180, 0, 0))
    for u, v in CORE_F_+CORE_L:
        if not (u == 448 and v > 6000 and i == 0 or u == -448 and v > 6000 and i == N-1): core_cover(FUEL(u, v, -51.9))
    for u in (-440, 440): core_cover(EXH(u, 6735, -51.9))
# ================================================================ cylinder lubrication on the fuel side: a pump unit per cylinder with 8 outlets, one copper pipe to every quill. A
def lettering(t, h, d, bold=True):
    """raised or cut letters, h high, centred, from Z=0 up to d"""
    from matplotlib.textpath import TextPath; from matplotlib.font_manager import FontProperties
    P = [np.asarray(q)[:-1] for q in TextPath((0, 0), t, size=h*1.37, prop=FontProperties(family='DejaVu Sans', weight='bold' if bold else 'normal')).to_polygons() if len(q) > 3]; g = np.sign(_ar(max(P, key=lambda q: abs(_ar(q)))))
    f = lambda q: CS([np.array(q if _ar(q) > 0 else q[::-1], float)]); c = CS.batch_boolean([f(q) for q in P if _ar(q)*g > 0], m3.OpType.Add)
    for q in P:
        if _ar(q)*g < 0: c = c-f(q)
    a = c.bounds(); return M.extrude(reads(c.translate((-(a[0]+a[2])/2, -(a[1]+a[3])/2))), d)
def _ar(p): x, y = np.asarray(p, float).T; return .5*np.sum(x*np.roll(y, -1)-np.roll(x, -1)*y)
RUN_R, RUN_Z, YK = (868, 882), [7125, 7141], (15, 45, 75, 105); XROW = (1205,)
def run_at(a, k):
    r = RUN_R[k]; c, q = cos(a), sin(a); return (r if abs(r*q) <= 806+14*k else (806+14*k)/abs(q))
ZU = LUB[1]+136                                               # top of the pump block
def oil_pipes():
    """8 different pipes; the farthest quills take the outer, the nearest the inner way round"""
    P = []
    for side in (1, -1):
        A = [(a if side > 0 else a-360, QUILL_Z[0]) for a in QA[0] if (a < 180) == (side > 0)]; A.sort(key=lambda q: abs(q[0]))
        for j, (a, zq) in enumerate(A):
            k = 1 if j < 2 else 0; l = j % 2; z = RUN_Z[l]; c = 2*k+l; row = 0; y = side*YK[c]; b = a
            p = [(795*cos(a), 795*sin(a), zq-46), (795*cos(a), 795*sin(a), z)]; e = 180-math.degrees(math.asin(YK[c]/RUN_R[k])); t = abs(b)+7
            while t < e-3: r = run_at(t, k); p.append((r*cos(t), side*r*sin(t), z)); t += 7
            r = RUN_R[k]; p += [(r*cos(e), y, z), (-XROW[row], y, z), (-XROW[row], y, ZU+18)]; P.append((np.array(p, float), side, y, row))
    return P
OILP = oil_pipes()
for n, (p, side, y, row) in enumerate(OILP): s.part(f'quill_oil_pipe_{n+1}', sweep(p, 9, 24, 6, n=8), 'copper')
s.part('oil_outlet_union', cut(union(M.extrude(hexagon(20), 12), cyl(15, 20, n=12), M.extrude(hexagon(17), 11).translate((0, 0, 14)), cyl(12, 30, n=12)), cyl(9.6, 40, (0, 0, 16), n=10), cyl(6, 60, (0, 0, -9), n=10)), 'brass')
s.part('lubricator_mounting_plate', cut(plate(rrect(560, 372, 20), 12, 2), [cyl(22, 30, (x, y, -5), n=14) for x in (-235, 235) for y in (-140, 140)]+[cyl(10.1/cos(180/24), 30, (x, y, -5), n=24) for x, y in ((-146, 51), (146, 51), (-134, -38), (134, -38), (-134, -98), (134, -98))]), 'steel')
def pumpblock():
    b = box(262, 122, 86, (0, 0, 43), 4)+box(318, 60, 40, (0, -20, 20), 3); T = [cyl(26, 6, (-YK[3]+30*i, 0, 81), n=16).translate((0, y, 0)) for i in range(8) for y in ()]
    T = [cyl(14, 40, (sg*y, 30, 0), 'y', n=10).translate((0, 0, x-1168-12.4)) for y in YK for x in XROW for sg in (-1, 1)]+[cyl(11, 60, (x, -20, -5), n=10) for x in (-146, 146)]
    return cut(b, T)
s.part('lubricator_pump_block', pumpblock(), 'steel')
s.part('pump_plunger_plug', union(M.extrude(hexagon(22), 11), cyl(27, 3, n=16)), 'zinc_bolt')
s.part('pump_stroke_sensor', union(cyl(19, 24, n=14), M.extrude(hexagon(19), 7), cyl(13, 38, n=12), cyl(6, 46, n=8)), 'plastic_black')
s.part('lubricator_servo_block', cut(box(300, 88, 50, (0, 0, 25), 4), [cyl(18, 320, (-160, 0, 25), 'x', n=12)]+[cyl(11, 90, (x, y, -5), n=10) for x in (-134, 134) for y in (-30, 30)]), 'cast_paint')
s.part('servo_block_end_plug', union(M.extrude(hexagon(27), 12), cyl(32, 3, n=16)), 'zinc_bolt')
s.part('lubricator_solenoid', union(box(44, 40, 10, (0, 0, 5), 2), cyl(38, 46, (0, 0, 9), n=24, c=3), cyl(20, 7, (0, 0, 55), n=16)), 'plastic_black'); s.part('solenoid_valve_foot', cut(box(52, 48, 18, (0, 0, 9), 3), [cyl(6, 40, (x, y, -3), n=8) for x in (-20, 20) for y in (-18, 18)]), 'steel')
s.part('solenoid_cable_plug', union(box(30, 28, 30, (0, 0, 15), 3), cyl(14, 14, (0, -26, 14), 'y', n=12)), 'cable_grey')
s.part('oil_accumulator', union(cyl(74, 4, (0, 0, 24), n=28), lathe([(0, 22), (30, 22), (37, 34), (37, 150), (31, 170), (14, 182), (14, 196), (0, 196)], 28), M.extrude(hexagon(36), 14).translate((0, 0, 8)), cyl(22, 12, n=16)), 'paint_red')
s.part('accumulator_charge_cap', union(cyl(22, 18, c=2, n=14), M.extrude(hexagon(17), 5).translate((0, 0, 17))), 'brass'); s.part('accumulator_strap', cut(union(tube(82, 75, 22, n=28), bx((40.4, -38, 0), (49.4, 63, 22), 1)), cyl(75, 60, (0, 0, -9), n=28)), 'galv')
s.part('oil_filter_head', cut(box(78, 60, 46, (0, 0, 0), 5)+cyl(30, 100, (-50, 0, 0), 'x', n=16), cyl(14, 120, (-60, 0, 0), 'x', n=10)), 'cast_paint'); s.part('oil_filter_bowl', lathe([(0, -112), (10, -112), (12, -104), (24, -96), (27, -84), (27, -23.2), (23, -23.2), (23, -83), (20, -92), (9, -100), (0, -100)], 24), 'glass'); s.part('oil_filter_element', lathe([(0, -84)]+[(19 if i % 2 else 15, -84+3*i) for i in range(20)]+[(0, -23.6)], 16), 'copper'); s.part('oil_filter_ring', M.extrude(hexagon(66), 12).translate((0, 0, -35.4))-cyl(54.6, 40, (0, 0, -50), n=24), 'steel')
def ball_valve(open_):                                # open: bored through; shut: bored from both ends up to the ball
    b = union(cyl(34, 34, (-17, 0, 0), 'x', n=16), M.extrude(hexagon(30), 14).transform(aim((-29, 0, 0), (1, 0, 0))[:3, :]), M.extrude(hexagon(30), 14).transform(aim((15, 0, 0), (1, 0, 0))[:3, :]), cyl(14, 26, n=12))
    return cut(b, [cyl(12, 80, (-40, 0, 0), 'x', n=14)] if open_ else [cyl(12, 31, (-40, 0, 0), 'x', n=14), cyl(12, 31, (9, 0, 0), 'x', n=14)])
s.part('small_ball_valve', ball_valve(0), 'brass', 'shut'); s.part('small_ball_valve_open', ball_valve(1), 'brass', 'open')
s.part('ball_valve_lever', union(box(92, 13, 3.5, (36, 0, 28.6), 1), cyl(18, 5, (0, 0, 26.2), n=14), cyl(9, 8, (0, 0, 28), n=8)), 'plastic_red')
def ubolt(d): r = d/2+4.2; return union(sweep([(44, 0, r), (0, 0, r)]+[(-r*sin(a), 0, r*cos(a)) for a in range(15, 180, 15)]+[(0, 0, -r), (44, 0, -r)], 7, 0, n=8), *[M.extrude(hexagon(14), 6).transform(aim((x, 0, sg*r), (1, 0, 0))[:3, :]) for sg in (-1, 1) for x in (19.8, 34.2)])
def oilmain(L): return tube(OD, OD-8, L-2.4, (0, 1.2, 0), 'y', n=20)
s.part('cylinder_oil_main', oilmain(PITCH)-cyl(11, 60, (-1236-OX, -378+H+.5, 0), n=14), 'steel'); s.part('cylinder_oil_main_bay_length', oilmain(GAP), 'steel')
s.part('oil_main_union', union(*[tube(OD+9, OD+.4, 26, (0, y, 0), 'y', n=20) for y in (-34, 8)], cut(M.extrude(hexagon(66), 22), cyl(OD+3, 60, (0, 0, -5), n=20)).transform(aim((0, -11, 0), (0, 1, 0))[:3, :]), tube(OD+6, OD+.4, 60, (0, -30, 0), 'y', n=20)), 'steel')
s.part('oil_main_u_bolt', ubolt(OD), 'galv'); s.part('oil_main_end_plug', union(cyl(OD, 31.6, (0, 2.6, 0), 'y', n=32), M.extrude(hexagon(50), 18).transform(aim((0, 34.2, 0), (0, 1, 0))[:3, :])), 'steel')      # closes the main at the driving end; comes out to flush it
s.part('oil_main_bracket', cut(union(box(10, 56, 114, (-1173.5, 0, OZ), 2), xz([(-1178, OZ-28), (-1178, OZ+28), (OX+46, OZ+14), (OX+34, OZ+14), (OX+34, OZ-14), (OX+46, OZ-14)], 17, 27, 1), box(8, 50, 76, (OX+30, 26, OZ), 1)), [cyl(18, 40, (-1190, 0, OZ+q), 'x', n=12) for q in (-40, 40)]+[cyl(8, 40, (OX+10, 26, OZ+q*(OD/2+4.2)), 'x', n=10) for q in (-1, 1)]), 'galv')
def headers():
    s.put('cylinder_oil_main', at=(OX, -H-.5, OZ)); s.put('oil_main_union', at=(OX, H+.5, OZ)); (s.put('oil_main_end_plug', at=(OX, H+.5, OZ)) if s.cylno == N else None); s.put('oil_main_bracket', at=(0, -806, 0)); s.put('oil_main_u_bolt', at=(OX, -780, OZ)); s.bolted(16, [aim((-1178.8, -806, z), (-1, 0, 0)) for z in (OZ-40, OZ+40)], L=40)
def the_comb():
    """clamp blocks that hold the 8 pipes against the block"""
    for z in (6958,):
        for n in ('pipe_comb_base', 'pipe_comb_cap'): s.put(n, at=(-1168.3, 0, z))
        s.bolted(10, [aim((-1223.8, y, z), (-1, 0, 0)) for y in (-125, 0, 125)], L=75, head='hex')
g_ = [cyl(9.6, 60, (-XROW[r]+1168, sg*y, -30), n=10) for r in (0,) for y in YK for sg in (-1, 1)]+[cyl(11, 200, (20, y, 0), (-1, 0, 0), n=10) for y in (-125, 0, 125)]
for n, a, b in (('base', -.5, -36.8), ('cap', -37.2, -51)): s.part('pipe_comb_'+n, cut(bx((b, -140, -13), (a, 140, 13), 2), g_), 'plastic_black' if n != 'cap' else 'galv')
def deck_post(sg):
    zs = [(r-RUN_R[0]+868, z) for r in RUN_R for z in RUN_Z]; p = plate(rrect(56, 136, 6, (879, 68)), 6, .8).transform(np.array([[1, 0, 0, 0], [0, 0, -1, 3], [0, 1, 0, 0]], float))
    p = p+bx((852, -3, 0), (906, 44, 7), 1); return p
POSTS = (32, 62, 118, 146, -32, -62, -118, -146)
for k, a in enumerate(POSTS): U = mat((0, 0, ZT+.3), (0, 0, a)); s.part(f'oil_pipe_deck_post_{k+1}', cut(deck_post(1), [sweep(p, 9.7, 24, n=8).transform(np.linalg.inv(U)[:3]) for p, *_ in OILP]), 'galv')
s.part('quill_pipe_clip', union(cyl(12, 74, (714.6, 0, 0), 'x', n=10), tube(17, 9.4, 14, (795, 0, -7), n=12), M.extrude(hexagon(17), 6).transform(aim((715, 0, 0), (1, 0, 0))[:3, :])), 'galv')
s.part('oil_supply_branch', union(sweep([(-1236, -378, 6511.4), (-1236, -378, 6774), (-1236, -330, 6774), (-1236, -330, 6719.4)], 16, 22, 11, n=10), tube(34, 15, 14, (-1236, -378, 6511.4), n=14)), 'steel')
s.part('oil_supply_elbow', sweep([(-1236, -330, 6660.6), (-1236, -330, 6630), (-1236, -290, 6630)], 16, 20, 11, n=10), 'steel')
s.part('pump_feed_pipe', sweep([(-1236, -189, 6630), (-1236, -172, 6630), (-1236, -172, 6765), (-1226, -160, 6765)], 14, 14, n=10), 'copper')
s.part('servo_oil_feed', sweep([(-1205.5, 168, 6642), (-1205.5, 285, 6642), (-1217, 285, 6893), (-1217, 285, 6985), (-1475, 330, 6985), (-1475, 330, 7200), (-1660, 270, 7260), (-1660, 270, 7693)], 14, 40, n=10), 'stainless')
s.part('servo_feed_union', cut(union(M.extrude(hexagon(24), 14), cyl(20, 22, n=14)), cyl(14.6, 16, (0, 0, -4), n=12)), 'steel'); s.part('servo_feed_clip', cut(union(box(24, 60, 4, (0, 0, 2), 1), box(24, 26, 60, (0, 0, 30), 2)), [cyl(14.4, 60, (0, -30, 48.7), 'y', n=12)]+[cyl(9, 20, (0, y, -5), n=10) for y in (-22, 22)]), 'galv')
def lubricator(i):
    F = FUEL(0, 0); u0, v0 = LUB; s.put('lubricator_mounting_plate', T=FUEL(0, v0, .3)); s.bolted(20, [FUEL(x, v0+y, 12.4) for x in (-235, 235) for y in (-140, 140)], L=48)
    B = FUEL(0, 6781, 12.5); s.put('lubricator_pump_block', T=B); s.bolted(10, [B@mat((x, -20, 40)) for x in (-146, 146)], L=52, head='cap')
    for q in range(8):
        s.put('pump_plunger_plug', T=B@mat((-105+30*q, 22, 86.2))); s.put('pump_plunger_plug' if q % 2 else 'pump_stroke_sensor', T=B@mat((-105+30*q, -24, 86.2)))
    for p, side, y, row in OILP: s.put('oil_outlet_union', at=(-XROW[row], y, ZU-3.7))
    S = FUEL(0, 6642, 12.5); s.put('lubricator_servo_block', T=S); s.bolted(10, [S@mat((x, y, 50)) for x in (-134, 134) for y in (-30, 30)], L=62, head='cap')
    for sg in (1,): s.put('servo_block_end_plug', T=S@mat((sg*150.3, 0, 25), (0, 90*sg, 0)))
    for u in (-70, 40): s.put('solenoid_valve_foot', T=S@mat((u, 8, 50.3))); s.put('lubricator_solenoid', T=S@mat((u, 8, 68.6))); s.put('solenoid_cable_plug', T=S@mat((u, -25.4, 82)))
    A = FUEL(-215, 6680, 62); s.put('oil_accumulator', T=A@mat((0, -20, 0), (-90, 0, 0))); s.put('accumulator_charge_cap', T=A@mat((0, 176.4, 0), (-90, 0, 0)))
    for v in (30, 98): U = A@mat((0, v+22, 0), (-90, 0, 0))@mat(rot=(0, 0, 90)); s.put('accumulator_strap', T=U); s.bolted(8, [U@aim((40.4, 52, 11), (-1, 0, 0))], L=18)
    s.put('oil_supply_branch'); T = mat((-1236, -330, 6690), (0, 90, 0)); s.put('small_ball_valve_open', T=T@mat(rot=(180, 0, 0))); s.put('ball_valve_lever', T=T@mat(rot=(180, 0, 0)))
    s.put('oil_supply_elbow'); T = mat((-1236, -240, 6630), (0, 0, 90)); [s.put(n, T=T) for n in ('oil_filter_head', 'oil_filter_bowl', 'oil_filter_element', 'oil_filter_ring')]; s.put('pump_feed_pipe'); s.put('servo_oil_feed'); s.put('servo_feed_union', at=(-1660, 270, 7686.6)); s.put('servo_feed_union', at=(-1205.5, 172.4, 6642), to=(0, -1, 0))
    s.put('servo_feed_clip', T=aim((-1168.3, 285, 6930), (-1, 0, 0))); s.bolted(8, [aim((-1172.5, 285+y, 6930), (-1, 0, 0)) for y in (-22, 22)], L=24)
    s.label((-1168-12.7, -184, 6858), (-1, 0, 0), 56, 30)
    for n, (p, side, y, row) in enumerate(OILP): s.put(f'quill_oil_pipe_{n+1}')
    the_comb(); headers()
    for k, a in enumerate(POSTS): s.put(f'oil_pipe_deck_post_{k+1}', at=(0, 0, ZT+.3), rot=(0, 0, a)); s.bolted(10, [mat((0, 0, 0), (0, 0, a))@mat((879, 28, ZT+7.4))], L=28)
    for z, A_ in zip(QUILL_Z, QA):
        for a in A_: s.put('quill_pipe_clip', at=(0, 0, 7690), rot=(0, 0, a))

# ================================================================ the rest on one cylinder
def torus(d, w, at, axis): return M.revolve(CS.circle(w/2, 10).translate((d/2, 0)), 28).transform(aim(at, axis)[:3, :])
s.part('deck_lifting_eye', union(cyl(84, 16, c=2, n=28), cyl(48, 28, n=20), torus(72, 26, (0, 0, 66), (0, 1, 0)), cyl(42, 60, (0, 0, -60), n=16)), 'forged')
s.part('ring_lifting_eye', union(cyl(40, 9, c=1, n=20), torus(32, 12, (0, 0, 28), (0, 1, 0)), cyl(20, 40, (0, 0, -40), n=12)), 'galv')
s.part('scavenge_opening_bellmouth', cut(lathe([(424, 0), (497, 0), (497, 10), (463, 10), (460, 18), (446, 34), (432, 60), (423, 100), (416, 100), (416, 0)][::1], 80), [cyl(18, 40, (480*cos(a), 480*sin(a), -5), n=10) for a in range(0, 360, 24)]), 'cast')
# ---- cylinder water in: from the valve on the main (1330, y, 7404) to the foot of the jacket, 114 outside. A
JF = fl(114); ZV = 7400.3
s.part('jacket_water_flange', flange(JF['od'], 114.8, JF['t'], JF['pcd'], JF['n'], JF['d']), 'steel'); s.part('jacket_water_gasket', tube(JF['pcd']-31, 105, 2, (0, 0, -1)), 'gasket')
s.part('jacket_water_riser', tube(114, 105, 338, n=32), 'steel'); s.part('jacket_water_bend', sweep([(1330, 0, 7749.5), (1330, 0, ZJW), (766.5, 0, ZJW)], 114, 171, 105, n=32), 'steel')
s.part('flange_weld_114', torus(119, 8, (0, 0, 0), (0, 0, 1)), 'steel')
s.part('jacket_water_joint_bolt', hexbolt(16, 58), 'zinc_bolt'); s.part('jacket_water_joint_nut', union(washer(16), nut(16).translate((0, 0, 2.6))), 'zinc_bolt'); s.part('jacket_inlet_bolt', hexbolt(16, 40), 'zinc_bolt')
s.part('riser_support_arm', cut(union(box(150, 150, 12, (1080, 0, 7026.4), 2), box(60, 60, 890, (1080, 0, 7475), 4), *[xz([(1112*0+1080+sg*28, 7030), (1080+sg*70, 7030), (1080+sg*28, 7120)], -5, 5) for sg in (-1, 1)], box(170, 40, 40, (1175, 0, 7898), 2), box(12, 220, 40, (1256, 0, 7920-12), 1), *[box(58, 34, 10, (1290.5, q*95, 7920-18), 1)+box(9, 34, 40, (1314.6, q*95, 7920), 1) for q in (-1, 1)]), [bx((1249, q*88-14, 7906), (1263, q*88+14, 7930)) for q in (-1, 1)]), 'galv')
s.part('riser_clamp_half', cut(union(tube(130, 115, 40, (0, 0, -20), n=32) ^ box(200, 100, 60, (0, 51.5, 0)), *[box(46, 9, 40, (k*84, 6, 0), 1) for k in (-1, 1)]), [cyl(13, 40, (k*88, -10, 0), 'y', n=10) for k in (-1, 1)]), 'galv')
s.part('vent_cock', union(cyl(16, 30, n=12), M.extrude(hexagon(22), 14).translate((0, 0, 24)), cyl(10, 26, (0, 0, 34), n=10), box(44, 8, 4, (14, 0, 56), 1)), 'brass')
def water_in():
    f = lambda at, to, T0=None: s.put('jacket_water_flange', T=aim(at, to))
    s.put('jacket_water_flange', at=(1330, 0, ZV), rot=(180, 0, 0)); s.put('jacket_water_riser', at=(1330, 0, ZV+3)); s.put('flange_weld_114', at=(1330, 0, ZV+JF['t']+2))
    z = ZV+6+330+8; s.put('jacket_water_flange', at=(1330, 0, z)); s.put('flange_weld_114', at=(1330, 0, z-JF['t']-2)); s.put('jacket_water_gasket', at=(1330, 0, z+1)); s.put('jacket_water_flange', at=(1330, 0, z+2), rot=(180, 0, 0)); s.put('flange_weld_114', at=(1330, 0, z+2+JF['t']+2))
    for q in ring(JF['n'], JF['pcd']/2, a0=180/JF['n']): s.put('jacket_water_joint_bolt', T=mat((1330, 0, z+2+JF['t']))@q); s.put('jacket_water_joint_nut', T=mat((1330, 0, z-JF['t']), (180, 0, 0))@q)
    s.put('jacket_water_bend'); s.put('jacket_water_gasket', at=(762.2, 0, ZJW), to=(1, 0, 0)); s.put('jacket_water_flange', at=(763.4, 0, ZJW), to=(-1, 0, 0)); s.put('flange_weld_114', at=(763.4+JF['t']+2, 0, ZJW), to=(1, 0, 0))
    for q in ring(JF['n'], JF['pcd']/2, a0=180/JF['n']): s.put('jacket_inlet_bolt', T=aim((763.6+JF['t'], 0, ZJW), (1, 0, 0))@q)
    q = -1 if s.cylno == N else 1; s.thermometer((1120, q*56.5, ZJW), (0, q, 0), L=160); s.put('vent_cock', at=(1050, 40, ZJW+40), to=(0, 1, 1))      # below the step of the gallery that crosses the pipe at Z 8491
    s.put('riser_clamp_half', at=(1330, 0, 7920), rot=(0, 0, 90)); s.put('riser_clamp_half', at=(1330, 0, 7920), rot=(0, 0, -90)); s.put('riser_support_arm'); s.bolted(12, [mat((1078+x, y, 7032.6)) for x in (-58, 62) for y in (-58, 58)], L=34); s.bolted(12, [mat((1309.8, y, 7920), (0, -90, 0)) for y in (-88, 88)], L=42)
# ---- liner temperature sensors, two per cylinder, cables down to the block side
s.part('liner_temperature_sensor', union(cyl(9, 129, (587, 0, 0), 'x', n=10), M.extrude(hexagon(30), 12).transform(aim((714.4, 0, 0), (1, 0, 0))[:3, :]), cyl(24, 40, (725, 0, 0), 'x', n=16, c=2), M.extrude(hexagon(20), 12).transform(aim((764, 0, 0), (1, 0, 0))[:3, :]), cyl(13, 16, (775, 0, 0), 'x', n=12)), 'stainless')
s.part('sensor_hole_plug', union(M.extrude(hexagon(30), 14), cyl(34, 3, n=16), cyl(25, 40, (0, 0, -40), n=12)).transform(aim((714.4, 0, 0), (1, 0, 0))[:3, :]), 'zinc_bolt')
def ringpath(a0, a1, r, z, k=8): n = max(2, int(abs(a1-a0)/k)); return [(min(r, 822/max(1e-6, abs(sin(a))))*cos(a), min(r, 822/max(1e-6, abs(sin(a))))*sin(a), z) for a in np.linspace(a0, a1, n+1)]
def sensor_cables():
    dn = lambda y_, y0, y1, z: [(-1177, y_, 7206), (-1177, y_, 7032), (-1177, y0, 6996), (-1177, y0, z), (-1177, y1, z), (-1162.3, y1, z-60), (-1162.3, y1, 6535)]
    a = [(-791, 0, 8000), (-822, 6, 8000), (-830, 10, 7940), (-830, 10, 7206), (-880, 60, 7206), (-940, 120, 7206)]+dn(120, 148, 301, 6904)
    b = [(791, 0, 8000), (820, 4, 8000), (826, 8, 7940), (826, 8, 7230), (868, 30, 7206)]+ringpath(6, 166, 888, 7206)+[(-930, 133, 7206)]+dn(133, 160, 325, 6912)
    s.part('liner_sensor_cable_fuel_side', sweep(a, 7, 14, n=8), 'cable_grey'); s.part('liner_sensor_cable_exhaust_side', sweep(b, 7, 14, n=8), 'cable_black')
sensor_cables(); s.part('sensor_cable_box', union(box(80, 60, 40, (0, 0, 20.3), 4), *[cut(cyl(14, 17, (x, 29, 20), 'y', n=12), cyl(7.6, 12, (x, 36, 20), 'y', n=8)) for x in (-24, 0, 24)], *[cyl(9, 3, (x, y, 40), n=8) for x in (-32, 32) for y in (-22, 22)]), 'paint_grey')
s.part('cable_saddle', cut(union(box(48, 16, 3, (0, 0, 1.5), .5), box(38, 16, 14, (0, 0, 8), 3)), [cyl(7.4, 40, (x, -20, 9), 'y', n=10) for x in (-6, 6)]), 'galv')
# ---- number plate, tell-tale of the liner seal, extinguishing nozzle, drain of the scavenge space
for i in range(N): s.part(f'cylinder_number_plate_{i+1}', cut(plate(rrect(184, 132, 10), 4, .8, holes=[])+plate(rrect(168, 116, 6)-rrect(162, 110, 4), 5), M.cube((1, 1, 1)).translate((900, 0, 0)))+lettering(str(NO(i)), 74, 6.5), 'plate_text')
for i in range(N): s.part(f'number_{NO(i)}_paint', lettering(str(NO(i)), 74, .4).translate((0, 0, 6.5)), 'plastic_black', 'black paint on the raised figures')
s.part('number_plate_screw', capscrew(6, 14), 'brass')
s.part('seal_telltale', cut(union(M.extrude(hexagon(32), 12), cyl(38, 3, n=16), cyl(21, 56), cyl(20, 40, (0, 0, 46), (0, -1, 0), n=14)), [cyl(8, 50, (0, 0, -4), n=12), cyl(8, 50, (0, 0, 46), (0, -1, 0), n=12)]), 'brass')
TY_ = -330
s.part('telltale_pipe', sweep([(-1214.7, TY_, 6354.8), (-1214.7, TY_, 6262)], 12, 0, 8, n=10), 'copper'); s.part('telltale_sight_glass', tube(56, 50, 74, (0, 0, 14.3), n=28), 'glass')
s.part('telltale_pot_base', union(lathe([(0, 0), (30, 0), (33, 3), (33, 24), (28.4, 24), (28.4, 14), (0, 14)], 28), cyl(14, 22, (0, 0, -22), n=12), M.extrude(hexagon(19), 9).translate((0, 0, -16))), 'brass'); s.part('telltale_pot_lid', cut(lathe([(0, 70), (24.6, 70), (24.6, 88.6), (33, 88.6), (33, 97), (30, 99), (0, 99)], 28), [cyl(13, 60, (0, 0, 60), n=12), cyl(38, 16, (0, 0, 66), n=20)]), 'brass')
s.part('telltale_pot_arm', cut(union(box(8, 60, 60, (-1172.7, TY_+28, 6205), 1), box(20, 34, 8, (-1182, TY_+15, 6205), 1), tube(84, 66.8, 14, (-1214.7, TY_, 6198), n=28)), [cyl(66.8, 40, (-1214.7, TY_, 6190), n=28)]), 'galv')
s.part('extinguishing_nozzle', union(M.extrude(hexagon(46), 16), cyl(54, 4, n=20), cyl(29, 160, (0, 0, -160), n=14), sphere(52, (0, 0, -176)), *[cyl(11, 20, (24*cos(a), 24*sin(a), -184), (cos(a), sin(a), -.6), n=8) for a in range(0, 360, 60)], cyl(30, 25, (0, 0, 14), n=16))-union(cyl(18, 217, (0, 0, -176), n=14), sphere(36, (0, 0, -176)), *[cyl(5, 40, (14*cos(a), 14*sin(a), -178), (cos(a), sin(a), -.6), n=8) for a in range(0, 360, 60)]), 'bronze')
s.part('extinguishing_elbow', union(sweep([(0, 0, 40), (0, 0, 84), (0, -70, 84)], 27, 30, n=14), cyl(38, 18, (0, 0, 40), n=16), cyl(38, 18, (0, -70, 84), (0, 1, 0), n=16))-sweep([(0, 0, 39), (0, 0, 84), (0, -71, 84)], 18, 30, n=14), 'paint_red')
s.part('scavenge_drain_pipe', sweep([(DX, -250, 5029), (DX, -250, 4894), (1062, -250, 4894), (1135.6, -250, 4894)], 48, 50, 40, n=16), 'steel'); s.part('scavenge_drain_strainer', cut(lathe([(18, 0), (46, 0), (46, 4), (40, 10), (18, 10)], 24)+lathe([(15, 9), (22, 9), (22, 46), (0, 46), (0, 42), (15, 42)], 20), [cyl(7, 60, (0, 0, z), (cos(a), sin(a), 0), n=6) for z in (18, 27, 36) for a in range(0, 360, 45)]), 'stainless')
s.part('dirty_oil_strainer', cut(lathe([(0, 0), (36, 0), (36, 4), (31, 9), (27, 40), (0, 40)], 20)+cyl(27, 40, (0, 0, -40), n=14), [cyl(6, 70, (0, 0, z), (cos(a), sin(a), 0), n=6) for z in (14, 22, 30) for a in range(0, 360, 45)]+[cyl(19, 76, (0, 0, -45), n=12)]), 'stainless')
s.part('scavenge_drain_weld', torus(50, 8, (1270, 0, 0), (1, 0, 0)), 'steel'); s.part('scavenge_drain_cock', cut(union(cyl(66, 60, (1150, 0, 0), 'x', n=20), M.extrude(hexagon(58), 18).transform(aim((1136, 0, 0), (1, 0, 0))[:3, :]), M.extrude(hexagon(58), 18).transform(aim((1206, 0, 0), (1, 0, 0))[:3, :]), cyl(26, 50, (1180, 0, 0), n=14), box(16, 150, 7, (1180, -60, 50), 1.5)), [cyl(40, 27, (1135, 0, 0), 'x', n=20), cyl(40, 27, (1198, 0, 0), 'x', n=20)]), 'bronze', 'shut'); s.part('scavenge_drain_tail', tube(48, 40, 48.4, (1224.4, 0, 0), 'x', n=16), 'steel')
def fittings(i):
    for x in (-1096, 1096):
        for y in (-EYE_Y, EYE_Y): s.put('deck_lifting_eye', at=(x, y, ZT+.3), rot=(0, 0, 90))
    for a in (0, 180):
        with s.frame(rot=(0, 0, a)): s.put('ring_lifting_eye', at=(714.3, 0, 7820), to=(1, 0, 0)); s.put('liner_temperature_sensor', at=(0, 0, 8000))
    for a in (90, 270): s.put('sensor_hole_plug', at=(0, 0, 8000), rot=(0, 0, a))
    s.put('liner_sensor_cable_fuel_side'); s.put('liner_sensor_cable_exhaust_side'); s.put('sensor_cable_box', T=FUEL(-325, 6490, -25.8)); [s.put('cable_saddle', at=(-1168.2, 154, z), to=(-1, 0, 0)) for z in (6990, 6935)]
    s.put('scavenge_opening_bellmouth', T=EXH(0, SCAVZ)@mat((0, 0, -190.3), (180, 0, 0))); s.bolted(16, [EXH(0, SCAVZ)@mat((480*cos(a), 480*sin(a), -200.5), (180, 0, 0)) for a in range(0, 360, 24)], L=40)
    water_in()
    T = FUEL(-100, 5438, 5.6+34.1); s.put(f'cylinder_number_plate_{i+1}', T=T); s.put(f'number_{NO(i)}_paint', T=T); s.many('number_plate_screw', [T@mat((x, y, 4)) for x in (-74, 74) for y in (-48, 48)])
    s.put('seal_telltale', T=FUEL(330, 6395, .2)); 
    s.put('telltale_pipe'); s.put('telltale_pot_arm'); [s.put(n, at=(-1214.7, TY_, 6187)) for n in ('telltale_pot_base', 'telltale_sight_glass', 'telltale_pot_lid')]; s.bolted(8, [aim((-1176.9, TY_+28+q, 6205+z), (-1, 0, 0)) for q in (-20, 20) for z in (-20, 20)], L=22)
    E_ = FUEL(405, 6235, -19.8); s.put('extinguishing_nozzle', T=E_); s.put('extinguishing_elbow', T=E_)
    V = FUEL(405, 6235-70-29.2, 64.2); s.put('small_ball_valve', T=V@mat(rot=(0, 0, 90))); s.put('ball_valve_lever', T=V)      # across the pipe: shut
    s.put('scavenge_drain_pipe'); s.put('scavenge_drain_strainer', at=(DX, -250, ZF1+.4)); s.put('scavenge_drain_cock', at=(0, -250, 4894)); s.put('scavenge_drain_tail', at=(0, -250, 4894))
    s.put('dirty_oil_strainer', at=(SX_, 505, ZF1+.4)); s.put('scavenge_drain_weld', at=(0, -250, 4894))

# ================================================================ both ends of the block row, and the joining box in the gear bay
def end_closure(end):
    """plate that closes the last block and the half bores of its tie rods; stands from Y=0 (the joint) to negative Y"""
    b = bx((-XB, -FY, Z_COL1), (XB, 0, ZT), 6)
    for x in (-TIE_X, TIE_X): b = b+(cyl(302, ZT-Z_COL1, (x, 0, Z_COL1), n=48) ^ box(400, 300, 5000, (x, -150, 6000)))
    b = union(b, *[hull(box(w, 2, 40, (x, -FY, z)), box(w, 2, 26, (x, -FY-70, z))) for z in (5000, 5400, 5800, 6200, 6600, 6980) for w, x in ((1540, 0),)], *[hull(box(40, 2, 2200, (x, -FY, 5890)), box(26, 2, 2100, (x, -FY-70, 5890))) for x in (-520, 0, 520)])
    b = b+cyl(560, 74, (272, -FY-73, 6000), 'y', n=48)+cyl(560, 74, (-272, -FY-73, 6000), 'y', n=48)
    if end is END_1: b = union(b, bx((-985, -151, 5415), (-755, -30, 5585), 6), *[cyl(46, 121, (x, -151, z), 'y', c=2, n=28) for x in (-505, -95) for z in (5140, 5600)])
    T = [cyl(212, 2300, (x, 0, 4760), n=40) for x in (-TIE_X, TIE_X)]+[cyl(36.02, 80, (x, -70, z), 'y', n=12) for x in (-XJ, XJ) for z in JZ]+[cyl(400, 300, (x, -200, 6000), 'y', n=40) for x in (-272, 272)]+[cyl(43, 63, (x, -34, ZT-62), n=18) for x in (-640, 640)]
    b = cut(b, T+foreign(end)); return cut(b, tapped(b, TAP_END) if end is END_1 else [])
s.part('block_end_closure', end_closure(END_1), 'cast_paint'); s.part('block_end_closure_drive_end', end_closure(END_14), 'cast_paint')
s.part('end_closure_cover', cut(union(lathe([(0, 0), (262, 0), (265, 3), (265, 19), (262, 22), (190, 22), (182, 30), (0, 30)], 48), *[box(330, 12, 12, (0, 0, 35), 1).rotate((0, 0, a)) for a in (0, 60, 120)]), [cyl(22, 40, (232*cos(a), 232*sin(a), -5), n=12) for a in range(0, 360, 30)]), 'cast_paint'); s.part('end_closure_cover_gasket', cut(tube(520, 404, 2.5, n=48), [cyl(22, 40, (232*cos(a), 232*sin(a), -5), n=10) for a in range(0, 360, 30)]), 'gasket')
def baybox():
    h = GAP/2-.5; b = bx((-XB, -h, Z_COL1), (XB, h, ZT), 7)
    P = [pocket(-392, 392, 4850, 5000), pocket(-392, 392, 6780, 6900)]; mid = [pocket(-392, 392, 5000, 6290), pocket(-392, 130, 6320, 6770)]; pd = [pad(-330, 330, 5010, 6280, 0, 90)]
    f = union(P+[cut(union(mid), pd)]); g = union(P+[cut(union(mid[0], pocket(-130, 130, 6320, 6770)), pd)]); b = b-tf(g, FUEL(0, 0))-tf(f, EXH(0, 0))      # on the fuel side solid metal behind both rail brackets
    ro = hull(*[M.extrude(rrect(2*(XI-q), 2*(h-WALL-q), 90, n=6), .5).translate((0, 0, z)) for z, q in ((4850, 40), (4862, 12), (4890, 0), (6860, 0), (6888, 12), (6900, 40))])
    tie = [cyl(302, 2300, (x, y, 4760), n=48) for x in (-TIE_X, TIE_X) for y in (-h, h)]; ribs = [box(2100, 36, 160, (0, 0, 4900)), box(36, 1000, 160, (-400, 0, 4900)), box(36, 1000, 160, (400, 0, 4900)), box(2100, 36, 160, (0, 0, 6850))]
    T = [cut(ro, tie+ribs)]+[cyl(212, 2300, (x, y, 4760), n=40) for x in (-TIE_X, TIE_X) for y in (-h, h)]
    T += [tf(M.extrude(rrect(500, 1120, 90, (0, 5645)), 260).translate((0, 0, -240)), F) for F in (FUEL(0, 0), EXH(0, 0))]+[M.extrude(rrect(560, 460, 80), 200).translate((x, 0, 6890)) for x in (-480, 480)]+[M.extrude(rrect(460, 460, 80), 200).translate((x, 0, 4760)) for x in (-660, 0, 660)]
    for x in (-XJ, XJ):
        for sg in (-1, 1): T += [cyl(80, 60, (x, sg*(h-FY)-(60 if sg > 0 else 0), z), 'y', n=24) for z in JZ]+[cyl(36.02, 150, (x, sg*h-75, z), 'y', n=12) for z in JZ]
    T += [cyl(24.1/cos(180/24), 100, (sx*x_, sy*255, 4760), n=24) for sx in (-1, 1) for sy in (-1, 1) for x_ in XC]+[cyl(43, 70, (x, 0, ZT-64), n=18) for x in (-1096, 1096)]      # the columns' own bolts from below; lifting eyes
    return cut(b, T+foreign(BAY))
s.part('gear_bay_box', baybox(), 'cast_paint')
def bigcover(w, h, r, nb): 
    b = plate(rrect(w, h, r), 18, 2); b = union(b, *[hull(box(w-130, 14, 1, (0, y, 18)), box(w-170, 10, 1, (0, y, 38))) for y in np.linspace(-h/2+110, h/2-110, max(2, int(h/230)))], hull(box(14, h-130, 1, (0, 0, 18)), box(10, h-170, 1, (0, 0, 38)))); return cut(b, [cyl(22, 40, T[:3, 3]-np.array([0, 0, 5]), n=12) for T in rpath(w-64, h-64, max(8, r-32), [(i+.5)/nb for i in range(nb)])])
s.part('gear_bay_side_cover', bigcover(640, 1260, 110, 26), 'cast_paint'); s.part('gear_bay_side_gasket', M.extrude(rrect(630, 1250, 105)-rrect(504, 1124, 92), 2.5), 'gasket')
s.part('gear_bay_deck_cover', bigcover(690, 590, 110, 18), 'cast_paint'); s.part('gear_bay_deck_gasket', M.extrude(rrect(680, 580, 105)-rrect(564, 464, 82), 2.5), 'gasket')
def bay():
    with s.frame(at=(0, sum(GAPY)/2, 0), cyl=7):
        s.put('gear_bay_box')
        for F in (FUEL, EXH):
            s.put('gear_bay_side_gasket', T=F(0, 5645, .3)); s.put('gear_bay_side_cover', T=F(0, 5645, 3)); s.bolted(20, [F(0, 5645, 21)@mat(T[:3, 3]) for T in rpath(640-64, 1260-64, 78, [(i+.5)/26 for i in range(26)])], L=52)
            for v in (-330, 330): s.put('door_handle', T=F(150, 5645+v, 21))
        for x in (-480, 480):
            s.put('gear_bay_deck_gasket', at=(x, 0, ZT+.3)); s.put('gear_bay_deck_cover', at=(x, 0, ZT+3)); s.bolted(20, [mat((x, 0, ZT+21))@mat(T[:3, 3]) for T in rpath(690-64, 590-64, 78, [(i+.5)/18 for i in range(18)])], L=52)
            for y in (-150, 150): s.put('door_handle', at=(x+110, y, ZT+21))
        for x in (-1096, 1096): s.put('deck_lifting_eye', at=(x, 0, ZT+.3), rot=(0, 0, 90))
        s.put('cylinder_oil_main_bay_length', at=(OX, -GAP/2, OZ)); s.put('oil_main_union', at=(OX, GAP/2, OZ))
        s.label((-XB-.3, 0, 6960), (-1, 0, 0), 180, 70)
def ends():
    for y, r, c in ((CYL[0]-H-.8, 0, 1), (CYL[-1]+H+.8, 180, 14)):
        with s.frame(at=(0, y, 0), rot=(0, 0, r), cyl=c):
            s.put('block_end_closure' if c == 1 else 'block_end_closure_drive_end')
            for x in (-272, 272):
                T = aim((x, -FY-73.6, 6000), (0, -1, 0)); s.put('end_closure_cover_gasket', T=T); s.put('end_closure_cover', T=T@mat((0, 0, 2.7))); s.bolted(20, [T@mat((0, 0, 24.8))@q for q in ring(12, 232)], L=60)
            for x in (-640, 640): s.put('deck_lifting_eye', at=(x, -34, ZT+.3))
            s.label((0, -FY-.3, 6400), (0, -1, 0), 260, 150) if 0 else None
bay(); ends(); plane_joints()

s.part('cylinder_block', block(), 'cast_paint'); s.part('cylinder_block_free_end', block(1), 'cast_paint'); s.part('cylinder_block_drive_end', block(-1), 'cast_paint'); s.part('cylinder_liner', liner(), 'turned'); s.part('liner_support_ring', cast_ring(), 'cast_paint')
for i in range(N):
    with s.frame(at=(0, CYL[i], 0), cyl=i+1):
        for n in ('cylinder_block_free_end' if i == 0 else 'cylinder_block_drive_end' if i == N-1 else 'cylinder_block', 'cylinder_liner', 'liner_support_ring'): s.put(n)
        casting_hardware(i); joint_bolts(); the_door(); the_liner(); the_ring(); the_quills(); lubricator(i); fittings(i); joints(i)
        if i in (0, 7): joint_bolts(-1)
# ================================================================ what the cutter has touched; the rest keeps paint over cast skin
def skin():
    sl = lambda z, x=1200, y=900: bx((-x, -y, z-1.6), (x, y, z+1.6)); fu = lambda *q: tf(union(list(q)), FUEL(0, 0)); ex = lambda *q: tf(union(list(q)), EXH(0, 0))
    for n, e in (('cylinder_block', 0), ('cylinder_block_free_end', 1), ('cylinder_block_drive_end', -1)):
        R = [sl(ZT), sl(Z_COL1)]+[bx((-1200, q*H-1.6, 4700), (1200, q*H+1.6, 7100)) for q in (1, -1)]                                                          # deck, foot, joint planes
        R += [cyl(2*GLAND_R+3, 224, (0, 0, ZF1-222), n=80), tube(820, 2*GLAND_R-2, 3.2, (0, 0, ZF1-1.6), n=80), cyl(2*LM+6, ZM1-ZM0+8, (0, 0, ZM0-4), n=96), cyl(1203, 130, (0, 0, ZT0-6), n=96)]      # bores of gland and liner, seat of the gland
        R += [cyl(216, 2330, (x, y, 4745), n=40) for x in (-TIE_X, TIE_X) for y in (-H, H)]+[cyl(STUD_D+4, 290, (STUD_PCR*cos(STUD_A0+45*k), STUD_PCR*sin(STUD_A0+45*k), 6771), n=32) for k in range(8)]
        R += [fu(M.extrude(rrect(840, 1236, 72, (-63, 5840)), 3.2).translate((0, 0, -1.6)), *[cyl(84, 3.2, (u, v, -1.6), n=24) for u in (-235, 235) for v in LV], *[cyl(244, 3.2, (u, v, -53.6), n=32) for u, v in CORE_F_+CORE_L]), ex(cyl(1130, 3.2, (0, SCAVZ, -1.6), n=64), *[cyl(244, 3.2, (u, 6735, -53.6), n=32) for u in (-440, 440)], tube(1010, 836, 60, (0, SCAVZ, -196), n=64))]
        s.machined(n, *R)
    z0, z1 = SUPPORT_Z; s.machined('liner_support_ring', cyl(1700, 3.2, (0, 0, z0-.6), n=64), cyl(1700, 3.4, (0, 0, z1-2.2), n=64), *[tube(2*LM+40, 2*LM+14, 40, (0, 0, z1-35), n=96)], *[cyl(47, 170, (588, 0, z), 'x', n=20).rotate((0, 0, a)) for z, A in zip(QUILL_Z, QA) for a in A], *[bx((SUPPORT_R-6, -44, z-44), (SUPPORT_R+4, 44, z+44)).rotate((0, 0, a)) for z, A in zip(QUILL_Z, QA) for a in A], *[cyl(63, 3, (768*cos(45*k+q), 768*sin(45*k+q), z0+54.5), n=24) for k in range(8) for q in (-9, 9)])
    s.machined('cylinder_liner', cyl(2*LB+6, ZL1-ZL0-20, (0, 0, ZL0+8), n=128), material='ground')                  # the honed bore
    for k, n in enumerate(('lower', 'upper')): d = DOORS[k]; s.machined(f'piston_underside_door_{n}', M.extrude(rrect(d['w']-4, d['h']-4, 58, n=8)-rrect(d['w']-150, d['h']-150, 28, n=8), 3).translate((0, 0, -1.5)), *([tube(190, 154, 60, (0, 130, 0), n=40), tube(256, 150, 3, (0, 130, 48.5), n=48)] if k == 0 else []))
    s.machined('water_guide_jacket', *[tube(1620, 2*LN-4, 3.2, (0, 0, z-1.6), n=96) for z in ZR], *[tube(2*LN+8, 2*LN-8, b-a+2, (0, 0, a-1), n=96) for a, b in ((ZR[0], 8312), (8412, 8434), (8514, ZR[1]))], cyl(232, 3.2, (760, 0, ZJW), 'x', n=40), *[box(70, 50, 3.2, (768, 0, ZR[1])).rotate((0, 0, a)) for a in (45, 135, 225, 315)])
    for n in ('gear_bay_box', 'block_end_closure', 'block_end_closure_drive_end'): s.machined(n, sl(ZT), sl(Z_COL1), *([bx((-1200, q*(GAP/2-.5)-1.6, 4700), (1200, q*(GAP/2-.5)+1.6, 7100)) for q in (1, -1)] if n == 'gear_bay_box' else [bx((-1200, -1.6, 4700), (1200, 1.6, 7100))]))
RAW = {}; whole_ = s.machined
def machined(n, *R, material='turned'): RAW.setdefault(n, []).append(R); whole_(n, *R, material=material)
s.machined = machined; skin()
def broken_kept(s, table, keep):
    """broken(), one kind after the other, each result kept under the shape's own fingerprint: a kind that has not changed costs nothing the next time"""
    import hashlib, inspect, re, time, broken as B
    memo = os.path.expanduser('~/scratch/edges'); os.makedirs(memo, exist_ok=True); tool = inspect.getsource(B.breaker)+inspect.getsource(B._edges)+inspect.getsource(B._groups)
    for n in list(s.P):
        c = next((c for r, c in table.items() if re.fullmatch(r, n)), 0)
        if not c: continue
        v, f, mt, note = s.P[n]; h = os.path.join(memo, 'block_'+hashlib.md5(np.asarray(v, np.float32).tobytes()+np.asarray(f, np.uint32).tobytes()+f'{c} {n in keep and PORTS["z"]} {tool}'.encode()).hexdigest()+'.npz')
        if os.path.exists(h): z = np.load(h); s.P[n] = (z['v'], z['f'], mt, note); continue
        t = time.time(); broken(s, {re.escape(n): c}, keep=keep); print(f'   {n} {time.time()-t:.0f} s', flush=True)
        np.savez(h[:-4]+f'.{os.getpid()}.tmp.npz', v=s.P[n][0], f=s.P[n][1]); os.replace(h[:-4]+f'.{os.getpid()}.tmp.npz', h)
def faces_by_piece(whole):
    """the kit asks every face near a region about the whole region; the regions here are many small loose bodies, so ask about each body for itself: same answer, a small part of the time"""
    def one(k):
        n = k if k in s.skin else re.sub(r'_h\d+$', '', k); R = s.skin.get(n)
        if not R: return None
        out = None
        try:
            for i, (mt, r) in enumerate(R):
                for q in [x for w in RAW[n][i] for x in w.decompose()]:
                    s.skin[n] = [(mt, q)]; m = whole(k)[1]
                    if out is None: out = np.zeros(len(m), np.uint8)
                    out[m > 0] = i+1
        finally: s.skin[n] = R
        return [mt for mt, _ in R], out
    return one
s._faces = faces_by_piece(s._faces)
if __name__ == '__main__':
    s.drill(skip=('cylinder_liner', 'oil_main_u_bolt'), axes={'number_plate_screw': (6, -14, .2)})
    if not os.environ.get('FOREIGN_OFF'):          # edges broken; the edges of the scavenge ports stay as they are drawn, the flow run takes its shape from them
        broken_kept(s, {r'(cylinder_block|gear_bay_box|block_end_closure).*': 3, r'liner_support_ring.*|cylinder_liner|piston_underside_door.*|scavenge_opening_bellmouth.*': 2, r'(gear_bay_(side|deck)_cover|water_guide_jacket|end_closure_cover|support_ring_window_cover).*': 1.5, r'(lubricator_mounting_plate|core_hole_cover|quill_flange|door_hinge_bracket|jacket_water_flange).*': 1},
               keep={'cylinder_liner': lambda p: (p[:, 2] > PORTS['z'][0]-30) & (p[:, 2] < PORTS['z'][1]+30)})
    s.save()
