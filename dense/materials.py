"""Cycles materials at true scale (metres), found by name.  from materials import get, prepare, NAMES
get('cast_paint') -> bpy material, made once.  prepare(mesh) once per prototype: finds its lathe axis, centre and size, so that turning marks, cutter tracks, laps of sheet, gauge faces and data plates lie the right way round, and gives a piece the closer cousin of its material when its name calls for one (liner: honed; crank web: milled forging; see RULES).
Parts come without UVs: everything runs in object coordinates, shifted per instance, so that copies of one part do not wear alike; dirt also follows the world (dust on top, oil and soot under ledges).
Only what the camera sees directly gets the full shader; reflections and bounced light meet a plain one of the same colour. The browser's version of the same family is page/app/surfaces.js."""
import bpy, math, re
import numpy as np

class T:
    def __init__(s, name):
        s.m = bpy.data.materials.new(name); s.m.use_nodes = True; s.t = s.m.node_tree; s.t.nodes.clear(); s.out = s.t.nodes.new('ShaderNodeOutputMaterial'); s.c = {}
    def n(s, typ, _in=None, **kw):
        x = s.t.nodes.new('ShaderNode'+typ)
        for k, v in kw.items(): setattr(x, k, v)
        for k, v in (_in or {}).items(): s.set(x.inputs[k], v)
        return x
    def set(s, sock, v):
        if isinstance(v, bpy.types.NodeSocket): s.t.links.new(v, sock)
        elif isinstance(v, bpy.types.Node): s.t.links.new(v.outputs[0], sock)
        elif isinstance(v, tuple) and len(v) == 3 and sock.type == 'RGBA': sock.default_value = (*v, 1)
        else: sock.default_value = v
    def math(s, op, a, b=0.0, clamp=False):
        x = s.n('Math', operation=op, use_clamp=clamp); s.set(x.inputs[0], a); s.set(x.inputs[1], b); return x.outputs[0]
    def add(s, *a):
        r = a[0]
        for b in a[1:]: r = s.math('ADD', r, b)
        return r
    def mul(s, *a):
        r = a[0]
        for b in a[1:]: r = s.math('MULTIPLY', r, b)
        return r
    def sub(s, a, b): return s.math('SUBTRACT', a, b)
    def vec(s, op, a, b=None, out='Vector'):
        x = s.n('VectorMath', operation=op); s.set(x.inputs[0], a)
        if b is not None: s.set(x.inputs[1], b)
        return x.outputs[out]
    def noise(s, vec, scale, detail=3, rough=.55, stretch=(1, 1, 1), off=(0, 0, 0), dist=0):
        if stretch != (1, 1, 1) or off != (0, 0, 0): vec = s.n('Mapping', {'Vector': vec, 'Scale': stretch, 'Location': off}).outputs[0]
        return s.n('TexNoise', {'Vector': vec, 'Scale': scale, 'Detail': detail, 'Roughness': rough, 'Distortion': dist}).outputs['Fac']
    def ramp(s, f, a, b):
        return s.n('MapRange', {'Value': f, 'From Min': a, 'From Max': b}, interpolation_type='SMOOTHSTEP').outputs[0]
    def mix(s, f, a, b):
        x = s.n('Mix', data_type='RGBA'); s.set(x.inputs[0], f); s.set(x.inputs[6], a); s.set(x.inputs[7], b); return x.outputs[2]
    def bump(s, h, dist, strength=1.0, normal=None):
        x = s.n('Bump', {'Height': h, 'Distance': dist, 'Strength': strength})
        if normal is not None: s.set(x.inputs['Normal'], normal)
        return x.outputs[0]
    def attr(s, name, out='Vector'): return s.n('Attribute', attribute_type='OBJECT', attribute_name=name).outputs[out]
    # shared inputs, one node each
    def g(s, k):
        if k not in s.c:
            geo = s.c.setdefault('_geo', s.n('NewGeometry')); oi = s.c.setdefault('_oi', s.n('ObjectInfo'))
            if k == 'world': s.c[k] = geo.outputs['Position']
            if k == 'normal': s.c[k] = geo.outputs['Normal']
            if k == 'rnd': s.c[k] = oi.outputs['Random']
            if k == 'obj': s.c[k] = s.n('TexCoord').outputs['Object']
            if k == 'co': s.c[k] = s.vec('ADD', s.g('obj'), s.n('CombineXYZ', {'X': s.mul(s.g('rnd'), 61.7), 'Y': s.mul(s.g('rnd'), 23.3), 'Z': s.mul(s.g('rnd'), 97.1)}).outputs[0])
            if k == 'up': s.c[k] = s.n('SeparateXYZ', {'Vector': s.g('normal')}).outputs[2]
        return s.c[k]

def lathe(t):
    """axial distance, radius (m), tangent, radius vector and axis, about the axis prepare() found"""
    if '_lathe' not in t.c:
        a = t.attr('lathe_a'); d = t.vec('SUBTRACT', t.g('obj'), t.attr('lathe_c')); ax = t.vec('DOT_PRODUCT', d, a, 'Value'); sc = t.n('VectorMath', operation='SCALE'); t.set(sc.inputs[0], a); t.set(sc.inputs['Scale'], ax); rv = t.vec('SUBTRACT', d, sc.outputs[0]); r = t.vec('LENGTH', rv, None, 'Value'); tan = t.vec('CROSS_PRODUCT', a, rv)
        tan = t.n('VectorTransform', {'Vector': tan}, vector_type='VECTOR', convert_from='OBJECT', convert_to='WORLD').outputs[0]; t.c['_lathe'] = ax, r, t.vec('NORMALIZE', tan), rv, a
    return t.c['_lathe']
def isround(t): return t.attr('lathe_q', 'Fac')                       # 1 on a turned part, 0 on a plate or a block
def angle(t):
    """the way round a turned part, radians, -pi .. pi"""
    if '_ang' not in t.c: rv = lathe(t)[3]; t.c['_ang'] = t.math('ARCTAN2', t.vec('DOT_PRODUCT', rv, t.attr('lat_u'), 'Value'), t.vec('DOT_PRODUCT', rv, t.attr('lat_v'), 'Value'))
    return t.c['_ang']
def planar(t):
    """two coordinates in the plane of a flat face, by the way it looks: u along the longer of its two directions as a rule"""
    if '_uv' not in t.c:
        n = t.n('SeparateXYZ', {'Vector': t.vec('ABSOLUTE', t.n('TexCoord').outputs['Normal'])}).outputs; p = t.n('SeparateXYZ', {'Vector': t.vec('SUBTRACT', t.g('obj'), t.attr('lathe_c'))}).outputs
        ix = t.mul(t.math('GREATER_THAN', n[0], n[1]), t.math('GREATER_THAN', n[0], n[2])); iz = t.mul(t.math('GREATER_THAN', n[2], n[1]), t.sub(1.0, ix)); iy = t.sub(t.sub(1.0, ix), iz)
        t.c['_uv'] = t.add(t.mul(ix, p[1]), t.mul(t.sub(1.0, ix), p[0])), t.add(t.mul(t.sub(1.0, iz), p[2]), t.mul(iz, p[1]))
    return t.c['_uv']
def line(t, w, scale, detail=1, rough=.6):
    """noise that changes along one number only: rings, strokes, streaks"""
    return t.n('TexNoise', {'W': w, 'Scale': scale, 'Detail': detail, 'Roughness': rough}, noise_dimensions='1D').outputs['Fac']
def milled(t):
    """the track of a face cutter: arcs lying side by side in passes, each pass its own grey. -> fine marks 0..1, tone of the pass 0..1"""
    if '_mill' not in t.c:
        u, v = planar(t); w = t.math('MINIMUM', .17, t.math('MAXIMUM', .014, t.mul(t.attr('size', 'Fac'), .24))); q = t.math('DIVIDE', v, w); i = t.math('FLOOR', q); dv = t.sub(t.sub(q, i), .5); arc = t.math('SQRT', t.sub(.36, t.mul(dv, dv))); s = t.add(t.math('DIVIDE', u, w), arc, t.mul(i, 7.3))
        tone = t.n('TexWhiteNoise', {'W': t.add(i, t.mul(t.g('rnd'), 91.))}, noise_dimensions='1D').outputs[0]; t.c['_mill'] = t.add(t.mul(line(t, s, 62., 2, .7), .65), t.mul(line(t, s, 9., 1), .35)), t.add(t.mul(tone, .12), t.mul(line(t, s, 1.6, 1), .23), t.mul(line(t, s, 7.5, 2, .65), .65))
    return t.c['_mill']
def edges(t, r, samples=4):
    """rounded normal from the bevel shader, and 0..1 where a corner is. On turned parts the facets are taken out: the normal is the true one of the round"""
    n = t.g('normal'); b = t.n('Bevel', {'Radius': r}, samples=samples).outputs[0]; t.c['_near'] = dot = t.vec('DOT_PRODUCT', b, n, 'Value'); e = t.ramp(dot, .996, .90)
    rw = t.vec('NORMALIZE', t.n('VectorTransform', {'Vector': lathe(t)[3]}, vector_type='NORMAL', convert_from='OBJECT', convert_to='WORLD').outputs[0]); d = t.vec('DOT_PRODUCT', rw, n, 'Value'); k = t.mul(isround(t), t.ramp(t.math('ABSOLUTE', d), .984, .995), t.sub(1.0, e)); s = t.n('VectorMath', operation='SCALE'); t.set(s.inputs[0], rw); t.set(s.inputs['Scale'], t.math('SIGN', d))
    m = t.n('Mix', data_type='VECTOR'); t.set(m.inputs[0], k); t.set(m.inputs[4], b); t.set(m.inputs[5], s.outputs[0]); return t.vec('NORMALIZE', m.outputs[1]), e
def roundn(t):
    """the plain normal; on turned parts the true one of the round, so that facets do not show"""
    n = t.g('normal'); rw = t.vec('NORMALIZE', t.n('VectorTransform', {'Vector': lathe(t)[3]}, vector_type='NORMAL', convert_from='OBJECT', convert_to='WORLD').outputs[0]); d = t.vec('DOT_PRODUCT', rw, n, 'Value'); s = t.n('VectorMath', operation='SCALE'); t.set(s.inputs[0], rw); t.set(s.inputs['Scale'], t.math('SIGN', d)); m = t.n('Mix', data_type='VECTOR'); t.set(m.inputs[0], t.mul(isround(t), t.ramp(t.math('ABSOLUTE', d), .984, .995))); t.set(m.inputs[4], n); t.set(m.inputs[5], s.outputs[0]); return t.vec('NORMALIZE', m.outputs[1])
def crevice(t, dist, samples=4):
    t.c['_ao'] = ao = t.n('AmbientOcclusion', {'Distance': dist}, samples=samples).outputs['AO']; return t.ramp(ao, .80, .22)
def ledge(t, dist=.20, samples=3):
    """1 on a wall just below something that sticks out: where oil creeps out and runs"""
    s = t.vec('NORMALIZE', t.vec('ADD', t.g('normal'), (0, 0, 1.5))); return t.ramp(t.n('AmbientOcclusion', {'Distance': dist, 'Normal': s}, samples=samples).outputs['AO'], .75, .30)
def fate(t, k):
    """0..1, one value for every copy of a part and every question k: whether this one leaks, was wiped, was marked"""
    if ('fate', k) not in t.c: t.c['fate', k] = t.n('TexWhiteNoise', {'W': t.add(t.mul(t.g('rnd'), 977.), k*13.7)}, noise_dimensions='1D').outputs[0]
    return t.c['fate', k]
_img = {}
WET, DAY = 0.0, 0.0                                                     # set by picture.py from the view: oil on everything inside a crankcase; daylight in the windows of the works
def picture_of(name):
    """the tracks and the chalk marks that cutter.py works out, as pictures of numbers"""
    if name not in bpy.data.images:
        if not _img:
            import cutter; a, m = cutter.kept(); _img['tracks'] = a; _img['chalk'] = np.repeat(m[..., None], 4, 2)
        a = _img[name]; i = bpy.data.images.new(name, a.shape[1], a.shape[0], alpha=True, float_buffer=True, is_data=True); i.alpha_mode = 'CHANNEL_PACKED'; i.pixels.foreach_set(a.astype(np.float32).ravel()); i.update(); i.pack()
    return bpy.data.images[name]
def scrawl(t, u, v, size, share=.5, k=31):
    """0..1: a mark written with chalk or a paint stick, `size` metres high, on some copies only (share), each at its own place, turned its own way"""
    a = t.mul(fate(t, k+1), 6.283); du, dv = t.sub(u, t.mul(t.sub(fate(t, k+2), .5), size*2.4)), t.sub(v, t.mul(t.sub(fate(t, k+3), .5), size*2.4)); ca, sa = t.math('COSINE', a), t.math('SINE', a); x, y = [t.add(t.math('DIVIDE', q, size), .5) for q in (t.add(t.mul(du, ca), t.mul(dv, sa)), t.sub(t.mul(dv, ca), t.mul(du, sa)))]
    inside = t.mul(*[t.mul(t.math('GREATER_THAN', q, .01), t.math('LESS_THAN', q, .99)) for q in (x, y)]); i = t.math('FLOOR', t.mul(fate(t, k+4), 15.99)); X = t.math('DIVIDE', t.add(t.math('FLOORED_MODULO', i, 4.), x), 4.); Y = t.math('DIVIDE', t.add(t.math('FLOOR', t.math('DIVIDE', i, 4.)), y), 4.)
    q = t.n('TexImage', {'Vector': t.n('CombineXYZ', {'X': X, 'Y': Y, 'Z': 0.}).outputs[0]}, image=picture_of('chalk')).outputs['Color']; return t.mul(t.n('SeparateXYZ', {'Vector': q}).outputs[0], inside, t.math('LESS_THAN', fate(t, k), share))
