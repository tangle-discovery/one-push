"""A run -> the small results the page and the checks use:  python3 flow/reduce.py RUNDIR [--from DEG] [--name MESH]
Writes flow/result/<mesh>.json (curves, balances, scavenging figures), and with --view flow/view/{cycle,cycle_small}.{json,bin} from the last full turn. Volumes for films: volumes.py."""
import sys, os, json, argparse, numpy as np
from case import HERE, down, place
from fields import Run
import series
from scipy.spatial import cKDTree
def balance(J, Q, i0=0):
    """mass over cylinder and over everything; energy over everything (whole gas: enthalpy + kinetic - pressure) against inflow, burning, walls and work"""
    t = Q['t']; e = J['engine']; cum = lambda y: series.cum(t, y); o = {}; fuel = J.get('fuel_kg_per_turn', 0.); A = np.pi*J['bore_m']**2/4
    F = cum(np.interp(Q['th'], J['fuel_theta'], J['fuel_rate'], left=0, right=0)*6*e['rpm']) if fuel else 0*t
    o['mass_cylinder_kg'] = float(abs(Q['m']-Q['m'][0]+cum(Q['m_seat'])+cum(Q['m_linerSide'])-F).max()); o['mass_all_kg'] = float(abs(Q['all']-Q['all'][0]+cum(Q['m_inlet'])+cum(Q['m_outlet'])-F).max()); o['mass_ports_two_sides_kg'] = float(abs(cum(Q['m_linerSide'])+cum(Q['m_portFace'])).max())
    import check_joints; o['joints'] = check_joints.joints(J, Q); o['joints_120_to_192_5'] = check_joints.joints(J, Q, 192.507)      # the second is the window on which the meshes are compared first
    E = Q['all_h']+Q['all_K']-Q['all_p']; wall = sum(Q['wall'].values()); work = np.r_[0, np.cumsum(.5*(Q['p'][1:]+Q['p'][:-1])*A*np.diff(Q['down']))]; res = E-E[0]+cum(Q['out_h']+Q['out_K'])+cum(Q['in_h']+Q['in_K'])-cum(wall)-F*J.get('LHV', 0)+work
    if 'known_at' in Q: res = np.interp(Q['known_at'], t, res)               # old record: the energy content is known only at the stored moments, so the balance is taken there and nowhere between or after
    turn = fuel*J.get('LHV', 0) or float(abs(E).max()); o.update(energy_all_kJ=float(res[-1]/1e3), energy_all_worst_kJ=float(res[abs(res).argmax()]/1e3), energy_share=float(res[-1]/turn), energy_reference_kJ=float(turn/1e3), wall_kJ={k: float(cum(v)[-1]/1e3) for k, v in Q['wall'].items()}, work_kJ=float(work[-1]/1e3)); return o, F
def swirl(R, th, f):
    """turning of the gas about the axis over engine speed (solid body of the same moment of momentum), and the same in ten slices from piston to cover"""
    c, v = R.cells(th); u = R.get('U', f); p, T = R.get('p', f), R.get('T', f); m = p/(287*T)*v; r2 = c[:, 0]**2+c[:, 1]**2; L = m*(c[:, 0]*u[:, 1]-c[:, 1]*u[:, 0]); w = 2*np.pi*R.e['rpm']/60; z = c[:, 2]; s = np.clip(((z-z.min())/np.ptp(z)*10).astype(int), 0, 9)
    return float(L.sum()/(m*r2).sum()/w), (np.bincount(s, L, 10)/np.bincount(s, m*r2, 10)/w).round(3).tolist()
def grid(R, th, f, n, nz, bore):
    """values on points fixed to the cylinder: x, y over the bore, height as share from piston crown to the lowest metal above"""
    c, v = R.cells(th); g = (np.arange(n)+.5)/n*2-1; X, Y = np.meshgrid(g, g, indexing='ij'); ins = np.hypot(X, Y) < .995; P2 = np.c_[X[ins], Y[ins]]*bore/2; p = R.prof; q = np.hypot(*P2.T)*1000; lo = (np.interp(q, p['rc'], p['zc'])/1000)-down(th, R.e['r'], R.e['l']); top = np.interp(q, p['ru'][::-1], p['zu'][::-1]); L = R.lift(th)*1000; ve = p['rv'][-1]
    hi = np.where(q < ve, np.interp(q, p['rv'], p['zv'])-L, top)/1000; s = (np.arange(nz)+.5)/nz; P = np.stack([np.repeat(P2[:, :1], nz, 1), np.repeat(P2[:, 1:], nz, 1), lo[:, None]+(hi-lo)[:, None]*s], -1).reshape(-1, 3)
    # nearest cells, measured with the height squeezed as the mesh is (cells flatten when the piston is up)
    k = max((hi-lo).mean(), .05)/2.; S = np.array([1, 1, 1/max(k, .02)]); h, i = cKDTree(c*S).query(P*S, k=6, workers=-1); w = 1/np.maximum(h, 1e-5)**2; w /= w.sum(1, keepdims=True); val = lambda a: (a[i]*(w if a.ndim == 1 else w[..., None])).sum(1)
    return ins, val(R.get('U', f)), val(R.get('T', f)), val(R.get('airN', f))
