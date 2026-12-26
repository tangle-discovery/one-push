"""Do the parts of bedplate, frame and shaft that a crew takes off come out? Measured on the built solids of the whole engine.
python3 dense/ways_bed.py [--folder dense/out] [--save] TEST...      TEST: caps shells pads hood pinion casing tie support planted, or all (some ten minutes); caps=9,8 looks at these alone, support=1,14 likewise; --first with caps=12: one side, one cylinder, one crank angle, to the verdict; --sensor-off: the wear sensors beside the bearings are taken off first; --rod-out: they and the rod of the cylinder the cap passes over, with its toggle pipes, its crosshead hung up out of the bay as the order does (left out here, not tested where it hangs)
Ends itself with 3 when bedplate, frame, shaft or running has been built anew since it began.
Each straight leg and each turn about the shaft is swept: the whole leg at once, nothing is stepped over (dense/order/sweep.py; turns by the outline of the part carried round). The support goes in steps, but grown by more than it moves between two of them, so nothing is stepped over there either.
Caps, shells and fore thrust pads are tested with the real shaft, rods and running gear standing at a named crank angle (dense/motion.py); only the crankcase doors count as off. The hall stands too. FREE = no bite of 0.6 mm across and 0.3 deep. The program ends with 1 while any way it looks at is not free; of the two ways tried for a bearing cap one is enough.
--save writes know/ways_bed.txt. The lift of 0.3 mm is from the WinGD X92DF Maintenance Manual 6.3.2, a younger sister engine; the support 94141 is 1430 long after the RTA96C Marine Installation Manual, p. J-10, its other sizes are scaled from the figure there."""
import sys, os, re, math, heapq, hashlib; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import numpy as np, meet, motion; from kit import *; from layout import PLANES, CYL, DEG, R, ROD
A = sys.argv[1:]; SAVE = '--save' in A; FIRST = '--first' in A; RODOUT = '--rod-out' in A; SENSOR = RODOUT or '--sensor-off' in A; FOL = A.pop(A.index('--folder')+1) if '--folder' in A else H+'/out'; A = [q for q in A if not q.startswith('--')]
meet.SUBS.extend([] if 'hall' in meet.SUBS else ['hall']); SUM0 = {s: hashlib.md5(open(f'{FOL}/{s}.npz', 'rb').read()).hexdigest() for s in ('bedplate', 'frame', 'shaft', 'running')}; I = meet.load(FOL); K = meet.K; k, T, lo, hi = I['k'], I['T'], I['lo'], I['hi']; nm = np.array([K[q][0]+'.'+K[q][1] for q in k]); OUTL = []; FAIL = []
def sums(): return {s: hashlib.md5(open(f'{FOL}/{s}.npz', 'rb').read()).hexdigest() for s in ('bedplate', 'frame', 'shaft', 'running')}
def same():
    if sums() != SUM0: print('ENDED: the solids were built anew since this began, no result', flush=True); os._exit(3)
def say(*q): t = ' '.join(str(e) for e in q); print(t, flush=True); OUTL.append(t)
sol = lambda i: meet.solid(int(k[i])).transform(T[i][:3])
T0, C0 = T, I['c']; GR = np.array([g for q in meet.SUBS for g in motion.groups(q)]); assert len(GR) == len(k); MOVE = np.where(GR != 'still')[0]
def crank(cyl=None, deg=0):
    """stand the whole gear so that the crank of cylinder `cyl` is `deg` after its top dead centre; without a number as it is drawn"""
    global T, lo, hi
    T, lo, hi = T0.copy(), I['lo'].copy(), I['hi'].copy()
    if cyl is None: return
    d = deg-motion.alpha(cyl, 0); P = {}
    for i in MOVE:
        g = (GR[i], int(C0[i]) or 1)
        if g not in P: P[g] = motion.pose(*g, d)
        T[i] = P[g]@T0[i]
    j = MOVE; m, h = I['m'][k[j]], I['h'][k[j]]; c = np.einsum('nij,nj->ni', T[j][:, :3, :3], m)+T[j][:, :3, 3]; w = np.einsum('nij,nj->ni', np.abs(T[j][:, :3, :3]), h); lo[j], hi[j] = c-w, c+w
def pick(rx, box=None):
    q = np.array([bool(re.search(rx, n)) for n in nm])
    if box is not None: b = np.array(box, float); q &= ((lo < b[3:]) & (hi > b[:3])).all(1)
    return [int(i) for i in np.where(q)[0]]
sys.path.insert(0, H+'/order'); import sweep
_VF = {}
def mesh(m): q = m.to_mesh(); return np.asarray(q.vert_properties)[:, :3].astype(float), np.asarray(q.tri_verts).astype(np.int64)
def vf(j):
    if k[j] not in _VF: _VF[k[j]] = mesh(meet.solid(int(k[j])))
    return _VF[k[j]]
