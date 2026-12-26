"""Does every flat gasket lie on metal on both sides, all the way round? THE WHOLE ENGINE AND THE ENGINE ROOM.
  . ~/shop/env.sh; python dense/seals.py [NAMES ...] [--few] [--all]          exit 1 while a gasket has a side without metal; --test: its own test with planted faults

A gasket is a flat piece whose material or name says so (gasket, packing sheet; not cords, not round rubber rings). From each of its two faces, points are taken all over; each point is moved out of the face by .1 to 1.5 mm
and must then stand inside another piece. Along the gasket's middle line the face is cut into 72 sectors as seen from its centre: a sector is BARE when less than a quarter of its points have metal behind them.
A bare sector on either side is a way for gas, oil or water to blow out. Bolt holes do not make a sector bare: a tenth of its width of metal is not enough, a quarter is.
What it does not see: whether the bolts press hard enough, a face that is there but not flat, gaskets that are not flat, screwed and welded joints."""
import os, sys, json, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from calm import calm
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = (.1, .4, .8, 1.5); SECT = 72; NEED = .25
NAMED = [  # kind, side, reason: a side that lies on nothing on the real machine too
    ('cover.gasket_216_370', 1, "edge of the engine, the maker's connection 41: the flange of the ship's starting air pipe is bolted on here"),
]
import numpy as np
def inside(p, tri):
    """is each point inside the closed mesh? crossings along a slanted ray, all triangles at once"""
    d = np.array([.0137, .0291, 1.]); d /= np.linalg.norm(d); a, b, c = tri[:, 0], tri[:, 1], tri[:, 2]; e, f = b-a, c-a; h = np.cross(d, f); q = (e*h).sum(1); ok = np.abs(q) > 1e-12; a, e, f, h, q = a[ok], e[ok], f[ok], h[ok], q[ok]; n = np.zeros(len(p), int)
    for i0 in range(0, len(p), 256):
        s = p[i0:i0+256, None]-a[None]; u = (s*h).sum(2)/q; r = np.cross(s, e[None]); v = (r@d)/q; t = (r*f).sum(2)/q; n[i0:i0+256] = ((u >= 0) & (v >= 0) & (u+v <= 1) & (t > 0)).sum(1)
    return n % 2 == 1
def faces(v, f):
    """thin axis, and for both faces points spread over it with their outward normal; None when the piece is not flat"""
    e = v.max(0)-v.min(0); k = int(np.argmin(e))
    if e[k] > 8 or np.sort(e)[1] < 12*e[k]: return None
    t = v[f].astype(float); n = np.cross(t[:, 1]-t[:, 0], t[:, 2]-t[:, 0]); A = np.linalg.norm(n, axis=1)/2; n = n/np.maximum(2*A, 1e-12)[:, None]; g = np.random.default_rng(1); out = []
    for s in (-1, 1):
        q = np.where(n[:, k]*s > .95)[0]
        if not len(q): return None
        w = g.choice(q, 1440, p=A[q]/A[q].sum()); r = np.sort(g.random((1440, 2)), 1); p = t[w, 0]*r[:, :1]+t[w, 1]*(r[:, 1:]-r[:, :1])+t[w, 2]*(1-r[:, 1:]); d = np.zeros(3); d[k] = s; out.append((p, d))
    return k, out
def look(G, T, near):
    """G: faces of the gasket; T its place; near: triangles of the neighbours in the world. For both sides the bare sectors (as angles) and the share of points on metal"""
    k, F = G; o = [i for i in range(3) if i != k]; res = []
    for p, d in F:
        on = np.zeros(len(p), bool)
        for g in OUT:
            w = (p+d*g)@T[:3, :3].T+T[:3, 3]
            for lo, hi, tri in near:
                q = np.where(~on & ((w >= lo-.01) & (w <= hi+.01)).all(1))[0]
                if len(q):
                    lo_, hi_ = w[q].min(0), w[q].max(0); d_ = np.array([.014, .0295])*max(hi[2]-lo_[2], 0)+1; m = (tri[:, :, 2].max(1) >= lo_[2]) & (tri[:, :, :2].max(1) >= lo_[:2]-1).all(1) & (tri[:, :, :2].min(1) <= hi_[:2]+d_).all(1); on[q] |= inside(w[q], tri[m])      # only what can lie in the column of the slanted ray
        c = (p.max(0)+p.min(0))/2; a = np.degrees(np.arctan2(p[:, o[1]]-c[o[1]], p[:, o[0]]-c[o[0]])) % 360; s = (a*SECT/360).astype(int) % SECT; cnt = np.bincount(s, minlength=SECT); met = np.bincount(s, on, SECT); bare = [i for i in range(SECT) if cnt[i] >= 6 and met[i] < NEED*cnt[i]]; res.append((bare, on.mean()))
    return res
