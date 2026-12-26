"""Oil film in journal bearings, solved on a grid round and along the bearing (Reynolds equation, finite volumes) with Reynolds' condition where the film breaks, for a journal that may also stand askew.
One or many bearings on one elastic shaft: in every step the velocities of all journals are found together so that film forces, outside loads and the bent shaft balance.
Rigid round shells, one viscosity, oil always at hand at the groove: elastic shells, heating and starving are left out.   python analysis/engine/oil.py   runs the tests against published bearings.
Angles from +z towards +x, which is also the way the journal turns (surface speed U > 0). State of a journal: x, z of its middle in the clearance and its slopes dx/dy, dz/dy."""
import math, numpy as np
from numba import njit, prange
@njit(cache=True, fastmath=True)
def basis(e, U, R, L, c, mu, ps, groove, cav, ni, nj, P, h, hc, hmin):
    """five pressure fields for this place and this pattern of broken film: P[0] from turning (and supply), P[1..4] per unit of each velocity"""
    N = ni*nj; bw = 2*nj; A = np.zeros((N, bw+1)); B = np.zeros((N, 5)); dp = 2*math.pi/ni; dx = R*dp; dy = L/nj; low = 1e9
    for i in range(ni):
        s, k = math.sin(i*dp), math.cos(i*dp); sh, kh = math.sin((i+.5)*dp), math.cos((i+.5)*dp)
        for j in range(nj): y = (j+.5)*dy-L/2; a = c-(e[0]+y*e[2])*s-(e[1]+y*e[3])*k; b = c-(e[0]+y*e[2])*sh-(e[1]+y*e[3])*kh; h[i, j] = max(a, hmin); hc[i, j] = max(b, hmin); low = min(low, a)
        for q in (0, nj-1): y = -L/2 if q == 0 else L/2; low = min(low, c-(e[0]+y*e[2])*s-(e[1]+y*e[3])*k)
    pos = lambda i: 2*i if 2*i < ni else 2*(ni-1-i)+1
    for i in range(ni):
        ip = (i+1) % ni; im = (i-1) % ni; s, k = math.sin(i*dp), math.cos(i*dp); a0, a1 = pos(i), pos(ip)
        for j in range(nj):
            r = a0*nj+j; f = groove[i, j]
            if f or cav[i, j]: A[r, 0] += 1.; B[r, 0] = ps if f else 0.
            y = (j+.5)*dy-L/2; ge = hc[i, j]**3/(12*mu)*dy/dx; fe = groove[ip, j] or cav[ip, j]; d = f or cav[i, j]; t = a1*nj+j
            if not d:
                A[r, 0] += ge
                if fe: B[r, 0] += ge*(ps if groove[ip, j] else 0.)
            if not fe:
                A[t, 0] += ge
                if d: B[t, 0] += ge*(ps if f else 0.)
            if not d and not fe:
                if r > t: A[t, r-t] -= ge
                else: A[r, t-r] -= ge
            if j+1 < nj:
                gn = (.5*(h[i, j]+h[i, j+1]))**3/(12*mu)*dx/dy; fn = groove[i, j+1] or cav[i, j+1]
                if not d: A[r, 0] += gn; B[r, 0] += gn*ps if groove[i, j+1] else 0.
                if not fn: A[r+1, 0] += gn; B[r+1, 0] += gn*ps if (d and f) else 0.
                if not d and not fn: A[r, 1] -= gn
            if not d:
                if j == 0 or j == nj-1: A[r, 0] += h[i, j]**3/(12*mu)*dx/(dy/2)*(2 if nj == 1 else 1)      # to the open end
                w = dx*dy; B[r, 0] -= U/2*(hc[i, j]-hc[im, j])*dy; B[r, 1] += w*s; B[r, 2] += w*k; B[r, 3] += w*s*y; B[r, 4] += w*k*y
    for i in range(N):                                                             # banded elimination, symmetric
        d = 1/A[i, 0]; m = min(bw, N-1-i)
        for a in range(1, m+1):
            v = A[i, a]
            if v != 0.:
                l = v*d
                for b in range(a, m+1): A[i+a, b-a] -= l*A[i, b]
                for q in range(5): B[i+a, q] -= l*B[i, q]
    for i in range(N-1, -1, -1):
        for q in range(5):
            v = B[i, q]
            for a in range(1, min(bw, N-1-i)+1): v -= A[i, a]*B[i+a, q]
            B[i, q] = v/A[i, 0]
    for i in range(ni):
        a0 = pos(i)
        for j in range(nj):
            for q in range(5): P[q, i, j] = B[a0*nj+j, q]
    return low
