"""Contact between thousands of pairs of triangle meshes, quickly (used by check.py). A tree of boxes per part, walked in pairs, compiled by numba.
judge(...) says for every pair: 0 further apart than tol, 1 closer than tol or flush, 2 the surfaces really cross or one lies inside the other (then manifold3d measures the volume)."""
import numpy as np, numba as nb
EPS = .02
@nb.njit(cache=True)
def build(tri):
    """-> order of the triangles, node boxes, node kids (a, b): a >= 0 two nodes, a < 0 leaf with triangles -a-1 .. b"""
    n = len(tri); order = np.arange(n); cen = np.empty((n, 3), np.float32); tl = np.empty((n, 3), np.float32); th = np.empty((n, 3), np.float32)
    for i in range(n):
        for k in range(3): a, b, c = tri[i, 0, k], tri[i, 1, k], tri[i, 2, k]; tl[i, k] = min(a, b, c); th[i, k] = max(a, b, c); cen[i, k] = (a+b+c)/3
    m = max(1, 2*n); lo = np.empty((m, 3), np.float32); hi = np.empty((m, 3), np.float32); kid = np.empty((m, 2), np.int64); cnt = 1; st = [(0, 0, n)]
    while st:
        q, s, e = st.pop(); l = np.full(3, 1e30); h = np.full(3, -1e30)
        for j in range(s, e):
            for k in range(3): l[k] = min(l[k], tl[order[j], k]); h[k] = max(h[k], th[order[j], k])
        for k in range(3): lo[q, k] = l[k]; hi[q, k] = h[k]
        if e-s <= 4: kid[q, 0] = -s-1; kid[q, 1] = e; continue
        k = int(np.argmax(h-l)); o = order[s:e].copy(); o = o[np.argsort(cen[o, k])]; order[s:e] = o; mid = (s+e)//2; kid[q, 0] = cnt; kid[q, 1] = cnt+1; st.append((cnt, s, mid)); st.append((cnt+1, mid, e)); cnt += 2
    return order, lo[:cnt], hi[:cnt], kid[:cnt]
@nb.njit(cache=True, inline='always')
def dot(a, b): return a[0]*b[0]+a[1]*b[1]+a[2]*b[2]
@nb.njit(cache=True, inline='always')
def sub(a, b): return (a[0]-b[0], a[1]-b[1], a[2]-b[2])
@nb.njit(cache=True, inline='always')
def lin(a, u, s): return (a[0]+u[0]*s, a[1]+u[1]*s, a[2]+u[2]*s)
@nb.njit(cache=True, inline='always')
def cross(a, b): return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])
@nb.njit(cache=True)
def pt2(p, a, b, c):
    """squared distance point to triangle (Ericson)"""
    ab = sub(b, a); ac = sub(c, a); ap = sub(p, a); d1 = dot(ab, ap); d2 = dot(ac, ap)
    if d1 <= 0 and d2 <= 0: return dot(ap, ap)
    bp = sub(p, b); d3 = dot(ab, bp); d4 = dot(ac, bp)
    if d3 >= 0 and d4 <= d3: return dot(bp, bp)
    vc = d1*d4-d3*d2
    if vc <= 0 and d1 >= 0 and d3 <= 0: q = lin(ap, ab, -d1/max(d1-d3, 1e-30)); return dot(q, q)
    cp = sub(p, c); d5 = dot(ab, cp); d6 = dot(ac, cp)
    if d6 >= 0 and d5 <= d6: return dot(cp, cp)
    vb = d5*d2-d1*d6
    if vb <= 0 and d2 >= 0 and d6 <= 0: q = lin(ap, ac, -d2/max(d2-d6, 1e-30)); return dot(q, q)
    va = d3*d6-d5*d4
    if va <= 0 and d4-d3 >= 0 and d5-d6 >= 0: q = lin(bp, sub(c, b), -(d4-d3)/max((d4-d3)+(d5-d6), 1e-30)); return dot(q, q)
    s = va+vb+vc
    if s == 0: return dot(ap, ap)
    q = lin(lin(ap, ab, -vb/s), ac, -vc/s); return dot(q, q)