def across(t, tan):
    """the way the light is drawn out: across the grooves, in the surface"""
    return t.vec('NORMALIZE', t.vec('CROSS_PRODUCT', t.g('normal'), tan))
def finish(t, b, col, metal, rough):
    q = t.n('BsdfPrincipled', {'Base Color': col, 'Metallic': metal, 'Roughness': rough}); x = t.n('MixShader'); t.set(x.inputs[0], t.n('LightPath').outputs['Is Camera Ray']); t.set(x.inputs[1], q); t.set(x.inputs[2], b); t.set(t.out.inputs[0], x); return t.m
SOOT = (.018, .014, .010); DUST = (.150, .135, .112); OILY = (.040, .021, .008)
def tint(c, *k): return tuple(min(1, a*b) for a, b in zip(c, k if len(k) == 3 else k*3))

def painted(name, col, rough=.20, bev=.0042, cast=0.0, dirt=1.0, chips=.35, primer=(.13, .040, .024), bare=(.24, .23, .215), peel=1.0, rail=0.0, coat=0.0, pen=0.0, age=.42):
    """ship's enamel, sprayed once and brushed over many times: a thick skin that rounds corners and drowns the thread of a stud, brush marks that end where the next stroke began, a few sags, oil in the corners and below joints, dust on what looks up. Corners wear dull before they wear through. cast>0: over a sand casting, whose skin stays readable. rail>0: hands have polished it"""
    t = T(name); co = t.g('co'); w = t.g('world'); up = t.g('up'); rnd = t.g('rnd'); med = t.noise(co, 7, 5, .62, dist=.3); fine = t.noise(co, 95, 4, .62); n0, e = edges(t, bev, 6); cr = crevice(t, .030 if not cast else .045, 5); broad = t.noise(w, .9, 3, .55); wall = t.sub(1.0, t.math('ABSOLUTE', up, clamp=True))
    old_, new_ = t.ramp(fate(t, 24), .34, .16), t.ramp(fate(t, 24), .70, .86); c = t.mix(t.mul(rnd, .22), col, tint(col, .86, .88, .86)); c = t.mix(t.mul(old_, age), c, tint(col, 1.34, 1.16, .84)); c = t.mix(t.mul(new_, age), c, tint(col, .62, .86, .90))       # three tins: the first coat gone chalky and yellow, the yard's green, a deeper one put on last year
    c = t.mix(t.mul(t.ramp(broad, .34, .70), .16), c, tint(col, .88, .86, .78)); c = t.mix(t.mul(t.ramp(med, .40, .75), .06), c, tint(col, .78, .76, .70))
    # brushed: strokes some 60 mm wide laid side by side, each a hair lighter or darker, fine furrows of the bristles inside
    lay = t.noise(co, 15, 1, .5, (1, 1, .16), dist=.25); hairs = t.noise(co, 420, 2, .55, (1, 1, .035)); c = t.mix(t.mul(t.ramp(lay, .42, .62), .07), c, tint(col, 1.13, 1.10, 1.08))
    pat = t.add(t.noise(co, 2.2, 2, .5, off=(9, 2, 5)), t.mul(t.sub(med, .5), .10)); tu = t.mul(t.ramp(pat, .640, .652), min(1, dirt)); c = t.mix(t.mul(tu, .30), c, tint(col, .84, .92, .86))                       # patched from another tin
    soil = t.add(.55 if cast else .10, t.mul(t.ramp(fate(t, 23), .28, .46), .45 if cast else .90)); life = t.mul(soil, t.add(.45, t.mul(fate(t, 1), fate(t, 1), 2.2))); leak = t.ramp(fate(t, 2), .35, .95); d = t.math('MULTIPLY', cr, t.mul(t.add(.35, t.mul(med, .9)), life, 1.05*dirt), True); veil = t.math('MULTIPLY', t.ramp(t.c['_ao'], .95, .55), t.mul(t.ramp(med, .30, .62), .30*dirt), True); c = t.mix(veil, c, tint(col, .56, .46, .38)); c = t.mix(d, c, (.030, .022, .014))
    led = ledge(t, .16, 4) if not cast else t.math('MAXIMUM', ledge(t, .14, 4), t.mul(ledge(t, .50, 4), .75)); run = t.noise(w, 38, 2, .5, (1, 1, .028), dist=.03); weep = t.math('MULTIPLY', led, t.mul(t.ramp(run, .52, .64), t.ramp(t.noise(w, 1.5, 2), .40, .58), t.add(.45 if cast else .10, t.mul(leak, 1.9)), soil, dirt), True); c = t.mix(weep, c, t.mix(t.ramp(fate(t, 25), .62, .74), OILY, (.105, .040, .014))); c = t.mix(t.math('MULTIPLY', led, t.mul(t.ramp(med, .34, .66), t.add(.10, t.mul(leak, .55)), soil, dirt), True), c, tint(col, .50, .44, .32)); touch = t.ramp(t.n('AmbientOcclusion', {'Distance': .014}, samples=4).outputs['AO'], .88, .62); broke = t.math('MULTIPLY', t.mul(touch, t.ramp(fate(t, 3), .45, .85)), t.ramp(t.add(t.noise(co, 95, 4, .7), t.mul(t.sub(med, .5), .5)), .53, .58), True)
    if dirt > 1: old = t.mul(wall, t.ramp(t.noise(w, 21, 3, .6, (1, 1, .05), off=(3, 7, 1), dist=.05), .50, .72), t.ramp(t.noise(w, 2.1, 3, .6, off=(6, 2, 9)), .44, .66), t.add(.05, t.mul(fate(t, 21), .55)), soil, dirt*.55); paw = t.mul(t.ramp(t.noise(co, 9, 5, .72, off=(2, 9, 4), dist=.8), .60, .74), t.ramp(t.c['_ao'], .985, .86), t.mul(fate(t, 22), .9), soil, dirt*.5); c = t.mix(old, c, tint(col, .42, .36, .24)); c = t.mix(paw, c, tint(col, .50, .47, .40))      # years of oily dust washed down a wall, and where gloves held on
    spat = t.mul(t.ramp(fine, .70, .735), t.ramp(broad, .54, .68), soil, .12*dirt); c = t.mix(spat, c, (.050, .034, .018))
    cn = t.noise(co, 42, 5, .70); reg = t.ramp(t.noise(co, 2.9, 2, off=(1, 8, 3)), .50, .66); ew = t.ramp(t.c['_near'], .972, .915); ch = t.math('MULTIPLY', ew, t.mul(t.ramp(cn, .56, .60), reg, chips), True); ch2 = t.math('MULTIPLY', ew, t.mul(t.ramp(cn, .62, .66), reg, chips), True); c = t.mix(t.mul(ew, .14), c, tint(col, 1.18, 1.14, 1.12)); c = t.mix(ch, c, primer); c = t.mix(ch2, c, bare); c = t.mix(t.mul(broke, chips+.3), c, t.mix(t.ramp(cn, .45, .55), primer, bare)); smear_ = t.mul(t.ramp(t.noise(co, 13, 4, .66, (1, 1, .35), off=(6, 6, 2), dist=.5), .58, .72), t.ramp(fate(t, 4), .35, .85), t.ramp(t.c['_ao'], .985, .82), soil, .85*dirt); c = t.mix(smear_, c, (.040, .030, .020))
    worn = 0.0
    if rail: worn = t.mul(t.ramp(t.add(t.mul(up, .30), t.noise(co, 5, 4, .65), t.mul(t.sub(cn, .5), .25)), .84, .96), rail); c = t.mix(t.mul(t.ramp(t.add(up, t.mul(med, .8)), .5, 1.2), .24), c, tint(col, .60, .55, .45)); c = t.mix(t.mul(worn, .7), c, (.24, .20, .155))
    if pen:                                                             # numbers and ticks from the yard, on large faces
        N_ = t.n('SeparateXYZ', {'Vector': t.n('TexCoord').outputs['Normal']}).outputs; big = [t.math('GREATER_THAN', t.math('ABSOLUTE', q), .7) for q in N_]; sg = t.add(t.mul(big[0], t.math('SIGN', N_[0])), t.mul(big[1], t.math('SIGN', N_[1]), -1.), t.mul(big[2], t.math('SIGN', N_[2]))); u_, v_ = planar(t); wr = t.mul(scrawl(t, t.mul(u_, sg), v_, .19, pen), t.math('GREATER_THAN', t.attr('size', 'Fac'), .9)); c = t.mix(t.mul(wr, .8), c, (.030, .045, .110))
    if WET and name in ('paint_cream', 'paint_white'):                  # inside a crankcase everything is wet: a skin of brown oil that hangs in long runs, thin on the ribs, thick in the corners
        flow = t.add(t.mul(t.noise(w, 9, 3, .6, (1, 1, .10), off=(2, 5, 1), dist=.35), .5), t.mul(t.noise(w, 1.7, 4, .62, off=(7, 1, 3), dist=.4), .6)); wet_ = t.mul(t.ramp(flow, .46, .68), WET); c = t.mix(t.mul(WET, .20), c, tint(col, .72, .60, .38)); c = t.mix(t.mul(wet_, .26), c, tint(col, .50, .36, .18)); lines = t.mul(t.ramp(t.noise(w, 21, 2, .5, (1, 1, .022), off=(1, 1, 5), dist=.05), .635, .70), t.ramp(t.noise(w, 1.3, 3, .6, off=(5, 5, 5)), .50, .62), wall); c = t.mix(t.mul(lines, .62), c, (.060, .034, .012)); c = t.mix(t.mul(cr, .85), c, (.030, .016, .006))
    dust = t.mul(0.0 if WET and name in ('paint_cream', 'paint_white') else 1.0, t.ramp(up, .72, .97), t.add(.07, t.mul(t.ramp(t.add(t.mul(med, .6), t.mul(broad, .5)), .40, .66), .24), t.mul(cr, .28)), dirt); c = t.mix(dust, c, DUST)
    # relief: metres of height over .001
    sag = t.mul(t.ramp(t.noise(w, 26, 1, .5, (1, 1, .06), off=(4, 4, 4)), .64, .80), t.ramp(t.noise(w, 2.3, 2), .54, .64), wall); h = t.add(t.mul(t.noise(co, 330, 1), .060*peel), t.mul(hairs, .050*peel), t.mul(lay, .10*peel), t.mul(tu, .05), t.mul(sag, .45))
    if cast: h = t.add(h, t.mul(t.noise(co, 420, 3, .62), .060*cast), t.mul(t.noise(co, 95, 3, .6), .50*cast), t.mul(t.noise(co, 24, 2), 1.7*cast), t.mul(t.noise(co, 6, 2), 1.6*cast))
    if cast:                                                            # where the two halves of the mould met: a fettled ridge some 5 mm wide down both sides, higher here, ground away there
        off = t.math('ABSOLUTE', t.vec('DOT_PRODUCT', lathe(t)[3], t.attr('lat_v'), 'Value')); part = t.mul(t.ramp(t.add(off, t.mul(t.sub(med, .5), .003)), .0045, .0012), t.ramp(t.noise(co, 5.5, 3, .6, off=(8, 8, 1)), .36, .58), t.sub(1.0, up)); h = t.add(h, t.mul(part, 1.3*cast))
    else: h = t.add(h, t.mul(t.noise(co, 5, 2), .7))
    h = t.sub(h, t.mul(ch, .16)); h = t.sub(h, t.mul(broke, .16)); r = t.add(rough, t.mul(d, .22), t.mul(veil, .12), t.mul(dust, .70), t.mul(t.sub(fine, .5), .10), t.mul(t.sub(broad, .5), .14), t.mul(t.ramp(med, .45, .7), .08), t.mul(ew, .08), t.mul(weep, -.10), t.mul(worn, .10) if rail else 0.0)
    r = t.add(r, t.mul(old_, .16*age), t.mul(new_, -.05*age)); film_ = {'Coat Weight': t.add(.35, t.mul(wet_, .65)), 'Coat Roughness': .05, 'Coat Tint': (1, .88, .66)} if WET and name in ('paint_cream', 'paint_white') else {}
    if film_: h = t.add(h, t.mul(lines, .9))
    return finish(t, t.n('BsdfPrincipled', {**film_, 'Base Color': c, 'Metallic': t.mul(t.math('MAXIMUM', ch2, t.mul(worn, .6) if rail else 0.0), .9), 'Roughness': r, 'Normal': t.bump(h, .001, 1.0, n0), 'IOR': 1.52}), tint(col, .88), 0, .38)