@njit(cache=True, fastmath=True)
def forces(P, R, L, ni, nj, F):
    """force and moment on the journal, linear in the velocities: F[k, 0] from turning, F[k, 1..4]; k = x, z, moment as work on the slopes"""
    dp = 2*math.pi/ni; w = R*dp*L/nj; F[:] = 0.
    for i in range(ni):
        s, k = math.sin(i*dp), math.cos(i*dp)
        for j in range(nj):
            y = ((j+.5)/nj-.5)*L
            for q in range(5): p = P[q, i, j]*w; F[0, q] -= p*s; F[1, q] -= p*k; F[2, q] -= p*s*y; F[3, q] -= p*k*y
@njit(cache=True, fastmath=True)
def update(P, v, e, U, R, L, mu, ps, groove, cav, ni, nj, h, hc, p, cap):
    """true pressure; mend the pattern of broken film; how many places changed"""
    dp = 2*math.pi/ni; dx = R*dp; dy = L/nj; n = 0
    for i in range(ni):
        for j in range(nj): p[i, j] = 0. if cav[i, j] else P[0, i, j]+v[0]*P[1, i, j]+v[1]*P[2, i, j]+v[2]*P[3, i, j]+v[3]*P[4, i, j]
    for i in range(ni):
        ip = (i+1) % ni; im = (i-1) % ni; s, k = math.sin(i*dp), math.cos(i*dp)
        for j in range(nj):
            if groove[i, j]: continue
            if not cav[i, j]:
                if p[i, j] < -cap: cav[i, j] = True; n += 1
            else:
                y = (j+.5)*dy-L/2; q = (hc[i, j]**3*max(p[ip, j], 0.)+hc[im, j]**3*max(p[im, j], 0.))/(12*mu)*dy/dx
                if j > 0: q += (.5*(h[i, j]+h[i, j-1]))**3*max(p[i, j-1], 0.)/(12*mu)*dx/dy
                if j+1 < nj: q += (.5*(h[i, j]+h[i, j+1]))**3*max(p[i, j+1], 0.)/(12*mu)*dx/dy
                src = U/2*(hc[i, j]-hc[im, j])*dy-dx*dy*((v[0]+y*v[2])*s+(v[1]+y*v[3])*k)
                if q-src > 1e-14: cav[i, j] = False; n += 1
    return n
@njit(cache=True, parallel=True)
def solve(E, V, nb, U, R, L, c, mu, ps, groove, cav, ni, nj, K, X, dt, stiff, P, h, hc, p, low, FF, hmin, most):
    """velocities V of all journals at the places E: film force + X - K (E + V dt) = 0. stiff False: every bearing carries its own load X alone"""
    m = 4*nb; bad = 0
    for it in range(most):
        for b in prange(nb): low[b] = basis(E[b], U[b], R, L, c, mu, ps, groove[b], cav[b], ni, nj, P[b], h[b], hc[b], hmin); forces(P[b], R, L, ni, nj, FF[b])
        if stiff:
            A = K*dt; r = X-K@E.ravel()
            for b in range(nb):
                for a in range(4):
                    r[4*b+a] += FF[b, a, 0]
                    for q in range(4): A[4*b+a, 4*b+q] -= FF[b, a, q+1]
            V[:] = np.linalg.solve(A, r).reshape(nb, 4)
        else:
            for b in range(nb): a = FF[b]; d = a[0, 1]*a[1, 2]-a[0, 2]*a[1, 1]; r0, r1 = -X[4*b]-a[0, 0], -X[4*b+1]-a[1, 0]; V[b, 0] = (r0*a[1, 2]-r1*a[0, 2])/d; V[b, 1] = (a[0, 1]*r1-a[1, 1]*r0)/d; V[b, 2] = 0.; V[b, 3] = 0.
        n = 0
        for b in range(nb): n += update(P[b], V[b], E[b], U[b], R, L, mu, ps, groove[b], cav[b], ni, nj, h[b], hc[b], p[b], 1.)
        if n == 0: return 0
    return 1 if n > nb*nj else 0
