"""Can anything flow out of every pipe mouth into what it ends on? THE WHOLE ENGINE. ends.py asks whether an end stands on something; this asks whether that something is open.
  . ~/shop/env.sh; python3 dense/through.py [--jobs 4] [--folder dir] [--only fuel,cover] [--all] [--dropped] [--count: only what is looked at and what is thrown out]      exit 1 while a mouth is shut without a reason
  python3 dense/through.py --test                                                                   the test of the test, also run before every real run

1. A mouth is a flat ring at the end of a pipe-like piece (by the last noun of its name, nouns.py), bore 6 and more.
2. A plug of .7 of the bore is pushed from 12 inside the mouth to 45 beyond. Metal over less than 80 % of it: open (a hole of .3 of the bore leaves 82 %). That is quick and settles most.
3. The rest (also every bend and tee, whose far wall stands before the plug) is flooded: the space round the mouth is cut into cells of 1/12 of the bore, any metal in a cell fills it, and a ball of .3 of the bore starts inside
   the pipe. If it can roll out of a box of 1.2 bores, at least 40, on each side of the mouth, the mouth is open; its way back down the pipe is barred. If not, it is SHUT, and the piece with the most metal in the plug's way is named.
What it does not see: what lies farther on than that box; ends that are not a flat round ring; bores under 6; a passage narrower than .3 of the bore counts as shut and wants its reason in CLOSED."""
import sys, os, json, time, argparse, collections, fnmatch, re, multiprocessing as mp
os.environ.setdefault('OMP_NUM_THREADS', '1'); os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
import numpy as np, manifold3d as m3
from PIL import Image, ImageDraw
from scipy import ndimage as nd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import ends, nouns; from calm import calm
# (mouth, what shuts it, greatest number of places, why it is shut on the real machine)
CLOSED = [
    ('bedplate.thrust_flange_in', 'bedplate.thrust_housing_lower', 1, 'the oil turns here: a pocket 67 wide and 32 deep in the wall of the housing, from its side a bore of 26 along the wall to the two ring pipes of bore 24'),
    ('valve.pipe_nipple_16', 'valve.*', 14, 'sealing air for the spindle leaves the spring air through an orifice of 3 in the block: narrow on purpose'),
    # blind ends of mains, plugs and caps
    ('pipes.*', 'pipes.blank_flange_*', 40, 'blind end of a main'),
    ('pipes.*', 'pipes.connection_blank_*', 110, 'connection to the ship, blanked until the engine is installed'),
    ('pipes.washing_*_line_*', 'pipes.tube_cap_25', 2, 'capped end of the line'), ('pipes.heating_*_line_*', 'pipes.tube_cap_48', 2, 'capped end of the line'), ('pipes.control_air_link*', 'pipes.air_reducing_valve', 2, 'bought reducing valve, its inside is not drawn'),
    ('pipes.control_air_inlet_4*', 'pipes.air_reducing_valve', 2, 'bought reducing valve, its inside is not drawn'), ('pipes.oil_mist_tube', 'pipes.tube_blind_nut_12', 7, 'blind nut on an unused end'),
    ('pipes.connection_tube_*', 'pipes.end_valve_cap_*', 8, 'end valve with its cap on'),
    ('air.*', 'air.header_blind_flange', 6, 'blind end of the drain header'),
    ('exhaust.*', 'exhaust.soot_blind_flange', 6, 'soot opening, closed in service'), ('exhaust.flange_406_577', 'exhaust.bypass_blank_flange', 2, 'by-pass blanked when none is fitted'),
    ('exhaust.*', 'exhaust.collector_end_cap', 2, 'blind end of the soot drain collector'), ('exhaust.manhole_neck_flange', 'exhaust.manhole_shield_*', 4, 'manhole behind its cover'),
    ('hall.*', 'hall.blank_*', 200, 'blind end of a main or a connection not in use'), ('hall.*', 'hall.end_plate_*', 160, 'the main goes on beyond the hall that is drawn; its cut end is closed'),
    ('block.*', 'block.oil_main_end_plug', 2, 'blind end of the cylinder oil main'),
    ('cover.*', 'cover.pipe_end_plug_34', 4, 'blind end of the pilot air pipe and of the cable duct'), ('cover.*', 'cover.main_blind_flange', 5, 'blind end of the starting air main'),
    ('fuel.control_oil_*', 'fuel.control_oil_*_plug', 2, 'blind end of the control oil rail'), ('fuel.control_oil_suction_main', 'fuel.control_oil_main_cap', 1, 'blind end of the suction main'), ('fuel.*', 'fuel.return_blank', 6, 'blind end of the common return'), ('fuel.rail_blind_flange', 'fuel.rail_blind_flange', 4, 'blind end of the rail'),
    ('fuel.quantity_sleeve', 'fuel.quantity_cap', 42, 'the cylinder of the quantity piston has a bottom; only its rod passes'),
    ('turbo.compressor_volute_casing', 'turbo.volute_drain_plug', 4, 'drain plug'), ('turbo.compressor_volute_casing', 'turbo.volute_inspection_cover', 4, 'cover of the inspection hole'), ('turbo.tank_filler_neck', 'turbo.tank_filler_cap', 4, 'filler cap'),
    # cocks and valves drawn shut, and what rests on its seat
    ('pipes.*', 'pipes.ball_cock_*', 40, 'cock drawn shut'), ('pipes.extinguishing_branch', 'block.small_ball_valve', 14, 'fire extinguishing, shut in service'), ('pipes.filter_flushing_pipe', 'fuel.filter_flushing_valve', 1, 'solenoid valve, open only while the filter flushes'), ('fuel.filter_flushing_valve', 'fuel.filter_flushing_valve', 2, 'solenoid valve, open only while the filter flushes'),
    ('block.scavenge_drain_pipe', 'block.scavenge_drain_cock', 14, 'cock drawn shut'), ('cover.*', 'cover.main_drain_cock', 6, 'drain cock of the starting air main, shut'), ('cover.vent_*', 'cover.vent_cock', 28, 'vent cock, shut in service'),
    ('cover.start_air_main_spool_last', 'cover.safety_valve_body', 1, 'safety valve on its seat'), ('cover.main_starting_valve_*', 'cover.*starting_valve_*', 5, 'starting valve and its actuator, shut: the disc and its spindle fill the bore'),
    ('cover.nipple_dust_cap', 'cover.nut_oil_nipple', 108, 'hydraulic nipple with a ball that shuts it'), ('cover.outlet_*', 'cover.outlet_valve_*', 56, 'butterfly valve at 60 degrees, which sets the water of its cylinder; the shaft fills its bush'),
    ('fuel.vent_valve', 'fuel.vent_valve', 28, 'needle valve, shut in service'), ('fuel.injector_nozzle_tip', 'fuel.injector_*', 126, 'needle on its seat; the spray holes are under a bore of 6'),
    ('cover.cover_outlet_pipe', 'cover.outlet_valve_disc', 14, 'the same throttle disc seen from the pipe: 60 degrees open'), ('cover.cock_adapter', 'cover.cock_adapter', 14, 'outer edge of its solid foot, no bore'),
    ('cover.cock_adapter', 'cover.cylinder_cover', 14, 'the indicator bore comes in 12 beside the middle: gas goes sideways through a room 2 high and 50 wide under the foot, open but narrower than the ball of this test'),
    ('valve.weldolet', 'valve.thermo_pocket_170', 14, 'boss of the thermometer, its pocket is screwed into it'), ('valve.weldolet', 'valve.vent_valve', 14, 'vent valve, shut in service'),
    ('fuel.injector_leak_banjo', 'fuel.injector_holder', 84, 'ring round the holder: the leak oil comes through a hole of 5 in the side of the holder, not from the ring\'s ends'), ('fuel.servo_pump_end', 'fuel.servo_pump_body*', 6, 'empty room of the end cover before the closed end wall of the pump: nothing has to flow'),
    ('cover.cover_water_elbow', 'cover.outlet_valve_disc', 14, 'throttle disc of the water outlet, stands 60 degrees open: water passes on both sides'), ('cover.cover_water_elbow', 'cover.thermo_pocket_170', 14, 'boss of the thermometer, its pocket is screwed in'),
    ('fuel.arch_seal', 'fuel.valve_control_power_piston', 14, 'oil of the arch stands on the piston that drives it'), ('fuel.servo_gear_casing', 'fuel.servo_gear_casing', 1, 'end wall of the gear casing'), ('fuel.gear_casing', 'shaft.supply_wheel_shaft', 2, 'the shaft that runs through the casing'),
    ('valve.drain_cock', 'valve.drain_cock', 28, 'cock drawn shut'), ('valve.leak_oil_block', 'valve.sight_glass_pane', 14, 'pane'),
    ('fuel.arch_coupling', 'fuel.valve_control_power_piston', 14, 'oil of the arch stands on the piston that drives it'), ('fuel.hydraulic_arch_riser', 'fuel.valve_control_power_piston', 14, 'oil of the arch stands on the piston that drives it'),
    # instruments, strainers, silencers
    ('*gauge*', '*.gauge_stem_*', 6, 'ends in the gauge'), ('block.scavenge_drain_pipe', 'block.scavenge_drain_strainer', 14, 'strainer: 24 holes of 7'), ('cover.silencer_pipe', 'cover.silencer', 1, 'silencer of sintered bronze'), ('turbo.tank_vent_pipe', 'turbo.vent_flame_gauze', 4, 'flame gauze'),
    ('running.return_box_drain_pipe', 'running.*_sensor_*', 28, 'socket of a sensor, filled by the sensor'), ('piston.oil_tube', 'piston.inner_jet_plate', 14, 'the oil goes on through the small holes of the jet plate'),
    # a bolt, rod, shaft, stanchion or wheel in its own bush, sleeve or casing
    ('air.motor_flange_shield', 'air.*_shaft', 9, 'shaft'), ('bedplate.*', 'bedplate.hold_down_bolt', 450, 'holding-down bolt'), ('frame.tie_rod_tube', 'frame.tie_rod', 64, 'tie rod'), ('gallery.post_socket*', 'gallery.lift_out_stanchion', 140, 'stanchion in its socket'), ('shaft.carrier_distance_sleeve', 'shaft.hex_m48_*', 24, 'bolt'),
    ('fuel.servo_pump_flange', 'fuel.servo_pump_rotor', 6, 'shaft'), ('turbo.*', 'turbo.turbine_disc', 24, 'the turbine wheel turns in it'), ('turbo.diffuser_back_ring', 'turbo.compressor_wheel', 8, 'the compressor wheel turns in it'), ('turbo.compressor_volute_casing', 'turbo.compressor_back_wall', 4, 'back wall of the compressor'), ('turbo.dip_stick_tube', 'turbo.dip_stick', 8, 'dip stick'),
    ('turbo.*', 'turbo.sump_oil', 4, 'that is the oil itself, drawn as a body'), ('turbo.*', 'turbo.emergency_oil', 8, 'that is the oil itself, drawn as a body'), ('frame.door_sight_glass_flange', 'frame.door_sight_glass_pane', 14, 'pane'),
    # a step of a piece that is solid on the real machine too
    ('bedplate.cap_vent_plug', 'bedplate.cap_vent_plug', 34, 'a plug'), ('fuel.casing_plug', 'fuel.casing_plug', 4, 'a plug'), ('fuel.casing_hinge_pin', 'fuel.casing_hinge_pin', 64, 'a pin'), ('fuel.stud_m20_joint', 'fuel.stud_m20_joint', 224, 'a stud'), ('fuel.casing_latch', 'fuel.casing_latch', 192, 'a latch'), ('fuel.control_pump_coupling', 'fuel.control_pump_coupling', 4, 'shaft coupling'), ('cover.flank_pipe_arm', 'cover.flank_pipe_arm', 28, 'an arm of round bar'),
    ('running.standpipe_cap', 'running.standpipe_cap', 14, 'a cap'), ('shaft.coupling_split_pin', 'shaft.coupling_split_pin', 32, 'a pin'), ('turbo.sensor_connector', 'turbo.sensor_connector', 20, 'electric plug'), ('wiring.edge_connector', 'wiring.edge_connector', 14, 'electric plug'),
]
DRY = tuple(m for m in ends.SKIP if m != 'rubber')      # hoses are rubber
S, HOLLOW, KNOWN = {}, {}, {}
def solid(k):
    if k not in S: b = m3.Manifold(m3.Mesh(ends.K[k][3].astype('f4'), ends.K[k][4].astype('u4'))); S[k] = b if b.status() == m3.Error.NoError and b.num_tri() else None
    return S[k]
