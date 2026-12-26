"""Does the crosshead pin ever leave its lower bearing shell? A maker's letter (MAN SL2016-613, p.2) says that at higher speed inertia
moves the pin to the upper shell once per revolution, and that with a turbocharger cut out it stops doing so.
Hand model: piston + rod + crosshead mass carried on the connecting rod, gas pressure from a polytropic line between exhaust closing and TDC.
Needs numpy. Run: python sources/crosshead_lift.py"""
import json, csv, os
import numpy as np
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
E = {k: v.get('value') for k, v in json.load(open(R+'/params/engine.json')).items() if isinstance(v, dict)}
rows = list(csv.DictReader(l for l in open(R+'/validation/data/rta96c_performance_curves.csv') if l[0] != '#'))
r = E['stroke']/2000; L = E['rod_length']/1000; A = np.pi/4*(E['bore']/1000)**2; Ar = np.pi/4*(E['piston_rod_d']/1000)**2
m = 5465 + E['crosshead_mass']; p0 = 1.013
ph = np.radians(np.linspace(130, 0, 1301))                       # degrees before TDC
s = r*(1-np.cos(ph)) + L*(1-np.sqrt(1-(r/L*np.sin(ph))**2))
acc = np.gradient(np.gradient(s, ph), ph)                        # downward acceleration / w^2
def up(rpm, ps, close, eps=E['compression_ratio_geom'], n=1.36):  # largest upward force on the pin, kN, and where
    w = rpm*2*np.pi/60; sc = 2*r/(eps-1); x0 = np.interp(np.radians(close), ph[::-1], s[::-1])
    p = np.where(s > x0, ps, ps*((x0+sc)/(s+sc))**n)
    F = m*(acc*w*w - 9.81) - 1e5*(p*A - ps*(A-Ar) - p0*Ar)
    i = int(np.argmax(F)); return F[i]/1e3, np.degrees(ph[i])
def limit(rpm, close):                                            # scavenge pressure (bar abs) above which the pin stays down
    lo, hi = .5, 12
    if up(rpm, lo, close)[0] < 0: return None
    for _ in range(50):
        mid = (lo+hi)/2; lo, hi = (mid, hi) if up(rpm, mid, close)[0] > 0 else (lo, mid)
    return lo
if __name__ == '__main__':
    rp = [float(x['rpm']) for x in rows if x['pscav_barg']]; ps = [float(x['pscav_barg'])+p0 for x in rows if x['pscav_barg']]
    print('moving mass above the pin joint %.0f kg' % m)
    print('rpm | measured scavenge bar abs | highest scavenge pressure at which the pin still lifts, exhaust closing 110 / 98 / 86 deg before TDC')
    for n in (45, 50, 55, 60, 65, 70, 79, 90, 102):
        meas = '%.2f' % np.interp(n, rp, ps) if n >= 79 else 'none'
        print('%3d | %s | ' % (n, meas) + ' / '.join('%.2f' % v if (v := limit(n, c)) else 'never lifts' for c in (110, 98, 86)))
    for eps in (14, 19): print('sensitivity, 60 rpm, 98 deg, compression ratio %g: force at 1.4 bar %.0f kN' % (eps, up(60, 1.4, 98, eps=eps)[0]))
