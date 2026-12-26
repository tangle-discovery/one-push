"""The crank train of the dense machine, running. Masses from solids.json, stiffness from stiffness.json (both computed from dense/out), pressure from model/cycle.js. No friction, except where a line says so.
   . ~/shop/env.sh; python analysis/engine/train.py            writes turn.json (for the page) and validation/engine/crank_train.md; about a minute
Frame: dense/layout.py. X towards the exhaust side, Y from the free end, Z up; index 0 = free end; the shaft turns so that x = D R sin(a), a = a cylinder's angle after top dead centre, D = layout.TURN.
Shaft angle `deg` = the angle of position 1, as in dense/motion.py: a(i) = deg-DEG[0]+DEG[i]."""
import os, sys, json, math, subprocess
[os.environ.setdefault(k, '1') for k in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS')]       # small matrices: more threads only wait for each other
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); ROOT = H+'/../..'; sys.path[:0] = [H+'/../bearings', ROOT+'/dense']
import layout as L
S = json.load(open(H+'/solids.json')); K = json.load(open(H+'/stiffness.json')); FE = [json.load(open(f'{H}/throw_{m}.json')) for m in (1, 2, 3)]; V = lambda f: {k: v['value'] for k, v in json.load(open(f'{ROOT}/params/{f}.json')).items() if isinstance(v, dict) and 'value' in v}
D = L.TURN; PE, PD = V('engine'), V('dynamics'); N, G0, PATM = L.N, 9.81, 101325.; r, l, A, AR = L.R/1e3, L.ROD/1e3, math.pi*(L.BORE/2e3)**2, math.pi*(L.D_PROD/2e3)**2
OFF = np.array([d-L.DEG[0] for d in L.DEG]); TH = np.radians(np.arange(360)); Y = np.array(L.CYL)/1e3; YM = Y.mean(); NO = [L.NO(i) for i in range(N)]
# a throw's twist from the three-dimensional elements of the present webs (throw.py, finest of three meshes); the slices of stiffness.py were of the older, thicker webs and stay only for the gear bay and the free end. Driving end: the plain 990 mm shaft from bearing 2 to the coupling face
K['voxel'] = K['plain']['extrapolated']; K['plain'] = K['counterweighted'] = dict(k=[q['twist_free_ends'] for q in FE], extrapolated=FE[-1]['twist_free_ends']); K['driving_end_compliance'] = (L.DRIVE_END['coupling_y']-L.PLANES[-1])/1e3/(PD['shaft_G']*math.pi*(L.D_JOURNAL/1e3)**4/32)
C0 = {k: float(np.mean([c[k] for c in S['cylinders']])) for k in S['cylinders'][0]}; LUMP = S['shaft']['lumps']
def unb():                                                                         # kg m of each throw: along the crank and across it
    return [tuple(q['unbalance']) for q in LUMP[1:N+1]]
BASE = dict(mc=C0['crosshead_kg'], mr=C0['rod_kg'], g=C0['rod_centre_from_pin'], I=C0['rod_inertia'], unb=unb(), kg=[q['kg'] for q in LUMP], J=[q['inertia'] for q in LUMP])
def cyl(c, M=BASE):
    """one cylinder, every degree of its own crank angle; forces in N on what is named, in the dense frame"""
    w = c['rpm']*math.pi/30; p = np.array(c['p'], float); s, k = np.sin(TH), np.cos(TH); P = np.c_[D*r*s, r*k]; vP = w*np.c_[D*r*k, -r*s]; aP = -w*w*P
    b = np.arcsin(-P[:, 0]/l); db = -D*w*r*k/(l*np.cos(b)); ddb = (D*w*w*r*s+l*np.sin(b)*db*db)/(l*np.cos(b)); u = np.c_[np.sin(b), np.cos(b)]; du = np.c_[np.cos(b), -np.sin(b)]       # rod leans by b: crosshead = pin + l u
    acc = lambda q: aP+q*(du*ddb[:, None]-u*(db*db)[:, None]); aC, aG = acc(l), acc(M['g']); zC = P[:, 1]+l*u[:, 1]; vC = vP[:, 1]+l*du[:, 1]*db
    gas = (p-c['pscav'])*A+(c['pscav']-PATM)*AR; Nz = M['mc']*(aC[:, 1]+G0)+gas        # rod on crosshead, upward
    d = M['mr']*(aG+[0, G0]); pg = -M['g']*u; e = -l*u                                 # moments about the rod's centre; a positive lean b turns z towards x, so its moment is -b''
    rhs = -M['I']*ddb-(pg[:, 0]*d[:, 1]-pg[:, 1]*d[:, 0]); Nx = (e[:, 0]*Nz-rhs)/e[:, 1]; Q = d+np.c_[Nx, Nz]
    return dict(p=p, gas=gas, zc=zC, down=(r+l)-zC, vc=vC, ac=aC[:, 1], guide=Nx, xh=np.hypot(Nx, Nz), pin=-Q, torque=(-Q*vP).sum(1)/w, P=P, aG=aG, lean=b, dlean=db, w=w)
