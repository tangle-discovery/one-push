"""Four large axial-turbine turbochargers, built once and placed four times. Ports, seat, axis: layout.py. Everything inside them is ASSUMED: general practice for this class
(axial turbine, inboard plain bearings, radial compressor with vaned diffuser); no maker's drawing of the inside was opened.
Local frame: origin on the rotor axis at (TC_X, TC_Y, TC_Z), axis along Y. Air comes in at -Y, gas at +Y. Seen from the compressor the rotor turns so that the air leaves the scroll downward at +X."""
import os, sys, time; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kit import *; from layout import *
s = Sub('turbo'); pi = math.pi
ZG = lambda z: z-TC_Z                                   # layout height -> local
SEAT = ZG(TC_SEAT_Z); UP0 = ZG(TC_GAS_OUT['z']); UP1 = ZG(12600)
Yax = lambda b: b.rotate((-90, 0, 0))                   # (x, y, z) -> (x, z, -y): a turned part's own axis onto the rotor axis
def L(prof, n=None, deg=360): return Yax(lathe(prof, n, deg))         # turned about the rotor axis from (r, y)
FS, TS = -187., -850.                                   # the compressor half and the turbine half are drawn about their own zeros and stand here along the axis: the maker's outline puts the end of the silencer at -2323 and the gas outlet at 0
GY = 850                                                # the outlet's middle in the turbine half's own measure
BASE = {'+y': (-90, 0, 0), '-y': (90, 0, 0), 'r': (0, 90, 0), 'in': (0, -90, 0), 'x': (0, 0, 0)}
def RY(n, r, y, a0=0, d='+y', span=360, roll=0):
    """n matrices round the rotor axis, angle from +X towards +Z; the part's +Z looks along d ('r' outward)"""
    return [mat(rot=(0, -(a0+span*i/n), 0))@mat((r, y, 0), BASE[d])@mat(rot=(0, 0, roll)) for i in range(n)]
def at_(a, r, y): return (r*cos(a), y, r*sin(a))
def puts(name, Ts):
    for T in Ts: s.put(name, T=T)
def loft(R):
    """closed solid through equal rings of points"""
    R = [np.asarray(r, float) for r in R]; K = len(R[0]); d = R[1].mean(0)-R[0].mean(0); c = R[0]-R[0].mean(0); nn = np.cross(c, np.roll(c, -1, 0)).sum(0)
    if nn@d < 0: R = [r[::-1] for r in R]
    F = []; i = np.arange(K); j = (i+1) % K
    for a in range(len(R)-1): F += [np.c_[a*K+i, a*K+j, (a+1)*K+j], np.c_[a*K+i, (a+1)*K+j, (a+1)*K+i]]
    def cap(r):
        q = r-r.mean(0); w = np.cross(q, np.roll(q, -1, 0)).sum(0); w /= np.linalg.norm(w); u = np.cross(w, (.3, .5, .81)); u /= np.linalg.norm(u); return np.array(m3.triangulate([np.c_[q@u, q@np.cross(w, u)]]))
    F += [cap(R[0])[:, ::-1], cap(R[-1])+(len(R)-1)*K]; return solid(np.concatenate(R), np.concatenate(F))
def foil(c, b1, b2, t, n=10):
    """aerofoil outline: axial chord c, metal angles b1 -> b2 (degrees from axial), thickness t. Points (axial, tangential), mid chord at 0"""
    u = (1-np.cos(np.linspace(0, pi, n)))/2; a = np.radians(b1+(b2-b1)*u); y = np.r_[0, np.cumsum(np.diff(u)*(np.tan(a[1:])+np.tan(a[:-1]))/2)]*c; y -= y.mean(); th = t*(2.6*np.sqrt(u)*(1-u)**.75*.62+.06); m = np.tan(a); l = np.sqrt(1+m*m); X = u*c-c/2
    return np.r_[np.c_[X-m/l*th/2, y+th/l/2], np.c_[X+m/l*th/2, y-th/l/2][::-1]]
def torus(r, d, n=96, k=10): t = np.linspace(0, 2*pi, n+1)[:-1]; a = np.arange(k)*2*pi/k; V = np.concatenate([np.c_[(r+d/2*np.cos(a))*np.cos(q), d/2*np.sin(a), (r+d/2*np.cos(a))*np.sin(q)] for q in t]); i = np.arange(k); j = (i+1) % k; F = []; [F.extend([np.c_[u*k+i, ((u+1) % n)*k+i, ((u+1) % n)*k+j], np.c_[u*k+i, ((u+1) % n)*k+j, u*k+j]]) for u in range(n)]; return solid(V, np.concatenate(F))
def bolts(d, Ts, Lg, m='zinc_bolt', nutside=None):
    s.bolted(d, Ts, L=Lg, mat_=m)
    if nutside is not None: n = s.kind(f'nut_m{d}', lambda: nut(d), m); puts(n, [T@mat((0, 0, -nutside), (180, 0, 0)) for T in Ts])

# ================================================================ ROTOR
def rotor():
    shaft = L([(r_, y+FS) for r_, y in [(0, -1150), (32, -1150), (36, -1146), (36, -1078), (69, -1072), (69, -730.9), (74, -730.9), (74, -668), (80, -664), (80, -456), (96, -451), (96, -418), (88, -396)]]+[(r_, y+TS) for r_, y in [(88, 860), (96, 890), (96, 915), (85, 920), (85, 1098), (100, 1101), (100, 1122), (130, 1132), (130, 1190), (60, 1190), (60, 1214), (0, 1214)]], 64)
    s.part('rotor_shaft', cut(shaft, *[cyl(17.3, 60, (0, 0, -150), n=14).transform((T@mat((0, 0, 0)))[:3]) for T in RY(10, 98, 1296+TS, 0, '+y')], *[cyl(12, 24, (0, 0, 0), n=12).transform((T@mat((0, 0, -8)))[:3]) for T in RY(2, 20, -1150+FS, 0, '-y')]), 'ground'); s.put('rotor_shaft')
    with s.frame(at=(0, FS, 0)):
        hub = lambda t: (95+315*(1-math.cos(t*pi/2)), -1060+282*math.sin(t*pi/2)); shr = lambda t: (285+125*(1-math.cos(t*pi/2)), -1060+224*math.sin(t*pi/2))
        wrap = lambda t: 36.5*(1-(1-t)**4)+19.3*t**3
        body = L([(68.95, -1074), (95, -1074)]+[hub(t) for t in np.linspace(0, 1, 15)]+[(410, -764), (300, -752), (182, -736), (178, -731), (68.95, -731)], 64)
        def blade(t0):
            ts = np.linspace(t0, 1, 15); vs = np.linspace(0, 1, 5); R = []
            for side in (1, -1):
                g = []
                for t in ts:
                    (rh, yh), (rs, ys) = hub(t), shr(t); k = -5/math.hypot(rs-rh, ys-yh); row = []
                    for v in vs: w = k if v == 0 else v; r, y = rh+w*(rs-rh), yh+w*(ys-yh); th = (8-5*v)*(.45 if t in (ts[0],) else 1); q = -wrap(t)+side*math.degrees(th/2/r); row.append((r*cos(q), y, r*sin(q)))
                    g.append(row)
                R.append(np.array(g))
            n, k = len(ts), len(vs); V = np.concatenate([R[0].reshape(-1, 3), R[1].reshape(-1, 3)]); F = []; o = n*k; ix = lambda a, b, q: q*o+a*k+b
            for a in range(n-1):
                for b in range(k-1): F += [(ix(a, b, 0), ix(a, b+1, 0), ix(a+1, b+1, 0)), (ix(a, b, 0), ix(a+1, b+1, 0), ix(a+1, b, 0)), (ix(a, b, 1), ix(a+1, b+1, 1), ix(a, b+1, 1)), (ix(a, b, 1), ix(a+1, b, 1), ix(a+1, b+1, 1))]
            per = [(a, 0) for a in range(n)]+[(n-1, b) for b in range(1, k)]+[(a, k-1) for a in range(n-2, -1, -1)]+[(0, b) for b in range(k-2, 0, -1)]
            for (a, b), (c, d) in zip(per, per[1:]+per[:1]): F += [(ix(a, b, 0), ix(c, d, 0), ix(c, d, 1)), (ix(a, b, 0), ix(c, d, 1), ix(a, b, 1))]
            return solid(V, np.array(F))
        A, B = blade(0), blade(.3); n = 13
        s.part('compressor_wheel', union([body]+[A.rotate((0, 360*i/n, 0)) for i in range(n)]+[B.rotate((0, 360*(i+.5)/n, 0)) for i in range(n)]), 'turned'); s.put('compressor_wheel')
        s.part('compressor_wheel_nose_nut', cut(L([(34.4, -1075), (94, -1075), (92, -1105), (78, -1140), (50, -1165), (24, -1172), (24, -1152), (34.4, -1149)], 48), *[cyl(14, 40, n=12).transform((T@mat((0, 0, -30)))[:3]) for T in RY(6, 84, -1112, 0, 'r')]), 'stainless'); s.put('compressor_wheel_nose_nut')
        s.part('nose_nut_lock_plug', L([(0, -1180), (16, -1180), (23, -1174), (23, -1153), (0, -1153)], 20), 'brass'); s.put('nose_nut_lock_plug')
    with s.frame(at=(0, TS, 0)):
        # turbine disc, blades
        N_ = 46; ft = [(-17, 40), (-17, 34), (-11, 30), (-16, 24), (-9, 19), (-13, 13), (-6, 7), (6, 7), (13, 13), (9, 19), (16, 24), (11, 30), (17, 34), (17, 40)]     # fir tree, radial height from r = 225
        root = lambda g: Yax(M.extrude(poly([(x+np.sign(x)*g, y+(0 if y > 7 else -g)) for x, y in ft]), 78)).rotate((0, 0, 0))
        def slot(g): return M.extrude(poly([(x+math.copysign(g, x), 225+y-(g if y < 8 else 0)+(4 if y > 39 and g else 0)) for x, y in ft]), 78 if not g else 100).rotate((90, 0, 0)).translate((0, 1289 if not g else 1300, 0))      # root radial along +Z
        disc = L([(60, 1190), (128, 1190), (128, 1206), (150, 1214), (205, 1222), (222, 1210), (263, 1210), (263, 1290), (222, 1290), (205, 1276), (150, 1284), (110, 1296), (0, 1296), (0, 1230), (60, 1230)], 92)
        s.part('turbine_disc', cut(disc, *[cyl(20.6, 130, (0, 0, -120), n=14).transform(T[:3]) for T in RY(10, 98, 1300, 0, '+y')], *[slot(.15).rotate((0, 360*i/N_, 0)) for i in range(N_)]), 'forged'); s.put('turbine_disc')
        secs = []
        for v in np.linspace(0, 1, 7):
            r = 266+v*170; f = foil(74-16*v, 48-62*v, -52-10*v, 15-10*v); secs.append(np.array([(q*1.0, 1250+p, r) for p, q in f]))
        bl = union(loft(secs), slot(0) ^ box(60, 78, 60, (0, 1250, 245)), box(35, 78, 7, (0, 1250, 267), 1))
        s.part('turbine_blade', bl-torus(400, 9.4, 120, 8).translate((0, 1250, 0)), 'hot_steel'); puts('turbine_blade', [mat(rot=(0, 360*i/N_, 0)) for i in range(N_)])
        s.part('turbine_blade_damping_wire', torus(400, 8.6, 120, 8), 'stainless'); s.put('turbine_blade_damping_wire', at=(0, 1250, 0))
        s.part('blade_locking_strip', box(20, 1.6, 16, (0, 0, 0), .4), 'steel'); puts('blade_locking_strip', [mat(rot=(0, 360*i/N_, 0))@mat((0, y, 236)) for i in range(N_) for y in (1211-2.2, 1289+2.2)])
        s.part('turbine_disc_bolt', union(capscrew(20), cyl(20, 145, (0, 0, -145), n=14)), 'black_bolt'); puts('turbine_disc_bolt', RY(10, 98, 1296, 0, '+y'))
        s.part('disc_balancing_weight', box(18, 10, 12, (0, 0, 0), 2), 'steel'); puts('disc_balancing_weight', [mat(rot=(0, -a, 0))@mat((176, 1282.5+4, 0)) for a in (20, 47, 171)])

