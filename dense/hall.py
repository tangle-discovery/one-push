"""The engine room round her: bulkheads, flats, pumps, coolers, tanks, switchboards, pipes, trays, ducts, crane and lamps. Not part of the engine and never counted with it. Millimetres, frame of layout.py.  python dense/hall.py -> out/hall.npz, out/hall_lights.json"""
from kit import *; from layout import *
YA0, YB0 = -9600, 31500
UPY = [y+TC_GAS_OUT['y'] for y in TC_Y]; GP = [(b-a, max(2, round((b-a)/3053.6))) for a, b in zip(UPY, UPY[1:])]; ROOF_Y = [UPY[0]-1526.7-3053.6*k for k in range(5, -1, -1)]+[a+g*(j+.5)/n for a, (g, n) in zip(UPY, GP) for j in range(n)]+[UPY[-1]+1526.7+3053.6*k for k in range(9)]; ROOF_Y = [round(y, 1) for y in ROOF_Y if YA0+200 < y < YB0-200]      # roof beams stand clear of the uptakes
UPX = 5500; TC_TOP = 12600                           # the uptakes go up through the roof here; upper face of the turbochargers' uptake flange
EX, FX = 6900, -6000; F1, F2 = GAL_FUEL[0][0], 7900      # inner edges of the flats beside her, clear of the stair bays; the lower flat lies level with her lower platform
HOOK = 13000                                          # highest hook. Published: a piston with its rod needs the hook 12950 above the shaft (RT-flex96C-B Marine Installation Manual, 18.1.5, drawing 107.340.675, p. 18-7), the liner 12634, a cover with its valve 12575, a valve 12365; crane 11.5 t at least
import random; random.seed(4); R_ = random.random
RWY = [min(ROOF_Y, key=lambda q: abs(q-(t_-1590))) for t_ in TC_Y]                      # the roof beam over the place where a turbocharger's cartridge hangs once it is drawn out: its hoist beam is under that one
RWE = [min(ROOF_Y, key=lambda q: abs(q-(t_+1640))) for t_ in TC_Y]; s = Sub('hall'); X0, X1, YA, YB, ZF, ZT = -9200, 12200, -9600, 31500, FLOOR_PLATES, 17700; LIGHTS = []
K = s.kind
_valve, _gauge = s.valve, s.gauge
def valve_(at, along, od, *a, **k):
    """the valve of the kit, with the holes its spindle needs in bonnet and handwheel"""
    n = f'{od:g}'; H = od*.75+20; d_ = .18*od+6.6
    K(f'valve_bonnet_{n}', lambda: cut(union(cyl(1.75*od, .14*od+6, (0, 0, 0), 'x'), cyl(.55*od+10, .9*od, (0, 0, 0), 'x'), box(.95*od, .16*od+6, .22*od+6, (1.25*od, .3*od, 0)), box(.95*od, .16*od+6, .22*od+6, (1.25*od, -.3*od, 0)), cyl(.75*od, .14*od+6, (1.7*od, 0, 0), 'x')), cyl(d_, od, (.905*od, 0, 0), 'x')).translate((H, 0, 0)), 'cast_paint')
    K(f'handwheel_{n}', lambda: cut(handwheel(2*(.75*od+45)).rotate((0, 90, 0)).translate((H+2.1*od, 0, 0)), cyl(d_, 2*od, (H+1.6*od, 0, 0), 'x')), 'paint_red'); return _valve(at, along, od, *a, **k)
def gauge_(at, face, d=100):
    """the gauge of the kit, with the hole its stem needs in the case"""
    K(f'gauge_case_{d:g}', lambda: cut(lathe([(0, 0), (d/2, 0), (d/2, .33*d), (d/2+.05*d, .33*d), (d/2+.05*d, .4*d), (d/2-.04*d, .4*d), (d/2-.04*d, .30*d), (0, .30*d)]), cyl(.14*d+.6, .3*d, (0, -.7*d, .15*d), 'y')), 'stainless'); return _gauge(at, face, d)
s.valve, s.gauge = valve_, gauge_
# ---------------------------------------------------------------- where things stand
class Room:
    """boxes of what stands in the room so far, to find a free place for what people put down"""
    n = 0; lo = np.zeros((0, 3)); hi = np.zeros((0, 3)); B = {}
def free(lo, hi, but=()):
    q = s.I[Room.n:]; Room.n = len(s.I); a, b = [], []
    for k, T, *_ in q:
        if k.startswith(('floor_plate', 'grating', 'wall_plate', 'end_plate', 'wall_seam', 'roof')): continue
        if k not in Room.B: v = s.P[k][0]; Room.B[k] = v.min(0), v.max(0)
        l, h = Room.B[k]; c, e = T[:3, :3]@((l+h)/2)+T[:3, 3], np.abs(T[:3, :3])@((h-l)/2); a.append(c-e); b.append(c+e)
    if a: Room.lo, Room.hi = np.vstack([Room.lo, a]), np.vstack([Room.hi, b])
    return not ((Room.lo < np.array(hi, float)).all(1) & (Room.hi > np.array(lo, float)).all(1)).any()
def rods(x, y, z, top, name='hang'):
    """a threaded hanger rod of 10 from z up to what carries it, a nut at its foot"""
    L = round(top-z, 1); s.put(K(f'{name}_rod_{L:.1f}', lambda: cyl(10, L, n=8), 'zinc_bolt'), at=(x, y, z)) if L > 5 else None
# ---------------------------------------------------------------- fittings
def tube_lamp(at, face=(0, 0, -1), along='y', w=1.0, top=None):
    """two-tube fitting 1.25 m long, its light looking along `face`"""
    T = aim(at, face, 0 if along == 'bar' else 90)
    b = K('lamp_body', lambda: cut(hull(box(150, 1260, 20, (0, 0, -45)), box(210, 1260, 24, (0, 0, -8))), box(186, 1236, 20, (0, 0, 6))), 'paint_white'); s.put(b, T=T)
    for x in (-52, 52): s.put(K('lamp_tube', lambda: cyl(26, 1232, (0, -616, 9.2), 'y'), 'lamp_glow'), T=T@mat((x, 0, 0)))
    for y in (-1, 1): s.put(K('lamp_end', lambda: box(196, 34, 44, (0, 0, 8), 6), 'plastic_black'), T=T@mat((0, y*647.3, 0))); s.put(K('lamp_hanger', lambda: union(box(40, 5, 57.5, (0, 0, -83.8)), box(40, 60, 5, (0, 0, -110))), 'galv'), T=T@mat((0, y*420, 0))); p_ = T@np.array([0, y*420, -112.7-5*math.sqrt(max(0, 1-T[2, 2]**2)), 1]); rods(*p_[:3], top) if top is not None else None
    LIGHTS.append(dict(at=[float(x) for x in T[:3, 3]+T[:3, 2]*36], to=[float(x) for x in T[:3, 2]], y=[float(x) for x in T[:3, 1]], size=[170, 1200], w=w))
def flood(at, to, w=1.0):
    T = aim(at, np.array(to, float)-np.array(at, float)); s.put(K('flood_case', lambda: cut(hull(box(260, 200, 30, (0, 0, -90)), box(360, 280, 20, (0, 0, -8))), box(330, 250, 30, (0, 0, 4))), 'cast'), T=T); s.put(K('flood_led', lambda: box(320, 240, 6, (0, 0, -7.8)), 'lamp_glow'), T=T)
    for k in range(-5, 6): s.put(K('flood_fin', lambda: box(5, 190, 60, (0, 0, -135.2)), 'cast'), T=T@mat((k*22, 0, 0)))
    LIGHTS.append(dict(at=[float(x) for x in T[:3, 3]+T[:3, 2]*25], to=[float(x) for x in T[:3, 2]], y=[float(x) for x in T[:3, 1]], size=[320, 240], w=w, flood=1))
def bulk_lamp(at, face):
    T = aim(at, face); s.put(K('well_glass_base', lambda: cyl(190, 60, c=6), 'cast_paint'), T=T); s.put(K('well_glass_bulb', lambda: hull(cyl(110, 40, (0, 0, 60)), sphere(104, (0, 0, 130))), 'lamp_glow'), T=T)
    s.put(K('well_glass_cage', lambda: union(*[sweep([(72*cos(a), 72*sin(a), 60.3), (74*cos(a), 74*sin(a), 140), (30*cos(a), 30*sin(a), 200), (0, 0, 206)], 7, 25, n=6) for a in range(0, 360, 60)], tube(156, 142, 8, (0, 0, 118))), 'galv'), T=T); LIGHTS.append(dict(at=[float(x) for x in T[:3, 3]+T[:3, 2]*150], point=1, w=1.0))
RAILPOST = set()
def rail(p, q, foot=True, t0=0):
    p, q = np.array(p, float), np.array(q, float); L = np.linalg.norm(q-p); d = (q-p)/L; n = max(1, round(L/1300))
    for z, D in ((1050, 42), (550, 27)): s.put(K(f'rail_{D}_{L:.0f}', lambda: cyl(D, L-48, (0, 0, 24), n=12), 'paint_yellow'), at=p+[0, 0, z], to=d)
    a = math.degrees(math.atan2(-d[0], d[1]))
    for i in range(n+1):
        q = p+d*(L*i/n); key = tuple(np.round(q/30).astype(int))
        if key in RAILPOST: continue
        RAILPOST.add(key); s.put(K('rail_post', lambda: union(cyl(48, 1030, n=14), box(90, 90, 10, (0, 0, 5), 1), hull(cyl(48, 4, (0, 0, 1020), n=14), box(44, 44, 4, (0, 0, 1047))))-cyl(42.6, 60, (0, -30, 1050), 'y', n=12)-cyl(27.6, 60, (0, -30, 550), 'y', n=12), 'paint_yellow'), at=(*q[:2], q[2]+.2), rot=(0, 0, a))
    if foot: T = np.eye(4); T[:3, 1] = d; T[:3, 0] = np.cross(d, (0, 0, 1)); T[:3, 3] = p; s.put(K(f'toe_{L-t0:.0f}', lambda: box(6, L-t0, 100, (27.3, (L+t0)/2, 60.6)), 'paint_yellow'), T=T)
def grating(x0, x1, y0, y1, z):
    """panels a metre wide: bearing bars 30x4 at 41, rods at 100, frame"""
    W = x1-x0; n = max(1, round((y1-y0)/1000)); d = (y1-y0)/n
    def mk(): b = [box(W-6, 4, 30, (W/2, 20+41*i, -15)) for i in range(int((d-20)/41))]+[box(6, d-8, 8, (50+100*i, d/2, -4)) for i in range(int((W-60)/100)+1)]+[box(6, d-8, 32, (q, d/2, -16)) for q in (6, W-6)]; return union(b)
    k = K(f'grating_{W:.0f}_{d:.0f}', mk, 'galv')
    for i in range(n): s.put(k, at=(x0, y0+i*d, z))
def ibeam(L, h=300, w=150, t=12): return union(box(w, L, t, (0, L/2, t/2)), box(w, L, t, (0, L/2, h-t/2)), box(t*.8, L, h-t, (0, L/2, h/2)))
def stairs(x, y, z0, z1, w=750, run=.72, sgn=1):
    H = z1-z0; L = H*run; n = round(H/215); a = np.array([x, y, z0], float)
    for k in (0, w): s.put(K(f'stringer_{H:.0f}', lambda: yz([(40*L/(H-120), .3), (0, .3), (0, 160), (L, H+40), (L, H-160)], -5, 5), 'paint_grey'), at=a+[k, 0, 0], rot=(0, 0, 0 if sgn > 0 else 180)); 
    for i in range(1, n): s.put(K(f'tread_{w}', lambda: union(*[box(w-12, 4, 28, (0, 18+33*j, 0)) for j in range(7)], *[box(5, 230, 28, (q*(w/2-8), 115, 0)) for q in (-1, 0, 1)]), 'galv'), at=a+[w/2, sgn*(L*i/n-110), H*i/n-14], rot=(0, 0, 0 if sgn > 0 else 180))
    for k in (0, w):
        for z in (950, 500): s.put(K(f'stair_rail_{H:.0f}', lambda: cyl(38, math.hypot(L, H), n=12), 'paint_yellow'), at=a+[k-22.3 if k == 0 else k+22.3, 0, z], to=(0, sgn*L, H))
        for f in (.03, .36, .69, .98): s.put(K('stair_post', lambda: cyl(34, 950, n=12)-union(*[cyl(38.6, 200, (0, 0, -100), n=12).rotate((-math.degrees(math.atan2(L, H)), 0, 0)).translate((0, 0, z_)) for z_ in (500, 950)])-box(60, 60, 60, (0, 0, 965)).translate((0, 0, 0)), 'paint_yellow'), at=a+[k-22.3 if k == 0 else k+22.3, sgn*L*f, H*f], rot=(0, 0, 0 if sgn > 0 else 180))
DOORS = {'YB': [(1500, F2), (-7400, F2), (9800, F2), (-7600, F1)], X1: [(13000, F2)], X0: [(22600, F2)]}
RL_ = list(np.arange(X0+1400, X1-600, 1400))                                             # beams along the roof, clear of the uptakes
def spans(w, q, half=600):
    """a stiffener at q of wall w: its lengths above and below the doors it would cross"""
    z = ZF; o = []
    for c, z0 in sorted(DOORS.get(w, []), key=lambda e: e[1]):
        if abs(c-q) < half: o.append((z, z0)); z = z0+2480
    return o+[(z, ZT if w in ('YA', 'YB') and not any(abs(q-r) < 156 for r in RL_) else ZT-270.6 if w in ('YA', 'YB') else ZT-621 if any(abs(q-r) < 225 for r in ROOF_Y) else ZT)]      # short of the roof beams, which lie on the web frames they meet
WALL = {'YA': [], 'YB': []}                                                           # what goes through the end walls: (x, z, width, height or 0 when round); the stiffeners are cut round it
IN_A, IN_B = YA+5.5, YB-5.5                                                          # the inner faces of the end walls, half a millimetre off
def through(x, z, od, end):
    """a pipe leaves the room: it stops in the plate of the end wall, inside a collar welded round it"""
    WALL[end].append((x, z, od, 0)); s.put(K(f'wall_collar_{od}', lambda: tube(od+60, od+1, 12, c=1), 'paint_white'), at=(x, IN_A-.3 if end == 'YA' else IN_B+.3, z), to=(0, 1 if end == 'YA' else -1, 0))
