"""The welded bedplate with main bearings, oil pan, thrust block, turning gear.   python dense/subs/bedplate.py -> out/bedplate.npz
Published: overall width 4480, seating face -1800, lowest point -2594, shells 1080 outside, 4 studs M64 x 771 per cap, thrust pads 7 a side of 570 x 410 x 120, bedplate in two pieces of 12.60 and 13.27 m (14 cylinders), welded, white metal shells.
Calculated: the two published lengths put the joint in the gear bay at Y = 11375, the ends at -1225 and 24649.   Everything else is assumed so that it fits the layout."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kit import *; from layout import *
import kit
# ---------------- edges: all kinds are drawn square and broken at the end, by broken.py
def plate(shape, t, c=0, at=(0, 0, 0), to=(0, 0, 1), holes=()): return kit.plate(shape, t, 0, at, to, holes)      # square here: broken() below gives every plate its true chamfer after the holes are drilled
def xz(shape, y0, y1, c=0): return kit.xz(shape, y0, y1)
def yz(shape, x0, x1, c=0): return kit.yz(shape, x0, x1)
from broken import broken_by_size as broken; from teeth import wheel_outline
TURN_PLAY = 1.4          # flywheel and turning pinion: no printed figure found; a slow open drive, 1 to 2 mm assumed. The same figure stands in shaft.py
# ----------------
_plate = plate
def plate(shape, t, c=0, at=(0, 0, 0), to=(0, 0, 1), holes=()):            # the kit's plate turns its outline a quarter when `at` is given without `to`; this one only shifts it
    b = _plate(shape, t, c, holes=holes); return b.translate(tuple(float(q) for q in at)) if tuple(to) == (0, 0, 1) else aimed(b, at, to)
s = Sub('bedplate'); K = s.kind; JT = m3.JoinType
OUTP, INP, CAST = 'paint_green', 'paint_cream', 'paint_cream'          # outside paint, crankcase paint, cast parts
YJ, YA, YE, YWE = 11375, -1175.5, CYL[N-1]+1875.5, 24348.5          # ends of the foot; the 24 thick end plate at the free end outside them make the printed length of 25850 (p. 18-112): Y -1200 to 24650, face at the driving end 1900 past cylinder 1
PWY, PWZ = 23701, 322.5          # probes in the two uppermost fore thrust pads (TE4521A, TS4521S): their cables run in the 21 between pad and wall, then through the rim of the pocket and both walls at this height
TC, RCOL = 74, 1000; PT = 119.9          # collar as subs/shaft.py has it; pad thickness 120 published
YT = 23840                          # section joint, ends (calculated from published lengths), start of the thrust section
ZF, ZT = Z_BED0+50, Z_BED1-60                                         # top of the foot flange, underside of the top flange
rnd = lambda a, r, n=24: a.offset(-r, JT.Miter, 2., 0).offset(r, JT.Round, 2., n)          # round the outer corners of an outline
fil_ = lambda a, r, n=24: a.offset(r, JT.Miter, 2., 0).offset(-r, JT.Round, 2., n)
R3 = lambda w, h, at=(0, 0): CS.square((w, h), True).translate(at)
def bead_(L, w):
    """fillet weld of leg w along +X in the corner between the planes Z=0 and Y=0, with the ripple of its runs"""
    k = max(2, int(min(L/w*.9, 170))); V = []; F = []
    for i in range(k+1):
        q = w*(1.06 if i % 2 else .9); V += [(L*i/k, -.4, -.4), (L*i/k, q, -.4), (L*i/k, .66*q, .66*q), (L*i/k, -.4, q)]
    for i in range(k):
        for a in range(4): b = (a+1) % 4; F += [(i*4+a, i*4+b, i*4+4+b), (i*4+a, i*4+4+b, i*4+4+a)]
    F += [(0, 2, 1), (0, 3, 2), (4*k, 4*k+1, 4*k+2), (4*k, 4*k+2, 4*k+3)]; return solid(V, F)
def fillet(p, q, n1, n2, w=12, mat_='steel'):
    """place a weld from p to q in the corner whose two open directions are n1 and n2"""
    p, q, n1, n2 = (np.array(a, float) for a in (p, q, n1, n2)); d = q-p; L = float(np.linalg.norm(d)); d /= L
    if np.dot(np.cross(d, n1), n2) < 0: p, d = q, -d
    T = np.eye(4); T[:3, 0], T[:3, 1], T[:3, 2], T[:3, 3] = d, n1, n2, p; s.put(K(f'fillet_weld_{L:.0f}_{w}', lambda: bead_(L, w), mat_), T=T)
def side(sd, y): return s.frame(at=(0, y, 0), rot=(0, 0, 0 if sd > 0 else 180))
def rz(a): return mat(rot=(0, 0, a))

FP = lambda od: {114: dict(od=220, pcd=180, n=8, d=16, t=18), 273: dict(od=430, pcd=390, n=12, d=20, t=22), 76: dict(od=185, pcd=145, n=4, d=16, t=16), 168: dict(od=285, pcd=240, n=8, d=20, t=20)}[od]      # flange sizes agreed with subs/pipes.py
SY = 240                                                             # the bearing thermometer leaves the wall this far behind each PLANE
# ================================================================ 1  bearing girders
# Main bearing: sizes from the spare-parts page of the sister engine (RTA96C Marine Installation Manual, p. K-4): shell 1080 x 425 and 247 kg, at the driving end 340 long and 185 kg; cover 1350 x 925 x 405 and 1001 kg,
# at the driving end 320 long and 927 kg; bolt M64 x 771, 11.7 kg; round nut 130 x 95, 2.8 kg. The form (ring, web with a pocket on both sides, shoulders for a pair of bolts, flat top) follows the picture there. The pitch of a pair
# comes from the double jack 94114 (296 over two nuts); how far the pairs stand from the middle, the height of the shoulders and the joint are ours. That the narrow bearing is number 2, beside the thrust collar, is our reading of "driving end"
RS = D_SHELL/2; XS, DYS = 605, 75; CAPW, SEAT, LS = 675, 529, 425; PK = CAPW+17; XC = 1085; ZO = -400          # ZO: height of the oil inlet
B2Y = -42; DYP = lambda b2: (-DYS+B2Y, DYS+B2Y) if b2 else (-DYS, DYS); ENDY = lambda b2: (-LS/2, 340-LS/2) if b2 else (-LS/2, LS/2)          # the narrow bearing is 85 shorter, all of it on the side of the collar
KY = lambda b2: 80 if b2 else 150          # the keeper of the shell
def girder_cast(kind=''):
    """'' under every A-frame; 'thrust' for main bearing 2, whose aft side carries the fore pads of the thrust bearing; 'block' for main bearing 1 in the thrust block: no tie rods, no column on it"""
    o = R3(2*XC, 424+1755, (0, (424-1755)/2)); o = o-R3(2*PK, 900, (0, 450)); o = rnd(o, 14, 16); g = xz(o, -175, 175, 4)
    c = R3(1590, 1690, (0, -1715+845)) ^ R3(3000, 1711-40, (0, -1715+835)); c = c-circ(0, 0, 2*672, 64)
    for sg in (1, -1): c = c-R3(340, 520, (sg*680, -200))                                           # solid round the studs and the oil passages
    for a, w in ((270, 40), (238, 34), (302, 34)): c = c-CS.square((2200, w), True).translate((1100, 0)).rotate(a)
    c = c-R3(3000, 36, (0, -1290)); c = rnd(c, 34)
    core = xz(c, -140, 140); th, bl = kind == 'thrust', kind == 'block'; low = []
    # A recess low on both sides, open down to the bottom flange: the support 94141 for lifting the shaft is 1430 long (RTA96C Marine Installation Manual, p. J-10) and lies along the shaft from girder to girder (X92DF Maintenance Manual, Fig 6-8),
    # and girders 350 thick leave only 1330. That the ends reach into the girders follows from the two sheets; the size of the recess is ours: 74 deep, 345 high, 730 wide so that the support can be swung in
    if not bl:
        for sg in ((-1,) if th else (1, -1)): core = core-xz(R3(800, 400, (0, -1580)), *sorted((sg*66, sg*175))); low.append(xz(rnd(CS.square((730, 700), True).translate((0, -1761)), 40), *sorted((sg*101, sg*300))))
    h = []; rims = []
    for sg in (1, -1):
        for x, z, w, t in ((560, -960, 230, 330), (200, -1010, 190, 330), (640, -1500, 270, 260))+(((190, -1500, 220, 260),) if bl else ()):
            q = rrect(w, t, 88, (sg*x, z)); h.append(xz(q, -300, 300)); rims.append(xz(q.offset(26, JT.Round, 2., 24), -192, 175 if th else 192, 5))
    heads = [plate(R3(XC-PK-1, 428, (sg*(XC+PK-1)/2, 0)), 40, 2, (0, 0, 384)) for sg in (1, -1)]; g = union([g]+heads)
    boss = [cyl(2*RS+170, 400, (0, -200, 0), 'y', 8) ^ box(3000, 500, 1000, (0, 0, -500.5))]
    g = cut(union([g]+rims+boss), [core, cyl(2*RS, 900, (0, -450, 0), 'y', n=128)]+h+low)
    if th:          # a wall 56 thick behind the pads, closed ring round their pocket; the sleeve that is left carries the shell to its end
        g = union(g, xz(o ^ (circ(0, 0, 2094, 96)-circ(0, 0, 1160, 96)), 44, 100.2), xz(o ^ (circ(0, 0, 2094, 96)-circ(0, 0, 2020, 96)), 99, 175))-xz(circ(0, 0, 2024, 128)-circ(0, 0, 1170, 128), 100.2, 500)
        g = cut(g, [cyl(14, 160, (sg*940, PWY-23590, PWZ), (sg, 0, 0), n=16) for sg in (1, -1)])
        g = g-cyl(2*RS, 900, (0, -450, 0), 'y', n=128)-cyl(2*584, 400, (0, 118, 0), 'y', n=96)
    dr = ([] if bl else [cyl(180, 2400, (sg*TIE_X, 0, -1800)) for sg in (1, -1)])+[cyl(57.5, 260, (sg*XS, y, -132), n=48) for sg in (1, -1) for y in DYP(th)]+[cyl(44, 900, (190, t*118, ZO), 'x') for t in ((-1,) if th else (1, -1))]
    dr += [cyl(25, 90, (sg*1010, q*187, 383), n=12) for sg in (1, -1) for q in (1, -1)] if not bl else []
    dr += [cyl(13.5, 200, (-150, 0, -499.4), (-.3, 0, -1)), cyl(44, 200, (-184.6, 0, -614.6), (-.3, 0, -1))]+[cyl(16.1, 60, (XC-59, y, ZO+z), 'x') for y in (-116, 116) for z in (-70, 70)]+[ box(64, 62, 32, (-RS-2, KY(th), -.2))]
    return cut(g, dr)
s.part('bearing_girder', girder_cast(), CAST, 'cast steel, cored, webs of 35 to 40; the shape inside is assumed. The recess at the foot takes the end of the support for lifting the shaft')
for n_, d in (('a', 1), ('b', -1)): s.part('bearing_girder_gear_bay_'+n_, girder_cast(), CAST)
s.part('bearing_girder_thrust', girder_cast('thrust'), CAST, 'girder of main bearing 2: its aft side is the seat of the seven fore thrust pads. The manual puts the thrust bearing into this girder; how it is shaped is assumed')
def wall_in(z):  # inner face of the crankcase side wall of the bedplate
    return 2040 if z >= -750 else 1965 if z <= -1080 else 1965+75*(z+1080)/330
HOLES = [(1470, 60, 420, 400), (1480, -800, 460, 460), (1500, -1480, 480, 300)]
def side_plate():
    q = poly([(XC+3, 380), (2038, 380), (2038, -750), (1963, -1080), (1963, ZF+1), (1400, ZF+1), (1400, -1754), (XC+3, -1754)])
    for x, z, w, h in HOLES: q = q-rrect(w, h, 120, (x, z))
    for x, z in ((XC+3, 380), (2038, 380), (1963, ZF+1), (XC+3, -1754)): q = q-circ(x, z, 90)                 # mouse holes so that the seams can run through
    return xz(q, 0, 30, 2)
s.part('cross_girder_plate', side_plate(), INP); s.part('cross_girder_plate_gear_bay', cut(side_plate(), [cyl(16.1, 60, (1941.4*cos(q)-e*sin(q), -15, 1941.4*sin(q)+e*cos(q)), 'y', n=14) for q in (307, 323) for e in (-22, 22)]), INP, 'with four tapped holes for the oil shield under the crank wheel')
for i, (x, z, w, h) in enumerate(HOLES): K(f'hole_collar_{i}', lambda: xz(rrect(w-1, h-1, 119)-rrect(w-29, h-29, 105), 0, 62, 3), INP, 'lightening_hole_collar_'+'abc'[i])
def c_rib(L, w, t=18):
    q = R3(L, w)-rrect(L-150, w*.46, w*.2, (0, 0)); 
    for x in (-1, 1): q = q-circ(x*L/2, w/2, 60)-circ(x*L/2, -w/2, 60)
    return plate(q, t, 1.5, (0, 0, -t/2))
s.part('cross_girder_rib', c_rib(2036-XC-4, 288), INP); s.part('cross_girder_rib_low', c_rib(1962-XC-4, 288), INP)
s.part('girder_top_pad', cut(bx((XC+2, -214, 384), (2004, 214, 424), 2), [cyl(25, 90, (1010+118*i, q*187, 383), n=12) for i in range(1, 9) for q in (1, -1)]), 'ground', 'machined seat of the A-frame')
def bottom_flange():
    q = rnd(poly([(-1398, -300), (-800, -300), (-520, -192), (520, -192), (800, -300), (1398, -300), (1398, 300), (800, 300), (520, 192), (-520, 192), (-800, 300), (-1398, 300)]), 40)
    for sg in (1, -1): q = q-circ(sg*TIE_X, 0, 182)
    return plate(q, 44, 2, (0, 0, -1800))
s.part('girder_bottom_flange', bottom_flange(), INP)
s.part('tie_nut_seat', tube(340, 184, 5, (0, 0, -1805.3), c=1), 'ground', 'machined seat for the lower tie-rod nut')

# ================================================================ 2  main bearing
def shell(lo, b2=False):
    y0, y1 = ENDY(b2); a = tube(2*RS+.1, 2*499.35, y1-y0, (0, y0, 0), 'y', 2, 128) ^ box(1300, 500, 700, (0, 0, -350.4 if lo else 350.4))
    if lo: return cut(a, [box(60, y1-y0-80, 90, (sg*505, (y0+y1)/2, -20)) for sg in (1, -1)]+[cyl(40, 300, (300, t*118, ZO), (1, 0, 0)) for t in ((-1,) if b2 else (1, -1))]+[box(46, 60, 18, (-RS+10, KY(b2), -6)), cyl(13.5, 120, (-135, 0, -449), (-.3, 0, -1))])
    return cut(a, [cyl(48, 99, (0, 0, 480)), tube(1012, 960, 46, (0, -23, 0), 'y', n=96)])
for e_ in ('', '_2'): s.part('main_shell_lower'+e_, shell(1, e_ != ''), 'steel'); s.part('main_shell_upper'+e_, shell(0, e_ != ''), 'steel')
def lining(lo, b2=False):
    y0, y1 = ENDY(b2); a = tube(2*499, 2*495.35, y1-y0-6, (0, y0+3, 0), 'y', n=128) ^ box(1300, 500, 700, (0, 0, -350.6 if lo else 350.6))
    return cut(a, [box(60, y1-y0-84, 80, (sg*505, (y0+y1)/2, -20)) for sg in (1, -1)]) if lo else cut(a, [tube(1012, 960, 40, (0, -20, 0), 'y', n=96)]+[cyl(46, 99, (0, 0, 470))])
for e_ in ('', '_2'):
    s.part('white_metal_lower'+e_, lining(1, e_ != ''), 'white_metal'); y0_, y1_ = ENDY(e_ != '')
    for q, (a, b) in enumerate(((y0_+3, -20.5), (20.5, y1_-3))): s.part('white_metal_upper_'+'ab'[q]+e_, tube(2*499, 2*495.35, b-a, (0, a, 0), 'y', n=128) ^ box(1300, 500, 700, (0, 0, 350.6)), 'white_metal')
CAPZ = 915; EYEX, EYEZ = 462, 585          # flat top at CAPZ+10 = 925; the eye bolts of the cap
def cap(b2=False):
    y0, y1 = (-202.5, 117.5) if b2 else (-202.5, 202.5); ym = B2Y if b2 else 0; a0, a1 = ym-142, ym+142; up = box(3000, 900, 1400, (0, 0, 700.6))
    h = [(0, 925), (165, 925), (190, 917), (218, 890), (250, 838), (300, 760), (352, 690), (398, 610), (412, 592), (430, EYEZ), (510, EYEZ), (521, 572), (524, SEAT+6), (533, SEAT), (CAPW, SEAT), (CAPW, 392), (560, 290), (532, 262), (520, 225), (520, .6)]
    body = xz(rnd(poly(h+[(-x, z) for x, z in h[::-1]]), 9), a0, a1, 6)
    pocket = fil_(rnd(poly([(0, 833), (150, 833), (196, 770), (262, 668), (330, 560), (385, 470), (430, 380), (430, 225), (0, 225)]+[(-x, z) for x, z in [(430, 225), (430, 380), (385, 470), (330, 560), (262, 668), (196, 770), (150, 833)]])-circ(0, 0, 2*655, 128), 46), 2)          # what is taken out of the web on both sides
    tw = 44 if b2 else 34; body = body-xz(pocket, a0-20, ym-tw)-xz(pocket, ym+tw, a1+20)
    ring_ = tube(2*(RS+75), 2*RS-40, min(y1, 98)-y0, (0, y0, 0), 'y', 6, 128) if b2 else tube(2*(RS+75), 2*RS-40, y1-y0, (0, y0, 0), 'y', 6, 128); foot = xz(R3(2*CAPW, 160, (0, 80)), y0, min(y1, 98), 6)
    g = union(body, ring_ ^ up, foot ^ up, *([tube(2*(RS+43), 2*RS-40, y1-y0, (0, y0, 0), 'y', 3, 128) ^ up] if b2 else []))
    t = [cyl(2*RS, 900, (0, -450, 0), 'y', n=128), cyl(56, 600, (0, 0, 500))]+[q for sg in (1, -1) for y in DYP(b2) for q in (cyl(69, 900, (sg*XS, y, -9)), lathe([(0, SEAT-40), (43.4, SEAT-35.4), (49.4, SEAT+.1), (49.4, SEAT+9), (0, SEAT+9)], 40).translate((sg*XS, y, 0)))]
    t += [cyl(23.2, 60, (sg*EYEX, ym, EYEZ-55)) for sg in (1, -1)]+[cyl(20.4, 42, (x, ym+y, 925-40), n=16) for x, y in ((-105, -70), (-105, 70), (105, -70), (105, 70))]          # the maker's picture shows a group of holes in the flat top; what they carry is not said
    return cut(g, t+[box(44, 44, 26, (-RS-10, KY(b2), 0))])
s.part('main_bearing_cap', cap(), 'paint_white', 'white as in the works photograph. 1350 x 925 x 405 published, the form after the picture on the same page'); s.part('main_bearing_cap_2', cap(True), 'paint_white', 'the narrow one: 320 long, published for the driving end; that it is bearing 2, where the thrust pads need the room, is our reading')
def mstud():
    b = SEAT-654; return union(lathe([(0, b), (22, b), (26, b+6), (26, b+54), (31.6, b+60), (0, b+60)], 32), thread(64, 70).translate((0, 0, b+59)), lathe([(0, b+128), (31.6, b+128), (20, b+193), (20, SEAT-95), (30.5, SEAT-35), (31.6, SEAT-2), (0, SEAT-2)], 32), thread(64, 119).translate((0, 0, SEAT-2)), cyl(56, 3, (0, 0, SEAT+116.5), c=1))
s.part('main_stud', mstud(), 'black_bolt', 'waisted, M64 x 771 published')
s.part('main_stud_nut', cut(lathe([(0, SEAT-35), (43, SEAT-35), (49, SEAT+.2), (62, SEAT+.2), (65, SEAT+3), (65, SEAT+52), (57, SEAT+60), (0, SEAT+60)], 48)-cyl(57.5, 200, (0, 0, SEAT-60), n=48), [cyl(10, 30, (44*cos(a), 44*sin(a), SEAT+30), (cos(a), sin(a), 0), n=12) for a in range(0, 360, 90)]), 'turned', 'round nut 130 x 95, published; its cone sits in the cap, the four holes take the tommy bar')
def lockplate():
    q = R3(120, 64, (0, 82))+CS([np.array([(-54, 0), (54, 0), (54, 60), (-54, 60)], float)])-CS([np.array([(50.8/ .866*cos(60*i), 50.8/.866*sin(60*i)) for i in range(6)], float)]); return plate(rnd(q, 5), 6, .8, (0, 0, 339))

def driprings(up):
    a = lathe([(RS+6, 0), (RS+58, 0), (RS+58, 5), (RS+16, 5), (RS+16, 9.5), (RS+6, 9.5)], 96).rotate((-90, 0, 0)) ^ box(3000, 100, 1000, (0, 0, 500.5 if up else -500.5)); return cut(a, [cyl(9, 60, ((RS+36)*cos(q), -20, (RS+36)*sin(q)), 'y') for q in RA(up)])
RA = lambda up: [(k if up else -k) for k in (12, 51, 90, 129, 168)]
for up in (0, 1): s.part('oil_drip_ring_'+('upper' if up else 'lower'), driprings(up).translate((0, 200.4, 0)), 'steel')
s.part('drip_ring_screw', lathe([(0, 0), (8, 0), (8, 3), (5, 5.5), (0, 5.5)], 12).translate((0, 0, 5.2)), 'zinc_bolt')
s.part('cap_side_liner', cut(box(14, 300, 130, (PK-8, 0, 80), 2), [cyl(14, 99, (PK-35, k, 80), 'x') for k in (-90, 90)]), 'ground', 'fitted guide between cap and girder'); s.part('cap_side_liner_2', cut(box(14, 249, 130, (PK-8, -25.5, 80), 2), [cyl(14, 99, (PK-35, k, 80), 'x') for k in (-90, 60)]), 'ground')
s.part('shell_keeper', cut(box(54, 56, 14, (-RS+2, 0, -8), 2), cyl(11, 40, (-RS-10, 0, -20))), 'steel')
s.part('eyebolt_m24', union(cyl(23, 40, (0, 0, -40)), cyl(52, 10, c=2), M(sweep([(26*cos(a), 0, 40+26*sin(a)) for a in range(-90, 271, 15)], 13, 0, n=10).to_mesh())), 'zinc_bolt') if False else None
def eyebolt(d):
    r = .95*d; t = np.arange(24)*2*np.pi/24; a = np.arange(10)*2*np.pi/10; w = .28*d; V = np.concatenate([np.c_[(r+w*np.cos(a))*np.cos(u), w*np.sin(a), (r+w*np.cos(a))*np.sin(u)] for u in t]); F = []; i = np.arange(10); j = (i+1) % 10
    for u in range(24): v = (u+1) % 24; F += [np.c_[u*10+i, v*10+i, v*10+j], np.c_[u*10+i, v*10+j, u*10+j]]
    return union(solid(V, np.concatenate(F)).translate((0, 0, r+w+.3*d)), cyl(2*d, .36*d, c=1.5), cyl(.96*d, 1.4*d, (0, 0, -1.4*d)))
s.part('cap_eyebolt', eyebolt(24), 'zinc_bolt', 'on the shoulders between the two nuts, so that the cap can rise under the arch of the A-frame')
s.part('cap_vent_plug', union(cyl(90, 14, c=2), M.extrude(hexagon(46), 26).translate((0, 0, 13)), cyl(54, 60, (0, 0, -60))), 'steel')
s.part('bearing_temp_probe', union(cyl(12, 120, (0, 0, -14)), M.extrude(hexagon(27), 14).translate((0, 0, 104)), cyl(20, 40, (0, 0, 118), c=2), cyl(26, 22, (0, 0, 156), c=2)), 'stainless')
# oil inlet
s.part('oil_distributor', cut(box(52, 286, 200, (XC+26.5, 0, ZO), 6), [box(30, 262, 50, (XC+10, 0, ZO)), cyl(100, 90, (XC, 0, ZO), 'x')]+[cyl(17, 99, (XC-19, y, ZO+z), 'x') for y in (-116, 116) for z in (-70, 70)]), 'steel')
ZL = MAINS['lube_main'][1]-MAINS['lube_main'][2]/2; XL = MAINS['lube_main'][0]
s.part('bearing_oil_pipe', sweep([(XC+53.4, 0, ZO), (2262-1.6, 0, ZO)], 114, 0, 102), 'steel')
s.part('bearing_oil_elbow', sweep([(2263.6, 0, ZO), (2420, 0, ZO), (2420, 0, 2080), (XL, 0, 2330), (XL, 0, ZL-101)], 114, 150, 102, n=28), 'steel')

s.part('wall_seal_collar', tube(200, 115.5, 14, (0, 0, 0), 'x', 3), OUTP)
s.part('wall_blank_cover', cut(plate(circ(0, 0, 240, 40), 14, 2), [cyl(13, 40, (96*cos(a), 96*sin(a), -9)) for a in range(0, 360, 60)]), OUTP)
s.part('bearing_temp_head', cut(union(cyl(48, 10, c=2), cyl(24, 30), lathe([(0, 24), (36, 24), (38, 26), (38, 48), (34, 54), (0, 54)], 28), M.extrude(hexagon(24), 12).translate((0, 0, 53)), cyl(18, 18, (0, 0, 64), c=2)), cyl(10.6, 40, (0, 0, -1))), 'cast', 'connection head of the thermometer'); s.part('cable_gland', cut(union(M.extrude(hexagon(28), 12), cyl(22, 26, c=2)), cyl(10.6, 40, (0, 0, -5))), 'brass')

_st = {'0': [(0, 0), (1, 0), (1, 2), (0, 2), (0, 0)], '1': [(.2, 1.6), (.6, 2), (.6, 0)], '2': [(0, 2), (1, 2), (1, 1), (0, 1), (0, 0), (1, 0)], '3': [(0, 2), (1, 2), (.4, 1.1), (1, .9), (1, 0), (0, 0)], '4': [(.8, 0), (.8, 2), (0, .7), (1.1, .7)], '5': [(1, 2), (0, 2), (0, 1.1), (1, 1.1), (1, 0), (0, 0)], '6': [(1, 2), (0, 1.6), (0, 0), (1, 0), (1, 1), (0, 1)], '7': [(0, 2), (1, 2), (.3, 0)], '8': [(0, 0), (1, 0), (1, 2), (0, 2), (0, 0), (0, 1), (1, 1)], '9': [(0, 0), (1, .4), (1, 2), (0, 2), (0, 1), (1, 1)]}
def number(n, h, t):
    """figures h high, raised t, centred"""
    o = []; k = h/2; w = .11*h; tx = str(n); W = len(tx)*1.6*k-.6*k
    for i, c in enumerate(tx): o += [CS.batch_hull([CS.circle(w/2, 10).translate((x*k+i*1.6*k-W/2, z*k-k)) for x, z in (a, b)]) for a, b in zip(_st[c], _st[c][1:])]
    return M.extrude(reads(CS.batch_boolean(o, m3.OpType.Add)), t)
s.part('bearing_number_tag', plate(rrect(120, 84, 10), 3, .5), 'paint_red')
s.part('crankcase_rung', union(sweep([(0, -145, 0), (-105, -145, 0), (-105, 145, 0), (0, 145, 0)], 24, 34, n=12), box(5, 60, 60, (-2, -145, 0), 1), box(5, 60, 60, (-2, 145, 0), 1)), 'steel', 'bent-bar step')
s.part('wall_stringer_plane', bx((2170.6, -140, -567), (2224, 140, -553), 1), OUTP)
def bearing_core(n, b2=False, block=False):
    """shells, cap, studs, oil inlet and thermometer of main bearing n; the caller stands in the middle of the bearing"""
    for q in ('main_shell_lower', 'main_shell_upper', 'white_metal_lower', 'white_metal_upper_a', 'white_metal_upper_b', 'main_bearing_cap'): s.put(q+('_2' if b2 else ''))
    s.put('shell_keeper', at=(0, KY(b2), 0)); s.bolted(10, [mat((-RS-10, KY(b2), -1))], 28, head='cap')
    for sg in (1, -1):
        with s.frame(rot=(0, 0, 0 if sg > 0 else 180)):
            if not b2: s.put('cap_side_liner'); s.put('cap_eyebolt', at=(EYEX, 0, EYEZ+.2), rot=(0, 0, 90))
        if b2: s.put('cap_side_liner_2') if sg > 0 else s.put('cap_side_liner_2', at=(-2*(PK-8), 0, 0)); s.put('cap_eyebolt', at=(sg*EYEX, B2Y, EYEZ+.2), rot=(0, 0, 90))
        for y in DYP(b2):
            for q in ('main_stud', 'main_stud_nut'): s.put(q, at=(sg*XS, y, 0))
    for t in ((-1,) if b2 else (1, -1)):
        for up in (0, 1):
            s.put('oil_drip_ring_'+('upper' if up else 'lower'), at=(0, t*2.5*up, 0), rot=(0, 0, 0 if t > 0 else 180))
            for a in RA(up): s.put('drip_ring_screw', T=aim(((RS+36)*cos(a), t*(200.4+2.5*up), (RS+36)*sin(a)), (0, t, 0)))
    nn = s.kind(f'bearing_number_{n}', lambda: number(n, 54, 2.5), 'paint_white')
    for t in ((-1,) if b2 else (1, -1)): T = aim((-455, (B2Y if b2 else 0)+t*142.3, 515), (0, t, 0)); s.put('bearing_number_tag', T=T); s.put(nn, T=T@mat((0, 0, 3.2)))
    s.put('cap_vent_plug', at=(0, 0, CAPZ+10.3))
    # oil inlet, from the main on the exhaust side
    s.put('oil_distributor'); s.bolted(16, [aim((XC+52.5, y_, ZO+z), (1, 0, 0)) for y_ in (-116, 116) for z in (-70, 70)], 80); s.put('bearing_oil_pipe')
    s.put('oil_pipe_collar') if 'oil_pipe_collar' in s.P else s.put(s.part('oil_pipe_collar', tube(164, 114.8, 20, (XC+54, 0, ZO), 'x', 3), 'steel')); FO = K('oil_inlet_flange', lambda: flange(220, 114.6, 18, 180, 8, 16), 'steel')
    if block: s.put(FO, T=aim((2261.4, 0, ZO), (1, 0, 0))); s.port('bearing_1_oil_in', (2261.4, 0, ZO), (1, 0, 0), 'pipes', 114, 'flange 220/180, 8 x M16, 18 thick: feed of main bearing 1, a branch from the end of the lube main')
    else:
        s.put('bearing_oil_elbow'); s.joint((2262, 0, ZO), (-1, 0, 0), 114, FP(114), id=114.6)
        s.put(FO, T=mat((XL, 0, ZL-100))); s.port('bearing_oil_inlet', (XL, 0, ZL-100), (0, 0, 1), 'pipes', 114, 'flange 220/180, 8 x M16, 18 thick: a nozzle on the lube main above comes down to it')
    # temperature probe in the lower shell, its cable along the girder to a box outside
    d = np.array((-.3, 0, -1.)); d /= np.linalg.norm(d); p0 = np.array((-155.5, 0, -518.)); s.put('bearing_temp_probe', at=p0, to=d); pe = p0+d*178; m = -1 if b2 else 1; sy = SY1_ if block else m*SY
    if block: s.cable('bearing_probe_cable_1', [pe, pe+d*70]+PC1, 9, 'cable_grey', None, r=40); [s.put('cable_saddle', at=(x, y, -1215)) for x, y in ((-1130, SY1), (-1895, SY1_))]
    else:
        n_ = 'bearing_probe_cable'+('_2' if b2 else '')
        if n_ not in s.P: s.cable(n_, [pe, pe+d*70, (-215, m*60, -900), (-230, m*170, -930), (-300, m*202, -1000), (-420, m*206, -1200), (-560, m*199, -1215), (-1800, m*199, -1215), (-1925, sy, -1215), (-2172, sy, -1215)], 9, 'cable_grey', None, r=40)
        else: s.put(n_)
        for x in range(-1720, -700, 160): s.put(K('cable_saddle', lambda: union(tube(16, 9.4, 14, (-7, 0, 0), 'x'), box(14, 34, 3, (0, 0, -6.5)), box(14, 17, 3.4, (0, 0, -6.4)))-cyl(9.4, 30, (-15, 0, 0), 'x'), 'galv'), T=mat((x, m*199, -1215), (-90*m, 0, 0))) if abs(x+1480) > 260 else None
    s.put('cable_gland', T=aim((-1964.5, sy, -1215), (1, 0, 0))); s.put('bearing_temp_head', T=aim((-2170.6, sy, -1215), (-1, 0, 0))); s.port('bearing_temp_head', (-2253, sy, -1215), (-1, 0, 0), 'wiring', 9, f'gland of the thermometer head of main bearing {n}')
SY1 = 80; SY1_ = 23935-BEARING_1; PC1 = [(-215, 60, -900), (-260, 80, -1050), (-420, 80, -1215), (-1300, SY1, -1215), (-1300, SY1_, -1215), (-2172, SY1_, -1215)]          # cable of bearing 1: through the hollow of its girder, forward through the side plate and out through the wall
def outside_plate(sg, n, y=0, z=-760): T = aim((sg*2170.6, y, z), (sg, 0, 0)); s.put(s.kind('bearing_plate_outside', lambda: plate(rrect(150, 110, 8), 3, .5), 'paint_white'), T=T); s.put(s.kind(f'bearing_number_outside_{n}', lambda: number(n, 70, 1.5), 'plastic_black'), T=T@mat((0, 0, 3.2)))
def bearing(y, i):
    with s.frame(at=(0, y, 0), cyl=min(14, i+1)):
        s.put({7: 'bearing_girder_gear_bay_a', 8: 'bearing_girder_gear_bay_b', 15: 'bearing_girder_thrust'}.get(i, 'bearing_girder')); s.put('girder_bottom_flange')
        for sg in (1, -1): s.put('tie_nut_seat', at=(sg*TIE_X, 0, 0))
        for sg in (1, -1):
            with s.frame(rot=(0, 0, 0 if sg > 0 else 180)):
                for t in (1, -1):
                    s.put('cross_girder_plate'+('_gear_bay' if sg*t == {7: 1, 8: -1}.get(i) else ''), at=(0, 145 if t > 0 else -175, 0))
                    for k in range(3): s.put(f'lightening_hole_collar_{"abc"[k]}', at=(HOLES[k][0], 129 if t > 0 else -191, HOLES[k][1]))
                    fillet((XC, t*175, 380), (XC, t*175, -1750), (1, 0, 0), (0, t, 0), 14)                         # cast steel to plate
                    fillet((2004, t*175, 384), (XC+4, t*175, 384), (0, t, 0), (0, 0, -1), 10)
                    fillet((XC, t*175, -1755.5), (1398, t*175, -1755.5), (0, t, 0), (0, 0, 1), 12); fillet((1404, t*175, ZF), (1960, t*175, ZF), (0, t, 0), (0, 0, 1), 12)
                    fillet((2039, t*175, 361), (2039, t*175, -748), (-1, 0, 0), (0, t, 0), 12); fillet((1964.5, t*175, -1084), (1964.5, t*175, ZF+2), (-1, 0, 0), (0, t, 0), 12)
                s.put('girder_top_pad'); s.port('column_seat', (1480, 0, 424), (0, 0, 1), 'frame', 0, 'pad 214 each side of the plane, x 777..2004; tapped M24 at x 1010+118i, y +-187; tie-rod hole 180 at x 920'); xm = (XC+2036)/2; s.put('cross_girder_rib', at=(xm, 0, -240)); s.put('cross_girder_rib', at=(xm, 0, -540)); s.put('cross_girder_rib_low', at=((XC+1962)/2, 0, -1180))
        bearing_core(NB(i), i == 15)
        for sg in (1, -1):
            for k in range(7):
                z = 230-300*k; e = -1 if i in (7, 15) else 1
                if z > -1700: s.put('crankcase_rung', at=(sg*(wall_in(z)-.6), e*400, z), rot=(0, 12.8 if -1080 < z < -750 else 0, 0 if sg > 0 else 180))
            with s.frame(rot=(0, 0, 0 if sg > 0 else 180)): s.put('wall_stringer_plane')
            outside_plate(sg, NB(i), sg*30)
for i, y in enumerate(PLANES): bearing(y, i)

# ================================================================ 3  longitudinal girders, one length per bay
def wall_inner(L, lo, hi, sn, s2=None):
    a = poly([(2040, ZT-1), (2040, -750), (1965, -1080), (1965, ZF+1), (1995, ZF+1), (1995, -1084), (2070, -754), (2070, ZT-1)]); a = xz(a, -L/2+1, L/2-1, 0)
    return cut(a, [cyl(150, 200, (1950, k*L/2, ZO), 'x') for k, f in ((-1, lo), (1, hi)) if f]+[cyl(20, 200, (1930, y, -1215), 'x') for y in (sn, s2) if y is not None]+(TH(1) if 700 < L < 1600 and sn is not None else []))
YB = (23590+YWE)/2; YOIL = 24225.9; TI, TS, B1_ = (YB-YOIL, -700), (YB-23935, -1215), BEARING_1-YB          # places in the wall's own frame, fuel side: thrust oil in, thermometer of bearing 1; exhaust side: oil of bearing 1
PW = lambda L, sd: [cyl(20, 400, (1900, sd*(PWY-YB), PWZ), 'x', n=24)] if abs(L-(YWE-23590)) < 2 else []
TH = lambda q=0: [cyl(92, 300, (1900, *TI), 'x'), cyl(20, 300, (1900, *TS), 'x')]
OV = lambda L, sd=1: [-210, 210] if L > 1600 else [79] if L > 700 and sd > 0 else []
OS = lambda L, sd=1: [-562, 562] if L > 1600 else [84] if L > 700 and sd < 0 else []
RB = lambda L, sd=1: [-690, -420, 0, 420, 690] if L > 1600 else ([-228, 330] if sd > 0 else [-59, 228]) if L > 700 else [0]
BLK = lambda L, lo, hi: [(k*L/2+96*cos(a), ZO+96*sin(a)) for k, f in ((-1, lo), (1, hi)) if f for a in range(0, 360, 60)]
def wall_outer(L, lo, hi, sn, sd=1, s2=None):
    q = R3(L-2, ZT-1+1300, (0, (ZT-1-1300)/2)); th = 700 < L < 1600 and sn is not None
    for y in OV(L, sd): q = q-rrect(250, 700, 120, (y, -110))-circ(y, -880, 240)
    for y in OS(L, sd): q = q-rrect(150, 420, 74, (y, 20))-circ(y, -760, 150)
    for k, f in ((-1, lo), (1, hi)): q = q-circ(k*L/2, ZO, 150) if f else q
    for y in (sn, s2): q = q-circ(y, -1215, 20) if y is not None else q
    a = yz(q, 2140, 2170, 2); return cut(a, TH()) if th else a
def ribweb():
    q = poly([(2170.6, -1299), (2224.3, -1299), (2224.3, 286), (2200, 340), (2170.6, 340)])
    for z in (-1090, -820, 60, 200): q = q-rrect(26, 110, 12, (2198, z))
    return union(xz(q-circ(2170.6, -1299, 44)-circ(2170.6, -560, 60), -7, 7, 1), box(13, 96, 1575, (2230.6, 0, -511), 3))
s.part('outer_wall_rib', ribweb(), OUTP, 'T-shaped rib, web pierced for drains and cables')
def dia():  # diaphragm between the two walls, C-shaped
    q = poly([(2071, ZT-3), (2139, ZT-3), (2139, -1299), (1996, -1299), (1996, -1084), (2071, -754)]); q = q-rrect(50, 560, 24, (2139, -80))-rrect(80, 260, 38, (2139, -900))-circ(2139, ZT-3, 40)-circ(2071, ZT-3, 40)-circ(1996, -1299, 60)-circ(2139, -1299, 60); return xz(q, -9, 9, 1.5)
s.part('girder_c_rib', dia(), OUTP)
def topfl(L, z0, z1, hole=True, x0=2006, x1=2240, c=4): q = plate(R3(x1-x0, L-1, ((x0+x1)/2, 0)), z1-z0, c, (0, 0, z0)); return cut(q, [cyl(39, 200, (2204, y, 300)) for y in FB(L)]) if hole else q
FB = lambda L: [(-L/2+105)+210*i for i in range(int(round((L-1)//210)))] if L > 1600 else [-70, 70]
def footfl(L): return plate(R3(579, L-1, (1689.5, 0)), 50, 3, (0, 0, -1800))
PB = lambda L: list(np.linspace(-L/2+70, L/2-70, max(2, round((L-140)/140)+1)))
gus = rnd(poly([(1997, ZF+1), (2225, ZF+1), (2225, -1650), (2176, -1331), (1997, -1331)]), 10)-circ(1997, ZF+1, 60)-circ(1997, -1331, 60)-circ(2075, -1560, 90)
s.part('foot_gusset', xz(gus, -11, 11, 2), OUTP)
# Holding down, as the maker prints it for this very engine: Engine Seating 14RT-flex96C-B, drawing 107.402.978 (RT-flex96C-B Marine Installation Manual part 2, p. 18-111 to 18-113), parts after their own sheets, p. 18-43 to 18-50 and
# 18-80 to 18-88. Places are counted there from the machined face at the driving end, 1900 aft of cylinder 1. 65 bolts a side at X 2150; the 13 nearest to the propeller stand in sleeves that carry the thrust into the ship.
# Resin 45 thick: 25 to 85 is allowed. The foot is 50 thick, scaled from section D-D
HD0 = CYL[N-1]+1900; HX = 2150; TCH, TTT = 45, 70; ZR0 = Z_BED0-TCH; ZTT = ZR0-TTT          # under the chock; under the ship's tank top
SLEEVED = [501, 789, 1060, 1271, 1482, 1728, 1952, 2176, 2400, 2740, 3080, 3330, 3580]
PLAIN = [4000, 4420, 4840, 5260, 5680, 6100, 6520, 6940, 7360, 7780, 8200, 8620, 9040, 9460, 9880, 10300, 10720, 11140, 11560, 11980, 12400, 12820, 13730, 14150, 14570, 14990, 15410, 15830, 16250, 16670, 17090, 17510, 17930, 18350, 18770, 19190, 19610, 20030, 20450, 20870, 21290, 21710, 22130, 22550, 22970, 23390, 23810, 24230, 24650, 25080, 25360, 25660]
STOPPERS = [2740, 6100, 9460, 12820, 15410, 18770, 22130, 25490]
def chock_plan(sd):
    """(from, to) of every resin chock on this side, from the driving end; on the fuel side the first one also carries the turning gear"""
    o = [(315, 915), (935, 1570)] if sd > 0 else [(35, 635), (670, 1570)]; o += [(1640, 2540), (2560, 3170), (3240, 4110), (4130, 5000)]
    o += [q for k in range(4) for q in ((5100+1680*k, 5880+1680*k), (5900+1680*k, 6680+1680*k))]+[(11820, 12600), (12620, 13225), (13325, 13930), (13950, 14730)]
    o += [q for k in range(5) for q in ((14830+1680*k, 15610+1680*k), (15630+1680*k, 16410+1680*k))]+[(23230, 24010), (24030, 24850), (24870, 25770)]; return o
def hd_bolt():
    c = 6.5/math.tan(math.radians(20)); b, tp = 0, 696          # upper thread 150 with a tapped M16 for lifting, lower thread 130, shank 51
    return cut(union(thread(64, 130), lathe([(0, 129), (31.5, 129), (25.5, 130+c), (25.5, 546-c), (31.5, 547), (0, 547)], 40), thread(64, 150).translate((0, 0, 546))), [cyl(14, 41, (0, 0, 656), n=16)]).translate((0, 0, ZF+358-696))
def tommy(h, r=51): return [cyl(8.5, 9, ((r-8)*cos(a), (r-8)*sin(a), h), (cos(a), sin(a), 0), n=12) for a in range(0, 360, 60)]
s.part('hold_down_bolt', hd_bolt(), 'black_bolt', 'elastic bolt M64 x 696, shank 51, 13.9 kg, 34CrMo4, thread rolled: drawing 107.366.972')
s.part('hold_down_nut', cut(tube(102, 57.5, 52, c=1.2), tommy(26)).translate((0, 0, ZF+223)), 'turned', 'round nut 102 x 52, 2.1 kg: drawing 107.246.413')
def bushy(z, spigot): return lathe([(35 if spigot else 34, z-9 if spigot else z), (40 if spigot else 34, z-9 if spigot else z), (40 if spigot else 75, z), (75, z), (75, z+(10 if spigot else 30)), (60, z+(51 if spigot else 56)), (60, ZF+223-56), (75, ZF+223-30), (75, ZF+223), (35 if spigot else 34, ZF+223)], 48)
s.part('hold_down_bush', bushy(ZF, False), 'turned', '150 x 223, 17.7 kg: drawing 107.366.973. Its length lets the bolt stretch'); s.part('hold_down_bush_on_sleeve', bushy(ZF+40, True), 'turned', '150 x 192, 14.4 kg: drawing 107.367.067')
s.part('thrust_sleeve', lathe([(35, ZF-183), (59.75, ZF-183), (59.75, ZF-58), (60, ZF-58), (60, ZF), (85, ZF), (85, ZF+40), (40.25, ZF+40), (40.25, ZF+28), (35, ZF+28)], 56), 'ground', '170/120 x 223, 16.4 kg: drawing 107.402.979. Fitted in the foot, cast in resin in the tank top: 26 of them carry the propeller thrust into the ship')
s.part('hold_down_socket', lathe([(35, ZTT), (35, ZTT-90+(53-35)/math.tan(math.radians(60))), (53, ZTT-90), (85, ZTT-90), (85, ZTT)], 48), 'turned', 'conical socket 170 x 90, 9.8 kg: drawing 107.402.981')
s.part('hold_down_socket_sleeve', lathe([(35, ZTT-51), (35, ZTT-98+(52-35)/math.tan(math.radians(60))), (52, ZTT-98), (95, ZTT-98), (95, ZTT), (61, ZTT), (61, ZTT-51)], 56), 'turned', 'conical socket 190 x 98, 15.6 kg: drawing 107.402.980'); s.part('sleeve_joint_disc', tube(116, 65, ZF-183-ZTT+51-.4, (0, 0, ZTT-51+.2)), 'rubber', 'keeps the resin in when it is poured; as thick as the gap turns out: drawing 107.367.116')
def round_nut():          # its ball face, radius 89, rests in the cone of the socket; Z=0 at the face of the socket for a 106 cone
    zc = 77.07-(53-44.5)/math.tan(math.radians(60)); ball = [(r, math.sqrt(89*89-r*r)-zc) for r in (51, 47, 43, 39, 35)]; zt = ball[-1][1]; return cut(lathe([(28.75, zt-65), (50, zt-65), (51, zt-64)]+ball+[(33, zt), (28.75, zt-4.3)], 48), tommy(zt-32.5))
s.part('hold_down_lower_nut', round_nut(), 'turned', 'spherical round nut 102 x 65, 2.6 kg: drawing 107.246.418')
ALL_Y = sorted([HD0-d for d in SLEEVED+PLAIN]); GUS = sorted([(a+b)/2 for a, b in zip(ALL_Y, ALL_Y[1:]) if not a < YJ < b]+[YJ-240, YJ+240, YA+13, YWE-13])
def foot_piece(sd, a, b):
    """outer foot plate between two weld seams, drilled for bolts and sleeves, with the machined pads for the side stoppers"""
    yc = (a+b)/2; loc = lambda d: sd*(HD0-d-yc); q = R3(249.5, b-a-1, (2105.25, 0))
    for d in STOPPERS:
        if a-280 < HD0-d < b+280: q = q+(R3(20, 560, (2230, loc(d))) ^ R3(100, b-a-1, (2230, 0)))
    return plate(q-CS.batch_boolean([circ(HX, loc(d), 74, 40) for d in PLAIN if a < HD0-d < b]+[circ(HX, loc(d), 120.02, 56) for d in SLEEVED if a < HD0-d < b], m3.OpType.Add), 50, 3, (0, 0, -1800))
s.part('sleeve_resin', tube(139.6, 120.4, TTT-.2, (0, 0, ZTT+.3), n=56), 'plastic_black', 'fills the hole in the tank top round a thrust sleeve; cast together with the chock above it')
def resin(sd, a, b):
    yc = HD0-(a+b)/2; loc = lambda d: sd*(HD0-d-yc); q = union([bx((1600, -(b-a)/2, ZR0+.4), (2245, (b-a)/2, Z_BED0-.3), 3)])
    return cut(q, [cyl(74 if d in PLAIN else 120.4, 199, (HX, loc(d), ZR0-90), n=56) for d in SLEEVED+PLAIN if a < d < b])
def key_(sg): return hull(*[bx((2240.3, y-.5, Z_BED0+15.3), (2240.3+w, y+.5, Z_BED0+49.8)) for y, w in ((sg*274.5, 49.7), (-sg*274.5, 44.2))])
def stopper(sg):          # sg: the side of the thick end of the key; it lies towards the free end on both sides
    u = M.extrude(R3(510, 500, (2515, 0))-circ(2525, 0, 340, 64)-R3(400, 340, (2725, 0))+circ(2770, 210, 80, 32)+circ(2770, -210, 80, 32), 94.8).translate((0, 0, ZR0+.2))
    return u-hull(*[bx((2200, y-.5, Z_BED0+15), (2260+w, y+.5, Z_BED0+99)) for y, w in ((sg*250, 30.3), (-sg*250, 25.3))])
for sg, nm in ((-1, 'exhaust'), (1, 'fuel')):
    s.part('side_stopper_'+nm, stopper(sg), 'steel', 'flame-cut foot 500 x 550, 78.7 kg, welded to the tank top: drawing 107.425.621 and 622'); s.part('stopper_key_'+nm, key_(sg), 'ground', 'key 550 long, 35 high, 1:100, 7.1 kg, tack welded when it is driven: drawing 107.425.626')
def tank_top(sd, a, b):
    """the ship's double bottom under the engine: 70 thick and from 1450 to 3175 printed; drawn here as far as the foot, with a tongue under every stopper. Holes 74 for the bolts, 140 for the sleeves"""
    yc = (a+b)/2; loc = lambda d: sd*(HD0-d-yc); q = R3(806, b-a-1, (1853, 0))
    for d in STOPPERS:
        if a-300 < HD0-d < b+300: q = q+(R3(600, 600, (2535, loc(d))) ^ R3(700, b-a-1, (2535, 0)))
    return plate(q-CS.batch_boolean([circ(HX, loc(d), 74, 40) for d in PLAIN if a-90 < HD0-d < b+90]+[circ(HX, loc(d), 140, 56) for d in SLEEVED if a-90 < HD0-d < b+90], m3.OpType.Add), TTT, 0, (0, 0, ZTT))
