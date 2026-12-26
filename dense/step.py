"""STEP files of the dense machine: step/NAME.step.zip, one for each subsystem, and step/engine_main_parts.step.zip with the whole machine without its small things.
  . ~/shop/env.sh; python dense/step.py [NAMES] [--whole] [--min 900] [--check] [--out dir]
WHAT THEY ARE. The builders' solids are closed triangle meshes, and so are these: AP242 'tessellated solids' (ISO 10303-242), every kind stored once, every piece an instance with its own place, grouped by cylinder. They measure, section, place and count in a CAD system.
They are NOT exact boundary models: no cylinder or plane that a CAM system could pick up, holes are many-sided. Exact solids of the older, plainer model are in cad/out/. Coordinates are rounded to 0.01 mm. A few long pipes and cables lose detail: kinds over --most triangles are simplified within 0.3 mm.
Written as plain text here (Part 21), because OCCT needs minutes and gigabytes for it; --check reads the file back with OCCT and compares count, box and volume."""
import sys, os, re, json, time, argparse, zipfile, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from collections import defaultdict
from layout import *
import real
from parts import MAT, words, HERE, npz
ROOT = os.path.dirname(HERE); COL = eval(re.search(r'^COL = (dict\(.*\))$', open(HERE+'/bl.py').read(), re.M).group(1))
num = lambda x: (lambda t: t+'.' if '.' not in t else t.rstrip('0') if t.rstrip('0')[-1] != '.' else t.rstrip('0'))(f'{x:.2f}'.replace('-0.00', '0.00'))
dirn = lambda x: (f'{x:.7f}'.rstrip('0') if '.' in f'{x:.7f}' else f'{x}.').replace('-0.', '-0.') if abs(x) > 5e-8 else '0.'
txt = lambda s: re.sub(r"[^\x20-\x7e]", ' ', str(s)).replace('\\', '\\\\').replace("'", "''")
class File:
    def __init__(s, title): s.L = []; s.n = 0; s.title = title
    def add(s, t): s.n += 1; s.L.append(f'#{s.n}={t};'); return s.n
def slim(v, f, most, steps=(.1, .2, .3)):
    if len(f) <= most: return v, f
    from check import manifold
    m = manifold(np.ascontiguousarray(v, np.float32), np.ascontiguousarray(f, np.uint32))
    if m is None: return v, f
    for t in steps:
        g = m.simplify(t).to_mesh(); V, F = np.asarray(g.vert_properties)[:, :3], np.asarray(g.tri_verts)
        if 0 < len(F) < len(f) and len(F) <= most: break
    return (V, F) if 0 < len(F) < len(f) else (v, f)