def metal(name, col, rough=.2, bev=.0008, marks=0.0, aniso=0.0, edge_tint=.72, tarnish=0.0, tcol=(.10, .08, .06), dirt=.8, bright=(.70, .68, .64), smear=.06, grain=0.0, film=0.0, mill=0.0, straight=False, scale=0.0, heat=0.0, hatch=False, prints=0.0, soot=0.0, polish=0.0, streaks=0.0, relief=1.0, union=None, rings=0.0, scuff=0.0, stick=0.0):
    """bare metal. marks: tool marks, round the axis on turned parts, in cutter arcs (mill) or straight grinding strokes on flat ones; aniso stretches the light across them. film: patches of oil. scale: black forging scale left between the machined parts. heat: straw and grey-brown near the hot end. hatch: honed bore. prints: fingers. soot: burnt top. polish: worn bright where boots and hands go"""
    if WET and not heat: film = max(film, .95)
    t = T(name); co = t.g('co'); med = t.noise(co, 11, 4, .6, dist=.4); n0, e = edges(t, bev); cr = crevice(t, .035); rnd = t.g('rnd'); c = t.mix(t.mul(rnd, .22), col, tint(col, .74)); h = []; tan = None; ro = t.add(rough, t.mul(t.sub(med, .5), smear*2.6), t.mul(t.sub(t.noise(co, 70, 3, .6), .5), smear*1.4))
    if marks or aniso:
        ax, r, tan, rv, a = lathe(t); q = isround(t); nq = t.sub(1.0, q); s = t.add(ax, t.mul(r, 1.37)); f1, f2 = line(t, s, 1500, 1, .7), line(t, s, 170, 2, .6); f3 = line(t, s, 23, 2, .6)
        if mill: m1, m2 = milled(t)
        else: u, v = planar(t); m1, m2 = line(t, t.add(v, t.mul(u, .004)), 900, 2, .7), line(t, t.add(v, t.mul(u, .010)), 60, 3, .6)
        k1 = t.add(t.mul(q, t.add(t.mul(f1, .5), t.mul(f2, .5))), t.mul(nq, m1, max(mill, 1))); k2 = t.add(t.mul(q, t.add(t.mul(f2, .4), t.mul(f3, .6))), t.mul(nq, m2))
        c = t.mix(t.math('MULTIPLY', t.ramp(k2, .34, .66), .42*marks, True), c, tint(col, .46)); c = t.mix(t.math('MULTIPLY', t.ramp(k1, .56, .72), .30*marks, True), c, tint(col, 1.55)); ro = t.add(ro, t.mul(t.sub(k2, .5), .20*marks), t.mul(t.sub(k1, .5), .10*marks)); h += [t.mul(k1, .024*marks*relief)] if relief else []
        if streaks: st = t.noise(co, 9, 4, .66, off=(2, 7, 1)); smr = t.mul(t.ramp(t.add(t.mul(f3, .5), t.mul(st, .6)), .52, .66), streaks); c = t.mix(t.mul(smr, .5), c, tint(col, .50, .44, .34)); ro = t.add(ro, t.mul(smr, .10))
        if hatch:
            inn = t.mul(q, t.math('LESS_THAN', t.vec('DOT_PRODUCT', rv, t.n('TexCoord').outputs['Normal'], 'Value'), 0.0)); rth = t.mul(angle(t), r); fam = [t.add(t.mul(ax, .90), t.mul(rth, k)) for k in (.43, -.43)]; hh = t.math('MINIMUM', *[t.add(t.mul(line(t, x, 620, 1), .5), t.mul(line(t, x, 95, 2), .5)) for x in fam]); c = t.mix(t.mul(inn, t.ramp(hh, .46, .30), .65), c, tint(col, .34, .30, .24)); h.append(t.mul(hh, inn, .22)); belt = t.mul(inn, t.ramp(t.sub(t.attr('ax_hi', 'Fac'), ax), .10, .16), t.ramp(t.sub(t.attr('ax_hi', 'Fac'), ax), 2.75, 2.62)); c = t.mix(t.mul(belt, .35), c, tint(col, 1.45)); ro = t.sub(ro, t.mul(belt, .07)); c = t.mix(t.mul(inn, t.ramp(t.noise(co, 14, 4, .6, (1, 1, .05)), .42, .70), .30), c, (.13, .08, .032))
    if scale: sc = t.ramp(t.add(t.noise(co, 4.2, 4, .62, off=(3, 3, 9)), t.mul(t.sub(med, .5), .3)), .44, .56); sk = t.noise(co, 330, 4, .66); c = t.mix(t.mul(sc, scale), c, t.mix(t.ramp(med, .40, .66), (.040, .038, .040), (.085, .058, .042))); ro = t.add(ro, t.mul(sc, .16*scale)); h.append(t.mul(sc, t.add(.08, t.mul(sk, .30)), scale))
    if grain: gr = t.noise(co, 420, 4, .65); lump = t.noise(co, 40, 4, .6); h += [t.mul(gr, .20*grain), t.mul(lump, 1.1*grain)]; c = t.mix(t.mul(t.ramp(lump, .45, .72), .40), c, tint(col, .52, .48, .44)); c = t.mix(t.mul(t.ramp(t.noise(co, 3.1, 4, .65), .50, .72), .35), c, tint(col, .70, .48, .34))
    if tarnish: tn = t.math('MULTIPLY', t.add(t.mul(t.ramp(t.noise(co, 5, 5, .66, off=(3, 1, 7), dist=.5), .30, .78), .85), t.mul(cr, .6)), tarnish, True); c = t.mix(tn, c, tcol); ro = t.add(ro, t.mul(tn, .22))
    if prints: vo = t.n('TexVoronoi', {'Vector': co, 'Scale': 38.0}); pick = t.math('GREATER_THAN', t.n('SeparateXYZ', {'Vector': vo.outputs['Color']}).outputs[0], .72); ov = t.ramp(vo.outputs['Distance'], .42, .30); rid = t.math('SINE', t.mul(vo.outputs['Distance'], 75.)); fp = t.mul(pick, ov, t.add(.55, t.mul(rid, .35)), t.ramp(med, .42, .58), prints); c = t.mix(t.mul(fp, .60), c, tint(tcol, .75)); ro = t.add(ro, t.mul(fp, .22))
    if heat:
        ax = lathe(t)[0]; f = t.add(t.mul(t.math('ABSOLUTE', ax), t.math('DIVIDE', .55, t.math('MAXIMUM', t.attr('ax_hi', 'Fac'), .01))), t.mul(t.sub(med, .5), .35), t.mul(t.sub(rnd, .5), .20), .12); cr_ = t.n('ValToRGB', {'Fac': f}); el = cr_.color_ramp.elements; el[0].position = .10; el[0].color = (1, 1, 1, 1); el[1].position = .96; el[1].color = (.44, .37, .32, 1)
        for p, q_ in ((.40, (.95, .88, .76)), (.60, (.82, .68, .50)), (.78, (.62, .50, .40))): x = el.new(p); x.color = (*q_, 1)
        m = t.n('Mix', data_type='RGBA', blend_type='MULTIPLY'); t.set(m.inputs[0], heat); t.set(m.inputs[6], c); t.set(m.inputs[7], cr_.outputs[0]); c = m.outputs[2]
    if soot: top = t.math('MULTIPLY', t.ramp(t.n('SeparateXYZ', {'Vector': t.n('TexCoord').outputs['Normal']}).outputs[2], .3, .8), t.add(.45, t.mul(t.ramp(med, .30, .62), .6)), True); c = t.mix(t.mul(top, soot), c, t.mix(t.ramp(t.noise(co, 24, 4, .7), .42, .66), (.020, .017, .015), (.13, .105, .085))); ro = t.add(ro, t.mul(top, .40*soot)); h.append(t.mul(top, t.noise(co, 160, 4, .7), .5*soot))
    if scuff: sf = t.math('MAXIMUM', t.ramp(t.noise(co, 210, 2, .6, (1, .035, 1), dist=.05), .66, .74), t.ramp(t.noise(co, 170, 2, .6, (.04, 1, 1), (5, 2, 1), dist=.05), .67, .75)); sf = t.mul(sf, t.ramp(t.noise(co, 4.5, 3), .46, .60), scuff); c = t.mix(sf, c, bright); ro = t.sub(ro, t.mul(sf, .08))
    if rings:                                                         # oil that has stood round the foot of a nut: wet and black inside, a brown tide mark outside
        ow = t.ramp(t.add(t.n('AmbientOcclusion', {'Distance': .16}, samples=6).outputs['AO'], t.mul(t.sub(med, .5), .14)), .93, .84); up_ = t.ramp(t.g('up'), .8, .97); tide = t.mul(ow, t.sub(1.0, ow), 3.4, up_, rings); c = t.mix(t.math('MULTIPLY', tide, .55, True), c, (.115, .072, .036)); c = t.mix(t.mul(ow, up_, .85*rings), c, (.020, .016, .012)); ro = t.sub(ro, t.mul(ow, up_, .26*rings))
    if union: c = t.mix(t.math('MULTIPLY', t.ramp(t.n('AmbientOcclusion', {'Distance': .022}, samples=4).outputs['AO'], .90, .55), t.ramp(med, .30, .50), True), c, union)
    if polish: po = t.mul(t.ramp(t.g('up'), .85, .99), t.ramp(t.add(t.noise(t.g('world'), 1.6, 3), t.mul(t.sub(med, .5), .4)), .44, .60), polish); c = t.mix(po, c, bright); ro = t.sub(ro, t.mul(po, .16))
    if film: fm = t.math('MULTIPLY', t.add(t.ramp(t.add(med, t.mul(t.sub(t.noise(t.g('world'), 20, 3, .6, (1, 1, .12)), .5), .5)), .40, .62), t.mul(cr, .7)), film, True); c = t.mix(t.mul(fm, .50), c, (.058, .043, .029))          # brown-black oil: a skin on the metal, thicker in the fillets
    if stick:                                                           # the line a fitter draws over nut and washer with a paint stick once the nut is tight
        rv = lathe(t)[3]; du, dv = t.vec('DOT_PRODUCT', rv, t.attr('lat_u'), 'Value'), t.vec('DOT_PRODUCT', rv, t.attr('lat_v'), 'Value'); a_ = t.mul(fate(t, 11), 6.283); ca, sa = t.math('COSINE', a_), t.math('SINE', a_); al, cx = t.add(t.mul(du, ca), t.mul(dv, sa)), t.sub(t.mul(dv, ca), t.mul(du, sa)); R_ = t.attr('lathe_r', 'Fac'); on = t.mul(t.math('GREATER_THAN', al, t.mul(R_, .35)), t.ramp(t.math('ABSOLUTE', t.add(cx, t.mul(t.sub(t.noise(co, 30, 2), .5), .010))), .0042, .0030), t.ramp(t.noise(co, 240, 3, .7), .30, .46), t.math('LESS_THAN', fate(t, 12), stick)); c = t.mix(on, c, (.52, .50, .42)); ro = t.add(ro, t.mul(on, .3))
    c = t.mix(t.mul(e, t.add(.35, t.mul(t.ramp(med, .35, .60), .5))), c, bright); d = t.math('MULTIPLY', cr, dirt, True); c = t.mix(d, c, SOOT); ro = t.add(ro, t.mul(d, .22)); hot = t.mul(t.ramp(t.g('up'), .80, .98), .20*dirt); c = t.mix(hot, c, DUST); ro = t.add(ro, t.mul(hot, .9))
    i = {'Base Color': c, 'Metallic': t.sub(1.0, t.math('MAXIMUM', t.mul(d, .7), hot)), 'Roughness': ro, 'Specular Tint': tuple([edge_tint]*3), 'Normal': t.bump(t.add(*h), .001, .9, n0) if h else n0}
    if tan is not None and aniso: i['Anisotropic'] = t.mul(isround(t), aniso); i['Tangent'] = across(t, tan)
    if film: i['Coat Weight'] = fm; i['Coat Roughness'] = .10; i['Coat Tint'] = (1, .93, .80) if WET else (1, .84, .58)
    return finish(t, t.n('BsdfPrincipled', i), tint(col, .82), 1, rough+.06)

def drawn(name='drawn', col=(.36, .354, .342), rough=.36, used=1.0):
    """drawn steel pipe as it hangs on an engine: dull and whitish, smooth, no relief; browned by the welder's heat beside fittings, wiped with oily hands, a bloom of rust where nobody wiped, a little dust on top"""
    t = T(name); co = t.g('co'); med = t.noise(co, 7, 3, .55); n = t.g('normal'); up = t.g('up'); cr = crevice(t, .020, 3)
    n0 = roundn(t)
    c = t.mix(t.mul(t.g('rnd'), .35), col, tint(col, .76)); c = t.mix(t.mul(t.ramp(med, .44, .74), .28), c, tint(col, .72, .68, .62)); c = t.mix(t.mul(cr, .75), c, (.050, .038, .028)); dust = t.mul(t.ramp(up, .70, .98), t.add(.08, t.mul(med, .24)))
    near = t.ramp(t.n('AmbientOcclusion', {'Distance': .09}, samples=4).outputs['AO'], .93, .62); c = t.mix(t.mul(near, t.ramp(med, .30, .55), .40*used), c, (.150, .098, .058))
    hand = t.ramp(t.noise(co, 9, 4, .64, off=(6, 1, 4), dist=.4), .50, .66); c = t.mix(t.mul(hand, .24*used), c, (.105, .088, .068)); rust = t.mul(t.ramp(t.noise(co, 34, 5, .72, off=(2, 9, 3)), .58, .72), t.ramp(t.noise(co, 2.1, 3, .6), .54, .70), .6*used); c = t.mix(t.mul(rust, .50), c, (.135, .062, .030)); c = t.mix(dust, c, DUST)
    return finish(t, t.n('BsdfPrincipled', {'Base Color': c, 'Metallic': t.sub(.95, t.math('MAXIMUM', t.math('MAXIMUM', t.mul(cr, .6), dust), t.mul(rust, .5))), 'Roughness': t.add(rough, t.mul(t.sub(med, .5), .16), t.mul(hand, -.13*used), t.mul(rust, .20), t.mul(dust, .5)), 'Specular Tint': (.8, .8, .8), 'Normal': n0}), tint(col, .85), 1, rough+.03)