def rings(v, f, rmin=3., lost=None):
    """flat rings of a mesh as ends.rings finds them, down to a bore of 2 rmin: middle, outward normal, inner and outer radius"""
    a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]; n = np.cross(b-a, c-a); A = np.linalg.norm(n, axis=1); ok = A > 1e-6; n, f, A = n[ok]/A[ok, None], f[ok], A[ok]/2
    key = np.c_[np.round(n, 2)*100, np.round((n*v[f[:, 0]]).sum(1), 0)].astype(int); _, inv, cnt = np.unique(key, axis=0, return_inverse=True, return_counts=True); o = np.argsort(inv.reshape(-1), kind='stable'); e = np.r_[0, np.cumsum(cnt)]; out = []
    for g in np.where(cnt >= 12)[0]:
        ix = o[e[g]:e[g+1]]; P = v[np.unique(f[ix])]; N = n[ix].mean(0); N /= np.linalg.norm(N); area = A[ix].sum(); c0 = (P.min(0)+P.max(0))/2
        for _ in range(8): q = P-c0; q -= np.outer(q@N, N); r = np.linalg.norm(q, axis=1); far = r > r.max()*.97; c0 = c0+q[far].mean(0)*.5 if far.sum() > 5 else c0
        r = np.linalg.norm(np.cross(P-c0, N), axis=1); ro, ri = r.max(), r.min()
        h = np.cross(N, [0, 0, 1.] if abs(N[2]) < .9 else [1., 0, 0]); w = np.cross(N, h); an = np.arctan2((P-c0)@h, (P-c0)@w)
        def whole(R): q = np.sort(an[abs(r-R) < .05*ro]); return len(q) > 4 and np.diff(np.r_[q, q[0]+2*np.pi]).max() < 1.3      # a circle without a wide gap; both must be there, so the side of a gusset is no ring, and a flange with bolt holes between them is one
        if ri >= rmin and abs(area/(np.pi*(ro*ro-ri*ri))-1) < .12 :
            if whole(ri) and whole(ro): out.append((c0+N*((P-c0)@N).mean(), N, float(ri), float(ro)))
            elif lost is not None: lost.append(2*float(ri))
    return out
