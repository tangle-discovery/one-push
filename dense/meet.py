"""Does anything share space, does anything float? THE WHOLE ENGINE, every pair, nothing sampled.
  . ~/shop/env.sh; python dense/meet.py [NAMES ...] [--hall] [--jobs 4] [--folder dir]
--hall takes the engine room (dense/hall.py) in as well; its walls, floor plates and roof then count as firm ground. NAMES: only pairs that touch these subsystems. Writes <folder>/meet/summary.json and one list per subsystem, <folder>/meet/NAME.md, worst first.

OVERLAP. For every two pieces whose boxes come within 1 mm the common volume V and its surface A are measured on the solids (manifold3d). depth = 2V/A, the mean thickness of the shared body: a thread in its
tapped hole gives a few tenths of a millimetre, a bolt standing in metal without a hole a quarter to a half of its diameter. A pair is a FAULT when depth > 0.3 mm and V > 50 mm3 (0.3 mm is what many-sided circles
do to a true fit), unless dense/contacts.json names the pair, with the reason (thread, press, shrink, weld, squeeze) and the greatest depth allowed. There is no other excuse in this program.
FLOATING. Two pieces are in contact when they overlap or come within 1 mm. Every piece must be connected through contacts to the bedplate's chocks or to the floor plates under stair and platform feet (GROUND); on the plates of the engine room, which are drawn in hall, the metal under the foot is looked for. What is not, floats.
Each result is kept under the two meshes' own fingerprints and their relative position, so a second run measures only what changed. The memory is a file outside the repository; without it the result is the same."""
import os, sys, json, time, fnmatch, hashlib, argparse, collections, multiprocessing as mp
os.environ['OMP_NUM_THREADS'] = '1'; os.environ['TBB_NUM_THREADS'] = '1'
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, manifold3d as m3
from layout import SUBS, Z_FLOOR, FLOOR_PLATES
HERE = os.path.dirname(os.path.abspath(__file__)); GAP = 1.0; DEPTH = .3; VOL = 50.; MEMO = os.environ.get('MEET_MEMO', os.path.expanduser('~/scratch/meet/memo.npz'))
K = []; I = None
def load(folder):
    """kinds [(sub, name, material, v, f, fingerprint)], pieces (kind, T, cyl, lo, hi)"""
    global K, I; K = []; k_, T_, c_ = [], [], []
    for s in SUBS:
        d = np.load(f'{folder}/{s}.npz'); b = len(K)
        for i, q in enumerate(json.loads(str(d['meta']))): v, f = d[f'v{i}'], d[f'f{i}']; K.append((s, q['name'], q['material'], v, f, int.from_bytes(hashlib.blake2b(np.ascontiguousarray(v).tobytes()+np.ascontiguousarray(f).tobytes(), digest_size=7).digest(), 'big')))
        k_.append(d['part']+b); T_.append(d['T'].astype(float)); c_.append(d['cyl'])
    k, T, c = np.concatenate(k_), np.concatenate(T_), np.concatenate(c_); lo = np.empty((len(k), 3)); hi = lo.copy(); B = np.array([[q[3].min(0), q[3].max(0)] for q in K], float)
    m, h = (B[:, 0]+B[:, 1])/2, (B[:, 1]-B[:, 0])/2; C = np.einsum('nij,nj->ni', T[:, :3, :3], m[k])+T[:, :3, 3]; H = np.einsum('nij,nj->ni', np.abs(T[:, :3, :3]), h[k]); I = dict(k=k, T=T, c=c, lo=C-H, hi=C+H, m=m, h=h); return I