def holding_down(sd):
    for d in SLEEVED+PLAIN:
        y = HD0-d
        with s.frame(cyl=min(range(N), key=lambda i: abs(CYL[i]-y))+1), side(sd, y):
            sl = d in SLEEVED
            for q in ('hold_down_bolt', 'hold_down_nut')+(('hold_down_bush_on_sleeve', 'thrust_sleeve', 'hold_down_socket_sleeve', 'sleeve_joint_disc', 'sleeve_resin') if sl else ('hold_down_bush', 'hold_down_socket')): s.put(q, at=(HX, 0, 0))
            s.put('hold_down_lower_nut', at=(HX, 0, ZTT-98-1/math.tan(math.radians(60))+.0 if sl else ZTT-90))
    for a, b in chock_plan(sd):
        y = HD0-(a+b)/2
        with s.frame(cyl=min(range(N), key=lambda i: abs(CYL[i]-y))+1), side(sd, y): s.put(K(f'resin_chock_{b-a}_'+'_'.join(f'{sd*(HD0-d-y):.0f}' for d in SLEEVED+PLAIN if a < d < b), lambda: resin(sd, a, b), 'plastic_black'))
    SEAM = [YA, -860]+[y+120 for y in PLANES[1:7]]+[YJ-49, YJ+49]+[y+120 for y in PLANES[8:15]]+[YE+24 if sd < 0 else YWE+50]          # the foot ends 252 behind the walls on the fuel side only, under the bracket of the turning gear: there the first chock of the seating plan starts 35 from the machined face, on the exhaust side 315
    if min(abs(a-b) for a in SEAM for b in ALL_Y) < 95: raise ValueError('a seam of the foot runs through a bolt hole')
    for a, b in zip(SEAM, SEAM[1:]):
        if b-a < 100: continue          # the joint flange of the two sections
        y = (a+b)/2
        with s.frame(cyl=min(range(N), key=lambda i: abs(CYL[i]-y))+1), side(sd, y): s.put(K('foot_flange_'+f'{b-a:.0f}_'+'_'.join(f'{sd*(HD0-d-y):.0f}' for d in SLEEVED+PLAIN if a < HD0-d < b)+'_p'+'_'.join(f'{sd*(HD0-d-y):.0f}' for d in STOPPERS if a-280 < HD0-d < b+280), lambda: foot_piece(sd, a, b), OUTP))
    TS = [YA+.5]+[y+300 for y in PLANES[:15]]+[YE-.5]          # seams of the tank top: clear of bolts and of the tongues
    for a, b in zip(TS, TS[1:]):
        y = (a+b)/2
        with s.frame(cyl=min(range(N), key=lambda i: abs(CYL[i]-y))+1), side(sd, y): s.put(K('tank_top_plate_'+f'{b-a:.0f}_'+'_'.join(f'{sd*(HD0-d-y):.0f}' for d in SLEEVED+PLAIN if a-90 < HD0-d < b+90)+'_t'+'_'.join(f'{sd*(HD0-d-y):.0f}' for d in STOPPERS if a-300 < HD0-d < b+300), lambda: tank_top(sd, a, b), 'steel'))
    for y in GUS:
        with s.frame(cyl=min(range(N), key=lambda i: abs(CYL[i]-y))+1), side(sd, y):
            s.put('foot_gusset')
            for q in (1, -1):
                if YA+30 < y < YWE-30 or q*sd*(y-YJ) < 0: fillet((2030, q*11, ZF), (2220, q*11, ZF), (0, q, 0), (0, 0, 1), 8); fillet((1995, q*11, -1700), (1995, q*11, -1370), (0, q, 0), (1, 0, 0), 8)
    nm = 'exhaust' if sd > 0 else 'fuel'
    for d in STOPPERS:
        with s.frame(cyl=min(range(N), key=lambda i: abs(CYL[i]-HD0+d))+1), side(sd, HD0-d):
            s.put('side_stopper_'+nm); s.put('stopper_key_'+nm)
            for q in (1, -1): fillet((2300, q*250, ZR0), (2765, q*250, ZR0), (0, q, 0), (0, 0, 1), 10); fillet((2540, q*170, ZR0), (2765, q*170, ZR0), (0, -q, 0), (0, 0, 1), 10)
