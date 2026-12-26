"""The openings the gas passes, from the solids: exhaust valve and scavenge ports.  python3 analysis/cycle/valve_area.py [--write]
Narrowest way between spindle and seat ring, cage and cover, at every lift: over all pairs of a point on the outer wall and one on the spindle, the smallest frustum pi (ro+ri) |o-i|.
Outlines are medians over thirteen half planes of the solids (functions of flow/geometry.py, so both models see the same shapes). Left out as there: the vane wheel.
Ports: on the bore, the share of the circle without steel at every height; the piston uncovers them from the top, its rim taken as flow/geometry.py takes it.
--write puts the tables, the angle at which the ports open and the compression ratio of the solids (flow/geometry_engine.json) into params/engine.json; then node analysis/cycle/defaults.mjs --write. Without it: fails when params/ has drifted from the solids."""
import sys, os, json
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path[:0] = [R+'/dense', R+'/flow']
from calm import calm; calm()
import numpy as np
from geometry import pieces, section, ray, rayh, med, ANG, ZIF, Y
LIFT = np.r_[0, 5, 10, np.arange(20, 141, 10)].astype(float)
def fine(p, d=1.): return np.concatenate([a+(b-a)*np.linspace(0, 1, max(2, int(np.linalg.norm(b-a)/d)+1))[:-1, None] for a, b in zip(p[:-1], p[1:])]+[p[-1:]])
def outlines():
    first = lambda x, i: x[i] if len(x) else np.nan
    head = [p for f, n in (('cover', 'cylinder_cover'), ('valve', 'seat_ring'), ('valve', 'valve_cage')) for p in pieces(f, n)]; spindle = [p.translate((0, 0, Y.VLIFT[0]*1000)) for p in pieces('valve', 'valve_spindle')]          # shut
    H, V = [{a: section(s, a) for a in ANG} for s in (head, spindle)]; box = np.array([p.bounding_box() for p in spindle]); z0 = box[:, 2].min(); rim = box[:, 3].max()
    zb = np.r_[np.arange(z0+.5, z0+60, 1.), np.arange(z0+60, ZIF, 5.)]; rb = med(lambda a, z: first(rayh(V[a], z, 0, 400), -1), zb)[0]
    rv = np.linspace(1, rim-.5, 60); zv = med(lambda a, r: first(ray(V[a], r, 8600, 8800), 0), rv)[0]
    ru = np.linspace(400, 245, 80); zu = med(lambda a, r: first(ray(H[a], r, 8566, 9300), 0), ru)[0]
    seat = pieces('valve', 'seat_ring')[0].bounding_box()[2]; zw = np.r_[np.arange(seat+.5, seat+60, 1.), np.arange(seat+60, ZIF, 5.)]; rw = med(lambda a, z: first(rayh(H[a], z, 150, 700), 0), zw)[0]
    return fine(np.c_[rb, zb][np.isfinite(rb)]), np.c_[ru, zu][np.isfinite(zu)], fine(np.c_[rw, zw][np.isfinite(rw)]), rim
def area(lift, inner, outer):
    i = inner-[0, lift]; d = np.linalg.norm(outer[:, None]-i[None], axis=2); f = np.pi*(outer[:, None, 0]+i[None, :, 0])*d; k = np.unravel_index(f.argmin(), f.shape); return f[k]/1e6, outer[k[0]], i[k[1]]
def ports():
    """open area on the bore above each depth below the ports' top edge, and how far the piston has come down when its rim passes that edge"""
    from shapely.geometry import Polygon, Point
    import math; L = pieces('block', 'cylinder_liner')[0]; B = Y.BORE/2; ring = Point(0, 0).buffer(B+.6, 2048).exterior
    def share(z):
        acc = None
        for p in sorted((Polygon(p).buffer(0) for p in L.slice(z).to_polygons()), key=lambda p: -p.area): acc = p if acc is None else acc.symmetric_difference(p)
        return 1-ring.intersection(acc).length/ring.length
    z = np.arange(Y.PORTS['z'][1]+3, Y.PORTS['z'][0]-3, -.5)-.25; s = np.array([share(q) for q in z]); on = np.flatnonzero(s > 1e-4); top, foot = z[on[0]]+.25, z[on[-1]]-.25; s, z = s[on[0]:on[-1]+1], z[on[0]:on[-1]+1]
    A = np.r_[0, np.cumsum(s)*.5*2*math.pi*B/1e6]; U = np.r_[0, top-z+.25]; crown = [p.translate((0, 0, Y.R+Y.ROD+4450-Y.zcrown(0))) for p in pieces('piston', 'crown_forging')]; C = {a: section(p, a) for p in [crown] for a in ANG}
    rim = float(med(lambda a, r: (lambda x: x[-1] if len(x) else np.nan)(ray(C[a], r, 8000, 9000)), [470.])[0][0]); down = rim-top
    x = lambda t: Y.R*(1-math.cos(t))+Y.ROD-math.sqrt(Y.ROD**2-(Y.R*math.sin(t))**2); lo, hi = math.pi/2, math.pi
    for _ in range(60): m = (lo+hi)/2; lo, hi = (m, hi) if x(m) < down else (lo, m)
    return U, A, math.degrees(lo), 2*Y.R-down, top-foot
