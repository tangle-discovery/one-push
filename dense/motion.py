"""What moves, and how. Every piece of every subsystem belongs to one motion group; pose() says where that group stands at any crank angle.
  from motion import pose, groups, group_of, STORED
  groups('running')            -> list of group names, one per piece, in the order of out/running.npz (`part`, `T`, `cyl`)
  pose(group, cyl, deg)        -> 4x4 in mm: new place = pose @ stored T. deg = crank angle of position 1 after its top dead centre; pose(g, c, STORED) is the identity
  piece(sub, name, cyl, T)     -> its group, for a loader that has one piece in hand (also cut pieces from dense/out_cut)
. ~/shop/env.sh;  python dense/motion.py --write   reads out/*.npz and writes motion.json (lengths, axes, tables and the group of every piece). Run it after any rebuild; pack.sh should call it first
                  add --from out_final to read the frozen copy; every later reader of motion.json then takes the same folder until it is written again
                  python dense/motion.py --check   names what no rule knows and what looks wrong; ends with an error when a stored position in layout.py or in a solid is not the motion's
                  python dense/motion.py --js      compares motion.js with this file
                  python dense/motion.py --at 90 [subs]   writes dense/out_cut/deg_90/SUB.npz, everything at that crank angle, for look.sh SUBS --folder dense/out_cut/deg_90
deg may run on beyond 360 and must do so: the gear wheels and the turbochargers do not come back to the same place after one turn of the crankshaft.
Sources. Lengths and stored crank angles: layout.py. Valve lift: model/cycle.js, function runCylinder (smooth step y*y*(3-2y); opens at exh_open in 0.045 s, shuts at exh_close in 0.050 s, both from params/engine.json, at 102 a minute: all assumed, see params). Turbocharger speed 10 775 a minute at full load: calculated by model/cycle.js.
Tooth numbers: from the pitch circles in layout.GEARS, module 20; servo pumps 98 to 26, dense/subs/fuel.py."""
import sys, os, re, json, math
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from layout import *
STORED = DEG[0]; JSON = HERE+'/motion.json'
def _folder():
    """which geometry: --from FOLDER (out, out_final) on the command line of any script that reads through here, else the one motion.json was written from, else out"""
    if '--from' in sys.argv: i = sys.argv.index('--from'); f = sys.argv[i+1]; del sys.argv[i:i+2]; return f
    try: f = json.load(open(JSON)).get('folder', 'out')
    except (OSError, ValueError): return 'out'
    return f if os.path.exists(f'{HERE}/{f}/bedplate.npz') else 'out'
HERE_OUT = _folder()
def npz(sub): f = f'{HERE}/{HERE_OUT}/{sub}.npz'; return f if os.path.exists(f) else f'{HERE}/out/{sub}.npz'
# ================================================================ which piece belongs to which group. First rule that fits counts; None = by touch: a bolt goes with the part it holds
_near = lambda y, tol: (lambda c: abs(c[1]-y) < tol)
MOVES = {
 'shaft': [
  (r'^(crank_web|crankpin|pin_bore_|web_(lifting|jacking)|deflection_gauge|shrink_fit|journal_|counterweight|main_journal|coupling_(bolt|nut|split|spigot)|free_end_shaft|thrust_shaft|flywheel|turning_gear_ring|degree_ring|numeral_|dead_centre_plate|intermediate_shaft)', 'shaft'),
  (r'^damper_(inner_star|hub_bolt|side_plate|clamping_ring|intermediate_piece|spring_leaf)', 'shaft'), (r'^sensor_(drive_stub|toothed_disc|disc_nut)', 'shaft'), (r'^(crank_gear_wheel|gear_wheel_clamp|clamp_screw|wheel_joint)', 'shaft'),
  (r'^(intermediate_gear_wheel|axle_bush)', 'idler'), (r'^(supply_|shrink_disc|capscrew_)', 'supply'),
  (r'^(detuner_|shaft_seal|seal_garter|throttle_|gauge_|damper_casing|casing_|vent_|sensor_|crank_angle_|cable_|intermediate_axle|axle_|carrier_|oil_spray|gear_spray|spray_pipe|flange_|gasket_|data_plate|rivet_|guard_|crank_wheel_oil|oil_shield|speed_|pointer_|degree_pointer|pinion_hood|clamp_(foot|half)|spray_)', 'still'),
  (r'^(hex|nut|cap|washer|stud)_', None)],
 'running': [
  (r'^(connecting_rod|bottom_end_|stud_thread_cap|stud_cap_|nut_lock|lifting_hole_plug|cap_drain|cap_number|rod_number|cap_lifting|crosshead_(bearing_cap|shell|white_metal|shim|stud|nut|cap_dowel)|lock_plate)', 'rod'),
  (r'^(crosshead_pin|crosshead_end_cover|end_cover_|pin_bore_plug|guide_shoe|guide_side_strip|side_strip|shoe_|wiper_|crosshead_oil_arm|oil_arm_|piston_oil_return_cup|return_cup_|return_nozzle|return_pipe_strut|strut_|u_bolt_nut_m9|tray_|wear_target|target_screw|swivel_bush_wide_short)', 'crosshead'),
  (r'^toggle_link_1_', 'toggle_1'), (r'^toggle_link_2_', 'toggle_2'),
  (r'^(toggle_(link_eye|joint_bush|weld|pipe_yoke)|yoke_|swivel_(pin$|seal|cover|grease))', 'toggle'),
  (r'^(toggle_wall_bearing|wall_bearing|swivel_bush_wide|swivel_pin_long|crosshead_oil_feed|slotted_standpipe|standpipe_|return_oil_box|return_box|flow_sensor|temperature_sensor|wall_foot|clamp_|flange_|gasket_|feed_|hex_m16_17|nut_m16|wear_sensor|sensor_|drain_pipe_hanger|hanger_|seal_drain_hose|hose_|cable_)', 'still'),
  (r'^(plate_rivet|fuel_side_mark|exhaust_side_mark|hex_|nut_|cap_m)', None)],
 'piston': [
  (r'^(gland_|oil_scraper|seal_ring|seal_segment|dirt_scraper|garter|underside_oil|oil_catch|drain_clamp|sight_funnel|funnel|hose)', 'still'), (r'^(number_plate|hex_|nut_|cap_)', None),
  (r'^(cooling_oil_|crown|lifting_thread|ring_groove|piston_|outer_jet|jet_|inner_jet|drum|feed_sleeve|skirt|compression_shim|foot_|rod_|stud_elastic|oil_tube|spacer_|tube_|return_spout)', 'crosshead')],
 'bedplate': [(r'^slip_ring', 'shaft')],                                        # the pinion of the turning gear is drawn back from the ring, as in an engine that runs: it stands still
 'valve': [(r'^(valve_spindle|stem_chrome|vane_wheel|air_spring_piston|air_piston_|spindle_cone|spindle_clamp|piston_safety_valve|stroke_target|actuator_piston)', 'valve')],
 'fuel': [
  (r'^valve_control_(power_piston|piston_ring)', 'valve_drive'),
  (r'^(pump_camshaft|servo_wheel|servo_wheel_shaft)$', 'supply'), (r'^(pump_roller|pump_roller_pin|pump_tappet)$', 'pump'), (r'^(fuel_pump_plunger|plunger_)', 'plunger'), (r'^fuel_pump_spring', 'pump_spring'),
  (r'^(servo_pump_rotor|servo_drive_gear)', 'servo'), (r'^quantity_piston', 'quantity'), (r'^injector_(needle|spindle)$', 'needle'), (r'^injector_spring$', 'needle_spring')],
 'turbo': [
  (r'^(rotor_shaft|compressor_wheel|nose_nut|turbine_disc|turbine_blade|blade_locking|disc_balancing|thrust_collar|oil_slinger)', 'turbo')]}