def iwr():
    o = [(2039, 350), (2039, -751), (1964, -1081), (1964, ZF+1), (1900, ZF+1), (1888, ZF+40), (1888, -1090), (1962, -764), (1962, 320), (1980, 350)]; q = poly(o)
    for x, z in ((2039, -200), (2039, 150), (1964, -1400)): q = q-rrect(50, 150, 24, (x, z))
    return xz(q-circ(1964, ZF+1, 60), -7, 7, 1)
s.part('crankcase_wall_rib', iwr(), INP, 'inside stiffener of the side wall, clear of the turning crank')
def lug(): return union(cut(yz(rnd(poly([(-80, 10), (80, 10), (80, 190), (44, 318), (-44, 318), (-80, 190)]), 26), 2200, 2238, 4), cyl(92, 200, (2150, 0, 225), 'x')), *[bx((2170.5, k*66-12, 14), (2203, k*66+12, 214), 2) for k in (-1, 1)], bx((2170.5, -76, 14), (2203, 76, 40), 2))
s.part('bedplate_lifting_lug', lug(), OUTP, 'plate with a 92 hole, four a side on each section')
BAYS = [(y+840, 1680, i) for i, y in enumerate([c-840 for c in CYL])]; HALF = [(10920+203, 406, 6), (11830-203, 406, 7)]; ENDS = [((YA-840)/2, -840-YA, 0), ((23590+YWE)/2, YWE-23590, 13)]
def longitudinal(yc, L, i, sd):
    cut_ = [sd*203*(1 if yc < YJ else -1)] if L == 406 else []          # no rib where the joint flange closes the box
    with s.frame(at=(0, 0, 0), cyl=i+1), side(sd, yc):
        n = f'{L:.0f}'; ws, we = (any(abs(yc+k*L/2-p) < 60 for p in PLANES) for k in (-1, 1)); lo, hi = (ws, we) if sd > 0 else (we, ws); sn = L/2-SY if sd < 0 and ws and abs(yc-L/2-min(PLANES, key=lambda p: abs(p-yc+L/2))) < 60 else None
        s2 = -(L/2-SY) if sd < 0 and i == 13 and L > 1600 else None; w = f"{n}{'_two' if s2 is not None else ''}{'_free' if not lo or not hi else ''}{'_fuel' if sn is not None else ''}{'_b' if (lo, hi) == (False, True) else ''}{'_exhaust' if sd > 0 else ''}"
        T1_ = [cyl(150, 400, (1900, B1_, ZO), 'x')] if sd > 0 and 1000 < L < 1600 else []; bl_ = lambda x: [cyl(12.1, 80, (x, y, z), 'x') for y, z in BLK(L, lo, hi)] if sd < 0 else T1_
        s.put(K('inner_wall_'+w, lambda: cut(wall_inner(L, lo, hi, sn, s2), bl_(2030)+PW(L, sd)), INP)); s.put(K('outer_wall_'+w, lambda: cut(wall_outer(L, lo, hi, sn, sd, s2), bl_(2120)+PW(L, sd)), OUTP)); wall = L > 1600 or L == 406; s.put(K('top_flange_'+n, lambda: topfl(L, ZT, 418.7, wall), OUTP)); s.put(K('top_joint_pad_'+n, lambda: topfl(L, 419, 424, wall, x0=2008, x1=2238, c=1), 'ground')); s.put(K('crankcase_floor_plate_'+n, lambda: footfl(L), INP)); s.put(K('foot_shelf_'+n, lambda: topfl(L, -1330, -1300.5, 0, 1996, 2236, 3), OUTP))
        for y in (FB(L) if wall else []):
            s.put(K('column_bolt', lambda: union(hexbolt(36, 0, False).rotate((180, 0, 0)), cyl(36, 112, (0, 0, -1), n=16), thread(36, 52).translate((0, 0, 110))), 'black_bolt'), at=(2204, y, ZT-6.2)); s.put(K('column_bolt_washer', lambda: tube(56, 38, 6, c=1), 'steel'), at=(2204, y, ZT-6.1)); 
            s.put('column_bolt_washer', at=(2204, y, 470.2)); s.put(K('column_nut', lambda: nut(36), 'black_bolt'), at=(2204, y, 476.4))
        if wall: s.put(K('column_wall_flange_'+n, lambda: cut(plate(R3(196, L-1.5, (2140, 0)), 45, 3, (0, 0, 424.6)), [cyl(39, 200, (2204, y, 380)) for y in FB(L)]), OUTP, 'column_wall_flange_'+n))
        if wall: s.port('wall_seat', (2068, 0, 469.6), (0, 0, 1), 'frame', 0, f'wall flange x 2042..2238, top 469.6, studs M36 at x 2204, {len(FB(L))} on this length')
        R_ = [sd*125] if L == 406 and yc < YJ else RB(L, sd)
        for y in R_:
            s.put('outer_wall_rib', at=(0, y, 0)); s.put('girder_c_rib', at=(0, y, 0))
            for t in (1, -1): fillet((2170, y+t*7, -1270), (2170, y+t*7, -600), (1, 0, 0), (0, t, 0), 8); fillet((2170, y+t*7, -520), (2170, y+t*7, 330), (1, 0, 0), (0, t, 0), 8)
        for a, b in zip(R_, R_[1:]): s.put(K(f'wall_stringer_{b-a:g}', lambda: bx((2170.6, -(b-a)/2+8, -567), (2224, (b-a)/2-8, -553), 1), OUTP), at=(0, (a+b)/2, 0)); fillet((2170, a+12, -553), (2170, b-12, -553), (1, 0, 0), (0, 0, 1), 8)
        for y in ((-240, 240) if L > 1600 else ()):
            s.put('crankcase_wall_rib', at=(0, y, 0))
            for q in (1, -1): fillet((2039.6, y+q*7, -40), (2039.6, y+q*7, -740), (-1, 0, 0), (0, q, 0), 8); fillet((1964.6, y+q*7, -1090), (1964.6, y+q*7, -1310), (-1, 0, 0), (0, q, 0), 8)
        for y in OV(L, sd):
            s.put(K('wall_hole_ring', lambda: yz(rrect(249, 699, 119)-rrect(225, 675, 107), 2118, 2190, 3), OUTP), at=(0, y, -110)); s.put(K('hand_hole_ring', lambda: yz(circ(0, 0, 239, 40)-circ(0, 0, 215, 40), 2118, 2190, 3), OUTP), at=(0, y, -880))
        for y in OS(L, sd):
            s.put(K('wall_slot_ring', lambda: yz(rrect(149, 419, 73)-rrect(127, 397, 62), 2122, 2188, 3), OUTP), at=(0, y, 20)); s.put(K('cable_hole_ring', lambda: yz(circ(0, 0, 149, 32)-circ(0, 0, 127, 32), 2122, 2188, 3), OUTP), at=(0, y, -760))
        fillet((2170, -L/2+4, ZT), (2170, L/2-4, ZT), (1, 0, 0), (0, 0, -1), 8); fillet((2170, -L/2+4, -1300.5), (2170, L/2-4, -1300.5), (1, 0, 0), (0, 0, 1), 12)
        fillet((1965, -L/2+4, ZF), (1965, L/2-4, ZF), (-1, 0, 0), (0, 0, 1), 14); fillet((2040, -L/2+4, ZT), (2040, L/2-4, ZT), (-1, 0, 0), (0, 0, -1), 12)
