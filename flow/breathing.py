"""How the engine breathes in the solved flow against the cycle model:  python3 flow/breathing.py RUNDIR [NAME] -> flow/result/breathing-NAME.json
Same ports and valve on both sides: the drawn openings come straight out of model/cycle.js (portOpening, valveOpening). Flow coefficient = computed mass flow / (drawn opening x the model's `orifice` flow between the same two pressures): valve from the mean pressure and temperature
of the cylinder to the pressure set in the exhaust receiver, ports from the pressure set in the scavenge receiver to the mean pressure of the cylinder. It can stand in the model in place of exh_cd and scav_cd. It is NOT checked on a flow bench, and in a pulsating flow it holds for
these pressures and this speed only. Moments with less than 3 % pressure difference are left out of the curve: there the inertia of the gas decides, not the opening."""
import sys, os, json, math, subprocess, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from case import HERE, down
import series, setup as S
def orifice(p1, T1, R, k, p2):
    r = p2/p1
    if r >= 1: return 0.
    s = 1.
    if r > .997: s = (1-r)/.003; r = .997
    r = max(r, .7083-.1287*k); a = r**(1/k); return s*p1/math.sqrt(R*T1)*a*math.sqrt(2*k/(k-1)*(1-r/a))
def model():
    js = "const m=await import(process.argv[1]+'/cycle.js'),d=await import(process.argv[1]+'/defaults.js');const v=o=>Object.fromEntries(Object.entries(o).map(([k,x])=>[k,x.value]));const E=v(d.engine),P={...v(d.cycle),...E};P.bore=.96;P.stroke=2.5;if(P.exhaust_valve_d>5)P.exhaust_valve_d/=1000;const u=[...Array(161).keys()],a=m.portOpening(P),b=m.valveOpening(P,.51);console.log(JSON.stringify({open:P.scav_port_open,cd:[P.exh_cd,P.scav_cd],ports:u.map(x=>a(x/1000)),valve:u.map(x=>b(x/1000))}))"
    return json.loads(subprocess.run(['node', '--input-type=module', '-e', js, os.path.realpath(HERE+'/../model')], capture_output=True, text=True, check=True).stdout)
def main():
    D = os.path.abspath(sys.argv[1]); name = sys.argv[2] if len(sys.argv) > 2 else os.path.basename(D); J, Q = series.load(D); M = model(); B = json.load(open(D+'/bc.json')); e = J['engine']; th = Q['th']; t = Q['t']; u = np.arange(161)
    x = lambda a: float(down(a, e['r'], e['l'])); xp = x(M['open']); V = J['volume_cylinder_start']+math.pi*J['bore_m']**2/4*(Q['down']-Q['down'][0]); yb = Q['prod']/Q['m']; pe = np.interp(t, *B['outlet']['p']); ps = np.interp(t, *B['inlet']['p']); end = min(th[-1], th[0]+360)
    TT = np.arange(200., 3600., 5.); Z = [series.enthalpy(TT, (np.ones_like(TT)*(1-w), np.ones_like(TT)*w)) for w in (0., 1.)]; hh = [np.asarray(z[0], float) for z in Z]; RR = [float(np.ravel(z[1])[0]) for z in Z]      # enthalpy and gas constant are sums over the shares, so the two pure gases, tabled once, give every mixture
    h = lambda T, y: ((1-y)*float(np.interp(T, TT, hh[0]))+y*float(np.interp(T, TT, hh[1])), (1-y)*RR[0]+y*RR[1]); C = []; I = dict(valve=[0., 0.], ports=[0., 0.])
    for a in np.arange(math.ceil(th[0]), end, .5):
        f = lambda y: float(np.interp(a, th, y)); p, m, y, v, l = f(Q['p']), f(Q['m']), f(yb), f(V), float(S.lift(a % 360, e['evo'], e['evc'], e['dO'], e['dC'], e['Lmax'])); R = float(h(900, y)[1]); T = p*v/(m*R); cp = float(h(T+5, y)[0]-h(T-5, y)[0])/10; k = cp/(cp-R)
        un = max(x(a)-xp, 0); Av = float(np.interp(l*1000, u, M['valve'])); Ap = float(np.interp(un*1000, u, M['ports'])); mv, mp, po, pi = f(Q['m_seat']), -f(Q['m_linerSide']), f(pe), f(ps)
        gv = Av*(orifice(p, T, R, k, po) if p > po else -orifice(po, 700., R, k, p)); gp = Ap*(orifice(pi, 312., 287.05, 1.4, p) if pi > p else -orifice(p, T, R, k, pi)); C.append([round(float(a % 360), 1), round(l*1000, 1), round(un*1000, 1), round(p/po, 3), round(pi/p, 3), round(mv/gv, 3) if l > .004 and p > 1.03*po else None, round(mp/gp, 3) if un > .01 and pi > 1.03*p else None])
        if a < th[0]+150 and un > 0:
            for n, g, q in (('valve', mv, gv), ('ports', mp, gp)): I[n][0] += g; I[n][1] += q
    up = [c for c in C if c[5] and c[0] < 180]; out = dict(run=name, mesh=J['mesh'], cells=J['cells'], friction_corrected=os.path.exists(D+'/corrected.txt'), model_uses=dict(valve=M['cd'][0], ports=M['cd'][1]), columns=['crank_deg', 'lift_mm', 'ports_uncovered_mm', 'cylinder_over_exhaust', 'scavenge_over_cylinder', 'valve', 'ports'], valve_at_lift={}, curve=C)
    for want in (20, 44, 70, 110, 139):
        q = [c for c in up if c[1] < 140]
        if len(q) > 1 and q[0][1] <= want <= q[-1][1]: z = [c[1] for c in q]; out['valve_at_lift'][want] = dict(coefficient=round(float(np.interp(want, z, [c[5] for c in q])), 3), pressure_ratio=round(float(np.interp(want, z, [c[3] for c in q])), 2))
    out['while_the_ports_are_open'] = {n: round(a/b, 3) if b > 0 else None for n, (a, b) in I.items()}
    import check_joints; out['mass_lost_at_the_joints_of_the_mesh'] = check_joints.joints(J, Q); out['note'] = 'about 1 % of the air is lost at two joints of the mesh; not corrected, it is part of the error of these figures'
    json.dump(out, open(f'{HERE}/result/breathing-{name}.json', 'w')); print(json.dumps({k: v for k, v in out.items() if k != 'curve'}, indent=1)); [print(c) for c in C[::12]]
if __name__ == '__main__': main()