# ================================================================ COMPRESSOR CASING
def compressor():
    # q: 0 at the tongue, 1 where the scroll leaves the full turn; a section is a superellipse in (r, y)
    P0, P1 = -62., -360.; K = 40; th = np.arange(K)*2*pi/K
    def ring_(rc, yc, a, b, n): c, s_ = np.cos(th), np.sin(th); return rc+a*np.sign(c)*abs(c)**(2/n), yc+b*np.sign(s_)*abs(s_)**(2/n)
    def sec(q, w):
        ro = 632+208*q**.8; ri = 584-137*min(1, q*2.2)**.8; yf = -850-375*q**.75; yb = -785.; return ring_((ro+ri)/2, (yf+yb)/2, (ro-ri)/2+w, (yb-yf)/2+w, 3.6-.6*q)
    def scroll(w, k0, zend):
        R = []
        for i in range(-k0, 41):
            q = i/40; p = P0+(P1-P0)*q; r, y = sec(max(0, q), w); R.append(np.c_[r*cos(p), y, r*sin(p)])
        I = lambda z, xs, ys: np.interp(z, xs, ys)
        for z in list(range(-80, -960, -80))+[zend]:
            u = -z; k = [0, 100, 200, 300, 400, 600, 800, 964, 1000]; xi = I(u, k, [447, 440, 405, 345, 300, 262, 240, 235, 235]); xo = I(u, k, [840, 842, 845, 848, 850, 853, 855, 855, 855]); yb = I(u, [0, 480, 850, 1000], [-785, -785, -690, -690]); yf = I(u, [0, 200, 800, 1000], [-1225, -1232, -1310, -1310]); n = I(u, [0, 700], [3.0, 2.0])
            x, y = ring_((xo+xi)/2, (yf+yb)/2, (xo-xi)/2+w, (yb-yf)/2+w, n); R.append(np.c_[x, y, np.full(K, float(z))])
        return loft(R)
    outer, inner = scroll(22, 1, -950.), scroll(0, 0, -990.); A = TC_AIR_OUT; ex, ey = A['x']-TC_X, A['y']-FS
    barrel = L([(402, -1277), (470, -1277), (470, -1250), (446, -1240), (446, -872), (402, -872)], 96)
    rear = L([(598, -764), (690, -764), (690, -725.4), (598, -725.4)], 96); fg = flange(A['od'], A['id'], 40, A['pcd'], A['n'], A['d']).rotate((180, 0, 0)).translate((ex, ey, SEAT))
    ribs = []
    for q in (.08, .20, .32, .44, .56, .68, .80, .92):      # cast ribs that follow the scroll section
        p = P0+(P1-P0)*q; r, y = sec(q, 38); r2, y2 = sec(q, 10); ribs.append(M.extrude(poly(np.c_[r, y]), 22)-M.extrude(poly(np.c_[r2, y2]), 30).translate((0, 0, -4))); ribs[-1] = ribs[-1].translate((0, 0, -11)).rotate((0, -p, 0))
    ribs = [b ^ L([(440, -1300), (900, -1300), (900, -766), (440, -766)], 64) for b in ribs]
    fat = scroll(37, 0, -950.); ribs += [fat ^ box(2000, 900, 20, (900, -1000, z)) for z in (-250, -480, -700)]
    boss = [cyl(190, 80, (0, 0, 10), c=3).transform((T@mat((0, 0, -50)))[:3]) for T in RY(1, 862, -1000, 20, 'r')]+[cyl(70, 60, (0, 0, -52), n=24, c=2).transform(aim((878, y, -590), (1, 0, 0))[:3]) for y in (-1070, -960)]+[cyl(90, 60, n=24).transform((T@mat((0, 0, -40)))[:3]) for T in RY(1, 868, -1000, 90, 'r')+RY(1, 830, -1010, 150, 'r')]
    lug = [yz(poly([(-60, 0), (60, 0), (34, 90), (-34, 90)], [circ(0, 50, 46)]), -16, 16, 2).rotate((0, 0, 90)).translate((0, 0, r)).rotate((0, 90-a, 0)).translate((0, -930, 0)) for a, r in ((62, 818), (118, 790))]
    lug = [g for g in lug]
    cas = cut(union(outer, barrel, rear, fg, *ribs, *boss, *lug), inner, cyl(110, 200, (0, 0, -150)).transform(RY(1, 902, -1000, 20, 'r')[0][:3]), L([(300, -871.9), (598, -871.9), (598, -700), (300, -700)], 96), L([(0, -1300), (402, -1300), (402, -800), (0, -800)], 96), cyl(A['id'], 60, (ex, ey, SEAT-1)),
              *[cyl(24, 60, n=14).transform((T@mat((0, 0, -50)))[:3]) for T in RY(24, 655, -727, 7.5, '+y')])
    cas = max(cas.decompose(), key=lambda q: q.volume()); s.part('compressor_volute_casing', cas, 'cast_paint'); s.put('compressor_volute_casing')
    s.part('compressor_insert_wall', L([(318, -1274), (398, -1274), (398, -1236), (372, -1232), (372, -935), (398, -910), (398, -871.6), (430, -871.6), (562, -871.6), (566, -867), (566, -838)]+[(285+125*(1-math.cos(t*pi/2))+1.5*cos(90*t)*1.0, -1060+224*math.sin(t*pi/2)-1.8) for t in np.linspace(1, 0, 13)]+[(290, -1150), (298, -1215)], 96), 'turned'); s.put('compressor_insert_wall')
    s.part('diffuser_back_ring', L([(424, -780), (566, -780), (580, -776), (580, -764), (424, -764)], 96), 'turned'); s.put('diffuser_back_ring')
    v = foil(118, 10, -14, 15, 9); s.part('diffuser_vane', M.extrude(poly(v), 57.2), 'turned')
    puts('diffuser_vane', [mat(rot=(0, -360*i/23, 0))@mat((496, -780.2, 0), (90, 0, 0))@mat(rot=(0, 0, 58)) for i in range(23)])
    s.part('compressor_back_wall', union(L([(182.5, -729), (300, -748.5), (411, -760.6), (430, -763.4), (596, -763.4), (596, -742), (520, -738), (420, -722), (330, -712), (210, -700), (112, -700), (112, -716), (182.5, -716)], 96), *[box(260, 26, 38, (0, -722, 0)).translate((430, 0, 0)).rotate((0, 30*i, 0)) ^ L([(200, -745), (594, -745), (594, -700.4), (200, -700.4)], 64) for i in range(12)]), 'cast'); s.put('compressor_back_wall')
    s.part('wheel_back_labyrinth', L([(76, -716.5), (111, -716.5), (111, -676), (84, -676)]+sum([[(84, -680-8*i), (74.4, -681-8*i), (74.4, -682-8*i), (84, -683-8*i)] for i in range(4)], [])+[(84, -712), (76, -713)], 64), 'bronze'); s.put('wheel_back_labyrinth')
    bolts(16, RY(12, 160, -700, 15, '+y'), 14)
    bolts(24, RY(24, 655, -690+.5, 7.5, '+y'), 70)
    bolts(20, RY(24, 436, -1300, 7.5, '-y'), 45)
    T = RY(1, 902.4, -1000, 20, 'r')[0]; s.part('volute_inspection_cover', union(cyl(186, 18, c=2), box(120, 12, 16, (0, 0, 22), 2), box(12, 120, 16, (0, 0, 22), 2)), 'cast_paint'); s.part('volute_inspection_gasket', tube(184, 112, 1.6), 'gasket'); s.put('volute_inspection_gasket', T=T); s.put('volute_inspection_cover', T=T@mat((0, 0, 1.8))); bolts(12, [T@mat((0, 0, 20))@q for q in ring(8, 78, a0=22.5)], 40)
    # air outlet: gasket and bolts hang through both flanges (the mating one belongs to air, 40 thick assumed)
    s.part('air_outlet_gasket', tube(680, 622, 2.4), 'gasket'); s.put('air_outlet_gasket', at=(ex, ey, SEAT-2.65)); puts(s.kind('nut_m24_black', lambda: nut(24), 'black_bolt', 'air_outlet_flange_nut'), [mat((ex, ey, SEAT+40.3))@q for q in ring(20, A['pcd']/2, a0=9)])
    s.part('volute_drain_plug', union(M.extrude(hexagon(46), 24), cyl(56, 6), cyl(33, 20, (0, 0, -20))), 'brass'); s.put('volute_drain_plug', T=mat(at_(-100, 690, -835))@mat(rot=(0, 100, 0))@mat(rot=(0, 90, 0)))
    s.part('volute_blank_plug', union(cyl(110, 22, c=2), M.extrude(hexagon(60), 26).translate((0, 0, 20))), 'steel'); s.put('volute_blank_plug', T=RY(1, 888.5, -1000, 90, 'r')[0])

# ================================================================ INTAKE SILENCER
def silencer():
    nd, p0, dp = 10, -1412, -66
    rear = L([(319, -1278), (470, -1278), (470, -1300), (372, -1300), (366, -1312), (366, -1334), (846, -1334), (850, -1338), (850, -1352), (846, -1356), (352, -1356), (330, -1330), (319, -1300)], 96)
    gus = [bx((366, -1336, -5), (560, -1300, 5)) for _ in range(1)]; g = [yz(poly([(-1336, 366), (-1301, 366), (-1301, 380), (-1332, 610), (-1336, 610)]), -5, 5).rotate((0, 15*i, 0)) for i in range(24)]
    s.part('silencer_rear_wall', cut(union(rear, *g), *[cyl(21, 30, n=14).transform((T@mat((0, 0, -26)))[:3]) for T in RY(24, 436, -1299, 7.5, '-y')], *[cyl(22, 40, n=14).transform((T@mat((0, 0, -30)))[:3]) for T in RY(8, 640, -1330, 22.5, '+y')]), 'cast_paint'); s.put('silencer_rear_wall')
    for i in range(nd):
        y = p0+dp*i; ri = 420-13*i; w = []; ro = 806
        for r_, dy in ((ri, 34), (ri+10, 22), (ri+28, 9), (ri+56, 0)): w.append((r_, y+dy))
        prof = w+[(ro, y), (ro, y+3), (ri+57, y+3)]+[(a+2, b+3) for a, b in w[::-1][1:]]
        s.part(f'silencer_disc_{i+1}', L(prof, 80), 'galv'); s.put(f'silencer_disc_{i+1}')
    fs = CS.circle(792, 128)-CS.circle(486, 96); a = 21.6; wedge = poly([(0, 0), (1000*cos(a), 1000*sin(a)), (1000*cos(a), -1000*sin(a))]); fs = fs ^ wedge
    felt = M.extrude(fs, 13.); s.part('silencer_felt_segment', union(plate(fs, 11, 3)), 'lagging')
    s.part('felt_retaining_mesh', M.extrude(fs.offset(-12)-CS.batch_boolean([circ(x+(j % 2)*17, y_*15, 21, 6) for j, y_ in enumerate(range(-22, 23)) for x in range(500, 790, 34)], m3.OpType.Add) , 1.2), 'galv')
    for i in range(nd):
        y = p0+dp*i
        for T in RY(8, 0, y+3.2, 0, '+y'): s.put('silencer_felt_segment', T=T); s.put('felt_retaining_mesh', T=T@mat((0, 0, 11.2)))
        for T in RY(8, 0, y-.2, 0, '-y'): s.put('silencer_felt_segment', T=T); s.put('felt_retaining_mesh', T=T@mat((0, 0, 11.2)))
    s.part('silencer_spoke', union(box(270, 62.4, 4, (640, 34.4-3, 0)), cyl(40, 62.4, (640, .2, 0), 'y', n=20))-cyl(21, 90, (640, -9, 0), 'y', n=14), 'galv')
    for i in range(nd-1):
        puts('silencer_spoke', [mat((0, p0+dp*(i+1)+3, 0), (0, -45*k-22.5, 0)) for k in range(8)])
    s.part('silencer_front_spacer', tube(40, 21, 52.5), 'galv'); puts('silencer_front_spacer', RY(8, 640, p0+3.2, 22.5, '+y'))
    yl = p0+dp*(nd-1); s.part('silencer_end_spacer', tube(40, 21, yl-(-2086)-.6), 'galv'); puts('silencer_end_spacer', RY(8, 640, -2085.7, 22.5, '+y'))
    s.part('silencer_tie_rod', union(cyl(20, 806, (0, 0, 28), n=16), thread(20, 34).translate((0, 0, -6)), thread(20, 34).translate((0, 0, 830))), 'steel'); puts('silencer_tie_rod', RY(8, 640, -2130, 22.5, '+y'))
    n20 = s.kind('nut_m20', lambda: nut(20), 'zinc_bolt'); w20 = s.kind('washer_m20', lambda: washer(20), 'zinc_bolt')
    puts(w20, RY(8, 640, -1333.6, 22.5, '+y')+RY(8, 640, -2112.5, 22.5, '-y')); puts(n20, RY(8, 640, -1330.2, 22.5, '+y')+RY(8, 640, -2115.8, 22.5, '-y'))
    # end cover: dished, with pressed ribs, and the bullet that turns the air
    cov = L([(0, -2118), (250, -2118), (300, -2110), (700, -2110), (820, -2092), (850, -2092), (850, -2086), (0, -2086)], 96); rb = [yz(poly([(-2130, 330), (-2126, 330), (-2100, 790), (-2100, 330)][::1]), -6, 6, 1).rotate((0, 22.5*i+11.25, 0)) for i in range(16)]
    s.part('silencer_end_cover', cut(union(cov, *rb, L([(150, -2126), (290, -2126), (290, -2116), (150, -2116)], 64)), *[cyl(21.5, 60, n=14).transform((T@mat((0, 0, -40)))[:3]) for T in RY(8, 640, -2100, 22.5, '-y')], L([(0, -2130), (236, -2130), (236, -2112), (0, -2112)], 64)), 'paint_green'); s.put('silencer_end_cover')
    s.part('silencer_end_cover_felt', L([(300, -2085.6), (600, -2085.6), (600, -2068), (300, -2068)], 80), 'lagging'); s.put('silencer_end_cover_felt')
    s.part('silencer_centre_cap', cut(L([(0, -2131), (125, -2131), (130, -2136), (172, -2136), (180, -2131), (200, -2131), (228, -2124), (228, -2112.4), (0, -2112.4)], 64), *[cyl(10.2, 40, (x, -2140, 0), 'y', n=14) for x in (-150, 150)]), 'paint_green'); s.put('silencer_centre_cap')
    bolts(12, RY(12, 212, -2126, 15, '-y'), 12); bolts(12, RY(24, 835, -2092, 7.5, '-y'), 17)
    s.part('silencer_inlet_bullet', L([(0, -2085.5), (286, -2085.5), (280, -2030), (255, -1960), (205, -1880), (120, -1805), (40, -1778), (0, -1774), (0, -1777), (39, -1781), (118, -1808), (202, -1882), (252, -1961), (277, -2030), (282, -2081), (0, -2081)], 72), 'galv'); s.put('silencer_inlet_bullet')
    s.part('silencer_rim_ring', L([(812, -2085.6), (850, -2085.6), (850, -2076), (822, -2076), (822, -2044), (812, -2044)], 96), 'paint_green'); s.put('silencer_rim_ring'); s.put('silencer_rim_ring', T=mat((0, -1356-2085.8, 0), (180, 0, 0)))
    # outer grille: twelve panels of expanded metal bent to the drum, each in a frame
    R_, W_, H_ = 832., 2*pi*832/12-4, 698.; pu, pv = 36.05, 22.6; cs = rrect(W_-16, H_-16, 6); hol = [poly([(x+(j % 2)*pu/2+a*(pu/2-3.4), y_+b*(pv/2-2.4)) for a, b in ((-1, 0), (0, -1), (1, 0), (0, 1))]) for j, y_ in enumerate(np.arange(-H_/2+18, H_/2-12, pv/2)) for x in np.arange(-W_/2+22, W_/2-20-(j % 2)*pu/2, pu)]
    def wrap_(b): return b.warp_batch(lambda p: np.c_[(R_+p[:, 2])*np.cos(p[:, 0]/R_), p[:, 1], -(R_+p[:, 2])*np.sin(p[:, 0]/R_)])
    s.part('silencer_grille_panel', wrap_(max(M.extrude(cs-CS.batch_boolean(hol+[circ(R_*math.radians(k), y, 9.4, 12) for k in (-12.4, -4.2, 4.2, 12.4) for y in (-340, 340)], m3.OpType.Add), 2.4).decompose(), key=lambda q: q.volume()).refine_to_length(60)), 'galv')
    fr = M.extrude(rrect(W_, H_, 10)-rrect(W_-44, H_-44, 6), 5).translate((0, 0, 2.5)).refine_to_length(60); s.part('silencer_grille_frame', wrap_(fr), 'paint_green')
    for T in [mat((0, -1716, 0), (0, -30*i-15, 0)) for i in range(12)]: s.put('silencer_grille_panel', T=T); s.put('silencer_grille_frame', T=T)
    sc = s.kind('panel_screw_m8', lambda: _pan(8, 27), 'zinc_bolt'); puts(sc, [mat(rot=(0, -30*i-15+k, 0))@mat((R_+7.6, y, 0), (0, 90, 0)) for i in range(12) for k in (-12.4, -4.2, 4.2, 12.4) for y in (-2056, -1376)])          # through the frame into the rim rings; the grille is welded into its frame
    ey = s.part('eye_bolt_m20', eyebolt(20), 'forged'); [s.put(ey, T=RY(1, 850.4, y, 90, 'r')[0]) for y in (-2081, -1345)]
