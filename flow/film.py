"""The solved fields on one fixed grid, one file a picture, for the film of the flow:  python3 flow/film.py RUNDIR OUTDIR [--step 1.5] [--grid 12] [--part K/N]
OUTDIR/DEG.npz (DEG = degrees after top dead centre): T [K], U [m/s, 3], fresh [share of new air], all half precision, NaN where there is no gas; OUTDIR/grid.json: lo, step, n (millimetres, workshop frame, cylinder axis x = y = 0) and what was solved.
Between two stored moments the values are mixed at the same place of the moving mesh, so the piston and the valve stand where they belong in every picture."""
import sys, os, json, argparse, numpy as np
from scipy.spatial import cKDTree
from case import HERE, down
from fields import Run
def inside(stl, lo, h, n):
    """points of the grid inside a closed surface: along every upright line, between odd and even crossings"""
    t = np.array([l.split()[1:] for l in open(stl) if l.startswith('vertex')], float).reshape(-1, 3, 3); t = t*(1000. if abs(t).max() < 50 else 1.); eps = np.array([1.37e-4, 2.11e-4]); G = np.zeros(n, np.int16)
    a, b, c = t[:, 0], t[:, 1], t[:, 2]; d = (b[:, 0]-a[:, 0])*(c[:, 1]-a[:, 1])-(b[:, 1]-a[:, 1])*(c[:, 0]-a[:, 0])
    for i in np.where(abs(d) > 1e-9)[0]:
        p = t[i]; l = np.maximum(np.ceil((p[:, :2].min(0)-lo[:2]-eps)/h), 0).astype(int); u = np.minimum(np.floor((p[:, :2].max(0)-lo[:2]-eps)/h), np.array(n[:2])-1).astype(int)
        if (u < l).any(): continue
        X, Y = np.meshgrid(np.arange(l[0], u[0]+1), np.arange(l[1], u[1]+1), indexing='ij'); x = X*h+lo[0]+eps[0]; y = Y*h+lo[1]+eps[1]; s = ((x-p[0, 0])*(p[2, 1]-p[0, 1])-(y-p[0, 1])*(p[2, 0]-p[0, 0]))/d[i]; r = ((p[1, 0]-p[0, 0])*(y-p[0, 1])-(p[1, 1]-p[0, 1])*(x-p[0, 0]))/d[i]; q = (s >= 0) & (r >= 0) & (s+r <= 1)
        if not q.any(): continue
        z = p[0, 2]+s[q]*(p[1, 2]-p[0, 2])+r[q]*(p[2, 2]-p[0, 2]); k = np.clip(np.ceil((z-lo[2])/h), 0, n[2]).astype(int); ok = k < n[2]; np.add.at(G, (X[q][ok], Y[q][ok], k[ok]), 1 if d[i] < 0 else -1)
    return np.cumsum(G, 2) > 0
