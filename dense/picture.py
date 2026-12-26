"""One or many pictures from the solids, drawn with Cycles on the farm's cards:
  blender -b -P dense/picture.py -- JOBS.json FOLDER   list of shots {"view": name in views.py, "name": file, "w": 3840, "spp": 1024, "crop": [x0,x1,y0,y1] shares of the frame from the lower left, and any key of the view to change}
  shoot.sh sends it, develop.py makes the photograph from what comes back.
Written: FOLDER/NAME.exr, linear light, the plain picture and beside it the one with the last grain taken out (layer.denoised). Shots that show the same pieces share one loading.
Engine from out/*.npz, room from out/hall.npz (hall.py) or out/works.npz (works.py), both turned to the maker's frame by real.py."""
import sys, os, json, math, time; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); t0 = time.time()
import bpy, numpy as np, bl, real, materials as Mt; from layout import *; from mathutils import Vector, Matrix; from views import VIEWS
def say(*a): print(f'{time.time()-t0:6.0f} s', *a, flush=True)
def lamp(at, to, watt, size, sy=None, y=None, col=(1, 1, 1), spread=None, point=False):
    d = bpy.data.lights.new('l', 'POINT' if point else 'AREA'); d.energy = watt; d.color = col; o = bpy.data.objects.new('l', d); bpy.context.scene.collection.objects.link(o); o.visible_camera = False
    if point: d.shadow_soft_size = size; o.location = at; return o
    d.shape = 'RECTANGLE'; d.size = size; d.size_y = sy or size
    if spread: d.spread = math.radians(spread)
    zz = -Vector(to).normalized(); yy = Vector(y) if y is not None else zz.orthogonal(); yy = (yy-zz*yy.dot(zz)).normalized(); xx = yy.cross(zz); o.matrix_world = Matrix.Translation(Vector(at)) @ Matrix((xx, yy, zz)).transposed().to_4x4(); return o
LIFT = 9640                                                            # the works' floor comes up to the engine's foot
def fittings(f, k, tint=None, warm=1., sky=1.):
    """the lamps that hang in the room and under the galleries, each a light of its own"""
    for i, q in enumerate(json.load(open(f))):
        at, to, y = real.point(q['at'])/1000+np.array((0, 0, LIFT/1000 if f.endswith('works_lights.json') else 0)), real.direction(q.get('to', (0, 0, -1))), real.direction(q['y']) if 'y' in q else None; tone = ((1, .93, .82), (1, .96, .89), (.93, .97, 1))[i*7 % 3]; a = dict(at=at, to=to, y=y); z = [x/1000 for x in q.get('size', (0, 0))]
        if q.get('point'): lamp(at, to, 18*k, .06, col=(1, .80, .58), point=True)
        elif q.get('sky'): lamp(**a, watt=1500*k*sky, size=z[0], sy=z[1], col=(.86, .94, 1), spread=150)
        elif q.get('bay'): lamp(**a, watt=560*k*warm, size=.8, col=(1, .80, .52), spread=125)
        elif q.get('flood'): lamp(**a, watt=420*q['w']*k, size=.32, sy=.24, col=(1, .93, .82), spread=130)
        else: lamp(**a, watt=55*q['w']*k, size=.17, sy=1.2, col=tint or tone)
def gpu():
    """the cards of the farm; elsewhere whatever cards this computer has, else its processors"""
    try: import farm_gpu; return farm_gpu.on()
    except ImportError: pass
    P = bpy.context.preferences.addons['cycles'].preferences
    for kind in ('OPTIX', 'CUDA', 'HIP', 'METAL', 'ONEAPI'):
        try: P.compute_device_type = kind; P.get_devices()
        except Exception: continue
        if any(d.type == kind for d in P.devices):
            for d in P.devices: d.use = d.type == kind
            bpy.context.scene.cycles.device = 'GPU'; return say('draws on', kind)
    say('no graphics card found: draws on the processors, slowly')
