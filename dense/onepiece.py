"""Is every part really one piece? THE WHOLE ENGINE and the engine room.
  . ~/shop/env.sh; python dense/onepiece.py [--jobs 3] [--folder dir] [--only cover,valve] [--test]          exit 1 while a part lies in pieces without a reason

A part that its drawing cuts through by mistake still counts as one part everywhere else: a pipe severed by a drill, an ear that stands off its strap. Here the skin of every kind is taken apart into bodies (triangles that
share an edge; an edge or a point where two bodies only meet does not join them). A void inside a body belongs to that body. Two bodies that lie on each other (not more than 0.02 mm apart) count as joined when they share at
least 1 mm2 of face; an edge, a line or a point is no joint. Whatever is still in several bodies is printed with the gap and the size of the smaller body, unless SETS names it with the number of bodies and the reason.
A reason that begins with LIMIT is a fault that stays (dense/LIMITS.md): it is printed every time.
SEVERED: the smaller body has 1 cm3 or more. CRUMB: all smaller bodies are under 1 cm3, usually the rest of a cut."""
import sys, os, json, time, glob, argparse, collections, fnmatch, multiprocessing as mp
for _k in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS'): os.environ.setdefault(_k, '1')
import numpy as np, manifold3d as m3
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); from calm import calm
TOUCH, AREA, CRUMB, FAR = .02, 1., 1000., 100.        # mm, mm2, mm3, mm
SETS = [            # kind, bodies expected (0: any number), why this one name is a set of several bodies on the real machine too
    ('block.jacket_water_joint_nut', 2, 'a nut and its loose washer, drawn as one kind'),
    ('piston.cooling_oil_pool_drum', 6, 'the cooling oil itself, parted by the six ribs of the drum'),
    ('bedplate.pan_rib_flange', 2, 'one flange on each side of the oil pan, the rib between them runs on'),
    ('frame.weld_inside_rung_*', 2, 'the two weld seams of one rung, one at each end'),
    ('frame.driving_end_hood_collar', 2, 'two arcs of one collar, left and right of the panel over the thrust bearing'),
    ('frame.wall_gear_bay_ledge*', 5, 'a bar in five lengths between the ribs of the column, each welded on'),
    ('hall.stair_post', 2, 'the knee rail passes between the two lengths, both are welded to it'),
    ('hall.end_stiff_*', 0, 'stiffener that stops on either side of each opening in the bulkhead, every length welded to the plate'),
    ('gallery.swing_lug', 2, 'two cheeks, each welded to the beam'),
    ('gallery.bracing_hull_seat', 2, 'box and cheek plate, joined by a weld that is not drawn'),
    ('air.ring_stiffener_cut_at_cooler', 2, 'ring left out where the cooler opens into the receiver, each length is welded to the shell'),
    ('air.exhaust_leg_seat_*', 4, 'seat and its ribs, parted by the pad of the gallery bracket to which each of them is joined'),
    ('turbo.neck_band', 2, 'band in two halves, drawn together by two latches'),
    ('exhaust.cladding_band_piece_*', 0, 'LIMIT: sheet metal cut into lengths where something stands in its way; how each end is fastened is not drawn'),
    ('turbo.casing_seam_band_1', 4, 'LIMIT: sheet metal cut into lengths where something stands in its way; how each end is fastened is not drawn'),
    ('turbo.casing_seam_band_2', 3, 'LIMIT: sheet metal cut into lengths where something stands in its way; how each end is fastened is not drawn'),
    ('turbo.casing_sheet_2_7', 2, 'LIMIT: sheet metal cut into lengths where something stands in its way; how each end is fastened is not drawn'),
    ('fuel.casing_number_*', 2, 'two digits of one number plate'),
    ('air.stencil_number_*', 0, 'letters and figures, painted or raised: every one a body of its own'),
    ('bedplate.bearing_number_*', 0, 'letters and figures, painted or raised: every one a body of its own'),
    ('block.number_*_paint', 0, 'letters and figures, painted or raised: every one a body of its own'),
    ('frame.door_stencil_digit_*', 0, 'letters and figures, painted or raised: every one a body of its own'),
    ('frame.engine_name_board_lettering', 0, 'letters and figures, painted or raised: every one a body of its own'),
    ('gallery.sign_lettering_*', 0, 'letters and figures, painted or raised: every one a body of its own'),
    ('gallery.deck_stencil_*', 0, 'letters and figures, painted or raised: every one a body of its own'),
    ('hall.sign_mark', 0, 'letters and figures, painted or raised: every one a body of its own'),
    ('hall.door_sign_man', 0, 'letters and figures, painted or raised: every one a body of its own'),
    ('wiring.display_text', 0, 'letters and figures, painted or raised: every one a body of its own'),
    ('wiring.number_[0-9]*', 0, 'letters and figures, painted or raised: every one a body of its own'),
    ('fuel.arch_deck_collar', 2, 'collar in two halves round the pipe, both screwed to the deck'),
    ('fuel.wheel_shaft_bush', 2, 'bearing bush in two halves, drawn with the joint between them'),
]
def bodies(v, f):
    """the closed skins of a mesh: triangles joined over edges that exactly two of them share"""
    v = np.asarray(v, float); _, w = np.unique(np.round(v, 4), axis=0, return_inverse=True); w = w.ravel(); g = w[np.asarray(f, int)]; ok = (g[:, 0] != g[:, 1]) & (g[:, 1] != g[:, 2]) & (g[:, 2] != g[:, 0]); f = np.asarray(f, int)[ok]; g = g[ok]; n = len(f)
    if not n: return []
    e = np.sort(np.vstack([g[:, [0, 1]], g[:, [1, 2]], g[:, [2, 0]]]), 1); t = np.tile(np.arange(n), 3); o = np.lexsort((e[:, 1], e[:, 0])); e, t = e[o], t[o]; new = np.r_[True, (e[1:] != e[:-1]).any(1)]; k = np.cumsum(new)-1; two = np.bincount(k) == 2; s = np.flatnonzero(new)[two]
    c = connected_components(coo_matrix((np.ones(len(s)), (t[s], t[s+1])), (n, n)), directed=False)[1]; T = v[f]; vol = np.einsum('ij,ij->i', T[:, 0], np.cross(T[:, 1], T[:, 2]))/6; V = np.bincount(c, vol)
    return [(T[c == i], V[i]) for i in np.argsort(-np.abs(V))]