NIP, SHELL = re.compile(r'bedplate\.(main_shell|main_bearing_cap|bearing_girder|thrust_housing_lower)'), re.compile(r'bedplate\.main_shell')
squeeze = lambda v: v*(1-.1/600, 1, 1)          # a shell is pressed into its seat, 0.05 on each side. Against cap and seat, and only there, it is looked at 0.1 narrower on each side: that takes away the grip and nothing else
BITE = []           # planted: (name, corners, triangles)
def straight(V, F, d, L, keep, allow=0., name=''):
    """what a solid (corners, triangles) meets on a straight leg: the whole leg at once, no steps (dense/order/sweep.py: rays along the leg, 0.3 mm deep, 0.6 across). allow: so wide a bite is let pass at the stud or rod on the part's own axis, for the thread"""
    d = np.asarray(d, float)/np.linalg.norm(d); a, b = V.min(0)+np.minimum(0, d*L), V.max(0)+np.maximum(0, d*L); mid = (V.min(0)+V.max(0))[:2]/2; o = {}
    for j in np.where(keep & ((lo < b-.3) & (hi > a+.3)).all(1))[0]:
        nip = NIP.match(name) and NIP.match(nm[j]) and (SHELL.match(name) or SHELL.match(nm[j])); own = allow and re.search(r'\.(main_stud|tie_rod)$', nm[j]) and np.abs((lo[j]+hi[j])[:2]/2-mid).max() < 1
        v, f = vf(j); X = T[j].astype(float)
        if nip and SHELL.match(nm[j]): v, X = squeeze(v@X[:3, :3].T+X[:3, 3]), np.eye(4)
        w, reach, p, _ = sweep.hit(squeeze(V) if nip and SHELL.match(name) else V, F, np.eye(4), v, f, X, d, L, allow if own else 0.)
        if w and o.get(nm[j], (0,))[0] < w: o[nm[j]] = (round(w, 1), [round(float(e)) for e in p])
    for q, v, f in BITE:
        w, reach, p, _ = sweep.hit(V, F, np.eye(4), v, f, np.eye(4), d, L, 0.)
        if w: o[q] = (round(w, 1), [round(float(e)) for e in p])
    return o
def round_shaft(b, turn, keep):
    """what a solid meets while it turns about the shaft's axis by `turn` degrees: its outline (radius, length) over all its angles, 0.4 mm in from every side, revolved from where it starts to where it ends. More room than it needs, so FREE holds for every angle between"""
    q = b.refine_to_length(15.); s = mesh(q)[0]; c = s.mean(0); m0 = math.atan2(c[2], c[0]); un = lambda p: (np.arctan2(p[:, 2], p[:, 0])-m0+np.pi) % (2*np.pi)-np.pi
    th = np.degrees(un(s)); out = q.warp_batch(lambda p: np.c_[np.hypot(p[:, 0], p[:, 2]), p[:, 1], un(p)*600]).project().offset(-.4)
    if th.max()-th.min() > 355: raise ValueError('goes right round')
    a, e = math.degrees(m0)+th.min()+min(0, turn), math.degrees(m0)+th.max()+max(0, turn); full = e-a >= 360; r = M.revolve(out, 360, 360. if full else e-a).rotate((0, 0, a)).transform(np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, 1, 0, 0]], float)); bb = np.array(r.bounding_box()); o = {}
    for j in np.where(keep & ((lo < bb[3:]-.3) & (hi > bb[:3]+.3)).all(1))[0]:
        v = r ^ sol(j)
        if v.is_empty() or v.volume() < 50: continue
        x = v.bounding_box(); w = min(x[3]-x[0], x[4]-x[1], x[5]-x[2])
        if w > .3 and o.get(nm[j], (0,))[0] < w: o[nm[j]] = (round(w, 1), [round((x[q]+x[q+3])/2) for q in range(3)])
    return o
