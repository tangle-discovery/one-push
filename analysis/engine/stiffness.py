"""Torsional stiffness of the crankshaft from the dense solids. Writes stiffness.json.   . ~/shop/env.sh; bash dense/build.sh --run python analysis/engine/stiffness.py
A throw, journal middle to journal middle, is put on a grid of cubes, each cube as stiff as the share of it that is steel; one end is held, the other turned about the shaft axis, both free to move along it
(the bearings hold the journals). Round pieces: length / (G Ip) from slices. Checked on a plain round bar. Assumed: E 206 GPa, Poisson 0.3; shrink fits do not slip; counterweights add no stiffness."""
import os, sys, json, math, re, time
import numpy as np
from numba import njit, prange, set_num_threads
H = os.path.dirname(os.path.abspath(__file__)); ROOT = H+'/../..'; sys.path.insert(0, ROOT+'/dense')
import layout as L
sys.argv += [] if '--from' in sys.argv else ['--from', 'out']
from motion import npz, MO
E, NU = 206e9, .3; G = E/2/(1+NU); set_num_threads(3)
@njit
def fill(tri, lo, h, n, sub, D):
    """adds the solid share of every cube; tri in metres, outward normals. Signed crossings of rays along z need no sorting."""
    hs = h/sub; w = 1./sub**2
    for t in range(len(tri)):
        a, b, c = tri[t, 0], tri[t, 1], tri[t, 2]; det = (b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
        if abs(det) < 1e-14: continue
        s = 1. if det > 0 else -1.
        i0 = max(0, int(math.floor((min(a[0], b[0], c[0])-lo[0])/hs-.5137))); i1 = min(n[0]*sub-1, int(math.ceil((max(a[0], b[0], c[0])-lo[0])/hs)))
        j0 = max(0, int(math.floor((min(a[1], b[1], c[1])-lo[1])/hs-.5071))); j1 = min(n[1]*sub-1, int(math.ceil((max(a[1], b[1], c[1])-lo[1])/hs)))
        for i in range(i0, i1+1):
            x = lo[0]+(i+.5137)*hs
            for j in range(j0, j1+1):
                y = lo[1]+(j+.5071)*hs; u = ((x-a[0])*(c[1]-a[1])-(c[0]-a[0])*(y-a[1]))/det; v = ((b[0]-a[0])*(y-a[1])-(x-a[0])*(b[1]-a[1]))/det
                if u < 0 or v < 0 or u+v > 1: continue
                z = (a[2]+u*(b[2]-a[2])+v*(c[2]-a[2])-lo[2])/h; I, J = i//sub, j//sub; k1 = min(n[2], max(0, int(math.floor(z))))
                for k in range(k1): D[I, J, k] += s*w
                if 0 <= z < n[2]: D[I, J, k1] += s*w*(z-k1)
def solids(names, lo, hi, turn, y0):
    """triangles (m) of the shaft's pieces with these names whose centre lies between lo and hi (mm along the shaft), turned back by the crank angle `turn` of that throw so that its pin stands up, y from y0"""
    d = np.load(npz('shaft')); m = [q['name'] for q in json.loads(str(d['meta']))]; out = []; a = math.radians(-MO['swing']*turn); R = np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]])
    for p, T in zip(d['part'], d['T'].astype(float)):
        if m[p] not in names and re.sub(r'_\d+$', '', m[p]) not in names: continue                       # crank_web_7 is a crank_web
        v = d[f'v{p}'].astype(float)@T[:3, :3].T+T[:3, 3]; c = (v[:, 1].min()+v[:, 1].max())/2
        if lo <= c <= hi: v = v-(0, y0, 0); out.append((v@R.T/1e3)[d[f'f{p}']])
    return out
def grid(ts, lo, hi, h, sub=3):
    lo = np.array(lo, float); n = np.round((np.array(hi)-lo)/h).astype(np.int64); D = np.zeros(n)
    for t in ts: d = np.zeros(n); fill(t, lo, h, n, sub, d); D += d
    return np.clip(D, 0, 1)
