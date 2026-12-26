"""Broken edges. No worked or cast part has a knife edge: after the last tool a file or a small cutter goes along every outer corner.
breaker(body, c) cuts a flat of c mm (45 degrees between square faces) along every outer edge of a solid that turns by 50 degrees or more; along narrow lands the flat shrinks to a quarter of the land, below .25 mm it is left out.
broken(s, {'name or regex': c}, skip) does it to finished kinds of a Sub, called between s.drill() and s.save(). It only takes metal away, so it can make no new clash. Fits, seats and sealing faces that need a sharp corner go into skip."""
import re, numpy as np, manifold3d as m3
M = m3.Manifold
def _edges(v, f):
    n = np.cross(v[f[:, 1]]-v[f[:, 0]], v[f[:, 2]]-v[f[:, 0]]); a = np.linalg.norm(n, axis=1); n = n/(a[:, None]+1e-30)
    e = np.r_[f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]; t = np.tile(np.arange(len(f)), 3); k = np.sort(e, 1); o = np.lexsort((k[:, 1], k[:, 0])); k, t, e = k[o], t[o], e[o]
    i = np.flatnonzero((k[1:] == k[:-1]).all(1)); return n, a/2, e[i], t[i], t[i+1]
def _groups(n, pairs):
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    return connected_components(coo_matrix((np.ones(len(pairs)), (pairs[:, 0], pairs[:, 1])), (n, n)), directed=False)[1]
def breaker(body, c, turn=50, keep=None):
    """keep(points) -> bool array: edges whose middle it names stay as they are"""
    q = body.to_mesh(); v = np.asarray(q.vert_properties, float)[:, :3]; f = np.asarray(q.tri_verts, np.int64)
    _, first, inv = np.unique(v.round(4), axis=0, return_index=True, return_inverse=True); v = v[first]; f = inv.reshape(-1)[f]; f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 2] != f[:, 0])]
    n, a, e, t1, t2 = _edges(v, f); cs = (n[t1]*n[t2]).sum(1); L = np.linalg.norm(v[e[:, 1]]-v[e[:, 0]], axis=1); ok = L > 1e-3; e, t1, t2, cs, L = e[ok], t1[ok], t2[ok], cs[ok], L[ok]
    d = (v[e[:, 1]]-v[e[:, 0]])/L[:, None]; u1 = np.cross(n[t1], d); u2 = -np.cross(n[t2], d)       # into face 1 and into face 2, square to the edge
    smooth = cs > np.cos(np.radians(26)); g = _groups(len(f), np.c_[t1, t2][smooth]); A = np.bincount(g, a); P = np.bincount(g[t1[~smooth]], L[~smooth], len(A))+np.bincount(g[t2[~smooth]], L[~smooth], len(A)); W = 2*A/np.maximum(P, 1e-6)      # mean width of the face an edge bounds
    s = (cs < np.cos(np.radians(turn))) & ((u2*n[t1]).sum(1) < -1e-6)
    if keep is not None: s &= ~keep((v[e[:, 0]]+v[e[:, 1]])/2)
    h = np.minimum(c, np.minimum(W[g[t1]], W[g[t2]])/4); s &= h > .25; i = np.flatnonzero(s)
    if not len(i): return body
    at = {}
    for k in i: at.setdefault(e[k, 0], []).append((k, 0)); at.setdefault(e[k, 1], []).append((k, 1))
    out = np.empty((len(e), 2, 3, 3))
    tri = lambda p, k: np.array([p+u1[k]*h[k], p+u2[k]*h[k], p+(n[t1[k]]+n[t2[k]])*.25*h[k]])
    for p, w in at.items():
        T = [tri(v[p], k) for k, _ in w]
        if len(w) == 2 and w[0][1] != w[1][1] and d[w[0][0]]@d[w[1][0]] > .6 and n[t1[w[0][0]]]@n[t1[w[1][0]]] > .6: T = [(T[0]+T[1])/2]*2
        elif len(w) == 2 and w[0][1] == w[1][1] and d[w[0][0]]@d[w[1][0]] < -.6 and n[t1[w[0][0]]]@n[t2[w[1][0]]] > .6: T = [(T[0]+T[1][[1, 0, 2]])/2, (T[1]+T[0][[1, 0, 2]])/2]
        for (k, x), y in zip(w, T): out[k, x] = y
    K = [M.hull_points(out[k].reshape(-1, 3)) for k in i]; K = [x for x in K if not x.is_empty()]
    r = body-M.batch_boolean(K, m3.OpType.Add); return r
