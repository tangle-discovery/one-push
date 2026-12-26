"""Do fuel and servo oil have an open way, room by room, from the pump to the spray holes and from the servo rail to the exhaust valve?
  . ~/shop/env.sh; python dense/proofs/fuel/fuelway.py [FOLDER of the solids] [--plant]        exit 1 when a row is not as it must be
A ball is rolled through the free space between the built solids of cylinder 1 (pumps and collector: of the first pump). What it reaches and what it must not reach is printed. A piece that moves in work is first tried
as it stands, then moved by the way printed in the row. --plant puts a plug into one bore and shuts one way: both must be found.
What it does not show: gaps smaller than the ball; whether the way is wide enough for the flow; the parts of a valve that are not drawn (see dense/LIMITS.md)."""
import sys, os, json, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE+'/../..')
from calm import calm; calm(1)
import numpy as np, manifold3d as mf; from scipy import ndimage as nd; from PIL import Image, ImageDraw
A = [q for q in sys.argv[1:] if not q.startswith('--')]; F = A[0] if A else HERE+'/../../out'; PLANT = '--plant' in sys.argv; I = []; S = {}
for s in ('fuel', 'valve', 'cover'):
    z = np.load(f'{F}/{s}.npz'); M = json.loads(str(z['meta'])); V = {}
    for p, T in zip(z['part'], z['T'].astype(float)):
        if p not in V: v = z[f'v{p}'].astype('f4'); V[p] = (v, z[f'f{p}'].astype('u4'), v.min(0).astype(float), v.max(0).astype(float))
        v, f, a, b = V[p]; m, h = (a+b)/2, (b-a)/2; c = T[:3, :3]@m+T[:3, 3]; e = np.abs(T[:3, :3])@h; I.append((s+'.'+M[p]['name'], (s, p), T, c-e, c+e, v, f))
LO, HI = np.array([q[3] for q in I]), np.array([q[4] for q in I])
def solid(q):
    if q[1] not in S: S[q[1]] = mf.Manifold(mf.Mesh(q[5], q[6]))
    return S[q[1]]
def frame(name, near=None):
    L = [q[2] for q in I if q[0] == name]; return L[0] if near is None else min(L, key=lambda T: np.linalg.norm(T[:3, 3]-near))
def space(box, h, T, shift, extra):
    lo, hi = np.array(box[:3], float), np.array(box[3:], float); n = np.ceil((hi-lo)/h).astype(int); R = np.linalg.inv(T); C = np.array([T[:3, :3]@[x, y, z]+T[:3, 3] for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]); a, b = C.min(0), C.max(0); O = np.zeros(n[::-1], bool); L = []
    for i in np.flatnonzero(((LO-150 < b) & (HI+150 > a)).all(1)):
        U = R@I[i][2]; d = next((v for k, v in shift.items() if I[i][0] == k), None)
        if d is not None: U = U.copy(); U[:3, 3] += U[:3, :3]@np.array(d, float)
        L.append(solid(I[i]).transform(np.ascontiguousarray(U[:3])))
    for c, r in extra: L.append(mf.Manifold.sphere(r, 32).translate(tuple(map(float, c))))
    for b in L:
        q = b.bounding_box(); k0 = np.maximum(np.floor((np.array(q[:3])-lo)/h).astype(int)-1, 0); k1 = np.minimum(np.ceil((np.array(q[3:])-lo)/h).astype(int)+1, n)
        if (k1 <= k0).any(): continue
        w = k1-k0; o = lo+k0*h
        for k in range(k0[2], k1[2]):
            P = b.slice(float(lo[2]+(k+.5)*h)).to_polygons()
            if not P: continue
            im = Image.new('1', (int(w[0]), int(w[1]))); d = ImageDraw.Draw(im); ar = lambda q: .5*np.sum(q[:, 0]*np.roll(q[:, 1], -1)-q[:, 1]*np.roll(q[:, 0], -1))
            for q in sorted((np.asarray(q) for q in P), key=lambda q: -abs(ar(q))): d.polygon([((x-o[0])/h-.5, (y-o[1])/h-.5) for x, y in q], fill=int(ar(q) > 0))
            O[k, k0[1]:k1[1], k0[0]:k1[0]] |= np.array(im)
    return O, lo