def seg(p, a, b): ab = b-a; u = np.clip(((p-a)*ab).sum(-1)/np.maximum((ab*ab).sum(-1), 1e-20), 0, 1); return np.linalg.norm(p-a-u[..., None]*ab, axis=-1)
def reach(q, T):
    """distance from the points q to the triangles T, and which one is nearest"""
    a, b, c = T[:, 0], T[:, 1], T[:, 2]; n = np.cross(b-a, c-a); L = np.linalg.norm(n, axis=1); ok = L > 1e-9; n = n/np.maximum(L, 1e-9)[:, None]; D = []; J = []; step = max(1, int(4e5/len(T)))
    for i in range(0, len(q), step):
        p = q[i:i+step, None]; d = np.minimum(np.minimum(seg(p, a, b), seg(p, b, c)), seg(p, c, a)); h = ((p-a)*n).sum(-1); x = p-h[..., None]*n; ins = ok
        for r, s in ((a, b), (b, c), (c, a)): ins = ins & ((np.cross(s-r, x-r)*n).sum(-1) >= 0)
        d = np.where(ins, np.abs(h), d); j = d.argmin(1); J.append(j); D.append(d[np.arange(len(d)), j])
    return np.concatenate(D), n[np.concatenate(J)]
def near(T, lo, hi, by): return T[((T.min(1) <= hi+by) & (T.max(1) >= lo-by)).all(1)]
def shared(A, B):
    """mm2 of B's skin that lies on A's skin, face against face"""
    a = near(A, B.min((0, 1)), B.max((0, 1)), TOUCH); b = near(B, A.min((0, 1)), A.max((0, 1)), TOUCH)
    if not len(a) or not len(b): return 0.
    n = np.cross(b[:, 1]-b[:, 0], b[:, 2]-b[:, 0]); L = np.linalg.norm(n, axis=1); s = L.sum()/2; r = np.random.default_rng(1); k = r.choice(len(b), 3000, p=L/L.sum()); u = np.sort(r.random((3000, 2)), 1); q = b[k, 0]*u[:, :1]+b[k, 1]*(u[:, 1:]-u[:, :1])+b[k, 2]*(1-u[:, 1:]); d, m = reach(q, a)
    return s*float(((d <= TOUCH) & ((m*n[k]/np.maximum(L[k], 1e-9)[:, None]).sum(1) < -.9)).mean())