def one(job):
    (sub, name, v, f, T, cyl), near = job; G = faces(v, f)
    return None if G is None else (sub, name, cyl, T[:3, 3].round().astype(int).tolist(), look(G, T, near))
def run(folder, want, jobs=3, few=False):
    import meet, multiprocessing as mp; meet.SUBS.extend([] if 'hall' in meet.SUBS else ['hall']); I = meet.load(folder); K = meet.K; k, lo, hi = I['k'], I['lo'], I['hi']
    isg = np.array([(q[2] == 'gasket' or 'gasket' in q[1]) and (not want or q[0] in want) for q in K]); idx = np.where(isg[k])[0]
    if few: idx = np.array([i for q in np.unique(k[idx]) for i in sorted({int(idx[k[idx] == q][0]), int(idx[k[idx] == q][-1])})])
    def jobs_():
        for i in idx:
            q = K[k[i]]; j = np.where(((lo < hi[i]+2) & (hi > lo[i]-2)).all(1))[0]; near = []
            for n in j[j != i]:
                if isg[k[n]]: continue
                r = K[k[n]]; t = I['T'][n]; w = r[3].astype(float)@t[:3, :3].T+t[:3, 3]; near.append((lo[n], hi[n], w[r[4]]))
            yield (q[0], q[1], q[3].astype(float), q[4], I['T'][i], int(I['c'][i])), near
    with mp.Pool(jobs, initializer=calm) as P: return [r for r in P.imap_unordered(one, jobs_(), 4)], len(idx)
def test():
    import manifold3d as m; cyl = lambda r, h, z: m.Manifold.cylinder(h, r, r, 96).translate((0, 0, z)); bad = 0; I4 = np.eye(4)
    ring = lambda a, b, h, z: cyl(b, h, z)-cyl(a, h+2, z-1)
    def tri(s): q = s.to_mesh(); v = np.array(q.vert_properties)[:, :3].astype(float); f = np.array(q.tri_verts); return v, f
    def near(*S):
        r = []
        for s in S: v, f = tri(s); r.append((v.min(0), v.max(0), v[f]))
        return r
    g = tri(ring(100, 130, 2, 0)); low, top = ring(98, 180, 20, -20), ring(98, 180, 20, 2); box = lambda x, y, z, at: m.Manifold.cube((x, y, z), True).translate(at)
    holes = lambda s: s-m.Manifold.batch_boolean([m.Manifold.cylinder(60, 6, 6, 24).translate((115*np.cos(a), 115*np.sin(a), -30)) for a in np.arange(12)*np.pi/6], m.OpType.Add)
    for name, S, want in (('both flanges whole', (low, top), 0), ('bolt holes through both', (holes(low), holes(top)), 0), ('one flange missing', (low,), 72), ('25 degrees cut out of one flange', (low-box(120, 56, 60, (150, 0, 0)), top), 3), ('flange 3 mm away', (low, top.translate((0, 0, 3))), 72), ('flange too wide inside', (low, ring(140, 180, 20, 2)), 72)):
        r = look(faces(*g), I4, near(*S)); n = max(len(q[0]) for q in r); ok = n == 0 if want == 0 else n >= want; bad += not ok; print(('ok  ' if ok else 'FAIL'), name, [len(q[0]) for q in r], [round(float(q[1]), 2) for q in r])
    return bad
def main():
    a = sys.argv[1:]                                                      # --few: only the first and the last place of every kind
    if '--test' in a: return test()
    R, n = run(HERE+'/out', [q for q in a if not q.startswith('--') and not q.isdigit()], int(a[a.index('--jobs')+1]) if '--jobs' in a else 3, '--few' in a); G = collections.OrderedDict(); flat = [r for r in R if r]
    for sub, name, cyl, at, S in flat:
        for side, (bare, share) in enumerate(S):
            if bare: G.setdefault((sub, name, side), []).append((len(bare)*360/SECT, share, at, cyl, bare))
    bad = 0
    for (sub, name, side), l in sorted(G.items(), key=lambda q: (q[0][0], -max(x[0] for x in q[1]))):
        why = next((r for k, s, r in NAMED if k == f'{sub}.{name}' and s in (side, None)), None); w = max(l, key=lambda q: q[0]); bad += not why
        if not why or '--all' in a: print(f'{"named" if why else "BARE "} {sub}.{name}, side {side}: {len(l)} places, up to {w[0]:.0f} degrees without metal, {w[1]*100:.0f} % of that face on metal; at {tuple(w[2])} cyl {w[3]}'+(f' ({why})' if why else ''))
    print(f'{n} gaskets, {len(flat)} flat ones looked at, {n-len(flat)} not flat; {bad} kinds of side without metal'); return bad
if __name__ == '__main__': sys.exit(1 if main() else 0)