MOVES = {s: [(re.compile(a), g) for a, g in r] for s, r in MOVES.items()}
OWN_RULES = ('shaft', 'running', 'piston')               # in these every name must have a rule; everywhere else a name without a rule stands still
def group_of(sub, name, cyl, T, c=None):
    """the group of one piece by its name (c: its centre in the engine, if known); None when only touch can tell, 'unknown' when no rule names it"""
    name = name.split('.', 1)[1] if name.split('.')[0] in SUBS and '.' in name else name; name = name[:-5] if name.endswith('__cut') else name; g = 'unknown' if sub in OWN_RULES else 'still'
    for r, q in MOVES.get(sub, ()):
        if r.search(name): g = q; break
    if g in ('pump', 'plunger', 'pump_spring', 'needle', 'needle_spring', 'toggle', 'servo') and T is not None:
        p = np.asarray(T, float)[:3, 3]
        if g == 'servo': g += f"_{1+int(np.argmin([math.hypot(p[0]-q[0], p[2]-q[2]) for q in MO['servo_at']]))}"                                     # six in a circle
        elif g in ('pump', 'plunger', 'pump_spring'): g += f"_{1+int(np.argmin([_off(p, q) for q in MO['pumps']]))}"                                    # two at each place along the camshaft, in a Vee
        elif g in ('needle', 'needle_spring'): g += f"_{1+int(np.argmin([math.hypot(p[0]-cos_(a)*r, p[1]-CYL[cyl-1]-sin_(a)*r) for a, r in INJECTOR]))}"
        else: g = _toggle(name, cyl, np.asarray(T, float), p if c is None else c)
    return g
def _off(p, q): x, z, _ = GEARS['supply']; a, b = p[0]-x, p[2]-z; return abs(p[1]-q['y'])+abs(a*q['dir'][1]-b*q['dir'][0])       # how far a place lies from the line of a pump
cos_, sin_ = lambda d: math.cos(math.radians(d)), lambda d: math.sin(math.radians(d))
def _toggle(name, cyl, T, c):
    """link 1 or link 2, elbow and crosshead joint: by the plane it lies in (the two links lie side by side)"""
    y = c[1]-CYL[cyl-1]; J = MO['toggle']; e, b = elbow(cyl, STORED), cross(cyl, STORED); d = lambda q: math.hypot(c[0]-q[0], c[2]-q[1])
    if re.match(r'swivel_pin$', name): return 'toggle_1' if d(e) < d(b) else 'crosshead'
    if re.match(r'swivel_(seal|cover|grease)', name):                                    # the covers and seals close the eye they sit on
        if d(J['A']) < 120: return 'still' if y > 500 else 'toggle_1'
        if d(b) < 120: return 'crosshead' if y < 150 else 'toggle_2'
    if 'yoke' in name:                                                                   # the pipe clamps sit along a link, away from its ends: by the nearer link
        def far(p, q): u, v = (q[0]-p[0], q[1]-p[1]), (c[0]-p[0], c[2]-p[1]); t = min(1, max(0, (u[0]*v[0]+u[1]*v[1])/(u[0]**2+u[1]**2))); return math.hypot(v[0]-t*u[0], v[1]-t*u[1])
        return 'toggle_1' if far(J['A'], e) < far(e, b) else 'toggle_2'
    return 'toggle_1' if y > J['y'] else 'toggle_2'