for sd in (1, -1):
    holding_down(sd)
    for yc, L, i in BAYS+HALF+ENDS: longitudinal(yc, L, i, sd)
    for i, y in enumerate(PLANES):
        with s.frame(cyl=min(14, i+1)), side(sd, y):
            if sd < 0:
                s.put('wall_blank_cover', T=aim((2039.4, 0, ZO), (-1, 0, 0))); s.bolted(12, [aim((2025.4, 0, ZO), (-1, 0, 0))@mat((96*cos(a), 96*sin(a), 0)) for a in range(0, 360, 60)], 27); s.put('wall_blank_cover', T=aim((2170.6, 0, ZO), (1, 0, 0))); s.bolted(12, [aim((2184.6, 0, ZO), (1, 0, 0))@mat((96*cos(a), 96*sin(a), 0)) for a in range(0, 360, 60)], 27)
            else:
                s.put('wall_seal_collar', at=(2170.6, 0, ZO)); s.put('wall_seal_collar', at=(2025.4, 0, ZO))
                s.put('sensor_box', T=aim((2196, -199, -1130), (0, 0, 1))@mat((0, 0, 0), (0, 0, -90))) if False else None

# ================================================================ 4  joint between the two sections (published: the bedplate comes in two)
def jointpl(): q = poly([(2071, ZT-2), (2238, ZT-2), (2238, ZF+2), (1997, ZF+2), (1997, -1084), (2071, -754)]); 
def jplate(t0, t1):
    q = poly([(1920, 423.6), (2240, 423.6), (2240, -1800), (1402, -1800), (1402, -1741), (1850, -1741), (1850, -1080), (1920, -750)]); return xz(q, t0, t1, 3)
JB = [(x, z) for z in np.linspace(-1240, 300, 12) for x in (2204,)]+[(1960, z) for z in np.linspace(-690, 300, 8)]+[(1895, z) for z in np.linspace(-1660, -1130, 5)]
s.part('section_joint_flange', cut(jplate(0, 48), [cyl(37, 200, (x, -50, z), 'y') for x, z in JB]), OUTP)
s.part('fitted_bolt', cut(union(hexbolt(36, 0, False).rotate((180, 0, 0)), cyl(36.8, 98, (0, 0, -1), n=20), thread(36, 48).translate((0, 0, 96))), cyl(5.6, 90, (0, -45, 134.2), 'y')), 'black_bolt'); s.part('fitted_bolt_nut', nut(36), 'black_bolt'); s.part('fitted_bolt_split_pin', union(cyl(5, 66, (0, -33, 0), 'y'), sphere(10, (0, 33, 0))), 'zinc_bolt')

# ================================================================ 5  oil pan
PW, PZ = 1067, -2520; pany = [(1395, -1600), (1395, -1830), (PW, PZ), (-PW, PZ), (-1395, -1830), (-1395, -1600)]
def panshape(o): return poly(pany).offset(o, JT.Miter, 2., 0)
def panring(o0, o1): q = panshape(o1)-panshape(o0) if o0 is not None else panshape(o1); return q ^ R3(4000, 2000, (0, -1812.5-1000))
def pan(L, drain):
    a = xz(panring(-10, 0), -L/2+1, L/2-1)
    for sg in (1, -1): a = a+cut(plate(R3(112, L-2, (sg*1441, 0)), 10, 1.5, (0, 0, -1812.5)), [cyl(18, 60, (sg*1450, y, -1830)) for y in PB(L)])
    return a-cyl(596, 60, (300, 0, PZ-20), n=64) if drain else a