def _pan(d, l): return union(lathe([(0, 0), (d*.95, 0), (d*.9, d*.35), (d*.5, d*.62), (0, d*.66)], 12), cyl(d, l, (0, 0, -l), n=8))-box(d*1.2, d*.18, d*.5, (0, 0, d*.62))
def eyebolt(d): return union(cyl(2.1*d, .5*d, c=2), cyl(1.3*d, .9*d, (0, 0, .3*d)), cyl(d, 1.4*d, (0, 0, -1.4*d), n=16), sweep([(1.15*d*cos(a), 0, 2.1*d+1.15*d*sin(a)) for a in range(-90, 271, 20)], .62*d, 0, n=10))

# ================================================================ BEARING CASING
SENS = ((34, -790), (34, -690), (34, -590), (-26, -740), (-26, -620))          # speed, speed spare, bearing temperature, vibration, bearing temperature
def bearings():
    sh = L([(0, -912), (690, -912), (690, -877), (478, -877), (462, -857), (450, -827), (450, -520), (470, -478), (560, -458), (560, -423), (0, -423)], 96)
    void = L([(0, -917), (600, -917), (600, -887), (440, -887), (424, -847), (424, -510), (400, -455), (0, -455)], 96)
    tank = box(880, 230, 650, (0, -725, 705), 24); tv = box(836, 186, 600, (0, -725, 736), 10); tank_lip = box(950, 300, 26, (0, -725, 1017), 3)          # narrow: the uptake's flange begins at -560
    sump = box(620, 340, 380, (0, -665, -545), 30)
    ped = [cut(xz(poly([(-300, -330), (300, -330), (300, -520), (490, -935), (-490, -935), (-300, -520)], [circ(-300, -830, 110), circ(300, -830, 110)]), y0, y0+26, 2), cyl(120, 60, (0, y0-10, -895), 'y', n=32), bx((-60, y0-10, -960), (60, y0+40, -895))) for y0 in (-710, -536)]
    pads = [bx((x-135, -740, SEAT+1), (x+135, -480, -922), 4) for x in (-365, 365)]
    side = [yz(poly([(-710, -930), (-510, -930), (-510, -710), (-710, -710)]), x, x+22, 0) for x in (-411, 389)]
    ribs = [yz(poly([(-879, 440), (-879, 640), (-820, 500), (-520, 500), (-456, 540), (-456, 440)]), -9, 9, 2).rotate((0, a, 0)) for a in (50, 68, 104, 128, -50, -68, -104, -128)]
    nose = L([(r_, y+TS) for r_, y in [(395, 420), (420, 427), (330, 427.0), (330, 470), (196, 990), (196, 1086), (134, 1086), (134, 925), (168, 925), (172, 985), (304, 465), (304, 400), (360, 394)]], 80)
    web1 = L([(r_, y+FS) for r_, y in [(134, -612), (162, -612), (162, -566), (430, -556), (430, -526), (162, -516), (162, -470), (134, -470)]], 72)
    spad = [cyl(70, 40, (0, 0, -36), c=2).transform(T[:3]) for a, y in SENS for T in RY(1, 450, y, a, 'r')]+[cyl(60, 46, (0, 0, -26), c=2).transform(RY(1, 450, -570, 154.7, 'r')[0][:3])]
    hpad = [mat(rot=(0, -a, 0))@mat((472, -673, 0), (0, 90, 0)) for a in (4, 176)]; hb = [plate(rrect(250, 286, 46), 54, 2).translate((0, 0, -48)).transform(T[:3]) for T in hpad]; hh = [M.extrude(rrect(180, 210, 36), 90).translate((0, 0, -80)).transform(T[:3]) for T in hpad]
    cas = cut(union(sh, tank, tank_lip, sump, *ped, *pads, *side, *ribs, *spad, *hb), *hh, *[cyl(20.6, 90, (0, 0, -60), n=14).transform(T[:3]) for a, y in SENS for T in RY(1, 450, y, a, 'r')], void, tv, box(576, 296, 330, (0, -665, -548), 10), box(520, 280, 80, (0, -665, -395)), L([(0, 380+TS), (321, 380+TS), (321, 430+TS), (0, 430+TS)], 64))
    cas = union(cas, web1, nose ^ L([(0, 390+TS), (440, 390+TS), (440, 1090+TS), (0, 1090+TS)], 64)); 
    cas = cut(cas, *[cyl(25, 80, n=14).transform((T@mat((0, 0, -50)))[:3]) for T in RY(24, 655, -690+FS, 7.5, '+y')], *[cyl(25, 90, n=14).transform((T@mat((0, 0, -60)))[:3]) for T in RY(24, 530, 392+TS, 7.5, '-y')], *[box(70, 60, 60, (260*cos(a), -541+FS, 260*sin(a)), 6) for a in range(0, 360, 60)],
              *[cyl(34, 70, (x, y, SEAT-5), n=16) for x in (-450, -280, 280, 450) for y in (-715, -505)], cyl(230, 60, (0, -729+FS, 0)) , cyl(18, 120, (0, -541+FS, 120)), cyl(76, 60, (0, -620, -760)), *[cyl(24.6, 60, (60, y, 410), n=16) for y in (-706, -656)], cyl(62, 60, (-330, -640, -470), 'x'))
    # oil ways: from the run-down pipes and the feed pipes into the grooves round the two bearing housings
    toax = lambda a, y, d: cyl(d, 44, (0, 0, 0), n=14).transform(aim((172*cos(a), y, 172*sin(a)), (-cos(a), 0, -sin(a)))[:3]); an = lambda x, z: math.degrees(math.atan2(z, x))
    cas = cut(cas, toax(an(28.5, 161.8), -680, 13), toax(an(-42.5, 158.5), -680, 16), *[g for x, z, d in ((70, 134, 13), (-75, 131, 16)) for g in (cyl(d, 156+d/2-72, (x, 72, z), 'y', n=14), toax(an(x, z), 156, d) ^ L([(0, 130), (154, 130), (154, 180), (0, 180)], 64))])
    cas = max(cas.decompose(), key=lambda q: q.volume())          # crumbs of the cuts left out
    s.part('bearing_casing', cas, 'cast_paint'); s.put('bearing_casing')
    bolts(30, [mat((x, y, -922+.3)) for x in (-450, -280, 280, 450) for y in (-715, -505)], 90, 'black_bolt')
    s.part('foot_dowel_pin', union(cyl(26, 90, (0, 0, -64), c=2), cyl(34, 8, (0, 0, 24))), 'ground'); [s.put('foot_dowel_pin', at=(x, -610, -922)) for x in (-365, 365)]
    s.part('foot_fitted_chock_compressor', box(262, 252, .8, c=.2), 'turned'); [s.put('foot_fitted_chock_compressor', at=(x, -610, SEAT+.5)) for x in (-365, 365)]
    bolts(24, RY(24, 530, 392-.5+TS, 7.5, '-y'), 70)
    # compressor-side plain bearing: housing, bush, white metal; thrust bearing in front of it
    def plain(k, y0, y1, rb, ga, gb, rh=133.97):          # play of the journal 0.30 on 160 and 170, 1.8 thousandths (assumed, usual for such bearings: 1.5 to 2)
        s.part(f'{k}_bearing_housing', cut(L([(rb+24.02, y0), (rh, y0), (rh, ga), (rh-8, ga), (rh-8, gb), (rh, gb), (rh, y1), (rh+34, y1), (rh+34, y1+18), (rb+24.02, y1+18)], 72), *[cyl(14, 80, n=10).transform((T@mat((0, 0, -60)))[:3]) for T in RY(2, rh, (y0+y1)/2, 90, 'r')]), 'turned')
        s.part(f'{k}_bearing_bush', cut(L([(rb+5, y0+4), (rb+24, y0+4), (rb+24, (y0+y1)/2-9), (rb+18, (y0+y1)/2-9), (rb+18, (y0+y1)/2+9), (rb+24, (y0+y1)/2+9), (rb+24, y1+10), (rb+5, y1+10)], 72), *[cyl(10, 80, n=10).transform((T@mat((0, 0, -60)))[:3]) for T in RY(4, rb+20, (y0+y1)/2, 45, 'r')]), 'steel')
        s.part(f'{k}_bearing_white_metal', cut(L([(rb+.15, y0+5), (rb+5, y0+5), (rb+5, y1+9), (rb+.15, y1+9)], 72), *[cyl(26, 60, n=14).transform((T@mat((0, 0, -50)))[:3]) for T in RY(4, rb+5, (y0+y1)/2, 45, 'r')]), 'white_metal')
        for q in ('housing', 'bush', 'white_metal'): s.put(f'{k}_bearing_{q}')
        bolts(12, RY(8, rh+18, y1+18, 22.5, '+y'), 30)
    plain('compressor_side', -610+FS, -470+FS, 80, -740, -671); 
    plain('turbine_side', 926+TS, 1086+TS, 85, 146, 166)
    with s.frame(at=(0, FS, 0)):
        s.part('thrust_collar', L([(79.95, -662), (128, -662), (130, -660), (130, -642), (128, -640), (79.95, -640)], 64), 'ground'); s.put('thrust_collar')
        pad = plate((CS.circle(124, 96)-CS.circle(92, 64)) ^ poly([(0, 0), (400*cos(19), 400*sin(19)), (400*cos(19), -400*sin(19))]), 9, .8); s.part('thrust_pad', pad, 'white_metal'); puts('thrust_pad', RY(8, 0, -639.75, 0, '+y')+RY(8, 0, -662.25, 0, '-y'))
        s.part('thrust_carrier_ring', cut(L([(92, -630.7), (156, -630.7), (156, -612.4), (92, -612.4)], 64), *[cyl(9, 40, n=10).transform((T@mat((0, 0, -20)))[:3]) for T in RY(8, 144, -620, 22.5, '+y')]), 'steel'); s.put('thrust_carrier_ring')
        s.part('thrust_housing', L([(92, -675.4), (166, -675.4), (166, -630.8), (133, -630.8), (133, -671.3), (92, -671.3)], 64), 'cast'); s.put('thrust_housing'); bolts(10, RY(8, 146, -675.4, 22.5, '-y'), 44)
        s.part('oil_slinger', L([(95.95, -448), (146, -442), (150, -436), (146, -430), (95.95, -422)], 64), 'steel'); s.put('oil_slinger')
    with s.frame(at=(0, TS, 0)):
        s.part('turbine_side_labyrinth', L([(103, 1104.4), (136, 1104.4), (136, 1120), (103, 1120)]+sum([[(103, 1119-4*i), (100.45, 1118-4*i), (100.45, 1117.4-4*i), (103, 1116.4-4*i)] for i in range(3)], []), 64), 'bronze'); s.put('turbine_side_labyrinth')
        s.part('gas_side_sealing_plate', L([(133, 1128), (262, 1168), (262, 1178), (133, 1140)], 72), 'stainless'); s.put('gas_side_sealing_plate')
    # inside oil pipes
    s.part('bearing_oil_feed_pipe', sweep([(-286, -640, -470), (-250, -640, -470), (-250, -680, -180), (-210, -680, 60), (-115, -680, 199), (-42.5, -680, 158.5)], 22, 40, 16), 'copper'); s.put('bearing_oil_feed_pipe')
    s.part('turbine_bearing_oil_pipe', sweep([(-275, -618.2, -470), (-262, -575, -400), (-236, -470, -180), (-175, -250, 0), (-135, -50, 80), (-75, 73.5, 131)], 22, 60, 16), 'copper'); s.put('turbine_bearing_oil_pipe')
    for nm, pts in (('compressor', [(60, -706, 440), (60, -706, 300), (90, -690, 250), (75, -680, 210), (28.5, -680, 161.8)]), ('turbine', [(60, -656, 440), (60, -656, 330), (70, -520, 270), (75, -150, 190), (70, 73.5, 134)])):
        s.part(f'run_down_oil_pipe_{nm}', sweep(pts, 18, 45, 13), 'copper'); s.put(f'run_down_oil_pipe_{nm}'); s.part(f'run_down_oil_nozzle_{nm}', union(M.extrude(hexagon(34), 14), cyl(24, 30, (0, 0, -14), n=16), cyl(40, 40, (0, 0, 14), n=16))-cyl(9, 90, (0, 0, -30), n=10), 'brass'); s.put(f'run_down_oil_nozzle_{nm}', at=(pts[0][0], pts[0][1], 437.4))
    s.part('shaft_guard_half', cut(L([(112, -595), (116, -595), (116, -60), (112, -60)], 56, 179.4), *[cyl(26, 30, (0, 0, -15), n=14).transform((mat(rot=(0, a, 0))@mat((114, y, 0), (0, 90, 0)))[:3]) for a in (30, 60, 90, 120, 150) for y in range(-530, -90, 100)]), 'galv'); s.put('shaft_guard_half', rot=(0, -.3, 0)); s.put('shaft_guard_half', rot=(0, 179.7, 0))
    s.part('shaft_guard_ring', L([(116.3, 0), (128, 0), (128, 16), (116.3, 16)], 56), 'galv'); [s.put('shaft_guard_ring', at=(0, y, 0)) for y in (-574.6, -90)]
    s.part('oil_baffle_plate', cut(xz(poly([(423.5*cos(a), 423.5*sin(a)) for a in np.linspace(181, 359, 80)], [circ(-150, -300, 90), circ(150, -300, 90), circ(0, -300, 60)]), 0, 6), L([(0, -9), (129, -9), (129, 20), (0, 20)], 56)), 'galv'); s.put('oil_baffle_plate', at=(0, -575, 0)); s.part('oil_baffle_clip', union(box(40, 30, 5, (0, 15, 2.5), .5), box(40, 5, 30, (0, 2.5, 15), .5)), 'steel'); [s.put('oil_baffle_clip', T=RY(1, 423.4, y+6.4, a, 'in')[0]@mat(rot=(0, 0, 0))) for y in (-575,) for a in (200, 240, 300, 340)]
    # emergency oil tank on top
    s.part('emergency_oil_tank_gasket', M.extrude(rrect(946, 296, 12)-rrect(840, 190, 10), 2.4), 'gasket'); s.put('emergency_oil_tank_gasket', at=(0, -725, 1030.2))
    s.part('emergency_oil_tank_cover', union(plate(rrect(950, 300, 14), 14, 2), *[box(12, 210, 16, (x, 0, 20), 2) for x in (-230, -110, 258)])-cyl(71, 60, (-330, 0, -20), n=32), 'cast_paint'); s.put('emergency_oil_tank_cover', at=(0, -725, 1032.8))
    bolts(16, [mat((x, y, 1047)) for x in (-447, 447) for y in (-805, -725, -645)]+[mat((x, y, 1047)) for x in np.linspace(-320, 320, 6) for y in (-860, -590)], 36)
    s.part('emergency_oil', cut(box(834, 184, 363.4, (0, -725, 618), 10.4), *[cyl(42, 90, (60, y, 430), n=16) for y in (-706, -656)]), 'oil'); s.put('emergency_oil')
    s.part('sump_oil', box(574, 294, 90, (0, -665, -667.6), 10.4), 'oil'); s.put('sump_oil')
    s.part('tank_vent_pipe', union(sweep([(0, 0, 0), (0, 0, 150), (0, -120, 150), (0, -120, 90)], 60, 60, 52), cyl(96, 12, c=2)), 'paint_green'); s.put('tank_vent_pipe', at=(345, -665, 1047)); s.part('vent_flame_gauze', union(tube(68, 60.6, 30), cyl(66, 2)), 'stainless'); s.put('vent_flame_gauze', at=(345, -785, 1123))
    s.part('tank_filler_cap', union(cyl(90, 24, c=3), M.extrude(hexagon(50), 18).translate((0, 0, 22)), cyl(70, 26, (0, 0, -20))), 'brass'); s.put('tank_filler_cap', at=(-330, -725, 1068)); s.part('tank_filler_neck', tube(100, 71, 21, c=1.5), 'cast_paint'); s.put('tank_filler_neck', at=(-330, -725, 1046.9))
    # level glass on the tank, side to the gallery
    s.part('level_glass_frame', cut(box(70, 26, 300, (0, 0, 0), 5), box(24, 40, 240)), 'brass'); s.part('level_glass', box(23.4, 18, 239, c=1), 'glass'); s.part('level_glass_oil', box(22, 1.6, 140, (0, -10, -49), c=.4), 'oil')
    for x, sg in ((-440, -1),):
        T = mat((x+sg*13.3, -790, 779), (0, 0, -90*sg)); s.put('level_glass_frame', T=T); s.put('level_glass', T=T); s.put('level_glass_oil', T=T); bolts(8, [T@mat((a, 13, b), (-90, 0, 0)) for a in (-26, 26) for b in (-130, -45, 45, 130)], 20)
    # hand-hole covers on the barrel, both sides, and round sight glasses on the sump
    s.part('bearing_hand_hole_cover', union(plate(rrect(230, 270, 40), 16, 2), box(30, 180, 14, (0, 0, 20), 3), box(150, 30, 14, (0, 0, 20), 3)), 'cast_paint')
    s.part('hand_hole_gasket', M.extrude(rrect(226, 266, 38)-rrect(182, 212, 36), 1.8), 'gasket')
    for T in hpad: s.put('hand_hole_gasket', T=T@mat((0, 0, 6.2))); s.put('bearing_hand_hole_cover', T=T@mat((0, 0, 8.2))); bolts(12, [T@mat((x, y, 24.4)) for x in (-95, 95) for y in (-113, -38, 38, 113)], 24)