# ================================================================ the numbers. MO is what motion.json holds; everything below uses only MO, layout and deg
def measure():
    """axes and lengths that the builders chose, read from their pieces; valve times from params/engine.json"""
    _P = json.load(open(HERE+'/../params/engine.json'))
    def pts(sub, name, cyl=None, mesh=False):
        d = np.load(npz(sub)); m = [q['name'] for q in json.loads(str(d['meta']))]
        if name not in m: return ([], None) if mesh else []
        w = np.flatnonzero((d['part'] == m.index(name)) & ((d['cyl'] == cyl) if cyl else True)); t = [d['T'][k].astype(float) for k in w]; return (t, d[f'v{m.index(name)}'].astype(float)) if mesh else t
    A = pts('running', 'swivel_pin_long', 1)[0][:3, 3]; B = pts('running', 'swivel_bush_wide_short', 1)[0][:3, 3]; E = max((t[:3, 3] for t in pts('running', 'swivel_pin', 1)), key=lambda p: math.hypot(p[0]-B[0], p[2]-B[2]))
    pin, v = pts('shaft', 'crankpin', mesh=True); swing = 0
    if pin: p = np.array([(v@t[:3, :3].T+t[:3, 3]).mean(0) for t in pin]); sn = np.array([math.sin(math.radians(DEG[int(np.argmin([abs(q[1]-y) for y in CYL]))])) for q in p]); swing = int(np.sign((p[:, 0]*sn).sum()))
    R = dict(stored=STORED, swing=swing or TURN, deg=DEG, cyl_y=CYL, crank=R_, rod=ROD, valve=dict(opens=float(_P['exh_open']['value']), shuts=float(_P['exh_close']['value']), rise=.045*6*102, fall=.050*6*102, lift=140., stored=[1000*x for x in VLIFT]))
    R['toggle'] = dict(A=[A[0], A[2]], B=[B[0], B[2]-zx(0)], L1=math.hypot(E[0]-A[0], E[2]-A[2]), L2=math.hypot(E[0]-B[0], E[2]-B[2]), y=277.5)       # fixed joint (x, z); joint on the crosshead arm (x, z above the pin); lengths; the plane between the links, from the cylinder's middle
    G = GEARS; ix, iz, _ = G['idler']; sx, sz, _ = G['supply']; tc, ti, ts = (round(2*x/20) for x in (G['wheel_r'], G['idler'][2], G['supply'][2])); R['teeth'] = dict(crank=tc, idler=ti, supply=ts); a = pts('turbo', 'rotation_arrow'); sgn = -1.
    if a: r = a[0][:3, 3]-np.array((TC_X, 0, TC_Z)); sgn = float(np.sign(np.cross((r[0], 0, r[2]), a[0][:3, 0])[1]))                                                     # the builder's arrow on the casing
    R['turn'] = dict(shaft=dict(at=[0, 0, 0], axis=[0, 1, 0], ratio=float(R['swing'])), idler=dict(at=[ix, 0, iz], axis=[0, 1, 0], ratio=-R['swing']*tc/ti), supply=dict(at=[sx, 0, sz], axis=[0, 1, 0], ratio=R['swing']*tc/ts),
                     turbo=dict(at=[TC_X, 0, TC_Z], axis=[0, 1, 0], ratio=sgn*10774.875/102))                                   # turns per turn of the crankshaft, right-handed about the axis
    R['servo_at'] = []
    big, small = (max(np.hypot(*np.delete(q[1], a, 1).T)) for q, a in ((pts('fuel', 'servo_wheel', mesh=True), 1), (pts('fuel', 'servo_drive_gear', mesh=True), 2)))       # outer radii; teeth 98 to 26 stand in the wheel's note
    if not 3.4 < big/small < 3.8: raise ValueError('servo drive: the wheels are no longer 98 to 26')
    for k, t in enumerate(sorted(pts('fuel', 'servo_drive_gear'), key=lambda t: math.atan2(t[2, 3]-sz, t[0, 3]-sx))): R['turn'][f'servo_{k+1}'] = dict(at=t[:3, 3].tolist(), axis=t[:3, 2].tolist(), ratio=-R['swing']*tc/ts*98/26*float(np.sign(t[1, 2]))); R['servo_at'].append(t[:3, 3].tolist())
    cams, v = pts('fuel', 'pump_camshaft', mesh=True); W = np.concatenate([v@t[:3, :3].T+t[:3, 3] for t in cams]) if cams else np.zeros((0, 3)); R['pumps'] = []
    for t in sorted(pts('fuel', 'pump_roller'), key=lambda t: (round(t[1, 3]), t[0, 3])):
        y = t[1, 3]; u = np.array((t[0, 3]-sx, t[2, 3]-sz)); q = float(np.hypot(*u)); w = W[abs(W[:, 1]-y) < 45]; w = w[:, [0, 2]]-(sx, sz); r = np.hypot(*w.T); a = np.arctan2(w[:, 1], w[:, 0])[r > r.max()-.6]
        R['pumps'].append(dict(y=float(y), q=q, dir=(u/q).tolist(), lobe=math.degrees(np.angle(np.exp(3j*a).mean()))/3))       # roller's distance from the cam axis as stored; its direction; angle of a cam lobe (from +X towards +Z)
    w = W[abs(W[:, 1]-R['pumps'][0]['y']) < 45] if R['pumps'] else np.zeros((0, 3)); q = w[:, [0, 2]]-(sx, sz); far, near = np.hypot(*q.T).max(), min((q@(cos_(m/2), sin_(m/2))).max() for m in range(720)); v_ = pts('fuel', 'pump_roller', mesh=True)[1]
    R['cam'] = dict(centre=round(2*(far-near), 0), nose=round(far-round(2*(far-near), 0), 1), roller=round(float(np.hypot(v_[:, 0], v_[:, 2]).max()), 1), lobes=3)      # three round noses about circles at `centre` from the axis, straight between them: read off the camshaft and the roller
    sp, v = pts('fuel', 'fuel_pump_spring', mesh=True)
    for p in R['pumps']:                                                              # each spring: far end (fixed, under the housing) and length as stored
        t = min(sp, key=lambda t: _off(t[:3, 3], p)); e = [float(((t[:3, :3]@(0, 0, z)+t[:3, 3])[[0, 2]]-(sx, sz))@p['dir']) for z in (v[:, 2].min(), v[:, 2].max())]; p.update(spring_top=max(e), spring_long=max(e)-min(e))
    R['needle'] = dict(lift=1.2, dir=[]); R['quantity'] = dict(stroke=36., start=1.9, end=24., back=[30., 120.])                 # 0.163 kg a turn in three pistons of 46 mm: 36 mm; the refill time is assumed. Needle lift assumed
    for a, r in INJECTOR: d = np.array(((r-375)*cos_(a), (r-375)*sin_(a), 9376-8706.)); R['needle']['dir'].append((d/np.linalg.norm(d)).tolist())
    sp, v = pts('fuel', 'injector_spring', 1, mesh=True); R['needle']['spring'] = []
    for k, (a, r) in enumerate(INJECTOR):                                          # spring of each needle: its far end, held by the body, from the cylinder's middle; its length as drawn, needle shut
        t = min(sp, key=lambda t: math.hypot(t[0, 3]-cos_(a)*r, t[1, 3]-CYL[0]-sin_(a)*r)); u = np.array(R['needle']['dir'][k]); e = (v@t[:3, :3].T)@u; R['needle']['spring'].append(dict(at=(t[:3, 3]-(0, CYL[0], 0)+u*e.max()).tolist(), long=float(np.ptp(e))))
    q = [(1000*VLIFT[i], t[2, 3]) for i in range(N) for t in pts('fuel', 'valve_control_power_piston', i+1)]; l = np.array(q or [(0, 0), (1, 1)]); one = np.ptp(l[:, 0]) < 1
    R['valve_drive'] = dict(ratio=146/140 if one else float(np.polyfit(*l.T, 1)[0]))      # travel of the working piston in the control unit for each mm of valve lift, up when the valve goes down: read from the fourteen places in which it is drawn
    return R
