"""One cylinder out: how hard the shaft is twisted, and does the press fit between journal and web hold it? Torque from the solids' masses (train.py), grip from the length measured on the solids.
    python analysis/engine/outage.py      -> outage.json, and its section in validation/engine/crank_train.md"""
import sys, os, json, math
for k in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS'): os.environ[k] = '1'
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); import train as T
L, N, r, l = T.L, T.N, T.r, T.l; G = 206e9; P = {k: v['value'] for k, v in json.load(open(T.ROOT+'/params/structure.json')).items() if isinstance(v, dict) and 'value' in v}; HEAD = '## One cylinder out: does the press fit hold the shaft?'
def grip():
    """m: length of full diameter of the journal inside the web"""
    d = np.load(T.ROOT+'/dense/out/shaft.npz'); M = [m['name'] for m in json.loads(str(d['meta']))]
    def flat(i, c, lo, hi):
        v = d[f'v{i}'].astype(float); q = np.hypot(v[:, 0], v[:, 2]-c); f = d[f'f{i}']; y = v[f[((q > lo) & (q < hi))[f].all(1)]][:, :, 1]; y = y[np.ptp(y, axis=1) > 100]; return y
    y = flat(M.index('main_journal'), 0, L.D_JOURNAL/2-.1, L.D_JOURNAL/2+1.2); y = y[y.min(1) > L.L_JOURNAL/2]; return (y.max()-y.min())/1e3
def pressure(dl):
    """Pa: thick rings by Lame, journal hollow or solid as drawn, web as the ring of equal give found by finite elements (analysis/structure/shrink.py)"""
    q = json.load(open(T.ROOT+'/analysis/structure/results.json'))['shrink']; return q['fem'][-1]['pressure_MPa']*1e6*dl/q['interference_mm']
CACHE = {}
def pressures(rpm, thirteen):
    """cylinder pressure at this speed on the propeller curve; thirteen cylinders each give 14/13 of the usual mean pressure, but never more than at full load"""
    n = rpm/CY[-1]['rpm']; load = min(1, (n*n*(N/(N-1) if thirteen else 1))**1.5); x = [c['load'] for c in CY]; mix = lambda key: np.array([np.interp(load, x, q) for q in np.array([c[key] for c in CY], float).T]).tolist()
    return dict(CY[-1], rpm=rpm, load=load, p=mix('p'), pscav=float(np.interp(load, x, [c['pscav'] for c in CY])))