def pairs(want):
    """every two boxes within GAP, by a grid of cells; then the same question asked in each part's own frame, which throws out most slanted ones"""
    lo, hi, k, T = I['lo']-GAP/2, I['hi']+GAP/2, I['k'], I['T']; n = len(k); o = np.argsort(lo[:, 1]); y0, y1 = lo[o, 1], hi[o, 1]; out = []
    end = np.searchsorted(y0, y1, 'right'); w = np.array([K[q][0] in want for q in k]) if want else None
    for a in range(n):
        i = o[a]; J = o[a+1:end[a]]
        if not len(J): continue
        q = (lo[J, 0] <= hi[i, 0]) & (hi[J, 0] >= lo[i, 0]) & (lo[J, 2] <= hi[i, 2]) & (hi[J, 2] >= lo[i, 2])
        if want and not w[i]: q &= w[J]
        J = J[q]
        if len(J): out.append(np.c_[np.full(len(J), i), J])
    P = np.concatenate(out); P = np.sort(P, axis=1)
    for a, b in ((0, 1), (1, 0)):
        A, Bq = P[:, a], P[:, b]; R = T[A][:, :3, :3]; t = np.einsum('nji,nj->ni', R, T[Bq][:, :3, 3]-T[A][:, :3, 3]); S = np.einsum('nji,njk->nik', R, T[Bq][:, :3, :3])
        c = np.einsum('nij,nj->ni', S, I['m'][k[Bq]])+t; h = np.einsum('nij,nj->ni', np.abs(S), I['h'][k[Bq]]); P = P[(np.abs(c-I['m'][k[A]]) <= h+I['h'][k[A]]+GAP).all(1)]
    return P
_M = {}
def solid(k):
    if k not in _M:
        if len(_M) > 700: _M.clear()
        v, f = K[k][3], K[k][4]; s = None
        try:
            s = m3.Manifold(m3.Mesh(np.ascontiguousarray(v, np.float32), np.ascontiguousarray(f, np.uint32)))
            if s.status() != m3.Error.NoError: s = None
            elif s.volume() < 0: s = m3.Manifold(m3.Mesh(np.ascontiguousarray(v, np.float32), np.ascontiguousarray(f[:, ::-1], np.uint32)))
        except Exception: s = None
        _M[k] = s
    return _M[k]
def measure(ts):
    out = []
    for n, ka, kb, R in ts:
        a, b = solid(ka), solid(kb)
        if a is None or b is None: out.append((n, -1., 0., 0., 0, 0, 0)); continue
        b = b.transform(R); x = a ^ b; V = x.volume() if not x.is_empty() else 0.
        if V > .5: A = x.surface_area(); q = x.bounding_box(); out.append((n, V, 2*V/max(A, 1e-9), 0., (q[0]+q[3])/2, (q[1]+q[4])/2, (q[2]+q[5])/2))
        else: out.append((n, 0., 0., a.min_gap(b, GAP*1.5), 0, 0, 0))
    return out
def run(want=(), jobs=4, folder=None, say=print):
    t0 = time.time(); folder = folder or HERE+'/out'; load(folder); k, T = I['k'], I['T']; P = pairs(set(want)); say(f'{len(k)} pieces of {len(K)} kinds, {len(P)} pairs of boxes meet, {time.time()-t0:.0f} s')
    fp = np.array([q[5] for q in K], np.int64); A, B = P[:, 0], P[:, 1]; R = np.einsum('nji,njk->nik', T[A][:, :3, :3], T[B][:, :3, :3]); t = np.einsum('nji,nj->ni', T[A][:, :3, :3], T[B][:, :3, 3]-T[A][:, :3, 3]); RT = np.concatenate([R, t[:, :, None]], 2)
    q = np.concatenate([fp[k[A]][:, None], fp[k[B]][:, None], np.round(R.reshape(-1, 9)*1e4).astype(np.int64), np.round(t*20).astype(np.int64)], 1); u, first, inv = np.unique(q, axis=0, return_index=True, return_inverse=True); inv = inv.reshape(-1)
    key = [hashlib.blake2b(r.tobytes(), digest_size=8).digest() for r in u]; key = np.frombuffer(b''.join(key), np.int64); res = np.zeros((len(u), 6)); known = np.zeros(len(u), bool)
    if os.path.exists(MEMO):
        z = np.load(MEMO); o = np.argsort(z['key']); s = z['key'][o]; j = np.clip(np.searchsorted(s, key), 0, len(s)-1); known = s[j] == key; res[known] = z['res'][o][j[known]]
    todo = np.where(~known)[0]; say(f'{len(u)} different pairs, {len(todo)} to measure')
    if len(todo):
        w = np.array([len(q[4]) for q in K]); ka, kb = k[A[first[todo]]], k[B[first[todo]]]; todo = todo[np.lexsort((kb, ka))]; ts = [(int(n), int(k[A[first[n]]]), int(k[B[first[n]]]), RT[first[n]]) for n in todo]
        ch, cur, c = [], [], 0
        for x in ts:
            cur.append(x); c += w[x[1]]+w[x[2]]+300
            if c > 1.5e6: ch.append(cur); cur, c = [], 0
        ch.append(cur)
        with mp.get_context('fork').Pool(jobs, initializer=__import__('calm').calm) as p:
            for d in p.imap_unordered(measure, ch):
                for n, *r in d: res[n] = r
        os.makedirs(os.path.dirname(MEMO), exist_ok=True); kk, rr = key, res
        if os.path.exists(MEMO): z = np.load(MEMO); old = ~np.isin(z['key'], key); kk, rr = np.r_[z['key'][old], key][-3000000:], np.concatenate([z['res'][old], res])[-3000000:]
        tmp = f'{MEMO}.{os.getpid()}.npz'; np.savez(tmp, key=kk, res=rr); os.replace(tmp, MEMO)
    return P, res[inv], time.time()-t0
