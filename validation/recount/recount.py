"""Ten headline numbers of the page, worked out again by somebody who built nothing here, by another route than ours.
   python validation/recount/recount.py          prints the table, largest miss first, and writes recount.json beside this file
Needs numpy only and imports no code of this project. What it reads: the page's own words (to see that they still stand there), the page's last solved numbers
(page/app/.numbers-*.json, if there), and the solids in dense/out/*.npz (shapes, for weights and for the balance point of the connecting rod).
Every printed input is typed in below with its page. It was looked up in the maker's paper itself, not copied from params/engine.json."""
import json, re, sys, math, glob, time
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]; T0 = time.time()
TR = 'Wartsila, RT-flex96C and RTA96C Technology Review, 2007'; B1 = 'Wartsila, RT-flex96C-B Marine Installation Manual, version a2, 2012, part 1'; B2 = B1.replace('part 1', 'part 2'); RTA = 'Sulzer, RTA96C Marine Installation Manual, issue V.04 (the camshaft sister engine)'
g = 9.80665; tonnes = lambda F: float(F/g/1e3)

# ---------------------------------------------------------------- printed inputs, read in the papers named
N_CYL, BORE, STROKE, RPM = 14, .960, 2.500, 102.                       # TR p. 23, B1 p. 1-7
BMEP, PMAX, SFOC, LHV = 18.6e5, 145e5, 171., 42.7e6                    # TR p. 5 and 23
P_CYL, P_ENG, BHP = 5720e3, 80080e3, 108920                            # TR p. 23 (bhp: metric horsepower)
A_, I_, K_, LEN14 = 25914, 723, 676, 27413                             # TR p. 23; B1 p. 1-8 and B2 p. 18-2 (+-10 mm)
M_PISTON, M_CROSSHEAD, M_ROD = 5450., 7420., 7900.                     # B2 p. 18-3, complete pieces of the 14-cylinder engine
HEAT = dict(jacket=12628e3, oil=8741e3, radiation=563e3); AIR_MAX = 616e3/3600    # B1 p. 7-2, 7-3 (tropical design figures)
SHEET = dict(pmax=140.2, before=460., scav=3.6e5, pcomp=119.3)         # RTA p. L-15, read off the drawn curves at 101 to 101.6 rpm; engine, rating and fuel are left blank on that sheet
SHAFT = {'driving end': {4: 132.5, 6: 187.0, 7: 214.6}, 'free end': {4: 118.2, 5: 145.6, 6: 171.9, 7: 200.0}}   # t by number of throws, B2 p. 18-3
F1V = 15e3                                                             # N, free force once a turn, 14 cylinders, B1 p. 5-2
# not printed: worked out from print or assumed by the project, taken over here
ROD, ROD_D, CR, EVC, EVO = 2.900, .370, 18.37, 262.2, 120.             # rod length from the maker's moment table; rod thickness off his section; compression and valve closing fitted, valve opening assumed (params/engine.json)

r, w, AREA, AROD = STROKE/2, 2*math.pi*RPM/60, math.pi*BORE**2/4, math.pi*ROD_D**2/4
# ---------------------------------------------------------------- 1. movement, by differences of the geometry
N = 7200; th = np.arange(N)*2*math.pi/N; dg = np.degrees(th); beta = np.arcsin(r*np.sin(th)/ROD); down = r+ROD-r*np.cos(th)-ROD*np.cos(beta)
d1 = lambda f: (np.roll(f, -1)-np.roll(f, 1))/(4*math.pi/N); d2 = lambda f: (np.roll(f, -1)-2*f+np.roll(f, 1))/(2*math.pi/N)**2
v = d1(down)*w; a = d2(down)*w*w

# ---------------------------------------------------------------- 2. weights out of the solids
def volume_moments(v, f):
    """volume, centre and second moments of a closed mesh, sum over tetrahedra; mm in, m out"""
    v = v.astype(float)/1e3; o = v.mean(0); p, q, s = (v[f[:, k]]-o for k in range(3)); d = (p*np.cross(q, s)).sum(1)/6; V = d.sum(); t = p+q+s
    c = (d[:, None]*t).sum(0)/4/V; M2 = sum((z*d[:, None]).T@z for z in (p, q, s, t))/20; return abs(V), c+o, (M2-V*np.outer(c, c))*np.sign(V)
