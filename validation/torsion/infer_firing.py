"""Read the maker's moment table backwards (RTA96C installation manual, Table D2, 6-12 cylinders).
1. Six cylinders, order 1-5-3-4-2-6 (assumed): M4V/M2V depends on crank radius / rod length only -> rod length; M2V -> reciprocating mass.
2. Guide-force harmonics per cylinder from the H and X moments.
3. Seven to eleven cylinders: which firing order and which place for the 910 mm gear bay reproduce M1, M2, M4 and X moments?
Writes inferred.json. Needs numpy only."""
import json, csv, itertools, math, sys, os
import numpy as np
from math import pi
R = os.path.join(os.path.dirname(__file__), '../..')
E = {k: v.get('value') for k, v in json.load(open(R+'/params/engine.json')).items() if isinstance(v, dict)}
T = {}
for row in csv.reader(l for l in open(R+'/validation/data/rta96c_external_moments.csv') if l[0] != '#'):
    if row[0] == 'quantity': cyl = [int(x) for x in row[1:]]
    else: T[row[0]] = dict(zip(cyl, map(float, row[1:])))
r = E['stroke']/2000; w = E['rpm']*2*pi/60; pit = E['cyl_pitch']/1000; bay = E['gear_bay_length']/1000
def A(lam):                                    # harmonics of piston acceleration / (r w^2)
    n = 720; t = np.arange(n)*2*pi/n; x = r*(1-np.cos(t)) + r/lam*(1-np.sqrt(1-(lam*np.sin(t))**2))
    X = np.fft.rfft(x)*2/n; return [abs(X[k].real)*k*k/r for k in range(9)]
ratio = T['M4V'][6]/T['M2V'][6]; lo, hi = .3, .6
for _ in range(60):
    m = (lo+hi)/2; a = A(m); lo, hi = (m, hi) if a[4]/a[2] < ratio else (lo, m)
lam = m; a = A(lam)
def S(order, y, k):
    N = len(order); p = np.empty(N); p[np.array(order)-1] = np.arange(N); return abs(np.sum(y*np.exp(-2j*pi*k*p/N)))
y6 = (np.arange(6)-2.5)*pit; o6 = [1, 5, 3, 4, 2, 6]
F2 = T['M2V'][6]*1e3/S(o6, y6, 2); mrec = F2/(a[2]*r*w*w)
# at the measured rod length instead
a2 = A(r/(E['rod_length']/1000)); mrec2 = F2/(a2[2]*r*w*w)
out = dict(ratio_M4_M2=ratio, lam=lam, rod_length_mm=r/lam*1000, rod_length_err_mm=r/lam*1000*.5*.5/T['M4V'][6], m_rec=mrec, m_rec_at_measured_rod=mrec2, M4V6_predicted=T['M2V'][6]*a2[4]/a2[2])
print({k: round(float(v), 4) for k, v in out.items()})
g = {}                                          # guide force harmonics per cylinder, kN
for k in range(2, 15):
    s = S(o6, y6, k)
    if s > 1: g[k] = T[f'MLX{k}'][6]/s
h = {k: T[f'MLH{k}'][N]/N for N in cyl for k in range(6, 15) if N != 10 and T[f'MLH{k}'][N] > 0}   # kNm
print('guide N_k from 6-cyl X (kN):', {k: round(float(v), 1) for k, v in g.items()}); print('from H x 0.241:', {k: round(v*.241, 1) for k, v in h.items()})
g[7] = h[7]*.241; g[6] = h[6]*.241; g[12] = h[12]*.241; g[5] = None; g[11] = h[11]*.241
out['guide_harmonics_kN'] = {k: v for k, v in g.items() if v}; out['H_per_cyl_kNm'] = h
f1 = None
res = {}
def ys(N, gap):
    y = np.arange(N)*pit + (np.arange(N) >= gap)*bay*(gap > 0); return y - y.mean()
