"""Our solids against the maker's sheets.   python dense/maker.py   [--out FOLDER] [--picture FILE] [--test]

Reads dense/maker.json (every number of the sheets, with its own error) and the solids in dense/out. Prints, worst first, what is
missing, wrong in number or out of place. A number counts as met when ours lies within that number's own error. Ends with 1 while a line is open.
--picture draws our own outline (side, end and plan) with the measured points of the sheets over it: green = met, red = open, blue = not checked. No line of the maker's drawing is copied.
--test builds stand-ins that fit every number checked, then moves or removes one after another: each must be caught; then puts faults into the solids that stand, for the checks that have no stand-in.
Only the surveyor changes this file. Where a part is not found, its line says which names were looked for: tell the surveyor if yours is called otherwise."""
import sys, os, re, json, itertools
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); BIG = 1e6
MK = json.load(open(HERE+'/maker.json')); CY = MK['cylinder_y']; E = {e['id']: e for e in MK['entries']}
ENGINE = 'bedplate frame shaft running block piston cover valve fuel turbo air exhaust gallery pipes wiring'.split()

class Part:                                                     # one instance: name, subsystem, points and faces in our frame
    __slots__ = ('sub', 'name', 'mat', 'loc', 'T', 'faces', '_p', '_b')
    def __init__(s, sub, name, loc, T, faces=None, mat=''): s.sub, s.name, s.loc, s.T, s.faces, s.mat, s._p, s._b = sub, name, loc, T, faces, mat, None, None
    @property
    def p(s):
        if s._p is None: s._p = s.loc@s.T[:3, :3].T+s.T[:3, 3]
        return s._p
    @property
    def b(s):
        if s._b is None: s._b = np.array([s.p.min(0), s.p.max(0)])
        return s._b
    lo = property(lambda s: s.b[0]); hi = property(lambda s: s.b[1]); mid = property(lambda s: (s.b[0]+s.b[1])/2); size = property(lambda s: s.b[1]-s.b[0])

class World:
    def __init__(w, parts): w.parts = parts; w.by = {}; [w.by.setdefault((q.sub, q.name), []).append(q) for q in parts]
    @classmethod
    def load(c, folder):
        o = []
        for sub in ENGINE+['hall']:
            f = f'{folder}/{sub}.npz'
            if not os.path.exists(f): print('no solids of', sub); continue
            d = np.load(f, allow_pickle=True); T, k = d['T'], d['part']
            for i, m in enumerate(json.loads(str(d['meta']))):
                at = np.flatnonzero(k == i)
                if len(at): v, fa, n = d[f'v{i}'], d[f'f{i}'], m if isinstance(m, str) else m['name'] if isinstance(m, dict) else m[0]; o += [Part(sub, n, v, T[j], fa, m.get('material', '') if isinstance(m, dict) else '') for j in at]
        return c(o)
    def f(w, subs, names, keep=None):
        r = re.compile(names); s = subs.split(); o = [q for (a, b), l in w.by.items() if (a in s or subs == '*') and r.search(b) for q in l]
        return [q for q in o if keep(q)] if keep else o

out = []; seen = set()
def say(id, size, text): out.append((size, id, text)); seen.add(id)
def num(id, what, have, want, err=None):
    """one or several numbers against the sheet"""
    err = E[id]['err'] if err is None else err; seen.add(id); d = np.atleast_1d(np.subtract(have, want)).astype(float); i = abs(d).argmax()
    if abs(d[i]) > err+.5:
        t = lambda a: ', '.join('%.0f' % x for x in np.atleast_1d(np.asarray(a, float)).ravel())
        say(id, abs(d[i]), f'{what}: ours {t(have)}, sheet {t(want)} (+-{err:g}), off {abs(d[i]):.0f}'); return False
    return True
def missing(id, what, looked): say(id, BIG, f'{what}: MISSING (looked for {looked})')
def count(id, what, n, want):
    seen.add(id)
    if n != want: say(id, BIG/2+abs(n-want), f'{what}: ours {n}, sheet {want}'); return False
    return True
def ext(l): return np.min([q.lo for q in l], 0), np.max([q.hi for q in l], 0)
def match(id, what, have, want, err=None):
    """places along one axis, each used once"""
    err = E[id]['err'] if err is None else err; seen.add(id); h, w = np.sort(np.asarray(have, float)), np.sort(np.asarray(want, float))
    if not len(h): return missing(id, what, 'none found')
    d = np.array([abs(h-x).min() for x in w]); bad = d > err+.5
    if bad.any(): say(id, d.max(), f'{what}: {bad.sum()} of {len(w)} places of the sheet are empty, the worst at Y {w[d.argmax()]:.0f} is {d.max():.0f} from ours')
    g = np.array([abs(w-x).min() for x in h]); more = (g > err+.5).sum()
    if len(h) != len(w): say(id, BIG/2+abs(len(h)-len(w)), f'{what}: ours {len(h)}, sheet {len(w)}')
    elif more and not bad.any(): say(id, g.max(), f'{what}: {more} of ours stand where the sheet has none')
def box(id, what, l, x=None, y=None, z=None, looked=''):
    if not l: return missing(id, what, looked)
    lo, hi = ext(l)
    for a, k, v in ((0, 'x', x), (1, 'y', y), (2, 'z', z)):
        if v is not None: num(id, f'{what}, {k}', (lo[a], hi[a]), v)
def runs(l, a, gap=60):
    """stretches along one axis that these parts cover without a hole wider than gap"""
    o = []
    for lo, hi in sorted((q.lo[a], q.hi[a]) for q in l):
        if o and lo-o[-1][1] < gap: o[-1][1] = max(o[-1][1], hi)
        else: o.append([lo, hi])
    return o
def wheel(l, a=1):
    """teeth, tip radius and pitch radius of a toothed wheel about its own axis: a tooth reaches one module, tip/(teeth/2+1), beyond the pitch circle"""
    p = np.concatenate([q.p for q in l]); o = [k for k in range(3) if k != a]; c = (p.min(0)+p.max(0))[o]/2; d = p[:, o]-c; r = np.hypot(*d.T); tip = r.max(); t = np.sort(np.arctan2(*d[r > tip-3].T)); g = np.diff(np.append(t, t[0]+2*np.pi)); b = np.sort(g)
    n = int((g > (b[-1]+b[0])/2).sum()) if len(b) > 1 else 0; return n, tip, tip*n/(n+2)
def pitch(id, what, l):
    n, tip, p = wheel(l); v = E[id]['value']['pitch_r']
    if not 12 <= n <= 400 or tip/(n/2+1) < 5: return missing(id, what+', teeth', f'a toothed outline; found {n} teeth, tips at {tip:.0f}')
    num(id, f'{what}, pitch radius ({n} teeth, tips at {tip:.0f})', p, v)
def uniq(a, tol=60):
    o = []
    for x in sorted(a):
        if not o or x-o[-1][-1] > tol: o.append([x])
        else: o[-1].append(x)
    return [np.mean(g) for g in o]