def stage(V, body=None):
    """an empty world, the room, the pieces"""
    bpy.ops.wm.read_factory_settings(use_empty=True); Mt.reset(); Mt.WET, Mt.DAY = V.get('wet', 0.), V.get('windows', 0.); bl.BODY.clear(); S = bpy.context.scene; bl.PREP, bl.COUSIN = Mt.prepare, Mt.cousin; room = V.get('room', 'hall')
    if room != 'none': bl.load_fast([room], lambda n: Mt.get(Mt.ROOM[room].get(n, n)), V.get('room_keep'), (lambda *a: (0, 0, LIFT)) if room == 'works' else None, true=True)
    folder = f"{HERE}/{V.get('folder', 'out')}"; keep = V.get('keep'); at_ = None if body or 'move' in V else crank(V); body = body or at_ and at_[0]
    if 'near' in V: *at, far = V['near']; old = keep; at = real.point(at); keep = lambda s, n, c, T: np.linalg.norm(T[:3, 3]-at) < far and (not old or old(s, n, c, T))       # trials only: the pieces within so many millimetres of a place
    bl.load_fast([s for s in V.get('subs', SUBS)], Mt.get, keep, V.get('move'), folder=folder, true=True, body=body); say('loaded')
    if at_: at_[1]()
    if room == 'hall':                                                 # tank top under the plates
        me = bpy.data.meshes.new('bilge'); a, b, z = 2.32, -2.75, Z_FLOOR/1000; y0, y1 = real.point((0, 25800, 0))[1]/1000, real.point((0, -2100, 0))[1]/1000; me.from_pydata([(-a, y0, b), (a, y0, b), (a, y1, b), (-a, y1, b)]+[v for x in (-a, a) for v in ((x, y0, b), (x, y1, b), (x, y1, z-.01), (x, y0, z-.01))], [], [tuple(range(4*i, 4*i+4)) for i in range(3)]); me.materials.append(Mt.get('bilge')); S.collection.objects.link(bpy.data.objects.new('bilge', me))
    if room == 'works': z = Z_FLOOR/1000; me = bpy.data.meshes.new('floor'); me.from_pydata([(-34, -92, z), (34, -92, z), (34, 60, z), (-34, 60, z)], [], [(0, 1, 2, 3)]); me.materials.append(Mt.get('works_floor')); S.collection.objects.link(bpy.data.objects.new('floor', me))
def crank(V):
    """all moving parts of a still at one crank position of motion.json, V['deg'] or the one the parts are stored at. They are drawn with needles shut and measuring pistons at rest, whatever the angle: here pumps, needles, valves and pistons are put where that one angle has them. Only when fits.sh found the frozen solids and the motion to belong together"""
    f = HERE+'/../fits.txt'; ok = os.path.exists(f) and open(f).read().strip().endswith('they belong together')
    if not ok: POSE.update(posed=False, crank=None); return say('NOT POSED: the solids are not those of this motion.json; moving parts as they are stored')
    import motion, film; deg = V.get('deg', motion.MO['stored']); film.in_step(motion, None); POSE.update(posed=True, table='worked out in the job, trial only' if 'trial only' in open(f).read() else 'motion.json', crank=deg % 360, cylinder_1='degrees after its top dead centre')
    def body(s, k, n, c, T):
        if s == 'rig': return [None]*len(k)                               # scenery stands still
        return [None if x == 'still' else (x, int(q)) for x, q in zip(film.fast_groups(motion, s, k, n, c, T), c)]
    def go():
        d = deg+(1e-6 if deg == motion.MO['stored'] else 0)             # motion.pose gives "as stored" for the stored angle itself
        for key in list(bl.BODY): m = real.W@motion.pose(key[0], key[1] or 1, d)@real.W; m[:3, 3] /= 1000; bl.BODY[key].matrix_world = Matrix(m.tolist())
        say(len(bl.BODY), 'bodies at', round(deg % 360, 2), 'degrees')
    return body, go
POSE = {}
def light(V):
    for o in [o for o in bpy.data.objects if o.type == 'LIGHT']: bpy.data.objects.remove(o)
    room = V.get('room', 'hall')
    if room != 'none': fittings(f'{HERE}/out/{room}_lights.json', V.get('tube', 1.), warm=V.get('warm', 1.), sky=V.get('day', 1.))
    if 'gallery' in V.get('subs', SUBS) and 'move' not in V: fittings(f'{HERE}/out/gallery_lights.json', V.get('under', V.get('tube', 1.)), V.get('undercol'))
    for q in V.get('key', ()): lamp(**q)
    S = bpy.context.scene; w = S.world = bpy.data.worlds.new('w'); w.use_nodes = True; b = w.node_tree.nodes['Background']; b.inputs[0].default_value = (.72, .80, .90, 1); b.inputs[1].default_value = V.get('sky', .02)