def stiff_wall(x, face):
    """long bulkhead at X=x, stiffeners on the side `face`"""
    n = 11; L = (YB-YA)/n
    for i in range(n):
        for z0, z1 in ((ZF, 3300), (3300, 8400), (8400, ZT)): H = z1-z0; s.put(K(f'wall_plate_{H:.0f}', lambda: box(10, L-4, H-4, (0, L/2, H/2), 1), 'paint_white'), at=(x, YA+i*L, z0)); i and s.put(K(f'wall_seam_{H:.0f}', lambda: box(6, 14, H, (face*8.2, 0, H/2)), 'paint_white'), at=(x, YA+i*L, z0))
    for i, y in enumerate(np.arange(YA+350, YB-200, 700)):
        for z0, z1 in spans(x, y):
            H = z1-z0
            if i % 4 == 0 and i: s.put(K(f'web_frame_{H:.0f}_{face}', lambda: union(box(414.8, 12, H, (face*212.6, 0, H/2)), box(14, 180, H, (face*427, 0, H/2))), 'paint_white'), at=(x, y, z0))
            else: s.put(K(f'bulb_flat_{H:.0f}_{face}', lambda: union(box(144.8, 10, H, (face*77.6, 0, H/2)), cyl(28, H, (face*146, 6, 0), n=10)), 'paint_white'), at=(x, y, z0))
def end_wall(y, face):
    n = 8; L = (X1-X0)/n
    for i in range(n):
        for z0, z1 in ((ZF, 3300), (3300, 8400), (8400, ZT)): H = z1-z0; e_ = 1 if i == 0 else -1 if i == n-1 else 0; s.put(K(f'end_plate_{H:.0f}'+{0: '', 1: '_first', -1: '_last'}[e_], lambda: box(L-4-4*abs(e_), 10, H-4, (L/2+2*e_, 0, H/2), 1), 'paint_white'), at=(X0+i*L, y, z0))                       # the corner plates end beside the long bulkhead
    for i, x in enumerate(np.arange(X0+350, X1-200, 700)):
        for z0, z1 in spans('YB' if face < 0 else 'YA', x):
            H = z1-z0; web = i % 4 == 0; h = tuple((round(a-x, 1), round(b-z0, 1), w_, h_) for a, b, w_, h_ in WALL['YB' if face < 0 else 'YA'] if abs(a-x) < w_/2+(105 if web else 62) and z0-w_ < b < z1+w_)
            s.put(K(f'end_stiff_{web}_{H:.0f}_{face}_{h}', lambda: cut(union(box(12, 414.8, H, (0, face*212.6, H/2)), box(180, 14, H, (0, face*427, H/2))) if web else union(box(10, 144.8, H, (0, face*77.6, H/2)), cyl(28, H, (6, face*146, 0), n=10)), [cyl(w_+100, 999, (a, -499, b), 'y') if not h_ else box(w_+40, 999, h_+40, (a, 0, b)) for a, b, w_, h_ in h]), 'paint_white', f'end_stiff_{web}_{H:.0f}_{len(s.P)}'), at=(x, y, z0))
# ---------------------------------------------------------------- machinery
def motor(d=420, L=640, side=1):
    """fan-cooled motor, shaft up +Z, foot at Z=0"""
    k = f'{d}_{L}'
    s.put(K(f'motor_case_{k}', lambda: union(cyl(d, L, c=8), *[box(d*.10, 5, L*.80, ((d/2+d*.04)*cos(a), (d/2+d*.04)*sin(a), L/2)).rotate((0, 0, 0)) if False else box(d*.11, 5, L*.80, (d/2+d*.045, 0, L/2)).rotate((0, 0, a)) for a in range(0, 360, 12)]), 'paint_green')); s.put(K(f'motor_fan_cover_{k}', lambda: cut(union(cyl(d*1.10, L*.22, c=10), cyl(d*1.02, L*.05, (0, 0, L*.22), c=5)), [box(d*.8, 9, 60, (0, q*24, L*.27)) for q in range(-7, 8)]), 'paint_green'), at=(0, 0, L))
    s.put(K(f'motor_box_{k}', lambda: box(d*.34, d*.42, d*.42, (d*.7703, 0, L*.45), 10), 'paint_green'), rot=(0, 0, 0 if side > 0 else 180)); s.bolted(10, [mat(rot=(0, 0, 0 if side > 0 else 180))@mat((d*.9405, y*d*.16, L*.45+z*d*.16), (0, 90, 0)) for y in (-1, 1) for z in (-1, 1)]); s.put(K(f'motor_flange_{k}', lambda: cyl(d*1.25, 30, (0, 0, -30), c=4), 'paint_green')); s.bolted(16, ring(8, d*.56, 0, 22.5)); s.label((d*.53*cos(90), d*.5967+.5, L*.5), (0, 1, 0), 120, 70)
def pump(at, yaw=0, od=219, h=1500):
    """upright centrifugal pump, motor on top, suction and delivery with valves and gauges"""
    with s.frame(at=at, rot=(0, 0, yaw)):
        k = f'{od}'; s.put(K(f'pump_foot_{k}', lambda: union(box(3.4*od, 3.0*od, 40, (0, 0, 20), 4), *[box(24, 2.4*od, 210, (x*1.2*od, 0, 144.9), 2) for x in (-1, 1)]), 'paint_grey')); s.bolted(20, [mat((x*1.5*od, y*1.3*od, 40)) for x in (-1, 1) for y in (-1, 1)])
        s.put(K(f'pump_volute_{k}', lambda: union(lathe([(0, 250), (1.15*od, 250), (1.45*od, 300), (1.5*od, 420), (1.35*od, 540), (.9*od, 580), (.9*od, 640), (0, 640)]), cyl(1.25*od, 4.2*od-2*fl(od)['t']-3.4, (-2.1*od+fl(od)['t']+1.7, 0, 420), 'x'))-union(lathe([(0, 272), (1.05*od, 272), (1.33*od, 315), (1.37*od, 420), (1.24*od, 522), (.75*od, 556), (0, 556)]), cyl(od-14, 5*od, (-2.5*od, 0, 420), 'x')), 'cast_paint')); s.bolted(16, ring(12, .885*od, 670.2), L=46)
        s.put(K(f'pump_lantern_{k}', lambda: cut(lathe([(.55*od, 640), (.95*od, 640), (.95*od, 670), (.8*od, 670), (.8*od, 1010), (1.0*od, 1040), (1.0*od, 1070), (.55*od, 1070)]), [box(4*od, .75*od, 240, (0, 0, 850)), box(.75*od, 4*od, 240, (0, 0, 850))]), 'cast_paint')); s.put(K(f'pump_shaft_{k}', lambda: union(cyl(60, 429.4, (0, 0, 640.3)), cyl(170, 60, (0, 0, 800), c=4), cyl(170, 60, (0, 0, 866), c=4)), 'turned'))
        with s.frame(at=(0, 0, 1100)): motor(420, 640)
        for q in (-1, 1):
            on_valve((q*2.1*od, 0, 420), (q, 0, 0), od); L = 2.6*od+60; s.valve((q*(2.1*od+L/2+1.5), 0, 420), (q, 0, 0), od, (0, 0, 1), 'paint_red' if q > 0 else 'paint_green'); x = q*(2.1*od+L+3); on_valve((x, 0, 420), (-q, 0, 0), od)
            if q > 0: s.put(K(f'pump_riser_{k}', lambda: sweep([(0, 0, 0), (2.2*od, 0, 0), (2.2*od, 0, 3*od)], od, None, od-14), 'paint_green'), at=(x, 0, 420)); tap((x+2.2*od, 0, 420+3*od+.5), od, 'paint_green', False)
            else: s.put(K(f'pump_suction_pipe_{k}', lambda: sweep([(0, 0, 0), (-2.2*od, 0, 0), (-2.2*od, 0, -870)], od, None, od-14)-cyl(273.8, 900, (-2.2*od-450, 0, -870), 'x'), 'paint_green'), at=(x, 0, 420)); floor_collar((x-2.2*od, 0, 0), od); down_to((x-2.2*od, 0, -450), od-14, od, 'paint_green')                     # to the mains under the floor plates
        [s.gauge((q*1.75*od, 0, 420+.625*od+87.5), (0, -1, 0), 110) for q in (-1, 1)]           # on the nozzles
PZ = (285, 760, 1220, 1680, 2080)
def plate_cooler(at, yaw=0, n=70):
    down = at[2] == ZF                                                               # on the floor its four pipes go down to the mains under the plates, on the flats up to the mains
    with s.frame(at=at, rot=(0, 0, yaw)):
        s.put(K('phe_head', lambda: cut(box(1000, 60, 2209.7, (0, 0, 1104.85), 6), [cyl(196, 80, (x, -40, z), 'y') for x in (-300, 300) for z in (420, 1900)]+[box(74, 90, 40, (x*488, 0, z)) for x in (-1, 1) for z in PZ]), 'paint_green')); s.put(K('phe_follower', lambda: cut(box(1000, 50, 2109.7, (0, 0, 1154.85), 6), [box(74, 90, 40, (x*488, 0, z)) for x in (-1, 1) for z in PZ]), 'paint_green'), at=(0, n*13+55.2, 0))
        for i in range(n): s.put(K('phe_plate', lambda: box(880, 4, 1980, (0, 0, 1150)), 'stainless'), at=(0, 32.4+i*13, 0)); s.put(K('phe_gasket', lambda: box(890, 8.6, 1990, (0, 0, 1150))-box(850, 12, 1950, (0, 0, 1150)), 'rubber'), at=(0, 38.9+i*13, 0))
        for x in (-1, 1):
            for z in PZ: s.put(K(f'phe_bolt_{n}', lambda: union(thread(36, n*13+420).rotate((-90, 0, 0)), nut(36).rotate((90, 0, 0)).translate((0, 79.7, 0))), 'zinc_bolt'), at=(x*470, -110, z)); s.put(K('phe_nut', lambda: nut(36), 'zinc_bolt'), at=(x*470, n*13+80.5, z), to=(0, 1, 0))
            for z in (420, 1900):
                u_ = -420 if (z > 1000) != down else -820; q_ = 'paint_green' if x > 0 else 'paint_grey'; near = u_ == -420; zm = -450 if x > 0 else -900; e_ = 0 if x < 0 else 400 if near else -400
                if down: s.put(K(f'phe_pipe_down_{"ab"[near]}_{"ab"[x > 0]}', lambda: sweep([(0, 0, 0), (0, u_+31.6, 0), (0, u_+31.6, zm-z)]+([(0, u_+31.6+e_, zm-z)] if e_ else []), 219, 220 if e_ else None, 196)-cyl(273.8, 900, (-450, u_+31.6+e_, zm-z), 'x'), q_), at=(x*300, -31.6, z)); down_to((x*300, u_+e_, zm), 196, 219, q_, (x*300, u_, 0), (0, -np.sign(e_), 0) if e_ else (0, 0, 1))
                else: s.pipe(f'phe_pipe_{len(s.P)}', [(x*300, -31.6, z), (x*300, u_, z), (x*300, u_, 2500)], 219, q_, ends=False)
                faced((x*300, -31.6, z), (0, -1, 0), 219)
                if down: floor_collar((x*300, u_, 0), 219)
                else: tap((x*300, u_, 2500.5), 219, q_, False)
        s.put(K('phe_bar', lambda: box(110, 1700, 160, (0, 700, 0), 3), 'paint_green'), at=(0, 0, 2290)); s.put(K('phe_leg', lambda: box(160, 120, 2209.7, (0, 0, 1104.85), 3), 'paint_green'), at=(0, 1500, 0)); s.label((0, -30.2, 1200), (0, -1, 0), 220, 130)
def tank(at, yaw=0, d=1500, L=3600, mat_='cladding'):
    with s.frame(at=at, rot=(0, 0, yaw)):
        z = d/2+350; q = [(0, -L/2-240), (d*.25, -L/2-215), (d*.42, -L/2-120), (d/2, -L/2), (d/2, L/2), (d*.42, L/2+120), (d*.25, L/2+215), (0, L/2+240)]; s.put(K(f'tank_{d}_{L}', lambda: lathe(q).rotate((-90, 0, 0))-union(*[cyl(169, d, (0, y, 0)) for y in (-900, 0, 900)]), mat_), at=(0, 0, z))
        for y in (q+(0 if abs(abs(q)-900) >= 125 else 775-abs(q))*(1 if q > 0 else -1) for q in np.linspace(-L/2+60, L/2-60, 6)): s.put(K(f'tank_band_{d}', lambda: tube(d+14, d+.6, 40, (0, 0, -20)).rotate((-90, 0, 0)), 'stainless'), at=(0, y, z))
        for y in (-L*.32, L*.32): s.put(K(f'tank_saddle_{d}', lambda: cut(union(box(d*.86, 160, z, (0, 0, z/2)), box(d, 260, 24, (0, 0, 12))), cyl(d+.8, 400, (0, -200, z), 'y')), 'paint_grey'), at=(0, y, 0))
        for y in (-900, 0, 900): on_valve((0, y, z+d/2+140), (0, 0, 1), 168); s.valve((0, y, z+d/2+389.9), (0, 0, 1), 168, (1, 0, 0)); (tap((0, y, z+d/2+639.8), 168, 'paint_green') if y > 0 else blank((0, y, z+d/2+639.8), (0, 0, 1), 168, False)); s.put(K('tank_neck', lambda: tube(168, 150, 190, (0, 0, -40)), 'steel'), at=(0, y, z+d/2-10))
        s.put(K('gauge_glass_tube', lambda: cyl(24, 900), 'glass'), at=(d/2+70, L*.4, z-450))
        for q_ in (-1, 1): s.put(K(f'gauge_cock_{d}', lambda: union(cyl(20, d/2+70, (-d/2-70, 0, 0), 'x'), box(50, 50, 60, (0, 0, 0), 5), cyl(12, 90, (0, 0, 0), 'y'))-cyl(24.6, 60, (0, 0, -48))-cyl(d+.4, 200, (-d/2-70, -100, -460), 'y'), 'brass'), at=(d/2+70, L*.4, z+q_*460), rot=(0 if q_ > 0 else 180, 0, 0))
        s.thermometer((d/2+.3, -L*.2, z), (1, 0, 0)); s.gauge((0, -L*.45, z+d/2+119.8), (1, 0, 0), 150)