def doors(w):
    leaf = w.f('frame', r'^(?!.*(weld|gasket|frame_)).*door.*(panel|leaf)')
    for id, sg, nm in (('door.exh', 1, 'exhaust'), ('door.fuel', -1, 'fuel')):
        v = E[id]['value']; l = [q for q in leaf if q.mid[0]*sg > 0]; used = []
        for n, y in enumerate(CY):
            m = [q for q in l if abs(q.mid[1]-y) < 300 and q.lo[2] < 1300 < q.hi[2]]
            if not m: missing(id, f'crankcase door, {nm} side, position {n}', 'frame: door..panel or door..leaf'); continue
            used += m; lo, hi = ext(m); num(id, f'crankcase door leaf, {nm} side, Y {y}: y and z', (lo[1]-y, hi[1]-y, lo[2], hi[2]), (*v['y'], *v['z']), E[id]['err']+10)     # 10: the leaf has a thickness and leans
        r = [q for q in l if q not in used and any(abs(q.mid[1]-y) < 300 for y in CY)]
        if r: say('door.rows', BIG/2+len(r), f'{len(r)} doors on the {nm} side in a second row, Z {min(q.lo[2] for q in r):.0f} to {max(q.hi[2] for q in r):.0f}: the sheets have one row')
    seen.add('door.rows'); v = E['door.exh.relief']['value']
    rv = w.f('frame', r'relief|explosion', lambda q: q.size[1] > 250); g = {}
    for q in rv: g.setdefault((np.sign(q.mid[0]), round(q.mid[1]/300)), []).append(q)
    ex = {k: l for k, l in g.items() if k[0] > 0}; count('door.exh.relief', 'relief valves on exhaust-side doors', len(ex), 14)
    if len(g) > len(ex): say('door.exh.relief', BIG/2+len(g)-len(ex), f'{len(g)-len(ex)} relief valves on the fuel side: the sheets have none there')
    for l in ex.values():
        lo, hi = ext(l); num('door.exh.relief', f'relief valve at Y {(lo[1]+hi[1])/2:.0f}: height of the middle and radius', ((lo[2]+hi[2])/2, (hi[1]-lo[1])/2), (v['centre_z'], v['r'][0]))
    for id, sg in (('door.gear.exh', 1), ('door.gear.fuel', -1), ('door.thrust.exh', 1), ('door.thrust.fuel', -1)):
        v = E[id]['value']; m = [q for q in leaf if q.mid[0]*sg > 0 and v['y'][0]-200 < q.mid[1] < v['y'][1]+200 and q.lo[2] < np.mean(v['z']) < q.hi[2] and not any(abs(q.mid[1]-y) < 300 for y in CY)]
        box(id, E[id]['name'], m, y=v['y'], z=v['z'], looked='frame: door..panel')
    v = E['door.exh.dogs']['value']; dogs = [q.mid for q in w.f('frame', r'door_(dog|clamp)(_stud|_bolt)?(_h\d+)?$') if q.mid[0] > 0 and re.search('stud|bolt', q.name)]
    want = [(sg*570, z) for sg in (-1, 1) for z in v['each_side_z']]+[(d, 500) for d in v['bottom_dy']]+[(d, 2088) for d in v['top_dy']]
    if not dogs: missing('door.exh.dogs', 'clamps round the exhaust-side doors', 'frame: door_dog_stud, door_clamp_bolt')
    for y in CY if dogs else ():
        h = np.array([(c[1]-y, c[2]) for c in dogs if abs(c[1]-y) < 760 and c[2] < 2300]).reshape(-1, 2); count('door.exh.dogs', f'clamps of the exhaust-side door at Y {y}', len(h), len(want))
        if len(h): num('door.exh.dogs', f'clamps of the exhaust-side door at Y {y}, farthest from its place on the sheet', max(np.hypot(*(h-x).T).min() for x in want), 0)
    v = E['door.exh.roof']['value']; m = w.f('frame', 'drip|roof|gutter', lambda q: q.mid[0] > 0 and q.lo[2] > 1900); seen.add('door.exh.roof')
    if len(uniq([q.mid[1] for q in m], 300)) < 14: missing('door.exh.roof', '14 drip roofs over the exhaust-side doors', 'frame: drip, roof, gutter')
    m = w.f('block', r'door(?!.*(gasket|glass|bezel|handle|dog|hinge|stud))'); v = E['underside.door']['value']; m = [q for q in m if q.mid[0] < 0 and q.size[1] > 300]
    count('underside.door', 'leaves of the doors to the piston underside, fuel side', len(m), 28); seen.add('jacket.door')
    if m: num('underside.door', 'piston underside doors: top and bottom', (ext(m)[0][2], ext(m)[1][2]), (v['z'][0][0], v['z'][1][1]))
def wall(w):
    m = w.f('frame', r'^(?!.*weld).*wall.*panel', lambda q: abs(q.mid[1]-CY[2]) < 900 or abs(q.mid[1]-CY[10]) < 900); l = E['frame.wall']['value']
    if not m: return missing('frame.wall', 'side wall of the frame', 'frame: wall..panel')
    P = np.concatenate([q.p for q in m]); P[:, 0] = abs(P[:, 0]); z = np.array([a[1] for a in l][::-1]); x = np.array([a[0] for a in l][::-1])
    P = P[(P[:, 2] > 600) & (P[:, 2] < 4600)]; d = P[:, 0]-np.interp(P[:, 2], z[::-1], x[::-1]); num('frame.wall', 'outer face of the frame wall, beyond the sheet by', d.max() if len(d) else 0, 0)
def levels(w):
    pan = w.f('gallery', r'panel|deck|chequer', lambda q: q.size[2] < 90 and q.size[0]*q.size[1] > 4e4); area = {}
    for q in pan: s = q.size; k = (round(q.hi[2]/20)*20, 1 if q.mid[0] > 0 else -1); area[k] = area.get(k, 0)+s[0]*s[1]/1e6
    want = [('plat.upper.z', 7000, 1), ('plat.upper.z', 7000, -1), ('plat.lower.fuel.z', 3840, -1), ('plat.lower.exh.z', 4230, 1), ('plat.rail.z', 8516, -1)]
    for id, z, sg in want:
        k = [a for a in area if abs(a[0]-z) <= 30 and (a[1] == sg)]
        if not k or sum(area[a] for a in k) < 5: missing(id, f'platform at Z {z}, {"exhaust" if sg > 0 else "fuel"} side', 'gallery: panel, deck, chequer')
        else: num(id, f'platform top, {"exhaust" if sg > 0 else "fuel"} side', max((q.hi[2] for q in pan if abs(q.hi[2]-z) < 30 and q.mid[0]*sg > 0)), z, 5)
    for (z, sg), a in area.items():
        if a > 5 and not any(abs(z-q) <= 30 for q in (7000, 3840, 4230, 8516, 2840, 4490, 4590, 0)): say('plat.upper.z', BIG/2+a, f'platform of {a:.0f} m2 at Z {z}, {"exhaust" if sg > 0 else "fuel"} side: the sheets have none at this height')
    at = lambda z, sg=0: [q for q in pan if abs(q.hi[2]-z) < 30 and (not sg or q.mid[0]*sg > 0)]
    head = lambda q: q.hi[0] < -2700 and any(y[0]-100 < q.lo[1] and q.hi[1] < y[1]+100 for y in E['stair.rail']['value']['y'])     # the small landings where the stairs reach the rail unit's roof: not its platform
    for id, a, l in (('plat.upper.x', 0, at(7000)), ('plat.upper.y', 1, [q for q in at(7000) if q.mid[0] < -2900 or q.mid[0] > 3400]), ('plat.lower.fuel.y', 1, at(3840)), ('plat.rail.x', 0, [q for q in at(8516) if not head(q)]), ('plat.rail.y', 1, at(8516)), ('plat.lower.fuel.x', 0, [q for q in at(3840) if q.lo[0] > -4700])):
        if l: lo, hi = ext(l); v = E[id]['value']; v = [-2792, v[1]] if id == 'plat.rail.x' else [-5590, v[1]] if id == 'plat.upper.x' and lo[0] < -4700 else v; num(id, E[id]['name'], (lo[a], hi[a]), v, max(E[id]['err'], 30))     # 30: the edge beam stands outside the grating
        else: missing(id, E[id]['name'], 'panels at that height')
    for id, z in (('plat.upper.free', 7000), ('plat.upper.drive', 7000), ('plat.lower.free', 4590)):     # the corners of the bulges
        l = [q for q in pan if abs(q.hi[2]-z) < 110]; c = np.array(E[id]['value'], float)
        if id == 'plat.upper.drive': l += at(3840)+at(4230)                                              # the sheet does not say which of the levels has it
        P = np.concatenate([q.p[:, :2] for q in l]) if l else np.zeros((0, 2)); k = (P[:, 1] < c[:, 1].max()+200) & (P[:, 1] > c[:, 1].min()-200)
        if not k.any(): missing(id, E[id]['name'], f'panels near Z {z} between Y {c[:, 1].min():.0f} and {c[:, 1].max():.0f}'); continue
        d = [np.hypot(*(P[k]-x).T).min() for x in c]; i = int(np.argmax(d)); num(id, E[id]['name']+f', corner ({c[i, 0]:.0f}, {c[i, 1]:.0f}): our nearest corner is away by', d[i], 0, 30)
    l = [q for q in at(4230, 1) if q.lo[0] < 4600 and q.hi[0] > 3200]; v = E['plat.lower.exh.y']['value']
    if l:
        h = runs(l, 1)
        if count('plat.lower.exh.y', E['plat.lower.exh.y']['name'], len(h), len(v)): num('plat.lower.exh.y', 'lower platform, exhaust side, ends of its pieces between the coolers', np.ravel(h), np.ravel(v), 30)
    else: missing('plat.lower.exh.y', E['plat.lower.exh.y']['name'], 'panels at Z 4230, X 3200 to 4600')
    v = E['plat.pedestal']['value']; l = [q for q in at(v['z'][1], -1) if q.lo[1] > 8000 and q.hi[1] < 14500]; o = [q for q in l if q.mid[0] < v['x'][1]]
    if o: num('plat.pedestal', 'working pedestal at the supply unit, upper piece: x and top', (ext(o)[0][0], ext(o)[1][0], ext(o)[1][2]), (*v['x'], v['z'][1]), 30)
    else: missing('plat.pedestal', E['plat.pedestal']['name'], 'gallery: panels at Z 2840')
    v = E['stair.main.landing']['value']
    for z, k in ((7000, 'upper'), (3840, 'lower')):
        h = runs([q for q in at(z) if q.mid[0] < -4650], 1)
        for y in v[k]:
            if not h: missing('stair.main.landing', f'landing outside the edge of the {k} platform, Y {y[0]} to {y[1]}', 'gallery: panels beyond X -4650')
            else: b = min(h, key=lambda q: abs(q[0]-y[0])+abs(q[1]-y[1])); num('stair.main.landing', f'landing outside the edge of the {k} platform', b, y, 30)
    v = E['rail.height']['value']
    for n, k, nm in ((r'top_rail_\d+', 0, 'top of the hand rail'), (r'knee_rail_\d+', 1, 'middle of the knee rail')):
        l = [q for q in w.f('gallery', n+r'(_h\d+)?$') if q.size[2] < 100]; h = []
        if not l: missing('rail.height', f'railings, {nm}', 'gallery: '+n); continue
        for z in (3840, 4230, 7000, 8516): h += [(q.hi[2] if k == 0 else q.mid[2])-z for q in l if 300+400*(1-k) < q.mid[2]-z < 800+500*(1-k)]
        if h: num('rail.height', f'railings, {nm} above its platform', max(h, key=lambda x: abs(x-v[k])), v[k])
    for id, n, ends in (('strut.lower', r'^strut_\d+', [('foot', 'head_fuel', -1), ('foot', 'head_exh', 1)]), ('strut.upper', r'^strut_\d+', [('foot', 'head', -1)])):
        v = E[id]['value']; l = [q for q in w.f('gallery', n) if (q.mid[2] < 4500) == (id == 'strut.lower') and q.size[2] > 800]
        for a, b, sg in ends:
            m = [q for q in l if q.mid[0]*sg > 0]; A, B = np.array([v[a][0] if v[a][0]*sg > 0 else -v[a][0], v[a][1]], float), np.array(v[b], float)
            if not m: missing(id, E[id]['name']+f', {"exhaust" if sg > 0 else "fuel"} side', 'gallery: strut_..'); continue
            c, u = m[0].T[[0, 2], 3], m[0].T[[0, 2], 2]; u = u/np.linalg.norm(u); num(id, E[id]['name']+f', {"exhaust" if sg > 0 else "fuel"} side: foot and head off the line of ours by', [abs((x-c)[0]*u[1]-(x-c)[1]*u[0]) for x in (A, B)], (0, 0))
    l = at(4230, 1)
    if l: num('plat.lower.exh.x', 'lower platform, exhaust side, outer edge', ext(l)[1][0], 6020, 30)
    else: missing('plat.lower.exh.x', E['plat.lower.exh.x']['name'], 'panels at Z 4230')
    fl = w.f('gallery hall', 'floor|plate|panel|grating', lambda q: abs(q.T[2, 3]) < 200 and q.size[2] < 90 and q.size[0]*q.size[1] > 2e5 and abs(q.hi[2]) < 30)
    if not fl: missing('floor.top', 'engine-room floor beside the engine at shaft height, Z 0', 'gallery, hall: flat plates at Z 0')
    else: num('floor.top', 'engine-room floor', max(q.hi[2] for q in fl), 0)
    tr = w.f('gallery', r'tread(?!.*(bolt|weld))'); vx = E['stair.main.x']['value']
    for id, zz, xx, yy in [('stair.main.y', (3840, 7000), vx, y) for y in E['stair.main.y']['value']]+[('stair.rail', (7000, 8516), (-3547, -2827), y) for y in E['stair.rail']['value']['y']]+[('stair.floor', (0, 3590), (-5563, -4863), None), ('stair.free', (4500, 7000), (-700, 950), (-3125, -2425))]:
        l = [q for q in tr if zz[0]-60 < q.mid[2] < zz[1]+60 and xx[0]-60 < q.mid[0] < xx[1]+60 and (not yy or yy[0]-300 < q.mid[1] < yy[1]+300)]; nm = E[id]['name'] if id != 'stair.main.x' else ''
        if len(l) < 5: missing(id, nm+(f', Y {yy[0]} to {yy[1]}' if yy else ''), 'gallery: tread')
        elif yy: lo, hi = ext(l); num(id, nm+', reach', (max(yy[0]-lo[1], 0), max(hi[1]-yy[1], 0)), (0, 0), 60)
        else: lo, hi = ext(l); num(id, nm+': x of the treads, lowest and highest tread', (max(xx[0]-lo[0], 0), max(hi[0]-xx[1], 0), max(lo[2]-zz[0]-300, 0), max(zz[1]-300-hi[2], 0)), (0, 0, 0, 0), 60)
    seen.add('stair.main.x')
    m = w.f('gallery', r'service_ladder(_h\d+)?$'); v = E['ladder.service']['value']
    if not m: missing('ladder.service', E['ladder.service']['name'], 'gallery: service_ladder')
    else: lo, hi = ext(m); num('ladder.service', 'service ladder, x at the foot and at the head', (hi[0], lo[0]), (v['foot'][0], v['head'][0]), 80)
