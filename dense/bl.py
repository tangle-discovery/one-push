"""Loads out/NAME.npz into Blender (metres), linked meshes, one object per piece.  from bl import load, plain_materials
Builders look at their work in the workshop frame, which is the mirror image of the engine (real.py). Every picture for others is loaded with true=True and so turned to the maker's frame."""
import bpy, json, math, os
import numpy as np
from mathutils import Matrix
import real
COUSIN = None                     # materials.cousin: the closer cousin of a material by the name of the piece
PREP = None                       # set to materials.prepare when the rich materials are used
HERE = os.path.dirname(os.path.abspath(__file__))
def mesh(name, v, f, m, angle=32):
    me = bpy.data.meshes.new(name); nf = len(f); me.vertices.add(len(v)); me.vertices.foreach_set('co', (v/1000).astype(np.float32).ravel()); me.loops.add(nf*3); me.loops.foreach_set('vertex_index', f.astype(np.int32).ravel()); me.polygons.add(nf); me.polygons.foreach_set('loop_start', np.arange(0, nf*3, 3, dtype=np.int32)); me.polygons.foreach_set('loop_total', np.full(nf, 3, np.int32)); me.update(calc_edges=True)
    n = np.empty(nf*3, np.float32); me.polygons.foreach_get('normal', n); n = n.reshape(-1, 3); e = np.empty(nf*3, np.int32); me.loops.foreach_get('edge_index', e); fi = np.repeat(np.arange(nf), 3); o = np.argsort(e, kind='stable'); e, fi = e[o], fi[o]; first = np.r_[True, e[1:] != e[:-1]]; a = np.zeros(len(me.edges), np.int32); b = np.full(len(me.edges), -1, np.int32); a[e[first]] = fi[first]; b[e[~first]] = fi[~first]
    ar = np.empty(nf, np.float32); me.polygons.foreach_get('area', ar); q = (n[a]*n[b]).sum(1); lo, hi = np.minimum(ar[a], ar[b]), np.maximum(ar[a], ar[b])
    sharp = (b < 0) | (q < math.cos(math.radians(angle))) | (q < math.cos(math.radians(1.5))) & (hi > 80*lo);                  # a sliver beside a large flat face must not tilt its light
    at = me.attributes.new('sharp_edge', 'BOOLEAN', 'EDGE'); at.data.foreach_set('value', sharp); me.polygons.foreach_set('use_smooth', np.ones(nf, bool)); me.materials.append(m); return me
def skins(me, d, i, q, material):
    """faces a cutter has touched: m{i} gives each triangle a number, 0 the part's own skin, k the material meta['faces'][k-1] (kit.machined)"""
    if f'm{i}' not in d or not q.get('faces'): return
    m = d[f'm{i}'].astype(np.int32)
    if len(m) != len(me.polygons) or m.max(initial=0) > len(q['faces']): print('SKIN DOES NOT FIT', me.name); return
    for x in q['faces']: me.materials.append(material(COUSIN(me.name, x) if COUSIN else x))
    me.polygons.foreach_set('material_index', m)
def shape(d, i, true):
    v, f = d[f'v{i}'], d[f'f{i}']; return (v*np.array((1, -1, 1), np.float32), f[:, ::-1]) if true else (v, f)
def load(names, material, keep=None, move=None, folder=None, true=False):
    """names: subsystems. material(name) -> bpy material. keep(sub, part, cyl, T) -> bool. move(sub, part, cyl, T) -> 3 mm offset or None. Returns {sub: [objects]}"""
    R = {}
    for s in names:
        p = f'{folder or HERE+"/out"}/{s}.npz'
        if not os.path.exists(p): print('MISSING', s); continue
        d = np.load(p); meta = json.loads(str(d['meta'])); me = {}; col = bpy.data.collections.new(s); R[s] = []                 # linked to the scene only when full: linking piece by piece is many times slower
        for i, T, c in zip(d['part'], d['T'], d['cyl']):
            q = meta[i]
            if keep and not keep(s, q['name'], int(c), T): continue
            if i not in me:
                v_, f_ = shape(d, i, true); me[i] = mesh(f"{s}.{q['name']}", v_, f_, material(q['material']))
                if PREP: PREP(me[i])
                skins(me[i], d, i, q, material)
            o = bpy.data.objects.new(me[i].name, me[i]); W = T.astype(float).copy()
            if move is not None: k = move(s, q['name'], int(c), T); W[:3, 3] += k if k is not None else 0
            if true: W = real.turn(W)
            W[:3, 3] /= 1000; o.matrix_world = Matrix(W.tolist()); col.objects.link(o); R[s].append(o)
        bpy.context.scene.collection.children.link(col); print('LOADED', s, len(R[s]), 'pieces', len(me), 'kinds')
    return R
