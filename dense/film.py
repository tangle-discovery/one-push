"""The films. Every place of every piece in every frame is computed; nothing is moved by hand.
  blender -b -P dense/film.py -- NAME FIRST LAST FOLDER [w=1920] [spp=192] [step=1]     frames FIRST..LAST of film NAME as FOLDER/NAME_00000.jpg
  python dense/film.py NAME                                                              its length and what each moment shows;  shoot_film.sh NAME sends it to four cards and joins the pieces
cylinder   one cylinder cut open through the shaft, one full turn slowed down; motion from motion.py, with gas=1 the gas from the solved fields in flow/view/film (see gas()); without it the cylinder is empty
apart      the whole engine taken apart to the last bolt and put together again: the steps and ways of dense/order/order.json, each of which prove.py has to have swept against the solids.
unit       the same for one cylinder, dense/order/unit.json, from near by. What lies clear of the engine is then set down on the floor of the hall, in the order it came off
crankcase  a view into the running crankcase through the side taken away, at the true 102 turns a minute. No lamp burns inside: the light comes from the hall
Frame of the numbers here: the workshop's, millimetres, as in layout.py; bl.py and real.py turn everything to the maker's frame on its way into the picture."""
import sys, os, json, math, time; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, HERE+'/order')
import numpy as np
from layout import *
FPS = 60; RPM = 102.
ease = lambda u: (lambda x: x*x*(3-2*x))(min(1., max(0., u)))
# ================================================================ the clock and the camera of each film
CUT = 2                                                               # index of the cylinder cut through its middle in `cylinder` (position 3)
def clock_cylinder(f): return DEG[0]+f*360/1500.                      # 25 seconds for one turn: 42 times slower than she runs
def cam_cylinder(f): u = ease(f/1499*1.3-.1); return dict(pos=(1500-900*u, CYL[CUT]-13500+5200*u, 6300+900*u), tgt=(250-150*u, CYL[CUT], 5100+1700*u), mm=32, f=8)
def clock_crank(f): return DEG[0]+f*360*RPM/60/FPS                    # 10.2 degrees a frame, as she really runs
def cam_crank(f): u = ease(f/719); return dict(pos=(-3900+300*u, CYL[8]-2300+500*u, 2700), tgt=(0, CYL[8]+300, 1500+200*u), mm=26, f=8)
FILMS = dict(cylinder=dict(n=1500, turn=clock_cylinder, cam=cam_cylinder, cut="section.py film_cylinder --away 'y<CYL[2]' --split", folder='out_cut/film_cylinder', room='hall', room_keep=lambda s, n, c, T: T[1, 3] > -3000),
             crankcase=dict(n=720, turn=clock_crank, cam=cam_crank, cut="section.py film_crankcase --away 'x<-900, y>PLANES[8]-200, y<PLANES[11]+200, z>424, z<4500' --split", folder='out_cut/film_crankcase', room='hall', blur=.5),
             apart=dict(room='works', list='order.json', tube=.3, windows=1.6), unit=dict(room='works', list='unit.json', tube=.3, windows=1.6))
OWN = ' This is a render, not a photograph; nothing here has been built.'
def says(name, gas=False):
    """what stands under each film: what is computed, what is drawn, what is assumed"""
    import views; run = "Computed: where every moving part is in every frame, from the published stroke of 2500 mm, a rod length of 2900 mm worked out from the maker's tables, and the ratios of the gears."; valve = "the lift of 140 mm and the opening and shutting angles of the exhaust valve"; fire = "the order in which the cranks stand, inferred from the maker's table of moments"
    if name == 'cylinder':
        g = " Also computed: the gas, in three dimensions, in one cylinder at full load. Not computed: fuel sprays and flame; when and how much heat is set free was given to the calculation, and where the gas burns is our guess in shape, in three clouds at the injectors. Colours: blue is new air, brown burnt gas, the glow follows the temperature." if gas else " The cylinder is empty in this film: no gas, no fuel and no burning is shown."
        return "One cylinder cut open, one turn, about 42 times slower than she runs. "+run+g+" Drawn: every shape and surface. "+views.FROM+" Assumed: "+valve+"; "+fire+"."+OWN
    if name == 'crankcase': return "Into the running crankcase through the side taken away, at the published 102 turns a minute. "+run+" No oil is shown flying, though there is much of it in a real one. Drawn: every shape and surface, and the light. "+views.FROM+" Assumed: "+fire+"."+OWN
    return ("The whole engine" if name == 'apart' else "One cylinder")+" taken apart and put together again. Computed: that each way out, as drawn here, is free of the other parts (swept against the solids). Drawn: every shape; the pace, and the arc in which each part goes to the floor and its place there, which are not checked. Hands, cranes and slings are not shown. The order follows maintenance manuals of sister engines where a step names one; the rest is ours. "+views.FROM+OWN