@nb.njit(cache=True)
def seg2(p, p1, q, q1):
    """squared distance of two segments"""
    u = sub(p1, p); v = sub(q1, q); r = sub(p, q); a = dot(u, u); e = dot(v, v); f = dot(v, r); c = dot(u, r); b = dot(u, v); den = a*e-b*b; s = min(1., max(0., (b*f-c*e)/den)) if den > 1e-12*a*e+1e-30 else 0.; t = (b*s+f)/e if e > 0 else 0.
    if t < 0: t = 0.; s = min(1., max(0., -c/a)) if a > 0 else 0.
    elif t > 1: t = 1.; s = min(1., max(0., (b-c)/a)) if a > 0 else 0.
    w = lin(lin(r, u, s), v, -t); return dot(w, w)
@nb.njit(cache=True)
def edge_in(a, b, da, db, A0, A1, A2, n):
    if not ((da > EPS and db < -EPS) or (da < -EPS and db > EPS)): return False
    p = lin(a, sub(b, a), da/(da-db))
    for X, Y in ((A0, A1), (A1, A2), (A2, A0)):
        e = sub(Y, X)
        if dot(cross(e, sub(p, X)), n) < -1e-3*np.sqrt(dot(e, e)): return False
    return True
@nb.njit(cache=True)
def pierce(A0, A1, A2, B0, B1, B2, n):
    """does an edge of B go through triangle A (unit normal n) by more than EPS on both sides?"""
    d0, d1, d2 = dot(sub(B0, A0), n), dot(sub(B1, A0), n), dot(sub(B2, A0), n)
    return edge_in(B0, B1, d0, d1, A0, A1, A2, n) or edge_in(B1, B2, d1, d2, A0, A1, A2, n) or edge_in(B2, B0, d2, d0, A0, A1, A2, n)
@nb.njit(cache=True)
def unit(a, b, c):
    n = cross(sub(b, a), sub(c, a)); l = np.sqrt(dot(n, n)); return (n[0]/l, n[1]/l, n[2]/l) if l > 1e-12 else (0., 0., 0.)
@nb.njit(cache=True)
def apart(X, Y, Y0, Y1, Y2, n):
    e = sub(Y, X); w = cross(e, n); l = np.sqrt(dot(w, w)); return l < 1e-9 or min(dot(sub(Y0, X), w), dot(sub(Y1, X), w), dot(sub(Y2, X), w)) > -.3*l
@nb.njit(cache=True)
def samecover(A0, A1, A2, B0, B1, B2, n, m):
    """flush faces looking the same way, with area in common: the two bodies fill the same space (0.3 mm of common width asked for)"""
    if dot(n, m) < .9999 or abs(dot(sub(B0, A0), n)) > EPS or abs(dot(sub(B1, A0), n)) > EPS or abs(dot(sub(B2, A0), n)) > EPS: return False
    return not (apart(A0, A1, B0, B1, B2, n) or apart(A1, A2, B0, B1, B2, n) or apart(A2, A0, B0, B1, B2, n) or apart(B0, B1, A0, A1, A2, n) or apart(B1, B2, A0, A1, A2, n) or apart(B2, B0, A0, A1, A2, n))
