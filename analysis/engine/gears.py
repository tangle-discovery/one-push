"""Do the teeth of the gear wheels mesh? Overlap and backlash, measured on the solids in dense/out as motion.py turns them.
   python analysis/engine/gears.py      writes validation/engine/gears.md and analysis/engine/gears.json
Each pair is cut across the shaft at three places of the face both wheels share. The driver is turned through one tooth pitch in 48 steps, the other
wheel follows as in motion.py. At each step: the area where the teeth overlap, and how far the other wheel can turn back and forth, by itself, until
its teeth touch. That play, as a length on its pitch circle, is the backlash. Nothing is typed in but the names of the pairs and LIMIT,
what the play may be. Ends with an error if a pair overlaps, has no free place or its play leaves LIMIT."""
import sys, os, json, math, time
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = HERE+'/../..'; sys.path[:0] = [HERE, ROOT+'/dense']
import numpy as np, manifold3d as mf
from motion import npz, pose, STORED, HERE as DENSE
from layout import *
X92 = 'printed for a younger engine with the same train: WinGD X92DF Maintenance Manual, table 3-11, p. 77, usual when new, '
LIMIT = {'crankshaft wheel and': (.38, .61, X92+'key 005'), 'intermediate wheel and': (.28, .47, X92+'key 006'), 'servo wheel': (.16, .30, X92+'key 004'), 'flywheel': (1., 2., 'assumed, a slow open drive; no printed figure found')}      # mm
FLANK = math.cos(math.radians(20))                                                     # play square to the flanks over play along the pitch circle; 20 degrees: dense/teeth.py
TINY = .02                                                                              # mm2 of overlap that count as touch: the two cuts are polygons
_D = {}
def pieces(sub, name):
    if sub not in _D: d = np.load(npz(sub)); _D[sub] = d, [q['name'] for q in json.loads(str(d['meta']))]
    d, N = _D[sub]; i = N.index(name); return [(d[f'v{i}'].astype(float), d[f'f{i}'], T.astype(float)) for T in d['T'][d['part'] == i]]
def cut(ps, y):
    """outline in (X, Z) of placed pieces at height y along the shaft, exact on the triangles"""
    C = mf.CrossSection()
    for v, f, T in ps:
        v = v@T[:3, :3].T+T[:3, 3]; q = np.c_[v[:, 2], v[:, 0], v[:, 1]]                # right-handed with the shaft upwards: (Z, X, Y)
        m = mf.Manifold(mf.Mesh64(vert_properties=q, tri_verts=f.astype(np.uint64)))
        if m.is_empty(): raise ValueError('a mesh does not close')
        C = C+m.slice(y)
    return C
def turn(C, c, a): return C.translate((-c[1], -c[0])).rotate(a).translate((c[1], c[0]))
def angle(M): return math.degrees(math.atan2(M[0, 2], M[0, 0]))                        # about +Y, X towards -Z as numpy sees it; in (Z, X) a positive turn
def span(ps): y = np.concatenate([(v@T[:3, :3].T+T[:3, 3])[:, 1] for v, f, T in ps]); return y.min(), y.max()
def tip(C, c): p = np.concatenate(C.to_polygons()); return float(np.hypot(p[:, 0]-c[1], p[:, 1]-c[0]).max())
def free(A, B, c, pitch):
    """how far B turns each way about c until it overlaps A, degrees; if it overlaps where it stands: the nearest free place, and the play there"""
    over = lambda x: (A ^ turn(B, c, x)).area(); n = 24; g = [0.]+[s*k*pitch/n/2 for k in range(1, n+1) for s in (1, -1)]
    at = next((x for x in g if over(x) < TINY), None)
    if at is None: return None
    e = []
    for s in (1, -1):
        lo, hi = 0., pitch/n
        while over(at+s*hi) < TINY:
            lo, hi = hi, hi+pitch/n
            if hi > pitch: return math.inf, at
        for _ in range(14): m = (lo+hi)/2; lo, hi = (m, hi) if over(at+s*m) < TINY else (lo, m)
        e.append(lo)
    return at, e[0], e[1]
