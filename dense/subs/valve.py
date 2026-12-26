"""Exhaust valve of every cylinder: cage, seat, spindle, air spring, hydraulic drive, expansion piece, its pipes and wires.
Frame inside `with s.frame(at=(0, CYL[i], 0))`: origin on the cylinder axis, Z = height above the shaft.
FORM: the maker's own section, Sulzer RTA96C Marine Installation Manual p. K-12, fig. K9. Its lines were read out of the page and scaled on the printed 634 (seat) and checked on 1860 (spindle: 1858), 2360 (whole valve: 2353) and 1250 (without drive: 1247);
a point is good to about 3 mm. Heights here are Q + the height in that section over the underside of the disc. Q = 8729 puts the shoulder of the cage on the cover's top.
Changed against it: branch 37.4 degrees up instead of 40.0 (layout.py), oil port 52 and pattern for our arch, plug on top cut to 10 925, the published height; the section shows it 47 higher, with a lifting eye that is screwed in only for lifting.
Not in the section, ours: stroke sensor and its cone, number and shape of the bolts across the plane of the paper, blocks and small pipes, width of the passage across the paper (taken round).
PORT for `fuel` (the white arch): joint face centre exactly at ACT_PORT, facing PORT_DIR, level towards the fuel side, 176 across, bore 52, six M20 studs on a circle of 134, first at 30 degrees; studs and nuts are here, the studs stand 58 proud for a coupling 32 thick."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kit import *; from layout import *; from seats import let_in, engrave, ACT_PORT, PORT_DIR
s = Sub('valve')
Q = 8729; ZS, ZC, ZD = Z_SEAT, Z_COVER1, Q+1247; ZB = ZS+106          # seat plane, cover top, cage deck, foot of the cage
pol = lambda r, a, z=0: (r*cos(a), r*sin(a), z)
rad = lambda a: (cos(a), sin(a), 0)
P0, DIR = EXH_P0, EXH_DIR; TX = aim(P0, DIR)                 # exhaust frame: +Z along the branch, +X = engine Y, +Y = up and back
xh = lambda q: q.transform(TX[:3, :])
STUDS = [60, 120, 240, 300]; R_STUD, D_STUD = 400, 72        # assumed: four hydraulic studs, clear of injectors (30, 150, 270) and small valves (210, 330)
INJ = [(pol(375, a, 8706), pol(542, a, 9376)) for a, _ in INJECTOR]
TP = aim(ACT_PORT, PORT_DIR)
def radial(r, a, z, roll=0): return aim(pol(r, a, z), rad(a), roll)      # +Z outward, +Y up
def smooth(p, n=6):
    """rounds an open list of (r, z) by a Catmull-Rom curve"""
    p = np.array(p, float); q = np.vstack([2*p[0]-p[1], p, 2*p[-1]-p[-2]]); o = []
    for i in range(1, len(q)-2):
        for t in np.arange(n)/n: o.append(tuple(.5*(2*q[i]+(q[i+1]-q[i-1])*t+(2*q[i-1]-5*q[i]+4*q[i+1]-q[i+2])*t*t+(3*q[i]-q[i-1]-3*q[i+1]+q[i+2])*t**3)))
    return o+[tuple(p[-1])]
def torus(R_, w, z=0, n=None): return lathe([(R_+w/2*cos(t), z+w/2*sin(t)) for t in range(0, 360, 45)], n)

# ================================================================ cage casting
pocket = [cyl(142, 60, (0, 0, 9199)).translate(pol(R_STUD, a)) for a in STUDS]+[cyl(190, 700, (0, 0, 9210), c=8).translate(pol(R_STUD, a)) for a in STUDS]      # room for the hydraulic jack: radius 95 above 9210
def grown(g):    # room for what stands on the cover, plus g
    o = []
    for t, v in INJ: d = np.array(v)-t; L = np.linalg.norm(d); o += [cyl(136+2*g, L+48, t, d/L)]
    for (a, r), k, h in ((START_VALVE, 88, 500), (RELIEF_VALVE, 58, 490)): o += [cyl(2*(k+g), h, pol(r-60, a, 8990), (.24*cos(a), .24*sin(a), .97))]
    return o
outer = lathe([(0, ZB), (339, ZB), (346, ZB+7), (346, ZC+.6), (447, ZC+.6), (447, 9190), (438, 9199), (380, 9199), (366, 9206), (361, 9222), (361, 9530), (354, 9590), (330, 9650), (285, 9705), (215, 9748), (178, 9775), (160, 9815), (156, 9860), (156, 9945), (168, 9975), (200, 9990), (288, 9996), (292, 10001), (292, 10044), (286, ZD), (0, ZD)], 96)
br_out = lathe([(0, 60), (300, 60), (300, 365), (284, 405), (284, 429.7), (0, 429.7)], 80)
rib_out = [xz([(100, 9720), (330, 9640), (345, 9660), (276, 9800), (270, 9930), (282, 9998), (100, 9998)], -17, 17, 3).rotate((0, 0, a)) for a in (67.5, 112.5, 157.5, 202.5, 247.5, 292.5)]
gus = [xz([(340, 9198), (440, 9198), (440, 9212), (366, 9330), (340, 9330)], -13, 13, 3).rotate((0, 0, a)) for a in (82, 98, 172, 188, 262, 278)]
PAD = [(180, Q+1017, 78), (180, Q+556, 78), (270, 9545, 80), (142, 9560, 34), (218, 9560, 34)]       # covers of the core holes, water outlet, thermometer and vent bosses
def ringx(s_, r): c = np.array((P0[0]+DIR[0]*s_, P0[2]+DIR[2]*s_-Q)); u = np.array((-DIR[2], DIR[0]))*r; return tuple(c+u), tuple(c-u), r
def loft(R, g=0, n=56):
    """a passage through rings that stand square on the paper of the section: left point, right point (x, height over Q), half width across the paper; g: grown all round"""
    V = []
    for L_, R_, b in R:
        L_, R_ = np.array(L_, float), np.array(R_, float); c = (L_+R_)/2; u = (R_-L_)/2; h = np.linalg.norm(u); u /= h
        V += [(c[0]+u[0]*(h+g)*cos(q), (b+g)*sin(q), Q+c[1]+u[1]*(h+g)*cos(q)) for q in np.arange(n)*360/n]
    V = np.array(V); F = []; m = len(R)
    for a in range(m-1):
        for k in range(n): l = (k+1) % n; F += [(a*n+k, a*n+l, (a+1)*n+l), (a*n+k, (a+1)*n+l, (a+1)*n+k)]
    for k in range(1, n-1): F += [(0, k+1, k), ((m-1)*n, (m-1)*n+k, (m-1)*n+k+1)]
    g_ = solid(V, np.array(F)); return g_
GAS = [((-212, 140), (212, 140), 212), ((-212, 207), (212, 207), 212), ((-214, 299), (213, 299), 213), ((-210, 390), (218, 385), 213), ((-193, 492), (240, 470), 214), ((-146, 617), (293, 536), 214), ((-106, 720), (372, 602), 214), ((-76, 850), (462, 678), 212), ((95, 877), (515, 722), 212), ((155, 981), (556, 757), 213), ringx(455, 214), ringx(520, 215), ringx(640, 215)]
passage = loft(GAS); inner = loft(GAS[:-1]+[ringx(640, 215)], 48)
below = lambda z: cyl(3000, z-8000, (0, 0, 8000), n=8)
outer = union(lathe([(0, ZB), (306, ZB), (316.4, ZB+12), (316.4, ZB+40), (324, ZB+46), (324, Q+290), (310, Q+294), (310, Q+299), (332, Q+302), (332, Q+350), (346, Q+354), (346, ZC+.6), (447, ZC+.6), (447, 9190), (438, 9199), (380, 9199), (356, 9204), (349, 9216), (349, ZD-4), (345, ZD), (0, ZD)], 96),
              (xh(union(cyl(698, 618, (0, 0, 0), n=96), cyl(690, 620, n=96), cyl(172, 300, (0, -88, 369), (0, -1, 0)))) ^ below(ZD))-below(9199),
              cut(xh(cyl(708, 36, (0, 0, 582), n=96)), [cyl(230, 900, (STUD_PCR*cos(q), STUD_PCR*sin(q), 9134)) for q in (22.5, 337.5)]))          # collar of the flange on the cage, hollowed where the jacks 226 of the cover studs come down
column = cyl(208, 600, (0, 0, Q+640))
pads = [cyl(2*r, 100, pol(288, a, z), rad(a), c=6) for a, z, r in PAD]
webs = [box(420, 13, 520, (330, 0, 9330)).rotate((0, 0, a)) for a in (105, 142, 218, 255)]
_d = np.array([167/690.5*cos(30), 167/690.5*sin(30), 670/690.5]); _T = aim((542*cos(30), 542*sin(30), 9376), _d); _x = np.array([cos(30), sin(30), 0.]); _x -= _d*(_x@_d); _x /= np.linalg.norm(_x); _T[:3, 0], _T[:3, 1] = _x, np.cross(_d, _x)
hpway = lambda g: [cut(box(100+2*g, 100+2*g, 96+2*g, (0, 0, 40), 6).transform(_T[:3, :])+cyl(106+2*g, 420, (0, 0, 60-g)).transform(_T[:3, :]), [xh(cyl(702, 65, (0, 0, 556)))])]      # room beside the branch for the high-pressure pipe of the injector at 30 degrees, its end block and its key; the flange of the branch stays whole, the water keeps a wall of 14
water = cut((union(cyl(626, 722, (0, 0, Q+413), n=80), xh(cyl(612, 512, (0, 0, 0), n=80))) ^ below(Q+1135))-below(Q+413), [inner, column]+webs+[cyl(218, 700, (0, 0, 9185)).translate(pol(R_STUD, a)) for a in STUDS]+grown(14)+hpway(14)+[cyl(2*r-10, 34, pol(326, a, z), rad(a)) for a, z, r in PAD[3:]])
CORE = [radial(388, a, z) for a, z, r in PAD[:2]]+[TX@aim((0, -388, 369), (0, -1, 0))]      # the three covers that the section shows
c6 = lambda T, R_=58, L=34: [cyl(14.1, L, (R_*cos(q), R_*sin(q), 2-L)).transform(T[:3, :]) for q in range(30, 390, 60)]
holes = [cyl(D_STUD+5, 90, pol(R_STUD, a, ZC-5)) for a in STUDS]+[cyl(100, 96, (0, 0, -94)).transform(T[:3, :]) for T in CORE]+[cyl(84, 96, pol(294, 270, 9545), rad(270))]
holes += [cyl(18, Q+440-ZB, pol(289, a, ZB-2)) for a in range(0, 360, 15)]+[cyl(16, 40, pol(287, a, Q+297), rad(a)) for a in range(0, 360, 15)]      # water comes in through the waist, rises to the jacket and falls into the seat
holes += [h for T in CORE for h in c6(T)]+c6(radial(388, 270, 9545), 62)
AIR, OIL = Q+1160, Q+1148                                              # sealing air over the guide bush, oil into it: level bores in the deck
holes += [cyl(12, 300, pol(60, 225, AIR), rad(225)), cyl(10, 300, pol(60, 135, OIL), rad(135)), cyl(22, 40, pol(319, 225, AIR), rad(225)), cyl(20, 40, pol(319, 135, OIL), rad(135))]
SPR = [(222, 0), (80, 22), (108, 22)]                                   # spring air: from the block down the rib of the housing, in through the deck; safety valve and drain cock on bores of the same kind
for a, d in SPR: holes += [cyl(14, 210, pol(145, a, Q+1191), rad(a)), cyl(14, 40, pol(150, a, Q+1191))]+([cyl(d, 30, pol(330, a, Q+1191), rad(a))] if d else [cyl(14, 70, pol(243, a, Q+1186))])
bore = [cyl(136, 400, (0, 0, Q+780), n=56), cyl(138, 22, (0, 0, Q+1156)), cyl(229, 100, (0, 0, Q+1177)), cyl(440, 40, (0, 0, Q+1221)), *[cyl(14 if a > 200 else 22, 90, pol(300, a, z), rad(a)) for a, z, r in PAD[3:]], tube(720.8, 704, 6.4, (0, 0, ZC))]
transfer = [cyl(56, 48, pol(396, a, ZC-1)) for a in (0, 180)]+[cyl(40, 170, pol(296, a, 9168), rad(a)) for a in (0, 180)]
seatroom = cyl(469, 41.4, (0, 0, ZB-1), n=96)                            # the insert's neck stands 40 up into the cage
NUTS2 = [cyl(226, 1600, (737.3, q*305.4, 8950)) for q in (-1, 1)]        # the jack of the cover studs at 22.5 and 337.5 degrees comes straight down here
cage = cut(union(outer, *pads), pocket+grown(0)+NUTS2+hpway(0)+[xh(cyl(1000, 400, (0, 0, 620.05))), passage, water, seatroom]+holes+bore+transfer)
_p = sorted(cage.decompose(), key=lambda q: -q.volume()); cage = _p[0]
s.part('valve_cage', cage, 'cast_paint', 'cast iron, water jacketed, one casting with the branch; form after the maker\'s section')
FC = dict(od=714, id=576, pcd=672, n=24, d=20, t=40)      # A: the joint between cage and bellows. EXH_FL (820) stood over the cover studs at 22.5 and 337.5 degrees; with this one a jack 226 across comes straight down on them as soon as the bellows is out
ring_ = [cyl(15, 30, pol(58, q, -5)) for q in range(30, 390, 60)]
s.part('core_hole_cover', cut(union(cyl(150, 14, c=2), cyl(86, 8, (0, 0, -8)), box(14, 70, 8, (0, 0, 17), 2)), ring_), 'cast_paint')
s.part('core_hole_gasket', cut(tube(148, 101, 1.6), ring_), 'gasket')
s.part('cage_stud', stud(D_STUD, 9410-9199, 63+95), 'black_bolt')
s.part('cage_stud_washer', washer(D_STUD, 124, 12), 'turned')
s.part('cage_stud_nut', hydnut(D_STUD, 84, 122), 'forged')
s.part('cage_stud_cap', union(lathe([(38, 0), (50, 0), (50, 8), (46, 14), (44, 112), (38, 124), (0, 131), (0, 118), (38, 118)], 32), M.extrude(hexagon(30), 10).translate((0, 0, 128))), 'cast_paint')
s.part('cage_cover_seal', torus(356.2, 6.6), 'rubber')
s.part('water_transfer_piece', tube(52, 38, 40, c=2), 'stainless'); s.part('water_transfer_oring', torus(27, 2.4), 'rubber')
# ================================================================ seat insert
SLOPE = math.tan(math.radians(30)); RI, ZL = 241.3, 8765-ZS          # seat angle 30 degrees from the horizontal (params/cycle.json, assumed), sealing edge radius; ledge of the cover on which the insert stands
seat = lathe([(221, (RI-221)*SLOPE), (256, -(256-RI)*SLOPE), (299.5, -29.2), (299.5, ZL+.03), (317, ZL+.03), (317, 44), (303, 46), (303, 66), (317, 68), (317, 82), (311.5, 82), (311.5, 89), (317, 89), (317, 102.8), (234, 102.8), (234, 142.8), (212, 142.8), (209, 130), (204.5, 95), (203, 66), (205, 46), (212, 27)], 96)
s.part('seat_ring', engrave(cut(seat, [cyl(13, 118, pol(289, a, 104), tuple(np.array(pol(238, a+7.5*(1 if k % 2 else -1), 10))-np.array(pol(289, a, 104)))) for k, a in enumerate(range(0, 360, 15))]), '30°', 13, (317, 0, 24), (1, 0, 0), (0, 0, 1), 1.5), 'hot_steel')
s.part('seat_oring', torus(314.3, 6.4), 'rubber'); s.part('seat_gasket', cut(tube(610, 474, 3), [cyl(18, 9, pol(289, a, -3)) for a in range(0, 360, 15)]), 'copper')
# ================================================================ spindle: origin on the seat plane, closed
H = 1860-45; st = 46
sp = lathe([(0, -45), (200, -45), (243, -41), (252, -36), (254.5, -30), (254.5, -(254.5-RI)*SLOPE-.03), (221, (RI-221)*SLOPE-.03)]+smooth([(212, 17.5), (133, 57), (78, 111), (59, 157), (53, 191), (50, 233)], 4)+[(50, 296), (st, 299), (st, 700), (st-1.5, 702), (st-1.5, 1384), (st, 1386), (st, 1459), (42.4, 1463), (42.4, 1469), (st, 1473), (st, H-6), (st-6, H), (0, H)], 72)
s.part('valve_spindle', sp, 'hot_steel', 'Nimonic 80A, published 1860 long')
s.part('stem_chrome_layer', tube(2*st, 2*st-2.6, 680, (0, 0, 703), n=72), 'chrome')
wing = lambda a: hull(box(8, 9, 128, (80, 0, 0)), box(3, 5, 140, (133, 0, 0))).rotate((12, 0, 0)).rotate((0, 0, a))
s.part('vane_wheel', cut(union(lathe([(st+.1, -80), (69, -80), (82, -58), (82, 57), (73, 80), (st+.1, 80)], 64), *[wing(a) for a in range(0, 360, 90)]), cyl(2*st+.2, 300, (0, 0, -150))), 'hot_steel', 'the gas turns the spindle a little at every stroke')
# ================================================================ guide bush, sealing air, oil
s.part('guide_bush', cut(lathe([(46.18, Q+822), (59, Q+822), (68, Q+862), (68, Q+1156), (46.18, Q+1156), (46.18, Q+1153), (50, Q+1150), (50, Q+1146), (46.18, Q+1143)], 56), [cyl(8, 40, pol(40, a, OIL), rad(a)) for a in range(0, 360, 45)]+[tube(140, 132, 8, (0, 0, OIL-4))]), 'bronze')
s.part('sealing_air_ring', cut(tube(137, 94, 6.4, (0, 0, Q+1156.3), n=56), [cyl(4, 40, pol(40, a, AIR-.4), rad(a)) for a in range(15, 360, 30)]+[tube(140, 130, 3, (0, 0, AIR-2))]), 'bronze')
s.part('stem_seal', lathe([(46.2, 0), (62, 0), (62, 9), (52, 9), (49, 3), (46.2, 9)], 48), 'rubber')
s.part('stem_seal_ring', cut(lathe([(47, Q+1163), (68.4, Q+1163), (68.4, Q+1177.3), (114, Q+1177.3), (114, Q+1238), (112, Q+1240), (72, Q+1240), (72, Q+1262), (68, Q+1266), (47, Q+1266), (47, Q+1209.6), (62.6, Q+1209.6), (62.6, Q+1199.8), (47, Q+1199.8)], 64), []), 'turned', 'gland of the stem: closes the air spring downwards')
# ================================================================ air spring
RB = 170; WIN = (180, Q+1546); OUTB = dict(sensor=(120, Q+1592, 60, 23), oil=(160, 10378, 56, 14), oil2=(143, 10378, 44, 14)); BLK = dict(air=(222, 10150, 136, 128, 26), drain=(200, 10350, 78, 150, 20))      # bosses: angle, height, across, bore; blocks: angle, middle height, width, height, bore
s.part('air_spring_cylinder', lathe([(RB, Q+1221.4), (219.5, Q+1221.4), (219.5, Q+1270), (216.5, Q+1273), (184, Q+1273), (184, Q+1483), (RB+2, Q+1483), (RB, Q+1481)], 80)-tube(369, 355.4, 6.4, (0, 0, Q+1221)), 'turned', 'bore 340, let into the deck of the cage'); s.part('air_cylinder_oring', torus(181, 6), 'rubber')
z_ = lambda z: z-45                      # heights on the spindle, in its own frame: the section's height less 45
s.part('air_spring_piston', lathe([(46.2, z_(1436)), (62, z_(1436)), (64, z_(1433)), (150, z_(1433)), (158, z_(1423)), (RB-.8, z_(1423)), (RB-.8, z_(1441)), (RB-9, z_(1441)), (RB-9, z_(1451)), (RB-.8, z_(1451)), (RB-.8, z_(1462)), (RB-9, z_(1462)), (RB-9, z_(1472)), (RB-.8, z_(1472)), (RB-.8, z_(1481)), (RB-3, z_(1483)), (155, z_(1483)), (148, z_(1478)), (106, z_(1478)), (96, z_(1486)), (96, z_(1511)), (55.8, z_(1511)), (48.7, z_(1458)), (46.2, z_(1458))], 80), 'steel')
s.part('air_piston_ring', cut(tube(2*RB-.2, 2*RB-16, 9.4, n=80), box(40, 4, 40, (RB, 0, 0))), 'cast')
s.part('spindle_cone_half', lathe([(46.2, z_(1458.5)), (48.6, z_(1458.5)), (57, z_(1521)), (46.2, z_(1521)), (46.2, z_(1517)), (42.7, z_(1513.5)), (42.7, z_(1508.5)), (46.2, z_(1505))], 48) ^ box(200, 400, 400, (-100.6, 0, z_(1490))), 'forged', 'split cone with a bead that sits in the groove of the spindle')
s.part('spindle_clamp_ring', lathe([(48, 0), (96, 0), (96, 37), (94, 39), (48, 39)], 56), 'turned')
s.part('stroke_target_cone', lathe([(46.2, 0), (52, 0), (73.5, 166), (73.5, 174), (46.2, 174)], 56), 'stainless')
# ================================================================ hydraulic actuator, foot at ZA; the whole height ends at Z_TOP with the eye
ZA, ZK = Q+1247, Q+2155                 # foot of the housing on the deck; its top
lat = lambda *a: lathe([(r_, Q+z) for r_, z in a], 88)
AP = [(a, Q+1290) for a in range(45, 316, 30)]        # bolts of the foot
act = union(lat((0, 1247.6), (259, 1247.6), (259, 1312), (255, 1316), (244, 1316), (237, 1326), (237, 1750), (145, 1847), (145, 2151), (141, 2155), (0, 2155)), cut(lat((200, 1247.6), (322, 1247.6), (322, 1286), (318, 1290), (200, 1290)), box(400, 700, 200, (420, 0, Q+1270))),
            box(184, 192, 275, (-92, 0, Q+2017.5), 6), hull(box(192, 192, 76, (-97, 0, Q+1838), 4), box(120, 192, 4, (-60, 0, Q+1885)), box(20, 150, 10, (-208, 0, Q+1748))), cyl(150, 60, pol(228, *WIN), rad(180), c=3), cyl(40, 150, pol(243, 222, Q+1285)),
            *[cyl(D, 62, pol(196, a, z), rad(a), c=3) for a, z, D, d in OUTB.values()], *[box(w, h, 40, (0, 0, 212), 2).transform(radial(0, a, z)[:3, :]) for a, z, w, h, d in BLK.values()])
act = cut(act, [lat((0, 1200), (222, 1200), (222, 1292), (209, 1297), (209, 1699), (203, 1725), (188, 1748), (168, 1760), (148, 1763), (110.3, 1763), (110.3, 1750.3), (104.3, 1750.3), (104.3, 1858.3), (98.3, 1858.3), (98.3, 2000.4), (80, 2000.4), (78, 2022), (43, 2049), (43, 2120.3), (60.2, 2120.3), (60.2, 2160), (0, 2160)),
                cyl(52, 190, (-190, 0, Q+2020), 'x'), tube(78, 54.5, 6, (0, 0, -5.5)).transform(TP[:3, :]), xh(cyl(760, 300, (0, 0, 614))), cyl(66, 100, pol(180, *WIN), rad(180)), cyl(14, 175, pol(243, 222, Q+1246)), cyl(14, 70, pol(243, 222, Q+1415), rad(222)), cyl(20, 90, pol(180, 200, 10378), rad(200))]
          +[cyl(d, 90, pol(180, a, z), rad(a)) for a, z, D, d in OUTB.values()]+[box(w+2, h+2, 120, (0, 0, 292.2)).transform(radial(0, a, z)[:3, :]) for a, z, w, h, d in BLK.values()]+[box(52, 74, 120, (-30, h/2+30, 286)).transform(radial(0, a, z)[:3, :]) for a, z, w, h, d in [BLK['air']]]+[cyl(33, 80, pol(292, a, ZA-5)) for a, z in AP])
_a = sorted(act.decompose(), key=lambda q: -q.volume()); act = _a[0]
s.part('actuator_cylinder', act, 'cast_paint', 'housing of the drive, one casting over the air spring, form after the maker\'s section')
s.part('actuator_liner', lat((80, 1652), (87, 1617), (110, 1617), (110, 1750), (104, 1750), (104, 1858), (98, 1858), (98, 2000), (80, 2000)), 'ground', 'bore 160 of the oil piston')
s.part('liner_clamp_ring', lat((77, 1604), (131, 1604), (131, 1762.7), (110.8, 1762.7), (110.8, 1616.8), (77, 1616.8)), 'steel', 'holds the liner up in the housing')
s.part('window_ring', cut(tube(126, 62, 15, c=1.5), [cyl(11, 40, pol(50, q, -9)) for q in range(30, 390, 60)]+[cyl(78.6, 7, (0, 0, -.6))]), 'steel'); s.part('window_glass', cyl(78, 6), 'glass')
s.part('actuator_piston', lat((0, 1862.7), (60, 1862.7), (60, 1789), (79.9, 1789), (79.9, 1950), (76, 1950), (76, 1958), (79.9, 1958), (79.9, 1967), (76, 1967), (76, 1975), (79.9, 1975), (79.9, 1983), (64, 2014), (58, 2018), (43.2, 2018), (43.2, 1912), (0, 1908)), 'ground', 'bore for the damper in its head, 110 deep')
s.part('actuator_piston_ring', tube(160, 152.6, 7.4, n=56)-box(16, 4, 20, (78, 0, 3)), 'cast', 'with a gap, 3.7 thick: can be opened over the piston')
s.part('actuator_cover', cut(lathe([(0, Q+1978), (37, Q+1978), (42.6, Q+1990), (42.6, Q+2003), (39, Q+2005), (39, Q+2047), (42.6, Q+2049), (42.6, Q+2120.6), (60, Q+2120.6), (60, Q+2155.4), (65, Q+2155.4), (65, Z_TOP-2), (63, Z_TOP), (0, Z_TOP)], 64), [cyl(38, 34, (0, 0, Z_TOP-33)), *[cyl(4.6, 100, (-50*cos(a), -50*sin(a), Q+2012+7*k), (cos(a), sin(a), 0)) for k, a in enumerate((0, 45, 90, 135))]]), 'steel', 'screwed plug that is also the damper: its nose stands 40 mm in the head of the closed piston; thread for the lifting eye')
s.part('vent_plug', cyl(37.9, 28, (0, 0, -28), c=1)-M.extrude(hexagon(19), 14).translate((0, 0, -13)), 'brass', 'closes the thread of the lifting eye')
s.part('port_oring', torus(33, 5.5), 'rubber'); s.part('port_stud', stud(20, 58, 34), 'black_bolt')

# ================================================================ exhaust bellows, in the exhaust frame
S0, S1 = EXH_CAGE_S, EXH_REC_S; F = EXH_FL
def bflange(LG=(45, 135, 210, 330), F=EXH_FL, r0=395): return cut(union(flange(F['od'], F['id'], F['t'], F['pcd'], F['n'], F['d']).rotate((180, 0, 0)), tube(608, 577, 72, n=72), *[plate(poly([(r0, -48), (440, -48), (478, -34), (490, 0), (478, 34), (440, 48), (r0, 48)]), 30, 2, at=(0, 0, 6)).rotate((0, 0, a)) for a in LG]), [cyl(35, 80, pol(452, a, -10)) for a in LG])
s.part('bellows_flange', bflange(F=FC, r0=334), 'forged')
s.part('bellows_flange_outer', bflange((-45, -135, -210, -330)), 'forged')
def ply(k):
    t = 1.4; o = (k-1)*2.3-.7; n = 9; L0, L1 = S0+80, S1-80; w = (L1-L0)/n; P = [(308, S0+62)]
    for i in range(n*10+1): q = i/10; P.append((308+20*(1-math.cos(2*math.pi*q)), L0+q*w))
    P.append((308, S1-62)); P = np.array(P); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; N_ = np.c_[T[:, 1], -T[:, 0]]; a, b = P+N_*o, P+N_*(o+t); a[:, 1] = np.clip(a[:, 1], S0+44, S1-62); b[:, 1] = np.clip(b[:, 1], S0+44, S1-62)
    return lathe([tuple(x) for x in a]+[tuple(x) for x in b[::-1]], 72)
for k in range(3): s.part(f'bellows_ply_{k+1}', ply(k), 'steel')
s.part('bellows_liner_sleeve', lathe([(216, S0+4), (287.3, S0+4), (287.3, S0+12), (222, S0+12), (284, S0+560), (280, S0+560)], 72), 'stainless', 'widens the way of the gas from 430 to 560, 6 degrees a side: ours')
s.part('exhaust_gasket', tube(F['pcd']-2*F['d'], F['id']+2, 3, (0, 0, -1.5), n=64), 'gasket')
s.part('cage_flange_gasket', tube(610, FC['id']+2, 3, (0, 0, -1.5), n=64), 'gasket'); s.part('cage_flange_bolt', hexbolt(20, 64), 'black_bolt', '21 of thread in the cage: screwed back it is free before its head meets the bellows')
s.part('exhaust_flange_bolt', hexbolt(24, 106), 'black_bolt'); s.part('exhaust_flange_nut', nut(24), 'black_bolt')
s.part('bellows_tie_bar', union(cyl(32, S1-S0-100, (0, 0, S0+50)), thread(34, 130).translate((0, 0, S0-40)), thread(34, 124).translate((0, 0, S1-130))), 'steel')
s.part('bellows_tie_nut', nut(34), 'zinc_bolt'); s.part('bellows_tie_washer', lathe([(18, 0), (38, 0), (38, 7), (24, 14), (18, 14)], 24), 'steel')

# ================================================================ dressings
def quilt(r0, r1, s0, s1, a0, a1, na, ns, puff=9, k=8):
    """sewn insulation mattress: part of a ring round Z, filled squares bulging between the seams"""
    na, ns = na*k, ns*k; puffed = lambda n_: 1-(1-np.abs(np.sin(np.pi*np.arange(n_+1)/k)))**3; A, Z = np.linspace(a0, a1, na+1), np.linspace(s0, s1, ns+1); fa, fz = puffed(na), puffed(ns); V = []
    ea = np.minimum(1, np.minimum(np.arange(na+1), na-np.arange(na+1))/2.); ez = np.minimum(1, np.minimum(np.arange(ns+1), ns-np.arange(ns+1))/2.)
    for side in (0, 1):
        for i, x in enumerate(A):
            for j, z in enumerate(Z):
                e = (r1-r0)*.3*(1-min(ea[i], ez[j])**.6); r = r1+puff*fa[i]*fz[j]-e if side else r0+e*.6; V.append((r*cos(x), r*sin(x), z))
    n = ns+1; m = (na+1)*n; F = []; q = lambda i, j, s_: s_*m+i*n+j
    for i in range(na):
        for j in range(ns):
            F += [(q(i, j, 1), q(i+1, j, 1), q(i+1, j+1, 1)), (q(i, j, 1), q(i+1, j+1, 1), q(i, j+1, 1)), (q(i, j, 0), q(i+1, j+1, 0), q(i+1, j, 0)), (q(i, j, 0), q(i, j+1, 0), q(i+1, j+1, 0))]
    for i in range(na): F += [(q(i, 0, 0), q(i+1, 0, 0), q(i+1, 0, 1)), (q(i, 0, 0), q(i+1, 0, 1), q(i, 0, 1)), (q(i, ns, 0), q(i+1, ns, 1), q(i+1, ns, 0)), (q(i, ns, 0), q(i, ns, 1), q(i+1, ns, 1))]
    for j in range(ns): F += [(q(0, j, 0), q(0, j, 1), q(0, j+1, 1)), (q(0, j, 0), q(0, j+1, 1), q(0, j+1, 0)), (q(na, j, 0), q(na, j+1, 1), q(na, j, 1)), (q(na, j, 0), q(na, j+1, 0), q(na, j+1, 1))]
    return solid(np.array(V), np.array(F))
bm_ = quilt(349, 402, S0+68, S1-68, 1, 179, 12, 5, 7)-cyl(702.8, 2000, (0, 0, 0), n=144); s.part('bellows_mattress_half', bm_, 'lagging', 'laced round the bellows, taken off for inspection')
def skin(g, a, z, d=16):
    """how far out a flat foot of diameter d can be pressed on the quilt g at angle a and height z"""
    T = radial(0, a, z); c = g ^ cyl(d, 900, (0, 0, 0)).transform(T[:3]); return c.transform(np.linalg.inv(T)[:3]).bounding_box()[5] if c.volume() > 2000 else 0      # 0: no quilt there
s.part('mattress_hook', union(cyl(16, 3, c=.6), cyl(5, 14, (0, 0, 2)), cyl(13, 3, (0, 0, 14), c=.6)), 'stainless')
HK = [S0+92+k*52 for k in range(9)]; zig = []                      # lacing across the seam, seen from outside: from hook to hook
HA = 4.5; HR = [skin(bm_, HA, z) for z in HK]      # the hooks stand on the two halves, left and right of the seam
for k, z in enumerate(HK): zig += [(HR[k]+9.5, 180-(HA-.55)*(1 if k % 2 else -1), z)]
s.part('mattress_wire', sweep([pol(r, a, z) for r, a, z in zig], 2.6, 4, n=6), 'stainless')
s.part('stroke_sensor_body', union(cyl(22, 178, (0, 0, -176)), M.extrude(hexagon(60), 20).translate((0, 0, .3)), cyl(40, 70, (0, 0, 20), c=2), M.extrude(hexagon(34), 16).translate((0, 0, 90)), cyl(24, 26, (0, 0, 106), c=2)), 'stainless')
s.part('safety_valve_body', union(M.extrude(hexagon(38), 18), cyl(20, 16, (0, 0, -15)), cyl(34, 60, (0, 0, 18), c=2), M.extrude(hexagon(30), 14).translate((0, 0, 78)), cyl(10, 12, (0, 0, 92)), cyl(18, 34, (0, 0, 34), 'x')), 'brass')
s.part('drain_cock', union(M.extrude(hexagon(26), 14), cyl(12, 14, (0, 0, -13)), cyl(24, 40, (0, 0, 14)), sphere(30, (0, 0, 34)), cyl(11, 50, (0, 0, 34), 'x'), box(80, 14, 4, (30, 0, 60), 1), cyl(9, 28, (0, 0, 34))), 'brass')
s.part('pipe_nipple_16', union(cyl(13.5, 12, (0, 0, -11)), M.extrude(hexagon(27), 12), cyl(22, 6, (0, 0, 12)), M.extrude(hexagon(30), 16).translate((0, 0, 18)))-cyl(10, 90, (0, 0, -20))-cyl(12.4, 20, (0, 0, 27.6)), 'steel')

# ================================================================ pipes of one cylinder: laid once, copied to the other thirteen
OD_HT = 89; FT = {89: dict(od=200, pcd=160, t=18, n=8, d=16)}      # as in pipes.py
def one_cylinder():
    # ---- cooling water: from the top of the jacket to the outlet main
    y0 = -388.4; s.joint((0, y0, 9545), (0, 1, 0), 0, dict(od=160, pcd=120, t=16, n=6, d=14), id=80, single=True) if 0 else None
    W = [(0, -434.2, 9545), (0, -486, 9545), (815, -486, 9504), (870, -448, 9400), (870, -448, 9080), (870, -420, 8930), (1055.4, -420, 8930)]; W1 = [W[0], W[1], (289, -486, 9545-45*289/905)]; W2 = [(381, -486, 9545-45*381/905)]+W[2:]
    fw = lambda t: cut(cyl(160, t, c=1.5), [cyl(80, 60, (0, 0, -9))]+[cyl(16, 60, pol(62, q, -9)) for q in range(30, 390, 60)])
    s.part('water_outlet_neck', union(fw(16), lathe([(40, 15), (46.4, 15), (44.5, 34), (44.5, 43.6), (40, 43.6)], 32)), 'cast_paint'); s.part('water_outlet_gasket', cut(tube(158, 81, 2), [cyl(16, 60, pol(62, q, -9)) for q in range(30, 390, 60)]), 'gasket')
    T = radial(388.2, 270, 9545); s.put('water_outlet_gasket', T=T); T = radial(390.4, 270, 9545); s.put('water_outlet_neck', T=T); s.bolted(14, [T@mat((0, 0, 16.2))@q for q in ring(6, 62, a0=30)], L=36)
    s.part('water_outlet_pipe', sweep(W2, OD_HT, 110, OD_HT-9, n=28), 'paint_green'); s.put('water_outlet_pipe'); s.part('water_outlet_elbow', sweep(W1, OD_HT, 110, OD_HT-9, n=28), 'paint_green'); s.put('water_outlet_elbow'); f = FT[89]
    hb = lambda: union(cut(flange(f['od'], 80, f['t'], f['pcd'], f['n'], f['d'], rf=2), []), lathe([(44.7, -46), (47, -46), (62, -17.5), (40, -17.5), (40, -40), (44.7, -44)], 36))
    s.part('flange_89', hb(), 'paint_green'); s.put('flange_89', T=aim((1100, -420, 8930), (1, 0, 0)))                                      # PORT to ht_out: the other flange, gasket and bolts are `pipes`
    s.part('flange_gasket_89', tube(126, 82, 2.6, (0, 0, -1.3)), 'gasket')
    p = bend(W, 110)
    for x in (335, ):                                                                                                                # joint, so that the elbow can be taken away with the cage
        c = np.array((x, -486, 9545-45*x/905)); d = np.array((905, 0, -45.)); d /= np.linalg.norm(d); T = aim(c, d); s.put('flange_89', T=T@mat((0, 0, -1.4))); s.put('flange_89', T=T@mat((0, 0, 1.4), (180, 0, 0))); s.put('flange_gasket_89', T=T)
        s.bolted(16, [T@mat((0, 0, 19.6))@q for q in ring(8, 80, a0=22.5)], L=52); s.many(s.kind('nut_m16', lambda: nut(16), 'zinc_bolt'), [T@mat((0, 0, -19.6), (180, 0, 0))@q for q in ring(8, 80, a0=22.5)])
    s.part('weld_ring_89', torus(45.5, 7, n=36), 'paint_green')
    for c, d in (((745, -486, 9508.0), (905, 0, -45)), ((870, -448, 9200), (0, 0, 1)), ((870, -448, 9100), (0, 0, 1))): s.put('weld_ring_89', at=c, to=d)
    s.part('weldolet', lathe([(12, -7), (22, -7), (19, 22), (12, 22)], 20)-cyl(89, 100, (-50, 0, -41.4), (905, 0, -45)), 'paint_green'); s.put('weldolet', at=(480, -486, 9565)); s.thermometer((480, -486, 9575.1), L=170)
    s.put('weldolet', at=(680, -486, 9555)); s.part('vent_valve', union(M.extrude(hexagon(24), 14), cyl(16, 30, (0, 0, 14)), sphere(28, (0, 0, 40)), cyl(9, 60, (0, 0, 40)), cyl(12, 44, (0, 0, 40), 'x'), box(8, 74, 8, (0, 0, 98), 2)), 'brass'); s.put('vent_valve', at=(680, -486, 9577))
    zp_ = 9545-45*560/905; h_ = zp_-44.5-Z_COVER1-.6       # a stand on the cover carries it, clear of the nuts
    s.part('water_pipe_stand', cut(union(box(130, 100, 12, (0, 0, 6), 2), box(8, 64, h_-10, (0, 0, h_/2+4)), box(56, 8, h_-10, (0, 0, h_/2+4)), box(60, 118, 14, (0, 0, h_-7), 2), *[xz([(q*3, 10), (q*34, 10), (q*3, 90)], -4, 4) for q in (-1, 1)], box(50, 60, 24, (0, 0, h_+1))), [cyl(89.8, 140, (-70, 0, h_+44.7+70*45/905), (905, 0, -45)), *[cyl(11, 40, (0, q*50, h_-20)) for q in (-1, 1)], *[cyl(14, 40, (q*50, 0, -9)) for q in (-1, 1)]]), 'paint_green')
    s.put('water_pipe_stand', at=(560, -486, Z_COVER1+.5)); s.bolted(12, [mat((560+q*50, -486, Z_COVER1+12.8)) for q in (-1, 1)], L=30)
    s.part('pipe_u_bolt_89', union(sweep([(0, 50*cos(a), 44.7+50*sin(a)) for a in range(0, 181, 15)], 10, 0, n=10), *[thread(10, 78).translate((0, q*50, -32)) for q in (-1, 1)]), 'zinc_bolt'); s.put('pipe_u_bolt_89', at=(560, -486, Z_COVER1+.5+h_)); s.many(s.kind('nut_m10', lambda: nut(10), 'zinc_bolt'), [mat((560, -486+q*50, Z_COVER1+.5+h_+(.3 if u else -14.3)), (0 if u else 180, 0, 0)) for q in (-1, 1) for u in (0, 1)])
    # ---- valve block for the spring air, distributor for the leak oil: machined blocks on the barrel's pads
    a, z, w, h, d = BLK['air']; T = radial(232.4, a, z); s.part('spring_air_block', cut(union(box(w, h, 26.6, (0, 0, 13.3), 2), cyl(40, 20, (0, -h/2, 10.4), (0, -1, 0)) if 0 else box(44, 20, 24, (-30, h/2+8, 13), 2)), [cyl(d-6, 60, (0, 0, -5)), cyl(20.4, 50, (-30, h/2-28, 12.5), 'y'), cyl(14, 40, (-34, -30, 8)), cyl(16.4, 40, (-w/2-9, 26, 13), 'x'), cyl(14, h/2-52, (-30, 26, 12.5), 'y'), cyl(14, 40, (0, 0, 12.5), (-30, 26, 0)), cyl(3, 46, (0, 0, 13), (-34, -30, 0), n=10)]+[cyl(12.5, 60, (x*(w/2-11), y*(h/2-11), -5)) for x in (-1, 1) for y in (-1, 1)]), 'steel', 'holds the non-return valve and the shut-off of the spring air, and the orifice of the sealing air')
    s.put('spring_air_block', T=T); s.bolted(12, [T@mat((x*(w/2-11), y*(h/2-11), 26.8)) for x in (-1, 1) for y in (-1, 1)], L=46, head='cap')
    s.part('non_return_valve_cap', union(M.extrude(hexagon(30), 16), cyl(24, 6, (0, 0, 16)), cyl(20, 30, (0, 0, -29))), 'brass'); s.put('non_return_valve_cap', T=T@mat((-30, h/2+18.3, 12.5), (-90, 0, 0)))
    s.part('shut_off_spindle', union(M.extrude(hexagon(22), 12), cyl(10, 40), cyl(16, 30, (0, 0, -29))), 'stainless'); s.part('shut_off_lever', cut(union(cyl(24, 12), hull(cyl(16, 8, (0, 0, 2)), cyl(20, 8, (0, 96, 2)))), cyl(10, 40, (0, 0, -5))), 'paint_red'); S_ = T@mat((-w/2-.3, 26, 13), (0, -90, 0)); s.put('shut_off_spindle', T=S_); s.put('shut_off_lever', T=S_@mat((0, 0, 22), (0, 0, -38)))
    a, z, w, h, d = BLK['drain']; T = radial(232.4, a, z); s.part('leak_oil_block', cut(union(box(w, h, 26.6, (0, 0, 13.3), 2), cyl(62, 22, (0, -30, 20), c=2)), [cyl(d, 60, (0, 28, -5)), cyl(44, 40, (0, -30, 8)), cyl(12, 40, (0, -20, 14), 'y')]+[cyl(12.5, 60, (x*(w/2-11), y*(h/2-11), -5)) for x in (-1, 1) for y in (-1, 1)]), 'steel', 'leak-oil outlet with its sight glass')
    s.put('leak_oil_block', T=T); s.bolted(12, [T@mat((x*(w/2-11), y*(h/2-11), 26.8)) for x in (-1, 1) for y in (-1, 1)], L=46, head='cap')
    s.part('sight_glass_pane', cyl(43.4, 8), 'glass'); s.part('sight_glass_ring', cut(tube(62, 36, 8, c=1), [cyl(6, 30, pol(25.5, q, -9)) for q in range(0, 360, 60)]), 'brass'); s.part('sight_glass_oil', cyl(43, 5), 'oil'); s.put('sight_glass_oil', T=T@mat((0, -30, 8.3))); s.put('sight_glass_pane', T=T@mat((0, -30, 33.8))); s.put('sight_glass_ring', T=T@mat((0, -30, 42.3))); s.bolted(5, [T@mat((25.5*cos(q), -30+25.5*sin(q), 50.4)) for q in range(0, 360, 60)], L=14, head='cap')
    # ---- to the guide: sealing air and oil, thin pipes round the neck
    # sealing air: from the block's orifice, thin copper round the rim of the deck into the neck. Oil: from the ring space above the air piston, dosed to the guide. Bends of three diameters, a clip on the rim, a union at both ends
    q0 = (radial(232.4, 222, 10150)@np.array([-34, -30, 26.9, 1]))[:3]; u = np.array(rad(222)); v = np.array(rad(225)); g = q0+u*(436-math.hypot(*q0[:2])); e = np.array(pol(349.3+28, 225, AIR)); f_ = np.array(pol(436, 225, AIR)); s.put('pipe_nipple_16', T=aim(q0, u)); s.put('pipe_nipple_16', T=radial(349.3, 225, AIR))
    s.part('sealing_air_pipe', sweep([q0+u*28, g, (g[0], g[1], AIR+60), f_, e], 12, 38, 8, n=10), 'copper'); s.put('sealing_air_pipe'); r_ = np.array([g[0], g[1], 0])/math.hypot(g[0], g[1]); s.clamp((g[0], g[1], Q+1268), (0, 0, 1), 12, tuple(-r_*(math.hypot(g[0], g[1])-322.4)))
    u = np.array(rad(143)); q0 = np.array(pol(258.4+28, 143, 10378)); g = np.array(pol(430, 143, 10378)); e = np.array(pol(349.3+28, 135, OIL)); f_ = np.array(pol(430, 135, OIL)); s.put('pipe_nipple_16', T=radial(258.4, 143, 10378)); s.put('pipe_nipple_16', T=radial(349.3, 135, OIL))
    s.part('guide_oil_pipe', sweep([q0, g, (g[0], g[1], OIL+90), f_, e], 10, 32, 6, n=10), 'paint_green'); s.put('guide_oil_pipe'); s.clamp((g[0], g[1], Q+1268), (0, 0, 1), 10, tuple(-u*(430-322.4)))
    # ---- stroke sensor and its cable, to the junction box of `wiring` on the top platform
    a, z = OUTB['sensor'][:2]; s.put('stroke_sensor_body', T=radial(258.3, a, z)); e = np.array(pol(258.3+132, a, z)); u = np.array(rad(a))
    # ---- odds
    s.put('safety_valve_body', T=radial(349.3, 80, Q+1191, 90)); s.put('drain_cock', T=radial(349.3, 108, Q+1191, -90))
    s.put('drain_cock', T=radial(388.3, 218, 9560, -90)); s.thermometer(pol(387.2, 142, 9560), rad(142), 160)
    s.label(pol(237.2, 188, 10150), rad(188), 80, 60); s.label(pol(349.2, 160, 9330), rad(160), 90, 60); s.label((-146, -96.1, Q+1960), (0, -1, 0), 64, 40)
def bellows_mattress():
    with s.frame(T=TX):
        for q in (0, 180):
            s.put('bellows_mattress_half', rot=(0, 0, q)); s.put('mattress_wire', rot=(0, 0, q))
            for k, z in enumerate(HK): s.put('mattress_hook', T=radial(HR[k], 180+q-HA*(1 if k % 2 else -1), z))
BARE = (2, 8)                          # cylinders whose bellows blanket is off
arc = lambda x, y, rx, ry, a, b, n=9: [(x+rx*cos(q), y+ry*sin(q)) for q in np.linspace(a, b, n)]
DIG = {'0': [arc(23, 45, 23, 45, 90, 450, 21)], '1': [[(8, 72), (26, 90), (26, 0)]], '2': [arc(23, 66, 22, 24, 170, -30)+[(1, 0), (46, 0)]], '3': [arc(22, 68, 21, 22, 150, -90)+arc(22, 23, 24, 23, 90, -150)], '4': [[(34, 0), (34, 90), (0, 28), (47, 28)]],
       '5': [[(43, 90), (6, 90), (3, 50)]+arc(22, 28, 24, 28, 120, -145)], '6': [[(38, 86)]+arc(26, 30, 26, 60, 110, 180, 6)+arc(23, 28, 23, 28, 180, 540, 17)], '7': [[(0, 90), (46, 90), (16, 0)]], '8': [arc(23, 68, 19, 22, -90, 270, 17), arc(23, 23, 23, 23, 90, 450, 17)], '9': [[(8, 4)]+arc(20, 60, 26, 60, -70, 0, 6)+arc(23, 62, 23, 28, 0, 360, 17)]}
def digit(c): return M.extrude(reads(CS.batch_boolean([CS.batch_hull([circ(*p_, 13, 10), circ(*q_, 13, 10)]) for l in DIG[c] for p_, q_ in zip(l, l[1:])], m3.OpType.Add)), 1.6)
for c in DIG: s.part(f'number_{c}', digit(c), 'plastic_black')
s.part('number_plate', cut(plate(rrect(176, 136, 10), 3, .6), [cyl(9, 9, (x, y, -3)) for x in (-33, 33) for y in (-60, 60)]), 'paint_white'); s.part('number_plate_post', union(cyl(16, 27, (0, 0, 0)), box(24, 24, 4, (0, 0, 2)), box(24, 136, 13, (0, 0, 20.5))), 'steel')
def number(i):
    T = radial(263.2, 248, 10322); s.put('number_plate', T=T); t_ = str(NO(i)); w = 66*len(t_)-20; s.bolted(8, [T@mat((x, y, 3.2)) for x in (-33, 33) for y in (-60, 60)], L=16)      # into the bars of the two posts
    for k, c in enumerate(t_): s.put(f'number_{c}', T=T@mat((-w/2+66*(len(t_)-1-k), -45, 3.2)))
    for x in (-60, 60): s.put('number_plate_post', T=T@mat((x*.55, 0, -27.3)))
def joints():
    """what the neighbours meet (JOINTS.md); inside the frame of the cylinder"""
    s.port('spring_air', pol(259.0, 222, 10150), rad(222), 'pipes', 22, 'spring air in: alarm above 7.5 bar, engine stop below 4.5 bar; non-return valve and shut-off are in the block; the sealing air of the guide branches off inside')
    s.port('actuator_oil', pol(259.0, 160, 10378), rad(160), 'pipes', 22, 'lubricating and sealing oil to the air piston and the guide'); s.port('leak_oil', pol(259.0, 200, 10378), rad(200), 'pipes', 22, 'leak oil out, behind the sight glass')
    s.port('cooling_water_out', (1100, -420, 8930), (1, 0, 0), 'pipes', 89, 'flange 200 / 160, 8 x M16'); s.port('hydraulic_oil', ACT_PORT, PORT_DIR, 'fuel', 72, 'coupling face 176, bore 52, six M20 studs on 134, first at 30 degrees, with their nuts, for a flange 32 thick and a hub no wider than 98')
    s.port('exhaust_out', tuple(np.array(P0)+np.array(DIR)*S1), DIR, 'exhaust', 576, 'middle of the 3 mm gasket; bolts and gasket are here')
    e = np.array(pol(258.3+132, *OUTB['sensor'][:2])); s.port('stroke_sensor', tuple(e), rad(OUTB['sensor'][0]), 'wiring', 13, 'end of the connector')
with s.frame(at=(0, CYL[0], 0), cyl=1): one_cylinder()
ONE = [q for q in s.I if q[2] == 1]; s.I = []

# ================================================================ place it
for i in range(N):
    s.I += [(n, mat((0, CYL[i]-CYL[0], 0))@T, i+1) for n, T, _ in ONE]
    lift = VLIFT[i]*1000
    with s.frame(at=(0, CYL[i], 0), cyl=i+1):
        joints()
        s.put('valve_cage'); s.put('cage_cover_seal', at=(0, 0, ZC+3.3))
        for a in STUDS: s.put('cage_stud', at=pol(R_STUD, a, 9199)); s.put('cage_stud_washer', at=pol(R_STUD, a, 9199.2)); s.put('cage_stud_nut', at=pol(R_STUD, a, 9211.4), rot=(0, 0, a)); s.put('cage_stud_cap', at=pol(R_STUD, a, 9295.8))
        for T in CORE: s.put('core_hole_gasket', T=T); s.put('core_hole_cover', T=T@mat((0, 0, 1.8))); s.bolted(14, [T@mat((0, 0, 15.8))@q for q in ring(6, 58, a0=30)], L=32, mat_='cast_paint')
        for a in (0, 180): s.put('water_transfer_piece', at=pol(396, a, ZC+1)); s.put('water_transfer_oring', at=pol(396, a, ZC+12)); s.put('water_transfer_oring', at=pol(396, a, ZC+30))
        s.put('seat_ring', at=(0, 0, ZS)); s.put('seat_oring', at=(0, 0, ZS+85.5)); s.put('seat_gasket', at=(0, 0, ZS+102.9))
        s.put('guide_bush'); s.put('sealing_air_ring'); s.put('stem_seal', at=(0, 0, Q+1200)); s.put('stem_seal_ring'); s.bolted(12, [mat(pol(92, a, Q+1240.3)) for a in range(0, 360, 45)], L=84)
        with s.frame(at=(0, 0, ZS-lift)):
            s.put('valve_spindle'); s.put('stem_chrome_layer'); s.put('vane_wheel', at=(0, 0, 380)); s.put('air_spring_piston'); s.put('spindle_cone_half'); s.put('spindle_cone_half', rot=(0, 0, 180)); s.put('spindle_clamp_ring', at=(0, 0, z_(1521.2)))
            s.many(s.kind('spindle_clamp_screw', lambda: hexbolt(16, 76), 'black_bolt'), [mat(pol(76, a, z_(1560.4))) for a in range(0, 360, 60)]); s.put('stroke_target_cone', at=(0, 0, z_(1560.4)))
            for z in (1441.3, 1462.3): s.put('air_piston_ring', at=(0, 0, z_(z)), rot=(0, 0, 70+8*(z-1441)))
        with s.frame(at=(0, 0, 4.5-lift+(ZS-Q-49.5))): s.put('actuator_piston'); s.put('actuator_piston_ring', at=(0, 0, Q+1950.3)); s.put('actuator_piston_ring', at=(0, 0, Q+1967.3))
        s.put('air_cylinder_oring', at=(0, 0, Q+1224.2)); s.put('air_spring_cylinder'); s.bolted(16, [mat(pol(202, a, Q+1273.2)) for a in range(0, 360, 45)], L=82)
        s.put('actuator_cylinder'); s.bolted(30, [mat(pol(292, a, z+.2)) for a, z in AP], L=110); s.put('actuator_liner'); s.put('liner_clamp_ring'); s.bolted(12, [mat(pol(121, a, Q+1603.8), (180, 0, 0)) for a in range(20, 380, 45)], L=190); s.put('actuator_cover')
        T = radial(288.3, *WIN); s.put('window_ring', T=T); s.put('window_glass', T=T); s.bolted(10, [T@mat((0, 0, 15.2))@q for q in ring(6, 50, a0=30)], L=34, head='cap')
        s.put('vent_plug', at=(0, 0, Z_TOP-2)); s.put('port_oring', T=TP@mat((0, 0, -2.6))); s.many('port_stud', [TP@mat(pol(67, 30+60*k)) for k in range(6)]); s.many(s.kind('nut_m20', lambda: nut(20), 'black_bolt'), [TP@mat(pol(67, 30+60*k, 32.8), (0, 0, 30+60*k)) for k in range(6)])
        number(i); i in BARE or bellows_mattress()
        with s.frame(T=TX):
            s.put('cage_flange_gasket', at=(0, 0, S0+1.6)); s.put('exhaust_gasket', at=(0, 0, S1)); s.put('bellows_flange', at=(0, 0, S0+3.2)); s.put('bellows_flange_outer', at=(0, 0, S1-1.5), rot=(180, 0, 0)); s.put('bellows_liner_sleeve')
            for k in range(3): s.put(f'bellows_ply_{k+1}')
            Rc = ring(FC['n'], FC['pcd']/2, a0=180/FC['n']); s.many('cage_flange_bolt', [mat((0, 0, S0+43.4))@q for q in Rc])
            s.many('exhaust_flange_bolt', [mat((0, 0, S1-41.8), (180, 0, 0))@q for q in ring(20, F['pcd']/2, a0=9)]); s.many('exhaust_flange_nut', [mat((0, 0, S1+40.2))@q for q in ring(20, F['pcd']/2, a0=9)])
            for a in (45, 135, 210, 330):
                s.put('bellows_tie_bar', at=pol(452, a))
                for z, r in ((S0+8.8, 180), (S0+39.6, 0), (S1-37.8, 180)):
                    s.put('bellows_tie_washer', at=pol(452, a, z), rot=(r, 0, 0)); s.put('bellows_tie_nut', at=pol(452, a, z+(14 if r == 0 else -14)), rot=(r, 0, 0))
# faces a cutter has touched on the two castings; the rest keeps its paint over the cast skin
s.machined('valve_cage', cyl(700, 60, (0, 0, ZB-2)) ^ cyl(700, 44, (0, 0, ZB-2)), tube(897, 700, 5, (0, 0, ZC-1)), cyl(691, 2.4, (0, 0, ZD-1.2)), cyl(442, 30, (0, 0, Q+1220)), cyl(230, 60, (0, 0, Q+1176)), cyl(137, 330, (0, 0, Q+850)), xh(cyl(700, 3, (0, 0, 618.4))), *[cyl(2*r+1, 3, pol(386.5, a, z), rad(a)) for a, z, r in PAD], *[cyl(158, 3, (0, 0, -1.5)).transform(T[:3, :]) for T in CORE])
s.machined('actuator_cylinder', cyl(620, 2.4, (0, 0, ZA-.4)), cyl(445, 34, (0, 0, ZA)), cyl(222, 262, (0, 0, Q+1749)), cyl(400, 2.4, (0, 0, ZK-1.2)), box(3, 194, 278, (-184, 0, Q+2017.5)), cyl(151, 3, pol(286.6, *WIN), rad(180)), *[cyl(D+1, 4, pol(256, a, z), rad(a)) for a, z, D, d in OUTB.values()], *[box(w+2, h+2, 3, (0, 0, 232)).transform(radial(0, a, z)[:3, :]) for a, z, w, h, d in BLK.values()])
if 'cut' in sys.argv:
    import pickle; pickle.dump([(q[0], [np.array(c) for c in solid(*s.P[q[0]][:2]).transform(q[1][:3]).rotate((90, 0, 0)).slice(0).to_polygons()]) for q in s.I if q[2] == 1], open(os.path.expanduser('~/scratch/cvf/cut.pkl'), 'wb')); sys.exit()
if 'dry' in sys.argv: print({k: round(solid(*v[:2]).volume()*7.85e-6*(sum(1 for q in s.I if q[0] == k and q[2] == 1)), 1) for k, v in s.P.items() if solid(*v[:2]).volume() > 6e5}, len(_p), len(_a)); sys.exit()
s.drill(skip=('nut_*', 'pipe_u_bolt_*'))
s.save()
if __name__ == '__main__' and 'v' in sys.argv: print([(round(q.volume()/1e6, 2)) for q in _p[:6]], 'cage parts;', [(round(q.volume()/1e6, 2)) for q in _a[:4]], 'actuator;', {k: len(v[1]) for k, v in sorted(s.P.items(), key=lambda t: -len(t[1][1]))[:14]})