# ================================================================ OIL PIPES, INSTRUMENTS, WASHING
def tag(at, face, roll=0): s.put(s.kind('warning_plate', lambda: plate(CS.batch_hull([circ(a, b, 16) for a, b in ((-60, -45), (60, -45), (0, 60))]), 2, .4), 'paint_yellow'), T=aim(at, face, roll)); [s.put(s.kind(n_, m_, 'plastic_black'), T=aim(at, face, roll)@mat((0, 0, 2))) for n_, m_ in (('warning_mark_stroke', lambda: M.extrude(poly([(-7, 40), (7, 40), (4, -8), (-4, -8)]), 1)), ('warning_mark_dot', lambda: cyl(12, 1, (0, -22, 0))))]
def small(name, pts, d, m='copper', to=None, ev=420, r=None):
    """small tube with saddle clips and a union at each end"""
    s.pipe(name, pts, d, m, r=r or 3*d, ends=False, clamp=ev, clamp_to=to); p = np.array(pts, float); n = s.kind(f'pipe_union_{d}', lambda: union(M.extrude(hexagon(1.75*d), .9*d), cyl(1.35*d, 1.6*d, n=16))-cyl(d+.4, 3*d, (0, 0, -d), n=14), 'brass')
    s.put(n, at=p[0], to=p[1]-p[0]); s.put(n, at=p[-1], to=p[-2]-p[-1])
