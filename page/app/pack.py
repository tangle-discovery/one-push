"""npz of dense/out -> plain arrays for pack.mjs. python pack.py OUTDIR [--cyl 1]  (called by pack.sh)
Pieces are put into a pose where every cylinder looks alike (its own piston at the top), so that fourteen cylinders cost little more than one.
The order of taking apart comes from dense/order/order.json: every piece gets its step, its turn inside the step and its way off. A piece without a step stays standing, and the head says how many those are.
Kinds that are seen first from the opening camera come first, so that the picture can give way to the machine as early as possible."""
import sys, os, json, math, time, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(H, '../../dense'); sys.path.insert(0, D); t0 = time.time()
from layout import SUBS, CYL
import motion, explode, real
W = real.W; motion.MO['cyl_true'] = [float(real.point((0, y, 0))[1]) for y in CYL]     # the pack is in the true frame (dense/real.py): solids by real.load, motion as W pose W
out = sys.argv[1]; os.makedirs(out, exist_ok=True); subs = sys.argv[sys.argv.index('--subs')+1].split(',') if '--subs' in sys.argv else SUBS+['hall']; only = [int(x) for x in sys.argv[sys.argv.index('--cyl')+1].split(',')] if '--cyl' in sys.argv else None
G = ['still']; GI = {('still', 0): 0}; GL = [['still', 0, 0.]]; kinds = []; V, F, P = [], [], []; nv = nf = 0
def rest(c): return motion.MO['stored']-motion.MO['deg'][c-1]                 # crank angle at which cylinder c stands at its top dead centre
def quat(R):
    """n x 3 x 3 -> n x 4 (x, y, z, w)"""
    m = R; t = np.stack([1+m[:, 0, 0]-m[:, 1, 1]-m[:, 2, 2], 1-m[:, 0, 0]+m[:, 1, 1]-m[:, 2, 2], 1-m[:, 0, 0]-m[:, 1, 1]+m[:, 2, 2], 1+m[:, 0, 0]+m[:, 1, 1]+m[:, 2, 2]], 1); k = t.argmax(1); q = np.empty((len(m), 4))
    a = [(0, 1, 2), (1, 2, 0), (2, 0, 1)]
    for i, (x, y, z) in enumerate(a):
        s = k == i; w = m[s]; q[s, x] = t[s, x]; q[s, y] = w[:, y, x]+w[:, x, y]; q[s, z] = w[:, z, x]+w[:, x, z]; q[s, 3] = w[:, z, y]-w[:, y, z]
    s = k == 3; w = m[s]; q[s, 0] = w[:, 2, 1]-w[:, 1, 2]; q[s, 1] = w[:, 0, 2]-w[:, 2, 0]; q[s, 2] = w[:, 1, 0]-w[:, 0, 1]; q[s, 3] = t[s, 3]
    q /= np.linalg.norm(q, axis=1)[:, None]; return q*np.where(q[np.arange(len(q)), np.abs(q).argmax(1)] < 0, -1, 1)[:, None]