def pair(name, A, B, ca, cb, za, zb, ga, gb, shift=0.):
    """A drives. ca, cb: axes (x, z); ga, gb: groups of motion.py, or a function of the shaft's angle"""
    if shift: B = [(v, f, T+np.array([[0, 0, 0, 0], [0, 0, 0, shift], [0]*4, [0]*4])) for v, f, T in B]
    (a0, a1), (b0, b1) = span(A), span(B); y0, y1 = max(a0, b0), min(a1, b1)
    if y1-y0 < 1: return dict(name=name, error=f'the two faces do not lie side by side: {a0:.0f} to {a1:.0f} and {b0:.0f} to {b1:.0f}')
    r = math.hypot(ca[0]-cb[0], ca[1]-cb[1]); rb = r*zb/(za+zb); worst = 0.; play = []; off = []; rot = lambda g, d: g(d) if callable(g) else angle(pose(g, 0, STORED+d)@np.linalg.inv(pose(g, 0, STORED)))
    turnA = abs(rot(ga, .01))/.01 if ga != 'shaft' else 1.; stuck = 0
    u = (np.array(cb)-ca)/r; pp = np.array(ca)+u*(r*za/(za+zb)); m = 2*r/(za+zb); near = lambda C, k: C ^ mf.CrossSection.circle(k*m, 48).translate((pp[1], pp[0]))      # only the teeth round the pitch point matter
    for y in np.linspace(y0, y1, 5)[1:4]:
        P, Q = cut(A, y), cut(B, y)
        for k in range(48):
            d = k/48*360/za/turnA; p, q = near(turn(P, ca, rot(ga, d)), 9), near(turn(Q, cb, rot(gb, d)), 14); worst = max(worst, (p ^ q).area()); f = free(p, q, cb, 360/zb)
            if f is None: stuck += 1
            elif f[0] is math.inf: return dict(name=name, error='the teeth do not reach each other')
            else: play.append(math.radians(f[1]+f[2])*rb); off.append(math.radians(f[0]+(f[1]-f[2])/2)*rb)
    ta, tb = tip(P, ca), tip(Q, cb)
    return dict(name=name, teeth=(za, zb), module=round(m, 3), axes=round(r, 2), face=round(y1-y0, 1), tips=(round(ta, 1), round(tb, 1)), depth_shared=round(ta+tb-r, 1), overlap_mm2=round(worst, 2),
                backlash=(round(min(play), 2), round(max(play), 2)) if play else None, off_middle=(round(min(off), 2), round(max(off), 2)) if off else None, stuck=stuck, positions=144)
