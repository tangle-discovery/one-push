"""Did the gas way move when the solids were built again?  python3 flow/compare_shapes.py OLD_FLOW_FOLDER [NEW_FLOW_FOLDER]; exit 1 if it did (more than 0.05 mm anywhere)"""
import sys, os, re, json, hashlib, numpy as np
from scipy.spatial import cKDTree
A = sys.argv[1]; B = sys.argv[2] if len(sys.argv) > 2 else os.path.dirname(os.path.abspath(__file__)); worst = 0.
a, b = np.load(A+'/case/engine/profile.npz'), np.load(B+'/case/engine/profile.npz')
for k in a.files:
    x, y = np.atleast_1d(a[k]), np.atleast_1d(b[k]); d = float(np.nanmax(np.abs(x-y))) if x.shape == y.shape else np.inf; worst = max(worst, d)
print('outlines of crown, valve, seat, cover and lower cage: largest distance %.4f mm' % worst)
def tri(f): return np.array(re.findall(r'vertex (\S+) (\S+) (\S+)', open(f).read()), float).reshape(-1, 3, 3)*1000
def to(p, t):                                                                  # distance of each point to its own triangle
    e0, e1, v = t[:, 1]-t[:, 0], t[:, 2]-t[:, 0], p-t[:, 0]; d00, d01, d11, d20, d21 = [(x*y).sum(1) for x, y in ((e0, e0), (e0, e1), (e1, e1), (v, e0), (v, e1))]; n = d00*d11-d01**2; n = np.where(n == 0, 1e-300, n); s = (d11*d20-d01*d21)/n; r = (d00*d21-d01*d20)/n
    q = np.where(((s >= 0) & (r >= 0) & (s+r <= 1))[:, None], np.linalg.norm(v-s[:, None]*e0-r[:, None]*e1, axis=1)[:, None], np.inf)[:, 0]
    for i in range(3): o, g = t[:, i], t[:, (i+1) % 3]-t[:, i]; w = np.clip(((p-o)*g).sum(1)/np.maximum((g*g).sum(1), 1e-300), 0, 1); q = np.minimum(q, np.linalg.norm(p-o-w[:, None]*g, axis=1))
    return q
def seen(p, T):
    """distance of points to a surface: first the triangles with the nearest centres, then every triangle for the points that seem more than 0.01 mm off (a long triangle has its centre far away)"""
    c = cKDTree(T.mean(1)).query(p, k=min(20, len(T)))[1]; best = np.min([to(p, T[c[:, j]]) for j in range(c.shape[1])], 0)
    for i in np.where(best > .01)[0]: best[i] = to(np.repeat(p[i:i+1], len(T), 0), T).min()
    return best
for n in ('scav', 'exhaust'):
    p, q = tri(f'{A}/case/engine/{n}.stl'), tri(f'{B}/case/engine/{n}.stl'); vol = lambda t: abs(float((t[:, 0]*np.cross(t[:, 1], t[:, 2])).sum()))/6e9; m = lambda t: np.unique(np.r_[t.reshape(-1, 3), t.mean(1)].round(4), axis=0); d = [float(seen(m(x), y).max()) for x, y in ((q, p), (p, q))]; worst = max([worst]+d)
    print(f'{n}: volume {vol(p):.6f} -> {vol(q):.6f} m3; farthest corner new to old {d[0]:.4f} mm, old to new {d[1]:.4f} mm')
i, j = [json.load(open(f'{x}/geometry_engine.json')) for x in (A, B)]; print('solids that changed:', {k: (i['solids'].get(k), v) for k, v in j['solids'].items() if i['solids'].get(k) != v} or 'none'); print('other figures that changed:', {k: (i.get(k), j[k]) for k in j if k != 'solids' and i.get(k) != j[k]} or 'none')
print('THE GAS WAY IS THE SAME' if worst < .05 else 'THE GAS WAY MOVED'); sys.exit(worst >= .05)
