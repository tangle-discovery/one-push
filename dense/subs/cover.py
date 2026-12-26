"""COVER: the 14 cylinder covers with their studs, starting air, relief and indicator gear, water outlets.
Published: cover 1650 x 1650 x 570, 6890 kg, eight elastic studs, bore cooled forged steel, three injectors. Everything marked A is assumed."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kit import *; from layout import *; from seats import let_in, engrave, pierce
s = Sub('cover')
ZT, Z0 = Z_COVER1, Z_LINER1+2.4                       # cover top; cover joint face, on a 2 mm soft-iron ring
SL = 118.54/239; ZW = Z_LINER1+96                     # slope of the combustion cone and its foot (CAD, from the compression ratio)
R_BORE, R_BORE2, R_NECK, Z_NECK = 317.2, 348.6, 652.5, 8690; ZLEDGE = 8765       # ledge on which the valve seat stands: the cage presses the seat down on it
def pol(a, r, z=0): return np.array([r*cos(a), r*sin(a), z], float)
def tilted(a, r, z, t):
    """a frame on the cover at angle a, radius r, height z, leaning outward by t degrees; local X points outward, Y tangentially"""
    rad, tan, up = pol(a, 1), pol(a+90, 1), np.array([0, 0, 1.]); w = rad*sin(t)+up*cos(t); T = np.eye(4); T[:3, 0], T[:3, 1], T[:3, 2], T[:3, 3] = rad*cos(t)-up*sin(t), tan, w, pol(a, r, z); return T
def on(T, p): return (T@np.r_[np.array(p, float), 1])[:3]
def by(sol, T): return sol.transform(T[:3, :])
def ngon(r, n, a0): return [(r*cos(a0+360*i/n), r*sin(a0+360*i/n)) for i in range(n)]
SQ = [(x, y) for x in (-1, 1) for y in (-1, 1)]
STUDS = [STUD_A0+45*k for k in range(8)]
INJ = [(a, tilted(a, 375, 8706, 14)) for a, _ in INJECTOR]          # tip; axis leans 14 degrees outward, top end at radius 542, Z 9376
SV = tilted(210, 540, ZT-26, 14); RV = tilted(330, 540, ZT-20, 15)  # A: starting and relief valve seats, machined square to their axes
IC = (0, 575); OUTL = (313, 482)                                    # indicator cock (angle 90); water outlet elbow
EYES = [(-564, -82), (640, 0)]; SENS = (-285, 500)
OCT = COVER_R/cos(22.5); IBZ = 418; CSTUD = (60, 120, 240, 300)     # seat of the injector bush along the injector axis; the four hold-down studs of the valve cage, M72 on radius 400

# ================================================================ the cover itself
JB = [11.25+22.5*k+(4 if k % 2 else -4) for k in range(16)]
def ang48(i):
    a = 7.5*i+3.75
    for q in (30, 150, 270):
        d = (a-q+180) % 360-180
        if abs(d) < 8: a = q+math.copysign(8, d)
    return a
FLP = [(pol(a, COVER_R)+pol(a+90, q)+[0, 0, 8764], tuple(pol(a, 1))) for a in (90, 135, 180, 225, 270) for q in (-250, -125, 0, 125, 250)]      # distribution drillings, closed by plugs on the flanks (A)
def bore48(i, d=22): a = ang48(i); p, q = pol(a, 338, 8786), pol(a, 675, 8786-SL*337); return cyl(d, float(np.linalg.norm(q-p)), tuple(p), tuple(q-p), n=14)
FEET = [(510, -486), (610, -486)]+[(-635, -113), (-635, -47)]
def flank_bores():
    """what the small pipes on the flank tap (ours): vent and drain of the water ring round the valve seat, tell-tale of the gap round the valve cage, drain of the top face; led past the injector at 150 degrees"""
    f = lambda y: (-765+((765+y)*math.sqrt(.5)-COVER_R)*math.sqrt(.5), y-((765+y)*math.sqrt(.5)-COVER_R)*math.sqrt(.5)); L = []
    for y, z, a, r, z1, d in ((610, 9040, 131, 338, 8862, 14), (790, 8965, 124, 338, 8800, 14), (565, 8990, 137, 344, 8936, 14)):
        q = np.array([*f(y), z]); e = np.array([*pol(a, r)[:2], z1]); u = (q-e)/np.linalg.norm(q-e); L.append(cyl(d, float(np.linalg.norm(q-e))+20, tuple(e), tuple(u), n=14))
    x, y = f(655); L += [cyl(20, 66, (x+46, y-46, 9082), (-1, 1, 0), n=16), cyl(20, ZT-9072, (x+40, y-40, 9074), n=16)]
    return L
def cover():
    pr = [(485, Z0), (650, Z0), (R_NECK, Z0+2.5), (R_NECK, Z_NECK), (866, Z_NECK), (882, Z_NECK+16), (882, ZT-24), (860, ZT-2), (853, ZT), (464, ZT), (461, ZT-3), (453, ZT-3), (450, ZT), (351, ZT), (R_BORE2, ZT-2.5), (R_BORE2, 8923.5), (R_BORE+3, 8923.5), (R_BORE, 8920), (R_BORE, ZLEDGE), (300, ZLEDGE), (300, ZW+SL*180), (470, ZW+SL*10), (481, ZW-5), (485, ZW-22)]
    c = lathe(pr, 96) ^ M.extrude(poly(ngon(OCT, 8, 22.5)), 700).translate((0, 0, ZT-650)); t = []
    for a in STUDS: x, y, _ = pol(a, STUD_PCR); t += [cyl(113, 700, (x, y, ZT-600)), cyl(176, 20, (x, y, ZT-4), n=40)]
    t += [bore48(i) for i in range(48)]+[cyl(35.6, 14, tuple(pol(ang48(i), R_NECK+1.4, 8786-SL*(R_NECK+1.4-338))), tuple(pol(ang48(i), 1, -SL)), n=16) for i in range(48)]+[tube(690, 2*R_BORE-4, 92, (0, 0, 8778))]      # 48 slanted cooling bores, from the guide jacket up along the flame side to the ring space round the valve seat; the drill jig moves those aside that would meet an injector
    for a, T in INJ: t += [by(union(cyl(37, 90, (0, 0, -60)), cyl(49.5, 40, (0, 0, 18)), cyl(72, 130, (0, 0, 43.5)), cyl(94, 300, (0, 0, 150)), cyl(132, 300, (0, 0, IBZ)), *[cyl(.94*24+.1, 340, (0, w*84, 355)) for w in (-1, 1)]), T)]
    for q in (0, 180): t += [cyl(38, 330, (396*cos(q), 0, 8806)), cyl(38, 60, (396*cos(q), 0, 8830), (-cos(q), 0, 0))]      # water on to the valve cage, under the two transfer pieces of `valve`
    t += [cyl(.94*72+.1, 105, pol(q, 400, ZT-100)) for q in CSTUD]      # the kit draws a stud at 0.94 of its size below the seat: that is the size of its tapped hole
    t += [by(cyl(98, 460, (0, 0, -480)), SV), by(cyl(130, 330, (0, 0, -300)), SV), by(tube(151, 129, 5, (0, 0, -1.7)), SV), by(plate(rrect(206, 206, 30), 200), SV)]
    t += [by(cyl(34, 460, (0, 0, -480)), RV), by(cyl(66, 330, (0, 0, -260)), RV), by(plate(rrect(174, 174, 27), 200), RV)]
    for d, L, T, q in ((24, 70, SV, 74), (20, 60, RV, 62)): t += [by(cyl(.94*d+.1, L, (x*q, y*q, -L)), T) for x, y in SQ]
    t += [cyl(12, 520, (0, 440, 8640), (0, 135, 494)), cyl(50, 60, (*IC, ZT-45)), cyl(64, 20, (*IC, ZT-3))]                      # indicator bore, from the chamber wall up to the cock
    t += [cyl(100, 260, (*OUTL, ZT-235)), cyl(76, 320, tuple(pol(math.degrees(math.atan2(OUTL[1], OUTL[0])), 335, 8835)), (OUTL[0]*.49, OUTL[1]*.49, 78))]   # water outlet: down from the elbow, slanted to the ring space
    t += [cyl(16.1, 45, (OUTL[0]+81*cos(q), OUTL[1]+81*sin(q), ZT-44)) for q in range(22, 382, 45)]
    t += [cyl(49, 80, (x, y, ZT-79)) for x, y in EYES]+[cyl(47.6, 34, (460, -460, ZT-33)), cyl(24.4, 40, (*pol(190, 470)[:2], ZT-37))]+[cyl(22, 120, (*SENS, ZT-119)), cyl(44, 9, (*SENS, ZT-2))]
    t += [cyl(16.1, 40, (721*cos(q), 721*sin(q), Z_NECK-1)) for q in JB]
    t += [cyl(d+.2, L, (x, y, ZT-L+1)) for d, L, P in ((16, 34, [(-745, y+q) for y in (-105, 105) for q in (-20, 20)]), (12, 28, FEET), (10, 28, [(-493, -119), (-493, -41), (-780, 159), (-806, 159)])) for x, y in P]      # tapped holes for the feet on the cover: bar under the high-pressure pipes (`fuel`), water pipe (`valve`), three small pipes (`pipes`)
    t += [cyl(26.4, 130, tuple(p-np.array(u)*129), u) for p, u in FLP]+flank_bores()
    return cut(c, t)
CLIP8 = [(-746.1, 11), (-746.1, 51), (-734.1, -51), (-734.1, -11), (-497.4, -497.7), (-469.6, -469), (-413.5, 569.5), (-390.7, 536.6), (-122.3, -693.3), (-115.3, -653.9), (92, 657.2), (98, 696.8)]          # tapped M8, 15 deep: the clips of the injector leak pipe (`fuel`)
s.part('cylinder_cover', engrave(cover()-union(*[cyl(8.1, 40, (x, y, ZT-15), n=12) for x, y in CLIP8]), 'EXH', 60, (825, 0, 9010), (1, 0, 0), (0, 0, 1), 1.2), 'forged', 'forged steel, 1650 over flats, 570 high; 48 cooling bores')
s.part('injector_bush', cut(union(cyl(130, 24, (0, 0, IBZ+.3), c=2), cyl(112, 49.5, (0, 0, IBZ+.3), c=3)), cyl(94, 90, (0, 0, IBZ-5)), tube(134, 123, 4.2, (0, 0, IBZ+10))), 'bronze', 'bush in the mouth of the pocket: guides the injector collar, carries its seal ring'); s.part('injector_bush_ring', tube(131.6, 124, 3.6, (0, 0, IBZ+10.3)), 'rubber')
s.part('cover_joint_ring', lathe([(493, 0), (650, 0), (650, 2), (493, 2)], 96), 'steel', 'soft iron, 2 mm')
s.part('cooling_bore_plug', union(cyl(21.2, 26, (0, 0, -26), n=14), lathe([(0, 0), (17, 0), (17, 5), (14, 8), (0, 8)], 16))-M.extrude(hexagon(13), 9).translate((0, 0, 1))-cyl(7, 60, (0, 0, -30)), 'brass', 'screwed plug with a metering hole (A)')
def jacket():     # water guide jacket: a channel round the neck of the cover, bolted up under the flange
    b = lathe([(R_NECK+.5, 8570), (716, 8570), (721, 8575), (721, 8652), (706, 8662), (706, 8668), (738, 8668), (739, 8670), (739, Z_NECK-1), (R_NECK+30, Z_NECK-1), (R_NECK+30, 8660), (694, 8648), (694, 8596), (690, 8590), (R_NECK+.5, 8590)], 96)
    b = union(b, *[union(cyl(54, 52, (768, 0, 8558), c=2), box(70, 46, 38, (733, 0, 8590), 2)).rotate((0, 0, a)) for a in (45, 135, 225, 315)])      # lugs over the four transfer sleeves of the liner jacket
    t = [cyl(33.6, 9, (768, 0, 8557)).rotate((0, 0, a)) for a in (45, 135, 225, 315)]+[cyl(24, 40, (768, 0, 8560)).rotate((0, 0, a)) for a in (45, 135, 225, 315)]+[cyl(24, 95, (674, 0, 8590), 'x').rotate((0, 0, a)) for a in (45, 135, 225, 315)]
    t += [cyl(17.5, 40, (721*cos(q), 721*sin(q), 8655)) for q in JB]+[cyl(40, 109, (721*cos(q), 721*sin(q), 8560)) for q in JB]      # pockets open below: the screw drops out and a socket 24 gets on
    t += [tube(2*R_NECK+14, 2*R_NECK-6, 7, (0, 0, 8577), n=96), tube(2*(R_NECK+45), 2*(R_NECK+38), 5, (0, 0, Z_NECK-5), n=96)]; return cut(b, t)
s.part('flank_bore_plug', union(cyl(26, 34, (0, 0, -34), n=16), cyl(40, 3), M.extrude(hexagon(34), 11).translate((0, 0, 2.5))), 'zinc_bolt', 'closes a drilling of the cover')
s.part('water_guide_jacket', jacket(), 'cast_paint', 'cast ring that leads the water from the liner jacket to the 48 bores')
s.part('guide_jacket_o_ring', lathe([(R_NECK+.4+3+3*cos(q), 3.4+3.2*sin(q)) for q in range(0, 360, 45)], 96), 'rubber')
s.part('guide_jacket_face_ring', lathe([(R_NECK+41.5+2.8*cos(q), 2.4+2.4*sin(q)) for q in range(0, 360, 45)], 96), 'rubber')
s.part('jacket_bolt_m16', hexbolt(16, 50), 'zinc_bolt')

# ================================================================ studs, nuts, caps
STZ = 9308                                             # stud end (layout)
s.part('cover_stud', union(thread(STUD_D, 150, 6).translate((0, 0, STZ-150)), thread(STUD_D, 264, 6).translate((0, 0, 6786)), lathe([(0, 6780), (45, 6780), (46, 6786.5), (46, 7049.5), (48.5, 7052), (48.5, STZ-190), (49, STZ-149.5), (0, STZ-149.5)], 32))-cyl(24, 40, (0, 0, STZ-30))-cyl(20, 60, (0, 0, STZ-60)), 'steel', 'elastic stud, thread of pitch 6 at both ends')
s.part('stud_washer', tube(170, 111, 18, c=2, n=48), 'ground')
def hnut():       # round nut, its lower half the pressure ring of the jack: seam, tommy holes, bore for the oil nipple
    b = lathe([(50.75, 3), (53, 0), (81, 0), (84, 3), (84, 40), (81, 43), (81, 47), (84, 50), (84, 96), (80, 100), (80, 118), (75, 123), (53, 123), (50.75, 120)], 48)
    return cut(b, [cyl(17, 40, tuple(pol(a, 66, 72)), tuple(pol(a, 1)), n=12) for a in range(0, 360, 45)]+[cyl(16, 30, tuple(pol(0, 66, 24)), (1, 0, 0), n=12)])
s.part('hydraulic_stud_nut', hnut(), 'forged')
s.part('nut_oil_nipple', union(cyl(15, 20, n=12), M.extrude(hexagon(19), 9).translate((0, 0, 14)), lathe([(0, 22), (6, 22), (8, 26), (8, 32), (5.5, 34), (5.5, 40), (0, 40)], 14)), 'brass', 'quick coupling of the hydraulic nut')
s.part('nipple_dust_cap', lathe([(9, 0), (11, 0), (11, 16), (8, 19), (0, 19), (0, 14.5), (9, 14.5)], 14), 'plastic_red')
def cap():        # plain cap pressed from 2 mm sheet: 148 outside, flat top, 10 mm edge radius; stands on the nut, 7 mm clear of the stud end
    o = [(64+10*cos(q), 35+10*sin(q)) for q in range(0, 91, 15)]; n = [(64+8*cos(q), 35+8*sin(q)) for q in range(90, -1, -15)]
    return lathe([(72, 0), (74, 0)]+o+[(0, 45), (0, 43)]+n, 64)
s.part('stud_cap', cap(), 'steel', 'pressed-steel cap that protects the thread the tensioner grips')
s.part('stud_deck_seal', lathe([(52, 0), (66, 0), (66, 10), (59, 26), (52, 26)], 32), 'rubber')

# ================================================================ starting-air valve (local frame SV: Z along its axis, seat plane 0)
AIN, NECKL, PHI = 188, 150, 35                         # inlet neck: height, length, angle from outward
FA = dict(od=204, pcd=162, n=8, d=16, t=22); BRD = 114                       # A: compact 30 bar flanges
def sv_body():
    o = union(plate(rrect(196, 196, 26), 34, 2), cyl(128, 292, (0, 0, -292)), cyl(94, 128, (0, 0, -418)), lathe([(0, 30), (92, 30), (70, 50), (70, 214), (76, 222), (76, 246), (74, 248), (0, 248)]), cyl(126, NECKL-4, (0, 0, AIN), tuple(pol(PHI, 1))), aimed(flange(FA['od'], 100, FA['t'], FA['pcd'], 8, 16), tuple(pol(PHI, NECKL)+[0, 0, AIN]), tuple(pol(PHI, 1))),
        *[xz([(60, 32), (96, 32), (96, 40), (72, 120), (60, 120)], -5, 5).rotate((0, 0, a)) for a in (90, 180, 270)])
    i = [cyl(100, NECKL+30, (0, 0, AIN), tuple(pol(PHI, 1))), lathe([(0, -380), (24, -380), (24, -402), (32.5, -410.5), (32.5, -430), (0, -430)]), lathe([(0, -384), (24, -384), (44, -340), (44, 228), (0, 228)]), cyl(102, 40, (0, 0, 216))]
    return cut(o, i+[cyl(156, 40, (0, 0, 248.2))]+[cyl(26, 60, (x*74, y*74, -5)) for x, y in SQ]+[cyl(8.1, 30, (65.5*cos(a), 65.5*sin(a), 220)) for a in range(20, 380, 60)])
s.part('starting_valve_body', cut(sv_body(), [cyl(228, 900, (*pol(202.5, STUD_PCR)[:2], ZT+30)).transform(np.linalg.inv(SV)[:3, :])]), 'cast_paint', 'the rim is relieved where the jack of the cover stud beside it comes down'); s.part('starting_valve_seal_ring', tube(150, 131, 1.6), 'copper')
s.part('starting_valve_spindle', union(cyl(24, 640, (0, 0, -385)), lathe([(0, -424), (29, -424), (31, -420), (31, -410.6), (23, -402.6), (15, -392), (12, -375), (0, -375)])), 'ground')
s.part('starting_valve_guide', union(tube(87.6, 24.5, 26, (0, 0, -40)), tube(44, 24.5, 80, (0, 0, -80)))-union([cyl(14, 60, (32*cos(a), 32*sin(a), -60)) for a in range(30, 390, 60)]), 'bronze')
s.part('starting_valve_spring', spring(62, 9, 170, 7.5), 'steel'); s.part('starting_valve_spring_plate', union(tube(78, 24.6, 8, (0, 0, 156)), tube(40, 24.6, 61, (0, 0, 156))), 'steel')
s.part('starting_valve_piston', cut(cyl(101, 22, (0, 0, 218)), tube(106, 96.4, 5, (0, 0, 226)), cyl(24.4, 40, (0, 0, 210))), 'bronze'); s.part('starting_valve_piston_ring', tube(101.6, 97.2, 4.4, (0, 0, 226.3))-box(12, 3, 12, (50, 0, 228)), 'cast', 'with a gap, 2.2 thick: goes on over the piston')
s.part('starting_valve_locknut', nut(25, 16).translate((0, 0, 240.5)), 'steel')
s.part('starting_valve_top', cut(lathe([(0, 291), (0, 268), (50, 268), (50, 249), (76, 249), (76, 266), (73, 269), (56, 269), (52, 281), (24, 285), (24, 291)]), [cyl(9, 40, (65.5*cos(a), 65.5*sin(a), 240)) for a in range(20, 380, 60)]+[cyl(9, 40, (0, 0, 262))]), 'cast_paint')
s.part('stud_m24', stud(24, 58, 64), 'steel'); s.part('washer_m24', washer(24), 'steel'); s.part('nut_m24', nut(24), 'steel')
s.part('stud_m20', stud(20, 46, 54), 'steel'); s.part('washer_m20', washer(20), 'steel'); s.part('nut_m20', nut(20), 'steel')
for d, L in ((12, 30), (16, 40), (8, 22), (10, 20)): s.part(f'bolt_m{d}x{L}', hexbolt(d, L), 'zinc_bolt')
s.part('nut_m16', nut(16), 'zinc_bolt'); s.part('nut_m6', nut(6), 'zinc_bolt')
for k in ('nut_m6', 'nut_m16', 'nut_m20', 'nut_m24'): s.auto[k] = k
s.part('banjo_union', union(cyl(30, 16), M.extrude(hexagon(24), 10).translate((0, 0, 16)), cyl(18, 34, (0, 0, 8), 'x'), M.extrude(hexagon(24), 14).rotate((0, 90, 0)).translate((26, 0, 8))), 'zinc_bolt')

# ================================================================ relief valve (frame RV)
def rv_body():
    o = union(plate(rrect(166, 166, 24), 26, 2), cyl(64, 250, (0, 0, -250)), cyl(32, 160, (0, 0, -408)), lathe([(0, 24), (50, 24), (44, 36), (44, 70), (52, 78), (66, 78), (66, 90), (0, 90)]))
    return cut(o, cyl(18, 300, (0, 0, -420)), lathe([(9, -190), (22, -176), (22, 95), (0, 95), (0, -190)]), *[cyl(20, 60, (0, 0, 56), tuple(pol(a, 1)), n=16) for a in range(0, 360, 45)], *[cyl(22, 60, (x*62, y*62, -5)) for x, y in SQ])
s.part('relief_valve_body', rv_body(), 'bronze'); s.part('relief_valve_disc', union(lathe([(0, -194), (8, -194), (8.8, -189.6), (20, -177.6), (20, -160), (6, -150), (0, -150)]), cyl(12, 395, (0, 0, -155)), cyl(22, 7, (0, 0, 85.3))), 'stainless')
s.part('relief_valve_guard', cut(lathe([(38, 91), (65, 91), (65, 101), (46, 103), (46, 226), (40, 234), (22, 234), (22, 250), (13.1, 250), (13.1, 224), (36, 224), (36, 101), (38, 101)]), [plate(rrect(18, 100, 8), 60, 0, (0, 0, 164), tuple(pol(a, 1))) for a in range(0, 360, 60)]+[cyl(9, 30, (56*cos(a), 56*sin(a), 85)) for a in range(30, 390, 60)]), 'paint_red')
s.part('relief_valve_spring', spring(56, 10, 116, 6), 'steel'); s.part('relief_spring_plate', union(tube(68, 12.6, 7), tube(34, 12.6, 16)), 'steel')
s.part('relief_adjusting_screw', cut(union(thread(26, 50, 3), M.extrude(hexagon(24), 14).translate((0, 0, 48))), cyl(12.6, 20, (0, 0, -1))), 'brass'); s.part('relief_locknut', nut(27, 14), 'brass')
s.part('relief_seal_cap', lathe([(17, 0), (24, 0), (24, 44), (19, 52), (0, 52), (0, 46), (17, 46)], 20), 'brass'); s.part('seal_wire', sweep([(24, 0, 0), (49, 10, -30), (54, 14, -110), (56, 6, -128)], 1.6, 14, n=6), 'stainless'); s.part('lead_seal', cyl(13, 5, (47, 9, -34), 'x', 1), 'steel')

# ================================================================ indicator cock
CW = (0, -.6, .8)
s.part('cock_adapter', cut(union(cyl(48, 40, (0, 0, -40)), M.extrude(hexagon(60), 24).translate((0, 0, 3)), cyl(62, 3.1), cyl(36, 40, (0, 0, 27))), cyl(10, 130, (0, 0, -45))), 'steel')
s.part('indicator_cock', cut(union(cyl(46, 80, (0, 0, 60), c=3), cyl(38, 64, (0, 0, 100), 'y'), thread(36, 26, 3).rotate((-90, 0, 0)).translate((0, 60, 100)), cyl(42, 70, (0, 0, 118), CW), box(60, 26, 26, (0, 0, 81), 3)), cyl(10, 50, (0, 0, 55)), cyl(36.6, 8, (0, 0, 59.5)), cyl(12, 100, (0, 0, 100), 'y'), cyl(16.6, 100, (0, -38, 168), CW)), 'steel')
s.part('cock_spindle', cyl(16, 80, (0, -38, 168), CW)+cyl(11.7, 104, (0, -38, 168), CW), 'stainless')      # the thin end carries the nut of the handwheel
s.part('cock_gland_nut', M.extrude(hexagon(40), 18).transform(aim((0, -42.5, 174.7), CW)[:3, :])-cyl(16.6, 90, (0, -30, 158), CW), 'brass')
s.part('cock_handwheel', (handwheel(150)-cyl(16.4, 90, (0, 0, -45))).transform(aim((0, -84.8, 230.4), CW)[:3, :]), 'plastic_black'); s.part('cock_wheel_nut', nut(12).transform(aim((0, -92.72, 240.96), CW)[:3, :]), 'zinc_bolt')
s.part('cock_outlet_cap', lathe([(18.5, 0), (25, 0), (25, 24), (22, 28), (0, 28), (0, 22), (18.5, 22)], 20), 'brass'); s.part('cock_cap_chain', sweep([(27, 74, 98), (36, 50, 70), (32, 20, 62), (27, 0, 72)], 4, 12, n=6), 'brass')
def guard():      # flat-bar hoop that keeps a boot or a hoist chain off the wheel
    h = sweep([(-92, 0, 0), (-92, 0, 296), (92, 0, 296), (92, 0, 0)], 10, 60, shape=[(-20, -3), (20, -3), (20, 3), (-20, 3)]); f = [box(60, 44, 6, (x*112, 0, 3), 1) for x in (-1, 1)]; return cut(union(h, *f), [cyl(13, 20, (x*122, 0, -4)) for x in (-1, 1)])
s.part('cock_guard', guard(), 'paint_yellow')
s.part('drain_funnel', lathe([(8, 0), (9.7, 0), (9.7, 22), (38, 58), (38, 64), (35, 64), (8, 25)], 24), 'copper')

# ================================================================ water outlet
EH = 150; EX = OUTL[0]+140; W = 89; XV = EX+48                   # elbow height, flange face, valve
FW = dict(od=200, pcd=160, n=8, d=16, t=18)                      # the flange `pipes` uses for 89 pipes
def elbow():
    o = union(sweep([(0, 0, 4), (0, 0, EH), (134, 0, EH)], 97, 80), flange(200, 74, 20, 162, 8, 16).rotate((180, 0, 0)).translate((0, 0, 2)), flange(200, 74, 18, 160, 8, 16).rotate((0, 90, 0)).translate((140, 0, EH)), cyl(44, 66, (18, 0, EH+8)), box(60, 10, 54, (56, 0, 45), 2))
    return cut(o, sweep([(0, 0, 0), (0, 0, EH), (141, 0, EH)], 78, 80), cyl(20.6, 90, (18, 0, EH+8)))
s.part('cover_water_elbow', elbow(), 'cast_paint'); s.part('elbow_gasket', tube(133, 80, 2), 'gasket', 'ring inside the bolts, on the raised face of the elbow'); s.part('bolt_m16_in_cover', hexbolt(16, 60), 'zinc_bolt')
s.part('outlet_valve_body', cut(union(cyl(138, 44, (2, 0, 0), 'x'), cyl(46, 118, (24, 0, 0)), cyl(76, 10, (24, 0, 116))), cyl(88, 60, (-4, 0, 0), 'x'), cyl(16.6, 220, (24, 0, -60))), 'cast_paint', 'butterfly shut-off valve')
s.part('outlet_valve_liner', tube(87.4, 81, 47, (.5, 0, 0), 'x')-cyl(16.6, 220, (24, 0, -70)), 'rubber'); s.part('outlet_valve_disc', (cyl(80, 18, (15, 0, 0), 'x', 5)-cyl(16.4, 220, (24, 0, -110))).translate((-24, 0, 0)).rotate((0, 0, -60)).translate((24, 0, 0)), 'bronze'); s.part('outlet_valve_shaft', cyl(16, 185, (24, 0, -42)), 'stainless')
s.part('outlet_valve_quadrant', plate(poly([(0, 0)]+[(105*cos(a), 105*sin(a)) for a in range(-10, 101, 6)]), 5, 0, (24, 0, 126.5))+tube(44, 17, 5, (24, 0, 126.5))-union([cyl(8, 20, (24+92*cos(a), 92*sin(a), 120), n=10) for a in range(0, 91, 15)])-cyl(17, 20, (24, 0, 120)), 'galv')
turn_ = lambda b, a: b.translate((-24, 0, 0)).rotate((0, 0, a)).translate((24, 0, 0))     # about the valve spindle
s.part('outlet_valve_lever', turn_(union(box(210, 26, 8, (24+88, 0, 137), 2), cyl(34, 12, (24, 0, 133)), cyl(22, 80, (24+160, 0, 137), 'x', 3), box(40, 14, 8, (24+80, 0, 143), 1))-cyl(16.4, 40, (24, 0, 126)), 30), 'paint_red')
s.part('elbow_valve_bolt', hexbolt(16, 110), 'zinc_bolt')
XD, YD = 850, 590; OP = [(XV+2, OUTL[1], ZT+EH), (735, OUTL[1], ZT+EH), (XD, YD, ZT+EH), (XD, YD, 8930), (1010, 420, 8930), (1099, 420, 8930)]      # goes down outside the swing (270) of the lever of the shut-off valve that `pipes` has at Y 420
s.part('cover_outlet_pipe', sweep(OP, W, 90, W-10)-cyl(13, 30, (685, OUTL[1], ZT+EH+W/2-25)), 'paint_green')
s.part('outlet_pipe_flange', flange(200, W+.6, 18, 160, 8, 16), 'steel'); s.part('outlet_flange_weld', lathe([(W/2+.4, 0), (W/2+8, 0), (W/2+6, 4), (W/2+.4, 9)], 40), 'steel')
VTOP = ZT+EH+W/2
s.part('vent_boss', union(cyl(30, 13, (0, 0, -1)), M.extrude(hexagon(27), 14).translate((0, 0, 10)))-cyl(13, 60, (0, 0, -20)), 'steel')
s.part('vent_cock', union(cyl(24, 54, (0, 0, 24.5), c=2), sphere(38, (0, 0, 52)), M.extrude(hexagon(26), 14).translate((0, 0, 78)), cyl(16, 34, (0, 0, 52), 'y'))-cyl(13, 40.5, (0, 0, -1))-cyl(13, 40, (0, 0, 64.5)), 'brass', 'ball cock, drawn shut: the bore ends at the turned ball on both sides'); s.part('vent_cock_lever', union(box(12, 5, 92, (0, 36.8, 88), 1), cyl(20, 5, (0, 34.3, 52), 'y')), 'paint_red')
VPX, VX, VZ, VY_ = 685, 1510, 9180, 540                  # vent cock; the vent main of `pipes` (48 outside) over ht_out
s.part('vent_pipe', sweep([(VPX, OUTL[1], VTOP+92.5), (VPX, OUTL[1], VTOP+165), (VPX+150, VY_, VTOP+165), (VX, VY_, VTOP+90), (VX, VY_, VZ+45)], 18, 60, 13), 'copper')
s.part('vent_saddle', cut(union(tube(66, 48.8, 50, (0, -25, 0), 'y'), box(90, 40, 16, (0, 0, 0), 2), cyl(30, 40, (0, 0, 20)), M.extrude(hexagon(32), 14).translate((0, 0, 48))), cyl(48.8, 99, (0, -50, 0), 'y'), cyl(18.4, 40, (0, 0, 44)), cyl(12, 60, (0, 0, 0)), *[cyl(8.8, 40, (x*39, 0, -20)) for x in (-1, 1)]), 'brass', 'tapping clamp on the vent main'); s.part('bolt_m8x28', hexbolt(8, 28), 'zinc_bolt')
# ================================================================ lifting eyes, plates, insulation, sensor
def eye(d=48):
    r = lathe([(44+15*cos(q), 15*sin(q)) for q in range(0, 360, 36)], 32).rotate((90, 0, 0)).translate((0, 0, 72)); return union(r, lathe([(0, 0), (44, 0), (44, 12), (26, 24), (16, 40), (0, 40)], 28), cyl(d-1, 70, (0, 0, -70)))
s.part('cover_lifting_eye', eye(), 'paint_yellow'); s.part('lifting_hole_plug', cut(union(cyl(47, 30, (0, 0, -30)), cyl(70, 9, c=2)), M.extrude(hexagon(24), 14).translate((0, 0, -4))), 'zinc_bolt'); s.part('cover_dowel', union(cyl(24, 60, (0, 0, -36), c=3), cyl(9, 4, (0, 0, 23))), 'ground')
DIG = {'0': [[(0, 0), (4, 0), (4, 8), (0, 8), (0, 0)]], '1': [[(1, 6), (2.6, 8), (2.6, 0)]], '2': [[(0, 7), (.6, 8), (4, 8), (4, 4.4), (0, 1), (0, 0), (4, 0)]], '3': [[(0, 8), (4, 8), (4, 0), (0, 0)], [(1, 4), (4, 4)]], '4': [[(3.2, 0), (3.2, 8), (0, 2.6), (4.4, 2.6)]], '5': [[(4, 8), (0, 8), (0, 4.6), (4, 4.6), (4, 0), (0, 0)]], '6': [[(4, 8), (0, 8), (0, 0), (4, 0), (4, 4), (0, 4)]], '7': [[(0, 8), (4, 8), (1.4, 0)]], '8': [[(0, 0), (4, 0), (4, 8), (0, 8), (0, 0)], [(0, 4), (4, 4)]], '9': [[(0, 0), (4, 0), (4, 8), (0, 8), (0, 4), (4, 4)]]}
def digit(c, h, t=2):
    k = h/8; o = []
    for L in DIG[c]: o += [CS.batch_hull([CS.circle(.62*k, 10).translate((k*x, k*y)) for x, y in q]) for q in zip(L, L[1:])]
    return M.extrude(reads(CS.batch_boolean(o, m3.OpType.Add).translate((-2*k, -4*k))), t)
for c in DIG: s.part(f'number_{c}', digit(c, 110), 'plastic_black')
for c in DIG: s.part(f'stamp_{c}', digit(c, 44, .4), 'black_bolt')
s.part('number_plate', cut(plate(rrect(250, 180, 14), 3, .6), [cyl(9, 9, (x*112, y*77, -2)) for x, y in SQ]), 'paint_white'); s.part('screw_m8', capscrew(8, 14), 'zinc_bolt')
IH = (8712, ZT-34); WF = 2*COVER_R*sin(22.5)/cos(22.5); INS = 34           # clad insulation on the three flanks towards the exhaust receiver: filled boxes of folded sheet held together with buckles
def insul(a0, a1):       # a = 0: the end that faces the next cylinder is cut back, 30 mm of air between the two covers' corners
    h = IH[1]-IH[0]; w = WF-6; l, r = -w/2+(0 if a0 else 60), w/2-(0 if a1 else 60); o = plate(poly([(l, 0), (r, 0), (r+INS*math.tan(math.radians(a1)), -INS), (l-INS*math.tan(math.radians(a0)), -INS)]), h, 3)
    return union(o, *[box(w-60, 7, 12, (0, -INS-1, z), 2) for z in (52, h/2, h-52)])-union([cyl(26, 40, (x*230, -INS+2, 110), (0, -1, 0)) for x in (-1, 1)])
s.part('cover_insulation_front', insul(22, 22), 'cladding'); s.part('cover_insulation_side', insul(22, 0), 'cladding'); s.part('cover_insulation_side_2', insul(0, 22), 'cladding')
s.part('insulation_blanket', box(WF-40, 4, IH[1]-IH[0]-20), 'lagging'); s.part('insulation_pin', union(cyl(8, 8), cyl(24, 2.5, (0, 0, 7))), 'stainless')
s.part('buckle_base', union(box(30, 26, 3, (0, 0, 1.5), .5), cyl(7, 26, (-9, -13, 6), 'y')), 'stainless'); s.part('buckle_lever', union(box(46, 18, 3, (-16, 0, 11.5), .5), cyl(9, 18, (4, -9, 9), 'y')), 'stainless')
s.part('buckle_wire', sweep([(-30, -11, 2), (0, -11, 7), (36, -10, -1), (41, 0, -4), (36, 10, -1), (0, 11, 7), (-30, 11, 2)], 3, 5, n=6), 'stainless'); s.part('buckle_hook', union(box(24, 26, 3, (0, 0, 1.5), .5), box(5, 16, 11, (-4, 0, 5.5), 1)), 'stainless')
s.part('cover_temperature_sensor', union(cyl(20, 100, (0, 0, -100), n=16), M.extrude(hexagon(36), 18), cyl(24, 30, (0, 0, 16)), cyl(52, 34, (0, 0, 44), c=3), cyl(56, 8, (0, 0, 74), c=2), cyl(20, 34, (0, 0, 63.8), 'x')), 'stainless')

# ================================================================ starting-air main, branches
(MX, MZ, MD), JY = (-1505, 6390, 216), 320      # asked of the lead for MAINS['start_air']: at the height of the maker's connection 41, under the brackets of the upper platform, outside the tie rods
#            # axis; a flange pair 320 beyond every cylinder's centre
FM = fl(MD); FMN = f"flange_{MD:g}_{FM['od']}"
F_ = on(SV, pol(PHI, NECKL)+[0, 0, AIN]); D_ = SV[:3, :3]@pol(PHI, 1); BX = -700; C_ = F_+D_*((BX-F_[0])/D_[0]); BY = C_[1]; BM = -455     # BM: where the riser leaves the main, between the two rail brackets. branch: from the inlet flange F_ along D_ to the corner C_, then down at (BX, BY)
print('branch at', BX, round(BY), 'corner', C_.round())
DY = -120; YV0, YV1 = -1160, -740; FT = FA['t']; FLA = lambda: flange(FA['od'], 100, FT, FA['pcd'], 8, 16)
def spool(a, b, safety=False, drain=False):
    o = union(cyl(MD, b-a-3, (0, a+1.5, 0), 'y'), cyl(BRD, 204, (0, BM, 0)), FLA().translate((0, BM, 209)), weld([(57*cos(q), BM+57*sin(q), math.sqrt((MD/2)**2-(57*cos(q))**2)+1) for q in range(0, 361, 15)], 12), *([cyl(44, MD/2+16, (0, DY, 0), (0, 0, -1))] if drain else []))
    if safety: o = union(o, cyl(70, 160, (0, 30, 0)), cyl(104, 22, (0, 30, 150)), weld([(35*cos(q), 30+35*sin(q), math.sqrt((MD/2)**2-(35*cos(q))**2)+1) for q in range(0, 361, 20)], 9))-cyl(46, 200, (0, 30, 0))
    return cut(o, cyl(MD-24, b-a+9, (0, a-3, 0), 'y'), cyl(100, 260, (0, BM, 0)), *([cyl(18, 200, (0, DY, 0), (0, 0, -1))] if drain else []))
s.part('start_air_main_spool', spool(JY-PITCH, JY), 'paint_grey'); s.part('start_air_main_spool_gear_bay', spool(JY-PITCH-GAP, JY), 'paint_grey'); s.part('start_air_main_spool_end', spool(YV1, JY, False, True), 'paint_grey'); s.part('start_air_main_spool_last', spool(JY-PITCH, JY, True, True), 'paint_grey'); s.part('pipe_marking_band', tube(MD+2.4, MD+.8, 70, (0, -35, 0), 'y', n=48), 'paint_white')
for k, sg in (('a', 1), ('b', -1)): s.part(f'pipe_marking_arrow_{k}', M.extrude(poly([(-60, -14), (10, -14), (10, -34), (64, 0), (10, 34), (10, 14), (-60, 14)]), 200).rotate((0, 0, 90*sg)).translate((0, 0, 20)) ^ tube(MD+2.2, MD+.6, 300, (0, -150, 0), 'y', n=48), 'plastic_black') if sg > 0 else None
s.part('main_drain_cock', union(M.extrude(hexagon(32), 16), cyl(26, 50, (0, 0, 14), c=2), sphere(38, (0, 0, 40)), cyl(16, 40, (0, 0, 40), 'y'), cyl(20, 26, (0, 0, 62)))-cyl(13, 28.5, (0, 0, -1))-cyl(13, 40, (0, 0, 52.5)), 'brass', 'ball cock, drawn shut: the bore ends at the turned ball on both sides'); s.part('main_drain_lever', union(box(12, 5, 90, (0, 42.8, 74), 1), cyl(20, 5, (0, 40.3, 40), 'y')), 'paint_red')
s.part('main_drain_pipe', cyl(18, 180, (0, 0, -180))-cyl(13, 190, (0, 0, -185)), 'copper')
BZ = MZ+209; BL = 170                                   # flexible joint, BL long, on the stub flange
def bellows():
    p = [(102, 0), (102, FT), (58, FT), (58, 34)]; n = 7; q = (BL-68)/n; c = []
    for k in range(n): z = 34+k*q; c += [(58, z+.1*q), (73, z+.3*q), (73, z+.6*q), (58, z+.8*q)]
    p += c+[(58, BL-34), (58, BL-FT), (102, BL-FT), (102, BL), (50, BL), (50, BL-30)]+[(r-4, z) for r, z in reversed(c)]+[(50, 30), (50, 0)]
    return cut(lathe(p, 48), [cyl(18, FT+4, (81*cos(a), 81*sin(a), z)) for a in (22.5+45*k for k in range(8)) for z in (-2, BL-FT-2)])
s.part('start_air_flexible_joint', bellows(), 'stainless', 'bellows that takes the liner growing (A)')
LP = [(MX, BM, BZ+BL+4), (MX, BM, 8090), (-900, -510, 8195), (BX, BY, 8330), (BX, BY, 8482)]      # keeps 165 clear round the tie rod at (-920, -840) for its jack
s.part('start_air_riser', union(sweep(LP, BRD, 100, 100), FLA().rotate((180, 0, 0)).translate(LP[0]), FLA().translate(LP[-1]))-cyl(100, 60, (MX, BM, LP[0][2]-20))-cyl(100, 60, (BX, BY, LP[-1][2]-40)), 'paint_grey')
AZ, AL = 8484, 300                                      # flame arrester
def arrester():
    o = union(FLA().rotate((180, 0, 0)), FLA().translate((0, 0, AL)), lathe([(0, 2), (57, 2), (57, 40), (98, 74), (98, AL-74), (57, AL-40), (57, AL-2), (0, AL-2)]), *[lathe([(0, z-7), (104, z-7), (104, z+7), (0, z+7)]) for z in (96, AL-96)], cyl(120, 116, (0, 0, AL/2), (-1, 0, 0)))
    return cut(o, lathe([(0, -5), (50, -5), (50, 42), (90, 78), (90, AL-78), (50, AL-42), (50, AL+5), (0, AL+5)]), cyl(86, 130, (0, 0, AL/2), (-1, 0, 0)), *[cyl(10.4, 30, (-117, 50*cos(a), AL/2+50*sin(a)), 'x') for a in range(30, 390, 60)])
s.part('flame_arrester_body', arrester(), 'cast_paint'); s.part('flame_arrester_plate', cut(cyl(178, 5), [cyl(8, 9, (x*16, y*16, -2), n=8) for x in range(-5, 6) for y in range(-5, 6) if x*x+y*y < 27]), 'bronze'); s.part('flame_arrester_spacer', tube(179, 168, 8.8), 'stainless')
s.part('flame_arrester_cover', cut(union(cyl(118, 14), cyl(84, 10, (0, 0, -9)), box(70, 10, 22, (0, 0, 22), 3)), [cyl(11, 40, (50*cos(a), 50*sin(a), -5)) for a in range(30, 390, 60)]), 'cast_paint')
UP = [(BX, BY, AZ+AL+2), tuple(C_), tuple(F_+D_*2.5)]; UB = 150
s.part('start_air_branch_pipe', union(sweep(UP, BRD, UB, 100), FLA().rotate((180, 0, 0)).translate(UP[0]), aimed(FLA(), UP[2], tuple(-D_)))-cyl(100, 60, (BX, BY, UP[0][2]-20))-aimed(cyl(100, 60), tuple(F_-D_*20), tuple(D_)), 'paint_grey')
_b = bend(UP, UB); _e = _b[-1]-(_b[-1]-_b[-2])/np.linalg.norm(_b[-1]-_b[-2])*196; _L = [np.array([BX, BY, AZ+AL+60.])]+[p for p in _b[1:-1]]+[_e]
_n = np.cross(np.subtract(UP[0], UP[1]), np.subtract(UP[2], UP[1])); _n = _n/np.linalg.norm(_n)      # the lagging parts in the plane of the bend
for _s, _k in ((1, ''), (-1, '_b')): s.part('start_air_bend_lagging'+_k, sweep(_L, 176, 0, 115.4) ^ box(1600, 1600, 200, (0, 0, 100.4)).transform(aim(UP[1], tuple(_n*_s))[:3, :]), 'lagging', 'half of the lagging of the bend, wool in canvas, held by steel bands with a lock; both halves come off before the 8 screws at each end')
LAG = [((a+b)/2, b-a) for k, (a, b) in enumerate(zip(_L, _L[1:])) if k % 2 == 0]
s.part('lagging_band', union(tube(180, 176.8, 16, (0, 0, -8), n=48), box(10, 26, 14, (94, 0, 0), 2)), 'stainless')
CDX, CDZ = -1200, 7235; PX, PZ = -1200, 7300             # duct for the sensor cables; pilot air pipe along the engine; both clear of the jack for the tie rods, 255 round the nuts at X -920
s.part('main_hanger', cut(union(bx((-1198.5, -85, 6585), (-1168.5, 85, 6995), 3), xz(poly([(-1197, 6985), (-1197, 6610), (-1385, 6500), (-1600, 6440), (-1628, 6470), (-1600, 6570), (-1330, 6850)], [circ(-1290, 6730, 110)]), -8, 8), cyl(252, 100, (MX, -50, MZ), 'y', c=2) ^ bx((-1700, -60, MZ+1), (-1300, 60, 6600)), *[bx((MX+q*142-17, -40, MZ+1), (MX+q*142+17, 40, MZ+17), 1) for q in (-1, 1)]), [cyl(MD+.8, 200, (MX, -100, MZ), 'y')]+[cyl(26, 60, (-1215, y, z), 'x', n=14) for y in (-58, 58) for z in (6640, 6940)]+[cyl(17.5, 60, (MX+q*142, y, MZ-10), n=12) for q in (-1, 1) for y in (-22, 22)]), 'paint_grey', 'hangs the starting-air main from the side of the block, one at every main bearing')
s.part('main_hanger_strap', cut(union(cyl(236, 100, (0, -50, 0), 'y', c=1) ^ bx((-200, -60, -200), (200, 60, -1)), bx((-159, -40, -13), (-110, 40, -1), 1), bx((110, -40, -13), (159, 40, -1), 1)), [cyl(MD+.8, 200, (0, -100, 0), 'y')]+[cyl(17.5, 60, (q*142, y, -30), n=12) for q in (-1, 1) for y in (-22, 22)]), 'paint_grey')
s.part('air_pipe_post', union(bx((-1182.4, -30, 7020.4), (-1174.4, 30, 7332), 1), bx((-1182.4, -30, 7020.4), (-1030, 30, 7028.4), 1), *[xz(poly([(-1175, 7028), (-1075, 7028), (-1175, 7180)]), y, y+4) for y in (-30, 26)]), 'galv', 'stands on the block and carries the control-air pipe and the duct of the sensor cables')
INNER = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1.]])         # pipe along Y, plate towards the engine
def ubolt(d): return union(sweep([(20, -d/2-3, 0), (0, -d/2-3, 0)]+[(-(d/2+3)*sin(a), -(d/2+3)*cos(a), 0) for a in range(15, 180, 15)]+[(0, d/2+3, 0), (d/2+17, d/2+3, 0)], 6, 0, n=8), cyl(6, d/2+17, (0, -d/2-3, 0), 'x', n=8))
def uclip(d, T, th=8):
    """a U-bolt round a pipe of diameter d: Z of T along the pipe, X towards the plate that carries it"""
    s.put(s.kind(f'pipe_u_bolt_{d}', lambda: ubolt(d), 'zinc_bolt'), T=T)
    for w in (-1, 1): s.put('nut_m6', T=T@mat((d/2+.5+th, w*(d/2+3), 0), (0, 90, 0)))
s.part('sensor_cable_duct', tube(34, 30, PITCH-3, (0, 0, 0), 'y'), 'galv'); s.part('sensor_cable_duct_gear_bay', tube(34, 30, PITCH+GAP-3, (0, 0, 0), 'y'), 'galv'); s.part('duct_socket', tube(38, 34.4, 60, (0, -30, 0), 'y'), 'galv')
s.part('pilot_air_pipe', tube(34, 27, PITCH-3, (0, 0, 0), 'y')-cyl(18, 30, (0, PITCH-1181.5, 0), n=14), 'copper'); s.part('pilot_air_pipe_gear_bay', tube(34, 27, PITCH+GAP-3, (0, 0, 0), 'y')-cyl(18, 30, (0, PITCH+GAP-1181.5, 0), n=14), 'copper'); s.part('pilot_tee', union(tube(44, 34.6, 60, (0, -30, 0), 'y'), cyl(26, 24, (0, 0, 20)), M.extrude(hexagon(30), 14).translate((0, 0, 28)))-cyl(20.4, 40, (0, 0, 30))-cyl(15, 40)-cyl(34.6, 99, (0, -50, 0), 'y'), 'brass'); s.part('pipe_socket_34', tube(43, 34.6, 60, (0, -30, 0), 'y'), 'brass'); s.part('pipe_end_plug_34', union(cyl(34, 12), M.extrude(hexagon(41), 14).translate((0, 0, 30)), cyl(34, 20, (0, 0, 11))), 'brass')
# free end: blind flange, safety valve
s.part('main_blind_flange', cut(plate(circ(0, 0, FM['od']), 34, 3), [cyl(22.4, 50, (FM['pcd']/2*cos(a), FM['pcd']/2*sin(a), -5)) for a in (15+30*k for k in range(12))]), 'steel')
s.part('gauge_boss', union(cyl(30, 12), M.extrude(hexagon(27), 12).translate((0, 0, 10))), 'steel'); s.part('nut_m10', nut(10), 'zinc_bolt'); s.part('safety_valve_body', cut(union(cyl(104, 20), cyl(76, 130), sphere(130, (0, 0, 110)), cyl(74, 90, (0, 0, 110), 'x'), cyl(110, 16, (80, 0, 110), 'x'), cyl(86, 60, (0, 0, 150)), cyl(60, 150, (0, 0, 205)), cyl(44, 24, (0, 0, 354)), M.extrude(hexagon(34), 20).translate((0, 0, 377))), cyl(50, 100, (0, 0, 2)), cyl(54, 120, (0, 0, 110), 'x'), cyl(46, 120, (0, 0, 180))), 'bronze')

# ================================================================ automatic main starting valve, axis along Y, 500 long, on the last flange pair
YV = -1200                                                # the valve is modelled upright with its middle at y 250; it hangs head down, so that its handwheel comes to the height of a man on the lower platform and nothing stands up into the rail box
def msv():
    o = union(cyl(MD, 417, (0, 41.5, 0), 'y'), sphere(400, (0, 250, 0)), cyl(300, 290, (0, 250, 0)), cyl(430, 34, (0, 250, 256), c=3), cyl(360, 26, (0, 250, -251), c=3), cyl(230, 60, (0, 250, -240)), *[xz([(-228, -20), (228, -20), (208, 258), (-208, 258)], 244, 256)], *[yz([(65, 90), (120, 150), (90, 258), (60, 258)], -7, 7)], box(80, 112, 104, (177.5, 250, 190), 3))
    web = union(box(500, 230, 24, (0, 241, 0)), box(500, 24, 230, (0, 138, 110)), box(500, 24, 230, (0, 344, -110))) ^ union(sphere(390, (0, 250, 0)), cyl(230, 400, (0, 50, 0), 'y'))
    i = union(cyl(MD-24, 440, (0, 30, 0), 'y'), sphere(356, (0, 250, 0)), cyl(236, 320, (0, 250, 0)))-(web-cyl(150, 60, (0, 250, -30)))
    return cut(o, i, *[cyl(20.1, 60, (185*cos(a), 250+185*sin(a), 240)) for a in range(15, 375, 30)], *[cyl(16.1, 30, (155*cos(a), 250+155*sin(a), -256)) for a in range(0, 360, 45)])
s.part('main_starting_valve_body', msv(), 'cast_paint', 'automatic shut-off and starting valve; at the free end, where the air of the ship comes in')
s.part('main_starting_valve_disc', union(lathe([(0, 13.3), (86, 13.3), (86, 34), (56, 54), (30, 90), (0, 90)]), cyl(40, 560, (0, 0, 60))), 'stainless')
def act():
    o = union(cyl(430, 32, (0, 0, 0), c=3), cyl(300, 230, (0, 0, 20)), cyl(400, 30, (0, 0, 226), c=3), *[xz([(140, 30), (205, 30), (150, 110), (150, 170), (190, 228), (140, 228)], -7, 7).rotate((0, 0, a)) for a in range(0, 360, 60)], cyl(56, 60, (130, 0, 60), 'x'))
    return cut(o, lathe([(0, 40), (125, 40), (125, 262), (0, 262)]), cyl(41, 60, (0, 0, -10)), cyl(30, 120, (100, 0, 60), 'x'), *[cyl(21, 50, (185*cos(a), 185*sin(a), -5)) for a in range(15, 375, 30)], *[cyl(16.1, 50, (176*cos(a), 176*sin(a), 220)) for a in range(30, 390, 30)])
s.part('starting_valve_actuator_cylinder', act(), 'cast_paint'); s.part('actuator_piston', cut(cyl(249, 40, (0, 0, 150)), cyl(40.6, 90, (0, 0, 130)), tube(255, 238, 6, (0, 0, 160)), tube(255, 238, 6, (0, 0, 175))), 'bronze'); s.part('actuator_piston_ring', tube(249.6, 239, 5.4), 'cast'); s.part('actuator_spring', spring(180, 18, 104, 3.5), 'steel')
s.part('actuator_top_cover', cut(union(cyl(400, 28, c=3), cyl(170, 50, (0, 0, 20)), cyl(100, 60, (0, 0, 40)), *[box(8, 150, 40, (0, 105, 40)).rotate((0, 0, a+15)) for a in range(0, 360, 60)]), cyl(41, 130, (0, 0, -5)), *[cyl(17, 50, (176*cos(a), 176*sin(a), -5)) for a in range(30, 390, 30)]), 'cast_paint')
s.part('actuator_yoke', union(cyl(96, 10), *[box(14, 40, 46, (x*40, 0, 27), 1) for x in (-1, 1)], cyl(110, 24, (0, 0, 46), c=2))-cyl(42, 200, (0, 0, -5)), 'cast_paint'); s.part('actuator_spindle_nut', union(M.extrude(hexagon(64), 34)-cyl(40.4, 60, (0, 0, -5))), 'bronze')
s.part('emergency_spindle', union(cyl(38, 20, (0, 0, 650)), thread(39.6, 130, 5).translate((0, 0, 669.5))), 'stainless'); s.part('emergency_handwheel', handwheel(300)-cyl(40.6, 90, (0, 0, -45)), 'paint_red'); s.part('silencer', union(lathe([(0, 0), (22, 0), (22, 40), (80, 70), (80, 300), (60, 330), (0, 330)]), *[tube(172, 158, 10, (0, 0, z)) for z in (90, 280)])-union([cyl(9, 200, tuple(pol(a, 0, z)), tuple(pol(a, 1)), n=8) for a in range(0, 360, 30) for z in range(115, 270, 22)]), 'galv', 'silencer on the vent of the actuator')
s.part('silencer_pipe', union(sweep([(0, 0, 0), (110, 0, 0), (110, 0, 130)], 42, 60, 34), cyl(70, 14, (0, 0, 0), 'x')-cyl(34, 20, (-2, 0, 0), 'x')), 'steel')
s.part('interlock_valve_body', union(box(80, 120, 130, (0, 0, 0), 6), cyl(50, 60, (0, 0, 60)), *[M.extrude(hexagon(30), 16).rotate((0, 90, 0)).translate((-55, y, 20)) for y in (-32, 32)])-cyl(16.8, 90, (-45, 0, 121), 'x')-union([cyl(12.8, 140, (-75, q*44, -q*46), 'x') for q in (-1, 1)]), 'paint_yellow', 'turning-gear interlock: no starting air while the turning gear is in'); s.part('interlock_roller_lever', union(sweep([(0, 0, 120), (0, 60, 160), (0, 130, 160)], 12, 20), cyl(16, 56, (0, 0, 121), 'x').translate((-28, 0, 0)), cyl(44, 16, (-8, 135, 160), 'x')), 'steel')
_z = MZ+251.4
s.part('valve_hanger', cut(union(bx((MX-165, -1115, _z), (MX+165, -785, _z+20), 2), bx((-1198.5, -890, 6600), (-1168.5, -720, 6990), 3), *[xz(poly([(-1197, 6980), (-1197, _z+19), (-1650, _z+19), (-1650, _z+44), (-1400, 6850)]), y, y+14) for y in (-884, -806)]), [cyl(18, 60, (MX+155*cos(a), -950+155*sin(a), _z-20)) for a in range(45, 405, 90)]+[cyl(26, 60, (-1215, y, z), 'x', n=14) for y in (-840, -745) for z in (6760, 6950)]), 'paint_grey', 'holds the valve on the corner of the block')
F41 = dict(od=370, pcd=320, n=12, d=24, t=26)            # the maker's connection 41: DN 200, 370 / 320, 12 holes of 27
s.part('start_air_inlet_elbow', sweep([(MX, YV0-1.5, MZ), (MX, -1390, MZ), (-1753, -1390, MZ)], MD, 200, MD-24, n=48), 'paint_grey')

# ================================================================ service pipes: six a cylinder, up the corner between two covers, clipped to a frame every 600
SX = -765; SY = dict(jacket_drain=790, conduit=745, cock_drain=700, top_drain=655, vent=610, telltale=565); SD = dict(pilot=20, jacket_drain=20, conduit=22, cock_drain=25, top_drain=28, vent=22, telltale=25); NZ = dict(jacket_drain=8965, top_drain=9082, vent=9040, telltale=8990)
TZ = 7348                                               # the open ends of the drains, above the tundish
PLX, PLY = -790, -560; pt = on(SV, (0, 0, 299.5)); _t = SV[:3, :3].T@np.array([PLX-pt[0], PLY-pt[1], 0.]); PB = math.degrees(math.atan2(_t[1], _t[0])); tp = SV[:3, :3]@pol(PB, 1); pe = pt+tp*41; pc = pe+tp*((PLX-pe[0])/tp[0]); PLY = float(pc[1])
def flank(y, g=24): d = (-SX+y)*math.sqrt(.5)-COVER_R-g; return SX+d*math.sqrt(.5), y-d*math.sqrt(.5)
RT = dict(pilot=[(PX, -390, PZ+42), (PX, -390, 8060), (-1115, -388, 8255), (PLX, PLY, 8335), tuple(pc), tuple(pe)],
  jacket_drain=[(-797, 677, TZ), (-797, 677, 7600), (SX, 790, 7720), (SX, 790, 8965), (*flank(790), 8965)],
  conduit=[(SX-45, 745, 8925), (SX-45, 745, 8990), (SX, 745, 9080), (SX, 745, 9222), (-600, 612, 9222), (-430, 530, 9222), (SENS[0]-34, SENS[1]+12.4, 9222)],
  cock_drain=[(SX, 700, TZ), (SX, 700, 9186), (-585, 560, 9186), (-400, 596, 9186), (-200, 558, 9186), (-86, 604, 9186), (-86, 604, 9196)])
for k, z in NZ.items(): RT[k] = RT.get(k) or [(SX, SY[k], TZ), (SX, SY[k], z), (*flank(SY[k]), z)]
UZ = dict(pilot=(PLX, PLY, 9180), cock_drain=(SX, 700, 9040), conduit=(SX, 745, 9110))      # unions: these three pipes run on over the edge of the cover and part there
for k, p in RT.items():
    b_ = sweep(p, SD[k], 2.2*SD[k], SD[k]-5); m_ = 'galv' if k == 'conduit' else 'copper' if k in ('pilot', 'cock_drain') else 'steel'
    if k not in UZ: s.part(f'service_pipe_{k}', b_, m_); continue
    z_ = UZ[k][2]+6.2; s.part(f'service_pipe_{k}', b_ ^ bx((-3000, -3000, 0), (3000, 3000, z_-.2)), m_); s.part(f'service_pipe_{k}_top', b_ ^ bx((-3000, -3000, z_+.2), (3000, 3000, 20000)), m_, 'stays on the cover when the union is undone')
def flank_of(x, y, a): u = pol(a, 1); d = x*u[0]+y*u[1]-COVER_R-.3; return x-d*u[0], y-d*u[1]
_h = PLX*cos(225)+PLY*sin(225)-COVER_R-.3-10.8
s.part('flank_pipe_arm', union(cut(union(box(10, 40, _h-6, (0, 0, (_h-6)/2), 1), box(10, 56, 34, (0, 0, _h-23), 1)), box(12, 34, 26, (0, 0, _h-19))), cyl(44, 8), box(60, 60, 6, (0, 0, _h-3), 1))-cyl(6.6, 30, (-13, 0, _h-20), n=8)-cyl(6.6, 30, (13, 0, _h-20), n=8), 'galv')      # forked behind its plate: a spanner reaches both nuts of the U-bolt
for d in (20, 22, 25):
    s.part(f'edge_union_{d}', union(M.extrude(hexagon(1.5*d+4), 16).translate((0, 0, -22)), cyl(1.4*d, 20.8, (0, 0, -26)), cyl(1.3*d, 20, (0, 0, -14)))-cyl(d+.5, 90, (0, 0, -40)), 'brass', 'union at the edge of the cover, lower half with the flat seat')
    s.part(f'edge_union_nut_{d}', union(M.extrude(hexagon(1.7*d+6), 20).translate((0, 0, -5)), cyl(1.4*d, 25, (0, 0, -3)))-cyl(1.3*d+.4, 12, (0, 0, -5.6))-cyl(d+.5, 90, (0, 0, -40)), 'brass', 'union nut: undone, the cover lifts with its ends of the pipes')
s.part('flank_nipple', union(cyl(30, 12), M.extrude(hexagon(41), 14).translate((0, 0, 8)), M.extrude(hexagon(38), 15.2).translate((0, 0, 21.8)))-cyl(20, 60, (0, 0, -5))-cyl(28.5, 40, (0, 0, 23.4)), 'zinc_bolt')
CLIPZ = [7450, 8000, 8550, 8900]; PY = (528, 745)       # clip heights; the two uprights
s.part('service_upright', union(cut(box(40, 27, 8930-7034, (0, 0, (8930-7034)/2+14)), box(34, 21, 3000, (6, 0, 1000)), box(44, 60, 106, (14, 0, 145))), box(100, 44, 14, (30, 8, 7), 2))-cyl(14, 30, (58, 8, -5)), 'galv')
s.part('service_clip_rail', cut(box(8, 318, 34, (18.5, 652.5, 0), 1), *[cyl(9, 20, (10, v, 0), 'x') for v in PY]), 'galv')
s.part('tundish', cut(union(box(110, 170, 90, (0, 0, 0), 2), box(120, 178, 6, (0, 0, 42)), cyl(48, 46, (0, 0, -90))), box(102, 162, 90, (0, 0, 5)), cyl(38, 90, (0, 0, -99))), 'galv', 'open funnel box: a leak is seen as a dripping pipe'); s.part('tundish_leg', union(box(6, 40, 300), box(40, 40, 6, (17, 0, -147)))-cyl(11, 20, (24, 0, -160)), 'galv'); s.part('tundish_drain_pipe', union(tube(60, 48.6, 32.6, (0, 0, -.6)), tube(60, 38, 4.9, (0, 0, -5.5)), tube(48.3, 38, 31, (0, 0, -35))), 'galv', 'socket under the funnel; from its lower end on the pipe belongs to `pipes`')
for d_ in sorted({SD[k] for k in NZ}): s.part(f'ball_cock_{d_}', cut(union(sphere(41), cyl(34, 84, (0, 0, -42), c=2), M.extrude(hexagon(36), 14).translate((0, 0, -44)), M.extrude(hexagon(36), 14).translate((0, 0, 30)), cyl(14, 40, (0, 0, 0), (-1, 0, 0))), cyl(d_+.4, 120, (0, 0, -60))), 'brass')
s.part('ball_cock_lever', union(box(4, 14, 100, (-43, 0, -42), 1), cyl(20, 5, (-45.6, 0, 0), 'x')), 'paint_red')
s.part('junction_box', cut(union(box(72, 130, 180, (0, 0, 0), 5), box(8, 138, 188, (-32, 0, 0), 2)), box(56, 118, 168, (2, 0, 0)), cyl(26, 20, (15, 0, 80)), cyl(18, 30, (-50, -5.5, -11.5), 'x')), 'paint_grey'); s.part('junction_box_arm', box(45.6, 60, 8, (0, 0, 0), 1), 'galv'); s.part('junction_box_screw', capscrew(6, 10), 'stainless'); s.part('terminal_strip', union(box(12, 90, 30), *[box(12, 7, 38, (0, y, 0), 1) for y in range(-38, 39, 11)]), 'plastic_black'); s.part('cable_gland_m20', union(M.extrude(hexagon(27), 9), M.extrude(hexagon(24), 14).translate((0, 0, 9)))-cyl(12.5, 60, (0, 0, -20)), 'brass')
s.part('pilot_solenoid_body', cut(union(box(44, 38, 110, (0, 0, 0), 3), M.extrude(hexagon(30), 14).translate((0, 0, 55)), M.extrude(hexagon(30), 14).translate((0, 0, -69))), cyl(20.4, 200, (0, 0, -100))), 'steel', 'pilot valve that opens the starting valve on a signal'); s.part('pilot_solenoid_coil', union(box(54, 40, 60, (-49.4, 0, 14), 5), cyl(20, 14, (-80, 0, 14), 'x'), box(24, 30, 30, (-50, 0, -26), 3)), 'plastic_black')
s.part('pipe_clip_post', union(cyl(10, 74), cyl(30, 4), box(34, 30, 4, (0, 0, 74.4))), 'zinc_bolt')
# hoses of the stud tensioner, parked on a hook (two cylinders)
s.part('tension_hose_coil', sweep([((128+5*math.sin(3.1*t))*math.sin(t), (128+4*math.cos(2.3*t))*math.cos(t), 10+16*t/6.283) for t in np.arange(0, 5*2*np.pi, .2)]+[(60, 60, 92), (150, -40, 94), (160, -200, 60)], 14, 0, n=8), 'hose', 'high-pressure hose for the stud tensioner'); s.part('hose_coupling', union(cyl(24, 40, c=2), M.extrude(hexagon(27), 16).translate((0, 0, 38)), cyl(20, 26, (0, 0, 52), c=2)), 'brass')
s.part('hose_hook', union(box(90, 110, 10, (0, 0, 5), 2), sweep([(0, 0, 8), (0, 0, 122), (0, 40, 136)], 22, 24)), 'paint_yellow')

# ================================================================ helpers for placing
def fj(T, f, tm, tp, gid=100, L=0):
    """bolts, nuts, gasket of a flange joint: face at T, thickness tm behind and tp in front"""
    L = L or tm+tp+4+1.05*f['d']; n = s.kind(f"bolt_m{f['d']}x{L:.0f}", lambda: hexbolt(f['d'], L), 'zinc_bolt'); g = s.kind(f"gasket_{f['pcd']}_{gid:g}", lambda: tube(f['pcd']-1.7*f['d'], gid, 1.8, (0, 0, -.9)), 'gasket'); s.put(g, T=T)
    for q in ring(f['n'], f['pcd']/2, a0=180/f['n']): s.put(n, T=T@q@mat((0, 0, tp+1.2))); s.put(f"nut_m{f['d']}", T=T@q@mat((0, 0, -tm-1.2), (180, 0, 0)))

# ================================================================ every cylinder
for i, y in enumerate(CYL):
    with s.frame(at=(0, y, 0), cyl=i+1):
        s.put('cylinder_cover'); s.put('cover_joint_ring', at=(0, 0, Z_LINER1+.2)); s.put('water_guide_jacket'); s.put('guide_jacket_o_ring', at=(0, 0, 8577)); s.put('guide_jacket_face_ring', at=(0, 0, Z_NECK-5))
        for p, u in FLP: s.put('flank_bore_plug', at=p+np.array(u)*.3, to=u)
        for q in JB: s.put('jacket_bolt_m16', at=(721*cos(q), 721*sin(q), 8667.8), rot=(180, 0, 0))
        for k in range(48): a = ang48(k); s.put('cooling_bore_plug', at=pol(a, R_NECK+1.5, 8786-SL*(R_NECK+1.5-338)), to=pol(a, 1, -SL))
        tool = i in (2, 9)
        for k, a in enumerate(STUDS):
            p = pol(a, STUD_PCR); s.put('cover_stud', at=p); s.put('stud_deck_seal', at=p+[0, 0, Z_JACKET1+.5]); s.put('stud_washer', at=p+[0, 0, ZT-3.7]); s.put('hydraulic_stud_nut', at=p+[0, 0, ZT+14.6], rot=(0, 0, a+180))
            n = p+[0, 0, ZT+14.6+24]+pol(a+180, 78); s.put('nut_oil_nipple', at=n, to=pol(a+180, 1)); off = tool and k in (3, 4)
            if not off: s.put('nipple_dust_cap', at=n+pol(a+180, 23.5), to=pol(a+180, 1)); s.put('stud_cap', at=p+[0, 0, ZT+137.9])
        with s.frame(T=SV):
            s.put('starting_valve_seal_ring', at=(0, 0, -1.65)); s.put('starting_valve_guide'); s.put('starting_valve_spring', at=(0, 0, -14)); s.put('banjo_union', at=(0, 0, 291.5), rot=(0, 0, PB))
            for q in ('body', 'spindle', 'piston', 'piston_ring', 'locknut', 'top', 'spring_plate'): s.put('starting_valve_'+q)
            for x, v in SQ: s.put('stud_m24', at=(74*x, 74*v, 0)); s.put('washer_m24', at=(74*x, 74*v, 34.2)); s.put('nut_m24', at=(74*x, 74*v, 38.2))
            for a in range(20, 380, 60): s.put(s.kind('bolt_m8x35', lambda: hexbolt(8, 35), 'zinc_bolt'), at=(65.5*cos(a), 65.5*sin(a), 269.2))
        with s.frame(T=RV):
            for q in ('body', 'disc', 'guard'): s.put('relief_valve_'+q)
            s.put('relief_valve_spring', at=(0, 0, 100)); s.put('relief_spring_plate', at=(0, 0, 92.5)); s.put('relief_spring_plate', at=(0, 0, 223.5), rot=(180, 0, 0)); s.put('relief_adjusting_screw', at=(0, 0, 224.5)); s.put('relief_locknut', at=(0, 0, 250.5)); s.put('relief_seal_cap', at=(0, 0, 265)); s.put('seal_wire', at=(0, 0, 278)); s.put('lead_seal', at=(0, 0, 278))
            for x, v in SQ: s.put('stud_m20', at=(62*x, 62*v, 0)); s.put('washer_m20', at=(62*x, 62*v, 26.2)); s.put('nut_m20', at=(62*x, 62*v, 29.6))
            for a in range(30, 390, 60): s.put('bolt_m8x22', at=(56*cos(a), 56*sin(a), 101.2))
        with s.frame(at=(*IC, ZT-3)):
            for q in ('cock_adapter', 'indicator_cock', 'cock_spindle', 'cock_gland_nut', 'cock_handwheel', 'cock_wheel_nut', 'cock_cap_chain'): s.put(q)
            s.put('cock_outlet_cap', at=(0, 64.3, 100), to=(0, 1, 0)); s.put('cock_guard', at=(0, -78, 3.2)); s.put('drain_funnel', at=(-86, 29, 46))
            for x in (-122, 122): s.put('bolt_m12x30', at=(x, -78, 9.4))
        # water outlet
        s.put('elbow_gasket', at=(*OUTL, ZT+.1)); s.put('cover_water_elbow', at=(*OUTL, ZT+.2))
        for q in range(22, 382, 45): s.put('bolt_m16_in_cover', at=(OUTL[0]+81*cos(q), OUTL[1]+81*sin(q), ZT+22.4))
        with s.frame(at=(EX+.2, OUTL[1], ZT+EH+.2)):
            for q in ('body', 'liner', 'disc', 'shaft', 'quadrant', 'lever'): s.put('outlet_valve_'+q)
            s.put('outlet_pipe_flange', at=(48.5, 0, 0), rot=(0, -90, 0)); s.put('outlet_flange_weld', at=(48.5+FW['t'], 0, 0), rot=(0, 90, 0))
            for T in ring(8, FW['pcd']/2, a0=22.5): T = mat((48.5+FW['t'], 0, 0), (0, 90, 0))@T; s.put('elbow_valve_bolt', T=T); s.put('nut_m16', T=T@mat((0, 0, -FW['t']-48.5-18.5), (180, 0, 0)))
        s.put('cover_outlet_pipe'); s.put('outlet_pipe_flange', at=(1100, 420, 8930), rot=(0, 90, 0)); s.put('outlet_flange_weld', at=(1100-FW['t'], 420, 8930), rot=(0, -90, 0))
        s.thermometer((OUTL[0]+18, OUTL[1], ZT+EH+74.4), L=170)
        for q in ('vent_boss', 'vent_cock', 'vent_cock_lever'): s.put(q, at=(VPX, OUTL[1], VTOP))
        s.put('vent_pipe'); s.put('vent_saddle', at=(VX, VY_, VZ))
        for x in (-39, 39): s.put('bolt_m8x28', at=(VX+x, VY_, VZ+8.2)); s.put(s.kind('nut_m8', lambda: nut(8), 'zinc_bolt'), at=(VX+x, VY_, VZ-8.2), rot=(180, 0, 0))
        for x, v in EYES: s.put('cover_lifting_eye', at=(x, v, ZT+.3), rot=(0, 0, 90))
        for k, (a, T) in enumerate(INJ):
            with s.frame(T=T): s.put('injector_bush'); s.put('injector_bush_ring'); s.port(f'injector_pocket_{k+1}', (0, 0, IBZ+49.8), (0, 0, 1), 'fuel', 94, 'bush face under the injector collar; bores 37, 49.5, 72, then 94 from 150 above the tip, where the copper seat ring lies; two M24 holes 84 to each side')
        for a in CSTUD: s.port(f'cage_stud_hole_{a}', pol(a, 400, ZT), (0, 0, 1), 'valve', 72, 'tapped hole M72, 100 deep')
        s.port('valve_cage_seat', (0, 0, ZLEDGE), (0, 0, 1), 'valve', 616, 'ledge under the seat insert, radius 300 to 317.2; the cage presses the insert down on it; bore 634.4 above it, 697.2 above 8923.5'); s.port('water_outlet', (1100, 420, 8930), (1, 0, 0), 'pipes', 89, 'flange 200, 8 M16 on 160, first hole at 22.5')
        for a in (0, 180): s.port(f'cage_water_{a}', (396*cos(a), 0, ZT), (0, 0, 1), 'valve', 38, 'water passage to the cage jacket')
        s.put('cover_temperature_sensor', at=(*SENS, ZT-1.8), rot=(0, 0, 160))
        with s.frame(T=aim((-COVER_R-.3, 0, 8925), (-1, 0, 0), 0)):      # number plate and data plates on the flank towards the platform
            s.put('number_plate'); n = str(NO(i))
            for k, c in enumerate(n): s.put(f'number_{c}', at=(-(k-(len(n)-1)/2)*88, 0, 3.1))
            for x, v in SQ: s.put('screw_m8', at=(x*112, v*77, 3.1))
        s.label((-COVER_R-.2, 215, 8960), (-1, 0, 0), 120, 80)
        if not tool: s.label((-COVER_R-.2, -215, 8960), (-1, 0, 0), 120, 60)
        else:
            with s.frame(T=aim((-COVER_R-.4, -270, 9040), (-1, 0, 0))):
                s.put('hose_hook'); s.put('tension_hose_coil', at=(0, -96.1, 11.6)); s.put('hose_coupling', at=(160, -296.6, 71.6), to=(0, -1, -.2))
        for a, q in ((-45, 'side_2'), (0, 'front'), (45, 'side')):       # insulation, exhaust side
            with s.frame(rot=(0, 0, a+90)):
                s.put('cover_insulation_'+q, at=(0, -COVER_R-5, IH[0])); s.put('insulation_blanket', at=(0, -COVER_R-2.4, (IH[0]+IH[1])/2))
                for x in (-230, 230): s.put('insulation_pin', at=(x, -COVER_R-3.1-INS, IH[0]+110), to=(0, -1, 0))
        for a, b1, h1 in ((-22.5, 0, -45), (22.5, 0, 45)):
            c = pol(a, (COVER_R+5+INS)/cos(22.5)); sg = 1 if h1 > 0 else -1
            for z in (8805, 9040):
                s.put('buckle_wire', T=aim(c+[0, 0, z], pol(a, 1), 0 if sg > 0 else 180))
                Tb = aim(c-pol(90, 30*sg)+[0, 0, z], (1, 0, 0), 0 if sg > 0 else 180); s.put('buckle_base', T=Tb); s.put('buckle_lever', T=Tb)
                s.put('buckle_hook', T=aim(c+pol(h1+90*sg, 34)+[0, 0, z], pol(h1, 1), 0 if sg > 0 else 180))
        # ---------------- starting-air branch
        UPS = mat(rot=(180, 0, 0))      # heads below, nuts above: under the bellows and the flame arrester a screw 65 long had only 2 and 13 mm to come out upwards
        fj(mat((MX, BM, BZ+1))@UPS, FA, FT, FT, L=60); s.put('start_air_flexible_joint', at=(MX, BM, BZ+2)); fj(mat((MX, BM, BZ+BL+3)), FA, FT, FT); s.put('start_air_riser')
        fj(mat((BX, BY, AZ-1))@UPS, FA, FT, FT, L=60); s.put('flame_arrester_body', at=(BX, BY, AZ)); fj(mat((BX, BY, AZ+AL+1)), FA, FT, FT)
        for k in range(10): s.put('flame_arrester_plate', at=(BX, BY, AZ+82+14*k)); s.put('flame_arrester_spacer', at=(BX, BY, AZ+87.1+14*k)) if k < 9 else None
        s.put('flame_arrester_cover', at=(BX-116.5, BY, AZ+AL/2), to=(-1, 0, 0))
        for a in range(30, 390, 60): s.put('bolt_m10x20', at=(BX-130.7, BY+50*cos(a), AZ+AL/2+50*sin(a)), to=(-1, 0, 0))
        s.put('start_air_branch_pipe'); fj(aim(F_+D_*1.2, D_), FA, FT, FT); s.put('start_air_bend_lagging'); s.put('start_air_bend_lagging_b')
        for p, d in LAG: s.put('lagging_band', T=aim(p, d))
        # ---------------- main, its supports, the two pipes that run beside it
        s.put('start_air_main_spool_end' if i == 0 else 'start_air_main_spool_last' if i == 13 else 'start_air_main_spool_gear_bay' if i == 7 else 'start_air_main_spool', at=(MX, 0, MZ)); s.joint((MX, JY, MZ), (0, 1, 0), MD, id=MD+.8) if i < 13 else None
        for v in (-840,) if i else ():                                  # hangers at every main bearing but the outermost two
            s.put('main_hanger', at=(0, v, 0)); s.put('main_hanger_strap', at=(MX, v, MZ)); s.bolted(24, [mat((-1199, v+a, z), (0, -90, 0)) for a in (-58, 58) for z in (6640, 6940)], 75, 'black_bolt')
            for a, w in SQ: s.put(s.kind('bolt_m16x50', lambda: hexbolt(16, 50), 'zinc_bolt'), at=(MX+a*142, v+w*22, MZ-13.4), rot=(180, 0, 0)); s.put(s.kind('nut_m16_h', lambda: nut(16), 'zinc_bolt'), at=(MX+a*142, v+w*22, MZ+17.4))
        if i == 6: s.put('main_hanger', at=(0, 840, 0)); s.put('main_hanger_strap', at=(MX, 840, MZ)); s.bolted(24, [mat((-1199, 840+a, z), (0, -90, 0)) for a in (-58, 58) for z in (6640, 6940)], 75, 'black_bolt'); [(s.put('bolt_m16x50', at=(MX+a*142, 840+w*22, MZ-13.4), rot=(180, 0, 0)), s.put('nut_m16_h', at=(MX+a*142, 840+w*22, MZ+17.4))) for a, w in SQ]
        for v in (-250, 330):
            s.put('air_pipe_post', at=(0, v, 0)); [uclip(34, mat((PX, v, z))@INNER) for z in (PZ, CDZ)]
            for w in (-16, 16): s.put('bolt_m10x20', at=(-1055, v+w, 7028.6))
        if i in (0, 13):
            with s.frame(at=(MX, DY, MZ-MD/2-16.3), rot=(180, 0, 0)): s.put('main_drain_cock'); s.put('main_drain_lever')
            s.put('main_drain_pipe', at=(MX, DY, MZ-MD/2-16.3-88.2)); s.port('starting_air_drain', (MX, DY, MZ-MD/2-284.5), (0, 0, -1), 'pipes', 18, 'water drained from the starting-air main: plain copper end 18, to the dirty drain')
        s.put('sensor_cable_duct'+('_gear_bay' if i == 6 else ''), at=(CDX, 641.5, CDZ)) if i < 13 else None; s.put('duct_socket', at=(CDX, 640, CDZ))
        s.put('pilot_air_pipe'+('_gear_bay' if i == 6 else ''), at=(PX, 791.5, PZ)) if i < 13 else None; s.put('pipe_socket_34', at=(PX, 790, PZ)); s.put('pilot_tee', at=(PX, -390, PZ))
        # ---------------- service pipes
        for k in RT:
            s.put('service_pipe_'+k); k in UZ and s.put(f'service_pipe_{k}_top')
            if k in NZ: s.put('flank_nipple', at=(*flank(SY[k], .4), NZ[k]), to=(-1, 1, 0)); s.put(f'ball_cock_{SD[k]}', at=(SX, SY[k], 8700)); s.put('ball_cock_lever', at=(SX, SY[k], 8700))
        for v in PY: s.put('service_upright', at=(SX+42.8, v, Z_JACKET1+.3)); s.put('bolt_m12x30', at=(SX+100.8, v+8, Z_JACKET1+14.6))
        for z in CLIPZ:
            s.put('service_clip_rail', at=(SX, 0, z))
            for v in PY: s.put('bolt_m8x22', at=(SX+14.3, v, z), to=(-1, 0, 0))
            for k in SY:
                if k == 'conduit' or k == 'jacket_drain' and z < 7800: continue
                s.put(s.kind(f'pipe_u_bolt_{SD[k]}', lambda: ubolt(SD[k]), 'zinc_bolt'), at=(SX, SY[k], z)); s.many('nut_m6', [mat((SX+22.7, SY[k]+w*(SD[k]/2+3), z), (0, 90, 0)) for w in (-1, 1)])
        s.put('tundish', at=(SX, 632.5, 7290)); s.put('tundish_drain_pipe', at=(SX, 632.5, 7200)); s.port('tundish_drain', (SX, 632.5, 7165), (0, 0, -1), 'pipes', 48.3, 'drips of the cover drains, watery and dirty: plain end 48.3 facing down')
        for w in (-1, 1): s.put('tundish_leg', at=(SX+58.4, 632.5+w*54, 7170.4)); s.put('bolt_m10x20', at=(SX+82.4, 632.5+w*54, 7026.6))
        s.put('pilot_solenoid_body', at=(PLX, PLY, 8860)); s.put('pilot_solenoid_coil', at=(PLX, PLY, 8860))
        for z in (8740, 9060):                                             # the pilot pipe is clipped to the flank of the cover
            f = flank_of(PLX, PLY, 225); s.put('flank_pipe_arm', T=aim((*f, z), pol(225, 1))); uclip(20, mat((PLX, PLY, z), (0, 0, 45)), 6)
        for k, c_ in UZ.items(): s.put(f'edge_union_{SD[k]}', at=c_); s.put(f'edge_union_nut_{SD[k]}', at=c_)
        s.put('junction_box', at=(SX-60, 745, 8830)); s.put('terminal_strip', at=(SX-79.8, 745, 8850)); s.put('cable_gland_m20', at=(SX-60, 700, 8739.8), rot=(180, 0, 0)); s.put('cable_gland_m20', at=(SX-60, 745, 8739.8), rot=(180, 0, 0))
        for z in (8780, 8850): s.put('junction_box_arm', at=(SX-.5, 745, z))
        for x, v in SQ: s.put('junction_box_screw', at=(SX-96.3, 745+x*60, 8830+v*85), to=(-1, 0, 0))
        for x, v in ((460, -460), (-360, 566)): s.put('lifting_hole_plug', at=(x, v, ZT+.3)) if x > 0 else None
        s.put('pipe_clip_post', at=(-500, 557, ZT+.3)); s.put('cover_dowel', at=(*pol(190, 470)[:2], ZT)); n = str(NO(i))
        for k, c in enumerate(n): s.put(f'stamp_{c}', at=(-610, 45-(len(n)-1-2*k)*13, ZT+.3), rot=(0, 0, -90))
# ---------------- ends of the long pipes
for x, z, v in ((PX, PZ, 790), (CDX, CDZ, 640)): s.put('pipe_end_plug_34', at=(x, CYL[13]+v+1, z), to=(0, 1, 0))
s.part('pilot_air_inlet_pipe', tube(34, 27, 1346, (0, 0, 0), 'y')-cyl(18, 30, (0, 167.5, 0), n=14), 'copper'); s.put('pilot_air_inlet_pipe', at=(PX, -557.5, PZ)); s.part('pilot_inlet_union', union(M.extrude(hexagon(50), 22), M.extrude(hexagon(46), 18).translate((0, 0, 24)), cyl(42, 52))-cyl(34.4, 40, (0, 0, 14))-cyl(27, 80, (0, 0, -5)), 'brass'); s.put('pilot_inlet_union', at=(PX, -572, PZ), to=(0, 1, 0)); s.port('control_air_in', (PX, -572, PZ), (0, -1, 0), 'pipes', 34, 'control air for the fourteen starting valves')
s.part('sensor_duct_end', tube(34, 30, 1196, (0, 0, 0), 'y'), 'galv'); s.put('sensor_duct_end', at=(CDX, -557.5, CDZ)); s.port('sensor_duct', (CDX, -557.5, CDZ), (0, -1, 0), 'wiring', 34, 'cables of the fourteen cover temperature sensors and pilot valves come out of this duct')
with s.frame(at=(MX, CYL[13]+30, MZ+172.4), cyl=14):
    s.put('safety_valve_body', rot=(0, 0, 180)); s.part('safety_valve_clamp', union(*[cut(tube(132, 105, 44, (0, 0, -22.4)), box(200, 200, 60, (0, q*99.2, 0))) for q in (-1,)], *[box(30, 22, 34, (x*76, 11.6, 0), 2) for x in (-1, 1)])-cyl(11, 90, (76, -5, 0), 'y')-cyl(11, 90, (-76, -5, 0), 'y'), 'steel')
    for q in (0, 180): s.put('safety_valve_clamp', rot=(0, 0, q))
    for x in (-76, 76): s.put(s.kind('bolt_m10x56', lambda: hexbolt(10, 56), 'zinc_bolt'), at=(x, 22.8, 0), to=(0, 1, 0)); s.put('nut_m10', at=(x, -22.8, 0), to=(0, -1, 0))
for i in (0, 13):
    s.put('gauge_boss', at=(MX, CYL[i]+160, MZ+MD/2-1)); s.gauge((MX, CYL[i]+160, MZ+MD/2+21+75.2), (-1, -.35, .35), 100)
for i in range(N): s.put('pipe_marking_band', at=(MX, CYL[i]-60, MZ)); s.put('pipe_marking_arrow_a', T=mat((MX, CYL[i]-190, MZ), (0, -50, 0)))
# ---------------- main starting valve
s.put('start_air_inlet_elbow'); s.put('valve_hanger'); s.bolted(24, [mat((-1199, y, z), (0, -90, 0)) for y in (-840, -745) for z in (6760, 6950)], 75, 'black_bolt'); [s.put('bolt_m16x40', at=(MX+155*cos(a), -950+155*sin(a), _z+20.3)) for a in range(45, 405, 90)]
k = len(s.I); s.joint((-1754.5, -1390, MZ), (-1, 0, 0), MD, F41, id=MD+.8); assert s.I[k+2][0] == s.I[k][0]; del s.I[k+2]
for i in range(k+2, k+2+F41['n']): s.I[i] = (s.I[i][0], s.I[i][1]@mat((0, 0, 1.6)), *s.I[i][2:])
s.port('starting_air_in', (-1754.5, -1390, MZ), (-1, 0, 0), 'pipes', 200, "the maker's connection 41: DN 200, flange 370 / 320, 12 x M24; my flange, gasket and bolts are there")
T = aim((MX, CYL[13]+JY, MZ), (0, 1, 0)); s.put(FMN, T=T@mat((0, 0, -1.4))); s.put('main_blind_flange', T=T@mat((0, 0, 1.2))); fj(T, FM, FM['t'], 34, MD-20)
with s.frame(at=(MX, YV, MZ), rot=(0, 180, 0), cyl=1):
    for y in (40, 460): s.joint((0, y, 0), (0, 1, 0), MD, id=MD+.8)
    s.put('main_starting_valve_body'); s.put('main_starting_valve_disc', at=(0, 250, 0)); s.put('starting_valve_actuator_cylinder', at=(0, 250, 290.6), rot=(0, 0, 90)); s.put('actuator_piston', at=(0, 250, 290.6)); s.put('actuator_piston_ring', at=(0, 250, 450.9)); s.put('actuator_piston_ring', at=(0, 250, 465.9)); s.put('actuator_spring', at=(0, 250, 331)); s.put('actuator_top_cover', at=(0, 250, 547)); s.put('actuator_yoke', at=(0, 250, 647.4)); s.put('actuator_spindle_nut', at=(0, 250, 718)); s.put('emergency_spindle', at=(0, 250, 0)); s.put('emergency_handwheel', at=(0, 250, 776))
    for a in range(15, 375, 30): s.put(s.kind('bolt_m20x60', lambda: hexbolt(20, 60), 'zinc_bolt'), at=(185*cos(a), 250+185*sin(a), 323))
    for a in range(30, 390, 30): s.put('bolt_m16x50', at=(176*cos(a), 250+176*sin(a), 575.4))
    s.put('silencer_pipe', at=(0, 440.4, 350.6), rot=(0, 0, 90)); s.put('silencer', at=(0, 550.4, 481))
    s.put('interlock_valve_body', at=(258, 250, 190), rot=(0, 0, 180)); s.put('interlock_roller_lever', at=(258, 250, 190), rot=(0, 0, 180))
    for q in (-1, 1): s.put(s.kind('bolt_m12x100', lambda: hexbolt(12, 100), 'zinc_bolt'), at=(298.3, 250-q*44, 190-q*46), to=(1, 0, 0))
let_in(s, [(r'service_clip_rail', r'pipe_u_bolt_\d+', .5, 'true'), (r'air_pipe_post', 'pipe_u_bolt_34', .5, 'true'), (r'flank_pipe_arm', 'nut_m6', .3, 'hull'), (r'starting_valve_body', 'washer_m24', .5, 'hull'), (r'starting_valve_actuator_cylinder', 'silencer_pipe', .3, 'hull'), (r'actuator_top_cover', 'bolt_m16x40', .5, 'hull'),
           (r'nipple_dust_cap', 'nut_oil_nipple', 0, 'hull'), (r'indicator_cock', 'cock_cap_chain', .2, 'true'), (r'start_air_main_spool.*', 'gauge_boss', 0, 'hull'), (r'cover_outlet_pipe', 'vent_boss', 0, 'hull'),
           (r'cock_handwheel', 'cock_spindle', 0, 'hull'), (r'relief_valve_guard', 'bolt_m8x22', .3, 'hull'), (r'drain_funnel', 'service_pipe_cock_drain_top', .2, 'true')])
# bright faces of the forged cover: joint and neck, bore of the exhaust valve, seats of studs, injectors, starting and relief valve
s.machined('cylinder_cover', tube(2*R_NECK+3, 966, Z_NECK-Z0+2, (0, 0, Z0-1)), cyl(2*R_BORE2+3, ZT-ZLEDGE+2, (0, 0, ZLEDGE-1)), *[q for a in STUDS for q in (cyl(178, 5.4, pol(a, STUD_PCR, ZT-5)), cyl(114.4, 604, pol(a, STUD_PCR, ZT-600)))], *[by(cyl(133.4, 190, (0, 0, IBZ-1)), T) for a, T in INJ], by(plate(rrect(208, 208, 30), 3).translate((0, 0, -1.5)), SV), by(plate(rrect(152, 152, 24), 3).translate((0, 0, -1.5)), RV), cyl(65, 4, (*IC, ZT-3.6)))
# holes for sensors of the maker's alarm list: the gauges are `wiring`'s, the places are chosen here on straight, free lengths
for k, y in enumerate(CYL): s.port(f'TE{1121+k}A', (XD, y+YD+W/2, 9120), (0, 1, 0), 'wiring', 14.5, 'cooling water after the cylinder: hole 14.5 in the upright length of cover_outlet_pipe, outer face here')
s.port('PT4301C', (MX, -33, MZ+MD/2), (0, 0, 1), 'wiring', 8, 'starting air at the engine: hole 8 on top of the first length of the main, outer face here')
pierce(s, [('cover_outlet_pipe.*', (XD, y+YD+W/2, 9120), (0, 1, 0), 14.5, 12) for y in CYL]+[('start_air_main_spool.*', (MX, -33, MZ+MD/2), (0, 0, 1), 8, 18)])
if 'dry' in sys.argv: print('dry run, nothing written:', len(s.P), 'kinds,', len(s.I), 'pieces placed'); sys.exit()
s.drill(skip=('service_pipe*', 'nut_*', 'pipe_u_bolt_*'))      # a U-bolt lies round the pipe: drilled as a screw it cuts the pipe through
s.save()