def main():
    G = GEARS; o = (0., 0.); ci, cs = tuple(G['idler'][:2]), tuple(G['supply'][:2]); zc, zi, zs = (round(2*x/20) for x in (G['wheel_r'], G['idler'][2], G['supply'][2])); R = []
    crank = pieces('shaft', 'crank_gear_wheel_half')+pieces('shaft', 'crank_gear_wheel_half_b'); idler, supply = pieces('shaft', 'intermediate_gear_wheel'), pieces('shaft', 'supply_gear_wheel')
    R += [pair('crankshaft wheel and intermediate wheel', crank, idler, o, ci, zc, zi, 'shaft', 'idler'), pair('intermediate wheel and wheel of the supply unit', idler, supply, ci, cs, zi, zs, 'idler', 'supply')]
    from motion import MO
    big = pieces('fuel', 'servo_wheel')
    for p in sorted(pieces('fuel', 'servo_drive_gear'), key=lambda p: min((math.dist(p[2][:3, 3], q), k) for k, q in enumerate(MO['servo_at']))[1]):
        k = int(np.argmin([math.dist(p[2][:3, 3], q) for q in MO['servo_at']])); q = MO['servo_at'][k]; R.append(pair(f'servo wheel and pinion of servo pump {k+1}', big, [p], cs, (q[0], q[2]), 98, 26, 'supply', f'servo_{k+1}'))
    fly, pin = pieces('shaft', 'flywheel_ring'), pieces('bedplate', 'turning_pinion'); T = pin[0][2]; zf, zp = DRIVE_END['flywheel_teeth'][0], 33; cp = (T[0, 3], T[2, 3])
    s = float(np.mean(span(fly))-np.mean(span(pin))); a0, a1 = span(fly); b0, b1 = span(pin); out = max(a0-b1, b0-a1)
    R.append(pair('flywheel and turning pinion, pushed in', fly, pin, o, cp, zf, zp, lambda d: d, lambda d: -d*zf/zp, s)); R[-1]['withdrawn_gap'] = round(out, 1)
    for r in R:
        r['limit'] = lo, hi, why = next(v for k, v in LIMIT.items() if r['name'].startswith(k)); b = r.get('backlash'); b = r['between_flanks'] = b and [round(x*FLANK, 2) for x in b]
        r['wrong'] = [t for t, bad in ((r.get('error'), 'error' in r), ('teeth overlap', r.get('overlap_mm2', 0) > TINY), ('no free place', r.get('stuck', 0) > 0), ('too tight', b and b[0] < lo), ('too loose', b and b[1] > hi)) if bad]
    from solids import made_from, of_solids; F = made_from(('shaft', 'fuel', 'bedplate'))
    json.dump(dict(solids=F, made=time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime()), pairs=R), open(HERE+'/gears.json', 'w'), indent=1)
    L = ['# Teeth of the gear wheels', '', 'Measured on the solids by `python analysis/engine/gears.py`; computed, nothing here has been built. '+of_solids(F)+' Each pair is turned through one tooth pitch in 48 steps, at three places of the shared face.', 'Overlap: largest area in which the teeth cut each other, seen along the shaft. Backlash: how far the second wheel can turn alone, measured along its pitch circle, smallest and largest over the pitch. Off the middle: how far the stored or moved wheel stands from the middle of that play.', '',
         '| pair | teeth | module | teeth reach into each other, mm | overlap, mm2 | play along the pitch circle, mm | play between the flanks, mm | allowed between the flanks, mm | off the middle, mm | positions without any free place | verdict |', '|---|---|--:|--:|--:|---|---|---|---|--:|---|']
    for r in R:
        two = lambda x: 'none' if x is None else f'{x[0]:.2f} to {x[1]:.2f}'
        L.append(f'| {r["name"]} | '+(r['error']+' | | | | | | | | | wrong |' if 'error' in r else f'{r["teeth"][0]} / {r["teeth"][1]} | {r["module"]:g} | {r["depth_shared"]:g} | {r["overlap_mm2"]:g} | {two(r["backlash"])} | {two(r["between_flanks"])} | {r["limit"][0]:.2f} to {r["limit"][1]:.2f} | {two(r["off_middle"])} | {r["stuck"]} of {r["positions"]} | {", ".join(r["wrong"]) or "good"} |'))
    L += ['', 'Where the limits come from. '+' '.join(f'{k.replace(" and", "").capitalize()}: {v[2]}.' for k, v in LIMIT.items())]
    L += ['', 'What the printed table is. It belongs to a younger engine, the X92DF, whose gear train is laid out in the same way; no figure for this engine was found. Fig. 3-11 (p. 76) points with 005 at the crankshaft wheel and the intermediate wheel, with 006 at the intermediate wheel and the wheel of the supply unit, with 004 at the wheel of the servo pump unit and a pump pinion. 007 (0.28 to 0.43) is the wheel of the supply unit with a small pinion in a housing beside it; the manual gives it no name there and this machine has no such pair. A second column (0.63, 0.50, 0.34, 0.45) has the same heading as the first; it is not used here.',
          '', f'How it is measured. The table notes: "The backlash must be measured longitudinally along the tooth crown." The procedure in the same manual (p. 583, fig. 9-1 on p. 584) puts a feeler gauge between the flanks, or runs three lead wires, set at equal distances across the width of the wheel, through the teeth and adds the thickness on both flanks. We read that as the play square to the flanks, looked at along the length of the tooth. So the play along the pitch circle is multiplied by cos 20 degrees, {FLANK:.3f}, before it is compared. Read as a length on the tip circle instead, it would be 1 to 3 % more than along the pitch circle for the large wheels and 8 % more for a pump pinion.']
    L += ['', f'The turning pinion stands {out:.0f} mm clear of the flywheel along the shaft when it is withdrawn.' if out > 0 else 'The turning pinion is drawn in mesh with the flywheel.', '']
    open(ROOT+'/validation/engine/gears.md', 'w').write('\n'.join(L)); print('\n'.join(L)); return R
if __name__ == '__main__':
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'dense')); from calm import calm; calm(); sys.exit(any(r['wrong'] for r in main()))