BAD = 0
def look(title, box, h, ball, seed, yes={}, no={}, T=np.eye(4), shift={}, plug=()):
    global BAD
    O, lo = space(box, h, T, shift, plug); free = nd.distance_transform_edt(~O, sampling=h).astype('f4') > ball/2; L, _ = nd.label(free); del O, free
    def at(p, w=1): k = np.floor((np.array(p, float)-lo)/h).astype(int)[::-1]; q = L[tuple(slice(max(0, j-w), j+w+1) for j in k)]; return set(q[q > 0].tolist())
    s = at(seed); out = []; bad = not s
    for want, D in ((True, yes), (False, no)):
        for n, p in D.items(): r = bool(s & at(p)); ok = r == want; bad |= not ok; out.append(f'{n} {"REACHED" if r else "not reached"}'+('' if ok else ' (WRONG)'))
    BAD += bad; print(f'{"WRONG" if bad else "ok   "} {title} | ball {ball}'+(f' | moved {shift}' if shift else '')+(' | THE START STANDS IN METAL' if not s else '')+' | '+'; '.join(out), flush=True)
def section(x): print('\n'+x)
section('FUEL')
P = frame('fuel.fuel_pump_barrel'); Q = np.linalg.inv(P)@frame('fuel.fuel_pump_plunger', P[:3, 3]); top = Q[2, 3]+[q for q in I if q[0] == 'fuel.fuel_pump_plunger'][0][5][:, 2].max()
PL = 'fuel.fuel_pump_plunger'; c0 = np.linalg.inv(P)@np.r_[P[:3, 3], 1]
E = {q[0]: q for q in I}; off = [q for q in I if q[0] == 'fuel.fuel_pump_barrel'][0]; zb = off[5][:, 2].min()-172        # some kinds are stored about their middle: 172 is the foot of the barrel in fuel.py
low = {PL: (0, 0, 314+zb-top)}; W = lambda x, y, z: (x, y, z+zb)
box = (-60, -60, 300+zb, 190, 60, 640+zb)
look('supply pump, plunger low: feed flange to delivery union', box, 1.5, 6, W(120, 0, 330), {'pump room': W(0, 0, 440), 'under the delivery valve': W(0, 0, 470), 'delivery union': W(0, 0, 612)}, T=P, shift=low)
look('supply pump, plunger as it stands', box, 1.5, 6, W(0, 0, 612), {'pump room': W(0, 0, 440)}, {}, T=P)
COL = (-2550, 5444); y1, y0 = 11078, 9640
MP = (-1883, 9640, 5193)      # on the axis of the pipe, 20 above its lower end on the pump
look('delivery pipe of the first pump to the collector', (-2450, 9600, 5150, -1780, 9680, 5480), 2, 8, (-2380, y0, COL[1]), {'its end at the pump': MP}, {})
look('collector to both rising pipes', (-2700, 9450, 5290, -2390, 11200, 5760), 3, 10, (COL[0], 9700, COL[1]), {'rising pipe 1': (COL[0], y1-95, 5740), 'rising pipe 2': (COL[0], 11180, COL[1]), 'hole of the first delivery': (COL[0]+100, y0, COL[1])})
look('end block of the rail', (-2360, 10700, 7450, -2140, 11130, 7990), 3, 10, (-2250, 11015, 7470), {'rail': (-2250, 10720, 7800)})
look('rail, over the joint to cylinder 2', (-2310, 0, 7740, -2190, 1700, 7860), 4, 10, (-2250, 10, 7800), {'rail of cylinder 2': (-2250, 1690, 7800)})
X = lambda x, y, z: (x-640, y, z-80); CV = 'fuel.control_valve_needle'; box = (-2620, -215, 7400, -2110, 215, 7830); up = {CV: (0, 0, 10)}
rows = {f'metering room {k+1}': X(-1845, y, 7644) for k, y in enumerate((-130, 0, 130))}; rows.update({f'outlet to injection pipe {k+1}': X(-1765, y, 7796) for k, y in enumerate((-160, 0, 160))}); servo = {'bore of the rail valve': X(-1945, 22, 7640)}
look('injection control unit, control valves shut', box, 1.5, 4, (-2250, 0, 7800), {'gallery': X(-1880, 60, 7705), 'round the control valve': X(-1908, 0, 7705)}, {**rows, **servo})
look('injection control unit, control valves lifted', box, 1.5, 4, (-2250, 0, 7800), rows, servo, shift=up)
ends = json.load(open(HERE+'/ends.json')) if os.path.exists(HERE+'/ends.json') else {}
HT = []
for q in I:
    if q[0] == 'fuel.injector_holder' and abs(q[2][1, 3]) < 840: HT.append(q[2])