def panflange(): 
    q = panring(1, 62); return cut(xz(q, 0, 12, 1), [cyl(18, 40, (x, -9, z), 'y') for x, z in PJ])
def along(P, step, off):
    o = []
    for a, b in zip(P, P[1:]):
        a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b-a); u = (b-a)/L; n = np.array([-u[1], u[0]]); k = max(1, round(L/step)); o += [tuple(a+u*L*(i+.5)/k+n*off) for i in range(k)]
    return o
PJ = along([(1395, -1840), (PW, PZ), (-PW, PZ), (-1395, -1840)], 150, 34)
PJ = [p for p in PJ if p[1] < -1880]
PANCUT = [bx((min(q*1446, q*1700), -99, -1990), (max(q*1446, q*1700), 99, ZR0+4)) for q in (1, -1)]          # room for the edge of the tank top
s.part('pan_joint_flange', cut(panflange(), PANCUT), OUTP)
s.part('pan_joint_gasket', cut(xz(panring(1, 57), -1.4, 1.4), [cyl(18, 40, (x, -9, z), 'y') for x, z in PJ]), 'gasket')
GX = 860
def grat():
    b = [box(GX-6, 4, 30, (0, -654+41*i, -15)) for i in range(33)]+[box(6, 1320, 8, (-380+95*i, 0, -4)) for i in range(9)]+[box(6, 1326, 32, (q, 0, -16)) for q in (GX/2-6, 6-GX/2)]; return union(b)
s.part('crankcase_grating', grat(), 'galv')
s.part('grating_bearer', union(box(2616, 60, 6, (0, 0, -3)), xz([(-1310, -4), (1310, -4), (1283, -60), (-1283, -60)], -30, -24)), INP); s.part('grating_clip', union(box(50, 30, 4, (0, 0, 2)), box(6.4, 30, 34, (0, 0, -15))), 'galv', 'its tongue stands in the gap between two gratings')
s.part('pan_angle', union(box(70, 1, 1), box(1, 1, 1)), 'steel') if False else None
def panrib(): return xz(panring(.6, 58) ^ R3(2700, 640, (0, -2250)), -4, 4, 1)
s.part('pan_cross_rib', panrib(), OUTP); s.part('pan_rib_flange', xz(panring(58.5, 66) ^ R3(2800, 640, (0, -2254)), -28, 28, 1), OUTP)
def ang(L): return union(box(8, L, 50, (0, 0, -25)), box(50, L, 8, (25-4, 0, -46)))
s.part('drain_nozzle', tube(622, 598, PZ-.4+2559.5, (0, 0, -2559.5), n=72), 'steel')
def strainer():
    b = [tube(690, 660, 14, (0, 0, 0)), tube(690, 660, 10, (0, 0, 120)), cyl(690, 6, (0, 0, 129))-union([cyl(26, 20, (r*cos(a), r*sin(a), 120), n=8) for r, n in ((50, 6), (100, 12), (150, 18), (200, 24), (250, 30), (300, 36)) for a in np.arange(n)*360/n])]+[box(6, 8, 124, (337*cos(a), 337*sin(a), 66)) for a in range(0, 360, 5)]; return union(b)
s.part('drain_strainer', strainer(), 'stainless')
s.part('drain_cock_body', union(cyl(34, 60, (0, 0, 0)), M.extrude(hexagon(46), 16).translate((0, 0, 20)), cyl(30, 60, (-30, 0, 48), 'x'), cyl(24, 40, (0, 0, 60))), 'brass'); s.part('drain_cock_lever', union(cyl(18, 14, (30.2, 0, 48), 'x'), box(10, 16, 110, (44, 0, 62), 2)), 'plastic_red')
DR = {13, 9, 6, 3}          # four drains, bore 600, 300 to the exhaust side, face at Z -2561, at the maker's cylinders 1, 5, 8 and 11: printed in the list of pipe connections
DRX, DRZ = 300, -2561
def panbay(yc, L, i, end=()):
    with s.frame(at=(0, yc, 0), cyl=i+1):
        d = L > 1600 and i in DR; s.put(K(f'oil_pan_{L:.0f}{"_drain" if d else ""}', lambda: pan(L, d), OUTP))
        for sg in (1, -1):
            s.bolted(16, [mat((sg*1450, y, -1812.7), (180, 0, 0)) for y in PB(L)], 44)          # tapped into the floor plate from below: nothing to reach inside
        for sg in (1, -1): s.put(K(f'pan_gasket_{L:.0f}', lambda: cut(plate(R3(92, L-3, (1449, 0)), 2, 0, (0, 0, -1802.2)), [cyl(18, 9, (1450, y, -1806), n=10) for y in PB(L)]), 'gasket'), rot=(0, 0, 0 if sg > 0 else 180))
        for y in ([-420, 0, 420] if L > 1600 else [0]):
            if d and y == 0: continue
            s.put('pan_cross_rib', at=(0, y, 0)); s.put('pan_rib_flange', at=(0, y, 0))
        if d:
            s.put('drain_nozzle', at=(DRX, 0, 0)); s.put('drain_strainer', at=(DRX, 0, PZ+10.4)); s.put(K('pan_drain_flange', lambda: flange(780, 622.6, 24, 670, 24, 20), 'steel'), T=aim((DRX, 0, DRZ), (0, 0, -1))); s.port('oil_pan_drain', (DRX, 0, DRZ), (0, 0, -1), 'pipes', 600, 'flange 780/670, 24 x M20, bore 600, 24 thick: printed')
        if L > 1600:
            for k in (-1, 0, 1): s.put('crankcase_grating', at=(k*(GX+3), 0, -1948))
            for y in (-600, -200, 200, 600): s.put('grating_bearer', at=(0, y, -1980.5)); [s.put('grating_clip', at=(k*(GX+3)/2, y, -1947.6)) for k in (-1, 1)]
            s.put('drain_cock_body', T=aim((-800, 300, PZ-.5), (0, 0, -1))) ; s.put('drain_cock_lever', T=aim((-800, 300, PZ-.5), (0, 0, -1)))
for yc, L, i in BAYS+[(10920+227.5, 455, 6), (11830-227.5, 455, 7), (-942, 204, 0), (23692, 204, 13)]: panbay(yc, L, i)
for y in PLANES+[YJ]:
    with s.frame(at=(0, y, 0)):
        s.put('pan_joint_flange', at=(0, 1.5, 0)); s.put('pan_joint_flange', at=(0, -13.5, 0)); s.put('pan_joint_gasket')
        s.bolted(16, [aim((x, 13.6, z), (0, 1, 0)) for x, z in PJ], 40); s.many(K('nut_m16_', lambda: nut(16), 'zinc_bolt', 'pan_nut'), [aim((x, -13.8, z), (0, -1, 0)) for x, z in PJ])
s.part('pan_end_plate', cut(xz(panshape(62) ^ R3(4000, 2000, (0, -1812.5-1000)), 0, 14, 2), [cyl(18, 40, (x, -9, z), 'y') for x, z in PJ]+[cyl(400, 60, (0, -20, -2160), 'y')]+PANCUT), OUTP); s.part('pan_end_blank_flange', cut(plate(circ(0, 0, 540, 56), 26, 3), [cyl(24, 60, (247*cos(a), 247*sin(a), -9)) for a in np.arange(16)*22.5]), OUTP); s.part('pan_end_neck', cut(tube(540, 399, 24, (0, 0, 0), c=2), [cyl(22.1, 60, (247*cos(a), 247*sin(a), -9)) for a in np.arange(16)*22.5]), OUTP)
for y, d in ((-1044, -1), (23794, 1)):
    with s.frame(at=(0, y, 0), rot=(0, 0, 0 if d > 0 else 180), cyl=1 if d < 0 else 14):
        s.put('pan_joint_flange', at=(0, -13.6, 0)); s.put('pan_joint_gasket', at=(0, 0, 0)); s.put('pan_end_plate', at=(0, 1.6, 0)); s.bolted(16, [aim((x, 15.7, z), (0, 1, 0)) for x, z in PJ], 43); s.many('pan_nut', [aim((x, -13.8, z), (0, -1, 0)) for x, z in PJ])
        T = aim((0, 15.7, -2160), (0, 1, 0)); s.put('pan_end_neck', T=T); s.put(s.kind('pan_end_gasket', lambda: tube(460, 400, 3), 'gasket'), T=T@mat((0, 0, 24.2))); s.put('pan_end_blank_flange', T=T@mat((0, 0, 27.4))); s.bolted(22, [T@mat((247*cos(a), 247*sin(a), 53.6)) for a in np.arange(16)*22.5], 52)
# ================================================================ joint of the two sections
for d in (1, -1):
    with s.frame(at=(0, YJ, 0), rot=(0, 0, 0 if d > 0 else 180)):
        s.put('section_joint_flange', at=(0, .4, 0)); s.put('section_joint_flange', at=(0, -48.4, 0))
        s.put(K('column_wall_flange_joint', lambda: plate(R3(196, 92, (2140, 0)), 45, 3, (0, 0, 424.6)), OUTP))
        for x, z in JB:
            s.put('fitted_bolt', T=aim((x, -48.7, z), (0, 1, 0))); s.put('fitted_bolt_nut', T=aim((x, 48.7, z), (0, 1, 0))); s.put('fitted_bolt_split_pin', at=(x, 85.5, z), rot=(90, 0, 0))
# ================================================================ lifting lugs, end walls, plates
def fwall():          # the lower half of the free-end casing of `shaft` is bolted to it: opening 3720 across, M20 on 3920 every 8 degrees
    o = [(2039.4, ZT-62), (2039.4, -750), (1964.4, -1080), (1964.4, ZF+.5)]; q = poly(o+[(-x, z) for x, z in o[::-1]])+(circ(0, 0, 4010, 160) ^ CS.square((2*1392, 400)).translate((-1392, -2050)))
    q = q-circ(0, 0, 3720, 160)-union2_([circ(sg*2038, ZT-62, 60) for sg in (1, -1)]+[circ(sg*1963, ZF+2, 70) for sg in (1, -1)]); return cut(xz(q, 0, 24), [cyl(20.4, 60, (1960*cos(a), -20, 1960*sin(a)), 'y', n=14) for a in np.arange(-190, 11, 8.) if 1960*sin(a) < 340])
def union2_(L): return CS.batch_boolean(L, m3.OpType.Add)
s.part('free_end_wall', fwall(), OUTP); s.put('free_end_wall', at=(0, YA-24.5, 0))
for sd in (1, -1):
    for k in (1, 6, 9, 14):
        with s.frame(cyl=min(k+1, 14)), side(sd, PLANES[k]):
            s.put('bedplate_lifting_lug')
            for q in (1, -1): fillet((2170, q*78, 20), (2170, q*78, 210), (1, 0, 0), (0, q, 0), 12)
def endpl():
    q = poly([(1997, ZT-2), (2238, ZT-2), (2238, ZF+2), (1967, ZF+2), (1967, -1082), (2042, -752), (2042, ZT-2)]); q = q-rrect(60, 420, 28, (2150, -300))-rrect(100, 260, 44, (2110, -1000)); return xz(q, 0, 24, 3)
def endpl_tg():          # driving end, fuel side: wide, the seat of the bracket for the turning gear; open where the drain of the thrust bearing passes
    q = poly([(1967, ZF+2), (2566, ZF+2), (2566, -740), (2238, -740), (2238, ZT-2), (2042, ZT-2), (2042, -752), (1967, -752)])-rrect(60, 420, 28, (2150, -300))-rrect(170, 330, 40, (2325, -1040)); return cut(xz(q, 0, 50, 3), [cyl(48 if x < 2300 else 50, 200, (x, -50, z), 'y', n=32) for x, z in TGB])
TGB = [(x, z) for z in (-850, -1240, -1380, -1520, -1670) for x in (2470, 2205, 2040)]          # 15 M48 of that bracket
s.part('girder_end_plate', cut(endpl().scale((1, 50/24, 1)), []), OUTP); s.part('turning_gear_seat_plate', endpl_tg(), OUTP, 'the sheet (p. 16-139) ends the walls of the bedplate at Y 24398 on this side, 252 before the end of the foot, with a plate some 50 thick'); s.part('girder_end_plate_free_end', endpl()-cyl(4012, 90, (0, -30, 0), 'y', n=160), OUTP)
for y, d in ((YA, -1), (YWE, 1)):
    for sg in (1, -1):
        with s.frame(at=(0, y, 0), rot=(0, 0, 0 if sg > 0 else 180), cyl=1 if d < 0 else 14): s.put('girder_end_plate_free_end' if d < 0 else 'turning_gear_seat_plate' if sg < 0 else 'girder_end_plate', at=(0, .5 if sg*d > 0 else -.5-(50 if d > 0 else 24), 0))
# maker's plates: one on each section, both sides
for sd in (1, -1):
    for c in (3, 11):
        with s.frame(at=(0, CYL[c-1], 0), cyl=c): s.label((sd*2170.5, sd*300, -1100), (sd, 0, 0), 200, 120)

# ================================================================ things that differ from bay to bay
s.part('hand_hole_cover', cut(union(plate(circ(0, 0, 300, 44), 8, 1.5), sweep([(-42, 0, 8), (-42, 0, 44), (42, 0, 44), (42, 0, 8)], 11, 14, n=10)), [cyl(13, 40, (134*cos(a), 134*sin(a), -9)) for a in range(0, 360, 45)]), OUTP); s.part('hand_hole_gasket', tube(290, 246, 2.4), 'gasket'); s.part('hand_hole_frame', tube(300, 239.6, 19.4, c=1.5), OUTP, 'welded round the hole, tapped for the eight screws of the cover')
s.part('earth_strap', union(sweep([(2236.5+4, 0, -1772), (2262, 0, -1772), (2272, 0, -1800), (2268, 0, -1835)], 14, 16, shape=[(-2.5, -20), (2.5, -20), (2.5, 20), (-2.5, 20)])), 'copper') if False else None
for sd in (1, -1):
    for c, k in ((2, 1), (5, -1), (7, 1), (9, -1), (12, 1), (14, -1)):
        with s.frame(at=(0, 0, 0), cyl=c), side(sd, CYL[c-1]):
            T = aim((2190.4, k*210, -880), (1, 0, 0)); s.put('hand_hole_gasket', T=T); s.put('hand_hole_frame', T=T@mat((0, 0, -19.7))); s.put('hand_hole_cover', T=T@mat((0, 0, 2.7))); s.bolted(12, [T@mat((134*cos(a), 134*sin(a), 11)) for a in range(0, 360, 45)], 24)
    for i, y in enumerate(PLANES):                                      # butt seam of the wall panels
        with s.frame(cyl=min(14, i+1)), side(sd, y):
            for a, b in ((-1290, -830), (-690, -580), (-540, ZO-120), (ZO+120, 4 if i in (1, 6, 9, 14) else 340)):
                for q in (1, -1): fillet((2169.6, 0, a), (2169.6, 0, b), (1, 0, 0), (0, q, 0), 8)
# pan floor: flat bars against the slope, and a level rod in two bays
s.part('pan_floor_bar', bx((-1040, -5, PZ+10.4), (1040, 5, PZ+70), 1)-union([cyl(60, 40, (x, -20, PZ+10), 'y') for x in (-700, -350, 0, 350, 700)]), OUTP)
for i, y in enumerate(CYL):
    with s.frame(at=(0, y, 0), cyl=i+1):
        for k in (-560, 560) if i in DR else (-560, -190, 190, 560): s.put('pan_floor_bar', at=(0, k, 0)); fillet((-1030, k+5, PZ+10), (1030, k+5, PZ+10), (0, 1, 0), (0, 0, 1), 7)