def main():
    a = argparse.ArgumentParser(); a.add_argument('dir'); a.add_argument('out'); a.add_argument('--step', type=float, default=1.5); a.add_argument('--grid', type=float, default=12.); a.add_argument('--part', default='0/1'); a = a.parse_args(); R = Run(os.path.abspath(a.dir)); J, e = R.J, R.e; os.makedirs(a.out, exist_ok=True); h = a.grid; K, M = map(int, a.part.split('/'))
    lo = np.array([-1020., -804., 5030.]); hi = np.array([1176., 804., 10320.]); n = tuple(np.ceil((hi-lo)/h).astype(int)+1); gx, gy, gz = (lo[i]+h*np.arange(n[i]) for i in range(3)); rr = np.hypot(*np.meshgrid(gx, gy, indexing='ij')); prof = np.load(HERE+'/case/engine/profile.npz')
    if K == 0: json.dump(dict(lo=lo.tolist(), step=h, n=[int(x) for x in n], unit='mm', order='array[ix, iy, iz], point = lo + step*index', frame='workshop frame (mirror image of the real engine, see dense/real.py); cylinder axis x = y = 0', what=f'one cylinder, full load, {J["cells"]} cells ({J["mesh"]} mesh), three-dimensional, moving piston and valve; see flow/README.md', arrays='T [K], U [m/s, 3], fresh [share of new air of this turn], float16, NaN = no gas'), open(a.out+'/grid.json', 'w'), indent=1)
    X = np.load(R.D+'/mesh/groups.npz')['X']*1000; fixed = []
    for zone, stl in (('scavengeSpace', 'scav'), ('upperCage', 'exhaust')):
        G = inside(f'{HERE}/case/engine/{stl}.stl', lo, h, n); s = slice(*J[zone]); P = np.argwhere(G); d, i = cKDTree(X[s]).query(P*h+lo, k=4, workers=-1); w = 1/np.maximum(d, 1e-3)**2; fixed.append((tuple(P.T), i+J[zone][0], w/w.sum(1, keepdims=True))); print(zone, len(P), 'points', flush=True)
    b = np.load(R.D+'/block.npz')['cells']; import case, mesher; T = np.array([R.theta(t) for t, _ in R.times]); end = T[-1]; memo = {}
    def st(i):
        if i not in memo: memo[i] = {k: v.astype(np.float32) for k, v in np.load(R.times[i][1]).items() if k in ('T', 'U', 'airN')}
        return memo[i]
    for j, deg in enumerate(np.arange(0, 360, a.step)):
        if j % M != K: continue
        th = deg+360*np.floor((end-deg+1e-6)/360); i = min(max(int(np.searchsorted(T, th+1e-6))-1, 0), len(T)-2); f = float(np.clip((th-T[i])/(T[i+1]-T[i]), 0, 1)); [memo.pop(k) for k in list(memo) if k < i]; A, B = st(i), st(i+1); F = {k: (1-f)*A[k]+f*B[k] for k in A}
        L = R.lift(th)*1000; s = down(th, e['r'], e['l'])*1000; p = prof; cr = np.interp(rr, p['rc'], p['zc'])-s; top = np.where(rr < p['rv'][-1], 1e9, np.interp(rr, p['ru'][::-1], p['zu'][::-1])); vf = np.where(rr < p['rv'][-1], np.interp(rr, p['rv'], p['zv'])-L, 1e9)
        z = gz[None, None, :]; cyl = (rr[..., None] < 480) & (z > cr[..., None]) & (z < np.minimum(top, vf)[..., None])
        # past the valve: above its back, inside the seat bore, below the joint to the upper cage
        rb = np.interp(gz, p['zb']-L, p['rb'], left=1e9); wall = np.where(gz < p['zu'][-1]+2, np.interp(gz, p['zu'][np.argsort(p['zu'])], p['ru'][np.argsort(p['zu'])]), np.interp(gz, p['zw'], p['rw'])); past = (rr[..., None] > rb) & (rr[..., None] < wall) & (gz > p['zv'][-1]-L) & (gz < p['zif']) & (rr[..., None] < 480) & (gz > 8600-L); g = cyl | past
        c = case.place(R.m, R.lift(th), s/1000)[b].mean(1)*1000; P = np.argwhere(g); sq = np.array([1, 1, 1/np.clip(s/1300., .08, 1.)]); d, i4 = cKDTree(c*sq).query((P*h+lo)*sq, k=4, workers=-1); w = 1/np.maximum(d, 1e-3)**2; w /= w.sum(1, keepdims=True); O = dict(T=np.full(n, np.nan, np.float16), U=np.full(n+(3,), np.nan, np.float16), fresh=np.full(n, np.nan, np.float16))
        for P_, i_, w_ in fixed+[(tuple(P.T), i4, w)]:
            O['T'][P_] = np.round((F['T'][i_]*w_).sum(1), 0); O['fresh'][P_] = np.round(np.clip((F['airN'][i_]*w_).sum(1), 0, 1), 3); O['U'][P_] = np.round((F['U'][i_]*w_[..., None]).sum(1), 1)
        np.savez_compressed(f'{a.out}/{deg:05.1f}.npz', **O); print(f'{deg:05.1f}', len(P), 'points in the cylinder', flush=True)
if __name__ == '__main__': main()
