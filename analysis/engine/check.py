"""Fast check of the crank train (about ten seconds):   . ~/shop/env.sh; python analysis/engine/check.py
Laws first, then the second code (model/dynamics.js, written apart from train.py), then turn.json against a fresh calculation. Does not read the solids."""
import json, math, os, subprocess, sys
import numpy as np
import train as T
from train import L, N, H, ROOT
bad = 0
def say(ok, n, t=''):
    global bad; bad += not ok; print('ok  ' if ok else 'FAIL', n, t)
K = json.load(open(H+'/stiffness.json')); say('PLACEHOLDER' not in K, 'stiffness comes from the solids'); say(all(abs(x-1) < .02 for x in K.get('bar_check', [9])[-1:]), 'stiffness method on a plain round bar', str(K.get('bar_check')))
C = T.cycles(); c = C[0]; E = T.engine(c); f = E['f']; w = f['w']
V = T.A*f['down']; work = np.trapezoid(np.r_[f['gas'], f['gas'][0]], np.r_[f['down'], f['down'][0]]); say(abs(f['torque'].mean()*2*math.pi/work-1) < 2e-3, 'work at the crank = work of the gas', f"{f['torque'].mean()*2*math.pi/1e6:.3f} {work/1e6:.3f} MJ")
rs = np.array(L.DEG); say(np.allclose(T.OFF, rs-rs[0]), 'crank angles are those of dense/layout.py')
sh = np.arange(360); mom = np.zeros((360, 2))                                      # shake force = - change of momentum, from places only
for i in range(N):
    a = np.radians(sh+T.OFF[i]); P = np.c_[T.D*T.r*np.sin(a), T.r*np.cos(a)]; z = P[:, 1]+np.sqrt(T.l**2-P[:, 0]**2); g = T.BASE['g']/T.l; u0, u1 = T.BASE['unb'][i]
    mom += T.BASE['mr']*(P*(1-g)+g*np.c_[0*a, z])+np.c_[0*a, T.BASE['mc']*z]+np.c_[T.D*(u0*np.sin(a)+u1*np.cos(a)), u0*np.cos(a)-u1*np.sin(a)]
fr = np.fft.fftfreq(360, 1/360); F2 = np.real(np.fft.ifft(-np.fft.fft(mom, axis=0)*-(fr[:, None]*w)**2, axis=0)); d = np.abs(F2-E['F']).max(); say(d < 500, 'free force = change of momentum', f'largest gap {d:.0f} N (straight lines between whole degrees)')
gx = np.abs(E['B'].sum(0)-E['F']-np.stack([sum(T.at(-f['guide'], i) for i in range(N)), sum(T.at(-f['gas'], i) for i in range(N))-sum(T.BASE['kg'])*9.81-N*(T.BASE['mc']+T.BASE['mr'])*9.81], 1)).max(); say(gx < 1, 'bearings, guides, gas, weight and shake force balance', f'{gx:.2e} N')
# second code. Both carry the rod as a body of its own, with the same weight, balance point and inertia: those of the solids
M = dict(T.BASE); g = M['g']; fr_ = 1-g/T.l; un = float(np.mean([x[0] for x in M['unb']])); M['unb'] = [(un, 0.)]*N; A2 = T.engine(c, M); line = T.chain()
js = f"""import {{P}} from './analysis/torsion/load.mjs';import {{forces,engine,eigenChain,mag}} from './model/dynamics.js';import {{readFileSync}} from 'node:fs';
const q=JSON.parse(readFileSync(0,'utf8')),Q={{...P,...q.P}},c={{theta:q.p.map((_,i)=>i),p:q.p,pScav:q.ps}};Q.conrod={{...P.conrod,mass_kg:q.mr}};Q.piston={{assembly_mass_kg:q.mc-Q.crosshead_mass,ring_set_kg:0}};const f=forces(Q,c,undefined,{{rpm:102}}),e=engine(Q,c,{{rpm:102,phases:q.phi}});
console.log(JSON.stringify({{guide:Array.from(f.guide),torque:Array.from(f.torque),pin:Array.from(f.crankpin),xh:Array.from(f.crossheadBearing),E:e.external,H:e.harm.H.map(mag),X:e.harm.X.map(mag),cpm:eigenChain(q.J,q.k).slice(1,5).map(m=>m.cpm)}}))"""
inp = dict(p=c['p'], ps=c['pscav'], mr=M['mr'], mc=M['mc'], phi=[float(-x % 360) for x in T.OFF], J=line[0].tolist(), k=line[1].tolist(), P=dict(conrod_centre_from_crankpin=g, conrod_radius_of_gyration=(M['I']/M['mr'])**.5, m_reciprocating=M['mc']+M['mr']*g/T.l, conrod_rot_fraction=fr_, m_unbalance_r=un/T.r, first_order_net_rotating=(un/T.r+M['mr']*fr_)/(M['mc']+M['mr']*g/T.l), piston_rod_d=.37))
p = subprocess.run(['node', '--input-type=module', '-e', js], cwd=ROOT, input=json.dumps(inp), capture_output=True, text=True); q = json.loads(p.stdout) if p.returncode == 0 else print(p.stderr) or sys.exit(1)
import report
m = report.moments(A2); a = A2['f']; big = lambda n, x, y, tol: say(np.abs(np.asarray(x)-y).max() <= tol*np.abs(y).max(), 'second code: '+n, f'largest gap {100*np.abs(np.asarray(x)-y).max()/np.abs(y).max():.3f} %')
big('guide force', q['guide'], -a['guide'] if a['guide'][30]*q['guide'][30] < 0 else a['guide'], 1e-3); big('torque', q['torque'], a['torque'], 1e-3); big('load on the crosshead bearing', q['xh'], a['xh'], 1e-3)
big('crankpin load', q['pin'], np.hypot(*a['pin'].T), 1e-3)
big('free forces and moments', [q['E'][k]/1e3 for k in ('M1v', 'M1h', 'M2v', 'M4v', 'F1v', 'F2v')], np.array([m[k] for k in ('M1V', 'M1H', 'M2V', 'M4V', 'F1V', 'F2V')]), 1e-2)
big('guide moments H 1..12', np.array(q['H'][1:13])/1e3, np.array([m[f'MLH{k}'] for k in range(1, 13)]), 1e-2); big('guide moments X 1..12', np.array(q['X'][1:13])/1e3, np.array([m[f'MLX{k}'] for k in range(1, 13)]), 1e-2)
big('natural frequencies of the shaft line', q['cpm'], T.modes(*line)[0][1:5], 1e-6)
p = H+'/turn.json'; D = json.load(open(p)); say(os.path.getsize(p) < 400e3, 'turn.json size', f'{os.path.getsize(p)//1000} kB'); say(D['offset_deg'] == [round(float(x) % 360, 1) for x in T.OFF] and D['journal_y_mm'] == L.PLANES, 'turn.json has the angles and places of dense/layout.py')
for c_, g_ in zip(C, D['loads']):
    e = T.engine(c_); q_, tw = report.journals(e, line); P_ = report.PAGE; dv = max(np.abs(np.array(g_['shaft']['main_z_kN'])-e['B'][:, P_, 1]/1e3).max(), np.abs(np.array(g_['shaft']['torque_kNm'])[:16]-q_[:, P_]/1e3).max(), np.abs(np.array(g_['own']['guide_kN'])-e['f']['guide'][P_]/1e3).max()); say(dv < 1, f"turn.json at {c_['load']:.0%} is fresh", f'largest gap {dv:.2f} kN, kN m')
print('all right' if not bad else f'{bad} wrong'); sys.exit(bad > 0)