def hexK(h):
    lam, mu = E*NU/(1+NU)/(1-2*NU), G; C = np.zeros((6, 6)); C[:3, :3] = lam; C[range(3), range(3)] += 2*mu; C[range(3, 6), range(3, 6)] = mu; K = np.zeros((24, 24)); g = 1/math.sqrt(3)
    N = [(i, j, k) for i in (0, 1) for j in (0, 1) for k in (0, 1)]
    for p in [(a, b, c) for a in (-g, g) for b in (-g, g) for c in (-g, g)]:
        B = np.zeros((6, 24))
        for q, nd in enumerate(N):
            s = [2*x-1 for x in nd]; f = [(1+s[i]*p[i])/2 for i in range(3)]; dx, dy, dz = s[0]*f[1]*f[2]/h, s[1]*f[0]*f[2]/h, s[2]*f[0]*f[1]/h
            B[:, 3*q:3*q+3] = [[dx, 0, 0], [0, dy, 0], [0, 0, dz], [dy, dx, 0], [0, dz, dy], [dz, 0, dx]]
        K += B.T@C@B*h**3/8
    return K
@njit(parallel=True, fastmath=True)
def apply(D, K, u, r):
    nx, ny, nz = D.shape; r[:] = 0
    for c in range(8):                                                             # eight colours: no two cubes of one colour share a corner
        cx, cy, cz = c & 1, (c >> 1) & 1, c >> 2
        for ii in prange((nx-cx+1)//2):
            i = 2*ii+cx; e = np.empty(24); f = np.empty(24)
            for j in range(cy, ny, 2):
                for k in range(cz, nz, 2):
                    d = D[i, j, k]
                    if d == 0: continue
                    for q in range(8):
                        for m in range(3): e[3*q+m] = u[i+(q >> 2), j+((q >> 1) & 1), k+(q & 1), m]
                    for a in range(24):
                        s = 0.
                        for b in range(24): s += K[a, b]*e[b]
                        f[a] = s*d
                    for q in range(8):
                        for m in range(3): r[i+(q >> 2), j+((q >> 1) & 1), k+(q & 1), m] += f[3*q+m]
def twist(D, lo, h, tol=1e-6):
    """N m per rad between the two end planes of the grid"""
    D = np.where(D < .02, 0, D); K = hexK(h); s = np.array(D.shape)+1; X = lo[0]+h*np.arange(s[0]); Z = lo[2]+h*np.arange(s[2]); W = np.zeros((*s, 3)); one = np.zeros((*s, 3)); dg = np.zeros((*s, 3))
    for q in range(8): i, j, k = q >> 2, (q >> 1) & 1, q & 1; dg[i:s[0]-1+i, j:s[1]-1+j, k:s[2]-1+k] += D[..., None]*np.diag(K)[3*q:3*q+3]
    free = dg > 0; free[:, 0, :, 0] = free[:, 0, :, 2] = free[:, -1, :, 0] = free[:, -1, :, 2] = False
    u = np.zeros((*s, 3)); u[:, -1, :, 0] = Z[None, :]; u[:, -1, :, 2] = -X[:, None]; u[:, -1][~(dg[:, -1] > 0)] = 0
    k0 = np.argwhere(free[:, 0, :, 1])[0]; free[k0[0], 0, k0[1], 1] = False         # one point keeps it from sliding away
    r = np.zeros_like(u); apply(D, K, u, r); r = np.where(free, -r, 0); M = np.where(free, 1/np.where(dg > 0, dg, 1), 0); z = M*r; p = z.copy(); rz = (r*z).sum(); r0 = rz; q = np.zeros_like(u)
    for it in range(6000):
        apply(D, K, p, q); q *= free; a = rz/(p*q).sum(); u += a*p; r -= a*q; z = M*r; new = (r*z).sum()
        if new < tol**2*r0: break
        p = z+new/rz*p; rz = new
    apply(D, K, u, q); return float((u*q).sum()), it
def round_piece(ts, y0, y1, R, h=.01):
    """rad per N m of a round shaft between y0 and y1, by slices"""
    lo = (-R, y0, -R); D = grid(ts, lo, (R, y1, R), h); x = -R+h*(np.arange(D.shape[0])+.5); I = np.einsum('ijk,ik->j', D, x[:, None]**2+x[None, :]**2)*h*h; return float((h/(G*I)).sum())
def rounds(out):
    P7, P8 = L.PLANES[7], L.PLANES[8]; ts = solids(('journal_with_coupling_flange', 'coupling_spigot'), P7-300, P8+500, 0, 0); out['gear_bay_compliance'] = round_piece(ts, P7/1e3, P8/1e3, 1.1)
    out['free_end_compliance'] = round_piece(solids(('free_end_shaft', 'main_journal'), -3000, L.PLANES[0]+500, 0, 0), -1.44, L.PLANES[0]/1e3, 1.1)
    ts = solids(('thrust_shaft', 'main_journal'), L.PLANES[15]-500, 30000, 0, 0); out['driving_end_compliance'] = round_piece(ts, L.PLANES[15]/1e3, 24.94, 1.4)
if __name__ == '__main__' and sys.argv[1:] == ['round']:                             # only the round pieces again
    out = json.load(open(H+'/stiffness.json')); rounds(out); json.dump(out, open(H+'/stiffness.json', 'w'), indent=1); print(out)
elif __name__ == '__main__':
    J = L.D_JOURNAL/2e3; out = dict(_doc='made by analysis/engine/stiffness.py from dense/out/shaft.npz; N m per rad'); T = []
    for h in (.056, .042, .028):                                                    # plain bar, exact G Ip / length
        L0 = 1.68; a = np.linspace(0, 2*np.pi, 129)[:-1]; P = np.c_[J*np.cos(a), J*np.sin(a)]; t = []
        for i in range(128):
            p, q = P[i], P[(i+1) % 128]; A, B, C_, D_ = (p[0], -.1, p[1]), (q[0], -.1, q[1]), (q[0], L0+.1, q[1]), (p[0], L0+.1, p[1]); t += [(A, C_, B), (A, D_, C_), (A, B, (0, -.1, 0)), (D_, (0, L0+.1, 0), C_)]
        t = np.array(t); 
        if np.einsum('ij,ij->i', t[:, 0], np.cross(t[:, 1], t[:, 2])).sum() < 0: t = t[:, ::-1]
        lo = np.array((-.532-h*0, 0, -.532)); n = round(1.064/h); g = grid([t], (-n*h/2, 0, -n*h/2), (n*h/2, L0, n*h/2), h); k, it = twist(g, (-n*h/2, 0, -n*h/2), h); ex = G*math.pi*J**4/2/L0; T.append(k/ex); print(f'bar  h {h*1e3:.0f} mm  {k:.4e}  exact {ex:.4e}  ratio {k/ex:.4f}  {it} steps', flush=True)
    out['bar_check'] = [round(x, 4) for x in T]
    for name, i in (('plain', 2),)+((('counterweighted', 1),) if '--both' in sys.argv else ()):         # the two kinds of web differ by two screw holes, 0.5 % of their mass
        ts = solids(('crank_web', 'crank_web_counterweighted', 'crankpin', 'main_journal', 'journal_with_coupling_flange'), L.PLANES[i]-50, L.PLANES[i+1]+50, L.DEG[i], L.PLANES[i]); allp = np.concatenate([t.reshape(-1, 3) for t in ts]); print(name, len(ts), 'pieces, box', allp.min(0).round(3), allp.max(0).round(3), flush=True); ks = []
        for h in (.056, .042, .028):
            nx = math.ceil(1.0/h); z0 = -math.ceil(1.05/h); z1 = math.ceil(1.85/h); lo = (-nx*h, 0, z0*h); g = grid(ts, lo, (nx*h, 1.68, z1*h), h); k, it = twist(g, lo, h); ks.append(k); print(f'{name}  h {h*1e3:.0f} mm  steel {g.sum()*h**3*7850:.0f} kg  {k:.4e} N m/rad  {it} steps', flush=True)
        a, b = ks[1:]; out[name] = dict(k=ks, extrapolated=b+(b-a)/((.042/.028)**2-1))
    out.setdefault('counterweighted', out['plain']); rounds(out)
    json.dump(out, open(H+'/stiffness.json', 'w'), indent=1); print(json.dumps(out, indent=1))
