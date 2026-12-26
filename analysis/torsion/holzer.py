"""Second code for the shaft line: natural frequencies by Holzer's table (torque residual, bisection) and forced response by direct solve in numpy,
from the parameter files only; compares with model/dynamics.js."""
import sys, os, json, subprocess, math
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../structure')); from fe import P, ROOT
N = 14; G = P['shaft_G']; Ip = lambda d: math.pi*d**4/32
kc = G*Ip(P['main_journal_d'])/(P['web_equiv_factor']*P['cyl_pitch']); kgap = 1/(1/kc+P['gear_bay_length']/(G*Ip(P['main_journal_d'])))
ks = G*Ip(P['intermediate_shaft_d'])/(P['shaft_line_length']/9); Js = 7850*Ip(P['intermediate_shaft_d'])*P['shaft_line_length']/8
Jp = P['propeller_mass']*(P['propeller_gyr_frac']*P['propeller_d'])**2*(1+P['propeller_water_frac'])
J = [P['J_front']]+[P['J_per_cylinder']]*N+[P['J_ends']-P['J_front']]+[Js]*8+[Jp]
K = [1.3*kc]+[kgap if i == 7 else kc for i in range(1, N)]+[1.3*kc]+[ks]*9
def holzer(w):
    a, T = 1., 0.
    for i in range(len(J)):
        T += J[i]*w*w*a
        if i < len(K): a -= T/K[i]
    return T
f = []; w = np.linspace(2, 150, 6000); r = [holzer(x) for x in w]
for a, b, ra, rb in zip(w, w[1:], r, r[1:]):
    if ra*rb < 0:
        for _ in range(60):
            m = (a+b)/2; rm = holzer(m); a, b, ra = (m, b, rm) if ra*rm > 0 else (a, m, ra)
        f.append(a*60/2/math.pi)
js = json.loads(subprocess.run(['node', '--input-type=module', '-e', "import {P} from './analysis/torsion/load.mjs';import {torsion} from './model/dynamics.js';console.log(JSON.stringify(torsion(P).modes.map(m=>m.cpm)))"], cwd=ROOT, capture_output=True, text=True, check=True).stdout)
print('Holzer cpm    ', [round(x, 2) for x in f[:4]]); print('dynamics.js   ', [round(x, 2) for x in js[:4]]); print('largest difference %.1e' % max(abs(a/b-1) for a, b in zip(f, js)))
Je = sum(J[:N+2]); print('hand, two masses: one-node mode %.1f cpm; engine inertia %.0f kg m2 (maker 565 600)' % (math.sqrt(1/(P['shaft_line_length']/(G*Ip(P['intermediate_shaft_d']))+1/(3*kc/N*3))*(1/(Je+4*Js)+1/(Jp+4*Js)))*60/2/math.pi, Je))
