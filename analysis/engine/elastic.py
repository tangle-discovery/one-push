"""Oil films between elastic steel: Reynolds' equation (finite volumes, Reynolds' condition where the film breaks) solved together with the give of the bearing's backing and of the journal, and with the bent shaft, by Newton's method. Same signs and places as oil.py.
Give of the steel: a ring held at its outside, solved wave by wave round (n) and along (m) with quadratic elements through its thickness (three-dimensional elasticity). One viscosity, no heating, oil always at hand.
   python analysis/engine/elastic.py      tests against published figures and against oil.py; writes elastic_tests.json"""
import os, sys, math, json, time
for q in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS'): os.environ[q] = '1'
import numpy as np
from concurrent.futures import ThreadPoolExecutor
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
def wave(a, b, k, n, E, nu, ne=24):
    """movement of the loaded face r = a along the push, per unit of pressure cos(n t) cos(k y). b > a: ring held at b. b < a: shaft with a small free hole b"""
    lam, G = E*nu/(1+nu)/(1-2*nu), E/2/(1+nu); s = np.linspace(0, 1, ne+1)**1.5; X = a+(b-a)*s; r = np.empty(2*ne+1); r[::2] = X; r[1::2] = (X[1:]+X[:-1])/2; N = 3*len(r); K = np.zeros((N, N)); g, w = np.polynomial.legendre.leggauss(4)
    for e in range(ne):
        x = r[2*e:2*e+3]; d = np.r_[6*e:6*e+9]
        for z, wt in zip(g, w):
            f = np.array([z*(z-1)/2, 1-z*z, z*(z+1)/2]); df = np.array([z-.5, -2*z, z+.5]); J = df@x; R = f@x; df = df/J; B = np.zeros((6, 9))
            B[0, 0::3] = df; B[1, 0::3] = f/R; B[1, 1::3] = n*f/R; B[2, 2::3] = k*f; B[3, 0::3] = -n*f/R; B[3, 1::3] = df-f/R; B[4, 2::3] = df; B[4, 0::3] = -k*f; B[5, 1::3] = -k*f; B[5, 2::3] = -n*f/R
            D = np.diag([2*G]*3+[G]*3); D[:3, :3] += lam; K[np.ix_(d, d)] += B.T@D@B*abs(J)*R*wt
    F = np.zeros(N); F[0] = a; free = np.arange(N-3 if b > a else N); K = K[np.ix_(free, free)]+(0 if b > a else 1e-9*np.trace(K)/N*np.eye(len(free))); return np.linalg.solve(K, F[free])[0]