# ================================================================ 7  thrust block: collar, seven pads a side, main bearing 1
# Places from table 4.1 of the maker's manual (RT-flex96C-B, part 2, p. 21-21): collar THRUST_Y, bearing BEARING_1. The fore pads (they take the thrust ahead) lean on the girder of main bearing 2, the aft pads on a wall of the block.
# The pads are 570 x 410 x 120 as published: seven on a pitch of 34 degrees from radius 590 to 1000 put the reaction 342 below the shaft, which is the maker's number too
BY = (23851.5+DRIVE_END['thrust'][1])/2; HY = DRIVE_END['thrust'][1]-BY; HE = YWE-BY; LE = HY+HE;          # the block with main bearing 1 reaches 380 past the walls, which end on YWE
TY = THRUST_Y-BY; B1 = BEARING_1-BY; OY = YOIL-BY; RB_ = 1012          # everything below stands on BY; TY collar, B1 bearing, OY oil pipes from there; RB_ radius of the trough
PLAY = .5; AP, APW, PAD = 34, 32.66, [270+34*k for k in range(-3, 4)]; YF = 23765.3-BY; YW = TY+TC+PLAY+PT+.2; RY = (23896-BY, 23941-BY)          # YF front face on the girder of bearing 2, YW face behind the aft pads, RY oil rings
def yl_(prof, n=None): return lathe(prof, n).transform(aim((0, 0, 0), (0, 1, 0))[:3, :])
def sector(r0, r1, a, c=90): return poly([(r0*cos(q), r0*sin(q)) for q in np.linspace(c+a/2, c-a/2, max(8, int(a/4)))]+[(r1*cos(q), r1*sin(q)) for q in np.linspace(c-a/2, c+a/2, max(12, int(a/3)))])
HB_ = [(sg*1172, y) for sg in (1, -1) for y in np.linspace(-HY+70, HY-70, 8)]          # bolts of the hood
def thrust_low():
    o = rnd(R3(2120, 1738, (0, -869)), 30); d0, d1 = B1-175, B1+175; b = union(xz(o, YF, d0+5), xz(o, d1-5, HY))
    c = R3(2040, 1650, (0, -867))-circ(0, 0, 2*(RB_+35), 96)
    for a, w in ((270, 44), (238, 34), (302, 34), (214, 34), (326, 34)): c = c-CS.square((2600, w), True).translate((1300, 0)).rotate(a)
    c = rnd(c-R3(3000, 36, (0, -1330)), 24); H = [(sg*x, z, w, t) for sg in (1, -1) for x, z, w, t in ((850, -1045, 230, 260), (300, -1230, 290, 160), (330, -1530, 380, 240), (830, -1530, 300, 240))]
    b = cut(b, [xz(c, YF+40, d0+6), xz(c, d1-6, HY-40)]+[xz(rrect(w, t, 70, (x, z)), HY-60, HY+60) for x, z, w, t in H]); b = union(b, *[xz(rrect(w+48, t+48, 92, (x, z))-rrect(w, t, 70, (x, z)), HY-41, HY+12, 4) for x, z, w, t in H])
    b = b-yl_([(0, YF-9), (RB_, YF-9), (RB_, d0+9), (0, d0+9)], 128)-yl_([(0, d1-9), (RB_, d1-9), (RB_, HY-40), (0, HY-40)], 128)
    low = box(4000, 3000, 2000, (0, 0, -1000)); wall = circ(0, 0, 2*(RB_+20), 128)-circ(0, 0, 1120, 96)
    parts = [xz(wall, YW, YW+60) ^ low, xz(sector(560, 1006, 31, 15.5)+sector(560, 1006, 31, 164.5)+sector(560, 735, 14, 37)+sector(560, 735, 14, 143), YW, YW+60)]          # the wall behind the aft pads goes up on both sides, to hold the topmost pads and their stoppers
    parts += [q for a in PAD for q in ([xz(sector(606, RB_+20, 2.6, a), YW+59, d0+20)] if a%360 > 180 else [xz(sector(606, 1000, 2.6, a), YW+59, B1-212), xz(sector(815, 1000, 2.6, a), YW+59, d0+20)])]                                                   # a rib behind the middle of every pad
    g = girder_cast('block') ^ bx((-XC, -400, -1737.9), (XC, 400, 300)); g = g-union([bx((min(sg*1060, sg*1200), -400, z0), (max(sg*1060, sg*1200), 400, z1)) for sg in (1, -1) for z0, z1 in ((-1800, -515), (-285, 1))]); g = g-bx((985, -400, .0), (2000, 400, 900))-bx((-2000, -400, .0), (-985, 400, 900))
    b = union(b, *parts, g.translate((0, B1, 0)), yl_([(503.5, HY-66), (570, HY-66), (570, HY), (503.5, HY)], 128) ^ low, xz(CS([np.array([(-1005, -.5), (-1005, -900), (1005, -900), (1005, -.5)], float)])-circ(0, 0, 1020, 128), HY-40, HY), *[bx((min(sg*1050, sg*1230), -HY, -62), (max(sg*1050, sg*1230), HY, 0), 4) for sg in (1, -1)])
    b = union(b, *[xz(sector(RB_+.3, RB_+12, 26, a) ^ R3(3000, 472, (0, 236)), 23812-BY, 23866-BY) for a in (13, 167)])          # low part of the ring that the hood closes on; its upper part stands on the end wall of the frame
    cv = [yl_([(0, HY-90), (503, HY-90), (503, HY-61), (528, HY-61), (528, HY-43), (503, HY-43), (503, HY+9), (0, HY+9)], 128), cyl(2*RS, 420, (0, B1-210, 0), 'y', n=128)]
    cv += [xz(sector(955, RB_, 72, 270), YW+75, d0-15)]+[cyl(74, 90, (972*cos(a), YW-9, 972*sin(a)), 'y') for a in (253, 287)]          # drain: out of the trough into the sump, inside the crankcase; no maker's sheet we have shows a connection outside for it
    cv += [cyl(67, 222, (-1250, OY, -700), 'x'), cyl(26, OY-RY[0]+40, (-1040, RY[0]-20, -700), 'y')]+[q for y in RY for q in (cyl(22, 610, (-1040, y, -700)), hull(sphere(22, (-1040, y, -95)), sphere(22, (-1065, y, 3))))]          # oil for the pads: along the side of the block and up into the two rings of the hood
    P = np.array(PC1[:4], float); P = np.r_[[(-205, 45, -850)], P]; cv += [hull(sphere(30, (p[0], B1+p[1], p[2])), sphere(30, (q[0], B1+q[1], q[2]))) for p, q in zip(P, P[1:])]
    cv += [cyl(26, 90, (x, y, -80)) for x, y in HB_]+[cyl(16.1, 39, (-1061, OY+72.5*cos(a), -700+72.5*sin(a)), 'x') for a in np.arange(4)*90+45]
    return cut(b, cv)
s.part('thrust_housing_lower', thrust_low(), 'cast_paint', 'cast steel, cored: trough of the collar, wall and ribs behind the aft pads, girder of main bearing 1. The place of collar and bearing is published, the shape assumed')
EYE = (76, 104); DTX, DTY, DTZ = 1120, (23990, 24320), dict(exhaust=(511, 1083), fuel=(436, 1097))          # doors at the thrust bearing: seat of the leaf, clear opening, height of the flange a side; bolts DTB, the same line stands in frame.py
DTB = lambda sd: [(y, z) for y in (23900, 23990, 24095, 24215, 24310) for z in (DTZ[sd][0]+22, DTZ[sd][1]-22)]+[(y, z) for y in (23872, 24346) for z in (620, 770, 920)]
HSP = [(y, 1152) for y in np.linspace(-HY+45, HY-45, 9)]+[(HY+24, z) for z in (610, 725, 845, 960)]          # bolts of the joint between the halves
def hood():
    """in two halves, joined on top: the platform above leaves no height to lift a whole one over the collar. The exhaust half goes up and out sideways, then the other is rolled round the shaft after it"""
    R0, R1 = 1094, 1112; up = box(3000, 3000, 1500, (0, 0, 750.6))
    o = union(yl_([(RB_+15, -HY), (R1-12, -HY), (R1, -HY+12), (R1, HY-12), (R1-12, HY), (503, HY), (503, HY-43), (528, HY-43), (528, HY-61), (503, HY-61), (503, HY-66), (570, HY-66), (570, HY-20), (R0, HY-20), (R0, -HY+20), (RB_+15, -HY+20)], 128), *[yl_([(R1-2, y-9), (R1+38, y-9), (R1+38, y+9), (R1-2, y+9)], 128) for y in (-157, 157)], *[xz(poly([(r*cos(a+q*w), r*sin(a+q*w)) for r, w, q in ((560, 1.0, -1), (1075, .6, -1), (1075, .6, 1), (560, 1.0, 1))]), HY-1, HY+20) for a in (30, 60, 120, 150)]) ^ up
    rd = lambda a: mat(rot=(0, 90-a, 0))[:3]
    o = union(o, *[bx((min(sg*1100, sg*1230), -HY, .6), (max(sg*1100, sg*1230), HY, 34), 3) for sg in (1, -1)], *[xz(poly([(sg*1104, 30), (sg*1140, 30), (sg*1140, 44), (sg*1100, 170)]), y-7, y+7) for sg in (1, -1) for y in (-330, -190, 0, 190, 330)], *[(bx((min(sg*200, sg*1110), DTY[0]-12-BY, 548), (max(sg*200, sg*1110), DTY[1]+12-BY, 1052))-bx((min(sg*199, sg*1111), DTY[0]-BY, 560), (max(sg*199, sg*1111), DTY[1]-BY, 1040))-cyl(2*(R0+3), 1200, (0, -600, 0), 'y', n=128)) for sg in (1, -1)], *[bx((min(sg*1100, sg*DTX), 23854-BY, DTZ[n][0]), (max(sg*1100, sg*DTX), 24366-BY, DTZ[n][1]), 2)-bx((min(sg*1090, sg*1130), DTY[0]-BY, 560), (max(sg*1090, sg*1130), DTY[1]-BY, 1040)) for sg, n in ((1, 'exhaust'), (-1, 'fuel'))], box(37, 2*HY-2, 86, (0, 0, 1137)), box(37, 45, 420, (0, HY+22, 785)), *[cyl(66, 60, (0, y, 1085)).transform(rd(a)) for a in EYE for y in (-212, 212)])
    o = cut(o, [yl_([(0, -HY+20), (R0, -HY+20), (R0, HY-20), (0, HY-20)], 128) ^ (up-yl_([(503, HY-66), (570, HY-66), (570, HY), (503, HY)], 128)), xz(circ(0, 0, 2*(RB_+14.9), 128), -900, HY-67), *[bx((min(sg*150, sg*1095), DTY[0]-BY, 560), (max(sg*150, sg*1095), DTY[1]-BY, 1040)) for sg in (1, -1)], *[cyl(12.4, 40, (sg*1120-20, y-BY, z), 'x', n=14) for sg, n in ((1, 'exhaust'), (-1, 'fuel')) for y, z in DTB(n)]]+[cyl(31, 60, (0, y, 1110)).transform(rd(a)) for a in EYE for y in (-212, 212)]+[cyl(22, 90, (-45, y, z), 'x') for y, z in HSP]+[cyl(26, 90, (x, y, -20)) for x, y in HB_])
    return o
h_ = hood()
for sg, nm in ((1, 'exhaust'), (-1, 'fuel')): s.part('thrust_hood_'+nm, h_ ^ bx((min(sg*.2, sg*3000), -2000, -10), (max(sg*.2, sg*3000), 2000, 2000)), OUTP, 'half of the cover over the collar and main bearing 1: off with it, and cap, shells and aft pads come out upwards')
def pad(): return union(plate(rnd(sector(590, 1000, APW), 14, 8), 96, 3, (0, 0, 4.2)), plate(rrect(110, 330, 50, (0, 795)), PT-99, 5, (0, 0, 99)))
s.part('thrust_pad', pad(), 'steel', '7 a side, 570 x 410 x 120, 161 kg: published. Radii 590 and 1000 are chosen so that the reaction stands 342 below the shaft, as published'); s.part('thrust_pad_white_metal', plate(rnd(sector(592, 998, APW-.4), 12, 8), 4, 1.2), 'white_metal')
s.part('pad_stopper', plate(rnd(sector(596, 720, 13.4), 10, 8), 80, 5, (0, 0, PT-80)), 'forged', 'keeps the pads from going round with the collar; off with it, and they can be turned out one after the other')
s.part('thrust_shaft_seal', yl_([(499, -8), (526, -8), (526, 8), (499, 8), (499, 5), (505, 3), (505, -3), (499, -5)], 96) ^ box(3000, 100, 1500, (0, 0, 750.3)), 'bronze')
s.part('hood_eyebolt', eyebolt(30), 'zinc_bolt')
def tsp(aft=False):
    q = poly([(1240, 380), (2038, 380), (2038, -750), (1963, -1080), (1963, ZF+1), (1063, ZF+1), (1063, -66), (1240, -66)])
    if aft: return xz(q-CS.square((400, 2400)).translate((687, -1900))-circ(2038, 380, 100)-circ(1963, ZF+1, 90), 0, 26, 2)-bx((1000, -50, -96), (1240.5, 50, -60))-bx((1000, -50, -1810), (1399, 50, -1737.5))
    q = q-rrect(480, 520, 140, (1630, -80))-rrect(540, 380, 140, (1540, -790))-rrect(560, 260, 110, (1510, -1430))-circ(2038, 380, 100)-circ(1963, ZF+1, 90); return xz(q, 0, 26, 2)
