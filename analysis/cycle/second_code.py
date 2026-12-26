"""Second, independent code for the governing point: one cylinder of the engine over full revolutions until periodic.

What is independent of model/cycle.js: thermochemistry (Cantera, real species, chemical equilibrium with dissociation above
1400 K instead of two frozen tabulated gases), the state (temperature found from internal energy by Cantera), the integrator
(scipy LSODA, adaptive, restarted at every valve, port, injection and ignition event) and the source code.
What is shared: receiver pressures and temperatures, wall temperatures, fuel per cycle and the constants of the combustion,
heat-transfer and scavenging formulas. So agreement checks the arithmetic and the gas properties, not those formulas.
usage: python second_code.py [load_percent]"""
import json, sys, pathlib, time
import numpy as np, cantera as ct
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
root = pathlib.Path(__file__).resolve().parents[2]; L = sys.argv[1] if len(sys.argv) > 1 else '100'
D = json.loads((root/f'validation/cycle/point_{L}.json').read_text()); P, S = D['params'], D['summary']
gas = ct.Solution('gri30.yaml'); sp = ['O2', 'N2', 'AR', 'CO2', 'H2O']; ix = [gas.species_index(s) for s in sp]; Mw = gas.molecular_weights[ix]
air = np.array([.2095, .7808, .0097, 0, 0])*Mw; air /= air.sum()
nO2 = P['fuel_C']/12.011 + P['fuel_H']/4.032; AF = nO2*Mw[0]/air[0]
dB = np.array([-nO2*Mw[0], 0, 0, P['fuel_C']/12.011*Mw[3], P['fuel_H']/2.016*Mw[4]])   # species made per kg fuel burnt
prod = air*AF + dB; prod /= prod.sum()
Yf = np.zeros(gas.n_species)
def setY(y): Yf[:] = 0; Yf[ix] = np.maximum(y, 0)/np.maximum(y, 0).sum(); return Yf
def h_of(T, y, p=1e5): gas.TPY = T, p, setY(y); return gas.enthalpy_mass
h_fuel = h_of(298.15, prod)*(1+AF) - h_of(298.15, air)*AF + P['LHV'] + 2000*(373-298.15)   # J/kg fuel as it burns
B, St, r, Lr = P['bore'], P['stroke'], P['stroke']/2, P['rod_length']; A = np.pi/4*B*B
Vc = A*St/(P['compression_ratio_geom']-1); rpm = S['rpm']; w = 6*rpm; cm = 2*St*rpm/60; d2r = np.pi/180
X = lambda th: r*(1-np.cos(th*d2r)) + Lr - np.sqrt(Lr*Lr - (r*np.sin(th*d2r))**2)
dX = lambda th: d2r*(r*np.sin(th*d2r) + r*r*np.sin(th*d2r)*np.cos(th*d2r)/np.sqrt(Lr*Lr-(r*np.sin(th*d2r))**2))
evo, evc, xP = S['evo'], S['evc'], D['xPort']; spo = brentq(lambda t: X(t)-xP, 90, 180); spc = 360-spo
dO, dC = P['exh_t_open']*w, P['exh_t_close']*w; pS, pE, TS, TE = S['pscav'], S['pexh'], S['Tscav'], S['texh']; mf = S['fuelPerCycle']; soi = S['injStart']+360
Tz = np.array(S['linerSurfaceT']); nz = len(Tz); zl = St/nz; k0 = P['k_swirl']*(rpm/P['rpm'])**2
Acr, Avf = A*P['crown_area_factor'], A*P['valve_area_frac']; Acv = A*P['cover_area_factor']-Avf
hS = h_of(TS, air); VA = P['exhaust_valve_area']; KV = P['exhaust_valve_d']*1e3/VA['disc_d_mm']      # drawn opening against lift
PA = P['scav_port_area']; KB, KS = P['bore']*1e3/PA['bore_mm'], P['stroke']*1e3/PA['stroke_mm']      # drawn ports against the height uncovered
def lift(t):
    y = min((t-evo)/dO, (evc-t)/dC); y = min(max(y, 0), 1); return P['exhaust_valve_lift']*y*y*(3-2*y)
def orif(p1, T1, R, k, p2):
    pr = p2/p1
    if pr >= 1: return 0.
    s = 1.
    if pr > .997: s = (1-pr)/.003; pr = .997
    pr = max(pr, (2/(k+1))**(k/(k-1))); return s*p1/np.sqrt(R*T1)*np.sqrt(2*k/(k-1)*(pr**(2/k)-pr**((k+1)/k)))
Tg = [900.]
def state(m5, U, V):
    m = m5.sum(); u, v = U/m, V/m; y = setY(m5)
    gas.TDY = Tg[0], 1/v, y; gas.UV = u, v
    if gas.T > 1400: gas.equilibrate('UV', solver='element_potential', rtol=1e-7)
    Tg[0] = gas.T; return gas.T, gas.P, gas.cp_mass, gas.cv_mass, gas.P*v/gas.T, gas.enthalpy_mass
