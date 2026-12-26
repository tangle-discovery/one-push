"""Fuel side: common-rail unit along the cylinder block, high-pressure pipes and injectors, supply unit with its risers.
Places from the maker's own sheets (layout.py, maker.json): both rails side by side in a box on the upper platform, supply unit with eight fuel pumps in a Vee and six servo pumps in a circle. Everything smaller than that (wall thicknesses, bolt sizes, inner bores) is assumed unless a comment says otherwise."""
import sys, os; [os.environ.setdefault(k, "1") for k in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS")]; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from scipy.linalg import solveh_banded
from kit import *; from layout import *; from seats import let_in, pierce, engrave, lettering, ACT_PORT, PORT_DIR
s = Sub('fuel')
OUTW, INW, UP, DN, YP, YM = (-1, 0, 0), (1, 0, 0), (0, 0, 1), (0, 0, -1), (0, 1, 0), (0, -1, 0)
FR, SR, CR, RR = RAIL['fuel'], RAIL['servo'], (-2440, 7520), (-1955, 7190)          # axes (x, z): fuel rail, servo-oil rail; ours: control-oil rail beside the fuel rail, common return low between the two
SH = (FR[0]+1610, 0, FR[1]-7880); FROD = 170                                                  # the injection control unit is modelled round a fuel rail at (-1610, 7880) and carried to its place
OPEN = ()                                                                         # places at which the doors of the rail box stand open: none in the standing engine, a pose for the page
ONE = bool(os.environ.get("ONE")); RN = [3, 4] if ONE else range(N)                      # ONE=1: cylinder 4 alone, for a quick test
PM = (1, -1); Z_DK = GAL_FUEL[2][0]
def B(d, L, pts, to, m='zinc_bolt', head='hex'): s.bolted(d, [aim(p, to) for p in pts], L, m, head)
def snb(d, up, below, pts, to, m='steel'):
    """stud, washer and nut as three pieces, at every point"""
    a = s.kind(f'stud_m{d}_{up:.0f}_{below:.0f}', lambda: stud(d, up, below), m); w = s.kind(f'washer_m{d}', lambda: washer(d), 'zinc_bolt'); n = s.kind(f'nut_m{d}_b', lambda: nut(d), 'black_bolt')
    for p in pts: T = aim(p, to); s.put(a, T=T); s.put(w, T=T); s.put(n, T=T@mat((0, 0, max(2, .16*d))))
def under(pts, d):
    """plate and nut M16 under the grating, d below the seat of each screw: the feet stand on open bars"""
    s.kind('grating_plate', lambda: box(120, 120, 8, (0, 0, -4), 1)-cyl(17, 20, (0, 0, -12)), 'galv')
    for x, y, z in pts: s.put('grating_plate', at=(x, y, z-d)); s.put(s.kind('nut_m16', lambda: nut(16), 'zinc_bolt'), at=(x, y, z-d-8.2), rot=(180, 0, 0))
def once(name, make, material, **k):
    if name not in s.P: s.part(name, make(), material)
    return s.put(name, **k)
def unionnut(d, h): return cut(union(M.extrude(hexagon(d), h*.7) ^ lathe([(0, 0), (d*.53, 0), (d*.577, d*.05), (d*.577, h), (0, h)], 24), lathe([(0, h*.7-.1), (d*.46, h*.7-.1), (d*.44, h*.92), (d*.38, h), (0, h)], 24)), cyl(d*.55, h+2, (0, 0, -1)))
def plugscrew(d): return union(cyl(1.5*d, .22*d, c=1), M.extrude(hexagon(1.1*d), .75*d) ^ lathe([(0, 0), (.6*d, 0), (.6*d, .66*d), (.5*d, .75*d), (0, .75*d)], 24))
def drill(a, b, d): a, b = np.array(a, float), np.array(b, float); return cyl(d, float(np.linalg.norm(b-a)), tuple(a), tuple(b-a), n=12)
def circle(n, r, a0=0): return [(r*cos(a0+360*k/n), r*sin(a0+360*k/n)) for k in range(n)]
def sensor(at, to, n='pressure_sensor', roll=0):
    """pressure transmitter: hexagon, can, plug, gland. Returns where its cable starts and which way it goes"""
    T = aim(at, to, roll); once(n+'_body', lambda: union(cyl(20, 12), M.extrude(hexagon(32), 18).translate((0, 0, 10)), cyl(27, 62, (0, 0, 27), c=2)), 'stainless', T=T); once(n+'_plug', lambda: union(cyl(24, 26, (0, 0, 89.3), c=2), box(20, 34, 16, (0, 10, 107), 2)), 'plastic_black', T=T); once(n+'_gland', lambda: cyl(15, 16, (0, 27.2, 107), 'y', c=1), 'brass', T=T)
    return (T@np.array([0, 43, 107, 1]))[:3], T[:3, 1]
_c = {}
def soft(pts, R=62, step=8):
    """centre line of a cable: one smooth curve near the points, straight out of both glands, no bend tighter than R where there is room. Smoothing spline, stiffened until it is soft enough"""
    P = [np.array(pts[0], float)]
    for p in pts[1:]:
        if np.linalg.norm(np.array(p, float)-P[-1]) > .5: P.append(np.array(p, float))
    P = np.array(P); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; n = max(12, int(L[-1]/step)); u = np.linspace(0, L[-1], n+1); h = L[-1]/n
    q0 = np.stack([np.interp(u, L, P[:, k]) for k in range(3)], 1); a, b = P[1]-P[0], P[-1]-P[-2]; a /= np.linalg.norm(a); b /= np.linalg.norm(b)
    for k in range(3): q0[k] = P[0]+a*h*k; q0[-1-k] = P[-1]-b*h*k
    D = np.zeros((n-1, n+1)); r = np.arange(n-1); D[r, r] = 1; D[r, r+1] = -2; D[r, r+2] = 1; DD = D.T@D; fr = np.arange(3, n-2); fx = np.r_[0:3, n-2:n+1]
    def rad(q):
        d = np.diff(q, axis=0); l = np.linalg.norm(d, axis=1); d = d/l[:, None]; return (l[1:]+l[:-1])/2/np.maximum(np.arccos(np.clip((d[1:]*d[:-1]).sum(1), -1, 1)), 1e-6)
    best = None; w = 20.
    for _ in range(40):
        A = np.eye(n+1)+w*DD; q = q0.copy(); F = A[np.ix_(fr, fr)]; q[fr] = solveh_banded(np.stack([np.r_[[0]*k, np.diagonal(F, k)] for k in (2, 1, 0)]), q0[fr]-A[np.ix_(fr, fx)]@q0[fx]); m = rad(q).min()
        if best is None or m > best[0]: best = (m, q)
        if m >= R: break
        w *= 1.6
    return best[1], rad(best[1]), best[0]
def cable(pts, d=9, tie=250, name='sensor_cable', mt='cable_black', R=62):
    """a cable as one smooth sagging curve, its ties on the straight stretches between the bends; the same run on every cylinder is built once"""
    k = (name, d, tuple(tuple(np.round(p, 1)) for p in pts))
    if k in _c:
        for q in _c[k]: s.I.append((q[0], s.stack[-1]@q[1], s.cylno))
        return
    n0 = len(s.I); w = np.linalg.inv(s.stack[-1]); q, r, m = soft(pts, R); n = len(q)-1; l = np.linalg.norm(np.diff(q, axis=0), axis=1); L = np.r_[0, np.cumsum(l)]; nt = int(round(L[-1]/250)) if L[-1] > 260 else 0; at = [0]
    for i in range(nt):
        z = L[-1]*(i+.5)/nt; c = [j for j in range(4, n-3) if abs(L[j]-z) < 75]; at.append(max(c, key=lambda j: min(r[j-2:j+1]))) if c else None
    for a, b in zip(at, at[1:]+[n]):                                                 # a little sag between the ties, more where the cable runs level
        lv = np.hypot(*(q[b]-q[a])[:2])/max(1, np.linalg.norm(q[b]-q[a])); g = min(9, .0001*(L[b]-L[a])**2)*lv
        for j in range(a+1, b): q[j, 2] -= g*math.sin(math.pi*(L[j]-L[a])/(L[b]-L[a]))**2
    if ONE: print(f'   {name} {len(_c)+1}: length {L[-1]:.0f}, tightest bend {m:.0f}, {nt} ties') if m < 60 else None
    keep = [0]; f = np.diff(q, axis=0); f /= np.linalg.norm(f, axis=1)[:, None]
    for j in range(1, n):
        if f[keep[-1]]@f[j] < math.cos(math.radians(3)) or L[j]-L[keep[-1]] > 90: keep.append(j)
    p = q[keep+[n]]; T = np.gradient(p, axis=0); T[0], T[-1] = p[1]-p[0], p[-1]-p[-2]; T /= np.linalg.norm(T, axis=1)[:, None]; e = np.cross((0, 0, 1.) if abs(T[0][2]) < .9 else (1., 0, 0), T[0]); V = []; sec = [(d/2*cos(45*k), d/2*sin(45*k)) for k in range(8)]
    for i, tt in enumerate(T): e = e-tt*(e@tt); e /= np.linalg.norm(e); g = np.cross(tt, e); V += [p[i]+x*e+y*g for x, y in sec]
    i = np.arange(8); j = (i+1) % 8; F = [x for a in range(len(p)-1) for x in (np.c_[a*8+i, a*8+j, (a+1)*8+j], np.c_[a*8+i, (a+1)*8+j, (a+1)*8+i])]; cap = np.array([(0, k, k+1) for k in range(1, 7)]); F += [cap[:, ::-1], cap+(len(p)-1)*8]
    s.put(s.part(f'{name}_{len(_c)+1}', solid(np.array(V), np.concatenate(F)), mt))
    tk = s.kind(f'cable_tie_{d:g}', lambda: union(tube(d+2.6, d-.4, 5, (0, 0, -2.5)), box(5, 4.4, 6.4, (0, d/2+2.6, 0), .8), box(1.4, 9, 4, (1.4, d/2+7, 0))), 'plastic_black')
    for j in at[1:]: s.put(tk, at=q[j], to=q[j+1]-q[j-1])
    _c[k] = [(x[0], w@x[1]) for x in s.I[n0:]]
def saddleclamp(at, along, to, od, w=34):
    """low block clamp: strap over a small pipe with two cap screws, on a block that sits on the surface on the `to` side"""
    k = f'{od}_{w}'; T = np.eye(4); z = -np.array(to, float); z /= np.linalg.norm(z); a = np.array(along, float); a /= np.linalg.norm(a); z = z-a*(z@a); z /= np.linalg.norm(z); T[:3, 2] = z; T[:3, 1] = a; T[:3, 0] = np.cross(a, z); T[:3, 3] = at; e = od/2+13
    once(f'saddle_strap_{k}', lambda: cut(union(box(2*e+20, w, 8, (0, 0, 4.5), 1), cyl(od+14, w, (0, -w/2, 0), 'y') ^ box(300, w+2, 200, (0, 0, 100.5))), [cyl(od+.6, w+4, (0, -w/2-2, 0), 'y')]+[cyl(9, 30, (q, 0, -5), n=10) for q in (e, -e)]), 'galv', T=T)
    once(f'saddle_block_{k}', lambda: cut(box(2*e+20, w, od/2+9, (0, 0, -od/4-4.5), 1), cyl(od+.6, w+4, (0, -w/2-2, 0), 'y')), 'plastic_black' if od < 30 else 'galv', T=T)
    s.bolted(8, [T@mat((q, 0, 8.5)) for q in (e, -e)], od/2+(28 if od < 30 else 14), 'zinc_bolt', 'cap')          # the small ones go through their block 10 into the cover

# ================================================================ stands of the two rails, one a cylinder, on the brackets of the upper platform (`gallery`, port rail_unit_seat, top at Z 6868)
YS, ZST = -610, 6868.3
s.part('rail_stand', cut(union(xz(poly([(-2400, 6888), (-1520, 6888), (-1520, 7625), (-1800, 7625), (-1800, 7330), (-1845, 7090), (-2065, 7090), (-2110, 7330), (-2110, 7625), (-2400, 7625)], [circ(-2255, 7220, 150), circ(-1660, 7220, 130)]), -12, 12), bx((-2440, -44, ZST), (-1480, 44, 6890.5), 2), *[bx((x-150, -44, 7622), (x+150, 44, 7640), 2) for x in (FR[0], SR[0])], bx((-2064, -36, 7084), (-1846, 36, 7096.5), 1), bx((-2406.5, -42, 6889), (-2394, 42, 7623), 1), bx((-1526, -42, 6889), (-1514, 42, 7623), 1)),
    [cyl(22, 60, (x, y, 6850), n=14) for x in (-2330, -1955, -1600) for y in (-29, 29)]+[cyl(22, 60, (x+a, y, 7600), n=14) for x in (FR[0], SR[0]) for a in (-85, 85) for y in (-28, 28)]+[xz(CS.batch_hull([circ(-2166, 7570, 40, 16), circ(-2194, 7570, 40, 16)]), -20, 20)]), 'paint_green', 'welded stand: both rails lie on it side by side, the common return between them')
s.part('rail_saddle', cut(bx((-150, -44, -160), (150, 44, -1), 4), [cyl(171, 100, (0, -50, 0), 'y')]+[cyl(.94*30+.1, 140, (q, 0, -139)) for q in (-118, 118)]+[cyl(20, 45, (a, y, -161), n=12) for a in (-85, 85) for y in (-28, 28)]), 'cast_paint')
s.part('rail_cap', cut(union(bx((-150, -44, 1), (150, 44, 60), 5), cyl(236, 88, (0, -44, 0), 'y', c=5) ^ bx((-140, -45, 1), (140, 45, 130))), [cyl(171, 100, (0, -50, 0), 'y')]+[cyl(33, 100, (q, 0, -5), n=14) for q in (-118, 118)]), 'cast_paint')
s.part('lifting_eye', cut(union(cyl(44, 10, c=2), cyl(24, 24), tube(74, 40, 18, (0, -9, 48), 'y', c=5))), 'forged')
def stand(y, cy=1e9):
    with s.frame(at=(0, y, 0)):
        s.put('rail_stand'); _p = [(x, q, 6890.5) for x in (-2330, -1955, -1640) for q in (-29, 29)]; B(20, 50, _p, UP); s.many(s.kind('nut_m20', lambda: nut(20), 'black_bolt'), [mat((x, y, z-32.8), (180, 0, 0)) for x, y, z in _p])      # through the top flange of the bracket, nut under it
        for x, z in (FR, SR): s.put('rail_saddle', at=(x, 0, z)); s.put('rail_cap', at=(x, 0, z)); snb(30, 62, 180, [(x+q, 0, z+60) for q in (-118, 118)], UP); B(20, 50, [(x+a, q, z-178) for a in (-85, 85) for q in (-28, 28)], DN)
        saddleclamp((RR[0], 0, RR[1]), YP, DN, 168, 60) if abs(y+cy-12060) > 9 else None; saddleclamp((CR[0], 0, CR[1]), YP, INW, 48)
for i in RN:
    with s.frame(at=(0, CYL[i], 0), cyl=i+1): stand(YS, CYL[i]); stand(-YS) if i == 13 else None

# ================================================================ rails: forged thick pipes, one length per cylinder (assumed), flanged and studded together
RF = dict(od=300, pcd=236, n=8, d=30, t=46)
def rail_forging(boss):
    a = union(cyl(170, 1679, (0, -839.5, 0), 'y'), *[lathe([(0, 0), (RF['od']/2-3, 0), (RF['od']/2, 3), (RF['od']/2, RF['t']-3), (RF['od']/2-3, RF['t']), (88, RF['t']), (85.5, RF['t']+16), (0, RF['t']+16)]).rotate((90*q, 0, 0)).translate((0, 839.5*q, 0)) for q in PM], *boss)
    return cut(a, [cyl(84, 1700, (0, -850, 0), 'y')]+[cyl(RF['d']*1.1, 80, (x, q, z), 'y', n=14) for q in (-860, 780) for x, z in circle(8, 118, 22.5)])
D45 = (-.7071, 0, .7071)
BOSS_F = [(-390, OUTW), (390, OUTW), (460, UP), (-460, UP), (300, UP)]; BOSS_S = [(-390, OUTW), (90, DN), (460, UP), (-460, UP), (400, OUTW)]
def bosses(L): return [cyl(140 if y == 90 else 74, 104, (0, y, 0), to, c=3) for y, to in L]
s.part('fuel_rail', cut(rail_forging(bosses(BOSS_F)+[box(168, 236, 60, (0, 0, -58), 4)]), [cyl(22, 130, (0, y, 0), to, n=12) for y, to in BOSS_F]+[cyl(30, 120, (0, 0, -100), n=14)]), 'forged')
s.part('servo_rail', cut(rail_forging(bosses(BOSS_S)+[cyl(34, 90, (0, 270, 0), DN, c=2)]), [cyl(44 if y == 90 else 22, 130, (0, y, 0), to, n=16) for y, to in BOSS_S]+[cyl(40, 130, (0, 95, 0), n=20), cyl(10, 130, (0, 270, 0), DN, n=10)]), 'forged', 'the hole on top feeds the control unit of the exhaust valve straight upwards')
s.part('rail_joint_ring', tube(110, 86, .9, (0, -.45, 0), 'y'), 'copper'); s.part('rail_plug', plugscrew(40), 'steel')
s.part('rail_blind_flange', cut(union(cyl(300, 46, (0, .5, 0), 'y', c=3), cyl(120, 30, (0, 46, 0), 'y', c=4)), [cyl(33, 80, (x, -10, z), 'y', n=14) for x, z in circle(8, 118, 22.5)]), 'forged')
RI = dict(fuel=dict(od=170, pcd=125, n=6, d=20, t=30), servo=dict(od=200, pcd=155, n=8, d=20, t=34))                  # flange of the riser under each end block; pipes 60 and 102
for nm, bo in (('fuel', 36), ('servo', 72)):      # at the gear bay each half ends in a block: riser from below, safety valve on top
    f_ = RI[nm]; s.part('rail_end_block_'+nm, cut(union(cyl(300, 46, (0, .5, 0), 'y', c=3), cyl(172, 146, (0, 46, 0), 'y', c=5), cyl(120, 172, (0, 95, 0), DN), cyl(f_['od'], 34, (0, 95, -204), c=3), cyl(90, 150, (0, 95, 0)), box(130, 130, 24, (0, 95, 156), 3)), [cyl(84, 150, (0, -5, 0), 'y'), cyl(bo, 210, (0, 95, 0), DN), cyl(30, 175, (0, 95, 0))]+[cyl(30.8, 54, (x, -10, z), 'y', n=14) for x, z in circle(8, 118, 22.5)]+[cyl(17.5, 32, (a, 95+b, -206), n=12) for a, b in circle(f_['n'], f_['pcd']/2, 180/f_['n'])]), 'forged')
def railstuds(y, x, z, one=0):
    w = s.kind('washer_m30', lambda: washer(30), 'zinc_bolt'); n = s.kind('nut_m30_b', lambda: nut(30), 'black_bolt'); st = s.kind('rail_stud', lambda: union(cyl(28, 110, (0, 0, -55), n=14), thread(30, 40).translate((0, 0, 48)), thread(30, 40).translate((0, 0, -88))), 'steel')
    for a, b in circle(8, 118, 22.5):
        s.put(st if not one else s.kind('rail_stud_tapped', lambda: union(cyl(28, 129.5, (0, 0, -87.5), n=14), thread(30, 40).translate((0, 0, 1)), thread(30, 40).translate((0, 0, -88))), 'steel'), T=aim((x+a, y, z+b), (0, one or 1, 0)))
        for q in PM if not one else (-one,): U = aim((x+a, y+q*47.2, z+b), (0, q, 0)); s.put(w, T=U); s.put(n, T=U@mat((0, 0, 5)))
for i in RN:
    with s.frame(at=(0, CYL[i], 0), cyl=i+1):
        for nm, (x, z) in (('fuel_rail', FR), ('servo_rail', SR)):
            s.put(nm, at=(x, 0, z))
            if i not in (0, 7): s.put('rail_joint_ring', at=(x, -840, z)); railstuds(-840, x, z)
            for q, c in ((-1, i == 0), (1, i == 13), (1, i == 6), (-1, i == 7)):
                if c and i in (6, 7): s.put('rail_end_block_'+nm[:-5], at=(x, q*840, z), rot=(0, 0, 0 if q > 0 else 180)); s.put('rail_joint_ring', at=(x, q*840, z)); railstuds(q*840, x, z, q)
                elif c: s.put('rail_blind_flange', at=(x, q*840, z), rot=(0, 0, 0 if q > 0 else 180)); railstuds(q*840, x, z)
def small_rail(od, y0, y1): return tube(od, od*.5, y1-y0, (0, y0, 0), 'y')
for nm, (x, z), od in (('control_oil', CR, 48), ):
    s.part(nm+'_rail_pipe', small_rail(od, 222, 1458), 'stainless'); s.part(nm+'_rail_flange', cut(union(plate(rrect(od*2.1, od*2.1, 12), 20, 1.5), cyl(od*1.35, 34, c=3)), [cyl(od+.4, 40, (0, 0, -2))]+[cyl(15, 40, (a*od*.74, b*od*.74, -5), n=12) for a in PM for b in PM]), 'steel')
    s.part(nm+'_rail_end_pipe', small_rail(od, 222, 735), 'stainless'); s.part(nm+'_rail_end_plug', union(cyl(od*1.5, 40, (0, 0, 0), c=3), M.extrude(hexagon(od*1.1), 24).translate((0, 0, 40))), 'steel')
def smallrails(i):
    for nm, (x, z), od in (('control_oil', CR, 48), ):
        for q in PM:
            s.put(nm+'_rail_flange', at=(x, q*221, z), to=(0, q, 0)); B(12, 34, [(x+a*od*.74, q*241, z+b*od*.74) for a in PM for b in PM], (0, q, 0), head='cap')
        if i not in (6, 13): s.put(nm+'_rail_pipe', at=(x, 0, z))
        elif i == 6: s.put(nm+'_rail_end_pipe', at=(x, 0, z))                       # to the socket of the riser over the gear bay
        elif i == 13: s.put(nm+'_rail_end_pipe', at=(x, 0, z)); s.put(nm+'_rail_end_plug', at=(x, 735.5, z), to=YP)
        if i == 7: s.put(nm+'_rail_end_pipe', at=(x, -957, z))
        if i == 0: s.put(nm+'_rail_end_pipe', at=(x, -957, z)); s.put(nm+'_rail_end_plug', at=(x, -735.5, z), to=YM)

# ================================================================ injection control unit (one per cylinder), its three rail valves and quantity pistons
QY = (-130, 0, 130); HY = (-160, 0, 160); QX = -1845
def icu_body():
    a = union(bx((-1960, -205, 7350), (-1725, 205, 7780), 9), bx((-1740, -128, 7590), (-1482, 128, 7788), 6), *[bx((-1972, y-52, 7560), (-1950, y+52, 7722), 3) for y in QY], *[box(104, 20, 104, (-1800, q*210, 7600), 4) for q in PM], *[cyl(76, 12, (-1765, y, 7779), c=2) for y in HY])
    H = [cyl(64, 300, (QX, y, 7349)) for y in QY]+[drill((QX, y, 7640), (QX, y, 7750), 26) for y in QY]+[cyl(40, 95, (-1892, y, 7690), n=20) for y in QY]                    # quantity cylinders; upward passage; control-valve pockets
    H += [drill((QX, y, 7735), (-1765, h, 7760), 13) for y, h in zip(QY, HY)]+[drill((-1765, h, 7752), (-1765, h, 7800), 16) for h in HY]                                   # to the high-pressure outlets
    H += [cyl(18, 88, (-1975, y+q, 7640), 'x', n=12) for y in QY for q in (-22, 22)]+[drill((-1892, y, 7692), (-1892, y, 7663), 7) for y in QY]+[drill((-1892, y, 7668), (QX, y, 7668), 10) for y in QY]+[cyl(32, 60, (-1800, q*170, 7600), (0, q, 0), n=16) for q in PM]
    H += [cyl(34, 120, (-1610, 0, 7690), n=16), drill((-1610, 0, 7705), (-1880, 65, 7705), 26), cyl(26, 330, (-1880, -165, 7705), 'y', n=14)]                                   # fuel in from the rail, cross gallery; led to the side, past the riser of the middle metering room
    H += [cyl(44, 130, (-1720, y, 7420), OUTW, n=16) for y in (-90, 90)]+[cyl(17, 40, (-1722, y+a*34, 7420+b*34), OUTW, n=10) for y in (-90, 90) for a in PM for b in PM]+[bx((-1962, y-14, 7370), (-1944, y+14, 7540), 3) for y in (-65, 65)]+[bx((-1950, q*206-7, 7460), (-1870, q*206+7, 7750), 3) for q in PM]
    H += [cyl(37, 260, (-1610+a*112, b*75, 7560), n=16) for a in PM for b in PM]
    return cut(a, H)
s.part('injection_control_body', icu_body(), 'forged')
s.part('quantity_sleeve', cut(cyl(63.4, 286, (0, 0, 7352), c=1), [cyl(46, 300, (0, 0, 7349))]+[drill((0, 0, z), (60*cos(t), 60*sin(t), z), 8) for z in (7420, 7600) for t in range(0, 360, 60)]), 'ground')
s.part('quantity_piston', union(lathe([(0, 7455), (20, 7455), (22.98, 7458)]+[(r, 7470+12*k+d) for k in range(6) for r, d in ((22.98, 0), (21.2, .5), (21.2, 2.5), (22.98, 3))]+[(22.98, 7567), (20, 7570), (0, 7570)]), cyl(11, 200, (0, 0, 7258))), 'ground')
s.part('quantity_cap', cut(union(cyl(112, 26, (0, 0, 7323.5), c=3), cyl(45, 20, (0, 0, 7341)), cyl(52, 40, (0, 0, 7285), c=2)), [cyl(12, 90, (0, 0, 7275), n=14)]+[cyl(13, 60, (a, b, 7310), n=10) for a, b in circle(6, 44, 30)]), 'steel')
s.part('quantity_sensor', union(cyl(44, 33, (0, 0, 7251.5), c=3)-cyl(12, 40, (0, 0, 7255)), cyl(24, 26, (-18, 0, 7266), OUTW, n=16)), 'stainless')
s.part('control_valve_cap', union(cyl(56, 16, (0, 0, 7780.5), c=2), M.extrude(hexagon(46), 26).translate((0, 0, 7796)), cyl(22, 12, (0, 0, 7822), c=2), cyl(39.4, 60, (0, 0, 7721))), 'steel')
s.part('control_valve_needle', union(cyl(18, 12, (0, 0, 7696), c=2), cyl(9, 7, (0, 0, 7690))), 'ground')
s.part('rail_valve_block', cut(union(bx((-46, -44, -70), (0, 44, 70), 4), cyl(62, 150, (-24, 0, -75), c=3)), [cyl(16, 180, (-24, 0, -90)), cyl(7, 50, (-17.5, -50, -27), 'y')]+[cyl(10, 60, (-50, a*33, b*55), 'x', n=10) for a in PM for b in PM]), 'steel')
s.part('rail_valve_spool', union(*[cyl(15.4, 34, (-24, 0, z), c=1) for z in (-70, -17, 36)], cyl(9, 138, (-24, 0, -69))), 'ground')
s.part('rail_valve_coil', cut(union(cyl(58, 54, (0, 0, 0), c=3), cyl(44, 10, (0, 0, 53.9), c=1), M.extrude(hexagon(30), 14).translate((0, 0, 63))), [tube(70, 53, 3, (0, 0, z)) for z in (10, 17, 24, 31, 38)]), 'black_bolt')
s.part('rail_valve_plug', union(box(34, 28, 24, (-46.5, 0, 28), 3), cyl(17, 22, (-46.5, 0, 38), c=1)), 'plastic_black')
s.part('icu_strap', cut(union(cyl(230, 60, (0, -30, 0), 'y', c=4) ^ bx((-200, -31, 1), (200, 31, 200)), bx((-142, -30, 1), (142, 30, 30), 3)), [cyl(171, 80, (0, -40, 0), 'y')]+[cyl(35, 80, (a*112, 0, -20)) for a in PM]), 'forged')
s.part('icu_strap_stud', union(cyl(31, 326, (0, 0, -300)), thread(33, 48).translate((0, 0, 24)), thread(33, 60).translate((0, 0, -359))), 'steel')
HPB = 84                                                                             # end block of a high-pressure pipe, square, four bolts
s.part('hp_end_block', cut(union(box(HPB, HPB, 40, (0, 0, 20), 4), cyl(62, 26, (0, 0, 39.9), c=2)), [cyl(52.4, 80, (0, 0, 8))]+[cyl(24, 20, (0, 0, -5), n=14)]+[cyl(15, 60, (a*30, b*30, -5), n=10) for a in PM for b in PM]), 'steel')
s.part('return_header', cut(union(cyl(32, 400, (0, -200, 0), 'y', c=3), *[cyl(20, 12, (0, y-62, 12), c=1) for y in QY], *[box(18, 34, 40, (9, y, 0), 2) for y in (-150, 85)]), [cyl(20, 396, (0, -208, 0), 'y')]+[cyl(7, 25, (0, y-62, 5), n=10) for y in QY]), 'steel')
s.part('return_tube', sweep([(0, 0, 0), (0, 0, 193.5), (0, 17.9, 193.5)], 10, 17, 7, n=10), 'steel'); s.part('tube_nut', M.extrude(hexagon(17), 20) ^ lathe([(0, 0), (9.3, 0), (9.8, 1), (9.8, 18), (8, 20), (0, 20)], 18)-cyl(9, 40, (0, 0, -5)), 'steel')
s.part('drain_hose', sweep([(0, 0, 0), (0, -40, -4), (0, -84, 4)], 24, 40, 16, n=16), 'hose'); s.part('port_plug_m20', capscrew(20), 'black_bolt'); s.part('port_plug_m12', plugscrew(14), 'steel')
s.part('vent_valve', union(cyl(56, 12, c=2), M.extrude(hexagon(38), 34).translate((0, 0, 11)), cyl(26, 34, (0, 0, 44), c=2), cyl(12, 40, (0, 0, 77)), cyl(10, 90, (-45, 0, 110), 'x', c=2), cyl(16, 34, (15, 0, 28), 'x', c=1))-cyl(8, 21, (0, 0, -1))-cyl(10, 60, (0, 0, 28), 'x'), 'stainless', 'needle valve, drawn shut: 3 of the seat between the way in and the way out')
def icu(i):
    s.put('injection_control_body'); s.put('return_header', at=(-1990, 0, 7395)); s.put('drain_hose', at=(-1990, -205, 7395))
    for y in QY: s.put('return_tube', at=(-1990, y-62, 7419.5)); s.put('tube_nut', at=(-1990, y-62, 7419))
    for q in PM:
        for x, z in ((-1762, 7500), (-1762, 7700)): s.put('port_plug_m20', at=(x, q*205.3, z), to=(0, q, 0))
        s.put('lifting_eye', at=(-1935, q*188, 7780.3), rot=(0, 0, 90))
        for z in (7374, 7540): s.put('port_plug_m12', at=(-1960.3, q*192, z), to=OUTW)
    for k, y in enumerate(QY):
        for n in ('quantity_sleeve', 'quantity_piston', 'quantity_cap', 'quantity_sensor'): s.put(n, at=(QX, y, 0))
        B(12, 20, [(QX+a, y+b, 7323) for a, b in circle(6, 44, 30)], DN); s.put('control_valve_cap', at=(-1892, y, 0)); s.put('control_valve_needle', at=(-1892, y, 0))
        with s.frame(at=(-1972.5, y, 7640)):
            s.put('rail_valve_block'); s.put('rail_valve_spool'); B(10, 60, [(-46, a*33, b*55) for a in PM for b in PM], OUTW, 'black_bolt', 'cap')
            for q in PM: T = mat((-24, 0, q*75.5), (0 if q > 0 else 180, 0, 0)); s.put('rail_valve_coil', T=T); s.put('rail_valve_plug', T=T)
    w, n = s.kind('washer_m33', lambda: washer(33), 'zinc_bolt'), s.kind('nut_m33', lambda: nut(33), 'black_bolt')
    for y in (-75, 75):
        s.put('icu_strap', at=(-1610, y, 7880))
        for a in PM: p = (-1610+a*112, y, 7910.5); s.put('icu_strap_stud', at=p); s.put(w, at=p); s.put(n, at=(p[0], y, p[2]+5.4)); s.put(w, at=(p[0], y, 7589), rot=(180, 0, 0)); s.put(n, at=(p[0], y, 7583.6), rot=(180, 0, 0))
    for h in HY: s.put('hp_end_block', at=(-1765, h, 7791.5)); B(14, 34, [(-1765+a*30, h+b*30, 7831.5) for a in PM for b in PM], UP, 'black_bolt', 'cap')
    s.label((-1961, -170, 7440), OUTW, 50, 80)

# ================================================================ exhaust-valve control unit on its pedestal; from it the big white hydraulic arch
AX, AY, A0 = SR[0], 60, -1842                                                                    # where the arch leaves
DV, SV_, ZV0, ZV1, ZF = 160, 150, 7998, 8318, 8079                                    # control unit: bore, stroke, foot, joint of its cover (= the lower flange of the arch), floor of the bore. Computed with dense/know/valve_oil.py: as wide as the piston on the valve (160, from its section), 147 of stroke for 140 of lift, the rest is the oil giving way. The block is modelled round X -1842 and carried over the servo rail
ZH = ZF+82+SV_                                                                        # underside of the cover's spigot: there the piston stops
def vcu_parts():
    slide = [cyl(44.4, 300, (-1890, -90, 8036), 'y'), cyl(32, 60, (-1884, AY, 8036))]                                                       # bore of the control slide; its way up to the piston
    feed = [cyl(40, 62, (A0, 95, 7990)), cyl(32, 60, (A0, 95, 8036), OUTW), cyl(44, 118, (-1800, -63, 8036), YP), cyl(32, 100, (-1800, 25, 8036), OUTW)]          # servo oil in from the rail below, back out to -Y
    s.part('valve_control_body', cut(union(bx((-1949, -62, ZV0), (-1738, 182, 8079), 5), cyl(226, ZV1-8070, (A0, AY, 8070), n=64), lathe([(106, 8262), (127, 8278), (127, ZV1), (106, ZV1)], 64).translate((A0, AY, 0))), [cyl(DV+.4, 400, (A0, AY, ZF), n=64)]+slide+feed+[cyl(14, 70, (-1951, AY+q, 8036), 'x', n=12) for q in (-33, 33)]+[cyl(16, 60, (A0-70, AY, 8240), OUTW)]), 'cast_paint', 'forged block with the control slide below and the working cylinder above')
    s.part('valve_control_slide', union(cyl(26, 184, (0, -92, 0), 'y'), *[cyl(44, L, (0, y, 0), 'y', c=.6) for y, L in ((-92, 38), (-18.5, 37), (54, 38))]), 'ground', 'lets servo oil under the piston, or lets it out')
    s.part('valve_control_power_piston', cut(lathe([(0, 6), (60, 6), (64, 0), (79.8, 0), (79.8, 24), (76, 24), (76, 30.4), (79.8, 30.4), (79.8, 50), (76, 50), (76, 56.4), (79.8, 56.4), (79.8, 82), (66, 82), (60, 70), (0, 70)], 64), cyl(16, 30, (0, 0, 50))), 'ground', 'servo oil below, the oil of the arch above')
    s.part('valve_control_piston_ring', tube(160, 152.6, 6), 'bronze')
    s.part('valve_control_end_cap', cut(union(cyl(78, 20, c=2), cyl(44, 8, (0, 0, -7.6)), M.extrude(hexagon(24), 12).translate((0, 0, 19.9))), [cyl(9, 60, (a, b, -10), n=10) for a, b in circle(6, 31)]), 'steel')
    s.part('vcu_saddle', cut(union(bx((-1946, -62, 7862), (-1740, 182, ZV0-.5), 4), bx((-1975, -72, 7803), (-1709, -8, 7832), 3), bx((-1975, 173, 7803), (-1709, 237, 7832), 3), bx((-1935, -70, 7815), (-1752, 235, 7885), 4)), [cyl(171, 400, (A0, -100, 7800), 'y'), cyl(40, 200, (A0, 95, 7850))]+[cyl(32, 60, (A0+a*112, y, 7790), n=14) for a in PM for y in (-40, 205)]), 'cast_paint', 'sits on the servo-oil rail and passes its oil straight up into the control unit')
    s.part('vcu_feed_ring', tube(60, 41, 2.6, (0, 0, -1.3)), 'copper')
    s.part('arch_coupling', cut(union(cyl(254, 44, c=4, n=64), cyl(159.4, ZV1-ZH+1, (0, 0, ZH-ZV1), c=1, n=64), cyl(128, 32, (0, 0, 43.9), c=8), tube(140, 127, 9, (0, 0, 48), c=2)), [cyl(72.6, 100, (0, 0, 10)), cyl(52, 60, (0, 0, -30))]+[cyl(26, 60, (a, b, -5), n=12) for a, b in circle(8, 104, 22.5)]), 'steel', 'lower flange of the arch: at the same time the cover of the control unit\'s cylinder')
    s.part('arch_seal', tube(178, 161, .4), 'copper')
    s.part('servo_feed_flange', cut(union(box(94, 94, 24, (0, 0, 12.2), 3), cyl(70, 14, (0, 0, 24), c=3)), [cyl(44, 60, (0, 0, -5)), cyl(60.4, 60, (0, 0, 12))]+[cyl(17.5, 60, (a*34, b*34, -5), n=12) for a in PM for b in PM]), 'steel')
GX = -2680; GY = lambda k: 110+30*k                                                   # glands in the bottom of the control box for the cables that come up inside
vcu_parts()
PV = np.array(next((q['to'] for q in ports('valve') if q['name'] == 'hydraulic_oil'), PORT_DIR), float); PV = np.array(PORT_DIR)      # the way valve's port faces: level
TPV = aim(ACT_PORT, PV); TH = 90+math.degrees(math.asin(PV[2])); R_A = min(1300, (ACT_PORT[0]-AX-80*sin(TH))/(1-cos(TH)))      # one quarter bend, radius about 1300 on the RT-flex82C (LOOK.md, 3), less what the straight end in the coupling needs
ZA_ = ACT_PORT[2]-R_A*sin(TH)-(ACT_PORT[0]-AX-R_A*(1-cos(TH)))/sin(TH)*cos(TH)
s.part('arch_port_coupling', cut(union(cyl(176, 32, (0, 0, .3), c=3), cyl(97, 46, (0, 0, 32), c=2), lathe([(0, 77), (48, 77), (37, 88), (0, 88)], 32)), [cyl(72.6, 120, (0, 0, 6.8)), cyl(52, 30, (0, 0, -5))]+[cyl(21.5, 60, (67*cos(30+60*k), 67*sin(30+60*k), -5), n=14) for k in range(6)]), 'steel', 'on the six studs of the actuator, which `valve` brings with nuts and seal')
ZJ = 8745; HB = 52      # bore of the arch: 72 outside is read off photographs, 52 inside is computed with dense/know/valve_oil.py
s.part('hydraulic_arch_riser', sweep([(AX, AY, ZV1+10.4), (AX, AY, ZJ-7)], 72, 0, HB, n=36), 'paint_white')
ARCH = np.array([(AX, AY, z) for z in np.linspace(ZJ+7, ZA_, 14)[:-1]]+[(AX+R_A-R_A*cos(a), AY, ZA_+R_A*sin(a)) for a in np.linspace(0, TH, 69)]+[tuple(np.array(ACT_PORT)+PV*q) for q in (40, 7)])
_l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(ARCH, axis=0), axis=1))]; _u = np.clip((_l-250)/(_l[-1]-550), 0, 1); ARCH[:, 1] = AY+(ACT_PORT[1]-AY)*_u*_u*(3-2*_u)      # the drive's port lies in the middle of the valve, the control unit 60 beside it
ARCH_TURN = [1.4, -1.1, 1.8, -1.6, 1.0, 2.0, -1.3, 1.5, -1.9, 1.2, -1.0, 1.7, -1.5, 1.1]      # degrees each arch is turned about the line through its two seated ends (assumed; fitted pipes are never alike); the ends themselves stay square on their flanges
def ringtube(p, d, n=32):
    """round bar through dense points, one ring of n corners at each"""
    p = np.array(p, float); T = np.gradient(p, axis=0); T[0], T[-1] = p[1]-p[0], p[-1]-p[-2]; T /= np.linalg.norm(T, axis=1)[:, None]; e = np.cross((0, 1., 0), T[0]); V = []; sec = [(d/2*cos(360*k/n), d/2*sin(360*k/n)) for k in range(n)]
    for i, tt in enumerate(T): e = e-tt*(e@tt); e /= np.linalg.norm(e); g = np.cross(tt, e); V += [p[i]+x*e+y*g for x, y in sec]
    i = np.arange(n); j = (i+1) % n; F = [x for a in range(len(p)-1) for x in (np.c_[a*n+i, a*n+j, (a+1)*n+j], np.c_[a*n+i, (a+1)*n+j, (a+1)*n+i])]; cap = np.array([(0, k, k+1) for k in range(1, n-1)]); F += [cap[:, ::-1], cap+(len(p)-1)*n]
    return solid(np.array(V), np.concatenate(F))
