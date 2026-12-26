"""THE WHOLE ENGINE, taken apart to the last bolt; read upwards it is the first erection.     python dense/order/whole.py [--jobs 64] [--folder dense/out]   ->  dense/order/order.json      (prove.py then tests that file afresh and knows nothing of this one)
Rules, not lists: a step names pieces by subsystem, kind and place (UNIT in order.py for what belongs to a cylinder, WHOLE, RODS and REST below for what is left). A piece belongs to the first step that names it.
WHAT MOVES TOGETHER (bodies). A bead of weld joins the pieces it touches; coats, engravings and stiffeners go with the piece they touch; shrunk joints of the crankshaft stay together; a unit named by a rule (cover with valve, piston with rod) goes as one and is stripped on its bench.
WHO GOES FIRST inside a step is found: each body has a list of ways (own axis, up, to the sides, with a short first leg), each way has what stands in it, and a body goes as soon as one of its ways is empty. What waits for a later step is carried on to it ("late").
Bodies that lock each other are written down as blocked, with what blocks them: the one with the fewest in its way goes, so that the rest can be tried.
A light piece (under 25 kg) is moved clear by its own length, past the studs through it, and 30 mm more; from there a hand carries it. A heavy one is followed until it hangs above everything that stands, or is out beside the engine."""
import os, sys, re, json, argparse, time, collections, heapq
import numpy as np
from engine import Engine, HERE, solids, calm
from layout import CYL, NO, N, PITCH, TC_X, TC_Y
import fleet, order, guide, switch, lines
from order import UNIT, Order, IN, UP, DOWN, FUEL, EXH, FAST, FUSED, RHO, X92, MIM, HOOK, EXH_CRANK
MID = (CYL[0]+CYL[-1])/2; HAND = 25.; TOP = 11300.                                 # kg a person lifts alone (assumed limit); height under which everything on the engine stands
BEAD = re.compile(r'(^|_)weld(_|$)|fillet_weld|flange_weld|weld_ring|girth_weld|seam$')
COAT = re.compile(FUSED.pattern+r'|_paint|paint_|plastic_(black|white)|^numeral_|^(number|stamp|stencil|sign_lettering|deck_stencil)|_lettering|stencil_digit|warning_(wave|mark|border|flash)|flow_arrow|colour_band|witness|_edge$|marking_|_label$')
PART = re.compile(r'stiffener|(^|_)ribs?(_|$)|gusset|hole_ring|hole_collar|slot_ring|manhole_collar|lightening_collar|stringer|weldolet|(weld|sensor|drain|thermometer|thermowell|tapping)_boss|lifting_lug|cap_lug|(^|_)rung(_|$)|joint_pad|joint_flange|top_flange|edge_flange|foot_flange|foot_shelf|girder_bottom|saddle_(web|pad|collar)|opening_collar|door_frame|casing_frame|bracket_(web|shelf|backplate)|bellmouth|hinge_bracket|casing_hinge$|dog_lug|carrier_piece|carrier_ring|band_piece|weldneck_flange|flange_89$|pipe_flange|blade_locking|screwed_boss')
LOOSE = re.compile(r'gasket|oring|o_ring|_seal(_|$)|cable|hose|conduit|clip|shim|chock')
SHRUNK = re.compile(r'^(crank_web|crankpin|main_journal|journal_with|shrink_fit|free_end_shaft|thrust_shaft)')
def ways_of(P, b, t):
    """the ways out a body suggests, the likeliest first: lists of legs"""
    E = P.E; i = int(b[0]); nm = E.name[E.k[i]].split('.')[1]; A = E.T[i][:3, :3]; z = A[:, 2]; ax = []; m = P.mass(b); fast = bool(FAST.search(nm)); X = [np.array(q, float) for q in (UP, FUEL, EXH, (0, 1, 0), (0, -1, 0), DOWN)]
    for d in ([z, -z] if fast else [X[0], z, -z])+[A[:, 0], -A[:, 0], A[:, 1], -A[:, 1]]+X:
        if not any(d@e > .9998 for e in ax): ax.append(d/np.linalg.norm(d))
    if len(b) == 2 and (h := [j for j in b if E.name[E.k[j]].endswith('.grating_clip_bolt')]):          # slacken it, slide clip and hook off the flange along the mesh, lift both out through the mesh
        R = E.T[h[0]][:3, :3]; return [((*np.round(-R[:, 0], 5).tolist(), q), (*np.round(R[:, 2], 5).tolist(), 90.)) for q in (32., 35., 38., 26., 20.)]          # the hook reaches 12.6 to 30.6 under the flange
    lo, hi = E.lo[b].min(0), E.hi[b].max(0); S = [((*np.round(d, 5).tolist(), P.length(b, d, lo, hi, t)),) for d in ax]
    if m <= HAND*min(2, getattr(P, 'people', 1)) or fast: return S          # by hand; a load of up to 50 kg by two
    up = float(round(min(max(400, TOP-lo[2]), max(30, HOOK-500-hi[2])))); side = lambda q: (float(q), 0., 0., float(round(max(600, 3600+(hi[0] if q < 0 else -lo[0])))))          # clear above all, or out beside the galleries
    return [((0., 0., 1., up),), (side(-1),), (side(1),)]+[(s[0], (0., 0., 1., up)) for s in S if s[0][2] < .9]+[(s[0], side(q)) for s in S if abs(s[0][0]) < .9 for q in (-1, 1)]
