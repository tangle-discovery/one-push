"""Opening time of the test engine's exhaust valve:  python3 flow/validation/fit_opening.py -> flow/validation/fit_opening.json
Neither paper prints a lift curve or an opening time, so it is fitted. What the papers do print is the measured pressure from the opening of the valve on (figure A.2a of the 2022 paper), so the start pressure is measured, not free: 3.85 bar at 129 degrees.
A one-volume blow-down, with the flow coefficient that reproduces our own three-dimensional run (flow/result/v-rough-o45.t50.json, opening time 45 ms), is fitted to the measured pressure from 128 to 147 degrees with the opening time as the only free number.
NOT used by the fit: every velocity (along and round the cylinder, 130 to 250 degrees) and the pressure after 147 degrees. Those are the test of the solver."""
import sys, os, json, numpy as np; H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, H)
import setup as S
from coeff import orifice
from case import down
from scipy.optimize import least_squares
Q = json.load(open(H+'/result/v-rough-o45.t50.json'))['rough-o45']; M = json.load(open(H+'/validation/measured.json')); om = 465.; th = np.array(Q['p_theta']); pr = np.array(Q['p_cyl_bar']); V0 = Q['volume_start_m3']
q = np.array([x for x in M['p_cyl_start_bar'] if x[0] < 138.9]+[x for x in M['p_cyl_bar'] if x[0] < 147.5])
def sim(dO, cd, p0, T0, end=147.5, pe=1.4e5, k=1.33):
    n = 2000; a = np.linspace(128, end, n); dt = (a[1]-a[0])/om; p = p0*1e5; T = T0; m = p*V0/(287*T); o = []; A = np.pi*.25**2; V_ = V0+A*(down(np.r_[a, a[-1]+om*dt], 1.1, 2.885)-down(128, 1.1, 2.885)); L = S.lift(a, 128, 257, dO*om, .05*om, .065)
    for i in range(n):
        o.append(p); dm = cd*min(np.pi*.285*np.cos(np.pi/6)*L[i], np.pi*(.1023**2-.0176**2))*orifice(p, T, 287., k, pe)*dt; p *= ((m-dm)/m*V_[i]/V_[i+1])**k; m -= dm; T = p*V_[i+1]/(m*287)
    return a, np.array(o)/1e5
def fit(p0, T0): r = least_squares(lambda z: np.interp(q[:, 0], *sim(z[0], cd, p0, T0))-q[:, 1], [.03], x_scale=.01); return float(r.x[0]), float(np.sqrt((r.fun**2).mean()))
g = np.arange(130, 147.3, 1.); r = least_squares(lambda z: np.interp(g, *sim(.045, z[0], 4.35, 1000.))-np.interp(g, th, pr), [.9]); cd = float(r.x[0]); best = fit(3.85, 885.); band = [fit(p, T) for p in (3.8, 3.9) for T in (850., 980.)]
o = dict(flow_coefficient_of_our_run=round(cd, 3), start_pressure_bar=3.85, start_temperature_K=885, opening_time_s=round(best[0], 4), rms_bar=round(best[1], 3), band_s=[round(min(b[0] for b in band), 4), round(max(b[0] for b in band), 4)], band_from='start pressure 3.8 to 3.9 bar, start temperature 850 to 980 K (both runs of the 2022 paper)', with_4_35_bar=[round(v, 4) for v in fit(4.35, 1000.)]); json.dump(o, open(H+'/validation/fit_opening.json', 'w'), indent=1); print(json.dumps(o, indent=1))
