"""Called by train.py: runs the loads, compares with the maker's figures, writes turn.json and validation/engine/crank_train.md."""
import csv, json, math, os
import numpy as np
import train as T
from train import L, N, G0, H, ROOT, YM, Y, NO, PE, PD, har
PAGE = np.arange(0, 360, 2)
def tables():
    M = {}
    for q in csv.reader(l for l in open(ROOT+'/validation/data/rtflex96c_external_moments.csv') if l[0] != '#'):
        if q[0] != 'quantity': M[q[0]] = float(q[-1])
    return M
def moments(E):
    a = lambda v, k: float(abs(har(v, k)))/1e3; o = dict(F1V=a(E['F'][:, 1], 1), F1H=a(E['F'][:, 0], 1), F2V=a(E['F'][:, 1], 2), F4V=a(E['F'][:, 1], 4), M1V=a(E['M'][:, 1], 1), M1H=a(E['M'][:, 0], 1), M2V=a(E['M'][:, 1], 2), M4V=a(E['M'][:, 1], 4))
    for k in range(1, 13): o[f'MLH{k}'] = a(E['H'], k); o[f'MLX{k}'] = a(E['X'], k)
    t = E['T'].sum(0); o['torque_variation'] = float(t.max()-t.min())/2e3; return o
PUB = {**T.BASE, 'mc': PE['piston']['assembly_mass_kg']+PE['piston']['ring_set_kg']+PE['crosshead_mass'], 'mr': PE['conrod']['mass_kg']}; PUB['I'] = T.BASE['I']*PUB['mr']/T.BASE['mr']
def tie(E):
    q = json.load(open(H+'/tie.json')); st = json.load(open(ROOT+'/params/structure.json'))['tie_rod_stress']['value']*1e6; At = math.pi*(L.TIE_D/2e3)**2; pre = 2*st*At; up = np.zeros((16, 360))
    for i in range(N): j = i if i < 7 else i+1; g = T.at(E['f']['gas'], i)/2; up[j] += g; up[j+1] += g
    return dict(q=q, pre=pre, up=up, rod=(pre+q['share']*up)/2, soft=(pre+q['share_soft']*up)/2, open=pre/(1-q['share']), open_soft=pre/(1-q['share_soft']))
def journals(E, line):
    """whole torque and twist at the 16 journals"""
    tq, tw = T.along(E, line); kp, kc = T.K['plain']['extrapolated'], T.K['counterweighted']['extrapolated']; o = np.zeros((16, 360)); q = np.zeros((16, 360))
    for j in range(16):
        if j < 8: i = j; q[j] = tq[i]                                              # piece before position i
        else: i = j-1; q[j] = tq[i]
        if j == 15: o[j] = tw[N+1]+tq[N]*T.K['driving_end_compliance']
        elif j == 8: o[j] = tw[8]+tq[7]*.5/kp
        elif j == 7: o[j] = tw[7]-tq[7]*.5/kp
        else: o[j] = tw[i+1]+tq[i]*.5/(kc if T.LUMP[i+1]['kg'] > 32500 and i not in (7, 8) else kp)
    return q, o