def shoot(V, name, out):
    S = bpy.context.scene; c = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', c); S.collection.objects.link(o); S.camera = o; p, g = Vector(V['pos']), Vector(V['tgt']); o.location = p; o.rotation_euler = (g-p).to_track_quat('-Z', 'Y').to_euler()
    c.sensor_width = 36; c.sensor_fit = 'HORIZONTAL'; c.lens = V['mm']; c.clip_start = V.get('clip', .05); c.clip_end = 300; c.shift_x, c.shift_y = V.get('shift', (0, 0)); c.dof.use_dof = True; c.dof.focus_distance = V.get('focus', (g-p).length); c.dof.aperture_fstop = V.get('f', 8); c.dof.aperture_blades = 9
    r = S.render; k = S.cycles; r.engine = 'CYCLES'; k.samples = V.get('spp', 256); k.seed = V.get('seed', 0); k.use_adaptive_sampling = True; k.adaptive_threshold = V.get('noise', .008); k.adaptive_min_samples = 64; k.max_bounces = V.get('bounces', 8); k.diffuse_bounces = V.get('diffuse', 4); k.glossy_bounces = 5; k.transparent_max_bounces = 16; k.sample_clamp_direct = 0; k.sample_clamp_indirect = 6; k.blur_glossy = .5; k.caustics_reflective = False; k.use_light_tree = True; r.use_persistent_data = True; r.film_transparent = False
    k.use_denoising = True; k.denoiser = 'OPENIMAGEDENOISE'; k.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; k.denoising_prefilter = 'ACCURATE'; S.view_layers[0].cycles.denoising_store_passes = True; S.view_layers[0].use_pass_z = True
    W = V.get('w', 1920); r.resolution_x, r.resolution_y, r.resolution_percentage = W, round(W/V['asp']), 100; r.use_border = 'crop' in V
    if 'crop' in V: r.use_crop_to_border = True; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = V['crop']
    gpu(); k.denoiser = 'OPENIMAGEDENOISE'
    for q in dir(r):
        if q.startswith('use_stamp'): setattr(r, q, False)            # no path, host, date or time in the picture's own data
    S.use_nodes = True; t = S.node_tree; t.nodes.clear(); a = t.nodes.new('CompositorNodeRLayers'); f = t.nodes.new('CompositorNodeOutputFile'); f.base_path = out; f.format.file_format = 'OPEN_EXR_MULTILAYER'; f.format.color_depth = '16'; f.format.exr_codec = 'ZIP'; f.file_slots.clear(); t.nodes.new('CompositorNodeComposite'); t.links.new(a.outputs['Image'], t.nodes[-1].inputs[0])
    for n, q in (('plain', 'Noisy Image'), ('clean', 'Image'), ('depth', 'Depth')): f.layer_slots.new(n); t.links.new(a.outputs[q], f.inputs[-1])
    f.base_path = f'{out}/{name}_'; S.frame_set(V.get('frame', 1)); t1 = time.time(); bpy.ops.render.render(write_still=False); g_ = f'{out}/{name}_{S.frame_current:04d}.exr'; os.path.exists(g_) and os.replace(g_, f'{out}/{name}.exr'); 'frame' in V or json.dump(dict(view=V.get('view'), **POSE, caption=__import__('views').caption(V['view'], POSE) if V.get('view') else None), open(f'{out}/{name}.data.json', 'w')); say('SHOT', name, f'{time.time()-t1:.0f} s'); bpy.data.objects.remove(o)
def card():
    try: import subprocess; say(subprocess.run(['nvidia-smi', '--query-gpu=memory.used,memory.total', '--format=csv,noheader'], capture_output=True, text=True).stdout.replace('\n', '; '))
    except OSError: pass
if __name__ == '__main__':
    a_ = sys.argv[sys.argv.index('--')+1:]; J = json.load(open(a_[0])); out = os.path.abspath(a_[1]); os.makedirs(out, exist_ok=True); last = None
    for j in J:
        V = {**VIEWS[j['view']], **j}; k = str([V.get(x) for x in ('room', 'subs', 'folder', 'keep', 'move', 'room_keep', 'near', 'wet', 'windows')])
        try:
            if k != last: stage(V); last = k
            light(V); shoot(V, j['name'], out); card()
        except Exception as x: import traceback; traceback.print_exc(); say('FAILED', j['name'], x)