def cabinets(at, yaw=0, n=6):
    """switchboard: doors with handles, meters, lamps, louvres"""
    with s.frame(at=at, rot=(0, 0, yaw)):
        s.put(K(f'cab_plinth_{n}', lambda: box(n*800, 560, 100, (n*400, 0, 50)), 'plastic_black'))
        for i in range(n):
            x = 400+i*800; s.put(K('cab_body', lambda: box(796, 600, 2000, (0, 0, 1100), 4), 'paint_grey'), at=(x, 0, 0)); s.put(K('cab_door', lambda: cut(box(740, 22, 1880, (0, -311, 1110), 5), [cyl(18.6, 92, (-374, -322, q-46)) for q in (420, 1110, 1800)]+[box(300, 9, 10, (-0, -322, 330+24*j)) for j in range(9)]), 'paint_grey'), at=(x, 0, 0)); s.put(K('cab_handle', lambda: union(box(34, 14, 190, (300, -329.2, 1100), 4), box(22, 40, 100, (300, -346, 1130), 5)), 'plastic_black'), at=(x, 0, 0))
            for z in (420, 1110, 1800): s.put(K('cab_hinge', lambda: cyl(18, 90, (-374, -322, -45)), 'zinc_bolt'), at=(x, 0, z))
            for j in range(3): T = mat((x-210+j*210, -322, 1760))@aim((0, 0, 0), (0, -1, 0)); s.put(K('meter_case', lambda: tube(130, 116, 26, c=2), 'plastic_black'), T=T); s.put(K('meter_dial', lambda: cyl(116, 8), 'dial'), T=T)
            for j in range(4): s.put(K('cab_lamp_ring', lambda: tube(34, 24.6, 14, c=2).rotate((90, 0, 0)), 'chrome'), at=(x-180+j*120, -322, 1560)); s.put(K('cab_lamp_r' if (i+j) % 3 else 'cab_lamp_g', lambda: sphere(24), 'plastic_red' if (i+j) % 3 else 'lamp_glow'), at=(x-180+j*120, -338, 1560))
            s.label((x, -322, 1420), (0, -1, 0), 240, 60)
def bottle(at, d=900, h=2400):
    with s.frame(at=at):
        s.put(K(f'air_bottle_{d}', lambda: lathe([(0, 300), (d*.3, 330), (d*.45, 430), (d/2, 600), (d/2, h-300), (d*.45, h-130), (d*.3, h-30), (0, h)])-lathe([(0, 330), (d*.28, 355), (d*.42, 450), (d/2-25, 610), (d/2-25, h-310), (d*.42, h-152), (d*.28, h-56), (0, h-30)])-cyl(89.4, 300, (0, 0, h-60.3)), 'paint_grey')); s.put(K(f'bottle_skirt_{d}', lambda: cut(tube(d*.96, d*.90, 431), [cyl(260, 9999, (0, 0, 300), 'x').translate((-5000, 0, 0))]), 'paint_grey')); on_valve((0, 0, h+60), (0, 0, 1), 89); s.put(K('bottle_neck', lambda: tube(89, 71, 120, (0, 0, h-60)), 'steel')); s.valve((0, 0, h+207.2), (0, 0, 1), 89, (1, 0, 0)); tap((0, 0, h+354.4), 89, 'copper'); s.gauge((d*.5+60, 0, h*.72), (1, 0, 0), 150); s.put(K('bottle_gauge_arm', lambda: cyl(20, 94, axis='x'), 'brass'), at=(d/2+.2, 0, h*.72-130)); s.label((d/2+1, 0, h*.5), (1, 0, 0), 240, 150)
def purifier(at, yaw=0):
    with s.frame(at=at, rot=(0, 0, yaw)):
        s.put(K('pur_base', lambda: box(1500, 900, 260, (100, 0, 130), 12), 'paint_green')); s.put(K('pur_bowl', lambda: lathe([(0, 260), (380, 260), (420, 300), (420, 700), (470, 720), (470, 780), (432, 780), (430, 800), (330, 1050), (150, 1180), (150, 1300), (0, 1300)]), 'cast_paint'), at=(-250, 0, 0)); s.bolted(16, [mat((-250, 0, 0))@q for q in ring(14, 452, 780.2)])
        with s.frame(at=(330, 0, 520), rot=(0, 90, 0)): motor(360, 560, -1)
        s.put(K('pur_motor_foot', lambda: union(box(420, 300, 24, (0, 0, 12), 2), *[box(24, 300, 70, (q*190, 0, 48)) for q in (-1, 1)])-cyl(433, 900, (-450, 0, 259.8), 'x'), 'paint_green'), at=(610, 0, 260.2))
        s.pipe(f'pur_in_{len(s.P)}', [(-250, 0, 1300), (-250, 0, 1650), (-250, 700, 1650), (-250, 700, 2100)], 76, 'copper', ends=False); tap((-250, 700, 2100.5), 76, 'copper', False); [s.gauge((x, -380, 260+88.2), (0, -1, 0), 110) for x in (480, 640)]
# ---------------------------------------------------------------- runs of pipe and cable along the room
def hung(y0, y1, hang):
    """where along the room something can hang: under the beams of the flats, every 2800, or under those of the roof"""
    return [y for y in (ROOF_Y if hang > F2 else np.arange(HY[0], y1, 2800)) if y0+150 < y < y1-150]
HY = [-3200]
def pitch(q, gap=1.75): return max(q*gap, fl(q)['od']+10)                             # a flange has room beside its neighbours
BANDS = {}; MAINS, SEG, TAPS = [], [], []                                                       # mains overhead that a branch can go to; their lengths; the branches asked for
def bank(x, z, ods, y0, y1, hang, mats, wall=False):
    """parallel pipes along Y on common hangers; hang = z of what carries them. They come out of the end walls or begin at a blank flange"""
    p = 0; w = sum(map(pitch, ods)); g = max(ods)*.72+15; H_ = hung(y0, y1, hang)
    for i, (od, m) in enumerate(zip(ods, mats)):
        p += pitch(od)/2; X, Z = x+p, z; p += pitch(od)/2; n = max(1, round((y1-y0)/6000)); n = next((k for k in range(n, n+12) if all(abs((y-y0)/((y1-y0)/k)-round((y-y0)/((y1-y0)/k)))*(y1-y0)/k > 100+.15*od for y in H_)), n); L = (y1-y0)/n
        for j in range(n): SEG.append((len(s.I), od, L, m, X, y0+j*L, Z, [])); s.put(K(f'main_{od}_{L:.0f}_{m}', lambda: tube(od, od-2*max(3, .04*od), L-4, (0, 2, 0), 'y'), m), at=(X, y0+j*L, Z))
        MAINS.append((X, Z, od, y0, y1, [y0+j*L for j in range(n+1)], H_))
        for j in range(1, n): s.joint((X, y0+j*L, Z), (0, 1, 0), od)
        for y, q, e in ((y0, -1, 'YA'), (y1, 1, 'YB')): through(X, Z, od, e) if (y < YA+10 if q < 0 else y > YB-10) else blank((X, y-q*.5, Z), (0, q, 0), od)
        if m == 'cladding':
            for y in np.arange(y0+500, y1-60, 1000):
                if min(abs(y-q) for q in H_+[y0+j*L for j in range(n+1)]) > 90: BANDS.setdefault((X, Z), []).append(y); s.put(K(f'clad_band_{od}', lambda: tube(od+8, od+.6, 25, (0, -12, 0), 'y'), 'stainless'), at=(X, y, Z))
        for y in H_: s.clamp((X, y, Z), (0, 1, 0), od, (0, 0, -g))
    for y in H_:
        s.put(K(f'trapeze_{w:.0f}', lambda: box(w+120, 45, 45, (w/2, 0, 0), 2)-union(*[cyl(16.6, 80, (q, 0, -40)) for q in (-40, w+40)]), 'galv'), at=(x, y, z-g-23))
        for q in (-40, w+40): h = round(hang-z+g+25, 1); s.put(K(f'hang_rod_{h}', lambda: thread(16, 60).translate((0, 0, -60))+cyl(16, h), 'zinc_bolt'), at=(x+q, y, hang-h)); s.put(K('nut_m16', lambda: nut(16), 'zinc_bolt'), at=(x+q, y, z-g-45.8), rot=(180, 0, 0))
    return w
def flanges(od):
    f = fl(od); return f, K(f"flange_{od:g}_{f['od']}", lambda: flange(f['od'], od, f['t'], f['pcd'], f['n'], f['d']), 'steel'), K(f"gasket_{od:g}_{f['od']}", lambda: tube(f['pcd']-1.9*f['d'], od, 3, (0, 0, -1.5)), 'gasket')
def blank(at, to, od, pipe=True):
    """blank flange, gasket in the plane `at`, axis `to` away from the pipe. pipe: the pipe's own flange stands behind it as well, else a valve's"""
    f, a, g = flanges(od); T = aim(at, to); R = ring(f['n'], f['pcd']/2, a0=180/f['n']); s.put(g, T=T); s.put(K(f'blank_{od}', lambda: cut(cyl(f['od'], f['t'], c=1.5), [cyl(f['d']+2, 99, (*q[:2, 3], -9)) for q in R]), 'steel'), T=T@mat((0, 0, 1.6)))
    if pipe: s.put(a, T=T@mat((0, 0, -1.5)))
    s.bolted(f['d'], [T@mat((0, 0, f['t']+1.8))@q for q in R], L=2*f['t']+3+f['d']); s.many(K(f"nut_m{f['d']}", lambda: nut(f['d']), 'zinc_bolt'), [T@mat((0, 0, -f['t']-1.7), (180, 0, 0))@q for q in R])
def faced(at, to, od):
    """a pipe's flange on a machined face, `to` away from the face; its bolts go into the metal"""
    f, a, g = flanges(od); T = aim(at, to); s.put(g, T=T); s.put(a, T=T@mat((0, 0, 1.5), (180, 0, 0))); s.bolted(f['d'], [T@mat((0, 0, f['t']+1.7))@q for q in ring(f['n'], f['pcd']/2, a0=180/f['n'])], L=f['t']+1.2*f['d'])
def on_valve(at, to, od):
    """a pipe's flange on the flange of a valve, gasket in the plane `at`, `to` towards the valve; the bolts go through both"""
    f, a, g = flanges(od); T = aim(at, to); R = ring(f['n'], f['pcd']/2, a0=180/f['n']); s.put(a, T=T@mat((0, 0, -1.5))); s.put(g, T=T); s.bolted(f['d'], [T@mat((0, 0, f['t']+1.8))@q for q in R], L=2*f['t']+3+f['d']); s.many(K(f"nut_m{f['d']}", lambda: nut(f['d']), 'zinc_bolt'), [T@mat((0, 0, -f['t']-1.7), (180, 0, 0))@q for q in R])
def floor_collar(at, od): s.put(K(f'floor_collar_{od}', lambda: tube(od+90, od+.8, 10, c=1), 'paint_grey'), at=(at[0], at[1], at[2]+.2))
DOWN = []
def down_to(at, hole, od, m, floor=None, side=(0, 0, 1)):
    """ask for a main under the floor plates through `at`, along the engine, with a hole of this size towards `side`; `floor`: where the pipe passes the plates"""
    M4 = s.stack[-1]; p = (M4@np.array([*at, 1.]))[:3]; DOWN.append((p, hole, od, m, (M4@np.array([*(floor or at), 1.]))[:2], M4[:3, :3]@np.array(side, float)))
def floor_mains():
    """mains 273 under the plates that the pumps draw from and the coolers stand on; both ends blank, for the ship's tanks and coolers they run to are not drawn"""
    rows = {}
    for q in DOWN: rows.setdefault((round(q[0][0]), round(q[0][2])), []).append(q)
    for (x, z), Q in rows.items():
        ys = [q[0][1] for q in Q]; e0 = 650 if x > 11000 else 500; a, b = min(ys)-e0, max(ys)+e0            # the flanges of neighbours do not meet
        s.put(s.part(f"floor_main_{x+20000}_{-z}", tube(273, 253, b-a).rotate((-90, 0, 0))-union([(cyl(q[1], 200) if q[5][2] > .5 else cyl(q[1], 200, axis='x').rotate((0, 0, 0 if q[5][0] > 0 else 180))).translate((0, q[0][1]-a, 0)) for q in Q]), Q[0][3]), at=(x, a, z))
        for e, d in ((a, -1), (b, 1)): blank((x, e, z), (0, d, 0), 273)
        LAID.append(((x-230, a-60, z-230), (x+230, b+60, z+230)))
        for y in np.arange(a+350, b-200, 2600):
            y = next(v for v in (y, y+200, y-200, y+400) if all(abs(v-w) > 190 for w in ys)); H = z-136.7-Z_FLOOR-20.3
            s.put(K(f'floor_main_foot_{-z}', lambda: union(box(200, 60, H-12, (0, 0, 12+(H-12)/2)), box(260, 160, 12, (0, 0, 6)), box(280, 60, 90, (0, 0, H-5)))-cyl(273.4, 300, (0, -150, H+136.5), 'y'), 'paint_grey'), at=(x, y, Z_FLOOR+20.3))
LAID = []
def tap(at, od, m, valve=True):
    """ask for a branch from the seat `at`, looking up, on a valve or on the flange of a pipe"""
    TAPS.append(((s.stack[-1]@np.array([*at, 1.]))[:3], od, m, valve))
