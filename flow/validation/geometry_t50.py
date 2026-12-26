"""The experiment's cylinder, MAN research engine 4T50ME-X, as far as the open paper shows it:  python3 flow/validation/geometry_t50.py -> flow/case/t50/{profile.npz, scav.stl, exhaust.stl}, flow/validation/geometry_t50.json
Table 1 of the paper gives bore, stroke, rod, port count, port angle (2022 paper, table 1), speed, valve timing. Every other size is read off its figure 1 (section of the mesh with the valve shut; scale from the bore, 2.611 mm per picture point, +-1 point) and figure 6
(section at 180 degrees with the valve fully open, 0.44 mm per point after enlargement). NOT shown anywhere and assumed: port width (the RT-flex96C model's own share of the circumference), the path of the valve between shut and open."""
import sys, os, json, numpy as np; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import manifold3d as m3
from geometry import stl, tris, around, HERE
R, STROKE, ROD = 250., 2200., 2885.; ZIF = 351.                            # height 0 = joint between liner and cover
PORT_TOP = 138.; PORT_LOW = -69.                                          # port edges above the crown rim at bottom dead centre: figure 1 gives 134, figure 6 gives 136, ports opening at 143-144 degrees (text) 138-145
SHARE = .62; ANGLE = 20.; LIFT = 65.; SEATED = 2.; VC = .0225                           # clearance m3: from measured pressures at 277 and 360 degrees, 2.46 and 66 bar (2022 paper, figure 3a), polytropic exponent 1.36
def main():
    os.makedirs(HERE+'/case/t50', exist_ok=True); cm = 2.611/6                 # figure 1 enlarged six times: axis at x = 745, joint at y = 928
    px = lambda P: np.array([((x-745)*cm, (928-y)*cm) for x, y in P])
    cover = px([(1319.3, 905), (1310, 880), (1290, 850), (1260, 826), (1200, 803), (1160, 787), (1130, 755), (1100, 718), (1082, 700), (1050, 688), (1000, 652)]); wall = px([(1000, 652), (985, 610), (980, 570), (985, 495), (995, 345), (1008, 170), (1014, 120)])
    back = px([(1073, 725), (1072, 712), (1066, 703), (1050, 693.5), (1000, 661.5), (950, 640), (880, 610), (840, 570), (800, 520), (785.5, 480), (785.5, 120)])
    back[:, 1] += SEATED                                                 # the read outline leaves 2.4 mm between shut valve and seat, less than one point of the picture; the valve is set on its seat
    q = cover[::-1]; ru = np.linspace(R-.5, wall[0, 0]+.5, 80); zu = np.interp(ru, q[:, 0], q[:, 1]); zw = np.linspace(wall[0, 1]+.5, ZIF, 40); rw = np.interp(zw, wall[:, 1], wall[:, 0]); rw[-1] = 116.5
    zb = np.unique(np.r_[np.linspace(back[0, 1]+.6, 130, 40), np.linspace(130, ZIF, 40)]); rb = np.interp(zb, back[:, 1], back[:, 0]); rv = np.linspace(1, back[0, 0], 40); zv = np.interp(rv, [0, back[0, 0]-6, back[0, 0]-2, back[0, 0]], [83, 83, 85, back[0, 1]])
    rc = np.linspace(1, R-1, 40); bowl = np.interp(rc, [0, 67, 111, 155, 199, 250], [-58.5, -48, -31, -11, 0, 0])
    r = np.linspace(0, R, 5001); top = np.where(r < rv[-1], np.interp(r, rv, zv), np.interp(r, ru[::-1], zu[::-1])); vol = lambda rim: np.trapezoid((top-rim-np.interp(r, rc, bowl))*2*np.pi*r, r)/1e9; rim = (vol(0.)-VC)*1e9/(np.pi*R*R)
    np.savez(HERE+'/case/t50/profile.npz', rc=rc, zc=rim+bowl, rv=rv, zv=zv, zb=zb, rb=rb, ru=ru[::-1], zu=zu[::-1], zw=zw, rw=rw, R=R, S=STROKE, rod=ROD, zif=ZIF, ztdc=rim)
    bdc = rim-STROKE; z1, z0 = bdc+PORT_TOP, bdc+PORT_LOW; y = lambda p: z1-(p-1131.7)*2.611       # heights of the box from the port's upper edge in figure 1
    # scavenge box: figure 1, both views; ports: 30 slots 20 degrees to the radius at the bore
    box = m3.Manifold.cube((467+468, 1000, y(943)-y(1350))).translate((-468, -500, y(1350))); neck = m3.Manifold.cylinder(120, 307, 307, 96).rotate((0, 90, 0)).translate((-557, 0, y(1209))); W = SHARE*2*np.pi*R/30
    liner = m3.Manifold.cylinder(y(943)-y(1350)+20, 298, 298, 256).translate((0, 0, y(1350)-10))-m3.Manifold.cylinder(3000, R, R, 256).translate((0, 0, y(1350)-1000))
    slot = m3.Manifold.cube((120, W, z1-z0)).translate((-20, -W/2, z0)).rotate((0, 0, -ANGLE)).translate((R, 0, 0))
    for i in range(30): liner = liner-slot.rotate((0, 0, 12*i))
    gas = around((box+neck)-m3.Manifold.cylinder(3000, R, R, 256).translate((0, 0, y(1350)-1000))-liner, (-400, 0, y(1209))).simplify(.02); T = tris(gas); rr = np.hypot(T[:, :, 0], T[:, :, 1]); port = (abs(rr-R) < .2).all(1); inl = (abs(T[:, :, 0]+557) < .3).all(1); stl(HERE+'/case/t50/scav.stl', dict(portFace=T[port], inlet=T[inl], scavWall=T[~port & ~inl]))
    ar = lambda t: float(np.linalg.norm(np.cross(t[:, 1]-t[:, 0], t[:, 2]-t[:, 0]), axis=1).sum()/2e6)
    # exhaust: upright pipe, bend and diffuser of figure 1 (three times enlarged: axis x = 1272, joint y = 974); the bend leaves towards -X
    c3 = 2.611/3; A = [((0, 0, ZIF), (0, 0, 1), 116.5), ((0, 0, 455), (0, 0, 1), 116.5)]+[((-190*(1-np.cos(a)), 0, 470+189*np.sin(a)), (-np.sin(a), 0, np.cos(a)), 116.5-10*a/(np.pi/2)) for a in np.linspace(.15, np.pi/2, 9)]+[((-541, 0, 659), (-1, 0, 0), 106.6), ((-1107, 0, 659), (-1, 0, 0), 147.)]
    def disc(p, d, rad): return m3.Manifold.cylinder(.05, rad, rad, 96).rotate((0, np.degrees(np.arctan2(d[0], d[2])), 0)).translate(tuple(p))
    D = [disc(*a) for a in A]; duct = m3.Manifold.batch_hull(D[:2])
    for a, b in zip(D[1:-1], D[2:]): duct = duct+m3.Manifold.batch_hull([a, b])
    st = float(rb[-1]); duct = duct.trim_by_plane((0, 0, 1), ZIF)-m3.Manifold.cylinder(500, st, st, 64).translate((0, 0, ZIF-10)); duct = around(duct, (60, 0, ZIF+20)).simplify(.02); T = tris(duct); low = (abs(T[:, :, 2]-ZIF) < .1).all(1); out = (T[:, :, 0] < -1106.8).all(1)
    stl(HERE+'/case/t50/exhaust.stl', dict(cageFace=T[low], outlet=T[out], exhWall=T[~low & ~out]))
    J = dict(rim_tdc_mm=round(float(rim), 1), port_z_mm=[round(z0, 1), round(z1, 1)], port_width_mm_ASSUMED=round(W, 1), port_angle_deg=ANGLE, lift_max_mm=LIFT, valve_disc_radius_mm=round(float(rv[-1]), 1), throat_radius_mm=round(float(rw.min()), 1), stem_radius_mm=round(st, 1), clearance_m3=VC, port_area_m2=round(ar(np.asarray(tris(gas))[port]), 4), outlet_area_m2=round(ar(tris(duct)[out]), 4), source='figures 1 and 6 of Nemati et al. 2020; table 1 there and in Nemati et al. 2022 (Applied Thermal Engineering 216, 119037)')
    json.dump(J, open(HERE+'/validation/geometry_t50.json', 'w'), indent=1); print(json.dumps(J, indent=1), np.round(back, 1).tolist(), np.round(cover, 1).tolist(), np.round(wall, 1).tolist())
if __name__ == '__main__': main()
