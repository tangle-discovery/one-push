"""Can a piece be moved along a straight leg past another piece?  Decided on the solids, for the whole length of the leg at once.
  hit(A, B, d, L) -> (0, ...) free, or (w, reach, point): the moving solid A bites into the standing solid B by a square of w x w millimetres seen along d.
Method. Looking along d, rays H apart are sent through both solids (triangles cut exactly by every ray, inside and outside counted by the winding of the surface, so hollow and layered bodies are right).
On one ray A fills the intervals a0..a1, B the intervals b0..b1. Moving by s = 0..L, A meets B when b1 > a0+EPS and b0 < a1+L-EPS: no steps along the way, nothing can be jumped over.
Coming from the far side and lying on a face is no meeting: b1 <= a0+EPS. The rays that meet form a picture; the way is BLOCKED when the picture holds a full square of W x W mm.
What the numbers mean: EPS = 0.3 mm along the way, the same depth as in meet.py: many-sided circles and faces that lie on each other differ by that much. W = 0.6 mm across the way: two bodies that only slide along each other
share a thin fringe where both are many-sided (0.26 mm for a 960 mm bore of 96 sides). A bite of 0.6 mm and more across is found, one under 0.4 mm passes. In large windows H grows and W with it (W = 3 H);
the largest H used is reported. A body that turns on its thread (a screw, a nut, a stud) may bite across by the depth of its thread: the caller gives that width as `allow`.
Only tiles of the picture in which both bodies can lie in front of each other are drawn finely; that saves time and leaves out nothing (the bounds of each tile are taken from the triangles, on the safe side)."""
import numpy as np, numba as nb
EPS, H, W, TILE, BIG = .3, .2, .6, 32, 12e6
def basis(d):
    d = np.asarray(d, float); d = d/np.linalg.norm(d); a = np.eye(3)[int(np.argmin(np.abs(d)))]; u = a-d*(a@d); u /= np.linalg.norm(u); return np.stack([u, np.cross(d, u), d])