def branches():
    """lead every branch that was asked for up to a main overhead and into its side from below, by the first way that is free; what finds none ends at a blank flange"""
    done = 0
    for p, od, m, valve in TAPS:
        way = None; f0 = fl(od)['t']+1.2*fl(od)['d']+8                                       # over its own flange and nuts
        for X, Z, om, y0, y1, J, H_ in sorted((q for q in MAINS if q[2] >= od and q[1]-q[2]/2 > p[2]+2.2*od and q[1]-p[2] < 8600), key=lambda q: (abs(q[0]-p[0]), q[1])):
            if abs(X-p[0]) > 2600: break
            for dy in (0, 140, -140, 280, -280, 420, -420, 600, -600):
                y = p[1]+dy
                if not y0+300 < y < y1-300 or min([abs(y-q)-od/2-(110 if q in H_ else .05*om+60) for q in H_+J]) < 0 or any(abs(y-q) < od/2+22 for q in BANDS.get((X, Z), ())): continue
                d = math.hypot(X-p[0], dy); d = 0 if d < 1 else d
                if d and d < 1.2*od: continue
                for h in ([0] if not d else [od*.65+20, 260, 420, 640, 900, 1200, 1600, 2000, 2500]):
                    z1, z2 = p[2]+h, p[2]+h+d; e = od/2+6
                    if d and (z2 > Z-om/2-.65*od or h < f0+.35*od): continue
                    if not d: ok = free((p[0]-e, p[1]-e, p[2]+f0), (p[0]+e, p[1]+e, Z-om/2-14))
                    else: ok = free((p[0]-e, p[1]-e, p[2]+f0), (p[0]+e, p[1]+e, z1)) and free((min(X, p[0])-e, min(y, p[1])-e, z1-.3*od), (max(X, p[0])+e, max(y, p[1])+e, z2+.3*od)) and free((X-e, y-e, z2), (X+e, y+e, Z-om/2-14))
                    if ok: way = [(0, 0, 0), (0, 0, Z-p[2])] if not d else [(0, 0, 0), (0, 0, h), (X-p[0], dy, h+d), (X-p[0], dy, Z-p[2])]; break
                if way: break
            if way: break
        if not way: blank(p, (0, 0, 1), od, not valve); continue
        on_valve(p, (0, 0, -1), od) if valve else s.joint(p, (0, 0, 1), od)
        k = tuple(np.round(np.array(way).ravel(), 1)); s.put(K(f'branch_{od}_{om}_{m}_{k}', lambda: sweep(way, od, 1.15*od, od-12)-cyl(om+.4, 999, (way[-1][0], way[-1][1]-499, way[-1][2]), 'y'), m, f'branch_pipe_{od}_{len(s.P)}'), at=p); done += 1
        next(q for q in SEG if abs(q[4]-X) < 1 and abs(q[6]-Z) < 1 and q[5] <= y < q[5]+q[2])[7].append((round(y, 1), od))
    for i, od, L, m, X, y, Z, h in SEG:
        if h: q = tuple(sorted((round(a-y, 1), b) for a, b in h)); s.I[i] = (K(f'main_{od}_{L:.0f}_{m}_{q}', lambda: cut(tube(od, od-2*max(3, .04*od), L-4, (0, 2, 0), 'y'), [cyl(b-12, od/2, (0, a, -od/2-5)) for a, b in q]), m, f'main_{od}_{len(s.P)}'), *s.I[i][1:])
    print(f'{done} of {len(TAPS)} branches led to a main, the others blanked')
def carried(x, w, z, y0, y1, hang):
    """angle bars under a tray or duct on two rods each, at every beam"""
    if hang is None: return
    for y in hung(y0, y1, hang):
        s.put(K(f'carrier_{w}', lambda: (box(w+110, 40, 4, (0, 0, -2.2))+box(w+110, 4, 40, (0, -18, -20)))-union(*[cyl(10.8, 30, (q*(w/2+38), 4, -15), n=10) for q in (-1, 1)]), 'galv'), at=(x, y, z))
        for q in (-1, 1): rods(x+q*(w/2+38), y+4, z-16, hang); s.put(K('nut_m10', lambda: nut(10), 'zinc_bolt'), at=(x+q*(w/2+38), y+4, z-4.5), rot=(180, 0, 0))
def tray(x, z, w, y0, y1, n=9, wall=False, hang=None):
    carried(x, w, z, y0, y1, hang); L = 3000; k = round((y1-y0)/L); L = (y1-y0)/k; [WALL[e].append((x, z+30, w, 80)) for y, e in ((y0, 'YA'), (y1, 'YB')) if (y < YA+10 if e == 'YA' else y > YB-10)]
    for i in range(k): s.put(K(f'tray_{w}_{L:.0f}', lambda: cut(box(w, L-6, 60, (0, L/2, 30))-box(w-4, L, 60, (0, L/2, 32)), [box(w*.5, 22, 9, (0, 60+90*j, 0)) for j in range(int(L/90)-1)]), 'galv'), at=(x, y0+i*L, z))
    for i in range(1, k): [s.put(K('tray_coupler', lambda: box(2, 200, 44, (0, 0, 32)), 'galv'), at=(x+q*(w/2+1.3), y0+i*L, z)) for q in (-1, 1)]              # snap-on couplers join the lengths
    for j in range(n): d = random.choice([e for e in (14, 18, 22, 30) if e < (w-50)/n-3.5]); s.put(K(f'tray_cable_{w}_{j}_{y1-y0:.0f}', lambda: sweep([(random.uniform(-1.5, 1.5)+(j-(n-1)/2)*(w-50)/n, y, d/2+2.4+(random.uniform(0, 5) if v % 2 else 0)) for v, y in enumerate(np.linspace(0, y1-y0, 14))], d, 200, n=7), 'cable_black' if j % 3 else 'cable_grey'), at=(x, y0, z))
def duct(x, z, w, h, y0, y1, hang=None):
    carried(x, w+70, z-h/2-.3, y0, y1, hang); k = round((y1-y0)/1500); H_ = hung(y0, y1, hang) if hang else []; k = next((q for q in range(k, k+14) if all(abs((y-y0)/((y1-y0)/q)-round((y-y0)/((y1-y0)/q)))*(y1-y0)/q > 60 for y in H_)), k); L = (y1-y0)/k; near = lambda y: min([abs(y-q) for q in H_]+[9999]) > 300
    for y, e in ((y0, 'YA'), (y1, 'YB')): WALL[e].append((x, z, w+70, h+70)) if (y < YA+10 if e == 'YA' else y > YB-10) else s.put(K(f'duct_cap_{w}_{h}', lambda: box(w+70, 4, h+70), 'galv'), at=(x, y+(-2.3 if e == 'YA' else 2.3), z))
    for i in range(k):
        s.put(K(f'duct_{w}_{h}_{L:.0f}', lambda: cut(union(tubebox(w, h, L-.6), *[box(w+70, 8, h+70, (0, q, 0))-box(w-2, 20, h-2, (0, q, 0)) for q in (4, L-4.6)]), [cyl(11, 40, (dx, q, dz), 'y') for q in (-20, L-20) for dx in np.linspace(-w/2-18, w/2+18, 6) for dz in (-h/2-18, h/2+18)]), 'galv'), at=(x, y0+i*L, z))
        if i: Q = [mat((x+dx, y0+i*L+8, z+dz), (-90, 0, 0)) for dx in np.linspace(-w/2-18, w/2+18, 6) for dz in (-h/2-18, h/2+18)]; s.bolted(10, Q, L=26); s.many(K('nut_m10', lambda: nut(10), 'zinc_bolt'), [q@mat((0, 0, -16.8), (180, 0, 0)) for q in Q])
        if i % 3 == 1:
            yo = y0+i*L+L/2; yo = next((q for q in (yo, yo-250, yo+250, yo-400, yo+400) if near(q)), yo); s.put(K('duct_spout', lambda: cut(hull(box(420, 420, 20, (0, 0, -10.2)), box(520, 320, 20, (0, 0, -260))), hull(box(400, 400, 22, (0, 0, -8)), box(500, 300, 22, (0, 0, -262)))), 'galv'), at=(x, yo, z-h/2)); [s.put(K('duct_blade', lambda: box(487.2, 60, 3).rotate((35, 0, 0)), 'galv'), at=(x, yo+q*60, z-h/2-240)) for q in (-2, -1, 0, 1, 2)]
def tubebox(w, h, L): return box(w, L, h, (0, L/2, 0))-box(w-4, L+4, h-4, (0, L/2, 0))
def flat(x0, x1, y0, y1, z, inner, hole=None, gate=None):
    """a deck beside the engine: beams, grating, stanchions, rail along its inner edge at X=inner. hole: (x0, x1, y0, y1, side the stair arrives at) of the opening over a stair, trimmed and railed on its three other sides"""
    beam = lambda a, b, y: s.put(K(f'flat_beam_{b-a:.0f}', lambda: ibeam(b-a-290.8 if (a, b) == (x0, x1) else b-a, 260, 140).rotate((0, 0, -90)), 'paint_white'), at=(a+(145.4 if (a, b) == (x0, x1) else 0), y, z-292)); h = hole
    if h:
        for a, b in ((x0, h[0]), (h[1], x1)): grating(a, b, y0, y1, z)
        grating(h[0], h[1], y0, h[2], z); grating(h[0], h[1], h[3], y1, z)
        n0 = math.floor((h[2]-60-y0)/2800); n1 = math.ceil((h[3]+60-y0)/2800); e0 = 142.4 if n0 == 0 else 70.5
        for x in (h[0]-65, h[1]+65): s.put(K(f'flat_trimmer_{e0}_{n1-n0}', lambda: ibeam((n1-n0)*2800-e0-70.5, 260, 140), 'paint_white', f'flat_trimmer_{(n1-n0)*2800-e0:.0f}'), at=(x, y0+2800*n0+e0, z-292))
        r = [((h[0]-30, h[2]-30), (h[0]-30, h[3]+30)), ((h[1]+30, h[2]-30), (h[1]+30, h[3]+30))]+[((h[0]-30, h[2]-30), (h[1]+30, h[2]-30))]*(h[4] > 0)+[((h[0]-30, h[3]+30), (h[1]+30, h[3]+30))]*(h[4] < 0)
        for p, q in r: rail((*p, z), (*q, z))
    else: grating(x0, x1, y0, y1, z)
    for y in [y0+71]+list(np.arange(y0+2800, y1-70, 2800))+[y1-71]:
        if h and h[2]-60 < y < h[3]+60: beam(x0+145.4, h[0]-135.4, y); beam(h[1]+135.4, x1-145.4, y)
        else: beam(x0, x1, y)
    B_ = [y0+71]+list(np.arange(y0+2800, y1-70, 2800))+[y1-71]; m = round((x1-x0-150)/950)       # joists between the beams, one under every metre of the grating
    for a, b in zip(B_, B_[1:]):
        xs = [x0+75+(x1-x0-150)*i/m for i in range(1, m)]; tr = bool(h) and b > h[2] and a < h[3]
        if h: xs = [x for x in xs if not h[0]-200 < x < h[1]+200]+([] if tr else [h[0], h[1]])
        if b-a > 400: [s.put(K(f'flat_joist_{b-a:.0f}', lambda: ibeam(b-a-141, 140, 73, 8), 'paint_white'), at=(x, a+70.5, z-172)) for x in xs]
    for x in (x0+75, x1-75): st = x == EX+75 and z == F2; s.put(K(f'flat_edge_{y1-y0:.0f}'+('_stay_holes' if st else ''), lambda: cut(ibeam(y1-y0, 260, 140), [cyl(26, 60, (a, y+b-y0, -20)) for y in (4900, 17300) for a in (-60, 60) for b in (-195, 195)]) if st else ibeam(y1-y0, 260, 140), 'paint_white'), at=(x, y0, z-292))      # holes for the seats of the engine's lateral stays
    rail((inner, y0, z), (inner, y1-60 if z == F1 else YB-2400, z))
    for a, b in ((x0, x1),) if not gate else ((x0, gate[0]), (gate[1], x1)): rail((a, y0, z), (b, y0, z))                    # open where a stair arrives
def manifold(at, yaw=0, n=7, od=114, up=2700):
    """valve chest: a header, a row of valves with handwheels, pipes rising from each, drip tray below"""
    with s.frame(at=at, rot=(0, 0, yaw)):
        p = 420; s.put(K(f'chest_header_{n}_{od}', lambda: union(cyl(1.9*od, n*p+200, (-p/2-100, 0, 0), 'x'), *[cyl(od, 276, (i*p, 0, 0)) for i in range(n)])-union(cyl(1.9*od-20, n*p+160, (-p/2-80, 0, 0), 'x'), *[cyl(od-14, 290, (i*p, 0, 0)) for i in range(n)]), 'paint_green'), at=(0, 0, 420)); [s.put(K(f'chest_foot_{od}', lambda: box(80, 1.6*od, 412.8, (0, 0, 206.4), 2)-cyl(1.9*od+.4, 200, (-100, 0, 412.8), 'x'), 'paint_green'), at=(x, 0, 7.2)) for x in (p*.5, (n-1.5)*p)]; s.put(K(f'chest_tray_{n}', lambda: box(n*p+300, 620, 70, ((n-1)*p/2, 0, 35))-box(n*p+288, 608, 70, ((n-1)*p/2, 0, 42)), 'steel'))
        for i in range(n):
            L = 2.6*od+60; z = 420+260+20; on_valve((i*p, 0, z-1.5), (0, 0, 1), od); s.valve((i*p, 0, z+L/2), (0, 0, 1), od, (0, -1, 0)); tap((i*p, 0, z+L+1.5), od, 'paint_green' if i % 3 else 'paint_grey')
            s.label((i*p, -od*.95-.2, 420), (0, -1, 0), 90, 50)
            if i % 2: s.gauge((i*p-p/2, 0, 420+od*.95+79.8), (0, -1, 0), 100)
def drum(at, m): s.put(K(f'drum_{m}', lambda: union(cyl(570, 880, c=8), *[tube(596, 560, 22, (0, 0, z)) for z in (0, 290, 580, 858)]), m), at=at)
def extinguisher(at, yaw=0):
    with s.frame(at=at, rot=(0, 0, yaw)): s.put(K('ext_bracket', lambda: union(box(14, 110, 420, (95.4, 0, 240), 1), *[tube(184, 177, 22, (0, 0, z)) for z in (110, 340)]), 'paint_red')); s.put(K('ext_body', lambda: lathe([(0, 0), (80, 0), (88, 20), (88, 420), (60, 480), (24, 500), (24, 530), (0, 530)]), 'paint_red')); s.put(K('ext_head', lambda: union(box(40, 120, 24, (0, 20, 552), 3), cyl(30, 10.5, (0, 0, 530.2))), 'plastic_black')); s.put(K('ext_hose', lambda: sweep([(0, 60, 528.7), (0, 150, 528), (0, 140, 300), (0, 110, 120)], 22, 60, n=8), 'rubber'))