def web(name='web_steel'):
    """a crank web: a forging cleaned all over by a cutter that a man led by hand. The strokes are real relief from cutter.py, another sheet of it for every web and side; the grooves draw the light out across them, so that a lamp breaks into fans. On the rims the strokes run the same way over the outline. Then the years in the yard: preservative that ran down, oil wiped with a rag, a breath of rust where nobody wiped, a number in chalk"""
    t = T(name); co = t.g('co'); N_ = t.n('TexCoord').outputs['Normal']; nx, ny, nz = [t.n('SeparateXYZ', {'Vector': N_}).outputs[k] for k in range(3)]; x, y, z = [t.n('SeparateXYZ', {'Vector': t.g('obj')}).outputs[k] for k in range(3)]
    flat = t.math('GREATER_THAN', t.math('ABSOLUTE', ny), .7); side = t.math('GREATER_THAN', ny, 0.0); pick = lambda a, b: t.add(t.mul(a, flat), t.mul(b, t.sub(1.0, flat)))
    u = pick(t.add(x, 1.05), t.add(y, .30, t.mul(fate(t, 3), 1.45))); v = pick(t.add(z, 1.45), t.math('FLOORED_MODULO', t.add(t.mul(t.math('ARCTAN2', z, x), -1.1), t.mul(fate(t, 4), 9.)), 2.9)); k = t.math('FLOORED_MODULO', t.add(t.math('FLOOR', t.mul(fate(t, 5), 7.99)), pick(t.mul(side, 3.), 5.)), 8.)
    at = t.n('CombineXYZ', {'X': t.math('DIVIDE', t.add(t.math('FLOORED_MODULO', k, 4.), t.math('DIVIDE', u, 2.1)), 4.), 'Y': t.math('DIVIDE', t.add(t.math('FLOOR', t.math('DIVIDE', k, 4.)), t.math('DIVIDE', v, 2.9)), 2.), 'Z': 0.}).outputs[0]; im = t.n('TexImage', {'Vector': at}, image=picture_of('tracks')); q = t.n('SeparateXYZ', {'Vector': im.outputs['Color']}).outputs; th = t.mul(t.math('ARCTAN2', im.outputs['Alpha'], q[2]), .5)
    e1 = t.n('CombineXYZ', {'X': flat, 'Y': t.sub(1.0, flat), 'Z': 0.}).outputs[0]; e2 = t.n('CombineXYZ', {'X': t.mul(nz, t.sub(1.0, flat)), 'Y': 0., 'Z': pick(1.0, t.mul(nx, -1.))}).outputs[0]
    def go(a, b): p = [t.n('VectorMath', operation='SCALE') for _ in 'ab']; [(t.set(m.inputs[0], e), t.set(m.inputs['Scale'], w)) for m, e, w in zip(p, (e1, e2), (a, b))]; return t.n('VectorTransform', {'Vector': t.vec('ADD', p[0].outputs[0], p[1].outputs[0])}, vector_type='VECTOR', convert_from='OBJECT', convert_to='WORLD').outputs[0]
    gp = t.noise(co, 1.15, 3, .55, off=(3, 8, 2), dist=.6); disc = t.math('MULTIPLY', t.ramp(gp, t.sub(.66, t.mul(fate(t, 14), .24)), t.sub(.70, t.mul(fate(t, 14), .24))), t.add(.70, t.mul(t.noise(co, 3.7, 2, off=(1, 2, 8)), .5)), True)       # here a disc grinder went over it, on one web a palm wide, on another half the face
    rl = t.mul(pick(RELIEF, .55), t.add(.22, t.mul(fate(t, 13), .85)), t.sub(1.0, t.mul(disc, .93))); swirl = t.mul(t.sub(t.noise(co, 150, 2, .6, (1, .25, .12), off=(5, 1, 1), dist=1.4), .5), disc, .10); n0, e = edges(t, .004); n1 = t.vec('NORMALIZE', t.vec('SUBTRACT', n0, go(t.add(t.mul(q[0], rl), swirl), t.add(t.mul(q[1], rl), swirl)))); lie = go(t.math('COSINE', th), t.math('SINE', th)); med = t.noise(co, 6, 4, .62, dist=.4); w = t.g('world'); wall = t.sub(1.0, t.math('ABSOLUTE', t.g('up'), clamp=True)); cr = crevice(t, .05)
    col = (.260, .252, .240); c = t.mix(t.mul(fate(t, 6), .35), col, tint(col, .62)); wiped = t.ramp(t.noise(co, 1.5, 3, .6, off=(4, 1, 7)), .42, .60); c = t.mix(t.mul(wiped, .42), c, (.115, .100, .084)); warm = t.mul(t.ramp(t.noise(co, 2.3, 4, .66, off=(9, 5, 2)), .52, .74), t.add(.05, t.mul(fate(t, 7), .20))); c = t.mix(warm, c, (.200, .135, .085))
    run = t.mul(t.ramp(t.noise(w, 24, 2, .5, (1, 1, .03), off=(1, 6, 2), dist=.04), .60, .70), t.ramp(t.noise(w, 1.1, 3), .44, .56), wall, t.ramp(fate(t, 8), .15, .60)); c = t.mix(t.mul(disc, .30), c, (.330, .322, .310)); smudge = t.mul(t.ramp(t.noise(co, 2.7, 5, .70, (1, 1, .55), off=(6, 3, 3), dist=.7), .55, .63), t.ramp(fate(t, 15), .20, .60)); c = t.mix(t.mul(smudge, .60), c, (.060, .047, .034)); c = t.mix(t.mul(run, .75), c, (.050, .040, .030)); c = t.mix(t.mul(cr, .8), c, (.026, .020, .014)); c = t.mix(t.mul(e, t.ramp(med, .32, .52), .8), c, (.52, .50, .47))
    ck = t.mul(scrawl(t, t.mul(t.sub(x, .30), t.sub(1.0, t.mul(side, 2.))), t.add(z, .05), .34, .55), flat); c = t.mix(t.mul(ck, .85), c, (.62, .62, .58)); ro = t.add(.36, t.mul(t.sub(med, .5), .14), t.mul(fate(t, 9), .06), t.mul(disc, .07), t.mul(wiped, .05), t.mul(run, -.10), t.mul(ck, .35))
    return finish(t, t.n('BsdfPrincipled', {'Base Color': c, 'Metallic': t.sub(.97, t.mul(ck, .9)), 'Roughness': ro, 'Normal': n1, 'Anisotropic': t.sub(.52, t.mul(disc, .42)), 'Tangent': across(t, lie), 'Coat Weight': t.mul(run, .7), 'Coat Roughness': .12, 'Coat Tint': (1, .86, .62)}), tint(col, .85), 1, .36)
RELIEF = 1.0
def journal(name='journal', oiled=.5):
    """journals and pins: ground and polished until a lamp stands in them as a clean bar. Only a film of preservative with its runs, wiped here and there, and faint rings where the stone turned back"""
    t = T(name); co = t.g('co'); ax, r, tan, rv, a = lathe(t); n0 = roundn(t); w = t.g('world'); med = t.noise(co, 4, 3, .55); col = (.480, .468, .450); s = t.add(ax, t.mul(r, 1.3)); ring = line(t, s, 34, 3, .7); cr = crevice(t, .03); wall = t.sub(1.0, t.math('ABSOLUTE', t.g('up'), clamp=True))
    c = t.mix(t.mul(fate(t, 1), .18), col, tint(col, .8)); c = t.mix(t.mul(t.ramp(ring, .56, .70), .10), c, tint(col, .74)); film = t.mul(t.ramp(t.add(t.noise(w, 13, 3, .6, (1, 1, .10)), t.mul(t.sub(t.noise(co, 2.2, 3), .5), .9)), .50, .66), t.ramp(fate(t, 2), .1, .8), oiled); c = t.mix(t.mul(film, .40), c, (.150, .115, .075)); c = t.mix(t.mul(cr, .7), c, (.050, .038, .028))
    return finish(t, t.n('BsdfPrincipled', {'Base Color': c, 'Metallic': 1.0, 'Roughness': t.add(.225, t.mul(t.sub(ring, .5), .07), t.mul(t.sub(med, .5), .05), t.mul(film, .05)), 'Normal': n0, 'Anisotropic': .6, 'Tangent': across(t, tan), 'Coat Weight': t.mul(film, .5), 'Coat Roughness': .08, 'Coat Tint': (1, .88, .66)}), tint(col, .85), 1, .25)
def burnt(name='crown_burnt'):
    """the top of a piston that has run: carbon, thick and black-brown at the edge, thinner and grey with ash towards the middle, burnt clean in three lobes where the sprays pass; crazed and flaked in a few places down to steel with a straw and grey bloom of heat. The sides stay machined, browned by the gas above the first ring"""
    t = T(name); co = t.g('co'); ax, r, tan, rv, a = lathe(t); n0, e = edges(t, .0012); w = t.g('obj'); s = t.n('SeparateXYZ', {'Vector': t.n('TexCoord').outputs['Normal']}).outputs[2]; top = t.ramp(s, .35, .75); med = t.noise(co, 5, 5, .66, dist=.5); fine = t.noise(co, 60, 5, .70); grit = t.noise(co, 330, 3, .7); R = t.math('DIVIDE', r, .48)
    lobe = streak = 0.0; px, py = t.mul(R, t.math('COSINE', angle(t))), t.mul(R, t.math('SINE', angle(t)))
    for k in range(3):                                                  # the three nozzles sit near the rim and spray along the swirl: from each a fan of flames has burnt its streaks, fading as it opens
        b = math.radians(120*k+17); ox, oy = .80*math.cos(b), .80*math.sin(b); dx, dy = t.sub(px, ox), t.sub(py, oy); g0 = b+math.radians(180-38); al = t.add(t.mul(dx, math.cos(g0)), t.mul(dy, math.sin(g0))); cx = t.sub(t.mul(dy, math.cos(g0)), t.mul(dx, math.sin(g0))); far = t.math('SQRT', t.add(t.mul(dx, dx), t.mul(dy, dy))); wa = t.math('ARCTAN2', cx, al); fan = t.mul(t.ramp(t.math('ABSOLUTE', t.add(wa, t.mul(t.sub(med, .5), .25))), .62, .16), t.ramp(far, .04, .22), t.ramp(far, 1.25, .55)); jet = t.math('POWER', t.add(.5, t.mul(t.math('COSINE', t.mul(wa, 17.)), .5)), 1.6)
        st = t.add(t.mul(line(t, t.add(wa, k*5.), 26., 3, .65), .55), t.mul(jet, .45)); lobe = t.math('MAXIMUM', lobe, t.mul(fan, t.add(.35, t.mul(st, .75)))); streak = t.math('MAXIMUM', streak, t.mul(fan, st))
    clean = t.mul(lobe, t.ramp(R, 1.0, .86)); thick = t.math('MULTIPLY', t.add(.66, t.mul(R, .30), t.mul(t.sub(med, .5), .35), t.mul(clean, -.62)), 1.0, True)
    steel = (.265, .245, .225); bloom = t.n('ValToRGB', {'Fac': t.add(t.mul(R, .8), t.mul(t.sub(med, .5), .8), -.05)}); el = bloom.color_ramp.elements; el[0].position = .15; el[0].color = (.105, .096, .092, 1); el[1].position = .9; el[1].color = (.095, .066, .044, 1)
    for p, q in ((.38, (.095, .083, .088)), (.58, (.140, .098, .056)), (.74, (.125, .084, .048))): x = el.new(p); x.color = (*q, 1)
    soot = t.mix(t.ramp(t.add(t.mul(fine, .35), t.mul(t.noise(co, 14, 4, .62, off=(7, 1, 1), dist=.4), .65)), .36, .66), (.010, .0085, .0075), (.030, .024, .019)); ash = t.mul(t.ramp(t.add(t.mul(fine, .6), t.mul(med, .5)), .50, .70), t.ramp(R, .95, .25), .30); soot = t.mix(ash, soot, (.080, .070, .058)); flake = t.mul(t.ramp(t.noise(co, 17, 5, .72, off=(3, 3, 8)), .66, .70), t.ramp(med, .46, .60)); cover = t.math('MULTIPLY', t.ramp(t.add(thick, t.mul(t.sub(fine, .5), .5)), .16, .50), t.sub(1.0, t.mul(flake, .9)), True)
    ct = t.mix(cover, bloom.outputs[0], soot); f1, f2 = line(t, t.add(ax, t.mul(r, 1.37)), 900, 1, .7), line(t, t.add(ax, t.mul(r, 1.37)), 120, 2, .6); brown = t.math('MULTIPLY', t.ramp(t.sub(t.attr('ax_hi', 'Fac'), ax), .17, .02), t.add(.35, t.mul(med, .8)), True); cs = t.mix(t.mul(brown, .8), t.mix(t.mul(t.ramp(f2, .4, .65), .25), (.36, .348, .33), (.24, .225, .205)), (.075, .055, .040)); cs = t.mix(t.mul(crevice(t, .07, 5), .9), cs, (.030, .021, .013)); ct = t.mix(t.mul(streak, .55), ct, (.115, .080, .052)); c = t.mix(top, cs, ct)      # the bores and pockets the oil runs through are varnished brown-black
    h = t.mul(top, t.add(t.mul(cover, .22), t.mul(cover, fine, 1.1), t.mul(cover, grit, .16), t.mul(f1, .02))); h = t.add(h, t.mul(t.sub(1.0, top), f1, .010)); c = t.mix(t.mul(e, t.sub(1.0, top), .5), c, (.52, .50, .47))
    return finish(t, t.n('BsdfPrincipled', {'Base Color': c, 'Metallic': t.sub(1.0, t.mul(top, cover, .92)), 'Roughness': t.add(.30, t.mul(top, t.add(.36, t.mul(cover, .18))), t.mul(brown, .15)), 'Specular IOR Level': t.sub(.5, t.mul(top, cover, .42)), 'Normal': t.bump(h, .001, 1.0, n0), 'Anisotropic': t.mul(t.sub(1.0, top), .6), 'Tangent': across(t, tan)}), (.09, .075, .065), .4, .5)