@njit(cache=True)
def march(X, U, w, R, L, c, mu, ps, groove, K, stiff, turns, step, hmin, E0, ni, nj):
    """X[t, 4 nb]: loads at n equal steps of a period; U[t, nb]; K[t, 4nb, 4nb]; w = seconds per step. Each step is cut so that no journal goes farther than `step` of its smallest film at once."""
    n = len(X); nb = X.shape[1]//4; E = E0.copy(); V = np.zeros((nb, 4)); cav = np.zeros((nb, ni, nj), np.bool_); P = np.zeros((nb, 5, ni, nj)); h = np.zeros((nb, ni, nj)); hc = np.zeros((nb, ni, nj)); p = np.zeros((nb, ni, nj)); low = np.zeros(nb); FF = np.zeros((nb, 4, 5))
    oE = np.zeros((n, nb, 4)); oH = np.zeros((n, nb)); oP = np.zeros((n, nb)); oF = np.zeros((n, nb, 4)); bad = 0; cuts = 0; dt = w/4
    for t in range(turns*n):
        i = t % n; j = (i+1) % n; s = 0.
        while s < 1-1e-9:
            x = X[i]*(1-s)+X[j]*s; u = U[i]*(1-s)+U[j]*s; Kt = K[i % len(K)]; bad += solve(E, V, nb, u, R, L, c, mu, ps, groove, cav, ni, nj, Kt, x, dt, stiff, P, h, hc, p, low, FF, hmin, 12)
            if s == 0. and t >= (turns-1)*n:
                oE[i] = E
                for b in range(nb):
                    oH[i, b] = low[b]; oP[i, b] = p[b].max()
                    for a in range(4): oF[i, b, a] = FF[b, a, 0]+FF[b, a, 1]*V[b, 0]+FF[b, a, 2]*V[b, 1]+FF[b, a, 3]*V[b, 2]+FF[b, a, 4]*V[b, 3]
            f = w*(1-s)
            for b in range(nb): q = math.hypot(V[b, 0], V[b, 1])+L/2*math.hypot(V[b, 2], V[b, 3]); f = min(f, step*max(low[b], 5*hmin)/max(q, 1e-12))
            f = min(f, 2*dt); E += V*f; dt = f; s += f/w; cuts += 1
            for b in range(nb):
                q = math.hypot(E[b, 0], E[b, 1])
                if q > c-hmin: E[b, :2] *= (c-hmin)/q
    return oE, oH, oP, oF, bad, cuts
NOK = np.zeros((1, 4, 4))
def single(Fx, Fz, U, dt, R, L, c, mu, ps=0., groove=None, turns=3, ni=72, nj=8, step=.1, hmin=2e-7):
    """one bearing with its journal kept parallel, load on the journal"""
    n = len(Fx); X = np.zeros((n, 4)); X[:, 0], X[:, 1] = Fx, Fz; g = np.zeros((1, ni, nj), bool)
    if groove is not None: g[0] = groove(np.arange(ni)*360/ni, (np.arange(nj)+.5)/nj-.5)
    e, h, p, f, bad, cuts = march(X, np.broadcast_to(np.asarray(U, float).reshape(-1, 1), (n, 1)).copy(), dt, R, L, c, mu, ps, g, NOK, False, turns, step, hmin, np.zeros((1, 4)), ni, nj); return e[:, 0], h[:, 0], p[:, 0], bad, cuts