for N in [7, 8, 9]:
    best = []
    perms = np.array([(0,)+p for p in itertools.permutations(range(1, N))]); perms = perms[perms[:, 1] < perms[:, -1]] if False else perms   # position of cylinder j
    for gap in ([0] if N < 8 else range(3, N-2)):
        y = ys(N, gap); Z = {k: np.abs((np.exp(-2j*pi*k*perms/N)) @ y) for k in (1, 2, 3, 4, 7, 8, 9)}
        e = ((Z[2]*F2/1e3 - T['M2V'][N])/150)**2 + ((Z[4]*F2/1e3*a[4]/a[2] - T['M4V'][N])/20)**2
        for k in (2, 3, 4, 8, 9): e = e + ((Z[k]*g[k] - T[f'MLX{k}'][N])/(20+.1*T[f'MLX{k}'][N]))**2
        for i in np.argsort(e)[:2]:
            o = np.argsort(perms[i])+1; best.append((float(e[i]), gap, '-'.join(map(str, o)), float(T['M1V'][N]*1e3/Z[1][i]) if Z[1][i] > 1e-6 else None))
    best.sort(key=lambda b: b[0]); res[N] = best[:4]
    for b in best[:4]: print(N, 'misfit %.2f gap after %d order %s F1V/cyl %s kN' % (b[0], b[1], b[2], b[3] and round(b[3]/1e3, 1)))
out['orders'] = res
json.dump(out, open(os.path.join(os.path.dirname(__file__), 'inferred.json'), 'w'), indent=1)

# 4. Eleven and twelve cylinders by annealing (10! and 11! orders); gap places as published: 11 = 6+5, 12 = 6+6 (from the driving end)
rng = np.random.default_rng(3)
for N, gap in ((11, 5), (12, 6)):
    y = ys(N, gap); K = [1, 2, 3, 4, 7, 8, 9]; ph = {k: np.exp(-2j*pi*k*np.arange(N)/N) for k in K}
    c = {1: f1kN if (f1kN := res[7][0][3]/1e3) else 0, 2: F2/1e3, 4: F2/1e3*a[4]/a[2]}
    def cost(p):
        z = {k: abs(ph[k][p] @ y) for k in K}
        e = ((z[1]*c[1]-T['M1V'][N])/60)**2 + ((z[2]*c[2]-T['M2V'][N])/60)**2 + ((z[4]*c[4]-T['M4V'][N])/20)**2
        return e + sum(((z[k]*g[k]-T[f'MLX{k}'][N])/(20+.1*T[f'MLX{k}'][N]))**2 for k in (2, 3, 4, 7, 8, 9))
    best = (1e9, None)
    for start in range(40):
        p = np.r_[0, rng.permutation(np.arange(1, N))]; e = cost(p); t = 30.
        for i in range(6000):
            t *= .9985; i1, i2 = rng.integers(1, N, 2); q = p.copy(); q[[i1, i2]] = q[[i2, i1]]; d = cost(q)
            if d < e or rng.random() < math.exp((e-d)/max(t, 1e-3)): p, e = q, d
            if e < best[0]: best = (e, p.copy())
        if best[0] < .3: break
    o = '-'.join(map(str, np.argsort(best[1])+1)); res[N] = [(float(best[0]), gap, o, None)]; print(N, 'misfit %.2f order %s' % (best[0], o))
# 5. rod length again from every engine with both a second and a fourth order moment
rl = {6: out['rod_length_mm']}
for N in (7, 8, 9, 11, 12):
    o = [int(x) for x in res[N][0][2].split('-')]; y = ys(N, res[N][0][1])
    if T['M2V'][N] > 100 and S(o, y, 4) > .5: 
        q = (T['M4V'][N]/S(o, y, 4))/(T['M2V'][N]/S(o, y, 2)); lo, hi = .3, .6
        for _ in range(50):
            m = (lo+hi)/2; b = A(m); lo, hi = (m, hi) if b[4]/b[2] < q else (lo, m)
        rl[N] = r/m*1000
    chk = {('M2V', 2): F2/1e3, ('M4V', 4): F2/1e3*a[4]/a[2], ('M1V', 1): c[1], **{(f'MLX{k}', k): g[k] for k in (2, 3, 4, 7, 8, 9)}}
    print(N, 'table/recomputed', {n: (T[n][N], round(float(S(o, y, k)*v))) for (n, k), v in chk.items()})
print('rod length by engine (mm):', {k: round(v) for k, v in rl.items()}); out['rod_length_by_engine_mm'] = rl; out['F1V_net_per_cyl_kN'] = c[1]
json.dump(out, open(os.path.join(os.path.dirname(__file__), 'inferred.json'), 'w'), indent=1)