def supply(w):
    ax = E['supply.gear_axis']['value']; ax = np.array([ax['x'], ax['z']], float); F = 'fuel'
    pumps = w.f(F, r'fuel_pump_(barrel|plunger)(_h\d+)?$'); v = E['pump.lean']['value']; count('pump.count', 'high-pressure fuel pumps', len({tuple(q.mid.round(-1)) for q in w.f(F, r'fuel_pump_barrel(_h\d+)?$')}), 8)
    b = w.f(F, r'fuel_pump_barrel(_h\d+)?$')
    if b:
        match('pump.y', 'fuel pumps, places along the engine', uniq([q.mid[1] for q in b], 40), E['pump.y']['value'])
        t = []
        for q in b: c = q.p-q.p.mean(0); u = np.linalg.svd(c, full_matrices=False)[2]; k = np.argmax(abs(q.T[:3, 2]@u.T)); d = q.T[:3, 2]*np.sign(q.T[2, 2] or 1); t.append((np.degrees(np.arctan2(d[0], d[2])), q))
        for nm, a in v.items():
            l = [s for s in t if (s[0] < 0) == (a < 0)] if len({round(s[0]) for s in t}) > 1 else t; num('pump.lean', f'lean of the {nm} bank of pumps, degrees', max((s[0] for s in l), key=lambda x: abs(x-a)), a)
        for q in b[:8]:
            d = q.T[:3, 2]; m = q.p.mean(0)[[0, 2]]-ax; off = abs(m[0]*d[2]-m[1]*d[0])/max(np.hypot(d[0], d[2]), 1e-9)
            if not num('supply.gear_axis', f'pump at Y {q.mid[1]:.0f}: distance of its axis from the gear axis (-2400, 3750)', off, 0): break
    else: [missing(i, E[i]['name'], 'fuel: fuel_pump_barrel') for i in ('pump.y', 'pump.lean', 'supply.gear_axis')]
    s = w.f(F, r'servo_pump_body(_h\d+)?$'); count('servo.count', 'servo-oil pumps', len(s), 6); v = E['servo.circle']['value']
    if s:
        a = [(q.mid[[0, 2]]-ax) for q in s]; num('servo.circle', 'servo-oil pumps, distance from the gear axis', [np.hypot(*x) for x in a], [v['r']]*len(a))
        c = np.array([q.mid for q in s]); l = w.f(F, r'servo_pump_(body|flange|end)(_h\d+)?$'); face = []
        for q in l: o = q.p[:, [0, 2]]-c[np.hypot(*(c-q.mid)[:, [0, 2]].T).argmin()][[0, 2]]; k = np.hypot(*o.T) > 130; face += [q.p[k, 1].min()] if k.any() else []     # beyond 130 from its axis: the spigot reaches on into the casing and is not the face
        num('servo.y', 'servo-oil pumps, flange face and far end', (min(face), ext(l)[1][1]), E['servo.y']['value'])
    else: missing('servo.circle', 'servo-oil pumps', 'fuel: servo_pump_body'); missing('servo.y', 'servo-oil pumps', 'fuel: servo_pump_body')
    skip = r'(?!.*(bolt|nut|stud|gasket|screw|washer|cable|plug|lid|cover))'; l = w.f(F, 'supply_bracket'+skip); v, u = E['supply.bracket']['value'], E['supply.bracket.ribs']['value']
    if l:                                                       # plate and ribs may be one piece: what hangs below the plate tells where the ribs are
        P = np.concatenate([q.p for q in l]); low = P[P[:, 2] < v['z'][0]-60]; r = uniq(low[:, 1], 100); near = lambda y: abs(P[:, 1]-y) < u['thick']
        rib = np.any([near(y) for y in r], 0) if r else np.zeros(len(P), bool); q = P[~rib]; edge = q if len(q) else P
        num('supply.bracket', 'bracket under the pump casing, the plate: y, z and front', (P[:, 1].min(), P[:, 1].max(), edge[:, 2].min(), P[:, 2].max(), P[:, 0].min()), (*v['y'], *v['z'], v['x_front']))
        if count('supply.bracket.ribs', 'ribs that go on down from the bracket to the frame', len(r), 2): num('supply.bracket.ribs', 'ribs of the bracket: middle of each along the engine, and their lower end', (*r, low[:, 2].min()), (*u['y_mid'], u['z_low']))
    else: missing('supply.bracket', E['supply.bracket']['name'], 'fuel: supply_bracket'); missing('supply.bracket.ribs', E['supply.bracket.ribs']['name'], 'fuel: supply_bracket')
    l = w.f(F, 'collector(?!_tower)'+skip); v = E['supply.collector']['value']
    if l:
        P = np.concatenate([q.p for q in l]); k = P[:, 1] < 10900; num('supply.collector', 'collector above the pumps: ends, and bottom and top of its long body', (P[:, 1].min(), P[:, 1].max(), *((P[k, 2].min(), P[k, 2].max()) if k.any() else (0, 0))), (*v['y'], v['z']-v['r'], v['z']+v['r']))
    else: missing('supply.collector', E['supply.collector']['name'], 'fuel: collector')
    for id, r in (('supply.pump_case', 'pump_cas'), ('supply.gear_case', 'gear_cas')):
        v = E[id]['value']; l = w.f(F, r+r'(?!.*(bolt|nut|stud|gasket|screw|washer|cable|plug|lid|cover))'); box(id, E[id]['name'], l, y=v['y'], z=v['z'], looked='fuel: '+r)
    v = E['rail.box']['value']; box('rail.box', 'rail-unit box', w.f(F, r'rail_(unit_)?box(?!.*(bolt|nut|screw|handle|cable|rail_|hinge))', lambda q: not ('door' in q.name or 'seal' in q.name) or q.size[0] < q.size[1])+(w.f('gallery', 'panel|deck|chequer', lambda q: abs(q.hi[2]-8516) < 30 and q.lo[0] > v['x'][0]-8 and q.hi[0] < v['x'][1]+8 and q.lo[1] > v['y'][0]-60 and q.hi[1] < v['y'][1]+60 and min(q.size[:2]) > 100) if w.f(F, 'rail_(unit_)?box') else []), v['x'], v['y'], v['z'], 'fuel: rail_box or rail_unit_box')
    v = E['supply.box']['value']; l = w.f(F, r'^(pump_casing|gear_casing|servo_gear_casing|fuel_pump_(top|lid|housing|barrel)|servo_pump_(body|end|flange))(_[hv]\d+)*$')      # without the pipes and the collector
    if l: lo, hi = ext(l); num('supply.box', 'supply unit without pipes, x and y', (lo[0], hi[0], lo[1], hi[1]), (*v['x'], *v['y']))
    else: missing('supply.box', E['supply.box']['name'], 'fuel: casings and pumps')
    l = w.f(F, r'^fuel_pump_(top|lid)(_[hv]\d+)*$'); d = {}         # the head as one sees it: a lid over a narrower valve body, or both in one piece
    if l:
        for q in l: k = q.mid[0] > ax[0]; u = np.array([np.sin(np.radians(20)), 0, np.cos(np.radians(20))]) if k else np.array([-.5, 0, 3**.5/2]); d.setdefault((k, round(q.mid[1]/60)), []).append((((q.p-[ax[0], 0, ax[1]])@u).max(), q.size[1]))
        h = [(max(a for a, _ in g), max(b for _, b in g)) for g in d.values()]; T, B = E['pump.top']['value'], E['pump.head']['value']
        count('pump.head', 'heads on the fuel pumps', len(h), 8); num('pump.top', 'fuel pumps, flat top from the gear axis', max((a for a, _ in h), key=lambda x: abs(x-T)), T); num('pump.head', 'fuel pumps, width of the head along the engine', max((b for _, b in h), key=lambda x: abs(x-B)), B)
    else: missing('pump.top', E['pump.top']['name'], 'fuel: fuel_pump_lid, fuel_pump_top'); missing('pump.head', E['pump.head']['name'], 'fuel: fuel_pump_lid, fuel_pump_top')
    l = w.f(F, r'^fuel_low_header'); v = E['supply.fuel_low']['value']
    if len(l) >= 2:
        for x, z in zip(v['x'], v['z']): q = min(l, key=lambda q: abs(q.mid[2]-z)); num('supply.fuel_low', f'low-pressure fuel pipe at Z {z}: x, z, diameter, flange face', (q.mid[0], q.mid[2], np.ptp(q.p[:, 2]), q.lo[1]), (x, z, v['pipe_od'], v['flange_y']))
    else: missing('supply.fuel_low', E['supply.fuel_low']['name'], 'fuel: fuel_low_header')
    l = w.f(F, r'^rail_box(?!.*(bolt|nut|screw|handle|cable|hinge))'); v = E['rail.split']['value']
    if l:
        h = runs(l, 1, 200); g = [(a[1], b[0]) for a, b in zip(h[:-1], h[1:])]; count('rail.split', 'gaps in the rail-unit box over the gear bay', len(g), 1); g and num('rail.split', E['rail.split']['name'], g[0], v)
    else: missing('rail.split', E['rail.split']['name'], 'fuel: rail_box')
    for k, n in (('servo', '^servo_rail$'), ('fuel', '^fuel_rail$')):
        l = w.f(F, n)
        if l: num('rail.axes', f'{k} rail, x and z of its axis', l[0].T[[0, 2], 3], E['rail.axes']['value'][k])
        else: missing('rail.axes', f'{k} rail', n)