DENSITY = [('cast', 7.2), ('stainless', 7.9), ('hot_steel', 7.9), ('brass', 8.5), ('bronze', 8.8), ('copper', 8.9), ('white_metal', 7.4), ('rubber', 1.2), ('gasket', 1.8), ('lagging', .15), ('glass', 2.5), ('dial', 2.7), ('plate_text', 2.7), ('cable', 2.5), ('hose', 2.5), ('plastic', 1.2), ('lamp', .5), ('oil', .9)]
rho = lambda m: 1e3*next((d for k, d in DENSITY if m.startswith(k)), 7.85)          # handbook figures, t/m3; everything not named is steel
GROUPS = 'bedplate frame shaft running block piston cover valve fuel turbo air exhaust gallery pipes wiring'.split(); solid = {}; missing = []; W = {}
FORGED = re.compile(r'(crank_web\w*_\d+|crankpin|main_journal|journal_with_coupling_flange|thrust_shaft|free_end_shaft)$')
for s in GROUPS:
    try:
        d = np.load(ROOT/f'dense/out/{s}.npz'); meta = json.loads(str(d['meta'])); n = np.bincount(d['part'], minlength=len(meta)); t = 0.
        for i, q in enumerate(meta):
            if not n[i]: continue
            printed = re.search(r'\[mass ([\d.]+) kg: ', q.get('note') or ''); m = float(printed[1]) if printed else volume_moments(d[f'v{i}'], d[f'f{i}'])[0]*rho(q['material'])
            t += m*n[i]
            if s == 'shaft' and FORGED.match(q['name']): W['crank'] = W.get('crank', 0)+m*n[i]
            if s == 'shaft' and q['name'] == 'intermediate_shaft': W['ship'] = m*n[i]
        solid[s] = float(t/1e3)
    except Exception as e: missing.append(f'{s} ({type(e).__name__})')
last = json.load(open(HERE/'recount.json')).get('solids_t', {}) if (HERE/'recount.json').exists() else {}; borrowed = []
for m in list(missing):                                                # a group that is being rebuilt just now: its weight at the last run stands in, and the output says so
    s = m.split(' ')[0]
    if s in last: solid[s] = last[s]; missing.remove(m); borrowed.append(s)
mass_solids = sum(solid.values())-W.get('ship', 0)/1e3
# balance point and turning inertia of the connecting rod: the shape is ours, the weight is the maker's
rod_c, rod_k2, rod_from = 1.562, 1.736, 'typed in: the solids could not be read'
try:
    kinds = json.load(open(ROOT/'dense/motion.json'))['kinds']['running']; d = np.load(ROOT/'dense/out/running.npz'); names = [q['name'] for q in json.loads(str(d['meta']))]; mats = [q['material'] for q in json.loads(str(d['meta']))]
    e = np.load(ROOT/'dense/out/shaft.npz'); en = [q['name'] for q in json.loads(str(e['meta']))]; pin = e['T'][(e['part'] == en.index('crankpin')) & (e['cyl'] == 1)][0][:3, 3]/1e3; k = names.index('crosshead_pin'); xh = d['T'][(d['part'] == k) & (d['cyl'] == 1)][0]; ctr = (d[f'v{k}'].max(0)+d[f'v{k}'].min(0))/2; xh = (xh[:3, :3]@ctr+xh[:3, 3])/1e3
    M, S, Q = 0., np.zeros(3), np.zeros((3, 3)); cache = {}
    for i, T, c in zip(d['part'], d['T'].astype(float), d['cyl']):
        if c != 1 or kinds.get(names[i]) != 'rod': continue
        if i not in cache: cache[i] = volume_moments(d[f'v{i}'], d[f'f{i}'])
        V, o, Z = cache[i]; m = V*rho(mats[i]); p = T[:3, :3]@o+T[:3, 3]/1e3; M += m; S += m*p; Q += rho(mats[i])*T[:3, :3]@Z@T[:3, :3].T+m*np.outer(p, p)
    c = S/M; Q -= M*np.outer(c, c); u = np.array([xh[0]-pin[0], 0, xh[2]-pin[2]]); u /= np.linalg.norm(u); rod_c, rod_k2, rod_from = float((c-pin)@u), float((Q[0, 0]+Q[2, 2])/M), f'solids, {M/1e3:.2f} t'
except Exception as e: missing.append(f'rod ({type(e).__name__}: {e})')

