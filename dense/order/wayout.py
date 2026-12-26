"""IS THERE A WAY OUT FROM WHERE A PIECE WAS LEFT?     used by prove.py; alone: python dense/order/wayout.py     (its own small test, no solids)
The sweeps move a small piece clear of its hole and stop; from there a hand carries it. That is no good inside a closed box. So the room of the engine is cut into cubes of H = 40 mm. A cube is shut as long as one piece whose skin passes through it still stands. From outside the engine the open room is filled, cube to neighbouring cube,
for every moment of the order at once: OPEN(cube) = the earliest move after which a chain of open cubes leads from it to the outside (on every chain the latest cube counts, and the chain where that is earliest is taken: Dijkstra with max instead of sum). A piece that ends its way at move t is out when a cube where it lies has OPEN <= t.
For a body wider than one cube the shut cubes are first thickened, so that a cube of n x n x n small ones passes, n x 40 mm not less than the middle one of the body's three sizes: it goes lengthwise.
NOT SEEN: turning round corners, weight and hoist, a turned crank (the shaft lies as drawn), parked pieces (they shut the room where they sat, not where they hang). A cube cut by a skin counts as shut whole, so a gap under two cubes may be refused though a hand would pass: such a line says `no way found`, not `there is none`."""
import numpy as np
from numba import njit
H = 40.; LEVELS = (1, 2, 3, 5, 8, 12); NEVER = 2**31-1
@njit(cache=False)
def shut(G, V, F, t, o, h):
    """every cube that a triangle passes through is shut until t (box against triangle, all thirteen separating axes)"""
    nx, ny, nz = G.shape; r = h/2; A = np.empty((3, 3)); a = np.empty((3, 3)); e = np.empty((3, 3)); n = np.empty(3)
    for f in F:
        for i in range(3):
            for c in range(3): A[i, c] = (V[f[i], c]-o[c])/h
        lo = [max(0, int(np.floor(min(A[0, c], A[1, c], A[2, c])))) for c in range(3)]; hi = [min(G.shape[c]-1, int(np.floor(max(A[0, c], A[1, c], A[2, c])))) for c in range(3)]
        for c in range(3): e[0, c] = A[1, c]-A[0, c]; e[1, c] = A[2, c]-A[1, c]; e[2, c] = A[0, c]-A[2, c]
        n[0] = e[0, 1]*e[1, 2]-e[0, 2]*e[1, 1]; n[1] = e[0, 2]*e[1, 0]-e[0, 0]*e[1, 2]; n[2] = e[0, 0]*e[1, 1]-e[0, 1]*e[1, 0]; nr = .5*(abs(n[0])+abs(n[1])+abs(n[2]))
        for x in range(lo[0], hi[0]+1):
            for y in range(lo[1], hi[1]+1):
                for z in range(lo[2], hi[2]+1):
                    if G[x, y, z] >= t: continue
                    for i in range(3): a[i, 0] = A[i, 0]-x-.5; a[i, 1] = A[i, 1]-y-.5; a[i, 2] = A[i, 2]-z-.5
                    if abs(n[0]*a[0, 0]+n[1]*a[0, 1]+n[2]*a[0, 2]) > nr+1e-9: continue
                    apart = False
                    for i in range(3):
                        for c in range(3):
                            p, q = (c+1) % 3, (c+2) % 3; m0 = 1e30; m1 = -1e30
                            for k in range(3):
                                v = e[i, p]*a[k, q]-e[i, q]*a[k, p]; m0 = min(m0, v); m1 = max(m1, v)
                            w = .5*(abs(e[i, p])+abs(e[i, q]))+1e-9
                            if m0 > w or m1 < -w: apart = True; break
                        if apart: break
                    if not apart: G[x, y, z] = t