def wheels(w):
    for id, r, c in (('supply.wheel', r'supply_(gear_)?wheel(?!.*(hub|bolt|nut|key))|supply_gear$', E['supply.gear_axis']['value']), ('gear.idler', r'(idler|intermediate)_(gear|wheel)(?!.*(hub|bolt|nut|key|axle|pin))', None)):
        l = w.f('shaft fuel', r); v = E[id]['value']
        if not l: missing(id, E[id]['name'], 'shaft, fuel: '+r.split('(')[0]); continue
        lo, hi = ext(l); num(id, E[id]['name'].split(':')[0]+', tip radius', (hi[2]-lo[2])/2, v['tip_r'])
        if c: num('supply.gear_axis', 'wheel of the supply unit, axis x and z', ((lo+hi)/2)[[0, 2]], (c['x'], c['z']))
    m = w.f('shaft', r'^flywheel(_rim|_ring|_teeth)?(_h\d+)?$'); v = E['flywheel']['value']; box('flywheel', 'flywheel', m, y=v['y'], looked='shaft: flywheel')
    if m: pitch('flywheel', 'flywheel', m)
    l = w.f('bedplate shaft', r'turning_pinion(_h\d+)?$')
    if l: pitch('turn.pinion', 'pinion of the turning gear', l)
    l = w.f('shaft', r'^supply_gear_wheel(_h\d+)?$')
    if l: num('supply.bay', E['supply.bay']['name'], (ext(l)[0][1]+ext(l)[1][1])/2, E['supply.bay']['value'])
    else: missing('supply.bay', E['supply.bay']['name'], 'shaft: supply_gear_wheel')
    c, i = w.f('shaft', r'^crank_gear_wheel'), w.f('shaft', r'^intermediate_gear_wheel(_h\d+)?$')
    if c and i:
        rc, ri = wheel(c), wheel(i); a = ((ext(c)[0]+ext(c)[1])/2)[[0, 2]]; b = ((ext(i)[0]+ext(i)[1])/2)[[0, 2]]; num('gear.crank', 'crank wheel, pitch radius short of the smallest that reaches', max(E['gear.crank']['value']-rc[2], 0), 0)
        num('gear.crank', 'crank wheel and intermediate wheel: their pitch radii together against the distance of their axes', rc[2]+ri[2], np.hypot(*(a-b)), 3)
    else: missing('gear.crank', E['gear.crank']['name'], 'shaft: crank_gear_wheel, intermediate_gear_wheel')
    l = w.f('shaft', r'^thrust_shaft'); v = E['coupling.r']['value']
    if l: p = np.concatenate([q.p for q in l]); p = p[p[:, 1] > p[:, 1].max()-500]; num('coupling.r', 'coupling flange of the shaft before the flywheel, radius', np.hypot(p[:, 0], p[:, 2]).max(), v)
    else: missing('coupling.r', E['coupling.r']['name'], 'shaft: thrust_shaft')
    l = w.f('bedplate', r'^turning_gear_case(_h\d+)?$'); v = E['turn.gearbox']['value']
    if l: lo, hi = ext(l); num('turn.gearbox', 'gearbox of the turning gear: axis x, radius, and ends along the shaft', ((lo[0]+hi[0])/2, (hi[0]-lo[0])/2, lo[1], hi[1]), (v['x'], v['r'], *v['y']))
    else: missing('turn.gearbox', E['turn.gearbox']['name'], 'bedplate: turning_gear_case')
    v = E['turn.bearing']['value']; box('turn.bearing', E['turn.bearing']['name'], w.f('bedplate', r'^outer_bearing(_h\d+)?$'), y=v['y'], z=v['z'], looked='bedplate: outer_bearing')
    v = E['turn.plate']['value']; box('turn.plate', E['turn.plate']['name'], w.f('bedplate', r'^turning_gear_bracket(_h\d+)?$'), x=v['x'], y=v['y'], z=(v['bracket_down_to'], v['z'][1]), looked='bedplate: turning_gear_bracket')
    v = E['turn.bracket']['value']; l = w.f('bedplate', r'^turning_gear_bracket(_h\d+)?$')
    if l:
        p = np.concatenate([q.p for q in l]); p = p[p[:, 2] < v['z'][1]-20]; under = v['foot_y'][1]+(p[:, 2]-v['z'][0])/(v['z'][1]-v['z'][0])*(v['tip_y']-v['foot_y'][1])     # the straight underside
        num('turn.bracket', 'bracket of the turning gear: how far it reaches below its sloping underside on the sheet, along the shaft', max((p[:, 1]-np.maximum(under, v['foot_y'][1])).max(), 0) if len(p) else 0, 0)
        q = np.concatenate([x.p for x in l]); q = q[q[:, 2] < q[:, 2].min()+30]; num('turn.bracket', 'foot of the turning-gear bracket: its outer end along the shaft, its lowest point', (q[:, 1].max(), q[:, 2].min()), (v['foot_y'][1], E['turn.plate']['value']['bracket_down_to']))
    else: missing('turn.bracket', E['turn.bracket']['name'], 'bedplate: turning_gear_bracket')
    v = E['free.stub']['value']; l = w.f('shaft', r'^free_end_stub')
    if l: num('free.stub', 'stub on the shaft axis at the free end: radius and outer end', (np.ptp(np.concatenate([q.p for q in l])[:, 0])/2, ext(l)[0][1]), (v['r'][0], v['y'][0]))
    else: missing('free.stub', E['free.stub']['name'], 'shaft: free_end_stub')
    for id, n, i in (('free.manhole', r'^casing_manhole_cover(_h\d+)?$', None), ('free.lower', r'^casing_lower_cover(_h\d+)?$', 0)):
        v = E[id]['value']; l = w.f('shaft', n); R = v['r'] if i is None else v['r'][i]
        if l: lo, hi = ext(l); num(id, E[id]['name']+': middle x, z and radius', ((lo[0]+hi[0])/2, (lo[2]+hi[2])/2, (hi[0]-lo[0])/2), (*v['centre'], R))
        else: missing(id, E[id]['name'], 'shaft: '+n)
    l = w.f('shaft', r'^free_end_casing_(upper|lower)')
    if l:
        p = np.concatenate([q.p for q in l]); p = p[p[:, 1] < -1300]; h = []
        for x in E['free.ribs']['value']['x']: k = p[(abs(abs(p[:, 0]-x)-8) < 1.5)]; h.append(len({round(float(z)/200) for z in k[:, 2]}) >= 4)     # both faces of a rib 16 thick, over some height
        count('free.ribs', 'ribs on the free-end casing at x -1174, -558, 558, 1174', sum(h), 4)
    else: missing('free.ribs', E['free.ribs']['name'], 'shaft: free_end_casing')
    for id, r, a in (('turn.motor', r'turning_motor$', 1), ('turn.pinion', r'turning_pinion$', 1)):
        l = w.f('bedplate shaft', r); v = E[id]['value']
        if not l: missing(id, E[id]['name'], 'bedplate: '+r); continue
        c = (ext(l)[0]+ext(l)[1])/2; num(id, E[id]['name']+', x and z of the axis', (c[0], c[2]), (v['x'], v['z'])); num(id, E[id]['name']+', y', ext(l)[1][1], v['y'][1], 30)
    v = E['free.casing']['value']; l = w.f('shaft bedplate frame', r'casing|housing|hood', lambda q: q.hi[1] < -900 and abs(q.mid[0]) < 100 and q.size[0] > 3000)
    if l: lo, hi = ext(l); num('free.casing', 'free-end casing: radius, front, rear', ((hi[0]-lo[0])/2, lo[1]), (E['free.flange']['value']['r'], v['cone_y'])); seen.add('free.flange')
    else: missing('free.casing', E['free.casing']['name']+', r 1920', 'shaft, bedplate, frame: casing, housing, hood over 3 m wide before Y -900')
