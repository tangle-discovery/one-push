"""The exploded view: how far each piece floats away.  In Blender:
    from explode import offset;  load(names, material, move=offset)                      # all apart
    load(names, material, move=lambda s, k, c, T: offset(s, k, c, T, f=.6))              # f = 0 together .. 1 fully apart: use it for a film too
offset(sub, kind, cyl, T, f=1, small=1) -> 3 mm. small=0 leaves bolts and covers on their parts. Works on out/, on out_cut/NAME (section.py --split) and on out_cut/NAME.npz (kinds called SUB.kind; faces `__cut` go with their piece).
Three steps are added up: the subsystem (BASE), the layer inside it (RULES, first match counts), and small things along their own axis: bolts three times their length out of their hole, covers, gaskets and glasses off their face.
Where things go, looking from the free end: bedplate down, crankshaft stays, frame, block, liners, covers and valves up in this order; running gear and pistons out to the fuel side; the rail above them; scavenge receiver, coolers, turbochargers, exhaust receiver out to the exhaust side; pipes, galleries and wiring outermost, on the fuel side also lower, so that they do not hide the running gear.
Fully apart the machine fills about X -12500..14000, Z -8500..25000."""
import os, re, json, math
import numpy as np
from layout import CYL, ROD, pin, zx, zcrown
HERE = os.path.dirname(os.path.abspath(__file__))
FASTENER = re.compile(r'(^|_)(bolts?|nuts?|screws?|capscrews?|washers?|rivets?|hydnuts?|locknuts?|(hex|cap|nutted)_m?\d+|lockwire|split_pin|stud_cap|cage_stud_cap|eyebolt)(_|$|\d)'); COVER = re.compile(r'(cover|lid|hatch|_door|door_|manhole|blank|dished_cap)'); SEAL = re.compile(r'(gasket|o_?ring|seal)'); GLASS = re.compile(r'(glass|pane|bezel|dial|needle|plate_\d+x|number|stencil|digit|label)')
def _side(c): return 1. if c[0] >= 0 else -1.
# subsystem: function of the piece's centre c -> its own offset (dx, dy, dz)
def _shaft(c): return (0, .8*max(0, c[1]-23600)+.8*min(0, c[1]+840), 0)
def _fuel(c): return (-6000, 0, 1200) if c[2] < 5500 else (-3300, 0, 10400)
def _pipes(c):
    if c[0] < 700: return (-5500, 0, -3500+.15*c[2])
    return (7000, 0, -1500) if c[2] < 6000 else (2200, 0, 6000)
BASE = dict(bedplate=lambda c: (0, 0, -4200), shaft=_shaft, frame=lambda c: (0, 0, 2000), running=lambda c: (-5200, 0, 1400), piston=lambda c: (-4800, 0, 5600), block=lambda c: (0, 0, 5600), cover=lambda c: (0, 0, 9600), valve=lambda c: (0, 0, 11800), fuel=_fuel,
    exhaust=lambda c: (3400, 0, 7600), turbo=lambda c: (5400, 0, 4400), air=lambda c: (2900, 0, 600) if c[0] < 2775 else (4900, 0, 600), gallery=lambda c: (-7600, 0, -4500+.15*c[2]) if c[0] < 0 else (8800, 0, .45*max(0, c[2])), pipes=_pipes, wiring=lambda c: (-9600, 0, -4000+.15*c[2]) if c[0] < 0 else (11200, 0, .45*max(0, c[2])))