# ================================================================ taking apart
def ranges(s): return [i for t in str(s).split(',') for i in range(int(t.split('-')[0]), int(t.split('-')[-1])+1)]
class Apart:
    """a list of dense/order (order.json: the engine, unit.json: one cylinder): which pieces move together, their ways, where the crank stands, where each is set down. A piece may be shifted more than once (`stays`); the work on the bench is not shown.
    It refuses a list that was made on other solids or in which a move is blocked; trial=1 draws it all the same, to try the script: such a film is not to be shown"""
    def __init__(s, file='order.json', folder=HERE+'/out', trial=False):
        import motion, hashlib; s.mo = motion; O = json.load(open(f'{HERE}/order/{file}')); s.steps = [q for q in O['steps'] if not q['id'].startswith('bench_')]; S_ = O.get('solids'); why = []; s.moves = []; s.has = {}; s.c0 = O.get('unit', {}).get('position', 1)
        if not isinstance(S_, dict): why.append('the list keeps no check sums of its solids')
        else: bad = [k for k in SUBS if (lambda v: v and not hashlib.sha256(open(f'{folder}/{k}.npz', 'rb').read()).hexdigest().startswith(str(v)))(S_.get(k, S_.get(k+'.npz')))]; bad and why.append('made on other solids: '+', '.join(bad))
        stuck = sum('blocked' in m for q in s.steps for m in q.get('moves', ())); stuck and why.append(f'{stuck} moves blocked')
        if any(g.get('crank') for q in s.steps for m in q.get('moves', ()) for g in m.get('guide') or ()): why.append('a move that turns the crank with it is not drawn')
        if why: print('NOT PROVEN:', '; '.join(why))
        if why and not trial: sys.exit('no film of this list')
        lo, hi, base, s.grp = {}, {}, {}, {}
        for sub in SUBS:
            d = np.load(f'{folder}/{sub}.npz'); names = [q['name'] for q in json.loads(str(d['meta']))]; P = d['part']; b0, b1 = [np.array([f(d[f'v{i}'], 0) for i in range(len(names))], float)[P] for f in (np.min, np.max)]; T = d['T'].astype(float); H = np.einsum('nij,nj->ni', np.abs(T[:, :3, :3]), (b1-b0)/2); C = np.einsum('nij,nj->ni', T[:, :3, :3], (b0+b1)/2)+T[:, :3, 3]; lo[sub], hi[sub] = C-H, C+H
            for i, n in enumerate(names): base[f'{sub}.{n}'] = (sub, np.flatnonzero(P == i))
            s.grp[sub] = [(g, int(c)) if g not in ('still', None) else (None, 0) for g, c in zip(fast_groups(motion, sub, range(len(P)), [names[i] for i in P], d['cyl'], T), d['cyl'])]
        t = 2.; now = motion.MO['stored']; s.turns = [(0., 0., now, now)]
        for st in s.steps:
            if st.get('crank') is not None:                             # so many degrees after the top dead centre of that cylinder, the shorter way round
                to = st['crank']-motion.alpha(st.get('crank_of') or s.c0, 0.); to = now+(to-now+180) % 360-180
                if abs(to-now) > .01: L = .8+abs(to-now)/90; s.turns.append((t, L, now, to)); t += L+.3; now = to
            M = st.get('moves', ()); L = .5+.5*math.log10(len(M)) if M else 0.
            for j, m in enumerate(M):
                P = [(base[k][0], int(base[k][1][i])) for k, r in m['pieces'].items() if k in base for i in ranges(r) if i < len(base[k][1])]
                if not P: continue
                way = sum(float(l[3]) for l in m['out'])+sum(float(np.linalg.norm(np.array(b[:3])-a[:3])) for g in m.get('guide') or () for a, b in zip(g['way'], g['way'][1:])); q = dict(t=t+L*j/len(M), T=1.2+.0002*way, legs=[(np.array(l[:3], float)/np.linalg.norm(l[:3]), float(l[3])) for l in m['out']], guide=m.get('guide') or (), stays=bool(m.get('stays')), n=len(P)); box = []
                for p in P:
                    g, c = s.grp[p[0]][p[1]]; D = motion.pose(g, c or 1, now) if g else np.eye(4); a, b = lo[p[0]][p[1]], hi[p[0]][p[1]]; X = np.array([[x, y, z, 1] for x in (a[0], b[0]) for y in (a[1], b[1]) for z in (a[2], b[2])])@D.T; box += [X[:, :3].min(0), X[:, :3].max(0)]; s.has[p] = s.has.get(p, ())+(len(s.moves),)
                q.update(lo=np.min(box, 0), hi=np.max(box, 0)); s.moves.append(q)
            t += L
        s.end = t+3.5; s.field()
    def field(s):
        """places on the floor: rows along the engine on both sides, first off nearest to the wall, heavy on the inside"""
        z = Z_FLOOR; y0 = max(-2000., CYL[s.c0-1]-7000.); cur = {-1: [-7500., y0, 0.], 1: [9500., y0, 0.]}
        for b in sorted((b for b in s.moves if not b['stays']), key=lambda b: b['t']):
            e = b['legs'][-1][0][0] if b['legs'] else 0.; q = -1 if e < -.3 or (abs(e) <= .3 and (b['lo'][0]+b['hi'][0]) < 0) else 1; w = b['hi']-b['lo']; c = cur[q]; g = 40+.08*max(w[:2])
            if c[1]+w[1] > y0+(27500 if len(s.moves) > 5000 else 15000): c[0] += q*(c[2]+120); c[1] = y0; c[2] = 0.
            x0 = c[0] if q > 0 else c[0]-w[0]; b['set'] = np.array((x0, c[1], z+2))-b['lo']; c[1] += w[1]+g; c[2] = max(c[2], w[0])
        s.width = cur[-1][0], cur[1][0]
    def crank(s, t):
        d = s.turns[0][2]
        for a, L, x, y in s.turns:
            if t >= a: d = y if not L else x+(y-x)*ease((t-a)/L)
        return d
    def move(s, i, t):
        """movement i at time t (seconds): along its legs, through its turning way, then in a high arc to its place on the floor, where it stands upright again"""
        b = s.moves[i]; u = t-b['t']; D = np.eye(4)
        if u <= 0: return D
        e = ease(u/b['T']); W = [('leg', d, l) for d, l in b['legs']]+[x for g in b['guide'] for x in [('turn', g, sum(np.linalg.norm(np.array(p[:3])-o[:3])+20*abs(p[3]-o[3]) for o, p in zip(g['way'], g['way'][1:])))]+[('leg', np.array(l[:3], float)/np.linalg.norm(l[:3]), float(l[3])) for l in g.get('then') or ()]]; go = e*sum(w[2] for w in W); p = np.zeros(3); R = np.eye(4)
        for kind, a, l in W:
            k = min(go, l); go -= k
            if kind == 'leg': p += a*k
            elif k > 0:
                w = np.array(a['way'], float); q = np.r_[0, np.cumsum(np.linalg.norm(np.diff(w[:, :3], axis=0), axis=1)+20*np.abs(np.diff(w[:, 3])))]; now = [np.interp(k, q, w[:, c]) for c in range(4)]; R = turned(a['axis'], a['pivot'], now); p = p+0.
        v = (u-b['T'])/2.2; D[:3, 3] = p
        if b['stays'] or v <= 0: return D@R
        e = ease(v); D[:3, 3] = p+(b['set']-p)*e; D[2, 3] += 4*e*(1-e)*min(6000., 800+.25*np.linalg.norm((b['set']-p)[:2]))
        if b['guide']: w = [x*(1-e) for x in now]; R = turned(a['axis'], a['pivot'], w) if kind == 'turn' else turned(b['guide'][-1]['axis'], b['guide'][-1]['pivot'], w)
        return D@R
    def key(s, sub, i):
        g, c = s.grp[sub][i]; m = s.has.get((sub, i), ()); return (g, c, m) if g or m else None
    def at(s, key, t):
        g, c, m = key; D = s.mo.pose(g, c or 1, s.crank(min(t, s.moves[m[0]]['t']) if m else t)) if g else np.eye(4)
        for i in m: D = s.move(i, t)@D
        return D
    def fold(s, f):
        """film time to order time: apart, a rest, together again a little faster"""
        t = f/FPS; hold = 4.; return t if t < s.end else s.end if t < s.end+hold else max(0., s.end-(t-s.end-hold)*1.5)
    def length(s): return int(FPS*(s.end+4.+s.end/1.5+2.))
