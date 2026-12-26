"""The empty engine room seen all round from one point over the engine: the light the page reflects.  blender -b -P env.py -- OUT.exr [x,y,z] [width] [samples]
The room itself is not in the repository: dense/picture.py makes look/dense/room_hall.blend the first time it draws the hall."""
import bpy, sys, math, os
a = sys.argv[sys.argv.index('--')+1:]; out = a[0]; at = [float(x) for x in a[1].split(',')] if len(a) > 1 else (-.8, 9.5, 11.6); W = int(a[2]) if len(a) > 2 else 512; spp = int(a[3]) if len(a) > 3 else 96
bpy.ops.wm.open_mainfile(filepath=os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../look/dense/room_hall.blend')); S = bpy.context.scene
for q in bpy.data.lights: q.energy *= .5 if q.type == 'AREA' and q.shape == 'RECTANGLE' and q.size_y > 1 else 1
def key(at, to):                                        # the strong lamps of the opening picture, seen as bright panels
    from mathutils import Vector
    d = bpy.data.lights.new('k', 'AREA'); d.energy = 2400; d.color = (1, .93, .83); d.shape = 'RECTANGLE'; d.size = 1.2; d.size_y = .8; o = bpy.data.objects.new('k', d); S.collection.objects.link(o); o.location = at; o.rotation_euler = Vector(to).to_track_quat('-Z', 'Y').to_euler()
for y in (-1.5, 11.5): key((-5.0, y, 13.4), (6.0, 7.0, -5.0))
w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; b = w.node_tree.nodes['Background']; b.inputs[0].default_value = (.72, .80, .90, 1); b.inputs[1].default_value = .06
c = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', c); S.collection.objects.link(o); S.camera = o; o.location = at; o.rotation_euler = (math.radians(90), 0, 0); c.type = 'PANO'; c.clip_start = .3
try: c.panorama_type = 'EQUIRECTANGULAR'
except Exception: c.cycles.panorama_type = 'EQUIRECTANGULAR'
r = S.render; r.engine = 'CYCLES'; k = S.cycles; k.samples = spp; k.use_denoising = True; k.denoiser = 'OPENIMAGEDENOISE'; k.max_bounces = 4; k.sample_clamp_indirect = 8; k.use_light_tree = True; r.threads_mode = 'FIXED'; r.threads = 8; r.resolution_x, r.resolution_y = W, W//2; r.image_settings.file_format = 'OPEN_EXR'; r.image_settings.color_depth = '16'; r.filepath = out; S.use_nodes = False; bpy.ops.render.render(write_still=True); print('ENV', out)