def bench(at, yaw=0, L=2400):
    with s.frame(at=at, rot=(0, 0, yaw)):
        s.put(K('bench_top', lambda: box(L, 750, 60, (0, 0, 870), 3), 'steel')); [s.put(K('bench_leg', lambda: box(70, 650, 840, (0, 0, 420), 3), 'paint_grey'), at=(x, 0, 0)) for x in (-L/2+90, 0, L/2-90)]; s.put(K('bench_shelf', lambda: box(L/2-90-70.6, 600, 20, (-(L/4-45), 0, 260)), 'steel')); s.put(K('vice', lambda: union(box(180, 320, 60, (0, 0, 30), 6), box(200, 90, 170, (0, 60, 140), 8), box(200, 80, 170, (0, -80, 140), 8), cyl(44, 420, (0, -330, 110), 'y'), cyl(20, 260, (-130, -310, 110), 'x')), 'cast'), at=(-L*.3, -160, 900))
        for i in range(9): s.put(K(f'bench_spanner_{i%3}', lambda: union(box(36, 420+90*(i % 3), 14, (0, 0, 0), 3), cut(cyl(110, 18, (0, 230+45*(i % 3), -9)), box(48, 90, 40, (0, 270+45*(i % 3), 0)))), 'chrome'), at=(-L*.42+i*L*.095, 382.7, 1500), rot=(90, 0, 0))
        s.put(K('tool_board', lambda: union(box(L, 16, 900, (0, 400, 1450), 2), *[box(60, 16.6, 560, (q*(L/2-260), 383.7, 1060), 1) for q in (-1, 1)]), 'paint_grey')); s.put(K('tool_chest', lambda: union(box(700, 460, 760, (0, 0, 380), 5), *[box(640, 20, 100, (0, -238, 110+125*j), 3) for j in range(5)], *[cyl(14, 420, (-210, -262, 120+125*j), 'x', n=8) for j in range(5)], *[box(12, 18, 12, (q*195, -253, 120+125*j)) for q in (-1, 1) for j in range(5)]), 'paint_red'), at=(L*.28, -40, 0))
# ================================================================ the room
stiff_wall(X0, 1); stiff_wall(X1, -1)                                               # the end walls come last, when it is known what goes through them
for y in ROOF_Y: s.put(K('roof_beam', lambda: cut(ibeam(X1-X0-330, 620, 260, 18).rotate((0, 0, -90)), [box(130, 400, 280, (x-X0-165, 0, 490)) for x in RL_]), 'paint_white'), at=(X0+165, y, ZT-620.3))      # let in where the lengthwise beams pass
for x in RL_: s.put(K('roof_long', lambda: ibeam(YB-YA-10.6, 260, 120, 10), 'paint_white'), at=(x, YA+5.3, ZT-270))
s.put(K('roof', lambda: cut(box(X1-X0, YB-YA, 12, ((X0+X1)/2, (YA+YB)/2, ZT+6)), [cyl(1190, 60, (UPX, y, ZT-20)) for y in UPY]), 'paint_white'))
def uptake(y):
    """from the turbocharger's uptake flange at Z 12600 out of the crane's way and through the roof: two flanged lengths, a bellows, a slanting piece, a drain pocket's cock, lagged, a coaming and a rain hood on the roof"""
    od, cl, x0 = 930, 1098, TC_X; z0 = TC_TOP+2.6; pc = 1040; hole = [cyl(27, 60, (pc/2*cos(a), pc/2*sin(a), -5), n=12) for a in (360*(i+.5)/28 for i in range(28))]
    fl_ = K('uptake_flange', lambda: cut(tube(1098, 931, 32, c=1.5), hole), 'steel')
    s.put(K('uptake_gasket', lambda: tube(990, 916, 2), 'gasket'), at=(x0, y, TC_TOP+.3))
    zb0, zb1 = z0+200, z0+520; s.put(fl_, at=(x0, y, z0)); s.put(K('uptake_stub', lambda: tube(od, 914, zb0-z0-1), 'steel'), at=(x0, y, z0))
    s.bolted(24, [mat((x0, y, z0+32.2))@q for q in ring(28, pc/2, a0=180/28)], L=92, mat_='black_bolt'); s.many(K('nut_m24', lambda: nut(24), 'black_bolt'), [mat((x0, y, TC_TOP-32.3), (180, 0, 0))@q for q in ring(28, pc/2, a0=180/28)])
    s.put(K('uptake_bellows', lambda: lathe([(465, 0)]+[p for i in range(8) for p in ((465, 20+i*34), (535, 28+i*34), (535, 40+i*34), (465, 48+i*34))]+[(465, zb1-zb0), (457, zb1-zb0)]+[p for i in range(7, -1, -1) for p in ((457, 46+i*34), (527, 38.5+i*34), (527, 29.5+i*34), (457, 22+i*34))]+[(457, 0)], 64), 'stainless'), at=(x0, y, zb0-1))
    P = [(x0, y, zb1-1), (x0, y, 13500), (UPX, y, 13500+(UPX-x0)), (UPX, y, ZT-350)]; n = 40
    s.put(K('uptake_pipe', lambda: sweep([np.array(p)-P[0] for p in P], od, 700, 914, n=n), 'steel'), at=P[0]); s.put(K('uptake_cladding', lambda: sweep([np.array(p)-P[0]+np.array([0, 0, 30 if i == 0 else -96 if i == 3 else 0]) for i, p in enumerate(P)], cl, 700, od+2, n=n), 'cladding'), at=P[0])
    s.put(fl_, at=(UPX, y, ZT-350-32)); s.put('uptake_gasket', at=(UPX, y, ZT-350+.2)); s.put(fl_, at=(UPX, y, ZT-350+2.4)); zf = ZT-350+34.6; s.bolted(24, [mat((UPX, y, zf))@q for q in ring(28, pc/2, a0=180/28)], L=92, mat_='black_bolt'); s.many('nut_m24', [mat((UPX, y, ZT-382.2), (180, 0, 0))@q for q in ring(28, pc/2, a0=180/28)])
    s.put(K('uptake_top_pipe', lambda: tube(od, 914, 1900), 'steel'), at=(UPX, y, ZT-350+3)); s.put(K('uptake_top_cladding', lambda: tube(cl, od+2, 1450), 'cladding'), at=(UPX, y, zf+60))
    s.put(K('uptake_coaming', lambda: tube(1240, 1200, 385, (0, 0, 0))+tube(1420, 1200, 14), 'paint_white'), at=(UPX, y, ZT+12.2)); s.put(K('uptake_rain_skirt', lambda: lathe([(550, 480), (550, 474), (690, 330), (690, 250), (696, 250), (696, 333), (556, 480)], 64), 'stainless'), at=(UPX, y, ZT+12))
    for q in (-1, 1): s.put(K('uptake_roof_bracket', lambda: union(box(200, 160, 16, (90, 0, 0)), box(200, 12, 150, (90, 0, -80)), box(16, 160, 200, (190, 0, -80)))-cyl(cl+.8, 999, (-549.5, 0, -400)), 'paint_white'), at=(UPX, y+q*549.5, ZT-190), rot=(0, 0, 90*q))
for y in UPY: uptake(y)
def isec(w, h, tf, tw): return poly([(-w/2, 0), (w/2, 0), (w/2, tf), (tw/2, tf), (tw/2, h-tf), (w/2, h-tf), (w/2, h), (-w/2, h), (-w/2, h-tf), (-tw/2, h-tf), (-tw/2, tf), (-w/2, tf)])
ZRB = ZT-620.3                                                                       # underside of the roof beams
def through_bolts(d, Q, grip, mat_='zinc_bolt'): s.bolted(d, Q, L=round(grip+1.6*d)); s.many(K(f'nut_m{d}', lambda: nut(d), mat_), [q@mat((0, 0, -grip-.6), (180, 0, 0)) for q in Q])
def charger_hoist(y, x1=8300, xh=6700, y0=None):
    """beam athwart over one turbocharger with a trolley and a chain hoist of 6.3 t: held at its inner end by the hanger of the crane's rail, further out by a hanger from the roof beam. Its hook stands over the middle of the drawn-out cartridge (X 4030 on the solids); before that it takes silencer and compressor casing, which are drawn past under it. It reaches past the platform, so that a piece is set down on the flat beside her. Our own design; the crane does not come here, the uptakes stand in its way"""
    x0, z = CXB_+510.4, 13380; n_ = 'charger_runway' if x1 > 8000 else 'elbow_runway'; between = y0 is not None; ztop = ZRB-200.3 if between else ZRB
    if between: x0, n_ = 3560, 'silencer_runway'
    s.put(K(n_, lambda: union(yz(isec(180, 400, 20, 12), 0, x1-x0-32), box(16, 320, 396, (x1-x0-24, 0, 200), 2), box(16, 220, 398, (8, 0, 200), 1)), 'paint_yellow'), at=(x0, y, z))
    if not between: s.bolted(20, [mat((x0+16.3, y+a*85, z+b), (0, 90, 0)) for a in (-1, 1) for b in (70, 200, 330)], L=40)
    for xh in ((5110, 6300) if between else (xh,)):
        H = ztop-(z+400)-.6; s.put(K('charger_runway_hanger'+('_short' if between else ''), lambda: union(box(140, 140, H-30, (0, 0, H/2), 6), box(280, 180, 20, (0, 0, 10), 1), box(280, 240, 20, (0, 0, H-10), 1), *[xz(poly([(q*69, zz), (q*132, zz), (q*69, zz+w*110)][::q*w]), -6, 6) for q in (-1, 1) for zz, w in ((19, 1), (H-19, -1))]), 'paint_white'), at=(xh, y, z+400.3))
        through_bolts(20, [mat((xh+a*105, y+b*60, z+420.6)) for a in (-1, 1) for b in (-1, 1)], 40.6); through_bolts(20, [mat((xh+a*105, y+b*95, ztop-20.6), (180, 0, 0)) for a in (-1, 1) for b in (-1, 1)], 38.9)
        if between: a_ = max(q for q in ROOF_Y if q < y); b_ = min(q for q in ROOF_Y if q > y); s.put(K(f'silencer_carrier_{b_-a_:.0f}', lambda: xz(isec(280, 200, 16, 10), -130, b_-a_+130), 'paint_white'), at=(xh, a_, ZRB-200.3)); [through_bolts(20, [mat((xh+u*70, y_+v*95, ZRB-16.6), (180, 0, 0)) for u in (-1, 1) for v in (-1, 1)], 34.9) for y_ in (a_, b_)]
    xt = 4030; s.put(K('hoist_trolley', lambda: cut(union(*[box(330, 14, 300, (0, q*109, -20), 3) for q in (-1, 1)], cyl(50, 232, (0, -116, -120), 'y')), [cyl(31.6, 60, (a*105, q*109-30, 62), 'y') for a in (-1, 1) for q in (-1, 1)]), 'cast_paint'), at=(xt, y, z))
    for a in (-1, 1):
        for q in (-1, 1): s.put(K('hoist_wheel', lambda: union(lathe([(0, -34), (52, -34), (52, -30), (41.7, -28), (40.7, 0), (0, 0)], 32), cyl(30, 80, (0, 0, -80))).rotate((90, 0, 0)), 'forged'), at=(xt+a*105, y+q*62, z+61), rot=(0, 0, 180 if q < 0 else 0))
    s.put(K('chain_hoist', lambda: union(cut(union(cyl(330, 190, (0, -95, -300), 'y', c=12), box(120, 70, 190, (0, 0, -150), 6)), cyl(50.6, 200, (0, -100, -120), 'y')), cyl(230, 60, (0, 95, -300), 'y', c=6)), 'paint_yellow'), at=(xt, y, z))
    s.put(K('load_chain', lambda: union(*[tube(44, 26, 11, (0, 0, -5.5)).rotate((90, 0, 90 if i % 2 else 0)).translate((0, 0, -488-25.8*i)) for i in range(18)]), 'steel'), at=(xt, y, z)); s.put(K('hoist_hook', lambda: union(cyl(90, 121.5, (0, 0, -1070), c=8), cyl(46, 60, (0, 0, -1120)), cut(tube(190, 104, 46, (-23, 0, -1200), 'x'), box(200, 110, 70, (0, 78, -1168)))), 'forged'), at=(xt, y, z))
CXB_ = 3130
for y in RWY: charger_hoist(y)
for t_ in TC_Y: charger_hoist(t_-2548, y0=True)                                    # over the silencer, which stands 637 out when it is free
for y in RWE: charger_hoist(y, 6250, 5850)                                          # behind the uptake: over the gas elbow and the inlet casing, 500 drawn out; they are set down on the upper platform
def uptake_seats(y):
    """two ship's beams under the spring supports of the uptake, their tops at Z 11260 as the turbocharger's owner asks, hung from two beams under the roof beams"""
    a = max(q for q in ROOF_Y if q < y); b = min(q for q in ROOF_Y if q > y)
    for x in (3820, 4540):
        s.put(K(f'uptake_carrier_{b-a:.0f}', lambda: xz(isec(120, 200, 12, 8), -130, b-a+130), 'paint_white'), at=(x, a, ZRB-200.3)); [through_bolts(16, [mat((x+u*38, y_+v*45, ZRB-12.6), (180, 0, 0)) for u in (-1, 1) for v in (-1, 1)], 30.3) for y_ in (a, b)]
        for q in (-1, 1):
            H = ZRB-200.3-11260-.6; s.put(K('uptake_hanger', lambda: union(box(60, 60, H-20, (0, 0, H/2), 4), *[box(118, 150, 14, (0, 0, zz), 1) for zz in (7, H-7)]), 'paint_white'), at=(x, y+q*660, 11260.3))
            through_bolts(16, [mat((x+u*38, y+q*660+v*52, 11274.6)) for u in (-1, 1) for v in (-1, 1)], 26.3); through_bolts(16, [mat((x+u*38, y+q*660+v*52, ZRB-200.3-14.6), (180, 0, 0)) for u in (-1, 1) for v in (-1, 1)], 26.3)
    for q in (-1, 1): s.put(K(f'uptake_seat_beam_{"ab"[q > 0]}', lambda: cut(yz(isec(150, 200, 12, 8), 0, 900), [cyl(12.8, 40, (280-q*24+a*88, b*46, 180)) for a in (-1, 1) for b in (-1, 1)]), 'paint_white'), at=(3740, y+q*660, 11060))