def services():
    f1, f2 = fl(60), fl(76)
    s.part('oil_inlet_pipe', sweep([(-486.7, -640, -470), (-306, -640, -470)], 60, 0, 50), 'steel'); s.put('oil_inlet_pipe')
    s.part('oil_inlet_flange', flange(f1['od'], 50, f1['t'], f1['pcd'], f1['n'], f1['d']), 'steel'); s.put('oil_inlet_flange', at=(-500, -640, -470), to=(-1, 0, 0))
    s.part('oil_inlet_boss', union(plate(rrect(130, 130, 20), 22, 2))-cyl(61, 60, (0, 0, -9)), 'cast_paint'); s.put('oil_inlet_boss', at=(-310.3, -640, -470), to=(-1, 0, 0)); bolts(12, [aim((-332.6, -640+a, -470+b), (-1, 0, 0)) for a in (-50, 50) for b in (-50, 50)], 40)
    s.part('oil_outlet_pipe', sweep([(-484, -390, -895), (0, -390, -895), (0, -620, -895), (0, -620, -737)], 76, 76, 66), 'steel'); s.put('oil_outlet_pipe')
    s.part('oil_outlet_flange', flange(f2['od'], 66, f2['t'], f2['pcd'], f2['n'], f2['d']), 'steel'); s.put('oil_outlet_flange', at=(-500, -390, -895), to=(-1, 0, 0))
    s.part('oil_outlet_collar', tube(120, 77, 20, c=2), 'steel'); s.put('oil_outlet_collar', at=(0, -620, -757))
    # round sight glasses on the sump, both sides
    s.part('sump_sight_ring', cut(cyl(140, 26, c=3), cyl(84, 40, (0, 0, -5)), *[cyl(11, 40, (55*cos(a), 55*sin(a), -5), n=10) for a in range(0, 360, 60)]), 'cast_paint'); s.part('sump_sight_glass', cyl(83.4, 14, c=1), 'glass'); s.part('sump_sight_disc', cyl(80, 2), 'oil')
    for sg in (1, -1):
        for y in (-610,):
            T = aim((sg*310.3, y, -620), (sg, 0, 0)); s.put('sump_sight_ring', T=T); s.put('sump_sight_glass', T=T@mat((0, 0, 8))); s.put('sump_sight_disc', T=T@mat((0, 0, 1))); bolts(10, [T@mat((55*cos(a), 55*sin(a), 26.3)) for a in range(0, 360, 60)], 40)
    # sump drain cock and dip stick
    s.part('sump_drain_cock', union(cyl(34, 70, (0, 0, 0)), M.extrude(hexagon(46), 18), sphere(50, (0, 0, 80)), cyl(26, 60, (0, 0, 80)), cyl(18, 48, (0, 0, 80), 'y')), 'brass'); s.put('sump_drain_cock', at=(310.4, -785, -690), to=(1, 0, 0)); s.part('drain_cock_lever', union(box(12, 5, 120, (0, 0, 50), 1), cyl(24, 9, (0, 4, 0), (0, -1, 0))), 'steel'); s.put('drain_cock_lever', at=(390.4, -837, -690), rot=(0, 25, 0))
    s.part('dip_stick', union(cyl(8, 300, (0, 0, -300), n=8), cyl(30, 14), torus(18, 7, 20, 8).rotate((0, 0, 0)).translate((0, 0, 32))), 'stainless'); s.put('dip_stick', at=(372, -430+90, -580), rot=(0, 0, 0)) if False else s.put('dip_stick', at=(-332, -780, -340.0), rot=(0, 0, 0)); s.part('dip_stick_tube', union(tube(22, 12, 160, (0, 0, -160), n=14), tube(32, 12, 16, (0, 0, -16.2))), 'steel'); s.put('dip_stick_tube', at=(-332, -780, -340.4)); s.part('dip_stick_boss', cut(box(60, 60, 60, (0, 0, 0), 6), cyl(22.4, 80, (0, 0, -40), n=14)), 'cast_paint'); s.put('dip_stick_boss', at=(-340.4, -780, -500))
    # gauge board on the emergency tank, looking at the gallery
    s.part('gauge_board', union(plate(rrect(350, 230, 14), 5, .8), *[cyl(30, 22, (x, y, -21.8), n=16) for x in (-75, 75) for y in (-85, 85)]), 'paint_green'); T = mat((462.2, -750, 885))@mat(rot=(90, 0, 90)); s.put('gauge_board', T=T); bolts(10, [T@mat((x, y, 5.2)) for x in (-75, 75) for y in (-85, 85)], 30)
    for i, y in enumerate((-862, -750, -638)): s.gauge((467.6, y, 915), (1, 0, 0), 100); s.label((467.4, y, 820), (1, 0, 0), 80, 24)
    u = s.kind('pipe_union_10', lambda: union(M.extrude(hexagon(17.5), 9), cyl(13.5, 16, n=16))-cyl(10.4, 30, (0, 0, -10), n=14), 'brass')
    for k, (nm, y) in enumerate((('sealing_air', -638), ('charge_air', -750), ('oil_pressure', -862))):       # down between level glass and junction box, then through the wall of the barrel
        yk = -730-20*k; s.pipe(nm+'_gauge_tube', [(496, y, 835)]+([(496, y, 749), (496, yk, 749)] if k != 1 else [])+[(496, yk, 330), (322, yk, 330)], 10, 'copper', r=24, ends=False); s.put(u, at=(496, y, 831), rot=(180, 0, 0)); s.put(u, at=(318, yk, 330), to=(1, 0, 0))
    s.part('tube_saddle_x3', union(box(16, 62, 4, (0, -20, -7.2), 1), *[tube(14.4, 10.4, 14, (-7, -20*k, 0), 'x', n=14) for k in range(3)], *[box(10, 7, 9, (0, y, -4), 0) for y in (-10, -30)]), 'galv')
    for z in (620, 450): T = mat((496, -730, z), (0, 90, 0)); s.put('tube_saddle_x3', T=T); s.put(s.kind('saddle_standoff', lambda: box(14, 60, 46.5, (0, 0, 0), 1), 'galv'), T=T@mat((0, -20, -32.6)))
    s.thermometer((886.4, -1257, -590), (.75, 0, .66), 180); s.part('pressure_transmitter', union(M.extrude(hexagon(36), 16), cyl(20, 40), cyl(44, 74, (0, 0, 34), c=4), cyl(26, 40, (0, 0, 104), c=2)), 'stainless'); s.put('pressure_transmitter', at=(886.4, -1147, -590), to=(1, 0, 0)); s.cable('pressure_transmitter_cable', [(1030, -1147, -590), (1075, -1147, -590), (1085, -1117, -800), (1075, -1087, -1040), (1000, -1047, -1060)], 11, 'cable_black', 180, 50)
    # oil thermometers and bearing temperature elements
    s.thermometer((-406, -770, 194), (-.9, 0, .43), 180); s.thermometer((-310.5, -532, -470), (-1, 0, 0), 180); s.thermometer((310.5, -780, -470), (1, 0, .15), 180)
    s.part('sensor_plug', union(M.extrude(hexagon(36), 22), cyl(30, 60, n=18), cyl(38, 26, (0, 0, 56), c=3, n=18), cyl(20, 40, (0, 0, -30), n=14)), 'stainless'); s.part('sensor_connector', union(cyl(34, 50, c=3, n=18), cyl(20, 30, (0, 0, 48), n=14)), 'plastic_black')
    J = np.array((441, -597, 560.)); jx, jy, jz = J
    for i, (nm, a, y, r) in enumerate([(n_, *q, 450) for n_, q in zip(('speed_sensor', 'speed_sensor_spare', 'compressor_bearing_temperature', 'vibration_sensor', 'turbine_bearing_temperature'), SENS)]):
        T = RY(1, r, y, a, 'r')[0]; s.put('sensor_plug', T=T@mat((0, 0, 4.2))); s.put('sensor_connector', T=T@mat((0, 0, 86.4))); p0 = (T@np.r_[0, 0, 164, 1])[:3]; p1 = (T@np.r_[0, 0, 215, 1])[:3]; gl = (jx+62, jy-72+36*i, jz-150)
        s.cable(f'{nm}_cable', [p0, p1, (max(p1[0], gl[0]+50)+17*abs(i-2), (p1[1]+gl[1])/2, (p1[2]+gl[2])/2-20+16*(i-2)), (gl[0], gl[1], gl[2]-70), gl], 11, 'cable_black', 180, 50)
    # junction box, glands, lid, screws, the trunk cable to the gallery tray
    s.part('junction_box', union(box(120, 230, 230, (60.4, 0, 0), 6), *[box(8, 30, 270, (4.4, y, 0), 1) for y in (-80, 80)]), 'paint_grey'); s.part('junction_box_lid', union(box(14, 236, 236, (0, 0, 0), 4), box(8, 180, 180, (8, 0, 0), 3)), 'paint_grey'); s.put('junction_box', at=J); s.put('junction_box_lid', at=J+(128, 0, 0)); s.bolted(8, [T for T in [mat(J+(135.2, a, b), (0, 90, 0)) for a in (-104, 104) for b in (-104, 104)]], 12, 'stainless', 'cap')
    s.part('cable_gland', union(M.extrude(hexagon(24), 14), cyl(20, 34, n=14)), 'brass'); [s.put('cable_gland', at=J+(62, -72+36*i, -115.2), rot=(180, 0, 0)) for i in range(5)]; [s.put('cable_gland', at=J+(98, -60+40*i, -115.2), rot=(180, 0, 0)) for i in range(3)]
    s.label(J+(140.2, 0, 20), (1, 0, 0), 110, 50)
    # name plates, warnings
    s.part('maker_plate', plate(rrect(260, 130, 8), 2.5, .5), 'plate_text'); s.put('maker_plate', at=(-440.3, -725, 545), to=(-1, 0, 0)); [s.put(s.kind('rivet_5', lambda: 0, 'steel'), at=(-442.8, -725+a, 545+b), to=(-1, 0, 0)) for a in (-118, 118) for b in (-54, 54)]
    s.label((0, -2131.4+FS, 0), (0, -1, 0), 180, 90); tag((-150, -2110-8.4, 330-90+0), (0, -1, 0)) if False else None
    s.part('rotation_arrow', plate(poly([(-90, -14), (40, -14), (40, -34), (95, 0), (40, 34), (40, 14), (-90, 14)]), 2, .3), 'plate_text'); s.put('rotation_arrow', T=RY(1, 451, -600, 135, 'r')[0]@mat(rot=(0, 0, 0)))
    # compressor washing: water vessel on the tank, tube to two nozzles in the inlet neck
    s.part('washing_water_vessel', cut(union(lathe([(0, 0), (60, 0), (88, 18), (92, 40), (92, 330), (84, 356), (50, 374), (20, 378), (20, 410), (0, 410)], 40), *[box(20, 200, 26, (0, 0, z), 2) for z in (60,)]), lathe([(0, 5), (57, 5), (83, 21), (87, 42), (87, 328), (80, 352), (48, 369), (12, 373), (12, 411), (0, 411)], 40), cyl(12, 60, (-70, 0, 55.4), (-1, 0, 0), n=12)), 'stainless'); V = (125, -727, 1079.6); s.put('washing_water_vessel', at=V); s.part('washing_vessel_foot', union(plate(rrect(230, 230, 20), 10, 1), tube(150, 126, 34)), 'paint_green'); s.put('washing_vessel_foot', at=(125, -727, 1047.1)); s.part('washing_vessel_valve', union(sphere(44, (0, 0, 22)), cyl(24, 70, n=14), cyl(16, 60, (0, 0, 22), 'x', n=12)), 'brass'); s.put('washing_vessel_valve', at=(125, -727, 1489.9)); s.put(s.kind('small_handwheel', lambda: handwheel(80), 'paint_red'), at=(189, -727, 1511.9), rot=(0, 90, 0))
    small('compressor_washing_tube', [(1, -727, 1135), (-40, -727, 1135), (-40, -790, 1098), (-40, -900, 1098), (0, -1040, 952), (22.6, -1477, 952), (22.6, -1505, 940), (22.6, -1505, 420)], 16, ev=210, r=60)
    for z in (790, 560): s.clamp((22.6, -1505, z), (0, 0, 1), 16, (0, -15.8, 0))
    for y in (-830,): s.put(s.kind('wash_tube_stand', lambda: union(box(26, 26, 42, (0, 0, -22), 1), box(60, 26, 5, (0, 0, -40.5), 1)), 'galv'), at=(-40, y, 1090.2))
    s.part('washing_vessel_outlet', union(cyl(24, 26, (0, 0, -14), n=16), sphere(30, (0, 0, 14)))-cyl(12, 60, (0, 0, -20), n=12), 'brass'); s.put('washing_vessel_outlet', at=(31, -727, 1135), to=(-1, 0, 0))
    s.part('washing_nozzle', union(cyl(26, 34, n=16), M.extrude(hexagon(34), 14)), 'brass'); s.put('washing_nozzle', at=(22.6, -1505, 372), to=(0, 0, 1))
    # sealing air from the scroll to the turbine-side labyrinth
    small('sealing_air_tube', [(-741, -1197, 427.8), (-815, -1197, 470), (-815, -850, 470), (-580, -700, 266), (-560, -570, 266), (-427.8-14, -570, 202.3+6.6)], 28, 'steel', r=80, ev=360)
    # noise-lagging mats round the air outlet, with hooks and lacing
    s.part('noise_lagging_mat', lathe([(337, 0), (372, 4), (376, 24), (378, 56), (376, 92), (372, 111), (337, 115)], 64, 178), 'lagging'); [s.put('noise_lagging_mat', at=(545, -1187, -890), rot=(0, 0, 181+180*i)) for i in range(2)]
    s.part('mat_strap', tube(766, 758, 24, n=80), 'stainless'); [s.put('mat_strap', at=(545, -1187, -890+z)) for z in (12, 78)]; s.part('mat_buckle', union(box(8, 60, 34, (4, 0, 0), 2), box(6, 36, 20, (10, 10, 0), 2)), 'stainless'); [s.put('mat_buckle', at=(545+383.4*cos(a), -1187+383.4*sin(a), -890+z), rot=(0, 0, a)) for z in (24, 90) for a in (25, 205)]

