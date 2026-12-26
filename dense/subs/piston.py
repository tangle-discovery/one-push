"""Pistons, rods and stuffing boxes, one set per cylinder at its own height.  python dense/subs/piston.py
Local frame of the moving part: origin = crosshead pin centre, crown rim at 4450 (layout zcrown). The stuffing box stands still, in engine heights.
Published: crown 430 high and 1420 kg, skirt 308 high and 361 kg, rim to foot 4096, ring section 20 x 30, gland box 351 kg, scraper ring set 420 OD, bore 960.
Measured on the maker's section: rod 370, bore 118. Everything else about the inside (bores' pattern, plates, tubes, sleeves, grooves of the gland) is assumed; it obeys one oil path:
up the tube in the rod -> drum on the rod's top -> its jets, and sleeves through the crown's inner ring -> outer chamber -> 36 jets -> back through the upper holes of that ring -> down round the tube -> spout on the foot."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kit import *; from layout import *; from broken import broken
s = Sub('piston')
T, B, RC = 4450, BORE/2, 474.7                        # rim, bore radius, crown radius (5.3 clear, assumed)
ZB = T-430; ZJ = ZB+20; ZS = ZB-308                   # crown bottom; joint crown/rod; skirt bottom
DISH, ADISH = 60, 420; RS = (ADISH**2+DISH**2)/2/DISH # bowl: measured on the section, +/-6
bowl = lambda r: T-DISH+RS-math.sqrt(RS*RS-r*r)
SH = 8                                                # shims under the foot, 5 + 2, and the joints' air
RINGZ = [T-120-42*i for i in range(4)]                # top faces of the four rings (top land 120, pitch 42: measured)
R_FLOOR = 5030                                        # top of the block's floor plate, where the gland's flange sits: so the box goes up and out with the rod, as WinGD's does (X92DF Maintenance Manual 2020-10, 8.7.1 step 11)

def rnd(P, k=5):
    """outline with rounded corners: points (r, z) or (r, z, radius)"""
    o = []; n = len(P)
    for i in range(n):
        p = np.array(P[i][:2], float)
        if len(P[i]) < 3: o.append(tuple(p)); continue
        a, b = np.array(P[i-1][:2], float)-p, np.array(P[(i+1) % n][:2], float)-p; la, lb = np.linalg.norm(a), np.linalg.norm(b); a /= la; b /= lb
        w = math.acos(max(-1, min(1, a@b))); t = min(P[i][2]/math.tan(w/2), .49*la, .49*lb); q = t*math.tan(w/2); m = (a+b)/np.linalg.norm(a+b); c = p+m*q/math.sin(w/2); u, v = p+a*t-c, p+b*t-c; om = math.pi-w
        o += [tuple(c+(math.sin((1-j/k)*om)*u+math.sin(j/k*om)*v)/math.sin(om)) for j in range(k+1)]
    return o
def rod(a, b, d, n=14, tip=True):
    """drilled hole from a to b with a round bottom"""
    a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b-a); r = d/2
    P = [(0, 0), (r, 0), (r, L)]+([(r*cos(t), L+r*sin(t)) for t in (18, 36, 54, 72)]+[(0, L+r)] if tip else [(0, L)]); return aimed(lathe(P, n), a, b-a)
def polar(o, n, a0=0): return [o.rotate((0, 0, a0+360*i/n)) for i in range(n)]
def rp(r, a, z=0): return (r*cos(a), r*sin(a), z)
def oring(r, d, n=120): return lathe([(r+d/2*cos(t), d/2*sin(t)) for t in range(0, 360, 45)], n)
def lettering(txt, h, t, font='DejaVu Sans', w='bold'):
    from matplotlib.textpath import TextPath; from matplotlib.font_manager import FontProperties
    P = [q[:-1] for q in TextPath((0, 0), txt, size=h, prop=FontProperties(family=font, weight=w)).to_polygons() if len(q) > 3]; big = max(P, key=lambda q: abs(_a(q))); g = np.sign(_a(big)); c = CS.batch_boolean([CS([np.array(q if _a(q) > 0 else q[::-1], float)]) for q in P if _a(q)*g > 0], m3.OpType.Add)
    for q in P:
        if _a(q)*g < 0: c = c-CS([np.array(q if _a(q) > 0 else q[::-1], float)])
    b = c.bounds(); return M.extrude(reads(c.translate((-(b[0]+b[2])/2, -(b[1]+b[3])/2))), t)
def twist(a, b, d=2.2, sag=(0, 0, 0), pitch=9):
    """twisted pair of lock wire from a to b"""
    a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b-a); k = max(12, int(L/pitch*6)); t = np.linspace(0, 1, k+1)[:, None]; u = (b-a)/L; h = np.array([0, 0, 1.]) if abs(u[2]) < .9 else np.array([1., 0, 0]); x = np.cross(u, h); x /= np.linalg.norm(x); y = np.cross(u, x); c = a+(b-a)*t+np.array(sag)*4*t*(1-t); q = 2*np.pi*L/pitch*t
    return union(*[sweep(c+g*.42*d*(np.cos(q)*x+np.sin(q)*y), d, 0, n=6) for g in (1, -1)])

# ================================================================ crown
N_OUT, N_MID, N_IN, N_C = 36, 24, 12, 6
JO = ((381, 4246), (424, 4410)); JM = ((211, 4260), (285, 4378)); JI = ((95, 4260), (95, 4355)); JC = ((42, 4260), (42, 4353))   # bore axes (r, z): mouth, end; 18 to 26 left under the fire
Z_OP, Z_DR = 4110, 4125                               # tops of the outer jet plate and of the drum
def jet_at(J, z): (a, b), (c, d) = J; return a+(c-a)*(z-b)/(d-b)
def jet_seat(J, z, spot=27): return aimed(union(cyl(14.6, 40, (0, 0, -20), n=12), cyl(spot, 30, n=18)), (jet_at(J, z), 0, z), (J[1][0]-J[0][0], 0, J[1][1]-J[0][1]))      # tapped hole of a jet and the spot face square to its axis
def crown():
    top = [(ADISH*i/16, bowl(ADISH*i/16)-1.2) for i in range(17)]
    P = top+[(466, T-1.2), (RC-1.3, T-4), (RC-1.2, T-9), (RC-1.2, T-14), (RC, T-15.2), (RC, ZB+3), (RC-3, ZB), (398, ZB), (398, Z_OP+1, 1), (377, Z_OP+1, 3), (377, Z_OP+26, 10), (398, Z_OP+58, 20), (403, 4250, 24), (330, 4250, 24), (328, ZJ+3), (325, ZJ+.4), (237, ZJ+.4), (234, ZJ+3), (234, 4264, 34), (0, 4264)]
    c = lathe(rnd(P), 144); g = []
    for z in RINGZ: g.append(tube(2*RC+40, 2*(B-33), 24.6, (0, 0, z-22.5), n=144))
    for J, n, a in ((JO, N_OUT, 0), (JM, N_MID, 0), (JI, N_IN, 0), (JC, N_C, 0)):
        o = rod((J[0][0]-(J[1][0]-J[0][0])*.08, 0, J[0][1]-(J[1][1]-J[0][1])*.08), (J[1][0], 0, J[1][1]), 30); g += polar(o, n, a)
        g += polar(aimed(lathe([(0, -9), (21, -9), (15, 4), (0, 4)], 14), (J[0][0], 0, J[0][1]+3), (J[1][0]-J[0][0], 0, J[1][1]-J[0][1])), n, a)      # mouths broken
    g += polar(cyl(38, 78, (281, 0, ZJ-2)), 12) + polar(cyl(21, 62, (425, 0, ZB-1)), 24)                        # studs of rod and skirt
    g += polar(cyl(8.6, 26, (387.5, 0, Z_OP-1), n=10), 18, 10)                                                   # screws of the jet plate
    g += polar(cyl(27, 30, (226, 0, 4090), 'x'), 12, 15) + polar(cyl(18, 90, (250, 0, 4090), 'x'), 12, 15)       # feed
    g += polar(aimed(cyl(32, 130, n=18), (222, 0, 4166), (1, 0, .09)), 12, 15)                                   # return
    g += [lathe([(243, ZJ-1), (251, ZJ-1), (251, ZJ+5), (243, ZJ+5)], 96), lathe([(311, ZJ-1), (319, ZJ-1), (319, ZJ+5), (311, ZJ+5)], 96)]
    g += polar(cyl(30.6, 60, (358, 0, bowl(358)-38)), 4, 47.5)                                                   # lifting threads
    g += [box(40, 60, 16, (RC, 0, ZB)).rotate((0, 0, 90*k+7.5)) for k in (0, 2)]                                 # notches to part the skirt
    g += [cyl(25.02, 60, rp(281, q, ZJ-30), n=24) for q in (15, 195)]
    return cut(c, g)
s.part('crown_forging', crown(), 'forged', 'forged steel, bore cooled; 430 high published')
def shell(t0, t1, r0=0, r1=466):
    n = 20; q = [r0+(min(r1, ADISH)-r0)*i/n for i in range(n+1)]; up = [(r, bowl(r)+t1) for r in q]; dn = [(r, bowl(r)+t0) for r in q]
    if r1 > ADISH: up += [(466+.5*t1, T+t1), (RC-.4+t1, T-3.5+.5*t1), (RC+t1, T-9), (RC+t1, T-13)]; dn += [(466+.5*t0, T+t0), (RC-.4+t0, T-3.5+.5*t0), (RC+t0, T-9), (RC+t0, T-13)]
    return lathe(dn+up[::-1], 144)
holes4 = polar(cyl(34, 60, (358, 0, bowl(358)-30)), 4, 47.5)
def _a(p): x, y = np.asarray(p, float).T; return np.sum(x*np.roll(y, -1)-np.roll(x, -1)*y)
def flecks():
    """where the oxide skin has flaked or burnt through under the three sprays and soot shows: comets drawn out by the swirl"""
    g = np.random.default_rng(4); o = []
    for q in range(3):
        for k in range(64):
            u = float(np.clip(g.normal(0, .42), -1, 1)); rc = g.uniform(190, 445); L = g.uniform(14, 105)*(1-.4*abs(u)); w = g.uniform(1.0, 4.6)*(1-.45*abs(u)); a = INJECTOR[q][0]+10+62*u; n = 8; up = []; dn = []
            for i in range(n+1):
                v = i/n; r = min(461, rc+L*(v-.5)); b = a+(9+.02*rc)*v*L/80; h = max(.35, w*math.sin(math.pi*min(1, .08+.92*v**.6))**.8*(1+.35*math.sin(9*v+k))); c = np.array([r*cos(b), r*sin(b)]); e = np.array([-sin(b), cos(b)]); up.append(c+e*h); dn.append(c-e*h*g.uniform(.6, 1.1))
            P = up+dn[::-1]; o.append(CS([np.array(P if _a(P) > 0 else P[::-1])]))
    return CS.batch_boolean(o, m3.OpType.Add)
marks = [lettering(q, 26, 6).rotate((0, 0, -90)).translate((443, 0, T-3)).rotate((0, 0, a)) for q, a in (('EXH', 0), ('RT-flex96C', 90), ('FUEL', 180))]      # punched into the rim
s.part('crown_soot_layer', cut(shell(-1.0, -.6), holes4), 'cast', 'soot under the oxide skin'); s.part('crown_scorched_skin', max(cut(shell(-.5, 0), holes4+marks+[M.extrude(flecks(), 200).translate((0, 0, T-100))]).decompose(), key=lambda q: q.volume()), 'hot_steel', 'oxide skin of the fire side')
s.part('lifting_thread_plug', cut(thread(29.6, 30, 3), M.extrude(hexagon(14), 20).translate((0, 0, 18))), 'steel')
up = lathe([(B-32.6, -.2), (RC-.3, -.2), (RC-.3, -2.1), (B-32.6, -2.1)][::-1], 144)      # inlay of the groove's flanks, 1.9 thick; they leave 20.5 for a ring of 20, ground
s.part('ring_groove_upper_hardfacing', up.translate((0, 0, 2.05)), 'chrome'); s.part('ring_groove_lower_hardfacing', up.translate((0, 0, -20.35)), 'chrome')
s.part('crown_joint_oring', oring(247, 6.4), 'rubber'); s.part('crown_joint_outer_oring', oring(315, 6.4), 'rubber')

# ---------------- rings: 20 x 30 published; stepped gas-tight gaps
def pring(kind):
    p = lathe(rnd([(B-30, -20.5), (B-1, -20.5), (B-.35, -18.7), (B-.35, -2.2), (B-1, -.5), (B-30, -.5)]), 180); g = 6.2      # gap 0.0065 bore, assumed
    c = [box(g, 80, 12, (0, B-15, -16.2)), box(g, 80, 12, (22, B-15, -4.4)), box(22+g, 80, .5, (11, B-15, -10.3))]
    if kind == 1: c += [box(2.2, 7, 30, (0, B, -10)).rotate((0, 32, 0)).rotate((0, 0, 60*k+30)) for k in range(6)]        # relief grooves of the top ring
    if kind > 2: c += [lathe([(B-3, -7), (B+3, -7), (B+3, -9), (B-3, -9)][::-1], 180)]
    return cut(p, c).rotate((0, 0, -90))
s.part('piston_ring_top_relieved', pring(1), 'ground', 'gas-tight, six relief grooves'); s.part('piston_ring_gas_tight', pring(2), 'ground'); s.part('piston_ring_grooved', pring(3), 'ground')

# ---------------- outer jet plate, screws, jets
s.part('outer_jet_plate', cut(lathe(rnd([(329.5, Z_OP-10), (396.5, Z_OP-10), (397, Z_OP-9), (397, Z_OP), (329.5, Z_OP)]), 96), polar(jet_seat(JO, Z_OP), 36)+polar(cyl(11, 30, (387.5, 0, Z_OP-20), n=12), 18, 10)), 'steel')
s.part('jet_plate_screw', union(capscrew(10, 20), washer(10).translate((0, 0, 0))), 'zinc_bolt')
def jet(L, b=7.2):
    """a jet: thread through the plate, hexagon, tapering tube, bored"""
    h = _dome2(22, 9); return cut(union(lathe([(0, -12), (b, -12), (b, .5), (0, .5)], 12), h, lathe([(0, 8), (7.5, 8), (7, 16), (5.6, L-14), (5.2, L), (0, L)], 12)), lathe([(0, -13), (4.6, -13), (4.6, L*.7), (2.6, L-10), (2.6, L+1), (0, L+1)], 10))
def _dome2(af, h): return M.extrude(hexagon(af), h) ^ lathe([(0, 0), (af*.53, 0), (af*.6, 2), (af*.6, h-2), (af*.5, h), (0, h)], 20)
s.part('outer_jet', jet(100), 'brass'); s.part('inner_jet_long', jet(116), 'brass'); s.part('inner_jet_short', jet(112), 'brass')

# ---------------- drum on the rod's top
Z_RT = ZJ+12                                          # spigot of the rod inside the crown's ring
pan = lathe(rnd([(38.5, Z_RT+20), (196, Z_RT+20, 5), (200, Z_DR-11.4), (178, Z_DR-11.4), (178, Z_DR-22, 3), (190, Z_DR-30, 4), (187, Z_RT+29, 6), (62, Z_RT+29, 4), (62, Z_DR-32, 2), (38.5, Z_DR-32), (38.5, Z_RT+36.2), (43.2, Z_RT+36.2), (43.2, Z_RT+29), (38.5, Z_RT+29)]), 72)
s.part('jet_drum_pan', cut(union(pan, *polar(cyl(44, 30, (160, 0, Z_RT+.3), c=2), 6, 15), *polar(box(120, 8, 22, (126, 0, Z_RT+37)), 6, 45)), polar(cyl(26.6, 40, (170, 0, 4090), 'x'), 12, 15)+polar(cyl(16.5, 60, (160, 0, Z_RT-4)), 6, 15)+polar(cyl(29, 60, (160, 0, Z_RT+30.1)), 6, 15)+polar(cyl(10.5, 20, (186, 0, Z_DR-28)), 12, 0)), 'steel')
drill = [polar(jet_seat(J, Z_DR, w), n) for J, n, w in ((JM, N_MID, 34), (JI, N_IN, 27), (JC, N_C, 27))]
s.part('inner_jet_plate', cut(lathe(rnd([(0, Z_DR-11), (199, Z_DR-11), (200, Z_DR-10), (200, Z_DR-1), (199, Z_DR), (0, Z_DR)]), 72), sum(drill, [])+polar(cyl(13, 40, (186, 0, Z_DR-20), n=12), 12)), 'steel')
s.part('inner_jet_plate_screw', capscrew(12, 24), 'zinc_bolt'); s.part('drum_leg_bolt', hexbolt(16, 60), 'zinc_bolt')
s.part('drum_feed_sleeve', cut(cyl(26, 58, (0, 0, 0), c=1.5), cyl(18, 70, (0, 0, -5)), thread(20, 18, 2).translate((0, 0, 20)), tube(40, 21.6, 3.6, (0, 0, 44)), tube(40, 21.6, 3.6, (0, 0, 8))), 'stainless'); s.part('feed_sleeve_oring', oring(12.2, 3), 'rubber')

# ---------------- the oil itself, drawn only in the cylinder that the pictures cut open (not a part, not in the count of the others)
def jet_oil(J, z, tip, end): a = np.array(rp(jet_at(J, z), 0, z)); u = np.array([J[1][0]-J[0][0], 0, J[1][1]-J[0][1]], float); u /= np.linalg.norm(u); L = np.linalg.norm(np.array([J[1][0], 0, J[1][1]])-a)+end; return lathe([(0, tip+1), (2.5, tip+1), (3.6, L-40), (6, L-14), (13.6, L-9), (14.2, L-3), (12.6, L+4), (7, L+9.6), (0, L+11.5)], 12)
for nm, J, z, tip in (('outer', JO, Z_OP, 100), ('inner_slanted', JM, Z_DR, 116), ('inner_ring', JI, Z_DR, 112), ('centre', JC, Z_DR, 112)): s.part(f'cooling_oil_jet_{nm}', jet_oil(J, z, tip, 0), 'oil', 'oil, not a part')
s.part('cooling_oil_pool_outer', cut(lathe([(330.5, Z_OP+.6), (376, Z_OP+.6), (376, Z_OP+38), (330.5, Z_OP+38)], 96), polar(aimed(cyl(26, 130, (0, 0, -20), n=12), (jet_at(JO, Z_OP), 0, Z_OP), (43, 0, 164)), 36)), 'oil', 'oil, not a part')
s.part('cooling_oil_pool_drum', cut(lathe([(63.5, Z_RT+30), (177, Z_RT+36), (177, Z_DR-24), (63.5, Z_DR-24)], 72), polar(cyl(48, 60, (160, 0, Z_RT)), 6, 15)+polar(box(126, 11, 90, (126, 0, Z_RT+37)), 6, 45)+polar(cyl(28, 60, (150, 0, 4090), 'x'), 12, 15)), 'oil', 'oil, not a part')

# ================================================================ skirt with its bands
def skirt():
    S = B-2.3; q = 4                                  # the bands stand 0.35 clear, 959.3 in 960: 0.7 on the diameter as in WinGD's X92DF (skirt 919.3 in a bore of 920, Maintenance Manual 2020-10, table 3-10); the iron itself 2.3 clear, assumed
    P = [(327.2, ZB-34), (400, ZB-34, 10), (442, ZB-46, 10), (447, ZB-70), (447, ZB-96, 6), (422, ZB-112, 10), (422, ZS+62, 10), (420, ZS+48, 8), (420, ZS+4), (424, ZS), (S-14, ZS), (S, ZS+16), (S, ZB-1.5), (S-1.5, ZB-.4), (397.3, ZB-.4), (397.3, ZB+7), (395.3, ZB+9), (380, ZB+9), (378, ZB+7), (378, ZB-.4), (327.2, ZB-.4)]
    g = [lathe([(S-4.4, z-22.6), (S+9, z-22.6), (S+9, z+22.6), (S-4.4, z+22.6)], 144) for z in BANDZ]
    g += polar(cyl(26, 90, (425, 0, ZB-70)), 24)+polar(cyl(52, ZB-34.5-ZS+9, (425, 0, ZS-9), n=32), 24)                       # bolts and their spot faces, open to the lower edge so that a socket gets on
    g += [lathe([(326, z-3.2), (331.4, z-3.2), (331.4, z+3.2), (326, z+3.2)], 96) for z in (ZB-10, ZB-24)]       # rings against the rod's flange
    g += [lathe([(404.5, ZB-5), (411, ZB-5), (411, ZB+4), (404.5, ZB+4)], 120)]
    g += [lathe([(S-1.6, z-2), (S+3, z-4), (S+3, z+4), (S-1.6, z+2)], 144) for z in (ZB-140, ZB-154, ZB-168)]    # oil grooves
    g += [box(60, 90, 40, (S+12, 0, ZS)).rotate((0, 0, 90*k+45)) for k in range(4)]
    b = lathe(rnd(P), 144); ribs = polar(xz([(400, ZB-32), (448, ZB-32), (448, ZB-150), (430, ZB-150)], -7, 7), 12, 22.5)
    return cut(union(b, *ribs), g)
BANDZ = (ZB-82, ZS+82)
s.part('skirt_casting', skirt(), 'cast', 'grey iron, 308 high published')
s.part('skirt_rubbing_band', cut(lathe([(B-6.4, -22), (B-1.2, -22), (B-.35, -19), (B-.35, 19), (B-1.2, 22), (B-6.4, 22)], 144), box(40, 2, 70, (B, 0, 0)).rotate((28, 0, 0)), *[box(8, 3, 60, (B+2.4, 0, 0)).rotate((35, 0, 24*k+12)) for k in range(15)]), 'bronze')
s.part('skirt_joint_oring', oring(407.7, 5.8, 144), 'rubber'); s.part('skirt_bore_oring', oring(328.9, 5.4), 'rubber')
w = 425*2*sin(7.5); s.part('skirt_bolt_lockwire', WS := union(twist((-w/2+17, 4, 0), (w/2-17, -4, 0), 2.6, (0, 0, 3)), *[sweep([(k*(w/2-17), -4*k, 0), (k*(w/2-4), -k*21, 0), (k*(w/2+16), -k*14, 0)], 2.6, 6, n=6) for k in (1, -1)]), 'stainless')
def wired(name, body, wire, Tw, Ts, mt, note):
    """two bolts (or nuts) with a head drilled where the wire between them passes: the first and the second of the pair. Tw, Ts: where the wire and the two bolts stand"""
    for n, T_ in zip(('', '_second'), Ts): s.part(name+n, cut(body, wire.transform((np.linalg.inv(T_)@Tw)[:3])), mt, note)
def pair_bolt(r, a, z): return mat(rp(r, a, z), (180, 0, a))
wired('skirt_bolt', hexbolt(24, 84), WS, mat(rp(425*cos(7.5), 7.5, ZB-45), (0, 0, 97.5)), [pair_bolt(425, 0, ZB-34.7), pair_bolt(425, 15, ZB-34.7)], 'black_bolt', 'drilled head')

# ================================================================ rod with its foot
FB = [(x*208.8, y*150) for x in (1, -1) for y in (1, -1)]; ZF = ROD_FOOT_Z; F0, F1 = ZF+SH, ZF+162
def prod():
    P = [(0, 312), (67, 312), (69.8, 315), (69.8, F0+20), (205, F0+20), (205, F1-30), (205, F1+2, 4), (185, F1+66, 60), (184.95, 700), (185, 720), (185, 3800), (185, 3868, 70), (240, 3952, 24), (322, 3955, 8), (326.4, 3958), (326.4, ZJ-3), (323.4, ZJ), (231, ZJ), (231, Z_RT-2), (229, Z_RT), (150, Z_RT), (0, Z_RT)]
    foot = plate([(-FX+50, -210), (FX-50, -210), (FX, -160), (FX, 160), (FX-50, 210), (-FX+50, 210), (-FX, 160), (-FX, -160)], F1-F0, 4).translate((0, 0, F0))
    g = [cyl(118, Z_RT-446+5, (0, 0, 446), n=48), lathe([(58, Z_RT-26), (150, Z_RT-1.0), (150, Z_RT+9), (0, Z_RT+9), (0, Z_RT-26)][::-1], 64), cyl(92, 200, (0, 0, 300), n=40), cyl(104, 36, (0, 0, 300), n=40), cyl(109, 2.6, (0, 0, 313), n=40), tube(150, 131, 7, (0, 0, 338), n=48)]
    g += [cyl(25.02, 60, rp(281, q, ZJ-30), n=24) for q in (15, 195)]
    g += polar(cyl(43.5, 120, (281, 0, 3940), n=24), 12)+polar(cyl(94, 40, (281, 0, 3920.2), n=32), 12)
    g += [cyl(74, 400, (x, y, F0-9), n=28) for x, y in FB]+[cyl(136, 300, (x, y, F1-14), n=40) for x, y in FB]
    g += [cyl(40.02, 60, (0, y, F0-1), n=24) for y in (170, -170)]
    g += [cyl(44, 300, (-FX-9, 0, 474), 'x', n=24)]+[box(12, 130, 118, (-FX-2, 0, 460))]+[cyl(13.4, 40, (-FX-1, y, z), 'x', n=12) for y in (-30, 30) for z in (422, 498)]
    g += [box(12, 170, 70, (FX+3, 0, 450))]+[cyl(13.6, 50, rp(160, 15+60*k, Z_RT-38), n=12) for k in range(6)]
    g += [cyl(30.6, 44, (x, y*211, 440), (0, -y, 0), n=20) for x in (-120, 120) for y in (1, -1)]
    return cut(union(lathe(rnd(P), 96), foot), g)
FX = 285
s.part('piston_rod', prod(), 'ground', '370 diameter and 118 bore measured on the section')
def outline(): return poly([(-FX+50, -210), (FX-50, -210), (FX, -160), (FX, 160), (FX-50, 210), (-FX+50, 210), (-FX, 160), (-FX, -160)])
def shim(t, y):
    b = M.extrude(cut2(outline()+rrect(90, 56, 8, (FX, y)), [circ(0, 0, 143, 48)]+[circ(0, q, 42) for q in (170, -170)]+[circ(a, b, 77) for a, b in FB]+[circ(FX+30, y+14, 9)]), t); return b-lettering(f't = {t}', 11, 3).translate((FX+20, y-6, t-.8 if t > 2 else t-.5))
def cut2(a, h):
    for q in h: a = a-q
    return a
s.part('compression_shim_5', shim(5, 118), 'steel'); s.part('compression_shim_2', shim(2, -118), 'stainless')
s.part('crown_locating_dowel', cyl(25, 48, c=2, n=24), 'ground'); s.part('foot_stud_cap', cut(lathe([(0, 0), (42, 0), (42, 21), (38, 26), (0, 26)], 28), cyl(68.8, 18.4, (0, 0, -1)), box(90, 6, 10, (0, 0, 27))), 'zinc_bolt')
s.part('foot_dowel', cyl(40, 68, (0, 0, -28), c=3, n=24), 'ground')
s.part('foot_stud', stud(68, 118, 246), 'black_bolt'); s.part('foot_hydraulic_nut', hydnut(68, 78, 129), 'steel'); s.part('foot_nut_washer', tube(131, 71, 10, c=1.5), 'steel')
s.part('foot_thread_plug', cut(thread(30, 24, 3), M.extrude(hexagon(14), 20).translate((0, 0, 12))), 'steel')
s.part('rod_crown_stud', union(thread(38, 74, 4).translate((0, 0, ZJ+1)), cyl(33, 190, (0, 0, ZJ-187)), thread(42, 76, 4).translate((0, 0, 3830))), 'black_bolt', 'waisted, M42'); s.part('stud_elastic_sleeve', tube(64, 44, 50, (0, 0, 0), c=2), 'turned')
w = 281*2*sin(15); s.part('crown_stud_lockwire', WC := union(twist((-w/2+31, 5, 0), (w/2-31, -5, 0), 3, (0, 0, 3)), *[sweep([(k*(w/2-31), -5*k, 0), (k*(w/2-10), -k*37.5, 0), (k*(w/2+20), -k*33, 0)], 3, 8, n=6) for k in (1, -1)]), 'stainless')
wired('rod_crown_nut', nut(42, 36), WC, mat(rp(281*cos(15), 15, 3886), (0, 0, 105)), [pair_bolt(281, 0, 3904.6), pair_bolt(281, 30, 3904.6)], 'black_bolt', 'drilled for the wire')
# oil tube and what carries it
s.part('oil_tube', tube(76, 60, 4104-356, (0, 0, 356), c=1, n=32), 'steel', 'oil up inside, back round it: assumed')
s.part('oil_tube_spacer', cut(union(tube(86, 76.6, 44, n=28), *polar(box(20, 12, 44, (48.5, 0, 22), 1.5), 3)), cyl(6, 60, (0, 0, 22), 'y')), 'bronze'); s.part('spacer_locking_screw', cyl(5.6, 7.9, (0, 38.1, 0), 'y', n=10), 'steel')
s.part('oil_tube_seat', cut(lathe([(31, 317), (51.5, 317), (51.5, 335.5), (45.6, 335.5), (45.6, 440), (43, 443), (38.3, 443), (38.3, 354), (31, 354)], 40), tube(120, 83, 4.4, (0, 0, 372)), tube(120, 83, 4.4, (0, 0, 392))), 'bronze'); s.part('tube_seat_circlip', tube(108.4, 96, 2.4, n=40)-box(40, 8, 9, (52, 0, 0)), 'steel'); s.part('rod_spigot_oring', oring(68.6, 5.8), 'rubber')
s.part('tube_seat_oring', oring(43.8, 4), 'rubber'); s.part('tube_top_oring', oring(40.8, 5.4), 'rubber')
# spout: the piston's oil goes back from the foot's side
s.part('return_spout_flange', plate(rrect(96, 110, 14), 16, 1.5, holes=[circ(x, y, 14) for x in (36, -36) for y in (38, -38)]+[circ(0, 0, 48.8)]), 'steel'); s.part('return_spout_bolt', hexbolt(12, 40), 'zinc_bolt'); s.part('return_spout_gasket', plate(rrect(96, 110, 14), 1.2, holes=[circ(x, y, 14) for x in (36, -36) for y in (38, -38)]+[circ(0, 0, 40)]), 'gasket')
s.part('return_spout_pipe', union(sweep([(0, 0, 1), (0, 0, 74), (0, -60, 74)], 48.3, 50, 40), weld([(26*cos(a), 26*sin(a), 17) for a in range(0, 361, 20)], 6)-tube(90, 48.6, 40, (0, 0, -23.8))), 'steel')

# ================================================================ stuffing box, engine heights
# After the section on p. K-15 of the RTA96C manual V.04 (800 across, rings 370/420, 508 high with the drain skirt, 351 kg): an outer ring, split, bolted down on the block's floor from above, and in it a slim split box
# that hangs from the ring's lip by bolts and seals in the floor's bore at its lower end; from the top one dirt scraper, four pairs of sealing rings, two groups of oil scrapers, the lowest scraper. Heights are scaled from
# the section, its lower edge of the cylinder jacket on our Z 4770. The drip nose that hangs 94 below that edge is drawn on one side only: ours stands on the exhaust side, between the nuts of the rod foot and clear of the arches of the bearing cover (|y| from 232); at top dead centre the foot stays 10 below it
G0, ZT = 4813, 5165; GH = 28; RB = 341; SEAL = [5008, 5048, 5087, 5127]; OIL = [4937, 4965.2, 4862, 4890.2, 4822]; DIRT = 5156   # bottoms of the rings: seals, oil scrapers (two and two in one groove, and the lowest), dirt scraper
BZ = [4890, 4966]; BY = 280; RY, RZ = 376, 5049.6      # joint bolts of the box (y +-280) and of the outer ring (y +-376)
GBA = (22.5, 157.5, 202.5, 337.5); GSA = (0, 35, 145, 180, 215, 325)      # bolts of the ring into the floor (four as in the X92DF manual, 8.7.1), bolts of the box to the ring. A
def housing():
    P = [(188, G0), (RB-1, G0, 3), (RB-1, 4845), (264, 4862), (250, 4875), (250, 4983), (256, 4990), (309, 4990, 2), (309, R_FLOOR-.3), (249.7, R_FLOOR-.3), (249.7, 5069), (241, 5076), (241, ZT, 4), (188, ZT)]
    b = union(lathe(rnd(P), 120), *[hull(bx((-60, q*246 if q > 0 else -309, 4852), (60, 309 if q > 0 else -246, R_FLOOR-.3), 3)) ^ cyl(618, 400, (0, 0, 4800), n=120) for q in (1, -1)])
    b = b+(lathe([(222, G0-137), (255, G0-137), (265, G0+30), (222, G0+30)], 96) ^ bx((200, -66, G0-138), (300, 66, G0+29)))
    g = [tube(444, 300, GH, (0, 0, z), n=72) for z in SEAL]+[tube(444, 300, 56.3, (0, 0, z), n=72) for z in (OIL[0], OIL[2])]+[tube(444, 300, GH, (0, 0, OIL[4]), n=72), tube(438, 300, 12, (0, 0, DIRT), n=72)]
    g += [tube(2*RB+20, 2*RB-13, 8.6, (0, 0, 4822.7), n=96), tube(520, 489, 8.6, (0, 0, 5055.7), n=96), lathe([(264, G0-1), (324, G0-1), (324, 4838), (284, 4846), (268, 4836)], 96)]
    g += [cyl(19.9, 60, rp(279, a, 4985), n=14) for a in GSA]
    for q, z in ((9, OIL[0]), (9, OIL[2]), (37, OIL[0]), (37, OIL[2])): g += [aimed(cyl(13, 62, n=10), rp(210, a, z+q+3), (cos(a), sin(a), -.22)) for a in (0, 45, 135, 180, 225, 315)]      # scraped oil into the space round the box
    g += [cyl(10, 40, rp(232, a, G0-2), n=10) for a in range(20, 360, 40)]+[aimed(cyl(8, 40, n=8), rp(215, a, 5091), (cos(a), sin(a), -.5)) for a in (90, 210, 330)]
    for y in (BY, -BY):
        for z in BZ: g += [cyl(25.4, 800, (-400, y, z), 'x', n=16)]
        g += [cyl(16, 100, (-50, y, 5010), 'x', n=16)]
    return cut(b, g)
def ring_():
    P = [(250.4, R_FLOOR+.2), (250.4, 5067), (252.4, 5069), (398, 5069), (400, 5067), (400, R_FLOOR+.2), (RB-1, R_FLOOR+.2), (RB-1, 4992, 3), (312, 4992), (312, R_FLOOR+.2)]
    b = union(lathe(rnd(P), 120), *[cyl(40, 78, (q*390, 0, RZ), (q, 0, 0), n=28, c=6) for q in (1, -1)])
    g = [tube(2*RB+20, 2*RB-13, 8.6, (0, 0, 4999.7), n=96)]+[cyl(26, 60, rp(373, a, 5020), n=16) for a in GBA]+[cyl(22, 60, rp(279, a, 5020), n=14) for a in GSA]
    for q in (1, -1): g += [cyl(21.4, 800, (-400, q*RY, RZ), 'x', n=14), cyl(16, 100, (-50, q*338, RZ), 'x', n=16)]+[bx((58 if k > 0 else -230, min(q*351, q*420), 5025), (230 if k > 0 else -58, max(q*351, q*420), 5080)) for k in (1, -1)]
    return cut(b, g)
H, HR = housing(), ring_(); big = lambda x: box(900, 1800, 900, (x*450.25, 0, 5080))
for n, q in (('fuel', -1), ('exhaust', 1)): s.part(f'gland_box_half_{n}_side', H ^ big(q), 'cast'); s.part(f'gland_ring_half_{n}_side', HR ^ big(q), 'cast')
s.part('gland_flange_bolt', hexbolt(24, 88, False), 'black_bolt'); s.part('gland_flange_lock_plate', union(tube(46, 25.9, 2.2, n=20), box(21.6, 2.2, 14.9, (0, HEX(24)/2+1.6, 7.4)), box(21.6, 6, 2.2, (0, HEX(24)/2+2.6, 1.1))), 'steel')
s.part('gland_box_screw', union(hexbolt(20, 70, False), washer(20)), 'black_bolt')
s.part('gland_joint_bolt', hexbolt(24, 154), 'black_bolt'); s.part('gland_joint_nut', union(nut(24), washer(24)), 'black_bolt'); s.part('gland_joint_dowel', cyl(15.98, 96, (0, 0, -48), c=1, n=16), 'ground')
s.part('gland_ring_joint_bolt', hexbolt(20, 144), 'black_bolt'); s.part('gland_ring_joint_nut', union(nut(20), washer(20)), 'black_bolt')
s.part('gland_floor_oring', oring(RB-3.4, 6.6, 144), 'rubber'); s.part('gland_lip_oring', oring(247.4, 6.6, 144), 'rubber')
def segs(name, prof, n, mt, extra=(), slant=0):
    w = lathe(prof, 120)
    wedge = M.extrude(poly([(0, 0)]+[(330*cos(a), 330*sin(a)) for a in np.linspace(.42, 360/n-.42, 13)]), 80).translate((0, 0, -20)) if not slant else None
    b = w ^ wedge if wedge is not None else w ^ M.extrude(poly([rp(170, 0)[:2]]+[tuple(np.array(rp(330, a))[:2]) for a in np.linspace(10.4, 360/n+9.6, 13)]+[rp(170, 360/n-.8)[:2]]+[rp(178, a)[:2] for a in np.linspace(360/n-1, .2, 9)]), 80).translate((0, 0, -20))
    return s.part(name, cut(b, list(extra)) if extra else b, mt)
SG = lambda z: [(210, z+3.6), (203.4, z+3.6), (203.4, z-3.6), (210, z-3.6)]            # seat of the garter spring in the ring's back
segs('oil_scraper_segment', [(185.08, .4), (187.5, 2.6), (189.5, 9), (185.08, 10), (185.08, 12), (187.5, 13.5), (190, 20), (185.08, 21), (185.08, 23.5), (188, 27.6), (209.6, 27.6), (209.6, 18.4), (203.1, 18.4), (203.1, 9.6), (209.6, 9.6), (209.6, .4)][::-1], 4, 'bronze', [aimed(cyl(6.5, 60, n=8), rp(180, a, 7.4), (cos(a), sin(a), -.1)) for a in range(9, 90, 12)])
segs('seal_ring_lower_segment', [(185.08, .3), (209.6, .3), (209.6, 2.4), (203.1, 2.4), (203.1, 11.2), (209.6, 11.2), (209.6, 13.7), (185.08, 13.7)], 3, 'bronze', [cyl(5.4, 9, rp(196, 30, 9), n=10)]); segs('seal_ring_upper_segment', [(185.08, 14), (209.6, 14), (209.6, 16.4), (203.1, 16.4), (203.1, 25.2), (209.6, 25.2), (209.6, 27.6), (185.08, 27.6)], 3, 'bronze', [cyl(5.4, 9, rp(196, 90, 11), n=10)], slant=1)
segs('dirt_scraper_segment', [(185.08, 28), (185.08, 21), (190, 18), (190, 9), (185.08, 8), (185.08, .3), (215, .3), (215, 9.6), (203.1, 9.6), (203.1, 18.4), (212, 18.4), (212, 20.5)], 4, 'bronze')
def garter(R, d, wire, n=300, k=8):
    a = np.linspace(0, 2*np.pi*.9985, n*k+1); q = a*n; c = np.c_[(R+d/2*np.cos(q))*np.cos(a), (R+d/2*np.cos(q))*np.sin(a), d/2*np.sin(q)]; return sweep(c, wire, 0, n=5)
s.part('garter_spring', garter(207.6, 6.6, 1.7), 'stainless', '300 turns, closed on itself')
s.part('seal_segment_locating_pin', cyl(5, 9, c=.6), 'steel')
def number_plate(i): return cut(plate(rrect(150, 56, 6), 2.5, .5, holes=[circ(x, y, 5.6) for x in (66, -66) for y in (19, -19)]), lettering(f'CYL {NO(i)}', 24, 3).translate((0, 7, 1.6)), lettering('PISTON ROD  370 f7', 8, 3).translate((0, -16, 1.6)))
s.part('rod_number_plate_rivet', lathe([(0, 0), (4.6, 0), (3.6, 2.4), (0, 3.2)], 10), 'steel')

# ================================================================ placing
def moving(i):
    s.port('rod_foot', at=(0, 0, ZF), to=(0, 0, -1), with_='running', od=300, what='on the pin flat (460 along the shaft, so the joint is named by the circle that fits on it) with its shims; 4 studs M68 at (+-208.8, +-150), spigot 139.6 in the seat of 142, two dowels 40 at (0, +-170) 20 deep in the flat, oil up through the pin bore 84')
    s.port('return_spout', at=(-358, 0, 340), to=(0, 0, -1), with_='running', od=48.3, what='open end over the return cup')
    s.put('crown_forging'); s.put('crown_scorched_skin'); s.put('crown_soot_layer')
    for k in range(4): s.put('lifting_thread_plug', at=rp(358, 47.5+90*k, bowl(358)-33))
    for k, z in enumerate(RINGZ):
        s.put('ring_groove_upper_hardfacing', at=(0, 0, z)); s.put('ring_groove_lower_hardfacing', at=(0, 0, z))
        s.put(['piston_ring_top_relieved', 'piston_ring_gas_tight', 'piston_ring_grooved', 'piston_ring_grooved'][k], at=(0, 0, z), rot=(0, 0, [235, 55, 145, 325][k]+7*i))
    s.put('crown_joint_oring', at=(0, 0, ZJ+2.6)); s.put('crown_joint_outer_oring', at=(0, 0, ZJ+2.6))
    s.put('outer_jet_plate')
    for a in range(18): s.put('jet_plate_screw', at=rp(387.5, 10+20*a, Z_OP-10), rot=(180, 0, 0))
    for n, J, z, nm in ((N_OUT, JO, Z_OP, 'outer_jet'), (N_MID, JM, Z_DR, 'inner_jet_long'), (N_IN, JI, Z_DR, 'inner_jet_short'), (N_C, JC, Z_DR, 'inner_jet_short')):
        for a in range(n): q = 360*a/n; s.put(nm, at=rp(jet_at(J, z), q, z), to=((J[1][0]-J[0][0])*cos(q), (J[1][0]-J[0][0])*sin(q), J[1][1]-J[0][1]))
    s.put('jet_drum_pan'); s.put('inner_jet_plate')
    for a in range(12):
        s.put('inner_jet_plate_screw', at=rp(186, 30*a, Z_DR)); q = 15+30*a; s.put('drum_feed_sleeve', at=rp(191, q, 4090), to=(cos(q), sin(q), 0))
        for r in (201, 237): s.put('feed_sleeve_oring', at=rp(r-.2, q, 4090), to=(cos(q), sin(q), 0))
    for a in range(6): s.put('drum_leg_bolt', at=rp(160, 15+60*a, Z_RT+30.3))
    if i == 8:
        s.put('cooling_oil_pool_outer'); s.put('cooling_oil_pool_drum')
        for n, J, z, nm in ((N_OUT, JO, Z_OP, 'outer'), (N_MID, JM, Z_DR, 'inner_slanted'), (N_IN, JI, Z_DR, 'inner_ring'), (N_C, JC, Z_DR, 'centre')):
            for a in range(n): q = 360*a/n; s.put(f'cooling_oil_jet_{nm}', at=rp(jet_at(J, z), q, z), to=((J[1][0]-J[0][0])*cos(q), (J[1][0]-J[0][0])*sin(q), J[1][1]-J[0][1]))
    # skirt
    s.put('skirt_casting'); s.put('skirt_joint_oring', at=(0, 0, ZB-2.2))
    for z in (ZB-10, ZB-24): s.put('skirt_bore_oring', at=(0, 0, z))
    for z, q in zip(BANDZ, (20, 200)): s.put('skirt_rubbing_band', at=(0, 0, z), rot=(0, 0, q))
    for a in range(24): s.put('skirt_bolt_second' if a % 2 else 'skirt_bolt', T=pair_bolt(425, 15*a, ZB-34.7))
    for a in range(12): q = 7.5+30*a; s.put('skirt_bolt_lockwire', at=rp(425*cos(7.5), q, ZB-45), rot=(0, 0, q+90))
    # rod
    s.put('piston_rod')
    for a in range(12): s.put('rod_crown_stud', at=rp(281, 30*a)); s.put('stud_elastic_sleeve', at=rp(281, 30*a, 3905)); s.put('rod_crown_nut_second' if a % 2 else 'rod_crown_nut', T=pair_bolt(281, 30*a, 3904.6))
    for a in range(6): q = 15+60*a; s.put('crown_stud_lockwire', at=rp(281*cos(15), q, 3886), rot=(0, 0, q+90))
    s.put('oil_tube'); s.put('oil_tube_seat'); s.put('tube_seat_oring', at=(0, 0, 374.2)); s.put('tube_seat_oring', at=(0, 0, 394.2)); s.put('tube_seat_circlip', at=(0, 0, 313.2)); s.put('rod_spigot_oring', at=(0, 0, 341.5)); s.put('crown_locating_dowel', at=rp(281, 15, ZJ-24)); s.put('crown_locating_dowel', at=rp(281, 195, ZJ-24)); s.put('tube_top_oring', at=(0, 0, Z_RT+32.6))
    for k in range(5): z = 780+720*k; s.put('oil_tube_spacer', at=(0, 0, z), rot=(0, 0, 40*k)); s.put('spacer_locking_screw', at=(0, 0, z+22), rot=(0, 0, 40*k))
    s.put('compression_shim_5', at=(0, 0, ZF+.3)); s.put('compression_shim_2', at=(0, 0, ZF+5.6))
    for q in (170, -170): s.put('foot_dowel', at=(0, q, F0))
    for x, y in FB: s.put('foot_stud', at=(x, y, F1-14)); s.put('foot_nut_washer', at=(x, y, F1-13.8)); s.put('foot_hydraulic_nut', at=(x, y, F1-3.6)); s.put('foot_stud_cap', at=(x, y, F1+86.8))
    for x in (-120, 120):
        for y in (1, -1): s.put('foot_thread_plug', at=(x, y*184, 440), to=(0, y, 0))
    with s.frame(T=aim((-FX+4, 0, 460), (-1, 0, 0))):
        s.put('return_spout_gasket'); s.put('return_spout_flange', at=(0, 0, 1.4)); s.put('return_spout_pipe', at=(0, 0, 1.4))
        s.many('return_spout_bolt', [mat((x, y, 17.6)) for x in (36, -36) for y in (38, -38)])
    with s.frame(T=aim((FX-2.8, 0, 450), (1, 0, 0))):
        s.put(s.part(f'rod_number_plate_{i+1}', number_plate(i), 'stainless'))
        for x in (66, -66):
            for y in (19, -19): s.put('rod_number_plate_rivet', at=(x, y, 2.4))
def still(i):
    s.port('gland_flange', at=(0, 0, R_FLOOR), to=(0, 0, -1), with_='block', od=2*RB-2, what='flange on top of the floor; 4 bolts M24 from above, 50 deep into the floor on radius 373 at 22.5, 157.5, 202.5 and 337.5 degrees; bore 682 down to Z 4812')
    for n in ('fuel', 'exhaust'): s.put(f'gland_box_half_{n}_side'); s.put(f'gland_ring_half_{n}_side')
    for z in (4827, 5004): s.put('gland_floor_oring', at=(0, 0, z))
    s.put('gland_lip_oring', at=(0, 0, 5060))
    for a in GBA: T = mat(rp(373, a, 5069.2), (0, 0, a)); s.put('gland_flange_lock_plate', T=T); s.put('gland_flange_bolt', T=T@mat((0, 0, 2.3)))
    for a in GSA: s.put('gland_box_screw', T=mat(rp(279, a, 5069.2+3.4)))
    for y in (BY, -BY):
        for k, z in enumerate(BZ): e = 1 if k % 2 else -1; s.put('gland_joint_bolt', at=(64.6*e, y, z), to=(e, 0, 0)); s.put('gland_joint_nut', at=(-60.3*e, y, z), to=(-e, 0, 0))
        s.put('gland_joint_dowel', at=(0, y, 5010), to=(1, 0, 0))
    for q in (1, -1): s.put('gland_ring_joint_bolt', at=(61.8*q, q*RY, RZ), to=(q, 0, 0)); s.put('gland_ring_joint_nut', at=(-58.3*q, q*RY, RZ), to=(-q, 0, 0)); s.put('gland_joint_dowel', at=(0, q*338, RZ), to=(1, 0, 0))
    for k, z in enumerate(OIL+[DIRT]):
        a = 17*k+5*i
        for j in range(4): s.put('oil_scraper_segment' if z != DIRT else 'dirt_scraper_segment', at=(0, 0, z), rot=(0, 0, a+90*j))
        s.put('garter_spring', at=(0, 0, z+14), rot=(0, 0, a+30))
    for k, z in enumerate(SEAL):
        a = 17*k+5*i
        for j in range(3): s.put('seal_ring_lower_segment', at=(0, 0, z), rot=(0, 0, a+120*j)); s.put('seal_ring_upper_segment', at=(0, 0, z), rot=(0, 0, a+60+120*j))
        s.put('garter_spring', at=(0, 0, z+6.8), rot=(0, 0, a+40)); s.put('garter_spring', at=(0, 0, z+20.8), rot=(0, 0, a+170)); [s.put('seal_segment_locating_pin', at=rp(196, a+30+120*q, z+9.4)) for q in range(3)]
# ================================================================ what the cutter has touched; the rest keeps the skin of the mould or of the forge
def skin():
    ringy = lambda r0, r1, z0, z1: tube(2*r1, 2*r0, z1-z0, (0, 0, z0), n=96)
    G = [ringy(180, 224, G0-2, ZT+2), ringy(RB-12, RB+4, G0-2, 4847), ringy(248, 251.5, 5027, 5070), ringy(248, 311, R_FLOOR-2, R_FLOOR+1), ringy(180, 262, G0-1.5, G0+1.5), ringy(180, 242, ZT-1.5, ZT+1.5), box(5, 900, 500, (0, 0, 5000))]+[cyl(4, 400, (0, 0, 0), n=6)][:0]
    R = [ringy(248, 252, 5025, 5072), ringy(RB-4, RB+4, 4990, R_FLOOR), ringy(248, 404, R_FLOOR-1.4, R_FLOOR+1.6), ringy(248, 404, 5067.6, 5071), ringy(398.6, 402, 5025, 5072), box(5, 900, 200, (0, 0, 5030))]
    for n in ('fuel', 'exhaust'): s.machined(f'gland_box_half_{n}_side', *G); s.machined(f'gland_ring_half_{n}_side', *R)
    s.machined('skirt_casting', ringy(B-14, B+4, ZS+14, ZB+2), ringy(320, 400, ZB-3, ZB+11), ringy(320, 336, ZB-36, ZB+11), ringy(B-20, B+4, ZS-1.5, ZS+1.5), *[cyl(48, 6, rp(425, 15*k, ZB-37.5), n=24) for k in range(24)])
    s.machined('crown_forging', ringy(B-60, RC+4, ZB-2, T-13), ringy(228, 334, ZJ-4, ZJ+5))
    s.machined('piston_rod', box(2*FX+9, 480, F1-F0+20, (0, 0, (F0+F1)/2)), ringy(186, 330, 3925, ZJ+16), cyl(121, 3800, (0, 0, F0-4), n=48))
skin()
if __name__ == '__main__':
    import time; t = time.time()
    for i in range(N):
        with s.frame(at=(0, CYL[i], zx(i)), cyl=i+1): moving(i)
        with s.frame(at=(0, CYL[i], 0), cyl=i+1): still(i)
    s.drill(skip=('foot_dowel', 'crown_locating_dowel', 'spacer_locking_screw'), axes={'jet_plate_screw': (10, -20, .2), 'inner_jet_plate_screw': (12, -24, .2)}); broken(s, {r'skirt_casting|piston_rod': 1.5, r'gland_(box|ring)_half.*': 1, r'(outer|inner)_jet_plate|jet_drum_pan|return_spout_flange': .8}); s.save(); rho = dict(crown_forging=7.85, skirt_casting=7.2, piston_rod=7.85, gland_box_half_fuel_side=7.2, gland_box_half_exhaust_side=7.2, gland_ring_half_fuel_side=7.2, gland_ring_half_exhaust_side=7.2, oil_scraper_segment=8.8)
    for k, r in rho.items(): v, f = s.P[k][:2]; print(k, round(abs(np.einsum('ij,ij->i', v[f[:, 0]].astype(float), np.cross(v[f[:, 1]].astype(float), v[f[:, 2]]))).sum()*0+np.einsum('ij,ij->i', v[f[:, 0]].astype(float), np.cross(v[f[:, 1]].astype(float), v[f[:, 2]])).sum()/6e6*r), 'kg', len(f), 'tri')
    print(sorted(((len(s.P[k][1]), k) for k in s.P), reverse=True)[:12], round(time.time()-t, 1), 's')