def way(title, mov, gone, mats, allow=0., start=np.eye(4), must=True):
    """from where the parts stand to each place of `mats` in turn. Straight legs and turns about the shaft are looked at whole"""
    g = set(mov) | set(gone); keep = np.array([i not in g for i in range(len(k))]); bad = {}
    if not mov: FAIL.append(title); say(title+':', 'NOTHING PICKED'); return False
    P = [np.asarray(start, float)]+[np.asarray(q, float) for q in mats]; L = []
    for a, b in zip(P, P[1:]):
        if np.allclose(a[:3, :3], b[:3, :3], atol=1e-7):
            d = b[:3, 3]-a[:3, 3]; l = np.linalg.norm(d)
            if l < 1e-6: continue
            if L and L[-1][0] == 's' and L[-1][2]@d/l > 1-1e-9: L[-1][3] += l
            else: L.append(['s', a, d/l, l])
        else:
            D = b@np.linalg.inv(a); ang = -math.degrees(math.atan2(D[2, 0], D[0, 0]))          # as an angle from +X towards +Z
            if np.abs(D[:3, 3]).max() > 1.01 or abs(D[1, 1]-1) > 1e-7: raise ValueError('a turn about another axis than the shaft')
            ang = math.degrees(math.atan2(D[2, 0], D[0, 0]))
            if L and L[-1][0] == 'r' and L[-1][2]*ang > 0: L[-1][2] += ang
            else: L.append(['r', a, ang])
    for n, l in enumerate(L):
        for i in mov:
            b = sol(i).transform(l[1][:3]); o = straight(*mesh(b), l[2], l[3], keep, allow, nm[i]) if l[0] == 's' else round_shaft(b, l[2], keep)
            for q, v in o.items():
                if bad.get(q, (0,))[0] < v[0]: bad[q] = (v[0], f'leg {n+1}', v[1])
    say(title+':', f'FREE, {len(L)} leg{"s" if len(L) > 1 else ""} swept' if not bad else 'NOT FREE'); [say('     ', a, *b) for a, b in sorted(bad.items(), key=lambda q: -q[1][0])[:6]]
    if bad and must: FAIL.append(title)
    return not bad
up = lambda *z: [mat((0, 0, q)) for q in z]; roty = lambda a: mat(rot=(0, a, 0)); G = r'^running|shaft\.(crank_web|counterw|crankpin|web_|numeral|deflection|shrink|pin_bore)|frame\.(door|relief)|^piston'
hood = [i for i in pick(r'bedplate\.(thrust_hood|hood_|thrust_oil_(ring|nozzle)|oil_ring_saddle|thermo|nut_m20_h|hex_m20_62|data_plate_220|rivet_5|cap_m12_40|hex_m24_(92|126)|nut_m24|hex_m12_40|thrust_shaft_seal)', (-1300, 23800, -70, 1300, 24900, 1400)) if not ('thrust_shaft_seal' in nm[i] and hi[i][2] < 10)]
earth = pick(r'bedplate\.(brush|slip|carbon|earthing|hex_m12_30)', (-1000, 24780, -600, 1400, 25100, 1100)); stops = pick(r'bedplate\.(pad_stopper|cap_m20_116)')
cover2 = pick(r'frame\.thrust_bearing_cover')+pick(r'frame\.hex_m16_30', (-660, 23780, 800, 660, 23900, 1640)); tdoor = pick(r'frame.(door_thrust|hex_m12_28)', (-1400, 23780, 380, 1400, 24400, 1150))
Yb = lambda n: 24500 if n == 1 else PLANES[17-n]                    # bearing by the maker's number: 17 at the free end, 1 in the thrust block
def bearing(n):
    y = Yb(n); B = (-800, y-260, -20, 800, y+260, 1000); c = [i for i in pick(r'bedplate\.(main_bearing_cap|cap_eyebolt|cap_side_liner|bearing_number_\d+$|bearing_number_tag|cap_vent_plug|oil_drip_ring_upper|drip_ring_screw)', B) if hi[i][2] > 30 and lo[i][2] > -30]
    return y, c, pick('main_stud_nut', B), pick(r'main_shell_upper|white_metal_upper', B)
def off(n): return hood+earth+tdoor if n == 1 else stops+cover2+hood+[i for i in pick(r'bedplate\.thrust_pad') if hi[i][2] > 200] if n == 2 else []
DOORS = r'frame\.(door|relief)'; ANG = {}
def extra(cy):
    """what else is off before a cap goes over cylinder cy"""
    return (pick(r'running\.wear_sensor') if SENSOR else [])+([int(i) for i in np.where((C0 == cy) & np.array([g in ('rod', 'crosshead', 'toggle_1', 'toggle_2') for g in GR]))[0]] if RODOUT else [])
HAVE = 'rod and crosshead of that cylinder and the wear sensors off' if RODOUT else 'wear sensors off, all other gear in place' if SENSOR else 'all gear in place'
def tries(n):
    """(way along, side it leaves by, cylinder it passes over, crank angle of that cylinder): the pin points away from the side the cap leaves by"""
    y = Yb(n)
    for sx in (-1, 1):
        for q in ((0,) if n == 1 else (1, -1)):
            c = 14 if n == 1 else next((c for c in range(1, 15) if 0 < (CYL[c-1]-y)*q < 1300), None)
            if c: yield q, sx, c, 90 if sx < 0 else 270
