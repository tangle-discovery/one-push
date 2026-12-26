"""Does the oil pipe between control unit and exhaust valve open the valve in time and set it down gently?   python dense/know/valve_oil.py
The control piston pushes a column of oil through the arch; the column lifts the valve against its air spring and the gas. Pressure waves run along the pipe (method of characteristics, 40 cells), the pistons follow Newton.
Published: servo oil 200 bar (Technology Review 2007, p. 8-9), air spring about 7 bar (marine installation manual), valve opening 510 mm.
Computed by the model of this engine (model/cycle.js): gas in the cylinder while the valve opens (9.7 bar at the start), gas in the exhaust, 3.2 bar.
Measured on our own solids: bores, volumes, sealing diameter. ASSUMED, nobody published them: lift 140 mm, moving mass, stiffness of the oil with a little air in it, discharge coefficient, friction, length of the pipe, times of opening and closing.
What would settle it: one indicator trace of valve lift and pipe pressure from a running engine. Nothing here has been built."""
import numpy as np
BORE_CONTROL = BORE_VALVE = .160; STROKE, BRAKE = .150, .030     # control piston; the slide throttles over its last 30 mm
PIPE, LENGTH = .052, 3.4; FEED, DRAIN = 8e-4, 5e-4                # arch: bore, length; free area of the control slide in, out
NOSE, DIVE, LEAST, HOLES = .0852, .040, .2e-4, .8e-4              # damper: nose of the plug, how deep it stands in the closed piston, ring gap left, eight mouths of 4.6 at a mean discharge of 0.65
SEAL, SPRING, STEM = .4826, .340, .092; SPRING_P, SPRING_V = 7.5e5, .0161; MASS, LIFT = 320., .140
SUPPLY, RHO, K, C = 200e5, 880., 1.5e9, .65
GAS = ([0, 13.3, 43.7, 81.2, 115.8, 137.3, 140], [9.67, 9.14, 8.19, 6.73, 5.10, 3.79, 3.25])   # cylinder pressure (bar absolute) over the lift, model/cycle.js at full load
EXHAUST = 3.24e5
area = lambda d: np.pi*d*d/4
def run(bore=BORE_CONTROL, stroke=STROKE, pipe=PIPE, shut=.12, end=.24):
    Ac, Av, Ap, As, Ad, Aq, An = map(area, (bore, BORE_VALVE, pipe, SEAL, SPRING, STEM, NOSE)); Asp = Ad-Aq
    c = np.sqrt(K/RHO); N = 40; dt = LENGTH/N/c; sub = 6; h = dt/sub; B = RHO*c/Ap; R = .025*LENGTH/N*RHO/(2*pipe*Ap**2)
    P = np.full(N+1, 5e5); Q = np.zeros(N+1); x = v = y = w = 0.; p1, p2, p3 = 1e5, 5e5, 5e5; out = []; trapped = 0
    for i in range(int(end/dt)):
        t = i*dt; Pn, Qn = P.copy(), Q.copy(); Cp = P[:-2]+B*Q[:-2]-R*Q[:-2]*abs(Q[:-2]); Cm = P[2:]-B*Q[2:]+R*Q[2:]*abs(Q[2:]); Pn[1:-1] = (Cp+Cm)/2; Qn[1:-1] = (Cp-Cm)/(2*B)
        cm = P[1]-B*Q[1]+R*Q[1]*abs(Q[1]); cp = P[-2]+B*Q[-2]-R*Q[-2]*abs(Q[-2])
        for _ in range(sub):
            Q0, QL = (p2-cm)/B, (cp-p3)/B; opening = t < shut; d = (SUPPLY if opening else 2e5)-p1; A = FEED*(1 if y < stroke-BRAKE else max(.03, (stroke-y)/BRAKE)) if opening else DRAIN
            p1 = max(0, p1+h*K/(2e-4+Ac*y)*(C*A*np.sign(d)*np.sqrt(2*abs(d)/RHO)-Ac*w))
            w += h*((p1-p2)*Ac-300*w)/14; y += h*w
            if y < 0: y, w = 0, max(w, 0)
            if y > stroke: y, w = stroke, min(w, 0)
            p2 = max(0, p2+h*K/(1e-3+Ac*(stroke-y))*(Ac*w-Q0))
            under, ring = p3, p3
            if x < DIVE and v < 0: under = p3+RHO/2*(An*v/(C*(LEAST+np.sqrt(max(x, 0)/DIVE)*HOLES)))**2; trapped = max(trapped, under)
            gas = (np.interp(x*1000, *GAS)*1e5-EXHAUST)*As*(1 if x < .002 else .9)+(EXHAUST-1e5)*Aq; spring = (SPRING_P*(SPRING_V/(SPRING_V-Asp*x))**1.4-1e5)*Asp
            v += h*(under*An+ring*(Av-An)-gas-spring+MASS*9.81-800*v)/MASS; x += h*v
            if x < 0: x, v = 0, max(v, 0)
            if x > LIFT: x, v = LIFT, min(v, 0)
            p3 = max(0, p3+h*K/(4e-4+Av*x)*(QL-Av*v))
        Pn[0], Qn[0], Pn[-1], Qn[-1] = p2, (p2-cm)/B, p3, (cp-p3)/B; P, Q = np.maximum(Pn, 0), Qn; out.append((t, x, v, y, p2, p3, spring/Asp+1e5))
    return np.array(out), trapped
def say(shut=.12, **k):
    o, trapped = run(shut=shut, **k); t, x, v, y, p2, p3, sp = o.T; r = dict(lift=x.max()*1000, stroke=y.max()*1000, peak=max(p2.max(), p3.max())/1e5, held=p3[np.argmin(abs(t-shut+.01))]/1e5, spring=sp.max()/1e5, trapped=trapped/1e5)
    if x.max() > .133: r['opens'] = (t[np.argmax(x > .133)]-t[np.argmax(x > .001)])*1000
    c = t > shut; j = np.argmax(c & (x < .0002)); a = np.argmax(c & (x < .133)); r['closes'] = (t[j]-t[a])*1000 if j else np.nan; r['lands'] = -v[max(j-1, 0)]; return r
if __name__ == '__main__':
    print(f'volume the valve needs: {area(BORE_VALVE)*LIFT*1e6:.0f} cm3; a control piston of 75 mm would have to travel {area(BORE_VALVE)*LIFT/area(.075)*1000:.0f} mm, one of 160 mm travels {LIFT*1000:.0f} and a little more for the oil that gives way')
    for name, k in (('control piston 160, stroke 150, pipe bore 52', {}), ('pipe bore 40', dict(pipe=.040))):
        print(name+':', ', '.join(f'{q} {z:.1f}{u}' for q, z, u in ((q, r[q], u) for r in [say(**k)] for q, u in (('lift', ' mm'), ('opens', ' ms from 1 to 133 mm'), ('closes', ' ms'), ('lands', ' m/s'), ('peak', ' bar in the pipe'), ('held', ' bar while open'), ('spring', ' bar in the air spring'), ('trapped', ' bar under the damper nose')) if q in r)))