def wood(name='wood', col=(.300, .185, .090)):
    """planks that have lain in a works for years: grain, oil, boot marks"""
    t = T(name); s = t.g('co'); d = t.vec('SUBTRACT', t.g('obj'), t.attr('lathe_c')); u = t.vec('DOT_PRODUCT', d, t.attr('face_u'), 'Value'); gr = t.noise(s, 26, 5, .7, (.05, 1, 1), dist=1.2); fi = t.noise(s, 260, 2, .6, (.02, 1, 1)); med = t.noise(s, 5, 4, .65); n0, e = edges(t, .003, 3); c = t.mix(t.ramp(gr, .36, .66), col, tint(col, .55, .50, .45)); c = t.mix(t.mul(fate(t, 1), .5), c, tint(col, .55)); c = t.mix(t.mul(t.ramp(med, .40, .62), t.add(.45, t.mul(fate(t, 2), .5))), c, (.050, .036, .024)); split = t.ramp(t.noise(s, 9, 3, .6, (.03, 1, 1), off=(2, 2, 2)), .66, .70); c = t.mix(t.mul(split, .8), c, SOOT); boot = t.mul(t.ramp(t.noise(s, 14, 5, .7, off=(8, 2, 2), dist=.6), .57, .64), t.ramp(fate(t, 3), .1, .5)); c = t.mix(t.mul(boot, .6), c, (.20, .19, .17)); c = t.mix(t.mul(e, .5), c, tint(col, .5)); c = t.mix(t.mul(crevice(t, .04, 3), .7), c, SOOT)
    return finish(t, t.n('BsdfPrincipled', {'Base Color': c, 'Roughness': t.add(.58, t.mul(gr, .15)), 'Normal': t.bump(t.add(t.mul(gr, .5), t.mul(fi, .35)), .001, 1.0, n0)}), tint(col, .6), 0, .65)
def cloth(name='cloth', col=(.42, .39, .33), weave=.4, stain=.6):
    """rag, canvas, wrapping paper: soft light, creases, oil soaked in from some places"""
    t = T(name); co = t.g('co'); med = t.noise(co, 9, 5, .66, dist=.4); s = t.n('SeparateXYZ', {'Vector': t.vec('MULTIPLY', t.g('obj'), (2600.,)*3)}); wv = t.add(t.math('SINE', s.outputs[0]), t.math('SINE', s.outputs[1])); c = t.mix(t.mul(t.ramp(med, .44, .68), stain), col, tint(col, .22, .17, .12)); c = t.mix(t.mul(t.ramp(t.noise(co, 3, 3, off=(5, 5, 5)), .5, .7), .3), c, tint(col, .7, .62, .5))
    return finish(t, t.n('BsdfPrincipled', {'Base Color': c, 'Roughness': .82, 'Sheen Weight': .15, 'Normal': t.bump(t.add(t.mul(wv, weave), t.mul(t.noise(co, 38, 3), 1.4)), .0004, .8, t.g('normal'))}), tint(col, .8), 0, .8)
def dull(name, col, rough=.6, bev=.001, scale=120, depth=.0002, dirt=.7, vary=.25, ior=1.5, chalk=.0):
    """rubber, gasket, plastic. chalk: old rubber goes grey"""
    t = T(name); co = t.g('co'); med = t.noise(co, 11, 4, .6); fine = t.noise(co, scale, 4, .65); n0, e = edges(t, bev, 3); cr = crevice(t, .03, 3); c = t.mix(t.mul(t.ramp(med, .35, .7), vary), col, tint(col, .55)); c = t.mix(t.mul(e, .25), c, tuple(min(1, x*1.9+.02) for x in col)); up = t.ramp(t.g('up'), .6, 1)
    if chalk: c = t.mix(t.mul(t.ramp(t.noise(co, 26, 4, .65), .40, .72), chalk), c, (.105, .100, .095))
    c = t.mix(t.mul(cr, dirt), c, SOOT); c = t.mix(t.mul(up, t.add(.12, t.mul(med, .30))), c, DUST)
    return finish(t, t.n('BsdfPrincipled', {'Base Color': c, 'Roughness': t.add(rough, t.mul(t.sub(fine, .5), .18), t.mul(up, .12)), 'IOR': ior, 'Normal': t.bump(fine, depth, .7, n0)}), col, 0, rough)

def galv(name='galv', walked=0.0):
    """hot-dip zinc some years old: crystals 8 to 20 mm across, each its own grey, white bloom, dirt in the corners; walked: boots have polished the top edges"""
    t = T(name); co = t.g('co'); wob = t.n('VectorMath', operation='SCALE'); t.set(wob.inputs[0], t.n('TexNoise', {'Vector': co, 'Scale': 60.}).outputs['Color']); wob.inputs['Scale'].default_value = .006
    v = t.n('TexVoronoi', {'Vector': t.vec('ADD', co, wob.outputs[0]), 'Scale': 70.0}); cell = t.n('SeparateXYZ', {'Vector': v.outputs['Color']}).outputs[0]; med = t.noise(co, 6, 4, .6); n0, e = edges(t, .001, 3); cr = crevice(t, .04, 3); up = t.g('up')
    c = t.mix(cell, (.275, .287, .295), (.385, .395, .400)); c = t.mix(t.mul(t.ramp(med, .42, .70), .50), c, (.215, .213, .208)); wb = t.mul(t.ramp(t.noise(co, 19, 4, .7, off=(4, 4, 1)), .60, .70), .5*(1-walked)); c = t.mix(wb, c, (.50, .50, .485)); c = t.mix(t.mul(cr, .80), c, (.042, .034, .026)); c = t.mix(t.mul(t.ramp(up, .8, 1), .30), c, DUST); ro = t.add(.36, t.mul(cell, .14), t.mul(t.ramp(med, .42, .7), .14), t.mul(wb, .2))
    if walked: po = t.mul(t.ramp(up, .7, .98), t.ramp(t.add(t.n('AmbientOcclusion', {'Distance': .75}, samples=6).outputs['AO'], t.mul(t.sub(t.noise(t.g('world'), 1.3, 3), .5), .5)), .62, .86), walked); c = t.mix(t.mul(t.sub(1.0, po), t.ramp(up, .7, .98), .55), c, (.075, .066, .052)); c = t.mix(po, c, (.56, .55, .53)); ro = t.sub(ro, t.mul(po, .22))
    return finish(t, t.n('BsdfPrincipled', {'Base Color': c, 'Metallic': t.sub(.86, t.mul(wb, .7)), 'Roughness': ro, 'Normal': t.bump(t.add(t.noise(co, 60, 3), t.mul(cell, .15)), .0002, .6, n0)}), (.32, .33, .33), .8, .45)

def cladding(name='cladding'):
    """1 mm bright sheet over the insulation, rolled and screwed on: it mirrors the hall, but every sheet by itself and never quite true: slow waves a millimetre high, a flat hand's dents, light drawn out along the rolling. Laps, screws and bands are pieces of their own; only pipes in one long piece get their laps here. Wiped by gloves, dust above, straw where heat comes out at a joint"""
    t = T(name); co = t.g('co'); ax, r, tan, rv, a = lathe(t); q = isround(t); rnd = t.g('rnd'); up = t.g('up'); n0 = roundn(t); cr = crevice(t, .045); med = t.noise(co, 5, 4, .6, dist=.3); fine = t.noise(co, 60, 4, .62)
    vo = t.n('TexVoronoi', {'Vector': co, 'Scale': 2.3}); pick = t.ramp(t.n('SeparateXYZ', {'Vector': vo.outputs['Color']}).outputs[1], .80, .97); hol = t.sub(1.0, t.math('MINIMUM', t.mul(vo.outputs['Distance'], 3.6), 1.0)); dent = t.mul(hol, hol, t.sub(3.0, t.mul(hol, 2.0)), pick)
    h = t.add(t.mul(dent, -1.1), t.mul(t.noise(co, 2.6, 1, .5), 2.4), t.mul(t.noise(co, 9, 2, .5), .30), t.mul(t.noise(co, 45, 1), .012))
    L = t.sub(t.attr('ax_hi', 'Fac'), t.attr('ax_lo', 'Fac')); long_ = t.mul(q, t.math('GREATER_THAN', L, 1.9)); P = .95; f_ = t.math('DIVIDE', t.add(ax, t.mul(rnd, .7)), P); fx = t.mul(t.math('FRACT', f_), P); sheet = t.math('FLOOR', f_); th = t.mul(angle(t), r); per = lambda x, p: t.mul(t.sub(t.math('FRACT', t.math('DIVIDE', x, p)), .5), p); d_ = t.math('SQRT', t.add(t.mul(t.sub(fx, .020), t.sub(fx, .020)), t.mul(per(th, .15), per(th, .15))))
    screw = t.mul(long_, t.ramp(d_, .0050, .0040)); lap = t.mul(long_, t.ramp(fx, .0025, .0005)); h = t.add(h, t.mul(long_, t.math('LESS_THAN', fx, .040), 1.0), t.mul(screw, 1.8))
    tone = t.n('TexWhiteNoise', {'W': t.add(t.mul(rnd, 71.), sheet)}, noise_dimensions='1D').outputs[0]; own = t.n('TexWhiteNoise', {'W': t.add(t.mul(rnd, 71.), sheet, 5.3)}, noise_dimensions='1D').outputs; dull_ = t.ramp(own[0], .45, 1.0); c = t.mix(tone, (.76, .765, .77), (.56, .565, .565)); c = t.mix(t.mul(dull_, .5), c, (.44, .43, .405))
    edge_ = t.ramp(cr, .10, .55); h = t.add(h, t.mul(edge_, t.ramp(t.noise(co, 11, 2, .5, off=(6, 1, 3)), .52, .72), -1.6)); soot_ = t.mul(edge_, t.ramp(t.noise(co, 3.1, 4, .66, off=(1, 8, 4)), .46, .66), t.ramp(own[0], .2, .7)); wipe = t.noise(co, 7, 5, .66, (1, 1, .35), off=(2, 5, 1), dist=.6); smear = t.ramp(wipe, .45, .72); c = t.mix(t.mul(smear, .12), c, (.42, .41, .39)); hot = t.mul(cr, t.ramp(med, .35, .65), .55); c = t.mix(hot, c, (.30, .20, .10)); c = t.mix(t.mul(cr, .45), c, (.06, .05, .04)); c = t.mix(t.mul(soot_, .7), c, (.060, .050, .042)); c = t.mix(lap, c, (.03, .028, .025))
    dust = t.mul(t.ramp(up, .60, .99), t.add(.06, t.mul(t.ramp(t.add(t.mul(med, .6), t.mul(fine, .4)), .42, .62), .20))); c = t.mix(dust, c, DUST)
    ro = t.add(.17, t.mul(tone, .07), t.mul(dull_, .15), t.mul(soot_, .25), t.mul(smear, .10), t.mul(dust, .55), t.mul(cr, .14), t.mul(t.sub(fine, .5), .06))
    return finish(t, t.n('BsdfPrincipled', {'Base Color': c, 'Metallic': t.sub(1.0, t.math('MAXIMUM', t.mul(cr, .4), dust)), 'Roughness': ro, 'Specular Tint': (.95, .95, .95), 'Anisotropic': t.mul(q, .55), 'Tangent': tan, 'Normal': t.bump(h, .001, 1.0, n0)}), (.62, .62, .62), 1, .26)
def lagging(name='lagging'):
    """glass-cloth mattress: quilted in squares of 100 mm, stitches 8 mm long drawn tight, smooth pillows between; dirty in the seams, scorched brown toward the hot end"""
    t = T(name); co = t.g('co'); q = isround(t); ax, r, tan, rv, a = lathe(t); u, v = planar(t); R = t.math('MAXIMUM', t.attr('lathe_r', 'Fac'), .02); n = t.math('MAXIMUM', 3.0, t.math('ROUND', t.mul(R, math.tau/.1))); fa = t.add(t.mul(q, angle(t), t.math('DIVIDE', n, math.tau)), t.mul(t.sub(1.0, q), u, 10.)); fb = t.add(t.mul(q, ax, 10.), t.mul(t.sub(1.0, q), v, 10.)); wob = t.mul(t.sub(t.noise(co, 9, 2), .5), .16); slip = t.sub(t.noise(co, 2.1, 2, .5, off=(4, 4, 4)), .5); slip2 = t.sub(t.noise(co, 1.7, 2, .5, off=(9, 1, 6)), .5); fa, fb = t.add(t.mul(fa, .86), wob, t.mul(slip, 1.5)), t.add(t.mul(fb, .93), wob, t.mul(slip2, 1.5)); sagm = t.noise(co, 3.4, 3, .55, (1, 1, 1.6), off=(1, 7, 2), dist=.5); full = t.n('TexWhiteNoise', {'Vector': t.n('CombineXYZ', {'X': t.math('FLOOR', fa), 'Y': t.math('FLOOR', fb), 'Z': 0.}).outputs[0]}, noise_dimensions='2D').outputs[0]
    saw = lambda x: t.mul(t.math('ABSOLUTE', t.sub(t.math('FRACT', x), .5)), 2.0); da, db = saw(fa), saw(fb); pw = lambda x, k: t.math('POWER', x, k); pil = t.mul(t.sub(1.0, pw(da, 5.0)), t.sub(1.0, pw(db, 5.0))); dash = lambda x: t.math('GREATER_THAN', t.math('FRACT', t.mul(x, 12.)), .35); line_ = t.math('MAXIMUM', t.ramp(da, .955, .975), t.ramp(db, .955, .975)); thr = t.math('MAXIMUM', t.mul(t.ramp(da, .972, .982), dash(fb)), t.mul(t.ramp(db, .972, .982), dash(fa)))
    s = t.n('SeparateXYZ', {'Vector': t.vec('MULTIPLY', co, (3000., 3000., 3000.))}); w = t.add(t.math('SINE', s.outputs[0]), t.math('SINE', s.outputs[1]), t.math('SINE', s.outputs[2])); med = t.noise(co, 5, 5, .65); pk = t.noise(co, 60, 2, .5); n0, e = edges(t, .008, 3); cr = crevice(t, .06)
    c = t.mix(t.ramp(med, .38, .70), (.53, .505, .44), (.40, .365, .295)); c = t.mix(t.mul(line_, .55), c, (.17, .135, .095)); c = t.mix(t.mul(thr, .7), c, (.58, .55, .47)); c = t.mix(t.mul(cr, .8), c, (.060, .045, .030)); hot = t.mul(t.ramp(t.add(t.sub(t.attr('ax_hi', 'Fac'), ax), t.mul(t.sub(med, .5), .30)), .22, .0), .75); c = t.mix(hot, c, (.150, .085, .040)); c = t.mix(t.mul(ledge(t, .12, 2), t.ramp(med, .42, .62), .4), c, (.17, .095, .045)); c = t.mix(t.mul(t.ramp(t.g('up'), .5, 1), .30), c, DUST)
    blot = t.noise(co, 2.9, 4, .62, off=(2, 9, 9), dist=.5); soak = t.mul(t.ramp(blot, .56, .62), t.ramp(fate(t, 5), .15, .45)); rim = t.mul(soak, t.ramp(blot, .66, .60)); c = t.mix(t.mul(soak, .42), c, (.30, .215, .120)); c = t.mix(t.mul(rim, .50), c, (.16, .090, .040)); drip = t.mul(t.ramp(t.noise(t.g('world'), 19, 3, .55, (1, 1, .06), dist=.08), .57, .68), t.ramp(t.noise(t.g('world'), 1.9, 2, off=(3, 3, 1)), .46, .60), t.sub(1.0, t.math('ABSOLUTE', t.g('up'), clamp=True))); c = t.mix(t.mul(drip, .60), c, (.120, .068, .030)); paws = t.mul(t.ramp(t.noise(co, 11, 4, .68, off=(5, 5, 1), dist=.6), .58, .70), t.ramp(blot, .52, .40)); c = t.mix(t.mul(paws, .35), c, (.15, .12, .085))       # oil soaked in with a brown edge, runs from above, gloves
    return finish(t, t.n('BsdfPrincipled', {'Base Color': c, 'Roughness': .74, 'Normal': t.bump(t.add(t.mul(w, .04), t.mul(pil, t.add(2.2, t.mul(full, 6.5))), t.mul(sagm, 46.0), t.mul(pk, t.sub(1.0, pil), 1.2), t.mul(thr, .5)), .001, .9, n0)}), (.44, .40, .33), 0, .75)