def beside(n, c, gone):
    """the straight way is shut by the leaning rod: up, along until clear of the column, to the side past the rod, on along, out by the door. All legs swept; the first set of lengths that is free is looked at again by way()"""
    for q, sx, cy, ref in list(tries(n))[:1 if FIRST else None]:
        if not q: continue
        for deg in (ref,)+(() if FIRST else (75, 60, 105) if ref == 90 else (285, 300, 255)):
            same(); crank(cy, deg); g = set(c) | set(gone) | set(extra(cy)); keep = np.array([i not in g for i in range(len(k))]); V = [(mesh(sol(i)), nm[i]) for i in c]; seen = {}; stop = {}
            def leg(p, r):
                if (p, r) not in seen:
                    d = np.array(r, float)-p; seen[p, r] = True
                    for (v, f), name in V:
                        h = straight(v+np.array(p, float), f, d, np.linalg.norm(d), keep, 0., name)
                        if h: seen[p, r] = False; w = max(h.items(), key=lambda e: e[1][0]); stop.setdefault((w[0], round((r[0]-p[0])/100), round((r[1]-p[1])/100)), w[1]); break
                return seen[p, r]
            for z in (974, 940, 900):
                if not leg((0, 0, 0), (0, 0, z)): continue
                for a in (380, 400, 420, 360, 340):
                    if not leg((0, 0, z), (0, q*a, z)): continue
                    for x in (400, 500, 600, 700, 850, 1000):
                        for b in (840, 700, 600, 500, a):
                            P = [(0, 0, z), (0, q*a, z), (sx*x, q*a, z), (sx*x, q*b, z), (sx*3000, q*b, z)]
                            if all(P[e] == P[e+1] or leg(P[e], P[e+1]) for e in range(1, 4)):
                                return cy, deg, way(f'bearing {n}, crank of cylinder {cy} at {deg}, {HAVE}: cap up {z}, {q*a:+d} along, {x} to the {"fuel" if sx < 0 else "exhaust"} side past the rod, on to {q*b:+d}, out', c, gone+extra(cy), [mat(p) for p in P], must=False)
            say(f'bearing {n}, crank of cylinder {cy} at {deg}, beside the rod to the {"fuel" if sx < 0 else "exhaust"} side: no way; stopped by', *[f'{e[0]} {v}' for e, v in list(stop.items())[-5:]])
    return cy, deg, False
def caps(which=range(17, 0, -1)):
    for n in which:
        y, c, nu, u = bearing(n); gone = pick(DOORS)+off(n); Z = up(5, 50, 200, 500, 800, 968); ok = False
        for q, sx, cy, deg in list(tries(n))[:1 if FIRST else None]:
            same(); crank(cy, deg); ok = way(f'bearing {n}, crank of cylinder {cy} at {deg}, {HAVE}: cap up'+(f', {840*q:+d} along' if q else '')+f', out to the {"fuel" if sx < 0 else "exhaust"} side', c, nu+gone+extra(cy), Z+[mat((0, q*d, 974)) for d in (100, 300, 500, 700, 840) if q]+[mat((sx*x, q*840, 974)) for x in (300, 700, 1000, 1500, 2200, 3000)], must=False)
            if ok: break
        if not ok: cy, deg, ok = beside(n, c, nu+gone)
        ANG[n] = (cy, deg)
        if not ok: FAIL.append(f'bearing {n}, cap'); say(f'bearing {n}: THE CAP DOES NOT COME OUT by any of the ways tried')
        way(f'bearing {n}, same angle, nuts up', nu, gone, up(5, 50, 130, 200), 5.); way(f'bearing {n}, same angle, upper shell up after the cap', u, c+nu+gone, Z)
    crank()
def shells(which=range(17, 0, -1)):
    for n in which:
        cy, deg = ANG.get(n) or next(tries(n))[2:]; crank(cy, deg); y, c, nu, u = bearing(n); m = pick(r'main_shell_lower|white_metal_lower', (-800, y-260, -600, 800, y+260, 5))
        p = pick(r'bedplate\.(bearing_temp_probe|bearing_probe_cable|shell_keeper)', (-600, y-260, -1300, 600, y+260, 20))+pick('cap_m10', (-600, y-100, -60, -450, y+100, 20)); gone = c+nu+u+p+off(n)+pick(DOORS)
        for s_ in (1, -1): way(f'bearing {n}, crank of cylinder {cy} at {deg}, all gear in place: lower shell round the journal, {"fuel" if s_ > 0 else "exhaust"} edge down; probe, cable, keeper off', m, gone, [roty(s_*t) for t in (3, 10, 20, 30, 45, 60, 75, 90, 105, 120, 135, 150, 165, 180)])
        way(f'bearing {n}, same angle, lower shell then up', m, gone, [mat((0, 0, z))@roty(180) for z in (5, 50, 200, 500, 800, 1000)], start=roty(180))
    crank()