s.part('thrust_side_plate', tsp()-bx((1000, -50, -96), (1240.5, 50, -60)), OUTP); s.part('thrust_side_plate_aft', tsp(True), OUTP, 'closes the crankcase between the block of main bearing 1 and the wall'); s.part('thrust_side_plate_aft_fuel', cut(tsp(True), [cyl(20, 90, (1300, -40, -1215), "y", n=16)]+[cyl(48, 90, (1092, -40, -1040+q), "y", n=20) for q in (-46, 46)]), OUTP); s.part('thrust_side_rib', plate(R3(866, LE-57.2)-rrect(630, LE-280, 100)-circ(433, LE/2-28.6, 60)-circ(433, 28.6-LE/2, 60), 18, 1.5), INP)
s.part('thrust_base_plate', bx((-1398, 23893-BY, -1800), (1398, YE-BY-30, -1738.4), 3), OUTP)
DHY = -205; DH = [(1660+dx, DHY+dy) for dx in (-168, 0, 168) for dy in (-168, 168)]+[(1660+dx, DHY+dy) for dx in (-168, 168) for dy in (-56, 56)]
s.part('deck_hatch', cut(plate(rrect(376, 376, 70, (1660, DHY)), 10, 1.5, (0, 0, 423.3)), [cyl(13.5, 90, (x, y, 370)) for x, y in DH]), OUTP)
s.part('thrust_oil_ring', sweep([(1065*cos(a), 1065*sin(a), 0) for a in range(96, 177, 4)]+[(-1065, 30, 0), (-1065, .7, 0)], 34, 0, n=12, id=24)-union([cyl(10, 18, (1065*cos(a), 1065*sin(a), 0), (-cos(a), -sin(a), 0), n=12) for a in (104, 116, 128, 140)]), 'steel', 'fed through a bore in the block, which its foot closes when the hood is put on'); s.part('thrust_oil_nozzle', union(cyl(18, 24), cyl(24, 15, (0, 0, 12), c=2), box(20, 5, 13, (0, 0, 32.5), 1))-cyl(10, 28, (0, 0, -1), n=12)-box(14, 2.5, 16, (0, 0, 33)), 'brass', 'ends 11 short of the turning collar'); s.part('oil_ring_saddle', cut(box(30, 40, 26, (0, 0, 1080.6)), cyl(34.6, 99, (-49, 0, 1065), 'x')), 'steel')
with s.frame(at=(0, BY, 0), cyl=14):
    s.put('thrust_housing_lower'); s.put('thrust_hood_exhaust'); s.put('thrust_hood_fuel'); s.put('thrust_base_plate')
    s.bolted(20, [mat((18.6, y, z), (0, 90, 0)) for y, z in HSP], 62); s.many(K('nut_m20_h', lambda: nut(20), 'zinc_bolt', 'hood_joint_nut'), [mat((-18.6, y, z), (0, -90, 0)) for y, z in HSP])
    for t in (1, -1):
        y = TY+t*(TC+PLAY); FC = lambda a, m=1: mat(rot=(0, -(a-90), 0))@np.array([[-t*m, 0, 0, 0], [0, 0, t, y], [0, 1, 0, 0], [0, 0, 0, 1.]])
        for a in PAD:
            T = FC(a); s.put('thrust_pad_white_metal', T=T); sg = {12: 1, 168: -1}.get(a%360, 0) if t < 0 else 0
            if not sg: s.put('thrust_pad', T=T); continue
            # blind hole 8.2, 60 deep, in the back of the pad beside its pivot
            p_ = np.array((sg*840., TY-TC-PLAY-99, PWZ)); q_ = np.linalg.inv(T); u_ = q_[:3, :3]@np.array((0, 1., 0)); o_ = (q_@np.array([*p_, 1.]))[:3]; tg = 'TS4521S' if sg > 0 else 'TE4521A'
            s.put(s.part('thrust_pad_probe_'+('exhaust' if sg > 0 else 'fuel'), cut(pad(), [cyl(8.2, 61, tuple(o_-u_), tuple(u_), n=16)]), 'steel', 'uppermost pad, with the hole for the probe that shows how warm it runs'), T=T)
            s.port(tg, p_, (0, -1, 0), 'wiring', 8.2, f'mouth of the blind hole, 60 deep. Way of the cable: from the mouth to ({sg*840}, {PWY}, {PWZ}) in the 21 between pad and wall, along X through the rim (hole 14, X {sg*950}..{sg*1085}), free to X {sg*2040}, both walls (holes 20), out at X {sg*2170}')
            s.port(tg+'_out', (sg*2170, PWY-BY, PWZ), (sg, 0, 0), 'wiring', 20, 'gland M20 in the outer wall of the bedplate')
        for a in (36, 144): s.put('pad_stopper', T=FC(a)); s.bolted(20, [aim((r*cos(a+(1.7 if a < 90 else -1.7)), y+t*(PT-80), r*sin(a+(1.7 if a < 90 else -1.7))), (0, -t, 0)) for r in (625, 690)], 116, head='cap')
        for a in EYE: s.put('hood_eyebolt', T=mat(rot=(0, 90-a, 0))@mat((0, t*212, 1145.4), (0, 0, 90)))
    for k in (0, 180): s.put('thrust_shaft_seal', at=(0, HY-52, 0), rot=(0, k, 0))
    for y in RY:
        s.put('thrust_oil_ring', T=np.array([[1, 0, 0, 0], [0, 0, 1, y], [0, 1, 0, 0], [0, 0, 0, 1.]])); [s.put('thrust_oil_nozzle', T=mat((0, y, 0))@mat(rot=(0, 90-a, 0))@mat((0, 0, 1047.6), (180, 0, 0))) for a in (104, 116, 128, 140)]; [s.put('oil_ring_saddle', T=mat((0, y, 0))@mat(rot=(0, 90-a, 0))) for a in (99, 134, 165)]
    s.bolted(24, [mat((x, y, 34.2)) for x, y in HB_], 126); s.many(K('nut_m24_', lambda: nut(24), 'zinc_bolt', 'hood_nut'), [mat((x, y, -62.8), (180, 0, 0)) for x, y in HB_])
    for sg in (1, -1):
        fillet((sg*1060, YF, -90), (sg*1060, YF, -1690), (sg, 0, 0), (0, 1, 0), 14)          # the block is welded to the girder of bearing 2
        with s.frame(rot=(0, 0, 0 if sg > 0 else 180)):
            for y, q in ((-HY+2, ''), (HE-28, '_aft')): s.put('thrust_side_plate'+q+('_fuel' if q and sg < 0 else ''), at=(0, y if sg > 0 else -y-26, 0))
            s.put('thrust_side_rib', at=(1493.7, sg*(HE-HY)/2, -560)); s.put('thrust_side_rib', at=(1493.7, sg*(HE-HY)/2, -1241.3))
            for y, t, x in ((-HY+1.5, -1, 1061), (HE-1.5, 1, 1086)): fillet((x, sg*y, -100), (x, sg*y, -1736), (1, 0, 0), (0, sg*t, 0), 14)
        nm = 'exhaust' if sg > 0 else 'fuel'; dk = cut(bx((1236, -HY-2, 392), (2004, HE-6, 423), 2), [plate(rrect(300, 300, 60, (1660, DHY)), 90, 0, (0, 0, 360))]+[cyl(12.1, 90, (x, y, 370)) for x, y in DH] if sg > 0 else []); s.put(s.part('thrust_deck_plate_'+nm, dk if sg > 0 else dk.mirror((1, 0, 0)), OUTP))
        s.put(K(f'deck_skirt_{sg}', lambda: bx((min(sg*1238, sg*1258), -HY+29, 2), (max(sg*1238, sg*1258), HE-29, 391.6), 2), OUTP, 'deck_skirt_'+('exhaust' if sg > 0 else 'fuel')))
        if sg > 0: s.put('deck_hatch'); s.bolted(12, [mat((x, y, 433.4)) for x, y in DH], 30)
    # oil in, through the long girder on the fuel side; it leaves through the floor of the trough
    for nm, od, z in (('in', 76, -700),):
        s.put(s.part('thrust_oil_pipe_'+nm, sweep([(-1081, OY, z), (-2264, OY, z)], od, 0, od-9), 'steel')); s.put(K('thrust_flange_'+nm, lambda: flange(FP(od)['od'], od+.6, FP(od)['t'], FP(od)['pcd'], FP(od)['n'], FP(od)['d']), 'steel'), T=aim((-2266, OY, z), (-1, 0, 0)))
        s.put('thrust_flange_'+nm, T=aim((-1060.2, OY, z), (1, 0, 0))); s.bolted(FP(od)['d'], [aim((-1060.2-FP(od)['t'], OY, z), (-1, 0, 0))@m for m in ring(FP(od)['n'], FP(od)['pcd']/2, 0, 180/FP(od)['n'])], 36); s.put(K('wall_collar_'+nm, lambda: tube(od+44, od+1, 12, (0, 0, 0), c=2), OUTP), T=aim((-2170.6, OY, z), (-1, 0, 0)))
        s.port('thrust_oil_'+nm, (-2266, OY, z), (-1, 0, 0), 'pipes', od, f"flange {FP(od)['od']}/{FP(od)['pcd']}, {FP(od)['n']} x M{FP(od)['d']}, {FP(od)['t']} thick")
    for sg, n in ((1, 'exhaust'), (-1, 'fuel')): s.port('thrust_door_seat_'+n, (sg*DTX, 24110-BY, sum(DTZ[n])/2), (sg, 0, 0), 'frame', 0, 'flange of the door at the thrust bearing, 16 x M12')
    for a in (24, 156): T = aim((1112*cos(a), 228, 1112*sin(a)), (cos(a), 0, sin(a))); s.put(K('hood_boss', lambda: cyl(70, 24, (0, 0, .6), c=2), OUTP), T=T); s.thermometer((1136.8*cos(a), 228, 1136.8*sin(a)), (cos(a), 0, sin(a)))
    s.label((190, HY+.4, 735), (0, 1, 0), 220, 110)
    with s.frame(at=(0, B1, 0)):
        bearing_core(1, block=True)
        for sg in (1, -1): T = aim((sg*2136, YWE+51-BEARING_1, 170), (0, 1, 0)); s.put('bearing_plate_outside', T=T); s.put(s.kind('bearing_number_outside_1', lambda: number(1, 70, 1.5), 'plastic_black'), T=T@mat((0, 0, 3.2)))

# ================================================================ 8  turning gear beside the driving end, fuel side, on a bracket that hangs on the end of the bedplate
# Motor, gear case, pinion, outer bearing, base plate and lever stand where the pipe plans (p. 16-139, 16-140) show them; what is inside and how motor and gear case are joined is ours. Pinion 33 teeth of module 18, pitch radius 297 (the sheet draws 295), tips at 315 as drawn there, for the 222 of the flywheel ring
(MX, MZ, MR), (PX, PZ_, PR) = TURN_GEAR['motor'], TURN_GEAR['pinion']; (TZ, TM), ZF_ = TURN_GEAR['pinion_teeth'], DRIVE_END['flywheel_teeth'][0]; ZBP = -740; AT = math.degrees(math.atan2(PZ_, PX)) % 360; SHIFT = 250; PV = (25420, 405)          # drawn out of mesh, as in an engine that runs; the lever slides it 250 forward into the ring
def pinion():
    a = 360/TZ; eps = (AT/(360/ZF_) % 1)*(360/ZF_); g = AT+180+eps*ZF_/TZ; q = wheel_outline(TZ, TM, TURN_PLAY).rotate(g+a/2)          # a gap looks at the flywheel tooth next to the line of centres, rolled by as much as that tooth lies off it
    return cut(union(xz(q, 25415, 25637), yl_([(0, 25630), (125, 25630), (125, 25637), (0, 25637)], 64)), [cyl(131, 400, (0, 25380, 0), 'y', n=48), bx((-16, 25380, 50), (16, 25760, 78))]+[c for q in range(0, 360, 60) for c in (cyl(27, 220, (98*cos(q), 25380, 98*sin(q)), 'y', n=18), cyl(17, 90, (98*cos(q), 25590, 98*sin(q)), 'y', n=14))]+[cyl(70, 400, (215*cos(q), 25380, 215*sin(q)), 'y', n=28) for q in range(0, 360, 60)])
s.part('turning_pinion', pinion(), 'steel', '33 teeth, module 18: with 222 on the flywheel they give the 2295 between the axes on the sheet')
s.part('pinion_shift_hub', cut(yl_([(65.5, 25637.3), (130, 25637.3), (130, 25655), (112, 25655), (112, 25695), (130, 25695), (130, 25709), (126, 25713), (65.5, 25713)], 64), [bx((-16, 25380, 50), (16, 25760, 78))]+[cyl(16.1, 40, (98*cos(q), 25630, 98*sin(q)), 'y', n=14) for q in range(0, 360, 60)]), 'steel', 'ring with the groove for the shift block, screwed to the pinion through deep holes from the front')
s.part('pinion_shaft', cut(yl_([(0, 25040), (75, 25040), (75, 25148), (64.8, 25152), (64.8, 25990), (62, 25993), (0, 25993)], 64), [bx((-15.6, 25160, 52), (15.6, 25815, 90))]), 'turned', 'out of the gear case, through the pulley, to the outer bearing; the pinion slides on it from Y 25415 to 25165, into the flywheel'); s.part('pinion_key', bx((-15, 25161, 52.5), (15, 25814, 77)), 'steel')
GB = [(q*335, y) for q in (-1, 1) for y in (24567, 24873, 24986)]          # the sheet shows three bolts a side through the base plate, their nuts below it
def gcase():          # planetary gear: two bodies with their flanges, feet; at the aft end a ring round the pulley, open where the belt goes up
    b = union(yl_([(0, 24430), (300, 24430), (312, 24442), (312, 24700), (376, 24700), (376, 24730), (340, 24730), (340, 25020), (376, 25020), (376, 25050), (320, 25050), (320, 25084), (0, 25084)], 96), *[box(12, 330, 40, (0, 24900, 350)).rotate((0, -a, 0)) ^ yl_([(0, 24731), (372, 24731), (372, 25019), (0, 25019)], 96) for a in range(20, 360, 20) if not 240 < a < 300],
        *[bx((min(q*150, q*376), y0, ZBP-PZ_+.3), (max(q*150, q*376), y1, ZBP-PZ_+36)) for q in (-1, 1) for y0, y1 in ((24490, 24640), (24780, 25045))], *[bx((min(q*190, q*206), y0, ZBP-PZ_+30), (max(q*190, q*206), y1, -200)) for q in (-1, 1) for y0, y1 in ((24495, 24635), (24785, 25010))], bx((-196, 24760, 230), (-156, 25014, MZ-MR-15-PZ_)))
    b = b+(xz(circ(0, 0, 752, 96)-circ(0, 0, 690, 96), 25049, 25118)-xz(CS.batch_hull([CS.circle(r+84, 64).translate((x, z)) for x, z, r in ((MX-PX, MZ-PZ_, 84), (0, 0, 150))]), 25060, 25200))
    return cut(b, [cyl(38, 90, (x, y, ZBP-PZ_-20), n=18) for x, y in GB]+[cyl(152, 60, (0, 25036, 0), 'y', n=40), cyl(28.9, 100, (0, 24900, 256), n=20)])
s.part('turning_gear_case', gcase(), 'cast_paint')
s.part('turning_motor', union(yl_([(0, 24510), (176, 24510), (176, 25034), (195, 25034), (195, 25060), (30, 25060), (30, 25262), (0, 25262)], 64), *[box(6, 460, 19, (0, 24800, 185)).rotate((0, -a, 0)) for a in range(0, 360, 12) if not 250 < a < 290], bx((-165, 24580, -195), (165, 24650, -120)), bx((-165, 24960, -195), (165, 25030, -120))), OUTP)
s.part('motor_fan_cowl', cut(yl_([(0, 24460), (178, 24460), (186, 24468), (186, 24569.6), (182, 24569.6), (182, 24509), (178, 24464), (0, 24464)], 48), [box(300, 30, 9, (0, 24460, z)) for z in range(-120, 121, 24)]), 'paint_grey')
s.part('motor_terminal_box', union(box(90, 190, 150, (0, 0, 0), 6), box(40, 150, 110, (60, 0, 0))-cyl(2*194.8, 400, (250, -200, -40), 'y', n=96), *[cyl(24, 26, (0, y, -75), (0, 0, -1), n=14) for y in (-40, 40)]), 'paint_grey')
BL = [(MX-PX, MZ-PZ_, 84), (0, 0, 150)]; hl = lambda g: CS.batch_hull([CS.circle(r+g, 64).translate((x, z)) for x, z, r in BL])          # toothed belt from the motor to the hollow input shaft of the gear case
s.part('drive_belt', xz(hl(6)-hl(0), 25093, 25131), 'cable_black'); s.part('motor_pulley', yl_([(30.2, 25090), (83.6, 25090), (83.6, 25134), (30.2, 25134)], 48), 'steel'); s.part('gear_pulley', yl_([(75.4, 25084.4), (120, 25084.4), (120, 25090), (149.6, 25090), (149.6, 25134), (75.4, 25134)], 64), 'steel')
hg = xz(hl(70), 25076, 25144)-xz(hl(64), 25080, 25140); hg = cut(hg, [cyl(162, 60, (0, 25110, 0), 'y', n=40), cyl(642, 20, (0, 25065, 0), 'y', n=64), cyl(64, 90, (BL[0][0], 25070, BL[0][1]), 'y', n=32)])
s.part('belt_guard', hg, 'paint_yellow'); s.part('motor_brake', yl_([(30.3, 25144.3), (150, 25144.3), (150, 25266), (142, 25274), (0, 25274), (0, 25266), (30.3, 25266)], 64), 'paint_grey', 'holds the engine where it was turned to; the sheet shows a guard here, what is under it is our reading'); s.part('outer_bearing', cut(union(xz(CS.batch_hull([circ(0, 0, 400, 64), R3(620, 60, (0, -340))])-CS.square((900, 200)).translate((-450, -585)), 25825, 25985), bx((-372, 25835, ZBP-PZ_+.3), (372, 25975, ZBP-PZ_+34))), [cyl(170, 300, (0, 25780, 0), 'y', n=48)]+[cyl(26, 90, (q*335, 25905, ZBP-PZ_-20), n=14) for q in (-1, 1)]) ^ bx((-400, 25800, -400), (400, 26000, 210)), 'cast_paint')
s.part('outer_bearing_bush', yl_([(65.1, 25826), (84.8, 25826), (84.8, 25984), (65.1, 25984)], 48), 'bronze')
# Bracket: the base plate (Z -785..-740) and two webs under it, 40 thick as p. 16-140 draws them, that hang on the end plate of the bedplate; the underside climbs in a line from the end of the foot (Y 24650) to the tip (Y 26000, Z -985). Free air below.
# Load (computed): 22 kW for fourteen cylinders (part 1, p. 2-7); with 0.12 turns a minute and seven tenths left behind the gears, both assumed, that is 1.23 MNm at the shaft and 613 kN at the teeth, up or down, 626 in front of the joint; the gear itself weighs some 4 t.
# 15 M48 of 8.8, drawn to 660 kN each: the moment of 410 kNm adds 66 kN to the topmost; the joint slips at 99 kN a bolt (friction .15) and the push and the twist about the engine's axis ask for up to 80
BX0, BX1, BY0, BY1 = -2720, -1900, 24405, 26015; TIP = (25995, -985); FOOT = YE+24
def bracket():
    top = CS.batch_boolean([CS.square((BX1-BX0, BY1-BY0)).translate((BX0, BY0)), CS.square((82, 700)).translate((-1902, BY0)), CS.square((82, 560)).translate((-1902, BY1-560))], m3.OpType.Add); Y0 = YWE+51; low = lambda y: ZF+2+(y-FOOT)*(TIP[1]-ZF-2)/(TIP[0]-FOOT)
    side_ = poly([(Y0, ZBP-44), (TIP[0], ZBP-44), TIP, (FOOT, ZF+2), (Y0, ZF+2)])
    b = union(plate(top, 45).translate((0, 0, ZBP-45)), *[yz(side_, x, x+40) for x in (-2566, -2147)], xz(R3(606, ZBP-44-ZF-2, (-2263, (ZBP-44+ZF+2)/2)), Y0, Y0+40, 2))          # webs, and the plate against the bedplate
    b = union(b, *[xz(R3(382, ZBP-44-low(y)-6, (-2336.5, (ZBP-44+low(y)+6)/2))-rrect(240, (ZBP-44-low(y))*.62, 80, (-2336.5, (ZBP-44+low(y))/2)), y, y+20) for y in (24800, 25300)], xz(poly([(-2628, ZBP-44), (-2060, ZBP-44), (-2107, TIP[1]+2), (-2566, TIP[1]+2)]), TIP[0]-25, TIP[0]))
    b = union(b, *[yz(poly([(Y0+39, ZBP-44), (Y0+300, ZBP-44), (Y0+39, ZBP-520)]), x, x+20) for x in (-1990,)], bx((-2566, YWE+5, Z_BED0), (-2240.6, FOOT, ZF+3), 3)-bx((-2700, YWE-9, -1900), (-2000, YWE+51.3, ZF+9)))          # knee under the inner edge, and the foot beside the foot of the bedplate
    return cut(b, [cyl(50, 120, (-x, YWE+20, z), 'y', n=32) for x, z in TGB]+[cyl(38, 90, (PX+x, y, ZBP-70), n=18) for x, y in GB]+[cyl(24.1, 90, (PX+q*335, 25905, ZBP-70), n=14) for q in (-1, 1)])
