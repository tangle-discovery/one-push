"""The machine's own cylinder: python3 flow/engine_case.py MESH DIR [--turns 1] [--start OTHERDIR]
Starts at exhaust opening with the gas state of the closed-cycle model; --start takes the last state of another run standing at the same crank angle (coarser mesh), so that the finer mesh need not run the turns that forget the guess."""
import sys, argparse
from case import *
import setup as S
CM = lambda: json.load(open(HERE+'/case/engine/cycle_model.json'))
LK = [1.5, 4, 8, 15, 25, 40, 60, 85, 112, 140]; EDGE = dict(rE=296., rRim=255., zRim=8771., zThr=8779.7)
def static(q):
    M = MESHES[q]; g = HERE+'/case/engine/'; b, l, wl = M['scav']
    s = snappy('engine', g+'scav.stl', 'scav', dict(portFace=l, inlet=wl, scavWall=wl), (.8, .01, 5.7), b, l, wl, ('ports { type searchableCylinder; point1 (0 0 6.05); point2 (0 0 6.24); radius 0.62; }', f'ports {{ mode inside; levels ((1 {l})); }}'))
    b, l = M['exh']; return s, snappy('engine', g+'exhaust.stl', 'exhaust', dict(cageFace=l, outlet=0, exhWall=l), (.18, .003, 9.25), b, l, l, ('', ''))