def turned(axis, pivot, way):
    """so many degrees about the axis through the pivot, then shifted: the poses of dense/order/guide.py"""
    a = np.array({'x': (1, 0, 0), 'y': (0, 1, 0), 'z': (0, 0, 1)}.get(axis, axis) if isinstance(axis, str) else axis, float); a /= np.linalg.norm(a); r = math.radians(way[3]); K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]]); M = np.eye(4); M[:3, :3] = np.eye(3)+math.sin(r)*K+(1-math.cos(r))*K@K; p = np.array(pivot, float); M[:3, 3] = p-M[:3, :3]@p+np.array(way[:3], float); return M
# ================================================================ inside Blender
def blender():
    import bpy, bl, real, picture as Pi, views, develop; from mathutils import Matrix
    a = sys.argv[sys.argv.index('--')+1:]; name, f0, f1, out = a[0], int(a[1]), int(a[2]), os.path.abspath(a[3]); opt = dict(x.split('=') for x in a[4:]); F = FILMS[name]; W, spp, step = int(opt.get('w', 1920)), int(opt.get('spp', 192)), int(opt.get('step', 1)); os.makedirs(out, exist_ok=True)
    M_ = lambda M: Matrix((lambda q: np.block([[q[:3, :3], q[:3, 3:]/1000], [q[3:]]]))(real.W@np.asarray(M, float)@real.W).tolist())           # a movement of the workshop frame, seen in the true one, metres
    if 'list' in F:
        A = Apart(F['list'], trial=bool(int(opt.get('trial', 0)))); body = lambda s, k, n, c, T: [A.key(s, int(i)) for i in k]; V = dict(F, subs=SUBS)
        def place(key, f): return A.at(key, A.fold(f))
        def round_(f): t = f/A.length(); g = 2*math.pi*(.62+.16*math.sin(2*math.pi*t)); r = 30000+9000*math.sin(math.pi*min(1, A.fold(f)/A.end)); return dict(pos=(r*math.cos(g), 11375+r*math.sin(g), 12500), tgt=(300, 11375, 4200), mm=30, f=8)
        mid = [(b['t']+b['T']/2, (b['lo']+b['hi'])/2) for b in A.moves if np.ptp([b['lo'], b['hi']], 0).max() < 6000]; Q = np.arange(0, A.end+1, .5); W = np.exp(-.5*((Q[:, None]-np.array([m[0] for m in mid])[None])/2.2)**2)+1e-9; G = (W@np.array([m[1] for m in mid]))/W.sum(1)[:, None]
        def near(f):                                                   # looks where the work is, from the fuel side: down on the tops, level at the doors of the crankcase
            t = A.fold(f); g = np.array([np.interp(t, Q, G[:, k]) for k in range(3)]); y = CYL[A.c0-1]; g = np.array((np.clip(g[0], -1500, 1500), y+np.clip(g[1]-y, -1500, 1500), np.clip(g[2], 1500, 9500))); h = ease((g[2]-3500)/4500); return dict(pos=(-9500+3300*h, g[1]-3800-1400*h, 1900+11600*h), tgt=tuple(g), mm=28, f=8)
        cam = round_ if name == 'apart' else near
    else:
        import motion; V = dict(F); cam = F['cam']
        def body(s, k, n, c, T):
            g = fast_groups(motion, s, k, n, c, T); return [None if x == 'still' else (x, int(c[i])) for i, x in zip(k, g)]
        in_step(motion, F['turn'])
        def place(key, f): return motion.pose(key[0], key[1] or 1, F['turn'](f))
    Pi.stage(V, body); S = bpy.context.scene; V['key'] = F.get('key', []); Pi.light(V); keys = list(bl.BODY); sub = 4 if F.get('blur') else 1; Pi.say(len(keys), 'bodies')
    for f in range(f0, f1+1, step):
        t1 = time.time(); S.frame_set(f)
        if sub > 1:                                                     # the shutter: the true place at quarter frames
            for k in keys:
                o = bl.BODY[k]; o.rotation_mode = 'QUATERNION'; o.animation_data_clear(); last = None
                for j in range(-2, 3): l, q, _ = M_(place(k, f+j/sub)).decompose(); q = q if last is None or last.dot(q) > 0 else -q; last = q; o.location, o.rotation_quaternion = l, q; o.keyframe_insert('location', frame=f+j/sub); o.keyframe_insert('rotation_quaternion', frame=f+j/sub)
                for c_ in o.animation_data.action.fcurves:
                    for p in c_.keyframe_points: p.interpolation = 'LINEAR'
            S.render.use_motion_blur = True; S.render.motion_blur_shutter = F['blur']; S.render.motion_blur_position = 'CENTER'
        else:
            for k in keys: bl.BODY[k].matrix_world = M_(place(k, f))
        if name == 'cylinder' and opt.get('gas') == '1': gas(F['turn'](f), V)
        c = cam(f); v = {**V, **c, 'pos': tuple(real.point(c['pos'])/1000), 'tgt': tuple(real.point(c['tgt'])/1000), 'asp': 16/9, 'w': W, 'spp': spp, 'frame': f, 'clean': 1., 'grain': 1.2, 'fall': .08, 'noise': .02, 'view': 'hero'}
        n = f'{name}_{f:05d}'; Pi.shoot(v, n, out); m_, d_ = develop.develop(v, f'{out}/{n}.exr', f'{out}/{n}'); min(m_, d_) < .01 and sys.exit(f'{n} is black or empty: the job ends here'); os.remove(f'{out}/{n}.exr'); Pi.say(n, round(time.time()-t1, 1), 's')