def hot_steel(name='hot_steel'):
    """steel that lives at 400 degrees: dull grey-brown oxide, a breath of straw in places, rust in the corners. No blue and no purple: that is for motorcycles"""
    t = T(name); co = t.g('co'); med = t.noise(co, 6, 5, .62, dist=.4); fine = t.noise(co, 210, 4, .66); rnd = t.g('rnd'); n0, e = edges(t, .001); cr = crevice(t, .04); c = t.mix(t.ramp(med, .32, .70), (.150, .118, .098), (.092, .080, .078)); c = t.mix(t.mul(rnd, .35), c, (.115, .078, .055))
    f = t.add(t.noise(co, 2.4, 2, .5, off=(5, 0, 2)), t.mul(t.sub(med, .5), .25)); c = t.mix(t.mul(t.ramp(f, .54, .68), .30), c, (.215, .160, .095)); c = t.mix(t.mul(cr, t.add(.35, t.mul(med, .8))), c, (.120, .042, .016)); c = t.mix(t.mul(e, t.ramp(med, .4, .6), .5), c, (.36, .32, .28)); dust = t.mul(t.ramp(t.g('up'), .8, 1), .30); c = t.mix(dust, c, DUST)
    return finish(t, t.n('BsdfPrincipled', {'Base Color': c, 'Metallic': t.sub(.90, t.mul(cr, .6)), 'Roughness': t.add(.40, t.mul(t.sub(fine, .5), .20), t.mul(cr, .2), t.mul(dust, .5)), 'Normal': t.bump(t.add(fine, t.mul(t.noise(co, 45, 3), .8)), .00025, .8, n0)}), (.11, .09, .078), .9, .48)
def weld_steel(name='weld_steel'):
    """bare weld: scales of the runs across the bead, brown film"""
    t = T(name); co = t.g('co'); med = t.noise(co, 30, 4, .6); rip = t.math('SINE', t.mul(t.add(*[t.mul(x, k) for x, k in zip(t.n('SeparateXYZ', {'Vector': co}).outputs, (1., .8, .9))], t.mul(t.sub(med, .5), .004)), math.tau/.0042)); n0, e = edges(t, .001, 3); cr = crevice(t, .02, 3); c = t.mix(t.ramp(med, .35, .68), (.24, .215, .19), (.110, .088, .072)); c = t.mix(t.mul(cr, .85), c, (.045, .028, .018))
    return finish(t, t.n('BsdfPrincipled', {'Base Color': c, 'Metallic': .92, 'Roughness': t.add(.30, t.mul(med, .22)), 'Normal': t.bump(t.add(t.mul(rip, .16), t.mul(t.noise(co, 500, 3), .10)), .001, .9, n0)}), (.18, .15, .14), .9, .4)
def dial(name='dial'):
    """printed gauge face: white, black ticks over 270 degrees, a red end, one needle, a different reading on every gauge. Needs prepare(); without a lathe axis it is plain white"""
    t = T(name); ax, r, tan, rv, a = lathe(t); R = t.attr('lathe_r', 'Fac'); u = t.vec('DOT_PRODUCT', rv, t.attr('face_u'), 'Value'); v = t.vec('DOT_PRODUCT', rv, t.attr('face_v'), 'Value'); q = t.math('DIVIDE', r, R); ang = t.math('DIVIDE', t.math('ARCTAN2', t.sub(0.0, u), t.sub(0.0, v)), math.tau); ang = t.math('FRACT', t.add(ang, 1.0)); s = t.math('DIVIDE', t.sub(ang, .125), .75)               # 0..1 round the scale, gap at the bottom
    on = t.mul(t.math('GREATER_THAN', s, -.004), t.math('LESS_THAN', s, 1.004)); near = lambda k, w: t.math('LESS_THAN', t.math('ABSOLUTE', t.sub(t.math('FRACT', t.add(t.mul(s, k), .5)), .5)), w*k); band = lambda lo, hi: t.mul(t.math('GREATER_THAN', q, lo), t.math('LESS_THAN', q, hi))
    ink = t.math('MAXIMUM', t.mul(near(10., .0065), band(.66, .86)), t.mul(near(50., .003), band(.77, .86))); fig = t.mul(band(.48, .60), near(10., .020), t.math('GREATER_THAN', t.n('TexWhiteNoise', {'Vector': t.vec('FLOOR', t.vec('SCALE' if False else 'MULTIPLY', t.n('CombineXYZ', {'X': t.math('DIVIDE', u, R), 'Y': t.math('DIVIDE', v, R), 'Z': 0}).outputs[0], (30., 30., 1.)))}).outputs[0], .45)); ink = t.math('MAXIMUM', ink, fig); ink = t.mul(ink, on)
    red = t.mul(band(.87, .94), t.math('GREATER_THAN', s, .82), on); c = t.mix(red, (.80, .80, .77), (.55, .02, .015)); c = t.mix(ink, c, (.012, .012, .012)); read = t.add(.28, t.mul(t.g('rnd'), .42)); da = t.mul(t.sub(s, read), .75*math.tau); needle = t.mul(t.math('LESS_THAN', t.math('ABSOLUTE', t.mul(q, t.math('SINE', da))), t.add(.012, t.mul(t.sub(1.0, q), .030))), t.math('GREATER_THAN', t.math('COSINE', da), 0.0), t.math('LESS_THAN', q, .78)); hub = t.math('LESS_THAN', q, .10); c = t.mix(t.math('MAXIMUM', needle, hub), c, (.010, .010, .010))
    b = t.n('BsdfPrincipled', {'Base Color': c, 'Roughness': .35, 'Coat Weight': .8, 'Coat Roughness': .03}); return finish(t, b, (.7, .7, .68), 0, .4)
def plate_text(name='plate_text'):
    """engraved maker's plate: brushed aluminium, a border and rows of small dark lettering too small to read"""
    t = T(name); d = t.vec('SUBTRACT', t.g('obj'), t.attr('lathe_c')); u = t.math('DIVIDE', t.vec('DOT_PRODUCT', d, t.attr('face_u'), 'Value'), t.attr('face_w', 'Fac')); v = t.math('DIVIDE', t.vec('DOT_PRODUCT', d, t.attr('face_v'), 'Value'), t.attr('face_h', 'Fac'))      # -.5 .. .5
    au, av = t.math('ABSOLUTE', u), t.math('ABSOLUTE', v); inn = t.mul(t.math('LESS_THAN', au, .43), t.math('LESS_THAN', av, .40)); rows = 7.; rv = t.math('FRACT', t.mul(t.add(v, .5), rows)); row = t.math('FLOOR', t.mul(t.add(v, .5), rows)); inrow = t.mul(t.math('GREATER_THAN', rv, .28), t.math('LESS_THAN', rv, .74))
    cells = t.n('CombineXYZ', {'X': t.math('FLOOR', t.mul(u, 74.)), 'Y': t.math('FLOOR', t.mul(v, rows*6)), 'Z': t.mul(t.g('rnd'), 99.)}).outputs[0]; let = t.math('GREATER_THAN', t.n('TexWhiteNoise', {'Vector': cells}).outputs[0], .42); gap = t.math('GREATER_THAN', t.n('TexWhiteNoise', {'Vector': t.n('CombineXYZ', {'X': t.math('FLOOR', t.mul(u, 13.)), 'Y': row, 'Z': t.mul(t.g('rnd'), 31.)}).outputs[0]}).outputs[0], .26)
    ink = t.mul(inn, inrow, let, gap); fr = t.mul(t.math('GREATER_THAN', t.math('MAXIMUM', t.sub(au, .455), t.sub(av, .440)), 0.), t.math('LESS_THAN', t.math('MAXIMUM', t.sub(au, .470), t.sub(av, .465)), 0.)); ink = t.math('MAXIMUM', ink, fr); n0, e = edges(t, .0008, 3); cr = crevice(t, .02, 3); c = t.mix(ink, (.62, .62, .61), (.015, .015, .015)); c = t.mix(t.mul(cr, .6), c, SOOT)
    return finish(t, t.n('BsdfPrincipled', {'Base Color': c, 'Metallic': t.sub(1.0, ink), 'Roughness': t.add(.28, t.mul(t.noise(t.g('co'), 25, 4), .14)), 'Normal': n0}), (.55, .55, .54), 1, .35)
def hose(name='hose'):
    """braided stainless hose: two families of wire crossing, 3 mm lay"""
    t = T(name); co = t.g('obj'); s = t.n('SeparateXYZ', {'Vector': t.vec('MULTIPLY', co, (1100., 1100., 1100.))}); x, y, z = s.outputs[0], s.outputs[1], s.outputs[2]; a_, b_ = t.math('SINE', t.add(x, y, z)), t.math('SINE', t.add(t.sub(x, y), z)); w = t.math('MAXIMUM', a_, b_); c_ = t.mix(t.ramp(w, -.2, .7), (.035, .033, .030), (.40, .39, .37)); cr = crevice(t, .03, 3); c_ = t.mix(t.mul(cr, .7), c_, SOOT)
    return finish(t, t.n('BsdfPrincipled', {'Base Color': c_, 'Metallic': 1.0, 'Roughness': .30, 'Normal': t.bump(w, .0006, 1.0)}), (.34, .33, .32), 1, .45)
def cutface_red(name='cutface_red'):
    """the sawn faces of a museum's cutaway: milled flat, primed, one coat of dull oxide red by brush; the cutter's arcs still show through, the edges are rubbed bright where the paint did not hold"""
    t = T(name); w = t.g('world'); co = t.g('co'); n0, e = edges(t, .0016, 6); lay = t.noise(w, 13, 1, .5, (1, 1, .14), dist=.3); hairs = t.noise(w, 380, 2, .6, (1, 1, .035)); m1, m2 = milled(t); med = t.noise(w, 6, 4, .6)
    c = t.mix(t.ramp(lay, .38, .64), (.112, .0215, .0140), (.090, .0180, .0125)); c = t.mix(t.mul(t.ramp(med, .42, .72), .25), c, (.090, .0160, .0110)); c = t.mix(t.mul(t.ramp(t.g('up'), .7, 1), .22), c, DUST); rub = t.mul(t.ramp(t.c['_near'], .97, .91), t.ramp(t.noise(w, 34, 4, .68), .42, .56), .8); c = t.mix(rub, c, (.30, .29, .275))
    return finish(t, t.n('BsdfPrincipled', {'Base Color': c, 'Metallic': t.mul(rub, .9), 'Roughness': t.add(.36, t.mul(t.sub(med, .5), .16), t.mul(hairs, .06)), 'Normal': t.bump(t.add(t.mul(hairs, .045), t.mul(lay, .12), t.mul(m2, .10)), .001, 1.0, n0)}), (.130, .018, .012), 0, .45)