for y in UPY: uptake_seats(y)
HATCH = [(3000, 3800, -3700, -2700), (-3800, -3000, 26300, 27300)]                    # ladder hatches down to the tank top, one at each end
def floor():
    """the plates people walk on, 8 thick, top at shaft height as the maker draws it (P2 p. 18-27), cut round everything that goes down through them, with 6 mm of air (bolts 1 mm); the lower half of the engine stands in the well below. They lie on angles across a grid of channels on posts from the tank top"""
    from shapely.geometry import Polygon, Point, box as sb; from shapely.ops import unary_union
    out = []; z0, z1 = ZF-7.9, ZF-1; low = []
    for n in SUBS:
        if not os.path.exists(f'{OUT}/{n}.npz'): continue
        d = np.load(f'{OUT}/{n}.npz'); m = json.loads(str(d['meta'])); part, T = d['part'], d['T'].astype(float); B = np.array([[d[f'v{i}'].min(0), d[f'v{i}'].max(0)] for i in range(len(m))], float); c, h = B.mean(1)[part], ((B[:, 1]-B[:, 0])/2)[part]
        C = np.einsum('nij,nj->ni', T[:, :3, :3], c)+T[:, :3, 3]; H = np.einsum('nij,nj->ni', np.abs(T[:, :3, :3]), h)
        for i in np.where((C[:, 2]-H[:, 2] < z1) & (C[:, 2]+H[:, 2] > z0))[0]:
            k = int(part[i]); lo, hi = C[i]-H[i], C[i]+H[i]
            try: w = solid(d[f'v{k}'], d[f'f{k}']).transform(T[i][:3]) ^ bx((*lo[:2]-9, z0), (*hi[:2]+9, z1)); P = [Polygon(np.asarray(p)).buffer(0) for p in w.project().to_polygons() if len(p) > 2]
            except ValueError: P = [sb(*lo[:2], *hi[:2])]
            if P: g = unary_union(P); b_ = g.bounds; out.append(g.buffer(1.2 if min(b_[2]-b_[0], b_[3]-b_[1]) < 26 else 6, 3))
        J = np.where((C[:, 2]-H[:, 2] < ZF-9) & (C[:, 2]+H[:, 2] > Z_FLOOR-20))[0]; low += [(C[i]-H[i], C[i]+H[i]) for i in J]
    hole = unary_union(out); hole = unary_union([Polygon(q.exterior) for q in getattr(hole, 'geoms', [hole])]+[sb(q[0], q[2], q[1], q[3]) for q in HATCH]+[Point(*q).buffer(34) for q in ((-3000, YA+810), (-2580, -3300))]+[Point(*q[4]).buffer(q[2]/2+6) for q in DOWN]).simplify(.4); nx, ny = 14, 18; W, L = (X1-X0)/nx, (YB-YA)/ny
    low += [(np.array(p)-34, np.array(q)+34) for p, q in (((-3000, YA+800, ZF-330), (-3000, -3300, ZF-330)), ((-3000, -3300, ZF-330), (-2580, -3300, ZF-330)))]      # the pipe of the fire bottles, laid later
    low += [(np.array(p), np.array(q)) for p, q in LAID]+[(np.array([*(q[4]-q[2]/2-10), -1000]), np.array([*(q[4]+q[2]/2+10), 0])) for q in DOWN]
    lo_, hi_ = np.array([q[0] for q in low]).reshape(-1, 3), np.array([q[1] for q in low]).reshape(-1, 3)
    stands = lambda a, b: not ((lo_ < np.array(b, float)).all(1) & (hi_ > np.array(a, float)).all(1)).any()
    for i in range(nx):
        for j in range(ny):
            q = sb(X0+i*W+1, YA+j*L+1, X0+(i+1)*W-1, YA+(j+1)*L-1); g = q.difference(hole)
            for u in getattr(g, 'geoms', [g]):
                if u.is_empty or u.area < 2e4: continue
                if u.area > .9999*q.area: s.put(K('floor_plate', lambda: box(W-2, L-2, 8, (W/2, L/2, -4), .6), 'paint_grey'), at=(X0+i*W, YA+j*L, ZF)); continue
                a = CS([np.array(u.exterior.coords[:-1]) if u.exterior.is_ccw else np.array(u.exterior.coords[:-1])[::-1]])
                for h_ in u.interiors: a = a-CS([np.array(h_.coords[:-1]) if h_.is_ccw else np.array(h_.coords[:-1])[::-1]])
                nm = f"floor_plate_cut_{sum(k.startswith('floor_plate_cut') for k in s.P)+1}"; s.put(s.part(nm, M.extrude(a, 8), 'paint_grey'), at=(0, 0, ZF-8))
    zt = Z_FLOOR; zp = ZF-8.3                                                               # under the plates: bearers along X under every joint and middle, on posts
    for j in range(2*ny+1):
        y = YA+j*L/2+(90 if j == 0 else -90 if j == 2*ny else 0); run = None; xs = np.linspace(X0+20, X1-20, 2*nx+1)
        for a, b in zip(xs, xs[1:]):
            if not stands((a, y-45, zp-140), (b, y+45, zp)): continue
            if any(q[0]-60 < b and a < q[1]+60 and q[2]-60 < y < q[3]+60 for q in HATCH): continue
            if hole.contains(sb(a, y-45, b, y+45)): continue
            l_ = round(b-a-1, 1); s.put(K(f'floor_bearer_{l_:.0f}', lambda: xz([(0, -120), (l_, -120), (l_, 0), (0, 0)], -4, 4)+box(l_, 70, 10, (l_/2, 0, -5))+box(l_, 70, 10, (l_/2, 0, -115)), 'paint_grey'), at=(a+.5, y, zp))
            for x in (a+130, b-130):
                x = next((x+q for q in (0, 130, -130, 260, -260) if a+90 < x+q < b-90 and stands((x+q-95, y-95, zt), (x+q+95, y+95, zp-120))), None)
                if x is not None: H = zp-120.3-zt-20.3; s.put(K('floor_post', lambda: union(cyl(76, H, n=16), box(160, 160, 12, (0, 0, 6), 1), box(130, 90, 10, (0, 0, H-5), 1)), 'paint_grey'), at=(x, y, zt+20.3))
    nx, ny = 6, 10; W, L = (X1-X0)/nx, (YB-YA)/ny; keep = unary_union([sb(*np.minimum(a, b)[:2]-.7, *np.maximum(a, b)[:2]+.7) for a, b in low if a[2] < zt+19.9 and b[2] > zt])      # the tank top of the ship beside the engine's own seating; what only stands on it or is welded to its face cuts nothing
    for i in range(nx):
        for j in range(ny):
            q = sb(X0+i*W+.3, YA+j*L+.3, X0+(i+1)*W-.3, YA+(j+1)*L-.3); g = q.difference(keep)
            for u in getattr(g, 'geoms', [g]):
                if u.is_empty or u.area < 1e5: continue
                a = CS([np.array(u.exterior.coords[:-1]) if u.exterior.is_ccw else np.array(u.exterior.coords[:-1])[::-1]])
                for h_ in u.interiors: a = a-CS([np.array(h_.coords[:-1]) if h_.is_ccw else np.array(h_.coords[:-1])[::-1]])
                nm = f"ship_tank_top_{sum(k.startswith('ship_tank_top') for k in s.P)+1}"; s.put(s.part(nm, M.extrude(a, 20), 'paint_grey'), at=(0, 0, zt))
    for x0, x1, y0, y1 in HATCH:
        for p, q in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1))): rail((p[0], p[1], ZF), (q[0], q[1], ZF))
        H = ZF-zt-20.6; s.put(K('well_ladder', lambda: union(*[box(12, 60, H+1000, (q*200, 0, (H+1000)/2)) for q in (-1, 1)], *[cyl(22, 400, (-200, 0, 250+300*i), 'x', n=12) for i in range(int((H+700)//300))]), 'paint_yellow'), at=(x1-45, (y0+y1)/2, zt+20.3), rot=(0, 0, 90))
SL = lambda H: H*.72                                                                 # length on plan of a flight that climbs H
ST = (EX+900, -3200-SL(F1-ZF)-28), (EX+2350, 2372-SL(F2-F1)), (FX-1350, 900), (FX-1350, 11450)                 # foot of each flight: outside on the exhaust side up to either end, inside on the fuel side
FY = {(1, F1): -3200, (1, F2): 2400, (-1, F1): -1500, (-1, F2): -1500}
XW, XE, YE_ = X0+434.3, X1-434.3, YB-434.3                                          # the flats end at the flanges of the web frames and are welded to them
flat(EX, XE, FY[1, F1], YE_, F1, EX, gate=(ST[0][0]-60, ST[0][0]+810)); flat(EX, XE, FY[1, F2], YE_, F2, EX, gate=(ST[1][0]-60, ST[1][0]+810))
flat(XW, FX, -1500, YE_, F1, FX, (ST[2][0]-60, ST[2][0]+810, ST[2][1]+900, ST[2][1]+SL(F1-ZF)+20, 1)); flat(XW, FX, -1500, YE_, F2, FX, (ST[3][0]-60, ST[3][0]+810, ST[3][1]+900, ST[3][1]+SL(F2-F1)+20, 1))
def ledge(a, b, z, wall):
    """grating between two web frames, from the edge of a flat to the stiffeners of the wall, on an angle bar along these"""
    with s.frame(at={'X0': (X0, (a+b)/2, z), 'X1': (X1, (a+b)/2, z), 'YB': ((a+b)/2, YB, z)}[wall], rot=(0, 0, {'X0': -90, 'X1': 90, 'YB': 180}[wall])):      # local +Y into the room
        L = b-a; s.put(K(f'ledge_grating_{L:.0f}', lambda: union(*[box(L, 4, 30, (0, 166+q*41, -15)) for q in range(7)], *[box(6, 254, 8, (q, 289, -4)) for q in np.arange(-L/2+50, L/2, 100)], *[box(6, 260, 32, (q*(L/2-3), 292, -16)) for q in (-1, 1)]), 'galv')); s.put(K(f'ledge_angle_{L:.0f}', lambda: union(box(L, 6, 50, (0, 162.8, -57.3)), box(L, 50, 6, (0, 184.8, -35.3))), 'paint_white')); s.put(K(f'ledge_bar_{L:.0f}', lambda: box(L, 40, 12, (0, 401, -38.3)), 'paint_white'))
for z in (F1, F2):
    for w_, X_, q in (('X0', X0, -1), ('X1', X1, 1)):
        for k in range(1, 14):
            a, b = max(YA+350+2800*k+91, FY[q, z]+5), YA+350+2800*(k+1)-91
            if b-a > 500: ledge(a, b, z, w_)
    for k in range(0, 8):
        a, b = max(X0+350+2800*k+91, X0+435), min(X0+350+2800*(k+1)-91, X1-435)
        for u, v in (((a, min(b, FX)), (max(a, EX), b)) if z == F1 else ((a, b),)):
            if v-u > 300: ledge(u, v, z, 'YB')
for x, q in ((EX+240, 1), (FX-240, -1)):
    for z0, z1, y_ in ((ZF, F1-292, FY[q, F1]), (F1, F2-292, FY[q, F2]), (F2, ZT-620, None)):
        for y in (np.arange(y_+(2800 if q < 0 else 0), YB-1500, 5600)-140 if y_ is not None else np.array(ROOF_Y[(3 if q > 0 else 5)::2])-140): H = z1-z0-.5; s.put(K(f'stanchion_{H:.0f}', lambda: union(cyl(219, H), box(380, 380, 24, (0, 0, 12), 2), box(360, 360, 20, (0, 0, H-10), 2), *[box(330, 12, 150, (0, 0, 95)).rotate((0, 0, a)) for a in (0, 90)]), 'paint_white'), at=(x, y+140, z0)); s.bolted(24, [mat((x+a*150, y+140+b*150, z0+24)) for a in (-1, 1) for b in (-1, 1)])
for (x, y), z0, z1 in zip(ST, (ZF, F1, ZF, F1), (F1, F2, F1, F2)): stairs(x, y, z0, z1)
# under and over the flats
G, W_, Cl = 'paint_green', 'paint_grey', 'cladding'
STAY = [y for y in PLANES if not any(q-1500 < y < q+1500 for q in TC_Y)]                   # the engine's lateral stays may stand at these places at F2
for z, side in ((F1, 1), (F2, 1), (ZT-620, 1), (F1, -1), (F2, -1), (ZT-620, -1)):
    up = z > F2; a = EX+480 if side > 0 else X0+500; top = ZT-620 if up else z-292; y0 = IN_A if up else FY[side, z]+100; HY[0] = -3200 if side > 0 else -1500
    w = bank(a, z-760, (168, 114, 219, 89, 60), y0, IN_B, top, random.sample((G, W_, Cl, 'steel', 'paint_red', G, Cl), 5)); tray(a+(1580 if side > 0 else 750), z-520, 300 if side > 0 else 400, y0, IN_B, hang=top); m3_ = random.sample((G, Cl, W_, Cl), 3)
    if side > 0: tray(EX+4200, z-560, 300, y0, IN_B, 7, hang=top); bank(a+1850, z-900, (273, 324, 140), y0, IN_B, top, m3_)
    elif up: bank(X0+1950, z-900, (219, 168), y0, IN_B, top, m3_[:2]); tray(X0+2290, z-560, 300, y0, IN_B, 7, hang=top)
    else:
        tray(X0+750, z-560, 300, y0, IN_B, 7, hang=top); h_ = ST[2 if z == F1 else 3][1]
        for u, v in ((y0, h_-300), (h_+SL(F1-ZF if z == F1 else F2-F1)+300, IN_B)): bank(FX-1250, z-800, (168, 114), u, v, top, m3_[:2]) if v-u > 3000 else None
    if not up: [tube_lamp((EX+22 if side > 0 else FX-30, y, z-420), (-.25*side, 0, -1), top=top) for y in np.arange(HY[0], YB-2400, 2800)+1400 if y > y0-500 and (z == F1 or side < 0 or min(abs(y-q) for q in STAY) > 900)]
    for y in hung(y0, IN_B, top)[::2 if up else 1]: tube_lamp((a+w/2, y, z-760-219*.72-15-23-22.7-113), along='bar')                      # under the crossbar of the pipe hangers
HY[0] = -3200; duct(EX+4180, F1-900, 700, 500, FY[1, F1]+100, IN_B, F1-292); duct(EX+4250, F2-965, 800, 600, FY[1, F2]+100, IN_B, F2-292); HY[0] = -1500
for x, z in ((-3300, 16400), (400, 16350)): duct(x, z, 1000, 750, IN_A, IN_B, ZT-620)
WR = bank(-2200, 16300, (273, 219, 168, 114), IN_A, IN_B, ZT-620, (Cl, G, 'paint_red', W_)), bank(3960, 16450, (324, 219), IN_A, IN_B, ZT-620, (Cl, Cl)); tray(1700, 16600, 500, IN_A, IN_B, 10, hang=ZT-620)
for y in hung(IN_A, IN_B, ZT-620):                                                   # over the crane, which passes 100 under them
    tube_lamp((2700, y, 15930), w=3.0, along='bar', top=ZT-620); tube_lamp((-2200+WR[0]/2, y, 16300-273*.72-15-45.7-112.7), w=3.0, along='bar'); tube_lamp((3960+WR[1]/2, y, 16450-324*.72-15-45.7-112.7), w=2.0, along='bar')
def hung_flood(at, to, w):
    """a floodlight on a pole from the roof beam above it"""
    flood(at, to, w); p = (aim(at, np.array(to, float)-np.array(at, float))@np.array([0, 0, -220.0, 1]))[:3]; L = round(ZT-620-p[2]-.6, 1)
    s.put(K(f'flood_pole_{L}', lambda: union(cyl(60, L), box(200, 200, 12, (0, 0, L-6), 1), box(150, 90, 14, (0, 0, 7)), sphere(110)), 'paint_white'), at=(*p[:2], ZT-620-.3-L))
for y in [q for q in ROOF_Y if q not in RWY][::2]: hung_flood((EX-250, y, ZT-3900), (2500, y+1300, 6000), 1.0)
for y in ROOF_Y[2::2]: hung_flood((FX+50, y, ZT-3900), (-1200, y+1700, 6500), .8)
# crane: its bridge runs over the covers, the rail unit and the bay beside the platforms, and stops short of the uptakes
CXA, CXB, CZ, CY_ = -4700, CXB_, HOOK+890, 18050; LB = CXB-CXA                       # rails, middle of the hook block when it is highest, where the crane stands
for x in (CXA, CXB): s.put(K('crane_rail', lambda: ibeam(YB-YA-340, 520, 260, 20), 'paint_grey'), at=(x, YA+170, CZ-490))
for y in ROOF_Y:                                                                   # hung from every roof beam by a frame that goes round the outside of the carriage
    for x, q in ((CXA, 1), (CXB, 0)): s.put(K('crane_rail_hanger', lambda: union(box(180, 260, ZT-620-(CZ-490)+42, (420, 0, (ZT-620-(CZ-490)-42)/2)), box(640, 220, 42, (190, 0, -21.4)), xz([(-120, -42), (330, -42), (330, -330), (240, -330)], -8, 8), xz([(330, -330), (510, -330), (510, 2), (330, 2)], -40, 40), box(420, 300, 24, (420, 0, ZT-620-(CZ-490)-12.4))), 'paint_white'), at=(x, y, CZ-490), rot=(0, 0, 180*q)); Q = [mat((x+(q*-2+1)*(420+a*165), y+b*105, ZT-644.9), (180, 0, 0)) for a in (-1, 1) for b in (-1, 1)]; s.bolted(24, Q, L=66); s.many(K('nut_m24', lambda: nut(24), 'black_bolt'), [q@mat((0, 0, -42.8), (180, 0, 0)) for q in Q])
for y in (CY_-850, CY_+850): s.put(K('crane_girder', lambda: union(box(LB, 420, 700)-box(LB+10, 390, 660), *[box(12, 380, 660, (q, 0, 0)) for q in np.arange(-LB/2+110, LB/2, 1270)]), 'paint_yellow'), at=((CXA+CXB)/2, y, CZ+840))
for x in (CXA, CXB): s.put(K('crane_carriage', lambda: union(box(400, 2700, 240, (0, 0, 350), 20), *[box(30, 2700, 330, (k*110, 0, 200), 4) for k in (-1, 1)])-union(*[cyl(414, 134, (-67, q, 210.3), 'x') for q in (-1000, 1000)], *[cyl(90.6, 300, (-150, q, 210.3), 'x') for q in (-1000, 1000)]), 'paint_yellow'), at=(x, CY_, CZ+20)); [s.put(K('crane_wheel', lambda: union(cyl(400, 120, (-60, 0, 0), 'x', c=8), cyl(90, 250, (-125, 0, 0), 'x')), 'forged'), at=(x, CY_+q, CZ+230.3)) for q in (-1000, 1000)]
CX_ = -3460                                                                        # parked over the place where the maker sets the piston down, 3460 from the middle of the engine (same drawing)
s.put(K('crab', lambda: union(cut(box(1460, 2160, 160, (0, 0, 80), 10), box(420, 700, 400)), cyl(480, 1340, (-670, 0, 480), 'x', c=10), *[box(60, 560, 560, (q*690, 0, 400), 8) for q in (-1, 1)], box(420, 560, 520, (300, -740, 400), 12)), 'paint_yellow'), at=(CX_, CY_, CZ+1190.3))
for q in (-150, -50, 50, 150): s.put(K('crane_rope', lambda: cyl(22, 1330, n=8), 'steel'), at=(CX_+q, CY_+(251.2 if abs(q) > 100 else -251.2), CZ+340.4))
s.put(K('hook_block', lambda: union(cyl(620, 260, (-130, 0, 0), 'x', c=12), box(300, 520, 560, (0, 0, 60), 20), cyl(120, 330, (0, 0, -600)), cut(tube(420, 250, 130, (-65, 0, -760), 'x'), box(300, 260, 200, (0, 230, -640)))), 'paint_yellow'), at=(CX_, CY_, CZ))
# machinery: floor and both flats
for i, y in enumerate(np.arange(1500, 27000, 4300)): pump((EX+1700, y, ZF), 90 if i % 2 else 90, 219 if i % 3 else 168)
for y in (3300, 7600, 16200): plate_cooler((EX+3600, y, ZF), 90)
for y in (12000, 21500): tank((EX+3700, y, ZF), 0)
cabinets((FX-3000, 9000, ZF), 90, 9) if False else None
for y in (4700, 6900, 9100): purifier((X0+1250, y, ZF), -90)
for i in range(5): pump((X0+1500, 11200+i*3700, ZF), 90, 168)
with s.frame(at=(X1-900, 2000, F1), rot=(0, 0, -90)): cabinets((-6*800, -160, 0), 0, 6)
for i in range(5): bottle((X1-1900, 9500+i*1300, F1))
for i, y in enumerate((17500, 22000)): tank((X1-1900, y, F1), 0, 1300, 3000)
for i in range(1, 4): purifier((X0+1250, 500+i*3300, F1), -90)
for y in (15500, 20500): tank((X0+1420, y, F1), 0, 1300, 3400, 'lagging')
for y in (4500, 11700, 19000): tank((X1-1900, y, F2), 0, 1400, 3200, 'cladding' if y != 11700 else 'lagging')
for i in range(4): bottle((X0+1300, 1500+i*1400, F2)); plate_cooler((X0+1600, (8540, 16800, 20500)[i], F2), -90, 50) if i < 3 else None
floor_mains(); floor()                                                                 # after everything that goes down through the plates
# bulkhead behind the engine: pipes, trays, boxes, a door
WX = [X0+350+2800*k for k in range(2, 6)]                                            # web frames of the end wall behind the engine
for z, od, m in ((1200, 219, G), (1650, 168, W_), (2050, 114, 'paint_red'), (5200, 324, Cl), (5800, 219, G), (10700, 273, Cl), (11150, 168, W_), (11500, 114, G)):
    n = 4; L = (EX-FX)/n; b = 1.6*od+60
    for i in range(n+1): s.joint((FX+i*L, YB-900, z), (1, 0, 0), od)
    for x in WX: s.clamp((x, YB-900, z), (1, 0, 0), od, (0, 465.6, 0))
    for i in range(n):
        e = 1.3*od+33 if i == 1 and od < 200 else 0; xm = FX+i*L+L*.45
        for x_, l_ in ((FX+i*L+2, L-4),) if not e else ((FX+i*L+2, L*.45-e-2), (xm+e, L*.55-e-2)): s.put(K(f'end_main_{od}_{m}_{l_:.0f}', lambda: tube(od, od-14, l_, (0, 0, 0), 'x'), m), at=(x_, YB-900, z))
        if e: s.valve((xm, YB-900, z), (1, 0, 0), od, (0, -1, 0)); on_valve((xm-e+1.5, YB-900, z), (1, 0, 0), od); on_valve((xm+e-1.5, YB-900, z), (-1, 0, 0), od)
    for x, q in ((FX, -1), (EX, 1)): s.put(K(f'end_bend_{od}_{m}_{q}', lambda: sweep([(q*2, 0, 0), (q*b, 0, 0), (q*b, 894.5, 0)], od, None, od-14), m), at=(x, YB-900, z)); through(x+q*b, z, od, 'YB')
for x in WX:
    for z in (7300, 3300): s.put(K('lamp_rail', lambda: box(1000, 40, 60), 'galv'), at=(x, YB-434-20.3, z)); tube_lamp((x, YB-434-40.6-112.7, z), (0, -1, 0), 'x')
grating(FX, EX, YB-2400, YE_, F2); rail((FX, YB-2400, F2), (EX, YB-2400, F2), t0=31)                # the bridge behind the engine from flat to flat, on brackets from the web frames
for x in WX: s.put(K('bridge_bracket', lambda: ibeam(YE_-5-YB+2400-40, 240, 140), 'paint_white'), at=(x, YB-2360, F2-270.3))
s.put(K('bridge_edge', lambda: box(EX-FX-1, 12, 240, (0, 0, 120)), 'paint_white'), at=((EX+FX)/2, YB-2366.3, F2-272.3))
WEB = [YA+350+2800*k for k in range(3, 15, 2)]                                       # lamps stand on the flanges of the web frames
for y in WEB: [bulk_lamp((X_-f*434.4 if False else X_+f*434.4, y, z), (f, 0, 0)) for X_, f, zs in ((X1, -1, (900, 2000, F1+1500)), (X0, 1, (900, 2000)), (X0, 1, (F2+2320, F2+2700))) for z in [next((z for z in zs if free((X_+(0 if f < 0 else 0)+(-660 if f < 0 else 436), y-100, z-100), (X_+(-436 if f < 0 else 660), y+100, z+100))), None)] if z]
for y in (1200, 6000, 10800, 15600, 20400): manifold((FX-770, y, ZF), 90, 8) if y > 3000 else None; manifold((EX+770, y+2200, ZF), -90, 8)
for y in (4200, 8900, 15000, 21500): manifold((FX-800, y, F1), 90, 6, 89, 2700); manifold((EX+770, y+2200, F2), -90, 6, 89, 2900)
for y in (6300, 12600, 18800): manifold((EX+770, y+2200, F1), -90, 6, 114, 2700)
def fire_bottles():
    """ten bottles of 45 kg carbon dioxide for the piston undersides and the receiver (fourteen cylinders: P2 p. 18-172), on the floor at the free end, a header over them, one pipe under the floor plates to the maker's connection 35 (P1 p. 16-40): X -2580, Y -1962.5, Z 6325.7"""
    x0, y0 = -1150, YA+620; zh = ZF+1900
    for i in range(10):
        x = x0+i*330; s.put(K('fire_bottle', lambda: lathe([(0, 0), (112, 0), (133, 22), (133, 1290), (110, 1370), (48, 1420), (40, 1500), (0, 1500)], 40), 'paint_red'), at=(x, y0, ZF+.3)); s.put(K('fire_bottle_valve', lambda: union(cyl(52, 90), cyl(26, 90, (0, 0, 45), 'y'), box(90, 26, 18, (0, 0, 98), 3)), 'brass'), at=(x, y0, ZF+1500.6))
        s.put(K('fire_bottle_hose', lambda: sweep([(0, 90.5, 0), (0, 190, 0), (0, 190, 330.6)], 20, 60, n=10), 'cable_black'), at=(x, y0, ZF+1545.6))
    s.put(K('fire_header', lambda: cyl(48.3, 3500, (0, 0, 0), 'x', n=20)-cyl(40, 3450, (-5, 0, 0), 'x', n=20), 'paint_red'), at=(x0-200, y0+190, zh))
    for z in (500, 1150): s.put(K('fire_bottle_strap', lambda: union(box(3400, 8, 60, (1485, 138.5, 0)), box(3400, 40, 60, (1485, -153.5, 0)), *[box(8, 300, 60, (q, -8, 0)) for q in (-190, 3160)]), 'paint_grey'), at=(x0, y0, ZF+z))
    for q in (-190, 3160): s.put(K('fire_rack_post', lambda: union(box(60, 60, 1960, (0, 0, 980)), box(160, 120, 12, (0, 0, 6), 1)), 'paint_grey'), at=(x0+q, y0-203.8, ZF+.3)); s.put(K('fire_header_arm', lambda: box(40, 395, 12, (0, 197.5, 0)), 'paint_grey'), at=(x0+q, y0-173.5, zh-30.4))
    X, Y, Z = -2580, -1962.5, 6325.7; ZU = ZF-330; xh = x0-200; XU = X-420; P = [(xh-.4, y0+190, zh), (XU, y0+190, zh), (XU, y0+190, ZU), (XU, -3300, ZU), (X, -3300, ZU), (X, -3300, Z), (X, Y-1, Z)]      # under the plates it keeps clear of the gauges at the pumps
    s.put(K('fire_pipe', lambda: sweep([np.array(p)-P[0] for p in P], 48.3, 120, 40, n=20), 'paint_red'), at=P[0]); s.put(K('fire_flange', lambda: tube(140, 48.8, 16, c=1)-union(*[cyl(19, 60, (52.5*cos(a), 52.5*sin(a), -20)) for a in (45, 135, 225, 315)]), 'steel'), at=(X, Y-.5, Z), to=(0, -1, 0))
    for x, y in ((XU, y0+190), (X, -3300)): s.put(K('fire_floor_collar', lambda: tube(130, 49, 10, c=1), 'paint_grey'), at=(x, y, ZF+.2))
fire_bottles()
bench((X1-1170, 25750, F1), -90); bench((X1-1170, -2250, ZF), -90)                   # clear of the mains along the bulkhead; the board stands on two posts at the back of the bench
for x, face in ((X0, 1), (X1, -1)):                                                 # mains along the long bulkheads from end wall to end wall, clear of the doors, held at the web frames
    for z, od, m in ((300, 168, G), (620, 114, W_), (1250, 219, Cl), (4500, 140, G), (5200, 89, 'paint_red'), (6300, 219, W_), (10550, 168, G), (10900, 114, Cl), (11600, 273, Cl), (12200, 140, W_)):
        n = 8; L = (IN_B-IN_A)/n; X = x+face*(470+od/2)
        for i in range(n): s.put(K(f'wall_main_{od}_{m}', lambda: tube(od, od-12, L-4, (0, 2, 0), 'y'), m), at=(X, IN_A+i*L, z)); s.joint((X, IN_A+i*L, z), (0, 1, 0), od) if i else None
        for k in range(1, 15): s.clamp((X, YA+350+2800*k, z), (0, 1, 0), od, (-face*(35.6+od/2), 0, 0))
        through(X, z, od, 'YA'); through(X, z, od, 'YB')
# ---------------------------------------------------------------- doors, spare exhaust valves in their rack, signs, tool boards
def door(at, a):
    """watertight door 800 x 1700 with coaming, eight dogs, hinges, port light; faces local -Y"""
    with s.frame(at=at, rot=(0, 0, a)):
        s.put(K('door_coaming', lambda: union(plate(rrect(1080, 2000, 190)-rrect(820, 1740, 150), 26).rotate((90, 0, 0)), plate(rrect(860, 1780, 160)-rrect(820, 1740, 150), 120).rotate((90, 0, 0))), 'paint_cream'), at=(0, 0, 1180))
        s.put(K('door_leaf', lambda: union(plate(rrect(930, 1850, 170)-circ(0, 520, 250), 12).rotate((90, 0, 0)), *[box(860, 46, 12, (0, -34, z)) for z in (-600, -150, 250)], *[box(12, 46, 1500, (x, -34, -60)) for x in (-210, 210)]), 'paint_grey'), at=(0, -120.3, 1180))
        s.put(K('door_port_ring', lambda: tube(330, 240, 34).rotate((90, 0, 0)), 'brass'), at=(0, -132.5, 1700)); s.put(K('door_port_glass', lambda: cyl(239.6, 10).rotate((90, 0, 0)), 'glass'), at=(0, -140, 1700)); s.bolted(12, [aim((132*cos(q)+0, -166.7, 1700+132*sin(q)), (0, -1, 0)) for q in range(0, 360, 45)])
        for x, z in [(q*478, r) for q in (-1, 1) for r in (560, 1180, 1800)]+[(0, 330), (0, 2030)]: s.put(K('door_dog', lambda: union(cyl(46, 70), box(34, 190, 20, (0, 50, 62), 4), box(60, 60, 14, (0, 0, 7))), 'forged'), T=aim((x, -132.5, z), (0, -1, 0), 20 if x > 0 else 160))
        for z in (760, 1600): s.put(K('door_hinge', lambda: union(cyl(44, 150, (0, 0, -75)), box(240, 16, 90, (110, 0, 0), 3)), 'paint_cream'), at=(-520, -140.5, z))
        s.put(K('door_sign', lambda: box(420, 5, 150, (0, 0, 0)), 'paint_green'), at=(0, -2.8, 2330)); s.put(K('door_sign_man', lambda: union(box(150, 4, 26, (60, 0, 0)), hull(box(4, 4, 80, (140, 0, 0)), box(4, 4, 4, (190, 0, 0))), box(60, 4, 90, (-120, 0, 0))), 'paint_white'), at=(0, -7.5, 2330))
def warning(at, a):
    T = mat(at, (0, 0, a)); s.put(K('sign_board', lambda: box(300, 4, 380, (0, 0, 0), 1), 'paint_white'), T=T); s.put(K('sign_triangle', lambda: plate(poly([(-120, 0), (120, 0), (0, 208)]), 3).rotate((90, 0, 0)), 'paint_yellow'), T=T@mat((0, -2, -40))); s.put(K('sign_mark', lambda: union(box(20, 3, 90, (0, 0, 100)), box(20, 3, 20, (0, 0, 32)), *[box(210, 3, 12, (0, 0, z)) for z in (-30, -60, -90)]), 'plastic_black'), T=T@mat((0, -6.7, -40)))
def spare_valves(at, a, n=2):
    """spare exhaust valve spindles hung by the collar in an angle-iron rack, seat and guide on a pallet beside them"""
    with s.frame(at=at, rot=(0, 0, a)):
        L = 900*n; s.put(K(f'valve_rack_{n}', lambda: union(*[box(80, 80, 2050, (x, y, 1025), 2) for x in (0, L) for y in (-330, 330)], *[box(L, 80, 80, (L/2, y, z), 2) for y in (-330, 330) for z in (300, 1980)], *[box(80, 660, 80, (x, 0, z), 2) for x in (0, L) for z in (300, 1980)], *[cut(box(560, 660, 24, (450+900*i, 0, 1700)), cyl(130, 60, (450+900*i, 0, 1680)), box(130, 400, 60, (450+900*i, -200, 1700))) for i in range(n)], *[box(L, 70, 70, (L/2, y, 1665), 2) for y in (-330, 330)]), 'paint_yellow'))
        for i in range(n):
            s.put(K('spare_spindle', lambda: lathe([(0, 0), (225, 0), (262, 22), (262, 40), (236, 74), (120, 118), (70, 170), (52, 260), (50, 1200), (60, 1210), (60, 1390), (50, 1400), (50, 1560), (42, 1566), (42, 1600), (50, 1606), (50, 1700), (0, 1700)]), 'stainless'), at=(450+900*i, 0, 312)); s.put(K('spare_collar', lambda: tube(210, 102, 60, c=6), 'forged'), at=(450+900*i, 0, 1712)); s.label((450+900*i, -370.2, 1985), (0, -1, 0), 160, 60)
        s.put(K('pallet', lambda: union(*[box(1200, 130, 24, (0, y, 132)) for y in range(-520, 521, 174)], *[box(100, 1170, 90, (x, 0, 75)) for x in (-550, 0, 550)], *[box(1200, 100, 24, (0, y, 18)) for y in (-520, 0, 520)]), 'lagging'), at=(L+900, 0, -5.8))
        s.put(K('spare_seat', lambda: lathe([(255, 0), (400, 0), (400, 130), (370, 160), (330, 160), (330, 260), (300, 300), (270, 300), (270, 60)]), 'stainless'), at=(L+900, 0, 138.4))
def tool_board(at, a):
    T = mat(at, (0, 0, a)); s.put(K('tool_panel', lambda: union(box(2400, 24, 1200, (0, 0, 0), 2), *[box(2460, 40, 40, (0, -4, z)) for z in (-600, 600)]), 'paint_grey'), T=T)
    for i in range(14):
        L = 780-44*i; w = 90-4*i; s.put(K(f'spanner_{i}', lambda: union(box(w*.45, 18, L*.8, (0, 2, 0), 3), cut(cyl(w*1.35, 18, (0, 9, L*.42), 'y'), box(w*.62, 60, w, (0, 0, L*.42+w*.5))), tube(w*1.25, w*.66, 18, (0, 9, -L*.42), 'y')), 'forged' if i % 3 else 'turned'), T=T@mat((-1080+i*166, -39.3, 40+i*8), (0, (i % 3-1)*2, 0)))
for x in (1500, -7400, 9800): door((x, YB-5.3, F2), 0)
door((-7600, YB-5.3, F1), 0); door((X1-5.3, 13000, F2), -90); door((X0+5.3, 22600, F2), 90)

tool_board((X0+175.6, 17350, F2+1750), 90); tool_board((X1-175.6, 9100, F2+1750), -90); tool_board((3750, YB-175.6, F2+1800), 0)
for q in (((-1150, YB-161.7, F2+1900), 0), ((6550, YB-161.7, F2+1800), 0), ((X1-161.7, 14550, F2+1800), -90), ((X0+161.7, 20850, F2+1800), 90), ((-6750, YB-161.7, F1+1800), 0)): warning(*q)
branches()
# ---------------------------------------------------------------- what people have put down, each where there is room for it
def boxed(k, lo, hi, tries):
    """the first of the places at which a box (lo, hi about the place) stands free"""
    return next((p for p in tries if free(np.array(p)+lo, np.array(p)+hi)), None)
for at, a, n in (((7300, 26800, F2), 0, 3), ((X1-1400, 6500, F2), 90, 2)):
    L = 900*n+1560; d = (0, 1) if a else (1, 0); p = boxed('rack', np.array([-660 if a else -100, -100 if a else -660, 5]), np.array([660 if a else L, L if a else 660, 2100]), [(at[0], at[1]+q, at[2]) for q in (0, 200, -200, 400, -400, 700, -700, 1000, -1000, 1500, -1500, 2000, -2000, -2600, 2600, -3200, -3800, -4400, -5000, -6000, -7000, -8000)])
    if p: spare_valves(p, a, n)
    else: print('  no room for spare valves', at)
for x, z, q, l in ((EX+240, ZF, 1, F1), (EX+240, F1, 1, F2), (EX+240, F2, 1, None), (FX-240, ZF, -1, F1), (FX-240, F1, -1, F2), (FX-240, F2, -1, None)):      # a powder extinguisher strapped to every second column
    for y in (np.arange(FY[q, l]+(2800 if q < 0 else 0), YB-1500, 5600) if l else ROOF_Y[(3 if q > 0 else 5)::2])[::2]:
        for u in (-1, 1):
            p = (x, y+u*212.5, z+560)
            if free((p[0]-155, p[1]-(95 if u < 0 else 94), p[2]), (p[0]+155, p[1]+(94 if u < 0 else 95), p[2]+590)): extinguisher(p, 90 if u < 0 else -90); break
for i, (x, y, z) in enumerate(((FX-900, 700, F1), (FX-900, 7300, F1), (EX+700, 700, F1), (EX+700, 8000, F1), (EX+600, 3000, F2), (FX-800, 1200, F2), (FX-800, 14000, F2))):
    p = boxed('drums', np.array([-300, -940, 4]), np.array([920, 300, 1300]), [(x+u, y+v, z) for v in range(0, 5000, 300) for u in (0, 400, -400, 1200, -1200) if x+u+920 < FX-300 or x+u-300 > EX+300])
    if p: [drum((p[0]+(q % 2)*620, p[1]-(q//2)*640, z), ('paint_red', 'cable_black', 'galv', 'paint_grey')[(i+q) % 4]) for q in range(3)]
for i in range(26):                                                                # terminal boxes on slotted rails across the stiffeners of the end wall
    w = 320+80*(i % 3)
    for _ in range(60):
        k = random.randrange(8, 21); x, z = X0+350+700*k+350+random.uniform(-60, 60), random.choice((700, 2300, 4700, 5300, 8700))
        if not free((min(x-w/2-25, X0+700*k+345), YB-390, z-235), (max(x+w/2+25, X0+700*k+1055), YB-170, z+235)): continue
        for u in (-140, 140): s.put(K('box_rail', lambda: box(686, 56, 41, (0, 0, 0))-box(799, 50, 36, (0, -4, 0)), 'galv'), at=(X0+350+700*k+350, YB-159.6-28, z+u))
        s.put(K(f'jbox_{i%3}', lambda: union(box(w, 160, 420, (0, 0, 0), 8), box(w-20, 14, 400, (0, -86, 0), 3)), 'paint_grey' if i % 3 else 'paint_white'), at=(x, YB-216-80, z)); s.label((x, YB-216-173.2, z+90), (0, -1, 0), 120, 50); break
for X_, face in ((X0, 1), (X1, -1)):                                               # and on the long bulkheads, between the web frames, behind the pipes
    for i, y in enumerate(np.arange(YA+350+2800*2+350, YB-900, 700)):
        w = 340+90*(i % 4); z = (1700, 4950, 8900)[i % 3]+random.randint(-120, 120); x = X_+face*(159.6+56.4+85)
        if i % 2 and random.random() < .5 or not free((x-120, y-355, z-235), (x+100, y+355, z+235+2300)): continue
        for u in (-140, 140): s.put(K('box_rail', lambda: 0, 'galv'), at=(X_+face*(159.6+28), y, z+u), rot=(0, 0, 90 if face > 0 else -90))
        s.put(K(f'wbox_{i%4}_{face}', lambda: union(box(170, w, 460, (0, 0, 0), 8), box(14, w-20, 440, (face*90, 0, 0), 3)), 'paint_grey'), at=(x, y, z)); s.label((x+face*97.2, y, z+100), (face, 0, 0), 120, 50)
        l_ = 1000 if z < 2500 else 2300
        for u in (-60, 60): s.put(K(f'wbox_conduit_{l_}', lambda: cyl(32, l_, n=8), 'galv'), at=(x-face*20, y+u, z+230.4)); [s.clamp((x-face*20, y+u, z+230+q), (0, 0, 1), 32, (-face*(85+56.4-20), 0, 0)) for q in ((700,) if l_ < 2000 else (500, 1700))]
end_wall(YB, -1); end_wall(YA, 1)
def tapped_kinds():
    """screws that have no nut on their axis stand in metal: their hole is their own size, not wider"""
    import re
    nuts = [k for k in s.P if re.match(r'nut_m\d+', k)]; N_ = np.array([q[1][:3, 3] for q in s.I if q[0] in nuts]).reshape(-1, 3); N_ = N_[np.argsort(N_[:, 1])]; got = {}
    for k in list(s.P):
        m = re.match(r'(?:hex|cap)_m(\d+)_', k); z = float(s.P[k][0][:, 2].min())
        if not m or z > -3: continue
        T = [q[1] for q in s.I if q[0] == k]; c = 0
        for q in T:
            p = q[:3, 3]; w = N_[np.searchsorted(N_[:, 1], p[1]+z-5):np.searchsorted(N_[:, 1], p[1]-z+5)]-p; h = w@q[:3, 2]; c += bool(((np.linalg.norm(w-np.outer(h, q[:3, 2]), axis=1) < 1.5) & (h < -1) & (h > z-3)).any())
        if c == 0: got[k] = (int(m[1])-.9, z, .2)
        elif c < len(T): print('  screws with and without a nut under one name:', k, len(T)-c, 'of', len(T), 'without')
    print(len(got), 'kinds of screw stand in metal:', sorted(got)); return got
s.drill(play=.5, skip=('grating_*', 'ledge_grating*', 'floor_plate*', 'main_*', 'wall_*', 'phe_bolt_*', 'duct_cap*'), least=8., axes=tapped_kinds())      # phe_bolt lies across its own Z: drilled as a bolt it would saw the plates through; its slots are drawn
json.dump(LIGHTS, open(OUT+'/hall_lights.json', 'w')); s.save(); print(len(LIGHTS), 'lights')