class Contacts:
    def __init__(s, f=None): f = f or HERE+'/contacts.json'; s.R = json.load(open(f))['contacts'] if os.path.exists(f) else []; s.used = collections.Counter(); s.memo = {}
    def __call__(s, a, b):
        """the rules that name this pair of kinds, as indices"""
        q = (a, b) if a < b else (b, a)
        if q not in s.memo: s.memo[q] = [i for i, r in enumerate(s.R) if (fnmatch.fnmatchcase(a, r['a']) and fnmatch.fnmatchcase(b, r['b'])) or (fnmatch.fnmatchcase(b, r['a']) and fnmatch.fnmatchcase(a, r['b']))]
        return s.memo[q]
def on_floor_plates(folder):
    """pieces that stand on the engine-room floor of dense/hall.py, which is not among the subsystems: foot within 2 mm of the plates' top AND at least three points of its own underside over plate metal, holes left out"""
    out = np.zeros(len(I['k']), bool); near = np.where(np.abs(I['lo'][:, 2]-FLOOR_PLATES) < 2)[0]; h = folder+'/hall.npz'
    if not len(near) or not os.path.exists(h): return out
    d = np.load(h); A = []
    for i, q in enumerate(json.loads(str(d['meta']))):
        if not q['name'].startswith('floor_plate'): continue
        for t in d['T'][d['part'] == i].astype(float):
            w = (d[f'v{i}']@t[:3, :3].T+t[:3, 3])[d[f'f{i}']]; w = w[np.abs(w[:, :, 2]-FLOOR_PLATES).max(1) < .5]; A.append(w[:, :, :2])
    if not A: return out
    A = np.concatenate(A); lo, hi = A.min(1), A.max(1); cross = lambda u, v: u[..., 0]*v[..., 1]-u[..., 1]*v[..., 0]
    for n in near:
        q = K[I['k'][n]]; t = I['T'][n]; w = (q[3]@t[:3, :3].T+t[:3, 3])[q[4]]; w = w[w[:, :, 2].max(1) < w[:, :, 2].min()+1][:, :, :2]
        if not len(w): continue
        c = w.mean(1); p = np.concatenate([c]+[c+.9*(w[:, j]-c) for j in range(3)]); B = A[(lo[:, 0] < p[:, 0].max()) & (hi[:, 0] > p[:, 0].min()) & (lo[:, 1] < p[:, 1].max()) & (hi[:, 1] > p[:, 1].min())]
        s = np.array([cross(B[None, :, (j+1)%3]-B[None, :, j], p[:, None]-B[None, :, j]) for j in range(3)]); out[n] = ((s >= 0).all(0) | (s <= 0).all(0)).any(1).sum() >= 3 if len(B) else False
    return out
