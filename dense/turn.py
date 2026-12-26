"""Turns one cylinder through a whole revolution and finds what runs into what.   bash dense/build.sh --run python3 dense/turn.py [--cyl 3] [--steps 24] [--min 1.0] [--subs a,b]
Every moving piece of that cylinder is put where dense/motion.py says it is at each step; its volume is cut with every still piece it reaches, and with moving pieces of another group (piston and valve, rod and slippers). Exact volumes (manifold3d).
Depth = the narrowest width of the shared volume: how far one of the two would have to give way. Less than --min mm is not listed: round parts are drawn with flat facets, and bearings run with less air than that.
Writes dense/motion_report.md (by owner, deepest first) and motion/turn.json in the system's folder for passing files."""
import sys, os, re, json, time, argparse, math, hashlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from collections import defaultdict
from calm import calm
from motion import npz, World, pose, STORED, alpha, HERE, MO, pump_radius, _off
from layout import *
from check import hullpts, FAST, WELD
INSIDE = re.compile(r'^(outer_jet|inner_jet|jet_|drum_|feed_sleeve|skirt_bolt|skirt_joint|skirt_bore|rod_crown|crown_stud|crown_joint_oring|crown_locating|stud_elastic|oil_tube|spacer_|tube_|rod_spigot|lifting_thread)')      # wrapped up inside the piston: crown and skirt meet the liner before these can
def width(m):
    """narrowest width of a solid's hull, and its middle and size"""
    v = np.asarray(m.to_mesh().vert_properties)[:, :3].astype(float); mid = (v.min(0)+v.max(0))/2; big = float((v.max(0)-v.min(0)).max())
    try:
        from scipy.spatial import ConvexHull; h = ConvexHull(v); n = np.unique(np.round(h.equations[:, :3], 3), axis=0); p = v[h.vertices]@n.T; return float((p.max(0)-p.min(0)).min()), mid, big
    except Exception: return float((v.max(0)-v.min(0)).min()), mid, big
MOST = 16                                              # so many parts at most is one step cut into
WAY = 20.                                              # mm: no pair is ever left further than this between two looks, however thick its pieces are
def wall(v, f):
    """mean wall of a piece, mm: twice its volume over its surface (a plate gives its thickness, a tube its wall); its box would call a thin-walled casting thick"""
    a, b, c = (v[f[:, k]].astype(float) for k in range(3)); n = np.cross(b-a, c-a); return 2*abs((a*n).sum()/6)/max(1e-9, np.linalg.norm(n, axis=1).sum()/2)
def body(kind, *a):
    """a planted piece: ball-park shapes in layout millimetres, as manifolds"""
    import manifold3d as m3
    if kind == 'box': lo, hi = map(np.array, a); return m3.Manifold.cube((hi-lo).tolist()).translate(lo.tolist())
    b, d, l, ax = a; c = m3.Manifold.cylinder(l, d/2, d/2, 48); return (c if ax == 'z' else c.rotate((90, 0, 0)).translate((0, l, 0))).translate(list(map(float, b)))      # foot, diameter, length, axis z or y
def plant(w, things):
    """puts pieces into a World that are not on the solids: (name, manifold where it stands at the stored position, group, cylinder)"""
    from motion import _Sub
    S = object.__new__(_Sub); S.name = 'planted'; S.names = [t[0] for t in things]; n = len(things); S.part = np.arange(n); S.T = np.stack([np.eye(4)]*n); S.cyl = np.array([t[3] for t in things]); q = [t[1].to_mesh() for t in things]; S.V = [np.asarray(m.vert_properties)[:, :3] for m in q]; S.F = [np.asarray(m.tri_verts) for m in q]
    S.lo, S.hi = np.array([v.min(0) for v in S.V], float), np.array([v.max(0) for v in S.V], float); S.man, S.gap = {}, {}; w.S['planted'] = S; w.sub += ['planted']*n; w.k += list(range(n)); w.name += S.names; w.g = np.array(list(w.g)+[t[2] for t in things]); w.cyl = np.r_[w.cyl, S.cyl]; w.lo = np.r_[w.lo, S.lo]; w.hi = np.r_[w.hi, S.hi]; w.n += n; w.size = (w.hi-w.lo).max(1)