def frame(C, W):
    h = np.cross(W, [0, 0, 1.] if abs(W[2]) < .9 else [1., 0, 0]); h /= np.linalg.norm(h); return np.stack([h, np.cross(W, h), W]), C      # rows: the world into the mouth's own frame, z out of the pipe
def local(b, T, Q): R, C = Q; return b.transform(np.ascontiguousarray(np.c_[R@T[:3, :3], R@(T[:3, 3]-C)]))
def plug(L, ri):
    """share of the plug's face that has metal behind it; the same for each piece alone, with its length of metal"""
    r = .7*ri; p = m3.Manifold.cylinder(57, r, r, 20).translate((0, 0, -12)); cs = m3.CrossSection(); v = []
    for b in L: q = b^p; w = q.volume(); o = q.project() if w > 0 else m3.CrossSection(); v.append((o.area(), w)); cs = cs+o
    return cs.area()/p.project().area(), np.array(v)/p.project().area()
def rolls(L, ri):
    """does the ball get out of the box?"""
    d = 2*ri; h = max(d/12, .5); H = max(1.2*d, 40.)+2*h; n = int(np.ceil(2*H/h)); u = m3.Manifold.batch_boolean(L, m3.OpType.Add)^m3.Manifold.cube((2*H, 2*H, 2*H), True); free = np.zeros((n, n, n), bool)
    for k in range(n):
        q = u^m3.Manifold.cube((2*H, 2*H, h)).translate((-H, -H, -H+k*h)); im = Image.new('1', (n, n), 0)
        if q.volume() > 0:
            dr = ImageDraw.Draw(im); P = [np.asarray(p) for p in q.project().to_polygons()]; s = [.5*float(np.sum(p[:, 0]*np.roll(p[:, 1], -1)-np.roll(p[:, 0], -1)*p[:, 1])) for p in P]
            for i in sorted(range(len(P)), key=lambda i: -abs(s[i])): dr.polygon([tuple(x) for x in (P[i]+H)/h-.5], fill=int(s[i] > 0), outline=1)
        free[k] = ~np.array(im)
    z, y, x = np.meshgrid(*[(np.arange(n)+.5)*h-H]*3, indexing='ij'); inner = np.hypot(x, y) < ri+h; back = min(max(6., .5*d), H-3*h)
    free &= ~(inner & (z < -back)); wide = nd.distance_transform_edt(np.pad(free, 1, constant_values=True))[1:-1, 1:-1, 1:-1]*h > .15*d; lab, _ = nd.label(wide)
    start = set(lab[(np.hypot(x, y) < .5*ri) & (z < -h) & (z > -back+.15*d)])-{0}; m = 2; edge = set(np.concatenate([lab[:m].ravel(), lab[-m:].ravel(), lab[:, :m].ravel(), lab[:, -m:].ravel(), lab[:, :, :m].ravel(), lab[:, :, -m:].ravel()]))-{0}
    return bool(start & edge), bool(start)