def main():
    a = argparse.ArgumentParser(); a.add_argument('mesh'); a.add_argument('dir'); a.add_argument('--turns', type=float, default=1); a.add_argument('--turb', default='kEpsilon'); a.add_argument('--co', type=float, default=4.); a.add_argument('--write', type=float, default=2.5, help='degrees between stored moments'); a.add_argument('--start', help='run whose last state is taken as the beginning'); a = a.parse_args(); c = CM(); D = os.path.abspath(a.dir)
    pro = Profile(HERE+'/case/engine/profile.npz'); G = json.load(open(HERE+'/geometry_engine.json')); pro.zc = pro.zc-G['clearance_m3_gap_to_first_ring']*1e9/(np.pi*pro.R**2); pro.portTop = G['ports']['height_mm'][1]; om = 6*c['rpm']; th0 = float(c['evo']); eng = dict(rpm=c['rpm'], r=pro.S.item()/2000, l=pro.rod.item()/1000, th0=th0, th1=th0+360*a.turns, evo=c['evo'], evc=c['evc'], dO=c['t_open']*om, dC=c['t_close']*om, Lmax=c['lift_max'])
    sc, ex = static(a.mesh); J, m, x = make('engine', a.mesh, pro, EDGE, LK, eng, sc, ex, D)
    n = J['cells']; nc = J['cylinder'][1]; xs = centres(sc); xe = centres(ex); X = np.concatenate([x, xs, xe]); zone = np.zeros(n, int); zone[nc:J['lowerCage'][1]] = 2; zone[J['scavengeSpace'][0]:J['scavengeSpace'][1]] = 1; zone[J['upperCage'][0]:] = 2
    i0 = int(round(th0)) % 360; th = np.arange(th0, th0+360*a.turns+1.01, 1.); t = (th-th0)/om; ps = np.array(c['pScavRec'])[th.astype(int) % 360]; pe = np.array(c['pExhRec'])[th.astype(int) % 360]
    # composition when the valve opens: stoichiometric products of this turn's fuel in the trapped gas
    yb = (1+S.AFR)*c['fuel']/np.array(c['mass'])[i0-1]; pick = lambda *v: np.choose(zone, [np.full(n, float(q)) for q in v])
    F = dict(p=pick(c['pEVO'], ps[0], pe[0]), T=pick(c['TEVO'], c['Tscav'], c['texh']), airN=pick(0, 1, 0), airO=pick(1-yb, 0, 1-yb), prod=pick(yb, 0, yb), k=pick(20, 4, 50), epsilon=pick(300, 60, 3000))
    r = np.hypot(X[:, 0], X[:, 1]); zc = m['P'][0][:, 2].min()-down(th0, eng['r'], eng['l']); zt = 8.70; h = 1e-3; vp = (down(th0+h, eng['r'], eng['l'])-down(th0-h, eng['r'], eng['l']))/(2*h)*om; f = np.clip((zt-X[:, 2])/(zt-zc), 0, 1)
    U = np.zeros((n, 3)); q = zone == 0; sw = -12.*np.minimum(r/.15, 1); U[q, 0] = (-sw*X[:, 1]/np.maximum(r, 1e-3))[q]; U[q, 1] = (sw*X[:, 0]/np.maximum(r, 1e-3))[q]; U[q, 2] = -(vp*f)[q]; F['U'] = U
    if a.start:                                                                # state of another mesh's run at the same place of the turn, cell by cell from its nearest cells, zone by zone
        from scipy.spatial import cKDTree
        J2 = json.load(open(a.start+'/case.json')); Q2 = np.load(a.start+'/last.npz'); X2 = np.load(a.start+'/mesh/groups.npz')['X']; w2 = (J2['engine']['th0']+om*float(Q2['t'])) % 360; assert abs(w2-th0) < .01, f'the other run stands at {w2}'
        for z in ('cylinder', 'lowerCage', 'scavengeSpace', 'upperCage'):
            i, j = slice(*J[z]), slice(*J2[z]); h, k = cKDTree(X2[j]).query(X[i], k=4, workers=-1); q_ = 1/np.maximum(h, 1e-6)**2; q_ /= q_.sum(1, keepdims=True)
            for n_ in F: v = Q2[n_][j]; F[n_][i] = (v[k]*(q_ if v.ndim == 1 else q_[..., None])).sum(1)
        F['airO'] = F['airO']+F['airN']*(zone != 1); F['airN'] = F['airN']*(zone == 1)          # what is left in the cylinder and beyond the valve counts as old from here on
    wl = c['wall']; hgt = np.array(wl['linerHeights']); tl = np.array(wl['liner']); L = f'type fixedValue; value uniform {np.average(tl):.5g};'
    # liner temperature along the stroke: polynomial in the depth below the head joint, through the model's bands
    co = np.polyfit(np.log(hgt+.15), tl, 3); zt0 = 8.564; ex_ = '+'.join(f'({v:.6g})*pow(log(max({zt0}-pos().z(),0.02)+0.15),{3-i})' for i, v in enumerate(co)); L = f'type exprFixedValue; valueExpr "{ex_}"; value uniform {np.average(tl):.5g};'
    bc = dict(inlet=dict(p=(t.tolist(), ps.tolist()), T=c['Tscav'], airN=1), outlet=dict(p=(t.tolist(), pe.tolist()), T=c['texh'], airO=1-yb, prod=yb), turb=a.turb, co=a.co, co_blow=min(a.co, 5.), write=a.write, Tw=dict(crown=wl['crown'], valve=wl['valve'], coverWall=wl['cover'], linerWall=L, linerUp=L, cageWall=480., exhWall=480., seatIn=wl['valve'], seatOut=480.)); json.dump(bc, open(D+'/bc.json', 'w')); np.savez(D+'/last.npz', t=0., **F); os.makedirs(D+'/frames', exist_ok=True); np.savez(D+'/frames/0.000000000.npz', **{k: v.astype(np.float32) for k, v in F.items()})
    # burning rate in kg of fuel per degree, the model's own, from 359 to 480 degrees of every turn; the sum is one turn's fuel
    rate = np.array(c['hrr'])/c['LHV']/om; T_ = np.arange(359, 480.); R = np.r_[0, rate[:120]]; R[-1] = 0; R *= c['fuel']/R.sum(); tab = ' '.join(S.table(T_+360*j, R)[1:-1] for j in range(int(np.ceil(a.turns))))
    # three injectors of dense/layout.py: tips at radius 375 mm, height 8706; the burning clouds sit a little further in and drift with the swirl
    inj = ' '.join(f'({.30:.3f} {np.radians(q):.5f} 8.645)' for q in G['injector_deg'])
    w(D+'/constant/fvOptions', 'dictionary', f'''burning {{ type prescribedBurn; active yes; prescribedBurnCoeffs {{ rpm {c['rpm']}; thetaAtZero {th0}; LHV {c['LHV']}; AFR {S.AFR}; air (airN airO); products prod; energy h; nCylinderCells {nc}; injectors ({inj}); swirlDegPerDeg -4.0; thetaStart 361; sigmaR 0.13; sigmaZ 0.07; sigmaT 0.12; fuelRate ({tab}); }} }}\nwalls {{ type wallRecord; active yes; wallRecordCoeffs {{}} }}\n''')
    J.update(yb=yb, bore_m=2*pro.R/1000, LHV=c['LHV'], fuel_kg_per_turn=c['fuel'], fuel_theta=np.concatenate([T_+360*j for j in range(int(np.ceil(a.turns)))]).tolist(), fuel_rate=np.tile(R, int(np.ceil(a.turns))).tolist()); json.dump(J, open(D+'/case.json', 'w'), indent=1); print(json.dumps({k: J[k] for k in ('cells', 'points', 'cylinder', 'volume_cylinder_start')}))
if __name__ == '__main__': main()