def fast_groups(motion, s, k, n, c, T):
    """motion.piece for many pieces at once: the first of each kind goes through it, so that its table is filled; kinds with one group need no search, the others are looked up by place"""
    g, by = {}, {}
    for sub in ({n[i].split('.')[0] for i in k} & set(motion.SUBS)) | {s}:     # the table motion.piece looks in, filled here from arrays read once: it opens the file anew for every piece
        if sub in motion._ALL: continue
        t = motion._ALL[sub] = {}
        if os.path.exists(motion.npz(sub)):
            d = np.load(motion.npz(sub)); N = [q['name'] for q in json.loads(str(d['meta']))]; P, X = d['part'], d['T'][:, :3, 3]
            for j, x in enumerate(motion.groups(sub)): t.setdefault(N[P[j]], []).append((X[j], x))
    for i in k: by.setdefault(n[i], []).append(i)
    for name, I in by.items():
        g[I[0]] = motion.piece(s, name, int(c[I[0]]), T[I[0]])
        if len(I) == 1: continue
        sub, kind = name.split('.', 1) if '.' in name and name.split('.')[0] in motion.SUBS else (s, name); a = motion._ALL.get(sub, {}).get(kind[:-5] if kind.endswith('__cut') else kind)
        if not a: g.update({i: motion.piece(s, name, int(c[i]), T[i]) for i in I[1:]}); continue
        if len({x[1] for x in a}) == 1: g.update(dict.fromkeys(I, a[0][1])); continue
        at = np.array([x[0] for x in a], float)
        for i in I: g[i] = a[int(((at-np.asarray(T[i], float)[:3, 3])**2).sum(1).argmin())][1]
    return [g[i] for i in k]