def main():
    inner, cover, wall, rim = outlines(); outer = np.r_[cover, wall]; Q = [area(l, inner, outer) for l in LIFT]; bore = float(wall[:, 0].min())
    for l, (a, o, i) in zip(LIFT, Q): print(f'lift {l:5.0f} mm  {a:.4f} m2   wall at r {o[0]:.1f} z {o[1]:.1f}, spindle at r {i[0]:.1f} z {i[1]:.1f}')
    print(f'narrowest bore radius {bore:.1f} mm, disc radius {rim:.1f} mm')
    U, PA, opens, free, high = ports(); at = np.unique(np.r_[0, 5, 10, 15, 20, 25, np.arange(30, high, 10), round(high, 1)]); PT = [round(float(np.interp(u, U, PA)), 5) for u in at]
    print(f'ports: {PA[-1]:.4f} m2 on the bore, {high:.1f} mm high; open at {opens:.2f} degrees; at bottom dead centre {free:.1f} mm uncovered, {np.interp(free, U, PA):.4f} m2')
    A = [0. if l == 0 else round(float(q[0]), 4) for l, q in zip(LIFT, Q)]; G = json.load(open(R+'/flow/geometry_engine.json')); f = os.environ.get('ENGINE', R+'/params/engine.json'); E = json.load(open(f)); cr = G['compression_ratio_full_stroke']
    want = {'exhaust_valve_area': dict(value=dict(lift_mm=LIFT.tolist(), area_m2=A, disc_d_mm=E['exhaust_valve_d']['value']), unit='m2 at mm of lift', kind='computed', ref='analysis/cycle/valve_area.py from the solids of dense/out: narrowest way between spindle and seat ring, cage and cover', note=f'geometric; exh_cd multiplies it. Narrowest radius {bore:.1f} mm; the maker\'s section (RTA96C Marine Installation Manual p. K-12) gives 203.6 and 202.7 on two printed scales, read by the lead'),
        'scav_port_area': dict(value=dict(uncovered_mm=at.tolist(), area_m2=PT, bore_mm=Y.BORE, stroke_mm=2*Y.R), unit='m2 at mm of port uncovered', kind='computed', ref='analysis/cycle/valve_area.py from the solids of dense/out: open share of the bore circle at every height of the liner, added up from the top edge down', note=f'geometric, on the bore; scav_cd multiplies it. All ports {PA[-1]:.4f} m2; the piston leaves the lowest {high-free:.0f} mm covered at bottom dead centre, so {np.interp(free, U, PA):.4f} m2 is the most ever open. No published port area or width of this engine was found; number and height of the ports are measured on the maker\'s section')}
    if '--write' not in sys.argv:
        have = E.get('exhaust_valve_area', {}).get('value', {}).get('area_m2', []); ok = len(have) == len(A) and np.abs(np.array(have)-A).max() < .0005 and E['compression_ratio_geom']['value'] == cr and E.get('scav_port_area', {}).get('value', {}).get('uncovered_mm') == at.tolist() and np.abs(np.array(E['scav_port_area']['value']['area_m2'])-PT).max() < .0005 and abs(E['scav_port_open']['value']-opens) < .1; print('params/engine.json agrees with the solids' if ok else 'params/engine.json has drifted from the solids: run with --write'); return 0 if ok else 1
    c = E['compression_ratio_geom']; c['value'] = cr; c['ref'] = f'analysis/cycle/valve_area.py --write from flow/geometry_engine.json, cut from the solids of dense/out: {1e3*G["clearance_m3_chamber"]:.1f} litres between crown, liner, cover and valve plus {1e3*G["clearance_m3_gap_to_first_ring"]:.1f} litres round the crown down to the first ring'
    q = E['scav_port_open']; q['value'] = round(opens, 1); q['ref'] = 'analysis/cycle/valve_area.py from the solids: rim of the crown at the top edge of the ports'; q['note'] = 'symmetric; the maker\'s section, measured by sources/measure_section.py, gives 147 +/-3'
    E.update(want); json.dump(E, open(f, 'w'), indent=1, ensure_ascii=False); open(f, 'a').write('\n'); print('written'); return 0
if __name__ == '__main__': sys.exit(main())