def solid(T):
    v, i = np.unique(np.round(T.reshape(-1, 3), 4), axis=0, return_inverse=True); m = m3.Manifold(m3.Mesh(v.astype(np.float32), i.reshape(-1, 3).astype(np.uint32))); return m if m.status() == m3.Error.NoError and m.volume() > 0 else None
def gap(A, B):
    a, b = solid(A), solid(B)
    if a is not None and b is not None: return float(a.min_gap(b, FAR))
    return float(reach(near(B, *(lambda x: (x.min((0, 1)), x.max((0, 1))))(A), FAR).reshape(-1, 3)[:4000], A)[0].min())
def pieces(v, f):
    """the separate pieces of a part, largest first: (volume, gap to the nearest other piece, box)"""
    S = bodies(v, f); B = [list(b) for b in S if b[1] > 1e-3]
    if len(B) < 2: return []
    for w, x in S:                                                    # a skin turned inside out is a void: it belongs to the smallest body round it
        if x < -1e-3:
            r = [b for b in B if b[1] > -x-1e-3 and (b[0].min((0, 1)) <= w.min((0, 1))+1e-3).all() and (b[0].max((0, 1)) >= w.max((0, 1))-1e-3).all()]
            if r: b = min(r, key=lambda b: b[1]); b[0] = np.vstack([b[0], w]); b[1] += x
    if len(B) < 2: return []
    lo = np.array([b[0].min((0, 1)) for b in B]); hi = np.array([b[0].max((0, 1)) for b in B]); n = len(B); up = list(range(n))
    def top(i):
        while up[i] != i: i = up[i]
        return i
    for i in range(n):
        for j in range(i+1, n):
            if (lo[i] <= hi[j]+TOUCH).all() and (hi[i] >= lo[j]-TOUCH).all() and top(i) != top(j):
                x, y = solid(B[i][0]), solid(B[j][0]); over = float((x^y).volume()) if x is not None and y is not None else 0.
                if over > 1. or max(shared(B[i][0], B[j][0]), shared(B[j][0], B[i][0])) >= AREA: up[top(j)] = top(i)
    G = collections.defaultdict(list); [G[top(i)].append(i) for i in range(n)]
    if len(G) < 2: return []
    G = sorted(G.values(), key=lambda g: -sum(B[i][1] for i in g)); out = []
    for k, g in enumerate(G):
        best = FAR
        for j in [j for q, h in enumerate(G) if q != k for j in h]:
            i = min(g, key=lambda i: np.linalg.norm(np.maximum(0, np.maximum(lo[i]-hi[j], lo[j]-hi[i])))); far = np.linalg.norm(np.maximum(0, np.maximum(lo[i]-hi[j], lo[j]-hi[i])))
            if far < best and len(G) <= 60: best = min(best, gap(B[i][0], B[j][0]))
            elif far < best: best = far
        out.append((sum(B[i][1] for i in g), best, lo[g].min(0), hi[g].max(0)))
    return out
K = []
def load(folder, only=None):
    K.clear()
    for p in sorted(glob.glob(folder+'/*.npz')):
        s = os.path.basename(p)[:-4]
        if s in ('works', 'rig') or only and s not in only: continue
        d = np.load(p); n = collections.Counter(d['part'].tolist())
        for i, q in enumerate(json.loads(str(d['meta']))):
            if n[i]: w = int(np.flatnonzero(d['part'] == i)[0]); K.append((s, q['name'], n[i], d[f'v{i}'], d[f'f{i}'], d['T'][w].astype(float)))
def one(k):
    try: return k, pieces(K[k][3], K[k][4]), ''
    except Exception as e: return k, [], f'{type(e).__name__}: {e}'