OUT = os.environ.get('SOLIDS', 'out'); motion.HERE_OUT = OUT; print('from', OUT, flush=True); NUM = []; box = []
for si, s in enumerate(subs):
    p = f'{D}/{OUT}/{s}.npz'
    if not os.path.exists(p): print('MISSING', p); continue
    d = real.load(s, f'{D}/{OUT}'); meta = json.loads(str(d['meta'])); part, T, cyl = d['part'].astype(int), d['T'].astype(float), d['cyl'].astype(int); grp = motion.groups(s); num = np.zeros(len(part), int)
    for i in range(len(meta)): w = np.flatnonzero(part == i); num[w] = np.arange(len(w))          # the piece's own number among its kind: `sub.kind#n` in order.json
    sick = [m['name'] for i, m in enumerate(meta) if not np.isfinite(d[f'v{i}']).all() or not np.isfinite(T[part == i]).all()]
    if sick: sys.exit(f'NOT PACKED: {s} has pieces with a place or shape that is no number: '+', '.join(sick[:12]))
    base = len(kinds); lo, hi = [], []
    for i, m in enumerate(meta):
        v, f = d[f'v{i}'].astype(np.float32), d[f'f{i}'].astype(np.uint32); box.append((v.min(0), v.max(0))); kinds.append(dict(sub=s, name=m['name'], mat=m['material'], v=[nv, len(v)], f=[nf, len(f)])); V.append(v); F.append(f); nv += len(v); nf += len(f)
    bad = 0
    for k in np.lexsort((np.arange(len(part)), cyl, part)):
        c = int(cyl[k]); g = grp[k]
        if only and c not in only and not (c == 0 and any(abs(T[k, 1, 3]-motion.MO['cyl_true'][o-1]) < 900 for o in only)): continue
        cc = c if g not in ('still', 'shaft', 'idler', 'supply', 'turbo') and not g.startswith(('pump', 'plunger', 'servo')) else 0; M = T[k]; w = M[:3, 3].copy(); r = 0.
        if g == 'unknown': g = 'still'; cc = 0
        if g == 'shaft' and c: cc = c
        if cc: r = rest(cc); M = W@motion.pose(g, cc, r)@W@M
        key = (g, cc)
        if key not in GI: GI[key] = len(GL); GL.append([g, cc, r])
        e = explode.offset(s, meta[part[k]]['name'], c, real.turn(T[k])); e = None if e is None else real.direction(e); A = M[:3, :3]; mir = np.linalg.det(A) < 0; sc = abs(np.linalg.det(A))**(1/3)
        if mir or abs(sc-1) > 2e-3 or not np.allclose(A@A.T, np.eye(3), atol=4e-3): bad += 1
        P.append((int(base+part[k]), c, GI[key], M, e if e is not None else np.zeros(3), T[k])); NUM.append(num[k])
    print(s, len(meta), 'kinds', len(part), 'pieces', bad, 'not a pure turn', round(time.time()-t0, 1), 's', flush=True)