def build(D, title, note, most, steps=(.1, .2, .3)):
    """D: [(subsystem, kinds [(name, material, v, f, note)], pieces [(kind, T, cyl)])]"""
    o = File(title); A = o.add
    ac = A("APPLICATION_CONTEXT('Managed model based 3d engineering')"); A(f"APPLICATION_PROTOCOL_DEFINITION('international standard','ap242_managed_model_based_3d_engineering',2013,#{ac})"); pc = A(f"PRODUCT_CONTEXT('',#{ac},'mechanical')"); dc = A(f"PRODUCT_DEFINITION_CONTEXT('part definition',#{ac},'design')")
    mm = A('(LENGTH_UNIT()NAMED_UNIT(*)SI_UNIT(.MILLI.,.METRE.))'); rad = A('(NAMED_UNIT(*)PLANE_ANGLE_UNIT()SI_UNIT($,.RADIAN.))'); sr = A('(NAMED_UNIT(*)SI_UNIT($,.STERADIAN.)SOLID_ANGLE_UNIT())'); un = A(f"UNCERTAINTY_MEASURE_WITH_UNIT(LENGTH_MEASURE(0.01),#{mm},'distance_accuracy_value','confusion accuracy')")
    cx = A(f"(GEOMETRIC_REPRESENTATION_CONTEXT(3)GLOBAL_UNCERTAINTY_ASSIGNED_CONTEXT((#{un}))GLOBAL_UNIT_ASSIGNED_CONTEXT((#{mm},#{rad},#{sr}))REPRESENTATION_CONTEXT('Context #1','3D Context with UNIT and UNCERTAINTY'))")
    pts, dirs = {}, {}
    def pt(p): k = tuple(num(x) for x in p); pts[k] = pts.get(k) or A(f"CARTESIAN_POINT('',({','.join(k)}))"); return pts[k]
    def dr(p): k = tuple(dirn(x) for x in p); dirs[k] = dirs.get(k) or A(f"DIRECTION('',({','.join(k)}))"); return dirs[k]
    ax = {}
    def axis(T): k = pt(T[:3, 3]), dr(T[:3, 2]), dr(T[:3, 0]); ax[k] = ax.get(k) or A(f"AXIS2_PLACEMENT_3D('',#{k[0]},#{k[1]},#{k[2]})"); return ax[k]
    zero = axis(np.eye(4)); cat = []
    def product(name, desc, ident=None): p = A(f"PRODUCT('{txt(ident or name)}','{txt(name)}','{txt(desc)}',(#{pc}))"); cat.append(p); q = A(f"PRODUCT_DEFINITION_FORMATION('','',#{p})"); d = A(f"PRODUCT_DEFINITION('design','',#{q},#{dc})"); return d, A(f"PRODUCT_DEFINITION_SHAPE('','',#{d})")
    def assembly(name, desc, kids):
        """kids: [(instance name, T, definition, shape representation)]"""
        d, s = product(name, desc); P = [axis(T) for _, T, _, _ in kids]; r = A(f"SHAPE_REPRESENTATION('{txt(name)}',({','.join(f'#{x}' for x in dict.fromkeys([zero]+P))}),#{cx})"); A(f'SHAPE_DEFINITION_REPRESENTATION(#{s},#{r})')
        for i, ((n, T, kd, kr), a) in enumerate(zip(kids, P)):
            t = A(f"ITEM_DEFINED_TRANSFORMATION('','',#{zero},#{a})"); rr = A(f"(REPRESENTATION_RELATIONSHIP('','',#{kr},#{r})REPRESENTATION_RELATIONSHIP_WITH_TRANSFORMATION(#{t})SHAPE_REPRESENTATION_RELATIONSHIP())"); u = A(f"NEXT_ASSEMBLY_USAGE_OCCURRENCE('{i+1}','{txt(n)}','',#{d},#{kd},$)"); z = A(f"PRODUCT_DEFINITION_SHAPE('','',#{u})"); A(f'CONTEXT_DEPENDENT_SHAPE_REPRESENTATION(#{rr},#{z})')
        return d, r
    col, styled, tops = {}, [], []
    def colour(m):
        if m not in col:
            c = COL.get(m, (.6, .6, .6)); c = c[:3] if isinstance(c, (tuple, list)) and not isinstance(c[0], (tuple, list)) else (.6, .6, .6); k = A(f"COLOUR_RGB('{m}',{','.join(num(min(1, max(0, float(x)**.4545))) for x in c)})"); f = A(f"FILL_AREA_STYLE_COLOUR('',#{k})"); f = A(f"FILL_AREA_STYLE('',(#{f}))"); f = A(f'SURFACE_STYLE_FILL_AREA(#{f})'); f = A(f"SURFACE_SIDE_STYLE('',(#{f}))"); f = A(f'SURFACE_STYLE_USAGE(.BOTH.,#{f})'); col[m] = A(f'PRESENTATION_STYLE_ASSIGNMENT((#{f}))')
        return col[m]
    for sub, K, I in D:
        R = {}; used = {k for k, _, _ in I}
        for i, (name, m, v, f, nt) in enumerate(K):
            if i not in used: continue
            v, f = slim(v, f, most, steps); u, j = np.unique(np.round(v.astype(float), 2), axis=0, return_inverse=True); f = j.reshape(-1)[f]; f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 2] != f[:, 0])]
            c = A(f"COORDINATES_LIST('',{len(u)},({','.join('('+','.join(map(num, p))+')' for p in u.tolist())}))"); t = A(f"TRIANGULATED_FACE('',#{c},{len(u)},(),$,(),({','.join('(%d,%d,%d)' % (a+1, b+1, e+1) for a, b, e in f.tolist())}))")
            ts = A(f"TESSELLATED_SOLID('{txt(words(name))}',(#{t}),$)"); w, rho = MAT.get(m, (m, 7.85)); d, s = product(words(name), f'{w}, {rho} g/cm3 assumed'+(f'. {nt}' if nt else ''), f'{sub}.{name}'); r = A(f"SHAPE_REPRESENTATION('',(#{zero}),#{cx})"); A(f'SHAPE_DEFINITION_REPRESENTATION(#{s},#{r})'); q = A(f"TESSELLATED_SHAPE_REPRESENTATION('',(#{ts}),#{cx})"); A(f"SHAPE_REPRESENTATION_RELATIONSHIP('','',#{r},#{q})")
            styled.append(A(f"STYLED_ITEM('',(#{colour(m)}),#{ts})")); R[i] = d, r
        G = defaultdict(list)
        for k, T, c in I: G[c].append((words(K[k][0]), T, *R[k]))
        if len(G) > 1: kids = [(n, np.eye(4), *assembly(n, '', G[c])) for c in sorted(G) for n in [f'{sub}, cylinder {c}' if c else f'{sub}, common parts']]
        else: kids = next(iter(G.values()))
        tops.append((sub, np.eye(4), *(assembly(sub if len(D) > 1 else title, note, kids))))
    if len(D) > 1: assembly(title, note, tops)
    A(f"PRODUCT_RELATED_PRODUCT_CATEGORY('part',$,({','.join(f'#{p}' for p in cat)}))"); A(f"MECHANICAL_DESIGN_GEOMETRIC_PRESENTATION_REPRESENTATION('',({','.join(f'#{x}' for x in styled)}),#{cx})")
    head = f"ISO-10303-21;\nHEADER;\nFILE_DESCRIPTION(('{txt(title)}','{txt(note)}'),'2;1');\nFILE_NAME('{txt(title)}','{time.strftime('%Y-%m-%dT%H:%M:%S', time.gmtime())}',(''),(''),'dense/step.py','','');\nFILE_SCHEMA(('AP242_MANAGED_MODEL_BASED_3D_ENGINEERING_MIM_LF {{ 1 0 10303 442 1 1 4 }}'));\nENDSEC;\nDATA;\n"
    return head+'\n'.join(o.L)+'\nENDSEC;\nEND-ISO-10303-21;\n'