def run(cyl=3, steps=24, least=1., subs=None, budget=600, only=None, plants=None, fine=True):
    """cyl 0: all that turns and belongs to no cylinder's window (ends, gear bay, supply unit, turbochargers, journals), against the whole machine; only: these positions of the `steps`"""
    t0 = time.time(); y = CYL[cyl-1]; w = World(subs or SUBS, *((y-845, y+845) if cyl else (-1e9, 1e9)))
    if plants: plant(w, plants)
    S = {s: x for s, x in w.S.items()}
    at_ = lambda c: (w.g != 'still') & (w.g != 'turbo') & ((w.cyl == c) | (w.cyl == 0)) & (w.lo[:, 1] > CYL[c-1]-850) & (w.hi[:, 1] < CYL[c-1]+850)
    if cyl: mv = np.flatnonzero(at_(cyl)); first = len(mv)
    else: rest = (w.g != 'still') & ~np.any([at_(c+1) for c in range(len(CYL))], axis=0); mv = np.r_[np.flatnonzero(rest), np.flatnonzero((w.g != 'still') & ~rest)]; first = int(rest.sum())       # the others follow, only to be run into
    K = {i: (w.g[i], 1 if w.g[i] in MO['turn'] else int(w.cyl[i]) or cyl or 1) for i in mv};      # what turns about a fixed axis is one body, whichever cylinder its pieces are counted to
    still = np.flatnonzero(w.g == 'still'); W = {}; bad = set()
    print(len(mv), 'moving pieces,', len(still), 'still ones', round(time.time()-t0, 1), 's', flush=True)
    H = {}; box = {s: [((v.min(0)+v.max(0))/2., (v.max(0)-v.min(0))/2.) for v in x.V] for s, x in S.items()}
    for i in mv:
        s, k = w.sub[i], w.k[i]; p = S[s].part[k]
        if (s, p) not in H: H[s, p] = hullpts(S[s].V[p]).astype(float)
        W[i] = H[s, p]@S[s].T[k][:3, :3].T+S[s].T[k][:3, 3]
    hits = defaultdict(list); n = 0; keep = {}; cost = defaultdict(float); G = sorted(set(K.values()))
    order = sorted(range(steps), key=lambda k: (-next(q for q in (8, 4, 2, 1) if k*24//steps % q == 0), k))      # every eighth position first, then those between: a run that is stopped has still been all the way round
    if only is not None: order = [k for k in order if k in only]
    M, X = {}, {}
    def solid(i):
        c = keep if w.g[i] == 'still' else X
        if i not in c: c[i] = w.solid(i, M[K[i]] if c is X else None)
        return c[i]
    def reach(i, j):
        """do the two boxes, each lying as its own piece lies, meet? (separating planes along the six box axes)"""
        (A, a), (B, b) = frame(i), frame(j)
        for R, o, h, Q, p, g in ((A[:3, :3], A[:3, 3], a, B[:3, :3], B[:3, 3], b), (B[:3, :3], B[:3, 3], b, A[:3, :3], A[:3, 3], a)):
            if (np.abs(R.T@(p-o)) > h+np.abs(R.T@Q)@g-.5).any(): return False
        return True
    def frame(i):
        s, k = w.sub[i], w.k[i]; v = box[s][S[s].part[k]]; T = S[s].T[k] if w.g[i] == 'still' else M[K[i]]@S[s].T[k]; F = T.copy(); F[:3, 3] = T[:3, :3]@v[0]+T[:3, 3]; return F, v[1]
    def test(pairs, d):
        nonlocal n
        for i, j in pairs:
            if w.sub[i] == 'piston' and w.sub[j] == 'block' and INSIDE.match(w.name[i]) or not reach(i, j): continue
            a, b = solid(i), solid(j)
            if a is None or b is None: bad.add(f'{w.sub[i]}.{w.name[i]}' if a is None else f'{w.sub[j]}.{w.name[j]}'); continue
            t = time.time(); c = a ^ b; n += 1; e = c.is_empty(); cost[f'{w.sub[i]}.{w.name[i]} / {w.sub[j]}.{w.name[j]}'] += time.time()-t
            if e: continue
            v = c.volume(); parts = c.decompose() if v > 1 else [c]; dep, mid, big = max((width(p) for p in parts), key=lambda x: x[0])
            if dep >= least: hits[f'{w.sub[i]}.{w.name[i]}', f'{w.sub[j]}.{w.name[j]}'].append((round(dep, 1), round(alpha(cyl or 1, d) % 360, 1), [round(float(x)) for x in mid], round(big), round(v/1000, 1), w.g[i], w.g[j]))
    thick = {(s, p): min(2*float(min(box[s][p][1])), wall(x.V[p], x.F[p])) for s, x in S.items() for p in range(len(x.V))}; narrow = {i: thick[w.sub[i], S[w.sub[i]].part[w.k[i]]] for i in range(w.n)}; sub_ = [0, 0.]      # thinnest side of every piece; how many pairs were looked at between two steps, and the longest way left
    def between(d, lo0, hi0):
        """pieces too thin for the step: the way to the next position is cut into parts shorter than half of what the two have of wall together, and than WAY"""
        nonlocal M, X
        dd = 360/steps; M1 = {q: pose(*q, d+dd) for q in G}; lo1, hi1, far = np.zeros_like(lo0), np.zeros_like(hi0), np.zeros(len(mv))
        for a, i in enumerate(mv): q0, q = W[i]@M[K[i]][:3, :3].T+M[K[i]][:3, 3], W[i]@M1[K[i]][:3, :3].T+M1[K[i]][:3, 3]; lo1[a], hi1[a] = q.min(0), q.max(0); far[a] = 0 if K[i][0] == 'turbo' else np.sqrt(((q-q0)**2).sum(1).max())
        L, U = np.minimum(lo0, lo1)-1, np.maximum(hi0, hi1)+1; Q = defaultdict(list)
        def want(i, j, way):
            m = way/min(WAY, max(4., .5*(narrow[i]+narrow[j])))
            if m <= 1: sub_[1] = max(sub_[1], way); return
            m = min(MOST, 2**math.ceil(math.log2(m))); sub_[0] += 1; sub_[1] = max(sub_[1], way/m)
            for k in range(1, m): Q[k/m].append((i, j))
        for a, i in enumerate(mv[:first]):
            for j in still[((w.lo[still] < U[a]) & (w.hi[still] > L[a])).all(1)]: want(i, j, far[a])
            for b in np.flatnonzero(((L < U[a]) & (U > L[a])).all(1)):
                if b > a and K[mv[b]] != K[i]: want(i, mv[b], far[a]+far[b])
        for t in sorted(Q): M = {q: pose(*q, d+dd*t) for q in {K[i] for p in Q[t] for i in p if i in K}}; X = {}; test(Q[t], d+dd*t)
    for step, at in enumerate(order):
        d = STORED+at*360/steps; M = {q: pose(*q, d) for q in G}; lo, hi = np.zeros((len(mv), 3)), np.zeros((len(mv), 3))
        for a, i in enumerate(mv): q = W[i]@M[K[i]][:3, :3].T+M[K[i]][:3, 3]; lo[a], hi[a] = q.min(0), q.max(0)
        X = {}
        pairs = []
        for a, i in enumerate(mv[:first]):
            q = still[((w.lo[still] < hi[a]-.5) & (w.hi[still] > lo[a]+.5)).all(1)]; pairs += [(i, j) for j in q]
            o = np.flatnonzero(((lo < hi[a]-.5) & (hi > lo[a]+.5)).all(1)); pairs += [(i, mv[b]) for b in o if b > a and K[mv[b]] != K[i]]
        test(pairs, d)
        if fine: between(d, lo, hi)
        print(f'{step+1}/{steps}: {len(pairs)} pairs, {len(hits)} found, {time.time()-t0:.0f} s', flush=True)
        if time.time()-t0 > budget: print('stopped: out of time'); whole = steps; steps = step+1; print(f'{steps} of {whole} positions tested'); break
    print('slowest:', [(k, round(v, 1)) for k, v in sorted(cost.items(), key=lambda x: -x[1])[:12]])
    print(f'between the steps: {sub_[0]} pairs looked at more finely, longest way of a piece between two looks {sub_[1]:.0f} mm'); run.last = dict(finer_pairs=sub_[0], longest_way_mm=round(sub_[1], 1), groups={g: int(sum(K[i][0] == g for i in mv[:first])) for g in sorted({K[i][0] for i in mv[:first]})}, subs=sorted(w.S))
    return hits, bad, n, first, len(still), time.time()-t0, steps
def pumps():
    """the supply unit's fuel pumps: does the roller stand on its cam, does the tappet reach the plunger?"""
    d = np.load(npz('fuel')); N = [q['name'] for q in json.loads(str(d['meta']))]; L = ['## fuel: supply unit, measured as stored', '', '| pump | at Y | roller stands off its cam by | gap between tappet and plunger |', '|---|--:|--:|--:|']; C = np.array((GEARS['supply'][0], 0, GEARS['supply'][1]))
    def ends(name, p, u):
        i = N.index(name); k = min(np.flatnonzero(d['part'] == i), key=lambda k: _off(d['T'][k][:3, 3], p)); T = d['T'][k].astype(float); q = (d[f'v{i}']@T[:3, :3].T+T[:3, 3]-C)@u; return q.min(), q.max()
    for k, p in enumerate(MO['pumps']): u = np.array((p['dir'][0], 0, p['dir'][1])); L.append(f"| {k+1} | {p['y']:.0f} | {p['q']-pump_radius(k, STORED):.1f} mm | {ends('fuel_pump_plunger', p, u)[0]-ends('pump_tappet', p, u)[1]:.1f} mm |")
    return L+['', 'Negative: the plunger foot sits inside the hollow end of the tappet. Tappet, plunger and spring follow the cam together.', '']
def more():
    """two things the motion needs and the parts do not give"""
    def dims(sub, name): d = np.load(npz(sub)); N = [q['name'] for q in json.loads(str(d['meta']))]; v = d[f'v{N.index(name)}']; return np.sort(v.max(0)-v.min(0))[::-1]
    L = []
    try:
        a, b, c = dims('valve', 'actuator_piston'), dims('fuel', 'valve_control_piston'), dims('fuel', 'valve_control_body'); need = MO['valve']['lift']*(a[1]/b[1])**2
        if need > c[0]-b[0]: L += ['## fuel and valve: too little oil to open the exhaust valve', '', f'The actuator piston is {a[1]:.0f} mm across and must go down {MO["valve"]["lift"]:.0f} mm: {MO["valve"]["lift"]*a[1]**2*.7854/1e6:.1f} litres. The piston of the valve control unit is {b[1]:.0f} mm across and would have to travel {need:.0f} mm, in a body {c[0]:.0f} mm long. So it stands still in motion.py. Either piston can change; both sizes are assumed.', '']
    except (ValueError, OSError): pass
    return L
def report(hits, bad, n, nm, ns, sec, steps, cyl, least):
    L = [f'# Turning cylinder {cyl}: what runs into what', '', f'{steps} positions spread over one revolution, {nm} moving pieces against {ns} still ones and against each other, {n} volumes cut, {time.strftime("%H:%M", time.gmtime())} UTC. Made by `dense/turn.py`; poses from `dense/motion.py`.',
         f'Angles are this cylinder\'s own, after top dead centre. Depth: narrowest width of the shared volume. Under {least:g} mm is not listed (flat facets, bearing fits). Places in layout millimetres.', '']
    own = defaultdict(list)
    for (a, b), h in hits.items():
        m = max(h); o = a.split('.')[0], b.split('.')[0]; own[o[0] if o[0] == o[1] else ' and '.join(sorted(o))].append((m, a, b, h))
    if not hits: L += ['Nothing runs into anything.']
    for o in sorted(own, key=lambda o: -max(x[0][0] for x in own[o])):
        L += [f'## {o}', '', '| moving | runs into | depth | long | cm3 | at | where (x, y, z) | positions |', '|---|---|--:|--:|--:|--:|---|--:|']
        for m, a, b, h in sorted(own[o], key=lambda x: -x[0][0]): L.append(f'| {a} ({m[5]}) | {b}{"" if m[6] == "still" else " ("+m[6]+")"} | {m[0]:g} | {m[3]} | {m[4]:g} | {m[1]} | {m[2][0]}, {m[2][1]}, {m[2][2]} | {len(set(x[1] for x in h))} of {steps}{", always" if len(set(x[1] for x in h)) == steps else ""} |')
        L.append('')
    L += pumps()+more()
    if bad: L += ['Not tested, because their meshes do not close: '+', '.join(sorted(bad))+'.', '']
    open(HERE+'/motion_report.md', 'w').write('\n'.join(L)+'\n')
def _chunk(q):
    import io, contextlib
    with contextlib.redirect_stdout(io.StringIO()): r = run(q[0], q[1], q[2], budget=1e9, only=set(q[3]))
    return q[0], r, run.last
def everything(steps, least, procs, cyls=None, part=''):
    """all cylinders and all that belongs to none, each position once; dense/motion_all.json and dense/motion_all.md. In parts: cyls, some of 0..14, into dense/motion_part_PART.json"""
    import multiprocessing as mp; t0 = time.time(); J = [(c, steps, least, list(range(k, steps, 12))) for c in (cyls or range(len(CYL)+1)) for k in range(12)]; H = {}; bad = set(); n = 0; pc = {}; more_ = {}
    head = dict(solids={s: time.strftime('%H:%M:%S', time.gmtime(os.path.getmtime(npz(s)))) for s in SUBS if os.path.exists(npz(s))}, sha256={s: hashlib.sha256(open(npz(s), 'rb').read()).hexdigest()[:12] for s in SUBS if os.path.exists(npz(s))}, subsystems=[s for s in SUBS if os.path.exists(npz(s))], steps=steps, step_degrees=360/steps, angles=f'{steps} positions, every {360/steps:g} degrees from 0; between them finer for pieces thinner than the way they go', least=least)
    print(json.dumps(head), 'cylinder windows (from the free end; 0 = belongs to none):', list(cyls or range(len(CYL)+1)), flush=True)
    with mp.get_context('spawn').Pool(max(1, procs//2), initializer=calm, maxtasksperchild=1) as P:       # every worker keeps to two processors
        for i, (c, r, l) in enumerate(P.imap_unordered(_chunk, J)):
            for k, v in r[0].items(): H.setdefault(k, {}).setdefault(c, []).extend(v)
            bad |= r[1]; n += r[2]; pc[c] = r[3]; q = more_.setdefault(c, dict(l, finer_pairs=0)); q['finer_pairs'] += l['finer_pairs']; q['longest_way_mm'] = max(q['longest_way_mm'], l['longest_way_mm']); print(f'{i+1} of {len(J)}: {len(H)} kinds of touch, {time.time()-t0:.0f} s', flush=True)
    json.dump(dict(head, windows=more_, cut=n, pieces=pc, bad=sorted(bad), touches=[dict(a=a, b=b, at={c: sorted(v, key=lambda x: x[1]) for c, v in h.items()}) for (a, b), h in H.items()]), open(HERE+(f'/motion_part_{part}.json' if part else '/motion_all.json'), 'w'))
    if not part: listing()
def join(files, some=False):
    """parts of one run, made from the same solids, into one list. some: a trial with cylinders missing, read the same way but written as motion_trial, never as the result"""
    name = 'motion_trial' if some else 'motion_all'; P = [json.load(open(f)) for f in files]; A = P[0]; T = {}
    if any(p[k] != A[k] for p in P for k in ('sha256', 'steps', 'least')): raise ValueError('the parts were not made from the same solids and positions')
    have = sorted(int(c) for p in P for c in p['pieces'])
    if have != list(range(len(CYL)+1)) and not some: raise ValueError(f'parts do not cover each cylinder once: {have}')
    for p in P:
        for t in p['touches']: T.setdefault((t['a'], t['b']), {}).update(t['at'])
    json.dump(dict(A, cut=sum(p['cut'] for p in P), windows={c: q for p in P for c, q in p.get('windows', {}).items()}, pieces={c: n for p in P for c, n in p['pieces'].items()}, bad=sorted({b for p in P for b in p['bad']}), touches=[dict(a=a, b=b, at=h) for (a, b), h in T.items()]), open(HERE+f'/{name}.json', 'w')); listing(name)
def planted(cyl=3):
    """does this file find what is in the way? Pieces are planted where the motion formulas say when and how deep they must be struck; the engine without them stands beside. Cylinder window `cyl`, a few angles, then one tooth in the gear bay"""
    from motion import cross_z, valve_lift; c, N, y = cyl, 180, CYL[cyl-1]; at = lambda k: STORED+k*360/N; ang = lambda k: alpha(c, at(k)) % 360; near = lambda a: min(range(N), key=lambda k: abs((ang(k)-a+180) % 360-180)); out = []; some = ['shaft', 'running', 'piston', 'frame', 'bedplate', 'block', 'valve']      # enough to be struck, and quick
    w = World(some, y-845, y+845); find = lambda sub, name, g: next(i for i in range(w.n) if w.sub[i] == sub and w.name[i] == name and w.g[i] == g and w.cyl[i] in (0, c)); solid = lambda i, k: w.solid(i, pose(w.g[i], c, at(k)))
    def under(i, k, x, y_, d=30):
        """lowest point of piece i over a round spot"""
        q = body('cyl', (x, y_, -9000), d, 30000, 'z') ^ solid(i, k); return float(np.asarray(q.to_mesh().vert_properties)[:, 2].min())
    low = near(180); shoe = find('running', 'guide_shoe', 'crosshead'); b = solid(shoe, low).bounding_box(); spots = []
    for x in np.linspace(b[0]+25, b[3]-25, 12):
        for q in np.linspace(b[1]+25, b[4]-25, 12):
            try: h = [under(shoe, low, x+i*20, q+j*20, 3) for i, j in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))]
            except ValueError: continue                                            # nothing over that spot
            if max(h)-min(h) < .05: spots.append((h[0], x, q))
    zs, xs, ys = min(spots)
    web = next(i for i in range(w.n) if w.sub[i] == 'shaft' and w.name[i].startswith('crank_web') and w.g[i] == 'shaft' and w.cyl[i] in (0, c)); B = solid(web, low).bounding_box(); yw = (B[1]+B[4])/2; zw = under(web, low, 0, yw, 40)
    V = MO['valve']; full = near((V['opens']+V['rise']+V['shuts']-V['fall'])/2); disc = find('valve', 'valve_spindle', 'valve'); D = solid(disc, full).bounding_box(); zv = under(disc, full, 60, y)
    k0 = near(90); half = k0+.5; a0 = math.radians(alpha(c, STORED+half*360/N)); u = lambda a, r: (MO['swing']*r*math.sin(a), r*math.cos(a)); R_ = 1900      # a thin plate on the web and a pin that meet only halfway between two positions; far out, where nothing else is
    back = np.linalg.inv(pose('shaft', c, STORED+half*360/N)); px, pz = u(a0, R_); plate = body('box', (px-60, yw-20, pz-2), (px+60, yw+20, pz+2)).transform(back[:3, :4])
    h2 = k0+.28; a2 = math.radians(alpha(c, STORED+h2*360/N)); qx, qz = u(a2, R_+150); back = np.linalg.inv(pose('shaft', c, STORED+h2*360/N)); angle = (body('box', (qx-60, yw-20, qz-2), (qx+60, yw+39, qz+2))+body('box', (qx-60, yw+35, qz-60), (qx+60, yw+39, qz+60))).transform(back[:3, :4])      # the same plate as one wall of a large thin piece, whose box looks thick
    P = [('bolt_under_the_shoe', body('cyl', (xs, ys, zs+5-60), 40, 60, 'z'), 'still', c), ('bolt_under_the_web', body('cyl', (0, yw, zw+5-60), 40, 60, 'z'), 'still', c), ('bolt_under_the_valve', body('cyl', (60, y, zv+5-60), 30, 60, 'z'), 'still', c), ('thin_plate_on_the_web', plate, 'shaft', c), ('thin_pin', body('cyl', (px, yw-30, pz), 8, 60, 'y'), 'still', c), ('large_thin_angle_on_the_web', angle, 'shaft', c), ('second_thin_pin', body('cyl', (qx, yw-30, qz), 8, 60, 'y'), 'still', c)]
    shoe_deep = lambda k: 5-(cross_z(c, at(k))-cross_z(c, at(low))); valve_deep = lambda k: 5-(valve_lift(ang(full))-valve_lift(ang(k)))
    tests = [('running.guide_shoe', 'planted.bolt_under_the_shoe', shoe_deep, low, .1), ('shaft.'+w.name[web], 'planted.bolt_under_the_web', None, low, .6), ('valve.valve_spindle', 'planted.bolt_under_the_valve', valve_deep, full, .1)]
    ks = sorted({(m+q) % N for m in (low, full) for q in (-40, -8, -3, 0, 3, 8, 40)}|{k0}); ok = lambda what, good, say='': (out.append(bool(good)), print('ok   ' if good else 'WRONG', what, say, flush=True))
    clean = run(c, N, .3, some, 1e9, set(ks)); ok('the engine as it is, nothing planted', not clean[0], f'{clean[2]} cuts, found {[k for k in clean[0]]}'); got = run(c, N, .3, some, 1e9, set(ks), P); H = got[0]; ok('nothing found but what was planted', all('planted.' in a+b for a, b in set(H)-set(clean[0])), '')
    for a, b_, deep, k, tol in tests:
        h = {x[1]: x[0] for x in H.get((a, b_), [])}; best = h.get(round(ang(k), 1), 0); ok(f'{b_}: 5 mm in the way of {a} at {ang(k):.0f} degrees', abs(best-5) < tol, f'found {best} mm there')
        if deep:
            want = {round(ang(q), 1): deep(q) for q in ks}; sure = {q for q, v in want.items() if v >= .35}; ok('   struck at just the angles the formula says, and as deep', sure <= set(h) and all(want.get(q, 1) > .25 for q in h) and all(abs(h[q]-want[q]) < .15 for q in sure if q in want), f'{len(sure)} of {len(ks)} positions: '+', '.join(f'{q:g}: {h.get(q, 0):.1f} for {want[q]:.1f}' for q in sorted(sure)))
        else: ok('   struck there and not at the far angles', all(round(ang((k+q) % N), 1) not in h for q in (-40, 40)), f'at {sorted(h)}')
    h = H.get(('planted.large_thin_angle_on_the_web', 'planted.second_thin_pin'), []); ok('the same wall as part of a large thin piece, met a quarter of the way between two positions', any(x[0] >= 3. for x in h), f'found {[(x[0], x[1]) for x in h]}')
    h = H.get(('shaft.thin_plate_on_the_web'.replace('shaft', 'planted'), 'planted.thin_pin'), []); ok('a 4 mm plate and an 8 mm pin that meet only between two positions', any(x[0] >= 3.5 for x in h), f'found {[(x[0], x[1]) for x in h]}'); far = 2*R_*math.sin(math.pi/N); q = run(c, N, .3, ['shaft'], 1e9, {k0}, P, fine=False)[0]; ok('   and the same without the finer look: missed', ('planted.thin_plate_on_the_web', 'planted.thin_pin') not in q, f'one step is {far:.0f} mm there')
    # a tooth of the intermediate wheel 2 mm too thick on one flank: the wheel turned by 2 mm, of which one tooth is kept
    G = GEARS; gy = sum(G['y'])/2; W = World(['shaft'], G['y'][0]-400, G['y'][1]+400); i = next(q for q in range(W.n) if W.name[q] == 'intermediate_gear_wheel'); ix, iz, ir = G['idler']; mesh_at = math.atan2(-iz, -ix); wheel = W.solid(i); ratio = MO['turn']['idler']['ratio']; k = 10; z = MO['teeth']['idler']; pitch = 2*math.pi/z
    turned = lambda m, a: m.translate((-ix, 0, -iz)).rotate((0, math.degrees(a), 0)).translate((ix, 0, iz)); step = math.radians(k*360/N*ratio)
    cx, cz = ix+ir*math.cos(mesh_at), iz+ir*math.sin(mesh_at); spot = body('box', (cx-22, G['y'][0]-50, cz-22), (cx+22, G['y'][1]+50, cz+22)); ks = list(range(0, 21)); found = {}
    for sg in (1, -1):
        lump = turned(turned(wheel, sg*2/ir) ^ turned(spot, step) if False else (turned(turned(wheel, sg*2/ir), step) ^ spot), -step); hh = run(0, N, .3, ['shaft'], 1e9, set(ks), [('thick_tooth', lump, 'idler', 0)])[0]; found[sg] = {x[1]: x[0] for q, v in hh.items() if 'planted.thick_tooth' in q and any('crank_gear_wheel' in t for t in q) for x in v}
    a_ = round(alpha(1, at(k)) % 360, 1); lash = json.load(open(os.path.dirname(HERE)+'/analysis/engine/gears.json')); clean = run(0, N, .3, ['shaft'], 1e9, set(ks))[0]; ok('gear bay as it is: the teeth do not touch', not any('gear_wheel' in a and 'gear_wheel' in b for a, b in clean), f'{list(clean)[:4]}')
    for sg, h in found.items(): ok(f'tooth 2 mm too thick, flank {sg:+d}: struck by the crank wheel near {a_:g} degrees', h and 1.2 < max(h.values()) < 2.1 and min(abs((q-a_+180) % 360-180) for q in h) <= 2 and all(abs((q-a_+180) % 360-180) < 8 for q in h), f'2 mm along the pitch circle is 1.88 across the flank, less the play there; found {h}')
    print(f'{sum(out)} of {len(out)} right'); return all(out)
def covers(D):
    """what the turn can and cannot see, in words, with this run's own numbers"""
    far = max([q['longest_way_mm'] for q in D.get('windows', {}).values()] or [0])
    return (f'Between the positions every pair that comes near was looked at again, up to {MOST} times as finely; nothing moved further than {far:.0f} mm between two looks. **Sure to be caught:** two pieces whose steel, measured along the way they move past each other, is together at least {far+.6:.0f} mm. Thinner pairs were looked at more finely by their mean wall, and most are caught, but that is not certain. '
            f'**Not covered:** touches under {D["least"]:g} mm; clearance (this finds touching, it does not measure air); bodies are rigid and cold, at drawn size, in the middle of their bearings, without bending, twist, heat, wear or oil film; the turbochargers\' rotors are looked at only at the positions themselves; pieces wrapped up inside the piston are not cut against the cylinder block; pieces that turn together are not cut against each other.')
def listing(name='motion_all'):
    D = json.load(open(HERE+f'/{name}.json')); N = D['steps']; R = []
    for t in D['touches']:
        v = [x for h in t['at'].values() for x in h]; m = max(v); q = min(len(set(x[1] for x in h)) for h in t['at'].values()); R.append((m[0], q >= .95*N, t, m, max(len(set(x[1] for x in h)) for h in t['at'].values())))
    L = ['# Turning the whole machine: what runs into what', '']+([] if name == 'motion_all' else ['TRIAL of a few positions and cylinders, not the result.', '']) +[f'All 14 cylinders and all that turns and belongs to none (ends, gear bay, supply unit, turbochargers, journals): {N} positions over one revolution, every {360/N:g} degrees, {sum(D["pieces"].values())} moving pieces, {D["cut"]} volumes cut. Made by `dense/turn.py --all`; poses from `dense/motion.py`.',
         f'Depth: narrowest width of the shared volume; listed from {D["least"]:g} mm. Angles after the top dead centre of the cylinder named (of cylinder 1 for the pieces of none, written 0). Places in layout millimetres. '+covers(D), 'Times of the solids used (UTC): '+', '.join(f'{k} {v}' for k, v in D['solids'].items())+'.', '']
    for title, flag in (('Touches in part of the turn', False), ('Shared volume all the way round (a fit or bearing drawn too tight, or facets of a round part)', True)):
        q = sorted((x for x in R if x[1] == flag), key=lambda x: -x[0]); L += [f'## {title}: {len(q)}', '']+(['| moving | runs into | depth | at | where (x, y, z) | positions | cylinders |', '|---|---|--:|--:|---|--:|---|'] if q else [])
        for dep, _, t, m, k in q: L.append(f'| {t["a"]} ({m[5]}) | {t["b"]}{"" if m[6] == "still" else " ("+m[6]+")"} | {dep:g} | {m[1]} | {", ".join(map(str, m[2]))} | {k} of {N} | {"all 14" if len(t["at"]) == 14 else ", ".join(sorted(t["at"], key=int))} |')
        L.append('')
    if D['bad']: L += ['Not tested, because their meshes do not close: '+', '.join(D['bad'])+'.', '']
    open(HERE+f'/{name}.md', 'w').write('\n'.join(L)); print(len(R), f'kinds of touch; dense/{name}.md')
if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('--cyl', type=int, default=3); p.add_argument('--steps', type=int, default=24); p.add_argument('--min', type=float, default=1.); p.add_argument('--subs'); p.add_argument('--budget', type=float, default=400); p.add_argument('--all', type=int, metavar='POSITIONS', help='every cylinder and every other moving piece'); p.add_argument('--cyls', help='with --all: only these, 0 for what belongs to no cylinder'); p.add_argument('--part', default='', help='name of this part'); p.add_argument('--join', nargs='+', metavar='FILE'); p.add_argument('--some', action='store_true', help='with --join: a trial that lacks cylinders, into motion_trial'); p.add_argument('--test', action='store_true', help='planted pieces: are they found?'); p.add_argument('--procs', type=int, default=int(os.environ.get('FARM_CPUS', 4))); a = p.parse_args()
    if a.test: calm(); sys.exit(0 if planted(a.cyl) else 1)
    if a.join: join(a.join, a.some); sys.exit()
    if a.all: everything(a.all, a.min, a.procs, [int(c) for c in a.cyls.split(',')] if a.cyls else None, a.part); sys.exit()
    r = run(a.cyl, a.steps, a.min, a.subs.split(',') if a.subs else None, a.budget); f = os.path.join(__import__('tempfile').gettempdir(), 'motion'); os.makedirs(f, exist_ok=True); json.dump([[*k, v] for k, v in r[0].items()], open(f+'/turn.json', 'w')); report(*r, a.cyl, a.min); print(len(r[0]), 'pairs of kinds; dense/motion_report.md')