def look(ns):
    out = []; n0 = 0
    for n in ns:
        k, T, c = ends.I[n]
        for g, (c0, N, ri, ro) in enumerate(HOLLOW[k]):
            C = T[:3, :3]@c0+T[:3, 3]; W = T[:3, :3]@N; W /= np.linalg.norm(W); Q = frame(C, W); d = 2*ri; n0 += 1
            r = .7*ri; e = (np.abs(Q[0][0])+np.abs(Q[0][1]))*r; a, b = C-12*W, C+45*W; lo, hi = np.minimum(a, b)-e, np.maximum(a, b)+e; J = [j for j in np.where(((ends.LO < hi) & (ends.HI > lo)).all(1))[0] if solid(ends.I[j][0]) is not None]; J.sort(key=lambda j: (ends.I[j][0], *np.round((T[:3, :3].T@(ends.I[j][1][:3, 3]-T[:3, 3])), 1)))
            if n not in J: continue
            key = lambda J: (k, g, tuple(sorted((ends.I[j][0], *np.round((T[:3, :3].T@np.c_[ends.I[j][1][:3, :3]*300, ends.I[j][1][:3, 3]-T[:3, 3]]).ravel(), 1)) for j in J)))      # the same surroundings are judged once
            q = key(J); q in KNOWN or KNOWN.__setitem__(q, plug([local(solid(ends.I[j][0]), ends.I[j][1], Q) for j in J], ri)); part, v = KNOWN[q]
            if part < .8: continue
            H = np.abs(Q[0]).sum(0)*(max(1.2*d, 40.)+max(d/6, 1.)); J2 = [j for j in np.where(((ends.LO < C+H) & (ends.HI > C-H)).all(1))[0] if solid(ends.I[j][0]) is not None]; q = key(J2)+(1,); q in KNOWN or KNOWN.__setitem__(q, rolls([local(solid(ends.I[j][0]), ends.I[j][1], Q) for j in J2], ri)); ok, begun = KNOWN[q]
            # named is the piece that covers most of the bore, not the one with the most metal: a nozzle with a narrow bore before a shut cock is not shut itself
            if not begun or not ok: i = max(range(len(v)), key=lambda i: (round(v[i][0], 2), v[i][1])); q = ends.K[ends.I[J[i]][0]]; out.append((f'{ends.K[k][0]}.{ends.K[k][1]}', f'{q[0]}.{q[1]}', c, C, W, d, float(v[i][1]), J[i] == n))
    return out, n0