def main():
    a = argparse.ArgumentParser(); a.add_argument('dir'); a.add_argument('--name'); a.add_argument('--from', type=float, dest='a'); a.add_argument('--to', type=float, help='leave out what comes after this crank angle'); a.add_argument('--view', action='store_true'); a = a.parse_args(); D = os.path.abspath(a.dir); R = Run(D); J, Q = series.load(D)
    if a.to: ok = Q['th'] <= a.to+1e-6; Q = {k: (v if k == 'wall' or len(v) != len(ok) else v[ok]) for k, v in Q.items()}; Q['wall'] = {k: v[ok] for k, v in Q['wall'].items()}
    e = J['engine']; name = a.name or J['mesh']; os.makedirs(HERE+'/result', exist_ok=True)
    bal, F = balance(J, Q); end = Q['th'][-1]; a0 = a.a if a.a is not None else max(e['th0'], end-360); th = np.arange(np.ceil(a0), end+.01, 1.); at = lambda y: np.interp(th, Q['th'], y); cum = lambda y: series.cum(Q['t'], y); i0 = lambda y: at(cum(y))-at(cum(y))[0]
    o = dict(mesh=name, cells=J['cells'], cells_cylinder=J['cylinder'][1], steps=len(Q['t']), turbulence=json.load(open(D+'/bc.json'))['turb'], friction_corrected=os.path.exists(D+'/corrected.txt'), balance=bal, theta=th.tolist(), p_bar=(at(Q['p'])/1e5).round(4).tolist(), mass_kg=at(Q['m']).round(5).tolist(), new_air_kg=at(Q['airN']).round(5).tolist(), products_kg=at(Q['prod']).round(5).tolist(), T_mean_K=None, T_max_K=at(Q['Tmax']).round(1).tolist(), lift_mm=[round(R.lift(x)*1000, 2) for x in th], piston_down_mm=(at(Q['down'])*1000).round(1).tolist(), port_flow_kg_s=(-at(Q['m_linerSide'])).round(3).tolist(), seat_flow_kg_s=at(Q['m_seat']).round(3).tolist(), wall_heat_kW=(at(sum(v for k, v in Q['wall'].items() if k in ('crown', 'valve', 'linerWall', 'linerUp', 'coverWall', 'seatIn')))/1e3).round(1).tolist())
    # shares at exhaust closing, new air counted from the start of the turn
    c = e['seat_shut']+360*np.floor((a0-e['evo'])/360+1e-6)
    if c < end:
        g = lambda y: float(np.interp(c, Q['th'], y)-np.interp(a0, Q['th'], y)); new = float(np.interp(c, Q['th'], Q['airN'])); m = float(np.interp(c, Q['th'], Q['m'])); inn = -g(cum(Q['port_airN'])); o['scavenging'] = dict(at_deg=float(c), trapped_kg=m, new_air_trapped_kg=new, new_air_delivered_kg=float(inn), scavenging_efficiency=new/m, trapping_efficiency=new/inn, delivery_ratio=inn/m, products_left_kg=float(np.interp(c, Q['th'], Q['prod']))); J_ = o['balance']['joints']; o['scavenging']['error_from_mass_lost_at_the_joints_kg'] = round((abs(J_['ports']['lost_g'])+abs(J_['cage']['lost_g']))/1000, 4)
    import digest; fr = [(t, f) for t, f in digest.make(D) if a0-1e-6 <= R.theta(t) <= end+1e-3]; g_ = lambda f, k: np.load(f)[k]; sw = [(R.theta(t), float(g_(f, 'swirl')), g_(f, 'slices').tolist()) for t, f in fr]; o['swirl_theta'] = [round(x[0], 2) for x in sw]; o['swirl'] = [round(x[1], 4) for x in sw]; o['swirl_slices'] = [x[2] for x in sw]; json.dump(o, open(f'{HERE}/result/{name}.json', 'w')); print(json.dumps({k: o[k] for k in ('mesh', 'cells', 'steps', 'balance', 'scavenging') if k in o}, indent=1))
    if not a.view: return
    R.prof = {k: v.copy() for k, v in np.load(HERE+'/case/engine/profile.npz').items()}; os.makedirs(HERE+'/view', exist_ok=True); T = np.array([R.theta(t) for t, _ in fr]); mod = ((e['th0']-0) % 360)
    for fn, n, nz, step in (('cycle', 24, 32, 3.), ('cycle_small', 14, 20, 6.)):
        want = np.arange(0, 360, step); B = []; ins = None; Tk = T % 360; umax = 0
        def one(x):                                                            # between two stored moments: linear mixing of the values at the same cylinder-fixed place
            d = (T-(x if x >= T[0] else x+360*np.ceil((T[0]-x)/360))); i = max(int(np.searchsorted(d, 1e-6))-1, 0); j = min(i+1, len(T)-1); w = 0 if j == i else np.clip(-d[i]/(T[j]-T[i]), 0, 1); return i, j, w
        memo = {}
        def G(i):
            if i not in memo: memo[i] = [g_(fr[i][1], f'{k}{n}') for k in ('ins', 'U', 'T', 'Y')]
            return memo[i]
        V = []
        for x in want: i, j, w = one(x); A, C = G(i), G(j); ins = A[0]; V.append([(1-w)*p+w*q for p, q in zip(A[1:], C[1:])]); [memo.pop(k) for k in list(memo) if k < i]
        U = np.array([v[0] for v in V]); Te = np.array([v[1] for v in V]); Y = np.array([v[2] for v in V]); us = np.maximum(abs(U).max((1, 2)), 1.); tl, th_ = 280., float(np.ceil(Te.max()/50)*50); s8 = np.round(U/us[:, None, None]*127).astype(np.int8); t8 = np.round(255*np.log(np.maximum(Te, tl)/tl)/np.log(th_/tl)).astype(np.uint8); y8 = np.round(255*np.clip(Y, 0, 1)).astype(np.uint8); N = s8.shape[1]
        with open(f'{HERE}/view/{fn}.bin', 'wb') as f:
            for k in range(len(want)): f.write(s8[k].T.tobytes()); f.write(t8[k].tobytes()); f.write(y8[k].tobytes())
        H = dict(what='computed gas flow in one cylinder over one turn, full load; three-dimensional, moving piston and valve; see flow/README.md', known_error='about 1 % of the air is lost at two joints of the mesh; not corrected', mass_lost_at_the_joints=o['balance']['joints'], mesh=name, frame='workshop frame of dense/layout.py: x to the exhaust side, y along the shaft from the free end, z up. It is the mirror image of the real engine: convert with dense/real.py, and turn the sign of vy, which turns the sense of swirl', crank_deg=want.tolist(), crank_zero='piston at top', grid=[n, n, nz], bore_m=J['bore_m'], points=int(N), columns=[[int(p), int(q)] for p, q in np.argwhere(ins)],
                 place='column (i, j): x = ((i+.5)/n*2-1)*bore/2, y likewise from j; level k: height from the piston crown at that radius to the metal above it (valve face or cover) at share (k+.5)/nz; crown_z and top_z give both heights per moment and column radius', layout='for each moment: int8 vx[points], int8 vy, int8 vz, uint8 T, uint8 new_air; points run over columns, then levels', velocity_m_s='value/127*velocity_scale[moment]', velocity_scale=us.round(3).tolist(), temperature_K=f'{tl}*({th_}/{tl})**(value/255)', temperature_range=[tl, th_], new_air='value/255 = mass share of air that came through the ports in this turn',
                 radius_mm=np.linspace(0, 480, 25).round(1).tolist(), curves={k: np.interp(want+360*np.ceil((a0-want)/360), th, np.array(o[k], float)).round(4).tolist() for k in ('p_bar', 'mass_kg', 'new_air_kg', 'products_kg', 'lift_mm', 'piston_down_mm', 'port_flow_kg_s', 'seat_flow_kg_s', 'wall_heat_kW')}, swirl=np.interp(want+360*np.ceil((a0-want)/360), o['swirl_theta'], o['swirl']).round(4).tolist(), scavenging=o.get('scavenging'))
        r = np.array(H['radius_mm']); p = R.prof; H['crown_z_mm_at_top_dead_centre'] = np.interp(r, p['rc'], p['zc']).round(1).tolist(); H['cover_z_mm'] = np.where(r < p['rv'][-1], np.interp(r, p['rv'], p['zv']), np.interp(r, p['ru'][::-1], p['zu'][::-1])).round(1).tolist(); H['top_note'] = f'inside radius {p["rv"][-1]:.0f} mm the metal above is the valve: take lift_mm off'; json.dump(H, open(f'{HERE}/view/{fn}.json', 'w'), separators=(',', ':')); print(fn, os.path.getsize(f'{HERE}/view/{fn}.bin'), 'bytes')
if __name__ == '__main__': main()
