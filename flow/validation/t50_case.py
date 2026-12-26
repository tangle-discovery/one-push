"""The experiment run through the same mesher, solver, schemes and models as the engine:  python3 flow/validation/t50_case.py MESH DIR [--turb kEpsilon]
From exhaust opening (128 deg) to 280 deg. Boundary values: scavenge-box pressure measured (figure 2), exhaust 1.4 bar (paper). Start: tangential 9.7 m/s measured, axial linear from the piston speed (as the authors did)."""
import sys, os, argparse; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from case import *
import setup as S
LK = [1., 2.5, 5, 9, 15, 23, 33, 45, 65]; EDGE = dict(rE=155.1, rRim=142.4, zRim=98.1, zThr=119.6)
P0, T0 = 3.85, 885.                   # bar: MEASURED at the opening of the valve (figure A.2a of the 2022 paper). K: from the mass at the end of compression (66 bar, 855 K in 0.0225 m3 -> 0.60 kg); the paper's own runs start at 850 K and 980 K
TS, TE = 305., 600.                   # K, scavenge air and exhaust pipe: assumed
OPEN_S, CLOSE_S = .027, .050          # s, valve travel times, not published. Opening time FITTED to the measured pressure from 128 to 147 degrees (validation/fit_opening.py: 0.027 s, band 0.025 to 0.030), so that stretch of the pressure is no test of the solver; closing time: the engine model's own
def static(q):
    M = MESHES[q]; g = HERE+'/case/t50/'; s_ = .5; b, l, wl = M['scav']; J = json.load(open(HERE+'/validation/geometry_t50.json')); z0, z1 = np.array(J['port_z_mm'])/1000
    s = snappy('t50', g+'scav.stl', 'scav', dict(portFace=l, inlet=wl, scavWall=wl), (-.42, .01, z0), round(b*s_*1.1, 4), l, wl, (f'ports {{ type searchableCylinder; point1 (0 0 {z0-.02:.4f}); point2 (0 0 {z1+.02:.4f}); radius 0.32; }}', f'ports {{ mode inside; levels ((1 {l})); }}'))
    b, l = M['exh']; return s, snappy('t50', g+'exhaust.stl', 'exhaust', dict(cageFace=l, outlet=0, exhWall=l), (.06, .003, .38), round(b*s_, 4), l, l, ('', ''))
def main():
    a = argparse.ArgumentParser(); a.add_argument('mesh'); a.add_argument('dir'); a.add_argument('--turb', default='kEpsilon'); a.add_argument('--co', type=float, default=4.); a.add_argument('--lift', type=float, default=65.); a.add_argument('--open', type=float, default=OPEN_S); a = a.parse_args(); D = os.path.abspath(a.dir); X_ = json.load(open(HERE+'/validation/measured.json')); G = json.load(open(HERE+'/validation/geometry_t50.json'))
    rpm = 77.5; om = 6*rpm; th0 = 128.; eng = dict(rpm=rpm, r=1.1, l=2.885, th0=th0, th1=280., evo=128., evc=257., dO=a.open*om, dC=CLOSE_S*om, Lmax=a.lift/1000)
    pro = Profile(HERE+'/case/t50/profile.npz'); pro.portTop = G['port_z_mm'][1]; sc, ex = static(a.mesh); J, m, x = make('t50', a.mesh, pro, EDGE, LK, eng, sc, ex, D)
    n = J['cells']; nc = J['cylinder'][1]; X = np.concatenate([x, centres(sc), centres(ex)]); zone = np.zeros(n, int); zone[nc:J['lowerCage'][1]] = 2; zone[J['scavengeSpace'][0]:J['scavengeSpace'][1]] = 1; zone[J['upperCage'][0]:] = 2; pick = lambda *v: np.choose(zone, [np.full(n, float(q)) for q in v])
    ps = np.array(X_['p_scav_bar']); t = (ps[:, 0]-th0)/om; t[0] = 0; p = ps[:, 1]*1e5; yb = 1/2.1        # burnt share at an air-fuel ratio of 2.1 times stoichiometric (paper)
    F = dict(p=pick(P0*1e5, p[0], 1.4e5), T=pick(T0, TS, TE), airN=pick(0, 1, 0), airO=pick(1-yb, 0, 1-yb), prod=pick(yb, 0, yb), k=pick(10, 4, 50), epsilon=pick(200, 60, 5000)); r = np.hypot(X[:, 0], X[:, 1]); zc = G['rim_tdc_mm']/1000-down(th0, 1.1, 2.885); vp = (down(th0+1e-3, 1.1, 2.885)-down(th0-1e-3, 1.1, 2.885))/2e-3*om
    U = np.zeros((n, 3)); q = zone == 0; sw = 9.7*np.minimum(r/.05, 1); U[q, 0] = (-sw*X[:, 1]/np.maximum(r, 1e-3))[q]; U[q, 1] = (sw*X[:, 0]/np.maximum(r, 1e-3))[q]; U[q, 2] = (-vp*np.clip((.05-X[:, 2])/(.05-zc), 0, 1))[q]; F['U'] = U
    bc = dict(inlet=dict(p=(t.tolist(), p.tolist()), T=TS, airN=1), outlet=dict(p=([0, 1.], [1.4e5, 1.4e5]), T=TE, airO=1-yb, prod=yb), turb=a.turb, co=a.co, co_blow=min(a.co, 5.), write=2., Tw=dict(crown=500., valve=600., coverWall=480., linerWall=430., linerUp=430., cageWall=450., exhWall=450., seatIn=600., seatOut=450.)); json.dump(bc, open(D+'/bc.json', 'w')); np.savez(D+'/last.npz', t=0., **F); os.makedirs(D+'/frames', exist_ok=True); np.savez(D+'/frames/0.000000000.npz', **{k: v.astype(np.float32) for k, v in F.items()})
    w(D+'/constant/fvOptions', 'dictionary', 'walls { type wallRecord; active yes; wallRecordCoeffs {} }\n'); J['bore_m'] = .5; json.dump(J, open(D+'/case.json', 'w'), indent=1); print(json.dumps({k: J[k] for k in ('cells', 'points', 'cylinder', 'volume_cylinder_start')}), 'mass at start', P0*1e5*J['volume_cylinder_start']/(287*T0))
if __name__ == '__main__': main()