def outward(v, f):
    a, b, c = (v[f[:, k]].astype(float)-v.mean(0) for k in range(3)); return f if (a*np.cross(b, c)).sum() >= 0 else f[:, ::-1]
def load(s, least=0):
    d = real.load(s, os.path.dirname(npz(s))); K = [(q['name'], q['material'], d[f'v{i}'], outward(d[f'v{i}'], d[f'f{i}']), q.get('note', '')) for i, q in enumerate(json.loads(str(d['meta'])))]; T = d['T'].astype(float); big = np.array([(k[2].max(0)-k[2].min(0)).max() >= least for k in K]); I = []; mir = {}
    for k, t, c in zip(d['part'], T, d['cyl']):
        k = int(k)
        if not big[k]: continue
        if np.linalg.det(t[:3, :3]) < 0:                                               # a mirrored copy is a kind of its own: STEP can only turn and shift
            if k not in mir: n, m, v, f, nt = K[k]; mir[k] = len(K); K.append((n+'_mirrored', m, v*(-1, 1, 1), f[:, ::-1], nt))
            t = t.copy(); t[:3, 0] *= -1; k = mir[k]
        I.append((k, t, int(c)))
    return s, K, I
def check(path, D):
    from OCP.STEPCAFControl import STEPCAFControl_Reader; from OCP.TDocStd import TDocStd_Document; from OCP.TCollection import TCollection_ExtendedString as X; from OCP.XCAFApp import XCAFApp_Application; from OCP.XCAFDoc import XCAFDoc_DocumentTool; from OCP.collections import Sequence_TDF_Label; from OCP.TopExp import TopExp_Explorer; from OCP.TopAbs import TopAbs_FACE; from OCP.BRep import BRep_Tool; from OCP.TopLoc import TopLoc_Location
    from OCP.TopoDS import TopoDS; doc = TDocStd_Document(X('MDTV-XCAF')); XCAFApp_Application.GetApplication_s().NewDocument(X('MDTV-XCAF'), doc); r = STEPCAFControl_Reader(); r.SetNameMode(True); r.SetColorMode(True); ok = r.ReadFile(path); r.Transfer(doc); st = XCAFDoc_DocumentTool.ShapeTool_s(doc.Main()); q = Sequence_TDF_Label(); st.GetFreeShapes(q); n = tri = 0; vol = 0.; lo, hi = np.full(3, 1e9), np.full(3, -1e9); seen = {}
    for i in range(1, q.Length()+1):
        e = TopExp_Explorer(st.GetShape_s(q.Value(i)), TopAbs_FACE)
        while e.More():
            loc = TopLoc_Location(); f = TopoDS.Face(e.Current()); t = BRep_Tool.Triangulation_s(f, loc)
            if t is not None:
                ts = f.TShape(); h = id(ts)
                if h not in seen: V = np.array([[p.X(), p.Y(), p.Z()] for p in (t.Node(a) for a in range(1, t.NbNodes()+1))]); F = np.array([t.Triangle(a).Get() for a in range(1, t.NbTriangles()+1)])-1; a, b, c = (V[F[:, k]]-V.mean(0) for k in range(3)); seen[h] = V.min(0), V.max(0), len(F), float((a*np.cross(b, c)).sum()/6), ts
                a, b, m, u, _ = seen[h]; tr = loc.Transformation(); M = np.array([[tr.Value(x, y) for y in range(1, 5)] for x in range(1, 4)]); C = np.array([[x, y, z, 1] for x in (a[0], b[0]) for y in (a[1], b[1]) for z in (a[2], b[2])])@M.T; lo, hi = np.minimum(lo, C.min(0)), np.maximum(hi, C.max(0)); n += 1; tri += m; vol += u
            e.Next()
    l2, h2, v2, n2 = np.full(3, 1e9), np.full(3, -1e9), 0, 0
    from parts import volume
    for _, K, I in D:
        S = {}
        for k, T, _ in I:
            if k not in S: v = K[k][2]; a, b = v.min(0), v.max(0); S[k] = np.array([[x, y, z, 1] for x in (a[0], b[0]) for y in (a[1], b[1]) for z in (a[2], b[2])], float), volume(v, K[k][3])
            C = S[k][0]@T[:3].T; l2, h2 = np.minimum(l2, C.min(0)), np.maximum(h2, C.max(0)); v2 += S[k][1]; n2 += 1
    print(f'   read back by OCCT: {ok}, {n} pieces of {n2}, volume {vol/1e9:.4f} of {v2/1e9:.4f} m3, box off by {max(abs(lo-l2).max(), abs(hi-h2).max()):.3f} mm'); return n == n2