def pads():
    probe = pick(r'^wiring\.thrust_pad_probe'); say('thrust pads: off first, the probes in the two uppermost fore pads with their cables:', len(probe), 'pieces')
    P = pick(r'bedplate\.thrust_pad(_probe_\w+)?$'); W = pick('thrust_pad_white'); ang = lambda i: np.degrees(np.arctan2(lo[i][2]+hi[i][2], lo[i][0]+hi[i][0]))
    for name, g, gone in (('aft', [i for i in P if lo[i][1] > 23900], hood+earth), ('fore', [i for i in P if lo[i][1] < 23800], hood+earth+cover2)):
        ws = [min(W, key=lambda j: np.abs(lo[j]+hi[j]-lo[i]-hi[i]).sum()) for i in g]
        def turn():
            ok = True
            for i, w in zip(g, ws):
                a = ang(i); e = 90-(a if a > -90 else a+360); ok = ok and way(f'{name} thrust pad at {round(ang(i))} degrees round to the top, stoppers and the other pads of its side off', [i, w], [q for q in g+ws if q not in (i, w)]+stops+gone+probe, [roty(-math.copysign(t, e)) for t in np.arange(0, abs(e), 6)], must=False)
            return ok
        if name == 'aft': done = turn()
        else:
            for deg in (90, 270, 180, 0, 45, 135, 225, 315):
                crank(14, deg); say(f'fore thrust pads, crank of cylinder 14 at {deg}, all gear in place:'); done = turn()
                if done: break
        if not done: FAIL.append(f'{name} thrust pads round to the top')
        i, w = max(zip(g, ws), key=lambda q: hi[q[0]][2]); E = roty(-(90-ang(i))); r = [q for q in g+ws if q not in (i, w)]+stops+gone+probe
        way(f'{name} thrust pad out from the top, both caps in place, hood off'+(', cover over the bearing off, same angle' if name == 'fore' else ''), [i, w], r, [mat((0, .4, z))@E for z in (5, 50, 100, 150, 200, 300, 440, 600, 800)] if name == 'aft' else [mat((0, 0, z))@E for z in (5, 40, 80, 150, 250, 350, 500)]+[mat((0, d, 500))@E for d in (30, 60, 120, 200, 300, 400)]+[mat((0, 400, z))@E for z in (700, 1000, 1400)], start=E)
    crank()
def hoods():
    fast = [i for i in hood if re.search('m24|hood_nut|m20', nm[i])]; m = [i for i in hood if i not in fast]; ex = [i for i in m if hi[i][0] > 60 or (hi[i][0] > 18.5 and lo[i][0] > -1)]; fu = [i for i in m if i not in ex]; r = fast+earth+tdoor
    sp = pick(r'pipes\.(bearing_1_oil_pipe$|thrust_oil_pipe_[ab]$)'); r += sp+[j for i in sp for j in pick(r'^pipes\..*(flange|weld|gasket|bolt|nut|clamp|band)', [*(lo[i]-20), *(hi[i]+20)]) if hi[j][2] > 990]          # the two oil pipes beside the crankcase come off between their flanges first
    for t, a, b, s_ in (('exhaust half', ex, fu, 1), ('fuel half', fu, ex, -1)): way(f'hood of the thrust bearing, {t} up 500, out 980, up to 1100 (fuel 1300) and out; thrust doors and the two oil pipes outside them (upper lengths) off', a, b+r, up(5, 60, 200, 330, 500)+[mat((s_*x, 0, 500)) for x in (100, 300, 600, 980)]+[mat((s_*980, 0, z)) for z in (700, 900, 1100 if s_ > 0 else 1300)]+[mat((s_*x, 0, 1100 if s_ > 0 else 1300)) for x in (1200, 1500, 2000, 2500, 3000)])