# ---- which kinds the opening picture shows: every piece drawn once into a small picture of who is in front, for a phone and for a wide screen
sys.path.insert(0, H); from front import front
HOME = dict(pos=(-3600, 27250, 12600), at=(400, 16250, 8900)); share = np.zeros(len(kinds)); FR = np.zeros(len(P), np.uint8); K = np.array([p[0] for p in P], int); TW = np.array([p[5] for p in P])
for bit, (w, h, fov) in enumerate(((390, 844, 37.), (1440, 900, 37.))):
    ids = front(V, F, K, TW, HOME['pos'], HOME['at'], w//2, h//2, fov); FR[np.unique(ids[ids >= 0])] |= 1 << bit; n = np.bincount(K[ids[ids >= 0]], minlength=len(kinds)); share = np.maximum(share, n/ids.size)
first = np.argsort(-share, kind='stable'); seen = int((share > 0).sum()); rank = np.empty(len(kinds), int); rank[first] = np.arange(len(kinds)); print(seen, 'of', len(kinds), 'kinds are seen in the opening picture', round(time.time()-t0, 1), 's', flush=True)
kinds = [kinds[i] for i in first]; go = np.argsort(rank[K], kind='stable'); P = [P[i] for i in go]; NUM = np.array(NUM)[go]; FR = FR[go]
# ---- does writing read right? a 4 has its foot on the right, seen from in front of the plate
reads = None
for i, p in enumerate(P):
    q = kinds[rank[p[0]]]
    if q['sub'] == 'cover' and q['name'] == 'number_4':
        X = p[5]; v = V[p[0]].astype(float); e = np.ptp(v, axis=0); nrm = X[:3, int(e.argmin())]; w = v@X[:3, :3].T+X[:3, 3]; m = w.mean(0); axis = np.array((0, motion.MO['cyl_true'][p[1]-1], m[2])); nrm = nrm*np.sign(nrm@(m-axis)); r = np.cross((0, 0, 1.), nrm); r /= np.linalg.norm(r); a = w@r; low = w[:, 2] < w[:, 2].min()+.15*np.ptp(w[:, 2]); reads = bool(a[low].mean() > (a.min()+a.max())/2); break
print('writing reads', {None: 'unknown', True: 'right', False: 'MIRRORED: the solids were built before kit.reads()'}[reads], flush=True)
# ---- the order
steps, paths, pix, ST = [], [((0., 0., 0.),)*4], {((0., 0., 0.),)*4: 0}, np.zeros((len(P), 4), int); unit = {}; f = os.environ.get('ORDER') or next(q for q in [D+'/order/unit.json', D+'/order/order.json', '-'] if q == '-' or os.path.exists(q))   # the overhaul of one cylinder, tested move by move; the whole engine's order only when there is no such file
lost = 0
if os.path.exists(f):
    O = json.load(open(f)); unit = dict(position=O.get('unit', {}).get('position', 0), says=O.get('covers', '')); at = {}; far = blocked = passed = bench = mv = 0; parked = {}; here = motion.MO['cyl_true'][unit['position']-1] if unit['position'] else None
    for i, p in enumerate(P): q = kinds[rank[p[0]]]; at[f"{q['sub']}.{q['name']}", int(NUM[i])] = i
    for q in O['steps']:
        if q['id'].startswith('bench_'): bench += 1; continue                          # done beside the engine on what has left it: not shown
        M = q.get('moves', []); m = len(M); k = len(steps)+1; t0_ = .4 if q.get('crank') is not None else 0; w = (1-t0_)*min(1, max(3/max(m, 1), .02)); lo, hi, cnt = np.full(3, 1e9), np.full(3, -1e9), 0
        for j, v in enumerate(M):
            c, L = np.zeros(3), []; okay = v.get('verdict') == 'passed'; blocked += v.get('verdict') == 'blocked' or bool(v.get('blocked')); passed += okay; mv += 1
            if len(v['out']) > 4: raise SystemExit(f"step {q.get('id')}: a way of {len(v['out'])} legs; the page carries four (uPath in shaders.js)")
            for x, y, z, l in v['out'][:4]: c = c+real.direction((x, y, z))*l; L.append(tuple(np.round(c).tolist()))
            if not okay: c, L = np.zeros(3), []
            L = tuple(L+[L[-1]]*(4-len(L))) if L else paths[0]; r = pix.setdefault(L, len(paths))
            if r == len(paths): paths.append(L)
            a = t0_+(1-t0_-w)*j/max(1, m-1)                                             # where the crank has to turn first, the pieces wait for it
            w_ = w if okay else 1/255                                                   # only a way that passed the test is played; any other piece is set aside at once, no way shown
            for nm, s_ in v['pieces'].items():
                for t in str(s_).split(','):
                    a_, b_ = (int(t.split('-')[0]), int(t.split('-')[-1]))
                    for n in range(a_, b_+1):
                        i = at.get((nm, n))
                        if i is None: lost += 1; continue
                        if here is not None and not O.get('test') and abs(P[i][5][1, 3]-here) > 1700: far += 1; continue  # a piece of another cylinder: the order was made for older solids
                        if v.get('stays') or i in parked:                                           # moved twice: hung up near its place first, taken away by a later step
                            old = parked.pop(i, None); now = (k-1+a, k-1+a+w_, c.copy())
                            if old is not None:
                                t0, t1 = old[0], now[1]; ss = lambda u: u*u*(3-2*u); o = old[2]; W4 = (tuple(o.tolist()), tuple(o.tolist()), tuple((o+np.array(L[0])).tolist()), tuple((o+np.array(L[-1])).tolist())); u2 = ss((now[0]-t0)/(t1-t0)); key = (W4, round(ss((old[1]-t0)/(t1-t0)), 4), round(u2, 4)); r2 = pix.setdefault(key, len(paths))
                                if r2 == len(paths): paths.append(dict(p=W4, u=[key[1], key[2], (key[2]+1)/2, 1]))
                                s0 = int(t0); ST[i] = s0+1, round((t0-s0)*255), min(65535, round((t1-s0)*255)), r2; cnt += 1; continue
                            parked[i] = now
                        ST[i] = k, round(a*255), max(round(a*255)+1, round((a+w_)*255)), r; b0, b1 = box[P[i][0]]; X = P[i][5]; g = X[:3, :3]@((b0+b1)/2)+X[:3, 3]; e = np.abs(X[:3, :3])@((b1-b0)/2); lo = np.minimum(lo, g-e); hi = np.maximum(hi, g+e); cnt += 1
        if M and not cnt: print('step left out, none of its pieces is on the machine:', q['id']); continue
        steps.append({**{a: q[a] for a in ('id', 'do', 'why', 'who', 'tool', 'people', 'lift', 'crank', 'crank_of', 'unit', 'mass', 'covers') if q.get(a) not in (None, '')}, 'n': cnt, **({'bad': sum(v.get('verdict') != 'passed' for v in M), 'mv': m} if any(v.get('verdict') != 'passed' for v in M) else {}), **({'box': [*np.round(lo).astype(int).tolist(), *np.round(hi).astype(int).tolist()]} if cnt else {})})
    print('order:', len(steps), 'steps,', int((ST[:, 0] > 0).sum()), 'of', len(P), 'pieces have a step,', lost, 'names in it have no piece here,', far, 'pieces of it stand at another cylinder,', blocked, 'of', mv, 'moves are blocked,', bench, 'steps on the bench left out,', len(paths), 'different ways', flush=True)
else: print('no order.json: nothing can be taken apart on this page', flush=True)
P = [(rank[p[0]], *p[1:]) for p in P]
K = np.array([p[0] for p in P], np.uint16); C = np.array([p[1] for p in P], np.uint8); GR = np.array([p[2] for p in P], np.uint16); M = np.array([p[3] for p in P]); E = np.array([p[4] for p in P]); A = M[:, :3, :3].copy(); det = np.linalg.det(A); mir = det < 0
A[mir, :, 0] *= -1                                                              # a mirrored piece: turned, with its own X reversed (flag)
np.concatenate(V).tofile(out+'/v.f32'); np.concatenate(F).tofile(out+'/f.u32'); K.tofile(out+'/kind.u16'); C.tofile(out+'/cyl.u8'); GR.tofile(out+'/grp.u16'); mir.astype(np.uint8).tofile(out+'/mir.u8')
quat(A).astype(np.float32).tofile(out+'/q.f32'); M[:, :3, 3].astype(np.float32).tofile(out+'/t.f32'); E.astype(np.float32).tofile(out+'/e.f32'); ST.astype(np.uint16).tofile(out+'/st.u16'); FR.tofile(out+'/fr.u8')
json.dump(dict(kinds=kinds, groups=GL, motion=motion.MO, n=len(P), steps=steps, unit=unit, paths=paths, order=dict(lost=lost, far=far, blocked=blocked, passed=passed, moves=mv, bench=bench, test=O.get('test')) if steps else None, first=seen, reads=reads, unstepped=dict(zip(*[q.tolist() for q in np.unique([kinds[p[0]]['sub'] for p, t in zip(P, ST) if not t[0]] or [''], return_counts=True)]))), open(out+'/meta.json', 'w')); print(len(kinds), 'kinds', len(P), 'pieces', nv, 'corners', nf, 'triangles', len(GL), 'groups', int(mir.sum()), 'mirrored', round(time.time()-t0, 1), 's')