# ---------------------------------------------------------------- 3. pressure in the cylinder: a first-law sum of my own, one zone, burning in two steps
R = 8.314462; VIB = dict(N2=(3393,), O2=(2273,), CO2=(960, 960, 1932, 3380), H2O=(2295, 5262, 5404)); TG = np.linspace(200, 3500, 3301)       # temperatures of the vibrations of each molecule, K
UM = {k: R*((3. if k == 'H2O' else 2.5)*TG+sum(q/np.expm1(q/TG) for q in h)) for k, h in VIB.items()}                                       # J/mol: turning, flying and vibrating molecules
def gas(fuel, burnt, mol):                                             # mol of N2, O2, CO2, H2O; fuel 86.5 % carbon, 13.3 % hydrogen by weight (assumed)
    C, H = .865*fuel/.012011*burnt, .133*fuel/.001008*burnt; return dict(N2=.79*mol, O2=.21*mol-C-H/4, CO2=C, H2O=H/2)
def cycle(eta=.954, wall=.08, held=.6, tail=10., start=1.5, rise=6., T1=370., ps=SHEET['scav'], pmax=PMAX):
    """The peak is a limit that the engine keeps by its timing, so I write it so: from `start` degrees after the top the pressure climbs to the printed peak in `rise` degrees and stays there until the
    share `held` of the fuel is burnt; the rest burns off, 63 % of it in every `tail` degrees. The fuel is not put in: it is the amount that gives the printed power.
    eta: share of the piston's work that reaches the flywheel; wall: share of the heat lost to the walls; T1: temperature when the valve shuts. All of these are assumed, and varied below"""
    step = 1.; ph = np.radians(np.arange(EVC-360, EVO+step/2, step)); D = np.degrees(ph); V = AREA*(r+ROD-r*np.cos(ph)-np.sqrt(ROD**2-(r*np.sin(ph))**2)+STROKE/(CR-1)); mol = ps*V[0]/R/T1; need = P_CYL/eta/(RPM/60)
    shape = np.where(D > -20, np.exp(-((D-15)/45)**2), 0); shape /= shape.sum(); u298 = {k: float(np.interp(298.15, TG, UM[k])) for k in UM}
    def run(sfoc):
        fuel = sfoc/1e3*P_CYL/3.6e6/(RPM/60); heat = fuel*LHV; lose = wall*heat*shape; T, p, X = T1, ps, 0.; P = [ps]; x = gas(fuel, 0, mol); U = sum(k*UM[j] for j, k in x.items()); p0 = None
        for i in range(1, len(D)):
            dV = V[i]-V[i-1]; before = float(np.interp(T, TG, U))-lose[i]; n = sum(x.values()); zero = sum(k*u298[j] for j, k in x.items()); newX = X
            if D[i] > start and X < 1:
                p0 = p0 or p
                if X < held:                                           # pressure given, heat follows from it
                    want = max(p0+(pmax-p0)*min(1, (D[i]-start)/rise), 0); t = want*V[i]/n/R; newX = min(max(X+(float(np.interp(t, TG, U))+.5*(p+want)*dV-before)/heat, X), held)
                    if newX == held: newX = held
                else: newX = 1-(1-X)*math.exp(-step/tail)              # heat given, pressure follows from it
            if newX != X: x = gas(fuel, newX, mol); U = sum(k*UM[j] for j, k in x.items()); before += sum(k*u298[j] for j, k in x.items())-zero; n = sum(x.values())
            T = float(np.interp(before+heat*(newX-X), U+.5*(p+n*R*TG/V[i])*dV, TG)); p = n*R*T/V[i]; X = newX; P.append(p)
        P = np.array(P); q = np.full(N, ps); k = dg >= EVC; q[k] = np.interp(dg[k], D+360, P); k = dg <= EVO; q[k] = np.interp(dg[k], D, P); k = (dg > EVO) & (dg < 150); q[k] = ps+(P[-1]-ps)*(1+np.cos(math.pi*(dg[k]-EVO)/(150-EVO)))/2        # after the valve opens: a smooth fall to the pressure of the fresh air at 150 degrees (assumed)
        return q, X, float((q*d1(down)).sum()*AREA*2*math.pi/N)
    lo, hi = 120., 260.
    for _ in range(14): sfoc = (lo+hi)/2; q, X, got = run(sfoc); lo, hi = (sfoc, hi) if got < need else (lo, sfoc)
    full = gas(sfoc/1e3*P_CYL/3.6e6/(RPM/60), 1, mol); return dict(p=q, sfoc=sfoc, burnt=X, open=abs(got/need-1), peak=float(q[dg < 60].max()/pmax-1), excess=float(.21*mol/(full['CO2']+full['H2O']/2)))
