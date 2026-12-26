"""Smallest oil film over one turn in main, crankpin and crosshead bearings. Reynolds equation around the bearing with a parabola across it (Kantorovich),
half-Sommerfeld cavitation, rigid round surfaces, constant viscosity: elastic shells and heating are left out, so read the film as a comparison number.
Loads come from the live model. --speed gives rpm, --area the turbine area factor (0.75 = one of four turbochargers cut out). Hand check: Ocvirk short bearing at steady load."""
import sys, os, json, subprocess, argparse, math
import numpy as np
from numba import njit
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../structure')); from fe import P, ROOT
def loads(rpm, area):
    s = f"""import {{P,cycle}} from './analysis/torsion/load.mjs';import {{forces,engine,kinematics}} from './model/dynamics.js';
const load=Math.min(1,({rpm}/P.rpm)**3),c=cycle({{load,rpm:{rpm},turbineAreaFactor:{area}}}),f=forces(P,c,undefined,{{rpm:{rpm}}}),E=engine(P,c,{{rpm:{rpm}}}),m=5465+59+P.crosshead_mass;
const b=E.bearings.reduce((a,q)=>q.max>a.max?q:a),n=E.bearings.indexOf(b),k=[...Array(360).keys()].map(i=>kinematics(P,i,{rpm}));
console.log(JSON.stringify({{pin:Array.from(f.gas,(g,i)=>g-m*f.a[i]+m*9.81),beta:k.map(q=>q.beta),om:k.map(q=>q.omegaRod),rod:Array.from(f.rod),T:Array.from(f.tangential),R:Array.from(f.radial),bx:Array.from(b.x),bz:Array.from(b.z),nb:n}}))"""
    return {k: np.array(v) for k, v in json.loads(subprocess.run(['node', '--input-type=module', '-e', s], cwd=ROOT, capture_output=True, text=True, check=True).stdout).items()}
@njit(cache=True)
def film(ex, ez, vx, vz, U, R, L, c, mu, ps, groove):
    """returns force on the journal (x, z) and peak pressure; angle measured from +z; surface speed U; groove nodes hold supply pressure. groove[0] must be set."""
    n = len(groove); d = 2*np.pi/n; h = np.empty(n)
    for i in range(n): h[i] = c-ex*np.sin(i*d)-ez*np.cos(i*d)
    a = np.zeros(n); b = np.ones(n); cc = np.zeros(n); r = np.zeros(n); dx = R*d
    for i in range(n):
        if groove[i]: r[i] = ps; continue
        ip, im = (i+1) % n, (i-1) % n; hp = ((h[i]+h[ip])/2)**3; hm = ((h[i]+h[im])/2)**3
        S = 12*mu*(U/2*(h[ip]-h[im])/(2*dx)-vx*np.sin(i*d)-vz*np.cos(i*d))
        a[i] = hm/dx**2; cc[i] = hp/dx**2; b[i] = -(hp+hm)/dx**2-10/L**2*h[i]**3; r[i] = 1.25*S
    p = np.empty(n); cp = np.empty(n); rp = np.empty(n); cp[0] = 0.; rp[0] = r[0]
    if not groove[n-1]: r[n-1] -= cc[n-1]*ps; cc[n-1] = 0.
    for i in range(1, n): m = b[i]-a[i]*cp[i-1]; cp[i] = cc[i]/m; rp[i] = (r[i]-a[i]*rp[i-1])/m
    p[n-1] = rp[n-1]
    for i in range(n-2, -1, -1): p[i] = rp[i]-cp[i]*p[i+1]
    fx = fz = 0.; pk = 0.
    for i in range(n):
        if p[i] > 0: q = p[i]*2/3*L*dx; fx -= q*np.sin(i*d); fz -= q*np.cos(i*d); pk = max(pk, p[i])
    return fx, fz, pk