# ---------------------------------------------------------------- published bearings
RH = dict(bore=.26035, crank=.18415, rod=.78232, piston=82.07, conrod=81.62, rpm=600, mu=.015, D=.2032, L=.05715, c=.08255e-3)
RHP = '47.37 64.12 48.61 34.82 25.51 18.62 14.48 11.52 9.03 7.59 6.59 5.90 5.41 5.00 4.72 4.10 3.14 2.45 1.76 1.41 1.35'.split()+['1.21']*38+'1.41 1.41 1.76 2.10 2.45 3.14 4.10 6.10 8.65 12.45 18.62 26.55 34.82'.split()
def ruston(n=720):
    """load on the crankpin of the 6VEB-X Mk III in the frame of the rod (z along the rod away from the shaft)... as the thesis builds it: a third of the rod goes up and down, two thirds turn"""
    q = RH; a = np.radians(np.arange(n)*720/n); p = np.interp(np.degrees(a), np.arange(0, 730, 10), np.array([float(x) for x in RHP]+[float(RHP[0])])); w = q['rpm']*math.pi/30; k = q['rod']/q['crank']; s = np.sin(a); b = np.arcsin(s/k)
    acc = q['crank']*w*w*(np.cos(a)+((k*k-1)*np.cos(2*a)+np.cos(a)**4)/(k*k-s*s)**1.5); Fp = p*1e5*math.pi*q['bore']**2/4-(q['piston']+q['conrod']/3)*acc; N = Fp/np.cos(b); m = q['conrod']*2/3*q['crank']*w*w      # push along the rod; turning part pulls outwards along the crank
    wr = w*np.cos(a)/(k*np.cos(b))                                                 # the rod's own swing
    return dict(along=N-m*np.cos(a+b), across=m*np.sin(a+b), w=w, wr=wr, a=np.degrees(a))
@njit(cache=True)
def short(Fx, Fz, U, dt, R, L, c, mu, turns, sub, n):
    """the same march with the theory most programs of the time used: pressure only along the bearing (Ocvirk), pushing film only"""
    N = len(Fx); ex = ez = 0.; vx = vz = 1e-3; H = np.zeros(N); O = np.zeros((N, 2)); d = 2*math.pi/n
    for t in range(turns*N):
        i = t % N; j = (i+1) % N
        for q in range(sub):
            w = q/sub; gx = Fx[i]*(1-w)+Fx[j]*w; gz = Fz[i]*(1-w)+Fz[j]*w; u = U[i]*(1-w)+U[j]*w
            for it in range(30):
                a = gx; b = gz; m = np.zeros((2, 2))
                for y in range(n):
                    s, k = math.sin(y*d), math.cos(y*d); h = c-ex*s-ez*k; S = u/2*(ez*s-ex*k)/R-vx*s-vz*k
                    if S < 0: g = mu*L**3/h**3*R*d; a += g*S*s; b += g*S*k; m[0, 0] -= g*s*s; m[0, 1] -= g*s*k; m[1, 1] -= g*k*k
                if abs(a)+abs(b) < 1e-6*(abs(gx)+abs(gz)): break
                D = m[0, 0]*m[1, 1]-m[0, 1]**2; vx -= (m[1, 1]*a-m[0, 1]*b)/D; vz -= (m[0, 0]*b-m[0, 1]*a)/D
            ex += vx*dt/sub; ez += vz*dt/sub
        H[i] = c-math.hypot(ex, ez); O[i, 0] = ex; O[i, 1] = ez
    return H, O
def steady(ec, ld, ni=144, nj=12):
    """load number and angle of a steadily loaded bearing at eccentricity ec, length over diameter ld"""
    R, c, mu, w = .1, 1e-4, .03, 50.; L_ = 2*R*ld; E = np.array([0, -ec*c, 0, 0]); cav = np.zeros((ni, nj), bool); g = cav.copy(); P = np.zeros((5, ni, nj)); h, hc, p = (np.zeros((ni, nj)) for _ in range(3)); F = np.zeros((4, 5))
    for _ in range(60):
        basis(E, w*R, R, L_, c, mu, 0., g, cav, ni, nj, P, h, hc, 1e-9)
        if update(P, np.zeros(4), E, w*R, R, L_, mu, 0., g, cav, ni, nj, h, hc, p, 1.) == 0: break
    forces(P, R, L_, ni, nj, F); W = math.hypot(F[0, 0], F[1, 0]); return W/(L_*2*R)/(mu*w/2/math.pi)*(c/R)**2/ld**2, W*(c/R)**2/(mu*w*2*R*L_)