def pinion(): way('turning pinion into mesh with the flywheel, 250 forward', pick(r'turning_pinion|pinion_shift_hub'), pick('shift_block|engaging|pinion_key|cap_m16_64|lever_grip', (-3200, 25000, -900, -1500, 26100, 1200)), [mat((0, -y, 0)) for y in (20, 80, 140, 200, 250)])
def casing(): way('upper casing at the free end forward, then up; cables of the two pressure sensors of the damper unplugged and off', pick(r'shaft\.(free_end_casing_upper|casing_manhole|casing_eye)')+pick(r'shaft\.hex_m12_32', (-300, -2000, 700, 300, -1850, 1300)), pick(r'shaft\.(hex_m20_44|hex_m16_62|nut_m16|data_plate|rivet_5)', (-2100, -2400, 330, 2100, -900, 2100))+pick(r'^wiring\..*PT272[12]A'), [mat((0, -y, 0)) for y in (5, 30)]+[mat((0, -1100, 0)), mat((0, -1100, 600))])
def tie():
    """32 upper nuts, their caps, and the jack 94180: 500 across is printed (RTA96C manual p. J-12); 485 high, and a foot of 0.75 of the width and a quarter of the height, are estimates by dense/order/order.py from the figure. One cylinder at a time, as the order goes:
    only what its step tie_clear takes off for that cylinder is off, and the four caps of that cylinder; everything of the neighbours stands. Each rod is looked at once for every cylinder it belongs to. The ways aside are those of the order (CAP_WAYS, JACK_WAYS), one of them must be free"""
    sys.path.insert(0, H+'/order'); import order; from engine import Engine; E = Engine(FOL); step = next(u for u in order.UNIT if u['id'] == 'tie_clear')
    if any(E.n <= i or not np.allclose(E.T[i], T0[i]) for i in pick(r'^frame\.tie_rod_nut$')): raise SystemExit('the solids changed while this ran, or are numbered otherwise: run it again')
    f = lambda n, z: [i for i in pick(n) if lo[i][2] > z]; cap = f(r'^frame\.tie_rod_cap$', 6400); nut = f(r'^frame\.tie_rod_nut$', 5000); wz = hi[f(r'^frame\.tie_rod_washer$', 5000)[0]][2]; rods = pick(r'^frame\.tie_rod$')
    mid = lambda i: (lo[i][:2]+hi[i][:2])/2; near = lambda i, l: min(l, key=lambda j: np.abs(mid(j)-mid(i)).sum()); end = max(hi[i][2] for i in rods)
    jack = lambda i: (union(M.cylinder(485-121, 250, 250, 48).translate((0, 0, 121)), M.cylinder(122, 187.5, 187.5, 48))-M.cylinder(500, 125, 125, 48).translate((0, 0, -20))).translate((*mid(i), wz+1))          # hollow for nut and rod
    R_ = {q: [0, 0, {}] for q in ('caps off by a way of the order', 'nuts up over the end of the rod', 'jack 94180 standing on its place', 'jack 94180 on and off by a way of the order')}
    def legs(b, keep, L, allow=0., name=''):
        for x, y, z, l in L:
            h = straight(*mesh(b), (x, y, z), l, keep, allow, name)
            if h: return h
            b = b.translate((x*l, y*l, z*l))
        return {}
    for c in range(1, 15):
        clear = {int(i) for i in order.Order(E, c).pick(step['pick'])}; four = [i for i in nut if abs(mid(i)[1]-CYL[c-1]) < 1000]; mycaps = {near(i, cap) for i in four}
        for i in four:
            own = near(i, cap); r = near(i, rods)
            def best(b, gone, ways):
                keep = np.array([q not in gone for q in range(len(k))]); g = None
                for w in ways:
                    h = legs(b, keep, w)
                    if not h: return h
                    if g is None or len(h) < len(g): g = h
                return g
            g0 = clear | mycaps; keep = np.array([q not in g0 | {i} for q in range(len(k))])
            for t, h in (('caps off by a way of the order', best(sol(own), g0 | {i}, order.CAP_WAYS)), ('nuts up over the end of the rod', legs(sol(i), keep, [(0, 0, 1, end-wz+10)], 5.)),
                         ('jack 94180 standing on its place', best(jack(i), g0 | {i, r}, [[(0, 0, 1, .5)]])), ('jack 94180 on and off by a way of the order', best(jack(i), g0 | {i, r}, order.JACK_WAYS))):
                R_[t][0] += 1; R_[t][1] += not h
                for e in h: R_[t][2].setdefault(e, []).append((c, *mid(i).round()))
    for t, (n, ok, W) in R_.items():
        say(f'tie rods, one cylinder at a time, {t}: {ok} of {n} free'); [say('     ', a, len(b), 'times:', *[f'cylinder {c} at ({x:.0f}, {y:.0f})' for c, x, y in b[:4]]) for a, b in sorted(W.items(), key=lambda q: -len(q[1]))[:14]]
        if ok < n: FAIL.append(f'tie rods, {t}: {n-ok} not free')