def test():
    C = lambda *a: m3.Manifold.cylinder(*a, 48); box = lambda s, at=(0, 0, 0): m3.Manifold.cube(s).translate(at); bad = 0
    def raw(*ms):
        v, f, k = [], [], 0
        for m in ms: q = m.to_mesh(); a = np.asarray(q.vert_properties)[:, :3]; v.append(a); f.append(np.asarray(q.tri_verts).astype(int)+k); k += len(a)
        return np.vstack(v), np.vstack(f)
    pipe = C(500, 17, 17)-C(500, 13.5, 13.5); a = box((10, 10, 10))
    for name, ms, want in (('a whole pipe', [pipe], 0), ('a pipe cut through by a slit of 4.7', [pipe-C(4.7, 40, 40).translate((0, 0, 200))], 2), ('a pipe drilled from one side', [pipe-C(40, 5, 5).rotate((90, 0, 0)).translate((0, 0, 100))], 0),
        ('a hollow body with a void inside', [box((20, 20, 20))-box((10, 10, 10), (5, 5, 5))], 0), ('a loose ball in that void', [box((20, 20, 20))-box((10, 10, 10), (5, 5, 5)), m3.Manifold.sphere(3, 24).translate((10, 10, 10))], 2),
        ('two bodies that meet at an edge', [a, box((10, 10, 10), (10, 10, 0))], 2), ('two bodies that meet at a point', [a, box((10, 10, 10), (10, 10, 10))], 2), ('two bodies face on face', [a, box((10, 10, 10), (10, 3, 2))], 0),
        ('two bodies 0.01 apart, face to face', [a, box((10, 10, 10), (10.01, 0, 0))], 0), ('two bodies 0.05 apart', [a, box((10, 10, 10), (10.05, 0, 0))], 2), ('two bodies that share space', [a, box((10, 10, 10), (8, 2, 3))], 0)):
        n = len(pieces(*raw(*ms))); print(f"  {'ok ' if n == want else 'BAD'} {name}: {n or 1} piece{'s' if n > 1 else ''}"); bad += n != want
    print('the test finds what it must' if not bad else f'{bad} of its own tests fail'); return bad
def main():
    p = argparse.ArgumentParser(); p.add_argument('--jobs', type=int, default=3); p.add_argument('--folder', default=HERE+'/out'); p.add_argument('--only'); p.add_argument('--test', action='store_true'); a = p.parse_args(); t0 = time.time()
    if test(): return 1
    if a.test: return 0
    load(a.folder, a.only and a.only.split(',')); o = sorted(range(len(K)), key=lambda k: -len(K[k][4]))
    with mp.Pool(a.jobs, initializer=calm) as q: R = {k: (r, e) for k, r, e in q.imap_unordered(one, o, 4)}
    count = collections.Counter(); used = set(); err = 0
    for k in range(len(K)):
        s, n, x, _, _, T = K[k]; r, e = R[k]; full = f'{s}.{n}'
        if e: print(f'  NOT TESTED  {full}: {e}'); err += 1
        if not r: continue
        why = next((w for w in SETS if fnmatch.fnmatchcase(full, w[0])), None)
        if why and why[1] in (0, len(r)):
            used.add(why[0])
            if why[2].startswith('LIMIT'): print(f'  {full} x{x}: {len(r)} bodies, known {why[2]}')
            continue
        big = r[1][0] >= CRUMB; count[s, big] += 1; c = T[:3, :3]@((r[1][2]+r[1][3])/2)+T[:3, 3]
        print(f"  {'SEVERED' if big else 'CRUMB  '}  {full} x{x}: {len(r)} bodies{f', {why[1]} expected' if why else ''}; the second has {r[1][0]/1000:.3g} of {sum(q[0] for q in r)/1000:.4g} cm3, gap {'over 100' if r[1][1] >= FAR else f'{r[1][1]:.2f}'}; the first such piece near ({', '.join(f'{q:.0f}' for q in c)})")
    for w in SETS:
        if w[0] not in used and not a.only: print(f'  note: {w[0]} is not a set of {w[1]} any more, its line can go')
    S = sum(v for (s, b), v in count.items() if b); C = sum(v for (s, b), v in count.items() if not b); print('severed: ', dict((s, v) for (s, b), v in sorted(count.items()) if b), '\ncrumbs: ', dict((s, v) for (s, b), v in sorted(count.items()) if not b))
    print(f'\n{len(K)} kinds, {S} severed, {C} with a crumb, {err} not tested, {len(used)} sets named with a reason, {time.time()-t0:.0f} s'); return int(bool(S+C+err))
if __name__ == '__main__': sys.exit(main())
