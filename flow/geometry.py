"""What the gas sees of the machine:  python3 flow/geometry.py  -> flow/case/engine/{profile.npz, scav.stl, exhaust.stl} and flow/geometry_engine.json
Bodies of revolution (crown, valve, chamber, seat, lower cage) become curves, the median over several half planes of the solids themselves.
Everything else (scavenge space, 32 ports, upper cage, exhaust branch with its bellows) is cut as a solid: a box of gas minus the metal."""
import json
from shapely.geometry import Point
from solids import *
import layout as Y; BORE, STROKE = Y.BORE, Y.STROKE
ANG = [3, 17, 41, 73, 101, 124, 163, 191, 222, 251, 287, 318, 341]          # half planes that miss the injector, starting and relief bores for the most part; the median drops the rest
ZIF = 9037.5                                                            # plane where the revolved mesh of the valve hands over to the mesh of the upper cage: up to here the gas way is round about the spindle, above it leans over to the exhaust side
Z_TDC = Y.R+Y.ROD+4450                                                    # crown datum (layout.zcrown) at top dead centre
def med(f, xs):
    """median over the half planes and the spread between them; a half plane that runs through a local hole (more than 10 mm off, such as the thread for the lifting eye in the crown) is left out of the spread"""
    V = np.array([[f(a, x) for a in ANG] for x in xs], float); m = np.nanmedian(V, 1); W = np.where(np.abs(V-m[:, None]) > 10, np.nan, V); return m, np.nanmax(W, 1)-np.nanmin(W, 1)
def stl(path, parts):
    with open(path, 'w') as fh:
        for name, T in parts.items():
            fh.write(f'solid {name}\n')
            n = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-30)[:, None]
            for t, q in zip(T/1000., n): fh.write('facet normal %.5g %.5g %.5g\nouter loop\n' % tuple(q)+''.join('vertex %.7g %.7g %.7g\n' % tuple(v) for v in t)+'endloop\nendfacet\n')
            fh.write(f'endsolid {name}\n')
def tris(m): q = m.to_mesh(); return np.asarray(q.vert_properties)[:, :3].astype(float)[np.asarray(q.tri_verts)]
def around(gas, at):
    """the connected body of gas that holds the point"""
    for c in sorted(gas.decompose(), key=lambda q: -q.volume()):
        b = c.bounding_box()
        if all(b[i] <= at[i] <= b[i+3] for i in range(3)): return c
def passage(gas, seed, h=2.5, wide=3):
    """only the gas way that holds the point `seed`. The cut also catches the cooling-water spaces behind its wall, joined to it by slits of assembly play thinner than h. On a raster of h they are apart: the part with the seed is
    taken, widened by `wide` cells (less than the wall is thick) and cut with the exact shape, so the walls stay exact and nothing behind them comes in"""
    from PIL import Image, ImageDraw; from scipy import ndimage as nd
    b = gas.bounding_box(); m = 5; x0, y0, z0 = b[0]-m*h, b[1]-m*h, b[2]-m*h; nx, ny, nz = [int((b[i+3]-b[i])/h)+2*m+1 for i in range(3)]; V = np.zeros((nz, ny, nx), bool)
    for k in range(nz):
        z = z0+(k+.5)*h
        if b[2] < z < b[5]:
            for q in gas.slice(float(z)).to_polygons(): im = Image.new('1', (nx, ny)); ImageDraw.Draw(im).polygon([((u-x0)/h-.5, (v-y0)/h-.5) for u, v in q], fill=1); V[k] ^= np.array(im)
    lab, n = nd.label(V); i = tuple(int((seed[a]-o)/h) for a, o in ((2, z0), (1, y0), (0, x0))); assert lab[i], 'the seed is not in gas'; W = nd.binary_dilation(lab == lab[i], np.ones((3, 3, 3)), wide)
    out = []
    for k in range(0, nz, 2):
        M = W[k:k+2].any(0); R = []
        if not M.any(): continue
        for j in range(0, ny, 2):
            e = np.diff(np.r_[0, M[j:j+2].any(0).astype(int), 0]); R += [m3.CrossSection.square((float((q-p)*h), 2*h+.01)).translate((float(x0+p*h), float(y0+j*h))) for p, q in zip(np.where(e == 1)[0], np.where(e == -1)[0])]
        out.append(m3.CrossSection.batch_boolean(R, m3.OpType.Add).extrude(2*h+.01).translate((0, 0, float(z0+k*h))))
    return max((gas^m3.Manifold.batch_boolean(out, m3.OpType.Add)).decompose(), key=lambda q: q.volume()), round(float(V.sum()-(lab == lab[i]).sum())*h**3/1e9, 4)