def support(cyls=(1, 7, 8, 14)):
    bm = lambda L, w, h, t, s: union(box(w, L, t, (0, 0, t/2)), box(w, L, t, (0, 0, h-t/2)), box(s, L, h-2*t+2, (0, 0, h/2)))
    S0 = union(bm(1448, 280, 282, 18, 12), *[box(280, 257, 30.1, (0, q*586.5, 297)) for q in (-1, 1)], box(20, 800, 70, (0, 0, 317))); Z0 = -1755.8
    for c in cyls:
        y = CYL[c-1]; B = (-2200, y-1100, -2600, 2200, y+1100, 2500); sh = pick(r'^shaft\.', B); rest = set(pick(r'^(running|piston)\.', B)) | set(sh)
        def grown(q):          # the support with q more on every side
            bm_ = lambda L, w, h, z, y0=0: box(w+2*q, L+2*q, h+2*q, (0, y0, z)); return union(bm_(1448, 280, 282, 141), *[bm_(257, 280, 30.1, 297, s*586.5) for s in (-1, 1)], bm_(800, 20, 70, 317))
        def tool(title, shape, mats, tp):                           # as way(), for a tool that is no part of the engine; the shaft turned and lifted
            bad = {}
            for X in mats:
                b = shape.transform(X[:3]); bb = np.array(b.bounding_box())
                for j, o in [(j, None) for j in np.where(((lo < bb[3:]) & (hi > bb[:3])).all(1))[0] if j not in rest]+tp:
                    v = b ^ (sol(j) if o is None else o)
                    if not v.is_empty() and v.volume() > 50: bad[str(nm[j])] = round(v.volume()/1000, 1)
            if bad: FAIL.append(title)
            say(title+':', 'FREE' if not bad else f'NOT FREE {bad}')
        for t in (-90, 90):
            tp = [(i, sol(i).transform(mat((0, 0, .3), (0, t-DEG[c-1], 0))[:3])) for i in sh]; tool(f'cylinder {c}, crank at {t}, shaft up 0.3: support 94141 along the shaft on the feet of the two girders', S0, [mat((0, y, Z0))], tp)
            say('      height left between its pads and the webs for rams and packing:', [round(min(v.bounding_box()[2] for i, s in tp if 'crank_web' in nm[i] for v in [s ^ box(130, 130, 4000, (0, y+q*550, 0))] if not v.is_empty())-Z0-312) for q in (-1, 1)])
        for s_ in (-1, 1): tool(f'cylinder {c}: support swung from across to along under the shaft, side {s_:+d}, 3 above the feet, steps of 0.1 degrees with 0.8 mm more all round', grown(.8).translate((0, 0, .8)), [mat((0, y, Z0+3), (0, 0, s_*w)) for w in np.arange(90, -.01, -.1)], tp); search(c, s_)
def search(c, sg):
    """support lying across the engine, in through the crankcase door and down under the shaft: a search over x, z and tilt in steps of 50 mm and 5 degrees in a slab 298 wide; the crank stands to the other side, its big end and rod as simple shapes; platforms count as taken up"""
    import shapely.geometry as g, shapely.ops as so; from shapely import affinity as af; from shapely.prepared import prep
    y = CYL[c-1]; bb = (-6000, y-149, -1900, 6000, y+149, 2600); slab = bx(bb[:3], bb[3:]); P = []
    flat = lambda s, sz: [g.Polygon(np.asarray(q)*(1, sz)).buffer(0) for q in s.rotate((90, 0, 0)).project().to_polygons() if len(q) > 2]
    sz = 1 if bx((0, 0, 5), (1, 1, 6)).rotate((90, 0, 0)).project().bounds()[1] > 0 else -1          # which way up the projection comes out
    for i in pick(r'^(bedplate|frame|pipes|wiring|fuel|air|exhaust|block)\.', bb):
        if re.search(r'frame\.(door|relief)', nm[i]): continue
        v = sol(i) ^ slab
        if not v.is_empty(): P += flat(v, sz)
    pin = (-sg*R, 0); O = so.unary_union(P+[g.Point(0, 0).buffer(495), g.Point(pin).buffer(820), g.LineString([pin, (0, math.sqrt(ROD**2-R**2))]).buffer(260)]); pO = prep(O); B = g.box(-724, 0, 724, 312); B9 = B.buffer(9); memo = {}
    def free(s):          # the support with 9 more all round
        if s not in memo: memo[s] = not pO.intersects(af.translate(af.rotate(B9, s[2]*5, origin=(0, 156)), s[0]*50, s[1]*50))
        return memo[s]
    def step(s, t): return free(t) and all(free(tuple(a+(b-a)*e/5 for a, b in zip(s, t))) for e in range(1, 5))          # between two places no corner is farther than 9 from one that was looked at
    s0 = (sg*72, 24, 0); Q = [(0, 0, s0)]; cost = {s0: 0}; end = False; back = {}
    while Q and not end:
        _, d, s = heapq.heappop(Q); end = s[0] == 0 and s[2] == 0 and s[1] <= -34
        if d > cost[s]: continue
        for m in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1), (1, 1, 0), (1, -1, 0), (-1, 1, 0), (-1, -1, 0)):
            t = (s[0]+m[0], s[1]+m[1], s[2]+m[2])
            if abs(t[2]) <= 18 and abs(t[0]) <= 90 and -36 <= t[1] <= 45 and d+1 < cost.get(t, 1e9) and step(s, t): cost[t] = d+1; back[t] = s; heapq.heappush(Q, (d+1+abs(t[0])*.8+abs(t[1]+34)*.2, d+1, t))
    if not end: FAIL.append(f'cylinder {c}, support: no way in'); return say(f'cylinder {c}: support in through the {"fuel" if sg < 0 else "exhaust"} side door and down under the shaft:', 'NO WAY FOUND')
    W = [s]
    while W[-1] in back: W.append(back[W[-1]])
    low = 1e9          # the way found, looked at again without gaps: poses so close that no corner moves more than 4 mm, the support grown by that
    for p, q in zip(W, W[1:]):
        n = int(np.ceil((math.hypot((p[0]-q[0])*50, (p[1]-q[1])*50)+math.radians(abs(p[2]-q[2])*5)*790)/4))
        for e in range(n+1): u = [a+(b-a)*e/n for a, b in zip(p, q)]; low = min(low, O.distance(af.translate(af.rotate(B, u[2]*5, origin=(0, 156)), u[0]*50, u[1]*50)))
    if low <= 4: FAIL.append(f'cylinder {c}, support: way in not proved')
    say(f'cylinder {c}: support in through the {"fuel" if sg < 0 else "exhaust"} side door and down under the shaft (rod and big end as simple shapes, a slab 298 wide looked at):', f'FREE, never nearer than {low:.0f} mm' if low > 4 else f'NOT PROVED, {low:.1f} mm')
