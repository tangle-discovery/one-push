"""Proof of the materials on real pieces, in the light of the real room.
  bash dense/slot.sh timeout 200 blender -b -P dense/swatch.py -- OUT.png [tile,tile,...] [px=420] [spp=32] [cols=4] [mats=FOLDER with another materials.py] [box]
Each tile is a real piece out of out/*.npz with the hardware that sits on it, hung up where the engine's top would be, photographed from close by at true scale. `box`: a plain light box instead of the room (faster)."""
import sys, os, math, time, json, re; t0 = time.time(); D = os.path.dirname(os.path.abspath(__file__)); A = sys.argv[sys.argv.index('--')+1:]; opt = dict(a.split('=', 1) if '=' in a else (a, '1') for a in A[1:]); sys.path[:0] = [opt['mats']]*('mats' in opt)+[D]
import bpy, numpy as np, bl, materials as Mt; from mathutils import Vector, Matrix; from layout import CYL
OUT = A[0]; PX, SPP, COLS = int(opt.get('px', 420)), int(opt.get('spp', 32)), int(opt.get('cols', 4))
# name: (subsystems, kinds by regular expression, cylinder number or 0 for any, camera direction, part of the size that fills the picture, look at: fractions of the box)
TILES = dict(
    cut=('cutaway', r'^(block\.(cylinder_|water_jacket|liner)|piston\.|cover\.cylinder_cover)', 3, (-1, -.42, .22), .36, (.4, .5, .74)), rod=('cutaway', r'^(running|shaft)\.', 3, (-1, -.55, .25), .42, (.45, .5, .62)),
    clad=('exhaust', r'cladding_(sheet|band|screw|rivet)|band_buckle|stub_(cladding|collar)', 4, (-1, -.55, .55), .55, (.35, .5, .6)), cage=('valve', r'.*', 4, (-1, -.8, .55), .62, (.5, .5, .62)), pin=('shaft', r'^crankpin|crank_web', 4, (-.5, -1, .55), .55, (.5, .5, .75)), coverx=('cover', r'.*', 4, (-1, -.7, .9), .5, (.35, .4, .75)),
    stud=('cover', r'.*', 4, (-1, -.5, .8), .16, (.15, .5, .97)), door=('frame', r'door', 4, (-1, -.55, .2), .5, (.3, .5, .6)), liner=('block', r'^cylinder_liner', 4, (-.45, -.35, 1), .42, (.5, .5, .95)), crown=('piston', r'crown|ring_|rings?', 4, (-1, -.5, .75), .75, (.5, .5, .8)),
    arch=('fuel', r'.*arch.*', 4, (-1, -.6, .3), .5, (.5, .5, .8)), bellow=('valve|exhaust', r'bellows|stub_flange|^stub', 4, (-1, -1, .5), .55, (.4, .5, .5)), grating=('gallery', r'grating|rail|stanchion|toe', 4, (-1, -.9, .6), .28, (.3, .4, .5)), motion=('running', r'.*', 4, (-1, -.8, .35), .32, (.5, .5, .85)), jacket=('block', r'^cylinder_block$|water_jacket|jacket', 4, (-1, -.5, .5), .5, (.2, .4, .7)), boxes=('wiring', r'.*', 4, (-1, -.5, .4), .3, (.3, .5, .7)), pipes=('pipes', r'.*', 4, (-1, -.7, .4), .3, (.3, .5, .6)), turbo=('turbo', r'casing|silencer|cladding|bellows|bolt|nut|flange', 0, (.8, -1, .5), .5, (.5, .5, .5)))
T = A[1].split(',') if len(A) > 1 and '=' not in A[1] and A[1] != 'box' else list(TILES)
_f = os.path.join(opt.get('mats', ''), 'tiles.txt'); T = open(_f).read().split() if 'mats' in opt and os.path.exists(_f) else T                    # the choice may still change while the job waits in line
ROOM = os.path.join(D, '../look/dense/room_hall.blend')
BOX = 'box' in opt or not os.path.exists(ROOM)
if not BOX: bpy.ops.wm.open_mainfile(filepath=ROOM)
else: bpy.ops.wm.read_factory_settings(use_empty=True)
import traceback
def safe(n):
    try: return Mt.get(n)
    except Exception: print('BROKEN', n, traceback.format_exc()[-700:], flush=True); Mt._made[n] = bpy.data.materials.new(n); return Mt._made[n]
for n in Mt.NAMES: safe(n)
S = bpy.context.scene; print('ROOM', round(time.time()-t0, 1), 's', flush=True)
def lamp(at, to, w, sx, sy, col):
    d = bpy.data.lights.new('l', 'AREA'); d.shape = 'RECTANGLE'; d.size, d.size_y, d.energy, d.color = sx, sy, w, col; o = bpy.data.objects.new('l', d); S.collection.objects.link(o); o.location = at; o.rotation_euler = (Vector(to)-Vector(at)).to_track_quat('-Z', 'Y').to_euler()