def cutface_steel(name='cutface_steel'):
    """what is forged, drawn or turned stays steel where it is cut: the saw's face milled over with a wide head, arcs lying side by side, passes a hair higher or lower than each other; oiled against rust, a few finger marks"""
    t = T(name); n0, e = edges(t, .001, 3); med = t.noise(t.g('co'), 7, 4, .6); n = t.n('SeparateXYZ', {'Vector': t.vec('ABSOLUTE', t.g('normal'))}).outputs; p = t.n('SeparateXYZ', {'Vector': t.g('world')}).outputs; ix = t.math('GREATER_THAN', n[0], .6); iz = t.math('GREATER_THAN', n[2], .7); u = t.add(t.mul(ix, p[1]), t.mul(t.sub(1.0, ix), p[0])); v = t.add(t.mul(iz, p[1]), t.mul(t.sub(1.0, iz), p[2]))
    wide = .125; q = t.math('DIVIDE', t.add(v, .031), wide); i = t.math('FLOOR', q); d = t.sub(t.sub(q, i), .5); arc = t.math('SQRT', t.sub(.42, t.mul(d, d))); s = t.add(t.math('DIVIDE', u, wide), arc, t.mul(i, 3.37)); m = t.add(t.mul(line(t, s, 85., 2, .7), .6), t.mul(line(t, s, 19., 2, .6), .4)); pas = t.n('TexWhiteNoise', {'W': i}, noise_dimensions='1D').outputs[0]
    # the groove runs along the arc: du/dv = d/arc
    g = t.n('CombineXYZ', {'X': t.mul(t.sub(1.0, ix), t.math('DIVIDE', d, arc)), 'Y': t.add(t.mul(ix, t.math('DIVIDE', d, arc)), iz), 'Z': t.sub(1.0, iz)}).outputs[0]
    c = t.mix(t.mul(t.ramp(m, .36, .64), .30), (.41, .402, .388), (.29, .283, .272)); c = t.mix(t.mul(t.ramp(med, .48, .70), .30), c, (.20, .180, .152)); c = t.mix(t.mul(e, .5), c, (.60, .59, .57)); c = t.mix(t.mul(crevice(t, .012, 3), .5), c, (.09, .075, .06))
    return finish(t, t.n('BsdfPrincipled', {'Base Color': c, 'Metallic': .98, 'Roughness': t.add(.27, t.mul(t.sub(m, .5), .18), t.mul(pas, .015), t.mul(t.sub(med, .5), .10)), 'Normal': t.bump(t.mul(m, .065), .001, 1.0, n0), 'Anisotropic': .05, 'Tangent': across(t, g)}), (.36, .355, .345), 1, .42)
def glass(name='glass'):
    t = T(name); tr = t.n('BsdfTransparent', {'Color': (.93, .96, .95)}); gl = t.n('BsdfGlossy', {'Color': (1, 1, 1), 'Roughness': .02}); x = t.n('MixShader'); t.set(x.inputs[0], t.math('MULTIPLY', t.n('Fresnel', {'IOR': 1.5}).outputs[0], 1.0)); t.set(x.inputs[1], tr); t.set(x.inputs[2], gl); t.set(t.out.inputs[0], x); return t.m      # thin and straight through, no slow refraction
def glow(name='lamp_glow', col=(1, .93, .82), k=14):
    t = T(name); x = t.n('MixShader'); t.set(x.inputs[0], t.n('LightPath').outputs['Is Camera Ray']); t.set(x.inputs[1], t.n('Emission', {'Color': col, 'Strength': k})); t.set(x.inputs[2], t.n('Emission', {'Color': col, 'Strength': k*.6})); t.set(t.out.inputs[0], x); t.m.cycles.emission_sampling = 'NONE'; return t.m                       # seen and reflected; the light itself comes from lamps that picture.py puts beside it
def window(name='window'):
    """wired glass that nobody has cleaned: every pane its own grey, some patched with board; daylight behind it as far as DAY says"""
    t = T(name); p = t.n('SeparateXYZ', {'Vector': t.g('world')}).outputs; a = t.math('FLOOR', t.math('DIVIDE', t.add(p[0], p[1]), 1.06)); b = t.math('FLOOR', t.math('DIVIDE', p[2], 1.386)); r = t.n('TexWhiteNoise', {'Vector': t.n('CombineXYZ', {'X': a, 'Y': b, 'Z': 0.}).outputs[0]}, noise_dimensions='2D').outputs[0]; m = t.noise(t.g('world'), 1.4, 5, .66); on = t.mul(t.add(.55, t.mul(r, .6)), t.add(.5, t.mul(m, .9)), t.math('GREATER_THAN', r, .07)); c = t.mix(m, (.70, .84, 1.0), (.92, .95, .90))
    x = t.n('AddShader'); t.set(x.inputs[0], t.n('BsdfPrincipled', {'Base Color': (.020, .022, .024), 'Roughness': .25})); t.set(x.inputs[1], t.n('Emission', {'Color': c, 'Strength': t.mul(on, DAY)})); t.set(t.out.inputs[0], x); return t.m
def oil(name='oil'):
    t = T(name); return finish(t, t.n('BsdfPrincipled', {'Base Color': (.030, .016, .005), 'Roughness': .04, 'IOR': 1.48, 'Coat Weight': 1.0, 'Coat Roughness': .02, 'Normal': t.bump(t.noise(t.g('co'), 9, 2), .0006, .5)}), (.030, .016, .005), 0, .08)

GREEN = (.185, .255, .172)                                            # one tin for the whole engine
MAKE = dict(
    cast=lambda: metal('cast', (.185, .176, .166), .50, .004, grain=1.0, edge_tint=.8, dirt=.9, bright=(.40, .39, .37), smear=.05), cast_paint=lambda: painted('cast_paint', GREEN, .20, .0065, cast=1.0, dirt=1.9, pen=.3),
    paint_grey=lambda: painted('paint_grey', (.36, .375, .365), .30), paint_white=lambda: painted('paint_white', (.60, .585, .53), .22, age=.16, chips=.15), paint_green=lambda: painted('paint_green', GREEN, .20, dirt=1.3), paint_cream=lambda: painted('paint_cream', (.560, .550, .510), .22, age=.16, dirt=1.0, coat=.35, pen=.5), paint_red=lambda: painted('paint_red', (.36, .024, .016), .22), paint_blue=lambda: painted('paint_blue', (.022, .042, .100), .24, chips=.45, dirt=1.1), paint_yellow=lambda: painted('paint_yellow', (.600, .330, .012), .25, chips=.6, dirt=.6), rail_yellow=lambda: painted('rail_yellow', (.600, .330, .012), .25, chips=.8, rail=.55, dirt=.6), rail_green=lambda: painted('rail_green', GREEN, .22, chips=.8, rail=.7),
    turned=lambda: metal('turned', (.365, .355, .340), .36, .0008, marks=.9, aniso=.55, mill=.8, film=.40, streaks=.30, relief=.6), ground=lambda: drawn('ground', (.375, .366, .350), .33, used=0.0),        # journals and pins: plain satin. Turning rings finer than a pixel came out as tree bark in the large pictures
    chrome=lambda: metal('chrome', (.50, .505, .515), .12, .0006, edge_tint=.62, dirt=.6, smear=.03),
    forged=lambda: metal('forged', (.155, .143, .128), .38, .003, marks=.8, aniso=.35, mill=1.0, dirt=.9, bright=(.42, .40, .38), film=.40, scale=.75), web_steel=web, journal=journal, pin_oiled=lambda: journal('pin_oiled', .9), crown_burnt=burnt, wood=lambda: wood('wood', (.150, .098, .055)), cloth=cloth, paper=lambda: cloth('paper', (.50, .335, .190), 0., .35), packing=lambda: dull('packing', (.215, .088, .034), .6, vary=.95, dirt=1.0, chalk=.15), wire_rope=lambda: metal('wire_rope', (.062, .057, .052), .50, .0008, tarnish=.5, tcol=(.045, .036, .028), film=.6, dirt=1.0), stud_bright=lambda: metal('stud_bright', (.40, .39, .375), .30, .0008, marks=.7, aniso=.5, film=.35, streaks=.3), deck=lambda: metal('deck', (.120, .115, .108), .30, .002, marks=.8, aniso=.5, mill=1.0, film=.8, streaks=.4), steel=lambda: metal('steel', (.29, .282, .272), .38, .0012, tarnish=.45, tcol=(.135, .118, .105), dirt=.9, smear=.05, film=.12), stainless=lambda: metal('stainless', (.44, .43, .41), .36, .0008, marks=.30, aniso=.40, relief=.0, dirt=.75, tarnish=.18, tcol=(.26, .23, .19), prints=.25), stainless_hot=lambda: metal('stainless_hot', (.46, .44, .41), .27, .0008, dirt=.8, tarnish=.30, tcol=(.24, .17, .11), heat=.85),
    galv=galv, grating_galv=lambda: galv('grating_galv', 1.0), black_bolt=lambda: metal('black_bolt', (.052, .049, .048), .30, .0009, edge_tint=1.0, dirt=.7, bright=(.34, .33, .31), smear=.10, film=.45, tarnish=.25, tcol=(.085, .045, .026)), zinc_bolt=lambda: metal('zinc_bolt', (.43, .42, .375), .27, .0008, tarnish=.55, tcol=(.215, .165, .095), dirt=.9),
    liner=lambda: metal('liner', (.250, .243, .232), .42, .0010, marks=.8, aniso=.5, film=.12, hatch=True, streaks=.10, relief=.3), crown_steel=lambda: metal('crown_steel', (.33, .315, .295), .34, .0010, marks=.9, aniso=.5, soot=.95, film=.2, streaks=.5), weld_steel=weld_steel,
    brass=lambda: metal('brass', (.58, .39, .145), .22, .0008, marks=.4, aniso=.3, tarnish=.70, tcol=(.20, .125, .048), prints=.5), bronze=lambda: metal('bronze', (.46, .275, .125), .26, .001, marks=.5, aniso=.3, tarnish=.60, tcol=(.145, .085, .045)), copper=lambda: metal('copper', (.235, .105, .062), .33, .0008, tarnish=.55, tcol=(.120, .054, .034), dirt=.0, bright=(.30, .14, .085), union=(.60, .275, .160), prints=.4), white_metal=lambda: metal('white_metal', (.52, .51, .49), .34, .0008, marks=.4, aniso=.2, tarnish=.35, tcol=(.28, .265, .245)),
    rubber=lambda: dull('rubber', (.020, .020, .021), .58, chalk=.45), gasket=lambda: dull('gasket', (.10, .15, .13), .75, .0005), cladding=cladding, lagging=lagging, glass=glass, dial=dial, plate_text=plate_text,
    cable_black=lambda: dull('cable_black', (.018, .018, .020), .44, depth=.0001, chalk=.30), cable_grey=lambda: dull('cable_grey', (.21, .213, .215), .48, depth=.0001), hose=hose, plastic_red=lambda: dull('plastic_red', (.42, .020, .014), .32, depth=.00005), plastic_black=lambda: dull('plastic_black', (.026, .026, .028), .36, depth=.00006),
    cap_yellow=lambda: dull('cap_yellow', (.270, .150, .022), .55, .002, dirt=.95, vary=.6, chalk=.35), cap_black=lambda: metal('cap_black', (.082, .078, .074), .36, .0015, edge_tint=1.0, dirt=.9, bright=(.30, .29, .27), smear=.07, film=.40, tarnish=.25, tcol=(.060, .042, .030)), rod_ground=lambda: metal('rod_ground', (.440, .432, .418), .20, .0008, marks=.25, aniso=.35, relief=.1, film=.30, streaks=.25, smear=.025), drawn=drawn, cover_forged=lambda: metal('cover_forged', (.150, .142, .132), .42, .003, marks=.50, aniso=.25, dirt=.8, bright=(.40, .385, .36), smear=.07, relief=.25, rings=1.0, scuff=.80, film=.35, streaks=.25), nut_oiled=lambda: metal('nut_oiled', (.150, .142, .132), .27, .0010, marks=.7, aniso=.4, mill=.6, dirt=.95, bright=(.42, .40, .37), film=.75, tarnish=.4, tcol=(.070, .048, .032), streaks=.4, stick=.6),
    lamp_glow=glow, cutface_red=cutface_red, cutface_steel=cutface_steel, hot_steel=hot_steel, oil=oil)
NAMES = list(MAKE); _made = {}
RULES = [(re.compile(a), b, c) for a, b, c in (
    (r'^works\.wall_-?\d+_plastic_black', 'plastic_black', 'window'), (r'^hall\.floor_plate', 'paint_grey', 'floor'),                         # what a piece is called decides between cousins: (name of the kind, its material, what it gets). page/app/surfaces.js has the same list
    (r'^block\.cylinder_liner', 'turned', 'liner'), (r'^shaft\.(crank_web|counterweight)', 'forged|steel|turned|ground', 'web_steel'), (r'^shaft\.(main_journal|crankpin|journal_with|free_end_shaft)', 'ground|turned', 'journal'), (r'^running\.crosshead_pin$', 'ground', 'pin_oiled'), (r'^running\.guide_shoe$', 'cast', 'paint_cream'), (r'^bedplate\.main_stud$', 'black_bolt', 'stud_bright'), (r'^bedplate\.girder_top_pad$', 'ground', 'deck'), (r'^stand\.', 'paint_yellow', 'works_steel'), (r'^piston\.crown_forging$', 'forged|turned', 'crown_burnt'), (r'^piston\.crown_', 'turned', 'crown_steel'), (r'weld', 'steel', 'weld_steel'), (r'^(exhaust|turbo|valve)\..*bellows', 'stainless', 'stainless_hot'),
    (r'^cover\.(stud_cap|cock_guard)', 'paint_yellow|cast_paint|paint_green|cap_yellow', 'cap_black'), (r'^cover\.cylinder_cover', 'forged', 'cover_forged'), (r'^piston\.piston_rod$', 'ground', 'rod_ground'), (r'^(?!.*(flange|weld|collar|clip|cap|clamp|nut|seat|spacer|strut|slot_edge|circlip|tray|reducer|rivet|hose|screw)).*(pipe|tube|oil_[a-d]$|fuel_(return|supply)|steam_tracing|quill(?!_nonreturn))', 'steel|stainless', 'drawn'), (r'^cover\.(hydraulic_stud_nut|cover_stud|stud_washer)', 'turned|forged', 'nut_oiled'), (r'^cover\.(cover_stud|stud_washer)', 'ground', 'nut_oiled'),
    (r'grating|tread', 'galv', 'grating_galv'), (r'rail', 'paint_yellow', 'rail_yellow'), (r'^gallery\..*rail', 'paint_green', 'rail_green'),
    (r'^(gallery|pipes|fuel|wiring|running(?!\.(guide_shoe|piston_oil))|piston(?!\.(skirt|gland_housing)))\.|(main|crosshead|bottom_end|thrust)_shell|cylinder_(cover|liner)|crank_web|counterweight|_shaft|spindle|[._]pin|rod_|stud|bearing_cap|bottom_end|weld|jet|nozzle|drip_ring|strainer|cock|shim', 'cutface_red', 'cutface_steel'))]            # red is for castings and welded plate; what is forged, drawn or turned shows plain steel