def train(p, ps=SHEET['scav'], lumped=None):
    """forces of piston, crosshead and rod as three stiff bodies. lumped=(up and down): the rod without weight, that mass riding on the crosshead pin instead, as the page does it"""
    push = (p-ps)*AREA+(ps-1e5)*AROD; m = M_PISTON+M_CROSSHEAD if lumped is None else lumped; mr = M_ROD if lumped is None else 0.; F = push-m*a+m*g; c = rod_c
    # pin of the crank at (r sin, r cos), pin of the crosshead at (0, z). Turning of the rod about its own balance point gives the sideways force H
    xc, zc = r*np.sin(th)*(1-c/ROD), r*np.cos(th)+c*np.cos(beta); ax, az, al = d2(xc)*w*w, d2(zc)*w*w, d2(beta)*w*w; Bz = mr*(az+g)+F
    H = (np.sin(beta)*((ROD-c)*F+c*Bz)+c*np.cos(beta)*mr*ax-mr*rod_k2*al)/(ROD*np.cos(beta)); Bx = mr*ax-H; torque = -(r*np.cos(th))*Bx+r*np.sin(th)*Bz
    return dict(push=push, pin=np.hypot(F, H), side=H, crankpin=np.hypot(Bx, Bz), torque=torque)
CASES = [('as assumed', {}), ('friction 3 % instead of 4.6', dict(eta=.97)), ('friction 7 %', dict(eta=.93)), ('walls take 5 %', dict(wall=.05)), ('walls take 11 %', dict(wall=.11)), ('45 % burnt at the peak', dict(held=.45)), ('75 % burnt at the peak', dict(held=.75)), ('tail half as long', dict(tail=5.)), ('tail twice as long', dict(tail=20.)), ('walls take 5 % and tail half as long', dict(wall=.05, tail=5.)),
         ('fuel lights at the top', dict(start=0.)), ('fuel lights 4 degrees after it', dict(start=4.)), ('air 20 degrees cooler', dict(T1=350.)), ('air 20 degrees hotter', dict(T1=390.)), ('peak 146.2 bar, as the page has it', dict(pmax=146.15e5))]