@nb.njit(cache=True, inline='always')
def put(R, t, p): return (R[0, 0]*p[0]+R[0, 1]*p[1]+R[0, 2]*p[2]+t[0], R[1, 0]*p[0]+R[1, 1]*p[1]+R[1, 2]*p[2]+t[1], R[2, 0]*p[0]+R[2, 1]*p[1]+R[2, 2]*p[2]+t[2])
@nb.njit(cache=True, inline='always')
def off(a0, a1, a2, b0, b1, b2, T): return min(b0, b1, b2) > max(a0, a1, a2)+T or max(b0, b1, b2) < min(a0, a1, a2)-T
@nb.njit(cache=True)
def pair(ra, rb, R, t, lo, hi, kid, tri, tol):
    """ra, rb: root node of each; tri already in tree order with global numbers"""
    st = np.empty((400, 2), np.int64); st[0] = (ra, rb); n_ = 1; touch = False; steps = 0; t2 = tol*tol
    AR = np.abs(R)
    while n_:
        n_ -= 1; a, b = st[n_]; T = EPS if touch else tol; steps += 1
        if steps > 2000000: return 1 if touch else 0
        c0, c1, c2 = (lo[b, 0]+hi[b, 0])*.5, (lo[b, 1]+hi[b, 1])*.5, (lo[b, 2]+hi[b, 2])*.5; e0, e1, e2 = (hi[b, 0]-lo[b, 0])*.5, (hi[b, 1]-lo[b, 1])*.5, (hi[b, 2]-lo[b, 2])*.5; far = False
        for i in range(3):
            m = R[i, 0]*c0+R[i, 1]*c1+R[i, 2]*c2+t[i]; w = AR[i, 0]*e0+AR[i, 1]*e1+AR[i, 2]*e2
            if m-w > hi[a, i]+T or m+w < lo[a, i]-T: far = True; break
        if far: continue
        la, lb = kid[a, 0] < 0, kid[b, 0] < 0
        if not (la and lb):
            if lb or (not la and max(hi[a, 0]-lo[a, 0], hi[a, 1]-lo[a, 1], hi[a, 2]-lo[a, 2]) > 2*max(e0, e1, e2)): st[n_] = (kid[a, 0], b); st[n_+1] = (kid[a, 1], b)
            else: st[n_] = (a, kid[b, 0]); st[n_+1] = (a, kid[b, 1])
            n_ += 2; continue
        for j in range(-kid[b, 0]-1, kid[b, 1]):
            q = tri[j]; B0, B1, B2 = put(R, t, (q[0, 0], q[0, 1], q[0, 2])), put(R, t, (q[1, 0], q[1, 1], q[1, 2])), put(R, t, (q[2, 0], q[2, 1], q[2, 2]))
            for k in range(-kid[a, 0]-1, kid[a, 1]):
                T = EPS if touch else tol; p = tri[k]
                if off(p[0, 0], p[1, 0], p[2, 0], B0[0], B1[0], B2[0], T) or off(p[0, 1], p[1, 1], p[2, 1], B0[1], B1[1], B2[1], T) or off(p[0, 2], p[1, 2], p[2, 2], B0[2], B1[2], B2[2], T): continue
                A0, A1, A2 = (float(p[0, 0]), float(p[0, 1]), float(p[0, 2])), (float(p[1, 0]), float(p[1, 1]), float(p[1, 2])), (float(p[2, 0]), float(p[2, 1]), float(p[2, 2])); n, m = unit(A0, A1, A2), unit(B0, B1, B2)
                if pierce(A0, A1, A2, B0, B1, B2, n) or pierce(B0, B1, B2, A0, A1, A2, m) or samecover(A0, A1, A2, B0, B1, B2, n, m): return 2
                if not touch: touch = pt2(B0, A0, A1, A2) < t2 or pt2(B1, A0, A1, A2) < t2 or pt2(B2, A0, A1, A2) < t2 or pt2(A0, B0, B1, B2) < t2 or pt2(A1, B0, B1, B2) < t2 or pt2(A2, B0, B1, B2) < t2 or seg2(A0, A1, B0, B1) < t2 or seg2(A0, A1, B1, B2) < t2 or seg2(A0, A1, B2, B0) < t2 or seg2(A1, A2, B0, B1) < t2 or seg2(A1, A2, B1, B2) < t2 or seg2(A1, A2, B2, B0) < t2 or seg2(A2, A0, B0, B1) < t2 or seg2(A2, A0, B1, B2) < t2 or seg2(A2, A0, B2, B0) < t2
    return 1 if touch else 0
@nb.njit(cache=True)
def inside(p, r, lo, hi, kid, tri):
    """is point p inside the closed mesh with root r? ray parity"""
    d = (.5377, .2914, .7912); st = np.empty(200, np.int64); st[0] = r; n_ = 1; n = 0
    while n_:
        n_ -= 1; q = st[n_]; t0, t1 = 0., 1e30
        for i in range(3): a = (lo[q, i]-p[i])/d[i]; b = (hi[q, i]-p[i])/d[i]; t0 = max(t0, a); t1 = min(t1, b)
        if t0 > t1+1e-6: continue
        if kid[q, 0] >= 0: st[n_] = kid[q, 0]; st[n_+1] = kid[q, 1]; n_ += 2; continue
        for j in range(-kid[q, 0]-1, kid[q, 1]):
            k = tri[j]; a_ = (float(k[0, 0]), float(k[0, 1]), float(k[0, 2])); e1 = (k[1, 0]-a_[0], k[1, 1]-a_[1], k[1, 2]-a_[2]); e2 = (k[2, 0]-a_[0], k[2, 1]-a_[1], k[2, 2]-a_[2]); h = cross(d, e2); z = dot(e1, h)
            if abs(z) < 1e-14: continue
            s = (p[0]-a_[0], p[1]-a_[1], p[2]-a_[2]); u = dot(s, h)/z
            if u < 0 or u > 1: continue
            g = cross(s, e1); v = dot(d, g)/z
            if v < 0 or u+v > 1: continue
            if dot(e2, g)/z > 0: n += 1
    return n % 2 == 1