# ================================================================ TURBINE CASING
def ell(x, y, d, k=80): a = np.arange(k)*2*pi/k; return poly(np.c_[x*np.cos(a), d+y*np.sin(a)])
def neck(g, z1): return union(hull(M.extrude(ell(475+g, 444+g, 886), 2).translate((0, 0, 480)), M.extrude(ell(475+g, 475+g, 850), 2).translate((0, 0, 832))), M.extrude(ell(475+g, 475+g, 850), z1-832).translate((0, 0, 832)))
def turbine():
    G, I_ = TC_GAS_OUT, TC_GAS_IN; IY = I_['y']-TS
    out = union(L([(442, 427.8), (575, 427.8), (575, 440), (775, 440), (775, 1330), (600, 1330), (600, 1360), (502, 1360), (502, 1200), (442, 1200)], 128), neck(0, UP0-2), flange(G['od'], G['id'], 40, G['pcd'], G['n'], G['d']).translate((0, GY, UP0)))
    void = union(L([(300, 465), (740, 465), (750, 475), (750, 1295), (740, 1305), (300, 1305)], 128), neck(-25, UP0+9))
    leg = cut(xz(poly([(-440, -600), (440, -600), (490, -935), (220, -935), (160, -850), (-160, -850), (-220, -935), (-490, -935)]), 1240, 1266, 2), L([(0, 1200), (760, 1200), (760, 1300), (0, 1300)], 128))
    out = union(out, leg, *[bx((x-140, 1206, SEAT+1), (x+140, 1320, -930), 4) for x in (-355, 355)])
    out = cut(out, void, *[cyl(28, 70, (x, 1285, SEAT-5), n=16) for x in (-450, -360, -270, 270, 360, 450)], L([(0, 420), (442, 420), (442, 480), (0, 480)], 128)      # wide enough for the turbine wheel (437) to be drawn out through it with the cartridge
                   , L([(0, 1190), (502, 1190), (502, 1370), (0, 1370)], 96), *[cyl(25, 90, n=12).transform((T@mat((0, 0, -80)))[:3]) for T in RY(24, 530, 385, 7.5, '-y')], *[cyl(25, 70, n=12).transform((T@mat((0, 0, -50)))[:3]) for T in RY(28, 572, 1361, 0, '+y')], cyl(50, 80, (0, 900, -790)))
    s.part('gas_outlet_casing', out, 'cast'); s.put('gas_outlet_casing'); bolts(24, [mat((x, 1285, -930+.3)) for x in (-450, -360, -270, 270, 360, 450)], 80, 'black_bolt'); s.part('foot_fitted_chock_turbine', box(272, 106, .8, c=.2), 'turned'); [s.put('foot_fitted_chock_turbine', at=(x, 1263, SEAT+.5)) for x in (-355, 355)]
    KEY = lambda d, h: [cyl(d, h, n=20).transform(T[:3]) for T in RY(8, 455, 1335, 22.5, 'r')]
    slot_ = union(cyl(12.2, 42.5, (0, 0, 455), n=20), box(12.2, 30, 42.5, (0, 15, 476.25)))          # room of a pin on its way out towards the gas inlet
    s.part('turbine_shroud_ring', cut(L([(437.6, 1192), (501.4, 1192), (501.4, 1358), (466, 1358), (466, 1300), (437.6, 1300)], 96), [slot_.rotate((0, 90-(22.5+45*i), 0)).translate((0, 1335, 0)) for i in range(8)]), 'hot_steel'); s.put('turbine_shroud_ring')
    s.part('nozzle_outer_ring', L([(440, 1301), (465.5, 1301), (465.5, 1384.5), (440, 1384.5)], 96)-union(KEY(12, 30)), 'hot_steel'); s.part('nozzle_inner_ring', L([(262, 1301), (288, 1301), (288, 1384.5), (262, 1384.5)], 96), 'hot_steel'); s.put('nozzle_outer_ring'); s.put('nozzle_inner_ring')
    R = []
    for v in np.linspace(0, 1, 5): r = 288.2+v*151.6; f = foil(66+6*v, 66-4*v, 0, 13); R.append(np.array([(q, 1343+p, r) for p, q in f]))
    s.part('nozzle_vane', loft(R), 'hot_steel'); puts('nozzle_vane', [mat(rot=(0, 360*i/28, 0)) for i in range(28)])
    s.part('nozzle_ring_pin', cyl(12, 41, c=1, n=20), 'steel'); puts('nozzle_ring_pin', RY(8, 455, 1335, 22.5, 'r'))          # set in the nozzle ring; they slide in slots of the shroud ring that are open towards the gas inlet: the ring grows and stays central, and comes out with its pins
    s.part('nozzle_diaphragm', L([(134, 1302), (261.5, 1302), (261.5, 1312), (160, 1312), (134, 1308)], 72), 'hot_steel'); s.put('nozzle_diaphragm')
    s.part('gas_inlet_bullet', L([(287.5, 1385.4), (285, 1407), (262, 1437), (215, 1467), (140, 1494), (60, 1509), (0, 1513), (0, 1503), (58, 1499), (134, 1484), (207, 1458), (250, 1430), (272, 1402), (272, 1385.4)], 72), 'hot_steel'); s.put('gas_inlet_bullet')
    ic = union(L([(466, 1360.5), (600, 1360.5), (600, 1396), (500, 1396), (466, 1408), (444, 1424), (334, 1500), (330, 1525), (300, 1525), (300, 1506), (420, 1424), (440, 1404), (440, 1385.5), (466, 1385.5)], 96), Yax(flange(I_['od'], I_['id'], 40, I_['pcd'], I_['n'], I_['d'])).translate((0, IY, 0)))
    s.part('gas_inlet_casing', cut(ic, *[cyl(25, 60, n=12).transform((T@mat((0, 0, -50)))[:3]) for T in RY(28, 572, 1397, 0, '+y')], *[cyl(36, 90, n=16).transform((T@mat((0, 0, -60)))[:3]) for T in RY(4, 378, 1470, 45, 'r')]), 'cast'); s.put('gas_inlet_casing')
    bolts(24, RY(28, 572, 1396.4, 0, '+y'), 78, 'black_bolt')
    def shell(P, t):
        P = np.array(P, float); d = np.gradient(P, axis=0); n = np.c_[d[:, 1], -d[:, 0]]; n /= np.linalg.norm(n, axis=1)[:, None]; return [tuple(q) for q in P]+[tuple(q) for q in (P+n*t)[::-1]]
    dw = union(L(shell([(438, 1189), (444, 1150), (458, 1090), (482, 1010), (520, 930), (575, 862), (640, 812), (700, 790)], -9), 96), L([(440, 1176), (498, 1176), (498, 1190), (440, 1190)], 96)); s.part('exhaust_diffuser_outer_wall', dw, 'hot_steel'); s.put('exhaust_diffuser_outer_wall'); bolts(12, RY(16, 478, 1175.5, 0, '-y'), 40, 'black_bolt')
    s.part('exhaust_diffuser_hub_wall', union(L(shell([(283, 1180), (284, 1090), (296, 980), (330, 850), (382, 710), (420, 590), (431, 470)], 8), 96), L([(424, 427.6), (441.6, 427.6), (441.6, 472), (424, 472)], 128)), 'hot_steel'); s.put('exhaust_diffuser_hub_wall')
    s.part('diffuser_support_strut', union(box(12, 210, 120, (0, 0, 0), 5)), 'hot_steel') if False else None
    s.part('bearing_heat_shield', L(shell([(212, 1084), (212, 994), (246, 860), (342, 482)], -3), 80), 'stainless'); s.put('bearing_heat_shield')
    s.part('bearing_heat_blanket', L([(216, 1080), (216, 996), (250, 862), (344, 488), (396, 488), (396, 590), (358, 700), (312, 830), (276, 960), (262, 1080)], 80), 'lagging'); s.put('bearing_heat_blanket')
    s.part('turbine_lifting_lug', cut(union(box(170, 24, 160, (0, 0, 70), 3), box(200, 70, 20, (0, 0, 1), 3)), cyl(56, 60, (0, -30, 100), 'y')), 'forged'); puts('turbine_lifting_lug', [mat(rot=(0, 90-a, 0))@mat((0, 480, 785)) for a in (38, 142)]+[mat(rot=(0, 90-a, 0))@mat((0, 1290, 785)) for a in (38, 142)])
    # a sheet collar closes the hole in the lagging round every lug: rolled like the sheet under it, slotted for the lug, four rivets
    LCR = 840.4; col = (Yax(lathe([(LCR-1.2, -48), (LCR, -48), (LCR, 48), (LCR-1.2, 48)], 180)) ^ box(246, 200, 120, (0, 0, LCR-20)))-box(176, 27, 200, (0, 0, LCR))
    s.part('lug_closing_collar', col.translate((0, 0, -LCR)), 'cladding'); s.kind('collar_rivet', lambda: union(sphere(7.2) ^ box(9, 9, 4, (0, 0, 2)), cyl(3.9, 9, (0, 0, -8.6), n=8)), 'steel')
    for a in (38, 142):
        for y in (480, 1290):
            T = mat(rot=(0, 90-a, 0))@mat((0, y, LCR)); s.put('lug_closing_collar', T=T)
            for q in (-7.6, 7.6):
                for w in (-38, 38): s.put('collar_rivet', T=mat(rot=(0, 90-a+q, 0))@mat((0, y+w, LCR+.15)))
    # drain at the lowest point, and turbine washing ring with four lances
    s.part('gas_casing_drain_pipe', sweep([(0, 900, -770), (0, 900, -1010), (257, 900, -1010)], 48, 72, 38), 'steel'); s.put('gas_casing_drain_pipe'); s.part('gas_casing_drain_boss', tube(96, 49, 40), 'cast'); s.put('gas_casing_drain_boss', at=(0, 900, -815.4)); 
    L_ = s.valve((260+92.4, 900, -1010), (1, 0, 0), 48, up=(0, -.5, .87)); s.joint((260+92.4+L_/2+.2, 900, -1010), (-1, 0, 0), 48, single=True) if False else None; f = fl(48); s.part('drain_flange', flange(f['od'], 48.6, f['t'], f['pcd'], f['n'], f['d']), 'steel'); s.put('drain_flange', at=(260, 900, -1010), to=(1, 0, 0))
    s.part('washing_lance', union(cyl(34, 150, (0, 0, -40), n=16), M.extrude(hexagon(48), 20).translate((0, 0, 60)), cyl(48, 30, (0, 0, 100), c=2, n=16))-cyl(20, 200, (0, 0, -50), n=16), 'stainless'); LT = RY(4, 380, 1470, 45, 'r'); puts('washing_lance', LT)
    s.part('washing_ring_main', cut(torus(653, 34, 96, 12)-torus(653, 27, 96, 12), cyl(27, 40, (655, 0, 0), 'x', n=16), *[cyl(20, 40, (0, 0, 234), n=14).transform(T[:3]).translate((0, -1470, 0)) for T in LT]), 'stainless'); s.put('washing_ring_main', at=(0, 1470, 0)); s.part('washing_tee', union(cyl(27, 127, (0, 0, 130.4), n=16), cyl(46, 16, (0, 0, 131), n=16))-cyl(20, 150, (0, 0, 120), n=16), 'stainless'); puts('washing_tee', LT)
    s.part('washing_supply_pipe', sweep([(670, 1470, 0), (770, 1470, 0), (770, 1470, -640), (897, 1470, -640)], 34, 60, 27), 'stainless'); s.put('washing_supply_pipe'); L2 = s.valve((900+74.6, 1470, -640), (1, 0, 0), 34, up=(0, 0, 1)); f = fl(34); s.part('washing_flange', flange(f['od'], 34.5, f['t'], f['pcd'], f['n'], f['d']), 'stainless'); s.put('washing_flange', at=(900, 1470, -640), to=(1, 0, 0)); s.part('washing_hose_coupling', union(cyl(f['od'], 12, c=1), cyl(40, 60, n=18), cyl(62, 26, (0, 0, 40), c=3, n=18))-cyl(27, 80, (0, 0, -5), n=18), 'brass'); s.put('washing_hose_coupling', at=(900+149.6, 1470, -640), to=(1, 0, 0))
    s.clamp((770, 1470, -330), (0, 0, 1), 34, (-1, 0, 0))

# ================================================================ CLADDING of the hot half
_rg = np.random.default_rng(7); _k = _rg.normal(size=(5, 3))/160; _ph = _rg.uniform(0, 6.28, 5)
def wave(p, amp): return amp*(1+np.clip(np.sin(np.atleast_2d(p)@_k.T+_ph).sum(1)/2.2, -1, 1))          # outward only, 0 to 2 amp
def on(T, amp=.7): T = T.copy(); T[:3, 3] += T[:3, 2]*wave(T[:3, 3], amp)[0]; return T          # a screw or latch moved out with the dent below it
def dent(b, amp, seed, about='y', r0=None, ln=75):
    """sheet that is not quite true: a few millimetres of wave, so that reflections wobble"""
    def f(p):
        w = wave(p, amp); q = p.copy()
        if about == 'y': r = np.hypot(p[:, 0], p[:, 2]); q[:, 0] += p[:, 0]/r*w; q[:, 2] += p[:, 2]/r*w
        elif about == 'z': r = np.hypot(p[:, 0], p[:, 1]-850); q[:, 0] += p[:, 0]/r*w; q[:, 1] += (p[:, 1]-850)/r*w
        else: q[:, 1] += w
        return q
    return b.refine_to_length(ln).warp_batch(f)
def sheet(r, y0, y1, a0, a1, lap=2.2, t=1.8, bead=True):
    """rolled sheet about the rotor axis between two angles (from +X towards +Z), with a lap over its neighbour and a swaged bead near one edge"""
    p = [(r, y0), (r+t, y0)]+([(r+t, y0+22), (r+t+4, y0+26), (r+t+4, y0+32), (r+t, y0+36)] if bead else [])+[(r+t, y1), (r, y1)]
    A = L(p, 128, a1-a0-.25).rotate((0, -a1+.0, 0)); B = L([(r+t-.05, y0+1), (r+2*t+.4, y0+1), (r+2*t+.4, y1-1), (r+t-.05, y1-1)], 128, 2*lap).rotate((0, -a0-lap, 0)); return A+B