def hollow(p):      # the pipe itself: 72 outside, HB inside, open at both ends
    a, b = p[0]-p[1], p[-1]-p[-2]; e = np.vstack([p[:1]+a/np.linalg.norm(a)*3, p[1:-1], p[-1:]+b/np.linalg.norm(b)*3]); return ringtube(p, 72)-ringtube(e, HB)
class Arch:
    """centre line of the arch of cylinder i, turned; at(s) gives the point and direction at the length s"""
    def __init__(q, i):
        a, b = np.array((AX, AY, ZV1+0.)), np.array(ACT_PORT, float); u = (b-a)/np.linalg.norm(b-a); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(ARCH, axis=0), axis=1))]; sm = lambda x: np.clip(x, 0, 1)**2*(3-2*np.clip(x, 0, 1)); w = np.radians(ARCH_TURN[i])*sm((l-60)/650)*sm((l[-1]-130-l)/420)
        r = ARCH-a; q.p = a+r*np.cos(w)[:, None]+np.cross(u, r)*np.sin(w)[:, None]+u*(r@u)[:, None]*(1-np.cos(w))[:, None]; q.l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q.p, axis=0), axis=1))]; q.arc = lambda ang: float(np.interp(ang, np.linspace(0, TH, 69), q.l[13:82]))
    def pt(q, x): return np.array([np.interp(x, q.l, q.p[:, k]) for k in range(3)])
    def T(q, x): d = q.pt(x+12)-q.pt(x-12); return aim(q.pt(x), d)
    def sub(q, a, b): return np.array([q.pt(a)]+[p for p, x in zip(q.p, q.l) if a+4 < x < b-4]+[q.pt(b)])
