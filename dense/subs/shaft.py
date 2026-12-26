"""Crankshaft and everything that turns with it: 14 throws, 16 journals, axial detuner and torsional damper at the free end, gear train in the gear bay, thrust shaft, flywheel, coupling, sensors.
Published: semi-built shaft (pin and webs forged in one, journals shrunk in), divided in two parts, 414.6 t; clockwise seen from the propeller. Measured on the maker's section: web outline, 370 bore through the crankpin.
Everything marked A below is assumed. Each throw is one forging; here its two webs and its pin are three pieces that meet at the machined shoulder, so that forged and ground faces can look different.
No oil hole in the crankpin: the bottom-end bearing gets its oil down the connecting rod from the crosshead."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kit import *; from layout import *
import kit
# ---------------- edges: all kinds are drawn square and broken at the end, by broken.py
def plate(shape, t, c=0, at=(0, 0, 0), to=(0, 0, 1), holes=()): return kit.plate(shape, t, 0, at, to, holes)      # square here: broken() below gives every plate its true chamfer after the holes are drilled
def xz(shape, y0, y1, c=0): return kit.xz(shape, y0, y1)
def yz(shape, x0, x1, c=0): return kit.yz(shape, x0, x1)
from broken import broken_by_size as broken; from teeth import wheel_outline
TURN_PLAY = 1.4          # flywheel and turning pinion: no printed figure found; a slow open drive, 1 to 2 mm assumed. The same figure stands in bedplate.py
# ----------------
s = Sub('shaft')
J = D_JOURNAL/2; GRIP = 1.77          # interference of the shrink fit on the diameter: the bore of the web is smaller than the journal (params/structure.json; tolerances/fits.md: 1.15 to 1.94)
H = L_PIN/2; W1 = H+T_WEB                    # 495; inner face of a web 190, outer face 620
TC, RCOL = 74, 1000                                             # half thickness and radius of the thrust collar, set by the published pads (410 long radially, 570 on the outer arc) and the published place of the collar: calculated
YA = aim((0, 0, 0), (0, 1, 0))
# ================================================================ helpers
def yl(prof, n=None, y=0): return lathe(prof, n).transform(aim((0, y, 0), (0, 1, 0))[:3, :])          # turned about the shaft: [(r, y), ...]
def arc(cx, cy, r, a0, a1, k=5): return [(cx+r*cos(a0+(a1-a0)*i/k), cy+r*sin(a0+(a1-a0)*i/k)) for i in range(k+1)]
def yring(n, r, y, d=1, a0=0, at=(0, 0)):                      # n seats round the shaft on the plane y, normal d
    return [mat((at[0], y, at[1]))@aim((0, 0, 0), (0, d, 0))@q for q in ring(n, r, 0, a0)]
def drill(n, r, d, y0, y1, a0=0, k=None): return [cyl(d, y1-y0, (r*cos(a0+360*i/n), y0, r*sin(a0+360*i/n)), 'y', n=k) for i in range(n)]
def rplate(cs, t, r, k=3):
    """plate from one smooth outline, both edges rounded with radius r; Z 0..t"""
    p = np.array(cs.to_polygons()[0]) if isinstance(cs, CS) else np.array(cs, float); p = p if _ar(p) > 0 else p[::-1]
    e = np.roll(p, -1, 0)-p; L = np.linalg.norm(e, axis=1); keep = L > .05; p = p[keep]; e = np.roll(p, -1, 0)-p; e /= np.linalg.norm(e, axis=1)[:, None]; m = np.c_[-e[:, 1], e[:, 0]]; q = m+np.roll(m, 1, 0); q /= (1+(m*np.roll(m, 1, 0)).sum(1))[:, None]
    lv = [(r*(1-sin(90*i/k)), r*(1-cos(90*i/k))) for i in range(k+1)]; lv = lv+[(o, t-z) for o, z in lv[::-1]]; n = len(p); V = np.concatenate([np.c_[p+q*o, np.full(n, z)] for o, z in lv]); i = np.arange(n); j = (i+1) % n; F = []
    for a in range(len(lv)-1): F += [np.c_[a*n+i, a*n+j, (a+1)*n+j], np.c_[a*n+i, (a+1)*n+j, (a+1)*n+i]]
    cap = np.array(m3.triangulate([p])); return solid(V, np.concatenate(F+[cap[:, ::-1], cap+(len(lv)-1)*n]))
def _ar(p): x, y = p.T; return .5*np.sum(x*np.roll(y, -1)-np.roll(x, -1)*y)
def stand(b, y0, t): return b.transform(np.array([[1, 0, 0, 0], [0, 0, -1, y0+t], [0, 1, 0, 0]], float))      # a plate drawn in (X, Z) put up from y0 to y0+t
def soft(cs, r, n=24): return cs.offset(-r, m3.JoinType.Round, 2., n*4).offset(2*r, m3.JoinType.Round, 2., n*4).offset(-r, m3.JoinType.Round, 2., n*4).simplify(.15)
_stroke = {'0': [arc(.3, .3, .3, 180, 360, 6)+arc(.3, .7, .3, 0, 180, 6)+[(0, .3)]], '1': [[(.12, .8), (.34, 1), (.34, 0)]], '2': [arc(.3, .7, .3, 170, -40, 7)+[(0, 0), (.6, 0)]], '3': [arc(.28, .74, .26, 160, -90, 7), arc(.28, .26, .28, 90, -160, 7)], '4': [[(.45, 0), (.45, 1), (0, .3), (.62, .3)]],
  '5': [[(.55, 1), (.08, 1), (.04, .55)]+arc(.27, .32, .32, 110, -150, 8)], '6': [[(.5, 1), (.08, .5)]+arc(.3, .3, .3, 150, 510, 12)], '7': [[(0, 1), (.6, 1), (.2, 0)]], '8': [arc(.3, .74, .25, 0, 360, 12), arc(.3, .26, .28, 0, 360, 12)], '9': [arc(.3, .7, .3, 330, -30, 12)+[(.12, 0)]]}
def digit(c, h, t):
    w = .13; return M.extrude(reads(CS.batch_boolean([CS.batch_hull([CS.circle(w/2, 8).translate(p), CS.circle(w/2, 8).translate(q)]) for l in _stroke[c] for p, q in zip(l, l[1:])], m3.OpType.Add).scale((h, h))), t)
def figures(text, h, t):
    """the same row as one solid, a little wider: to be cut out, so that the painted figures of write() lie in it"""
    x = -(len(text)*.8-.2)*h/2; o = []
    for c in text[::-1]:
        if c in _stroke: o.append(M.extrude(CS(digit(c, h, 1).project().to_polygons()).offset(.4), t+5).translate((x, -h/2, -t)))
        x += .8*h
    return union(o)
def write(text, T, h=40, material='plastic_black'):
    """raised or painted figures, centred on T, lying in its XY plane"""
    x = -(len(text)*.8-.2)*h/2
    for c in text[::-1]:                                       # the row runs the other way, each figure through reads()
        if c in _stroke: s.put(s.kind(f'numeral_{c}_{h}_{material}', lambda: digit(c, h, .6), material), T=T@mat((x, -h/2, 0)))
        x += .8*h
# ================================================================ the throw. Local frame: pin up at Z=1250
hr, bk = WEB_HALF, WEB_BACK; c_ = math.sqrt(hr*hr-bk*bk)
half = [(c_+25, -bk), (.872*hr, -.5*hr), (hr+7, 0), (.94*hr, .42*hr), (J*1.36, R-.1*J), (J*1.22, R_WEB_TIP+400)]
WEB = soft(soft(poly(half+[(-x, z) for x, z in half[::-1]]), 330) ^ CS.circle(R_WEB_TIP, 180) ^ CS.square((4000, 4000), False).translate((-2000, -bk)), 230)      # outline measured on the maker's section, corners eased
# Seen along the shaft the outline is the maker's; seen from the side the web is a leaning slab, as in the photograph of the shaft going into its bedplate (Technology Review 2007, p. 14): thick where the force crosses from pin to journal,
# milled away outside at the pin's end (the open bore comes out through the slope) and turned to a cone round the journal's back on both faces. How deep is A, set by the published mass of the shaft
B0, BT, CR, CO, CI = 660, 225, 652, 95, 69                                  # the slope starts 660 above the shaft and has taken 225 off at the tip; the cones start at radius 652 and take 95 outside and 69 on the pin's side at radius 967
SL = math.degrees(math.atan2(BT, R_WEB_TIP-B0)); yo = lambda z: W1-6-max(0, (z-B0)*BT/(R_WEB_TIP-B0)); cone = lambda r, d: max(0, (r-CR)*d/(967-CR))
# The running gear's shell of the bottom-end bearing is 370 wide and the webs stand 380 apart: the pin must be round up to the web, so its fillet is turned into the web. Radius 50, 40 deep: assumed, about a twentieth of the diameter. Towards the tip the groove runs out over the rim of the web
pr = D_PIN/2; RFP, TFP = 50, 40; a0_ = math.degrees(math.asin((RFP-TFP-.2)/RFP))
PF = [(pr, H-RFP+TFP)]+[(pr+RFP-RFP*cos(a), H-RFP+TFP+RFP*sin(a)) for a in (4, 8, a0_)]
GRV = [(PF[-1][0]+.02, H-9), (PF[-1][0]+.02, H)]+[(pr+RFP-RFP*cos(a), H-RFP+TFP+RFP*sin(a)) for a in np.linspace(a0_+1, 90, 9)]+arc(pr+RFP, H+TFP-20, 20, 90, 0, 4)+[(pr+RFP+20, H-9)]
def web(extra=()):
    b = stand(rplate(WEB, T_WEB-12, 14), H+6, T_WEB-12)                                                 # faces relieved 6 mm outside the machined pads
    b = b ^ yl([(0, H), (R_WEB_TIP-28, H), (R_WEB_TIP, H+28), (R_WEB_TIP, W1-75), (R_WEB_TIP-62, W1), (0, W1)], 128)      # turned tip
    b = b ^ yz(poly([(H, -1000), (H, 1900), (yo(1900), 1900), (yo(B0+60), B0+60), (yo(B0+24)+1, B0+24), (W1, B0), (W1, -1000)]), -1200, 1200)
    low = lambda y0, y1: bx((-1200, y0, -1100), (1200, y1, 330))
    b = b-((yl([(CR, W1-6), (CR+500, W1-6-cone(CR+500, CO)), (CR+500, W1+9), (CR, W1+9)], 128) ^ low(0, 900)))-(yl([(CR, H+6), (CR, H-9), (CR+500, H-9), (CR+500, H+6+cone(CR+500, CI))], 128) ^ low(0, 900))
    pad = [yl([(J, W1-20), (640, W1-20), (640, W1-3), (637, W1), (J, W1)], 96), yl([(J, H+20), (610, H+20), (610, H+3), (607, H), (J, H)], 96), yl([(185, H+20), (592, H+20), (592, H+3), (589, H), (185, H)], 96).translate((0, 0, R))]
    b = union([b]+[p ^ stand(M.extrude(WEB.offset(-6), 900), 0, 900) for p in pad])
    c = [yl([(0, H-9), (J+3.3, H-9), (J+3.3, H), (J-GRIP/2, H+3+GRIP/2), (J-GRIP/2, W1-10-GRIP/2), (J+10.3, W1), (J+10.3, W1+9), (0, W1+9)], 128), cyl(370, 900, (0, 0, R), 'y', n=48)]
    c.append(yl(GRV, 128).translate((0, 0, R)))
    c.append(lathe([(0, -30), (185, -30), (185, -12), (197, 0), (197, 60), (0, 60)], 48).transform(aim((0, yo(R), R), (0, cos(SL), sin(SL)))[:3, :]))      # rim of the bore broken
    for a in (90, 210, 330): c.append(box(120, 3, 3.5, (0, 0, 0)).rotate((0, -a, 0)).translate(((J+62)*cos(a), H, (J+62)*sin(a)))); c.append(box(120, 3, 3.5).rotate((0, -a, 0)).translate(((J+72)*cos(a), W1, (J+72)*sin(a))))      # scribed reference marks across the shrink fit
    for x in (-1, 1): c += [cyl(76, 120, (x*300, LUG, 1700), (.17*x, 0, 1), n=24), cyl(44, 112, (x*150, H-2, -835), 'y', n=16), cyl(70, BUT-H+9, (x*150, H-9, -835), 'y', n=24)]
    return cut(b, c+list(extra))
LUG = H+112; BUT = H+6+cone(math.hypot(150, 835), CI)+4                          # lifting holes in the middle of the thinned tip; seat of the deflection gauge button, spot-faced in the cone
ENG = lambda p: figures(str(NO(p-1)), 110, 2.5).transform(aim((0, yo(760), 760), (0, cos(SL), sin(SL)))[:3, :])          # number of the throw, cut 2.5 deep into the slope of both webs and filled with white. That the webs carry it is assumed
WEBN = lambda p: f'crank_web_counterweighted_{p}' if p in CWM else f'crank_web_{p}'
s.part('crankpin', yl([(185, -H+.2)]+[(r, -y) for r, y in PF[::-1]]+PF+[(185, H-.2)], 128), 'ground', 'running surface of the crankpin, ground over its whole length; the fillets lie in the webs')
s.part('web_lifting_plug', union(cyl(74.5, 62, (0, 0, -62), c=3), cyl(74, 6, (0, 0, -.5), c=2))-M.extrude(hexagon(36), 40).translate((0, 0, -20)), 'steel', 'closes the tapped hole for the lifting eye. A')
s.part('deflection_gauge_button', lathe([(0, -20), (21, -20), (21, 2), (17, 5), (5, 5), (0, 0)], 20), 'brass', 'centre for the crank web deflection gauge')
s.part('shrink_fit_witness_line', box(150, .5, 5), 'paint_white', 'painted line over the scribed reference mark: a slipped journal breaks it')
s.part('journal_end_cover', union(yl([(0, 0), (150, 0), (150, 14), (146, 18), (0, 18)], 40), yl([(0, 17), (40, 17), (40, 30), (36, 34), (0, 34)], 20))-union(drill(8, 125, 18, -1, 40, 22.5, 10)), 'steel', 'closes the journal bore, 120 wide; sunk in the end of the journal. A')
# Counterweights: the maker's installation manual (RTA96C, D1.2.1, p. D-2) says standard ones are "fitted to the ends of the crankshaft" and reduce the first-order moments. With 14 alike throws at these angles 53 / 21 kN and 173 / 69 kN m are left
# (upright / sideways; table 5.1 of the maker: 15 / 15 and 44 / 46). The lightest set near the ends that brings this to 16 / 16 and 52 / 52 is computed: 53, 61, 213 and 48 kg at crank radius on positions 2, 3, 12 and 13, opposite the pin.
# Each is a pair of segments that fill part of the cone behind the journal, bolted on from the outside. The angles themselves are fitted to the same table: this shows that small weights are enough, not where the maker has them
rad = lambda a, r, y: ((r*cos(a), y, r*sin(a)), (cos(a), 0, sin(a)))
CWM = {2: 53, 3: 61, 12: 213, 13: 48}                       # position: kg at crank radius; the segment lies between these radii
def cw(kg):
    CR0, CR1 = (700, 948) if kg > 150 else (742, 905)
    c = lambda r: W1-6-cone(r, CO)+.3; ring = lambda a: yl([(CR0, c(CR0)), (CR1, c(CR1)), (CR1, W1-13), (CR1-5, W1-8), (CR0+3, W1-8), (CR0, W1-11)], 128) ^ stand(M.extrude(poly([(0, 0)]+[(1300*sin(q), -1300*cos(q)) for q in np.linspace(-a, a, 9)]), 900), 0, 900)
    def pull(b): q = b.to_mesh(); v = np.asarray(q.vert_properties, float)[:, :3]; f = np.asarray(q.tri_verts); a, d, e = (v[f[:, k]] for k in range(3)); w = np.einsum('ij,ij->i', a, np.cross(d, e))/6; return -(w*(a+d+e)[:, 2]).sum()/4*7.85e-6
    at = lambda a: [(q, 850) for q in ((-.6*a, .6*a) if a < 30 else (-.8*a, -.28*a, .28*a, .8*a))]
    def make(a): return cut(ring(a), [cyl(33, 300, (r*sin(q), H, -r*cos(q)), 'y', n=14) for q, r in at(a)]+[cyl(50, 60, (r*sin(q), W1-42, -r*cos(q)), 'y', n=20) for q, r in at(a)])
    lo, hi = 5., 72.
    for _ in range(16): m = (lo+hi)/2; lo, hi = (m, hi) if pull(make(m)) < kg*R/2 else (lo, m)
    assert abs(pull(make(lo))-kg*R/2) < .02*kg*R, (kg, pull(make(lo))*2/R)
    return make(lo), at(lo)
CWP = {}
for p_ in range(1, N+1):
    if p_ not in CWM: s.part(WEBN(p_), web([ENG(p_)]), 'forged', 'web of a throw, forged in one with its pin; tip, faces and pads machined, the long sides left as forged')
for p_, kg in CWM.items():
    b_, CWP[p_] = cw(kg); s.part(f'counterweight_{p_}', b_, 'steel', f'{b_.volume()*7.85e-6:.0f} kg; one of a pair, together worth {kg} kg at crank radius. Computed, seat assumed')
    s.part(f'crank_web_counterweighted_{p_}', web([cyl(27, 75, (r*sin(q), W1-42-78, -r*cos(q)), 'y', n=12) for q, r in CWP[p_]]+[ENG(p_)]), 'forged')
s.part('counterweight_screw', capscrew(30, 74), 'black_bolt')
def throw(i):
    with s.frame(at=(0, CYL[i], 0), rot=(0, TURN*DEG[i], 0), cyl=i+1):
        s.put('crankpin', at=(0, 0, R)); w = WEBN(i+1)
        for q in (0, 180):
            with s.frame(rot=(0, 0, q)):
                s.put(w)
                for x in (-1, 1): s.put('web_lifting_plug', at=(x*(300+.17*68), LUG, 1769-3), to=(.17*x, 0, 1)); s.put('deflection_gauge_button', at=(x*150, BUT, -835), to=(0, -1, 0))
                for a in (90, 210, 330): s.put('shrink_fit_witness_line', at=(J*cos(a), H-.35, J*sin(a)), rot=(0, -a, 0))
                k = int(np.argmin([abs(y-CYL[i]-(840 if q == 0 else -840)) for y in PLANES])); j = None if k in (0, 7, 8, 15) else k-1 if k < 8 else k-2          # the cover's holes go with the journal, not with the throw
                V = mat(rot=(0, TURN*((0 if j is None else DEG[j])-DEG[i])*(1 if q == 0 else -1), 0)); s.put('journal_end_cover', T=V@mat((0, H+3.8+CE, 0), (0, 0, 180))); s.bolted(16, [V@m for m in yring(8, 125, H+3.8+CE-18, -1, 22.5)], 40, 'black_bolt')
                write(str(NO(i)), aim((0, yo(760), 760), (0, cos(SL), sin(SL)))@mat((0, 0, -2.4)), 110, 'paint_white')
                if i+1 in CWM:
                    s.put(f'counterweight_{i+1}'); [s.put('counterweight_screw', at=(r*sin(a), W1-41.8, -r*cos(a)), to=(0, 1, 0)) for a, r in CWP[i+1]]
# ================================================================ journals. Local frame: Y=0 on the plane of the main bearing. L = distance from the plane to the inner face of a web
CE = 46                                                         # the cover of the journal bore is sunk this deep: the rod passes 6 beside the web
sunk = lambda e, d: [(60, e+d*CE), (152, e+d*CE), (152, e+d*3), (155, e), (J-12, e)]      # end face of a journal, e its position, d the way inwards
E = 840-H-4; g_ = 840-W1                                       # 646 and 220: web outer face 220 from the plane
gro = lambda d: [(J, d*(g_+44)), (J-8, d*(g_+36))]+[(J+12-20*sin(a), d*(g_+10-20*cos(a))) for a in (90, 75, 60, 45, 36.87)]          # relief groove under the edge of the shrink fit, 8 deep, radius 20: it starts 6 before the web, so the journal is round under the whole shell (425 printed, 440 between the webs). A
s.part('main_journal', yl(sunk(-E, 1)+[(J, -E+12)]+gro(-1)+gro(1)[::-1]+[(J, E-12)]+sunk(E, -1)[::-1], 128)-union(drill(8, 125, 14, -E+CE-1, -E+CE+40, 22.5, 8)+drill(8, 125, 14, E-CE-40, E-CE+1, 22.5, 8)), 'ground', 'journal shrunk into the webs on both sides (interference about 1/560 of the diameter)')
# ---------------- the shaft is divided in the gear bay: published masses put the joint there
FY = 11375; F_R, F_T, F_PCR, F_N, F_D = 830, 140, 665, 16, 106     # coupling flange: radius, thickness, bolt circle, bolts, fitted diameter. A
s.part('journal_with_coupling_flange', cut(yl(sunk(-E, 1)+[(J, -E+12)]+gro(-1)+[(J, 270)]+arc(J+40, 455-F_T-40, 40, 180, 90, 5)+[(F_R-4, 455-F_T), (F_R, 455-F_T+4), (F_R, 450.8), (F_R-4, 454.8), (150, 454.8), (150, 446), (60, 446)], 128), drill(F_N, F_PCR, F_D+.02, 200, 500, 180/F_N, 96)+drill(24, 795, 30.1, 455-F_T-1, 455-F_T+70, 7.5, 24)+drill(8, 125, 14, -E+CE-1, -E+CE+40, 22.5, 8)), 'ground', 'end journal of each half shaft with its forged flange')
s.part('coupling_bolt', cut(union(cyl(F_D, 280, (0, 0, -140), c=2, n=96), thread(100, 102).translate((0, 0, 139)), thread(100, 102).translate((0, 0, -241))), [cyl(13, 200, (-100*cos(q*30), -100*sin(q*30), q*215.3), (cos(q*30), sin(q*30), 0), n=12) for q in (1, -1)]), 'steel', 'fitted bolt')
s.part('coupling_nut', cut(M.extrude(hexagon(150), 60)+lathe([(46.75, 0), (72, 0), (72, 82), (68, 86), (46.75, 86)], 28)-cyl(93.5, 200, (0, 0, -5), n=28), [box(14, 200, 30, (0, 0, 80)).rotate((0, 0, a)) for a in (0, 60, 120)]), 'black_bolt', 'castle nut, 86 high')
s.part('coupling_split_pin', cyl(12, 156, (-78, 0, 0), 'x', n=10)+cyl(20, 6, (-84, 0, 0), 'x', n=12), 'steel')
s.part('coupling_spigot', yl([(0, -8), (149, -8), (149, 8), (0, 8)], 40), 'steel', 'centres the two halves. A')
def shaft_middle():
    s.put('journal_with_coupling_flange', at=(0, PLANES[7], 0)); s.put('journal_with_coupling_flange', at=(0, PLANES[8], 0), rot=(0, 0, 180)); s.put('coupling_spigot', at=(0, FY, 0))
    for T in yring(F_N, F_PCR, FY, 1, 180/F_N):
        s.put('coupling_bolt', T=T)
        for q in (0, 180): s.put('coupling_nut', T=T@mat(rot=(q, 0, 0))@mat((0, 0, 140.3))); s.put('coupling_split_pin', T=T@mat(rot=(q, 0, 0))@mat((0, 0, 140.3+75), (0, 0, 30)))
# ================================================================ free end (Y negative): axial detuner, then the steel-spring torsional damper in its casing
DN = 24                                                          # bolts of the detuner
def free_end():
    Yr, Yc, Yf = -1062, -1255, -1320                             # rear face, cover joint, front face of the detuner housing
    P = sunk(-194, -1)+[(J, -206)]+[(r, -840+y) for r, y in gro(1)]+[(J, -1140), (J+14, -1150), (672, -1150), (690, -1156)]
    for y in (-1164, -1184, -1204): P += [(690, y), (676, y), (676, y-9), (690, y-9)]
    P += [(690, -1219), (672, -1225), (J+14, -1225), (J, -1235), (J, -1440), (J-5, -1445), (200, -1445), (200, -1572), (197, -1575), (60, -1575)]          # the spigot centres the damper. The maker prints 12.95 m for this half of the shaft (part 2, p. 18-3): from the joint at 11375 that ends at -1575; its diameter is A
    s.part('free_end_shaft', cut(yl(P[::-1], 128), drill(16, 370, 61, -1450, -1300, 11.25, 16)+drill(8, 125, 14, -194-CE-40, -194-CE+1, 22.5, 8)+[cyl(34, 470, (55*x, -840, 0), (x, 0, 0), n=16) for x in (-1, 1)]+[cyl(50, 20, (484*x, -840, 0), (x, 0, 0), n=16) for x in (-1, 1)]), 'ground', 'journal 1 with the detuner piston forged on; the damper is bolted to its end. Two radial holes take oil from the groove of bearing 1 through the bore to the damper. A'); s.put('free_end_shaft')
    # ---- axial detuner: oil on both sides of a disc on the shaft, pushed through a throttle
    top = box(3000, 3000, 1500, (0, -1200, 750.4)); low = box(3000, 3000, 1500, (0, -1200, -750.4)); fr = [(x, y) for x in (-1, 1) for y in (-1136, -1230)]
    body = cut(yl([(503, Yr), (930, Yr), (930, Yr-32), (870, Yr-40), (870, Yc+40), (930, Yc+32), (930, Yc), (700, Yc), (700, -1121), (503, -1121), (503, -1112), (522, -1112), (522, -1094), (503, -1094), (503, -1088), (522, -1088), (522, -1070), (503, -1070)], 128), drill(DN, 900, 31, Yc-2, Yc+34, 180/DN, 12)+drill(DN, 900, 56, Yc+32, Yc+92, 180/DN, 24))
    lug = lambda z: [box(118, Yr-Yc, 62, (x*919, (Yr+Yc)/2, z), 3) for x in (-1, 1)]; wed = lambda a: xz([(r*cos(q), r*sin(q)) for r, q in ((866, a-1.3), (928, a-1.3), (928, a+1.3), (866, a+1.3))], Yc+20, Yr-20)
    boss = [cyl(47, 228, (716.6*x, y, 478), (x, 0, .667), n=20)+cyl(92, 16, tuple(np.array([716.6*x, y, 478])+np.array([x, 0, .667])/math.hypot(1, .667)*212), (x, 0, .667), n=32) for x, y in fr]; ph = [cyl(28, 500, (600*x, y, 400.2), (x, 0, .667), n=14) for x, y in fr]; lh = [cyl(31, 200, (x*945, y, -100), n=12) for x in (-1, 1) for y in (-1098, -1217)]
    foot = cut(union([bx((x*880-150, Yc, -720), (x*880+150, Yr, -200)) for x in (-1, 1)]), [cyl(1730, 400, (0, -1400, 0), 'y', n=96)]+[bx((x*880-128, Yc-1, -678), (x*880+128, Yr-40, -230)) for x in (-1, 1)])
    s.part('detuner_housing_upper', cut(union([body]+lug(31)+[wed(a) for a in (18, 60, 90, 120, 162)]+boss) ^ top, lh+ph+[cyl(62, 90, (x*945, y, 62.2), n=24) for x in (-1, 1) for y in (-1098, -1217)]), 'cast_paint'); s.put('detuner_housing_upper')
    s.part('detuner_housing_lower', cut(union([body]+lug(-31)+[wed(-a) for a in (60, 90, 120)]+[foot]) ^ low, lh+drill(DN, 900, 56, Yc+32, Yc+92, 180/DN, 24)+[cyl(62, 90, (x*945, y, -152.2), n=24) for x in (-1, 1) for y in (-1098, -1217)]+[cyl(36.1, 100, (x*880+e, y, -760), n=20) for x in (-1, 1) for e in (-100, 100) for y in (-1105, -1210)]), 'cast_paint'); s.put('detuner_housing_lower')
    cov = cut(yl([(503, Yc-.5), (1048, Yc-.5), (1048, Yf), (650, Yf), (640, Yf-14), (640, Yf-60), (632, Yf-68), (503, Yf-68), (503, Yf-60), (522, Yf-60), (522, Yf-42), (503, Yf-42), (503, Yf-32), (522, Yf-32), (522, Yf-14), (503, Yf-14)], 128), drill(DN, 900, 31, Yf-2, Yc+2, 180/DN, 12)+drill(32, 1030, 22, Yf-2, Yc+2, 5.625, 10))
    s.part('detuner_cover_half', cov ^ top, 'cast_paint'); s.put('detuner_cover_half'); s.put('detuner_cover_half', rot=(0, 180, 0)); nt = s.kind('nut_m30', lambda: nut(30), 'black_bolt')
    s.bolted(30, yring(DN, 900, Yf, -1, 180/DN), 122, 'black_bolt'); s.many(nt, yring(DN, 900, Yc+32, 1, 180/DN)); s.bolted(30, [mat((x*945, y, 62.4)) for x in (-1, 1) for y in (-1098, -1217)], 152, 'black_bolt'); s.many(nt, [mat((x*945, y, -62.4), (180, 0, 0)) for x in (-1, 1) for y in (-1098, -1217)])
    s.part('detuner_piston_ring', cut(yl([(677.5, 0), (699.4, 0), (699.4, 7.6), (677.5, 7.6)], 128), box(40, 40, 5, (689, 0, 0)).rotate((0, 35, 0))), 'bronze', 'seals the disc in its cylinder'); s.part('shaft_seal_ring', yl([(J+.4, 0), (521, 0), (521, 6), (516, 6), (516, 9.5), (521, 9.5), (521, 16.5), (J+.4, 16.5)], 96), 'bronze', 'oil scraper round the shaft')
    s.part('seal_garter_spring', M.revolve(CS.circle(1.6, 8).translate((518.4, 0)), 96).transform(YA[:3, :]), 'stainless')
    for y, a in ((-1164, 0), (-1184, 120), (-1204, 240)): s.put('detuner_piston_ring', at=(0, y-8.3, 0), rot=(0, a, 0))
    for y in (-1111, -1087, Yf-59.2, Yf-31.2): s.put('shaft_seal_ring', at=(0, y, 0)); s.put('seal_garter_spring', at=(0, y+7.7, 0))
    s.part('detuner_bracket', cut(union(bx((-170, Yr+4, -1330), (170, -1015.5, -600), 2), bx((-170, Yc+2, -765), (170, Yr+4, -720.5), 2), *[yz([(-1057, -764), (Yc+6, -764), (Yc+6, -800), (-1057, -1280)], x-11, x+11) for x in (-150, 0, 150)]), [cyl(38, 100, (e, y, -800), n=14) for e in (-100, 100) for y in (-1105, -1210)]+[cyl(38, 100, (e, -1080, z), 'y', n=14) for e in (-75, 75) for z in (-880, -1070, -1250)]), 'paint_grey', 'carries the detuner on the end girder of the bedplate')
    for x in (-1, 1):
        s.put('detuner_bracket', at=(x*880, 0, 0)); s.bolted(36, [mat((x*880+e, y, -765.5), (180, 0, 0)) for e in (-100, 100) for y in (-1105, -1210)], 84, 'black_bolt'); s.bolted(36, [aim((x*880+e, Yr+4, z), (0, -1, 0)) for e in (-75, 75) for z in (-880, -1070, -1250)], 84, 'black_bolt'); [s.port('tapped_m36', (x*880+e, -1015, z), (0, -1, 0), 'bedplate', 36, 'M36, 44 deep in the first girder: bracket of the detuner') for e in (-75, 75) for z in (-880, -1070, -1250)]
    # ---- throttle between the two chambers, with the pipes and gauges that show pressure and movement
    u = lambda x: np.array([x, 0, .667])/np.linalg.norm([1, .667]); tf = dict(od=92, pcd=66, n=4, d=10, t=12)
    for x, k in ((-1, 'fuel'), (1, 'exhaust')):
        a0 = np.array([716.6*x, 0, 478])+u(x)*228
        for y, q, y2 in ((-1136, 'rear', -1140), (-1230, 'front', -1262)):
            p = a0+[0, y, 0]; e = p+u(x)*70; on_face(f'detuner_{q}_chamber_pipe_{k}', [p+u(x)*1.6, e, [x*1130, y2, e[2]+100], [x*1130, y2, 847.5]], 38, 'steel', 60, tf, 14)
            if x < 0:          # tapping 8 for the alarm sensor of this chamber (PT2721A in front, PT2722A at the back)
                n_ = f'detuner_{q}_chamber_pipe_{k}'; v_ = s.P.pop(n_); d_ = (0, -1, 0) if q == 'front' else (-1, 0, 0); s.part(n_, cut(solid(*v_[:2]), [cyl(8, 30, (x*1130, y2, 808), d_, n=12)]), 'steel'); s.port('PT2721A' if q == 'front' else 'PT2722A', np.array((x*1130, y2, 808))+19*np.array(d_), d_, 'wiring', 8, 'tapping for the alarm sensor, through one wall of the pipe')
        X = x*1130; s.part(f'throttle_block_{k}', cut(union(box(112, 256, 120, (X, -1200, 921), 6), *[cyl(62, 14, (X, y, 848), n=16) for y in (-1140, -1262)], bx((X-90, -1090, 871), (X+90, -1072, 971), 3)), [cyl(17, 60, (X+a, -1100, z), 'y', n=10) for a in (-74, 74) for z in (890, 952)]+[cyl(31, 74, (X, y, 847), n=20) for y in (-1140, -1262)]+[cyl(14, 122, (X, -1262, 921), 'y', n=14), cyl(16, 62, (X, -1200, 860), n=14)]), 'steel', 'bored: up from both chambers, a narrow bore across between them, make-up oil from below'); s.put(f'throttle_block_{k}'); s.bolted(16, [aim((X+a, -1090, z), (0, -1, 0)) for a in (-74, 74) for z in (890, 952)], 45)
        s.put(s.kind('throttle_spindle', lambda: union(cyl(44, 30, c=3), thread(22, 60).translate((0, 0, 28)), M.extrude(hexagon(34), 14).translate((0, 0, 40))), 'stainless'), at=(X, -1200, 981)); s.label((X+x*56, -1200, 921), (x, 0, 0), 120, 60, 90 if x > 0 else -90)
        for y in (-1140, -1262): s.gauge((X, y, 1053.3), (0, -1, 0), 90)
        s.put(s.kind('throttle_oil_union', lambda: M.extrude(hexagon(36), 18)+cyl(22, 90, n=16)-cyl(16, 120, (0, 0, -5), n=12), 'brass'), at=(X, -1200, 860.6), to=(0, 0, -1)); s.port(f'detuner_oil_in_{k}', (X, -1200, 770.6), (0, 0, -1), 'pipes', 22, 'make-up oil for the axial detuner, plain pipe end 22')
        s.put(s.kind('throttle_wall_plate', lambda: cut(union(box(184, 20, 220, (0, 3, 0), 3), *[cyl(36, 52.4, (a, 12, z), 'y', n=24) for a in (-60, 60) for z in (-90, 90)]), [cyl(18, 100, (a, -20, z), 'y', n=14) for a in (-60, 60) for z in (-90, 90)]), 'steel'), at=(X, -1064.6, 921)); s.bolted(16, [aim((X+a, -1071.6, 921+z), (0, -1, 0)) for a in (-60, 60) for z in (-90, 90)], 94); [s.port('tapped_m16', (X+a, -1000, 921+z), (0, -1, 0), 'frame', 16, 'M16, 24 deep in the leg of the first column: plate of the throttle block') for a in (-60, 60) for z in (-90, 90)]
    damper()
# ---------------- torsional damper with steel springs, filled with oil from the shaft bore. Which make she has is not published: A
YD0, YD1 = -1485, -1715; NP = 12                                  # spring room between the two side plates; spring packs
def damper():
    s.part('damper_inner_star', cut(yl([(200.2, -1445.3), (430, -1445.3), (430, YD0-.5), (560, YD0-.5), (560, YD1+.5), (430, YD1+.5), (430, -1755), (425, -1760), (250, -1760), (250, -1725), (110, -1725), (110, -1576), (200.2, -1576)], 128), drill(16, 370, 61, -1800, -1400, 11.25, 16)+[box(260, 400, 84, (630, -1600, 0)).rotate((0, -360*i/NP, 0)) for i in range(NP)]+[cyl(30, 500, (90*cos(a), -1600, 90*sin(a)), (cos(a), 0, sin(a)), n=12) for a in (15+30*i for i in range(NP))]), 'steel', 'bolted to the end of the crankshaft'); s.put('damper_inner_star')
    s.part('damper_hub_bolt', union(cyl(60, 440, (0, 0, -440), c=2), cyl(118, 10), M.extrude(hexagon(92), 42).translate((0, 0, 9))), 'black_bolt'); s.many('damper_hub_bolt', yring(16, 370, -1760, -1, 11.25))
    for q, y0, y1 in (('rear', YD0+.4, YD0-.1+36), ('front', YD1-36, YD1-.4)):
        y0, y1 = min(y0, y1), max(y0, y1); s.part(f'damper_side_plate_{q}', cut(yl([(436, y0), (940, y0), (940, y1), (436, y1)], 128), drill(24, 845, 37, y0-2, y1+2, 7.5, 12)+drill(24, 915, 25, y0-2, y1+2, 0, 12)), 'turned'); s.put(f'damper_side_plate_{q}')
    s.part('damper_clamping_ring', cut(yl([(880, YD1+.4), (940, YD1+.4), (940, YD0-.4), (880, YD0-.4)], 128), drill(24, 915, 25, YD1-2, YD0+2, 0, 12)), 'steel', 'shrunk over the spring packs; inertia ring of the damper'); s.put('damper_clamping_ring')
    a_ = 360/NP; w = 41.5
    do = a_/2-math.degrees(math.asin(w/879.6)); inn = [(655*cos(a_/2)+w*sin(a_/2), k*(655*sin(a_/2)-w*cos(a_/2))) for k in (1, -1)]
    wedge = lambda: xz(poly(arc(0, 0, 879.6, -do, do, 10)+inn), YD1+.5, YD0-.5)
    s.part('damper_intermediate_piece', cut(wedge(), [cyl(37, 600, (845*cos(b), -1900, 845*sin(b)), 'y', n=12) for b in (-7.5, 7.5)]+[cyl(80, 600, (740, -1900, 0), 'y', n=20)]), 'steel', 'holds the spring packs apart')
    for k, (r0, t) in enumerate(((523, 11), (560, 10), (612, 9.4), (664, 9.4))): s.part(f'damper_spring_leaf_{k+1}', box(878-r0, YD0-YD1-2, t, ((878+r0)/2, (YD0+YD1)/2, 0), 1), 'turned', 'steel leaf')
    for i in range(NP):
        with s.frame(rot=(0, -a_*i, 0)):
            z = .4
            for k, t in enumerate((11, 10, 9.4, 9.4)):
                for q in (0, 180): s.put(f'damper_spring_leaf_{k+1}', at=(0, 0, (z+t/2)*(1 if q == 0 else -1)))
                z += t+.4
            s.put('damper_intermediate_piece', rot=(0, -a_/2, 0))
    s.bolted(36, yring(24, 845, YD1-36, -1, 7.5), YD0-YD1+72+36, 'black_bolt'); s.many(s.kind('nut_m36', lambda: nut(36), 'black_bolt'), yring(24, 845, YD0+36, 1, 7.5)); s.bolted(24, yring(24, 915, YD1-36, -1, 0), 40, 'black_bolt')
    casing()
def ring_holes(n, r, d, a0=None): return [cyl(d, 80, (r*cos(a), r*sin(a), -40), n=10) for a in ((180/n if a0 is None else a0)+360*i/n for i in range(n))]
def eye(d): return union(cyl(2*d, .5*d, c=1), cyl(d, 2.2*d, (0, 0, -2.2*d+.1), n=12), M.revolve(CS.circle(.42*d, 10).translate((1.25*d, 0)), 28).rotate((90, 0, 0)).translate((0, 0, 1.95*d)))
def casing():
    """the still casing of the free end, 4 m across: outline, ribs, manhole and lower cover from the outline drawing; split at Z 400. Upper half on the end wall of `frame`, lower half on the end plate of `bedplate`. Plate thicknesses, bolts and the inside are ours"""
    YF, YB0, YP, YC, RB, RFL_ = FREE_END['y'][1]-14.3, -1200.3, -1880, FREE_END['y'][0], FREE_END['r'], FREE_END['flange_r']; ZS_ = 400; G_ = 'paint_green'          # flange faces, end plate, front of the ribs
    half = lambda z0, z1, y0=-2400, y1=-900: bx((-2100, y0, z0), (2100, y1, z1)); shell = yl([(RB-15, YP-14), (RB, YP-14), (RB, YF), (RB-15, YF)], 192)+yl([(0, YP-14), (RB, YP-14), (RB, YP), (0, YP)], 192)
    cone = yl([(0, YC), (1411, YC), (RB, YP-14.5), (RB, YP-13), (0, YP-13)], 192); cover = [cyl(2*474, 400, (0, -2200, -221), 'y', n=96), cyl(2*252, 400, (0, -2200, 1001), 'y', n=64)]
    ribs = union([bx((q*x-8, YC, -1600), (q*x+8, YP-13.5, 1600)) for x in (558, 1174) for q in (-1, 1)]+[bx((-1174, YC, z-8), (1174, YP-13.5, z+8)) for z in (-794, 588)]+[bx((min(q*558, q*1174), YC, 204), (max(q*558, q*1174), YP-13.5, 220)) for q in (-1, 1)]) ^ cone
    ribs = cut(ribs, cover); xs = (RB**2-ZS_**2)**.5; bar = lambda z0, z1: union([bx((min(q*(xs-4), q*(xs+72)), YP-40, z0), (max(q*(xs-4), q*(xs+72)), YB0-30, z1)) for q in (-1, 1)]+[bx((-xs+30, YP-54, z0), (xs-30, YP-13.5, z1))])
    SB = [(q*(xs+42), y) for q in (-1, 1) for y in np.linspace(YP+30, YB0-80, 6)]+[(x, YP-36) for x in np.linspace(-1700, 1700, 14) if min(abs(abs(x)-558), abs(abs(x)-1174)) > 40]; sbh = [cyl(17.6, 90, (x, y, ZS_-45), n=12) for x, y in SB]
    seat = 480.5          # the upper half stands clear of the bedplate's top forward of its end plate
    up = union((shell+ribs) ^ union(half(ZS_+.4, 2100, -2400, YB0+3), half(seat, 2100, YB0, 0)), bar(ZS_+.4, ZS_+20.4), yl([(RB-20, YF), (RFL_, YF), (RFL_, YF-25), (RB-20, YF-25)], 192) ^ half(seat, 2100), *[bx((min(q*(RB-60), q*(RB-134)), YB0+3, 425), (max(q*(RB-60), q*(RB-134)), -1096, seat+15)) for q in (-1, 1)])
    FA = np.arange(18, 163, 8.); LA = [a for a in np.arange(-190, 11, 8.) if 1960*sin(a) < ZS_-60]
    eyes = [(q*760, y) for q in (-1, 1) for y in (-1250, -1700)]; pad = [cyl(80, 60, rad(math.degrees(math.acos(x/RB)), RB-14, y)[0], rad(math.degrees(math.acos(x/RB)), RB, y)[1], n=28) for x, y in eyes]
    up = cut(union([up]+pad), sbh+[cyl(22, 60, (1960*cos(a), YF-40, 1960*sin(a)), 'y', n=12) for a in FA]+[cyl(370, 60, (0, YP-30, 1001), 'y', n=48)]+[cyl(12.1, 40, (218*cos(a), YP-20, 1001+218*sin(a)), 'y', n=16) for a in np.arange(12)*30+15]+[cyl(25, 90, *rad(math.degrees(math.acos(x/RB)), RB-30, y), n=12) for x, y in eyes])
    lo = union((shell+ribs) ^ half(-2100, ZS_-.4, -2400, YB0), bar(ZS_-20.4, ZS_-.4), yl([(RB-20, YB0), (RFL_, YB0), (RFL_, YB0-22), (RB-20, YB0-22)], 192) ^ half(-2100, ZS_-.4))
    lo = cut(lo, sbh+[cyl(22, 60, (1960*cos(a), YB0-40, 1960*sin(a)), 'y', n=12) for a in LA]+[cyl(2*418, 60, (0, YP-30, -221), 'y', n=96)]+[cyl(14.1, 40, (446*cos(a), YP-20, -221+446*sin(a)), 'y', n=16) for a in np.arange(20)*18+9])
    s.part('free_end_casing_upper', up, G_); s.part('free_end_casing_lower', lo, G_); s.put('free_end_casing_upper'); s.put('free_end_casing_lower')
    s.bolted(20, [aim((1960*cos(a), YF-25.2, 1960*sin(a)), (0, -1, 0)) for a in FA], 44); s.bolted(20, [aim((1960*cos(a), YB0-22.2, 1960*sin(a)), (0, -1, 0)) for a in LA], 44); s.bolted(16, [mat((x, y, ZS_+20.6)) for x, y in SB], 62); s.many(s.kind('nut_m16', lambda: nut(16), 'zinc_bolt'), [mat((x, y, ZS_-20.6), (180, 0, 0)) for x, y in SB])
    s.part('casing_manhole_gasket', tube(486, 372, 3), 'gasket'); s.part('casing_manhole_cover', cut(union(plate(circ(0, 0, 490, 64), 16), sweep([(-90, 0, 14), (-90, 0, 62), (90, 0, 62), (90, 0, 14)], 18, 24)), [cyl(14, 40, (218*cos(a), 218*sin(a), -9), n=10) for a in np.arange(12)*30+15]), G_)
    T = aim((0, YP-14.1, 1001), (0, -1, 0)); s.put('casing_manhole_gasket', T=T); s.put('casing_manhole_cover', T=T@mat((0, 0, 3.2))); s.bolted(12, [T@mat((218*cos(a), 218*sin(a), 19.4)) for a in np.arange(12)*30+15], 32)
    s.part('casing_eye_bolt', eye(24), 'zinc_bolt')
    for x, y in eyes: p, u = rad(math.degrees(math.acos(x/RB)), RB-14, y); s.put('casing_eye_bolt', T=aim(np.array(p)+np.array(u)*60.3, u))
    s.label((860, YP-14.3, 800), (0, -1, 0), 220, 110); sensors(YP)
def sensors(YP):
    """round cover below the axis with the stub of the shaft end, both from the outline drawing; in it a toothed disc that turns with the damper star, two systems of pick-ups: ours"""
    a0 = YP-14.4; RO_, RI_ = 196, 180; YS = -1965
    s.part('sensor_drive_stub', cut(yl([(0, -1725.4), (240, -1725.4), (240, -1752), (70, -1756), (45, -1770), (45, -1905), (35, -1908), (35, -2003), (0, -2003)], 48), drill(8, 200, 21, -1800, -1700, 22.5, 10)), 'turned'); s.put('sensor_drive_stub'); s.bolted(20, yring(8, 200, -1753, -1, 22.5), 26, 'black_bolt')
    A6 = range(0, 360, 60); C = [cyl(16, 60, (446*cos(a), a0-40, -221+446*sin(a)), 'y', n=10) for a in np.arange(20)*18+9]
    disc = xz(circ(0, -221, 936, 128), a0-18, a0)+(xz(circ(0, -221, 846, 128)-circ(0, -221, 800, 128), a0-32, a0-17)-cyl(2*RO_-6, 90, (0, a0-60, 0), 'y', n=64))
    h = union([disc, yl([(RI_, -2204), (RO_, -2204), (RO_, a0-10), (RI_, a0-10)], 96)]+[cyl(60, 24, *rad(a, RO_-10, YS), n=20) for a in A6]); h = cut(h, [cyl(124, 90, (0, a0-60, 0), 'y', n=48)]+[cyl(31, 80, *rad(a, RI_-20, YS), n=14) for a in A6]+drill(8, 188, 8.4, -2206, -2180, 22.5, 8)+C)
    s.part('casing_lower_cover', h, 'cast_paint', 'one casting with the housing of the crank-angle sensors'); s.put('casing_lower_cover'); s.bolted(14, [aim((446*cos(a), a0-18.2, -221+446*sin(a)), (0, -1, 0)) for a in np.arange(20)*18+9], 34)
    s.part('sensor_shaft_seal', yl([(45.4, -1911), (61.6, -1911), (61.6, -1899), (45.4, -1899)], 32), 'rubber'); s.put('sensor_shaft_seal')
    s.part('sensor_toothed_disc', cut(stand(gear(125, 60, 14, bore=70.6), -1972, 14)+yl([(35.3, -1958.5), (58, -1958.5), (58, -1930), (35.3, -1930)], 32), [cyl(24, 40, (88*cos(b), -1990, 88*sin(b)), 'y', n=16) for b in range(0, 360, 45)]), 'turned'); s.put('sensor_toothed_disc'); s.part('sensor_disc_nut', yl([(35.4, -1972.6), (56, -1972.6), (56, -1990), (35.4, -1990)], 48), 'black_bolt'); s.put('sensor_disc_nut')
    s.part('crank_angle_pickup', union(cyl(30, 90, (0, 0, -41), n=16), M.extrude(hexagon(42), 12).translate((0, 0, 42.8)), cyl(26, 40, (0, 0, 49), c=3, n=14)), 'stainless')
    s.part('free_end_stub_lid', cut(yl([(0, -2204.4), (RO_, -2204.4), (RO_, -2210), (111, -2214), (111, -2296), (107, -2300), (0, -2300)], 96), drill(8, 188, 8.4, -2230, -2190, 22.5, 8)+[yl([(0, -2200), (98, -2200), (98, -2290), (0, -2290)], 64)]), 'cast_paint', 'the larger step ends at Y -2210, the smaller at -2300, as drawn'); s.put('free_end_stub_lid'); s.bolted(8, yring(8, 188, -2212, -1, 22.5), 24)
    for i, a in enumerate(A6):
        p, u = rad(a, 167.5, YS); p, u = np.array(p), np.array(u); s.put('crank_angle_pickup', at=p, to=u); e = p+u*89.3; k = 1 if u[0] >= -.01 else -1; n_ = 2 if u[2] > .1 else 1 if u[2] > -.1 else 0; x = k*(380-42+20+22*n_)
        s.cable(f'crank_angle_cable_{i+1}', [e, e+u*45]+[[k*(326+26*n_), YS+14-14*n_, 60*(n_-1)-20*(n_ == 2)], [x, -1937, 110], [x, -1937, 169.5]], 12, tie=0, r=40)
    for k in (-1, 1):
        s.put(s.kind('sensor_junction_box', lambda: union(box(230, 84, 170, (0, 0, 0), 6), box(290, 8, 120, (0, 38, 0)))-union([cyl(11, 40, (q*130, 20, 0), 'y', n=10) for q in (-1, 1)]), 'paint_grey'), at=(k*380, YP-14.4-42, 280)); s.bolted(10, [aim((k*380+q*130, YP-22.6, 280), (0, -1, 0)) for q in (-1, 1)], 20); s.label((k*380, YP-98.8, 300), (0, -1, 0), 120, 60)
        s.put(s.kind('box_cable_gland', lambda: M.extrude(hexagon(30), 12)+cyl(20, 24, (0, 0, 0), c=2, n=12), 'brass'), at=(k*380, YP-98.6, 225), to=(0, -1, 0)); s.port(f'crank_angle_box_{"exhaust" if k > 0 else "fuel"}', (k*380, YP-122.8, 225), (0, -1, 0), 'wiring', 14, 'gland for the cable of the crank-angle sensors, facing forward')
# ================================================================ gear train in the gear bay. Pitch radii and centres from the layout; module 20; 99 and 69 teeth from the outline drawing, 183 on the shaft ours
MOD = 20; ZC, ZI, ZS = (round(2*r/20) for r in (GEARS['wheel_r'], GEARS['idler'][2], GEARS['supply'][2])); C2 = GEARS['idler'][:2]; C3 = GEARS['supply'][:2]; GY0, GY1 = GEARS['y']
# Play of the teeth: 0.38 to 0.61 between the wheel on the shaft and the intermediate wheel, 0.28 to 0.47 between that and the wheel of the supply unit: WinGD X92DF Maintenance Manual, table 3-11 (keys 005, 006), a younger engine with the same train. Set here to the middle of both, by the thickness of the teeth
PLAY = {ZC: .57, ZI: .33, ZS: .33}
def igear(z): return wheel_outline(z, MOD, PLAY[z], .97)
def phase(c0, p0, z0, c1, z1):
    """rotation of wheel 1 that lets its teeth stand in the gaps of wheel 0"""
    th = math.atan2(c1[1]-c0[1], c1[0]-c0[0]); r0, r1 = z0*MOD/2, z1*MOD/2; p = math.pi*MOD; t = ((math.radians(p0)-th)*r0) % p; return math.degrees(th+math.pi-(t+p/2)/r1)
def wheel(z, y0, y1, hub, bore, web, holes, ribs=0, rim=55, extra=()):
    rr = z*MOD/2-1.25*MOD; ri = rr-rim; ym = (y0+y1)/2; b = [xz(igear(z)-circ(0, 0, 2*ri, 128), y0, y1, 0), yl([(bore/2, y0), (hub, y0), (hub, y1), (bore/2, y1)], 64), yl([(hub-8, ym-web/2-22), (hub+22, ym-web/2), (ri-22, ym-web/2), (ri+8, ym-web/2-22), (ri+8, ym+web/2+22), (ri-22, ym+web/2), (hub+22, ym+web/2), (hub-8, ym+web/2+22)], 96)]
    b += [box(ri-hub+8, y1-y0-70, 24, ((ri+hub)/2, ym, 0)).rotate((0, -a, 0)) for a in ribs]+list(extra)
    return cut(union(b), [cyl(d, 900, (r*cos(a), y0-99, r*sin(a)), 'y') for a, r, d in holes])
def turned(c, a): return s.frame(at=(c[0], 0, c[1]), rot=(0, -a, 0))
def gear_train():
    p1 = 15.0; p2 = phase((0, 0), p1, ZC, C2, ZI); p3 = phase(C2, p2, ZI, C3, ZS); m = FY
    # ---- the wheel on the crankshaft: two halves clamped round the coupling flanges
    jb = [box(150, 330, dz, (0, m, sg*z)) for sg in (1, -1) for z, dz in ((1640, 128), (1005, 170))]; hol = [(36*i, 1310, 340) for i in range(10)]; jp = [(sg*z, y) for sg in (1, -1) for z in (1640, 1010) for y in (m-105, m+105)]
    w = wheel(ZC, GY0, GY1, 940, 1662.6, 90, hol, [18+36*i for i in range(10) if i not in (2, 7)], 55, jb); w = cut(w, [cyl(57.5, 400, (-200, y, z), 'x', n=20) for z, y in jp]+[cyl(50.4, 400, (-200, m, z), 'x', n=20) for z in (1640, 1010, -1640, -1010)]+drill(24, 900, 24.1, m-201, m+201, 7.5, 24))
    w = w-yl([(800, m-140.5), (800, GY0-9), (941, GY0-9), (941, m-140.5)], 128)-yl([(800, m+140.5), (941, m+140.5), (941, GY1+9), (800, GY1+9)], 128)
    s.part('crank_gear_wheel_half', w ^ box(2000, 900, 4000, (1000.3, m, 0)), 'turned', 'split so that it can be changed without parting the shaft'); s.part('crank_gear_wheel_half_b', (w ^ box(2000, 900, 4000, (-1000.3, m, 0))).rotate((0, 180, 0)), 'turned', 'other half: with 183 teeth the two are not alike')
    s.part('gear_wheel_clamp_ring_half', cut(yl([(752, 140.6), (938, 140.6), (938, 174), (936, 176), (754, 176), (752, 174)], 128), drill(24, 795, 32, 130, 190, 7.5, 12)+drill(24, 900, 26, 130, 190, 7.5, 12)) ^ box(2000, 900, 4000, (1000.3, 0, 0)), 'steel'); s.part('wheel_joint_dowel', cyl(50, 148, (0, 0, -74), c=3), 'ground')
    with turned((0, 0), p1):
        for q in (0, 180):
            s.put('crank_gear_wheel_half'+('_b' if q else ''), at=(0, 0, 0), rot=(0, q, 0))
            s.put('gear_wheel_clamp_ring_half', at=(0, m, 0), rot=(0, q, 0)); s.put('gear_wheel_clamp_ring_half', at=(0, m, 0), rot=(0, 180-q, 180))
        s.bolted(56, [aim((75, y, z), (1, 0, 0)) for z, y in jp], 210, 'black_bolt'); s.many(s.kind('nut_m56', lambda: nut(56), 'black_bolt'), [aim((-75, y, z), (-1, 0, 0)) for z, y in jp]); s.many('wheel_joint_dowel', [aim((0, m, z), (1, 0, 0)) for z in (1640, 1010, -1640, -1010)])
    for d in (1, -1): s.many(s.kind('clamp_screw_m30', lambda: capscrew(30, 90), 'black_bolt'), yring(24, 795, m+d*176, d, 7.5)); s.many(s.kind('clamp_screw_m24', lambda: capscrew(24, 80), 'black_bolt'), yring(24, 900, m+d*176, d, 7.5))
    # ---- the intermediate wheel runs on a still axle between two carrier plates bolted to the A-frames
    A0, A1 = GY0+10, GY1-10; s.part('intermediate_gear_wheel', wheel(ZI, A0, A1, 260, 349, 70, [(45*i, 570, 210) for i in range(8)], [22.5+45*i for i in range(8)]), 'turned')
    with turned(C2, p2): s.put('intermediate_gear_wheel')
    s.part('axle_bush', yl([(150.117, A0), (174.2, A0), (174.2, A1), (150.117, A1)], 48), 'white_metal'); s.part('axle_thrust_washer', yl([(151, 0), (245, 0), (245, 18.6), (151, 18.6)], 48), 'bronze')
    s.part('intermediate_axle', cut(yl([(0, GY0-41.4), (150, GY0-41.4), (150, GY1+41.4), (0, GY1+41.4)], 48), [cyl(24, 500, (0, GY0-60, 0), 'y', n=12), cyl(16, 160, (0, m, 0), (0, 0, 1), n=10)]+[cyl(18, 50, (90*cos(a), y, 90*sin(a)), 'y', n=10) for a in range(0, 360, 90) for y in (GY0-50, GY1)]), 'ground')
    BP = [(-960, 2290), (-960, 2840), (-1180, 2900), (-1430, 2860), (-1480, 2250), (-1310, 2080)]; o = CS.batch_hull([CS.circle(70, 24).translate(p) for p in BP]+[CS.circle(60, 24).translate((-1500, 2990)), CS.circle(250, 64).translate(C2)])-circ(*C2, 301, 48)
    for x, z in BP: o = o-circ(x, z, 50)
    s.part('intermediate_axle_carrier', xz(o, 0, 32, 3), 'steel', 'bolted through distance sleeves to the double column'); s.part('carrier_distance_sleeve', tube(92, 50, 53.2, c=2), 'steel'); s.part('axle_end_plate', cut(plate(circ(0, 0, 330, 48), 16, 2), [cyl(19, 40, (90*cos(a), 90*sin(a), -9), n=10) for a in range(0, 360, 90)]+[cyl(27, 40, (0, 0, -9), n=12)]), 'steel')
    with s.frame(at=(C2[0], 0, C2[1])):
        s.put('axle_bush'); s.put('axle_thrust_washer', at=(0, A0-19, 0)); s.put('axle_thrust_washer', at=(0, A1+.4, 0)); s.put('intermediate_axle')
        for d, y in ((-1, GY0-41.8), (1, GY1+41.8)): s.put('axle_end_plate', at=(0, y, 0), to=(0, d, 0)); s.bolted(18, [aim((90*cos(a), y+d*16, 90*sin(a)), (0, d, 0)) for a in range(0, 360, 90)], 45, 'black_bolt')
    s.put('intermediate_axle_carrier', at=(0, GY0-41, 0)); s.put('intermediate_axle_carrier', at=(0, GY1+9, 0))
    for x, z in BP:
        for d, y in ((1, GY0-9), (-1, GY1+9)): s.put('carrier_distance_sleeve', at=(x, y-d*85.4, z), to=(0, d, 0)); s.bolted(48, [aim((x, y, z), (0, d, 0))], 108, 'black_bolt')
    # ---- wheel of the supply unit
    s.part('supply_gear_wheel', wheel(ZS, GY0+10, GY1-10, 190, 221, 60, [(60*i, 415, 210) for i in range(6)], [30+60*i for i in range(6)], 48)-box(60, 900, 30, (0, m, 118)), 'turned'); s.part('supply_wheel_key', box(55.5, 340, 38, (0, m, 113), 2), 'steel')
    s.part('supply_wheel_shaft', cut(yl([(0, m-261.5), (92, m-261.5), (95, m-258.5), (95, GY0+2), (110, GY0+6), (110, GY1-6), (95, GY1-2), (95, m+258.5), (92, m+261.5), (0, m+261.5)], 48), [box(56, 341, 60, (0, m, 124))]+drill(6, 76, 16.6, m-270, m-215, -p3, 10)+drill(6, 76, 16.6, m+215, m+270, -p3, 10)+[cyl(22, 540, (0, m-270, 0), 'y', n=12)]), 'ground', 'runs in the two bushes of the supply unit (bore 190.4), bolted to the pump camshafts at both ends')
    with turned(C3, p3): s.put('supply_gear_wheel'); s.put('supply_wheel_key'); s.put('supply_wheel_shaft')
    for q in (-1, 1): s.port(f'supply_wheel_shaft_{"free" if q < 0 else "drive"}', (C3[0], m+q*261.5, C3[1]), (0, q, 0), 'fuel', 190, 'journal 190 in the bush; end face with 6 tapped M16 on a radius of 76, first hole on +X')
    sprays()
def sprays():
    """oil jets to the two meshes, from pipes held by the carrier plates"""
    s.part('oil_spray_nozzle', union(cyl(14, 40, c=2, n=12), M.extrude(hexagon(24), 14).translate((0, 0, 4)), lathe([(0, 38), (9, 38), (4, 52), (0, 52)], 12))-cyl(8, 41, (0, 0, -1), n=12)-cyl(5, 14, (0, 0, 39), n=12), 'brass')
    H_ = {}; n1 = np.array([C2[0], 0, C2[1]]); n1 = n1/np.linalg.norm(n1); P1 = n1*ZC*MOD/2; t1 = np.array([-n1[2], 0, n1[0]]); n2 = np.array([C3[0]-C2[0], 0, C3[1]-C2[1]]); n2 = n2/np.linalg.norm(n2); P2 = np.array([C2[0], 0, C2[1]])+n2*ZI*MOD/2; t2 = np.array([n2[2], 0, -n2[0]])
    for k, P, h, a, sh in (('lower', P1, P1+t1*(500 if t1[2] < 0 else -500), (-1405, 2146), 0), ('upper', P2, P2+t2*(330 if t2[0] > 0 else -330), (-1490, 2950), 0)):
        s.put(s.part(f'gear_spray_pipe_{k}', cut(sweep([(h[0], GY0-8, h[2]), (h[0], GY1+8, h[2])], 48, 0, 36), [cyl(14.4, 60, (h[0], FY+q, h[2]), P-h, n=12) for q in (-150, -50, 50, 150)]), 'steel')); u = (P-h)/np.linalg.norm(P-h)
        for q in (-150, -50, 50, 150): s.put('oil_spray_nozzle', at=h+[0, FY+q, 0]+u*20.2, to=P-h)
        v = np.array([a[0]-h[0], a[1]-h[2]]); L = np.linalg.norm(v); v /= L; w = np.array([-v[1], v[0]])*30; c = [h[0], h[2]]
        s.part(f'spray_pipe_stay_{k}', xz(poly([tuple(c-v*34-w), tuple(c+v*(L-sh)-w), tuple(c+v*(L-sh)+w), tuple(c-v*34+w)], [circ(h[0], h[2], 48.6)]), 0, 8, 1), 'steel')
        for y in (GY0-8.7, GY1+.7): s.put(f'spray_pipe_stay_{k}', at=(0, y, 0))
        for d, y in ((-1, GY0-41), (1, GY1+41)): W_ = [aim((a[0]-v[0]*q, y, a[1]-v[1]*q), (0, d, 0)) for q in (30+sh, 80+sh)]; s.bolted(16, W_, 39) if k == 'lower' else s.many(s.kind('hex_m16_36', lambda: hexbolt(16, 36, False), 'zinc_bolt'), W_)          # the upper ones without a washer: the gear casing of `fuel` stands 12 outside the carrier
                 # from outside through the carrier into the stay: no head beside the turning wheel
        s.many(s.kind('spray_pipe_cap', lambda: M.extrude(hexagon(56), 14)+cyl(35.4, 30, (0, 0, -29.8), n=20), 'brass'), [aim((h[0], y, h[2]), (0, d, 0)) for d, y in ((1, GY1+8.9),)]); s.put(s.kind('spray_pipe_block', lambda: cut(box(58, 27, 58, (0, 0, 0), 4), [cyl(20, 40, (-10, -1, 0), 'x', n=20), cyl(32, 24, (0, -9, 0), 'y', n=24)]), 'steel'), at=(h[0], GY0-23, h[2])); H_[k] = h
    # feed: in through the wall of the gear bay below the case, and across between the carrier plate and the frame to the upper pipe
    a, b = H_['lower'], H_['upper']; y = GY0-25; ZE = 590; X = -wall_x(ZE)-160; s.pipe('gear_spray_feed_pipe', [(X, FY+100, ZE), (-1880, FY+100, ZE), (-1700, FY+100, a[2]), (a[0]-24.4, FY+100, a[2])], 42, 'steel', 60, ends=False); s.port('gear_spray_oil_in', (X, FY+100, ZE), (-1, 0, 0), 'pipes', 42, 'plain pipe end 42; oil for the sprays on the gear meshes'); s.port('gear_spray_oil_wall', (-wall_x(ZE), FY+100, ZE), (-1, 0, 0), 'frame', 60, 'hole of 60 for the spray pipe')
    y = GY0-24; s.part('spray_cross_pipe', sweep([(a[0]+29.3, y, a[2]), (a[0]+120, y, a[2]), (-845, y, a[2]+230), (-845, y, 2960), (b[0]+110, y, b[2]), (b[0]+29.3, y, b[2])], 27.7, 60, 20), 'steel'); s.put('spray_cross_pipe'); [s.clamp((-845, y, z), (0, 0, 1), 28, (0, -1, 0)) for z in (1740, 2200, 2700)]
# ================================================================ drive end: journal 16 with the thrust collar, journal of main bearing 1 and the coupling flange in one forging. Places from the maker's table 4.1, flange and coupling bolts from his drawing 107.298.385
FW0, FW1 = DRIVE_END['flywheel']; CF = DRIVE_END['coupling_y']; (ZF, ZM) = DRIVE_END['flywheel_teeth']; RF = ZM*(ZF+2)/2; R0_ = DRIVE_END['flywheel_r']-116; CN, CP = 24, 650; WN, WP = 24, 799; ISH = 430         # radius of the ship's intermediate shaft: A. RF: tips 2016; 222 teeth of module 18, pitch radius 1998 (the sheet draws 2000), with the pinion's 33 teeth (297) the 2295 between the axes on the sheets. R0_: seat of the toothed ring, 116 inside the rim of 1979 that the sheet draws
def drive_end():
    y0 = 23590; TY = THRUST_Y; FF = CF-COUPLING_FL['t']; RFL = COUPLING_FL['d']/2; AF = 210          # FF: fore face of the flange; AF: thickness of the ship's flange, A
    grooves = [(J, TY-TC-18), (J-6, TY-TC-9), (J-6, TY-TC), (J+2, TY-TC+5), (J+14, TY-TC+7), (J+30, TY-TC+5), (J+44, TY-TC)]          # recessed fillet: the shell of bearing 2 ends 16 before the collar
    s.part('thrust_shaft', cut(yl(sunk(y0-E, 1)+[(J, y0-E+12)]+[(r, y0+y) for r, y in gro(-1)]+grooves+[(RCOL-8, TY-TC), (RCOL, TY-TC+8), (RCOL, TY+TC-8), (RCOL-8, TY+TC)]+arc(J+60, TY+TC+60, 60, 270, 180, 6)
        +[(J, FF-110)]+arc(J+85, FF-74, 90, 180, 130, 6)+arc(J+85-54*cos(50), FF-74+54*sin(50), 36, 130, 90, 5)[1:]+[(J+62, FF), (876, FF), (880, FF+4), (880, FF+61), (876, FF+65), (RFL+3, FF+65), (RFL, FF+68), (RFL, CF-4), (RFL-3, CF-.2), (550, CF-.2), (550, CF-.7), (60, CF-.7)], 128), drill(CN, CP, 95.02, FF-1, CF+1, 0, 96)+drill(WN, WP, 60.02, FF-1, FF+66, 7.5, 96)+drill(8, 125, 14, y0-E+CE-1, y0-E+CE+40, 22.5, 8)), 'ground', 'last journal, thrust collar 2000 across and 148 thick, journal of main bearing 1 and coupling flange 1458 x 210 with a shoulder 1760 across for the flywheel. The collar is polished on both faces for seven pads a side'); s.put('thrust_shaft')
    # ---- flywheel: slid over the flange from aft and bolted to the shoulder
    nb = 10; r0 = R0_; H0, H1 = FF+65.2, FF+155
    f = yl([(RFL+.4, H0+5), (RFL+5.4, H0), (896, H0), (930, FW0+26), (956, FW0), (1080, FW0), (1084, FW0+4), (r0-189, FW0+4), (r0-185, FW0), (r0-64, FW0), (r0-64, FW0+26.4), (r0, FW0+26.4), (r0, FW0+60), (r0+30, FW0+60), (r0+30, FW1-3), (r0+27, FW1), (r0-155, FW1), (r0-175, FW1-34), (r0-185, FW1-34), (r0-189, FW1-38), (1084, FW1-38), (1080, FW1-34), (930, H1), (RFL+.4, H1)], 192)          # the disc between hub and rim keeps its cast skin, 4 below the turned faces
    f = cut(f, drill(WN, WP, 60.02, H0-1, H1+1, 7.5, 96)+drill(nb, 1375, 330, FW0-9, FW1+9, 18, 40)+drill(48, r0-28, 20.1, FW0+20, FW0+88, 3.75, 20)+[box(3, 6, 18, (0, FW1, r0-34)).rotate((0, TURN*DEG[i], 0)) for i in range(N)]); s.part('flywheel', f, 'cast_paint', 'its size and weight class are published for sister engines, the way it sits on the flange on the drawing of the coupling; the holes, the cast disc and the 14 engraved dead-centre lines beside the degree ring are assumed'); s.put('flywheel')
    s.part('flywheel_bolt', union(cyl(92, 34, (0, 0, .2), c=4), cyl(60, H1-FF-2, (0, 0, -(H1-FF-2)+.3), c=1, n=96), thread(56, 72.6).translate((0, 0, -(H1-FF)-70))), 'black_bolt', 'fitted'); s.part('flywheel_nut', nut(56, 46), 'black_bolt')
    for T in yring(WN, WP, H1, 1, 7.5): s.put('flywheel_bolt', T=T); s.put('flywheel_nut', T=T@mat((0, 0, -(H1-FF)-.3), (180, 0, 0)))
    ring_ = xz(wheel_outline(ZF, ZM, TURN_PLAY)-circ(0, 0, 2*(r0+30.5), 180), FW0, FW1); lug = xz(CS.circle(r0+34, 180)-circ(0, 0, 2*(r0-62), 180), FW0, FW0+26)
    s.part('flywheel_ring', cut(ring_+lug, drill(48, r0-28, 22, FW0-9, FW0+40, 3.75, 10)), 'steel', 'teeth for the turning gear, let into the front of the rim and bolted: 222 of module 18. Width and pitch circle are the sheet\'s, the ring as a part of its own is assumed'); s.put('flywheel_ring'); s.bolted(20, yring(48, r0-28, FW0, -1, 3.75), 80, 'black_bolt')
    # ---- degree ring: a brass band with a line for every degree, longer at 5 and 10
    db = yl([(r0-24, FW1+.3), (r0+22, FW1+.3), (r0+22, FW1+5), (r0-24, FW1+5)], 180)
    marks = [box(34 if k % 10 == 0 else 24 if k % 5 == 0 else 15, 3, 2.4, (r0+22-(17 if k % 10 == 0 else 12 if k % 5 == 0 else 7.5), FW1+5, 0)).rotate((0, -k, 0)) for k in range(360)]
    s.part('degree_ring', cut(db, marks+[cyl(9, 20, ((r0-18)*cos(a), FW1-5, (r0-18)*sin(a)), 'y', n=8) for a in [15*i+7.5 for i in range(24)]]), 'brass'); ZR = TURN*DEG[N-1]          # zero of the ring: upper dead centre of the maker's cylinder 1, the one next to the flywheel
    with s.frame(rot=(0, ZR, 0)): s.put('degree_ring'); s.bolted(8, yring(24, r0-18, FW1+5, 1, 7.5), 16)
    for k in range(0, 360, 10): a = ZR-TURN*k; write(str(k), aim(((r0-62)*sin(a), FW1+.2, (r0-62)*cos(a)), (0, 1, 0))@mat(rot=(0, 0, a)), 34)          # the reading grows as the shaft turns ahead under the fixed pointer
    s.part('dead_centre_plate', plate(rrect(150, 62, 6), 3, .5), 'plate_text'); 
    for i in range(N):
        a = TURN*DEG[i]; T = aim(((r0-110)*sin(a), FW1-.2, (r0-110)*cos(a)), (0, 1, 0))@mat(rot=(0, 0, a))
        s.put('dead_centre_plate', T=T@mat((0, 0, .3))); write(str(NO(i)), T@mat((0, 0, 3.4)), 44)
    # ---- bolts through flange, wheel and the ship's flange
    s.part('intermediate_shaft', cut(yl([(0, CF+.7), (550, CF+.7), (550, CF+.2), (RFL-3, CF+.2), (RFL+1, CF+4), (RFL+1, CF+AF-4), (RFL-3, CF+AF), (ISH+80, CF+AF)]+arc(ISH+80, CF+AF+80, 80, 270, 180, 6)+[(ISH, DRIVE_END['y'][1]-6), (ISH-6, DRIVE_END['y'][1]), (0, DRIVE_END['y'][1])], 96), drill(CN, CP, 95.02, CF-1, CF+AF+1, 0, 96)), 'turned', "first piece of the ship's shaft line; flange 1460 published, its thickness A"); s.put('intermediate_shaft')
    L = COUPLING_FL['t']+AF; b = [(0, 20), (30, 20), (30, 0), (39, 0), (39, 14), (42.4, 20), (42.4, 80), (39.6, 92), (39.6, 116), (47.5, 139)]; pin = lambda z: cyl(9.8, 90, (-45, 0, z), 'x', n=12)
    s.part('flywheel_coupling_bolt', lathe(b+[(r, L+178-z) for r, z in b[::-1]], 96)-pin(10)-pin(L+168), 'steel', 'fitted bolt 95, thread M85x4, 388 longer than the ship flange is thick: published'); G_ = CS.batch_boolean([CS.square((6, 60), False).translate((-6, 0)).rotate(a) if 0 else CS.square((60, 12), True).translate((55, 0)).rotate(a) for a in range(0, 360, 30)], m3.OpType.Add)
    s.part('flywheel_coupling_nut', cut(union(lathe([(40.35, 0), (65, 0), (70, 5), (70, 20), (40.35, 20)], 40), M.extrude(hexagon(110), 53).translate((0, 0, 19)) ^ lathe([(0, 0), (62.5, 0), (62.5, 65), (55, 72), (0, 72)], 40), lathe([(40.35, 60), (53.5, 60), (53.5, 87), (52.5, 88), (40.35, 88)], 40)), [M.extrude(G_, 30).translate((0, 0, 71)), cyl(80.7, 200, (0, 0, -9), n=32)]), 'black_bolt', 'castle nut 110 across the flats, 88 high, 24 bolts for 14 cylinders: published')
    s.part('flywheel_coupling_pin', cyl(9, 108, (-54, 0, 0), 'x', c=1, n=12), 'zinc_bolt')
    for T in yring(CN, CP, FF-89, 1): s.put('flywheel_coupling_bolt', T=T); s.put('flywheel_coupling_nut', T=T@mat((0, 0, 88.8), (180, 0, 0))); s.put('flywheel_coupling_nut', T=T@mat((0, 0, 89.2+L))); [s.put('flywheel_coupling_pin', T=T@mat((0, 0, z))) for z in (10, L+168)]
    guard()
def on_face(name, pts, od, material, r, f, deep):
    """pipe whose first flange is screwed to a face of the part it starts from: bolts from behind the flange, tapped `deep` into that part"""
    p = np.array(pts, float); s.pipe(name, pts, od, material, r, ends=False); key = f"{od:g}_{f['od']}"; T = aim(p[0], p[0]-p[1])
    s.put(s.kind(f'flange_{key}', lambda: flange(f['od'], od, f['t'], f['pcd'], f['n'], f['d']), material), T=T@mat((0, 0, -1.5))); s.put(s.kind(f'gasket_{key}', lambda: tube(f['pcd']-1.9*f['d'], od, 3, (0, 0, -1.5)), 'gasket'), T=T)
    s.bolted(f['d'], [T@mat((0, 0, -f['t']-1.5), (180, 0, 0))@q for q in ring(f['n'], f['pcd']/2, a0=180/f['n'])], f['t']+3+deep)
def mesh_(cs, pitch=62, wire=5, t=3):
    """woven wire panel as one sheet with square openings standing on their corners"""
    a, b = cs.bounds()[:2], cs.bounds()[2:]; q = pitch/math.sqrt(2); w = (pitch-wire)/math.sqrt(2); h = []; inner = cs.offset(-6, m3.JoinType.Miter, 2., 0)
    for i in range(int((b[0]-a[0])/q)+2):
        for j in range(int((b[1]-a[1])/q)+2):
            if (i+j) % 2 == 0: x, y = a[0]+i*q, a[1]+j*q; h += [[(x-w, y), (x, y-w), (x+w, y), (x, y+w)]]
    return M.extrude(cs-(CS([np.array(q_) for q_ in h]) ^ inner), t)
def guard():
    """guard over the flywheel: rim sheets, wire panels in flat-bar frames, posts, pointer and speed pick-ups. A"""
    RG = 2090; Y0, Y1 = FW0-53.4, FW1+115; YEL = 'paint_yellow'; hole = CS.circle(1035, 96); G = 3; OR = lambda q: CS.batch_boolean(q, m3.OpType.Add)          # the wheel stands in the well; the guard covers what shows above the floor plates (top at Z 0)
    sect = lambda a0, a1: CS([np.array([(0, 0)]+[(3000*cos(a0+(a1-a0)*i/6), 3000*sin(a0+(a1-a0)*i/6)) for i in range(7)])]); fr = CS.circle(RG, 180) ^ CS.square((2*RG, RG+9), False).translate((-RG, 0))
    P = dict(upper_a=sect(0, 45), upper_b=sect(45, 90)); pts = dict(upper_a=[(1100, 24), (1560, 24), (2010, 24), (2010, 420), (1770, 1050), (1442, 1405), (1080, 1044)], upper_b=[(24, 1100), (24, 1560), (24, 2025), (420, 2010), (1050, 1770), (1405, 1442), (1044, 1080)])
    win = rrect(300, 200, 20, (0, 1888))
    for f, y, d in (('aft', Y1, 1), ('fore', FW0-57, -1)):
        for k, c in P.items():
            c = ((c ^ fr)-hole).offset(-G, m3.JoinType.Miter, 2., 0); c = (c-win.offset(4) if f == 'aft' else c-CS.square((4000, 900), False).translate((-2000, 2028))).simplify(.2); bar = c-c.offset(-42, m3.JoinType.Miter, 2., 0); use = [(u, v) for u, v in pts[k] if (f == 'aft' and not (u < 170 and v > 1770)) or (f == 'fore' and v < 1990)]; y_ = y if d > 0 else y-6
            for side in (1, -1):
                nm = f'{f}_{k}'
                if side == 1:
                    s.part(f'guard_frame_{nm}', stand(M.extrude(bar-OR([circ(u, v, 11.5) for u, v in use]), 6), y_, 6), YEL); s.part(f'guard_wire_{nm}', stand(mesh_(c.offset(-14, m3.JoinType.Miter, 2., 0), t=3), y_-3.3 if d > 0 else y_+6.3, 3), 'galv'); s.put(f'guard_frame_{nm}'); s.put(f'guard_wire_{nm}')
                else: s.put(f'guard_frame_{nm}', T=mat((0, 2*y_+6, 0), (0, 0, 180))); s.put(f'guard_wire_{nm}', T=mat((0, 2*(y_-3.3 if d > 0 else y_+6.3)+3, 0), (0, 0, 180)))
                G_ = [(aim((side*u, (y+6 if d > 0 else y-6)+(5.2*d if v == 24 and u > 1000 else 0), v), (0, d, 0)), 14.6 if v == 24 and u > 1000 else 13.8 if math.hypot(u, v) > RG-44 else 9.4) for u, v in use]; s.bolted(10, [q for q, _ in G_], 28); s.many(s.kind('nut_m10', lambda: nut(10), 'zinc_bolt'), [q@mat((0, 0, -h), (180, 0, 0)) for q, h in G_])
                if k == 'upper_a': s.put(s.kind('guard_foot_angle', lambda: cut(union(bx((-508, 0, .3), (508, 50, 5.3)), bx((-508, 0, .3), (508, 5, 44))), [cyl(11, 20, (x, -5, 24), 'y', n=10) for x in (-460, 0, 450)]+[cyl(14, 20, (x, 30, -5), n=12) for x in (-300, 200)]), YEL), T=mat((side*1560, y+6.1 if d > 0 else y-6.1, 0), (0, 0, 0 if d > 0 else 180)))
    s.port('guard_foot', (1560, Y1+31, 0), (0, 0, -1), 'gallery', 0, f'the guard of the flywheel stands on the floor plates: angles 50 wide at |x| 1052..2068 outside Y {Y0-9.6:.0f} and {Y1+6:.0f}, rim feet at |x| 2091..2132; the well under it open')
    # rim sheets with folded edges
    def rim(a0, a1):
        fan = lambda r_, y0, y1: xz(poly(arc(0, 0, RG+2, a0, a1, 12)+arc(0, 0, r_, a1, a0, 12)), y0, y1); lug = lambda a_: xz(poly([(r*cos(a), r*sin(a)) for r, a in ((RG+1, a_), (RG+42, a_), (RG+42, a_+.12), (RG+1, a_+.12))]), Y0+4, Y1-10)
        return xz(poly(arc(0, 0, RG+3, a0, a1, 12)+arc(0, 0, RG, a1, a0, 12)), Y0, Y1-3.6)+fan(RG-36, Y1-7.6, Y1-3.6)+fan(RG-36, Y0, Y0+4)+lug(a0)+lug(a1-.12)
    for i, (a0, a1) in enumerate([(.02, 44.9), (45.1, 89.9), (90.1, 134.9), (135.1, 179.98)]): s.put(s.part(f'guard_rim_sheet_{i+1}', cut(rim(a0, a1), [cyl(28, 60, (0, e, -30), n=16).transform(aim(*rad(q, RG, FW0+80))[:3, :]) for q in (24, 33) for e in (-42, 42)] if i == 0 else []), YEL))
    for a in (45, 90, 135): s.bolted(10, [mat(rot=(0, -a, 0))@aim((RG+20, y, 8.2), (0, 0, 1)) for y in (Y0+50, Y0+170, Y0+290)], 28); s.many(s.kind('nut_m10', lambda: nut(10), 'zinc_bolt'), [mat(rot=(0, -a, 0))@aim((RG+20, y, -8.2), (0, 0, -1)) for y in (Y0+50, Y0+170, Y0+290)])
    Ym = (Y0+Y1-3.6)/2
    # window, pointer
    s.part('pointer_window_frame', stand(M.extrude(rrect(360, 260, 20, (0, 1888))-rrect(240, 140, 12, (0, 1888)), 5), Y1+6.2, 5), YEL); s.put('pointer_window_frame'); s.part('pointer_window_pane', box(290, 4, 190, (0, Y1+4, 1888), 1), 'glass'); s.put('pointer_window_pane'); s.bolted(8, [aim((x, Y1+11.4, 1888+z), (0, 1, 0)) for x in (-168, 168) for z in (-60, 60)], 24); s.many(s.kind('nut_m8', lambda: nut(8), 'zinc_bolt'), [aim((x, Y1-3.4, 1888+z), (0, -1, 0)) for x in (-168, 168) for z in (-60, 60)])
    s.part('degree_pointer', union(xz([(-3, 1890), (3, 1890), (16, 1948), (16, 2050), (-16, 2050), (-16, 1948)], FW1+8, FW1+13), bx((-16, FW1+8, 2038), (16, Y1-7.9, 2070))), 'brass', 'points at the degree ring: 0 is the upper dead centre of cylinder 1, next to the flywheel'); s.put('degree_pointer')
    # speed pick-ups on the turning teeth
    s.part('speed_pickup', union(cyl(27, 120, (0, 0, -60), n=16), M.extrude(hexagon(40), 11).translate((0, 0, 1.4)), cyl(24, 44, (0, 0, 59), c=3, n=14)), 'stainless'); s.part('speed_pickup_block', cut(box(110, 190, 12, (0, 0, 6), 2)+box(64, 150, 26, (0, 0, 18), 3), [cyl(27.6, 90, (0, e, -9), n=16) for e in (-42, 42)]), 'steel')
    for i, a in enumerate((24, 33)):
        T = aim(*rad(a, RG+3.3, FW0+80)); s.put('speed_pickup_block', T=T); s.bolted(10, [T@mat((x*44, y, 12)) for x in (-1, 1) for y in (-85, 85)], 28); s.many(s.kind('nut_m10', lambda: nut(10), 'zinc_bolt'), [T@mat((x*44, y, -6.9), (180, 0, 0)) for x in (-1, 1) for y in (-85, 85)])
        for e, n_ in ((-42, 'a'), (42, 'b')):
            p = np.array((T@np.array([0, e, 30, 1]))[:3]); u = T[:3, 2]; y = FW0+98+40*i+(20 if n_ == 'b' else 0); s.put('speed_pickup', at=p, to=u); q = p+u*103.3; g_c = 60 if n_ == 'a' else 95; k_ = q+u*g_c; s.cable(f'speed_pickup_cable_{a}{n_}', [q, k_, [k_[0], y, k_[2]], [2330, y, 520], [2190, y, 440], [2190, y, 332]], 10, tie=300, r=60)
    s.part('speed_junction_box', union(box(110, 130, 260, (0, 0, 0), 6), box(19.4, 130, 24, (-60.7, 0, 110)), box(19.4, 130, 24, (-60.7, 0, -110))), 'paint_grey'); s.put('speed_junction_box', at=(2161, FW0+128, 200)); s.put('box_cable_gland', at=(2161, FW0+128, 69.8), to=(0, 0, -1)); s.port('speed_pickup_box', (2161, FW0+128, 45.6), (0, 0, -1), 'wiring', 14, 'gland for the cable of the speed pick-ups'); s.label((2216.5, FW0+128, 230), (1, 0, 0), 120, 60, 90)
def splash_guard():
    """sheet under the crank wheel: keeps the wheel from churning the oil in the pan. A"""
    r0 = 1868; y0, y1 = 11187, 11563; g = [(215, 251.6), (252, 288), (288.4, 325)]; lug = lambda q_: xz(poly([(r*cos(q), r*sin(q)) for r, q in ((r0+1, q_), (r0+38, q_), (r0+38, q_+.18), (r0+1, q_+.18))]), y0, y1)
    for i, (a, b) in enumerate(g): s.put(s.part(f'crank_wheel_oil_shield_{i+1}', xz(poly(arc(0, 0, r0+3, a, b, 12)+arc(0, 0, r0, b, a, 12)), y0, y1)+lug(a)+lug(b-.18), 'steel'))
    for q in (251.8, 288.2): T = mat(rot=(0, -q, 0)); s.bolted(12, [T@aim((r0+20, y, 12.6), (0, 0, 1)) for y in (y0+60, FY, y1-60)], 38); s.many(s.kind('nut_m12', lambda: nut(12), 'zinc_bolt'), [T@aim((r0+20, y, -12.6), (0, 0, -1)) for y in (y0+60, FY, y1-60)])
    s.part('oil_shield_bracket', cut(union(bx((-40, 0, -6), (40, 122, 0), 1), bx((-40, 0, -100), (40, 6, -1), 1), yz([(5, -5), (90, -5), (5, -90)], -4, 4)), [cyl(14, 30, (0, 108, -15), n=10), cyl(18, 30, (-22, -9, -70), 'y', n=10), cyl(18, 30, (22, -9, -70), 'y', n=10)]), 'steel')
    for q in (217, 233, 307, 323):
        for d, y in ((1, 11095.4), (-1, 11654.6)):
            T = mat((0, y, 0), (0, -(q-270), 0))@mat((0, 0, -(r0+3.4)))@mat(rot=(0, 0, 0 if d > 0 else 180)); s.put('oil_shield_bracket', T=T); s.bolted(16, [T@aim((x, 6, -70), (0, 1, 0)) for x in (-22, 22)], 30, 'black_bolt'); s.bolted(12, [T@mat((0, 108, 4.2))], 22); s.many(s.kind('nut_m12', lambda: nut(12), 'zinc_bolt'), [T@mat((0, 108, -6.2), (180, 0, 0))])
def joints():
    """what the neighbours meet"""
    for k, y in enumerate(PLANES): s.port(f'main_journal_{k+1}', (0, y, 0), (0, 1, 0), 'bedplate', D_JOURNAL, 'journal 990; the shell leaves the oil film')
    s.port('main_journal_bearing_1', (0, BEARING_1, 0), (0, 1, 0), 'bedplate', D_JOURNAL, 'journal 990 in the thrust block'); s.port('thrust_collar', (0, THRUST_Y, 0), (0, 1, 0), 'bedplate', 2*RCOL, f'collar radius {RCOL}, {2*TC} thick, pads on both faces'); s.port('flywheel_teeth', (0, (FW0+FW1)/2, 0), (0, 1, 0), 'bedplate', 2*RF, '222 teeth, module 18, pitch radius 1998, a tooth centred on +X')
    for i in range(N):
        with s.frame(at=(0, CYL[i], 0), rot=(0, TURN*DEG[i], 0), cyl=i+1): s.port('crankpin', (0, 0, R), (0, 1, 0), 'running', D_PIN, '380 between the webs, round to 10 from the web, fillet of radius 50 let 40 deep into the web')
def skin():
    """what the cutter has touched, in the frames the parts were drawn in; the rest keeps the skin of the forge or the foundry"""
    flat = union(M.extrude(WEB.offset(-17), 700), M.extrude((CS.circle(R_WEB_TIP+3, 180)-CS.circle(R_WEB_TIP-70, 180)) ^ CS.square((860, 2400), True).translate((0, 1200)), 700)).transform(np.array([[1, 0, 0, 0], [0, 0, -1, 700], [0, 1, 0, 0]], float))
    for p in range(1, N+1): s.machined(WEBN(p), flat)          # both faces with their cones, the slope, all bores and the turned tip: only the long sides stay as forged
    s.machined('crankpin', cyl(373, 900, (0, -450, 0), 'y', n=48))
    end = lambda e, d: yl([(0, e-d*3), (J-10, e-d*3), (J-10, e+d*70), (0, e+d*70)][::d], 96)
    s.machined('main_journal', end(-E, 1), end(E, -1)); s.machined('journal_with_coupling_flange', end(-E, 1), yl([(J+2, 266), (F_R+4, 266), (F_R+4, 458), (0, 458), (0, 440), (J+2, 440)], 96)); s.machined('free_end_shaft', end(-194, -1), yl([(0, -1578), (203, -1578), (203, -1448), (J-3, -1448), (J-3, -1430), (0, -1430)], 96))
    y0 = 23590; FF = CF-COUPLING_FL['t']; s.machined('thrust_shaft', end(y0-E, 1), yl([(J+3, FF-104), (890, FF-104), (890, CF+3), (0, CF+3), (0, CF-6), (J+3, CF-6)], 128))
    r0 = R0_; RFL = COUPLING_FL['d']/2; s.machined('flywheel', yl([(RFL-3, FW0-80), (1082, FW0-80), (1082, FW1+80), (RFL-3, FW1+80)], 128), yl([(r0-187.2, FW0-9), (r0+40, FW0-9), (r0+40, FW1+9), (r0-187.2, FW1+9)], 128), *[cyl(333, 400, (1375*cos(a), FW0-100, 1375*sin(a)), 'y', n=40) for a in [18+36*i for i in range(10)]])
def recentre():
    """parts were drawn in place: give each its own origin in its middle, so that boxes, cuts and exploded views know where it is"""
    C = {}
    for k, (v, f, m, n) in list(s.P.items()):
        c = (v.min(0)+v.max(0))/2
        if np.abs(c).max() > 250:
            s.P[k] = (v-c, f, m, n); C[k] = mat(c)
            if k in s.skin: s.skin[k] = [(q, r.translate(tuple(float(-u) for u in c))) for q, r in s.skin[k]]
    s.I = [(k, T@C[k] if k in C else T, c) for k, T, c in s.I]
def build():
    for i in range(N): throw(i)
    for k, y in enumerate(PLANES):
        if k in (0, 7, 8, 15): continue
        i = k-1 if k < 8 else k-2
        with s.frame(at=(0, y, 0), rot=(0, TURN*DEG[i], 0), cyl=i+1): s.put('main_journal')
    shaft_middle(); free_end(); gear_train(); splash_guard(); drive_end(); joints(); skin(); recentre()
if __name__ == '__main__': build(); s.drill(play=.6, work=['crank_wheel_oil_shield*', 'guard_*', 'speed_pickup_block', 'casing_*', 'damper_casing_cover', 'intermediate_axle_carrier', ], skip=['coupling_nut', 'coupling_split_pin', 'flywheel_coupling_*', 'flywheel_nut']); s.drill(skip=['coupling_nut', 'coupling_split_pin', 'flywheel_coupling_*', 'flywheel_nut']); broken(s); s.save()