# y: 5 species masses, U, mR (residual zone), S_R (its log-temperature), inj, burnt, Ek, pre, delay, W, mE, HE, mS, Qw
N = 18
class C: ign = False; p1 = V1 = T1 = 1.; xR = prod; injecting = False; Texh = 0
calls = 0
def rhs(th, y):
    global calls; calls += 1
    t = th % 360; m5 = y[:5]; m = m5.sum(); V = Vc + A*X(th); T, p, cp, cv, R, h = state(m5, y[5], V); k = cp/cv; dt = 1/w; d = np.zeros(N); Y = m5/m
    dVdt = A*dX(th)*w; xb = Y[3]/prod[3]
    gx = evo <= th <= evc; ps = spo <= th <= spc; TR = np.exp(y[7]); mR = max(y[6], 0)
    if gx or ps:
        a = P['exh_cd']*KV**2*np.interp(lift(t)*1e3/KV, VA['lift_mm'], VA['area_m2'])
        if a > 0 and p > pE:
            f = min(mR/(.03*m), 1); mM = m-mR; TM = (m*T-mR*TR)/mM if f < 1 else T; yM = np.clip((m5-mR*C.xR)/mM, 0, 1) if f < 1 else Y
            Tx = f*TR+(1-f)*TM; yx = f*C.xR+(1-f)*yM; yx = yx/yx.sum(); q = a*orif(p, Tx, R, k, pE); hx = h_of(Tx, yx, p)
            d[:5] -= q*yx; d[5] -= q*hx; d[6] -= q*f; d[14] += q; d[15] += q*(hx - h_of(298.15, yx))
        elif a > 0:
            q = a*orif(pE, TE, R, k, p); yx = C.xR; d[:5] += q*yx; d[5] += q*h_of(TE, yx); d[6] += q; d[14] -= q; d[15] -= q*(h_of(TE, yx)-h_of(298.15, yx))
        if ps:
            As = P['scav_cd']*KB*KS*np.interp(max(X(th)-xP, 0)*1e3/KS, PA['uncovered_mm'], PA['area_m2'])
            if pS >= p: q = As*orif(pS, TS, 287., 1.4, p); d[:5] += q*air; d[5] += q*hS; d[6] -= 2*P['scav_mix']*q*mR/m
            else: q = -As*orif(p, T, R, k, pS); d[:5] += q*Y; d[5] += q*h; d[6] += q*mR/m
            d[16] += q
    if P['leak_area'] > 0 and not ps: q = P['leak_area']*orif(p, min(T, 900), R, k, pS); d[:5] -= q*Y; d[5] -= q*h
    if C.injecting:
        v2 = 2*(S['rail']-p)/P['fuel_rho']; q = min(max((th-soi)/w/P['inj_ramp'], 1e-4), 1)*P['nozzle_area']*P['nozzle_cd']*np.sqrt(v2)*P['fuel_rho']; d[8] += q; d[10] += P['mix_ke']*.5*q*v2
    if y[8] > 0 and not C.ign and th >= soi: d[12] = 1/(P['delay_phys']+3.45e-3*(p/1e5)**-1.02*np.exp(2100/T))
    if C.ign:
        Lc = np.cbrt(V); mj = max(y[8], 1e-9)*(1+P['mix_lambda']*AF); kk = max(y[10], 0)/mj; pre = max(y[11], 0)
        q = pre/P['premix_tau']; d[11] -= q; q += P['mix_c']*np.sqrt(kk+k0)/Lc*max(1-xb, 0)*max(y[8]-y[9]-pre, 0); d[9] += q; d[10] -= P['mix_diss']*kk**1.5/Lc*mj; d[:5] += q*dB; d[5] += q*h_fuel
    hc = P['wall_h']*V**-.06*(p/1e5)**.8*T**-.4*(cm+1.4)**.8; cov = np.clip(X(th)/zl-np.arange(nz), 0, 1)
    Q = hc*(Acr*(T-S['crownSurfaceT'])+Avf*(T-S['valveTemp'])+Acv*(T-S['coverSurfaceT'])+np.pi*B*zl*np.sum(cov*(T-Tz))); d[5] -= Q; d[17] = Q
    d[5] -= p*dVdt; d[13] = p*dVdt
    if gx or ps:  # residual zone follows the pressure isentropically; dp/dt from the ideal-gas balance
        dm = d[:5].sum(); dT = (d[5] - sum(d[:5]*(gas_u(T))))/(m*cv); d[7] = (k-1)/k*(dm/m + dT/T - dVdt/V)
    return d*dt
def gas_u(T):  # specific internal energy of each of the five species
    gas.TP = T, 1e5; return (gas.partial_molar_enthalpies[ix] - ct.gas_constant*T)/Mw