if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('names', nargs='*'); p.add_argument('--whole', action='store_true'); p.add_argument('--min', type=float, default=900); p.add_argument('--most', type=int, default=20000); p.add_argument('--check', action='store_true'); p.add_argument('--out', default=ROOT+'/step'); a = p.parse_args(); os.makedirs(a.out, exist_ok=True); sys.path.insert(0, HERE)
    jobs = [(s, 0) for s in a.names or ([] if a.whole else [q for q in SUBS if os.path.exists(npz(q))])]+([('engine_main_parts', a.min)] if a.whole else [])
    for s, least in jobs:
        t = time.time(); D = [load(s)] if not least else [load(q, least) for q in SUBS if q not in ('gallery', 'wiring') and os.path.exists(npz(q))]
        note = 'Study model, not from the maker. Tessellated solids (closed triangle meshes), not exact surfaces. Millimetres; X across towards the turbochargers, Y along the shaft from cylinder 1 at the driving end, Z up from the shaft axis; piston positions at cylinder 1 = 352 degrees after top dead centre'+(f'. Only parts at least {least:g} mm long; galleries and wiring left out; shapes simplified by up to 3 mm, small holes may be missing' if least else '')
        x = build(D, s if not least else 'RT-flex96C 14 cylinders, main parts', note, *((a.most,) if not least else (450, (.5, 1.5, 3.)))); f = f'{a.out}/{s}.step'
        with zipfile.ZipFile(f+'.zip.tmp', 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z: z.writestr(f'{s}.step', x)
        os.replace(f+'.zip.tmp', f+'.zip'); print(f'{s}: {sum(len(d[2]) for d in D)} pieces of {sum(len({k for k, _, _ in d[2]}) for d in D)} kinds, {len(x)/1e6:.1f} MB, zipped {os.path.getsize(f+".zip")/1e6:.1f} MB, {time.time()-t:.0f} s', flush=True)
        if a.check: g = os.path.join(tempfile.mkdtemp(), s+'.step'); open(g, 'w').write(x); check(g, D); os.remove(g)