s.part('turning_gear_bracket', bracket(), OUTP, 'hangs on the end plate of the bedplate as on p. 16-139; outline and thickness of the webs from there, cross plates and bolts ours'); s.put('turning_gear_bracket')
with s.frame(cyl=14):
    BF = [aim((-x, YWE+91.4, z), (0, 1, 0)) for x, z in TGB]; s.bolted(48, [T for T, (x, z) in zip(BF, TGB) if x < 2300], 88, 'black_bolt'); s.bolted(48, [T for T, (x, z) in zip(BF, TGB) if x > 2300], 146, 'black_bolt'); s.many(K('nut_m48_b', lambda: nut(48)-cyl(48.4, 200, (0, 0, -50), n=32), 'black_bolt', 'bracket_nut'), [aim((-x, YWE+.1, z), (0, -1, 0)) for x, z in TGB if x > 2300])
    with s.frame(at=(PX, 0, PZ_)):
        for q in ('turning_pinion', 'pinion_shift_hub', 'pinion_shaft', 'pinion_key', 'turning_gear_case', 'drive_belt', 'gear_pulley', 'belt_guard', 'outer_bearing', 'outer_bearing_bush'): s.put(q)
        s.bolted(36, [mat((x, y, ZBP-PZ_+36.4)) for x, y in GB], 126); s.many(K('nut_m36_g', lambda: nut(36), 'zinc_bolt', 'gear_case_nut'), [mat((x, y, ZBP-PZ_-45.4), (180, 0, 0)) for x, y in GB]); s.bolted(24, [mat((q*335, 25905, ZBP-PZ_+34.4)) for q in (-1, 1)], 74); s.bolted(16, [aim((358*cos(a), 24699.6, 358*sin(a)), (0, -1, 0)) for a in range(9, 360, 18)], 26)
        s.bolted(16, [aim((98*cos(q), 25599.8, 98*sin(q)), (0, -1, 0)) for q in range(0, 360, 60)], 64, head='cap'); s.put('hood_eyebolt', at=(0, 24900, 341))
    ZP_ = MZ-195-14.4
    s.part('motor_pedestal', cut(union(bx((-190, 24560, ZP_), (194, 25060, ZP_+14)), bx((-90, 24575, ZBP+13), (-76, 25045, ZP_+1)), bx((-100, 24560, ZBP+.4), (-40, 25060, ZBP+14)), *[bx((-77, y, PZ_), (0, y+12, ZP_+1)) for y in (24580, 24900, 24998)]), [cyl(18, 60, (x, y, ZP_-30), n=12) for x in (-120, 120) for y in (24615, 24995)]+[cyl(18, 60, (173, y, ZP_-30), n=12) for y in (24790, 24900)]+[cyl(18, 60, (-60, y, ZBP-20), n=12) for y in (24640, 24780, 24960)]+[xz(circ(PX-MX, PZ_, 766, 64), 24500, 25100)]), OUTP, 'stands on the base plate outside the gear case and on a pad of the case')
    with s.frame(at=(MX, 0, 0)): s.put('motor_pedestal'); s.bolted(16, [mat((-60, y, ZBP+14.4)) for y in (24640, 24780, 24960)], 50); s.bolted(16, [mat((173, y, ZP_+14.4)) for y in (24790, 24900)], 50); s.bolted(16, [mat((x, y, ZP_-.4), (180, 0, 0)) for x in (-120, 120) for y in (24615, 24995)], 40)
    with s.frame(at=(MX, 0, MZ)): s.put('turning_motor'); s.put('motor_fan_cowl'); s.put('motor_pulley'); s.put('motor_brake'); s.put('motor_terminal_box', at=(-250, 24800, 40)); s.label((-295.4, 24800, 40), (-1, 0, 0), 100, 50); s.port('turning_gear_supply', (-250, 24760, -62), (0, 0, -1), 'wiring', 18, 'gland below the terminal box of the motor of the turning gear')
    # hand lever, 1.4 long, on its post outside the pinion: a yoke with two blocks in the groove of the hub
    LV = math.degrees(math.atan2(25675-PV[0], PV[1]-PZ_)); DV = ((25675-PV[0])**2+(PV[1]-PZ_)**2)**.5; XV, XP = -2650, -2694          # plane of the lever, middle of its post
    s.part('engaging_lever', cut(union(bx((-10, -32, -DV-52), (10, 32, 560)), cyl(100, 20, (-10, 0, 0), 'x', n=36), cyl(34, 100, (0, 0, 545), n=20)), [cyl(50.6, 60, (-30, 0, 0), 'x', n=28), hull(cyl(30.6, 40, (-20, 0, -DV-4), 'x', n=20), cyl(30.6, 40, (-20, 0, -DV+50), 'x', n=20))]), 'steel', 'beside the pinion, slotted for the pin of the shift block; 1.4 long, swings through 18.6 degrees'); s.part('lever_grip', cut(tube(46, 34.3, 90, c=5), box(21, 66, 50, (0, 0, 0))), 'plastic_red')
    s.part('shift_block', union(cyl(30, PX-XV+14-130, (XV-PX-14, 0, 0), 'x', n=20), cyl(44, PX-XV-12-130, (XV-PX+12, 0, 0), 'x', n=24), cut(bx((-132, -19.4, -60), (-90, 19.4, 60)), [cyl(225, 90, (0, -45, 0), 'y', n=64)])), 'bronze', 'slides in the groove of the hub')
    s.put('engaging_lever', T=mat((XV, PV[0], PV[1]), (LV, 0, 0))); s.put('lever_grip', T=mat((XV, PV[0], PV[1]), (LV, 0, 0))@mat((0, 0, 561))); s.put('shift_block', at=(PX, 25675, PZ_))
    s.part('lever_post', cut(union(bx((-20, -40, ZBP+13), (20, 40, PV[1]+60)), bx((-24, -110, ZBP+.3), (24, 110, ZBP+14)), cyl(50, XV-XP+24, (0, 0, PV[1]), 'x', n=28)), [cyl(18, 60, (0, y, ZBP-20), n=12) for y in (-80, 80)]), OUTP); s.put('lever_post', at=(XP, PV[0], 0)); s.bolted(16, [mat((XP, PV[0]+y, ZBP+14.4)) for y in (-80, 80)], 44)
    s.part('lever_retaining_ring', tube(74, 50.6, 10, n=28), 'steel'); s.put('lever_retaining_ring', T=aim((XV+10.4, PV[0], PV[1]), (1, 0, 0)))
    s.part('interlock_switch', union(box(46, 60, 110, (0, 0, 0), 4), cyl(16, 34, (0, 0, 55)), cyl(24, 16, (0, 0, -70))), 'plastic_black', 'blocks the starting air while the pinion is in'); s.put('interlock_switch', at=(XP-43.3, PV[0], PV[1]-40)); s.port('turning_gear_interlock', (XP-43.3, PV[0], PV[1]-110), (0, 0, -1), 'wiring', 10, 'gland of the switch that blocks the starting air')

# ================================================================ 9  earthing device on the shaft between thrust block and flywheel flange
J_ = D_JOURNAL/2; YS = BY+HY+76.5
s.part('slip_ring_half', yl_([(J_+.3, -28), (J_+4.5, -28), (J_+4.5, 28), (J_+.3, 28)], 96) ^ box(3000, 100, 1500, (0, 0, 750.4)), 'copper', 'silver-plated copper band'); s.part('brush_holder', cut(box(46, 60, 70, (0, 0, 35), 3), box(26, 40, 90, (0, 0, 30))), 'brass'); s.part('carbon_brush', box(25.4, 39.4, 62, (0, 0, 31)), 'plastic_black'); s.part('brush_spring_arm', union(box(8, 34, 60, (27, 0, 55), 1), box(40, 24, 5, (10, 0, 87), 1)), 'stainless')
s.part('brush_arm', union(xz(poly([(560, 25), (640, 25), (640, 420), (560, 420)]) if 0 else poly([(548*cos(18), 548*sin(18)), (612*cos(18), 612*sin(18))]+[(612*cos(a), 612*sin(a)) for a in range(22, 62, 4)]+[(548*cos(a), 548*sin(a)) for a in range(58, 17, -4)]), YS+31.1, YS+46, 1)), 'steel')
s.part('brush_stay', cyl(24, YS+30.8-BY-HY-.3, c=1), 'steel')
with s.frame(cyl=14):
    for k in (0, 180): s.put('slip_ring_half', at=(0, YS, 0), rot=(0, k, 0))
    s.put('brush_arm')
    for a in (28, 40, 52): 
        T = aim((502*cos(a), YS, 502*sin(a)), (cos(a), 0, sin(a))); s.put('brush_holder', T=T@mat((0, 0, 14), (0, 0, 0))); s.put('carbon_brush', T=T); s.put('brush_spring_arm', T=T@mat((0, 0, 0)))
    for a in (20.5, 46): s.put('brush_stay', at=(580*cos(a), BY+HY+.3, 580*sin(a)), to=(0, 1, 0)); s.bolted(12, [aim((580*cos(a), YS+46.2, 580*sin(a)), (0, 1, 0))], 30)
    s.cable('earthing_cable', [(590*cos(35), YS+31, 590*sin(35)), (590*cos(35), YS-46, 590*sin(35)), (1000*cos(40), YS-46, 1000*sin(40)), (1070, YS-46, 420), (1300, YS-46, 100), (1300, YS-46, -285.5)], 14, 'cable_grey', tie=0, r=20)          # behind the turning nuts of the flywheel flange, along the face of the thrust hood; s.put(K('earth_lug', lambda: cut(box(50, 8, 90, (0, 0, 0), 1), cyl(17, 40, (0, -20, 20), 'y')), 'copper'), at=(1300, 24634, -330)); s.bolted(16, [aim((1300, 24638.2, -310), (0, 1, 0))], 30)
    s.put(K('shaft_voltage_meter', lambda: union(box(170, 60, 210, (0, 30, 0), 6), box(178, 10, 218, (0, 60, 0), 3)), 'paint_grey'), at=(1660, YWE-1.5, 200)); s.put(K('meter_dial', lambda: cyl(84, 5, (0, 0, 0), 'y'), 'dial'), at=(1660, YWE+64, 40+200))

TAPPED = ['bearing_girder*', 'crankcase_floor_plate*', 'free_end_wall', 'hand_hole_frame', 'side_stopper', 'main_bearing_cap*', 'thrust_*', 'turning_gear_bracket', 'turning_gear_case', 'turning_motor', 'brush_stay', 'girder_*', 'girder_end_plate*', 'turning_gear_seat_plate', 'pinion_shaft', 'shift_rail*', 'top_*', 'column_wall_flange*', 'inner_wall*', 'outer_wall*', 'lever_post']
# ================================================================ what the cutter has touched; the rest keeps its paint over cast skin
def cut_by(name, *regions, material='turned'):
    """s.machined() region by region: each one then looks only at the faces near it, which is ten times quicker on a girder; one_material() below makes one of them again"""
    for r in regions: s.machined(name, r, material=material)
def one_material(k, of=s._faces):
    r = of(k)
    if r is None: return r
    m = list(dict.fromkeys(r[0])); return m, np.array([0]+[m.index(q)+1 for q in r[0]], np.uint8)[r[1]]
s._faces = one_material
def skin():
    pl = lambda y, r0, r1, w=1.6: yl_([(r0, y-w), (r1, y-w), (r1, y+w), (r0, y+w)], 72); bore = lambda y0, y1, r=RS: cyl(2*r+3.4, y1-y0, (0, y0, 0), 'y', n=72)
    def seat_(b2=False, block=False):          # what every girder has: bore, joint, guides of the cap, stud holes, ends
        L = [bore(-203, 203), bx((-PK-10, -203, -2.2), (PK+10, 203, 1.6)), *[bx((sg*PK-2, -203, -1), (sg*PK+2, 203, 430)) for sg in (1, -1)], pl(-200, RS-1, RS+84), *[cyl(68, 280, (sg*XS, y, -140), n=20) for sg in (1, -1) for y in DYP(b2)]]
        return L+([pl(200, RS-1, RS+84)] if not b2 else [pl(100.2, 585, 1014), pl(175, 1010, 1050), yl_([(1009, 101), (1016, 101), (1016, 180), (1009, 180)], 96)])+([] if block else [bx((-1090, -203, 421.6), (1090, 203, 426)), *[cyl(184, 2420, (sg*TIE_X, 0, -1810), n=40) for sg in (1, -1)]])
    for n in ('bearing_girder', 'bearing_girder_gear_bay_a', 'bearing_girder_gear_bay_b'): cut_by(n, *seat_())
    cut_by('bearing_girder_thrust', *seat_(b2=True))
    for n, b2 in (('main_bearing_cap', False), ('main_bearing_cap_2', True)):
        ym = B2Y if b2 else 0; cut_by(n, bore(-206, 206), bx((-CAPW-9, -206, -1), (CAPW+9, 206, 2.4)), *[bx((sg*CAPW-2, -206, -1), (sg*CAPW+2, 206, 164)) for sg in (1, -1)], pl(-202.5, RS-1, RS+77), pl(117.5 if b2 else 202.5, RS-1, RS+77), *[bx((sg*605-72, -206, SEAT-1.6), (sg*605+72, 206, SEAT+1.6)) for sg in (1, -1)], *[cyl(103, 700, (sg*XS, y, -5), n=20) for sg in (1, -1) for y in DYP(b2)],
            bx((-170, -206, 923.4), (170, 206, 926.6)), cyl(59, 500, (0, 0, 480), n=24), *[bx((sg*475-46, -206, EYEZ-1.6), (sg*475+46, 206, EYEZ+1.6)) for sg in (1, -1)])
    cut_by('thrust_housing_lower', *[bx((min(sg*1040, sg*1232), -HY-2, -1.6), (max(sg*1040, sg*1232), HY+2, 1.6)) for sg in (1, -1)], pl(YF, 500, 1500), pl(YW, 555, RB_-1), pl(HY, 495, 640), *[g.translate((0, B1, 0)) for g in seat_(block=True)],
        yl_([(500, HY-68), (530, HY-68), (530, HY+2), (500, HY+2)], 96), *[cyl(76, 90, (972*cos(a), YW-9, 972*sin(a)), 'y', n=24) for a in (253, 287)])
    for sg, nm in ((1, 'exhaust'), (-1, 'fuel')): cut_by('thrust_hood_'+nm, *[bx((min(q*1040, q*1232), -HY-2, -1), (max(q*1040, q*1232), HY+2, 2.2)) for q in (1, -1)], bx((-1.8, -2000, 0), (1.8, 2000, 2000)), bx((min(sg*(DTX-1.6), sg*(DTX+1.6)), -600, 400), (max(sg*(DTX-1.6), sg*(DTX+1.6)), 100, 1110)), yl_([(500, HY-68), (530, HY-68), (530, HY+2), (500, HY+2)], 96))
skin()
for p in ports(with_='bedplate'):          # tapped holes that a neighbour names
    if p['name'].startswith('tapped_m'): d = int(p['od']); s.put(s.kind(f'guest_bolt_m{d}', lambda: cyl(d, 1.2*d+4, (0, 0, -1.2*d-4), n=24), 'steel'), T=aim(np.array(p['at'])+4*np.array(p['to']), p['to']))
THR = ['hold_down*nut', 'main_stud']; s.drill(play=.6, skip=[*TAPPED, *THR, 'guest_bolt*']); s.drill(skip=THR); s.I = [e for e in s.I if not e[0].startswith('guest_bolt')]; [s.P.pop(q) for q in list(s.P) if q.startswith('guest_bolt')]          # through bolts with air round them, then the threads
broken(s); s.save()