def run(y, a, b, ev=None, out=None):
    if b-a < 1e-9: return y, b, None
    s = solve_ivp(rhs, (a, b), y, method='LSODA', rtol=2e-6, atol=1e-9*np.maximum(np.abs(np.array([5,5,.1,1,1,1e6,5,7,.2,.2,1e3,.1,1,1e6,5,1e6,5,1e6])), 1e-3), max_step=3., events=ev)
    if out is not None: out.append((s.t, s.y))
    return s.y[:, -1], s.t[-1], s
def cycle(y, rec=None):
    C.ign = C.injecting = False; Tg[0] = 1000.; m5 = y[:5].copy(); C.xR = m5/m5.sum(); T, *_ = state(m5, y[5], Vc+A*X(evo)); y[6] = m5.sum(); y[7] = np.log(T); y[8:] = 0
    t = evo; seg = []
    for b in sorted([spo, spc, evc]): y, t, _ = run(y, t, b, None, seg)
    trapped = y[:5].sum(); pur = 1-y[3]/trapped/prod[3]
    y, t, _ = run(y, t, soi, None, seg); C.injecting = True; y[8] = 1e-9
    e1 = lambda th, y: y[12]-1; e1.terminal = True; e2 = lambda th, y: y[8]-mf; e2.terminal = True
    for _ in range(4):
        y, t, s = run(y, t, evo+360, [e1, e2] if not C.ign else [e2, lambda th, y: 1.], seg) if C.injecting or not C.ign else run(y, t, evo+360, None, seg)
        if not C.ign and y[12] >= 1-1e-6: C.ign = True; T, p, *_ = state(y[:5], y[5], Vc+A*X(t)); C.p1, C.V1, C.T1 = p, Vc+A*X(t), T; y[11] = y[8]
        if C.injecting and y[8] >= mf*(1-1e-7): C.injecting = False; injEnd = t-360
        if t >= evo+360-1e-9: break
    if rec is not None: rec.extend(seg)
    return y, trapped, pur, injEnd
t0 = time.time(); T0 = 950.; m0 = S['trapped']; y = np.zeros(N); y0m = m0*(.6*air+.4*prod); gas.TPY = T0, 9e5, setY(y0m); y[:5] = y0m; y[5] = m0*gas.int_energy_mass
last = 0
for c in range(14):
    y, trapped, pur, injEnd = cycle(y.copy())
    if abs(trapped/last-1 if last else 1) < 2e-5: break
    last = trapped
res = y.copy(); rec = []; y, trapped, pur, injEnd = cycle(y.copy(), rec)
th = np.concatenate([a for a, _ in rec]); Ys = np.concatenate([b for _, b in rec], 1); Tg[0] = 1000.; pv = []
for i in range(len(th)): 
    if th[i] > 330 or i % 5 == 0: T, p, *_ = state(Ys[:5, i], Ys[5, i], Vc+A*X(th[i])); pv.append((th[i], p, T))
pv = np.array(pv); i = pv[:, 1].argmax(); per = 60/rpm
Tex = brentq(lambda T: h_of(T, .7*air+.3*prod)-h_of(298.15, .7*air+.3*prod)-y[15]/y[14], 300, 1500)
pc = float(np.interp(360, pv[:, 0], pv[:, 1]))
mine = dict(imep_bar=y[13]/(A*St)/1e5, pmax_bar=pv[i, 1]/1e5, theta_pmax=pv[i, 0]-360, p_tdc_bar=pc/1e5, trapped_kg=trapped, purity=pur, air_kg_per_cycle=y[16], exhaust_T_K=Tex, wall_J=y[17], Tmax_mean_K=pv[:, 2].max(), inj_end=injEnd)
E = S['energyBalance']; js = dict(imep_bar=S['imep']/1e5, pmax_bar=S['pmax']/1e5, theta_pmax=S['thetaPmax'], p_tdc_bar=D['trace']['p'][0]/1e5, trapped_kg=S['trapped'], purity=S['purity'], air_kg_per_cycle=S['delivered'], exhaust_T_K=S['texh']+P['T_exh_loss'], wall_J=E['wall']*mf*P['LHV'], Tmax_mean_K=max(D['trace']['T']), inj_end=S['injEnd'])
out = {k: dict(cycle_js=round(js[k], 4), second_code=round(float(mine[k]), 4), gap_pct=round(100*(float(mine[k])/js[k]-1), 2)) for k in js}
print(f'load {L} %  {c+1} cycles, {calls} evaluations, {time.time()-t0:.0f} s')
for k, v in out.items(): print(f"{k:18s}{v['cycle_js']:14.4g}{v['second_code']:14.4g}{v['gap_pct']:8.2f} %")
(root/f'validation/cycle/second_code_{L}.json').write_text(json.dumps(out, indent=1))
