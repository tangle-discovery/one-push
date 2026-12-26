"""Solids of the machine as they stand in dense/out/*.npz, and what the flow sees of them.
Millimetres, frame of dense/layout.py; cylinder at position 1 (axis X=Y=0). Same loader pattern as dense/meet.py."""
import os, sys, json, functools, numpy as np, manifold3d as m3
from shapely.geometry import Polygon, LineString
from shapely.ops import unary_union
HERE = os.path.dirname(os.path.abspath(__file__)); DENSE = os.path.join(os.path.dirname(HERE), 'dense'); OUT = os.environ.get('DENSE_OUT', DENSE+'/out')
sys.path.insert(0, DENSE)
@functools.lru_cache(None)
def sub(s): d = np.load(f'{OUT}/{s}.npz'); return d, json.loads(str(d['meta']))
def pieces(s, name, cyl=1):
    """every piece of one kind on one cylinder, standing where it stands in the machine"""
    d, M = sub(s); out = []
    for i, q in enumerate(M):
        if q['name'] != name: continue
        m = m3.Manifold(m3.Mesh(np.ascontiguousarray(d[f'v{i}'], np.float32), np.ascontiguousarray(d[f'f{i}'], np.uint32)))
        if m.status() != m3.Error.NoError: raise SystemExit(f'{s}.{name} is not a closed solid')
        for w in np.where((d['part'] == i) & (d['cyl'] == cyl))[0]: out.append(m.transform(d['T'][w].astype(float)[:3, :4]))
    if not out: raise SystemExit(f'no piece {s}.{name} on cylinder {cyl}: the machine changed, change flow/geometry.py')
    return out
def section(solids, a):
    """the solids cut by the half plane at angle a (degrees) through the axis, as one shapely shape in (r, z)"""
    P = []
    for s in solids:
        cs = s.rotate((0, 0, -a)).rotate((-90, 0, 0)).slice(0.01)       # (x, y, z) -> (x, z, -y)
        ps = [Polygon(p) for p in cs.to_polygons()]; ps = [p.buffer(0) for p in ps]
        ps.sort(key=lambda p: -p.area); acc = None
        for p in ps: acc = p if acc is None else acc.symmetric_difference(p)          # holes come as separate loops
        if acc is not None: P.append(acc)
    return unary_union(P)
def ray(shape, r, z0, z1): 
    """z of all crossings of the vertical line at r"""
    g = shape.intersection(LineString([(r, z0), (r, z1)])); return ends(g, 1)
def rayh(shape, z, r0, r1): g = shape.intersection(LineString([(r0, z), (r1, z)])); return ends(g, 0)
def ends(g, k):
    if g.is_empty: return np.array([])
    gs = getattr(g, 'geoms', [g]); return np.array(sorted(c[k] for q in gs for c in q.coords))
