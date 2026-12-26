"""The 14-cylinder RT-flex96C-B: find crank angles that reproduce the maker's Table 5.1 (free forces, moments, H and X guide moments).
Per-cylinder harmonics come from the 6- to 11-cylinder columns of the same table, with the orders found by infer_firing.py.
Magnitudes cannot tell a set from its mirror image end for end, nor from its reverse: four readings of every solution are the same."""
import json, csv, os, sys, math
import numpy as np
from scipy.optimize import least_squares
D = os.path.dirname(os.path.abspath(__file__)); R = D+'/../..'
E = {k: v.get('value') for k, v in json.load(open(R+'/params/engine.json')).items() if isinstance(v, dict)}
T = {}
for row in csv.reader(l for l in open(R+'/validation/data/rtflex96c_external_moments.csv') if l[0] != '#'):
    if row[0] == 'quantity': cyl = [int(x) for x in row[1:]]
    else: T[row[0]] = dict(zip(cyl, map(float, row[1:])))
I = json.load(open(D+'/inferred.json')); pit, bay = E['cyl_pitch']/1000, E['gear_bay_length']/1000
def ys(N, gap):
    y = np.arange(N)*pit + (np.arange(N) >= gap)*bay*(gap > 0); return y-y.mean()
def S(o, y, k):
    p = np.empty(len(o)); p[np.array(o)-1] = np.arange(len(o)); return abs(np.sum(y*np.exp(-2j*np.pi*k*p/len(o))))
O = {6: ([1, 5, 3, 4, 2, 6], 0), **{int(n): ([int(x) for x in v[0][2].split('-')], v[0][1]) for n, v in I['orders'].items() if n != '12'}}
F2 = T['M2V'][6]/S(*[O[6][0], ys(6, 0)], 2); F4 = T['M4V'][7]/S(O[7][0], ys(7, 0), 4); F1 = T['M1V'][9]/S(O[9][0], ys(9, O[9][1]), 1)
G = {}
for k in range(1, 13):                       # best-conditioned column for each order; spread shows consistency
    c = [(S(o, ys(n, g), k), n) for n, (o, g) in O.items()]; v = [(T[f'MLX{k}'][n]/s, s, n) for s, n in c if s > 3 and T[f'MLX{k}'][n] > 20]
    if v: G[k] = sum(a*s for a, s, _ in v)/sum(s for _, s, _ in v); print(k, 'N_k %.2f kN' % G[k], {n: round(a, 2) for a, s, n in v})
Hc = {k: T[f'MLH{k}'][k]/k for k in range(6, 13)}
print('F1 %.0f F2 %.0f F4 %.1f kN; H per cyl' % (F1, F2, F4), {k: round(v, 1) for k, v in Hc.items()})
y = ys(14, 7)
C = [(1, 1, T['F1V'][14]/F1, .6/F1), (2, 1, T['F2V'][14]/F2, .6/F2), (4, 1, T['F4V'][14]/F4, .8/F4), (1, 0, T['M1V'][14]/F1, 2/F1), (2, 0, T['M2V'][14]/F2, 2/F2), (4, 0, T['M4V'][14]/F4, 3/F4)]
C += [(k, 1, T[f'MLH{k}'][14]/Hc[k], (.7+.01*T[f'MLH{k}'][14])/Hc[k]) for k in Hc]
C += [(k, 0, T[f'MLX{k}'][14]/G[k], (1+.01*T[f'MLX{k}'][14])/G[k]) for k in G]
ka = np.array([c[0] for c in C]); one = np.array([c[1] for c in C]); tg = np.array([c[2] for c in C]); sg = np.array([c[3] for c in C]); W = np.where(one[:, None] == 1, 1., y[None, :])
def res(phi, s=sg): return (np.abs((W*np.exp(-1j*ka[:, None]*phi)).sum(1))-tg)/s
if __name__ == '__main__':
    seed = int(sys.argv[1]) if len(sys.argv) > 1 else 0; rng = np.random.default_rng(seed); import time; t0 = time.time(); found = []
    s1 = np.where(one == 1, .35, 0)+np.where(one == 0, np.maximum(1.2, .06*tg), 0)      # soft targets while the order is searched
    slot = np.arange(14)*2*np.pi/14
    while time.time()-t0 < float(sys.argv[2] if len(sys.argv) > 2 else 50):
        psi = rng.uniform(0, 2*np.pi); base = slot+.052*np.cos(4*slot+psi); M = np.exp(-1j*np.outer(ka, base)); p = rng.permutation(14)
        f = lambda p: float((((np.abs((W*M[:, p]).sum(1))-tg)/s1)**2).sum()); e = f(p); t = 40.
        for i in range(2500):
            t *= .9965; a, b = rng.integers(0, 14, 2); q = p.copy(); q[[a, b]] = q[[b, a]]; d = f(q)
            if d < e or rng.random() < math.exp((e-d)/max(t, 1e-2)): p, e = q, d
        if e > 60: continue
        x = base[p]
        for s in (s1/3, s1/10+sg, sg*3, sg): x = least_squares(lambda v: res(v, s), x, max_nfev=60).x
        c = float((res(x)**2).sum()); x = np.degrees(x-x[0]) % 360; found.append((c, x)); 
    found.sort(key=lambda f: f[0]); seen = []
    for c, x in found:
        k = '-'.join(map(str, np.argsort(x)+1))
        if k not in seen: seen.append(k); print('%.1f' % c, k, np.round(x, 2).tolist())
        if len(seen) > 5: break
    print(len(found), 'refined')