def broken(s, table, skip=(), keep=None):
    n = 0; m = 0
    for name in list(s.P):
        c = next((c for r, c in table.items() if re.fullmatch(r, name)), 0)
        if not c or any(re.fullmatch(r, name) for r in skip): continue
        v, f, mt, note = s.P[name]; b = M(m3.Mesh(np.asarray(v, np.float32), np.asarray(f, np.uint32))); V = b.volume(); r = breaker(b, c, keep=keep.get(name) if keep else None)
        if r.is_empty() or not .93*V < r.volume() <= V*1.0001: print(f'{s.name}: {name} keeps its sharp edges ({V:.0f} -> {r.volume():.0f} mm3)'); continue
        q = r.to_mesh(); s.P[name] = (np.asarray(q.vert_properties)[:, :3], np.asarray(q.tri_verts), mt, note); n += 1; m += len(q.tri_verts)-len(f)
    print(f'{s.name}: edges broken on {n} kinds, {m} triangles more')
# ---------------- bedplate, frame, shaft: every kind, the width by the part's own thickness; the same cutter, breaker()
def broken_by_size(s, skip=()):
    """edges of all parts broken, after the holes are drilled: the finer the part, the finer the chamfer"""
    import os, hashlib, fnmatch; from kit import solid; done, left = 0, []; memo = os.path.expanduser('~/scratch/edges'); os.makedirs(memo, exist_ok=True)      # finished shapes are kept there: the next build is quick
    for k, (v, f, m, note) in list(s.P.items()):
        if m in ('gasket', 'rubber', 'white_metal', 'oil', 'lamp_glow', 'plate_text', 'paint_white', 'cable_black', 'copper', 'zinc_bolt', 'black_bolt') or any(fnmatch.fnmatch(k, g) for g in ('*weld*', 'hex_*', 'nut_*', 'stud_*', '*_bolt*', '*_nut*', '*_screw*', '*grating*', '*_wire*', 'crankpin', '*journal*', '*spring*', '*washer*', *skip)): continue
        b = solid(v, f); t = 2*b.volume()/b.surface_area(); c = round(min(2, max(.4, .06*t)), 1)
        if t < 3: continue
        h = os.path.join(memo, hashlib.md5(np.asarray(v, np.float32).tobytes()+np.asarray(f, np.uint32).tobytes()+f'{c} 2'.encode()).hexdigest()+'.npz')
        if os.path.exists(h): z = np.load(h); s.P[k] = (z['v'], z['f'], m, note); done += 1; continue
        try: r = breaker(b, c); ok = r.status() == m3.Error.NoError and .93 < r.volume()/b.volume() < 1.00001 and len([q for q in r.decompose() if q.volume() > 1]) == len(b.decompose())
        except Exception: ok = False
        if not ok: left.append(k); continue
        q = r.to_mesh(); q = solid(np.asarray(q.vert_properties)[:, :3], np.asarray(q.tri_verts)).simplify(.01).to_mesh(); s.P[k] = (np.asarray(q.vert_properties, np.float32)[:, :3], np.asarray(q.tri_verts, np.uint32), m, note); done += 1; np.savez(h[:-4]+f'.{os.getpid()}.tmp.npz', v=s.P[k][0], f=s.P[k][1]); os.replace(h[:-4]+f'.{os.getpid()}.tmp.npz', h)
    print(f'{s.name}: edges broken on {done} kinds'+(f'; not on {left}' if left else ''))