ARCHES = {i: Arch(i) for i in range(N)}; A_CROWN, A_TIE = 86, 56                       # degrees round the bend: the flanged coupling near the crown, the tie rods before it
s.part('arch_tie_clamp', cut(union(tube(94, 73.4, 50, (0, 0, -25), c=2), box(210, 46, 14, (0, 0, 0), 2)), [cyl(73.4, 60, (0, 0, -30))]+[cyl(17.5, 40, (q*82, 0, -20), n=12) for q in (-1, 1)]), 'forged'); s.part('arch_tie_turnbuckle', cut(union(M.extrude(hexagon(38), 120).translate((0, 0, -60)), M.extrude(hexagon(36), 14).translate((0, 0, -73.8)), M.extrude(hexagon(36), 14).translate((0, 0, 59.8))), cyl(25.3, 200, (0, 0, -100))), 'galv')
def arch(i):
    q = ARCHES[i]; c = q.arc(A_CROWN); e = q.arc(A_TIE); TC = q.T(c); L = q.l[-1]
    s.put(s.part(f'hydraulic_arch_{i+1}_lower', hollow(q.sub(0, c-3)), 'paint_white')); s.put(s.part(f'hydraulic_arch_{i+1}_upper', hollow(q.sub(c+3, L)), 'paint_white'))
    for sg, nm in ((-1, 'lower'), (1, 'upper')):
        f = lambda a, b: q.sub(*sorted((c+sg*a, c+sg*b))); hf = box(400, 400, 200, (0, 0, sg*100.3)).transform(TC[:3, :])
        s.put(s.part(f'arch_crown_coupling_{i+1}_{nm}', (union(ringtube(f(0, 90), 104), ringtube(f(0, 100), 90), cyl(172, 30, (0, 0, -15 if sg > 0 else -15), c=3).translate((0, 0, sg*15.3)).transform(TC[:3, :])) ^ hf)-ringtube(q.sub(c-130, c+130), 73.2)-union([cyl(17.5, 90, (69*cos(a), 69*sin(a), -45), n=12) for a in range(0, 360, 45)]).transform(TC[:3, :]), 'forged', 'flanged coupling near the crown of the arch, 200 long'))
    s.bolted(16, [TC@mat((69*cos(a), 69*sin(a), 30.4)) for a in range(0, 360, 45)], 82, 'black_bolt'); nt = s.kind('nut_m16_b', lambda: nut(16), 'black_bolt'); s.many(nt, [TC@mat((69*cos(a), 69*sin(a), -30.5), (180, 0, 0)) for a in range(0, 360, 45)])
    for k, (a, b) in enumerate(((ZJ-ZV1+62, e-32), (e+62, c-112), (c+112, L-92))):          # lagged in bright sheet (T p. 9): from joint to joint, open only at the tie clamp and over the way of its two screws
        lg = ringtube(q.sub(a, b), 140)-ringtube(q.sub(a-5, b+5), 73.4)
        if k < 2: s.put(s.part(f'arch_lagging_{i+1}_{k+1}', lg, 'cladding', 'mineral wool under silver sheet, comes off with its pipe'))
        else:      # in two halves, parted lengthwise: the 8 bolts of the crown coupling and the studs of the port are drawn past it
            for sd, nm in ((1, ''), (-1, '_b')): s.put(s.part(f'arch_lagging_{i+1}_{k+1}{nm}', lg ^ box(900, 200, 900, (0, sd*100.4, 0)).transform(q.T((a+b)/2)[:3, :]), 'cladding', 'half of the lagging, mineral wool under silver sheet, held by its bands; off before the screws at both ends'))
        n_ = max(1, int((b-a)//420)); s.many(s.kind('arch_lagging_band', lambda: cut(union(tube(144, 140.4, 18, (0, 0, -9), n=40), box(10, 20, 12, (75, 0, 0), 2)), cyl(140.4, 60, (0, 0, -30), n=40)), 'stainless'), [q.T(a+(b-a)*(j+.5)/n_) for j in range(n_)])
    T = q.T(e); s.put('arch_tie_clamp', T=T); bs = [m for m in PM if 0 <= i+m < N and (not ONE or i+m in RN)]
    s.bolted(16, [T@mat((m*82, 0, 19.3)) for m in bs], 42, 'black_bolt'); s.many(nt, [T@mat((m*82, 0, -7.2), (180, 0, 0)) for m in bs])
    if 1 in bs:
        T2 = ARCHES[i+1].T(ARCHES[i+1].arc(A_TIE)).copy(); T2[1, 3] += CYL[i+1]-CYL[i]; P, Q = [(M_@np.array([m*82, 0, 14, 1]))[:3] for M_, m in ((T, 1), (T2, -1))]; u = (Q-P)/np.linalg.norm(Q-P); n = np.linalg.norm(Q-P)
        eye = lambda p, M_, m: cut(union(cyl(46, 10, (0, 0, -5), c=1), hull(box(12, 40, 10, (m*14, 0, 0)), box(6, 25, 10, (m*46, 0, 0)))), cyl(17.5, 40, (0, 0, -20), n=12)).transform(np.c_[M_[:3, :3], p])
        s.put(s.part(f'arch_tie_rod_{i+1}', union(cyl(25, n-84, tuple(P+u*42), tuple(u), n=16), eye(P, T, 1), eye(Q, T2, -1)), 'galv', 'tie rod 25 between neighbouring arches')); s.put('arch_tie_turnbuckle', T=aim((P+Q)/2, u))
s.part('arch_joint_flange', cut(union(cyl(190, 32, (0, 0, .5), c=4), cyl(112, 40, (0, 0, 32), c=9), tube(122, 111, 8, (0, 0, 48), c=2)), [cyl(72.6, 100, (0, 0, 6)), cyl(52, 30, (0, 0, -5))]+[cyl(22, 60, (a, b, -5), n=12) for a, b in circle(8, 74, 22.5)]), 'steel')
s.part('arch_deck_collar', cut(union(cyl(410, 10, (0, 0, 1.8), c=2), tube(118, 74, 60, (0, 0, 1.8), c=3)), [cyl(74, 90, (0, 0, -5)), box(460, 1.5, 200)]+[cyl(13, 40, (a, b, -5), n=10) for a, b in circle(6, 157, 30)]), 'paint_green', 'lies on the deck plates round the hole of 351')
s.part('arch_deck_clip', cut(union(bx((128, -18, -39), (186, 18, -31), 1), bx((128, -18, -32), (141, 18, 1.4), 1)), [cyl(13, 40, (157, 0, -60), n=10)]), 'galv', 'grips under the edge bar of the hole in the deck and pulls the collar down')
def bolts8(at, to, d, L, r, n=8, m='black_bolt'): T = aim(at, to); s.bolted(d, [T@mat((a, b, 0)) for a, b in circle(n, r, 180/n)], L, m)
s.part('arch_riser_lagging', tube(140, 73.4, 88, (0, 0, 0), n=40), 'cladding')
def vcu(i):
    with s.frame(at=(AX-A0, 0, 0)):
        z0 = ZF+.2+147.4/140*1000*VLIFT[i]; s.put('valve_control_body'); s.put('vcu_saddle'); s.put('vcu_feed_ring', at=(A0, 95, 7886.4)); s.put('valve_control_slide', at=(-1890, AY, 8036)); s.put('valve_control_power_piston', at=(A0, AY, z0))
        for z in (24.2, 50.2): s.put('valve_control_piston_ring', at=(A0, AY, z0+z))
        B(16, 100, [(-1927, -42, 8079.3), (-1927, 162, 8079.3), (-1754.5, -29.5, 8079.3), (-1761, 162, 8079.3)], UP, 'black_bolt', 'cap')      # 18 deep in the saddle; heads clear of the cylinder, so that they come out upwards; the third stands clear of the ends of the screws of the return flange
        for y in (-40, 205): s.put('icu_strap', at=(A0, y, 7800), rot=(0, 180, 0)); s.bolted(30, [mat((A0+a*112, y, 7832.2)) for a in PM], 96, 'black_bolt'); s.many(s.kind('nut_m30_b', lambda: nut(30), 'black_bolt'), [mat((A0+a*112, y, 7769.6), (180, 0, 0)) for a in PM])
        for q, y in ((1, 182.3), (-1, -62.3)): s.put('valve_control_end_cap', at=(-1890, y, 8036), to=(0, q, 0)); B(8, 30, [(-1890+a, y+q*20, 8036+b) for a, b in circle(6, 31)], (0, q, 0), head='cap')
        with s.frame(at=(-1949.5, AY, 8036)):
            R90 = mat(rot=(90, 0, 0)); s.put('rail_valve_block', T=R90); s.put('rail_valve_spool', T=R90); B(10, 60, [(-46, a*55, b*33) for a in PM for b in PM], OUTW, 'black_bolt', 'cap')
            for q in PM: T = mat((-24, q*75.5, 0), (-90*q, 0, 0)); s.put('rail_valve_coil', T=T); s.put('rail_valve_plug', T=T)
        T = aim((-1800, -62, 8036), YM); s.put('servo_feed_flange', T=T); s.bolted(16, [T@mat((a*34, b*34, 24.4)) for a in PM for b in PM], 48, 'black_bolt', 'cap')
    e, t = sensor((AX-113.4, AY, 8240), OUTW, roll=90); cable([e, e+t*30, (-2050, 75, 8110), (-2350, 74, 7995), (-2490, 74, 7965), (-2620, 340, 7875), (GX, GY(11), 7850), (GX, GY(11), 7918)], 8, 250)
    for q, k in ((-1, 9), (1, 10)): y = AY+q*(75.5+60); cable([(-1838, y, 8036), (-1838, y+q*30, 8036), (-1900, y+q*42, 7975), (-2350, (-80 if q < 0 else 240), 7950), (-2500, (-80 if q < 0 else 246), 7920), (-2644 if q < 0 else -2632, 330, 7868), (GX, GY(k), 7850), (GX, GY(k), 7918)], 8, 250, R=42)
    # back out of the control unit and down into the common return; servo oil from the rail to the injection control unit, and back
    once('valve_control_return_pipe', lambda: sweep([(-1618, -74, 8036), (-1618, -170, 8036), (RR[0], -190, 8020), (RR[0], -190, RR[1]+70)], 60, 78, 50, n=24), 'steel')
    once('injection_servo_feed_pipe', lambda: sweep([(SR[0], 90, SR[1]-116), (SR[0], 90, 7340), (-2352.5, 90, 7340)], 60, 80, 44, n=24), 'steel'); once('injection_servo_return_pipe', lambda: sweep([(-2352.5, -90, 7340), (RR[0], -90, 7340), (RR[0], -90, RR[1]+70)], 60, 62, 44, n=24), 'steel')
    for p, to in (((SR[0], 90, SR[1]-104), DN), ((-2364.8, 90, 7340), INW), ((-2364.8, -90, 7340), INW)): T = aim(p, to); s.put('servo_feed_flange', T=T); s.bolted(16, [T@mat((a*34, b*34, 24.4)) for a in PM for b in PM], 48, 'black_bolt', 'cap')
    for y in (-190, -90): s.put(s.kind('return_branch_weld', lambda: union(*[sphere(9, (31*cos(a), 31*sin(a), math.sqrt(84**2-(31*cos(a))**2)-84+1)) for a in range(0, 360, 12)]), 'steel'), at=(RR[0], y, RR[1]+84))
    s.port('lubricator_servo_oil', (SR[0], 270, SR[1]-90), DN, 'block', 14, 'servo oil for the cylinder lubricator: boss 34 across under the servo-oil rail, bore 10')
    s.put('arch_seal', at=(AX, AY, ZV1)); s.put('arch_coupling', at=(AX, AY, ZV1+.4)); bolts8((AX, AY, ZV1+44.4), UP, 24, 80, 104)
    arch(i); s.put('arch_port_coupling', T=TPV); s.put('hydraulic_arch_riser'); s.put('arch_riser_lagging', at=(AX, AY, 8580))
    for q in PM: s.put('arch_joint_flange', at=(AX, AY, ZJ), to=(0, 0, q))
    s.kind('stud_m20_joint', lambda: union(stud(20, 40, 32.6).translate((0, 0, 32.5)), stud(20, 34, 32.6).rotate((180, 0, 0)).translate((0, 0, -32.5))), 'steel')      # one stud through both flanges, a nut at each end
    for a, b in circle(8, 74, 22.5):
        s.put('stud_m20_joint', at=(AX+a, AY+b, ZJ))
        for q in PM: T = aim((AX+a, AY+b, ZJ+q*32.5), (0, 0, q)); s.put(s.kind('washer_m20', lambda: washer(20), 'zinc_bolt'), T=T); s.put(s.kind('nut_m20_b', lambda: nut(20), 'black_bolt'), T=T@mat((0, 0, 3.2)))
    s.put('arch_deck_collar', at=(AX, AY, Z_DK)); B(12, 63, [(AX+a, AY+b, Z_DK+12) for a, b in circle(6, 157, 30)], UP)
    for w in range(30, 390, 60): s.put('arch_deck_clip', at=(AX, AY, Z_DK), rot=(0, 0, w)); s.put(s.kind('nut_m12', lambda: nut(12), 'zinc_bolt'), at=(AX+157*cos(w), AY+157*sin(w), Z_DK-39.2), rot=(180, 0, 0))

# ================================================================ high-pressure pipes and injectors
DIR = (167/690.5, 670/690.5)                                                        # injector axis from tip (r 375, Z 8706) to top (r 542, Z 9376), layout
def on_axis(k, L): a, r = INJECTOR[k]; r = r+DIR[0]*L; return (r*cos(a), r*sin(a), 9376+DIR[1]*L)
ORDER = [2, 1, 0]                                                                    # start y -160 -> injector at 270, 0 -> 150, +160 -> 30 degrees
def hp_line(j):
    y = HY[j]; k = ORDER[j]; y1 = (-274, -170, 290)[j]; a = [(-1765+SH[0], y, 7801+SH[2]), (-1765+SH[0], y, 8010), (-1300, y1, 8330), (-1300, y1, 8700)]      # inside the box over both rails, up through its lid
    if j == 0: a += [(-1010, -400, 9660), on_axis(k, 290)]
    if j == 1: a += [(-1010, 110, 9660), on_axis(k, 290)]
    if j == 2: a += [(-1010, 440, 9660), (-450, 690, 9740), (290, 710, 9740), (505, 520, 9610), on_axis(k, 110)]
    return a+[on_axis(k, 10)]
def curve(pts, rs):
    """centre line with its own bend radius at every corner"""
    P = [np.array(p, float) for p in pts]; o = [P[0]]
    for i in range(1, len(P)-1):
        a, b, c = o[-1], P[i], P[i+1]; m = (b+c)/2 if i < len(P)-2 else c; o += list(bend([a, b, m], rs[i-1]))[1:-1]
    return np.array(o+[P[-1]])
def along(p, q):
    D = np.diff(p, axis=0); ln = np.linalg.norm(D, axis=1); L = np.r_[0, np.cumsum(ln)]; q = q if q >= 0 else L[-1]+q; i = min(len(D)-1, max(0, int(np.searchsorted(L, q)-1))); return p[i]+D[i]/ln[i]*(q-L[i]), D[i]/ln[i]
HPD = 52                                                                              # over the sleeve; LOOK.md: about 50 to 70
s.part('hp_collar', cut(union(cyl(70, 46, (0, 0, -23), c=4), cyl(26, 48, (0, 0, 0), 'x', c=2)), cyl(HPD+.4, 60, (0, 0, -30))), 'steel')
s.part('leak_union', M.extrude(hexagon(20), 22)-cyl(10, 30, (0, 0, -2), n=12), 'brass')
HP = [curve(hp_line(j), r) for j, r in enumerate(([130, 170, 300, 260, 150], [130, 170, 300, 240, 150], [130, 170, 300, 300, 260, 240, 130, 80]))]
for j in range(3): s.part(f'hp_pipe_{j+1}', sweep(HP[j], HPD, 0, 28, n=20), 'stainless')
ZB_ = 0
def on_x(p, x):  # point and direction where a line crosses X
    i = int(np.argmax(p[:, 0] > x)); t = (x-p[i-1, 0])/(p[i, 0]-p[i-1, 0]); d = p[i]-p[i-1]; return p[i-1]+t*d, d/np.linalg.norm(d)
ZB_ = min(on_x(HP[j], -1450.)[0][2] for j in range(3))-54                             # under the three pipes: a bar on two bands round the servo-oil rail
s.part('hp_cross_bar', cut(bx((-1482, -365, ZB_), (-1418, 365, ZB_+8), 1), [cyl(14, 40, (-1450, y, ZB_-10), n=10) for y in (-331, 334)]), 'paint_green')
_hb = cut(union(tube(200, 171, 40, (0, -20, 0), 'y', c=2), bx((92, -20, -6), (242, 20, 6), 1), bx((230, -20, -6), (242, 20, ZB_-SR[1]-.3), 1), bx((190, -20, ZB_-SR[1]-9), (242, 20, ZB_-SR[1]-.3), 1), box(28, 40, 34, (-108, 0, -7.5), 2), bx((92, -20, -24), (126, 20, -6.5), 2)), [cyl(170.9, 60, (0, -30, 0), 'y', n=64), box(500, 60, 3, (0, 0, -7.5)), cyl(13, 90, (-112, 0, -50), n=12), cyl(13, 90, (112, 0, -50), n=12), cyl(14, 40, (210, 0, ZB_-SR[1]-20), n=10)])
s.part('hp_stay_band', _hb ^ bx((-400, -40, -7.5), (400, 40, 900)), 'paint_green', 'upper half of the clamp on the rail, with the arm for the bar'); s.part('hp_stay_band_half', _hb ^ bx((-400, -40, -300), (400, 40, -7.5)), 'paint_green', 'lower half of the clamp')
def on_z(p, z): i = int(np.argmax(p[:, 2] > z)); return p[i-1, 0]+(z-p[i-1, 2])/(p[i, 2]-p[i-1, 2])*(p[i, 0]-p[i-1, 0])
def hp(i):
    for j in range(3):
        k = ORDER[j]; s.put(f'hp_pipe_{j+1}'); d = np.array(on_axis(k, 1))-np.array(on_axis(k, 0)); T = aim(on_axis(k, 0), d); s.put('hp_end_block', T=T); s.bolted(14, [T@mat((a*30, b*30, 40)) for a in PM for b in PM], 34, 'black_bolt', 'cap')
        pj, tj = along(HP[j], 215); s.put(s.kind('hp_joint_nut', lambda: union(M.extrude(hexagon(70), 44).translate((0, 0, -22)) ^ cyl(78, 44, (0, 0, -22), c=3), cyl(66, 70, (0, 0, -35), c=3))-cyl(HPD+.4, 80, (0, 0, -40)), 'steel'), at=pj, to=tj)
        for q in (95, -175 if j < 2 else -130):
            p, t = along(HP[j], q); T = aim(p, t); T = T@mat(rot=(0, 0, -90)) if q == 95 else T; s.put('hp_collar', T=T); s.put('leak_union', T=T@mat((48, 0, 0), (0, 90, 0)))
        p, t = on_x(HP[j], -1450.); saddleclamp(p, t, (0, 0, -1), HPD, 44)
    s.put('hp_cross_bar'); [(s.put('hp_stay_band', at=(SR[0], y, SR[1])), s.put('hp_stay_band_half', at=(SR[0], y, SR[1]))) for y in (-331, 334)]; _hs = [(SR[0]+x, y, SR[1]) for x in (-112, 112) for y in (-331, 334)]; B(12, 50, [(x, y, z+(9.8 if x < SR[0] else 6.3)) for x, y, z in _hs], UP); s.many(s.kind('nut_m12', lambda: nut(12), 'zinc_bolt'), [mat((x, y, z-24.3), (180, 0, 0)) for x, y, z in _hs]); B(12, 29, [(-1450, y, ZB_+8) for y in (-331, 334)], UP); s.many('nut_m12', [mat((-1450, y, ZB_-9.3), (180, 0, 0)) for y in (-331, 334)])
hull2 = lambda L: CS.batch_hull([circ(x, y, d) for x, y, d in L])
for nm, body, mt in (('nozzle_tip', lambda: cut(union(lathe([(0, -14), (9, -12), (14, -4), (15, 6), (15, 34), (0, 34)]), cyl(48, 40, (0, 0, 20), c=3)), [drill((0, 0, 0), (40*cos(t), 40*sin(t), -14), 2.4) for t in range(-60, 61, 30)]+[lathe([(0, -3), (1.5, -3), (1.5, 3), (3.7, 6), (3.7, 67), (0, 67)], 16), drill((-19.5, 0, 61), (-3.5, 0, 29), 4), lathe([(0, 34), (3.7, 34), (8.004, 42), (8.004, 62), (0, 62)], 16)]), 'hot_steel'),            # inside ours: fuel from the top down the side bore to the room under the needle's shoulder; leak oil from the spring room up the middle bore, out at the banjo. Outside sizes agreed with `cover`: bores 37, 49.5, 72, 79, bush face 467.8 from the tip
    ('nozzle_nut', lambda: cut(union(cyl(70, 96, (0, 0, 44.5), c=3), M.extrude(hexagon(61), 18).translate((0, 0, 140))), cyl(49, 130, (0, 0, 40))), 'steel'), ('needle', lambda: union(lathe([(0, 3.6), (1.88, 3.6), (2.8, 4.85), (2.8, 44), (0, 44)], 16), cyl(16, 85, (0, 0, 43), c=1.5, n=16)), 'ground'),
    ('holder', lambda: cut(union(cyl(48.4, 100.9, (0, 0, 60.1)), cyl(68, 482, (0, 0, 159), c=2), cyl(78, 26, (0, 0, 400), c=2), cyl(90, 42, (0, 0, 468.2), c=3), box(HPB, HPB, 46, (0, 0, 662.5), 4)), [cyl(30, 230, (0, 0, 155)), cyl(12, 500, (0, 0, 120), n=12), cyl(12, 100, (0, 0, 648), n=12), cyl(17, 95, (0, 0, 60), n=12), cyl(5, 596, (-19.5, 0, 58), n=8), drill((0, 0, 654), (-22, 0, 654), 5), drill((0, 0, 602), (40, 0, 602), 5), tube(84, 70, 7, (0, 0, 409))]+[cyl(12, 50, (a*30, b*30, 645), n=10) for a in PM for b in PM]), 'steel'),
    ('spring', lambda: spring(22, 5, 120, 9).translate((0, 0, 177.05)), 'steel'), ('spindle', lambda: union(cyl(10, 100, (0, 0, 129), n=12), cyl(28, 8, (0, 0, 169), c=1)), 'ground'), ('o_ring', lambda: tube(78.8, 70.5, 5.5, (0, 0, 409.8), c=1.5), 'rubber'),
    ('clamp', lambda: cut(plate(hull2([(0, 0, 122), (0, 84, 62), (0, -84, 62)]), 42, 3).translate((0, 0, 511)), [cyl(71, 60, (0, 0, 500))]+[cyl(27, 60, (0, y, 500)) for y in (84, -84)]), 'hot_steel'),
    ('disc_springs', lambda: union(*[lathe([(13, z), (23, z+2.9), (23, z+6), (13, z+3.1)], 20) for z in np.arange(553.4, 574, 2.9)]), 'steel'), ('leak_banjo', lambda: cut(union(tube(96, 68.4, 24, (0, 0, 590), c=2), cyl(20, 40, (46, 0, 602), 'x', c=1)), cyl(8, 66, (30, 0, 602), 'x', n=10)), 'brass')): s.part('injector_'+nm, body(), mt)
def inj_T(k):
    a, r = INJECTOR[k]; T = aim((375*cos(a), 375*sin(a), 8706), (DIR[0]*cos(a), DIR[0]*sin(a), DIR[1])); x = np.array([cos(a), sin(a), 0]); z = T[:3, 2]; x = x-z*(x@z); x /= np.linalg.norm(x); T[:3, 0] = x; T[:3, 1] = np.cross(z, x); return T      # local X towards the outside of the cover
def injectors(i):
    for k in range(3):
        T = inj_T(k)
        for nm in ('nozzle_tip', 'nozzle_nut', 'needle', 'holder', 'spring', 'spindle', 'o_ring', 'clamp', 'leak_banjo'): s.put('injector_'+nm, T=T)
        for y in (84, -84): s.put('injector_disc_springs', T=T@mat((0, y, 0))); s.put(s.kind('injector_stud', lambda: stud(24, 170, 90), 'steel'), T=T@mat((0, y, 450))); s.put(s.kind('nut_m24_i', lambda: nut(24), 'black_bolt'), T=T@mat((0, y, 580)))

# ================================================================ control box in the front of the rail box, above the louvres; leak tank
s.part('control_box', cut(bx((-2744, 84, 7950), (-2652, 606, 8226), 4), bx((-2790, 92, 7958), (-2660, 598, 8218))), 'paint_grey')
s.part('cable_gland', union(M.extrude(hexagon(24), 9), cyl(19, 14, (0, 0, 9)), lathe([(0, 23), (9, 23), (6, 32), (0, 32)])), 'brass')
s.part('box_circuit_board', union(bx((-2700, 110, 7985), (-2696, 580, 8210)), *[bx((-2708, 130+k*62, 8000+m*75), (-2697, 175+k*62, 8050+m*75), 1) for k in range(7) for m in range(3)], *[cyl(12, 36.8, (-2697, y, z), 'x') for y in (118, 572) for z in (7994, 8196)]), 'plastic_black', 'injection and valve control of this cylinder')
s.part('box_earth_lug', union(cyl(14, 10, (0, 0, 0)), M.extrude(hexagon(13), 7).translate((0, 0, 10))), 'brass')
def modbox(i):
    s.put('control_box'); s.put('box_circuit_board')
    for k in range(14): s.put('cable_gland', at=(GX, GY(k), 7949.5), rot=(180, 0, 0))
    for k in range(6): s.put('cable_gland', at=(-2722+34*(k//3), 526+30*(k%3), 7949.5), rot=(180, 0, 0)); s.port(f'control_box_cable_{k+1}', (-2722+34*(k//3), 526+30*(k%3), 7917.5), DN, 'wiring', 14, 'gland in the bottom of the control box; the cable comes up behind the louvred doors from the tray under the platform')
    s.put('box_earth_lug', at=(-2690, 606.3, 8196), to=YP)
    for k in range(2):
        z = 8150-60*k; s.put('cable_gland', at=(-2675, 606.5, z), to=YP); s.put('cable_gland', at=(-2675, 83.5, z), to=YM)
        if i not in (6, 13): cable([(-2675, 638, z), (-2675, 690, z), (-2675, 810, z-30), (-2675, 1580, z-30), (-2675, 1690, z), (-2675, 1732, z)], 12, 240, 'rail_unit_bus_cable', 'cable_grey')
TK = (-600, 0, -80)                                                                   # the leak tank is modelled at X -1985, Z 7400
s.part('leak_tank', cut(union(cyl(150, 300, (-1985, -590, 7400), 'y', c=4), *[cyl(26, 26, (-1985, -320-34*k, 7466)) for k in range(4)], cyl(60, 30, (-1985, -540, 7460)), cyl(40, 40, (-1985, -440, 7290)), *[bx((-2020, y-5, 7082), (-1950, y+5, 7340), 1) for y in (-340, -535)], *[bx((-2030, y-24, 7081), (-1940, y+24, 7089), 1) for y in (-340, -535)]), [cyl(138, 288, (-1985, -584, 7400), 'y'), cyl(20, 70, (-1985, -440, 7285)), cyl(16, 20, (-2030, -304, 7399), 'y', n=16)]+[cyl(8, 60, (-1985, -320-34*k, 7445), n=10) for k in range(4)]), 'paint_green', 'on two feet on the floor of the box')
s.part('level_switch_head', union(cyl(64, 12, c=2), cyl(40, 22, (0, 0, 12)), cyl(74, 60, (0, 0, 34), c=6), cyl(20, 26, (30, 0, 62), 'x')), 'cast_paint'); s.part('level_float', union(sphere(34, (0, 0, -70)), cyl(6, 66, (0, 0, -66))), 'stainless')
def leaktank(i):
    with s.frame(at=TK): s.put('leak_tank'); s.put('level_switch_head', at=(-1985, -540, 7490.5)); s.put('level_float', at=(-1985, -540, 7490)); B(8, 14, [(-1985+a, -540+b, 7502) for a, b in circle(4, 26, 45)], UP, head='cap')
def icu_cables():
    """from the coils and the piston sensors straight up into the bottom of the control box"""
    for k, y in enumerate(QY):
        x = -1972.5-46.5+SH[0]; z = 7640+SH[2]; g = [GX, GY(2*k), 0]; h = [GX, GY(2*k+1), 0]
        cable([(x, y, z+137), (x, y, z+165), (x-12, y+14, z+195), (GX, g[1], 7850), (GX, g[1], 7918)], 8, 160, 'rail_valve_cable', R=37)
        cable([(x, y, z-137), (x, y, z-150), (x-8, y+22, z-188), (x-16, y+62, z-150), (x-20, y+66, z+60), (x-20, y+66, z+190), (GX, h[1], 7850), (GX, h[1], 7918)], 8, 160, 'rail_valve_cable', R=30)
        q = (QX+SH[0]-46, y, 7266+SH[2]); cable([q, (q[0]-30, y, q[2]-4), (q[0]-60, y+55, 7150), (-2640, 236-13*k, 7156+13*k), (-2676, 264-13*k, 7330+20*k), (-2676, 264-13*k, 7650), (GX, GY(8-k), 7850), (GX, GY(8-k), 7918)], 7, 200, 'quantity_sensor_cable')
def around(i):
    with s.frame(at=(0, CYL[i], 0), cyl=i+1):
        smallrails(i); vcu(i); hp(i); injectors(i); modbox(i); leaktank(i); icu_cables()
        with s.frame(at=SH): icu(i)
        for y, to in BOSS_F:
            c = np.array([FR[0], y, FR[1]])+104*np.array(to)
            if y == 300: s.put('vent_valve', at=c, to=to, roll=90)
            elif y == 460: e, t = sensor(c, to, roll=180); cable([e, e+t*37, (-2400, 460, 8000), (-2600, 465, 7900), (GX, GY(12), 7850), (GX, GY(12), 7918)], 9, 160, R=55)
            else: s.put('rail_plug', at=c, to=to)
        for y, to in BOSS_S:
            c = np.array([SR[0], y, SR[1]])+104*np.array(to)
            if y == -460: e, t = sensor(c, to, roll=180); cable([e, e+t*30, (-1800, -420, 7990), (-2470, -330, 7935), (-2600, -100, 7858), (-2598, 330, 7838), (-2602, 450, 7834), (GX, GY(13), 7850), (GX, GY(13), 7918)], 8, 250, R=50)
            elif y != 90: s.put('rail_plug', at=c, to=to)
for i in RN: around(i)
def mount(at, to, od, f, L=None, material='steel'):
    """flange of a pipe on a block: flange, gasket, bolts from the pipe's side into the block; `to`: from the pipe into the block"""
    k = f"{od:g}_{f['od']}"; T = aim(at, to); s.put(s.kind(f'flange_{k}', lambda: flange(f['od'], od, f['t'], f['pcd'], f['n'], f['d']), material), T=T@mat((0, 0, -1.5))); s.put(s.kind(f'gasket_{k}', lambda: tube(f['pcd']-1.9*f['d'], od, 3, (0, 0, -1.5)), 'gasket'), T=T)
    s.bolted(f['d'], [T@mat((0, 0, -f['t']-1.6), (180, 0, 0))@q for q in ring(f['n'], f['pcd']/2, a0=180/f['n'])], L or f['t']+round(1.5*f['d']), 'black_bolt')
def run(name, pts, od, id, material, r, fa=None, fb=None, n=None):
    """a pipe of mine; fa, fb: flange with which it is bolted to the block at its start and end"""
    P = [np.array(p, float) for p in pts]; u, v = P[1]-P[0], P[-1]-P[-2]; s.put(s.part(name, sweep([tuple(p) for p in P], od, r, id, n=n or 28), material))
    if fa: mount(P[0], -u, od, fa, material=material)
    if fb: mount(P[-1], v, od, fb, material=material)
# common return of servo oil and control oil: one pipe low between the rails in each half, joined over the gear bay, from there straight down into the gear casing of the supply unit
F168, F219, YB, CZ_HOOD = fl(168), fl(219), 11375, GEARS['supply'][1]+760
for h, (ya, yb, js) in enumerate(((-760, 10830, 6), (23530, 11900, 6))):
    q = 1 if yb > ya else -1; X_, Z_ = RR
    _P = bend([(X_, ya, Z_), (X_, yb, Z_), (-2400, yb, Z_), (-2400, yb, 6390), (-2400, YB-q*240, 6390)], 190); _L = np.linalg.norm(np.diff(_P, axis=0), axis=1).sum()
    s.pipe(f'common_return_{h+1}', [(X_, ya, Z_), (X_, yb, Z_), (-2400, yb, Z_), (-2400, yb, 6390), (-2400, YB-q*240, 6390)], 168, 'paint_green', r=190, joints=[abs(y-ya)/_L for y in ((1910, 5270, 8630) if h == 0 else (21300, 17940, 14580))], ends=False); s.joint((-2400, YB-q*240, 6390), (0, q, 0), 168)
    k = len(s.I); s.joint((X_, ya, Z_), (0, -q, 0), 168); s.kind('return_blank', lambda: cut(cyl(F168['od'], F168['t'], (0, 0, -F168['t']), c=1), [cyl(F168['d']*1.12, 60, (a, b, -40), n=12) for a, b in circle(F168['n'], F168['pcd']/2, 180/F168['n'])]), 'steel'); s.I[k+2] = ('return_blank', *s.I[k+2][1:])
s.part('return_tee', cut(union(cyl(168, 477, (0, -238.5, 0), 'y'), cyl(219, 420, (0, 0, 0), DN)), [cyl(152, 700, (0, -350, 0), 'y'), cyl(203, 430, (0, 0, 0), DN)]), 'paint_green'); s.put('return_tee', at=(-2400, YB, 6390)); s.joint((-2400, YB, 5968.5), DN, 219); run('return_down_pipe', [(-2400, YB, 5967), (-2400, YB, CZ_HOOD+1.5)], 219, 203, 'paint_green', 0, None, F219)

# ================================================================ SUPPLY UNIT over the maker's cylinder 8: eight fuel pumps in a Vee over their camshaft, wheel in the gear bay, six servo-oil pumps in a circle on the other side
CX, CZ = GEARS['supply'][:2]; LEAN = SUPPLY['lean']; PUY = SUPPLY['pump_y']; BASE, FOOT = 900, 670      # foot of a pump and top of the deck pad, from the shaft along the pump's axis; top of the pump at 1518 as scaled
TX_, TZ_ = 0., 1.
def bank(L):
    """turn to one bank of the Vee: L degrees from upright, + towards the engine"""
    global TX_, TZ_; TX_, TZ_ = sin(L), cos(L)
def pa(q, o=0): return (CX+TX_*q+TZ_*o, CZ+TZ_*q-TX_*o)                              # point on a pump axis, q from the camshaft, o square to it towards the engine
Y0, Y1, YJ = 9275, 11035, 10950                                                       # pump casing; its end stands as a spigot in the end wall of the gear casing, the joint is at YJ
CASE = [(-2496, 3052), (-2496, 3195), (-3045, 4141), (-2553, 4425), (-2321, 4425), (-1870, 4261), (-1870, 3052)]         # flat plates, traced on the end view: two shoulders square to the pumps, 661 from the shaft
def slope(P, Q, y=0.):
    """frame on a flat face that rises from P to Q in the XZ plane: origin half way, local -X out of the casing, local Z up the slope"""
    P, Q = np.array(P, float), np.array(Q, float); u = (Q-P)/np.linalg.norm(Q-P); T = np.eye(4); T[:3, 0], T[:3, 2], T[:3, 3] = (u[1], 0, -u[0]), (u[0], 0, u[1]), ((P[0]+Q[0])/2, y, (P[1]+Q[1])/2); return T
CF = slope(CASE[1], CASE[2]); cz_ = lambda z: (z-CF[2, 3])/CF[2, 2]                        # outer face of the pump casing; place on it for a height
WALLS = (9815, 10215, 10615)
YA = [y-Y0 for y in PUY]; HL = Y1-Y0; R1, R0 = 750, 726                               # drum round the wheel, outside and inside
def casing():
    o = poly(CASE); a = xz(o, 0, HL); inn = xz(o.offset(-28, m3.JoinType.Miter, 2., 0), 30, HL-30); C_ = lambda q: q.transform(CF[:3, :])
    add = [xz(o.offset(45, m3.JoinType.Round, 2., 24) ^ poly([(-3300, 3037), (-1645, 3037), (-1645, 4440), (-3300, 4440)]), YJ-22-Y0, YJ-Y0)]+[bx((-2572, w-Y0-45, 4390), (-2388, w-Y0+45, 4430), 3) for w in WALLS]+[cyl(56, 60, (x, y-Y0, 3053), c=3) for x in (-2360, -2170) for y in SOLE]
    pad = []; H = []
    for L in LEAN:
        bank(L); T = lambda q, y: aim((pa(q)[0], y, pa(q)[1]), (TX_, 0, TZ_))
        pad += [cyl(276, 40, c=3).transform(T(FOOT-40, y)[:3, :]) for y in YA]; H += [cyl(191, 190, (0, 0, -120)).transform(T(FOOT, y)[:3, :]) for y in YA]
    a = union([a]+add+pad)-inn
    a = union([a]+[xz(o.offset(-20, m3.JoinType.Miter, 2., 0), w-Y0-14, w-Y0+14)-cyl(170, 60, (CX, w-Y0-30, CZ), 'y') for w in WALLS])
    H += [cyl(200, 90, (CX, y, CZ), 'y') for y in (-30, HL-60)]+[C_(box(90, b-a_, 600, (0, (a_+b)/2-Y0, cz_(3556)), 6)) for a_, b in ((9345, 9780), (9850, 10180), (10250, 10580), (10650, 10880))]+[C_(cyl(72, 90, (45, y, cz_(3984)), OUTW)) for y in YA]+[cyl(40, 60, (-2250, 9700-Y0, 3040))]
    return cut(a, H)
SOLE = (9450, 9550, 10603, 10703)                                                     # the casing stands on two short feet
s.part('pump_casing', casing(), 'cast_paint', 'carries camshaft and pumps')
s.part('drain_plug', plugscrew(48), 'steel'); s.part('casing_plug', plugscrew(72), 'steel', 'round plugs in a row under the pumps, one to each pair')
s.part('casing_front_plate', cut(bx((-14, 9290-Y0, -402), (-.4, 10912-Y0, 402), 2), [box(60, 150, 260, (0, y, 60), 10) for y in YA]), 'paint_green', 'long plate over the outer side of the pump casing')
s.part('inspection_cover', cut(union(box(14, 210, 330, (0, 0, 0), 3), box(6, 120, 220, (-9, 0, 0), 2)), []), 'paint_green'); s.part('cover_handle', sweep([(-1.2, -45, 0), (-36, -45, 0), (-36, 45, 0), (-1.2, 45, 0)], 12, 14), 'steel')
_IX, _IZ, _IR = GEARS['idler']; GZ, HW = 2809.6, 275                                  # top flange of `frame`'s gear case with its gasket; half width of the wheel's room
GCX0 = _IX-(_IR+25)-45; _x1 = -wall_x(2806.5)-75; GCB = [(x, q*262) for q in PM for x in np.linspace(GCX0-22, _x1, 7)]+[(GCX0-22, y) for y in (-150, 0, 150)]                    # bolt circle of `frame`
GCO = [(-2811.5, 2950), (-1645, 2950), (-1645, 4200), (-1830, 4510), (-3060, 4510), (-3285, 4385), (-3152, 4040), (-3272, 3789)]      # casing round the wheel: flat plates, traced on the end view; every plate clears the wheel
SGO = [(x if x < -1650 else -1624, z) for x, z in GCO]                                  # past the wheel, round the pinions
_o = [np.array(q) for q in GCO[::1]]; FLH = [(a+(b-a)*(k+.5)/n-30*np.array([(b-a)[1], -(b-a)[0]])/np.linalg.norm(b-a), math.degrees(math.atan2(-(b-a)[0], (b-a)[1]))) for a, b in zip(_o, _o[1:]+_o[:1]) for n in [max(1, round(np.linalg.norm(b-a)/300))] for k in range(n)]; HZ = 760     # bolts of the joint, in pockets of the servo side: place and direction outwards
_o = [np.array(q) for q in poly(CASE).offset(24, m3.JoinType.Miter, 2., 0).to_polygons()[0]]; FLP = [tuple(a+(b-a)*(k+.5)/n) for a, b in zip(_o, _o[1:]+_o[:1]) for n in [max(1, round(np.linalg.norm(b-a)/190))] if np.linalg.norm(b-a) > 90 for k in range(n)]; FLP = [q for q in FLP if min(math.hypot(q[0]-CX-661*sin(l), q[1]-CZ-661*cos(l)) for l in LEAN) > 172 and 3055 < q[1] < 4422]
GF = slope(GCO[0], GCO[-1]); gz_ = lambda z: (z-GF[2, 3])/GF[2, 2]                         # lower front face with the covers
def hood():
    """casing round the wheel: flat plates, open below and towards the engine where the intermediate wheel comes in through the duct"""
    w = HW; e = YJ-YB; o = poly(GCO); i_ = o.offset(-16, m3.JoinType.Miter, 4., 0)
    a = xz(o, e, w)-xz(i_, e+24, -w)-xz(i_, -w+24, w-24)
    add = [cyl(330, 60, (CX, q*w, CZ), (0, -q, 0)) for q in PM]+[cyl(F219['od'], 40, (CX, 0, CZ+HZ-40), c=3), bx((-2725, e+4, 4476), (-2130, -200, 4508), 2), bx((-2015, -340, 4477), (-1845, -210, 4507), 2)]
    add += [bx((GCX0-42, min(q*216, q*262), 2952), (-1650, max(q*216, q*262), 2982), 2) for q in PM]+[bx((GCX0-42, -262, 2952), (GCX0+12, 262, 2982), 2), bx((-1677, -262, 3598), (-1647, 262, 3668), 2)]
    a = union([a]+add)-xz(poly(CASE).offset(1, m3.JoinType.Miter, 2., 0), e-5, Y1-YB+5)
    H = [cyl(230.4, 90, (CX, y, CZ), 'y') for y in (-w-20, w-70)]+[cyl(203, 120, (CX, 0, CZ+HZ-60)), bx((GCX0+12, -216, 2938), (-1640, 216, 2988)), bx((-1690, -246, 2951), (-1600, 246, 3598))]
    H += [box(80, 296, 240, (0, 3, gz_(3356)), 8).transform(GF[:3, :])]
    return cut(a, H)
def duct():
    """stands on the top flange of the gear case and carries the casing: narrow under the wheel, wider beside it for the oil nozzles"""
    wx = lambda z: -wall_x(z)-36; W_ = 2950-.4; lo = lambda e: poly([(GCX0+e, GZ-(9 if e else 0)), (-1640, GZ-(9 if e else 0)), (-1640, W_+(9 if e else 0)), (GCX0+e, W_+(9 if e else 0))])
    hi = lambda x0, x1, z0, z1: poly([(x1, z0), (wx(z0)+(80 if z0 < GZ else 0), z0), (wx(z1)+(80 if z0 < GZ else 0), z1), (x0, z1), (x0, W_), (x1, W_)])
    a = union(xz(lo(0), -232, 232), xz(hi(-1644.6, -1660, GZ, 3610), -260, 260), bx((GCX0-46, -283, GZ), (wx(GZ+30)-3, 283, GZ+28), 2), bx((GCX0-42, -274, W_-20), (-1660, 274, W_), 1), bx((-1644.6, -260, 3598), (-1626, 260, 3666), 1))
    return cut(a, [xz(lo(14), -216, 216), xz(hi(-1650, -1646, GZ-9, 3596), -246, 246)]+[cyl(22, 60, (x, y, GZ-10), n=10) for x, y in GCB]+[cyl(14, 60, (x, y, 2908), n=10) for x, y in DUB]+[cyl(14, 60, (-1660, y, 3634), 'x', n=10) for y in DUT]+[bx((-1545, min(q*240, q*254), 2950), (-1470, max(q*240, q*254), 3050), 1) for q in PM])
DUB = [(x, q*254) for q in PM for x in np.linspace(GCX0-20, -1700, 6)]+[(GCX0-20, y) for y in (-125, 0, 125)]; DUT = (-210, -70, 70, 210)
s.part('wheel_duct', duct(), 'cast_paint', 'our own: joins the casing of the supply unit to the gear case of the frame; no sheet shows how the maker does it')
s.part('gear_casing', hood(), 'cast_paint', 'round the drive wheel, over the gear case of the frame')
def lid(b, h, n): return cut(union(box(12, b, h, (-6.4, 0, 0), 2), box(5, b-70, h-70, (-14, 0, 0), 2)), [])
s.part('gear_casing_window', lid(356, 300, 8), 'paint_green'); s.part('gear_casing_window_small', lid(192, 300, 6), 'paint_green'); s.part('gear_casing_round_cover', union(cyl(124, 12, (-.4, 0, 0), OUTW, c=2), cyl(70, 8, (-11, 0, 0), OUTW, c=2)), 'steel')
s.part('wheel_shaft_bush', cut(union(tube(230, 190.4, 60, (0, 0, 0), c=2), tube(290, 190.4, 12, (0, 0, -12.3), c=2)), [cyl(11, 40, (a, b, -20), n=10) for a, b in circle(8, 130)]), 'bronze')
s.part('camshaft_bearing', cut(union(tube(199.4, 120.4, 46, (0, 0, 0), c=3), tube(250, 120.4, 14, (0, 0, -14), c=2)), [cyl(13, 40, (a, b, -20), n=10) for a, b in circle(6, 112)]), 'bronze'); s.part('camshaft_mid_bearing', tube(169.4, 120.4, 40, (0, 0, -20), c=3), 'bronze')
CR0, RLR = 110, 75                                                                    # nose of the cam lobes, roller
s.part('pump_camshaft', union(cyl(120, YB-261.5-Y0-12, (0, 12, 0), 'y', c=3), cut(cyl(188, 26, (0, YB-261.7-26-Y0, 0), 'y', c=3), [cyl(17, 60, (a, 1763, b), 'y', n=10) for a, b in circle(6, 76)]), *[xz(CS.batch_hull([circ(70*cos(t+30*k), 70*sin(t+30*k), 2*CR0, 56) for t in (0, 120, 240)]), y-46, y+46, 3) for k, y in enumerate(YA)]), 'ground')          # three-lobed cams, one for two pumps
s.part('pump_roller', tube(2*RLR, 49.06, 60, (0, -30, 0), 'y', c=3), 'ground'); s.part('pump_roller_pin', cyl(49, 130, (0, -65, 0), 'y', c=2), 'ground')
LT = 620                                                                              # from the roller to the seat in the tappet
s.part('pump_tappet', cut(union(cyl(170, LT+40, (0, 0, -20), c=4), cyl(146, 60, (0, 0, LT+10), c=2)), [box(200, 66, 200, (0, 0, -10)), cyl(49.1, 200, (0, -100, 0), 'y'), cyl(136, 75, (0, 0, LT)), cyl(120, LT-150, (0, 0, 120)), box(10, 40, 420, (85, 0, 390))]), 'steel')
s.part('tappet_guide', cut(cyl(190.4, 340, c=3), [cyl(170.5, 350, (0, 0, -5)), box(40, 40, 80.4, (95, 0, 120))]+[drill((0, 0, z), (120*cos(a), 120*sin(a), z), 10) for a in (30, 150, 270) for z in (85, 255)]), 'bronze'); s.part('tappet_key', box(13, 39.6, 80, (88, 0, 120), 1) ^ cyl(190, 340), 'steel', 'in a window of the guide, held there by the foot round it; runs in the groove of the tappet, so that the roller stays along the cam'); s.part('spring_plate', tube(148, 100, 4, (0, 0, 167.8)), 'steel'); s.part('plunger_cup', union(cyl(134, 12, (0, 0, .3), c=2), cyl(70, 40, (0, 0, 11), c=3)), 'steel')
s.part('pump_foot', cut(cyl(270, BASE-FOOT-.4, c=4), [cyl(191, 300, (0, 0, -20))]+[cyl(25.5, 300, (a, b, -20), n=12) for a, b in circle(8, 112, 22.5)]), 'cast_paint', 'holds the guide of the tappet over the deck')
def cam_lift(k):
    """distance of the roller centre from the camshaft: roller on the lobe that stands under this pump"""
    L = [np.array([70*cos(t+30*k), 70*sin(t+30*k)]) for t in (0, 120, 240)]; u = np.array([TX_, TZ_]); lo, hi = 0., 400.
    def dist(p):
        d = [(L[(i+1) % 3]-L[i])[0]*(p-L[i])[1]-(L[(i+1) % 3]-L[i])[1]*(p-L[i])[0] for i in range(3)]
        if all(q >= 0 for q in d) or all(q <= 0 for q in d): return 0
        r = 1e9
        for i in range(3): e = L[(i+1) % 3]-L[i]; f = min(1, max(0, (p-L[i])@e/(e@e))); r = min(r, np.linalg.norm(p-L[i]-f*e))
        return r
    for _ in range(40):
        c_ = (lo+hi)/2; lo, hi = (c_, hi) if dist(c_*u) < CR0+RLR else (lo, c_)
    return lo+.3
# fuel pump, standing on its deck, local Z along the pump
s.part('fuel_pump_housing', cut(union(cyl(270, 34, c=4), cyl(176, 56, (0, 0, 31)), cyl(266, 490, (0, 0, 84), c=4), box(120, 90, 90, (100, 0, 330), 6), cyl(110, 24, (150, 0, 330), 'x', c=3), cyl(112, 20, (-120, 0, 247), OUTW, c=2)), [cyl(150, 215, (0, 0, -5)), cyl(120, 270, (0, 0, 205)), cyl(189, 120, (0, 0, 460.5)), cyl(50, 140, (60, 0, 330), 'x'), cyl(56, 100, (-50, 0, 247), OUTW), cyl(27, 300, (-72, -150, 187), 'y')]+[cyl(38, 60, (-72, q*98, 187), (0, q, 0)) for q in PM]+[cyl(27, 60, (a, b, -10), n=12) for a, b in circle(8, 112, 22.5)]+[cyl(15, 40, (150, a, 330+b), 'x', n=10) for a, b in circle(4, 42, 45)]), 'cast_paint', 'closed cylinder of one width, as drawn; the neck under it gives room for the nuts')
s.part('fuel_pump_barrel', cut(union(cyl(119.4, 248, (0, 0, 212), c=3), cyl(110, 40, (0, 0, 172), c=3)), [cyl(46, 320, (0, 0, 160)), cyl(16, 140, (-70, 0, 330), 'x', n=12)]), 'ground'); s.part('fuel_pump_plunger', union(cyl(45.94, 330, (0, 0, 60), c=2), cyl(80, 14, (0, 0, 46), c=2)), 'ground')
s.part('fuel_pump_spring', spring(118, 13, 190, 6.5), 'steel'); s.part('fuel_pump_control_sleeve', cut(gear(68, 40, 30, bore=112).translate((0, 0, 172)), []), 'bronze')
s.part('fuel_pump_rack', cut(union(cyl(26, 226, (-72, -113, 187), 'y', c=2), *[cyl(14, 248, (-72, -124, 187), 'y')]), [box(14, 5, 40, (-62, y, 187)) for y in range(-60, 61, 12)]), 'steel')
s.part('fuel_pump_top', cut(union(cyl(188, 113, (0, 0, 461), c=3), cyl(70, 46, (0, 0, 572), c=2)), [cyl(14, 190, (0, 0, 460), n=12)]), 'forged', 'body of the delivery valve, held in the housing by the lid')
s.part('fuel_pump_lid', cut(cyl(270, 43.7, (0, 0, 574.3), c=4), [cyl(71, 90, (0, 0, 560))]+[cyl(23, 60, (a, b, 560), n=12) for a, b in circle(16, 112)]+[cyl(33, 40, (a, b, 597), n=16) for a, b in circle(16, 112)]), 'steel', 'flat top 1518 from the shaft, as drawn')
s.part('fuel_pump_side_cover', union(cyl(110, 12, (-140.3, 0, 247), OUTW, c=2), cyl(40, 8, (-152, 0, 247), OUTW, c=1)), 'steel', 'small round flange over the spring')
s.part('delivery_union', unionnut(52, 54), 'steel')
PUMP_Y = []
def fuelpump(y, k):
    x, z = pa(BASE); T = aim((x, y, z), (TX_, 0, TZ_)); q = 1 if TX_ < 0 else -1; T[:3, 0], T[:3, 1] = np.array([TZ_, 0, -TX_])*q, np.array([0, q, 0])      # local X into the Vee
    if np.linalg.det(T[:3, :3]) < 0: raise ValueError
    t = cam_lift(k); PUMP_Y.append((y, TX_, T@mat((44, -22, 618.2))))
    for n in ('housing', 'barrel', 'control_sleeve', 'rack', 'top', 'lid', 'side_cover'): s.put('fuel_pump_'+n, T=T)
    s.put('pump_foot', T=T@mat((0, 0, FOOT-BASE+.2))); f0 = t+LT-BASE; s.put('fuel_pump_plunger', T=T@mat((0, 0, f0+6))); s.put('fuel_pump_spring', T=T@mat((0, 0, f0+12.4))@np.diag([1, 1, (165.4-f0-12.4)/190, 1.])); s.put('plunger_cup', T=T@mat((0, 0, f0))); s.put('spring_plate', T=T); s.put('tappet_guide', T=T@mat((0, 0, -340.6))); s.put('tappet_key', T=T@mat((0, 0, -340.6)))
    s.bolted(20, [T@mat((a, b, 597.3)) for a, b in circle(16, 112)], 60, 'black_bolt', 'cap'); s.bolted(10, [T@aim((-152.6, a, 247+b), OUTW) for a, b in circle(4, 42, 45)], 28, 'black_bolt')
    for r, n, nn, z0, a0 in ((112, 24, 8, 34, 22.5),):
        w, kd = s.kind(f'washer_m{n}', lambda: washer(n), 'zinc_bolt'), s.kind(f'nut_m{n}_b', lambda: nut(n), 'black_bolt'); st = s.kind(f'pump_stud_m{n}', lambda: stud(n, 44, 300 if n == 24 else 90), 'steel')
        for a, b in circle(nn, r, a0): q = T@mat((a, b, z0)); s.put(st, T=q); s.put(w, T=q); s.put(kd, T=q@mat((0, 0, .16*n)))
    s.put('delivery_union', T=T@mat((0, 0, 618)))
    R = aim((pa(t)[0], y, pa(t)[1]), (TX_, 0, TZ_)); R[:3, 0], R[:3, 1] = T[:3, 0], T[:3, 1]; s.put('pump_roller', T=R); s.put('pump_roller_pin', T=R); s.put('pump_tappet', T=R)
    return T
s.put('pump_casing', at=(0, Y0, 0)); s.put('casing_front_plate', T=mat((0, Y0, 0))@CF@mat((0, 0, cz_(3556)))); s.put('pump_camshaft', at=(CX, Y0, CZ)); s.put('drain_plug', at=(-2250, 9700, 3051.7), to=DN)
s.bolted(12, [CF@aim((-14.3, y, cz_(3556)+q*380), OUTW) for q in PM for y in np.linspace(9315, 10885, 9)]+[CF@aim((-14.3, y, cz_(3556)+z), OUTW) for y in (9315, 10885) for z in (-200, 290)], 34)
s.put('camshaft_bearing', at=(CX, Y0, CZ), to=YP); s.bolted(12, [aim((CX+a, Y0-14, CZ+b), YM) for a, b in circle(6, 112)], 34)
for y in WALLS: s.put('camshaft_mid_bearing', at=(CX, y, CZ), to=YP)
s.part('casing_end_cover', union(cyl(330, 22, c=3), cyl(200, 26, (0, 0, 21), c=5))-cyl(262, 17, (0, 0, -1)), 'cast_paint'); s.put('casing_end_cover', at=(CX, Y0-.3, CZ), to=YM); s.bolted(16, [aim((CX+a, Y0-22.3, CZ+b), YM) for a, b in circle(10, 148)], 40); s.label((-2230, Y0-.4, 4150), YM, 180, 110)
for y in PUY: q = mat((-21.4, y, cz_(3556)+60)); s.put('inspection_cover', T=CF@q); s.put('cover_handle', T=CF@q@mat((-10.9, 0, 0))); s.bolted(12, [CF@q@aim((-7.3, a, b), OUTW) for a in (-91, 91) for b in (-145, 0, 145)], 20); s.put('casing_plug', T=CF@aim((-.4, y, cz_(3984)), OUTW))
FP = {}
for L in LEAN:
    bank(L)
    for k, y in enumerate(PUY): FP[L, k] = fuelpump(y, k)
for j, (y, tx, T) in enumerate(sorted(PUMP_Y, key=lambda q: (-q[0], q[1]))): s.put(s.part(f'pump_number_{j+1}', M.extrude(lettering(str(j+1), 44), .4), 'paint_white', 'pump numbers count from the driving end'), T=T)
# two low-pressure pipes in the Vee, one over the other: fuel to the pumps, and what they do not take back to the ship; a valve between their ends keeps the pressure
HS, HR_ = (-2500, 4895), (-2480, 4666); F116 = dict(od=226, pcd=184, n=8, d=16, t=20); fl60 = dict(od=118, pcd=92, n=4, d=12, t=16)
s.part('pump_feed_flange', cut(cyl(110, 16, (0, 0, .5), c=2), [cyl(60, 40, (0, 0, -5))]+[cyl(15, 40, (a, b, -5), n=12) for a, b in circle(4, 42, 45)]), 'steel')
HE = 10859                                                                            # the pipes end behind the last pump, before the foot of the collector
def low(q, ports_): return cut(union(cyl(116, HE-9244.5-.5, (0, 9243-YB+1.5, 0), 'y')), [cyl(104, 1790, (0, 9243-YB-3, 0), 'y')]+[drill((0, y-YB, 0), (90*u[0], y-YB, 90*u[1]), 52) for y, u in ports_])
ps = []
for L in LEAN:
    bank(L)
    for k, y in enumerate(PUY):
        T = FP[L, k]; p = (T@np.array([174, 0, 330, 1]))[:3]; d = T[:3, 0]; F = aim(p, d); s.put('pump_feed_flange', T=F); s.bolted(14, [F@mat((a, b, 16.6)) for a, b in circle(4, 42, 45)], 36)
        h = np.array([HS[0], y, HS[1]]); g = p+d*70; e = h+(g-h)/np.linalg.norm(g-h)*50; ps.append((y, ((g-h)/np.linalg.norm(g-h))[[0, 2]]))
        once('pump_feed_pipe_'+('outer' if L < 0 else 'inner'), lambda: sweep([tuple(p+d*2-[0, y, 0]), tuple(g-[0, y, 0]), tuple(e-[0, y, 0])], 60, 62, 52, n=20), 'paint_green', at=(0, y, 0))
s.part('fuel_low_header_in', low(0, ps), 'paint_green', 'fuel to the eight pumps'); s.part('fuel_low_header_out', low(0, []), 'paint_green', 'fuel that the pumps leave, back to the ship')
s.put('fuel_low_header_in', at=(HS[0], YB, HS[1])); s.put('fuel_low_header_out', at=(HR_[0], YB, HR_[1]))
for (x, z), n in ((HS, 'in'), (HR_, 'out')): k = len(s.I); s.joint((x, 9243, z), YM, 116, F116); del s.I[k+2]; mount((x, HE, z), YP, 116, F116, 48)
s.part('fuel_pressure_valve', cut(union(cyl(226, 44, c=3), cyl(120, 70, (0, 0, 39), c=8), cyl(226, 44, (HR_[0]-HS[0], 0, 0), c=3).translate((0, HS[1]-HR_[1], 0)), cyl(120, 60, (HR_[0]-HS[0], HS[1]-HR_[1], 39), c=8), hull(cyl(76, 60, (0, 30, 62), 'y'), cyl(76, 40, (HR_[0]-HS[0], HS[1]-HR_[1]-50, 62), 'y')), cyl(54, 90, (0, -30, 62), (0, -1, 0), c=3), M.extrude(hexagon(46), 24).rotate((90, 0, 0)).translate((0, -118, 62))), [cyl(104, 60, (0, 0, -5)), cyl(104, 60, (HR_[0]-HS[0], HS[1]-HR_[1], -5))]), 'cast_paint', 'keeps a few bar in the feed pipe: what is too much goes to the return')
s.put('fuel_pressure_valve', T=np.array([[1., 0, 0, HS[0]], [0, 0, 1, HE+1.6], [0, -1, 0, HS[1]], [0, 0, 0, 1]]))
s.part('low_header_seat', union(box(110, 60, 100, (0, 0, 50), 3), box(176, 70, 12, (0, 0, 6), 1))-cyl(116.6, 80, (0, -40, HR_[1]-4430.2), 'y'), 'paint_green'); s.part('low_header_link', cut(union(cyl(150, 44, (0, -22, HR_[1]-HS[1]), 'y', c=2), cyl(150, 44, (HS[0]-HR_[0], -22, 0), 'y', c=2), box(70, 44, 120, ((HS[0]-HR_[0])/2, 0, (HR_[1]-HS[1])/2), 2)), [cyl(116.6, 80, (0, -40, HR_[1]-HS[1]), 'y'), cyl(116.6, 80, (HS[0]-HR_[0], -40, 0), 'y')]), 'paint_green')
for w in WALLS: s.put('low_header_seat', at=(HR_[0], w, 4430.2)); B(16, 34, [(HR_[0]+a, w+b, 4442.2) for a in (-72, 72) for b in (-20, 20)], UP); s.put('low_header_link', at=(HR_[0], w+60, HS[1]))
# racks: one actuator to each pair of pumps (alarm list XS5046 to 5049), so four
s.part('rack_turnbuckle', union(cyl(24, 26, (0, -17, 0), 'y', c=2), M.extrude(hexagon(26), 14).rotate((90, 0, 0)).translate((0, 7, 0)))-cyl(14.2, 60, (0, -30, 0), 'y'), 'steel')
s.part('quantity_actuator', cut(union(box(96, 84, 110, (0, 0, 0), 8), cyl(70, 70, (0, 0, 54), c=4), box(70, 100, 10, (0, 0, -60), 1), cyl(44, 14, (0, 41, 0), 'y', c=1), box(40, 20, 34, (-40, 0, 90), 3)), [cyl(15, 60, (0, 20, 0), 'y')]), 'cast_paint')
s.part('actuator_stand', union(bx((-40, -46, 661.4-BASE-187), (40, 46, 671.4-BASE-187), 1), bx((-30, -5, 670.4-BASE-187), (30, 5, -65.5)), bx((-36, -46, -73), (36, 46, -65.5), 1)), 'paint_green')
s.part('rack_link', cyl(13.8, 102.4, (0, -51.2, 0), 'y'), 'steel', 'joins the racks of two pumps; length set in the turnbuckle')
for L in LEAN:
    bank(L)
    for k, sg in ((0, -1), (2, -1)):
        T = FP[L, k]; q = T[1, 1]; rk = lambda y: T@mat((-72, q*(y-PUY[k]), 187)); s.put('rack_turnbuckle', T=rk(PUY[k]-sg*175)); s.put('rack_link', T=rk(PUY[k]-sg*175)); s.put('rack_turnbuckle', T=rk(PUY[k]+sg*132)); y = PUY[k]+sg*188; s.put('quantity_actuator', T=rk(y) if q*sg < 0 else rk(y)@mat(rot=(0, 0, 180))); s.put('actuator_stand', T=rk(y))
        c = (rk(y)@np.array([-40 if q*sg < 0 else 40, 0, 110, 1]))[:3]; s.port('fuel_quantity_actuator', tuple(c), (0, 0, 1), 'wiring', 12, 'plug of the actuator for the racks of two fuel pumps, one of four (XS5046A to 5049A)')
# collector for the fuel at full pressure
COL = (-2550, 5444); CY0, CY1 = 9459, 11078
s.part('fuel_collector', cut(union(cyl(240, CY1-CY0-125, (0, CY0, 0), 'y', c=5), box(240, 185, 300, (0, CY1-92.5, 0), 6), *[cyl(76, 34, (0, y, 0), to, c=2).translate((114*to[0], 0, 0)) for y in PUY for to in (OUTW, INW)]), [cyl(110, CY1-CY0-60, (0, CY0+40, 0), 'y')]+[cyl(17, 110, (118*q, y, 0), (q, 0, 0), n=12).translate((-68*q, 0, 0)) for y in PUY for q in PM]+[cyl(36, 160, (0, CY1-95, 0)), cyl(36, 80, (0, CY1-60, 0), 'y')]), 'forged', 'gathers the eight deliveries; both risers to the rail leave from its thick end')
s.put('fuel_collector', at=(COL[0], 0, COL[1]))
def tower():
    f = lambda e, z0, z1: hull(bx((-2664+e, 10974+e, z0), (-2191-e, 11155-e, z0+1)), bx((-2664+e, 10974+e, z1-1), (-2430-e, 11076-e, z1)))
    return cut(union(f(0, 4524, 5276)-f(10, 4523, 5277), bx((-2710, 10974, 4510.4), (-2145, 11165, 4528), 2), bx((-2670, 10974, 5272), (-2430, 11077, 5293.6), 2)), [cyl(170, 60, (-2430, 11110, 4640), 'y'), cyl(150, 90, (-2550, 11040, 5150), 'y')]+[cyl(17.5, 60, (COL[0]+a, 11025+b, 5250), n=10) for a in (-85, 85) for b in (-24, 24)])
s.part('collector_tower', tower(), 'paint_green', 'pyramid of plate at the gear end, carries the collector'); s.put('collector_tower')
B(20, 45, [(x, y, 4528) for x in (-2692, -2162) for y in (10996, 11068, 11140)], UP); B(16, 45, [(COL[0]+a, 11025+b, 5272) for a in (-85, 85) for b in (-24, 24)], DN)
for L in LEAN:
    bank(L); q = 1 if L > 0 else -1; T = FP[L, 0]; a_ = (T@np.array([0, 0, 617, 1]))[:3]; u = T[:3, 2]; e = np.array([COL[0]+q*148, a_[1], COL[1]]); m_ = a_+u*(COL[1]-a_[2])/u[2]
    s.part('pump_delivery_pipe_'+('inner' if L > 0 else 'outer'), sweep([tuple(a_-[0, PUY[0], 0]), tuple(m_-[0, PUY[0], 0]), tuple(e-[0, PUY[0], 0])], 42, 90, 16), 'stainless')
    for y in PUY: s.put('pump_delivery_pipe_'+('inner' if L > 0 else 'outer'), at=(0, y, 0)); s.put('delivery_union', at=(COL[0]+q*202.6, y, COL[1]), to=(-q, 0, 0))
# bracket on the wall of the crankcase
_w = lambda z: -wall_x(z)-33.6; _rib = poly([(-2400, 2985), (_w(2985)-20, 2985), (_w(1800)-20, 1800), (-1787, 1808), (-1815, 1920), (-1880, 2040), (-1990, 2140), (-2136, 2190), (-2400, 2235)])-(CS.batch_hull([circ(-2062, 2463, 200, 40), circ(-2146, 2415, 156, 40)]))       # traced on the two end views
s.part('supply_bracket', cut(union(bx((-2425, 9340, 2941), (-2110, 10820, 2985), 2), bx((-2115, 9340, 2960), (_w(2985)-9, 10820, 2985), 2), xz(poly([(_w(2985), 2985), (_w(2230), 2230), (_w(2230)-26, 2230), (_w(2985)-26, 2985)]), 9340, 10820), *[xz(_rib, y-11, y+11) for y in (9408, 10752)], bx((-2425, 9340, 2230), (-2392, 10820, 2950), 1)), [M.extrude(poly([(9451, 2220), (9681, 2675), (9802, 2726), (10350, 2726), (10471, 2675), (10701, 2220)]), 1050).transform(np.array([[0, 0, 1., -2450], [1, 0, 0, 0], [0, 1, 0, 0]]))-union(*[bx((-3000, y-11, 1700), (-1000, y+11, 3000)) for y in (9408, 10752)])]+[cyl(16.6, 26, (-2426, y, z), INW, n=16) for y in (10734, 10794) for z in (2768, 2908)]), 'paint_green', 'carries the pump casing; front plate with an arch from below, two ribs with a hole, as drawn')
s.part('servo_end_support', union(bx((-2425, 11837, 2891), (_w(2935)-9, 12186, 2934.6), 2), bx((-2425, 11837, 2230), (-2392, 12186, 2900), 1), xz(poly([(_w(2934), 2934), (_w(2230), 2230), (_w(2230)-26, 2230), (_w(2934)-26, 2934)]), 11837, 12186), *[xz(_rib ^ poly([(-3000, 2230), (-1000, 2230), (-1000, 2920), (-3000, 2920)]), y-11, y+11) for y in (11856, 12167)]), 'paint_green', 'under the servo end; the side view draws its outline, that it is a second bracket is our reading'); s.put('servo_end_support')
s.part('servo_end_shim', cut(bx((-2380, -30, 2935), (-1700, 30, 2949.6), 1), [cyl(22, 60, (x, 0, 2920), n=12) for x in (-2320, -1760)]), 'steel', 'ground to height')
for y in (11905, 12118):
    s.put('servo_end_shim', at=(0, y, 0)); s.bolted(20, [mat((x, y, 2890.6), (180, 0, 0)) for x in (-2320, -1760)], 85, 'black_bolt')
    for z in (2300, 2520, 2740): n_ = np.array([-1, 0, -(wall_x(2230)-wall_x(2985))/755.]); n_ /= np.linalg.norm(n_); s.bolted(24, [aim(np.array([_w(z), y, z])+n_*(26*abs(n_[0])+.4), n_)], 60, 'black_bolt'); s.port('supply_bracket_bolt', (_w(z), y, z), tuple(n_), 'frame', 24, 'M24 of the second bracket, under the servo end: plate Y 11837 to 12186, Z 2230 to 2935')
s.put('supply_bracket'); s.part('supply_sole_plate', bx((-2420, -101, 2985.4), (-2112, 101, 3051.6), 2), 'steel', 'ground to height when the unit is lined up'); s.put('supply_sole_plate', at=(0, 9500, 0)); s.put('supply_sole_plate', at=(0, 10653, 0))
for y in (9450, 9620, 10030, 10400, 10690):
    for z in ((2330, 2560, 2780, 2880) if y in (9450, 10690) else (2780, 2880)): n_ = np.array([-1, 0, -(wall_x(2230)-wall_x(2985))/755.]); n_ /= np.linalg.norm(n_); s.bolted(24, [aim(np.array([_w(z), y, z])+n_*(26*abs(n_[0])+.4), n_)], 60, 'black_bolt'); s.port('supply_bracket_bolt', (_w(z), y, z), tuple(n_), 'frame', 24, 'M24 through the wall of the crankcase, square to it; places ours, the sheet draws no bolts; plate Y 9340 to 10820, Z 2230 to 2985 with an arch from below up to Z 2726, two ribs down to 1800')
for y in SOLE: s.bolted(24, [mat((x, y, 2940.6), (180, 0, 0)) for x in (-2360, -2170)], 150, 'black_bolt')
# ---- wheel's room and the servo-oil side
s.put('gear_casing', at=(0, YB, 0)); snb(20, 25, 82, [(x, YB+y, GZ+28) for x, y in GCB], UP); s.many('nut_m20_b', [mat((x, YB+y, GZ+28-61.9), (180, 0, 0)) for x, y in GCB]); s.put('wheel_duct', at=(0, YB, 0)); s.bolted(16, [aim((x, YJ-22.4, z), YM) for x, z in FLP], 40); s.bolted(16, [aim((c[0], YB+HW+25.4, c[1]), YP) for c, _ in FLH], 45); s.bolted(12, [aim((x, YB+y, 2929.2), DN) for x, y in DUB], 45); s.bolted(12, [aim((-1625.7, YB+y, 3634), INW) for y in DUT], 42)
G_ = mat((0, YB, 0))@GF@mat((0, 0, gz_(3356)))
for n, y, b, ys in (('', 3, 356, (-155, 0, 155)), ('_small', 540, 192, (-78, 78))): s.put('gear_casing_window'+n, T=G_@mat((0, y, 0))); s.bolted(12, [G_@mat((0, y, 0))@aim((-12.7, a, c), OUTW) for a in ys for c in (-130, 130)], 28)
s.put('gear_casing_round_cover', T=G_@mat((0, 362, 0))); s.bolted(10, [G_@aim((-12.7, 362+50*cos(a), 50*sin(a)), OUTW) for a in (10, 60, 95, 218, 250)], 25)      # none at 300, there the wall is cut for a flange bolt, and none from 110 to 200, where the wall ends
for q in PM:
    s.put('wheel_shaft_bush', at=(CX, YB+q*214.7, CZ), to=(0, q, 0)); s.bolted(10, [aim((CX+a, YB+q*202.4, CZ+b), (0, -q, 0)) for a, b in circle(8, 130)], 34, 'black_bolt', 'cap')
    s.bolted(16, [aim((CX+a, YB+q*288, CZ+b), (0, q, 0)) for a, b in circle(6, 76)], 60, 'black_bolt', 'cap')
s.port('supply_wheel_bearings', (CX, YB, CZ), YP, 'shaft', 190, 'two bronze bushes, bore 190.4, at YB +-206..274; pump camshaft and shaft of the servo wheel bolted to the shaft ends at +-261.5, 6 x M16 on radius 76, first on +X')
s.port('gear_casing_seat', (GCX0-22, YB+75, GZ), DN, 'frame', 0, 'the duct under the casing sits with 17 M20 on the top flange of the gear case; open towards the intermediate wheel; the wall panel over the gear bay needs its opening up to Z 3590, as it has')
def involute(n, w, m=10., play=.2, pa_=20., tip=.95, root=1.25):
    """spur wheel with true involute flanks from Z=0 to w, tooth 0 on +X; each tooth thinner by half the play of the pair, measured on the pitch circle"""
    rp, inv = n*m/2, lambda a: math.tan(a)-a; rb = rp*cos(pa_); lo, hi = rp-root*m, rp+tip*m; k = (math.pi*m/2-play/2)/(2*rp)+inv(math.radians(pa_)); rr = np.linspace(max(lo, rb), hi, 15)
    H = [(lo, k)]*(lo < rb)+[(r, k-inv(math.acos(min(1, rb/r)))) for r in rr]; P = []
    for i in range(n): t0 = 2*math.pi*i/n; P += [(r*math.cos(t0-h), r*math.sin(t0-h)) for r, h in H]+[(r*math.cos(t0+h), r*math.sin(t0+h)) for r, h in H[::-1]]
    return M.extrude(poly(P), w)
YS0, YS1 = YB+HW+1, 12195; YP_ = YS1-157; WS = 110; RS = SUPPLY['servo_r']; ANG = range(0, 360, 60)
def servo_casing():
    """same flat plates past the wheel; its far wall is a hollow box 110 deep, skins 20 thick on six pillars (59 MPa as a clamped strip of 280 without the pillars, at 6.0 bar, the highest pressure the maker prints for the servo oil pump inlet): a ring channel in it feeds the six pumps through their flanges"""
    c = lambda P: poly([(x-CX, z-CZ) for x, z in P]); o, g = c(SGO), c(GCO); mi = m3.JoinType.Miter; ro = lambda q, a: q.rotate((0, -a, 0)); W0 = YS1-WS
    a = union([xz(o, YS0, YS1)]+[xz(rrect(312, 312, 30, (RS, 0)).rotate(a), YS1-34, YS1) for a in ANG])-xz(o.offset(-16, mi, 4., 0), YS0+72, W0)-xz(g.offset(-54, mi, 4., 0), YS0-1, YS0+73)
    a = union(a, bx((385, 11895, 727), (555, 12025, 757), 2), *[bx((x-35, 11870, -792), (x+35, 11940, -755), 2) for x in (80, 640)])
    a = union(a, bx((-1847-CX, YS0+60, 2956-CZ), (-1833-CX, W0+4, 3036-CZ), 0))                                                    # rib 70 high along the floor: parts the outlet 37a from 37b
    ch = cyl(960, WS-40, (0, W0+20, 0), 'y', n=96)-cyl(400, WS, (0, W0, 0), 'y', n=64)-cyl(340, 60, (0, YS1-48, 350), 'y', n=64)-union([cyl(44, WS, (340*cos(a), W0, 340*sin(a)), 'y', n=24) for a in ANG])
    H = [ch, cyl(203, 60, (0, YS1-50, 350), 'y', n=64)]+[cyl(294, 96, (RS*cos(a), W0-95.5, RS*sin(a)), 'y') for a in ANG]+[cyl(170, WS+20, (0, W0-10, 0), 'y')]+[cyl(214, WS+20, (RS*cos(a), W0-10, RS*sin(a)), 'y') for a in ANG]
    H += [ro(bx((440, W0+20, -62), (505, YS1-20, 62), 3), a) for a in ANG]+[ro(bx((480, YS1-30, -60), (505, YS1+5, 60)), a) for a in ANG]
    H += [box(64, 40, 70, (17, YS0+44.5, 0), 4).rotate((0, -f, 0)).translate((p_[0]-CX, 0, p_[1]-CZ)) for p_, f in FLH]+[cyl(17, 60, (p_[0]-CX, YS0-10, p_[1]-CZ), 'y', n=10) for p_, f in FLH]
    H += [q.translate((0, YB, 0)).translate((-CX, 0, -CZ)) for q in (box(80, 132, 240, (0, 540, gz_(3356)), 8).transform(GF[:3, :]), cyl(80, 80, (40, 362, gz_(3356)), OUTW).transform(GF[:3, :]))]
    H += [cyl(104, WS+20, (-1740-CX, W0-10, 3020-CZ), 'y'), cyl(50, WS+20, (-1945-CX, W0-10, 2995-CZ), 'y')]                                # leakage oil out, connections 37a and 37b
    return cut(a, H)
s.part('servo_gear_casing', servo_casing(), 'cast_paint', 'carries the six servo-oil pumps on its far wall')
s.put('servo_gear_casing', at=(CX, 0, CZ)); s.part('servo_wheel', cut(union(involute(98, 60).rotate((90, 0, 0)).translate((0, 30, 0)), cyl(210, 80, (0, -45, 0), 'y', c=3)), [cyl(120.2, 200, (0, -100, 0), 'y')]+[cyl(170, 100, (300*cos(a), -50, 300*sin(a)), 'y') for a in ANG]), 'ground', 'second wheel on the shaft of the supply unit: drives the pinions of the six servo-oil pumps; 98 teeth to 26, module 10; play 0.23 on the solids (0.16 to 0.30 printed for the X92DF, a younger engine with the same train)'); s.put('servo_wheel', at=(CX, YP_, CZ))
s.part('servo_wheel_shaft', cut(union(cyl(188, 26, (0, YB+261.7, 0), 'y', c=3), cyl(120, YS1+20-YB-280, (0, YB+280, 0), 'y', c=3)), [cyl(17, 60, (a, YB+255, b), 'y', n=10) for a, b in circle(6, 76)]), 'ground'); s.put('servo_wheel_shaft', at=(CX, 0, CZ)); s.put('camshaft_mid_bearing', at=(CX, YS1-25, CZ), to=YP)
# servo-oil pump, local Z along the shaft from the face of the casing, local X away from the middle of the circle; outline 310 square and 318 round, 665 long (scaled), inside not drawn by the maker: ours
s.part('servo_pump_flange', cut(union(plate(rrect(310, 310, 30), 34, 3), cyl(213, WS-1, (0, 0, 1-WS))), [cyl(76, WS+60, (0, 0, -WS-5)), bx((-140, -60, -5), (-115, 60, 40))]), 'cast_paint', 'the oil comes in through a slot in its face')
s.part('servo_pump_body', cut(union(cyl(290, 340, (0, 0, 34.5), c=6), *[box(26, 34, 330, (136*cos(a), 136*sin(a), 200), 4) for a in (45, 135, 225, 315)], *[box(30, 164, 164, (q*144, 0, 225), 5) for q in PM], bx((-154, -75, 34.5), (-90, 75, 88), 4), cyl(318, 24, (0, 0, 350), c=3)), [cyl(230, 300, (0, 0, 60)), cyl(76, 40, (0, 0, 25)), bx((-140, -60, 30), (-94, 60, 76)), cyl(44, 80, (-100, 0, 225), OUTW), *[cyl(47, 90, (x*124, y*124, 34), n=24) for x in PM for y in PM]]), 'cast_paint')          # room for the four screws of the foot to come out
s.part('servo_pump_end', cut(union(cyl(318, 30, (0, 0, 374.8), c=3), cyl(250, 90, (0, 0, 404), c=10), box(190, 170, 130, (0, 0, 545), 8), cyl(110, 55, (0, 0, 609.5), c=6)), cyl(180, 90, (0, 0, 370))), 'cast_paint')
s.part('servo_pump_rotor', union(cyl(69.7, 470, (0, 0, -198), c=3), *[cyl(44, 170, (80*cos(a), 80*sin(a), 110), c=3) for a in range(0, 360, 40)], cyl(218, 30, (0, 0, 82), c=3)), 'ground')
s.part('servo_pump_bearing', cut(tube(75.4, 70.2, 45, c=1), []), 'bronze', 'plain bearing of the pump shaft, two pressed into the long spigot of the flange'); s.part('servo_drive_gear', cut(union(involute(26, 60).translate((0, 0, -187)), cyl(100, 70, (0, 0, -192))), cyl(69.9, 90, (0, 0, -200))), 'ground')
s.part('servo_port_blank', cut(cyl(162, 24, c=2), [cyl(18, 40, (x, y, -5), n=12) for x, y in circle(4, 58, 45)]), 'steel', 'closes the port that is not used'); s.part('servo_actuator', union(cyl(60, 90, c=4), cyl(74, 14, (0, 0, 40), c=2), box(40, 40, 30, (0, 40, 66), 3)), 'stainless')
s.part('servo_port_flange', union(flange(162, 70, 24, 116, 4, 18), tube(90, 70, 40, (0, 0, -63))).rotate((180, 0, 0)), 'steel')
YR_ = YS1+225                                                                         # middle of the ports
for j, a in enumerate(ANG):
    c = np.array([CX+RS*cos(a), YS1, CZ+RS*sin(a)]); u = np.array([cos(a), 0, sin(a)]); T = np.eye(4); T[:3, 0], T[:3, 2], T[:3, 1], T[:3, 3] = u, (0, 1, 0), np.cross((0, 1, 0), u), c
    for n in ('flange', 'body', 'end', 'rotor'): s.put('servo_pump_'+n, T=T)
    for z in (4-WS, -25): s.put('servo_pump_bearing', T=T@mat((0, 0, z)))
    s.put('servo_drive_gear', T=T@mat(rot=(0, 0, 180-((a+180/98) % (360/98)-180/98)*98/26-180/26))); s.bolted(24, [T@mat((x*124, y*124, 34.3)) for x in PM for y in PM], 70, 'zinc_bolt'); s.bolted(12, [T@mat((x, y, 405)) for x, y in circle(12, 144, 15)], 50, 'zinc_bolt', 'cap')
    s.put('servo_actuator', T=T@mat((0, 85.3, 545), (-90, 0, 0))); s.label((T@np.array([0, -85.3, 560, 1]))[:3], -T[:3, 1], 60, 30); b_ = (T@np.array([0, 85.3+82, 545, 1]))[:3]
    s.port('servo_pump_box', tuple(b_), tuple(T[:3, 1]), 'wiring', 14, 'plug of the actuator of one servo-oil pump, one of six (faults FS2061A to 66A)')
    G__ = aim((T@np.array([159.2, 0, 225, 1]))[:3], T[:3, 0]); s.put('servo_port_blank', T=G__); s.bolted(16, [G__@mat((x, y, 24.2)) for x, y in circle(4, 58, 45)], 50, 'black_bolt', 'cap'); F = aim((T@np.array([-159.2, 0, 225, 1]))[:3], -T[:3, 0]); s.put('servo_port_flange', T=F); s.bolted(16, [F@mat((x, y, 24.2)) for x, y in circle(4, 58, 45)], 50, 'black_bolt', 'cap')
    once('servo_delivery_stub', lambda: cyl(90, RS-159-64-218, (0, 0, 0))-cyl(56, 400, (0, 0, -5)), 'steel', T=aim(c-u*(159+64)+np.array([0, 225, 0]), -u)); F = aim((CX+u[0]*152.4, YR_, CZ+u[2]*152.4), u); s.put('servo_port_flange', T=F); s.bolted(16, [F@mat((x, y, 24.2)) for x, y in circle(4, 58, 45)], 50, 'black_bolt', 'cap')
s.part('servo_delivery_block', cut(union(cyl(260, 226, (0, YS1+110, 0), 'y', c=5), cyl(300, 32, (0, YS1+.6, 0), 'y', c=3), cyl(200, 90, (0, YS1+30, 0), 'y'), *[box(30, 160, 160, (137, 0, 0), 3).rotate((0, -a, 0)).translate((0, YR_, 0)) for a in ANG]), [cyl(100, 260, (0, YS1+130, 0), 'y'), cyl(130, 24, (0, YS1-2, 0), 'y')]+[drill((90*cos(a), YR_, 90*sin(a)), (160*cos(a), YR_, 160*sin(a)), 56) for a in ANG]+[drill((0, YR_, 0), (160*cos(a), YR_, 160*sin(a)), 56) for a in ANG]), 'forged', 'takes the deliveries of the six pumps'); s.put('servo_delivery_block', at=(CX, 0, CZ)); s.bolted(20, [aim((CX+a, YS1+32.8, CZ+b), YP) for a, b in circle(8, 126, 22.5)], 60)
# ================================================================ automatic filter and the two electric control-oil pumps on the lower platform (T p. 9); route and places ours
FI = (-2255, 8000, GAL_FUEL[0][0])
s.part('filter_body', cut(union(cyl(520, 640, (0, 0, 190), c=8), cyl(600, 40, (0, 0, 830), c=3), lathe([(0, 90), (120, 90), (260, 190), (0, 190)], 64), cyl(219, 420, (0, -420, 330), 'y'), cyl(219, 310, (0, 0, 620), 'x'), cyl(100, 288, (0, 0, 330), 'x'), cyl(200, 32, (256, 0, 330), 'x', c=2), *[box(70, 70, 330, (215*cos(a), 215*sin(a), 165)) for a in (45, 135, 225, 315)], *[box(130, 130, 14, (225*cos(a), 225*sin(a), 7)) for a in (45, 135, 225, 315)]), [cyl(490, 700, (0, 0, 200)), cyl(203, 400, (0, -430, 330), 'y'), cyl(203, 260, (100, 0, 620), 'x'), cyl(84, 300, (100, 0, 330), 'x'), cyl(8, 30, (0, -265, 585), 'y', n=10)]), 'cast_paint', 'the engine\'s automatic filter for servo oil and control oil')
s.part('filter_candles', union(cyl(489.4, 16, (0, 0, 460)), *[cyl(56, 330, (a, b, 476), c=3) for r_, n_ in ((90, 6), (175, 12)) for a, b in circle(n_, r_)]), 'stainless'); s.part('filter_lid', union(cyl(600, 46, (0, 0, 872), c=4), cyl(240, 70, (0, 0, 917), c=8)), 'cast_paint')
s.part('filter_flushing_motor', union(cyl(200, 40, (0, 0, 987.5)), cyl(170, 200, (0, 0, 1027), c=4), *[box(6, 196, 170, (0, 0, 1130)).rotate((0, 0, a)) for a in range(0, 180, 20)], cyl(180, 30, (0, 0, 1226), c=6), box(90, 60, 80, (120, 0, 1120), 4)), 'paint_grey', 'turns the flushing arm from candle to candle')
s.part('filter_flushing_valve', union(cyl(48, 60, (0, 0, 0)), box(70, 70, 80, (0, 0, 80), 4), cyl(50, 90, (0, 0, 118), c=3))-cyl(29, 71, (0, 0, -1))-cyl(29, 130, (0, 0, 90)), 'brass', 'solenoid valve, drawn shut: 20 of the closed disc between the way in and the way out')
for n in ('body', 'candles', 'lid', 'flushing_motor'): s.put('filter_'+n, at=FI)
s.bolted(20, [mat((FI[0]+a, FI[1]+b, FI[2]+918.3)) for a, b in circle(16, 278)], 108); s.many(s.kind('nut_m20', lambda: nut(20), 'black_bolt'), [mat((FI[0]+a, FI[1]+b, FI[2]+829.7), (180, 0, 0)) for a, b in circle(16, 278)]); _p = [(FI[0]+291*cos(a), FI[1]+291*sin(a), FI[2]+14.3) for a in (45, 135, 225, 315)]; B(16, 68, _p, UP); under(_p, 44.7)
s.put('filter_flushing_valve', at=(FI[0]-261, FI[1], FI[2]+260), to=OUTW); s.port('filter_flushing_oil', (FI[0]-470, FI[1], FI[2]+260), OUTW, 'pipes', 25, 'dirty flushing oil of the automatic filter, 25 (P1 p. 16-37 and following)')
s.gauge((FI[0], FI[1]-262, FI[2]+700), YM, 100); s.put(s.part('gauge_elbow', sweep([(0, -277, 619.8), (0, -277, 585), (0, -260.2, 585)], 14, 15, 8), 'brass', 'from the filter to its pressure gauge'), at=FI); s.port('filter_motor', (FI[0]+165, FI[1], FI[2]+1120), INW, 'wiring', 14, 'motor of the automatic filter')
ya_ = FI[1]-421.5; s.pipe('servo_oil_inlet', [(FI[0], ya_, FI[2]+330), (FI[0], ya_-330, FI[2]+330), (FI[0], ya_-330, FI[2]-620)], 219, 'paint_green', r=230, ends=False); s.joint((FI[0], ya_, FI[2]+330), YM, 219)
s.port('servo_leakage_out_clean', (-1740, YS1, 3020), YP, 'pipes', 114, 'leakage oil of the servo pumps, connection 37a: hole 104 at the foot of the end wall'); s.port('servo_leakage_out_dirty', (-1945, YS1, 2995), YP, 'pipes', 60, 'leakage oil, connection 37b: hole 50 at the foot of the end wall')
s.port('servo_oil_in', (FI[0], ya_-330, FI[2]-620), DN, 'pipes', 219, 'servo oil and control oil from the main on the exhaust side, up to 62 l/s: plain pipe end 219 facing down, under the lower platform')
_P = [(FI[0]+311.5, FI[1], FI[2]+620), (-1736, FI[1], FI[2]+620), (-1745, 8340, 4625), (-1745, 8650, 4625), (-1840, 8770, 4625), (-1840, 8900, 4625), (-1820, 9020, 4596), (-1757, 9350, 4590), (-1757, 10700, 4590), (-1715, 10980, 4590), (-1715, 12560, 4590), (CX, 12560, 4590), (CX, 12560, CZ+350), (CX, YS1+1.5, CZ+350)]
_b = np.array(bend(_P, 203)); _l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(_b, axis=0), axis=1))]; _k = int(np.argmax(np.linalg.norm(np.diff(_b, axis=0), axis=1))); s.pipe('servo_oil_filtered', _P, 219, 'paint_green', r=203, ends=False, joints=[float((_l[_k]+y-_b[_k][1])/_l[-1]) for y in (10400, 12285)])      # places of the joints counted along the bent pipe
s.joint((FI[0]+311.5, FI[1], FI[2]+620), INW, 219); mount((CX, YS1+1.5, CZ+350), YM, 219, dict(od=306, pcd=268, n=12, d=16, t=24), 48, material='paint_green')      # narrow flange: the pumps stand close on both sides
s.part('servo_oil_stand', cut(union(xz(poly([(-2000, 4522), (-1852, 4522), (-1780, 4482), (-1715, 4476), (-1715, 4714), (-1790, 4690)]), -6, 6), bx((-2010, -60, 4510.4), (-1850, 60, 4524), 2), tube(247, 219.8, 60, (-1715, -30, 4590), 'y')), [cyl(219.8, 90, (-1715, -45, 4590), 'y')]+[cyl(17.5, 40, (x, y, 4500), n=10) for x in (-1985, -1875) for y in (-40, 40)]), 'paint_green', 'carries the pipe of the filtered oil beside the wheel casing: behind the pumps, clear of the crankcase doors, a route of ours that the sheets do not show')
for y in (11100, 11960): s.put('servo_oil_stand', at=(0, y, 0)); B(16, 45, [(x, y+b, 4524) for x in (-1985, -1875) for b in (-40, 40)], UP)
# control-oil pumps
YE = (6850, 6300); XE = -2330; ZE = FI[2]
s.part('control_pump_skid', cut(union(box(420, 420, 16, (0, 0, 8), 2), *[box(420, 12, 74, (0, q*200, 46)) for q in PM], box(340, 412, 12, (0, 0, 86), 1)), [cyl(18, 40, (a*190, b*170, -5), n=12) for a in PM for b in PM]), 'paint_green')
s.part('control_pump_body', cut(union(cyl(230, 30, (0, 0, 92.4), c=2), cyl(170, 190, (0, 0, 120), c=6), cyl(200, 24, (0, 0, 300), c=2), cyl(90, 150, (0, 0, 180), 'x'), cyl(90, 150, (0, 0, 180), OUTW), cyl(130, 36, (114, 0, 180), 'x', c=2), cyl(132, 36, (-114, 0, 180), OUTW, c=2)), [cyl(31, 60, (0, 0, 280)), cyl(60, 160, (10, 0, 180), 'x'), cyl(34, 160, (-10, 0, 180), OUTW)]), 'cast_paint'); s.part('control_pump_bell', cut(union(cyl(200, 20, (0, 0, 324.5)), cyl(170, 120, (0, 0, 344)), cyl(260, 20, (0, 0, 460), c=2)), [cyl(140, 200, (0, 0, 320)), box(400, 90, 70, (0, 0, 400))]), 'cast_paint')
s.part('control_pump_coupling', union(cyl(80, 46, (0, 0, 360)), cyl(80, 46, (0, 0, 410)), cyl(30, 200, (0, 0, 290)), box(70, 20, 60, (0, 0, 408))), 'steel'); s.part('control_pump_motor', union(cyl(260, 20, (0, 0, 480.5), c=2)-cyl(31, 14, (0, 0, 478)), cyl(210, 330, (0, 0, 500), c=4), *[box(5, 244, 236, (0, 0, 667)).rotate((0, 0, a)) for a in range(0, 180, 12)], cyl(230, 60, (0, 0, 828), c=10), box(80, 120, 110, (140, 0, 700), 4)), 'paint_grey', 'electric: the control oil has its pressure before the engine turns')
for j, y in enumerate(YE):
    for n in ('skid', 'body', 'bell', 'coupling', 'motor'): s.put('control_pump_'+n, at=(XE, y, ZE))
    _p = [(XE+a*190, y+b*170, ZE+16.3) for a in PM for b in PM]; B(16, 70, _p, UP); under(_p, 46.7); B(12, 40, [(XE+a, y+b, ZE+122.7) for a, b in circle(6, 101, 30)], UP, head='cap'); B(12, 40, [(XE+a, y+b, ZE+480.8+20) for a, b in circle(6, 118, 30)], UP, head='cap'); s.port('control_oil_pump_motor', (XE+181, y, ZE+700), INW, 'wiring', 20, f'motor of control-oil pump {j+1} of 2')
F88, F48 = fl(88.9), dict(od=130, pcd=95, n=4, d=16, t=22); xs = -1850; xd = XE-300; zq = ZE+180
s.put(s.part('control_oil_suction_main', sweep([(xs, YE[1]-60, zq), (xs, FI[1], zq), (xs, FI[1], ZE+330), (FI[0]+291, FI[1], ZE+330)], 88.9, 60, 80, n=24), 'paint_green')); mount((FI[0]+289.6, FI[1], ZE+330), OUTW, 88.9, fl(88.9), material='paint_green')
s.put(s.part('control_oil_main_cap', union(cyl(88.9, 12, c=.5), sphere(88.9, (0, 0, 12)) ^ cyl(100, 20, (0, 0, 11.9))), 'paint_green', 'welded cap at the end of the suction main'), at=(xs, YE[1]-60.2, zq), to=YM)
for j, y in enumerate(YE):
    s.put(s.part(f'control_pump_suction_{j+1}', sweep([(XE+153, y, zq), (xs-30, y, zq)], 60, 0, 52, n=24), 'paint_green')); mount((XE+151.6, y, zq), OUTW, 60, dict(od=120, pcd=92, n=4, d=12, t=14), 32, 'paint_green'); s.put(s.part(f'control_pump_delivery_{j+1}', sweep([(XE-153, y, zq), (xd, y, zq), (xd, y, ZE+1100)], 48, 80, 34, n=20), 'steel')); mount((XE-151.6, y, zq), INW, 48, F48, 42)
ZH_ = 6524; YC = (10995, 11790)
s.put(s.part('control_oil_riser', sweep([(xd, YE[1], ZE+1101), (xd, YE[1], ZH_), (xd, YC[1], ZH_), (CR[0], YC[1], ZH_+240), (CR[0], YC[1], CR[1]), (CR[0], CYL[7]-737, CR[1])], 48, 90, 34, n=20), 'steel', 'control oil to both halves of the rail'))
s.put(s.part('control_oil_riser_branch', sweep([(xd, YC[0], ZH_+22), (xd, YC[0], ZH_+110), (CR[0], 10940, ZH_+390), (CR[0], 10940, CR[1]), (CR[0], CYL[6]+737, CR[1])], 48, 90, 34, n=20), 'steel')); s.put(s.part('control_oil_joiner', sweep([(xd, YE[0], ZE+1101), (xd, YE[0], ZH_-22)], 48, 0, 34, n=20), 'steel'))
s.part('control_oil_socket', tube(66, 48.4, 70, (0, 0, -35), c=2), 'steel'); [s.put('control_oil_socket', at=p, to=q) for p, q in (((xd, YE[0], ZE+1100.5), UP), ((xd, YE[1], ZE+1100.5), UP), ((CR[0], CYL[6]+736, CR[1]), YP), ((CR[0], CYL[7]-736, CR[1]), YP))]

# ================================================================ risers from the supply unit to the four end blocks of the rails
YA_, YB_ = CYL[6]+840+95, CYL[7]-840-95; zf, zv = FR[1]-205.5, SR[1]-205.5
run('fuel_rising_pipe_1', [(COL[0], CY1-95, COL[1]+151.5), (COL[0], CY1-95, 5840), (FR[0], YA_, 6160), (FR[0], YA_, zf)], 60, 36, 'stainless', 180, dict(od=150, pcd=112, n=6, d=16, t=28), RI['fuel'])
run('fuel_rising_pipe_2', [(COL[0], CY1+1.5, COL[1]), (COL[0], 11190, COL[1]), (COL[0]-40, 11330, COL[1]), (COL[0]-40, 11570, 5520), (FR[0], YB_, 5800), (FR[0], YB_, zf)], 60, 36, 'stainless', 180, dict(od=150, pcd=112, n=6, d=16, t=28), RI['fuel'])
XT, YT, ZT_ = CX, 13010, 5000; FT_ = dict(od=250, pcd=200, n=8, d=22, t=36)
run('servo_delivery_riser', [(CX, YS1+337.5, CZ), (CX, YT, CZ), (CX, YT, ZT_-121.5)], 140, 100, 'steel', 210, FT_, FT_)
s.part('servo_riser_block', cut(box(250, 250, 240, (0, 0, 0), 6), [cyl(100, 200, (0, 0, -130)), cyl(72, 200, (0, 0, -20)), cyl(72, 160, (0, -20, 0), YM)]), 'forged', 'parts the servo oil for the two halves of the rail'); s.put('servo_riser_block', at=(XT, YT, ZT_))
XS = -2080
run('servo_rising_pipe_1', [(XT, YT, ZT_+121.5), (XT, YT, 5750), (-2600, 12700, 5750), (-2600, 11260, 5750), (XS, YA_, 5980), (XS, YA_, 7130), (SR[0], YA_, 7440), (SR[0], YA_, zv)], 102, 72, 'steel', 150, RI['servo'], RI['servo'])
run('servo_rising_pipe_2', [(XT, YT-126.5, ZT_), (XT, 12300, ZT_), (XS, YB_, 5600), (XS, YB_, 7130), (SR[0], YB_, 7440), (SR[0], YB_, zv)], 102, 72, 'steel', 150, RI['servo'], RI['servo'])

# ================================================================ rail box: its front of plain doors, each with a square cover, and slotted panels above them, and its ends. Posts, floor and walked-on lid are the platform's (`gallery`)
XF = -2792; WC = 838; ZL0, ZL1, ZU1 = 7008, 7930, 8387                                # front face; foot and top of the doors, top of the panels; from 8391 to the printed 8516 the edge of the lid (`gallery`) is the face of the box
def folded(w, h, t=3, rim=24, press=()):
    """sheet panel lying in XY, front at Z=t, edges folded back all round, pressed stiffening swages"""
    a = box(w, h, t, (0, 0, t/2))+(box(w, h, rim, (0, 0, -rim/2+.1))-box(w-2*t, h-2*t, rim+2, (0, 0, -rim/2)))
    for x, y, pw, ph in press: a = a+plate(rrect(pw, ph, 16, (x, y)), 8, 3.4).translate((0, 0, t-.1))-plate(rrect(pw-7, ph-7, 13, (x, y)), 9, 0).translate((0, 0, -3.8))
    return a
HL_, HU = ZL1-ZL0-6, ZU1-ZL1-6
def slotted(w, h):
    """panel of the upper half: two rows of single slots 310 long, at Z 8030 and 8230"""
    return folded(w, h)-union([M.extrude(rrect(310, 20, 9.9, (x, z-(ZL1+ZU1)/2)), 30).translate((0, 0, -10)) for x in (-200, 200) for z in (8030, 8230)])
s.part('rail_box_door', folded(WC-4, HL_), 'paint_green', 'plain, hinged at one side'); s.part('rail_box_cover', plate(rrect(555, 550, 8), 4, .8), 'paint_green', 'square cover 555 by 550 in the lower half of the front')
for nm, w in (('end', 200), ): s.part('rail_box_door_'+nm, folded(w, HL_), 'paint_green'); s.part('rail_box_panel_'+nm, folded(w, HU), 'paint_green')
s.part('rail_box_panel', slotted(WC-4, HU), 'paint_green'); s.part('control_box_door', slotted(WC-4, HU), 'paint_grey', 'door of the control box, flush with the front')
s.part('rail_box_seal', cut(box(WC-10, HL_-6, 5, (0, 0, -26.8)), box(WC-34, HL_-30, 9, (0, 0, -26.8))), 'rubber'); s.part('casing_handle', union(sweep([(-70, 0, 0), (-70, 0, 42), (70, 0, 42), (70, 0, 0)], 13, 17), *[cyl(30, 4, (x, 0, 0), c=1) for x in (-70, 70)]), 'steel')
s.part('casing_latch', union(cyl(36, 5, c=1.5), cyl(20.4, 50, (0, 0, -49)), cut(cyl(26, 9, (0, 0, 4.9), c=1.5), box(30, 4, 8, (0, 0, 13))), box(16, 34, 4, (0, 8, -47), 1)), 'zinc_bolt')      # quarter turn, its tongue behind the frame
s.part('casing_hinge', union(cut(cyl(17, 25, (-37.5, 0, 9), 'x'), cyl(8.2, 60, (-50, 0, 9), 'x')), cut(cyl(17, 24, (13.5, 0, 9), 'x'), cyl(8.2, 60, (0, 0, 9), 'x')), bx((-38, -44, .3), (38, -9, 3.5)), bx((-38, -12, .3), (-12.5, 0, 6)), bx((13.5, -12, .3), (37.5, 0, 6))), 'steel')
s.part('casing_hinge_strap', union(cut(cyl(17, 25, (-12.2, 0, 9), 'x'), cyl(8.2, 60, (-30, 0, 9), 'x')), bx((-12, .4, -31.9), (12, 2.4, 12))), 'steel'); s.part('casing_hinge_pin', union(cyl(8, 90, (-45, 0, 9), 'x'), cyl(13, 5, (-50, 0, 9), 'x')), 'zinc_bolt')
s.part('casing_number_plate', plate(rrect(230, 200, 14), 2.5, .6), 'plate_text')
RZ = (7034, 7930, 8320); s.part('rail_box_sill', bx((-2759.6, -839, -26), (-2744.2, 839, 26)), 'paint_green', 'flat bar from post to post'); s.part('rail_box_bar_end', bx((-2759.6, -80, -26), (-2744.2, 80, 26)), 'paint_green')
SEG = {'0': [(0, 0), (1, 0), (1, 2), (0, 2), (0, 0)], '1': [(.2, 1.6), (.6, 2), (.6, 0)], '2': [(0, 2), (1, 2), (1, 1), (0, 1), (0, 0), (1, 0)], '3': [(0, 2), (1, 2), (1, 1), (.3, 1), (1, 1), (1, 0), (0, 0)], '4': [(.8, 0), (.8, 2), (0, .7), (1, .7)], '5': [(1, 2), (0, 2), (0, 1.1), (1, 1.1), (1, 0), (0, 0)], '6': [(1, 2), (0, 2), (0, 0), (1, 0), (1, 1), (0, 1)], '7': [(0, 2), (1, 2), (.4, 0)], '8': [(0, 0), (1, 0), (1, 2), (0, 2), (0, 0), (0, 1), (1, 1)], '9': [(0, 0), (1, 0), (1, 2), (0, 2), (0, 1), (1, 1)]}
def number(n, h=150, w=20):
    A = CS()
    for k, ch in enumerate(str(n)):
        p = [((x+k*1.45)*h/2, y*h/2) for x, y in SEG[ch]]
        for a, b in zip(p, p[1:]): A = A+CS.batch_hull([circ(*a, w, 12), circ(*b, w, 12)])
    return M.extrude(reads(A.translate((-((len(str(n))-1)*1.45+1)*h/4, -h/2))), .6)
def facing(at, to, up): z = np.array(to, float); z /= np.linalg.norm(z); y = np.array(up, float); y = y-z*(y@z); y /= np.linalg.norm(y); T = np.eye(4); T[:3, 0], T[:3, 1], T[:3, 2], T[:3, 3] = np.cross(y, z), y, z, at; return T
LAT = [-HL_/2+90, 0, HL_/2-90]
def door(T, w, i, opened, end=False):
    """a door with all that hangs on it; hinged at its side towards the free end"""
    q = -w/2-1; U = [T@mat((q, y, 2.8), (0, 0, 90)) for y in (-HL_/2+150, HL_/2-150)]
    for u in U: s.put('casing_hinge_strap', T=u)
    if opened: C = T@mat((q, 0, 11.8), (0, -100, 0))@mat((-q, 0, -11.8)); U = [C@np.linalg.inv(T)@u for u in U]; T = C
    for u in U: s.put('casing_hinge', T=u); s.put('casing_hinge_pin', T=u); s.bolted(6, [u@mat((a, -28, 3.6)) for a in (-26, 0, 26)], 8)
    s.put('rail_box_door_end' if end else 'rail_box_door', T=T); s.put('rail_box_seal', T=T) if not end else None
    for y in LAT: s.put('casing_latch', T=T@mat((w/2-24, y, 3.2), (0, 0, -90)))
    s.put('casing_handle', T=T@mat((w/2-(75 if not end else 60), HL_/2-190, 3.2), (0, 0, 90)))
def front(i):
    for y in (-WC/2, WC/2):
        T = facing((XF+3, y, (ZL0+ZL1)/2), OUTW, UP); door(T, WC-4, i, i+1 in OPEN); T0 = T; s.put('rail_box_cover', T=T@mat((0, 7340-(ZL0+ZL1)/2, 3.1))); s.bolted(8, [T@mat((a, b+7340-(ZL0+ZL1)/2, 7.2)) for a in (-258, 0, 258) for b in (-255, 0, 255) if a or b], 16); s.many(s.kind('nut_m8_weld', lambda: nut(8), 'zinc_bolt'), [T@mat((a, b+7340-(ZL0+ZL1)/2, -.3), (180, 0, 0)) for a in (-258, 0, 258) for b in (-255, 0, 255) if a or b]); T = facing((XF+3, y, (ZL1+ZU1)/2), OUTW, UP)
        s.put('control_box_door' if y > 0 else 'rail_box_panel', T=T); s.bolted(8, [T@mat((x, z, 3.2)) for z in (-HU/2+16, RZ[2]-(ZL1+ZU1)/2) for x in ((-WC/2+16, 0, WC/2-16) if y < 0 or z < 0 else (-WC/2+16, WC/2-16))], 46)
        if y < 0: T = T0@mat((0, 7770-(ZL0+ZL1)/2, 0)); s.put('casing_number_plate', T=T@mat((-200, 0, 3.1))); s.put(s.part(f'casing_number_{i+1}', number(NO(i)), 'plastic_black'), T=T@mat((-200, 0, 5.8))); s.bolted(6, [T@mat((a-200, b, 5.7)) for a in (-104, 104) for b in (-88, 88)], 12); s.many(s.kind('nut_m6_weld', lambda: nut(6), 'zinc_bolt'), [T@mat((a-200, b, -.1), (180, 0, 0)) for a in (-104, 104) for b in (-88, 88)])
        else: s.label((T@np.array([0, -28, 3.4, 1]))[:3], OUTW, 140, 44); s.put('casing_handle', T=T@mat((300, -28, 3.2)))
    s.put('rail_box_sill', at=(0, 0, RZ[0])); s.put('rail_box_sill', at=(0, 0, RZ[1])); s.put('rail_box_sill', at=(0, 0, RZ[2]))
for i in RN:
    with s.frame(at=(0, CYL[i], 0), cyl=i+1): front(i)
s.part('rail_box_end_sheet', union(xz(poly([(-2760, 7003), (-1214, 7003), (-1214, 8388.8), (-2760, 8388.8)]), 0, 3), *[xz(rrect(470, 1040, 40, (x, 7640)), -6, .1) for x in (-2480, -1980, -1480)], *[bx((-2764+k*1512, 3, 7003), (-2726+k*1512, 41, 8388.8))-bx((-2761+k*1512, 6, 7000), (-2729+k*1512, 38, 8392)) for k in (0, 1)], *[bx((-2730, 3, z), (-1214, 41, z+38)) for z in (7003, 8350)])-union([cyl(44, 200, (-1200, -50, z), 'y') for z in (7235, 7300)]), 'paint_green', 'end wall of the box, notched for the pilot air pipe and the cable duct of the covers')
for (y, q, yc) in ((RAIL['y'][0], 1, CYL[0]-WC-104), (RAIL['split'][0], -1, CYL[6]+WC+104), (RAIL['split'][1], 1, CYL[7]-WC-104), (RAIL['y'][1], -1, CYL[13]+WC+104)) if not ONE else ():
    s.put('rail_box_end_sheet', at=(0, y, 0) if q > 0 else (0, y, 0), rot=(0, 0, 0)) if q > 0 else s.put('rail_box_end_sheet_far' if 'rail_box_end_sheet_far' in s.P else s.part('rail_box_end_sheet_far', solid(*s.P['rail_box_end_sheet'][:2]).mirror((0, 1, 0)), 'paint_green', 'end wall of the box'), at=(0, y, 0))
    T = facing((XF+3, yc, (ZL0+ZL1)/2), OUTW, UP); door(T, 200, 0, False, True); T = facing((XF+3, yc, (ZL1+ZU1)/2), OUTW, UP); s.put('rail_box_panel_end', T=T); s.bolted(8, [T@mat((x, z, 3.2)) for x in (-84, 84) for z in (-HU/2+16, RZ[2]-(ZL1+ZU1)/2)], 46); s.many('nut_m8_weld', [Q for x in (-84, 84) for z in (-HU/2+16, RZ[2]-(ZL1+ZU1)/2) for Q in [T@mat((x, z, -28.4), (180, 0, 0))] if abs(Q[1, 3]-y) < 60]); [s.put('rail_box_bar_end', at=(0, y+q*121.3, z)) for z in RZ]

s.part('rail_box_packing', cut(box(60, 26, 2.1, (0, 0, 0)), [cyl(9, 10, (0, 0, -5), n=10)]), 'steel', 'between the end wall and the beam of the platform over it')
for x, yp in [(x, y) for y in (RAIL['y'][0]+25, RAIL['split'][0]-25, RAIL['split'][1]+25, RAIL['y'][1]-25) for x in (-2600, -2200, -1750, -1400)] if not ONE else (): p_ = (x, yp, 8389.9); s.put('rail_box_packing', at=p_); s.bolted(8, [mat((p_[0], p_[1], 8349.7), (180, 0, 0))], 55); s.port('rail_box_end_sheet_top', (x, p_[1], 8391), UP, 'gallery', 8, 'M8 of the end wall, 13 deep into the beam over it')

# ================================================================ small pipes on every cylinder: sleeve leak pipes, injector leak-off, steam tracing, drains
def tubeline(name, pts, d, r, mt, clips=(), id=None):
    """a small pipe, built once for all cylinders, with block clips given as (distance along, direction to what carries it)"""
    p = bend(pts, r)
    if name not in s.P: s.part(name, sweep(pts, d, r, id or d-3, n=10), mt)
    s.put(name)
    for q, to in clips: a, t = along(p, q); saddleclamp(a, t, to, d, 20)
    return p
s.part('small_union', M.extrude(hexagon(22), 26) ^ lathe([(0, 0), (12, 0), (12.7, 1), (12.7, 24), (11, 26), (0, 26)], 20)-cyl(9, 40, (0, 0, -5), n=10), 'brass')
s.part('tracing_coupling', union(M.extrude(hexagon(23.5), 40).translate((0, 0, -20)), cyl(22, 64, (0, 0, -32), c=2))-cyl(14.4, 70, (0, 0, -35)), 'brass')
_up = aim((0, 0, 0), (-.5, .866, 0))[:3, :3].T@np.array([0, 0, 1.]); _lk = union(M.extrude(hexagon(23.5), 40).translate((0, 0, -20)), cyl(22, 64, (0, 0, -32), c=2))-cyl(10, 20, tuple(_up*3), tuple(_up), n=12)
s.part('leak_tee', _lk-cyl(14.4, 70, (0, 0, -35)), 'brass', 'the leak pipe of one injector runs into the ring'); s.part('leak_elbow', _lk-cyl(14.4, 60, (0, 0, -8)), 'brass', 'first fitting of the ring, closed on the far side')
s.part('drain_funnel', cut(lathe([(0, 0), (20, 0), (20, 40), (52, 90), (52, 120), (0, 120)], 28), lathe([(0, -1), (16, -1), (16, 42), (48, 92), (48, 121), (0, 121)], 28)), 'paint_green')
def small(i):
    for j in range(3):
        p, t = along(HP[j], 95); a = p+np.array(np.cross(t, (0, 1, 0)))*(-70 if np.cross(t, (0, 1, 0))[0] > 0 else 70); y = HY[j]
        tubeline(f'sleeve_leak_pipe_{j+1}', [a, a+np.array([-34, 0, 20]), (-2500-14*j, y-20-(20 if j == 1 else 0), 7815+14*j), (-2500-14*j, -250-14*j, 7815+14*j), (-1985+TK[0], -320-34*j, 7690), (-1985+TK[0], -320-34*j, 7494+TK[2])], 10, 26, 'steel'); s.put('small_union', at=(-1985+TK[0], -320-34*j, 7492+TK[2]))
    ringz, rr = 9150.6, 684      # close over the cover, its clips stand on it, inside the washers of the cover studs
    for k in range(3):
        T = inj_T(k); e = (T@np.array([86.1, 0, 602, 1]))[:3]; a = INJECTOR[k][0]; s.put('small_union', at=tuple(e), to=T[:3, 0]); q = (rr*cos(a), rr*sin(a)); b = e+T[:3, 0]*26
        tubeline(f'injector_leak_pipe_{k+1}', [b, (q[0]*1.0, q[1]*1.0, e[2]+4), (*q, ringz+11.9)], 14, 30, 'copper'); w_ = -1 if a == 270 else 1; s.put('leak_tee' if a == 150 else 'leak_elbow', at=(*q, ringz), to=(-sin(a)*w_, cos(a)*w_, 0))
    A = [(rr*cos(a), rr*sin(a), ringz) for a in np.linspace(32, 178, 38)]; C_ = [(rr*cos(a), rr*sin(a), ringz) for a in np.linspace(268, 184, 22)]
    for nm, L, more in (('injector_leak_ring_a', A, 31), ('injector_leak_ring_b', C_, -31)):
        # the part on the cover ends in a union below its edge: that is undone and the ring goes up with the cover
        L = L+[(-690, more, ringz), (-824, more, ringz), (-850, more, 9120), (-850, more, 9000)]; D = [(-850, more, 8999.6), (-850, more, 8330), (-1240, -376+more, 8230), (-1240, -376+more, 7000), (-1700, -330+more, 6860), (-1700, -330+more, 6746)]      # ends 14 over the rim of the funnel: a leak is seen, and the pipe comes off sideways
        s.put('tracing_coupling', at=(-850, more, 8999.8)); arc = rr*math.radians(146 if nm.endswith('a') else 84)
        for n_, W, qs in ((nm, L, [rr*math.radians(x) for x in ((82-32, 126-32) if nm.endswith('a') else (268-260, 268-225))]+[arc+60]), (nm.replace('ring', 'drop'), D, None)):      # on the cover the clips keep clear of the eight places where a stud jack stands
            p = bend(W, 60)
            if n_ not in s.P: s.part(n_, sweep(W, 14, 60, 11, n=10)-cyl(9, 14, (rr*cos(150), rr*sin(150), ringz+2), n=10), 'copper')
            s.put(n_); T_ = float(np.linalg.norm(np.diff(p, axis=0), axis=1).sum())
            for q in qs or (): a, t = along(p, q); saddleclamp(a, t, (0, 0, -1) if abs(t[2]) < .7 else (1, 0, 0), 14, 20)
    for k, (x0, x1, z1) in enumerate(((-1526, -1590, 7534), (-1554, -1630, 7534))):
      with s.frame(at=SH):
        L = [(x0, -826, 7650), (x0, -330, 7650), (x1, -200, z1), (x1, 140, z1), (x0, 235, 7650), (x0, 826, 7650)]; p = tubeline(f'heating_pipe_{k+1}', L, 18, 60, 'copper', id=14)
      s.put('tracing_coupling', at=(x0+SH[0], 840, 7650+SH[2]), to=YP) if i not in (6, 13) else None
    for y in (-700, -530, 540, 700): 
        T = mat((0, y, 0)); once('heating_pipe_clip', lambda: cut(union(bx((-1572, -12, 7636), (-1508, 12, 7664), 1), bx((-1545, -4, 7660), (-1535, 4, 7832), 0), cyl(FROD+8, 24, (-1610, -12, 7880), 'y', n=96), box(22, 24, 24, (-1610, 0, 7880+FROD/2+13), 1)), [cyl(18.4/cos(180/14), 40, (x, -20, 7650), 'y', n=14) for x in (-1526, -1554)]+[cyl(FROD+.5, 40, (-1610, -20, 7880), 'y', n=96), box(2.5, 30, 40, (-1610, 0, 7880+FROD/2+13))]), 'galv', at=(SH[0], y, SH[2])); B(6, 28, [(FR[0]+11.2, y, FR[1]+FROD/2+16)], INW)
    tubeline('tank_drain_pipe', [(-1985+TK[0], -440, 7289.8+TK[2]), (-1985+TK[0], -440, 6830), (-1820, -440, 6740), (-1820, -440, 6640)], 26, 60, 'steel')
    s.port('leak_oil_from_tank', (-1820, -440, 6640), DN, 'pipes', 26, 'drain of the leak tank, clean fuel, down into the clean leakage main at (-1820, 6560)')
    s.put('drain_funnel', at=(-1700, -330, 6612)); s.port('leak_oil_from_injectors', (-1700, -330, 6612), DN, 'pipes', 40, 'foot of the drain funnel to the leak drain main')
ZY = 9262
_q = curve_at = max((on_z(HP[j], ZY) for j in range(3))); _a = 90-math.degrees(math.atan2(960, 290)); _n, _t = np.array([cos(_a), -sin(_a)]), np.array([sin(_a), cos(_a)]); YK = np.array([_q, ZY])+_n*45.2; _b = YK+_n*7.4
s.part('hp_yoke_arm', cut(union(xz(poly([(-818, 9135), (-700, 9135), (-700, 9149), (-812, 9149), tuple(_b+_t*24), tuple(_b-_t*24)]), -6, 6, 1), bx((-818, -34, 9134.6), (-700, 34, 9148), 2)), [cyl(18, 40, (x, y, 9130), n=10) for x in (-745,) for y in (-20, 20)]), 'paint_green')
s.part('hp_yoke_bar', bx((-7, -390, -24), (7, 420, 24), 2), 'paint_green', 'stands square to the pipes, which lean here')
def yoke():
    for y in (-105, 105): s.put('hp_yoke_arm', at=(0, y, 0)); B(16, 30, [(-745, y+q, 9148) for q in (-20, 20)], UP)
    s.put('hp_yoke_bar', at=(YK[0], 0, YK[1]), rot=(0, _a, 0))
    for j in range(3): p = HP[j]; k = int(np.argmax(p[:, 2] > ZY)); f = (ZY-p[k-1, 2])/(p[k, 2]-p[k-1, 2]); q = p[k-1]+f*(p[k]-p[k-1]); saddleclamp(q, (p[k]-p[k-1])/np.linalg.norm(p[k]-p[k-1]), INW, HPD, 50)
for i in RN:
    with s.frame(at=(0, CYL[i], 0), cyl=i+1): small(i); yoke()

# ================================================================ fuel in and out, safety valves on the end blocks, emergency stop, steam tracing
F80 = dict(od=200, pcd=160, n=8, d=20, t=20)                                          # DN80 as the maker's connections 31 and 32
def at_port(p, to, od, f, material):
    """my flange, gasket and bolts at a flange of `pipes`: a full joint without the other owner's flange"""
    k = len(s.I); s.joint(p, to, od, f, material=material); assert s.I[k+2][0] == s.I[k][0]; del s.I[k+2]
    for i in range(k+2, k+2+f['n']): s.I[i] = (s.I[i][0], s.I[i][1]@mat((0, 0, 1.6)), *s.I[i][2:])      # the heads on the back of that flange, over its raised face
for nm, (x, z), y, zp, xp in (('in', HS, 8900, 3445, -3520), ('out', HR_, 9075, 3445, -3360)):
    s.put(s.part(f'fuel_{nm}_pipe', sweep([(x, 9240, z), (x, y, z), (x, y, zp), (xp, y, zp)], 88.9, 130, 80, n=28), 'steel')); s.put(s.kind('flange_89_226', lambda: flange(F116['od'], 88.9, F116['t'], F116['pcd'], F116['n'], F116['d']), 'steel'), at=(x, 9241.5, z), to=YP); at_port((xp, y, zp), OUTW, 88.9, F80, 'steel')
    s.port('fuel_supply' if nm == 'in' else 'fuel_return', (xp, y, zp), OUTW, 'pipes', 80, f"heavy fuel {nm}: DN80, flange 200 / 160, 8 x M20, facing outboard; the maker's connection stands at X {-4860 if nm == 'in' else -4710}; bolts are mine")
    s.put(s.part(f'fuel_{nm}_cladding', union(sweep([(x, y, z-200), (x, y, zp), (-3240, y, zp)], 150, 130, 90, n=28)), 'cladding', 'lagged in bright sheet'))
s.part('safety_valve', engrave(engrave(cut(union(box(110, 110, 100, (0, 0, 50), 6), cyl(84, 130, (0, 0, 99), c=5), M.extrude(hexagon(62), 34).translate((0, 0, 229)), cyl(26, 40, (0, 0, 262), c=2), cyl(60, 50, (54, 0, 50), 'x', c=3)), [cyl(34, 60, (0, 0, -5)), cyl(30, 80, (30, 0, 50), 'x')]), 'IN', 14, (0, -55, 24), (0, -1, 0), (0, 0, 1)), 'OUT', 14, (84-55-6, -55, 50), (0, -1, 0), (0, 0, 1)), 'steel'); s.part('valve_seal_wire', sweep([(0, -31, 240), (22, -36, 244), (40, 0, 250), (20, 38, 246), (0, 34, 240)], 2.5, 10, n=6), 'steel')
SV_AT = []
for k, (y, q) in enumerate(((YA_, 1), (YB_, -1))):
    for (x, z), nm in ((FR, 'fuel'), (SR, 'servo')):
        T = mat((x, y, z+168.4), (0, 0, 180 if nm == 'fuel' else 180)); s.put('safety_valve', T=T); s.put('valve_seal_wire', T=T); s.bolted(12, [T@mat((a*44, b*44, 100.2)) for a in PM for b in PM], 130, 'black_bolt', 'cap')
s.part('relief_union_nut', M.extrude(hexagon(64), 34)-cyl(38.4, 40, (0, 0, -2)), 'steel')
for k, y in enumerate((YA_, YB_)):
    q = -1 if k == 0 else 1; z = FR[1]+218.4
    for x in (FR[0], SR[0]): s.put('relief_union_nut', at=(x-104.4, y, z), to=OUTW)
    s.put(s.part(f'servo_relief_pipe_{k+1}', sweep([(SR[0]-106, y, z), (RR[0], y, z), (RR[0], y+q*430, z-60), (RR[0], y+q*430, RR[1]+70)], 38, 70, 32, n=16), 'steel', 'what the safety valve lets go falls into the common return'))
    s.put(s.part(f'fuel_relief_pipe_{k+1}', sweep([(FR[0]-106, y, z), (-2520, y, z), (-2520, y, 6300)], 38, 70, 32, n=16), 'steel', 'fuel let go by the safety valve, to the leakage pipe'))
    s.port('fuel_relief_drain', (-2520, y, 6300), DN, 'pipes', 38, 'what the safety valve of the fuel rail lets go: plain pipe end 38 x 3, to the clean leakage main')
s.part('shutdown_pilot_valve', cut(union(box(64, 44, 74, (0, 22, 0), 3), cyl(20, 12, (0, 24, 36.5)), cyl(48, 66, (0, 24, 44), c=3), box(22, 26, 30, (34, 24, 78), 2)), []), 'black_bolt', 'the emergency stop: opens the relief of the fuel rail'); s.put('shutdown_pilot_valve', T=mat((FR[0], YA_+55.2, FR[1]+218.4))); s.bolted(8, [mat((FR[0], YA_+55.2, FR[1]+218.4))@aim((g*23, 44.2, h*26), YP) for g in PM for h in PM], 62, head='cap'); s.put('cable_gland', at=(FR[0]+45.2, YA_+79.2, FR[1]+296.4), to=INW)
s.port('fuel_shutdown_valve', (FR[0]+78, YA_+79.2, FR[1]+296.4), INW, 'wiring', 10, 'solenoid of the emergency stop on the fuel rail')
# steam tracing: each half has its own loop, in and out at its outer end, turned round at the gear bay
s.part('heating_return_bend', sweep([(-1526, 0, 7650), (-1526, 30, 7650), (-1554, 30, 7650), (-1554, 0, 7650)], 18, 13.9, 14, n=12), 'copper')
with s.frame(at=SH):
    s.put('heating_return_bend', at=(0, CYL[6]+826.2, 0)); s.put('heating_return_bend', T=mat((-3080, CYL[7]-826.2, 0), (0, 0, 180)))
    for k, x in enumerate((-1526, -1554)):
        for y, u in ((CYL[0]-826, YM), (CYL[13]+826, YP)): s.port(f'heating_{"in" if k == 0 else "out"}', (x, y, 7650), u, 'pipes', 18, 'steam tracing of one half of the rail unit, plain tube end 18; the end wall of the box is cut where your pipe passes')
        s.put('tracing_coupling', at=(x, CYL[6]+826, 7650), to=YP); s.put('tracing_coupling', at=(x, CYL[7]-826, 7650), to=YP)

def recentre():
    """parts modelled in place get their own middle as origin, so that boxes, cuts and exploded views find them"""
    D = {}
    for k, (v, f, m, n) in s.P.items():
        lo, hi = v.min(0), v.max(0)
        if np.any(lo > 5) or np.any(hi < -5): c = (lo+hi)/2; D[k] = mat(tuple(float(q) for q in c)); s.P[k] = (v-c, f, m, n)
    s.I[:] = [(a, T@D[a] if a in D else T, c) for a, T, c in s.I]
recentre()
from seats import let_in
if __name__ == '__main__':
    let_in(s, [
        (r'pump_casing|wheel_duct|servo_gear_casing', r'nut_m20_b|washer_m20|low_header_seat', .3, 'hull'), (r'pump_casing', r'actuator_stand', .3, 'hull'), (r'wheel_duct', r'stud_m20_\d+_82', .5, 'hull'), (r'fuel_pump_housing|pump_foot', 'pump_stud_m24', .5, 'hull'), (r'pump_casing', 'pump_stud_m24', .05, 'hull'), (r'casing_end_cover', 'hex_m12_34', .5, 'hull'),
        (r'servo_pump_end', r'data_plate_60x30|rivet_5|servo_actuator', .2, 'hull'), (r'servo_port_flange|servo_port_blank', 'cap_m16_50', .3, 'hull'), (r'valve_control_body', 'cap_m16_100', .4, 'hull'), (r'vcu_saddle', 'hex_m30_96', .5, 'out'), (r'supply_bracket|servo_end_support', 'hex_m24_60', .5, 'out'), (r'cable_gland', r'rail_unit_bus_cable_\d+', 0, 'true'), (r'valve_body_\d+', r'gasket_(76|114)_\d+', 0, 'hull'), (r'fuel_pump_spring', 'spring_plate', 0, 'hull'),
        (r'tube_nut', 'return_tube', 0, 'true'), (r'small_union', r'(injector_leak|sleeve_leak)_pipe_\d', 0, 'true'), (r'hp_collar|hp_joint_nut', r'hp_pipe_\d', 0, 'true'), (r'fuel_rail', 'leak_union', 0, 'hull'), (r'leak_tank', 'level_float', .5, 'hull'), (r'heating_pipe_clip', r'heating_pipe_\d', 0, 'true'), (r'saddle_(strap|block)_14_20', r'injector_leak_(ring|drop)_[ab]', 0, 'true'),
        (r'icu_strap|injection_control_body', r'nut_m33|washer_m33|nut_m30_b', 1, 'hull'), (r'rail_cap', r'washer_m30|nut_m30_b', 1, 'hull'), (r'rail_stand', 'hex_m20_50', .3, 'out'), (r'rail_box_door(_end)?', 'casing_latch', .3, 'true'), (r'rail_box_end_sheet(_far)?', r'casing_latch', .4, 'hull'), (r'rail_box_end_sheet(_far)?', r'casing_hinge_strap', 0, 'true'), (r'common_return_\d', r'(injection_servo|valve_control)_return_pipe|servo_relief_pipe_\d', 0, 'true'), (r'fuel_low_header_in', r'pump_feed_pipe_\w+', 0, 'true'), (r'fuel_pump_top', r'pump_delivery_pipe_\w+', 0, 'true'), (r'control_oil_suction_main', r'control_pump_suction_\d', 0, 'true'), (r'control_oil_riser', r'control_oil_(joiner|riser_branch)', 0, 'true'), (r'injection_control_body', r'port_plug_m20|rail_valve_block|rail_valve_coil', .3, 'hull'), (r'valve_control_body', r'rail_valve_block|rail_valve_coil', .3, 'hull'), (r'vcu_saddle', 'vcu_feed_ring', .1, 'hull'), (r'servo_rail', 'vcu_feed_ring', .1, 'hull'),
        (r'fuel_pump_top', r'delivery_union', .3, 'hull'), (r'fuel_pump_housing', r'nut_m24_b|washer_m24|pump_feed_flange', .3, 'hull'), (r'delivery_union', r'pump_delivery_pipe_\w+', 0, 'true'), (r'fuel_collector', 'delivery_union', .1, 'hull'), (r'relief_union_nut', r'(fuel|servo)_relief_pipe_\d', 0, 'true'),
        (r'quantity_actuator', 'rack_turnbuckle', 1, 'hull'), (r'fuel_pump_control_sleeve', 'fuel_pump_rack', .3, 'hull'), (r'casing_hinge_strap|casing_hinge', 'casing_hinge_pin', 0, 'hull'), (r'rail_box_door(_end)?', 'casing_handle', 0, 'true'),
        (r'hp_end_block', 'cap_m14_34', .3, 'hull'), (r'arch_joint_flange', 'nut_m20_b', .3, 'hull'), (r'tracing_coupling', r'heating_(pipe_\d|return_bend)', 0, 'true'), (r'control_box', 'cable_gland', .3, 'hull'), (r'arch_lagging_\d+_\d', r'arch_tie_clamp', 2, 'hull')])
    for nm, p, d, L in (('control_oil_riser', (xd, YC[0], ZH_), 34, 40), ('control_oil_riser', (xd, YE[0], ZH_-40), 34, 40)):      # branches of the same bore as the pipe: drilled through its wall
        J = [i for i in s.I if i[0] == nm]; assert len(J) == 1, nm; v, f, mt, nt = s.P[nm][:4]; b = solid(v, f)-cyl(d, L, p, n=20).transform(np.linalg.inv(J[0][1])[:3]); me = b.to_mesh(); s.P[nm] = (np.asarray(me.vert_properties)[:, :3].astype(np.float32), np.asarray(me.tri_verts), mt, nt)
    # holes for sensors of the maker's alarm list: the gauges are `wiring`'s, the places are chosen here on straight, free lengths
    PTS = [('PT2041A', r'rail_end_block_servo.*', (-1574, 11045, 7800), (1, 0, 0), 50, 'servo oil pressure in the free-end half of the rail'), ('PT2042A', r'rail_end_block_servo.*', (-1574, 11705, 7800), (1, 0, 0), 50, 'servo oil pressure in the driving-end half of the rail'),
           ('PT2051A', r'servo_oil_filtered.*', (-1620.2, 12100, 4535.3), (.866, 0, -.5), 16, 'servo oil at the pump inlet, pressure'), ('PT2083A', 'control_oil_riser', (-2654, 8159, 6524), (-1, 0, 0), 12, 'control oil riser, pressure'), ('PT3421A', 'fuel_in_pipe', (-3360, 8900, 3489.4), (0, 0, 1), 10, 'fuel at the supply unit, pressure')]
    for n, _, p, u, L, w in PTS: s.port(n, p, u, 'wiring', 8, w+': hole 8, outer face here')
    pierce(s, [(k, p, u, 8, L) for _, k, p, u, L, _ in PTS])
    if 'dry' in sys.argv: sys.exit()
    s.drill(skip=('nut_*', 'cable*', '*_cable_*', '*hose*')); s.save()