def job(x): return x[0], look(x[1])
def find(k):
    """the mouths of a kind; else what was thrown out and by which rule"""
    s, nm, m, v, f = ends.K[k]; lost = []; r = rings(v, f, lost=lost) if len(f) < 80000 else []
    why = nouns.sieve(nm, m, len(f), DRY)
    return (k, [], [(why, max(len(r), len(f) >= 80000))]) if why else (k, r, [('ring without two whole circles', len(lost))])
def test():
    """planted mouths: what is shut must be found, what is open must pass"""
    cyl = lambda r, L, z=0., n=48: m3.Manifold.cylinder(L, r, r, n).translate((0, 0, z)); pipe = lambda r, t, L, z: cyl(r+t, L, z)-cyl(r, L+2, z-1); lie = lambda b: b.rotate((90, 0, 0)); bad = 0
    main = lambda R, t: lie(cyl(R+t, 600, -300)-cyl(R, 602, -301)); at = lambda b, z: b.translate((0, 0, z))
    br = pipe(20, 4, 120, -120); hole = cyl(24.3, 60, -50)
    bend = m3.CrossSection([[(75+24*np.cos(a), 24*np.sin(a)) for a in np.linspace(0, 2*np.pi, 32, False)], [(75+20*np.cos(a), -20*np.sin(a)) for a in np.linspace(0, 2*np.pi, 32, False)]]).revolve(64, 90).rotate((90, 0, 0)).translate((-75, 0, 0))
    disc = at(main(60, 7), 57)-(cyl(24, 60, -50)-cyl(20, 60, -50))      # as a pipe is cut out of the main and leaves its disc
    for name, L, want in (('wall of the main uncut, pipe butts on it', [br, at(main(60, 7), 67.3)], False), ('disc of wall left inside the bore', [br, disc], False), ('wall drilled', [br, at(main(60, 7), 57)-hole], True), ('hole of a quarter of the bore', [br, at(main(60, 7), 67.3)-cyl(5, 20)], False),
                          ('main no wider than the branch, drilled', [br, at(main(20, 4), 20)-cyl(20, 20, -5)], True), ('bend welded on', [br, bend], True), ('blank 2 thick', [br, cyl(24, 2, .5)], False), ('8 before a closed wall, in the open', [br, m3.Manifold.cube((400, 400, 20), True).translate((0, 0, 18))], False), ('free end', [br], True)):
        part, _ = plug(L, 20); got = part < .8 or rolls(L, 20)[0]; bad += got != want; print(f'  {"ok  " if got == want else "FAIL"} {name}: {"open" if got else "shut"}')
    _, v = plug([br, cyl(20, 40, -10)-cyl(10, 60, -20), cyl(24, 8, 31)], 20); w = int(np.argmax(v[:, 0])); bad += w != 2; print(f'  {"ok  " if w == 2 else "FAIL"} narrow nozzle before a shut cock: the {("pipe", "nozzle", "cock")[w]} is named')
    bad += nouns.test()
    f = br.to_mesh(); r = rings(np.asarray(f.vert_properties)[:, :3].astype(float), np.asarray(f.tri_verts)); bad += len(r) != 2; print(f'  {"ok  " if len(r) == 2 else "FAIL"} mouths found on a plain pipe: {len(r)}')
    f = (cyl(60, 20)-cyl(20, 30, -5)-m3.Manifold.batch_boolean([cyl(5, 30, -5, 16).translate((46*np.cos(q), 46*np.sin(q), 0)) for q in np.linspace(0, 2*np.pi, 8, False)], m3.OpType.Add)).to_mesh(); r = rings(np.asarray(f.vert_properties)[:, :3].astype(float), np.asarray(f.tri_verts)); bad += len(r) != 2; print(f'  {"ok  " if len(r) == 2 else "FAIL"} mouths found on a flange with bolt holes: {len(r)}')
    f = m3.CrossSection([[(x, y) for x, y in [(-60, -20), (60, -20), (60, 20)]+[(30*np.cos(q)+0, 30*np.sin(q)+20) for q in np.linspace(0, -np.pi, 24)]+[(-60, 20)]]]).extrude(8).to_mesh(); r = rings(np.asarray(f.vert_properties)[:, :3].astype(float), np.asarray(f.tri_verts)); bad += len(r) != 0; print(f'  {"ok  " if not r else "FAIL"} mouths found on the side of a gusset: {len(r)}'); return bad