def in_step(motion, turn):
    """refuses to film when the table of the motion does not belong to the solids: every crank pin must stay the same distance from its bottom end at all angles"""
    def of(s, kind): d = np.load(motion.npz(s)); m = [q['name'] for q in json.loads(str(d['meta']))]; return sorted(((int(c), T.astype(float), d[f'v{p}'].min(0)/2+d[f'v{p}'].max(0)/2, motion.piece(s, kind, int(c), T)) for p, T, c in zip(d['part'], d['T'], d['cyl']) if m[p] == kind), key=lambda r: r[1][1, 3])
    for x in ('shaft', 'running'): fast_groups(motion, x, [], [], [], [])
    P, B = of('shaft', 'crankpin'), of('running', 'bottom_end_shell_lower'); w = lambda r, a: (motion.pose(r[3], r[0] or 1, a)@r[1]@np.r_[r[2], 1])[:3]
    D = np.array([[np.linalg.norm((w(p, a)-w(b, a))[[0, 2]]) for p, b in zip(P, B)] for a in range(0, 360, 30)]); print('bottom ends leave their pins by at most', round(float(np.ptp(D, 0).max()), 3), 'mm')
    if len(P) != 14 or len(B) != 14 or np.ptp(D, 0).max() > 1: sys.exit('the motion does not fit the solids')
