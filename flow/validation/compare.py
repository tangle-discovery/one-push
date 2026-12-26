"""The experiment against the runs:  python3 flow/validation/compare.py RUNDIR[:name] ...  -> flow/validation/result.json (and prints the misses, worst first)
Measured: pressure in cylinder; axial and tangential velocity averaged over a 50 x 50 mm sheet at radius 195 mm whose upper edge is level with the bottom of the open valve. The paper does not say at which angle round the bore the sheet stood, so the run gives the
mean over all angles, and the smallest and largest of twelve sheets 30 degrees apart. Tangential is counted positive in the sense the ports drive it."""
import sys, os, json, numpy as np; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from fields import Run; from case import HERE; import series, digest
from scipy.spatial import cKDTree
def sheet(R, d, th, ztop, r0=.195, a=.05, m=6):
    c, v = R.cells(th); u = R.get('U', d); T = cKDTree(c); s = (np.arange(m)+.5)/m*a; Z, Y = np.meshgrid(ztop-s, s-a/2, indexing='ij'); out = []
    for q in np.radians(np.arange(0, 360, 30)):
        P = np.stack([r0*np.cos(q)-Y*np.sin(q), r0*np.sin(q)+Y*np.cos(q), Z], -1).reshape(-1, 3); h, i = T.query(P, k=6); w = 1/np.maximum(h, 1e-6)**2; w /= w.sum(1, keepdims=True); U = (u[i]*w[..., None]).sum(1); out.append((U[:, 2].mean(), (-U[:, 0]*np.sin(q)+U[:, 1]*np.cos(q)).mean()))
    return np.array(out)
def main():
    X = json.load(open(HERE+'/validation/measured.json')); out = {}
    A = sys.argv[1:]; to = HERE+'/validation/result.json'
    if '--out' in A: k = A.index('--out'); to = A[k+1]; A = A[:k]+A[k+2:]
    for a in A:
        D, _, name = a.partition(':'); R = Run(D); J, Q = series.load(D); name = name or J['mesh']; zt = .083-R.e['Lmax']; rows = []; sgn = np.sign(1.)
        for t, d in digest.make(D):
            th = R.theta(t); s = np.load(d)['sheet']; rows.append([th, s[:, 0].mean(), s[:, 0].min(), s[:, 0].max(), s[:, 1].mean(), s[:, 1].min(), s[:, 1].max()])
        first = HERE+f'/result/{name}.first.t50.json'; F1 = json.load(open(first))[name] if os.path.exists(first) else None      # a first piece whose records stayed on another machine: its curves are joined on
        if F1: rows = [[th, *a, *b] for th, a, b in zip(F1['theta'], F1['axial'], F1['tangential']) if th < rows[0][0]-.01]+rows
        W = np.array(rows); o = out[name] = dict(cells=J['cells'], friction_corrected=os.path.exists(D+'/corrected.txt'), theta=W[:, 0].round(2).tolist(), axial=W[:, 1:4].round(2).tolist(), tangential=W[:, 4:7].round(2).tolist()); g = np.arange(np.ceil(Q['th'][0]-.01), Q['th'][-1], 1.); P1 = [(a, b) for a, b in zip(F1['p_theta'], F1['p_cyl_bar']) if a < g[0]] if F1 else []; o['p_theta'] = [a for a, _ in P1]+g.tolist(); o['p_cyl_bar'] = [b for _, b in P1]+np.interp(g, Q['th'], Q['p']/1e5).round(4).tolist(); PT, PP = (np.array(o['p_theta']), np.array(o['p_cyl_bar'])) if F1 else (Q['th'], Q['p']/1e5)
        cum = series.cum; t = Q['t']; o['mass_error_first_part_kg'] = F1 and F1['mass_error_kg']; o['mass_error_kg'] = float((Q['m']-Q['m'][0]+cum(t, Q['m_seat'])+cum(t, Q['m_linerSide']))[-1]); o['mass_start_kg'] = float(Q['m'][0]); o['new_air_left_kg'] = float(Q['airN'][-1]); o['mass_left_kg'] = float(Q['m'][-1]); o['new_air_in_kg'] = float(-cum(t, Q['port_airN'])[-1]); M = {}
        for k, s, c in (('axial', X['axial_m_s'], 1), ('tangential', X['tangential_m_s'], 4)):
            q = np.array([[r[0], r[1]] for r in s if r[0] >= 130 and r[0] <= W[-1, 0]]).reshape(-1, 2); v = np.interp(q[:, 0], W[:, 0], W[:, c]); M[k] = dict(theta=q[:, 0].tolist(), measured=q[:, 1].tolist(), run=v.round(2).tolist(), rms=float(np.sqrt(((v-q[:, 1])**2).mean())), worst=float(abs(v-q[:, 1]).max()), at=float(q[abs(v-q[:, 1]).argmax(), 0])) if len(q) else {}
        q0 = np.array(X["p_cyl_bar"]); q0 = q0[q0[:, 0] <= Q['th'][-1]]
        for key, q in (('pressure_bar', q0[q0[:, 0] > 147.5]), ('pressure_fitted_part_bar', np.concatenate([np.array(X['p_cyl_start_bar']), q0[q0[:, 0] <= 147.5]]))):   # up to 147 degrees the opening time was fitted to it
            if len(q) and Q['th'][-1] > 147.5: v = np.interp(q[:, 0], PT, PP); M[key] = dict(rms=float(np.sqrt(((v-q[:, 1])**2).mean())), worst=float((v-q[:, 1])[abs(v-q[:, 1]).argmax()]), at=float(q[abs(v-q[:, 1]).argmax(), 0]))
        o['miss'] = M; print(name, 'to', round(W[-1, 0], 1), json.dumps({k: {a: (round(b, 3) if isinstance(b, float) else b) for a, b in v.items()} for k, v in M.items()}))
    json.dump(out, open(to, 'w'))
if __name__ == '__main__': main()