def give(R, L, ring, ni, nj, E=206e9, nu=.3, shaft=True, scale=1., cross=1.):
    """matrix: metres the film grows at every place per Pa at every place. cross: only for reading a report as printed, weight of the terms that wave both ways"""
    y = (np.arange(nj)+.5)/nj; t = np.arange(ni)*2*np.pi/ni; C = np.zeros((ni, nj, nj)); n_ = min(ni//2, 40)
    for m in range(nj):
        c = np.cos(m*np.pi*y); q = np.outer(c, c)*(1 if m == 0 else 2)/nj
        for n in range(n_+1):
            k = m*np.pi/L; d = wave(R, R+ring, k, n, E, nu)+(wave(R, .05*R, k, n, 206e9, .3) if shaft and n != 1 else 0)       # n = 1 of the shaft is its bending: already in the bent shaft
            C += (cross if m and n else 1)*scale*d*(np.cos(n*t)*(1 if n in (0, ni/2) else 2)/ni)[:, None, None]*q
    i = (np.arange(ni)[:, None]-np.arange(ni)) % ni; return C[i].transpose(0, 2, 1, 3).reshape(ni*nj, ni*nj)
class Film:
    """one bearing"""
    def __init__(s, R, L, c, mu, ps, groove, C, ni, nj, off=0., across=None):       # off: middle of the film from the middle plane of the bearing; across: clearance at the sides (90, 270 degrees) of a bore that is an ellipse
        s.R, s.c, s.mu, s.ps, s.ni, s.nj, s.C = R, c, mu, ps, ni, nj, C; dp = 2*np.pi/ni; s.dx, s.dy = R*dp, L/nj; a = np.arange(ni)*dp; y = (np.arange(nj)+.5)*s.dy-L/2+off; s.y = y; s.g = groove.ravel()
        G = lambda a: -np.stack([np.repeat(np.sin(a), nj), np.repeat(np.cos(a), nj), np.outer(np.sin(a), y).ravel(), np.outer(np.cos(a), y).ravel()], 1)
        s.c, s.cc = (c, c) if across is None else [np.repeat(c*np.cos(q)**2+across*np.sin(q)**2, nj) for q in (a, a+dp/2)]; s.G, s.Gc = G(a), G(a+dp/2); n = np.arange(ni*nj); s.ip, s.im = (n+nj) % (ni*nj), (n-nj) % (ni*nj); j = n % nj; s.up = np.where(j < nj-1, n+1, n); s.dn = np.where(j > 0, n-1, n); s.end = ((j == 0)|(j == nj-1))*(2. if nj == 1 else 1.); s.hasu, s.hasd = j < nj-1, j > 0; s.w = s.dx*s.dy; s.Cc = (C+C[s.ip])/2; s.p = np.zeros(ni*nj); s.ends = np.array([-L/2, L/2]); s.sc = np.c_[np.sin(a), np.cos(a)]
    def film(s, e, p): return s.c+s.G@e+s.C@p, s.cc+s.Gc@e+s.Cc@p
    def step(s, e, p, U, old, dt):
        """residual and Newton matrices at (p, e): the change of p is a - B de"""
        h, hc = s.film(e, p); low = 2e-8; h1, h2 = np.maximum(h, low), np.maximum(hc, low); k = 12*s.mu; q = s.dy/s.dx/k; z = s.dx/s.dy/k; ip, im, up, dn = s.ip, s.im, s.up, s.dn; n = len(p); r_ = np.arange(n)
        ge = h2**3*q; hu, hd = (h1+h1[up])/2, (h1+h1[dn])/2; gu, gd = hu**3*z*s.hasu, hd**3*z*s.hasd; gn = 2*h1**3*z*s.end
        diag = ge+ge[im]+gu+gd+gn; sq = 0. if dt is None else s.w/dt; F = ge*(p-p[ip])+ge[im]*(p-p[im])+gu*(p-p[up])+gd*(p-p[dn])+gn*p+U/2*(hc-hc[im])*s.dy+(0 if dt is None else sq*(h-old))
        ae = 3*ge/h2*(p-p[ip])*(hc > low)+U/2*s.dy; am = 3*ge[im]/h2[im]*(p-p[im])*(hc[im] > low)-U/2*s.dy; au, ad = 1.5*gu/hu*(p-p[up]), 1.5*gd/hd*(p-p[dn]); a0 = 6*h1**2*z*s.end*p+sq+au+ad
        J = ae[:, None]*s.Cc+am[:, None]*s.Cc[im]+a0[:, None]*s.C+au[:, None]*s.C[up]+ad[:, None]*s.C[dn]; J[r_, r_] += diag; J[r_, ip] -= ge; J[r_, im] -= ge[im]; J[r_, up] -= gu; J[r_, dn] -= gd
        B = ae[:, None]*s.Gc+am[:, None]*s.Gc[im]+a0[:, None]*s.G+au[:, None]*s.G[up]+ad[:, None]*s.G[dn]
        cav = (p-F/diag <= 0)&~s.g; fix = cav|s.g; J[fix] = 0; J[fix, r_[fix]] = 1; F = np.where(s.g, p-s.ps, np.where(cav, p, F)); B[fix] = 0; sc = 1/np.where(fix, 1, diag); X = np.linalg.solve(J*sc[:, None], np.c_[-F, B]*sc[:, None]); return X[:, 0], X[:, 1:], h
def newton(films, E, P, U, old, dt, K, X, pool, most=25, fixed=False):
    nb = len(films); E = E.copy(); P = [p.copy() for p in P]
    for it in range(most):
        S = list(pool.map(lambda b: films[b].step(E[b], P[b], U[b], old[b], dt), range(nb)))
        if fixed: dE = np.zeros((nb, 4))
        else:
            A = K.copy(); r = X-K@E.ravel()
            for b, f in enumerate(films): i = slice(4*b, 4*b+4); r[i] += f.w*(f.G.T@(P[b]+S[b][0])); A[i, i] += f.w*(f.G.T@S[b][1])                 # force on the journal = sum p w G
            dE = np.linalg.solve(A, r).reshape(nb, 4)
        dP = [S[b][0]-S[b][1]@dE[b] for b in range(nb)]; g = 1.
        for b, f in enumerate(films):                                              # no step may take away more than most of a film
            d = f.G@dE[b]+f.C@dP[b]; h = np.maximum(S[b][2], 2e-8); m = (-d/h).max(); g = min(g, .8/max(m, .8))
        E += g*dE; P = [p+g*d for p, d in zip(P, dP)]; mis = max(np.abs(d).max()/(p.max()+1e5) for d, p in zip(dP, P))
        if g == 1. and mis < 1e-3 and np.abs(dE).max() < 2e-8: return E, P, True, it+1
    return E, P, False, most
def march(films, X, U, K, w, E0, turns=2, sub=4, P0=None, say=None, pool=None):
    """as oil.march; sub steps to every step of the loads, halved where Newton's method does not settle"""
    n, nb = len(X), len(films); pool = pool or ThreadPoolExecutor(min(nb, int(os.environ.get('FARM_CPUS', 2)))); E = E0.copy(); P = [f.p.copy() for f in films] if P0 is None else P0; hold = [f.film(E[b], P[b])[0] for b, f in enumerate(films)]; out = dict(orbit=np.zeros((n, nb, 4)), film=np.zeros((n, nb)), middle=np.zeros((n, nb)), row=np.zeros((n, nb)), round=np.zeros((n, nb)), edge=np.zeros((n, nb)), peak=np.zeros((n, nb)), force=np.zeros((n, nb, 4)), give=np.zeros((n, nb))); bad = its = steps = 0; last = [None, None]; t0 = time.time()
    for t in range(turns*n):
        i, j = t % n, (t+1) % n; s = 0.; ds = 1/sub
        while s < 1-1e-9:
            ds = min(ds, 1-s); a = s+ds; Kt = K[i]*(1-a)+K[j]*a; x = X[i]*(1-a)+X[j]*a; u = U[i]*(1-a)+U[j]*a; e, p, ok, m = newton(films, E, P, u, hold, ds*w, Kt, x, pool); its += m; steps += 1
            if not ok and ds > 1/(sub*40): ds /= 2; continue
            bad += not ok; E, P = e, p; hold = [np.maximum(f.film(E[b], P[b])[0], 2e-8) for b, f in enumerate(films)]; s = a; ds = min(1/sub, 2*ds)
        if t >= (turns-1)*n:
            out['orbit'][j] = E
            for b, f in enumerate(films):
                h = f.film(E[b], P[b])[0].reshape(f.ni, f.nj); out['film'][j, b] = h.min(); q = int(h.argmin()); out['row'][j, b], out['round'][j, b] = f.y[q % f.nj], q//f.nj*360/f.ni; out['edge'][j, b] = h[:, [0, -1]].min();       # where it is thinnest: place along the bearing and angle round it
                out['middle'][j, b] = h[:, f.nj//2].min(); out['peak'][j, b] = P[b].max(); out['force'][j, b] = f.w*(f.G.T@P[b]); out['give'][j, b] = (f.C@P[b]).max()
        if say and t % say == 0: print(f'  step {t} of {turns*n}, {time.time()-t0:.0f} s, smallest film {min(h.min() for h in hold)*1e6:.2f} um, {bad} not settled, {steps} steps, {its} rounds', flush=True)
    return dict(out, bad=bad, steps=steps, field=P)
FREE = np.diag([0., 0., 1e13, 1e13])                                               # keeps a single journal parallel
def single(Fx, Fz, U, dt, R, L, c, mu, C, ps=0., groove=None, turns=2, ni=72, nj=8, sub=2, e0=None, say=None, across=None):
    """one bearing on its own, journal kept parallel, loads on the journal"""
    n = len(Fx); X = np.zeros((n, 4)); X[:, 0], X[:, 1] = Fx, Fz; g = np.zeros((ni, nj), bool) if groove is None else groove(np.arange(ni)*360/ni, (np.arange(nj)+.5)/nj-.5); f = Film(R, L, c, mu, ps, g, C, ni, nj, across=across); U = np.broadcast_to(np.asarray(U, float).reshape(-1, 1), (n, 1)); F0 = math.hypot(Fx[0], Fz[0]); E = np.array([[Fx[0]/F0, Fz[0]/F0, 0, 0]])*.7*c if e0 is None else np.array([[*e0, 0, 0]])
    r = march([f], X, U, np.broadcast_to(FREE, (n, 4, 4)), dt, E, turns, sub, say=say); return {k: v[:, 0] if isinstance(v, np.ndarray) else v for k, v in r.items()}
def steady(ecc, F, L_D=1., ring=.3, nu=.4, ni=96, nj=12, cross=1.):
    """the published liner: peak pressure at the middle and load, both without dimension, at a fixed place of the journal"""
    R, c, mu, w = .1, 1e-4, .03, 50.; E = mu*w*R**3/c**3/max(F, 1e-9); C = give(R, 2*R*L_D, ring*R, ni, nj, E, nu, shaft=False, cross=cross); p = np.zeros(ni*nj); e = np.array([[0, -ecc*c, 0, 0.]]); pool = ThreadPoolExecutor(1)
    for q in np.linspace(.1, 1, 6) if F > .05 else (1.,): f = Film(R, 2*R*L_D, c, mu, 0., np.zeros((ni, nj), bool), C*q, ni, nj); _, P, ok, it = newton([f], e, [p], [w*R], [None], None, None, None, pool, 60, True); p = P[0]
    W = f.w*(f.G.T@p); mid = p.reshape(ni, nj); mid = 1.125*(mid[:, nj//2-1]+mid[:, nj//2])/2-.125*(mid[:, nj//2-2]+mid[:, nj//2+1])/2; return mid.max()*c*c/(mu*w*R*R), math.hypot(W[0], W[1])*c*c/(mu*w*R**3*2*R*L_D), ok
def michell(a, b, n, E, nu):
    """the same as wave() for k = 0 in closed form (plane strain, four powers of r)"""
    k, G, p, q = 3-4*nu, E/2/(1+nu), n+1, 1-n; u = lambda r: (np.array([(k-p)*r**p, (k-q)*r**q, -r**(n-1), -r**(-n-1)])/2/G, np.array([(k+p)*r**p, -(k+q)*r**q, r**(n-1), -r**(-n-1)])/2/G)
    A = np.array([[(2*p-p*(p-1))*a**n, (2*q-q*(q-1))*a**-n, -(n-1)*a**(n-2), (n+1)*a**(-n-2)], [p*(p-1)*a**n, -q*(q-1)*a**-n, (n-1)*a**(n-2), (n+1)*a**(-n-2)], *u(b)]); return u(a)[0]@np.linalg.solve(A, [-1, 0, 0, 0])
PUB = {0: (17.25, 16.60), .05: (13.50, 14.10), .1: (11.50, 11.40), .2: (9.00, 8.70), .4: (6.25, 6.30)}       # NASA Technical Memorandum 89899 (1987), table I: its own peak and an older one it quotes; length = diameter, eccentricity .85, liner .3 R thick, Poisson .4
def tests():
    import oil
    a, b, nu = 1., 1.3, .4; M = np.array([[b, 1/b], [1/((1+nu)*(1-2*nu)), -1/(1+nu)]]); cd = np.linalg.solve(M, [0, -1.]); out = dict(made_by='analysis/engine/elastic.py', ring=[dict(wave=0, elements=wave(a, b, 0., 0, 1., nu), formula=float(cd.sum()))]+[dict(wave=n, elements=wave(a, b, 0., n, 1., nu), formula=float(michell(a, b, n, 1., nu))) for n in (2, 3, 5, 10)])
    z = (np.arange(4000)+.5)/8000; out['wave_of_size_1_by_equation_5'] = float(2/np.pi*(np.cos(2*np.pi*z)**2).mean()*.5*np.pi)        # their coefficient of the pressure wave cos(2 pi z/L) cos(theta); a true one gives 1
    C = give(1., 2., .3, 24, 4, 1., nu, False); even = (C@np.ones(96)).round(9); assert np.ptp(even) < 1e-8 and abs(even[0]/out['ring'][0]['formula']-1) < 1e-6; print('ring against formulas, largest gap', max(abs(x['elements']/x['formula']-1) for x in out['ring']))
    out['published_liner'] = []
    for F, pub in PUB.items():
        x = [steady(.85, F, ni=ni, nj=nj) for ni, nj in ((48, 6), (72, 8), (96, 12))]; y = steady(.85, F/2, ni=72, nj=8); z = steady(.85, F, ni=72, nj=8, cross=.5); out['published_liner'].append(dict(F=F, published_peak=pub, peak=[round(float(q[0]), 2) for q in x], load=[round(float(q[1]), 2) for q in x], as_printed_every_wave_half=round(float(y[0]), 2), as_printed_double_waves_half=round(float(z[0]), 2))); print(out['published_liner'][-1], flush=True)
    q = oil.RH; g = oil.ruston(); r = []                                           # the published big end of oil.py: stiff, then with steel round it
    for name, sc, ni, nj, sub in (('no give', 1e-4, 48, 6, 6), ('no give', 1e-4, 72, 8, 6), ('steel, ring 50 mm', 1., 48, 6, 4), ('steel, ring 50 mm', 1., 72, 8, 4), ('steel, ring 50 mm', 1., 72, 8, 8)):
        C = give(q['D']/2, q['L'], .05, ni, nj, scale=sc); z = single(-g['across']/2, g['along']/2, (g['w']+g['wr'])*q['D']/2, 1/(q['rpm']*6), q['D']/2, q['L'], q['c'], q['mu'], C, ni=ni, nj=nj, sub=sub); r.append(dict(way=name, grid=f'{ni} x {nj}', steps_per_degree=sub, film_um=round(float(z['film'].min()*1e6), 2), at=float(g['a'][z['film'].argmin()]), peak_bar=round(float(z['peak'].max()/1e5)), unsettled=z['bad'])); print(r[-1], flush=True)
    out['ruston_6VEB_big_end'] = r; json.dump(out, open(H+'/elastic_tests.json', 'w'), indent=1)
if __name__ == '__main__': tests()