_gas = {}
def gas(deg, V):
    """the solved fields of flow/view/film at this crank angle, between its two nearest frames: written as a volume, the half in front of the cut left out. Asked for and not there: the job ends"""
    import bpy, glob, real; D = os.path.dirname(HERE)+'/flow/view/film'; G = sorted((float(os.path.basename(p)[:-4]), p) for p in glob.glob(D+'/*.npz'))
    if not G: sys.exit('gas=1, but no solved fields in flow/view/film')
    import pyopenvdb as vdb; from mathutils import Matrix
    J = json.load(open(D+'/grid.json')); a = (deg-DEG[0]+DEG[CUT]) % 360; A = np.array([g[0] for g in G]); i = int(np.searchsorted(A, a, 'right'))-1; j = (i+1) % len(G); w = ((a-A[i]) % 360)/max(1e-6, (A[j]-A[i]) % 360); X, Y_ = np.load(G[i][1]), np.load(G[j][1]); f = {}
    for k in ('T', 'fresh'):
        p, q = X[k].astype(np.float32), Y_[k].astype(np.float32); p, q = np.where(np.isnan(p), q, p), np.where(np.isnan(q), p, q); f[k] = np.nan_to_num(p*(1-w)+q*w); ok = ~np.isnan(X[k] if w < .5 else Y_[k])
    lo, st = np.array(J['lo'], float), np.array(J['step'], float); y = lo[1]+st[1]*np.arange(J['n'][1]); ok &= (y >= 0)[None, :, None]; g = []
    for k, v in (('density', ok.astype(np.float32)), ('T', np.where(ok, f['T'], 0)), ('fresh', np.where(ok, f['fresh'], 0))):
        q = vdb.FloatGrid(); q.copyFromArray(v[:, ::-1].copy()); q.name = k; m = np.eye(4); y1 = lo[1]+st[1]*(J['n'][1]-1); o = real.point((lo[0], CYL[CUT]+y1, lo[2]))/1000; q.transform = vdb.createLinearTransform([[st[0]/1000, 0, 0, 0], [0, st[1]/1000, 0, 0], [0, 0, st[2]/1000, 0], [*o, 1]]); g.append(q)
    p = f'/tmp/gas_{os.getpid()}_{deg:.2f}.vdb'; vdb.write(p, grids=g)
    if 'o' in _gas: bpy.data.objects.remove(_gas['o']); os.remove(_gas['p'])
    d = bpy.data.volumes.new('gas'); d.filepath = p; o = bpy.data.objects.new('gas', d); d.materials.append(_gas.setdefault('m', _gas_material())); bpy.context.scene.collection.objects.link(o); _gas.update(o=o, p=p)
def _gas_material():
    """what is really seen glows: burning gas with soot, by the fourth power of its temperature. What cannot be seen is tinted: fresh air blue, burnt gas brown, both thin"""
    import materials as Mt; t = Mt.T('gas'); T_ = t.n('Attribute', attribute_name='T').outputs['Fac']; fr = t.n('Attribute', attribute_name='fresh').outputs['Fac']; on = t.n('Attribute', attribute_name='density').outputs['Fac']; hot = t.math('POWER', t.math('DIVIDE', T_, 2000.), 4.0); bb = t.n('Blackbody', {'Temperature': t.math('MAXIMUM', T_, 900.)}).outputs[0]
    col = t.mix(fr, (.50, .30, .16), (.10, .34, .80)); v = t.n('VolumePrincipled', {'Color': col, 'Density': t.mul(on, t.add(.10, t.mul(t.math('ABSOLUTE', t.sub(fr, .5)), .9))), 'Emission Color': bb, 'Emission Strength': t.mul(on, t.ramp(T_, 1300., 1700.), hot, 6.0)}); t.set(t.out.inputs['Volume'], v); return t.m
if __name__ == '__main__':
    try: import bpy; inside = '--' in sys.argv
    except ImportError: inside = False
    if inside: blender()
    else:
        n = sys.argv[1]
        if 'list' in FILMS[n]: A = Apart(FILMS[n]['list'], trial=True); print(len(A.steps), 'steps', len(A.moves), 'moves', len(A.has), 'pieces;', A.length(), 'frames', round(A.length()/FPS, 1), 's; floor from', A.width)
        else: print(FILMS[n]['n'], 'frames', FILMS[n]['n']/FPS, 's')