def seating(w):
    b = w.f('bedplate', '^hold(ing)?_down_bolt$'); y = E['bolts.y']['value']; count('bolts.count', 'holding-down bolts', len(b), 130)
    if b:
        for sg in (1, -1): match('bolts.y', f'holding-down bolts, {"exhaust" if sg > 0 else "fuel"} side', [q.mid[1] for q in b if q.mid[0]*sg > 0], y)
        num('bolts.x', 'holding-down bolts, distance from the middle', max((abs(q.mid[0]) for q in b), key=lambda x: abs(x-2150)), 2150)
        num('bolts.size', 'holding-down bolt, length', min(np.ptp(b[0].p[:, 2])-l for l in E['bolts.size']['value']['length']), 0, 25)
    for id, r in (('sleeves.y', '^thrust_sleeve$'), ('stopper.y', '^side_stopper')):
        l = w.f('bedplate', r)
        for sg in (1, -1): match(id, f'{E[id]["name"].split(":")[0]}, {"exhaust" if sg > 0 else "fuel"} side', uniq([q.mid[1] for q in l if q.mid[0]*sg > 0]), E[id]['value'], 30 if 'stop' in id else None)
    l = w.f('bedplate', 'resin_chock')
    if l: h = ext(l); t = h[1][2]-h[0][2]; num('chock.thick', 'resin chocks, thickness out of the allowed 25 to 85 by', max(25-t, t-85, 0), 0); L = sum(np.ptp(q.p[:, 1]) for q in l if q.mid[0] > 0); num('chock.length', 'resin chocks, length on the exhaust side', L, 23795, 60)
    else: missing('chock.length', 'resin chocks', 'bedplate: resin_chock'); missing('chock.width', 'resin chocks', 'bedplate: resin_chock')
    if l: num('chock.width', E['chock.width']['name'], max((np.ptp(q.p[:, 0]) for q in l), key=lambda x: abs(x-640)), 640)
    tt = w.f('bedplate', '^tank_top_plate'); sl = w.f('bedplate', '^thrust_sleeve$')
    if tt and b:
        P = np.concatenate([q.p for q in tt]); at = np.array([q.mid[:2] for q in sl]).reshape(-1, 2); v = E['bolts.holes']['value']; h = {'plain': [], 'sleeve': []}
        for q in b: k = 'sleeve' if len(at) and np.hypot(*(at-q.mid[:2]).T).min() < 30 else 'plain'; h[k].append(2*np.hypot(*(P[:, :2]-q.mid[:2]).T).min())
        for k, d in h.items(): d and num('bolts.holes', f'holes in the tank top, {k} bolts', max(d, key=lambda x: abs(x-v[k])), v[k])
    else: missing('bolts.holes', E['bolts.holes']['name'], 'bedplate: tank_top_plate')
    for k, n in (('plain', r'^hold_down_socket(_h\d+)?$'), ('sleeve', r'^hold_down_socket_sleeve')):
        l = w.f('bedplate', n)
        if l: num('bolts.sockets', f'sockets under the tank top, {k} bolts, diameter', np.ptp(l[0].p[:, 0]), E['bolts.sockets']['value'][k])
        else: missing('bolts.sockets', f'conical sockets, {k} bolts', 'bedplate: '+n)
    l = w.f('bedplate', '^stopper_key'); v = E['stopper.x']['value']
    if l: x = min(abs(q.p[:, 0]).min() for q in l); num('stopper.x', 'side stoppers, contact face outside 2230..2240 by', max(v[0]-x, x-v[1], 0), 0)
    else: missing('stopper.x', E['stopper.x']['name'], 'bedplate: stopper_key')
    l = w.f('bedplate', r'^(foot_flange|girder_end_plate|bearing_girder)'); v = E['bed.size']['value']
    if l: lo, hi = ext(l); num('bed.size', 'bedplate, ends and width', (lo[1], hi[1], hi[0]-lo[0]), (*v['y'], v['width']))
    else: missing('bed.size', E['bed.size']['name'], 'bedplate: foot_flange, girder_end_plate')
    match('bearing.y', 'girders of the main bearings', uniq([q.mid[1] for q in w.f('bedplate', '^bearing_girder')], 200), E['bearing.y']['value'])
def pipes(w):
    """a flange or pipe end is there when some solid ends flat at the place, facing out, as wide as the flange. The width is taken over the last 6: a raised sealing face stands 2 to 5 before the flange it belongs to"""
    P = [q for q in w.parts if q.sub in ('pipes', 'fuel', 'cover', 'air', 'exhaust', 'turbo', 'bedplate', 'block', 'frame')]; h = {}
    for q in P: h.setdefault(id(q.loc), (q.loc.min(0), q.loc.max(0)))
    B = np.array([h[id(q.loc)] for q in P]); T = np.array([q.T for q in P]); c = np.einsum('nij,nj->ni', T[:, :3, :3], B.mean(1))+T[:, :3, 3]; r = np.einsum('nij,nj->ni', abs(T[:, :3, :3]), np.ptp(B, 1)/2)
    for id_, e in E.items():
        if not id_.startswith('pipe.') or 'only if ordered' in e.get('note', ''): continue
        v = e['value']; a, n = np.array(v['at'], float), np.array(v['facing'], float); n /= np.linalg.norm(n); od = v['flange'][0] if isinstance(v['flange'], list) else 25; best = None; seen.add(id_)
        alt = [a] if 'driving end' not in e.get('note', '') else [a, a*[1, 0, 1]+[0, 22750-a[1], 0]]
        if len(alt) > 1: n = n*[1, 1, 1]
        for m, at in enumerate(alt):
            nn = n if m == 0 or abs(n[1]) < .5 else -n; tol = e['err']+10
            for j in np.flatnonzero((abs(c-at) < r+tol).all(1)):
                p = P[j].p-at; s = p@nn; o = abs(s-s.max()) < 1; k = p[o]-np.outer(p[o]@nn, nn); m2 = (k.min(0)+k.max(0))/2; o = s > s.max()-6; k = p[o]-np.outer(p[o]@nn, nn); w2 = np.ptp(k, 0).max()
                miss = max(abs(s.max()), np.linalg.norm(m2)); ok = miss <= tol and abs(w2-od) < max(12, .12*od)
                if ok and (best is None or miss < best): best = miss
        if best is None: missing(id_, f'{e["name"]}, DN{v["dn"]} at {", ".join("%.0f" % x for x in a)}', f'any flat end of {od} there')