def main():
    R = lambda a, d=0: (np.round(np.asarray(a)[..., PAGE], d).astype(int) if d == 0 else np.round(np.asarray(a)[..., PAGE], d)).tolist()
    line = T.chain(); lineM = T.chain(PUB, 'maker'); CY = T.cycles(); runs = []; page = []
    for c in CY:
        E = T.engine(c); q, tw = journals(E, line); th, _, _ = T.forced(E, line); F = None; ti = tie(E); runs.append((E, q, tw, F, ti)); f = E['f']
        page.append(dict(load=c['load'], rpm=round(c['rpm'], 2), own=dict(pressure_bar=R(f['p']/1e5, 1), piston_down_mm=R(f['down']*1e3), guide_kN=R(f['guide']/1e3), pin_x_kN=R(f['pin'][:, 0]/1e3), pin_z_kN=R(f['pin'][:, 1]/1e3), torque_kNm=R(f['torque']/1e3)),
            shaft=dict(torque_kNm=R(q/1e3), twist_mrad=R(tw*1e3, 2), main_x_kN=R(E['B'][..., 0]/1e3), main_z_kN=R(E['B'][..., 1]/1e3)),
            tie_rod_kN=dict(rest=round(ti['pre']/2e3), swing=R((ti['rod']-ti['pre']/2)/1e3)), engine=dict(torque_kNm=R(E['T'].sum(0)/1e3), force_z_kN=R(E['F'][:, 1]/1e3, 1), force_x_kN=R(E['F'][:, 0]/1e3, 1), pitch_kNm=R(E['M'][:, 1]/1e3), yaw_kNm=R(E['M'][:, 0]/1e3), guide_x_moment_kNm=R(E['X']/1e3))))
    doc = dict(_doc='Made by analysis/engine/train.py; computed, nothing measured. deg = angle of position 1 after its top dead centre, as in dense/motion.py. `own` curves are the same for all cylinders and run over a cylinder\'s OWN angle, 0 to 358: for position i take own angle = deg + offset_deg[i]. `shaft` rows run over deg, one row per journal, from the free end. Loads are what the bearing or guide feels, x towards the exhaust side, z up. twist is true size against the flywheel, positive ahead in the sense of turning. main_*: 16 main journals from the free end; every throw hands half of its load to each of its two bearings, a bending shaft would share otherwise. Oil films are not given.',
        step_deg=2, position_to_maker_number=NO, offset_deg=[round(float(x) % 360, 1) for x in T.OFF], cylinder_y_mm=L.CYL, journal_y_mm=L.PLANES, maker_bearing=[L.NB(k) for k in range(16)], loads=page)
    json.dump(doc, open(H+'/turn.json', 'w'), separators=(',', ':'), allow_nan=False); print('turn.json', os.path.getsize(H+'/turn.json')//1000, 'kB')
    # ---------------------------------------------------------------- the report
    E, q, tw, F, ti = runs[0]; M = tables(); a = moments(E); b = moments(T.engine(CY[0], PUB)); W = []; o = W.append; f = E['f']; jn = lambda j: f'{j+1} (from the free end)'
    o('# The crank train of the dense machine, running\n\nMade by `python analysis/engine/train.py`. Computed: no engine was built or measured. Masses, centres and inertias come from the solids (`solids.py`), the stiffness of the shaft too (`stiffness.py`), the cylinder pressure from `model/cycle.js`. Left out: friction, bending of the shaft, vibration along the shaft. Full load, 102 a minute, unless a line says otherwise.\n')
    o('## Against the maker\'s table of free forces and moments (Table 5.1, 14 cylinders), worst first\n\nThe crank angles were **fitted** to this table (`validation/torsion/infer_14.py`), so a row tests the masses and the pressure curve, not the angles. "Published masses" is the same machine with the maker\'s weights for piston, crosshead and rod.\n\n| What | Solids | With published masses | Maker | Off |\n|---|---|---|---|---|')
    for k in sorted(M, key=lambda k: -abs(a[k]-M[k])): o(f"| {k}{' (angles fitted to this table)' if k in ('F1V', 'F1H', 'M1V', 'M1H') else ''} |"+f' {a[k]:.0f} | {b[k]:.0f} | {M[k]:.0f} | {a[k]-M[k]:+.0f} ({100*(a[k]/M[k]-1):+.0f} %) |')
    o('\nkN for F, kN m for the rest; V upright, H lateral; MLH and MLX: moments of the guide forces, by order.\n')
    hg = lambda c_, M_=T.BASE: 2*np.fft.rfft(T.cyl(c_, M_)['guide'])/360/1e3; whole = hg(CY[0]); gas3 = hg(dict(CY[0], rpm=1e-3), {**T.BASE, 'mc': 1e-6, 'mr': 1e-6, 'I': 1e-9}); arms = lambda k: abs(((Y-YM)*np.exp(1j*k*np.radians(T.OFF))).sum()); late = dict(CY[0], p=np.roll(np.array(CY[0]['p']), 1).tolist())
    o('### Why MLX3 is short\n\n| Order | Gas, kN | Moving masses, kN | Between them, degrees | Left over, kN | Maker\'s table needs, kN |\n|---|---|---|---|---|---|')
    for k in (2, 3, 4, 5): g_, m_ = gas3[k], (whole-gas3)[k]; o(f'| {k} | {abs(g_):.0f} | {abs(m_):.0f} | {abs(np.degrees(np.angle(g_/m_))):.0f} | {abs(whole[k]):.0f} | '+({2: '196', 3: '68', 4: '206', 5: '144'}[k])+' |')
    o(f'\nGuide force of one cylinder; what the table needs comes from its columns for 6 to 11 cylinders (`validation/torsion/infer_14.py`; the five columns agree on the third order within 0.02 kN). In third order gas and masses are almost equal and opposed, so a few per cent in either shows as a quarter of the rest. The same pressure curve one degree later would give {abs(hg(late)[3]):.0f} kN. Which part is off, only a pressure curve measured on this engine at full load could tell; nothing was changed for it.\n')
    r1 = T.r; cur = [u[0]/r1 for u in T.BASE['unb']]; half = -(T.BASE['mc']+T.BASE['mr']*T.BASE['g']/T.l)/2-T.BASE['mr']*(1-T.BASE['g']/T.l)
    o('### Why the first order is off: the counterweights\n\n| Shaft | F1V | F1H | M1V | M1H |\n|---|---|---|---|---|')
    for n, v in (('as drawn: '+', '.join(f'{x:.0f}' for x in cur)+' kg too much at crank radius, free end first', cur), ('no counterweights at all', [max(cur)]*N), ('the drawn pair on every throw', [min(cur)]*N), (f'every throw balanced for half of what goes up and down ({half:.0f} kg)', [half]*N)):
        m = moments(T.engine(CY[0], {**T.BASE, 'unb': [(x*r1, 0.) for x in v]})); o(f"| {n} | {m['F1V']:.0f} | {m['F1H']:.0f} | {m['M1V']:.0f} | {m['M1H']:.0f} |")
    o(f"| maker | {M['F1V']:.0f} | {M['F1H']:.0f} | {M['M1V']:.0f} | {M['M1H']:.0f} |\n\nThe crank angles already cancel the first order when all throws are alike. Weights on only some of them undo that. The last row is close, but the angles were fitted on that very assumption, so it does not prove it.\n")
    S = T.S; kg = {k: v for k, v in S['by_name_t'].items()}; shaft = S['crankshaft_kg']/1e3
    c0 = T.C0; J = line[0]; inert = J[1:N+2].sum(); rows = [('crankshaft alone', shaft, PE['crankshaft_mass']/1e3, 't'), ('piston with rod', S['piston_kg']/1e3, PE['piston']['assembly_mass_kg']/1e3, 't'), ('crosshead with shoes', S['crosshead_only_kg']/1e3, PE['crosshead_mass']/1e3, 't'), ('connecting rod', c0['rod_kg']/1e3, PE['conrod']['mass_kg']/1e3, 't'), ('turning inertia of the engine, flywheel in, damper out', inert/1e3, PE['engine_inertia_14cyl']/1e3, 't m2')]
    o('## Masses from the solids, worst first\n\n| What | Solids | Published | Off |\n|---|---|---|---|')
    for n, x, y, u in sorted(rows, key=lambda r: -abs(r[1]/r[2]-1)): o(f'| {n} | {x:.1f} {u} | {y:.1f} | {100*(x/y-1):+.1f} % |')
    web = sum(v for k, v in kg.items() if k.startswith('crank_web')); o(f'\nThe webs weigh {web:.0f} t together, {web/28:.2f} t each. Rod: its centre stands {c0["rod_centre_from_pin"]*1e3:.0f} mm above the crankpin, so {100*(1-c0["rod_centre_from_pin"]/T.l):.0f} % of it counts as turning (assumed 40 % before).\n')
    pk = lambda v: (float(np.max(v)), int(np.argmax(v)))
    o('## Loads round the turn\n\n| What | 100 % | 75 % | 50 % |\n|---|---|---|---|'); r_ = lambda n, g, u: o(f'| {n} | '+' | '.join(g(x) for x in runs)+f' |') ; n2 = lambda v: np.hypot(v[..., 0], v[..., 1])
    r_('speed, a minute', lambda x: f"{x[0]['rpm']:.1f}", ''); r_('peak pressure, bar', lambda x: f"{x[0]['f']['p'].max()/1e5:.0f}", ''); r_('most gas force, MN', lambda x: f"{x[0]['f']['gas'].max()/1e6:.2f}", ''); r_('mass force at top dead centre, MN', lambda x: f"{-(T.BASE['mc']*x[0]['f']['ac'][0]+T.BASE['mr']*x[0]['f']['aG'][0,1])/1e6:.2f}", '')
    r_('crosshead pin, most, MN', lambda x: f"{x[0]['f']['xh'].max()/1e6:.2f}", ''); r_('guide, most, kN (at degrees after top)', lambda x: '%.0f (%d)' % ((lambda v: (v[0]/1e3, v[1]))(pk(np.abs(x[0]['f']['guide'])))), ''); r_('guide, most on the other side, kN', lambda x: f"{(-np.sign(x[0]['f']['guide'][np.argmax(np.abs(x[0]['f']['guide']))])*x[0]['f']['guide']).max()/1e3:.0f}", '')
    r_('crankpin, most, MN', lambda x: f"{n2(x[0]['f']['pin']).max()/1e6:.2f}", ''); r_('main bearing, most, MN (journal from the free end)', lambda x: (lambda m: f"{m.max()/1e6:.2f} ({m.argmax()+1})")(n2(x[0]['B']).max(1)), '')
    r_('torque handed to the flywheel, mean, kN m', lambda x: f"{x[0]['T'].mean(1).sum()/1e3:.0f}", ''); r_('most torque in any journal, kN m (journal)', lambda x: (lambda m: f"{m.max()/1e3:.0f} ({m.argmax()+1})")(np.abs(x[1]).max(1)), ''); r_('free end ahead of the flywheel, degrees: mean, largest', lambda x: f"{math.degrees(x[2][0].mean()):.2f}, {math.degrees(x[2][0].max()):.2f}", '')
    r_('tie rod, rest and swing, kN', lambda x: f"{x[4]['pre']/2e3:.0f}, {np.ptp(x[4]['rod'],axis=1).max()/1e3:.0f} to {np.ptp(x[4]['soft'],axis=1).max()/1e3:.0f}", ''); pad = ti['q']['thrust_pads']; r_('propeller thrust (assumed law), kN; on each loaded pad, MPa', lambda x: f"{PD['propeller_thrust']/1e3*x[0]['load']**(2/3):.0f}; {PD['propeller_thrust']*x[0]['load']**(2/3)/(pad['n']/2*pad['area_m2'])/1e6:.2f}", '')
    o('\nMain bearings share each throw half and half; a shaft bending on its bearings shares otherwise. Oil films are not given (`dense/LIMITS.md`). Tie rods: preload 400 MPa (assumed), frame stiffness from slices of the solids, taken whole and halved. The joints between bedplate, columns and block open when the gas force on one frame passes '+f"{ti['open']/1e6:.1f} MN; the most is {ti['up'].max()/1e6:.1f} MN.\n")
    st = [S['shaft']['lumps'][i+1]['kg'] for i in range(N)]; g = np.zeros(16)
    for i in range(N): j = i if i < 7 else i+1; g[j] += st[i]/2; g[j+1] += st[i]/2
    g[0] += T.LUMP[0]['kg']; g[7] += T.LUMP[N+1]['kg']/2; g[8] += T.LUMP[N+1]['kg']/2; g[15] += T.LUMP[N+2]['kg']; run = (T.BASE['mc']+T.BASE['mr'])*G0/1e3
    gg = g*G0/1e3; g2 = gg+run*np.array([.5]+[1]*6+[.5, .5]+[1]*6+[.5]); o(f'Standing still, each throw shared half and half: the bearings carry {g2.min():.0f} to {g2.max():.0f} kN, the running gear included; from the driving end {g2[15]:.0f}, {g2[14]:.0f}, {g2[13]:.0f}. The first is too high because the whole flywheel end is put on it and none on the next shaft bearing. The maker\'s alignment guide asks for more than 90 on every bearing, 10 to 140 on the first and 350 to 550 on the second and third from the driving end (RT-flex96C-B manual part 2, Table 4.2).\n')
    o('## Twisting of the shaft line\n\n| | |\n|---|---|'); mo, v = T.modes(*line); mm, _ = T.modes(*lineM); kt = T.K['plain']['extrapolated']; kt2 = T.K['counterweighted']['extrapolated']
    o(f'| one throw, from the solids | {kt/1e9:.2f}e9 N m per rad (three-dimensional elements, three meshes: '+', '.join(f'{x/1e9:.3f}' for x in T.K['plain']['k'])+f'; slices of the earlier, thicker webs gave {T.K["voxel"]/1e9:.2f}e9) |'); o(f'| natural frequencies, a minute | {mo[1]:.1f}, {mo[2]:.0f}, {mo[3]:.0f} |'); o(f'| same with the inertia the maker prints | {mm[1]:.1f}, {mm[2]:.0f}, {mm[3]:.0f} |'); o(f'| damper: spring from its leaves, ring | {T.KD/1e6:.1f}e6 N m per rad, {T.JD:.0f} kg m2; on its own {math.sqrt(T.KD/T.JD)*30/math.pi:.0f} a minute; its oil damping is assumed |')
    ph = np.radians(T.OFF); cr = sorted([(abs((v[1:N+1, m]/np.abs(v[1:N+1, m]).max()*np.exp(1j*k*ph)).sum()), k, m, mo[m]/k) for m in (1, 2, 3) for k in range(1, 25) if 25 < mo[m]/k < 110], reverse=True)
    o('| critical speeds below 110 a minute, strongest sum of phases first | '+'; '.join(f'order {k}, {m}-node, {n:.0f} (sum {s:.1f})' for s, k, m, n in cr[:6])+' |')
    Zs = math.pi*(PD['intermediate_shaft_d']/1e3)**3/16; Zc = math.pi*(L.D_JOURNAL/1e3)**3/16; sw = []
    c = CY[0]; pr = np.array(c['p'])
    for n in np.arange(25, 111, 1.):
        x = (n/102)**2; cc = dict(load=x**1.5, rpm=n, pscav=101325+(c['pscav']-101325)*x, p=101325+(pr-101325)*x); e = T.engine(cc); q_ = []
        for d in (True, False): _, t, _ = T.forced(e, line, damp=d); q_ += [np.ptp(t[N+1:], axis=1).max()/2/Zs/1e6, np.ptp(t[:N+1], axis=1).max()/2/Zc/1e6]
        sw.append((n, *q_))
    sw = np.array(sw)
    for col, w in ((1, 'line shaft, with the damper'), (2, 'crankshaft journals, with the damper'), (3, 'line shaft, damper dead'), (4, 'crankshaft journals, damper dead')): i = sw[:, col].argmax(); o(f'| most vibration stress, {w} | {sw[i, col]:.1f} MPa at {sw[i, 0]:.0f} a minute; {sw[77, col]:.1f} at 102 |')
    o('\nThe line shaft (80 m, 950 mm) and propeller are assumed; no critical speed of a 14-cylinder engine was found in a source we could open. The pressure in this sweep is the full-load curve scaled with the square of the speed.\n')
    o('## Which end is number one\n\nPlaces are counted from the free end here, cylinders by the maker from the driving end. The table of moments fits four ways: as used, end for end, turning the other way, and both. No opened source prints the firing order of a 14-cylinder engine; a web encyclopedia, seen only as a search excerpt, gives an order without a source, and it cannot be made to fit the table (sum of squares 197 000 against 3.4). So the order below is an assumption about which end and which way, and a finding about the sequence. As used, in the maker\'s numbers, it is '+'-'.join(str(NO[i]) for i in np.argsort((-T.OFF+T.OFF[N-1]) % 360))+'.\n')
    o('## Which way she turns, and which side carries the guide force\n\nThe workshop frame (`dense/layout.py`: +X exhaust side, Y from the free end, Z up) is the mirror image of the real engine; `dense/real.py` turns it round for everything published, and x means the exhaust side in both. After top dead centre the crank swings towards the exhaust side (`layout.TURN` = %+d; maker: clockwise seen from the driving end, exhaust side on the right, RTA96C manual p. B-1 and B-4), so while the gas pushes, the crosshead leans on the %s side with up to %.0f kN. Sizes of forces do not depend on the frame.\n' % (T.D, 'exhaust' if f['guide'][24] > 0 else 'fuel', abs(f['guide']).max()/1e3))
    open(ROOT+'/validation/engine/crank_train.md', 'w').write('\n'.join(W)); import outage; outage.put(json.load(open(H+'/outage.json'))); print('\n'.join(W))