# NACA Report 1157 (1953), figure 15: eccentricity measured on a bearing of 1 3/8 inch, read from the scan by eye, +/- 0.01: length/diameter: (load number, eccentricity)
NACA = {.25: ((18, .70), (30, .745), (38, .81), (46, .84), (56, .84), (63, .87), (76, .905), (84, .90)), .5: ((10, .62), (20, .775), (28.5, .85), (43, .91), (52, .93), (58, .955), (74, .955)), 1.: ((10, .585), (20, .70), (32, .775), (41, .85), (48, .86), (56, .87), (69, .915), (80, .86))}
TAB = {(.4, .8): 1.24, (.4, .9): 4.12, (.4, .96): 15.9, (.5, .8): 1.61, (.5, .9): 5.01, (.5, .96): 18.4}     # University of Leeds thesis of 1990 on engine bearings (etheses.whiterose.ac.uk 4396), table A1.4: finite differences, no supply pressure
def tests(write=True):
    out = dict(made_by='analysis/engine/oil.py'); ec = np.array([.3, .4, .5, .6, .7, .75, .8, .85, .9, .93, .95, .97, .98]); m = []
    for ld, pts in NACA.items():
        ln = np.log([steady(e, ld)[0] for e in ec]); q = [(x, e, float(np.interp(math.log(x), ln, ec))) for x, e in pts]; m.append(dict(length_over_diameter=ld, points=[dict(load_number=x, measured=e, solved=round(k, 3)) for x, e, k in q], mean_difference=round(float(np.mean([k-e for _, e, k in q])), 3)))
        print(f'measured (NACA 1157), length {ld} of the diameter: eccentricity solved less measured', [round(k-e, 3) for _, e, k in q], flush=True)
    out['measured_steady'] = m; out['table_steady'] = [dict(b_over_d=a, eccentricity=e, thesis=w, solved=round(steady(e, a)[1], 3), off_pct=round(100*(steady(e, a)[1]/w-1), 1)) for (a, e), w in TAB.items()]; print('finite-difference table, load, off %:', [x['off_pct'] for x in out['table_steady']], flush=True)
    q = RH; g = ruston(); F = np.hypot(g['along'], g['across']); a = (-g['across']/2, g['along']/2, (g['w']+g['wr'])*q['D']/2, 1/(q['rpm']*6), q['D']/2, q['L'], q['c'], q['mu']); H, O = short(*a, 3, 30, 360)
    pub = {0: (.27, .60), 90: (-.23, .79), 180: (.16, .90), 270: (.63, .69), 360: (.04, -.87), 450: (-.76, -.05), 540: (-.03, .90), 630: (.55, .76)}      # read from figure 2.3
    far = lambda o: round(float(max(math.hypot(o[k, 0]/q['c']-x, o[k, 1]/q['c']-z) for k, (x, z) in pub.items())), 3)
    r = [dict(way='short-bearing theory, as the thesis', film_um=round(float(H.min()*1e6), 2), at=float(g['a'][H.argmin()]), farthest_from_figure=far(O))]
    for ni, nj, st in ((48, 6, .2), (72, 8, .12), (108, 12, .08)): e, h, p, bad, cuts = single(*a, ni=ni, nj=nj, step=st, turns=2); r.append(dict(way=f'this solver, {ni} x {nj}', film_um=round(float(h.min()*1e6), 2), at=float(g['a'][h.argmin()]), peak_bar=round(float(p.max()/1e5)), farthest_from_figure=far(e))); print(r[-1], flush=True)
    out['ruston_6VEB_big_end'] = dict(source='University of Leeds thesis of 1992 on friction in engines (etheses.whiterose.ac.uk 35475): appendix A, figures 2.2 and 2.3; two lands of 57.15 mm in 127 mm: the 1990 thesis, chapter 5', published=dict(film_um=4.91, at=277), load_most_kN=[round(F.max()/1e3), 205], load_at_360_kN=[round(-g['along'][360]/1e3), 130], runs=r); print(r[0])
    if write: import json, os; json.dump(out, open(os.path.dirname(os.path.abspath(__file__))+'/oil_tests.json', 'w'), indent=1)
    return out
if __name__ == '__main__': tests()