def turbo(w):
    l = w.f('air', r'cooler_floor|cooler_bottom'); 
    if l: match('tc.y', 'coolers, middle', uniq([q.mid[1] for q in l], 400), E['tc.y']['value'], 40)
    l = w.f('exhaust', 'receiver_shell_course')
    if l: lo, hi = ext(l); num('rec.axis', 'exhaust receiver axis, x and z', ((lo+hi)/2)[[0, 2]], E['rec.axis']['value'])
    l = w.f('turbo', r'^(rotor_shaft|shaft|turbine_shaft)$')
    if l: num('tc.axis', 'turbocharger axis, x and z', l[0].mid[[0, 2]], E['tc.axis']['value']); count('tc.count', 'turbochargers', len(l), 4)
    Y = np.array(E['tc.y']['value'], float); near = lambda y: y-Y[abs(Y-y).argmin()]
    l = w.f('turbo', r'^silencer(?!.*(rod|bolt|nut|screw))')
    if l: d = max(-(q.lo[1]-Y[abs(Y-q.lo[1]-2323).argmin()]) for q in l); num('tc.silencer', 'end of the silencer from the middle of the gas outlet', d, E['tc.silencer']['value'])
    else: missing('tc.silencer', E['tc.silencer']['name'], 'turbo: silencer')
    l = w.f('exhaust', r'^gas_bellows_ply_1$')
    if l: d = [q.mid[1]-Y[abs(q.mid[1]-Y-1194.5).argmin()] for q in l]; num('tc.gas_in', E['tc.gas_in']['name'], max(d, key=lambda x: abs(x-1194.5)), 1194.5)
    else: missing('tc.gas_in', E['tc.gas_in']['name'], 'exhaust: gas_bellows_ply_1')
    l = w.f('exhaust', r'^(receiver_shell|dished_end|end_(pie|wedge)_sheet|manhole_cover|end_hub)(?!.*(weld|wool))')
    if l: lo, hi = ext(l); num('rec.ends', 'exhaust receiver, ends along the engine', (lo[1], hi[1]), E['rec.ends']['value'])
    else: missing('rec.ends', E['rec.ends']['name'], 'exhaust: receiver_shell, dished_end')
    l = w.f('gallery', r'^insert_runway'); o = [q for q in l if q.size[0] > q.size[1]]
    if o: match('cooler.runway', E['cooler.runway']['name'], uniq([q.mid[1] for q in o]), E['cooler.runway']['value'])
    else: missing('cooler.runway', E['cooler.runway']['name'], f'gallery: insert_runway lying athwart; {len(l)} lie along the engine')
    l = w.f('air', r'^cooler_end_wall'); v = E['cooler.casing']['value']
    if l:
        g = [q for q in l if abs(q.mid[1]-Y[0]) < 1600]; P = np.concatenate([q.p for q in g]); u = P[(P[:, 2] > 3480) & (P[:, 2] < 3900)]
        num('cooler.casing', 'end plates of a cooler casing: outer faces from the middle, and lowest point', (Y[0]-P[:, 1].min(), P[:, 1].max()-Y[0], P[:, 2].min()), (v['half_y'], v['half_y'], v['z'][0]))
        if len(u): num('cooler.casing', 'end plates of a cooler casing at Z 3490 to 3880: inner and outer edge, x', (u[:, 0].min(), u[:, 0].max()), v['x'])
    else: missing('cooler.casing', E['cooler.casing']['name'], 'air: cooler_end_wall')
def rod(w):
    """the connecting rod in its own frame: crankpin at 0, crosshead end up"""
    l = w.f('running', r'^connecting_rod(_h\d+)?$')
    if not l: missing('rod.bores', 'connecting rod', 'running: connecting_rod'); missing('rod.outline', 'connecting rod', 'running: connecting_rod'); return
    q = l[0]; p = q.loc; v = E['rod.outline']['value']; top = p[:, 2].max(); s = w.f('running', r'^bottom_end_shell_lower(_h\d+)?$', lambda x: abs(x.mid[1]-q.mid[1]) < 300)
    big = 2*abs(p[p[:, 2] < 300, 0]).max(); small = 2*abs(p[p[:, 2] > top-400, 0]).max(); t = p[q.faces] if q.faces is not None else np.zeros((0, 3, 3)); a, b = t, np.roll(t, -1, 1); z = .55*top; f = (z-a[..., 2])/np.where(abs(b[..., 2]-a[..., 2]) < 1e-6, np.nan, b[..., 2]-a[..., 2]); k = (f > 0) & (f < 1); x = (a+(b-a)*f[..., None])[k][:, 0]
    num('rod.outline', 'connecting rod, width athwart of the crankpin end, the crosshead end and the shank at half height', (big, small, np.ptp(x) if len(x) else 0), (v['big_end_z'][1]-v['big_end_z'][0], v['small_end_z'][1]-v['small_end_z'][0], v['shank_z'][1]-v['shank_z'][0]))
    v = E['rod.bores']['value']; r = np.hypot(p[:, 0], p[:, 2]-2900); num('rod.bores', 'connecting rod, bore of the crosshead end', r[p[:, 2] > 2000].min(), v['small_r'])
def run(w):
    out.clear(); seen.clear()
    for g in (doors, wall, levels, supply, wheels, seating, pipes, turbo, rod): g(w)
    return sorted(out, key=lambda q: -q[0])

