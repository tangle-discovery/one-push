"""Why does bearing 3 of the stopped engine carry more than the maker's guide? His own model (bars on springs, RT-flex96C-B Marine Installation Manual part 2, p. 21-21, figure 4.1 and table 4.1) solved beside ours, one thing changed at a time.
In every row the height of the next shaft bearing is fitted so that bearing 1 carries the same; nothing else is fitted.    python analysis/engine/alignment.py [three]      writes alignment.json"""
import os, sys, json, math, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); import train as T, bend as B
M = B.MAKER; G, E = 9.81, 206e9; N = 14; FLY = 1e3*(T.S['by_name_t']['flywheel']+T.S['by_name_t']['flywheel_ring'])
def bars(per_cyl=M['weight_per_cylinder_N'], bar_heavy=True, d=M['bar'], bay=0., fly=FLY, span=B.AS['line_span'], seat=M['seat'], want=75e3, extra_end=0.):
    """upright only. bay: extra metres between cylinders 7 and 8 for the gear drive (0 in the maker's figure)"""
    y = [0.]; kind = []; I = lambda d: math.pi*d**4/64; A = lambda d: math.pi*d*d/4; sup = []; F = {}; line = T.PD['intermediate_shaft_d']/1e3
    def go(l, d, heavy=True): y.append(y[-1]+l); kind.append((l, d, heavy))
    go(M['bearing_1']*0+.87, .99); F[0] = fly*G+7850*A(M['flange_d'])*M['flange_l']*G; sup.append(1); go(.615, .99); F[2] = M['collar_N']; go(.295, .99); sup.append(3)
    for c in range(N):
        go(.84, d, bar_heavy); F[len(y)-1] = per_cyl; go(.84, d, bar_heavy); sup.append(len(y)-1)
        if c == 6 and bay: go(bay, .99); sup.append(len(y)-1)
    F[len(y)-1] = extra_end; first = 0; n = len(y)+1; K = np.zeros((2*n, 2*n)); f = np.zeros(2*n)          # last node: line shaft bearing, before node 0
    def put(a, b, l, D, heavy):
        k = E*I(D)/l**3*np.array([[12, 6*l, -12, 6*l], [6*l, 4*l*l, -6*l, 2*l*l], [-12, -6*l, 12, -6*l], [6*l, 2*l*l, -6*l, 4*l*l]]); j = [2*a, 2*a+1, 2*b, 2*b+1]; K[np.ix_(j, j)] += k
        if heavy: w = 7850*A(D)*G; f[j] -= w*np.array([l/2, l*l/12, l/2, -l*l/12])
    for e, (l, D, h) in enumerate(kind): put(e, e+1, l, D, h)
    put(n-1, 0, span, line, True)
    for a, w in F.items(): f[2*a] -= w
    K[2*n-2, 2*n-2] += 5e9; one = np.zeros(2*n); one[2*n-2] = 5e9
    def solve(x):
        on = np.ones(len(sup), bool); s = np.array(sup)*2
        for _ in range(30):
            k = K.copy(); k[s[on], s[on]] += seat; u = np.linalg.solve(k, f+one*x); r = -seat*u[s]; new = r > 0
            if (new == on).all(): break
            on = new
        return r*on
    a, b = solve(0.)[0], solve(1e-3)[0]
    x = (want-a)/(b-a)*1e-3; return x, solve(x)
def ours(want=75e3, **k):
    B.AS['line_lift'] = 0.; lift = B.align(want=want, **k); at = [int(round((-T.OFF[N-1] % 360)/10))*10 % 360]; F, _ = B.still(at=range(0, 360, 30)); T_, _ = B.still(at=at); return lift, T_[0][::-1], F[:, ::-1]
if __name__ == '__main__':
    out = []; ser = lambda n, x, r, e=None: (out.append(dict(run=n, line_lift_mm=round(x*1e3, 2), load_kN=(r/1e3).round().tolist(), at_all_angles=None if e is None else [(e.min(0)/1e3).round().tolist(), (e.max(0)/1e3).round().tolist()])), print(f'{n:62s} lift {x*1e3:5.2f}', (r[:8]/1e3).round(), 'last', (r[-2:]/1e3).round(), flush=True))
    kg = json.load(open(H+'/throw_3.json'))['mass_kg']; mine = (kg+T.BASE['mc']+T.BASE['mr'])*G; his = M['weight_per_cylinder_N']+7850*math.pi/4*M['bar']**2*1.68*G; print('weight on a cylinder, kN: ours', round(mine/1e3, 1), 'maker, his point load and the bar of density 7850 of his figure', round(his/1e3, 1), f'{100*(mine/his-1):+.1f} %')
    bay = (T.L.PLANES[8]-T.L.PLANES[7])/1e3
    for w in (10e3, 75e3, 140e3): ser(f"maker's model, bearing 1 at {w/1e3:.0f} kN", *bars(want=w))
    for n, k in (('our gear bay', dict(bay=bay)), ('our weight', dict(per_cyl=M['weight_per_cylinder_N']+mine-his)), ('bar 14 % stiffer', dict(d=M['bar']*1.14**.25)), ('bar 29 % stiffer', dict(d=M['bar']*1.29**.25)), ('line bearing 7 m off', dict(span=7.)), ('line bearing 12 m off', dict(span=12.)), ('no flywheel', dict(fly=0))): ser(f"maker's model, 75 kN, {n}", *bars(**k))
    if 'three' in sys.argv:
        ser('ours, 75 kN, line bearing 9 m off (the one in the report)', *ours()); B.AS['line_span'] = 7.; ser('ours, 75 kN, line bearing 7 m off', *ours()); B.AS['line_span'] = 9.
    json.dump(dict(made_by='analysis/engine/alignment.py', order='bearing 1 first', weight_per_cylinder_kN=dict(ours=round(mine/1e3, 1), maker=round(his/1e3, 1)), runs=out), open(H+'/alignment.json', 'w'), indent=1)