NPZ = {}; views = []; k = 0
for name in T:
    subs, rx, cyl, dr, fill, look = TILES[name]; got = []; lo, hi = np.full(3, 1e9), np.full(3, -1e9); at = Vector((0, 1.5+4.6*(k % 6), 9.4+4.0*(k//6))); k += 1; col = bpy.data.collections.new(name)
    for s in subs.split('|'):
        if s not in NPZ: d = np.load(f"{D}/{'out_cut' if s == 'cutaway' else 'out'}/{s}.npz"); NPZ[s] = d, json.loads(str(d['meta'])), {q: d[q] for q in ('part', 'T', 'cyl')}, {}
        d, meta, z, box = NPZ[s]; ok = [i for i, m in enumerate(meta) if re.search(rx, m['name'])]; near = np.abs(z['T'][:, 1, 3]-CYL[max(cyl, 1)-1]) < (1300 if cyl else 1e9)
        for j in np.nonzero(((z['cyl'] == cyl) | (z['cyl'] == 0) if cyl else True) & np.isin(z['part'], ok) & near)[0]:
            i = int(z['part'][j]); W = z['T'][j].astype(float)
            if i not in box: v = d[f'v{i}']; f = v.min(0), v.max(0); box[i] = np.array([[f[a][0], f[b][1], f[c][2], 1] for a in (0, 1) for b in (0, 1) for c in (0, 1)])
            c = box[i] @ W.T; got.append((s, i, W)); lo, hi = np.minimum(lo, c[:, :3].min(0)), np.maximum(hi, c[:, :3].max(0))
    if not got: print('EMPTY', name); continue
    mid = (lo+hi)/2; made = {}
    for s, i, W in got:
        if (s, i) not in made: d, meta = NPZ[s][:2]; made[s, i] = me = bl.mesh(f"{s}.{meta[i]['name']}", d[f'v{i}'], d[f'f{i}'], safe(meta[i]['material'])); Mt.prepare(me)
        W = W.copy(); W[:3, 3] = (W[:3, 3]-mid)/1000+np.array(at); o = bpy.data.objects.new(made[s, i].name, made[s, i]); o.matrix_world = Matrix(W.tolist()); col.objects.link(o)
    S.collection.children.link(col); size = float((hi-lo).max())/1000*fill; tgt = at+Vector([(f-.5)*x/1000 for f, x in zip(look, hi-lo)]); dv = Vector(dr).normalized(); views.append((name, tgt+dv*size*1.75, tgt)); print('TILE', name, len(got), 'pieces', len(made), 'kinds', [round(x) for x in hi-lo], 'mm', round(time.time()-t0, 1), 's', flush=True)
    if BOX:
        side = dv.cross(Vector((0, 0, 1))).normalized(); r = size*1.6
        for a, z, e, w in ((-1.0, 1.1, 34, .12), (.25, 1.5, 26, .10), (1.3, .8, 12, .5)): lamp(tgt+side*a*r+dv*r*.4+Vector((0, 0, z*r)), tgt, e*r*r*1.3, w*r, 1.6*r, (1, .96, .9) if a < 1 else (.88, .94, 1))
if BOX: w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; t_ = w.node_tree; g_ = t_.nodes.new('ShaderNodeNewGeometry'); z_ = t_.nodes.new('ShaderNodeSeparateXYZ'); q_ = t_.nodes.new('ShaderNodeValToRGB'); m_ = t_.nodes.new('ShaderNodeMapRange'); m_.inputs[1].default_value = 1; m_.inputs[2].default_value = -1; t_.links.new(g_.outputs['Incoming'], z_.inputs[0]); t_.links.new(z_.outputs[2], m_.inputs[0]); t_.links.new(m_.outputs[0], q_.inputs[0]); t_.links.new(q_.outputs[0], t_.nodes['Background'].inputs[0]); el = q_.color_ramp.elements; el[0].color = (.05, .055, .05, 1); el[1].color = (.62, .62, .58, 1); el.new(.46).color = (.10, .12, .11, 1); el.new(.54).color = (.34, .33, .29, 1); t_.nodes['Background'].inputs[1].default_value = .55
c = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', c); S.collection.objects.link(co); S.camera = co; c.angle = math.radians(34); c.clip_start = .02
r = S.render; r.engine = 'CYCLES'; q = S.cycles; q.samples = SPP; q.use_denoising = True; q.denoiser = 'OPENIMAGEDENOISE'; q.max_bounces = 4; q.diffuse_bounces = 2; q.glossy_bounces = 3; q.transparent_max_bounces = 8; q.sample_clamp_indirect = 6; q.use_light_tree = True; r.threads_mode = 'FIXED'; r.threads = 8; r.use_persistent_data = True; r.resolution_x = r.resolution_y = PX; r.resolution_percentage = 100
S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'; S.view_settings.exposure = float(opt.get('ev', 0)); r.image_settings.file_format = 'PNG'; r.image_settings.color_depth = '8'; tmp = os.path.splitext(OUT)[0]
for n, (name, p, t) in enumerate(views): co.location = p; co.rotation_euler = (t-p).to_track_quat('-Z', 'Y').to_euler(); r.filepath = f'{tmp}_{name}.png'; bpy.ops.render.render(write_still=True); print('SHOT', name, round(time.time()-t0, 1), 's', flush=True)