def picture(w, res, file):
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    from PIL import Image, ImageDraw
    bad = {i for _, i, _ in res}; S = 20; V = [('side, from the exhaust side (Y, Z)', 1, 2, (-5500, 27500), (-2800, 12800), lambda q: True), ('from the driving end (X, Z)', 0, 2, (-6500, 7000), (-2800, 12800), lambda q: True), ('from above (Y, X)', 1, 0, (-5500, 27500), (-6500, 7000), lambda q: True)]
    f, ax = plt.subplots(3, 1, figsize=(17, 25), gridspec_kw=dict(height_ratios=[15.6, 15.6, 13.5]))
    big = [q for q in w.parts if q.sub != 'hall' and q.faces is not None and np.ptp(q.loc, 0).max() > 600]
    for a, (t, i, j, X, Y, _) in zip(ax, V):
        im = Image.new('L', ((X[1]-X[0])//S, (Y[1]-Y[0])//S), 0); dr = ImageDraw.Draw(im)
        W, H = im.size; dots = np.zeros((H, W), bool)
        for q in big:                                           # large faces are filled, small ones leave their corners and middle
            p = np.column_stack([(q.p[:, i]-X[0])/S, (Y[1]-q.p[:, j])/S]); tri = p[q.faces]; u, v = tri[:, 1]-tri[:, 0], tri[:, 2]-tri[:, 0]; k = u[:, 0]*v[:, 1]-u[:, 1]*v[:, 0] > 8
            d = np.concatenate([p, tri.mean(1)]).astype(int); d = d[(d >= 0).all(1) & (d[:, 0] < W) & (d[:, 1] < H)]; dots[d[:, 1], d[:, 0]] = True
            for z in tri[k].reshape(-1, 6).tolist(): dr.polygon(z, fill=255)
        m = (np.asarray(im) > 0) | dots; e = m & ~(np.roll(m, 1, 0) & np.roll(m, -1, 0) & np.roll(m, 1, 1) & np.roll(m, -1, 1)); a.imshow(np.where(m, .9, 1)-.6*e, cmap='gray', vmin=0, vmax=1, extent=(*X, *Y), aspect='equal'); a.set_title('ours: grey; numbers of the sheets: green met, red open, blue not checked by the program.  '+t, fontsize=10)
        col = lambda id: '#c22' if id in bad else '#181' if id in seen else '#15c'
        def pt(id, p): a.plot(p[i], p[j], '+', color=col(id), ms=6, mew=1) if X[0] < p[i] < X[1] and Y[0] < p[j] < Y[1] else None
        def bx_(id, x, y, z): b = (x, y, z); a.add_patch(plt.Rectangle((b[i][0], b[j][0]), b[i][1]-b[i][0], b[j][1]-b[j][0], fill=False, ec=col(id), lw=1)) if b[i] and b[j] else None
        for id, e in E.items():
            v = e['value']
            if id.startswith('pipe.') and isinstance(v, dict) and 'facing' in v: pt(id, v['at'])
            elif id in ('door.exh', 'door.fuel') and (id == 'door.exh' or i == 0): [bx_(id, ((1650, 2050) if id == 'door.exh' else (-2050, -1650)), (y+v['y'][0], y+v['y'][1]), v['z']) for y in CY]
            elif id in ('supply.pump_case', 'supply.gear_case', 'rail.box', 'supply.box', 'plat.pedestal'): bx_(id, v.get('x'), v.get('y'), v.get('z'))
            elif id == 'pump.y': [pt(id, (-2400+1518*np.sin(np.radians(l)), y, 3750+1518*np.cos(np.radians(l)))) for y in v for l in (-30, 20)]
            elif id == 'servo.circle': [pt(id, (-2400+620*np.cos(np.radians(d)), 12860, 3750+620*np.sin(np.radians(d)))) for d in v['deg']]
            elif id in ('bolts.y', 'stopper.y'): [pt(id, (x, y, -1845)) for y in v for x in (-2150, 2150)]
            elif id in ('turn.motor', 'turn.pinion'): bx_(id, (v['x']-v['r'], v['x']+v['r']), v['y'], (v['z']-v['r'], v['z']+v['r']))
            elif id == 'flywheel': bx_(id, (-1979, 1979), v['y'], (-1979, 1979))
            elif id == 'free.casing': bx_(id, (-1920, 1920), (-2043, -1018), (-1920, 1920))
            elif id == 'tc.y': [pt(id, (4020, y, 8184)) for y in v]
        for id, x, y, z in (('plat.upper.z', (-4640, 6020), (-2300, 25050), (6650, 7000)), ('plat.lower.fuel.z', (-4640, 935), (-2300, 25700), (3490, 3840)), ('plat.lower.exh.z', (1000, 6020), (-2300, 24850), (3880, 4230)), ('plat.rail.z', (-1200, 1020), (-1400, 24150), (8391, 8516)), ('floor.top', (3000, 6500), (-4000, 27000), (-75, 0))): bx_(id, x, y, z)
        a.tick_params(labelsize=7)
    f.tight_layout(); f.savefig(file, dpi=80); print('picture', file)

def stand_in():
    """the smallest set of parts that fits the sheets where they are checked"""
    o = []; I = np.eye(4); C = np.array(list(itertools.product((0, 1), repeat=3)), float)
    def bx(sub, name, x, y, z): lo, hi = np.array([x, y, z], float).T; T = I.copy(); T[:3, 3] = (lo+hi)/2; o.append(Part(sub, name, C*(hi-lo)-(hi-lo)/2, T))
    def rod(sub, name, r, a, b): a, b = np.array(a, float), np.array(b, float); z = (b-a)/np.linalg.norm(b-a); x = np.cross(z, [0, 0, 1] if abs(z[2]) < .9 else [1, 0, 0]); x /= np.linalg.norm(x); T = I.copy(); T[:3, :3] = np.column_stack([x, np.cross(z, x), z]); T[:3, 3] = a; t = np.radians(np.arange(0, 360, 7.5)); L = np.linalg.norm(b-a); o.append(Part(sub, name, np.concatenate([np.column_stack([r*np.cos(t), r*np.sin(t), 0*t+h]) for h in (0, L)]), T))
    for sg, id in ((1, 'door.exh'), (-1, 'door.fuel')):
        for y in CY: v = E[id]['value']; bx('frame', 'door_panel', sorted((sg*1800, sg*1820)), (y-540, y+540), v['z'])
    for y in CY: rod('frame', 'relief_valve_hood', 580, (1830, y, 1313), (1900, y, 1313))
    b = E['bolts.y']['value']
    for x in (-2150, 2150):
        for y in b: rod('bedplate', 'hold_down_bolt', 32, (x, y, -2050), (x, y, -1354))
        for y in E['sleeves.y']['value']: rod('bedplate', 'thrust_sleeve', 70, (x, y, -2000), (x, y, -1750))
        for y in E['stopper.y']['value']: bx('bedplate', 'side_stopper', (x*1.05, x*1.05+300) if x > 0 else (x*1.05-300, x*1.05), (y-275, y+275), (-1845, -1700))
    for a in (-30, 20):
        d = np.array([np.sin(np.radians(a)), 0, np.cos(np.radians(a))])
        for y in E['pump.y']['value']: c = np.array([-2400, y, 3750]); rod('fuel', 'fuel_pump_barrel', 100, c+d*1000, c+d*1400); rod('fuel', 'fuel_pump_top', 94, c+d*1300, c+d*1500); rod('fuel', 'fuel_pump_lid', 135, c+d*1380, c+d*1518)
    for a in range(0, 360, 60): c = np.array([-2400+620*np.cos(np.radians(a)), 0, 3750+620*np.sin(np.radians(a))]); rod('fuel', 'servo_pump_body', 159, c+[0, 12195, 0], c+[0, 12860, 0])
    v = E['rail.box']['value']; bx('fuel', 'rail_box', v['x'], v['y'], v['z']); v = E['turn.pinion']['value']; rod('bedplate', 'turning_pinion', v['r'], (v['x'], v['y'][0], v['z']), (v['x'], v['y'][1], v['z']))
    def gear(sub, name, n, m, x, z, y): t = np.arange(n)[:, None]+np.array([-.28, -.13, .13, .28]); r = m*n/2+np.array([-1.25, 1, 1, -1.25])*m; t = t*2*np.pi/n; c = np.column_stack([(r*np.cos(t)).ravel(), (r*np.sin(t)).ravel()]); T = I.copy(); T[:3, 3] = (x, y[0], z); o.append(Part(sub, name, np.concatenate([np.column_stack([c[:, 0], 0*c[:, 0]+h, c[:, 1]]) for h in (0, y[1]-y[0])]), T))
    gear('shaft', 'flywheel', 200, 20, 0, 0, (25155, 25365)); o = [q for q in o if q.name != 'turning_pinion']; gear('bedplate', 'turning_pinion', 59, 10, -2267, -355, E['turn.pinion']['value']['y'])
    v, u = E['supply.bracket']['value'], E['supply.bracket.ribs']['value']; bx('fuel', 'supply_bracket', (v['x_front'], -1700), v['y'], v['z']); [bx('fuel', 'supply_bracket_rib', (-2100, -1800), (y-17, y+17), (u['z_low'], 2300)) for y in u['y_mid']]
    v = E['supply.collector']['value']; rod('fuel', 'fuel_collector', v['r'], (v['x'], v['y'][0], v['z']), (v['x'], v['y'][1], v['z']))
    for y in E['cooler.runway']['value']: bx('gallery', 'insert_runway', (3400, 5889), (y-62, y+62), (6270, 6520))
    for id, e in E.items():
        if id.startswith('pipe.') and 'only if' not in e['note']: v = e['value']; n = np.array(v['facing'], float); n /= np.linalg.norm(n); a = np.array(v['at'], float); rod('pipes', 'flange_'+id, (v['flange'][0] if isinstance(v['flange'], list) else 25)/2, a-n*30, a)
    for z, x in ((7000, (-4640, 6020)), (3840, (-4640, -1500)), (4230, (1000, 6020)), (8516, (-2792, 1020))):
        X = np.linspace(*x, 7); Y = {7000: (-2300, 25050), 3840: (-2300, 25700), 4230: (-2300, 24850), 8516: (-1400, 24150)}[z]
        for p, q in zip(X[:-1], X[1:]): bx('gallery', 'grating_panel', (p, q), Y, (z-30, z))
    return o
FAULTS = [('door.exh.dogs', doors, 'frame', 'door_dog_stud', 'move'), ('plat.upper.free', levels, 'gallery', 'panel', 'move'), ('plat.upper.drive', levels, 'gallery', 'panel', 'move'), ('plat.lower.free', levels, 'gallery', 'panel', 'move'), ('plat.lower.fuel.x', levels, 'gallery', 'panel', 'size'), ('plat.lower.fuel.y', levels, 'gallery', 'panel', 'size'), ('plat.lower.exh.y', levels, 'gallery', 'panel', 'move'),
          ('plat.pedestal', levels, 'gallery', 'panel', 'move'), ('stair.main.landing', levels, 'gallery', 'panel', 'move'), ('rail.height', levels, 'gallery', 'top_rail|knee_rail', 'move'), ('stair.floor', levels, 'gallery', 'tread', 'move'), ('strut.lower', levels, 'gallery', '^strut_', 'move'), ('strut.upper', levels, 'gallery', '^strut_', 'move'), ('supply.box', supply, 'fuel', 'casing|pump', 'move'), ('pump.top', supply, 'fuel', 'fuel_pump_(lid|top)', 'move'), ('pump.head', supply, 'fuel', 'fuel_pump_(lid|top)', 'size'),
          ('supply.fuel_low', supply, 'fuel', 'fuel_low_header', 'move'), ('rail.split', supply, 'fuel', 'rail_box', 'move'), ('supply.bay', wheels, 'shaft', 'supply_gear_wheel', 'move'), ('gear.crank', wheels, 'shaft', 'crank_gear_wheel', 'move'), ('coupling.r', wheels, 'shaft', 'thrust_shaft', 'size'), ('turn.gearbox', wheels, 'bedplate', 'turning_gear_case', 'move'), ('turn.bearing', wheels, 'bedplate', 'outer_bearing', 'move'), ('turn.plate', wheels, 'bedplate', 'turning_gear_bracket', 'move'), ('turn.bracket', wheels, 'bedplate', 'turning_gear_bracket', 'move'),
          ('free.stub', wheels, 'shaft', 'free_end_stub', 'move'), ('free.manhole', wheels, 'shaft', 'casing_manhole_cover', 'move'), ('free.lower', wheels, 'shaft', 'casing_lower_cover', 'move'), ('free.ribs', wheels, 'shaft', 'free_end_casing', 'move'), ('chock.width', seating, 'bedplate', 'resin_chock', 'size'), ('bolts.holes', seating, 'bedplate', 'tank_top_plate', 'move'), ('bolts.sockets', seating, 'bedplate', 'hold_down_socket', 'size'), ('stopper.x', seating, 'bedplate', 'stopper_key', 'move'),
          ('bed.size', seating, 'bedplate', 'foot_flange|girder', 'move'), ('bearing.y', seating, 'bedplate', 'bearing_girder', 'move'), ('tc.silencer', turbo, 'turbo', 'silencer', 'move'), ('tc.gas_in', turbo, 'exhaust', 'gas_bellows', 'move'), ('rec.ends', turbo, 'exhaust', 'receiver_shell|dished_end|end_|manhole', 'move'), ('cooler.casing', turbo, 'air', 'cooler_end_wall', 'move'), ('rod.outline', rod, 'running', 'connecting_rod', 'size'), ('rod.bores', rod, 'running', 'connecting_rod', 'size')]
def test():
    base = stand_in(); r0 = {i for _, i, _ in run(World(base))}; checked = 0; wrong = []
    kinds = {'door_panel': 'door.', 'relief_valve_hood': 'door.exh.relief', 'hold_down_bolt': 'bolts', 'thrust_sleeve': 'sleeves', 'side_stopper': 'stopper', 'fuel_pump_barrel': 'pump', 'servo_pump_body': 'servo', 'supply_bracket': 'supply.bracket', 'supply_bracket_rib': 'supply.bracket.ribs', 'fuel_collector': 'supply.collector', 'rail_box': 'rail.box', 'turning_pinion': 'turn.pinion', 'flywheel': 'flywheel', 'grating_panel': 'plat', 'insert_runway': 'cooler.runway', **{'flange_'+i: i for i in E if i.startswith('pipe.')}}
    for name, id in kinds.items():
        k = [n for n, q in enumerate(base) if q.name == name]
        if not k: continue
        hit = lambda parts: {i for _, i, _ in run(World(parts)) if i.startswith(id)}; clean = {i for i in r0 if i.startswith(id)}
        if clean-{'door.gear.exh', 'door.gear.fuel', 'door.thrust.exh', 'door.thrust.fuel', 'door.exh.roof', *(f[0] for f in FAULTS)}: wrong.append(f'{name}: a fitting part is refused: {clean}'); continue
        q = base[k[-1]]; T = q.T.copy(); T[:3, 3] += (0, 90, 90); moved = base[:k[-1]]+[Part(q.sub, q.name, q.loc, T)]+base[k[-1]+1:]; before = len([1 for _, i, _ in run(World(base)) if i.startswith(id)])
        for what, l in (('moved by 90', moved), ('taken away', base[:k[-1]]+base[k[-1]+1:])):
            n = len([1 for _, i, _ in run(World(l)) if i.startswith(id)]); checked += 1; n <= before and wrong.append(f'{name} {what}: not noticed')
    # the readings that were once wrong, each with the fault it must see and the right part it must let pass
    def swap(name, fn): return [z for q in base for z in (fn(q) if q.name == name else [q])]
    scale = lambda q, f: Part(q.sub, q.name, q.loc*f, q.T); name = lambda q, n: Part(q.sub, n, q.loc, q.T); turn = iter(range(99))
    def low(q, d): l = q.loc.copy(); l[l[:, 2] < 0, 2] -= d; return Part(q.sub, q.name, l, q.T)
    def smooth(q): t = np.radians(np.arange(0, 360, 3)); return Part(q.sub, q.name, np.concatenate([np.column_stack([1979*np.cos(t), 0*t+h, 1979*np.sin(t)]) for h in (0, 210)]), q.T)
    def leaf(q, x): return Part('fuel', 'rail_box_door', np.array(list(itertools.product((-x/2, x/2), (-60, 60) if x > 100 else (-300, 300), (-400, 400))), float), np.array([[1, 0, 0, -2792-x/2+(0 if x > 100 else x)], [0, 1, 0, 4000], [0, 0, 1, 7500], [0, 0, 0, 1.]]))
    def face(q, f, back): l = q.loc.copy(); top = l[:, 2] > l[:, 2].max()-1; e = l[top]*[f, f, 1]; b = l[top]-[0, 0, back]; return Part(q.sub, q.name, np.concatenate([l[~top], b, e]), q.T)
    pf = 'flange_pipe.31'; right = [('three of the six servo pumps under a second name', 'servo', swap('servo_pump_body', lambda q: [name(q, q.name+('_h2' if next(turn) % 2 else ''))])), ('a door of the rail box shown open', 'rail.box', base+[leaf(None, 820)]), ('the tower that carries the collector', 'supply.collector', base+[Part('fuel', 'collector_tower', np.array(list(itertools.product((-280, 280), (-95, 95), (-390, 390))), float), np.array([[1, 0, 0, -2430], [0, 1, 0, 11070], [0, 0, 1, 4900], [0, 0, 0, 1.]]))]), ('lid and valve body of the pumps in one piece', 'pump', [q for q in base if q.name != 'fuel_pump_top']), ('a flange with a raised face', 'pipe.31', swap(pf, lambda q: [face(q, .78, 3)]))]
    lift = lambda q, d: Part(q.sub, q.name, q.loc+[0, 0, d], q.T); lids = [q for q in base if q.name == 'fuel_pump_lid']
    bad = [('one pump without its lid', 'pump', [q for q in base if q is not lids[0]]), ('one lid 40 too low', 'pump.top', [lift(q, -40) if q is lids[3] else q for q in base]), ('one lid as narrow as the valve body', 'pump.head', [scale(q, np.array([.7, .7, 1])) if q is lids[5] else q for q in base]), ('collector 60 too long, tower beside it', 'supply.collector', [scale(q, np.array([1, 1, 1.037])) if q.name == 'fuel_collector' else q for q in right[3][2]]),
           ('one servo pump of a second name taken away', 'servo.count', [q for q in right[0][2] if not (q.name.endswith('_h2') and q.mid[0] < -2900)]), ('plate of the bracket 200 too deep', 'supply.bracket', swap('supply_bracket', lambda q: [low(q, 200)])), ('ribs of the bracket cut short', 'supply.bracket.ribs', swap('supply_bracket_rib', lambda q: [Part(q.sub, q.name, q.loc*[1, 1, .6], q.T)])),
           ('teeth on a pitch circle of 1980', 'flywheel', swap('flywheel', lambda q: [scale(q, np.array([.99, 1, .99]))])), ('flywheel without teeth', 'flywheel', swap('flywheel', lambda q: [smooth(q)])), ('pinion of 315 at the pitch circle', 'turn.pinion', swap('turning_pinion', lambda q: [scale(q, np.array([315/295, 1, 315/295]))])),
           ('rail box 60 too wide', 'rail.box', base+[leaf(None, -60)]), ('a pipe as thin as the raised face, without its flange', 'pipe.31', swap(pf, lambda q: [scale(q, np.array([.78, .78, 1]))]))]
    lines = lambda parts, id: [t for _, i, t in run(World(parts)) if i == id or i.startswith(id+'.')]
    for what, id, parts in right: checked += 1; l = [t for t in lines(parts, id) if t not in lines(base, id)]; l and wrong.append(f'{what}: refused though right: {l[0]}')
    for what, id, parts in bad: checked += 1; len(lines(parts, id)) > len(lines(base, id)) or wrong.append(f'{what}: not noticed')
    if os.path.exists(HERE+'/out/frame.npz'):                   # checks without a stand-in: a fault put into the solids that stand must add or change a line
        real = World.load(HERE+'/out'); say_ = lambda g, w, id: (out.clear(), seen.clear(), g(w), sorted(t for _, i, t in out if i == id))[-1]
        for id, g, sub, n, how in FAULTS:
            hit = {q for q in real.f(sub, n)}
            if not hit: print('   no solid to put a fault into:', id, n); continue
            def broken(q): T = q.T.copy(); c = (q.loc.min(0)+q.loc.max(0))/2; T[:3, 3] += (0 if how != 'move' else 70); return Part(q.sub, q.name, q.loc if how == 'move' else (q.loc-c)*1.2+c, T, q.faces)
            was = say_(g, real, id)
            for what in (how, 'gone'):
                w2 = World([]); w2.by = dict(real.by); checked += 1
                for k, l in real.by.items():
                    if l[0] in hit: w2.by[k] = [broken(q) for q in l] if what == how else []
                say_(g, w2, id) != was or wrong.append(f'{id}, {n} {what}: not noticed')
    print(f'{checked} faults and doubtful cases put in, {len(wrong)} wrong'); [print('  ', x) for x in wrong]; return bool(wrong)

if __name__ == '__main__':
    A = sys.argv[1:]
    if '--test' in A: sys.exit(test())
    w = World.load(A[A.index('--out')+1] if '--out' in A else HERE+'/out'); res = run(w)
    for s, i, t in res: print(f'{"missing" if s >= BIG else "number " if s >= BIG/3 else "%5.0f  " % s}  {i:18s} {t}')
    rest = [i for i in E if i not in seen]
    print(f'\n{len(res)} lines open: {sum(s >= BIG for s, *_ in res)} missing, {sum(BIG/3 <= s < BIG for s, *_ in res)} wrong in number, {sum(s < BIG/3 for s, *_ in res)} out of place. {len(seen)} of {len(E)} entries of maker.json are checked, {len(seen-{i for _, i, _ in res})} of them met.')
    print('not checked by this program, look by eye:', ', '.join(rest))
    sys.stdout.flush()
    if '--picture' in A: picture(w, res, A[A.index('--picture')+1])
    sys.exit(bool(res))