R_ = R
def _clean(x): return {k: _clean(v) for k, v in x.items()} if isinstance(x, dict) else [_clean(v) for v in x] if isinstance(x, (list, tuple)) else round(float(x), 9) if isinstance(x, float) or hasattr(x, 'dtype') else x
def _numbers():
    """from motion.json, or measured afresh when a builder has made his pieces again since"""
    src = [npz(s) for s in ('running', 'fuel', 'turbo', 'bedplate', 'shaft')]; have = os.path.exists(JSON); there = all(map(os.path.exists, src))
    if have and not there or have and not {'--write', '--check'} & set(sys.argv) and all(os.path.getmtime(f) < os.path.getmtime(JSON) for f in src+[HERE+'/layout.py']): return json.load(open(JSON))['numbers']
    try: return _clean(measure())
    except Exception as e:
        if not have or '--write' in sys.argv: raise                                 # never write old numbers down as new ones
        print('motion.py: could not measure the parts ('+repr(e)+'), using motion.json', file=sys.stderr); return json.load(open(JSON))['numbers']
MO = _numbers()
# ================================================================ poses
def alpha(cyl, deg): return deg-MO['stored']+MO['deg'][cyl-1]                          # that cylinder's own angle after top dead centre
def crankpin(cyl, deg): a = math.radians(alpha(cyl, deg)); return MO['swing']*MO['crank']*math.sin(a), MO['crank']*math.cos(a)
def cross_z(cyl, deg): x, z = crankpin(cyl, deg); return z+math.sqrt(MO['rod']**2-x*x)
def cross(cyl, deg): return MO['toggle']['B'][0], MO['toggle']['B'][1]+cross_z(cyl, deg)
def elbow(cyl, deg):
    J = MO['toggle']; ax, az = J['A']; bx, bz = cross(cyl, deg); dx, dz = bx-ax, bz-az; D = math.hypot(dx, dz); m = (J['L1']**2-J['L2']**2+D*D)/(2*D); h = math.sqrt(J['L1']**2-m*m)
    return ax+dx/D*m-dz/D*h, az+dz/D*m+dx/D*h
def valve_lift(a):
    """mm at that cylinder's own crank angle; model/cycle.js"""
    V = MO['valve']; a %= 360; y = min(1, max(0, min((a-V['opens'])/V['rise'], (V['shuts']-a)/V['fall']))); return V['lift']*y*y*(3-2*y)
def cam_radius(delta):
    """distance of the roller's centre from the cam axis, delta degrees from the middle of a lobe"""
    C = MO['cam']; d = abs((delta+60) % 120-60); r = C['nose']+C['roller']; t = math.radians(d); flat = C['centre']*.5+r; tip = math.degrees(math.atan2(r*math.sqrt(.75), C['centre']+r/2))
    return C['centre']*math.cos(t)+math.sqrt(r*r-(C['centre']*math.sin(t))**2) if d <= tip else flat/math.cos(math.radians(60-d))
def pump_radius(k, deg):
    p = MO['pumps'][k]; f = math.degrees(math.atan2(p['dir'][1], p['dir'][0])); return cam_radius(f-p['lobe']+MO['turn']['supply']['ratio']*(deg-MO['stored']))
def injected(a):
    """share of the injection stroke done at that cylinder's own angle"""
    Q = MO['quantity']; a = (a+180) % 360-180; s = lambda x: x*x*(3-2*x)
    return 0. if a <= Q['start'] or a >= Q['back'][1] else (a-Q['start'])/(Q['end']-Q['start']) if a < Q['end'] else 1. if a < Q['back'][0] else 1-s((a-Q['back'][0])/(Q['back'][1]-Q['back'][0]))
def _turn(at, axis, deg):
    x, y, z = axis; a = math.radians(math.fmod(deg, 360)); c, s = math.cos(a), math.sin(a); C = 1-c; M = np.eye(4)
    M[:3, :3] = [[c+x*x*C, x*y*C-z*s, x*z*C+y*s], [y*x*C+z*s, c+y*y*C, y*z*C-x*s], [z*x*C-y*s, z*y*C+x*s, c+z*z*C]]; p = np.array(at, float); M[:3, 3] = p-M[:3, :3]@p; return M
def _shift(x, y, z): M = np.eye(4); M[:3, 3] = x, y, z; return M
def _bar(p0, q0, p1, q1):
    """a stiff bar in the X-Z plane that lay from p0 to q0 and now lies from p1 to q1"""
    a = math.degrees(math.atan2(q1[0]-p1[0], q1[1]-p1[1])-math.atan2(q0[0]-p0[0], q0[1]-p0[1])); M = _turn((0, 0, 0), (0, 1, 0), a); p = M[:3, :3]@np.array((p0[0], 0, p0[1])); M[:3, 3] = p1[0]-p[0], 0, p1[1]-p[2]; return M