@nb.njit(cache=True, fastmath=False)
def _tiles(P, F, nu, nv, t, x):
    """lowest and highest z any triangle can have in each tile"""
    tu, tv = (nu+t-1)//t, (nv+t-1)//t; lo = np.full((tv, tu), np.inf); hi = np.full((tv, tu), -np.inf); r = t/2+.5
    for f in range(len(F)):
        a, b, c = F[f]; ax, ay, az = P[a]; bx, by, bz = P[b]; cx, cy, cz = P[c]
        x0, x1, y0, y1 = min(ax, bx, cx), max(ax, bx, cx), min(ay, by, cy), max(ay, by, cy)
        if x1 < 0 or y1 < 0 or x0 > nu or y0 > nv: continue
        z0, z1 = min(az, bz, cz), max(az, bz, cz)
        i0, i1, j0, j1 = max(0, int(x0//t)), min(tu-1, int(x1//t)), max(0, int(y0//t)), min(tv-1, int(y1//t))
        if i1 < i0 or j1 < j0: continue
        D = (bx-ax)*(cy-ay)-(by-ay)*(cx-ax); flat = abs(D) > 1e-9 and (i1 > i0 or j1 > j0)
        if flat: gx = ((bz-az)*(cy-ay)-(cz-az)*(by-ay))/D; gy = ((cz-az)*(bx-ax)-(bz-az)*(cx-ax))/D; s = 1. if D > 0 else -1.
        for j in range(j0, j1+1):
            for i in range(i0, i1+1):
                p, q = z0, z1
                if flat:
                    mx, my = i*t+t/2, j*t+t/2
                    if s*((bx-ax)*(my-ay)-(by-ay)*(mx-ax)) < -r*(abs(bx-ax)+abs(by-ay)) or s*((cx-bx)*(my-by)-(cy-by)*(mx-bx)) < -r*(abs(cx-bx)+abs(cy-by)) or s*((ax-cx)*(my-cy)-(ay-cy)*(mx-cx)) < -r*(abs(ax-cx)+abs(ay-cy)): continue
                    m = az+gx*(mx-ax)+gy*(my-ay); e = r*(abs(gx)+abs(gy)); p, q = max(z0, m-e), min(z1, m+e)
                if p < lo[j, i]: lo[j, i] = p
                if q > hi[j, i]: hi[j, i] = q
    return lo, hi
@nb.njit(cache=True)
def _rays(P, F, nu, nv, t, slot, n):
    """every crossing of the rays of the marked tiles: start of each ray's list, z, sign; two rounds, count and fill"""
    cnt = np.zeros(n*t*t+1, np.int64); tu = slot.shape[1]
    zz = np.empty(0); sg = np.empty(0, np.int8); at = cnt
    for turn in range(2):
        for f in range(len(F)):
            a, b, c = F[f]; ax, ay, az = P[a]; bx, by, bz = P[b]; cx, cy, cz = P[c]
            D = (bx-ax)*(cy-ay)-(by-ay)*(cx-ax)
            if abs(D) < 1e-12: continue
            x0, x1, y0, y1 = min(ax, bx, cx), max(ax, bx, cx), min(ay, by, cy), max(ay, by, cy)
            j0, j1 = max(0, int(np.ceil(y0))), min(nv-1, int(np.floor(y1)))
            if x1 < 0 or x0 > nu-1 or j1 < j0: continue
            gx = ((bz-az)*(cy-ay)-(cz-az)*(by-ay))/D; gy = ((cz-az)*(bx-ax)-(bz-az)*(cx-ax))/D; s = -1 if D > 0 else 1
            for y in range(j0, j1+1):
                l, r = np.inf, -np.inf
                for e in range(3):
                    if e == 0: px, py, qx, qy = ax, ay, bx, by
                    elif e == 1: px, py, qx, qy = bx, by, cx, cy
                    else: px, py, qx, qy = cx, cy, ax, ay
                    if (py <= y) != (qy <= y):
                        if py > qy: px, py, qx, qy = qx, qy, px, py                      # the same edge gives the same number in both triangles
                        w = px+(y-py)/(qy-py)*(qx-px); l = min(l, w); r = max(r, w)
                if r < l: continue
                i = max(0, int(np.ceil(l))); i1 = int(np.ceil(r))-1                      # half open: a ray on an edge belongs to one triangle
                if i1 > nu-1: i1 = nu-1
                while i <= i1:
                    k = slot[y//t, i//t]
                    if k < 0: i = (i//t+1)*t; continue
                    m = min(i1, (i//t+1)*t-1); base = k*t*t+(y%t)*t
                    for x in range(i, m+1):
                        o = base+x%t
                        if turn == 0: cnt[o+1] += 1
                        else: q = at[o]; zz[q] = az+gx*(x-ax)+gy*(y-ay); sg[q] = s; at[o] = q+1
                    i = m+1
        if turn == 0:
            for o in range(len(cnt)-1): cnt[o+1] += cnt[o]
            at = cnt.copy(); zz = np.empty(cnt[-1]); sg = np.empty(cnt[-1], np.int8)
    for o in range(len(cnt)-1):
        for q in range(cnt[o]+1, cnt[o+1]):
            z, s = zz[q], sg[q]; p = q-1
            while p >= cnt[o] and zz[p] > z: zz[p+1] = zz[p]; sg[p+1] = sg[p]; p -= 1
            zz[p+1] = z; sg[p+1] = s
    return cnt, zz, sg
@nb.njit(cache=True)
def _meet(ca, za, sa, cb, zb, sb, jt, it, nu, nv, t, L, eps):
    """picture of the rays that meet, and on each how far B reaches past A's back"""
    pic = np.zeros((nv, nu), np.float32); any_ = False
    for k in range(len(jt)):
        for v in range(t):
            for u in range(t):
                y, x = jt[k]*t+v, it[k]*t+u
                if y >= nv or x >= nu: continue
                o = k*t*t+v*t+u
                if ca[o] == ca[o+1] or cb[o] == cb[o+1]: continue
                best = 0.; w = 0; a0 = 0.
                for p in range(ca[o], ca[o+1]):
                    if w == 0: a0 = za[p]
                    w += sa[p]
                    if w == 0:
                        a1 = za[p]
                        if a1-a0 < 1e-3: continue
                        c = 0; b0 = 0.
                        for q in range(cb[o], cb[o+1]):
                            if c == 0: b0 = zb[q]
                            c += sb[q]
                            if c == 0:
                                b1 = zb[q]
                                if b1-b0 > 1e-3: g = min(b1-a0, a1+L-b0); best = max(best, g)
                if best > eps: pic[y, x] = best; any_ = True
    return pic, any_
@nb.njit(cache=True)
def _square(pic):
    """side of the largest full square, and its middle"""
    nv, nu = pic.shape; row = np.zeros(nu+1, np.int32); best = 0; bx = by = 0
    for y in range(nv):
        diag = 0
        for x in range(nu):
            keep = row[x+1]
            if pic[y, x] > 0:
                m = min(row[x], row[x+1], diag)+1; row[x+1] = m
                if m > best: best = m; bx, by = x-m//2, y-m//2
            else: row[x+1] = 0
            diag = keep
        row[0] = 0
    return best, bx, by
@nb.njit(cache=True)
def _place(V, M, R):
    """corners seen along the leg, and their box"""
    A = np.zeros((3, 4))
    for i in range(3):
        for j in range(3):
            for k in range(3): A[i, j] += R[i, k]*M[k, j]
            A[i, 3] += R[i, j]*M[j, 3]
    P = np.empty((len(V), 3)); lo = np.full(3, np.inf); hi = np.full(3, -np.inf)
    for n in range(len(V)):
        for i in range(3):
            q = A[i, 0]*V[n, 0]+A[i, 1]*V[n, 1]+A[i, 2]*V[n, 2]+A[i, 3]; P[n, i] = q
            if q < lo[i]: lo[i] = q
            if q > hi[i]: hi[i] = q
    return P, lo, hi
@nb.njit(cache=True)
def _cull(P, F, x0, y0, x1, y1):
    """only the triangles whose box meets the window; a ray inside the window crosses no other"""
    n = 0; out = np.empty_like(F)
    for f in range(len(F)):
        a, b, c = F[f]
        if max(P[a, 0], P[b, 0], P[c, 0]) >= x0 and min(P[a, 0], P[b, 0], P[c, 0]) <= x1 and max(P[a, 1], P[b, 1], P[c, 1]) >= y0 and min(P[a, 1], P[b, 1], P[c, 1]) <= y1: out[n] = F[f]; n += 1
    return out[:n].copy()
def hit(VA, FA, TA, VB, FB, TB, d, L, allow=0., eps=EPS, h0=H):
    """solids given by corners, triangles and place; L in mm (np.inf: for ever). Returns (width of the bite or 0, reach, point in the frame of the places, ray distance used)"""
    L = min(L, 1e7); R = basis(d); a, a0, a1 = _place(VA, np.ascontiguousarray(TA, float), R); b, b0, b1 = _place(VB, np.ascontiguousarray(TB, float), R)
    if b1[2] <= a0[2]+eps or b0[2] >= a1[2]+L-eps: return 0., 0., None, 0.
    lo, hi = np.maximum(a0, b0)[:2], np.minimum(a1, b1)[:2]; s = hi-lo
    if (s < min(W, 3*h0)*.6).any() or (allow and (s < allow).any()): return 0., 0., None, 0.
    o = lo-.0731*h0; res = None; e = 3*max(h0, np.sqrt(s.prod()/4e4)); FA, FB = _cull(a, FA, lo[0]-e, lo[1]-e, hi[0]+e, hi[1]+e), _cull(b, FB, lo[0]-e, lo[1]-e, hi[0]+e, hi[1]+e)
    if not len(FA) or not len(FB): return 0., 0., None, 0.
    for h in ([max(h0, np.sqrt(s.prod()/4e4)), max(h0, np.sqrt(s.prod()/BIG))]):              # a rough look finds most true blocks at once; only the fine look may say free
        if res == h: break
        res = h; w = max(W, 3*h); nu, nv = [int(q)+2 for q in s/h]; sc = np.array([1/h, 1/h, 1.]); of = np.array([o[0], o[1], 0.]); pa, pb = (a-of)*sc, (b-of)*sc
        la, ha = _tiles(pa, FA, nu, nv, TILE, 0); lb, hb = _tiles(pb, FB, nu, nv, TILE, 0); m = (hb > la+eps) & (lb < ha+L-eps); jt, it = np.nonzero(m)
        if not len(jt): return 0., 0., None, h
        for c in range(0, len(jt), 4000):                                                  # 4 million rays at a time
            J, I = jt[c:c+4000], it[c:c+4000]; slot = np.full(m.shape, -1, np.int64); slot[J, I] = np.arange(len(J)); ca, za, sa = _rays(pa, FA, nu, nv, TILE, slot, len(J)); cb, zb, sb = _rays(pb, FB, nu, nv, TILE, slot, len(J))
            q, any_ = _meet(ca, za, sa, cb, zb, sb, J, I, nu, nv, TILE, L, eps)
            if c == 0: pic = q
            else: pic = np.maximum(pic, q)
        k, x, y = _square(pic)
        if k*h >= max(w, allow)*.999 and k >= 3: r = float(pic[y, x]); return float(k*h), r, R.T@np.array([x*h+o[0], y*h+o[1], b1[2]]), h
    return 0., 0., None, h
if __name__ == '__main__':      # the test of the test
    import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); from kit import cyl, tube, box
    import time; g = lambda s: (lambda m: (np.asarray(m.vert_properties)[:, :3].astype(float), np.asarray(m.tri_verts).astype(np.int64)))(s.to_mesh()); I = np.eye(4); up = (0, 0, 1)
    def say(t, r, want): ok = (r[0] > 0) == want; print('ok  ' if ok else 'BAD ', t, [round(x, 2) if isinstance(x, float) else x for x in r[:2]], f'h {r[3]:.2f}'); return ok
    bore, pin = g(tube(960, 700, 300, (0, 0, 0))), g(cyl(699.6, 900, (0, 0, -200))); T = np.eye(4); T[0, 3] = .9; lid = g(box(50, 50, 2, (0, 0, 100))); bolt = g(cyl(10, 40)); ring = g(tube(959, 890, 19, (0, 0, 100))); body = g(tube(955, 600, 19, (0, 0, 80))+tube(955, 600, 19, (0, 0, 120))+tube(900, 600, 60, (0, 0, 80)))
    t0 = time.time(); r = [say('a pin with 0.2 mm of air slides through its bore', hit(*pin, I, *bore, I, up, np.inf), False), say('the same pin 0.9 mm off centre', hit(*pin, T, *bore, I, up, np.inf), True), say('a bolt under a lid', hit(*bolt, I, *lid, I, up, np.inf), True),
        say('the same bolt, lifted 59 mm only', hit(*bolt, I, *lid, I, up, 59.), False), say('lifted 61 mm', hit(*bolt, I, *lid, I, up, 61.), True), say('downward', hit(*bolt, I, *lid, I, (0, 0, -1), np.inf), False), say('a closed ring out of its groove', hit(*ring, I, *body, I, up, np.inf), True), say('sideways', hit(*ring, I, *body, I, (.6, .8, 0), np.inf), True)]
    print(f'{time.time()-t0:.1f} s'); sys.exit(0 if all(r) else 1)