runs = []
for name, kw in CASES:
    c = cycle(**kw); f = train(c['p']); L = train(c['p'], lumped=17960.); late = (dg > 60) & (dg < 150)
    runs.append(dict(case=name, fuel_g_kWh=c['sfoc'], unmet=max(c['open'], abs(c['peak'])), burnt=c['burnt'], excess_air=c['excess'], pin_t=tonnes(f['pin'].max()), pin_at=float(dg[f['pin'].argmax()]), pin90_t=tonnes(f['pin'][N//4]), pin270_t=tonnes(f['pin'][3*N//4]), side_t=tonnes(f['side'].max()), side_at=float(dg[f['side'].argmax()]), side_late_t=tonnes(f['side'][late].max()), side_back_t=tonnes(-f['side'].min()), piston_rod_t=tonnes((f['push']-M_PISTON*a).max()), gas_t=tonnes(f['push'].max()), crankpin_t=tonnes(f['crankpin'].max()), lumped_pin_t=tonnes(L['pin'].max()), lumped_side_t=tonnes(L['side'].max()), power_ratio=float(f['torque'].mean()*w/(P_CYL/kw.get('eta', .954)))))
good = [q for q in runs if q['unmet'] < 5e-3]; one = runs[0]; span = lambda k: [round(min(q[k] for q in good), 1), round(max(q[k] for q in good), 1)]

# ---------------------------------------------------------------- 4. air: what is left of the fuel's heat goes out with the gas
def air_flow(before=SHEET['before'], share=1., scav=45., sfoc=SFOC):
    """kg/s. Round the cylinders only, so that neither turbocharger nor air cooler enters: fuel heat = work + water + oil + radiation + heat carried by the gas"""
    fuel = sfoc/1e3*P_ENG/3.6e6; left = fuel*LHV-P_ENG-share*sum(HEAT.values()); T2, T1 = before+273.15, scav+273.15; h = lambda x, T: sum(n*(np.interp(T, TG, UM[k])+R*T) for k, n in x.items()); lo, hi = 50., 400.
    for _ in range(50):
        m = (lo+hi)/2; mol = m/.02885; x, y = gas(fuel, 1, mol), gas(fuel, 0, mol); C = h(x, T2)-h(x, 298.15)-h(y, T1)+h(y, 298.15); lo, hi = (m, hi) if C < left else (lo, m)
    return m
air = air_flow(); air_band = [air_flow(before=480.), air_flow(before=430., share=.85)]

# ---------------------------------------------------------------- what the page says, and whether it still says so
def text(f):
    try: return (ROOT/f).read_text(encoding='utf8')
    except OSError: return ''
live = {}; nf = sorted(glob.glob(str(ROOT/'page/app/.numbers-*.json')))
if nf: live = json.load(open(nf[-1])); live = dict(live['sum'], rod=max(live['force']['rod']), gas=max(live['force']['gas']), rod90=live['force']['rod'][len(live['force']['rod'])//4])
LIVE = dict(engine_kW=80077.14, bsfc=171.792, pmax=14615388., airflow=153.173, rod=7.0209e6, gas=1.0343e7, rod90=2.3691e6)      # as found on 25 December 2026, if the file is not there
now = lambda k: live.get(k, LIVE[k]); stale = []
def says(f, needle):
    if needle not in text(f): stale.append(f'{f}: "{needle}"')
says('page/app/virtual.mjs', 'metres long, as high as'); says('page/app/virtual.mjs', 'The maker rates her at'); says('page/app/main.js', 'Fire pushes with'); says('page/app/main.js', 'tonnes an hour'); says('page/app/notes/upper.json', '167 kg of air a second, 7 kg in each cylinder a turn'); says('page/app/marks.js', 'she breathes 590 tonnes of air an hour')
says('page/app/notes/lower.json', 'about 700 tonnes at the worst moment'); says('page/app/notes/lower.json', 'shoves sideways with up to 115 tonnes'); says('page/app/notes/lower.json', 'The whole engine, 2300 tonnes'); says('page/app/notes/lower.json', 'keeps 415 tonnes of steel'); says('README.md', '285 tonnes, once a turn'); says('page/app/marks.js', 'It stops twice in every turn, with')

# ---------------------------------------------------------------- the ten
kick = lambda m, rpm: tonnes(m*r*(2*math.pi*rpm/60)**2); ALL = M_PISTON+M_CROSSHEAD+M_ROD
steps = {k: (x[6]-x[4])/2 for k, x in SHAFT.items()}; crank_series = sum(x[6]+steps[k] for k, x in SHAFT.items()); V_S = AREA*STROKE; p_bmep = BMEP*V_S*RPM/60*N_CYL
fuel_page = now('engine_kW')*now('bsfc')/1e6; rows = []
def row(id, page_text, where, page, unit, kind, ours, route, other, source, cause, verdict, band=None):
    rows.append(dict(id=id, page_text=page_text, where=where, page_value=round(page, 4), unit=unit, kind=kind, our_route=ours, other_route=route, other_value=None if other is None else round(other, 4), other_band=band and [round(x, 1) for x in band], miss_percent=None if other is None else round(100*(page/other-1), 2), source=source, cause=cause, verdict=verdict))
row('air', '167 kg of air a second, 7 kg in each cylinder a turn', 'card of the scavenge air receiver, what it rests on (page/app/notes/upper.json); beside it: "she breathes 590 tonnes of air an hour" (question at the cooler, page/app/marks.js) and a gauge that shows '+f"{now('airflow'):.0f} kilograms every second", 167, 'kg/s', 'calculated', 'pressure model, flow through ports and valve',
    'heat sum round the cylinders: fuel heat less work, less water, oil and radiation as printed, is carried away by the gas, whose temperature is printed too', air, f'{B1}, p. 7-2 and 7-3 (heat; tropical design figures); {RTA}, p. L-15 (460 degrees C before the turbine); {TR}, p. 23 (fuel)',
    'Shown for part of it: the sentence is older than the model. The file it names, validation/cycle/point_100.json, gave 167.12 kg/s until the morning of 24 December and gives 153.24 now. The rest: cause not known.', 'WRONG: the page contradicts itself (167, 153 and 590 t an hour, which is 164). My heat sum gives less than all three, but it is rough and its gas temperature comes from a specimen sheet without an engine number. The maker prints 616 tonnes an hour (171 kg/s) as a tropical design figure. So 124 to 171 is what outside figures allow.', air_band)
row('crosshead_push', 'It carries the whole push of the piston, about 700 tonnes at the worst moment', f"card of the crosshead pin (page/app/notes/lower.json); the question at the crosshead shows {now('rod')/9810:.0f} tonnes", 700, 'tonnes', 'calculated', 'model/dynamics.js: all mass that goes up and down, 17 960 kg, rides on the pin', 'own pressure curve from printed peak and power; piston, crosshead and rod as three stiff bodies with the printed weights', one['pin_t'], f'{B2}, p. 18-3 (weights); {TR}, p. 5 and 23',
    f"Shown: the page counts about 5 tonnes of the connecting rod as if they sat above this bearing. They hang below it. The same sum done the page's way gives {one['lumped_pin_t']:.0f} tonnes. The project's own later sum (validation/engine/crank_train.md) has 8.02 MN, {8.02e6/g/1e3:.0f} tonnes.", 'WRONG: too low. About 800 tonnes.', span('pin_t'))
row('side_push', 'The slanting rod shoves sideways with up to 115 tonnes, first one way, then the other', 'card of the slipper, also guide rail and side stopper (page/app/notes/lower.json)', 115, 'tonnes', 'calculated', 'model/dynamics.js, rod as a weightless link', 'the same three stiff bodies, the rod turning about its own balance point', one['side_t'], f'{B2}, p. 18-3; balance point of the rod from the solids',
    f"Shown: done the page's way, with 17 960 kg on the pin and no weight in the rod, my sum gives {one['lumped_side_t']:.0f} tonnes. The project's own later sum has 996 kN, {996e3/g/1e3:.0f} tonnes.", 'WRONG: too high. About 100 tonnes. "First one way, then the other" is right, but the other way it is '+f"{one['side_back_t']:.0f} tonnes.", span('side_t'))
row('length', 'A ship’s engine, 27 metres long', 'first line of the page', 27, 'm', 'no mark; measured on our solids, which follow print', 'dense/layout.py, free end to coupling', 'maker\'s bedplate length and the two overhangs: 25 914 + 723 + 676 mm', (A_+I_+K_)/1e3, f'{TR}, p. 23; the later manual prints 27 413 +-10 mm ({B2}, p. 18-2)', 'Rounding to whole metres.', 'right')
row('missing_cylinder', 'Take one away and thirteen shove the hull with 285 tonnes, once a turn', 'README.md; the card of the connecting rod says 287, "at 98 turns a minute"', 285, 'tonnes', 'calculated', 'model/dynamics.js, sum over all cylinders', 'one line: weight of piston, crosshead and rod x crank radius x speed of turning squared, at 98.3 turns a minute', kick(ALL, 98.3), f'{B2}, p. 18-3 (5.45 + 7.42 + 7.90 t)', f'Shown: the page counts 21 120 kg a cylinder (17 960 up and down, which takes in oil and pipes, and 40 % of the rod), the maker prints 20 770. With 21 120 the same line gives {kick(21120, 98.3):.0f} tonnes.', f'right, at 98 turns a minute; the README does not say so. At 102 it would be {kick(ALL, 102):.0f}.')
row('peak_pressure', f"Fire pushes with {now('pmax')/1e5:.0f} bar", 'gauge on every cylinder cover (page/app/main.js); the piston crown card says 145, published', now('pmax')/1e5, 'bar', 'calculated; but the peak is a setting of the engine and was taken from print', 'pressure model, fuel timed so that the printed peak comes out', 'none that would be a test. Beside it: the printed peak', PMAX/1e5, f"{TR}, p. 5; the maker's specimen trial sheet draws {SHEET['pmax']} bar at 101.6 rpm ({RTA}, p. L-15)", 'The model aims at 145 and lands one bar above; why, not known.', 'right as a quotation, NOT A TEST: nobody can work out this number, somebody chose it. Should be marked as taken from print.')
row('fuel', f'Fuel {fuel_page:.1f} tonnes an hour', 'gauge on the fuel pipe at full power (page/app/main.js); README: 171.8 g/kWh', fuel_page, 't/h', 'calculated', 'pressure model', 'printed fuel per kilowatt hour x printed power', SFOC*P_ENG/1e9, f'{TR}, p. 23: 171 g/kWh, with a tolerance of +5 %', 'cause not known', f"right, inside the maker's tolerance. My own cylinder sum, told only the printed peak and power, comes out higher: {one['fuel_g_kWh']:.0f} g/kWh, and {span('fuel_g_kWh')[0]:.0f} to {span('fuel_g_kWh')[1]:.0f} when what I assume is varied. It meets page and print only at its lowest edge, with little heat lost to the walls and a short burning together. It is too rough to judge a few per cent.")
row('crankshaft', 'keeps 415 tonnes of steel from touching the soft metal', 'card of the main bearing (page/app/notes/lower.json)', 415, 'tonnes', 'published', 'quotation: 214.6 + 200.0 t', "the maker's shorter shafts: what one more throw adds between 4 and 6 throws, added to the 6-throw half, for both halves", crank_series, f'{B2}, p. 18-3', 'Rounding, and the straight line is only an estimate.', (f"right. Our own solids weigh {W['crank']/1e3:.0f} t, but their webs were drawn to meet this figure, so that is no test." if 'crank' in W else 'right.')+' "415 tonnes on the bearings" leaves out rods, crossheads, pistons and flywheel, which hang on the shaft too.')
gone = [m for m in missing if not m.startswith('rod')]
row('engine_weight', 'The whole engine, 2300 tonnes, stands on plastic', 'card of the resin chock (page/app/notes/lower.json); "You turn 2300 tonnes of engine by hand" (page/app/main.js)', 2300, 'tonnes', 'not marked on the card; published', 'quotation', 'volume of every solid in dense/out x handbook density, without the ship\'s shaft, the room and the tools', None if gone else mass_solids, f'{TR}, p. 23 and {B2}, p. 18-2, where the maker calls it "mass estimated according to nominal dimensions of drawings", with turbochargers, coolers, pipes and platforms, without oil and water', 'cause not known; parts we designed ourselves are in the sum', 'right as a quotation of an estimate. "You turn 2300 tonnes by hand" is WRONG: only the shaft and the running gear turn, the rest stands still.')
row('power', 'The maker rates her at 80,080 kilowatts', 'first line of the page', 80080, 'kW', 'published', 'quotation: 14 x 5720', 'printed mean pressure x swept volume x speed x 14', p_bmep/1e3, f'{TR}, p. 23; the same page prints 108 920 metric horsepower, {BHP*.73549875:.0f} kW', 'The mean pressure is printed with three digits only.', 'right')
rows.sort(key=lambda q: -abs(q['miss_percent'] or 0))

# ---------------------------------------------------------------- seen on the way
turning = (M_PISTON+M_CROSSHEAD+M_ROD)*N_CYL/1e3+414.6
also = [
 ('top speed of the slipper', '14.6 metres a second', f'{v.max():.2f} m/s', 'right'), ('mean piston speed', '8.5 m/s, published', f'{2*STROKE*RPM/60:.2f}', 'right'), ('swing of the rod', 'twenty-five degrees each way', f'{np.degrees(beta.max()):.1f}', 'right, rounded'),
 ('fuel for one push', '160 g', f'{SFOC*P_CYL/1e3/60/RPM:.1f} g', 'right'), ('force on a cover at 145 bar', '1070 tonnes', f'{tonnes(PMAX*AREA):.0f}', 'right'), ('starting air on a piston', '221 tonnes', f'{tonnes(30e5*AREA):.0f}', 'right'),
 ('height, in storeys of 3 m', 'four', f'{(10925+1800)/3000:.1f} from the seat to the valves, {(10925+2594)/3000:.1f} with the oil pan', 'right for the first; the page does not say what it measures'),
 ('kick with only the piston gone, 98.3 a minute', '76 (README), 73 (card)', f'{kick(M_PISTON, 98.3):.0f} tonnes', 'about right; one figure in both places would be better'),
 ('load on the crosshead pin when the swing stops', f"{now('rod')/9810:.0f} tonnes (\"It stops twice in every turn, with ... on it\")", f"{one['pin90_t']:.0f} tonnes at 90 degrees, {one['pin270_t']:.0f} at 270", 'WRONG: the swing stops half way down and half way up; the greatest load comes near the top, while the pin is swinging'),
 ('push down the piston rod', f"\"Down the rod: {now('gas')/9810:,.0f} tonnes\" at the hardest moment (Follow, Force)", f"{one['piston_rod_t']:.0f} tonnes at its foot, of the {one['gas_t']:.0f} that the gas gives; the rest goes into slowing and turning round the piston", 'WRONG name: that gauge shows the gas on the piston, not the push in the rod'),
 ('side push the other way', '"first one way, then the other"', f"{one['side_back_t']:.0f} tonnes", 'right, and less than the first'),
 ('weight that turns or goes up and down', '2300 tonnes', f'about {turning:.0f} tonnes with shaft, rods, crossheads and pistons, without flywheel and wheels', 'WRONG: see engine_weight')]
# claims that name validation/cycle/point_100.json, against what that file says today
old = []
try:
    P = json.load(open(ROOT/'validation/cycle/point_100.json'))['summary']; notes = text('page/app/notes/upper.json')+text('page/app/marks.js'); K = 273.15; m4 = P['airflow']/4; rise = P['TcompOut']-298.15
    for said, today in [('167 kg of air a second, 7 kg in each cylinder a turn', f"{P['airflow']:.0f} kg of air a second, {P['delivered']:.1f} kg in each cylinder a turn"), ('she breathes 590 tonnes of air an hour', f"she breathes {P['airflow']*3.6:.0f} tonnes of air an hour"), ('9.7 bar on a 510 mm disc is 197 kN', f"{P['pExpansionEVO']/1e5:.1f} bar on a 510 mm disc is {P['pExpansionEVO']*math.pi*.51**2/4/1e3:.0f} kN"),
        ('406 degrees C before the turbine', f"{P['texh']-K:.0f} degrees C before the turbine"), ('260 degrees C after the turbine', f"{P['texhAfterTurbine']-K:.0f} degrees C after the turbine"), ('185 degrees C after the compressor, 35 after the cooler', f"{P['TcompOut']-K:.0f} degrees C after the compressor, {P['Tscav']-K:.0f} after the cooler"), ('458 K against 308 K makes the air 1.5 times as dense', f"{P['TcompOut']:.0f} K against {P['Tscav']:.0f} K makes the air {P['TcompOut']/P['Tscav']:.2f} times as dense"),
        ('from 20 to 406 degrees C: 123 mm in all', f"from 20 to {P['texh']-K:.0f} degrees C: {24.5*13e-3*(P['texh']-K-20):.0f} mm in all"), ('42 kg of air a second, 160 degrees hotter after the compressor: 6.7 MW', f"{m4:.0f} kg of air a second, {rise:.0f} degrees hotter after the compressor: {m4*1.005*rise/1e3:.1f} MW"), ('10 775 a minute at full load', f"{round(P['tcSpeed'], -1):,.0f} a minute at full load".replace(',', ' '))]:
        if said in notes and said != today: old.append(dict(page=said, file_today=today, places=notes.count(said)))
except Exception as e: missing.append(f'point_100.json ({type(e).__name__})')
if __name__ == '__main__':
    print(f"{'':17s}{'page':>10s}{'other':>10s}  {'unit':8s}{'miss':>8s}   other route allows")
    for q in rows: print(f"{q['id']:17s}{q['page_value']:10.5g}{q['other_value'] or math.nan:10.5g}  {q['unit']:8s}{math.nan if q['miss_percent'] is None else q['miss_percent']:+7.1f} %   {str(q['other_band'] or ''):16}  {q['verdict'].split('.')[0][:90]}")
    print('\nSeen on the way'); [print(f'  {n}: page {p}; here {h}. {t}') for n, p, h, t in also]
    print('\nOlder than the file they name (validation/cycle/point_100.json)'); [print(f"  {q['places']} x  {q['page']}  ->  {q['file_today']}") for q in old]
    print(f"\ncylinder sum: {one}\nspan of pin, side: {span('pin_t')}, {span('side_t')}; cases that closed: {len(good)} of {len(runs)}; rod: balance point {rod_c:.3f} m above the crankpin ({rod_from})")
    print('weights of the solids, t:', {k: round(x, 1) for k, x in solid.items()}, 'sum without the ship\'s shaft', round(mass_solids, 1))
    if borrowed: print('BEING REBUILT, weight of the last run used:', ', '.join(borrowed), '- run again')
    if missing: print('NOT READ:', ', '.join(missing), '- the weight of the engine is not recounted until all groups are there; run again')
    if stale: print('NO LONGER ON THE PAGE, so the row speaks of an older text:\n  '+'\n  '.join(stale))
    json.dump(dict(_doc='Made by validation/recount/recount.py. page_value against other_value; miss_percent = page over other, less one. Nothing here was measured on an engine.', rows=rows, seen_on_the_way=[dict(zip(('what', 'page', 'here', 'verdict'), x)) for x in also], older_than_their_source=old, cylinder_cases=[{k: round(x, 3) if isinstance(x, float) else x for k, x in q.items()} for q in runs], solids_t={k: round(x, 2) for k, x in solid.items()}, not_read=missing, weight_of_the_last_run_used=borrowed, text_gone=stale), open(HERE/'recount.json', 'w'), indent=1, ensure_ascii=False)
    print(f'{time.time()-T0:.0f} s')