def twist(rpm, out=None, fuel=None):
    """largest torque in any crankshaft journal, N m, and where. out: position (from the free end) with piston, rod, crosshead and connecting rod taken away; fuel: position that only gets no fuel"""
    t = out is not None or fuel is not None
    if (rpm, t) not in CACHE: c = pressures(rpm, t); CACHE[rpm, t] = c, T.engine(c)
    c, E = CACHE[rpm, t]; E = dict(E, T=E['T'].copy()); J, k = LINE; J = J.copy()
    if out is not None:
        E['T'][out] = 0; mb = T.BASE['mr']*(1-T.BASE['g']/l); J[out+1] -= (mb+(T.BASE['mc']+T.BASE['mr']-mb)/2)*r*r
    if fuel is not None:
        if (rpm, 'dry') not in CACHE: p = np.array(c['p'], float); n = len(p); up = p.copy(); up[1:n//2] = np.minimum(p[1:n//2], p[:n//2:-1][:n//2-1]); CACHE[rpm, 'dry'] = T.cyl(dict(c, p=up.tolist()))['torque']       # expansion on the line of the compression
        E['T'][fuel] = T.at(CACHE[rpm, 'dry'], fuel)
    a = T.along(E, (J, k))[0]; a = a[1:N]; m = np.abs(a).max(1); i = int(m.argmax()); return float(m[i]), i
def section(d):
    """the words for crank_train.md, worst first"""
    w = [HEAD, '', f"Made by `python analysis/engine/outage.py`. Computed; nothing here was built or measured. Solids used: "+', '.join(f"{k} {v}" for k, v in d['solids'].items())+'.', '',
      f"The journals hold in the webs by friction alone. On the solids they lie at full diameter in the web over {d['grip_mm']:.0f} mm; the groove beside the bearing takes the rest. With {d['interference_mm']} mm of interference and friction {d['friction']}, both **assumed**, a joint slips at {d['holds_MNm']} MN m ({d['holds_range_MNm'][0]} to {d['holds_range_MNm'][1]} for friction 0.15 to 0.25). Safety = that over the largest twist in any journal; below 1 the joint would turn.", '',
      '| Case | Speed, a minute | Largest twist, MN m | Safety | for friction 0.15 to 0.25 |', '|---|---|---|---|---|']+[f"| {r['case']} | {r['rpm']:.1f} | {r['torque_MNm']:.2f} | {r['safety']:.2f} | {r['safety_range'][0]:.2f} to {r['safety_range'][1]:.2f} |" for r in sorted(d['rows'], key=lambda r: r['safety'])]
    q = [r for r in d['rows'] if r['case'].startswith('all gear out') and 'allows' in r['case']][0]; u = d['shaft_line']
    w += ['', f"**Is the case real?** At full speed, no: the maker lets a 14-cylinder engine with one cylinder out run at no more than 96 % speed and 90 % power (published for a sister engine of the same maker, `sources/cylinder_out.md`). At that allowed speed our joint still comes to {q['safety']:.2f}. "+('A real engine is allowed to run there, so our joint as assumed is weaker than the real one, or our shaft line behind the engine shakes harder than a real one. It is not a finding about the real engine.' if q['safety'] < 1 else ''), '',
      f"**What it hangs on.** The shaft line behind the engine is assumed (80 m). With other lengths the largest twist at 96 % speed with all gear of one cylinder out is "+', '.join(f"{x['torque_MNm']:.1f} MN m at {x['length_m']} m (safety {x['safety']:.2f})" for x in u)+'.', '',
      f"**Rule.** A factor of 2 is asked for by IACS UR M53 according to a search excerpt; the rule itself could not be opened, so it is not used as a check here. With all cylinders firing ours is {d['rows'][0]['safety']:.2f}: under that factor. The maker's shrink record (interference) and a torsion report of a real ship would settle both halves.", '',
      f"Second code: `model/dynamics.js` with the older masses gives {d['second'][0]:.1f} MN m with all firing and {d['second'][1]:.1f} with the gear of one cylinder out at full speed (`analysis/structure/results.json`). With all firing the two agree. With the gear out they are {100*(d['second'][1]/next(r['torque_MNm']*1e6 if d['second'][1] > 1e3 else r['torque_MNm'] for r in d['rows'] if r['case'].startswith('all gear out') and 'full speed' in r['case'])-1):.0f} % apart: close to a resonance a small difference in stiffness changes the answer much, so take neither figure as firm.", '']
    return '\n'.join(w)
def put(d):
    f = T.ROOT+'/validation/engine/crank_train.md'; s = open(f).read(); i = s.find(HEAD); e = s.find('\n## ', i+5) if i >= 0 else -1; s = (s[:i].rstrip('\n')+'\n\n'+section(d)+(s[e:] if e >= 0 else '')) if i >= 0 else s.rstrip('\n')+'\n\n'+section(d); open(f, 'w').write(s)
if __name__ == '__main__':
    CY = sorted(T.cycles((.2, .3, .4, .5, .6, .7, .8, .9, 1)), key=lambda c: c['load']); C = CY[-1]; LINE = T.chain(); g = grip(); MU = P['shrink_friction']; dl = P['shrink_interference']; p = pressure(dl); hold = lambda mu: mu*p*math.pi*(L.D_JOURNAL/1e3)**2/2*g
    top = C['rpm']; allowed = .96*top; no = lambda i: L.NO(i); rows = []; every = np.arange(60, top+.01, 1.)
    def add(what, rpm, **k): v, i = twist(rpm, **k); rows.append(dict(case=what, rpm=round(rpm, 1), torque_MNm=round(v/1e6, 2), behind_position=i+1, safety=round(hold(MU)/v, 2), safety_range=[round(hold(q)/v, 2) for q in P['shrink_friction_range']])); return v
    s = max((twist(n)[0], n) for n in every); add('all firing, full speed', top); add('all firing, worst speed from 60 up', s[1])
    for name, key in (('no fuel', 'fuel'), ('all gear out', 'out')):
        for lab, sp in (('at the 96 % the maker allows', [allowed]), ('worst speed up to 96 %', [n for n in every if n < allowed]+[allowed]), ('full speed, not allowed', [top])):
            v, i, n = max((twist(n, **{key: i})[0], i, n) for i in range(N) for n in sp); add(f'{name}, worst cylinder (number {no(i)}), {lab}', n, **{key: i})
    seen = set(); rows = [q for q in rows if not ((k := (q['case'].split(',')[0], q['rpm'], q['torque_MNm'])) in seen or seen.add(k))]
    doc = dict(made_by='analysis/engine/outage.py', kind='computed', solids=T.S['made_from'], grip_mm=round(g*1e3, 1), pressure_MPa=round(p/1e6, 1), holds_MNm=round(hold(MU)/1e6, 1), holds_range_MNm=[round(hold(q)/1e6, 1) for q in P['shrink_friction_range']], interference_mm=dl, friction=MU, rows=rows); doc['shaft_line'] = []; keep = T.PD['shaft_line_length']
    for m in (40, 80, 120):
        T.PD['shaft_line_length'] = m*1e3; LINE = T.chain(); v = max(twist(allowed, out=i)[0] for i in range(N)); doc['shaft_line'].append(dict(length_m=m, torque_MNm=round(v/1e6, 2), safety=round(hold(MU)/v, 2)))
    T.PD['shaft_line_length'] = keep; q = json.load(open(T.ROOT+'/analysis/structure/results.json'))['shrink']['largest_torque']; doc['second'] = [q[0]['MNm'], q[2]['MNm']]; put(doc); json.dump(doc, open(H+'/outage.json', 'w'), indent=1)
    print(json.dumps(doc, indent=1))