def main():
    global HOLLOW
    p = argparse.ArgumentParser(); p.add_argument('--jobs', type=int, default=4); p.add_argument('--folder', default=HERE+'/out'); p.add_argument('--only', default=''); p.add_argument('--all', action='store_true'); p.add_argument('--dropped', action='store_true'); p.add_argument('--count', action='store_true'); p.add_argument('--test', action='store_true'); a = p.parse_args(); t0 = time.time()
    print('test of itself'); bad = test()
    if bad or a.test: print('the test itself fails' if bad else 'the test finds what it must'); sys.exit(bad > 0)
    print('solids', {f[:-4]: time.strftime('%H:%M', time.localtime(os.path.getmtime(f'{a.folder}/{f}'))) for f in sorted(os.listdir(a.folder)) if f.endswith('.npz')}); ends.load(a.folder); ends.boxes(); only = set(a.only.split(','))-{''}
    with mp.get_context('fork').Pool(a.jobs, initializer=calm) as q: F = list(q.imap_unordered(find, range(len(ends.K)), 40)); HOLLOW = {k: r for k, r, _ in F}
    ns = [n for n, i in enumerate(ends.I) if HOLLOW[i[0]] and (not only or ends.K[i[0]][0] in only)]; by = collections.defaultdict(list); [by[ends.I[n][0]].append(n) for n in ns]; sec = lambda n: ends.K[ends.I[n][0]][0]; ns = sorted((l[i:i+60] for l in by.values() for i in range(0, len(l), 60)), key=lambda l: (sec(l[0]) != 'pipes', sec(l[0])))
    nouns.report(F, ends.K, collections.Counter(i[0] for i in ends.I), only, a.dropped)
    left = collections.Counter(sec(l[0]) for l in ns); R = []; a.count and sys.exit(0); early = collections.defaultdict(collections.Counter)
    with mp.get_context('fork').Pool(a.jobs, initializer=calm) as q:
        for s, r in q.imap_unordered(job, [(sec(l[0]), l) for l in ns]):          # a section is told as soon as its last mouth is judged; the sorted lists come at the end
            R.append(r); left[s] -= 1; early[s].update((x[0], x[1]) for x in r[0])
            if not left[s]: print(f'[{time.time()-t0:.0f} s] mouths of {s} done, {sum(early[s].values())} shut, reasons not yet looked up:', '; '.join(f'{m} by {w} x{n}' for (m, w), n in sorted(early[s].items())) or 'none', flush=True)
    found = [x for r, _ in R for x in r]; total = sum(n for _, n in R); by = collections.defaultdict(list); used = collections.Counter(); open_ = 0
    for x in found: by[x[0], x[1]].append(x)
    own = collections.defaultdict(list)
    for (m, w), l in sorted(by.items()):
        r = next((i for i, o in enumerate(CLOSED) if fnmatch.fnmatchcase(m, o[0]) and fnmatch.fnmatchcase(w, o[1])), None)
        if r is not None: used[r] += len(l); (print(f'  named {m} shut by {w}, {len(l)}: {CLOSED[r][3]}') if a.all else None); continue
        open_ += 1; x = min(l, key=lambda x: tuple(x[3].round())); own[w.split('.')[0]].append(f'`{m}` shut by `{w}`, {len(l)} times, first at ({", ".join(f"{q:.0f}" for q in x[3])}) facing ({", ".join(f"{q:.2f}" for q in x[4])}), cylinder {x[2]}, bore {x[5]:.0f}, metal {x[6]:.0f} in the way')
    for s, l in sorted(own.items()): print(f'\n{s}: {len(l)} kinds of mouth shut by its metal'); [print('  SHUT ', q) for q in l]
    for i, o in enumerate(CLOSED):
        if used[i] > o[2]: open_ += 1; print(f'  SHUT  {o[0]} by {o[1]}: {used[i]} places, only {o[2]} are named')
        if not used[i] and not only: print(f'  a reason that nothing needs any more: {o[0]} by {o[1]}')
    none = sorted({f'{q[0]}.{q[1]}' for k, q in enumerate(ends.K) if q[0] in own and solid(k) is None}); print('\nno closed solid, not seen as metal:', none) if none else None
    print(f'\n{total} mouths, {len(found)} shut, {sum(used.values())} of them with a reason; {open_} kinds without; {time.time()-t0:.0f} s'); sys.exit(open_ > 0)
if __name__ == '__main__': main()