def pose(group, cyl, deg):
    s = MO['stored']; T = MO['turn']
    if group in T: return _turn(T[group]['at'], T[group]['axis'], T[group]['ratio']*(deg-s))
    if group == 'still' or group is None: return np.eye(4)
    if group == 'rod': return _bar(crankpin(cyl, s), (0, cross_z(cyl, s)), crankpin(cyl, deg), (0, cross_z(cyl, deg)))
    if group == 'crosshead': return _shift(0, 0, cross_z(cyl, deg)-cross_z(cyl, s))
    if group == 'toggle_1': return _bar(MO['toggle']['A'], elbow(cyl, s), MO['toggle']['A'], elbow(cyl, deg))
    if group == 'toggle_2': return _bar(elbow(cyl, s), cross(cyl, s), elbow(cyl, deg), cross(cyl, deg))
    if group == 'valve': return _shift(0, 0, 0 if deg == s else MO['valve']['stored'][cyl-1]-valve_lift(alpha(cyl, deg)))
    if group == 'valve_drive': return _shift(0, 0, 0 if deg == s else MO['valve_drive']['ratio']*(valve_lift(alpha(cyl, deg))-MO['valve']['stored'][cyl-1]))
    if group == 'quantity': return _shift(0, 0, 0 if deg == s else MO['quantity']['stroke']*injected(alpha(cyl, deg)))       # all fourteen are drawn at rest
    n, k = group.rsplit('_', 1); k = int(k)-1
    if n in ('needle', 'needle_spring'): Q = MO['quantity']; l = MO['needle']['lift'] if deg != s and Q['start'] < (alpha(cyl, deg)+180) % 360-180 < Q['end'] else 0.       # all are drawn shut
    if n == 'needle_spring': u = np.array(MO['needle']['dir'][k]); p = MO['needle']['spring'][k]; top = np.array(p['at'])+(0, CYL[cyl-1], 0); M = np.eye(4); M[:3, :3] -= l/p['long']*np.outer(u, u); M[:3, 3] = top-M[:3, :3]@top; return M
    if n == 'needle': return _shift(*(l*x for x in MO['needle']['dir'][k]))
    p = MO['pumps'][k]; u = p['dir']; l = pump_radius(k, deg)-p['q']                     # how much farther out than stored the roller stands
    if n in ('pump', 'plunger'): return _shift(u[0]*l, 0, u[1]*l)
    if n == 'pump_spring': c = 1-l/p['spring_long']; M = np.eye(4); U = np.outer((u[0], 0, u[1]), (u[0], 0, u[1])); M[:3, :3] += (c-1)*U; q = MO['turn']['supply']['at']; top = np.array((q[0]+u[0]*p['spring_top'], 0, q[2]+u[1]*p['spring_top'])); M[:3, 3] = top-M[:3, :3]@top; return M
    raise KeyError(group)
GROUPS = dict(still='does not move', shaft='turns with the crankshaft', rod='connecting rod: big end on the crankpin, small end on the crosshead pin', crosshead='straight up and down: crosshead, slippers, piston rod, piston, rings',
  toggle_1='first link of the oil lever, about its fixed joint on the wall', toggle_2='second link, from the elbow to the arm on the crosshead', valve='exhaust valve spindle, its air piston and the piston of its actuator', valve_drive='working piston of the exhaust-valve control unit: up when the valve goes down', idler='intermediate wheel', supply='wheel and camshaft of the supply unit, with the wheel that drives the servo pumps',
  pump='roller and tappet of a fuel pump, on its cam', plunger='plunger of a fuel pump', pump_spring='spring of a fuel pump (squeezed, not stiff)', servo='servo-oil pump and its pinion', turbo='turbocharger rotor', quantity='piston that measures the fuel of one injection', needle='injector needle and its spindle', needle_spring='spring of an injector needle (squeezed, not stiff)')
# ================================================================ the group of every piece
class _Sub:
    def __init__(s, name):
        d = np.load(npz(name)); s.name = name; s.meta = json.loads(str(d['meta'])); s.names = [q['name'] for q in s.meta]; s.part, s.T, s.cyl = d['part'], d['T'].astype(float), d['cyl']; n = len(s.names); s.V = [d[f'v{i}'] for i in range(n)]; s.F = [d[f'f{i}'] for i in range(n)]
        lo, hi = np.array([v.min(0) for v in s.V], float), np.array([v.max(0) for v in s.V], float); m, h = (lo+hi)/2, (hi-lo)/2; A = s.T[:, :3, :3]; s.c = np.einsum('nij,nj->ni', A, m[s.part])+s.T[:, :3, 3]; e = np.einsum('nij,nj->ni', np.abs(A), h[s.part]); s.lo, s.hi, s.size = s.c-e, s.c+e, 2*h[s.part].max(1); s.man = {}; s.gap = {}
    def solid(s, i, T):
        import manifold3d as m3
        if i not in s.man: q = m3.Manifold(m3.Mesh(np.ascontiguousarray(s.V[i], np.float32), np.ascontiguousarray(s.F[i], np.uint32))); s.man[i] = q if q.status() == m3.Error.NoError else None
        return None if s.man[i] is None else s.man[i].transform(T[:3, :4])