def ground(): return np.array([K[q][0] == 'bedplate' and ('chock' in K[q][1] or 'tank_top' in K[q][1]) or K[q][0] == 'hall' and K[q][1].startswith(('wall_plate', 'end_plate', 'roof', 'floor_plate')) for q in I['k']]) | (np.abs(I['lo'][:, 2]-Z_FLOOR) < 2)
def main():
    p = argparse.ArgumentParser(); p.add_argument('names', nargs='*'); p.add_argument('--hall', action='store_true'); p.add_argument('--jobs', type=int, default=4); p.add_argument('--folder', default=HERE+'/out'); a = p.parse_args(); SUBS.extend(['hall'] if a.hall or 'hall' in a.names else [])
    P, r, s = run(a.names, a.jobs, a.folder); k = I['k']; nm = [f'{q[0]}.{q[1]}' for q in K]; C = Contacts(); os.makedirs(a.folder+'/meet', exist_ok=True)
    hot = np.where((r[:, 0] > VOL) & (r[:, 1] > DEPTH))[0]; F = collections.OrderedDict(); allowed = 0
    for n in hot[np.argsort(-r[hot, 1])]:
        i, j = P[n]; x, y = nm[k[i]], nm[k[j]]; ok = [q for q in C(x, y) if r[n, 1] <= C.R[q].get('depth', 1e9)]
        if ok: allowed += 1; C.used[ok[0]] += 1; continue
        at = I['T'][i][:3, :3]@r[n, 3:6]+I['T'][i][:3, 3] if r[n, 2] == 0 else I['lo'][i]; F.setdefault((x, y) if x < y else (y, x), []).append((r[n, 1], r[n, 0], at, int(I['c'][i])))
    broken = sorted({nm[k[P[n][e]]] for n in np.where(r[:, 0] < 0)[0] for e in (0, 1) if solid(int(k[P[n][e]])) is None}); L = {q: [] for q in SUBS}; tot = collections.Counter()
    for (x, y), l in F.items():
        d, V, at, c = max(l, key=lambda q: q[0]); sx, sy = x.split('.')[0], y.split('.')[0]; t = f'- {d:.1f} mm deep, {max(q[1] for q in l)/1000:.1f} cm3, {len(l)} places: `{x}` in `{y}`; at ({at[0]:.0f}, {at[1]:.0f}, {at[2]:.0f}) cyl {c}'
        tot['inside' if sx == sy else 'between'] += 1; tot['inside_places' if sx == sy else 'between_places'] += len(l)
        for q in {sx, sy}: L[q].append((d, t))
    float_ = {}
    if not a.names:                                                             # floating needs every pair
        from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
        on = (r[:, 0] != 0) | (r[:, 2] <= GAP); n = len(k); lab = connected_components(coo_matrix((np.ones(on.sum()), (P[on, 0], P[on, 1])), shape=(n, n)), False)[1]; g = set(lab[ground() | on_floor_plates(a.folder)]); loose = np.where(~np.isin(lab, list(g)))[0]; tot['floating'] = len(loose); isl = collections.defaultdict(list)
        for i in loose: isl[lab[i]].append(i)
        tot['islands'] = len(isl); G = collections.OrderedDict()
        for l in sorted(isl.values(), key=lambda q: -len(q)):
            c = collections.Counter(nm[k[i]] for i in l); G.setdefault(tuple(sorted(c.items(), key=lambda q: -q[1])[:4]), []).append(l)
        for q, l in G.items():
            i = l[0][0]
            for s_ in {x.split('.')[0] for x, _ in q}: float_.setdefault(s_, []).append(f"- {len(l)} times: "+', '.join(f'{c}x `{x}`' for x, c in q)+f" ({len(l[0])} pieces); at ({', '.join(f'{x:.0f}' for x in (I['lo'][i]+I['hi'][i])/2)}) cyl {I['c'][i]}")
    head = dict(pieces=len(k), kinds=len(K), pairs=len(P), scope=a.names or ('engine and engine room' if a.hall else 'whole engine'), faults_between=tot['between'], places_between=tot['between_places'], faults_inside=tot['inside'], places_inside=tot['inside_places'], allowed_by_contacts=allowed, floating=tot['floating'] if not a.names else None, islands=tot['islands'], not_solid=broken, rules_never_used=[C.R[i] for i in range(len(C.R)) if not C.used[i]] if not a.names else None, seconds=round(s))
    if not a.names: json.dump(head, open(a.folder+'/meet/summary.json', 'w'), indent=1)
    for q in (a.names or SUBS): open(f'{a.folder}/meet/{q}.md', 'w').write(f'# {q}: {len(L[q])} different overlaps, worst first\n'+'\n'.join(t for _, t in L[q])+f'\n\n# {q}: floating\n'+('\n'.join(float_.get(q, [])) if not a.names else 'not looked at: run without names')+'\n')
    print(json.dumps({x: (y if not isinstance(y, list) or len(y) < 6 else len(y)) for x, y in head.items()})); return head
if __name__ == '__main__': h = main(); sys.exit(1 if h['faults_between'] or h['faults_inside'] or h['floating'] or h['not_solid'] else 0)