BODY = {}
def _body(key):
    if key not in BODY: BODY[key] = bpy.data.objects.new(f'body {len(BODY)}', None); bpy.context.scene.collection.objects.link(BODY[key])
    return BODY[key]
def _instancer(proto):
    """geometry nodes: one copy of `proto` at every point, turned by the point's own rotation"""
    g = bpy.data.node_groups.new('inst', 'GeometryNodeTree'); g.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry'); g.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry'); N = g.nodes.new
    i, o, p, ob, at, eu = N('NodeGroupInput'), N('NodeGroupOutput'), N('GeometryNodeInstanceOnPoints'), N('GeometryNodeObjectInfo'), N('GeometryNodeInputNamedAttribute'), N('FunctionNodeEulerToRotation')
    ob.inputs[0].default_value = proto; ob.inputs['As Instance'].default_value = True; at.data_type = 'FLOAT_VECTOR'; at.inputs['Name'].default_value = 'eul'; L = g.links.new
    L(i.outputs[0], p.inputs['Points']); L(ob.outputs['Geometry'], p.inputs['Instance']); L(at.outputs[0], eu.inputs[0]); L(eu.outputs[0], p.inputs['Rotation']); L(p.outputs[0], o.inputs[0]); return g
def load_fast(names, material, keep=None, move=None, folder=None, true=False, body=None):
    """as load, some thirty times faster for thousands of bolts: every kind is one instancer object. Returns {sub: [instancer objects]}; each piece still has its own Object Info random. keep and move speak of the workshop frame, also when true=True.
    body(sub, piece numbers, names, cyl, T) -> one key per piece: pieces with the same key are hung on one empty (BODY[key]) that a film can move; None stands still"""
    R = {}
    for s in names:
        p = f'{folder or HERE+"/out"}/{s}.npz'
        if not os.path.exists(p): print('MISSING', s); continue
        d = np.load(p); meta = json.loads(str(d['meta'])); part, TT, cy = d['part'], d['T'].astype(float), d['cyl']; col = bpy.data.collections.new(s); hid = bpy.data.collections.new(s+'_proto'); R[s] = []; n = 0
        KEY = body(s, np.arange(len(part)), [meta[i]['name'] for i in part], cy, TT) if body else None
        for i, m in enumerate(meta):
            q = np.nonzero(part == i)[0]
            if keep: q = np.array([k for k in q if keep(s, m['name'], int(cy[k]), TT[k])], int)
            if not len(q): continue
            v_, f_ = shape(d, i, true); me = mesh(f"{s}.{m['name']}", v_, f_, material(m['material'])); W = TT[q].copy(); n += len(q)
            if PREP: PREP(me)
            skins(me, d, i, m, material)
            if move is not None: W[:, :3, 3] += np.array([(lambda k: k if k is not None else (0, 0, 0))(move(s, m['name'], int(cy[k]), TT[k])) for k in q])
            if true: W = real.turn(W)
            W[:, :3, 3] /= 1000; A = W[:, :3, :3]
            sets = [(None, np.arange(len(q)))]
            if KEY is not None:
                by = {}
                for a, k in enumerate(q): by.setdefault(KEY[k], []).append(a)
                sets = [(k, np.array(v)) for k, v in by.items()]
            pr = None
            for key, sel in sets:
                Ws, As = W[sel], A[sel]; up = _body(key) if key is not None else None
                if len(sel) < 4 or (np.linalg.det(As) < 0).any() or not np.allclose(np.einsum('nij,nkj->nik', As, As), np.eye(3), atol=1e-3):
                    for w in Ws: o = bpy.data.objects.new(me.name, me); o.parent = up; o.matrix_basis = Matrix(w.tolist()); col.objects.link(o); R[s].append(o)
                    continue
                if pr is None: pr = bpy.data.objects.new(me.name, me); hid.objects.link(pr); ng = _instancer(pr)
                pt = bpy.data.meshes.new(me.name+'.at'); pt.vertices.add(len(sel)); pt.vertices.foreach_set('co', Ws[:, :3, 3].astype(np.float32).ravel())
                sy = np.hypot(As[:, 0, 0], As[:, 1, 0]); g = sy < 1e-6; e = np.c_[np.where(g, np.arctan2(-As[:, 1, 2], As[:, 1, 1]), np.arctan2(As[:, 2, 1], As[:, 2, 2])), np.arctan2(-As[:, 2, 0], sy), np.where(g, 0, np.arctan2(As[:, 1, 0], As[:, 0, 0]))]
                a = pt.attributes.new('eul', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', e.astype(np.float32).ravel()); o = bpy.data.objects.new(me.name+'.all', pt); o.parent = up; o.modifiers.new('inst', 'NODES').node_group = ng; col.objects.link(o); R[s].append(o)
        S = bpy.context.scene; S.collection.children.link(col); S.collection.children.link(hid)
        for o in hid.objects: o.hide_render = True; o.hide_viewport = True
        print('LOADED', s, n, 'pieces', len(meta), 'kinds')
    return R
COL = dict(cutface_red=(.50,.05,.03,.45,0), cutface_steel=(.62,.62,.61,.3,1), cast=(.20,.20,.19,.55,.7), cast_paint=(.40,.44,.40,.38,0), paint_grey=(.42,.44,.44,.35,0), paint_green=(.13,.28,.21,.35,0), paint_cream=(.62,.58,.47,.35,0), paint_red=(.45,.04,.03,.35,0), paint_yellow=(.75,.45,.03,.35,0), paint_white=(.75,.75,.72,.35,0), turned=(.62,.61,.59,.25,1), ground=(.70,.70,.69,.12,1), chrome=(.8,.8,.8,.05,1), forged=(.28,.27,.26,.42,.9), steel=(.45,.45,.45,.38,1), stainless=(.66,.66,.65,.25,1), galv=(.52,.54,.55,.45,.9), black_bolt=(.06,.06,.065,.4,.8), zinc_bolt=(.60,.59,.53,.3,1), brass=(.72,.50,.18,.25,1), bronze=(.55,.33,.15,.3,1), copper=(.80,.38,.22,.25,1), white_metal=(.70,.70,.69,.3,1), rubber=(.02,.02,.02,.6,0), gasket=(.10,.11,.09,.7,0), cladding=(.70,.71,.72,.3,1), lagging=(.62,.60,.54,.8,0), glass=(.75,.85,.85,.05,0), dial=(.9,.9,.87,.4,0), plate_text=(.55,.5,.35,.35,1), cable_black=(.03,.03,.03,.5,0), cable_grey=(.3,.3,.3,.5,0), hose=(.35,.35,.36,.4,.8), plastic_red=(.6,.03,.02,.3,0), plastic_black=(.03,.03,.03,.35,0), lamp_glow=(1,.93,.8,.4,0), hot_steel=(.30,.20,.16,.4,.9), oil=(.25,.15,.04,.05,0))
try:
    from materials import get as rich, prepare
except Exception as e: print('no rich materials', e); rich = prepare = None
_m = {}
def plain_materials(n):
    if n not in _m:
        m = _m[n] = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; r, g, bl, ro, me = COL.get(n, (1, 0, 1, .5, 0)); b.inputs['Base Color'].default_value = (r, g, bl, 1); b.inputs['Roughness'].default_value = ro; b.inputs['Metallic'].default_value = me
        if n == 'lamp_glow': b.inputs['Emission Color'].default_value = (r, g, bl, 1); b.inputs['Emission Strength'].default_value = 6
    return _m[n]