# inside a subsystem: (pattern, dx, dy, dz, away): away = extra along X to the side the piece is on. dz of the running gear is measured along the rod
RULES = dict(
  bedplate=[(r'^(tank_top|resin_chock|hold_down_lower|side_stopper|stopper|wedge)', 0, 0, -2300, 0), (r'(^|_)(oil_)?pan|drain|strainer|crankcase_grating|grating_', 0, 0, -1400, 0), (r'main_stud_(nut|washer)|nut_lock', 0, 0, 2100, 0), (r'^(main_bearing_)?cap(_|$)|main_bearing_cap', 0, 0, 1700, 0), (r'(shell|white_metal)_upper|shell_keeper', 0, 0, 1250, 0), (r'(shell|white_metal)_lower|drip_ring', 0, 0, 800, 0), (r'main_stud', 0, 0, 350, 0), (r'pipe|elbow|nozzle|probe|sensor|cable', 0, 0, 0, 900), (r'hold_down', 0, 0, 500, 0)],
  frame=[(r'^relief', 0, 0, 0, 2000), (r'^door_gasket', 0, 0, 0, 700), (r'^door', 0, 0, 0, 1250), (r'^wall_door_frame', 0, 0, 0, 450), (r'^wall', 0, 0, 0, 300), (r'^tie_rod_tube', 0, 0, 0, 0), (r'^tie_rod', 0, 0, 0, 0)],
  running=[(r'^bottom_end_(cap|stud|nut)|^stud_thread|^cap_drain', 0, 0, -1000, 0), (r'^bottom_end_(shell|white_metal)_lower', 0, 0, -650, 0), (r'^bottom_end_shim', 0, 0, -450, 0), (r'^bottom_end_(shell|white_metal)_upper', 0, 0, -250, 0), (r'^crosshead_(shell|white_metal)_lower', 0, 0, 350, 0), (r'^crosshead_shim', 0, 0, 500, 0), (r'^(guide|shoe)', 0, 650, 850, 0), (r'^(crosshead_end_cover|end_cover)', 0, 1150, 850, 0), (r'^(crosshead_pin|pin_bore)', 0, 0, 850, 0), (r'^crosshead_(shell|white_metal)_upper', 0, 0, 1300, 0), (r'^crosshead|^cap_lifting', 0, 0, 1700, 0)],
  block=[(r'^(liner_support_ring|support_ring|window_cover)', 0, 0, 900, 0), (r'^(water_jacket|water_transfer|transfer_sleeve)', 0, 0, 1800, 750), (r'^(cylinder_liner|liner_o|antipol|cooling_bore)', 0, 0, 1900, 0), (r'quill', 0, 0, 1900, 900), (r'^(core_hole|piston_underside|door)', 0, 0, 0, 650)],
  cover=[(r'(stud_nut|hydraulic_nut|nut_cap|cover_nut|stud_cap|protective_cap)', 0, 0, 1100, 0), (r'^(cover_)?stud', 0, 0, 500, 0), (r'start|relief|indicator|cock|pipe|main', 0, 0, 500, 700)],
  valve=[(r'^actuator|^port_o|^vent_plug', 0, 0, 2300, 0), (r'^(air_spring_cover|spindle_c|piston_safety|stroke)', 0, 0, 1750, 0), (r'^(air_|main_branch_air)', 0, 0, 1250, 0), (r'^(valve_spindle|stem_chrome|vane)$', 0, 0, -900, 0), (r'^seat', 0, 0, -500, 0), (r'^(guide_bush|sealing_air|stem_seal)', 0, 0, 700, 0), (r'^bellows|^mattress|^branch_mattress|^exhaust_gasket', 1300, 0, 900, 0), (r'pipe|union|flange|clamp|valve|sight|oil|branch|main', 0, 0, 0, 800)],
  exhaust=[(r'sheet|cladding|band|buckle|screw', 0, 0, 500, 650), (r'wool|lagging|mat', 0, 0, 250, 330)],
  fuel=[(r'^injector', 4200, 0, 700, 0), (r'^(hydraulic_arch|arch_)', 1900, 0, 1500, 0), (r'^(hp_pipe|hp_collar|leak_union|hp_cross)', 1900, 0, 600, 0), (r'^(injection_control|quantity|rail_valve|icu|control_valve)', 0, 0, 500, 650), (r'^(valve_control|vcu)', 0, 0, 1000, 0), (r'^(module|box|leak_tank|level)', 0, 0, 0, 1200), (r'^(bracket|rail_saddle|small_rail)', 700, 0, -400, 0), (r'^(fuel_pump|delivery|pump_stud|pump_delivery)', 0, 0, 900, 0), (r'^(servo_pump|servo_drive)', 0, 0, 0, 900), (r'^(pump_camshaft|pump_roller|pump_tappet|camshaft)', 0, 0, 450, 0)],
  turbo=[(r'lagging|sheet|seam|latch|mat|blanket', 0, 0, 1500, 0), (r'uptake|gas_outlet', 0, 0, 1000, 0)], air=[], shaft=[], gallery=[], pipes=[], wiring=[])
RULES = {k: [(re.compile(r[0]), *r[1:]) for r in v] for k, v in RULES.items()}
AXIAL = dict(turbo=(('silencer|felt', -1900), ('compressor|volute|diffuser|insert_wall|wheel_back|nose', -900), ('turbine|gas_inlet|nozzle|shroud|exhaust_diffuser|blade|disc', 900)))      # along the rotor
_C = {}
def _shape(sub, kind):
    """centre and size of a kind in its own coordinates, from out/SUB.npz (read once)"""
    if sub not in _C:
        _C[sub] = {}; p = f'{HERE}/out/{sub}.npz'
        if os.path.exists(p):
            d = np.load(p)
            for i, q in enumerate(json.loads(str(d['meta']))): v = d[f'v{i}']; a, b = v.min(0), v.max(0); _C[sub][q['name']] = ((a+b)/2, b-a)
    return _C[sub].get(kind, (np.zeros(3), np.full(3, 100.)))