at = lambda a, i: np.interp(np.arange(360)+OFF[i], np.arange(-720, 1080), np.tile(a, 5)) if a.ndim == 1 else np.stack([at(a[:, j], i) for j in range(a.shape[1])], 1)      # own angle -> shaft angle
def engine(c, M=BASE):
    f = cyl(c, M); w = f['w']; n = len(L.PLANES); B = np.zeros((n, 360, 2)); F = np.zeros((360, 2)); Mo = np.zeros((360, 2)); X = np.zeros(360); Hm = np.zeros(360); T = np.zeros((N, 360)); sh = np.arange(360)
    for i in range(N):
        a = np.radians(sh+OFF[i]); o, q = np.c_[D*np.sin(a), np.cos(a)], np.c_[D*np.cos(a), -np.sin(a)]; cf = w*w*(M['unb'][i][0]*o+M['unb'][i][1]*q)
        load = at(f['pin'], i)+cf-[0, M['kg'][i+1]*G0]; j = i if i < 7 else i+1; B[j] += load/2; B[j+1] += load/2; T[i] = at(f['torque'], i)
        ext = cf-M['mr']*at(f['aG'], i)-np.c_[0*a, M['mc']*at(f['ac'], i)]; F += ext; Mo += ext*(Y[i]-YM); gd = at(f['guide'], i); X += gd*(Y[i]-YM); Hm += gd*at(f['zc'], i)
    for j, q in ((0, 0), (7, N+1), (8, N+1), (n-1, N+2)): B[j] -= [0, M['kg'][q]*G0/(2 if j in (7, 8) else 1)]
    return dict(f=f, B=B, F=F, M=Mo, X=X, H=Hm, T=T, rpm=c['rpm'], load=c['load'])
har = lambda a, k: 2*np.fft.rfft(a)[k]/len(a)
# ---------------------------------------------------------------- torsion
def damper():
    """spring of the damper from its leaves (dense): twelve packs, each leaf held at the rim, free inside; leaves slide on each other, so their bending stiffness adds where they lie together. Which damper she has is not published."""
    q = S['shaft']['damper_leaves']; r0 = min(w[3] for w in q)/1e3; r1 = r0+max(w[0] for w in q)/1e3; x = np.linspace(r0, r1, 400); packs = 12     # twelve packs, counted on the solids: each kind lies on both sides of each
    EI = sum(np.where(x >= w[3]/1e3, 206e9*w[1]/1e3*(w[2]/1e3)**3/12*w[4]/packs, 0) for w in q); return packs*r0**2/np.trapezoid((x-r0)**2/EI, x)
def chain(M=BASE, variant=None):
    kp, kc = K['plain']['extrapolated'], K['counterweighted']['extrapolated']; kt = [kc if q['kg'] > 32500 and i not in (6, 7) else kp for i, q in enumerate(LUMP[1:N+1])]; mb = M['mr']*(1-M['g']/l); half = (mb+(M['mc']+M['mr']-mb)/2)*r*r
    J = [M['J'][0]]+[M['J'][i+1]+half for i in range(N)]+[M['J'][N+2]]; gb = LUMP[N+1]['inertia']; J[7] += gb/2; J[8] += gb/2; k = [1/(K['free_end_compliance']+.5/kt[0])]
    for i in range(N-1): k.append(1/(.5/kt[i]+.5/kt[i+1]+(K['gear_bay_compliance'] if i == 6 else 0)))
    k.append(1/(.5/kt[-1]+K['driving_end_compliance'])); G = PD['shaft_G']; Ip = math.pi*(PD['intermediate_shaft_d']/1e3)**4/32; Ls = PD['shaft_line_length']/1e3
    if variant == 'maker': j = PD['J_per_cylinder']; J = [M['J'][0]]+[j]*N+[PD['J_ends']-PD['J_front']]
    J += [7850*Ip*Ls/8]*8+[PD['propeller_mass']*(PD['propeller_gyr_frac']*PD['propeller_d']/1e3)**2*(1+PD['propeller_water_frac'])]; k += [G*Ip/(Ls/9)]*9; return np.array(J), np.array(k)
