"""A quick look at your own work, through the queue:
  sh dense/look.sh NAMES --cam x,y,z --at x,y,z [--fov 35] [--w 640] [--h 420] [--spp 12] [--cut x=0 | y=-300 | x>0 ...] [--box x0,x1,y0,y1,z0,z1] [--only part,part] [--rich: the picture-maker's materials, slower] [--out file.png]
NAMES: bedplate or bedplate,frame. Coordinates in layout millimetres. --cut x=0 takes away everything whose origin lies at x<0 (camera side negative); --cut 'x>0' the other side: whole pieces are dropped. For a true section use dense/section.py first.
--box keeps only pieces whose origin lies in the box."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import argparse, bpy, math, time; from bl import *; from mathutils import Vector
p = argparse.ArgumentParser(); p.add_argument('names'); p.add_argument('--rich', action='store_true'); p.add_argument('--cam', required=True); p.add_argument('--at', required=True)
for k, v in dict(fov=35., w=640, h=420, spp=12).items(): p.add_argument('--'+k, type=type(v), default=v)
for k in ('cut', 'box', 'only', 'out', 'folder'): p.add_argument('--'+k)
_v = sys.argv[sys.argv.index('--')+1:]; _w = []
while _v:                                              # so that --cam -3100,0,8600 works without an equals sign
    q = _v.pop(0); _w.append(q+'='+_v.pop(0) if q in ('--cam', '--at', '--box', '--cut', '--only', '--out', '--folder') and _v else q)
a = p.parse_args(_w); bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; t0 = time.time()
V = lambda s: [float(x) for x in s.split(',')]; B = V(a.box) if a.box else None; only = a.only.split(',') if a.only else None
def keep(s, n, c, T):
    if only and not any(n.startswith(o) for o in only): return False
    if B and not all(B[2*i] <= T[i, 3] <= B[2*i+1] for i in range(3)): return False
    if a.cut: i = 'xyz'.index(a.cut[0]); q = float(a.cut[2:]); return T[i, 3] >= q-1 if a.cut[1] == '=' else T[i, 3] <= q+1 if a.cut[1] == '>' else T[i, 3] >= q-1
    return True
import bl
if a.rich: bl.PREP = bl.prepare
bl.load_fast(a.names.split(','), bl.rich if a.rich else plain_materials, keep, folder=a.folder)
c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); S.collection.objects.link(c); S.camera = c; e, t = Vector(V(a.cam))/1000, Vector(V(a.at))/1000; c.location = e; c.rotation_euler = (t-e).to_track_quat('-Z', 'Y').to_euler(); c.data.angle = math.radians(a.fov); c.data.clip_start = .02; c.data.clip_end = 500
w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.55, .62, .70, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .55; d = (e-t).length
for k, (dx, pw, sz) in enumerate(((-.9, 60, .5), (1.1, 22, .9))):
    l = bpy.data.lights.new(f'l{k}', 'AREA'); l.energy = pw*d*d*.9; l.size = sz*d; o = bpy.data.objects.new(f'l{k}', l); S.collection.objects.link(o); s = (e-t).cross(Vector((0, 0, 1))).normalized(); o.location = e-s*dx*d*.7+Vector((0, 0, d*.7)); o.rotation_euler = (t-o.location).to_track_quat('-Z', 'Y').to_euler()
S.render.engine = 'CYCLES'; S.cycles.samples = a.spp; S.cycles.use_denoising = True; S.cycles.max_bounces = 3; S.cycles.device = 'CPU'; S.render.threads_mode = 'FIXED'; S.render.threads = 8; S.render.resolution_x, S.render.resolution_y = a.w, a.h; S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'; S.render.filepath = a.out or f"{HERE}/shots/{a.names.split(',')[0]}.png"; bpy.ops.render.render(write_still=True); print('SHOT', S.render.filepath, round(time.time()-t0, 1), 's')
