"""What people bring when they work on the engine: wire slings, lifting beam and hook for the crankshaft, packing on the bearing edges, planks, rags, paper on the open pins, a few tools. Scenery for single pictures, never counted, told in their captions.
   python dense/rig.py   -> out/rig.npz   Pieces for one picture begin with its name: bed_, shoes_, piston_, side_ (floor of the works beside the engine), tops_ (deck beside the cylinder tops). Workshop frame, millimetres."""
import json, math, os
import numpy as np
from kit import box, cyl, tube, union, cut, hull, sphere, lathe, thread, nut, hexbolt
from layout import CYL, Z_FLOOR
from views import HANG
HERE = os.path.dirname(os.path.abspath(__file__)); rng = np.random.default_rng(96); META, GEO, PART, TT = [], [], [], []
def rot(deg, axis=2):
    a = math.radians(deg); c, s = math.cos(a), math.sin(a); i, j = [(1, 2), (2, 0), (0, 1)][axis]; R = np.eye(3); R[i, i] = R[j, j] = c; R[i, j], R[j, i] = -s, s; return R
def kind(name, body, material):
    if not isinstance(body, tuple): m = body.to_mesh(); body = np.asarray(m.vert_properties)[:, :3], np.asarray(m.tri_verts)
    META.append(dict(name=name, material=material)); GEO.append(body); return len(META)-1
def put(k, at, R=np.eye(3)): T = np.eye(4); T[:3, :3] = R; T[:3, 3] = at; PART.append(k); TT.append(T)
def grid(P):
    """a closed skin from rings of points, P[i, j] = ring i, point j; its ends stay open"""
    n, m = P.shape[:2]; i, j = np.meshgrid(np.arange(n-1), np.arange(m), indexing='ij'); a, b = i*m+j, i*m+(j+1) % m; c, d = a+m, b+m; return P.reshape(-1, 3), np.concatenate([np.stack([a, b, d], -1).reshape(-1, 3), np.stack([a, d, c], -1).reshape(-1, 3)])