@njit(cache=True)
def march(Fx, Fz, U, dt, R, L, c, mu, ps, groove, turns, sub):
    n = len(Fx); ex = 0.; ez = 0.; hm = np.empty(n); pk = np.empty(n); lo = np.empty(n); orb = np.empty((n, 2)); vx = vz = 0.; bad = 0
    for t in range(turns*n):
        i = t % n; hmin = 1e9; hlow = 1e9; pmax = 0.
        for s in range(sub):
            w = s/sub; j = (i+1) % n; fx = Fx[i]*(1-w)+Fx[j]*w; fz = Fz[i]*(1-w)+Fz[j]*w; u = U[i]*(1-w)+U[j]*w; p = 0.
            for it in range(40):
                a, b, p = film(ex, ez, vx, vz, u, R, L, c, mu, ps, groove); g1, g2 = a+fx, b+fz
                if abs(g1)+abs(g2) < 1e-3*(abs(fx)+abs(fz))+500: break
                e = 1e-7; a1, b1, _ = film(ex, ez, vx+e, vz, u, R, L, c, mu, ps, groove); a2, b2, _ = film(ex, ez, vx, vz+e, u, R, L, c, mu, ps, groove)
                A, B, C, D = (a1-a)/e, (a2-a)/e, (b1-b)/e, (b2-b)/e; det = A*D-B*C
                if det == 0: break
                dv1, dv2 = (D*g1-B*g2)/det, (A*g2-C*g1)/det; lim = max(1e-3, 2*np.hypot(vx, vz)); q = np.hypot(dv1, dv2); f = min(1., lim/q) if q > 0 else 1.
                vx -= f*dv1; vz -= f*dv2
            if it == 39 and t >= (turns-1)*n: bad += 1
            ex += vx*dt/sub; ez += vz*dt/sub; e = np.hypot(ex, ez)
            if e > .9995*c: ex *= .9995*c/e; ez *= .9995*c/e; e = .9995*c
            hmin = min(hmin, c-e); hlow = min(hlow, c-e if ez < 0 else c-abs(ex)); pmax = max(pmax, p)
        hm[i] = hmin; pk[i] = pmax; lo[i] = hlow; orb[i, 0] = ex; orb[i, 1] = ez
    return hm, pk, bad, lo, orb
def run(rpm=102, area=1, n=240, sub=24, mu=.035, cx=.2e-3, c=.35e-3):
    q = loads(rpm, area); w = rpm*2*np.pi/60; dt = 1/(rpm*6); out = {}
    # crosshead: frame fixed to the rod, load along the rod, pin swings with -beta'; oil grooves every 30 deg over the lower half (assumed)
    g = np.zeros(n, np.bool_); deg = np.arange(n)*360/n
    for a in (0, 105, 135, 165, 195, 225, 255): g[np.argmin(abs(deg-a))] = True
    R, L = P['crosshead_pin_d']/2, .875; Q = q['pin']/np.cos(q['beta'])
    _, pk, bad, h, _ = march(np.zeros(360), -Q, -q['om']*R, dt, R, L, cx, mu, 11e5, g, 4, sub)
    out['crosshead'] = dict(specific_MPa=Q.max()/(2*R*L)/1e6, hmin_lower_shell_um=h.min()*1e6, at_deg=h.argmin(), largest_film_um=h.max()*1e6, pmax_MPa=pk.max()/1e6, film_30deg_before_TDC_um=h[330]*1e6, unconverged=bad)
    # crankpin: rod frame, groove at the upper side of the big end cap; main bearing: engine frame, groove at the top
    g = np.zeros(n, np.bool_); g[0] = True; R, L = P['crankpin_d']/2, .370; t = np.radians(np.arange(360))+q['beta']; rad, T = q['R'], q['T']
    # force on the pin in the rod frame: radial inward (-sin, -cos), tangential (cos, -sin); groove on the unloaded side, 180 deg from the rod
    Fx, Fz = T*np.cos(t)-rad*np.sin(t), -T*np.sin(t)-rad*np.cos(t)
    h, pk, bad, _, _ = march(Fx, Fz, (w-q['om'])*R, dt, R, L, c, mu, 5e5, g, 4, sub); F = np.hypot(rad, T)
    out['crankpin'] = dict(specific_MPa=F.max()/(2*R*L)/1e6, hmin_um=h.min()*1e6, at_deg=h.argmin(), pmax_MPa=pk.max()/1e6, unconverged=bad)
    R, L = P['main_journal_d']/2, .425; bx, bz = q['bx'], q['bz']-434348
    h, pk, bad, _, _ = march(bx, bz, np.full(360, w)*R, dt, R, L, c, mu, 5e5, g, 4, sub)
    out['main'] = dict(bearing=int(q['nb']), specific_MPa=np.hypot(bx, bz).max()/(2*R*L)/1e6, hmin_um=h.min()*1e6, at_deg=h.argmin(), pmax_MPa=pk.max()/1e6, unconverged=bad); return out
if __name__ == '__main__':
    a = argparse.ArgumentParser(); a.add_argument('--speed', type=float, default=102); a.add_argument('--area', type=float, default=1); a.add_argument('--mesh', action='store_true'); a = a.parse_args()
    e = .7; c = .35e-3; R = .495; L = .12; U = 5.; g = np.zeros(720, np.bool_); g[0] = True
    fx, fz, _ = film(0., -e*c, 0., 0., U, R, L, c, .035, 0., g); Wo = .035*U*L**3*e/(4*c*c*(1-e*e)**2)*math.sqrt(16*e*e+math.pi**2*(1-e*e))
    print('steady check: numeric %.1f kN, short-bearing formula %.1f kN' % (math.hypot(fx, fz)/1e3, Wo/1e3))
    for n, s in ((240, 24), (480, 48)) if a.mesh else ((240, 24),):
        for k, v in run(a.speed, a.area, n, s).items(): print(n, k, {i: round(float(j), 2) for i, j in v.items()})