def planted():
    """what must NOT be free: the test of the test"""
    n0 = len(OUTL); y, c, nu, u = bearing(12); m = pick(r'main_shell_lower|white_metal_lower', (-800, y-260, -600, 800, y+260, 5)); G2 = pick(G); P = pick(r'bedplate\.thrust_pad(_probe_\w+)?$'); a = min((i for i in P if lo[i][1] > 23900), key=lambda i: lo[i][2])
    way('planted: lower shell turned with its keeper left in', m, c+nu+u+G2, [roty(20)], must=False); way('planted: cap up with the nuts left on', c, G2, up(50), must=False); way('planted: lowest aft pad turned 60 degrees with its neighbours left in', [a]+pick('thrust_pad_white', (*(lo[a]-9), *(hi[a]+9))), stops+hood+earth, [roty(60)], must=False)
    Q = {i: mesh(sol(i))[0] for i in c}; a, b = np.min([v.min(0) for v in Q.values()], 0), np.max([v.max(0) for v in Q.values()], 0); q = max(c, key=lambda i: Q[i][:, 0].max()); BITE.append(('a bar 3 mm in the way', *mesh(bx((b[0]-3, lo[q][1], b[2]+20), (b[0]+20, hi[q][1], b[2]+60))))); way('planted: cap up past a bar that stands 3 mm in its way', c, nu+G2, up(400), must=False); BITE.clear()
    a, b = lo[nu[0]], hi[nu[0]]; BITE.append(('a foreign screw 4 mm in the way of the nut', *mesh(bx((b[0]-4, (a[1]+b[1])/2-20, b[2]+20), (b[0]+20, (a[1]+b[1])/2+20, b[2]+60))))); way('planted: nut up past a foreign screw that stands 4 mm in its way', nu[:1], G2, up(100), 5., must=False); BITE.clear()
    way('planted: upper shell stood 1 mm to the side in its seat, then up', u, c+nu+G2, [mat((1, 0, 50))], start=mat((1, 0, 0)), must=False)
    q, sx, cy, deg = next(tries(12)); crank(cy, 0); way(f'planted: cap up and along over cylinder {cy} with its crank left at the top', c, nu+pick(DOORS), up(968)+[mat((0, q*840, 974))], must=False); crank()
    good = sum('NOT FREE' in q for q in OUTL[n0:]) == 7; say('planted faults:', 'all seven found' if good else 'MISSED: do not trust this run')
    if not good: FAIL.append('planted faults missed')
ALL = dict(tie=tie, planted=planted, caps=caps, shells=shells, pads=pads, hood=hoods, pinion=pinion, casing=casing, support=support)
if __name__ == '__main__':
    for q in (list(ALL) if A in ([], ['all']) else A): ALL[q]() if '=' not in q else ALL[q.split('=')[0]]([int(e) for e in q.split('=')[1].split(',')])          # caps=9,8: only these
    same(); [say('solid', s, h) for s, h in SUM0.items()]; say(f'{len(FAIL)} not free'+(':' if FAIL else '')); [say('     ', q) for q in FAIL]
    if SAVE: open(H+'/know/ways_bed.txt', 'w').write('\n'.join(OUTL)+'\n')
    sys.exit(1 if FAIL else 0)