def matrices(J, k): n = len(J); Km = np.zeros((n, n), np.asarray(k).dtype); i = np.arange(n-1); Km[i, i] += k; Km[i+1, i+1] += k; Km[i, i+1] -= k; Km[i+1, i] -= k; return np.diag(J), Km
def modes(J, k): s = np.sqrt(J); _, Km = matrices(J, k); w, v = np.linalg.eigh(Km/np.outer(s, s)); return np.sqrt(np.abs(w))*30/math.pi, v/s[:, None]
KD, JD = damper(), S['shaft']['damper_ring_inertia']; CD = .5*math.sqrt(KD*JD)       # oil damping of the damper: assumed, a quarter of critical
def forced(E, line, orders=30, damp=True):
    """twist of every station over a turn (rad, vibration only) and torque in every piece between stations (N m, vibration only)"""
    J, k = line; w = E['rpm']*math.pi/30; n = len(J); Mm, Km = matrices(J, k*(1+2j*PD['crank_damping_ratio'])); Q = E['T'].mean(1).sum(); C = np.zeros(n); C[-1] = PD['propeller_damping_archer']*Q/w; w1 = modes(J, k)[0][1]*math.pi/30; C[1:N+1] = 2*PD['cyl_damping']*J[1:N+1]*w1
    x = np.zeros((orders+1, n), complex); sh = np.arange(360)
    for q in range(1, orders+1):
        s = q*w; D = Km-s*s*Mm+1j*s*np.diag(C); f = np.zeros(n, complex); f[1:N+1] = np.array([har(E['T'][i], q) for i in range(N)])
        if q == PD['propeller_blades']: f[-1] += PD['propeller_torque_ripple']*Q
        if damp: z = KD+1j*s*CD; D[0, 0] += -s*s*JD*z/(z-s*s*JD)
        x[q] = np.linalg.solve(D, f)
    ph = np.exp(1j*np.outer(np.arange(orders+1), np.radians(sh))); th = np.real(x.T@ph); tq = np.real(((x[:, :-1]-x[:, 1:])*k*(1+2j*PD['crank_damping_ratio'])).T@ph); return th, tq, x
def along(E, line):
    """whole torque in each piece of the shaft and twist of each station against the flywheel: what the cylinders before it hand on, plus the vibration"""
    J, k = line; th, tq, _ = forced(E, line); m = np.r_[0, np.cumsum(E['T'].mean(1))]; tq = tq[:N+1]+m[:, None]; st = np.r_[np.cumsum((m/k[:N+1])[::-1])[::-1], 0]; return tq, th[:N+2]-th[N+1]+st[:, None]
# ---------------------------------------------------------------- oil film
def same_bearings(saved, where):
    """stop when a film was solved with other widths, clearances or journals than the solids have now. saved: what the solver kept, {name: ...} or the list of main bearings"""
    if saved is None: raise SystemExit(f'{where} does not say which bearings it was solved with: solve it again')
    for k, v in (saved.items() if isinstance(saved, dict) else [('main', saved)]):
        if v != S['bearings'][k]: raise SystemExit(f'{where}: the {k} bearings of the solids are not those it was solved with: solve it again')
def films(E, pins=True, sub=16):
    import film
    w = E['rpm']*math.pi/30; dt = 1/(E['rpm']*6); g = np.zeros(180, bool); g[0] = True; mu = .035; out = dict(main=[], pin=[])
    for j, b in enumerate(E['B']):
        F = b.copy(); F[:, 0] *= D; h, pk, bad, _, o = film.march(F[:, 0], F[:, 1], np.full(360, w*L.D_JOURNAL/2e3), dt, L.D_JOURNAL/2e3, S['bearings']['main'][j]['width']/1e3, S['bearings']['main'][j]['clearance']/1e3, mu, 5e5, g, 4, sub); o[:, 0] *= D; out['main'].append((h, o, bad, pk.max()))
    if pins:
        f = E['f']; Fl = f['pin']; b = f['lean']; c, s = np.cos(b), np.sin(b); X, Z = Fl[:, 0]*c-Fl[:, 1]*s, Fl[:, 0]*s+Fl[:, 1]*c      # in the rod's frame, z along the rod; the groove lies away from the rod's push
        # the film is solved turned half round (the pin presses on the shell at the rod's end, its groove is in the cap); the orbit is turned back. The shaft turns past the rod at w less the rod's own swing in the same sense
        h, pk, bad, _, o = film.march(D*X, Z, (w-D*f['dlean'])*L.D_PIN/2e3, dt, L.D_PIN/2e3, S['bearings']['crankpin']['width']/1e3, S['bearings']['crankpin']['clearance']/1e3, mu, 5e5, g, 4, sub); o *= (-D, -1); out['pin'] = (h, o, bad, pk.max())
    return out
def cycles(loads=(1, .75, .5)):
    f = H+'/cycles.json'                                                           # `python analysis/engine/bend.py pack` leaves it for a machine without node
    if os.environ.get('FARM_CPUS') and os.path.exists(f): return [c for c in json.load(open(f)) if c['load'] in loads]
    return json.loads(subprocess.run(['node', H+'/cycles.mjs', *map(str, loads)], capture_output=True, text=True, check=True).stdout)
if __name__ == '__main__':
    import report; report.main()