hz = [q for q in I if q[0] == 'fuel.injector_holder'][0][5][:, 2].min()-60.1; H = lambda x, y, z: (x, y, z+hz)      # as for the barrel
for j, y in enumerate((-160, 0, 160)):      # the pipe itself on a coarse grid, its two ends on a fine one
    q = next(q for q in I if q[0] == f'fuel.hp_pipe_{j+1}'); a = np.array(X(-1765, y, 7796)); T = HT[2-j]; e = T[:3, :3]@H(0, 0, 712)+T[:3, 3]; m = a+[0, 0, 60]
    look(f'injection pipe {j+1}: its lower end on the control unit', (a[0]-60, a[1]-60, a[2]-30, a[0]+60, a[1]+60, a[2]+75), 1, 8, tuple(a-[0, 0, 12]), {'pipe': tuple(m)})
    look(f'injection pipe {j+1}: from end to end', tuple(np.r_[np.minimum(np.minimum(q[3], e), m)-8, np.maximum(np.maximum(q[4], e), m)+8]), 3.5, 9, tuple(m), {'upper end': e})
    look(f'injection pipe {j+1}: its upper end on the injector', (-50, -50, 640+hz, 50, 50, 730+hz), 1, 8, H(0, 0, 712), {'bore of the holder': H(0, 0, 664)}, T=T)
SP, ND = 'fuel.injector_spindle', 'fuel.injector_needle'
for k, T in enumerate(HT):
    box = (-50, -50, 28+hz, 130, 50, 700+hz); hp, room = H(0, 0, 690), H(-10, 0, 42); leak = {'spring room': H(0, 0, 340), 'middle bore': H(0, 0, 600), 'leak ring': H(60, 0, 602)}
    look(f'injector {k+1}: fuel from the top to the room under the needle', box, .8, 2.4, hp, {'side bore': H(-19.5, 0, 300), 'room under the needle': room}, leak, T=T)
    look(f'injector {k+1}: leak oil from the spring room to the ring and its pipe', box, .8, 2.4, H(0, 0, 340), {'middle bore': H(0, 0, 600), 'leak ring': H(60, 0, 602), 'leak pipe': H(100, 0, 602)}, {'fuel, top': hp, 'side bore': H(-19.5, 0, 300), 'room under the needle': room}, T=T)
    tip = (-17, -17, -15+hz, 17, 17, 44+hz); holes = {f'spray hole {i+1}': H(12*math.cos(math.radians(t)), 12*math.sin(math.radians(t)), -4.2) for i, t in enumerate(range(-60, 61, 30))}
    look(f'injector {k+1}: needle on its seat', tip, .1, .4, room, {}, {'sac': H(0, 0, 0), **holes}, T=T)
    look(f'injector {k+1}: needle lifted by 1, seat open by 0.59', tip, .1, .4, room, {'sac': H(0, 0, 0), **holes}, {}, T=T, shift={ND: (0, 0, 1)})
section('SERVO OIL')
look('end block of the servo rail', (-1770, 10700, 7450, -1550, 11130, 7990), 3, 10, (-1660, 11015, 7470), {'rail': (-1660, 10720, 7800)})
U = lambda x, y, z: (x+182, y, z); box = (-1800, -110, 7740, -1520, 200, 8110); SL = 'fuel.valve_control_slide'
way, foot, back = U(-1884, 60, 8066), U(-1842, 60, 8081.5), U(-1800, -80, 8036)
look('valve control unit, slide in the middle', box, 2, 8, (-1660, 95, 7800), {'feed of the slide': U(-1842, 95, 8010), 'room of the slide': U(-1890, 97, 8060) if False else U(-1868, 95, 8036)}, {'under the power piston': way, 'return': back})
look('valve control unit, slide 20 towards the return side', box, 2, 8, (-1660, 95, 7800), {'way up under the power piston': way}, {'return': back}, shift={SL: (0, -20, 0)})
look('valve control unit, slide 20 the other way', box, 2, 8, way, {'return': back}, {'feed of the slide': U(-1842, 95, 8010)}, shift={SL: (0, 20, 0)})
look('arch: over the power piston to the piston of the exhaust valve', (-1760, -120, 8150, 100, 170, 10830), 5, 20, (-1660, 60, 8250), {'port of the drive': (-250, 0, 10745)})
if PLANT:
    section('PLANTED: each of these must be found shut'); b0 = BAD; BAD = 0; T = HT[0]; box = (-50, -50, 28+hz, 130, 50, 700+hz)
    look('side bore of the injector plugged', box, .8, 2.4, H(0, 0, 690), {}, {'room under the needle': H(-10, 0, 42)}, T=T, plug=[(H(-19.5, 0, 300), 5)])
    look('way of the leak oil plugged', box, .8, 2.4, H(0, 0, 340), {}, {'leak ring': H(60, 0, 602)}, T=T, plug=[(H(20, 0, 602), 5)])
    print('both planted plugs found' if not BAD else 'A PLANTED PLUG WAS NOT FOUND'); BAD += b0
print(f'\n{BAD} rows not as they must be'); sys.exit(BAD > 0)