def screws(Ts): puts(s.kind('cladding_screw', lambda: _pan(6.5, 12), 'stainless'), Ts)
def latch(T): s.put(s.kind('latch_base', lambda: union(box(34, 60, 3, (0, 0, 1.5), .6), box(26, 8, 14, (0, 18, 8), 1), box(26, 8, 10, (0, -22, 6), 1)), 'stainless'), T=T); s.put(s.kind('latch_lever', lambda: union(box(20, 62, 4, (0, 2, 18), 1), cyl(6, 26, (-13, 18, 14.8), 'x', n=10), *[cyl(4, 44, (x, -24, 14), 'y', n=8) for x in (-9, 9)], cyl(4, 22, (-11, -24, 14), 'x', n=8)), 'stainless'), T=T)
def cladding():
    nk = neck(1.5, 1100); nk2 = neck(64, 1100); lugs = [box(210, 80, 240, (0, 0, 80)).transform((mat(rot=(0, 90-a, 0))@mat((0, y, 785)))[:3]) for a in (38, 142) for y in (480, 1290)]; dr = union(cyl(98, 200, (0, 900, -900)), bx((-502, 1230, -1000), (502, 1276, -560)))
    for i in range(4):
        b = L([(775.4, 441), (832.6, 441), (832.6, 1330), (775.4, 1330)], 128, 89.4).rotate((0, -90*i-45.3, 0)); b = cut(b, nk, *lugs, dr); s.part(f'casing_lagging_{i+1}', b, 'lagging'); s.put(f'casing_lagging_{i+1}')
    R0 = 833.; rows = ((402, 868), (870, 1386)); hole = [nk2, *lugs, dr]; Y3 = (425, 640, 850, 1100, 1362)
    for j, (ya, yb) in enumerate(rows):
        for i in range(8):
            a0 = 45*i-22.5+(0 if j == 0 else 0); mid = a0+22.5; b = dent(sheet(R0, ya, yb, a0, a0+45), .7, 10*j+i)
            b = cut(b, *hole); 
            if b.volume() < 2e4: continue
            b = max(b.decompose(), key=lambda q: q.volume()) if len(b.decompose()) > 1 and i == 2 else b
            nm = s.part(f'casing_sheet_{j+1}_{i+1}', b, 'cladding'); s.put(nm)
            n = 7; T = [T for y in np.linspace(ya+44, yb-26, n) for T in RY(1, R0+4.1, y, a0-1.1, 'r')]          # through the lap and the sheet under it
            free = lambda T: not (T[2, 3] < -560 and abs(T[1, 3]-1253) < 48) and not (T[2, 3] > 470 and math.hypot(T[0, 3], T[1, 3]-850) < 585) and all(np.linalg.norm(T[:3, 3]-np.array(q)) > 170 for q in lug_at)
            lug_at = [(785*cos(a), y, 785*sin(a)) for a in (38, 142) for y in (480, 1290)]+[(0, 900, -835)]
            screws([on(q) for q in T if free(q)])
    for i, b in enumerate(cut(L([(838.5, 0), (841, 0), (841, 26), (838.5, 26)], 128).translate((0, 856, 0)), nk2, dr).decompose()): s.put(s.part(f'casing_seam_band_{i+1}', b, 'stainless'))
    [latch(RY(1, 841.3, 869, a, 'r', roll=90)[0]) for a in (20, 160, 200, 340, 255, 285)]
    for a in (-22.5, 22.5, 157.5, 202.5, 247.5, 292.5): [latch(on(RY(1, R0+4.1, y, a+1.2, 'r', roll=90)[0])) for y in (600, 1110)]
    s.part('cladding_door', dent(union(L([(838.4, -170), (840.2, -170), (840.2, 170), (838.4, 170)], 128, 26).rotate((0, -13, 0)), *[L([(840, y), (844, y), (844, y+10), (840, y+10)], 128, 25).rotate((0, -12.5, 0)) for y in (-160, 150)], *[L([(840, -160), (844, -160), (844, 160), (840, 160)], 128, .8).rotate((0, -a, 0)) for a in (-11.6, 12.4)]), 0, 1), 'cladding'); s.part('cladding_door_handle', union(sweep([(0, -60, 0), (0, -60, 38), (0, 60, 38), (0, 60, 0)], 11, 14), box(24, 34, 3, (0, -60, 1.5), .5), box(24, 34, 3, (0, 60, 1.5), .5)), 'stainless')
    for a0 in (2, 178):
        for y in (655, 1120): T = mat(rot=(0, -a0, 0))@mat((0, y, 0)); s.put('cladding_door', T=T); s.put('cladding_door_handle', T=T@mat((840.4, 0, 0), (0, 90, 0))); [latch(T@mat(rot=(0, -a, 0))@mat((840.6, y_, 0), (0, 90, 0))@mat(rot=(0, 0, 0 if y_ else 90))) for a, y_ in ((-8, 172), (8, 172), (-8, -172), (8, -172))]
    # both flat ends: pie sheets over lagging, and an angle trim round the corner
    s.part('casing_front_lagging', cut(L([(582, 404), (831, 404), (831, 438.5), (582, 438.5)], 96, 89), nk), 'lagging'); [s.put('casing_front_lagging', rot=(0, 90*i+45, 0)) for i in range(4)] if False else None
    s.P.pop('casing_front_lagging')
    fl_ = L([(582, 402.2), (831, 402.2), (831, 439.6), (582, 439.6)], 96)-nk2; rl = L([(606, 1330.4), (831, 1330.4), (831, 1385.8), (606, 1385.8)], 96); quad = lambda i: poly([(0, 0), (1500*cos(90*i+.4), 1500*sin(90*i+.4)), (1500*cos(90*i+45), 1500*sin(90*i+45)), (1500*cos(90*i+89.6), 1500*sin(90*i+89.6))])
    for nm, b in (('front_end_lagging', fl_), ('rear_end_lagging', rl)):
        for i in range(4): s.part(f'{nm}_{i+1}', cut(b ^ xz(quad(i), 300, 1500), *lugs), 'lagging'); s.put(f'{nm}_{i+1}')
    for nm, yy, ra, sg in (('front_end_sheet', 401.8, 584, -1), ('rear_end_sheet', 1386.2, 640, 1)):
        for i in range(8):
            w = lambda g0, g1, y0, y1: L([(ra, y0), (829, y0), (829, y1), (ra, y1)], 96) ^ xz(poly([(0, 0)]+[(1500*cos(a), 1500*sin(a)) for a in np.linspace(45*i+g0, 45*i+g1, 4)]), 300, 1500)
            ya, yb = (yy-1.8, yy) if sg < 0 else (yy-1.8+1.8, yy+1.8); b = w(.15, 45, ya, yb)+(w(43.5, 46.6, ya-1.8, ya+.05) if sg < 0 else w(43.5, 46.6, yb-.05, yb+1.8)); b = cut(b, *lugs, *([nk2] if sg < 0 else []))
            if b.is_empty(): continue
            s.part(f'{nm}_{i+1}', b, 'cladding'); s.put(f'{nm}_{i+1}'); 
            screws([T for T in [RY(1, r, yy+(-3.7 if sg < 0 else 3.7), 45*(i+1)+.6, '-y' if sg < 0 else '+y')[0] for r in np.linspace(ra+20, 805, 4)] if not (sg < 0 and T[2, 3] > 500 and abs(T[0, 3]) < 560)])
    for nm, y0, sg in (('front_corner_trim', 395.6, 1), ('rear_corner_trim', 1392.4, -1)):
        b = L([(790, y0), (841.5, y0), (841.5, y0+sg*34), (839.2, y0+sg*34), (839.2, y0+sg*2), (790, y0+sg*2)], 128); s.part(nm, cut(b, nk2, *lugs), 'cladding'); s.put(nm); screws([T for T in RY(36, 815, y0-sg*.2, 5, '-y' if sg > 0 else '+y') if not (T[2, 3] > 500 and abs(T[0, 3]) < 560 and sg > 0)])
    # removable mattress over the gas inlet casing: six quilted segments, sheet jacket with laps, latches
    mt = lambda d: L([(600.4, 1389.5), (637.8, 1389.5), (637.8, 1432.4), (438.8, 1513.2), (399, 1513.2), (399, 1494), (392, 1480), (455, 1434), (480, 1428), (600.4, 1428)], 96, d); cuts = [cyl(52, 400, n=18).transform((T@mat((0, 0, -60)))[:3]) for T in RY(4, 380, 1470, 45, 'r')]
    [(s.part(f'inlet_mattress_{i+1}', cut(mt(59.4).rotate((0, -60*i-59.7, 0)), *cuts), 'lagging'), s.put(f'inlet_mattress_{i+1}')) for i in range(6)]
    jk = lambda d, g=0: L([(638.2+g, 1389.5), (640+g, 1389.5), (640+g, 1433.6+g*.6), (440+g, 1515.2+g), (398, 1515.2+g), (398, 1513.4+g), (439.6+g, 1513.4+g), (638.2+g, 1432.6+g*.6)], 96, d)
    [(s.part(f'inlet_jacket_{i+1}', cut(union(jk(59.8).rotate((0, -60*i-59.9, 0)), jk(4, 1.8).rotate((0, -60*i-2, 0))), *cuts), 'cladding'), s.put(f'inlet_jacket_{i+1}')) for i in range(6)]
    nrm = np.array((.379, .925)); 
    for i in range(6):
        for f in (.14, .84): r, y = 641-200*f+1.6, 1433.6+81.6*f+3.9; T = aim(at_(60*i+.0, r, y), at_(60*i, nrm[0], nrm[1]), 0); latch(T@mat((0, 0, 1.0), (0, 0, 90)))
        screws([RY(1, 643.6, 1412, 60*i+k, 'r')[0] for k in (-.9, .9)])
    # neck under the outlet flange
    core = L([(0, 300), (836, 300), (836, 1500), (0, 1500)], 128); nl = cut(neck(60, 928)-neck(1.5, 960), core); ns = cut(neck(63.4, 929)-neck(61.6, 960), core, box(3000, 3000, 1400, (0, 850, -90)))
    [(s.part(f'neck_lagging_{i+1}', nl ^ bx((-900 if i else .3, 0, 0), (-.3 if i else 900, 1800, 1200)), 'lagging'), s.put(f'neck_lagging_{i+1}')) for i in range(2)]
    for i in range(4): b = ns ^ M.extrude(poly([(0, 850)]+[(1500*cos(a), 850+1500*sin(a)) for a in np.linspace(90*i+.2, 90*i+89.8, 5)]), 1300); s.part(f'neck_sheet_{i+1}', max(b.decompose(), key=lambda q: q.volume()), 'cladding'); s.put(f'neck_sheet_{i+1}')
    s.part('neck_band', M.extrude(ell(542, 542, 850)-ell(539, 539, 850), 24), 'stainless'); s.put('neck_band', at=(0, 0, 896)); [latch(mat((542.4*cos(a), 850+542.4*sin(a), 908), (0, 0, a))@mat(rot=(90, 0, 90))) for a in (0, 180)]
    screws([mat((539*cos(a), 850+539*sin(a), z), (0, 0, a))@mat(rot=(0, 90, 0)) for a in (0.8, 180.8) for z in (862, 880)])
    tag(at_(30, 845, 720), at_(30, 1, 0), 90); tag(at_(150, 845, 720), at_(150, 1, 0), -90); tag(at_(100, 760, 0)[:1]+(-2119.4+FS-TS,)+at_(100, 560, 0)[2:], (0, -1, 0))

# ================================================================ UPTAKE to Z 12600
HB = ZG(11260); ZT = HB+360.           # seats of the uptake's springs, on the ship's steel; axis of its two carrying arms
def uptake():
    G = TC_GAS_OUT; f = dict(od=G['od'], pcd=G['pcd'], n=G['n'], d=24, t=40); y0 = GY; C = lambda z: mat((0, y0, z)); zb = UP0+3
    s.part('uptake_gasket', tube(990, 902, 2.6), 'gasket'); fu = s.part('uptake_flange', flange(G['od'], G['id'], 32, G['pcd'], G['n'], G['d']), 'steel')
    def pair(z):   # gasket joint at z: flange above (body up), bolts, nuts
        s.put('uptake_gasket', T=C(z+.2)); s.put(fu, T=C(z+3)@mat(rot=(180, 0, 0)))
    pair(UP0); T = [C(zb+32.3)@q for q in ring(28, G['pcd']/2, a0=180/28)]; bolts(24, T, 98, 'black_bolt', nutside=75.8)
    z1, z2 = zb+32, zb+32+430; W = [(465, z1), (465, z1+60)]
    for i in range(5): W += [(465+4, z1+70+i*58), (505, z1+74+i*58), (522, z1+82+i*58), (526, z1+94+i*58), (522, z1+106+i*58), (505, z1+114+i*58), (469, z1+118+i*58), (463, z1+124+i*58)]
    W += [(465, z2-60), (465, z2)]; W = np.array(W, float); d = np.gradient(W, axis=0); n = np.c_[d[:, 1], -d[:, 0]]; n /= np.linalg.norm(n, axis=1)[:, None]; b = lathe([tuple(q) for q in W]+[tuple(q) for q in (W-n*3)[::-1]], 96)
    s.part('uptake_bellows', b, 'stainless'); s.put('uptake_bellows', at=(0, y0, 0)); s.part('uptake_bellows_sleeve', tube(880, 872, 380), 'stainless'); s.put('uptake_bellows_sleeve', at=(0, y0, z1+4)); s.part('bellows_sleeve_ring', tube(901, 880.5, 14), 'steel'); s.put('bellows_sleeve_ring', at=(0, y0, z1+2))
    s.put(fu, T=C(z2+32)); s.put('uptake_gasket', T=C(z2+32.2)); s.put(fu, T=C(z2+35)@mat(rot=(180, 0, 0))); bolts(24, [C(z2+67.3)@q for q in ring(28, G['pcd']/2, a0=180/28)], 90, 'black_bolt', nutside=67.8)
    s.part('bellows_tie_lug', cut(box(144, 70, 20, (23, 0, 0), 3), cyl(31, 40, (60, 0, -20))), 'steel'); s.part('bellows_tie_rod', union(cyl(30, 660, n=18), thread(30, 130), thread(30, 130).translate((0, 0, 530))), 'zinc_bolt'); nn, ww = s.kind('nut_m30', lambda: nut(30), 'zinc_bolt'), s.kind('washer_m30', lambda: washer(30), 'zinc_bolt')
    for a in (0, 90, 180, 270) if False else (45, 135, 225, 315):
        for z, sg in ((zb+32+10.4, 1), (z2+32-32-10.4, -1)): s.put('bellows_tie_lug', T=C(z)@mat((595*cos(a), 595*sin(a), 0), (0, 0, a))); [s.put(k, T=C(z+q*sg*10.3+(0 if q*sg > 0 else 0)+o*q*sg)@mat((655*cos(a), 655*sin(a), 0), (0 if q*sg > 0 else 180, 0, a))) for k, o in ((ww, 0), (nn, 4.9)) for q in (1, -1)]
        s.put('bellows_tie_rod', T=C(zb+32-30-60+0)@mat((655*cos(a), 655*sin(a), 0), (0, 0, a)))
    # two clad lengths of duct
    za = z2+67; zm = 2380.; ze = UP1; seg_ = [(za, zm-1.5), (zm+1.5, ze)]
    s.part('uptake_duct_lower', tube(930, 914, zm-1.5-za-24, (0, 0, 24)) if False else tube(930, 914, zm-1.5-za-.4, (0, 0, .2)), 'steel'); s.put('uptake_duct_lower', at=(0, y0, za)); s.part('uptake_duct_upper', tube(930, 914, ze-zm-1.5-1, (0, 0, .5)), 'steel'); s.put('uptake_duct_upper', at=(0, y0, zm+1.5))
    s.part('uptake_loose_flange', cut(tube(1120, 931, 32, c=1.5), *[cyl(27, 40, T[:3, 3]+(0, 0, -4), n=12) for T in ring(28, 520, a0=180/28)]), 'steel'); s.put('uptake_loose_flange', at=(0, y0, zm-33.5)); s.put('uptake_gasket', at=(0, y0, zm-1.3)); s.put('uptake_loose_flange', at=(0, y0, zm+1.5)); s.part('uptake_top_flange', cut(tube(1098, 931, 32, c=1.5), *[cyl(27, 40, T[:3, 3]+(0, 0, -4), n=12) for T in ring(28, 520, a0=180/28)]), 'steel'); s.put('uptake_top_flange', at=(0, y0, ze-32)); bolts(24, [C(zm+33.8)@q for q in ring(28, 520, a0=180/28)], 90, 'black_bolt', nutside=67.8)
    arms = [bx((-50, -100, ZT-80), (50, 1800, ZT+80))]
    ia = 0; lag = lambda h: lathe([(465.4, 0), (541.2, 0), (541.2, h), (465.4, h)], 80, 179.4); 
    for zlo, zhi in ((za+36, zm-110), (zm+110, ze-60)):
        k = 3; h = (zhi-zlo)/k
        for j in range(k):
            z = zlo+j*h; key = f'{h:.0f}'; hit = z < ZT+80 and z+h > ZT-80
            for i in range(2):
                b = lag(h-1).rotate((0, 0, 90+180*i+.3)).translate((0, 850, z)); nm = f'uptake_lagging_{ia}_{i}'; s.part(nm, cut(b, *arms) if hit else b, 'lagging'); s.put(nm)
            for i in range(3):
                a = 120*i+20*j; q = lathe([(541.6, 0), (543.4, 0), (543.4, 20), (547, 24), (547, 30), (543.4, 34), (543.4, h+18), (541.6, h+18)][:0] or [(541.6, 0), (543.4, 0), (543.4, 20), (547, 24), (547, 30), (543.4, 34), (543.4, h-1), (541.6, h-1)], 96, 119.9)+lathe([(543.35, 1), (545.3, 1), (545.3, h-2), (543.35, h-2)], 96, 4).rotate((0, 0, -2)); q = dent(q.rotate((0, 0, a)).translate((0, 850, z)), .9, 100+ia*3+i, 'z', ln=90)
                nm = f'uptake_sheet_{ia}_{i}'; s.part(nm, cut(q, *arms) if hit else q, 'cladding'); s.put(nm); screws([on(mat((545.4*cos(a-1), 850+545.4*sin(a-1), z+w*h), (0, 0, a-1))@mat(rot=(0, 90, 0)), .9) for w in (.2, .37, .54, .71, .88)])          # clear of the bead near the lower edge
            if j: s.put(s.kind('uptake_seam_band', lambda: tube(1099, 1094.6, 30), 'stainless'), at=(0, 850, z-15)); [latch(mat((549.8*cos(a), 850+549.8*sin(a), z), (0, 0, a))@mat(rot=(90, 0, 90))) for a in (-20, 100, 220)]
            ia += 1
        for z in (zlo-9, zhi-1): [s.put(s.kind('uptake_end_cap_half', lambda: lathe([(465.5, 0), (548, 0), (548, 8), (465.5, 8)], 48, 179.8), 'cladding'), at=(0, 850, z), rot=(0, 0, r)) for r in (.1, 180.1)]
    # two carrying arms on spring supports; what these stand on is the ship's (port uptake_seat): the engine's outline shows no steel over the turbochargers
    s.part('uptake_carrying_arm', cut(union(box(295, 80, 12, (128.5, 0, 60)), box(295, 80, 12, (128.5, 0, -60)), box(295, 12, 120, (128.5, 0, 0)), box(12, 90, 150, (-14, 0, 0)), box(12, 80, 124, (271, 0, 0))), cyl(25, 60, (174, 24, -90), n=14)), 'steel')
    for sg in (1, -1):
        s.put('uptake_carrying_arm', T=mat((0, 850+sg*486, ZT), (0, 0, 90*sg))); T = mat((-sg*24, 850+sg*660, HB+.4))
        s.put(s.kind('spring_support_can', lambda: cut(union(cyl(150, 240, c=4), box(200, 124, 14, (0, 0, 7), 2)), cyl(136, 240, (0, 0, 16)), box(200, 40, 150, (0, 0, 125))), 'paint_green'), T=T); s.put(s.kind('spring_support_spring', lambda: spring(104, 16, 180, 6), 'steel'), T=T@mat((0, 0, 16.4))); s.put(s.kind('spring_support_plate', lambda: cyl(130, 14.7, c=1), 'steel'), T=T@mat((0, 0, 196.3)))
        s.put(s.kind('spring_support_spindle', lambda: union(cyl(40, 30, c=2), thread(24, 130).translate((0, 0, 29))), 'zinc_bolt'), T=T@mat((0, 0, 211.4))); s.put(s.kind('nut_m24', lambda: nut(24), 'zinc_bolt'), T=T@mat((0, 0, 360-66.4-20.8-3.4))); s.put(s.kind('washer_m24', lambda: washer(24), 'zinc_bolt'), T=T@mat((0, 0, 360-66.4-3.9))); s.put(s.kind('nut_m24', lambda: 0, 'zinc_bolt'), T=T@mat((0, 0, 360-54+.2)))
        bolts(12, [T@mat((a, b, 14.2)) for a in (-88, 88) for b in (-46, 46)], 30)