class Planner(fleet.Fleet):
    def __init__(s, E, jobs):
        super().__init__(E, jobs); s.kn = np.array([q.split('.')[1] for q in E.name], object); s.sb = np.array([q.split('.')[0] for q in E.name], object); s.kg = np.array([E.vol[k]*RHO.get(E.mat[k], 7850)*1e-9 for k in range(len(E.name))]); s.pin = np.array([bool(re.search(r'stud|bolt|dowel|(^|_)(hex|cap)_m?\d', q)) for q in s.kn])[E.k]
        s.here = np.ones(E.n, bool); s.t = 0; s.steps = []; s.bench = []; s.left = {}; s.rev = collections.defaultdict(list); s.crank = None; s.park = {}; s.saved = 0; s.orders = {}; s.lead_of = {}
        fleet.WAYS = lambda p, b, k, t: (lambda w: w[k] if k < len(w) else None)(ways_of(p, b, t))
    def mass(s, b): return float(s.kg[s.E.k[np.asarray(b)]].sum())
    def length(s, b, d, lo, hi, t):
        """past the far end of every stud, bolt or dowel through it, at least its own length, and 30 mm more"""
        E = s.E; i = b[0]; R = float(np.abs(d)@(hi-lo))
        if len(b) == 1: R = min(R, 2*float(np.abs(d@E.T[i][:3, :3])@E.h[E.k[i]]))
        J = s.near(lo, hi, t); J = J[s.pin[J]]; J = J[~np.isin(J, b)]; back = float(d@(lo+hi)/2)-R/2
        if len(J):
            A = np.abs(np.einsum('nij,i->nj', E.T[J][:, :3, :3], d)); far = E.c[J]@d+(A*E.h[E.k[J]]).sum(1); par = np.abs(E.T[J][:, :3, 2]@d) > .99
            if par.any(): R = max(R, float((far[par]-back).max()))
        return float(round(min(R, 1500)+30))
    # ------------------------------------------------------------------ what moves together
    def bodies(s, y=None):
        """group[i] = the body of piece i; with y only the pieces that reach within 1700 of it are asked (one cylinder unit: farther ones neither move nor stand in a way)"""
        E = s.E; up = np.arange(E.n)
        def root(i):
            while up[i] != i: up[i] = up[up[i]]; i = up[i]
            return i
        K = lambda f: np.array([bool(f(a, q)) for a, q in zip(s.sb, s.kn)])[E.k]
        bead = K(lambda a, q: BEAD.search(q)); coat = K(lambda a, q: COAT.search(q)) & ~bead; loose = K(lambda a, q: FAST.search(q) or LOOSE.search(q)); part = K(lambda a, q: PART.search(q)) & ~bead & ~coat & ~loose; shr = K(lambda a, q: a == 'shaft' and SHRUNK.search(q)); soft = E.soft[E.k]; weld = K(lambda a, q: re.search(r'^(stud_m\d+x\d+(_drip)?_welded|turbo_(vent|oil_clamp)_pad(_[a-z])?|feed_flange_stud|feed_foot_weld|sensor_bracket_stud|sensor_foot_weld|nut_m\d+_weld(ed)?)$', q))          # a bare stud welded to the wall stays with the wall, beam or floor of another subsystem, not with what hangs on it
        w = np.flatnonzero((bead | coat | part | shr | weld) & (True if y is None else (E.lo[:, 1] < y+1700) & (E.hi[:, 1] > y-1700))); D = [(1., 0., 0., 1.), (-1., 0., 0., 1.), (0., 1., 0., 1.), (0., -1., 0., 1.), (0., 0., 1., 1.), (0., 0., -1., 1.)]; T = s.ask([([i], [d], -1) for i in w for d in D], False); touch = collections.defaultdict(set)
        for n, r in enumerate(T): touch[int(w[n//6])] |= {q[1] for q in r[1]}
        alone = []
        for i in map(int, w):
            J = [j for j in touch[i] if not loose[j] and not (soft[j] and not coat[i])]
            if weld[i]: J = [j for j in J if (s.kn[E.k[i]].startswith('nut') or s.sb[E.k[j]] != s.sb[E.k[i]]) and not FAST.search(s.kn[E.k[j]])] ; J = [max(J, key=lambda j: s.kg[E.k[j]])] if J else []
            elif shr[i]: J = [j for j in J if shr[j] and not ('coupling' in s.kn[E.k[i]] and 'coupling' in s.kn[E.k[j]])]
            elif bead[i]: J = [j for j in J if not coat[j]]
            elif J: J = [max(J, key=lambda j: (s.sb[E.k[j]] == s.sb[E.k[i]], not coat[j], E.vol[E.k[j]]))]
            for j in J: up[root(i)] = root(j)
            if not J: alone.append(E.id(i))
        clip = np.flatnonzero(K(lambda a, q: q == 'grating_clip' or q.startswith('grating_clip_flat')))
        for i in np.flatnonzero(K(lambda a, q: q == 'grating_clip_bolt')):          # the hook was welded on after the clip was put over the bolt: they stay together
            for j in clip[((E.lo[clip] < E.hi[i]) & (E.hi[clip] > E.lo[i])).all(1)][:1]: up[root(int(j))] = root(int(i))
        B = collections.defaultdict(list); [B[int(root(i))].append(i) for i in range(E.n)]
        s.B = [np.array(sorted(b, key=lambda i: -E.vol[E.k[i]])) for b in B.values()]; s.group = np.empty(E.n, int)
        for n, b in enumerate(s.B): s.group[b] = n
        print(f'{len(s.B)} bodies from {E.n} pieces; {len(alone)} beads, coats or stiffeners touch nothing', flush=True); [print('       ', E.id(b[0]), f'x{len(b)}, {s.mass(b):.0f} kg') for b in sorted(s.B, key=len, reverse=True)[:40]]; print('  alone:', collections.Counter(q.split('#')[0] for q in alone).most_common(30), flush=True)
    def whole(s, idx):
        """bodies of these pieces: the grouping cut to what is named"""
        d = collections.defaultdict(list); [d[int(s.group[i])].append(int(i)) for i in idx]; return [np.array(sorted(b, key=lambda i: -s.E.vol[s.E.k[i]])) for b in d.values()]
    # ------------------------------------------------------------------ one step
    def leave(s, b): s.here[b] = False; s.gone[b] = s.t; s.t += 1
    def turn(s, cyl, a):
        if s.crank == (cyl, a): return
        s.E.turn(cyl, a)
        for b, T in s.park.items(): s.E.T[list(b)] = T
        s.E.boxes(); s.rebin(); s.crank = (cyl, a); s.left = {k: (b, r, {}) for k, (b, r, _) in s.left.items()}; s.rev.clear()          # what waits is measured again after the crank has moved
    def peel(s, new, rec, carry=True):
        """take these bodies, and those still waiting, off one after another. s.left: number -> (body, rank, {way: [legs, how many still in it, who]})"""
        E = s.E; late0 = set(s.left); base = (max((r for _, r, _ in s.left.values()), default=0)//10**7+1)*10**7
        for n, b in enumerate(sorted(new, key=lambda b: (-round(abs(E.c[b[0]][1]-MID)/100) if rec.get('ends_first') else round(E.c[b[0]][1]/PITCH), not FAST.search(s.kn[E.k[b[0]]]), -E.c[b[0]][2]))): s.left[int(b[0])] = (b, base+n, {})
        ready, few = [], []; late = stuck = 0; V = {}          # V: body -> pieces that must be away first because no tool goes on behind them; they stop it like a piece in its way, but are never written down as one
        for lead, rx, mm in getattr(s, 'behind', ()):
            front = [int(j) for b, _, _ in s.left.values() for j in b if s.kn[E.k[j]].startswith(lead)]
            for q, (b, _, _) in s.left.items():
                for i in b:
                    if front and re.search(rx, s.kn[E.k[i]]): V.setdefault(q, set()).update(j for j in front if ((E.lo[j] < E.hi[i]+mm) & (E.hi[j] > E.lo[i]-mm)).all())
        def arm(q, w):
            c = s.left[q][2][w][1]; r = s.left[q][1]
            if c == 0: heapq.heappush(ready, (r, q, w))
            else: heapq.heappush(few, (c, r, q, w))
        def off(q, w, by=()):
            nonlocal late
            b, r, W = s.left.pop(q); m = dict(pieces=E.pack(b), out=[list(l) for l in W[w][0]]); late += q in late0
            if len(by): m['blocked'] = sorted({E.id(j) for j in by})[:8]
            rec['moves'].append(m); s.leave(b)
            for j in b:
                for p, v in s.rev.pop(int(j), ()):
                    if p in s.left and v in s.left[p][2]: s.left[p][2][v][1] -= 1; arm(p, v)
        def flow():
            while ready:
                r, q, w = heapq.heappop(ready)
                if q in s.left and w in s.left[q][2] and s.left[q][2][w][1] == 0: off(q, w)
        for q, (b, r, W) in list(s.left.items()):
            for w in list(W): arm(q, w)
        flow(); more = {q: max(W, default=-1)+1 for q, (b, r, W) in s.left.items()}
        while more:
            Q = list(more); R = s.ask([(s.left[q][0], ('way', more[q]), s.t-.5) for q in Q])
            for q, r in zip(Q, R):
                if r is None: more[q] = None; continue
                J = {h[1] for h in r[1] if s.here[h[1]]}; hit = J; J = J | {j for j in V.get(q, ()) if s.here[j]}; w = more[q]; s.left[q][2][w] = [r[0], len(J), hit]; more[q] += 1
                for j in J: s.rev[j].append((q, w))
                arm(q, w)
            flow(); more = {q: w for q, w in more.items() if w is not None and q in s.left}
        seen = {}
        def rescue():
            while True:
                Q = [q for q, (b, _, _) in s.left.items() if not any(s.here[j] for j in V.get(q, ())) and s.mass(b) <= HAND*min(2, getattr(s, 'people', 1)) and (q not in seen or not all(s.here[j] for j in seen[q]))]
                if not Q: return
                got, who = s.round_about(Q); [seen.__setitem__(q, frozenset(int(j) for j in who[q])) for q in Q]; rec['round_about'] = rec.get('round_about', 0)+len(got)
                for q in sorted(got, key=lambda q: s.left[q][1]): s.left[q][2][-1] = [got[q], 0, set()]; off(q, -1)
                flow()
                if not got: return
        s.straight or rescue()
        while few:                                         # locks
            idle = next(((q, w) for q in V if q in s.left for w, (_, _, hit) in s.left[q][2].items() if not any(s.here[j] for j in hit)), None)          # held back for the sake of a tool only: before anything is called blocked it goes, and the proof says that its tool has no room
            if idle: off(*idle); flow(); s.straight or rescue(); continue
            # everything in the best way waits here too
            c, r, q, w = heapq.heappop(few)
            if q not in s.left or w not in s.left[q][2] or s.left[q][2][w][1] != c: continue
            J = [j for j in s.left[q][2][w][2] if s.here[j]]
            if carry and any(s.soon[int(j)] and s.lead_of.get(int(j), -1) not in s.left for j in J): continue          # what stops it leaves in a step before the next big lift: it waits. Else it is refused here, in its own step
            stuck += 1; off(q, w, J); flow(); s.straight or rescue()
        rec['late'] = late; return stuck
    straight = rule = False; until = None
    def ask(s, tasks, *a, **k):
        """rule: nothing is swept; every body takes the first way it suggests, and nothing is said about what stands in it"""
        if not s.rule and s.until and time.time() > s.until: s.rule = True; print('THE TIME FOR SEARCHING IS UP: from here on the ways are drawn by rule', flush=True)
        if not s.rule: return super().ask(tasks, *a, **k)
        out = []
        for b, l, t in tasks: w = fleet.WAYS(s, b, l[1], t) if l and l[0] == 'way' else l; out.append(None if w is None else (w, []))
        return out
    LADDER = (15., 22., 30., 40., 80., 160.); BEAM = 8; LEGS = 3
    def round_about(s, Q):
        """small bodies that no single straight way sets free: up to three straight legs one after another, as a hand does it (out of the hole, aside, away). Each is swept exactly like any other way. Free = moved clear of its old place by its own size and 30 mm along one axis.
        -> ({number: legs}, {number: who stood in the ways that were tried})"""
        E = s.E; t = s.t-.5; done = {}; who = collections.defaultdict(set); front = {q: [()] for q in Q}; X = np.array([(0, 0, 1), (0, 0, -1), (1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0)], float); axes = {}
        for q in Q:
            b = s.left[q][0]; A = E.T[b[0]][:3, :3].T; V = list(X)
            for d in [*A, *-A, *(np.array([(a, c, 0) for a in (1, -1) for c in (1, -1)])*.5**.5)]:
                if not any(d@e > .996 for e in V) and len(V) < 12: V.append(d)
            axes[q] = [tuple(np.round(d, 5).tolist()) for d in V]
        for level in range(s.LEGS):
            T = []; tag = []
            for q, F in front.items():
                b = s.left[q][0]; size = E.hi[b].max(0)-E.lo[b].min(0)+30
                for legs in F:
                    at = sum((np.array(l[:3])*l[3] for l in legs), np.zeros(3))
                    for d in axes[q]:
                        if legs and np.dot(d, legs[-1][:3]) > .996 or legs and np.dot(d, legs[-1][:3]) < -.996: continue
                        v = np.array(d); need = min(((size[k]-at[k]*np.sign(v[k]))/abs(v[k]) for k in range(3) if abs(v[k]) > .3), default=np.inf); need = float(np.ceil(max(need, 5)))
                        for L in ([need] if need < 1600 else [])+([x for x in s.LADDER+((300., 600.) if size.max() > 400 else ()) if x < need] if level < s.LEGS-1 else []): T.append((b, (*legs, (*d, L)), t)); tag.append((q, legs, d, L, L == need))
            nxt = collections.defaultdict(list)
            for (q, legs, d, L, goal), r in zip(tag, s.ask(T)):
                if q in done and not goal: continue
                J = {h[1] for h in r[1] if s.here[h[1]]}
                if J: who[q] |= J; continue
                if goal:
                    way = (*legs, (*d, L)); done[q] = way if q not in done or sum(l[3] for l in way) < sum(l[3] for l in done[q]) else done[q]
                else: nxt[q].append((legs, d, L))
            front = {}
            for q, F in nxt.items():
                if q in done: continue
                far = {}; [far.setdefault((legs, d), []).append(L) for legs, d, L in F]          # in each direction the longest free stretch and the shortest
                F = [(*legs, (*d, L)) for (legs, d), Ls in far.items() for L in {max(Ls), min(Ls)}]; F.sort(key=lambda w: -w[-1][3]); front[q] = F[:s.BEAM]
            if not front: break
        return done, who
    def named(s, u, c):
        """the pieces of one line of the table that still stand; c = position, 0 = whole engine"""
        if 'idx' in u: return u['idx'][s.here[u['idx']]]
        i = s.order(c).pick(u['pick'], u.get('leave')) if c else s.pick(u['pick'], u.get('leave')); a = u.get('also')
        if a is None: return i
        a = a[s.here[a]]; a = a[np.abs(s.E.c[a][:, 1:2]-np.array(CYL)[None]).argmin(1) == c-1] if c else a; return np.union1d(i, a)
    def step(s, u, cyls=None):
        """one line of the tables; cyls = positions it stands for (None: the whole engine)"""
        s.people = u.get('people', 1); E = s.E; t = time.time(); a, n = s.asked, s.new; rec = {k: v for k, v in u.items() if k not in ('pick', 'ways', 'one', 'leave', 'join', 'park', 'unit', 'guide', 'then', 'tool_on', 'idx', 'loads', 'after', 'also', 'line', 'behind')}; s.behind = u.get('behind', ()); rec['moves'] = []; stuck = 0; note = collections.Counter(); B = []; k = 0
        if cyls and len(cyls) == 1: rec['id'] += f'_{cyls[0]}'; rec['unit'] = cyls[0]; rec['makers_number'] = NO(cyls[0]-1)
        if u.get('crank') is not None and cyls: s.turn(cyls[0], u['crank']); rec['crank_of'] = cyls[0]
        wait = np.array([j for b, _, _ in s.left.values() for j in b], int)
        for c in cyls or [0]:
            i = s.named(u, c); i = i[~np.isin(i, wait)]; wait = np.r_[wait, i]; k += len(i)
            if u.get('one'): b = [i] if len(i) else []
            else:
                b = s.whole(i)
                for rx, lead in u.get('join', ()): b = [np.array(q) for q in s.order(c or 1).join([list(q) for q in b], rx, lead)]
            B += b
        s.lead_of = {int(j): int(b[0]) for b in [*B, *[b for b, _, _ in s.left.values()]] for j in b}
        if u.get('ways') and B:
            known = json.load(open(HERE+'/ways.json')) if u.get('guide') and os.path.exists(HERE+'/ways.json') else {}; G = guide.given(u['guide'], known, E, B[0], CYL[(cyls or [1])[0]-1], s.order((cyls or [1])[0]).legs(u['ways'][0], B[0])) if u.get('guide') else None          # a way with turns laid down beforehand; prove.py judges it
            if G: B = [B[0]]
            T = [(b, G[0] if G else s.order(1).legs(W, b), s.t-.5) for b in B for W in (u['ways'][:1] if G else u['ways'])]; R = s.ask(T); w = 1 if G else len(u['ways'])
            for v, b in enumerate(B):
                who = lambda q: {h[1] for h in R[v*w+q][1] if s.here[h[1]]}
                g = min(range(w), key=lambda q: len(who(q))); J = who(g); m = dict(pieces=E.pack(b), out=[list(map(float, l)) for l in R[v*w+g][0]], **({'guide': G[1]} if G else {}))
                if J: m['blocked'] = sorted({E.id(j) for j in J})[:8]; stuck += 1; note.update((s.kn[E.k[b[0]]], E.name[E.k[j]]) for j in J)
                rec['moves'].append(m)
                if u.get('park'):
                    m['stays'] = True; T4 = np.array([guide.after(T, m['out'], m.get('guide', ())) for T in E.T[b]]); s.park[tuple(int(q) for q in b)] = T4; E.T[b] = T4; E.boxes(b); s.rebin(); s.t += 1; continue
                s.leave(b)
                if len(b) > 1: s.bench.append((rec['id'], u.get('bench'), b))
            rec.setdefault('mass', round(s.mass(B[0])))
        else:
            stuck = s.peel(B, rec)
            for m in rec['moves']:
                if 'blocked' in m: note.update((next(iter(m['pieces'])), j.split('#')[0]) for j in m['blocked'])
        rec['pieces'] = int(k)
        if u.get('tool_on') and cyls: rec['tool_on'] = E.pack(s.order(cyls[0]).pick(u['tool_on']))          # the tool must find room on these although nothing moves
        if (u.get('pick') or 'idx' in u) and not k and not s.left: print(f"{rec['id']:22s} names no piece of today's solids: left out", flush=True); return rec
        s.steps.append(rec); print(f"{rec['id']:22s} {k:6d} pieces {len(rec['moves']):6d} moves {stuck:5d} locked {len(s.left):5d} wait {rec.get('late', 0):5d} late | {s.asked-a} asked {s.new-n} new {time.time()-t:.0f} s, {int(s.here.sum())} stand", flush=True)
        for (p, q), v in note.most_common(8): print('       ', v, p, '<-', q, flush=True)
        if s.new-s.saved > 100000: s.memo.save(); s.saved = s.new
        return rec
    def order(s, c):
        if c not in s.orders: o = Order.__new__(Order); o.E = s.E; o.c = c; o.y = CYL[c-1]; o.home = s.E.cyl == c; o.sub = s.sb[s.E.k]; o.kn = s.kn[s.E.k]; o.say = False; s.orders[c] = o
        o = s.orders[c]; o.here = s.here; return o
    def pick(s, P, leave=None):
        w = np.zeros(s.E.n, bool); L = s.E.c
        for sub, rx, place in P:
            r = re.compile(rx); ok = np.array([a == sub and bool(r.search(q)) for a, q in zip(s.sb, s.kn)])[s.E.k] & s.here
            if place is not None: ok &= place(L)
            w |= ok
        if leave: r = re.compile(leave); w &= ~np.array([bool(r.search(q)) for q in s.kn])[s.E.k]
        return np.flatnonzero(np.isin(s.group, np.unique(s.group[w])) & s.here)          # a weldment goes whole
import pull          # the names and ways of the parts of turbochargers and coolers, kept by their owner
# ==================================================================== after the fourteen units: the rest of the engine
S = lambda sub, rx='.', p=None: (sub, rx, p); OURS = 'ours'; PLACES = 'turbochargers, coolers and exhaust receiver are moving to the places of the maker\'s outline: this step is judged on the old ones'; AFT = 'thrust block, flywheel, turning gear and guards at the driving end are being rebuilt (main bearing 1 at Y 24500): what this step says of them is not settled'; YARD = 'crane of the works or the yard: the engine-room crane (11.5 t, hook at 12880) is not meant for it'; ERECT = 'RT-flex96C-B Marine Installation Manual, section 20.4, erection read backwards'
WHOLE = [          # a word is a line of lines.py: it becomes one step for each place or lift; a dict is a step written out here
 *"""engine_cables air_hoses conduits sensors alarm_sensors boxes trays box_posts loose_gear lamps uptakes bypass""".split(),
 *"""soot_cock tubes_top mist_tubes air_water_lines cylinder_oil fuel_pipes_engine leak_mains turbo_pipes ht_out ht_in lt_water condensate crosshead_oil guide_oil_pipes servo_oil lube_oil pipe_posts""".split(),
 *[dict(id=f'charger_{w}_{q}', hoist='charger', do=d, pick=[S('turbo', r'^(?:'+rx.replace('turbo\\.', '')+')', IN(y0=TC_Y[4-q]+a, y1=TC_Y[4-q]+b, z0=7000))], tool='socket', lift='chain hoist 6.3 t on the beam over this turbocharger', why=y, who='parts and their order: owner of the turbochargers, dense/pull.py; the beam: hall. Both ours, no maker\'s instruction for this turbocharger was opened', people=3) for q in (1, 2, 3, 4) for w, rx, a, b, d, y in (
  ('silencer', pull.WSH+'|'+pull.SIL, -2600, 1000, 'Take the washing pipes off, unbolt the silencer, draw it 637 mm towards the free end, run it out athwart and lower it beside the platform.', 'It hangs before the compressor.'),
  ('casing', pull.VOL, -1700, 1000, 'Unbolt the compressor casing with its insert, draw it off the wheel towards the free end and lower it the same way.', 'The wheel stands free then.'),
  ('cartridge', pull.CAR, -1500, 700, 'Unhook oil and cables, draw bearing casing and rotor as one cartridge towards the free end until it hangs under the beam, run it out and lower it.', 'Rotor and bearing casing leave as one piece.'))],
 *"""washing_vessels gas_casings gas_inlets""".split(),
 dict(id='cooler_boxes', do='Drain the coolers, take the water boxes with their nozzles off both ends, and lift the rail at 4230 before each bay out of its sockets.', pick=[S('air', r'^(?:'+pull.WBX.replace('air\\.', '')+'|floating_sheet_seal)'), S('gallery', r'^(lift_out_|rail_spigot|knee_spigot|(top|knee)_rail_2680$)', IN(x0=2600, z0=4100, z1=5500))], tool='socket', lift='chain hoists on the four beams athwart', why='The insert comes out lengthwise into the bay and over the side where the rail stood.', who='ours; places: dense/pull.py', people=4),
 *[dict(id=f'cooler_insert_{4-j}', hoist='runway', hook=350, one=True, do=f"Draw the insert of cooler {4-j} lengthwise towards the {'driving' if pull.BAY[j] > 0 else 'free'} end into the bay between two coolers, take it over on four trolleys, two on each beam, and run it out over the side.", pick=[S('air', r'^(?:'+pull.BUN.replace('air\\.', '')+')', IN(y0=TC_Y[j]-1500, y1=TC_Y[j]+1500))], ways=[[(0, 1 if pull.BAY[j] > 0 else -1, 0, abs(pull.BAY[j])), (*EXH, pull.RUN_X-(TC_X+400))]], tool='hand', lift='four trolleys on the two beams athwart of this bay', why='4550 kg with its water boxes is printed for the insert SAC247F (MIM part 1, p. 2-3, read by the owner of the coolers), about 3430 kg without them: the travelling crane does not reach it. How it is lowered from the end of the beams is not settled.', who='the beams: MIM p. 18-27 (P2), read by the surveyor; how they hang and the way: ours, dense/pull.py', people=4) for j in range(4)],
 dict(id='staging', kind='job', do='Put up staging on the exhaust side of the engine, on its own feet on the floor plates, up to the deck of the block, clear of the ways of the loads; have it checked and tagged.', pick=[], tool='', why='The upper platform on this side leaves now, because blowers, coolers and scavenge receiver lie under it; cover studs, tie-rod nuts and blocks are still worked on at that height. On the fuel side the platform itself stays.', who='ours; the staging is not drawn, so its room is not tested', people=6),
 *"""rails_exhaust gratings_exhaust stairs_exhaust runners_exhaust beams_exhaust posts_exhaust brackets_exhaust""".split(),
 *"""rails_lid gratings_lid stairs_lid runners_lid beams_lid posts_lid""".split(),          # the lid over the rails; crews go on standing on the deck at 7000 in front of them
 *"""rail_cables rail_doors rail_tubes control_boxes injection_units valve_units rail_returns rail_risers rails rail_stands supply_pipes supply_pumps supply_gears supply_casings""".split(),
 *"""pilot_air start_risers start_valve start_main start_hangers cover_studs""".split(),
 *"""gauge_lines heat_shields lagging_sheets lagging_mats lagging_rings soot_drains gas_bends receiver_bellows receiver_sections receiver_feet""".split(),
 *"""receiver_doors instruments receiver_walkway blower_motors blowers charger_seats water_separators cooler_frames cooler_walls receiver_ends partitions scavenge_sections scavenge_feet""".split(),
 *"""oil_tubes_block lubricators block_covers block_supports liner_rings""".split(),
 dict(id='tie_caps_all', do='Take the caps off both ends of the tie rods.', pick=[S('frame', r'^tie_rod_cap$')], tool='hand', why='The jacks go on the bare thread.', who=X92+'6.8.1', people=2),
 dict(id='tie_nuts_all', do='Stretch the tie rods in pairs with the jacks 94180 and turn the upper nuts off, from both ends of the engine to the middle (put together: tightened from the middle outwards).', ends_first=True, pick=[S('frame', r'^tie_rod_(nut|washer)$', IN(z0=5000))], tool='jack 94180', why='They clamp block, columns and bedplate.', who=X92+'6.8.2, start with the tie rods in the middle; tool: '+MIM+'J-12', people=4),
 dict(id='tie_rods', do='Turn each tie rod out of its lower nut, the nut held from below with a key, and draw it out upwards with its centring rings.', ends_first=True, pick=[S('frame', r'^tie_rod(_centring_ring|)$')], tool='hand', lift=YARD, why='The block can be lifted once they are gone.', who=X92+'6.8.2; order ours', people=4),
 dict(id='tie_nuts_low', do='Let the lower nuts and washers of the tie rods down from under the girders.', pick=[S('frame', r'^tie_rod_(nut|washer)$')], tool='hand', lift='chain hoist 0.5 t', why='The rods are out of them; the washer lies on the nut.', who=OURS, people=2),
 *"""oil_store_fuel rails_fuel gratings_fuel stairs_fuel runners_fuel beams_fuel posts_fuel brackets_fuel""".split(),          # the fuel side stays until the tie rods are out: from it the crew reaches rails, starting air, cover studs and jacks; the block it hangs on goes next
 *"""rails_middle gratings_middle stairs_middle runners_middle beams_middle posts_middle brackets_middle stairs_low posts_low brackets_low bracing""".split(),
 *"""block_ends blocks""".split(),
]
CAP = [('running', r'^(bottom_end_(cap|shell_lower|white_metal_lower)$|bottom_end_shim|cap_drain_plug|cap_number_plate_)', None), ('running', r'^(lifting_hole_plug_m48|plate_rivet)$', 'cap side')]
RODS = [          # by name, never by a box: every crank stands at its own angle
 dict(id='oil_boxes', do='Take the oil arm and return cup off the crosshead, the slotted standpipe with its box off the wall, and the sensors with their cables.', crank=0, pick=[('running', r'^(crosshead_oil_|oil_arm_|piston_oil_return_cup|return_|slotted_standpipe|standpipe_|strut_|sensor_(?!bracket_stud$|foot_weld$)|wear_sensor|flow_sensor|temperature_sensor|seal_drain_hose|hose_ferrule|drain_pipe_hanger|hanger_|clamp_|shoe_oil_tray|tray_|wall_foot_bolt|u_bolt_nut|feed_(?!flange_stud$|foot_weld$)|flange_76|gasket_76|hex_m\d+_\d+$|nut_m\d+$)', None)], tool='socket', why='They join the crosshead to the wall.', who=OURS, people=2),
 dict(id='toggles', do='Take the two toggle pipes with their wall bearing off the crosshead and off the wall.', crank=0, pick=[('running', r'^(toggle_|yoke_|swivel_|wall_bearing_)', None)], tool='socket', why='The rod cannot rise while they hold it.', who=OURS, people=2),
 dict(id='bottom_locks', do='Take locks and caps off the lower nuts of the bottom end bearing.', crank=0, pick=[('running', r'^(bottom_end_nut_lock|nut_lock_|stud_thread_cap|stud_cap_set_screw)', 'lower nuts')], tool='socket', why='At top dead centre the cap hangs free under the rod.', who=X92+'8.5.7 step 1', people=1),
 dict(id='bottom_nuts', do='Hang the cap in three hoists, stretch the studs with the jacks, take off the lower nuts.', crank=0, pick=[('running', r'^bottom_end_(hydraulic_nut|seat_washer)$', 'lower nuts')], tool='jack 94314', why='The cap must hang before the last nut goes.', who=X92+'8.5.7 steps 2 to 7; tool: '+MIM+'J-18', people=2),
 dict(id='cap_down', do='Lower the cap of the bottom end bearing with its shell until it hangs round the axis of the shaft; it stays there.', crank=0, one=True, park=True, pick=CAP, ways=[[(*DOWN, 1250)]], lift='three hoists on the columns', why='The rod can leave upwards, and the crank pin passes round the cap.', who=X92+'8.5.7 step 8; how far: ours', people=3),
 dict(id='rod_up', do='Lift the connecting rod with crosshead, guide shoes and top end bearing straight up out of the columns.', crank=0, one=True, bench='connecting rod', pick=[('running', r'^(connecting_rod$|rod_number|\w+_side_mark_plate|bottom_end_(shell_upper|white_metal_upper|dowel|stud|hydraulic_nut|seat_washer|nut_lock)$|stud_thread_cap|stud_cap_set_screw|nut_lock_|crosshead_(?!oil_)|lock_plate_|cap_lifting_plug|pin_bore_plug|guide_|shoe_(?!oil_)|side_strip|wiper_|target_screw|wear_target)', None), ('running', r'^(lifting_hole_plug_m48|plate_rivet)$', 'rod side'), ('piston', r'^(compression_shim|foot_(stud|dowel)$)', None)], ways=[[(*UP, 9000)]], lift=YARD, why='The block no longer stands above it.', who=ERECT, people=4),
 dict(id='cap_up', do='Turn the crank to the exhaust side and lift the cap straight up beside the crank pin.', crank=EXH_CRANK, one=True, bench='bottom end cap', pick=CAP, ways=[[(*UP, 11000)]], lift=YARD, why='The pin no longer stands over it.', who=OURS, people=3),
]
REST = [
 *"""probes guide_oil cap_shackles""".split(),
 dict(id='hood_screws', do='Take the nuts and eyebolts off the hood over the thrust bearing.', pick=[S('bedplate', r'^hood_(joint_nut|nut|eyebolt|joint_bolt|bolt|dowel)')], tool='socket', why='The two halves are bolted to the bedplate and to each other. Its oil pipes, `bearing_1_oil_pipe` and `thrust_oil_pipe_a` and `_b`, came off with the pipes.', who=OURS, people=2),
 dict(id='thrust_hood', do='Lift each half of the hood 500 mm, draw it out to its own side and set it down.', pick=[S('bedplate', r'^(thrust_hood_|hood_)')], join=[(r'^hood_boss', 'thrust_hood')], ways=[[(*UP, 500), (*EXH, 980), (*UP, 1300), (*EXH, 2600)], [(*UP, 500), (*FUEL, 980), (*UP, 1300), (*FUEL, 2600)]], tool='hand', lift='crane of the engine room, two slings', why='Thrust pads and main bearing 1 lie under it.', who='ours; the way: owner of the bedplate, dense/ways_bed.py', people=3),
 *"""pickups shaft_guards gear_sprays name_boards guide_rails walls tubes_of_rods columns""".split(),
 dict(id='shaft_wedge', kind='job', do='Drive hardwood wedges between crank webs and girders at the first and the last crank, against both directions, and hang a sign on the lever of the turning gear.', pick=[], tool='hand', why='From here on nothing else holds the shaft: turning gear, flywheel, gears and counterweights leave one after the other.', who=OURS, people=2),
 *"""turning_gear detuner casing_free_end casing_lower damper flywheel""".split(),
 *"""main_nuts main_caps thrust_pads main_studs gears counterweights shaft_halves""".split(),
 *"""lower_shells crankcase_floors thrust_block holding_down""".split(),
 dict(id='bedplate_jacks', kind='job', do='Set hydraulic jacks under both sides of the bedplate beside every second girder and take its weight.', pick=[], tool='jacks', why='The chocks carry it until now; nobody works under a bedplate that rests on nothing.', who='ours; the jacks are not drawn, so their room is not tested', people=6),
 *"""chocks oil_pans bed_ends bedplate_sections tank_top""".split(),
]
PER = ('foot_caps', 'piston_out')                        # from the first to the second the crank of the cylinder decides: these are done cylinder by cylinder
OVERHAUL_ONLY = {u['id'] for u in UNIT if u.get('kind') == 'look' or u['id'] in ('tie_drip_up', 'tie_drip_low', 'tie_clear', 'tie_caps', 'platforms', 'gear_lock_bottom', 'door_fuel_low', 'underside_doors') or u['id'].startswith(('main_', 'toggle_', 'top_end_', 'bottom_end_', 'crosshead_', 'rod_', 'shoe', 'pin_', 'crankcase_', 'shaft_stays', 'pedestal_', 'stair_'))}          # the erection does these for the whole engine, in its own tables
BENCH = dict(piston_out='piston', cover_off='cover', expansion_piece='expansion piece', liner_out='liner')          # stripped by the lists of bench.py, kept by their owner; what else comes off as one is stripped by the search below
def stripper():
    if not os.path.exists(HERE+'/bench.py'): return None
    import bench as B; return B if hasattr(B, 'strip') else None
def bench(P):
    """each unit taken off as one is stripped to single bodies on its bench, alone; it stands there as it stood in the engine"""
    E = P.E; here = P.here.copy(); gone = P.gone.copy(); kinds = collections.OrderedDict()
    for i, n, b in P.bench: kinds.setdefault((re.sub(r'_\d+$', '', i), n), []).append(b)
    for (i, n), L in kinds.items():
        L = [b for b in L if len(P.whole(b)) > 1]
        if not L: continue
        idx = np.concatenate(L); own = stripper() if i in BENCH and not P.straight and not P.rule else None; P.here[:] = False; P.here[idx] = True; P.gone[:] = -1; P.gone[idx] = np.inf; P.left.clear(); P.rev.clear(); W = P.whole(idx); P.lead_of = {int(j): int(b[0]) for b in W for j in b}; t = time.time()
        if own:
            for b in L:
                c = int(np.bincount(E.cyl[b]).argmax()); P.here[:] = False; P.here[b] = True; R = own.strip(P, BENCH[i], b, c)
                for r in R: r['id'] += f'_{c}'; r['unit'] = c
                P.steps += R; print(f"bench_{BENCH[i]} at {c}: {len(b)} pieces, {len(R)} steps, {sum(len(r['moves']) for r in R)} moves, {sum('blocked' in m for r in R for m in r['moves'])} blocked", flush=True)
            continue
        rec = dict(id='bench_'+i, do=f"On the bench: strip {n or i.replace('_', ' ')} to single parts.", why='It came off as one.', who=OURS, people=2, tool='socket', bench=n or i, moves=[], pieces=len(idx)); st = P.peel(W, rec, False); P.steps.append(rec); print(f"{rec['id']:22s} {len(idx):6d} pieces {len(rec['moves']):6d} moves {st} locked {time.time()-t:.0f} s", flush=True)
    P.here[:] = here; P.gone[:] = gone
def made(P):
    """what is one body because it was made one: pieces joined by beads on the welding bench, shrunk together, or painted, stamped and engraved on. One line for each make-up, before the first step of the erection"""
    E = P.E; d = collections.OrderedDict()
    for b in P.B:
        if len(b) == 1: continue
        k = tuple(sorted(collections.Counter(int(E.fp[q]) for q in E.k[b]).items())); d.setdefault(k, []).append(b)
    out = []
    for L in d.values():
        b = L[0]; nm = P.kn[E.k[b]]; beads = sum(bool(BEAD.search(q)) for q in nm); coats = sum(bool(COAT.search(q)) and not BEAD.search(q) for q in nm); shr = P.sb[E.k[b[0]]] == 'shaft' and any(SHRUNK.search(q) for q in nm); parts = len(b)-beads-coats; lead = str(nm[0]).replace('_', ' ')
        how = 'shrink' if shr else 'weld' if parts > 1 else 'finish'; do = {'shrink': f'Heat the webs and shrink the {parts} forged parts of the {lead} together.', 'weld': f'On the welding bench: tack {parts} plates and bars to the {lead} and close them'+(f' with {beads} beads.' if beads else '; no bead is drawn on them.'), 'finish': f'Paint, stamp or build up {len(b)-1} layers or marks on the {lead}.'}[how]
        if 'grating_clip_bolt' in nm: do = 'Put the clip over the hook bolt, then weld the hook on: from then on the two stay together.'
        out.append(dict(how=how, do=do, times=len(L), each=len(b), mass=round(P.mass(b), 1), who=OURS, pieces=E.pack(np.concatenate(L))))
    for st in P.steps:          # what comes off as one and stays one: put together on a bench before the erection, and the step says why
        one = collections.OrderedDict()
        for m in st['moves']:
            b = E.unpack(m['pieces'])[0]; w = [t for rx, t in (st.get('stay_joined') or {}).items() for q in b if re.search(rx, P.kn[E.k[q]])]
            if len(b) > 1 and not m.get('stays') and w and all(any(re.search(rx, P.kn[E.k[q]]) for rx in st['stay_joined']) for q in b): one.setdefault(tuple(dict.fromkeys(w)), []).append(np.array(b))
        for w, L in one.items(): out.append(dict(how='bench', do=' '.join(w), times=len(L), each=len(L[0]), mass=round(P.mass(L[0]), 1), who=OURS, pieces=E.pack(np.concatenate(L)), step=st['id']))
    print(f"{len(out)} make-ups, {sum(q['times'] for q in out)} bodies, {sum(q['times']*q['each'] for q in out)} pieces are made one before the first step", flush=True); return out
def table():
    """every step in its place: (line, positions)"""
    C = list(range(1, N+1)); names = [u['id'] for u in UNIT]; x, y = map(names.index, PER)
    for n, u in enumerate(UNIT):
        if u['id'] in OVERHAUL_ONLY: continue
        if u['id'] == 'safe_air': yield dict(id='crankcase_doors', line='crankcase_doors'), None
        if n == x:
            yield dict(id='block_doors', line='block_doors'), None
            for c in C:
                for v in UNIT[x:y+1]:
                    if v['id'] not in OVERHAUL_ONLY: yield ({**v, 'crank': 180} if v['id'] == 'foot_caps' else v), [c]
        if not x <= n <= y: yield ({k: v for k, v in u.items() if k != 'crank'} if u['id'] == 'safe_gear' else u), C
    for u in WHOLE: yield (dict(id=u, line=u) if isinstance(u, str) else u), None
    for c in C:
        for u in RODS: yield u, [c]
    for u in REST: yield (dict(id=u, line=u) if isinstance(u, str) else u), None
def filled(P):
    """the table with every line of lines.py filled in on today's solids: first the written steps take what they name, then the lines divide the rest. A piece without a step, a line or a rule that names nothing stops the program"""
    E = P.E; T = list(table()); here = P.here.copy(); empty = []; seen = collections.Counter(); by = np.full(E.n, -1)
    for n, (u, c) in enumerate(T):
        if 'line' in u: continue
        for q in c or [0]:
            i = P.named(u, q); seen[u['id']] += len(i)
            if u.get('park'): continue          # it stays and is named again when it leaves
            P.here[i] = False; by[i] = n
    empty = [f"step {q} names no piece" for q, n in seen.items() if not n and next(u for u, _ in T if u['id'] == q)['pick']]
    names = [u['line'] for u, _ in T if 'line' in u]; sub = list(P.sb); S, bad, rest, also = lines.expand(list(P.kn), sub, E.k, E.lo, E.hi, P.kg[E.k], P.here, lines.ordered(*names), False, by); P.here[:] = here; rest_ = set(np.flatnonzero(also >= 0).tolist()); print(f'{len(rest_)} small pieces go with a piece of a written step that they touch', flush=True)
    out = np.flatnonzero((by < 0) & (also < 0)); held = np.concatenate([np.zeros(0, int)]+[s['idx'] for s in S]).astype(int); lost = out[~np.isin(P.sb[E.k[out]], list({l['sub'] for l in lines.LINES})) & ~np.isin(out, held)]; bad += [f'{v}x {a} belongs to no step' for a, v in collections.Counter(E.name[k] for k in E.k[lost]).items()]; faults = empty+bad
    g = P.group; at = {}          # a weldment goes whole, in the step of its heaviest piece
    for n, s in enumerate(S): at.update((int(i), n) for i in s['idx'])
    for i, n in list(at.items()): r = int(g[i]); at.setdefault(('g', r), []).append((float(E.vol[E.k[i]]), n))
    new = [[] for _ in S]; [new[max(at[('g', int(g[i]))])[1]].append(int(i)) for i in out if int(i) in at]
    for s, i in zip(S, new): s['idx'] = np.array(sorted(i), int)
    if faults:
        for q in faults: print('FAULT', q, flush=True)
        if P.straight or P.rule: print(f'A COARSE PASS ONLY: goes on with {len(faults)} faults in the table; what is named above stands to the end and is judged by nothing', flush=True)
        else: raise SystemExit(f'ERROR: {len(faults)} faults in the table, named above. A step that takes "whatever is left" does not exist here. Nothing was done.')
    for n in set(also[also >= 0].tolist()): T[n] = ({**T[n][0], 'also': np.flatnonzero(also == n)}, T[n][1])
    full = []; per = collections.defaultdict(list); [per[s['line']].append(s) for s in S]
    for u, c in T: full += [(s, None) for s in per[u['line']] if len(s['idx'])] if 'line' in u else [(u, c)]
    return full
def main():
    p = argparse.ArgumentParser(); p.add_argument('--folder'); p.add_argument('--jobs', type=int, default=4); p.add_argument('--to'); p.add_argument('--straight', action='store_true', help='a coarse pass that shows the big causes: one straight leg for each small body, the benches by the general search'); p.add_argument('--rule', action='store_true', help='no way is swept: every body gets the first way its shape suggests. Only which pieces are welded or painted together is looked up on the solids. The file says swept: false, proven: false'); p.add_argument('--minutes', type=float, help='search for so many minutes from the start, then go on by rule (without --unit with one straight leg for each body)'); p.add_argument('--table', help='only fill in the table on today\'s solids, write it here and stop: no sweeps'); p.add_argument('--unit', type=int, help='only the overhaul of the cylinder at this position (1 = free end): the table UNIT from first to last'); p.add_argument('--out', default=HERE+'/order.json'); a = p.parse_args(); t = time.time(); switch.cylinder('--unit', a.unit)
    stamp = solids(a.folder); switch.files(a.folder or os.path.join(os.path.dirname(HERE), 'out'), stamp); a.to and a.unit and switch.chosen('--to', a.to, [f"{u['id']}_{a.unit}" for u in UNIT])
    if a.jobs == 1: calm()          # with more, only the workers: they would inherit the few cores
    E = Engine(a.folder, a.jobs); P = Planner(E, a.jobs); P.straight = a.straight or a.minutes is not None and not a.unit; P.bodies(CYL[a.unit-1] if a.unit else None); P.memo.save(); P.rule = a.rule; P.until = t+60*a.minutes if a.minutes is not None else None; print(f'{time.time()-t:.0f} s', flush=True)
    L = [(u, [a.unit]) for u in UNIT] if a.unit else filled(P); ids = [u['id']+(f'_{c[0]}' if c and len(c) == 1 else '') for u, c in L]; to = switch.chosen('--to', a.to, ids)[-1] if a.to else None; switch.show('ORDERS', ids[:ids.index(to)+1] if to else ids)
    free = {u['id'] for u, c in L if not c}; P.soon = np.ones(E.n, bool)
    if a.table: json.dump([dict(id=q, do=u['do'], pieces=len(u['idx']) if 'idx' in u else None, heaviest_load_kg=u.get('heaviest_load_kg'), lift=u.get('lift'), tool=u.get('tool'), people=u.get('people'), why=u.get('why'), who=u.get('who')) for q, (u, _) in zip(ids, L)], open(a.table, 'w'), indent=0); print(f'{len(L)} steps written to {a.table}; nothing was swept'); return
    for n, (u, c) in enumerate(L):
        if to and n > ids.index(to): break
        P.soon[:] = 'ways' not in u and u['id'] in free
        if u['id'] not in free:
            for v, d in L[n+1:]:
                if 'ways' in v or v['id'] in free: break
                for q in d or [0]: P.soon[P.named(v, q)] = True
        P.step(u, c)
    searched = not P.rule; P.rule = P.rule or a.minutes is not None; P.memo.save(); bench(P); n = sum(len(E.unpack(m['pieces'])[0]) for st in P.steps for m in st['moves'] if not st['id'].startswith('bench_') and not m.get('stays')); print(f'{n} of {E.n} pieces have left; {int(P.here.sum())} stand; {len(P.left)} wait; {time.time()-t:.0f} s')
    M = made(P); import together; back = together.build(dict(steps=P.steps, unit=dict(position=a.unit) if a.unit else None)); json.dump(dict(solids=stamp, proven=False, swept=False if a.rule or a.minutes is not None else True, made=M, together=back, **(dict(unit=dict(position=a.unit, makers_number=NO(a.unit-1))) if a.unit else {}), about=('The overhaul of one cylinder unit.' if a.unit else 'The whole engine.')+(' NOT PROVEN. The ways are drawn by rule and not swept against the other pieces: a piece may pass through another one on the page.' if a.rule or a.minutes is not None else '')+' Read down: taking apart. Read up, every move backwards: putting together. out = legs of the way off, [x, y, z, millimetres]; X to the exhaust side, Y from the free end, Z up: the workshop frame of dense/layout.py, a mirror image of the real engine; publish through dense/real.py. A move with "stays" leaves its pieces hanging where the legs end. Steps bench_* are done beside the engine, the unit standing as it stood in it. `together` is the list for putting together: entries with `back` are the moves of that step backwards, the others are work without moves (cleaning, new seals, oil, venting, tests). A move with `guide` turns: poses [dx, dy, dz, degrees] about `axis` through `pivot`, from the place before the move, `crank` = where the crank stands at each pose while the piece rides on it, `then` = straight legs behind. A move with "blocked" does not go: what stands in it is named.', made_by='dense/order/whole.py', frame='workshop', covers='every solid of the fifteen subsystems in dense/out; not the engine room', hook=HOOK, steps=P.steps), open(a.out, 'w'), separators=(',', ':')); P.memo.save()
if __name__ == '__main__': main()