def touching(S, k, cand, reach=4.):
    """[(gap, piece)] of the pieces `cand` near piece k, nearest first; pieces that will not close are measured from their corners"""
    out = []; a = None
    for j in cand:
        r = np.linalg.solve(S.T[j], S.T[k]); key = (S.part[j], S.part[k], *np.round(r[:3, 3], 1).tolist(), *np.round(r[:3, :3], 3).ravel().tolist())      # the same two pieces lie together in every cylinder
        if key in S.gap:
            if S.gap[key] < reach: out.append((S.gap[key], int(j)))
            continue
        a = a or S.solid(S.part[k], S.T[k]); b = S.solid(S.part[j], S.T[j])
        if a is not None and b is not None: g = a.min_gap(b, reach)
        else: v = S.V[S.part[j]]@S.T[j][:3, :3].T+S.T[j][:3, 3]; w = S.V[S.part[k]]@S.T[k][:3, :3].T+S.T[k][:3, 3]; g = float(min(np.sqrt(((v-x)**2).sum(1).min()) for x in w[::max(1, len(w)//200)]))
        S.gap[key] = round(float(g), 3)
        if g < reach: out.append((round(float(g), 3), int(j)))
    return sorted(out)
def resolve(name, S=None):
    """group of every piece of a subsystem; what no name can tell is settled by touch"""
    S = S or _Sub(name); G = [group_of(name, S.names[p], int(c), T, m) for p, c, T, m in zip(S.part, S.cyl, S.T, S.c)]; mv = np.array([k for k, g in enumerate(G) if g not in (None, 'still', 'unknown')], int)
    if name in MOVES and name not in OWN_RULES and len(mv):                            # an ordinary bolt that nobody's rule names may hold a moving part
        for k, g in enumerate(G):
            if g == 'still' and FAST.match(S.names[S.part[k]]) and ((S.lo[mv] < S.hi[k]) & (S.hi[mv] > S.lo[k])).all(1).any(): G[k] = None
    guess = {S.names[p] for p, g in zip(S.part, G) if g == 'unknown'}; G = [None if g == 'unknown' else g for g in G]; todo = [k for k, g in enumerate(G) if g is None]; notes = {}
    if todo:
        known = np.array([k for k, g in enumerate(G) if g is not None and not FAST.match(S.names[S.part[k]])])
        for turn in range(3):                                                         # a washer or a nut may touch only another bolt: go round again
            left = []
            for k in todo:
                cand = known[((S.lo[known] < S.hi[k]+3) & (S.hi[known] > S.lo[k]-3)).all(1)]; cand = cand[np.argsort(S.size[cand])][:14]; t = touching(S, k, cand)
                if not t: left.append(k); continue
                best, many = {}, {}
                for g, j in t: best.setdefault(G[j], (g, S.names[S.part[j]])); many[G[j]] = many.get(G[j], 0)+(g < .3)
                G[k] = min(best, key=lambda x: (max(best[x][0], .3), -many[x], x != 'still', best[x][0]))
                if len(best) > 1 and sorted(b[0] for b in best.values())[1] < .3: notes.setdefault((S.names[S.part[k]], tuple(sorted(best))), []).append((k, best))
            known = np.r_[known, [k for k in todo if G[k] is not None]].astype(int); todo = left
            if not todo: break
        for k in todo: G[k] = 'still'; notes.setdefault((S.names[S.part[k]], ('nothing',)), []).append((k, {}))
    for n in sorted(guess): notes.setdefault((n, ('no rule',)), []).extend((k, {G[k]: 1}) for k in range(len(G)) if S.names[S.part[k]] == n)
    return G, notes
FAST = re.compile(r'^(hex|nut|cap|washer|stud|bolt|screw)_')
def groups(sub):
    """list of group names, one per piece, from motion.json if it fits the file, else worked out now"""
    if os.path.exists(JSON):
        k = json.load(open(JSON))['kinds'].get(sub); d = np.load(npz(sub)); names = [q['name'] for q in json.loads(str(d['meta']))]
        if k is not None and all(n in k for n in names):
            n, out, ok = {}, [], True
            for p in d['part']:
                a = k[names[p]]; j = n[p] = n.get(p, -1)+1
                if isinstance(a, str): out.append(a)
                elif j < len(a): out.append(a[j])
                else: ok = False; break
            if ok and all(isinstance(k[names[p]], str) or len(k[names[p]]) == j+1 for p, j in n.items()): return out
    return resolve(sub)[0]
_ALL = {}
def piece(sub, name, cyl, T):
    """group of one piece in hand, also one from dense/out_cut (kinds SUB.kind and kind__cut): what the name cannot tell is looked up at the same place in out/SUB.npz"""
    if '.' in name and name.split('.')[0] in SUBS: sub, name = name.split('.', 1)
    name = name[:-5] if name.endswith('__cut') else name
    if sub not in _ALL:
        _ALL[sub] = {}
        if os.path.exists(npz(sub)):
            d = np.load(npz(sub)); N = [q['name'] for q in json.loads(str(d['meta']))]
            for k, g in enumerate(groups(sub)): _ALL[sub].setdefault(N[d['part'][k]], []).append((d['T'][k][:3, 3], g))
    a = _ALL[sub].get(name)
    if not a: return group_of(sub, name, cyl, T, np.asarray(T, float)[:3, 3]) or 'still'
    p = np.asarray(T, float)[:3, 3]; return a[0][1] if len(a) == 1 else min(a, key=lambda x: float(((x[0]-p)**2).sum()))[1]
def turned(sub, deg):
    """the T array of out/SUB.npz at crank angle deg"""
    d = np.load(npz(sub)); T = d['T'].astype(float); M = {}
    for k, g in enumerate(groups(sub)):
        if g != 'still': c = int(d['cyl'][k]); q = (g, c); M[q] = pose(g, c or 1, deg) if q not in M else M[q]; T[k] = M[q]@T[k]
    return T
def write():
    K, tot, notes = {}, {}, []
    for s in SUBS+['hall']:
        if not os.path.exists(npz(s)): continue
        S = _Sub(s); G, no = resolve(s, S); K[s] = {}; notes += [(s, *k, len(v), v[0]) for k, v in no.items()]
        for i, n in enumerate(S.names):
            a = [G[k] for k in np.flatnonzero(S.part == i)]; K[s][n] = a[0] if len(set(a)) == 1 else a or 'still'
        for g in G: tot[g] = tot.get(g, 0)+1
    J = dict(about='What moves in the engine: dense/motion.py writes this file, dense/motion.js reads it. kinds: subsystem -> kind -> group, or one group per piece in the order of out/SUB.npz. deg is the crank angle of cylinder 1 after its top dead centre; the parts are stored at numbers.stored and must keep counting beyond 360. folder: where the geometry was read, dense/out or its frozen copy dense/out_final.', folder=HERE_OUT, groups=GROUPS, numbers=MO, kinds=K)
    t = JSON+f'.{os.getpid()}.tmp'; json.dump(J, open(t, 'w'), separators=(',', ':')); os.replace(t, JSON); return tot, notes
class World:
    """all pieces of some subsystems between two heights of Y, with their groups"""
    def __init__(w, subs, y0=-1e9, y1=1e9):
        w.S = {s: _Sub(s) for s in subs if os.path.exists(npz(s))}; w.sub, w.k, w.g = [], [], []
        for s, S in w.S.items():
            G = groups(s); q = np.flatnonzero((S.hi[:, 1] > y0) & (S.lo[:, 1] < y1)); w.sub += [s]*len(q); w.k += q.tolist(); w.g += [G[k] for k in q]
        w.lo, w.hi = (np.array([getattr(w.S[s], a)[k] for s, k in zip(w.sub, w.k)]) for a in ('lo', 'hi')); w.g = np.array(w.g); w.n = len(w.k); w.size = (w.hi-w.lo).max(1)
        w.name = [w.S[s].names[w.S[s].part[k]] for s, k in zip(w.sub, w.k)]; w.cyl = np.array([w.S[s].cyl[k] for s, k in zip(w.sub, w.k)])
    def solid(w, i, M=None): S = w.S[w.sub[i]]; T = S.T[w.k[i]]; return S.solid(S.part[w.k[i]], T if M is None else M@T)
def check(cyl=3):
    """pieces round one cylinder, and the two ends and the gear bay, whose neighbours do not move with them"""
    import time; t0 = time.time(); y = CYL[cyl-1]; out = {}
    for y0, y1, subs in ((y-845, y+845, ['shaft', 'running', 'piston', 'frame', 'bedplate', 'block']), (y-600, y+600, ['valve', 'cover', 'fuel']), (-2100, -850, ['shaft', 'bedplate', 'frame']), (23600, 25800, ['shaft', 'bedplate', 'frame']), (10900, 11850, ['shaft', 'bedplate', 'frame']), (9800, 12950, ['fuel', 'shaft']), (TC_Y[0]-1300, TC_Y[0]+1750, ['turbo'])):
        w = World(subs, y0, y1); mv = np.flatnonzero(w.g != 'still'); near = np.zeros(w.n, bool); near[mv] = True
        a, b = w.lo[mv].min(0), w.hi[mv].max(0); cand = np.flatnonzero((w.lo < b+5).all(1) & (w.hi > a-5).all(1))
        seen = {}
        for i in cand:
            if w.size[i] > 450: continue                                              # small things only: a small thing belongs to what it sits in
            q = cand[((w.lo[cand] < w.hi[i]+1.5) & (w.hi[cand] > w.lo[i]-1.5)).all(1)]; q = q[q != i]; key = (w.sub[i], w.name[i], w.g[i])
            if not len(q) or (w.g[q] == w.g[i]).all() or seen.get(key, 0) > 2: continue
            seen[key] = seen.get(key, 0)+1; s = w.solid(i)                             # three of a kind are enough
            if s is None: continue
            d = {}; q = q[np.lexsort((w.size[q], w.g[q] != w.g[i]))][:14]              # first the parts it should belong to
            for j in q:
                t = w.solid(j)
                if t is None: continue
                g = s.min_gap(t, 1.5)
                if g < 1.5: d.setdefault(w.g[j], []).append((round(g, 2), f'{w.sub[j]}.{w.name[j]}'))
                if w.g[i] in d: break
            if d and w.g[i] not in d and (w.g[i] == 'still' or min(min(v) for v in d.values())[0] < .1): out.setdefault((w.sub[i], w.name[i], w.g[i]), []).append({g: min(v) for g, v in d.items()})
        for i in cand:                                                                # and large still ones that nothing still holds, but something moving does
            if w.size[i] <= 450 or w.g[i] != 'still' or seen.get(key := (w.sub[i], w.name[i], '-'), 0) > 1: continue
            q = cand[((w.lo[cand] < w.hi[i]+1) & (w.hi[cand] > w.lo[i]-1)).all(1)]; q = q[(q != i)]; mq = [j for j in q if w.g[j] != 'still' and w.sub[j] != w.sub[i] or w.g[j] != 'still' and w.size[j] > 300]; sq = [j for j in q if w.g[j] == 'still']
            if not mq: continue
            seen[key] = seen.get(key, 0)+1; s = w.solid(i); t = [w.solid(j) for j in mq[:6]]
            if s is None or not any(x is not None and s.min_gap(x, 1.) < .5 for x in t): continue
            if not any((x := w.solid(j)) is not None and s.min_gap(x, 1.) < .5 for j in sq): out.setdefault((w.sub[i], w.name[i], 'still'), []).append({w.g[mq[0]]: (0, f'{w.sub[mq[0]]}.{w.name[mq[0]]}')})
        print(f'  Y {y0:.0f}..{y1:.0f}: {len(cand)} pieces near {len(mv)} moving ones, {time.time()-t0:.0f} s', flush=True)
    return out
def say(notes):
    for s in SUBS:
        q = [x for x in notes if x[0] == s]; a, b, c = [f'{x[1]} ({x[3]}, {next(iter(x[4][1]))})' for x in q if x[2] == ('no rule',)], [f'{x[1]} ({x[3]})' for x in q if x[2] == ('nothing',)], [x for x in q if x[2] not in (('no rule',), ('nothing',))]
        if a: print(f'{s}: no rule names these, settled by touch:', ', '.join(a))
        if b: print(f'{s}: touch no neighbour, taken as still:', ', '.join(b))
        for x in c: print(f'{s}: {x[1]}, {x[3]} pieces, touches parts of', ' and '.join(x[2]), {g: n for g, (d, n) in x[4][1].items()})
def layout_faults(lift=None, tol=.5):
    """does layout.py draw the exhaust valves where this file has them at the stored angles? params/engine.json is read now, not from motion.json"""
    lift = [1000*x for x in VLIFT] if lift is None else lift; P = json.load(open(HERE+'/../params/engine.json')); F = []
    for k, n in (('opens', 'exh_open'), ('shuts', 'exh_close')):
        if abs(MO['valve'][k]-float(P[n]['value'])) > .01: F.append(f"valve timing: motion.json has {k} {MO['valve'][k]}, params/engine.json {P[n]['value']}: run motion.py --write")
    if len(lift) != N or MO['deg'] != DEG: return F+['layout.DEG is not what motion.json was made from: run motion.py --write']
    return F+[f'layout.VLIFT position {i+1}: {lift[i]:.1f} mm, valve_lift({DEG[i]:g}) gives {valve_lift(DEG[i]):.1f}' for i in range(N) if abs(lift[i]-valve_lift(DEG[i])) > tol]
def solid_faults(tol=.5):
    """do the pieces in out/ stand where this file has them at the stored angles? Everything that moves up and down with its own cylinder, and the pump rollers on their cams"""
    F = []
    def heights(sub, name, want, rest=None):
        d = np.load(npz(sub)); m = [q['name'] for q in json.loads(str(d['meta']))].index(name); k = np.flatnonzero(d['part'] == m); z = d['T'][k][:, 2, 3].astype(float); c = d['cyl'][k]; w = np.array([want(int(i)) for i in c])
        if set(c.tolist()) != set(range(1, N+1)): F.append(f'{sub}.{name}: not one for every cylinder'); return
        e = z-w; e -= np.median(e) if rest is None else rest
        for i, x in sorted(zip(c.tolist(), e.tolist())):
            if abs(x) > tol: F.append(f'{sub}.{name} position {i}: stands {x:+.1f} mm from where it belongs at {DEG[i-1]:g} degrees: build {sub} again')
    heights('valve', 'valve_spindle', lambda i: Z_SEAT-valve_lift(DEG[i-1]), 0)
    heights('fuel', 'valve_control_power_piston', lambda i: MO['valve_drive']['ratio']*valve_lift(DEG[i-1]))
    heights('running', 'crosshead_pin', lambda i: cross_z(i, STORED), 0); heights('piston', 'piston_rod', lambda i: cross_z(i, STORED), 0)
    for n in ('quantity_piston', 'injector_needle', 'injector_spindle'): heights('fuel', n, lambda i: 0)      # all drawn at rest
    for sub, name in (('shaft', 'crankpin'), ('running', 'bottom_end_white_metal_lower')):                 # both are placed by the middle of the crankpin
        d = np.load(npz(sub)); m = [q['name'] for q in json.loads(str(d['meta']))].index(name)
        for i, t in zip(d['cyl'][d['part'] == m], d['T'][d['part'] == m].astype(float)):
            x, z = pin(int(i)-1); g = math.hypot(t[0, 3]-x, t[2, 3]-z)
            if g > tol: F.append(f'{sub}.{name} position {i}: stands {g:.1f} mm from the crankpin of layout.py: build {sub} again')
    for k, p in enumerate(MO['pumps']):
        if abs(p['q']-pump_radius(k, STORED)) > tol: F.append(f"fuel pump {k+1}: its roller stands {p['q']-pump_radius(k, STORED):+.1f} mm off its cam: build fuel again")
    return F
if __name__ == '__main__':
    from calm import calm; calm()                                                   # the volume library else takes every core
    if {'--write', '--check'} & set(sys.argv):
        F = layout_faults() or ('--write' in sys.argv and solid_faults())               # never write a motion for pieces drawn at another instant
        if F: sys.exit('motion.py stops, the stored positions and the motion have come apart:\n  '+'\n  '.join(F))
    if '--write' in sys.argv:
        tot, notes = write(); print(f'{JSON}: {os.path.getsize(JSON)} bytes from dense/{HERE_OUT};', ', '.join(f'{g} {n}' for g, n in sorted(tot.items(), key=lambda x: -x[1])))
        say(notes)
    if '--at' in sys.argv:
        i = sys.argv.index('--at'); deg = float(sys.argv[i+1]); f = f'{HERE}/out_cut/deg_{deg:g}'; os.makedirs(f, exist_ok=True)
        for s in (sys.argv[i+2].split(',') if len(sys.argv) > i+2 else SUBS):
            if os.path.exists(npz(s)): d = dict(np.load(npz(s))); d['T'] = turned(s, deg).astype(np.float32); np.savez(f'{f}/{s}.npz', **d)
        print(f)
    if '--check' in sys.argv:
        bad = solid_faults()
        for s in SUBS:
            if s in MOVES and os.path.exists(npz(s)): say([(s, *k, len(v), v[0]) for k, v in resolve(s)[1].items()])
        for (s, n, g), v in sorted(check().items()): print(f'{s}.{n}: group {g}, but the only parts it touches are', '; '.join(f'{a} ({b[1]}, gap {b[0]})' for a, b in v[0].items()), f'[{len(v)}]')
        if bad: sys.exit('motion.py --check: pieces do not stand where the motion has them:\n  '+'\n  '.join(bad))
        print('stored positions: every piece looked at stands within 0.5 mm of the motion')
    if '--js' in sys.argv:
        import subprocess
        q = [(g, c, d) for g in ['still', 'rod', 'crosshead', 'toggle_1', 'toggle_2', 'valve', 'valve_drive', 'quantity', 'needle_1', 'needle_2', 'needle_3', 'needle_spring_1', 'needle_spring_2', 'needle_spring_3'] for c in range(1, 15) for d in (352, 0, 17.3, 95, 123, 200.7, 251, 300, 777.7)]+[(g, 0, d) for g in list(MO['turn'])+[f'{n}_{k}' for n in ('pump', 'plunger', 'pump_spring') for k in range(1, len(MO['pumps'])+1)] for d in (352, 0, 17.3, 95, 200.7, 300, 777.7)]
        code = f"import {{createMotion}} from '{HERE}/motion.js'; import fs from 'fs'; const M = createMotion(JSON.parse(fs.readFileSync('{JSON}'))); console.log(JSON.stringify({json.dumps(q)}.map(([g, c, d]) => Array.from(M.pose(g, c, d)))))"
        r = np.array(json.loads(subprocess.run(['node', '--input-type=module', '-e', code], capture_output=True, text=True, check=True).stdout)).reshape(-1, 4, 4).transpose(0, 2, 1); a = np.array([pose(*x) for x in q])
        corner = np.array([[x, y, z, 1] for x in (-1500, 1500) for y in (-1500, 1500) for z in (-1500, 1500)], float); worst = 0
        for (g, c, d), m, n in zip(q, r, a):
            t = MO['turn'].get(g); o = np.array(t['at'] if t else (0, CYL[c-1] if c else 0, 4000), float); p = corner.copy(); p[:, :3] += o; worst = max(worst, float(np.abs((p@m.T-p@n.T)[:, :3]).max()))
        print(f'{len(q)} poses in motion.js and motion.py agree to {worst:.6f} mm (corners of a 3 m cube round each part)'); sys.exit(worst > .01)