def build():
    fs = [f for f in (globals().get(n) for n in 'rotor compressor silencer bearings services turbine cladding uptake'.split()) if f]
    with s.frame(at=(TC_X, 0, TC_Z)):
        for f in fs:
            t0 = time.time()
            with s.frame(at=(0, FS if f in (compressor, silencer) else TS if f in (turbine, cladding, uptake) else 0, 0)): f()
            print(f.__name__, len(s.I), round(time.time()-t0, 1), 's')
    for y in TC_Y:
        with s.frame(at=(TC_X, y, TC_Z)):
            s.port('uptake_out', (0, TC_GAS_OUT['y'], UP1), (0, 0, 1), 'hall', 930, 'the end of the engine\'s delivery: loose flange 1098/931, 32 thick, 28 holes for M24 on 1040, first hole 6.43 degrees off X; the gasket on top, the bolts and the nuts under the flange are the ship\'s')
            [s.port('uptake_seat', (-24*q, 660*q, HB), (0, 0, -1), 'hall', 0, 'foot 200 x 124 of a spring support, two bolts M12 at +-88 (four holes, +-46 across): a beam of the ship under it, its top at Z 11260') for q in (1, -1)]
            G, A = TC_GAS_IN, TC_AIR_OUT; s.port('gas_in', (0, G['y'], 0), (0, 1, 0), 'exhaust', G['id'], 'flange 790/600, 40 thick, 20 holes for M27 on 725, first hole 9 degrees off the axis; room for nuts behind it')
            s.port('air_out', (A['x']-TC_X, A['y'], SEAT-2.7), (0, 0, -1), 'air', A['id'], 'flange 790/620, 40 thick, 20 holes for M24 on 725, first hole 9 degrees off X; the place is the lower side of the gasket; gasket and the nuts on top are here')
            s.port('feet_compressor_end', (0, -610, SEAT), (0, 0, -1), 'air', 0, '8 bolts M30 at x +-450, +-280, y -715, -505; dowels 26 at x +-365, y -610'); s.port('feet_turbine_end', (0, 413, SEAT), (0, 0, -1), 'air', 0, '6 bolts M24 at x +-450, +-360, +-270, y 435')
            s.port('oil_in', (-500, -640, -470), (-1, 0, 0), 'pipes', 60, 'flange fl(60): 174/134, 4 x M16'); s.port('oil_out', (-500, -390, -895), (-1, 0, 0), 'pipes', 76, 'flange fl(76): 190/150, 4 x M16'); s.port('casing_drain', (260+92.4*2+13, 50, -1010), (1, 0, 0), 'pipes', 48, 'the valve\'s flange stands 12.4 behind this place')
            for i, k in enumerate(('speed', 'vibration', 'bearing_temperature')): s.port(f'{k}_cable', (539, -657+40*i, 411), (0, 0, -1), 'wiring', 14, 'gland under the junction box; lead the cable down outside the hand-hole cover')
    one = list(s.I); s.I = [(n, mat((0, y, 0))@T, c) for y in TC_Y for n, T, c in one]
    st = {1: [[(-22, 45), (5, 70), (5, -70)]], 2: [[(-38, 35), (-30, 60), (0, 70), (30, 60), (38, 35), (30, 8), (-38, -70), (40, -70)]], 3: [[(-36, 70), (34, 70), (0, 14), (28, 4), (38, -26), (28, -58), (0, -70), (-38, -56)]], 4: [[(20, -70), (20, 70), (-42, -30), (42, -30)]]}      # stencilled numbers 1 to 4
    for k, y in enumerate(TC_Y):
        b = CS.batch_boolean([CS.batch_hull([circ(*a, 17), circ(*c, 17)]) for q in st[4-k] for a, c in zip(q, q[1:])], m3.OpType.Add); s.put(s.part(f'turbocharger_number_{4-k}', M.extrude(reads(b), .8), 'plastic_black'), T=mat((TC_X, y, TC_Z))@aim((0, -2110.2+FS, 545), (0, -1, 0)))
if __name__ == '__main__': 
    from fit import seat, guests
    from fit import land, wells
    build()
    land(s, [('lug_closing_collar', ['collar_rivet'], 'casing_sheet*', 7), ('cladding_door', ['latch_*', 'cladding_door_handle'], 'casing_sheet*', 10), ('latch_base', ['latch_lever'], ['*_jacket_*', '*sheet*', 'cladding_door'], 12), ('thermo_pocket_180', ['thermo_case*', 'thermo_glass*'], ['bearing_casing', 'compressor_volute_casing'], 8), ('mat_strap', ['mat_buckle'], 'noise_lagging_mat', 5),
             ('warning_plate', ['warning_mark*', 'rivet_5'], ['casing_sheet*', 'silencer_end_cover'], 16), ('oil_outlet_pipe', ['oil_outlet_collar'], 'oil_outlet_flange', 3), ('sump_sight_disc', [], 'sump_sight_glass', 6), ('drain_cock_lever', [], 'sump_drain_cock', 30), ('volute_blank_plug', [], 'compressor_volute_casing', 90),
             ('bellows_sleeve_ring', ['uptake_bellows_sleeve'], 'uptake_flange', 3), ('gas_side_sealing_plate', [], 'turbine_side_labyrinth', 10), ('bearing_heat_shield', ['bearing_heat_blanket'], 'bearing_casing', 18)])
    from fit import gripped; gripped(s, 'cladding_screw')
    s.drill(skip=('cladding_screw', 'panel_screw_m8', 'rotor_shaft'))
    with guests(s, dict(air=['hex_m24_110*'])): seat(s, [('noise_lagging_mat*', 'air:_hex_m24_110*', 'body')])
    seat(s, [(w, '*', 'body') for w in ('*lagging_*', '*mattress*', 'silencer_felt_segment*')]+[('*', 'hex_m*', .5), ('*', 'nut_m*', .5)]+
            [(w, 'cladding_screw', 'body') for w in ('*_sheet_*', '*trim', '*_jacket_*', '*seam_band*')]+[(w, 'panel_screw_m8', 'body') for w in ('silencer_grille_frame*', 'silencer_grille_panel*', 'silencer_rim_ring*')]+[('casing_sheet*', '*corner_trim', 'body'), ('uptake_sheet_*_0', 'uptake_sheet_*_[12]', 'body'), ('uptake_sheet_*_1', 'uptake_sheet_*_2', 'body')]+
            [(q, 'latch_base', 'body') for q in ('neck_band*', '*_seam_band*')]+[('latch_base', 'cladding_screw', 'body')]+[(q, 'collar_rivet', 'body') for q in ('casing_*', 'lug_closing_collar')]+
            [('compressor_volute_casing*', q, 'body') for q in ('volute_drain_plug', 'silencer_tie_rod', 'thermo_pocket_180')]+[('bearing_casing*', q, 'body') for q in ('saddle_standoff', 'pipe_union_28', '*_pipe', 'sensor_plug', 'rotation_arrow', 'maker_plate', 'dip_stick', '*_tube')]+
            [('washing_water_vessel*', 'washing_vessel_outlet', 'body'), ('turbine_shroud_ring*', 'nozzle_ring_pin', 'body'), ('dip_stick_boss', 'dip_stick*', 'body'), ('silencer_disc_*', 'silencer_tie_rod', 'body'), ('emergency_oil_tank_cover*', 'wash_tube_stand', 'body'), ('silencer_rear_wall*', 'clamp_*', 'body'), ('silencer_rear_wall*', 'washing_nozzle', 'body'), ('cladding_door*', 'latch_base', 'body'), ('latch_lever', 'latch_base', 'body')]+
            [('run_down_oil_nozzle*', 'run_down_oil_pipe*', 'body'), ('bearing_casing', 'run_down_oil_pipe*', 'body'), ('oil_baffle_plate*', '*_pipe', 'body'), ('tube_saddle*', '*_tube', 'body'), ('washing_tee', 'washing_ring_main', 'body'), ('clamp_half_*', '*_tube', 'body'), ('clamp_half_*', '*_pipe', 'body'), ('gauge_case*', 'gauge_stem*', 'body'), ('small_handwheel', 'washing_vessel_valve', 'body')]+
            [('valve_bonnet*', 'valve_spindle*', 'body'), ('handwheel*', 'valve_spindle*', 'body'), ('handwheel*', 'valve_bonnet*', 'body')], spare=('*_tie_rod*', 'hex_m*', '*nut*', '*stud*', '*bolt*'), crumb=6000.)
    wells(s, [('uptake_duct_lower', None, 40, 30), ('uptake_lagging_*', 30, 10, 200), ('uptake_sheet_*', 30, 10, 200)])
    s.save()