GAS = [('piston', 'crown_forging'), ('piston', 'piston_rod'), ('cover', 'cylinder_cover'), ('valve', 'seat_ring'), ('valve', 'valve_cage'), ('valve', 'valve_spindle'), ('valve', 'guide_bush'), ('valve', 'bellows_liner_sleeve'), ('block', 'cylinder_liner'), ('block', 'cylinder_block_free_end')]
def fingerprint():
    """a short mark of every solid that touches the gas, from its volume, surface and extent: tells whether the machine changed since the shapes were cut"""
    import hashlib
    return {n: hashlib.sha256(' '.join(f'{x:.1f}' for p in pieces(f, n) for x in (p.volume()/100, p.surface_area()/10, *p.bounding_box())).encode()).hexdigest()[:12] for f, n in GAS}
def main():
    os.makedirs(HERE+'/case/engine', exist_ok=True); J = {}
    up = Z_TDC-Y.zcrown(0); crown = [p.translate((0, 0, up)) for p in pieces('piston', 'crown_forging')]
    head = pieces('cover', 'cylinder_cover')+pieces('valve', 'seat_ring')+pieces('valve', 'valve_cage')+pieces('cover', 'injector_bush')+pieces('cover', 'starting_valve_body')+pieces('cover', 'relief_valve_body')
    valve = [p.translate((0, 0, Y.VLIFT[0]*1000)) for p in pieces('valve', 'valve_spindle')]                 # shut
    C, H, V = [{a: section(s, a) for a in ANG} for s in (crown, head, valve)]
    first = lambda x, i: x[i] if len(x) else np.nan
    # crown: highest metal at each radius, piston at top dead centre
    rc = np.r_[np.linspace(1, 470, 48)]; zc, e1 = med(lambda a, r: first(ray(C[a], r, 8000, 9000), -1), rc)
    # valve: lowest metal (disc underside), and outline r(z) of its back and stem
    rv = np.linspace(1, 254, 40); zv, e2 = med(lambda a, r: first(ray(V[a], r, 8600, 8800), 0), rv)
    zb = np.r_[np.arange(8760, 8770, 1.), 8770.1, 8772, 8774, 8776, 8777.4, 8777.9, 8778.6, 8780, 8782, 8785, 8788, np.arange(8790, 9201, 10.)]; rb, e3 = med(lambda a, z: first(rayh(V[a], z, 0, 400), -1), zb)
    # chamber: lowest metal of cover and seat over each radius, from the liner in to the seat; then inner wall r(z) of seat ring and cage
    ru = np.r_[np.linspace(479.5, 330, 40), np.linspace(325, 242, 40)]; zu, e4 = med(lambda a, r: first(ray(H[a], r, 8566, 9300), 0), ru)
    zw = np.r_[8779, 8782, 8790, np.arange(8800, ZIF+1, 12.5)]; rw, e5 = med(lambda a, z: first(rayh(H[a], z, 150, 700), 0), zw)
    np.savez(HERE+'/case/engine/profile.npz', rc=rc, zc=zc, rv=rv, zv=zv, zb=zb, rb=rb, ru=ru, zu=zu, zw=zw, rw=rw, R=BORE/2, S=STROKE, rod=Y.ROD, zif=ZIF, ztdc=Z_TDC)
    J['spread_mm_between_half_planes'] = {k: round(float(np.nanmax(e)), 2) for k, e in dict(crown=e1, valve_face=e2, valve_back=e3, chamber=e4, seat_and_cage=e5).items()}
    # clearance at top dead centre on the true solids
    rim = float(np.interp(BORE/2, rc, zc)); g = np.linspace(0, BORE/2, 4801); top = np.where(g < rv[-1], np.interp(g, rv, zv), np.interp(g, ru[::-1], zu[::-1])); J['clearance_m3_chamber'] = round(float(np.trapezoid((top-np.interp(g, rc, zc))*2*np.pi*g, g))/1e9, 5)
    ann = m3.Manifold.cylinder(rim-8482, 500, 500, 256)-m3.Manifold.cylinder(rim-8482, 455, 455, 256); gas = ann.translate((0, 0, 8482))
    for s in crown+head+pieces('block', 'cylinder_liner')+pieces('block', 'antipolishing_ring'): gas = gas-s
    J['clearance_m3_gap_to_first_ring'] = round(gas.volume()/1e9, 5); c_ = J['clearance_m3_chamber']+J['clearance_m3_gap_to_first_ring']; J['compression_ratio_full_stroke'] = round(1+np.pi*BORE**2/4*STROKE/1e9/c_, 2)
    # ---------------- scavenge space with the 32 ports. The bore is filled by a plug of the bore's own radius: its skin is where the moving cylinder mesh couples
    p0, p1 = Y.PORTS['z']; block = pieces('block', 'cylinder_block_free_end'); liner = pieces('block', 'cylinder_liner'); XI = 1168.
    box = m3.Manifold.cube((XI+1010, 1584, 6440-5036)).translate((-1010, -792, 5036))
    neck = m3.Manifold.cylinder(200, 418, 418, 96).rotate((0, 90, 0)).translate((XI-200, 0, 5700)); plug = m3.Manifold.cylinder(6460-5327, BORE/2, BORE/2, 256).translate((0, 0, 5327))
    gas = (box+neck)-plug
    for s in block+liner+pieces('block', 'scavenge_opening_bellmouth')+[q for a in ('box', 'ring') for b in ('fuel', 'exhaust') for q in pieces('piston', f'gland_{a}_half_{b}_side')]+pieces('piston', 'piston_rod'): gas = gas-s
    door = m3.Manifold.cube((300, 1000, 1100)).translate((-1310, -500, 4950)); gas = around(gas-door, (800, 0, 5700)).simplify(.05)
    T = tris(gas); r = np.hypot(T[:, :, 0], T[:, :, 1]); port = (np.abs(r-BORE/2) < .3).all(1) & (T[:, :, 2] > p0-5).all(1) & (T[:, :, 2] < p1+5).all(1); inlet = (np.abs(T[:, :, 0]-XI) < .5).all(1)
    ar = lambda t: float(np.linalg.norm(np.cross(t[:, 1]-t[:, 0], t[:, 2]-t[:, 0]), axis=1).sum()/2e6)
    stl(HERE+'/case/engine/scav.stl', dict(portFace=T[port], inlet=T[inlet], scavWall=T[~port & ~inlet])); J['scavenge_space_m3'] = round(gas.volume()/1e9, 4); J['port_area_on_bore_m2'] = round(ar(T[port]), 5); J['inlet_area_m2'] = round(ar(T[inlet]), 4)
    # port direction measured on the solid: middle line of one slot at two radii
    S = unary_union([Polygon(q).buffer(0) for q in liner[0].slice((p0+p1)/2).to_polygons()]); ring = lambda a, b: Point(0, 0).buffer(b, 256).difference(Point(0, 0).buffer(a, 256))
    slots = [g for g in ring(486, 570).difference(S).geoms if g.area > 1000]; J['ports'] = dict(n=len(slots), height_mm=[p0, p1])
    # the slot's own axis: fit on the two long sides of one slot
    q = np.array(max(slots, key=lambda g: g.area).minimum_rotated_rectangle.exterior.coords); e = q[1:]-q[:-1]; u = e[np.argmax(np.linalg.norm(e, axis=1))]; u /= np.linalg.norm(u); c = q[:-1].mean(0)
    if u@c > 0: u = -u                                                       # inward
    rad = -c/np.linalg.norm(c); tan = np.array([-c[1], c[0]])/np.linalg.norm(c); J['ports'].update(angle_to_radius_deg=round(float(np.degrees(np.arctan2(u@tan, u@rad))), 2), at_radius_mm=round(float(np.linalg.norm(c)), 1), sense='negative = the air enters turning from +Y to +X, clockwise from above')
    # ---------------- upper cage, branch, bellows, to the receiver stub
    D = np.array(Y.EXH_DIR); P = np.array(Y.EXH_P0); th = np.degrees(np.arccos(D[2]))
    along = lambda rr, a, b: m3.Manifold.cylinder(b-a, rr, rr, 128).translate((0, 0, a)).rotate((0, th, 0)).translate(tuple(P))
    S1 = Y.EXH_REC_S; gas = (m3.Manifold.cylinder(9700-ZIF, 300, 300, 128).translate((0, 0, ZIF)))+along(282, 100, S1); gas = gas-m3.Manifold.cylinder(500, 75, 75, 96).translate((0, 0, 9560))      # the valve guide is shut: through its play the cut would run into the spaces for cooling water and air
    gas = gas-(along(300, 612, 632)-along(250, 600, 640))                     # joint of cage and bellows shut outside the passage: in the valve of 20:01 the flange face is cut away under the gasket on one side
    stem = m3.Manifold.cylinder(700, float(rb[-1]), float(rb[-1]), 128).translate((0, 0, ZIF-50))
    for s in pieces('valve', 'valve_cage')+pieces('valve', 'guide_bush')+pieces('valve', 'bellows_liner_sleeve')+[stem]: gas = gas-s
    gas, J['behind_the_wall_m3_left_out'] = passage(gas.trim_by_plane((0, 0, 1), ZIF), (150, 0, 9250)); gas = max(gas.simplify(.05).decompose(), key=lambda q: q.volume()); T = tris(gas); s = (T-P)@D
    out = (np.abs(s-S1) < .5).all(1); low = (np.abs(T[:, :, 2]-ZIF) < .2).all(1)
    stl(HERE+'/case/engine/exhaust.stl', dict(cageFace=T[low], outlet=T[out], exhWall=T[~low & ~out])); J['exhaust_m3'] = round(gas.volume()/1e9, 4); J['outlet_area_m2'] = round(ar(T[out]), 4); J['cage_face_area_m2'] = round(ar(T[low]), 4)
    # nothing of the gas may lie behind the wall of the cage: where the water stands there must be none, and the areas on both sides of the joint must agree
    for x, y, z in ((-230, 0, 9400), (-150, 200, 9300), (-150, -200, 9300), (-200, 0, 9650), (100, 250, 9500)): assert (gas^m3.Manifold.cube((4, 4, 4), True).translate((x, y, z))).volume() == 0, f'gas behind the wall at {x, y, z}'
    J['joint'] = dict(height_mm=ZIF, area_below_m2=round(np.pi*(float(rw[-1])**2-float(rb[-1])**2)/1e6, 5), area_above_m2=J['cage_face_area_m2']); assert abs(J['joint']['area_above_m2']/J['joint']['area_below_m2']-1) < .01, J['joint']
    J['left_out'] = ['vane wheel on the spindle (six blades, 139 mm radius)', 'shape of the gap between piston top and liner above the first ring: its volume is kept by setting the crown lower', 'injector tips and small bores of the cover', 'space under the piston inside the liner and its pumping']
    J['valve_seat_bore_mm'] = round(float(rw.min()), 1); J['stem_radius_mm'] = round(float(rb[-1]), 1); J['injector_deg'] = [q for q, _ in Y.INJECTOR]; J['solids'] = fingerprint(); json.dump(J, open(HERE+'/geometry_engine.json', 'w'), indent=1); print(json.dumps(J, indent=1))
    return rc, zc, rv, zv, zb, rb, ru, zu, zw, rw

if __name__ == '__main__':
    q = main()
    if '-v' in sys.argv:
        for n, x in zip('rc zc rv zv zb rb ru zu zw rw'.split(), q): print(n, np.round(x, 1).tolist())