def cousin(piece, material):
    piece = piece[8:] if piece.startswith('cutaway.') else piece
    for a, b, c in RULES:
        if material in b.split('|') and a.search(piece): return c
    return material
def reset(): _made.clear()                                              # a new, empty world
def floor():
    """the plates people walk on: thick green deck paint on chequer plate, worn to steel on the ways people take, a little oil"""
    t = T('floor'); p = t.g('world'); s = t.n('SeparateXYZ', {'Vector': p}); x, y = s.outputs[0], s.outputs[1]; c = .030; u, v = t.math('DIVIDE', x, c), t.math('DIVIDE', y, c); par = t.math('FLOORED_MODULO', t.add(t.math('FLOOR', u), t.math('FLOOR', v)), 2); fu, fv = t.sub(t.math('FRACT', u), .5), t.sub(t.math('FRACT', v), .5); a, b = t.mul(t.add(fu, fv), .7071), t.mul(t.sub(fu, fv), .7071); inv = t.sub(1.0, par); l = t.add(t.mul(a, par), t.mul(b, inv)); w = t.add(t.mul(b, par), t.mul(a, inv)); r = t.add(t.math('POWER', t.math('DIVIDE', t.math('ABSOLUTE', l), .55), 2), t.math('POWER', t.math('DIVIDE', t.math('ABSOLUTE', w), .15), 2)); loz = t.mul(t.ramp(r, 1.0, .5), t.ramp(t.g('up'), .9, .99))
    m = t.noise(p, 3.2, 6, .68); f = t.noise(p, 45, 4, .65); walk = t.math('MAXIMUM', t.ramp(t.math('ABSOLUTE', t.sub(x, 5.6)), 1.1, .2), t.ramp(t.math('ABSOLUTE', t.sub(x, -4.4)), 1.0, .2)); wear = t.math('MULTIPLY', t.ramp(t.add(t.mul(loz, .32), t.mul(m, .5), t.mul(walk, .22), t.mul(f, .12)), .60, .78), .75, True)
    c_ = t.mix(t.g('rnd'), (.085, .150, .115), (.070, .125, .098)); c_ = t.mix(t.mul(t.ramp(m, .42, .70), .5), c_, (.030, .050, .042)); c_ = t.mix(wear, c_, (.36, .355, .345)); oilf = t.ramp(t.noise(p, 1.1, 5, .66, off=(3, 9, 0), dist=.5), .60, .80); c_ = t.mix(t.mul(oilf, .6), c_, (.016, .012, .008))
    return finish(t, t.n('BsdfPrincipled', {'Base Color': c_, 'Metallic': t.mul(wear, .9), 'Roughness': t.sub(t.add(.30, t.mul(f, .18)), t.mul(oilf, .24)), 'Normal': t.bump(loz, .0018, 1.0)}), (.075, .12, .095), 0, .4)
def concrete():
    t = T('works_floor'); p = t.g('world'); s = t.n('SeparateXYZ', {'Vector': p}); m = t.noise(p, .35, 6, .66); f = t.noise(p, 6, 5, .66); g = t.noise(p, 90, 4, .6); jx, jy = [t.math('ABSOLUTE', t.sub(t.math('FRACT', t.math('DIVIDE', q, 6.0)), .5)) for q in s.outputs[:2]]; joint = t.math('GREATER_THAN', t.math('MAXIMUM', jx, jy), .4985)
    ax = t.math('ABSOLUTE', s.outputs[0]); lane = t.math('LESS_THAN', t.math('ABSOLUTE', t.sub(ax, 11.0)), .06); oilm = t.mul(t.ramp(t.noise(p, .30, 2, .5, off=(7, 2, 0)), .55, .85), t.ramp(ax, 11.0, 4.0), .45); c_ = t.mix(t.ramp(m, .35, .70), (.115, .118, .110), (.068, .068, .064)); c_ = t.mix(t.mul(t.ramp(f, .50, .72), .4), c_, (.040, .038, .034)); c_ = t.mix(t.mul(oilm, .85), c_, (.014, .011, .008)); c_ = t.mix(t.mul(lane, t.ramp(f, .70, .45)), c_, (.45, .27, .03)); c_ = t.mix(joint, c_, (.02, .02, .02))
    bay = t.n('TexWhiteNoise', {'Vector': t.vec('FLOOR', t.vec('DIVIDE', p, (6., 6., 6.)))}, noise_dimensions='2D').outputs[0]; c_ = t.mix(t.mul(bay, .30), c_, (.052, .050, .046))                                                             # slabs poured on different days
    worn = t.noise(p, 1.6, 5, .68, off=(2, 6, 0), dist=.4); c_ = t.mix(t.mul(t.ramp(worn, .54, .70), .45), c_, (.175, .172, .160))                                          # rubbed pale by feet and pallets
    trail = 0.
    for k, (cx, cy_, r) in enumerate(((9., -4., 13.2), (-13., 30., 14.6), (6., 21., 9.1), (-8., 9., 11.7))):                                                               # tyres of the fork lifts, two by two, in wide bends
        d = t.n('VectorMath', {'Vector': t.vec('SUBTRACT', t.vec('MULTIPLY', p, (1, 1, 0)), (cx, cy_, 0))}, operation='LENGTH').outputs['Value']; w_ = t.math('ABSOLUTE', t.sub(t.math('ABSOLUTE', t.sub(d, r)), .52)); trail = t.math('MAXIMUM', trail, t.mul(t.ramp(w_, .085, .055), t.ramp(t.noise(p, 1.1, 3, .6, off=(k*3., 1, 0)), .40, .62)))
    c_ = t.mix(t.mul(trail, .62, t.add(.6, t.mul(g, .6))), c_, (.018, .017, .016)); drop = t.ramp(t.noise(p, 2.4, 3, .55, off=(11, 4, 0)), .71, .75); c_ = t.mix(t.mul(drop, .8), c_, (.014, .011, .008)); oilm = t.math('MAXIMUM', oilm, t.mul(drop, .8))
    scr = t.mul(t.ramp(t.noise(p, 30, 2, .5, (1, .03, 1), dist=.5), .70, .74), t.ramp(t.noise(p, .9, 2, off=(5, 5, 0)), .50, .60)); c_ = t.mix(t.mul(scr, .5), c_, (.24, .235, .22))
    return finish(t, t.n('BsdfPrincipled', {'Base Color': c_, 'Roughness': t.sub(t.add(.26, t.mul(t.ramp(m, .3, .7), .16), t.mul(f, .16)), t.mul(oilm, .20)), 'Normal': t.bump(t.add(f, t.mul(g, .1)), .002, .3)}), (.09, .095, .09), 0, .3)
def chalk():
    """a line snapped or drawn with chalk on the floor: it sits on the high grains only and is trodden out in places"""
    t = T('chalk'); p = t.g('world'); on = t.mul(t.ramp(t.noise(p, 210, 3, .7), .42, .56), t.ramp(t.noise(p, 2.2, 4, .6), .36, .52), .85); x = t.n('MixShader'); t.set(x.inputs[0], on); t.set(x.inputs[1], t.n('BsdfTransparent')); t.set(x.inputs[2], t.n('BsdfDiffuse', {'Color': (.62, .62, .58)})); t.set(t.out.inputs[0], x); return t.m
MAKE.update(window=window, chalk=chalk, floor=floor, works_floor=concrete, bilge=lambda: painted('bilge', (.17, .055, .035), .22, dirt=1.4), hall_cream=lambda: painted('hall_cream', (.72, .685, .56), .33, age=.12, dirt=.7, chips=.5), hall_green=lambda: painted('hall_green', (.16, .30, .22), .30), works_sage=lambda: painted('works_sage', (.235, .215, .18), .45, age=.06, dirt=1.5, chips=.4), works_steel=lambda: painted('works_steel', (.120, .125, .115), .4, dirt=1.3))
ROOM = dict(hall=dict(paint_white='hall_cream', paint_green='hall_green'), works=dict(paint_white='works_sage', paint_grey='works_steel'))                                            # the rooms keep their own paint, so that the engine stands out from them
def get(name):
    if name not in MAKE: print('materials: no such name, cast_paint used instead:', name); name = 'cast_paint'
    if name not in _made:
        _made[name] = MAKE[name]()                                   # an error stops the picture: a grey stand-in would go unseen into a final one
    return _made[name]

def _round(p, n, ar, o, L):
    """axis of revolution by least squares on the face normals: on a turned part every one of them meets the axis. -> centre, direction, share of the wall that agrees"""
    if len(n) > 1500: k = np.random.default_rng(0).choice(len(n), 1500, p=ar/ar.sum()); n, p, ar = n[k], p[k], np.ones(1500)
    p = (p-o)/L; J = np.c_[n, np.cross(p, n)]; w = ar/ar.sum(); q = None
    for _ in range(6):
        A = (J*w[:, None]).T @ J; B = np.linalg.pinv(A[:3, :3], rcond=1e-6); C = A[3:, 3:]-A[3:, :3] @ B @ A[:3, 3:]; q = np.linalg.eigh((C+C.T)/2)[1][:, 0]; b = -B @ A[:3, 3:] @ q; r = np.abs(J @ np.r_[b, q]); w = ar/(1e-3+r); w /= w.sum()
    wall = np.abs(n @ q) < .985; W = ar[wall].sum(); c = o+np.cross(q, b)*L; d = (p*L+o)-c; d = d-(d @ q)[:, None]*q; good = r < .02
    return c, q, float((ar*good)[wall].sum()/W) if W > .03*ar.sum() else 0., float(W/ar.sum())
def prepare(mesh):
    """gives a kind what the materials ask for: axis, centre, radius and length if it was turned, the two directions across its face, its size; and swaps the material for a closer cousin when its name says so (RULES)"""
    n = len(mesh.polygons); m = len(mesh.vertices)
    if not n: return
    N = np.empty(n*3); mesh.polygons.foreach_get('normal', N); N = N.reshape(-1, 3); A = np.empty(n); mesh.polygons.foreach_get('area', A); C = np.empty(n*3); mesh.polygons.foreach_get('center', C); C = C.reshape(-1, 3); V = np.empty(m*3); mesh.vertices.foreach_get('co', V); V = V.reshape(-1, 3)
    w, E = np.linalg.eigh((N*A[:, None]).T @ N); k = 0 if (w[2]-w[1]) < (w[1]-w[0]) else 2; a = E[:, k]; i = int(np.argmax(np.abs(a)))
    if abs(a[i]) > .985: a = np.eye(3)[i]
    lo, hi = V.min(0), V.max(0); ext = hi-lo; c = (C*A[:, None]).sum(0)/max(A.sum(), 1e-12); mid = (lo+hi)/2; c = mid if np.abs(c-mid).max() < .02*ext.max() else c
    thin = int(np.argmin(ext)); f = a if k == 2 else np.eye(3)[thin]; up = np.array([0, 0, 1.]) if abs(f[2]) < .8 else np.array([0, 1., 0]); u = np.cross(up, f); u /= np.linalg.norm(u); v = np.cross(f, u); pu, pv = V@u, V@v; W, H = np.ptp(pu), np.ptp(pv)
    if H > W*1.05 and abs(f[2]) >= .8: u, v, W, H = v, -u, H, W
    q = 0.
    if n >= 8:
        try:
            ok = A > 1e-12; c1, a1, q1, wall = _round(C[ok], N[ok], A[ok], mid, ext.max()/2+1e-9)
            if q1 > .55 and np.abs(c1-mid).max() < 40*ext.max():
                j = int(np.argmax(np.abs(a1))); a1 = np.eye(3)[j] if abs(a1[j]) > .9995 else a1*np.sign(a1[j]); a, q = a1, 1.; c = c1+a1*((mid-c1) @ a1)
        except np.linalg.LinAlgError: pass
    d = V-c; t = d@a; rad = float(np.sqrt(np.maximum(0, (d**2).sum(1)-t**2)).max()); h = np.array([0, 0, 1.]) if abs(a[2]) < .9 else np.array([1., 0, 0]); lu = np.cross(h, a); lu /= np.linalg.norm(lu); lv = np.cross(a, lu)
    for key, val in (('lathe_a', a), ('lathe_c', c), ('face_u', u), ('face_v', v), ('lat_u', lu), ('lat_v', lv)): mesh[key] = [float(x) for x in val]
    mesh['lathe_r'] = rad; mesh['lathe_q'] = q; mesh['ax_lo'] = float(t.min()); mesh['ax_hi'] = float(t.max()); mesh['size'] = float(ext.max()); mesh['face_w'] = float(max(W, 1e-6)); mesh['face_h'] = float(max(H, 1e-6))
    if len(mesh.materials) and mesh.materials[0]:
        old = mesh.materials[0].name; new = cousin(mesh.name, old)
        if new != old: mesh.materials[0] = get(new)