@nb.njit(cache=True, parallel=True)
def judge(pa, pb, rel, root, lo, hi, kid, tri, smp, tol):
    """smp: per part 24 points just under its skin"""
    out = np.zeros(len(pa), np.int8)
    for k in nb.prange(len(pa)):
        a, b = pa[k], pb[k]; R = rel[k, :3, :3].copy(); t = rel[k, :3, 3].copy(); r = pair(root[a], root[b], R, t, lo, hi, kid, tri, tol)
        if r < 2:                             # no crossing: is one wholly inside the other?
            if inside(R@smp[b, 0]+t, root[a], lo, hi, kid, tri) or inside(R.T@(smp[a, 0]-t), root[b], lo, hi, kid, tri): r = 2
        out[k] = r
    return out
@nb.njit(cache=True, parallel=True)
def share(pa, pb, rel, root, lo, hi, kid, tri, smp):
    """part of a's skin points that lie inside b (rel brings b into a's frame)"""
    out = np.zeros(len(pa))
    for k in nb.prange(len(pa)):
        R = rel[k, :3, :3].copy(); t = rel[k, :3, 3].copy(); n = 0
        for i in range(smp.shape[1]): n += inside(R.T@(smp[pa[k], i]-t), root[pb[k]], lo, hi, kid, tri)
        out[k] = n/smp.shape[1]
    return out
def skin(tri, n=24):
    """n points 0.2 mm (or less on small things) under the skin, spread by area"""
    t = tri.astype(float); c = np.cross(t[:, 1]-t[:, 0], t[:, 2]-t[:, 0]); a = np.linalg.norm(c, axis=1); s = np.cumsum(a); i = np.minimum(np.searchsorted(s, (np.arange(n)+.5)/n*s[-1]), len(t)-1); e = min(.2, .05*float((t.max((0, 1))-t.min((0, 1))).min()+1e-3)); return t[i].mean(1)-c[i]/a[i, None]*e
class Forest:
    """the trees of all parts in one set of arrays; trees are kept between runs in `mem` by the part's digest"""
    def __init__(s, parts, mem=None):
        s.root = []; L, H, K, T, S = [], [], [], [], []; n0 = t0 = 0
        for p in parts:
            tri = p.v[p.f]; q = mem.get(p.h) if mem is not None else None; q = q or build(tri); o, lo, hi, kid = q; T.append(tri[o]); k = kid.copy(); mem.__setitem__(p.h, (o.astype(np.int32), lo, hi, kid)) if mem is not None else None; leaf = kid[:, 0] < 0; k[leaf, 0] -= t0; k[leaf, 1] += t0; k[~leaf] += n0; L.append(lo); H.append(hi); K.append(k); s.root.append(n0); S.append(skin(tri)); n0 += len(lo); t0 += len(tri)
        s.root = np.array(s.root); s.lo, s.hi, s.kid, s.tri, s.smp = np.concatenate(L).astype(np.float64), np.concatenate(H).astype(np.float64), np.concatenate(K), np.concatenate(T), np.array(S)
    def judge(s, pa, pb, rel, tol): return judge(pa, pb, rel, s.root, s.lo, s.hi, s.kid, s.tri, s.smp, tol)
    def share(s, pa, pb, rel): return share(pa, pb, rel, s.root, s.lo, s.hi, s.kid, s.tri, s.smp)
@nb.njit(cache=True)
def faces(pts, tri, n, tol, anyway=False):
    """smallest distance from the points to the triangles, and which points have a triangle within tol that looks against n"""
    hit = np.zeros(len(pts), np.bool_); best = 1e30; N = (n[0], n[1], n[2])
    for j in range(len(tri)):
        q = tri[j]; a, b, c = (q[0, 0], q[0, 1], q[0, 2]), (q[1, 0], q[1, 1], q[1, 2]), (q[2, 0], q[2, 1], q[2, 2])
        for i in range(len(pts)): best = min(best, pt2((pts[i, 0], pts[i, 1], pts[i, 2]), a, b, c))
        if not anyway and dot(unit(a, b, c), N) > -.7: continue
        for i in range(len(pts)):
            if not hit[i] and pt2((pts[i, 0], pts[i, 1], pts[i, 2]), a, b, c) < tol*tol: hit[i] = True
    return np.sqrt(best), hit