def offset(sub, kind, cyl, T, f=1., small=1.):
    if '.' in kind and kind.split('.')[0] in BASE: sub, kind = kind.split('.', 1)
    if sub not in BASE: return None
    kind = kind[:-5] if kind.endswith('__cut') else kind; T = np.asarray(T, float); m, size = _shape(sub, kind); c = T[:3, :3]@m+T[:3, 3]; o = np.array(BASE[sub](c), float); fast = FASTENER.search(kind)
    if sub == 'piston' and cyl: o += _piston(kind, c, cyl)
    for r in RULES.get(sub, ()):
        if r[0].search(kind):
            d = np.array(r[1:4], float); d[0] += r[4]*_side(c); y = CYL[cyl-1] if cyl else c[1]; d[1] *= np.sign(c[1]-y) if abs(c[1]-y) > 5 else 0
            if sub == 'running' and cyl: x, z = pin(cyl-1); k = d[2]/ROD; d = np.array((d[0]-x*k, d[1], (zx(cyl-1)-z)*k))
            if sub == 'frame' and kind in ('tie_rod_nut', 'tie_rod_washer', 'tie_rod_cap'): d[2] += 900 if c[2] > 3000 else -900
            o += d; break
    for p, d in AXIAL.get(sub, ()):
        if re.search(p, kind): o[1] += d; break
    if small:
        if fast: o += T[:3, 2]*min(500, max(25, 3*size[2]))*small
        elif COVER.search(kind) or SEAL.search(kind) or GLASS.search(kind):
            k = int(np.argmin(np.abs(T[:3, :3])@size)); n = np.zeros(3); a = np.array((0, CYL[cyl-1] if cyl else c[1], 6500 if sub in ('block', 'cover', 'fuel') else 2500)); n[k] = np.sign(c[k]-a[k]) or 1; big = float(size.max()); o += n*min(400, big*(.25 if SEAL.search(kind) else .5 if COVER.search(kind) else .8))*small      # off the face it lies on
    return o*f
def _piston(kind, c, cyl):
    if re.match(r'^(gland|oil_scraper|scraper|oil_catch|seal_|garter|seal_segment)', kind): return np.array((2300, 0, -300+2.5*(c[2]-5080)), float)
    top = zcrown(cyl-1)
    for p, z in ((r'^piston_ring|^ring_', 2100+4*(c[2]-top+250)), (r'^crown', 1500), (r'jet|drum|feed_sleeve', 1050), (r'^skirt', 600), (r'^(foot|compression_shim|shim|return_spout)', -350)):
        if re.search(p, kind): return np.array((0, 0, z), float)
    return np.zeros(3)
if __name__ == '__main__':          # python dense/explode.py NAME [--cyl 4,5] [--subs a,b] [--f 1] [--small 1] [--folder dir]: writes dense/out_cut/NAME/SUB.npz already apart, for look.sh SUBS --folder dense/out_cut/NAME
    import argparse; from layout import SUBS, PLANES
    p = argparse.ArgumentParser(); p.add_argument('name'); p.add_argument('--cyl'); p.add_argument('--subs'); p.add_argument('--f', type=float, default=1); p.add_argument('--small', type=float, default=1); p.add_argument('--folder', default=HERE+'/out'); a = p.parse_args(); want = [int(x) for x in a.cyl.split(',')] if a.cyl else None; os.makedirs(f'{HERE}/out_cut/{a.name}', exist_ok=True); box = []
    for s in a.subs.split(',') if a.subs else SUBS:
        if not os.path.exists(f'{a.folder}/{s}.npz'): continue
        d = dict(np.load(f'{a.folder}/{s}.npz')); K = [q['name'] for q in json.loads(str(d['meta']))]; T = d['T'].astype(float); keep = np.ones(len(T), bool)
        if want: y = np.array([(t[:3, :3]@_shape(s, K[i])[0]+t[:3, 3])[1] for i, t in zip(d['part'], T)]); keep = np.array([c in want if c else any(PLANES[w-1+(w > 7)]-100 < q < PLANES[w+(w > 7)]+100 for w in want) for c, q in zip(d['cyl'], y)])
        for k in np.flatnonzero(keep): T[k, :3, 3] += offset(s, K[d['part'][k]], int(d['cyl'][k]), T[k], a.f, a.small)
        d['part'], d['T'], d['cyl'] = d['part'][keep], T[keep].astype(np.float32), d['cyl'][keep]; np.savez(f'{HERE}/out_cut/{a.name}/{s}.npz', **d); print(s, int(keep.sum()), *(T[keep][:, :3, 3].min(0).round().tolist()+T[keep][:, :3, 3].max(0).round().tolist() if keep.any() else ()))