def rope(path, d, lay=6.5, strands=6):
    """wire rope of six strands laid round each other, along a line of points"""
    p = np.asarray(path, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; n = int(s[-1]/(d*.13)); q = np.linspace(0, s[-1], n); p = np.stack([np.interp(q, s, p[:, k]) for k in range(3)], -1); t = np.gradient(p, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]
    u = np.cross(t, (0, 1., 0)); u /= np.linalg.norm(u, axis=1)[:, None]; v = np.cross(t, u); m = 54; a = np.arange(m)*2*np.pi/m; tw = 2*np.pi*q/(lay*d); f = strands*(a[None]-tw[:, None])/2; r = d/2*(1-.17*(1-np.abs(np.cos(f))**.55))
    return grid(p[:, None]+r[..., None]*(np.cos(a)[None, :, None]*u[:, None]+np.sin(a)[None, :, None]*v[:, None]))
def sheet(w, h, fold, seed, thick=1.6, torn=0., n=90, curl=0.):
    """cloth or paper thrown down: folds that run through each other, an edge that is not straight"""
    g = np.random.default_rng(seed); x, y = np.meshgrid(np.linspace(-1, 1, n), np.linspace(-1, 1, n)); z = np.zeros_like(x); bx, by = x.copy(), y.copy()
    for k in range(9):
        a = g.uniform(0, np.pi); f = g.uniform(.8, 2.6); ph = g.uniform(0, 6.3); q = np.cos(a)*x+np.sin(a)*y+.25*np.sin(2.1*(np.cos(a+1.3)*x+np.sin(a+1.3)*y)+ph); z += np.maximum(0, np.sin(f*q*2+ph))**3*g.uniform(.3, 1)/(1+.12*f); bx += .05*np.sin(f*y+ph); by += .05*np.sin(f*x-ph)
    for k in range(5, 40, 5): bx += torn*.05*np.sin(k*y*2+k)*np.abs(x)**6; by += torn*.05*np.sin(k*x*2.3-k)*np.abs(y)**6
    z = z*fold/2.2*(1-.75*np.maximum(np.abs(x), np.abs(y))**3)+curl*(np.maximum(np.abs(x), np.abs(y))**6); z -= np.minimum(z.min(), 0); P = np.stack([bx*w/2, by*h/2, z+thick], -1); Q = P-np.array((0, 0, thick)); V = np.concatenate([P.reshape(-1, 3), Q.reshape(-1, 3)]); i, j = np.meshgrid(np.arange(n-1), np.arange(n-1), indexing='ij'); a = i*n+j; b, c, d = a+1, a+n, a+n+1; T = np.concatenate([np.stack([a, b, d], -1).reshape(-1, 3), np.stack([a, d, c], -1).reshape(-1, 3)]); B = T[:, ::-1]+n*n
    e = np.r_[np.arange(n), np.arange(1, n)*n+n-1, (n-1)*n+np.arange(n-2, -1, -1), np.arange(n-2, 0, -1)*n]; e2 = np.roll(e, -1); side = np.concatenate([np.stack([e, e+n*n, e2+n*n], -1), np.stack([e, e2+n*n, e2], -1)]); return V, np.concatenate([T, B, side])
planes = [840+1680*k for k in range(6)]+[13510+1680*k for k in range(6)]                   # middle of the free journals between two throws
# ---- the crankshaft hangs in two pairs of double wire slings from a beam, the beam from the hook of a crane
R, D = 495, 84; zb = HANG+4700
def loop(off):
    a = np.radians(np.linspace(180, 360, 60)); r = R+14+D/2; arc = np.stack([r*np.cos(a), np.full(60, off), r*np.sin(a)], -1); up = lambda s: np.array([(s*(r+(330-r)*(k/12)**1.0), off, (zb-HANG-60)*(k/12)) for k in range(1, 13)]); return np.concatenate([up(-1)[::-1], arc, up(1)])
sl = [kind('bed_sling', rope(loop(0), D), 'wire_rope')]; soft = kind('bed_sling_pad', grid(np.stack([np.stack([rr*np.cos(np.radians(np.linspace(186, 354, 90))), np.full(90, yy), rr*np.sin(np.radians(np.linspace(186, 354, 90)))], -1) for yy, rr in ((-150, 497), (-150, 508), (150, 508), (150, 497), (-150, 497))], 1)), 'packing')
hang = [planes[0], planes[4], planes[7], planes[11]]
for y in hang:
    put(soft, (0, y, HANG))
    for o in (-62, 62): put(sl[0], (0, y+o, HANG))
beam = kind('bed_beam', union(box(560, hang[1]-hang[0]+1400, 60, (0, 0, 470)), box(560, hang[1]-hang[0]+1400, 60, (0, 0, -470)), *[box(40, hang[1]-hang[0]+1400, 900, (q*180, 0, 0)) for q in (-1, 1)], *[box(700, 420, 300, (0, q*(hang[1]-hang[0])/2, -560), 40) for q in (-1, 1)], *[cut(union(box(50, 460, 480, (q*170, 0, 640), 4), box(160, 520, 60, (q*170, 0, 525), 4)), cyl(184, 200, (q*170-100, 0, 750), 'x')) for q in (-1, 1)]), 'paint_yellow')
pin_ = kind('bed_hook_pin', union(cyl(180, 460, (-230, 0, 0), 'x', c=6), cyl(230, 20, (230, 0, 0), 'x'), cyl(230, 20, (-250, 0, 0), 'x')), 'forged')
hook = kind('bed_hook', union(cyl(260, 900, (0, 0, 500)), cut(tube(900, 480, 240, (-120, 0, 160), 'x'), box(400, 700, 400, (0, 420, 420))), hull(box(700, 1100, 200, (0, 0, 1400), 40), box(500, 700, 200, (0, 0, 2300), 40))), 'works_steel')
for a, b in ((0, 1), (2, 3)): put(beam, (0, (hang[a]+hang[b])/2, zb+560)); put(pin_, (0, (hang[a]+hang[b])/2, zb+1310)); put(hook, (0, (hang[a]+hang[b])/2, zb+1300))
fall = kind('bed_fall', rope(np.array([(0., 0, 0), (0, 0, 9000), (0, 0, 18000)]), 52), 'wire_rope')                  # from the hook block up to the crab of the crane, far above the picture
for a, b in ((0, 1), (2, 3)):
    for x in (-210, 210):
        for y in (-270, -90, 90, 270): put(fall, (x, (hang[a]+hang[b])/2+y, zb+1300+2390))
# ---- packing on the edges of the open bearings: strips the fitters clip on, none quite alike; a few are missing
strip = kind('bed_packing', cut(box(15, 118, 330, (0, 0, 165), 2), *[cyl(9, 40, (-20, 0, z), 'x') for z in (40, 290)]), 'packing'); lip = kind('bed_edge_strip', box(46, 300, 14, (0, 0, 7), 2), 'packing')
allp = sorted({-840, 23590} | {840+1680*k for k in range(6)} | {13510+1680*k for k in range(6)} | {11830})
for y in allp:
    for q in (-1, 1):
        for o in (-88, 88):
            if rng.random() > .08: put(strip, (q*(684.3+rng.uniform(-1, 1)), y+o+rng.uniform(-9, 9), 14+rng.uniform(0, 34)), rot(rng.uniform(-1.2, 1.2), 0))
# ---- on the decks: planks to walk on, rags, a box, a pot of grease with its brush, spanners
plank = [kind(f'bed_plank_{k}', box(l, w, 46, (0, 0, 23), 3), 'wood') for k, (l, w) in enumerate(((3900, 230), (3300, 200)))]
for k, x, y, a in ((0, -1560, 1700, 90), (0, -1310, 1780, 90.8), (1, 1640, 3380, 89), (0, -1580, 8400, 91), (0, 1500, 15000, 90)): put(plank[k], (x, y, 425), rot(a))
rag = [kind(f'bed_rag_{k}', sheet(620-60*k, 480+50*k, 62, 5+k, 2.), 'cloth') for k in range(3)]
for k, x, y, z, a in ((1, 1560, 2560, 425, 75), (2, -1440, 1100, 471, 130), (0, 1700, 5900, 425, 200)): put(rag[k], (x, y, z), rot(a))
crate = kind('bed_box', cut(union(box(420, 300, 190, (0, 0, 95)), *[box(440, 26, 26, (0, q*152, 150)) for q in (-1, 1)]), box(384, 264, 190, (0, 0, 113))), 'wood'); pot = kind('bed_pot', union(cut(cyl(190, 210), cyl(180, 210, (0, 0, 8))), cyl(180, 130, (0, 0, 6))), 'works_steel'); brush = kind('bed_brush', union(box(34, 12, 210, (0, 0, 105), 4), box(62, 16, 70, (0, 0, -30), 3)), 'wood')
wr = kind('bed_spanner', cut(union(hull(cyl(44, 16, (0, 0, 0)), cyl(34, 16, (430, 0, 0))), cyl(132, 22, (0, 0, -3)), cyl(100, 22, (470, 0, -3))), box(120, 66, 40, (-48, 0, 8)), cyl(58, 40, (470, 0, -10), n=6)), 'zinc_bolt')
for x, y, a in ((-1500, -760, 14), (1330, 4180, 95), (1880, 860, 60)): put(crate, (x, y, 425), rot(a))
put(pot, (1750, -905, 425), rot(0)); put(brush, (1740, -950, 640), rot(-24, 0)); put(wr, (-1290, 760, 428), rot(118)); put(wr, (1400, -930, 428), rot(24)); put(wr, (1330, 2620, 428), rot(160))
# ---- paper laid over the open oil holes of the crosshead pins, held with tape; a roll of tape left standing
import motion
for c in range(1, 15):
    i, j = (c-1)//2, (c-1) % 2; o = np.array((-1700+j*3400, 3000+i*2000, Z_FLOOR+602.))
    put(kind(f'shoes_paper_{c}', sheet(rng.uniform(300, 420), rng.uniform(330, 440), 9, 40+c, 1., .16, 80, rng.uniform(4, 16)), 'paper'), o+(rng.uniform(-25, 25), rng.uniform(-30, 30), 354.5), rot(rng.uniform(-9, 9)))
saddle = kind('shoes_cradle', cut(box(820, 160, 285, (0, 0, 142.5), 5), cyl(903, 400, (0, -200, 600.5), 'y')), 'wood')      # sawn timbers hollowed to the pin, two under each, so that it cannot roll
for c in range(1, 15):
    i, j = (c-1)//2, (c-1) % 2
    for q in (-1, 1): put(saddle, (-1700+j*3400+rng.uniform(-6, 6), 3000+i*2000+q*(240+rng.uniform(-40, 40)), Z_FLOOR+.5), rot(0))
tape = kind('shoes_tape', cut(tube(150, 78, 52), cyl(10, 5, (200, 0, 0))), 'packing')
for c, dx, dy in ((2, 120, 200), (5, -140, -190)): i, j = (c-1)//2, (c-1) % 2; put(tape, (-1700+j*3400+dx, 3000+i*2000+dy, Z_FLOOR+602+356))
# ---- on the floor of the works: what lies about where men have been at it. shoes_: beside the two rows; piston_: behind the stand
F = Z_FLOOR
def hose(pts, d, name, material='rubber'):
    q = np.asarray(pts, float); n = len(q); s = np.arange(n); u = np.linspace(0, n-1, n*14); i = np.clip(u.astype(int), 0, n-2); f = (u-i)[:, None]; g = lambda k: q[np.clip(k, 0, n-1)]; P = .5*(2*g(i)+(g(i+1)-g(i-1))*f+(2*g(i-1)-5*g(i)+4*g(i+1)-g(i+2))*f**2+(3*g(i)-g(i-1)-3*g(i+1)+g(i+2))*f**3)
    t = np.gradient(P, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; v = np.array((0, 0, 1.)); w = np.cross(t, v); w /= np.linalg.norm(w, axis=1)[:, None]; v = np.cross(w, t); a = np.arange(14)*2*np.pi/14; return kind(name, grid(P[:, None]+d/2*(np.cos(a)[None, :, None]*w[:, None]+np.sin(a)[None, :, None]*v[:, None])), material)
def things(tag, spots):
    beam_ = kind(tag+'_timber', box(1500, 150, 150, (0, 0, 75), 5), 'wood'); short = kind(tag+'_block', box(420, 150, 100, (0, 0, 50), 4), 'wood'); board = kind(tag+'_plank', box(2600, 210, 45, (0, 0, 22), 3), 'wood'); rg = [kind(f'{tag}_rag_{k}', sheet(560-50*k, 430+40*k, 70, 71+k, 2.), 'cloth') for k in range(3)]
    line_ = kind(tag+'_chalk_line', box(5200, 9, .6, (0, 0, .7)), 'chalk'); tick = kind(tag+'_chalk_tick', box(260, 11, .6, (0, 0, .7)), 'chalk'); bucket = kind(tag+'_bucket', union(cut(lathe([(0, 0), (112, 0), (150, 270), (156, 270), (156, 276), (146, 276), (146, 270), (0, 270)]), lathe([(0, 8), (106, 8), (143, 290), (0, 290)]))), 'galv')
    chest = kind(tag+'_tool_chest', union(box(620, 300, 250, (0, 0, 125), 8), hull(box(620, 300, 10, (0, 0, 262), 3), box(620, 60, 10, (0, 0, 330), 3)), box(200, 20, 20, (0, 0, 368), 6), *[box(40, 16, 60, (q*200, -156, 250), 3) for q in (-1, 1)]), 'paint_red'); jack = kind(tag+'_jack', union(box(170, 130, 24, (0, 0, 12), 5), cyl(100, 180, (0, 0, 24)), cyl(52, 60, (0, 0, 204)), cyl(66, 14, (0, 0, 264)), cyl(30, 90, (62, 0, 24)), cyl(18, 420, (62, 0, 90), 'x')), 'paint_yellow')
    lampk = kind(tag+'_hand_lamp', union(cyl(34, 150, (0, 0, 40), 'x'), cyl(70, 14, (150, 0, 40), 'x'), *[tube(76, 70, 4, (170+q*32, 0, 40), 'x') for q in range(4)], *[cyl(4, 120, (160, 36*math.cos(k*math.pi/3), 40+36*math.sin(k*math.pi/3)), 'x') for k in range(6)]), 'zinc_bolt'); can = kind(tag+'_oil_can', union(lathe([(0, 0), (75, 0), (75, 120), (22, 175), (16, 175), (0, 175)]), cyl(12, 230, (0, 0, 170)).rotate((0, 32, 0)).translate((-95, 0, 25))), 'zinc_bolt'); spn = kind(tag+'_spanner', cut(union(hull(cyl(44, 16, (0, 0, 0)), cyl(34, 16, (430, 0, 0))), cyl(132, 22, (0, 0, -3)), cyl(100, 22, (470, 0, -3))), box(120, 66, 40, (-48, 0, 8)), cyl(58, 40, (470, 0, -10), n=6)), 'zinc_bolt'); K = dict(timber=beam_, block=short, plank=board, rag0=rg[0], rag1=rg[1], rag2=rg[2], line=line_, tick=tick, bucket=bucket, chest=chest, jack=jack, lamp=lampk, can=can, spanner=spn)
    for k, x, y, z, a in spots: put(K[k], (x, y, F+z), rot(a))
things('shoes', [('timber', 7500, 9500, 0, 62), ('timber', 7670, 9560, 0, 64), ('timber', 7850, 9620, 0, 61), ('timber', 7620, 9520, 150, 66), ('rag0', 7640, 9560, 300, 40), ('plank', 9300, 10900, 0, 40), ('plank', 9500, 10800, 0, 43), ('bucket', 6500, 8950, 0, 0), ('jack', 5300, 8300, 0, 30), ('spanner', 1950, 5500, 4, 60), ('rag1', 1500, 5300, 0, 15), ('block', 2350, 6000, 0, 80), ('spanner', -2150, 5250, 4, 130), ('rag2', -2150, 7100, 0, 70), ('can', 2300, 5850, 0, 200), ('lamp', 6900, 9600, 0, 60)]+[('line', q, y, 0, 90) for q in (-2750, 2750) for y in (5600, 10800, 16000)]+[('tick', q, 3000+2000*i, 0, 0) for i in range(7) for q in (-2750, 2750)])
hose([(12500, 9000, F+10), (10500, 10200, F+10), (8800, 9900, F+10), (7900, 10800, F+10), (6400, 10100, F+10), (6900, 9600, F+30)], 19, 'shoes_cable'); put(len(META)-1, (0, 0, 0))
things('piston', [('timber', 2300, 15600, 0, 25), ('timber', 2360, 15780, 0, 22), ('timber', 2330, 15690, 150, 27), ('block', 1500, 15300, 0, 70), ('rag0', 2350, 15690, 300, 10), ('spanner', 1150, 13500, 4, 15), ('spanner', 1250, 13700, 4, 40), ('rag1', 1150, 14650, 0, 30), ('bucket', 2700, 14300, 0, 0), ('jack', 1450, 15050, 0, 80), ('can', 1300, 14250, 0, 120), ('plank', 3900, 17300, 0, 60), ('plank', 4150, 17250, 0, 63), ('line', 1200, 14000, 0, 90), ('line', 0, 15200, 0, 0), ('tick', 1200, 15200, 0, 45), ('tick', 1200, 15200, 0, -45), ('lamp', 900, 15400, 0, 190)])
hose([(5200, 12400, F+10), (3600, 13000, F+10), (2500, 13800, F+10), (1900, 14700, F+10), (1300, 15600, F+10), (900, 15400, F+30)], 19, 'piston_cable'); put(len(META)-1, (0, 0, 0))
things('side', [('timber', -6300, 13100, 0, 82), ('timber', -6520, 13160, 0, 84), ('timber', -6750, 13080, 0, 80), ('timber', -6400, 13120, 150, 86), ('timber', -6640, 13100, 150, 81), ('rag0', -6500, 13300, 300, 20), ('plank', -5500, 16600, 0, 97), ('plank', -5750, 16500, 0, 94), ('plank', -5600, 16620, 45, 90), ('bucket', -5700, 11900, 0, 0), ('rag1', -5350, 12600, 0, 55), ('jack', -5200, 14400, 0, 40), ('jack', -5300, 14800, 0, 10), ('block', -5250, 13900, 0, 30), ('spanner', -5500, 12200, 4, 35), ('can', -5550, 13500, 0, 200), ('lamp', -5450, 15300, 0, 120),
    ('timber', 7200, 300, 0, 12), ('timber', 7150, 520, 0, 9), ('timber', 7230, 400, 150, 15), ('rag2', 7300, 420, 300, 70), ('plank', 8800, 2300, 0, 60), ('plank', 9050, 2250, 0, 63), ('bucket', 6300, 1500, 0, 0), ('bucket', 8000, -300, 0, 0), ('rag0', 6700, 2300, 0, 10), ('block', 6500, -500, 0, 40), ('block', 6900, -700, 0, 75), ('can', 6450, 1150, 0, 30), ('jack', 6200, 300, 0, 80)])
air = [hose(q, d, f'side_hose_{k}', m) for k, (q, d, m) in enumerate((
    ([(-15000, 21000, F+22), (-11800, 19500, F+22), (-9000, 17900, F+22), (-7600, 15300, F+22), (-6100, 15700, F+22), (-5400, 12900, F+22), (-4400, 11400, F+22), (-3300, 12600, F+22)], 42, 'paint_blue'), ([(-9500, 7800, F+15), (-7500, 9200, F+15), (-6000, 11400, F+15), (-6200, 14700, F+15), (-5000, 16000, F+15), (-5450, 15300, F+30)], 27, 'rubber'),
    ([(15000, 5500, F+17), (11500, 3500, F+17), (9500, 800, F+17), (7800, 1300, F+17), (5600, 1000, F+17), (3300, 2500, F+17)], 31, 'plastic_red'), ([(14000, -3000, F+22), (10800, -800, F+22), (9000, 1700, F+22), (6600, 900, F+22), (5400, 2900, F+22), (3000, 3600, F+22)], 42, 'paint_blue'),
    ([(-6500+(620-24*k/8)*math.cos(k*math.pi/4), 10700+(620-24*k/8)*math.sin(k*math.pi/4)*.94, F+22+k*5.2) for k in range(42)], 42, 'paint_blue')))]
for k in air: put(k, (0, 0, 0))
oil_ = kind('side_drum', union(cyl(572, 880), *[cyl(594, 14, (0, 0, h)) for h in (0, 290, 580, 866)]), 'paint_blue'); [put(oil_, (x, y, F), rot(a)) for x, y, a in ((9600, -600, 0), (10250, -350, 70), (9900, 150, 30))]
# ---- on the deck beside the cylinder tops, at the end of a watch
K_ = 8516-F
things('tops', [('rag0', -2350, 1450, K_, 40), ('spanner', -2300, 2250, K_+2, 80), ('spanner', -2180, 2330, K_+2, 95), ('bucket', -2450, 4850, K_, 0), ('rag2', -2200, 5250, K_, 110), ('can', -2520, 700, K_, 160), ('rag1', -2400, 9300, K_, 10), ('bucket', -2480, 13300, K_, 0)])
put(hose([(-2560, 700, 8528), (-2480, 2600, 8528), (-2250, 3300, 8528), (-2540, 4300, 8528), (-2500, 7000, 8528), (-2300, 8000, 8528), (-2560, 9500, 8528), (-2540, 14000, 8528)], 21, 'tops_hose'), (0, 0, 0))
D2 = os.path.join(HERE, 'out_cut', 'close_piston'); os.makedirs(D2, exist_ok=True)
for file in (os.path.join(HERE, 'out', 'rig.npz'), os.path.join(D2, 'rig.npz')): np.savez(file, meta=json.dumps(META), part=np.array(PART), T=np.array(TT, np.float32), cyl=np.zeros(len(PART), int), **{f'v{i}': np.asarray(v, np.float32) for i, (v, f) in enumerate(GEO)}, **{f'f{i}': np.asarray(f, np.int32) for i, (v, f) in enumerate(GEO)})
print('rig:', len(PART), 'pieces', sum(len(GEO[p][1]) for p in PART), 'triangles')