@njit(cache=False)
def flood(G, T):
    """OPEN for every cube: moves in rising order, each with the cubes that open then"""
    nx, ny, nz = G.shape; O = np.full(G.shape, NEVER, np.int32); g = G.ravel(); o = O.ravel(); head = np.full(T+2, -1, np.int64); nxt = np.full(g.size, -1, np.int32)
    def_ = T+1
    for x in range(nx):
        for y in range(ny):
            for z in range(nz):
                if x == 0 or y == 0 or z == nz-1 or x == nx-1 or y == ny-1:
                    i = (x*ny+y)*nz+z; v = max(0, g[i])
                    if v <= T: o[i] = v; nxt[i] = head[v]; head[v] = i
    for t in range(T+1):
        while head[t] >= 0:
            i = head[t]; head[t] = nxt[i]; z = i % nz; y = (i//nz) % ny; x = i//(nz*ny)
            for d in range(6):
                X, Y, Z = x+(d == 0)-(d == 1), y+(d == 2)-(d == 3), z+(d == 4)-(d == 5)
                if X < 0 or Y < 0 or Z < 0 or X >= nx or Y >= ny or Z >= nz: continue
                j = (X*ny+Y)*nz+Z
                if o[j] != NEVER: continue
                v = max(t, g[j])
                if v <= T: o[j] = v; nxt[j] = head[v]; head[v] = j
    return O
@njit(cache=False)
def cuts(V, F, c, E):
    """which of the lines from c to the points E go through one of the triangles"""
    out = np.zeros(len(E), np.bool_)
    for f in F:
        p = V[f[0]]; u = V[f[1]]-p; v = V[f[2]]-p; w = c-p
        for k in range(len(E)):
            if out[k]: continue
            d = E[k]-c; h = np.cross(d, v); a = (u*h).sum()
            if abs(a) < 1e-12: continue
            x = (w*h).sum()/a
            if x < 0 or x > 1: continue
            q = np.cross(w, u); y = (d*q).sum()/a
            if y < 0 or x+y > 1: continue
            z = (v*q).sum()/a
            if 0 <= z <= 1: out[k] = True
    return out
def thick(G, n):
    from scipy.ndimage import maximum_filter
    return G if n == 1 else maximum_filter(G, size=n, mode='nearest', origin=0)
def level(w): return next((n for n in LEVELS if w <= n*H), None)
class Room:
    """the room around pieces (corners, triangles, move at which each is gone; NEVER = it stays)"""
    def __init__(s, lo, hi, last): s.o = np.asarray(lo, float)-2*H; s.G = np.full(tuple(np.ceil((np.asarray(hi)-s.o)/H).astype(int)+3), -1, np.int32); s.last = int(last); s.O = {}; s.P = []; s.B = None
    def put(s, V, F, t): shut(s.G, np.ascontiguousarray(V, float), np.ascontiguousarray(F, np.int64), np.int32(t), s.o, H); s.P.append((V, F, t)); s.B = None
    def when(s, lo, hi, width, t=0):
        """the earliest move from which what fills the box lo..hi, `width` wide, has a way out; NEVER = none found. When its own cubes are shut at move t (it lies against something), cubes beside it count if nothing that stands at t cuts the straight line from its middle to theirs"""
        n = level(width)
        if n is None: return NEVER
        if n not in s.O: s.O[n] = flood(thick(s.G, n), s.last)
        O = s.O[n]; a = np.floor((np.asarray(lo)-s.o)/H).astype(int); b = np.floor((np.asarray(hi)-s.o)/H).astype(int)
        if (b < 0).any() or (a >= s.G.shape).any() or (np.minimum(a, b) < 0).any() or (b >= s.G.shape).any(): return 0          # it already reaches out of the box round the engine
        best = int(O[a[0]:b[0]+1, a[1]:b[1]+1, a[2]:b[2]+1].min())
        if best <= t: return best
        c = (np.asarray(lo, float)+hi)/2; a = np.maximum(a-n, 0); b = np.minimum(b+n, np.array(s.G.shape)-1); B = O[a[0]:b[0]+1, a[1]:b[1]+1, a[2]:b[2]+1]; Q = np.argwhere(B <= t)
        if not len(Q): return best
        E = (Q+a+.5)*H+s.o; E = E[np.argsort(((E-c)**2).sum(1))][:60]; l, h = np.minimum(E.min(0), c), np.maximum(E.max(0), c); L, U, W = s.box(); near = np.flatnonzero((L <= h).all(1) & (U >= l).all(1) & (W > t)); free = np.ones(len(E), bool)
        for k in near:
            V, F, _ = s.P[k]; free &= ~cuts(np.ascontiguousarray(V, float), np.ascontiguousarray(F, np.int64), c, E)
            if not free.any(): return best
        return t
    def above(s, lo, hi, t):
        """nothing that stands at move t lies over the box lo..hi: a load on the hook goes on upwards"""
        a = np.floor((np.asarray(lo)-s.o)/H).astype(int); b = np.floor((np.asarray(hi)-s.o)/H).astype(int); n = np.array(s.G.shape)
        if (b < 0).any() or (a >= n).any(): return True
        a = np.maximum(a, 0); b = np.minimum(b, n-1); return bool((s.G[a[0]:b[0]+1, a[1]:b[1]+1, b[2]+1:] <= t).all())
    def box(s):
        if s.B is None: s.B = np.array([q[0].min(0) for q in s.P]), np.array([q[0].max(0) for q in s.P]), np.array([q[2] for q in s.P])
        return s.B
def test():
    """a closed box with a lid that leaves at move 5: what lies inside is out from 5 on and not before; a wide body does not pass a narrow door"""
    import manifold3d as m3
    def wall(a, b): s = m3.Manifold.cube(tuple(np.subtract(b, a).tolist())).translate(tuple(map(float, a))).to_mesh(); return np.asarray(s.vert_properties)[:, :3].astype(float), np.asarray(s.tri_verts).astype(np.int64)
    r = Room((0, 0, 0), (1000, 1000, 1000), 9); bad = 0
    for a, b, t in (((0, 0, 0), (1000, 1000, 10), NEVER), ((0, 0, 0), (10, 1000, 1000), NEVER), ((990, 0, 0), (1000, 1000, 1000), NEVER), ((0, 0, 0), (1000, 10, 1000), NEVER), ((0, 990, 0), (1000, 1000, 1000), NEVER), ((0, 0, 990), (800, 1000, 1000), 8), ((800, 0, 990), (1000, 1000, 1000), 5)): r.put(*wall(a, b), t)
    for name, got, want in (('a nut inside the closed box', r.when((400, 400, 400), (430, 430, 430), 30), 5), ('a nut on the lid', r.when((400, 400, 1010), (430, 430, 1030), 30, 0), 0), ('a nut under the lid, touching it, before the small lid is off', r.when((400, 400, 970), (430, 430, 988), 18, 4) > 4, True), ('the same after', r.when((400, 400, 970), (430, 430, 988), 18, 5) <= 5, True), ('a load under the lid cannot go on upwards', r.above((300, 300, 300), (700, 700, 700), 7), False), ('the same when both lids are off', r.above((300, 300, 300), (700, 700, 700), 8), True), ('a body 300 wide has to wait for the large lid', r.when((400, 400, 400), (700, 700, 700), 300), 8)): bad += got != want; print('ok    ' if got == want else 'FAILED', name, '| out from move', got)
    return bad == 0
if __name__ == '__main__': raise SystemExit(0 if test() else 1)
