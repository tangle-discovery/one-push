"""WIRING: cable trays and their cables, junction boxes, instrument racks, solenoid valves, control panel with gauge board, oil-mist detector, earthing.
Everything here is *assumed* in form and place (`ours`) unless a comment says otherwise: the maker prints a list of alarm signals and shows a flat control panel beside the filter; how he leads his cables we have not seen.
python dense/subs/wiring.py -> out/wiring.npz          python dense/subs/wiring.py --signals: the maker's alarm list against the sensors that stand in the solids"""
import sys, os, re, collections; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kit import *; from layout import *
# the maker's alarm and safety list: RT-flex96C-B Marine Installation Manual, table 17.2, pages 17-10 to 17-14. signal; how many on fourteen cylinders and four turbochargers; what; our sensor (a pattern of parts); our cable outside; remark
SIGNALS = r"""
PT1101A, PS1101S | 2 | cylinder cooling water, pressure at the inlet | @P[TS]1101. | wiring.cable_P[TS]1101 | 
TE1111A | 1 | cylinder cooling water, temperature at the inlet | @TE1111A | wiring.cable_TE1111A | 
TE1121-34A | 14 | cylinder cooling water, temperature after each cylinder | @TE11[23]\dA | wiring.cable_(cylinder_water_temperature;TE11[23]\dA)_to | 
PT1361A, TE1371A | 2 | scavenge air cooling water, pressure and temperature at the inlet | @(PT1361A;TE1371A) | wiring.cable_(PT1361A;TE1371A) | 
TE1381-84A | 4 | scavenge air cooling water, temperature after each cooler | @TE138\dA | wiring.cable_TE138\dA | 
PT2001A, PS2002S, TE2011A | 3 | main bearing oil, two pressures and the temperature at the inlet | @(PT2001A;PS2002S;TE2011A) | wiring.cable_(PT2001A;PS2002S;TE2011A) | 
TE2101A, TE2102-17A | 17 | oil after each main bearing, and after the thrust and first bearing | bedplate.bearing_temp_head | wiring.cable_main_bearing_\d+_temperature | bearings 2 to 17 optional in his list
TE4521A, TS4521S (TE4522A, TE4526-27A, TS4522S optional) | 2 | thrust pads, temperature | wiring.thrust_pad_probe$ | wiring.cable_(TE4521A;TS4521S) | the three optional ones are not drawn
TE2201-14A | 14 | oil after each crank bearing, temperature | wiring.crank_oil_temperature_stem | wiring.cable_crank_oil_temperature | a cup in the crankcase catches the oil; our own way of measuring it
TE2301-14A | 14 | oil after each crosshead bearing, temperature | frame.crosshead_temperature_probe$ | wiring.cable_crosshead_probe | four per cylinder
PT2021A | 1 | crosshead bearing oil, pressure | @PT2021A | wiring.cable_PT2021A | 
AS2401A, AS2401S, XS2411A | 1 | oil mist in the crankcase, high and failure | wiring.mist_measuring_head | wiring.cable_oil_mist | one unit gives all three
TE2501-14A | 14 | piston cooling oil, temperature after each cylinder | running.temperature_sensor_head | wiring.cable_temperature_sensor_to | 
FS2521-34S | 14 | piston cooling oil, flow at each cylinder | running.flow_sensor_body | wiring.cable_flow_sensor_to | 
PS2541-54S | 14 | piston cooling oil, pressure difference | @PS25\d\dS_high | wiring.cable_piston_oil_difference | one switch between two tappings in the branch of each cylinder
PT2611-14A, PS2611-14S | 8 | turbocharger oil, pressure at each inlet | (turbo.pressure_transmitter$;@PS261.S) | wiring.cable_PS261\dS | four transmitters wired to the turbocharger's box, four switches for stopping
TE2601-04A | 4 | turbocharger oil, temperature after each | turbo.compressor_bearing_temperature_cable | wiring.cable_turbocharger_bearing_temperature | the cable of the bearing temperature
ST5201-04A | 4 | turbocharger speed | turbo.speed_sensor_cable | wiring.cable_turbocharger_speed |
PT2711A | 1 | oil of the torsional damper, pressure | @PT2711A | wiring.cable_PT2711A | at the bearing the damper is fed from
PT2721A, PT2722A | 2 | oil of the axial damper, pressure aft and fore | @PT272.A | wiring.cable_PT272 | 
PT2041-42A, PT2046-47A, PT2051A | 5 | servo oil and control oil supply, pressures | @PT20(41;42;46;47;51)A | wiring.cable_PT20(41;42;46;47;51)A | 
FS2061-66A | 6 | servo oil pumps, failure of each | fuel.servo_actuator | wiring.cable_servo_oil_pump_\d_to | the plug of each pump's actuator
XS2053A | 1 | automatic filter, failure | wiring.cable_servo_oil_filter_motor | wiring.cable_servo_oil_filter_motor | our choice: failure is read from the motor that turns the filter, over its cable
LS2055A, PT2083A, LS2085A | 3 | leakage of servo oil, control oil pressure and leakage | @(LS2055A;PT2083A;LS2085A) | wiring.cable_(LS2055A;PT2083A;LS2085A) | 
PS3121A | 1 | cylinder oil filter, pressure difference |  |  | NOT DRAWN: the filter of the cylinder oil stands in the supply line of the ship, not on the engine
cylinder oil flow (through the engine control) | 14 | dose of each lubricator | block.pump_stroke_sensor | wiring.cable_lubricator_valve | the valves are wired; the stroke sensors carry no port
TE3431-38A | 8 | fuel after each pump, temperature | wiring.fuel_contact_thermometer$ | wiring.cable_TE343\dA | held to the pipes by bands, no hole under full pressure
viscosity, TE3411A | 2 | fuel before the supply unit |  |  | SHIP: measured before the supply unit, in the treatment plant of the ship
PT3421A, LS3426A | 2 | supply unit, fuel pressure and leakage | @(PT3421A;LS3426A) | wiring.cable_(PT3421A;LS3426A) | 
LS3444-45A, LS3446-47A | 4 | leakage of rail unit and fuel pipes, driving and free end | fuel.level_switch_head | | ours one per cylinder, in the rail box
TT3701-14A | 14 | exhaust gas after each cylinder | exhaust.thermocouple_head | wiring.exhaust_thermocouple_conduit | all in one conduit
TT3721-24A, TT3731-34A | 8 | exhaust gas before and after each turbocharger | @TT37[23]\dA | wiring.cable_TT37[23]\dA | 
TE4031-34A | 4 | scavenge air after each cooler, temperature | @TE403\dA | wiring.cable_TE403\dA | 
TE4081-94A | 14 | under each piston, temperature (fire) | air.fire_sensor$ | wiring.cable_scavenge_fire |
LS4071-74A, LS4075-78A | 8 | condensed water, level at and before the water separator | (air.level_alarm;@LS407\dA) | wiring.cable_(cooler_\d_condensate;LS407.A) | 
PT4301C | 1 | starting air, pressure at the inlet | @PT4301C | wiring.cable_PT4301C | 
PT4341A, PS4341S | 2 | air spring air, pressure | @P[TS]4341. | wiring.cable_P[TS]4341 | 
LS4351-52A | 2 | leakage oil of the exhaust valves, level | @LS435\dA | wiring.cable_LS435\dA | 
PT4401A, PT4411A, PT4421A | 3 | control air, normal, stand-by and fuel side pressure | @PT44\d1A | wiring.cable_PT44\d1A | 
XS5046-49A | 4 | actuators of the fuel pumps, failure | fuel.quantity_actuator | wiring.cable_fuel_quantity_actuator |
XS5056A, XS5058A | 2 | power supply of engine control and of the lubricators, failure |  |  | SHIP: contacts inside the two supply boxes, which stand in the ship
ST5111-12S | 2 | overspeed at the crankshaft | shaft.speed_pickup$ | wiring.cable_speed |
"""
def signals():
    import json, re, collections; N = collections.Counter(); U = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'out')
    for f in sorted(os.listdir(U)):
        if f.endswith('.npz') and os.path.exists(os.path.join(U, f[:-4]+'.ports.json')):
            d = np.load(os.path.join(U, f)); n = [q['name'] for q in json.loads(str(d['meta']))]
            for p in d['part']: N[f[:-4]+'.'+n[int(p)]] += 1
    # '@tag': counted where one of our sensors really stands on the hole that the neighbour declares under this tag
    d = np.load(os.path.join(U, 'wiring.npz')); n = [q['name'] for q in json.loads(str(d['meta']))]; X = np.array([d['T'][i][:3, 3] for i, p in enumerate(d['part']) if re.match('alarm_(pressure|difference|resistance|level_switch|gas_thermo)', n[int(p)])] or [[1e9]*3]); H = {}
    for q in ports(): H.setdefault(re.sub('^alarm_', '', q['name']), []).append(np.array(q['at'], float))
    seat = lambda g: sum(any(np.linalg.norm(X-a, axis=1).min() < 3 for a in v) for k, v in H.items() if re.fullmatch(g, k))
    def c(rx):
        rx = rx.replace(';', '|')
        if '|' in rx and '@' in rx and rx[0] == '(': return sum(map(c, rx[1:-1].split('|')))
        return seat(rx[1:]) if rx[:1] == '@' else sum(v for k, v in N.items() if rx and re.match(rx, k))
    tot = have = wired = why = 0
    for l in SIGNALS.strip().split('\n'):
        tag, n, what, ours, cab_, note = [q.strip() for q in l.split('|')]; n = int(n); a, b = c(ours), c(cab_); full = a >= n; tot += n; have += min(a, n); wired += min(a, n) if b else 0; reason = note.startswith(('SHIP', 'NOT DRAWN')); why += n*reason
        print(f'{"stands " if full else "partly " if a else "reason " if reason else "MISSING"} {"wired  " if b else "       "} {n:3d} asked, {a:3d} ours   {tag}: {what}{"; "+note if note else ""}')
    print(f'{tot} signals asked, {have} have a sensor in the solids, {wired} of these a cable outside; {why} not drawn for the reason given; {tot-have-why} missing')
if '--signals' in sys.argv: signals(); sys.exit()
s = Sub('wiring'); A = lambda *p: np.array(p, float); F1_ = GAL_FUEL[0][0]

# ================================================================ cables that lie like cables
def rope(P, r, n=8):
    """closed solid round a dense centre line; r a number or one radius per point"""
    P = np.asarray(P, float); r = np.broadcast_to(np.asarray(r, float), (len(P),)); T = np.gradient(P, axis=0); T[0], T[-1] = P[1]-P[0], P[-1]-P[-2]; T /= np.linalg.norm(T, axis=1)[:, None]
    h = A(0, 0, 1) if abs(T[0][2]) < .9 else A(1, 0, 0); u = np.cross(h, T[0]); u /= np.linalg.norm(u); a = np.arange(n)*2*np.pi/n; V = []
    for i, t in enumerate(T): u = u-t*(u@t); u /= np.linalg.norm(u); w = np.cross(t, u); V.append(P[i]+r[i]*(np.cos(a)[:, None]*u+np.sin(a)[:, None]*w))
    V = np.concatenate(V); i = np.arange(n); j = (i+1) % n; F = [np.c_[k*n+i, k*n+j, (k+1)*n+j] for k in range(len(P)-1)]+[np.c_[k*n+i, (k+1)*n+j, (k+1)*n+i] for k in range(len(P)-1)]; c = np.array([[0, q, q+1] for q in range(1, n-1)]); F += [c[:, ::-1], c+(len(P)-1)*n]
    return solid(V, np.concatenate(F))
def pipe_(P, r, b, n=12):
    """the same line as a tube with bore of radius b, open at both ends"""
    P = np.asarray(P, float); T = np.gradient(P, axis=0); T[0], T[-1] = P[1]-P[0], P[-1]-P[-2]; T /= np.linalg.norm(T, axis=1)[:, None]; h = A(0, 0, 1) if abs(T[0][2]) < .9 else A(1, 0, 0); u = np.cross(h, T[0]); a = np.arange(n)*2*np.pi/n; V = []
    for i, t in enumerate(T): u = u-t*(u@t); u /= np.linalg.norm(u); w = np.cross(t, u); c = np.cos(a)[:, None]*u+np.sin(a)[:, None]*w; V += [P[i]+r*c, P[i]+b*c]
    i = np.arange(n); j = (i+1) % n; F = []; L = len(P)-1
    for k in range(L): o, q = 2*k*n, 2*(k+1)*n; F += [np.c_[o+i, o+j, q+j], np.c_[o+i, q+j, q+i], np.c_[o+n+i, q+n+j, o+n+j], np.c_[o+n+i, q+n+i, q+n+j]]
    e = 2*L*n; F += [np.c_[i, n+i, n+j], np.c_[i, n+j, j], np.c_[e+i, e+j, e+n+j], np.c_[e+i, e+n+j, e+n+i]]; return solid(np.concatenate(V), np.concatenate(F))
def lay(pts, r, amp=0, seed=0, step=110, ends=60):
    """corner points -> rounded line, straight runs divided, every strand wandering a little, still at both ends"""
    p = bend(pts, r); q = [p[0]]
    for a, b in zip(p, p[1:]):
        k = max(1, int(np.linalg.norm(b-a)/step)); q += [a+(b-a)*(i+1)/k for i in range(k)]
    q = np.array(q)
    if amp:
        L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; g = np.random.default_rng(seed); w = np.clip(np.minimum(L, L[-1]-L)/ends-.3, 0, 1); w = w*w*(3-2*w)
        for ax in range(3): q[:, ax] += amp*w*sum(g.uniform(.3, .7)*np.sin(2*np.pi*L/g.uniform(260, 900)+g.uniform(0, 6.3)) for _ in range(2))
    return q
def corr(pts, d, r=None, pitch=7, amp=0, seed=0, n=8):
    """corrugated metal conduit"""
    p = lay(pts, r or 4*d, amp, seed); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; k = max(4, int(L[-1]/pitch)*2); z = np.linspace(0, L[-1], k+1); q = np.c_[[np.interp(z, L, p[:, i]) for i in range(3)]].T
    return rope(q, np.where(np.arange(k+1) % 2, d/2, d/2*.86), n)
def bundle(W, dia, seed, up2=(18, 14, 12, 9, 8), split=.45):
    """cross-section of a lay: [(x, z, d, group)], first layer on the floor side by side, second in the grooves; never touching by less than half a millimetre. dia: the diameters of the first layer, as they come off the drum"""
    g = np.random.default_rng(seed); ds = [float(q) for q in dia]; n1 = len(ds); cut_ = max(1, round(n1*split)); gr = [ds[:cut_], ds[cut_:]]; tot = sum(ds)+1.2*n1+16; k = min(1, (W-6)/tot); x = -W/2+3; o = []
    for gi, G in enumerate(gr):
        a = []
        for d in G: d = float(round(d*k, 1)); a.append((x+d/2, d/2+1.6, d, gi)); x += d+1.1
        x += (W-6-tot*k)*.5+14*k; o += a; up = []
        for (x1, z1, d1, _), (x2, z2, d2, _) in zip(a, a[1:]):
            d = float(g.choice(up2)); R1, R2 = (d1+d)/2+.7, (d2+d)/2+.7; D = math.hypot(x2-x1, z2-z1)
            if D >= R1+R2 or abs(R1-R2) >= D: continue
            q = (R1**2-R2**2+D*D)/2/D; h = math.sqrt(R1*R1-q*q); ux, uz = (x2-x1)/D, (z2-z1)/D; X, Z = x1+q*ux-h*uz, z1+q*uz+h*ux
            if all(math.hypot(X-e[0], Z-e[1]) > (e[2]+d)/2+.7 for e in up+a) and g.random() < .8: up.append((X, Z, d, gi))
        o += up
    return o
def strap(cs, off, t=1.3, w=5):
    """cable tie round a group: band and its head. cs = [(x, z, d)]"""
    h = lambda e: CS.batch_hull([CS.circle(d/2+e, 16).translate((x+off, z)) for x, z, d in cs]); x, z, d = max(cs, key=lambda c: c[1]+c[2]/2); return (plate(h(t)-h(.35), w)+box(7, 5, w+2, (x+off, z+d/2+t+2, w/2))).transform(np.array([[1, 0, 0, 0], [0, 0, 1, -w/2], [0, 1, 0, 0]], float).__mul__([[1], [1], [1]]))

# ================================================================ sensors of the maker's alarm list (table 17.2) that need a hole in another's part: tag, owner, point on the outer face, direction outwards, hole through that one wall, what
R8, T14 = 'pressure', 'thermometer pocket 14'; TAPS = []
def tap(tag, sub, at, to, d, what): TAPS.append((tag, sub, tuple(float(q) for q in at), tuple((A(*to)/np.linalg.norm(A(*to))).tolist()), d, what))
for q, (tag, d, w) in enumerate((('PT1101A', 8, R8), ('PS1101S', 8, R8), ('TE1111A', 14.5, T14))): tap(tag, 'pipes', (3700-100*q, 11360, 6412), (0, 0, 1), d, 'cylinder cooling water at the engine inlet, '+w)
tap('PT1361A', 'pipes', (5834, 10143, 3246), (1, 0, 1), 8, 'scavenge air cooling water at the inlet, '+R8); tap('TE1371A', 'pipes', (5834, 9438, 3246), (1, 0, 1), 14.5, 'scavenge air cooling water at the inlet, '+T14)
for q, (x, y) in enumerate(((4000, -640), (5000, 9880), (4000, 12030), (5000, 22550))): tap(f'TE{1381+q}A', 'pipes', (x, y, 3514), (0, 0, -1), 14.5, 'cooling water after the scavenge air cooler, '+T14)
for tag, at, to, d, w in (('PT2001A', (2401, -1700, 2733), (.966, 0, -.259), 8, R8), ('PS2002S', (2401, -1609, 2733), (.966, 0, -.259), 8, R8), ('TE2011A', (2276, -1700, 2608), (.259, 0, -.966), 14.5, T14)): tap(tag, 'pipes', at, to, d, 'main bearing oil at the engine inlet, '+w)
tap('PT2021A', 'pipes', (-1400, -1404, 4500), (0, -1, 0), 8, 'crosshead bearing oil, '+R8)
for i, c in enumerate(CYL): tap(f'PS{2541+i}S_high', 'pipes', (-1485, c-49, 4450), (.5, -.866, 0), 8, 'piston cooling oil at the inlet of the cylinder, pressure before the restriction'); tap(f'PS{2541+i}S_low', 'pipes', (-1514, c+57, 4550), (0, 1, 0), 8, 'piston cooling oil at the inlet of the cylinder, pressure behind the restriction')
for k, y in enumerate(TC_Y):
    tap(f'PS{2611+k}S', 'pipes', (2981, y-1592, 6073), (1, 1, 0), 8, 'turbocharger oil at the inlet, '+R8); tap(f'TT{3721+k}A', 'exhaust', (3800, y+1580, 8600), (0, 1, 0), 22, 'exhaust gas before the turbocharger: hole 22 through the elbow and its blanket'); tap(f'TT{3731+k}A', 'turbo', (4485, y, 10490), (1, 0, 0), 22, 'exhaust gas after the turbocharger, bare strip of the lower duct under its loose flange')
    tap(f'TE{4031+k}A', 'air', (4400, y+1276, 3600), (0, 1, 0), 14.5, 'scavenge air after the cooler, '+T14+', through the aft end wall'); tap(f'LS{4075+k}A', 'air', (4400, y+1276, 2490), (0, 1, 0), 27, 'condensed water before the separator: level switch, hole 27 through the aft end wall')
for i, c in enumerate(CYL): tap(f'TE{1121+i}A', 'cover', (950, c+376, 8930), (0, -1, 0), 14.5, 'cooling water after the cylinder, '+T14+' in cover_outlet_pipe'); tap(f'TE{2201+i}A', 'frame', (1832, c+634, 1450), (.979, 0, .203), 20, 'oil thrown off the crank bearing: sensor with a catching cup, gland M20 through wall and inner plate, below the gland of the probe')
for tag, at, to, d, w in (('LS2055A', (-2243, 13614, 1800), (-1, 0, 0), 20, 'leakage of servo oil from the supply unit, level switch'), ('LS2085A', (-2243, 13614, 1500), (-1, 0, 0), 20, 'leakage of control oil from the supply unit, level switch'), ('LS3426A', (-2186, 13377, 2258), (0, -1, 0), 20, 'leakage of fuel from the supply unit, level switch'),
        ('PT2046A', (-1808, 285, 6603), (.26, 0, .966), 8, 'leakage of the servo oil rail, free end, '+R8), ('PT2047A', (-1851, 22625, 6591), (-1, 0, 1), 8, 'leakage of the servo oil rail, driving end, '+R8), ('LS4351A', (-1700, -212, 6515), (0, 0, -1), 20, 'leakage oil of the exhaust valves, free end, level switch'), ('LS4352A', (-1700, 22700, 6515), (0, 0, -1), 20, 'leakage oil of the exhaust valves, driving end, level switch'),
        ('PT4341A', (-1966, 22619, 6543), (-1, 0, -1), 8, 'air spring air, '+R8), ('PS4341S', (-1966, 22870, 6543), (-1, 0, -1), 8, 'air spring air, '+R8), ('PT4401A', (-300, -1024, 5555), (0, -1, 0), 8, 'control air, normal supply, '+R8), ('PT4411A', (-300, -1024, 5466), (0, -1, 0), 8, 'control air, stand-by supply, '+R8), ('PT4421A', (-300, -1024, 5244), (0, -1, 0), 8, 'control air, fuel side, '+R8)): tap(tag, 'pipes', at, to, d, w)
for tag, at, to, w in (('PT2051A', (-1611, 12517, 4567), (.866, 0, -.5), 'servo oil at the pump inlet'), ('PT2083A', (-2654, 8159, 5800), (-1, 0, 0), 'control oil riser'), ('PT3421A', (-3520, 8855, 4179), (0, -1, 0), 'fuel at the supply unit')): tap(tag, 'fuel', at, to, 8, w+', '+R8)
tap('PT4301C', 'cover', (-1505, -33, 6598), (0, 0, 1), 8, 'starting air at the engine, '+R8); tap('PT2721A', 'shaft', (-1130, -1284, 808), (0, -1, 0), 8, 'oil of the axial damper, front chamber, '+R8); tap('PT2722A', 'shaft', (-1149, -1137, 808), (-1, 0, 0), 8, 'oil of the axial damper, rear chamber, '+R8)
for tag, sub, at, to, d, w in TAPS: s.port('alarm_'+tag, at, to, sub, d, w)

# ================================================================ trays
def rect(W, L): return poly([(-W/2, 0), (W/2, 0), (W/2, L), (-W/2, L)])
def oblong(x, y, l, w): return CS.batch_hull([circ(x-l/2+w/2, y, w, 8), circ(x+l/2-w/2, y, w, 8)])
SLOT = lambda x, y, l=26, w=7: poly([(x-w/2, y-l/2+2), (x-w/2+2, y-l/2), (x+w/2-2, y-l/2), (x+w/2, y-l/2+2), (x+w/2, y+l/2-2), (x+w/2-2, y+l/2), (x-w/2+2, y+l/2), (x-w/2, y+l/2-2)])
TL = 2997; TH = 55
def tray(W, L=TL):
    fl_ = M.extrude(rect(W, L)-CS.batch_boolean([SLOT(x+(12 if j % 2 else 0), 30+50*j) for j in range(int((L-40)/50)) for x in np.arange(-W/2+28, W/2-32, 38)], m3.OpType.Add), 1.8)
    wall = yz(poly([(0, 0), (L, 0), (L, TH), (0, TH)], [oblong(100+200*i, 30, 30, 9) for i in range(int(L/200))]), 0, 1.8); lip = box(11, L, 1.8, (5.5, L/2, TH-.9))+box(1.8, L, 8, (10.1, L/2, TH-4.8)); side = wall+lip
    return union(fl_, side.translate((-W/2, 0, 0)), side.mirror((1, 0, 0)).translate((W/2, 0, 0)))

def strut(L):
    """41 x 41 C-channel along +X, open side up (+Z), slotted back"""
    b = union(box(L, 41, 2.5, (L/2, 0, 1.25)), *[box(L, 2.5, 41, (L/2, k*19.25, 20.5)) for k in (-1, 1)], *[box(L, 8, 2.5, (L/2, k*14.5, 39.75)) for k in (-1, 1)], *[box(L, 2.5, 8, (L/2, k*10.75, 36)) for k in (-1, 1)])
    return cut(b, [plate(oblong(40+50*i, 0, 28, 13), 6).translate((0, 0, -2)) for i in range(int((L-60)/50)+1)]) if L > 60 else b
def frm(o, x, z):
    """matrix from an origin and the directions of local X and Z"""
    x, z = A(*x), A(*z); x /= np.linalg.norm(x); z = z-x*(x@z); z /= np.linalg.norm(z); T = np.eye(4); T[:3, 0], T[:3, 1], T[:3, 2], T[:3, 3] = x, np.cross(z, x), z, o; return T
def put_strut(a, b, open_=(0, 0, 1), mat_='paint_green'):
    a, b = A(*a), A(*b); L = round(float(np.linalg.norm(b-a))); s.put(s.kind(f'strut_channel_{L:g}_{mat_}', lambda: strut(L), mat_), T=frm(a, b-a, open_))
s.part('tray_splice_plate', yz(poly([(-90, 6), (90, 6), (90, 46), (-90, 46)], [circ(a, 26, 9) for a in (-70, -25, 25, 70)]), 0, 2, .3), 'galv')
COVER_L = 520
def cover(W): return union(box(W+6, COVER_L, 1.4, (0, COVER_L/2, .7)), *[box(1.4, COVER_L, 14, (k*(W/2+2.3), COVER_L/2, -6)) for k in (-1, 1)], *[box(W-30, 26, 3, (0, q, 2)) for q in (150, COVER_L-150)])
s.part('tray_cover_300', cover(300), 'galv'); s.part('tray_cover_200', cover(200), 'galv'); s.part('tray_cover_172', cover(172), 'galv')
s.part('tray_cover_clip', union(box(1.6, 26, 30, (0, 0, -14.2)), box(14, 26, 1.6, (6, 0, 0)), box(8, 26, 1.6, (-3.2, 0, -28.4))), 'stainless')
# four trays. x, height of the axis (the floor of the tray lies 30 lower), width: on the brackets under the upper fuel-side platform; on arms from the top rail of the crankcase wall, behind the supply unit; on the feet of the exhaust receiver; hung under the beams of the lower exhaust-side platform, outside the coolers
TR = [(-3255, 6914, 300), (-1660, 4813, 200), (2300, 7120.3, 300), (5535, 3903, 172)]
TNAME = ['rail_tray', 'block_tray', 'exhaust_tray', 'cooler_tray']
LANE = [(91, 14), (77, 12.5), (-91, 14), (-62, 9)]            # lane kept free for the cables that leave: its centre, on the side they leave by, and the pitch of the cables in it
ENDS = [(-736, 23486), (-893, 23643), (-640, 23390), (-640, 23520)]       # backs of the end boxes
BLOW = [(q-543, q+1192) if k == 0 else (q-543, q+1060) if k == 1 else (q-982, q+578) for k, q in enumerate(BLOWER['y'])]   # the auxiliary blowers stand in the line of the exhaust tray: it ends in a box before each and goes on behind it
RUNS2 = [(a, b) for a, b in zip([ENDS[2][0]]+[q[1] for q in BLOW], [q[0] for q in BLOW]+[ENDS[2][1]])]
RUNS = [(t, k, a, b) for t in range(4) for k, (a, b) in enumerate(RUNS2 if t == 2 else [ENDS[t]])]
SEC = dict(rail_tray=bundle(160, (34, 26, 12, 20, 9, 14, 22, 8), 5), block_tray=bundle(98, (24, 12, 18, 8, 14), 8), exhaust_tray=bundle(160, (34, 26, 12, 20, 9, 14, 22, 8), 5), cooler_tray=bundle(98, (24, 12, 18, 8, 14), 8))
SECW = dict(rail_tray=160, block_tray=98, exhaust_tray=160, cooler_tray=85)
def strand_x(t): W = TR[t][2]; return -math.copysign(W/2-13-SECW[TNAME[t]]/2, LANE[t][0])
def floor(t): return TR[t][1]-30+1.8     # what the cables lie on
SYS = lambda d: 'power' if d >= 20 else 'control' if d >= 12 else 'signal'
def _beams():
    try: d = np.load(OUT+'/exhaust.npz'); n = [q['name'] for q in json.loads(str(d['meta']))]; return sorted(float(T[1, 3])+(d[f'v{k}'][:, 1].min()+d[f'v{k}'][:, 1].max())/2 for T, k in zip(d['T'], d['part']) if n[k].startswith('base_beam'))
    except Exception: return list(PLANES)
BEAMS = _beams()                                       # the feet of the exhaust receiver, which carry the exhaust tray
DECK3 = sorted(q['at'][1] for q in ports('gallery', 'wiring') if q['name'] == 'tray_seat_deck_3') or [y+230 for y in PLANES[:-1]]+[PLANES[-1]-230]        # the brackets of the third platform, where the gallery has them
HANG = [(y, 45, 10) for y in sorted([q['at'][1] for q in ports('gallery', 'wiring') if q['name'] == 'tray_seat_deck_1_exhaust']+[c+q for c in TC_Y for q in (-900, -225, 900) if abs(c+q-20400) > 90]) if abs(y-10620) > 60]      # brackets of the lower exhaust-side platform and the beams beside the coolers: bottom flange at Z 3938, 90 wide, 10 thick
ARM = [y+(-93 if k in (6, 7, 15) else 240 if k == 0 else 93) for k, y in enumerate(PLANES)]        # arms of the block tray, each on one length of the wall's top rail
def seats(t): return BEAMS if t == 2 else DECK3 if t == 0 else ARM if t == 1 else [q[0] for q in HANG]
def joints(t, a, b):
    """where the lengths of a tray meet: never over a seat, never under a cover, no length above 3 m"""
    S = seats(t); c = [float(y) for y in np.arange(-600., 23400, 40) if min(abs(y-q) for q in S) > 240] if t == 2 else sorted(y+q for y, z in zip([2*S[0]-S[1]]+S, S+[2*S[-1]-S[-2]]) for q in {0: (910, 1400), 1: (420, 1260), 3: (420, 1260)}[t] if y+q < z-150 or q == min((910, 420, 740, 420)[t], 420))
    o = [a]
    while b-o[-1] > 2997:
        n = [y for y in c if o[-1]+300 < y <= o[-1]+2997 and b-y > 200]; o.append(max(n))
    return o+[b]
LEAVE = {0: (150, 710), 1: (-870, -410), 2: (-250, 260)}                 # from where to where, in a cylinder's frame, its cables leave a tray
DROPS = {0: [], 1: [7500, 14100, 23250], 2: [], 3: [c+1276+e*140 for c in TC_Y for e in (-1, 1)]+[11000, 11280], 4: []}                      # other places where cables or conduits come over the edge of a tray
def covers(t, ya, yb, J):
    """short covers where nothing leaves the tray, clear of its clips and joints"""
    o = []; bad = [(q-(125 if t != 1 else 45), q+(125 if t != 1 else 45)) for q in seats(t)]+[(q-100, q+100) for q in J]+[(y-70, y+70) for y in DROPS[t]]+[(c+LEAVE[t][0], c+LEAVE[t][1]) for c in CYL if t in LEAVE]
    for c in {0: (2, 9), 1: (1, 5, 11), 2: (1, 8), 3: (2, 7, 10)}[t]:
        q = next((y for y in sorted(np.arange(CYL[c]-900., CYL[c]+1300, 20), key=lambda y: abs(y-CYL[c]-300)) if ya+60 < y and y+COVER_L < yb-60 and all(y+COVER_L < a or y > b for a, b in bad)), None)
        if q is not None: o.append(q)
    return o
CARGO = {(1, 0): ([(58, 6.1, 9)], [(13, 6.1, 9), (2, 20.5, 9)]), (3, 0): ([(-25, 10.95, 9)], [])}      # the alarm boxes' cables, drawn last
#                                            # (t, run): what else passes the sealing blocks at the two ends: [(x from the tray's axis, z over its floor, d)]
def build_tray(t, run, ya, yb):
    x, z, W = TR[t]; z0 = z-30; nm = TNAME[t]; H_ = TH; J = joints(t, ya+18.6, yb-18.6)
    with s.frame(at=(x, 0, z0)):
        for i, (a, b) in enumerate(zip(J, J[1:])):
            L = round(b-a-3); s.put(s.kind(f'cable_tray_{W}_{L}', lambda: tray(W, L), 'galv'), at=(0, a+1.5, 0))
            if i:
                for k in (-1, 1):
                    R = 0 if k > 0 else 180
                    s.put('tray_splice_plate', at=(k*(W/2+.3), a, 0), rot=(0, 0, R)); held(8, [mat((k*(W/2+2.6), a+q, 26), (0, 90*k, 0)) for q in (-70, -25, 25, 70)], 13, 4.6)
        for yc in covers(t, ya, yb, J):
            s.put(f'tray_cover_{W}', at=(0, yc, TH+.4))
            for q in (90, COVER_L-90):
                for k in (-1, 1): s.put('tray_cover_clip', at=(k*(W/2+4.2), yc+q, TH+2.8), rot=(0, 0, 180 if k > 0 else 0))
    # the cables that run from end box to end box, each one length
    zc = floor(t); B = SEC[nm]; X0 = x+strand_x(t); g = np.random.default_rng(40+t+10*run); n = max(6, int((yb-ya)/170)); y = np.linspace(ya+4, yb-4, n+1); u = y-ya; w = np.clip(np.minimum(y-ya, yb-y)/500-.12, 0, 1); w = w*w*(3-2*w); amp = 4.5
    sway = amp*w*sum(np.sin(2*np.pi*u/q+p)*.5 for q, p in ((g.uniform(1500, 1900), g.uniform(0, 6)), (g.uniform(2600, 3400), g.uniform(0, 6))))
    who = nm+(f'_{run+1}' if t == 2 else '')
    for i, (dx, dz, d, gi) in enumerate(B): s.put(s.part(f'cable_{SYS(d)}_{who}_end_to_end_{i+1:02d}', rope(np.c_[X0+dx+sway, y, np.full(n+1, zc+dz)], d/2, 7 if d < 13 else 9 if d < 26 else 12), 'cable_grey' if i % 5 == 3 else 'rubber' if i % 4 == 1 else 'cable_black', f'from the free-end box to the driving-end box of the {nm.replace("_", " ")}'))
    q = ya+230.
    while q < yb-160:
        for gi in (0, 1): s.put(s.kind(f'cable_tie_{nm}_{gi+1}', lambda: strap([c[:3] for c in B if c[3] == gi], 0), 'plastic_black'), at=(X0+float(np.interp(q+17*gi, y, sway)), q+17*gi, zc))
        q += 430+g.uniform(-45, 45)
    # end boxes: every cable of the tray goes through sealing blocks into a terminal box, which hangs on the end of the tray
    w, h, d, zb = [(300, 210, 170, TR[0][1]-168), (200, 280, 86, TR[1][1]-212.3), (300, 360, 170, 7082), (200, 180, 110, TR[3][1]-55)][t]; hh = H_+28; zm = z0+hh/2-14.6
    for e, (yy, R, q) in enumerate(((ya, 0, 1), (yb, 180, -1))):
        jbox(w, h, d, 0, mat((x, yy, zb), (0, 0, R)), name=h > 250, window=(W-30, hh-24, zm-zb), bolts=False)
        zs_ = max(46, min(zb+h-10-z0, hh-8))
        s.put(s.kind(f'end_box_carrier_{W}_{h}', lambda: union(xz(rrect(w-20, h-20, 6, (0, zb+h/2-z0))-rrect(W-17, hh-11, 5, (0, zm-z0)), .3, 5.3), *[box(5, 40, 38, (k*(W/2+3), 22, 27)) for k in (-1, 1)], *[box(14, 5, zs_+15, (k*(W/2-1.5), 2.8, (zs_-15)/2)) for k in (-1, 1)], *[box(W/2+25.5-w/2, 5, 6, (k*(W/2+w/2-14.5)/2, 2.8, v)) for k in (-1, 1) for v in ((-12, zs_-3) if zb+h-10-z0 > hh-8 else (-12,))]), 'paint_green'), at=(x, yy, z0), rot=(0, 0, 0 if e == 0 else 180))
        held(8, [mat((x+k*(W/2+5.6), yy+q*c, z0+27), (0, 90*k, 0)) for k in (-1, 1) for c in (31,)], 16, 7.6); held(8, [mat((x+k*(w/2-26), yy+q*5.6, zb+c), (-90*q, 0, 0)) for k in (-1, 1) for c in (22, h-22) if not (abs(k*(w/2-26)) < W/2+4 and abs(zb+c-zm) < hh/2+6)], 16, 7.8)
        hs = [circ(q*(dx+strand_x(t)), dz+zc-z0, d_+1.4, 16) for dx, dz, d_, _ in B]+[circ(q*a, b+zc-z0, c+1.4, 16) for a, b, c in CARGO.get((t, run), ([], []))[e]]
        s.put(s.kind(f'sealing_blocks_{who}_{"ab"[e]}', lambda: whole(xz(cut2(rrect(W-20, hh-14, 4, (0, zm-z0)), hs), 6.6, 16.6)), 'rubber'), at=(x, yy, z0), rot=(0, 0, 0 if e == 0 else 180))
        s.put(s.kind(f'transit_frame_{W}', lambda: xz(rrect(W-3, hh+2, 8, (0, zm-z0))-rrect(W-19.4, hh-13.4, 4, (0, zm-z0)), 5.6, 17.6, 1), 'steel'), at=(x, yy, z0), rot=(0, 0, 0 if e == 0 else 180))
def cut2(a, hs):
    for h in hs: a = a-h
    return a

# ================================================================ small things used everywhere
def gland(d):
    """M20 brass gland whose rubber is bored for the cable that goes through it; d = 0: closed with a brass plug"""
    nm = 'cable_gland_blind' if not d else f'cable_gland_{d:g}'
    return s.kind(nm, lambda: union(M.extrude(hexagon(24), 7), cyl(20, 10), M.extrude(hexagon(22), 9).translate((0, 0, 10)), lathe([(0, 18.9), (11, 18.9), (10, 25), (7.4 if d < 13 else 9, 28), (0, 28)], 14))-(cyl((d+.9)/cos(180/16), 60, (0, 0, -20), n=16) if d else cyl(12, 12, (0, 0, -1), n=14)), 'brass')
s.part('gland_locknut', M.extrude(hexagon(24), 4)-cyl(20.3, 6, (0, 0, -1)), 'brass')
s.part('conduit_fitting', union(M.extrude(hexagon(34), 9), cyl(26, 34), lathe([(12, 33), (17, 33), (17, 46), (15, 49), (12, 49)], 16)+cyl(26, 1, (0, 0, 33)))-cyl(21, 40, (0, 0, 30), n=16)-cyl(16, 60, (0, 0, -10)), 'zinc_bolt')
s.part('conduit_fitting_12', union(M.extrude(hexagon(24), 7), cyl(18, 26), lathe([(6, 25), (12, 25), (12, 36), (10, 39), (6, 39)], 16))-cyl(12.8, 40, (0, 0, 20), n=16)-cyl(10, 60, (0, 0, -10)), 'zinc_bolt')
s.part('earth_lug', union(tube(16, 8.6, 1.6), box(9, 16, 1.6, (0, 13, .8)), cyl(8, 14, (0, 18, 3), 'y')), 'copper')
s.part('hinge', union(box(26, 1.8, 46, (-13, .9, 0)), box(20, 5.1, 40, (-15, 4.2, 0)), box(26, 1.8, 46, (13, .9, 0)), cyl(9, 48, (0, -2.7, -24), 'z', .8)), 'stainless')
s.part('hinge_body_leaf', union(box(26, 1.8, 46, (-13, .9, 0)), box(20, 5.1, 40, (-15, 4.2, 0)), cyl(9, 48, (0, -2.7, -24), 'z', .8)), 'stainless'); s.part('hinge_door_leaf', box(20.5, 1.8, 46, (15.6, .9, 0)), 'stainless')
s.part('latch_quarter_turn', union(cyl(24, 5, c=1), cyl(15, 11, c=1.5))-box(4, 20, 6, (0, 0, 11)), 'zinc_bolt')
s.part('warning_plate', plate(poly([(-45, -39), (45, -39), (0, 39)]).offset(4, m3.JoinType.Round), 1.6), 'paint_yellow'); s.part('warning_border', plate(poly([(-45, -39), (45, -39), (0, 39)], [poly([(-35, -33), (35, -33), (0, 28)])]), .7), 'plastic_black')
s.part('warning_flash', plate(reads(poly([(2, 20), (-9, -6), (-1, -4), (-5, -27), (9, 2), (1, 0), (8, 18)])), .7), 'plastic_black')
def warn(T):
    for q, z in (('warning_plate', 0), ('warning_border', 1.6), ('warning_flash', 1.6)): s.put(q, T=T@mat((0, 0, z)))
DIG = {'0': [(0, 0, 1, 0), (1, 0, 1, 2), (1, 2, 0, 2), (0, 2, 0, 0)], '1': [(.5, 0, .5, 2), (.5, 2, .1, 1.6)], '2': [(0, 2, 1, 2), (1, 2, 1, 1), (1, 1, 0, 1), (0, 1, 0, 0), (0, 0, 1, 0)], '3': [(0, 2, 1, 2), (1, 2, 1, 0), (1, 0, 0, 0), (.2, 1, 1, 1)], '4': [(0, 2, 0, 1), (0, 1, 1, 1), (1, 2, 1, 0)],
       '5': [(1, 2, 0, 2), (0, 2, 0, 1), (0, 1, 1, 1), (1, 1, 1, 0), (1, 0, 0, 0)], '6': [(1, 2, 0, 2), (0, 2, 0, 0), (0, 0, 1, 0), (1, 0, 1, 1), (1, 1, 0, 1)], '7': [(0, 2, 1, 2), (1, 2, .4, 0)], '8': [(0, 0, 1, 0), (1, 0, 1, 2), (1, 2, 0, 2), (0, 2, 0, 0), (0, 1, 1, 1)], '9': [(1, 0, 1, 2), (1, 2, 0, 2), (0, 2, 0, 1), (0, 1, 1, 1)]}
def number(txt, h, t=.8):
    """engraved-looking figures, height h, centred"""
    u = h/2*.86; w = .17*h; W_ = u*1.05+w*1.6; return M.extrude(reads(CS.batch_boolean([CS.batch_hull([circ(a*u+k*W_-(len(txt)-1)*W_/2-u/2, b*u-u, w, 10), circ(c*u+k*W_-(len(txt)-1)*W_/2-u/2, d*u-u, w, 10)]) for k, q in enumerate(txt) for a, b, c, d in DIG[q]], m3.OpType.Add)), t)
s.part('number_plate', plate(rrect(110, 80, 5), 2, .4, holes=[circ(a*48, b*33, 4.4, 8) for a in (-1, 1) for b in (-1, 1)]), 'paint_white')
def numplate(i, T):
    """engraved plate, 110 x 80, four screws, square on a lid"""
    s.put('number_plate', T=T); s.put(s.kind(f'number_{i}', lambda: number(str(i), 52, .5), 'plastic_black'), T=T@mat((0, 0, 2)))
    for x in (-1, 1):
        for y in (-1, 1): s.put(s.kind('plate_screw_m4', lambda: capscrew(4, 6), 'stainless'), T=T@mat((x*48, y*33, 2)))
s.part('terminal_block_row', union(box(150, 40, 22, (0, 0, 11)), *[box(6.6, 46, 30, (-75+7.5*i+3.7, 0, 21)) for i in range(20)], *[box(6.6, 12, 9, (-75+7.5*i+3.7, k*15, 38)) for i in range(20) for k in (-1, 1)]), 'cable_grey'); s.part('terminal_bridge', union(*[box(5, 7, 4, (-60+15*i, 0, 38)) for i in range(9)], box(128, 3, 3, (0, 0, 40))), 'paint_red')
for L_ in (200, 180): s.part(f'din_rail_{L_}', union(box(L_, 35, 1.2, (0, 0, 7)), *[box(L_, 1.2, 7, (0, k*13, 3.6)) for k in (-1, 1)]), 'galv')
s.part('relay_module', union(box(24, 80, 60, (0, 0, 30), 2), box(16, 40, 14, (0, 0, 64), 2)), 'cable_grey'); s.part('relay_lamp', cyl(4, 3), 'lamp_glow')
def wires(n, w, h, seed): return [rope(lay([(-w/2+w*i/(n-1), 0, 0), (-w/2+w*i/(n-1), 0, h*.35), (-60+120*i/(n-1), 10, h*.65), (-60+120*i/(n-1), 10, h)], 14, 1.2, seed+i), 1.9, 6) for i in range(n)]
WIRE = {}
def gx(w, ng):
    """gland places in the foot of a box: (x, y), two rows if needed, the second row staggered, so that no two strands share a line"""
    n1 = min(ng, int((w-40)/32)); r = [(-(n1-1)*16+32*i, -44) for i in range(n1)]; n2 = ng-n1; return r+[(-(n2-1)*16+32*i+(0 if (n1-n2) % 2 else 16), -80) for i in range(n2)]
def boxparts(w, h, d, ng, window=None, ear_=0):
    """one size of junction box: back at Y=0, front towards -Y, width along X, foot at Z=0 (local)"""
    k = f'{w}x{h}_{ng}'+(f'_e{ear_}' if ear_ else ''); ex = ear_ or w/2-35
    if f'box_body_{k}' in s.P: return k
    o = box(w, d, h, (0, -d/2, h/2), 3)-box(w-4, d, h-4, (0, -d/2-2, h/2)); lip = box(w, 14, h, (0, -d+7, h/2), 2)-box(w-26, 30, h-26, (0, -d+7, h/2)); o = cut(o+lip, [cyl(20.4, 9, (x, yy, -3), n=14) for x, yy in gx(w, ng)]+([box(window[0], 9, window[1], (0, 0, window[2]))] if window else []))
    if k == '300x320_4': o = cut(o, [box(12, 52, 52, (-w/2, -29.8, 95))])          # the trunking of the bedplate opens into this side
    ear = lambda q: xz(poly([(-14, -12*q), (14, -12*q), (14, 20*q), (-14, 20*q)], [circ(0, 10*q, 9)]), -3, 0)
    BODY[k] = union([o]+[ear(1 if z else -1).translate((x, 0, z)) for x in (-ex, ex) for z in (0, h) if not window]); s.part(f'box_body_{k}', BODY[k], 'paint_grey')
    s.part(f'box_door_{k}', union(box(w+6, 2, h+6, (0, -1, h/2), .8), *[box(2, 14, h+6, (q*(w/2+4), 6, h/2)) for q in (-1, 1)], *[box(w+10, 14, 2, (0, 6, h/2+q*(h/2+4))) for q in (-1, 1)], box(w-90, 6, 26, (0, 2, h*.25)), box(w-90, 6, 26, (0, 2, h*.75))), 'paint_grey')
    s.part(f'box_seal_{k}', box(w-2, 5, h-2, (0, 0, h/2))-box(w-22, 9, h-22, (0, 0, h/2)), 'rubber'); s.part(f'box_back_plate_{k}', whole(cut(union(box(w-50, 2.5, h-60, (0, 0, h/2)), *[cyl(12, 5.8, (x, -.5, z), 'y') for x in (-w/2+42, w/2-42) for z in (46, h-46)]), [box(window[0]+6, 9, window[1]+6, (0, 0, window[2]))] if window else [])), 'galv')
    if (w, h) == (300, 380): WIRE[k] = [s.part(f'box_wire_{k}_{i}', q, ('plastic_red', 'cable_grey', 'cable_black', 'paint_yellow')[i % 4]) for i, q in enumerate(wires(10, w-90, h*.42, w))]
    return k
BODY = {}
def held(d, Ts, L, depth, strut=0):
    """bolts with a nut behind the last plate, depth below the seat of the head; strut: a square nut behind the lips of a mounting channel instead, 1: the channel runs along local X, 2: along local Y"""
    s.bolted(d, Ts, L=L)
    n = s.kind(f'strut_nut_m{d}', lambda: box(20, 34, 9, (0, 0, 4.5), .6)-cyl(.98*d, 20, (0, 0, -5), n=14), 'zinc_bolt') if strut else s.kind(f'nut_m{d}', lambda: nut(d), 'zinc_bolt')
    for T in Ts: s.put(n, T=T@mat((0, 0, -depth), (180, 0, 90 if strut == 2 else 0)))
def whole(m): return max(m.decompose(), key=lambda q: q.volume())      # what a cut leaves in one piece, without the crumbs
def jbox(w, h, d, ng, T, open_=0, warnp=True, name=True, no=None, window=None, bolts=True, ds=(), top=(), ear_=0, strut=None):
    """a junction box with everything on and in it, at matrix T (local: back Y=0, front -Y, foot Z=0)"""
    k = boxparts(w, h, d, ng, window, ear_); ex = ear_ or w/2-35; Tb = [mat((x, -3, z), (90, 0, 0)) for x in (-ex, ex) for z in (-10, h+10)]
    with s.frame(T=T):
        s.put(s.kind(f'box_body_{k}_top_bored', lambda: BODY[k]-union(*[cyl(10, 40, (*q, h-25)) for q in top]), 'paint_grey') if top else f'box_body_{k}'); s.put(f'box_back_plate_{k}', at=(0, -7.5, 0)); bolts and (s.bolted(8, Tb, L=16) if strut is None else held(8, Tb, 25, 12.1+strut, 1))
        s.put(f'box_seal_{k}', at=(0, -d-2.6, 0))
        with s.frame(at=(-w/2-9.5, -d-5, 0), rot=(0, 0, -open_)):
            with s.frame(at=(w/2+9.5, -14, 0)):
                s.put(f'box_door_{k}')
                for z in ((.2*h, .8*h) if h < 500 else (.15*h, .5*h, .85*h)): s.put('latch_quarter_turn', at=(w/2-22, -2.1, z), rot=(90, 0, 0))
                if name: s.label((-.12*w, -2.1, .86*h), (0, -1, 0), min(140, round(w*.45)), 34)
                if no is not None: numplate(NO(no), mat((.24*w, -2.1, .86*h if h < 360 else .7*h) if w > 310 else (.2*w, -2.1, .52*h), (90, 0, 0)))
                if warnp: warn(mat((-.12*w if w > 310 else -.21*w, -2.1, .5*h), (90, 0, 0)))
        for z in (.18*h, .82*h):
            Hg = mat((-w/2-6.8, -d-5, z), (0, 0, -90))
            if not open_: s.put('hinge', T=Hg)
            else: s.put('hinge_body_leaf', T=Hg); s.put('hinge_door_leaf', T=mat((-w/2-9.5, -d-5, 0), (0, 0, -open_))@mat((w/2+9.5, d+5, 0))@Hg)
        zt = h*.5
        for r, z in enumerate((zt, zt+90) if h > 330 else (zt,)):
            s.put('din_rail_200' if w > 210 else 'din_rail_180', at=(0, -9.3, z), rot=(90, 0, 0)); s.put('terminal_block_row', at=(0, -17.3, z), rot=(90, 0, 0))
            if r == 0: s.put('terminal_bridge', at=(0, -17.3, z), rot=(90, 0, 0))
        if h > 480:
            s.put('din_rail_200', at=(0, -9.3, h-110), rot=(90, 0, 0))
            for i in range(6): s.put('relay_module', at=(-75+30*i, -17.3, h-110), rot=(90, 0, 0)); s.put('relay_lamp', at=(-75+30*i, -88.5, h-97), rot=(90, 0, 0))
        if open_:
            for q in WIRE[k]: s.put(q, at=(0, -70.8, 26))
        for j_, (x, y) in enumerate(gx(w, ng)): ds[j_:j_+1] == [-1] or s.put(gland(ds[j_] if j_ < len(ds) else 0), at=(x, y, -.2), rot=(180, 0, 0)); s.put('gland_locknut', at=(x, y, 2.3))
        s.put(s.kind('earth_stud_m8', lambda: nutted(8, 14, 10), 'brass'), at=(w/2+.1, -d*.45, 30), rot=(0, 90, 0)); s.put(s.kind('nut_m8_brass', lambda: nut(8)-cyl(7.9, 20, (0, 0, -5), n=16), 'brass'), at=(w/2-2.2, -d*.45, 30), rot=(0, -90, 0)); s.put('earth_lug', at=(w/2+9.6, -d*.45, 30), rot=(0, 90, 0))
def fuelside(x, y, z): return mat((x, y, z), (0, 0, -90))      # box hung with its back towards the engine, door towards the fuel-side gallery; local +X runs to -Y
def exhside(x, y, z): return mat((x, y, z), (0, 0, 90))        # door towards the exhaust side; local +X runs to +Y
def _cross(y):
    q = [b for b in BEAMS if abs(b-y) < 200]; return y if not q else q[0]+205
CROSS = [_cross(y+900) for y in TC_Y]; [s.port('turbocharger_conduit', (2800, y, 6984), (1, 0, 0), 'gallery', 20, 'conduit across the bearers of the cooler platform (X 2775..3155): opening 34 wide wanted in them at this Y') for y in CROSS]; DROPS[2] += CROSS; DROPS[1] += [6300, 6850, 8000, 8400, 8520, 8640, 13400]         # where the conduits of the turbochargers cross the exhaust tray, beside the columns of the receiver
RUNBOX = lambda t: [[i for i in range(14) if a < CYL[i] < b and not (t == 2 and i in NOEXH)] for _, _, a, b in [q for q in RUNS if q[0] == t]]
NOEXH = [min(range(14), key=lambda i: abs(CYL[i]-y)) for y in (BLOWER['y'][0], BLOWER['y'][-1])]      # there an auxiliary blower stands where the box would be
TCBOX = [min((i for i in range(14) if i not in NOEXH), key=lambda i: abs(CYL[i]+60-y-(0 if k else 300))) for k, y in enumerate(TC_Y)]      # receiver box that takes the sensors of a turbocharger
def chain(key, t, i, glands, zg, way, d, rb=5, tip=16, dy=0):
    """the cables that go from box to box: half of the glands of a box take the cables that come from the box before (or from the end box of the tray), the other half send as many on to the next. Between the boxes they lie flat side by side in the free
    lane of tray t, and no cable crosses another. glands: [(x, y)] in the cylinder's frame, zg the height where they open, way(X, y, gx) -> the corners between lane and gland. Kinds are named by the two ends they join"""
    x, z, W = TR[t]; off, pt = LANE[t]; sg = 1 if off > 0 else -1; g = sorted(glands, key=lambda q: q[1]); m = len(g)//2; gi, go = g[:m], g[m:][::-1]; z0 = floor(t)+d/2+1.6; R = [q for q in RUNBOX(t) if i in q][0]; k = R.index(i); run = [q for q in RUNS if q[0] == t][RUNBOX(t).index(R)]; ramp = lambda z1: 90+(.3 if t == 0 else .9)*abs(z1-z0)
    X = lambda j: x+off+sg*((m-1)/2-j)*pt
    def end(j, gl, q):                                    # from the lane (q = -1: coming from the free end) to the gland
        w = way(X(j), gl[1], gl[0]); return [(X(j), gl[1]+q*ramp(w[0][2]), z0), (X(j), gl[1]+q*55, w[0][2])]+w+[(gl[0], gl[1]+dy, zg+tip)]
    Y = CYL[i]; L = Y-CYL[R[k-1]] if k else 0; rn = f'_{run[1]+1}' if t == 2 else ''
    for j in range(m):
        a = [(X(j), run[2]+4-Y, z0)] if not k else [(p[0], p[1]-L, p[2]) for p in end(j, go[j], 1)][::-1]; nm = f'cable_{key}_'+(f'end_box{rn}_to_first_box' if not k else 'box_to_next_box'+('' if L == PITCH else '_over_gear_bay' if L == PITCH+GAP else f'_{L:.0f}_on'))+f'_{j+1}'
        if nm not in s.P: s.part(nm, rope(lay(a+end(j, gi[j], -1), rb*d, 0), d/2, 8), 'cable_grey' if j % 2 else 'cable_black')
        s.put(nm)
        if i == R[-1]: s.put(s.part(f'cable_{key}_last_box_to_end_box{rn}_{j+1}', rope(lay(end(j, go[j], 1)[::-1]+[(X(j), run[3]-4-Y, z0)], rb*d, 0), d/2, 8), 'cable_grey' if j % 2 else 'cable_black'))
        for e, yes in ((0, not k), (1, i == R[-1])):
            if yes: CARGO.setdefault((t, run[1]), ([], []))[e].append((X(j)-x, d/2+1.6, d))
    q = s.kind(f'cable_tie_{key}', lambda: strap([(X(j)-x-off, d/2+1.6, d) for j in range(m)], 0), 'plastic_black'); zz = ramp(way(X(0), 0, 0)[0][2])
    for a, b in ([(run[2]-Y if not k else go[0][1]-L+zz, gi[0][1]-zz)]+([(go[0][1]+zz, run[3]-Y)] if i == R[-1] else [])):
        n = max(1, round((b-a)/420)); [s.put(q, at=(x+off, a+(b-a)*(c+.5)/n, floor(t))) for c in range(n) if b-a > 60]

def smooth(P, sig=45, step=16):
    """evenly spaced, corners eased, ends kept"""
    P = np.array(P, float); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; n = max(4, int(L[-1]/step)); z = np.linspace(0, L[-1], n+1); q = np.c_[[np.interp(z, L, P[:, i]) for i in range(3)]].T; k = int(3*sig/step); w = np.exp(-.5*(np.arange(-k, k+1)*step/sig)**2); w /= w.sum()
    e = np.concatenate([2*q[0]-q[k:0:-1], q, 2*q[-1]-q[-2:-k-2:-1]]) if n > k+1 else q; return np.c_[[np.convolve(e[:, i], w, 'valid') for i in range(3)]].T if n > k+1 else q
def beside(P, n0, off, a=0, b=None):
    """the line that runs beside P (from arc length a to b) at the distance off, on the side n0 at its start, turning with it"""
    P = np.array(P, float); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; b = L[-1] if b is None else b if b > 0 else L[-1]+b; z = np.linspace(a, b, max(3, int((b-a)/25))); q = np.c_[[np.interp(z, L, P[:, i]) for i in range(3)]].T; T = np.gradient(q, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; u = A(*n0); o = []
    for p_, t_ in zip(q, T): u = u-t_*(u@t_); u /= np.linalg.norm(u); o.append(p_+u*off)
    return np.array(o), q, T
def armoured(key, P, d, mt='hose'):
    if key not in s.P:
        L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; k = max(4, int(L[-1]/11)*2); z = np.linspace(0, L[-1], k+1); q = np.c_[[np.interp(z, L, P[:, i]) for i in range(3)]].T; s.part(key, rope(q, np.where(np.arange(k+1) % 2, d/2, d/2*.88), 7), mt)
    s.put(key)

# ================================================================ feet on the platforms: a bolt goes down between two bars of the grating and pulls a flat bar up against them
def _deck():
    P, C = [], []; f = OUT+'/gallery.npz'
    if not os.path.exists(f): print('no gallery yet: feet stand where they were drawn, build wiring again after it'); return P, C
    d = np.load(f)
    for i, q in enumerate(json.loads(str(d['meta']))):
        if 'grating_panel' not in q['name'] and not q['name'].startswith(('grating_clip', 'gallery_foot_bolt')):
            v, fa = d[f'v{i}'], d[f'f{i}']
            for T in d['T'][d['part'] == i].astype(float):
                w = v@T[:3, :3].T+T[:3, 3]; a, b = w.min(0), w.max(0)
                if any(a[2] < h-30 and b[2] > h-47 for h in (8516, GAL_FUEL[0][0])): U_.append((a, b, w, fa))
        g = 'grating_panel' in q['name']; h = any(w in q['name'] for w in ('chequer', 'clip', 'strip', 'stanchion', 'toe', 'screw', 'bolt', 'sill', 'rim', 'collar'))
        if not (g or h): continue
        v, fa = d[f'v{i}'], d[f'f{i}']; lo, hi = v.min(0), v.max(0); sec = None
        for T in d['T'][d['part'] == i].astype(float):
            c = T[:3, :3]@((lo+hi)/2)+T[:3, 3]; e = np.abs(T[:3, :3])@((hi-lo)/2)
            if g:
                if sec is None: sec = [solid(v, fa)]
                P.append((c-e, c+e, T, sec))
            else: C.append((c-e, c+e))
    return P, C
U_ = []; UB = None
DECK = _deck()
def under(x, y, z):
    """does the frame of the platform stand where the clamp, the nut or the end of a bolt below the grating would be"""
    global UB
    if UB is None: UB = (np.array([q[0] for q in U_]).reshape(-1, 3), np.array([q[1] for q in U_]).reshape(-1, 3))
    lo, hi = A(x-14, y-36, z-47), A(x+14, y+36, z-30.6)
    for i in np.where(((UB[0] <= hi) & (UB[1] >= lo)).all(1))[0]:
        w, fa = U_[i][2:]; t = w[fa]
        if ((t.min(1) <= hi) & (t.max(1) >= lo)).all(1).any(): return True
    return False
def footing(x, y, z, bolts, base, tag, reach=60, only_y=False):
    """the place nearest to (x, y) on the deck whose top is at z where all bolts [(dx, dy)] fall between the bars and the base (half length, half width) meets no clip, screw or toe board. Said once per tag and cylinder"""
    P = [q for q in DECK[0] if abs(q[1][2]-z) < 3 and q[0][0] < x+300 and q[1][0] > x-300 and q[0][1] < y+300 and q[1][1] > y-300]; C = [q for q in DECK[1] if q[0][2] < z+12 and q[1][2] > z-34 and q[0][0] < x+300 and q[1][0] > x-300 and q[0][1] < y+300 and q[1][1] > y-300]
    if not P: return x, y, False
    cs = []
    for lo, hi, T, sec in P:
        k = tuple(np.round(T[:2, :2].ravel(), 2))
        if len(sec) == 1: sec += [sec[0].slice(-4.5), sec[0].slice(-15)]
        inv = np.linalg.inv(T); l = (inv@A(x, y, z, 1))[:2]; w = CS.square((900, 900), True).translate(tuple(l)); cs.append((lo, hi, inv, [w ^ q for q in sec[1:]]))
    def ok(px, py):
        if any(q[0][0] < px+base[0]+1 and q[1][0] > px-base[0]-1 and q[0][1] < py+base[1]+1 and q[1][1] > py-base[1]-1 for q in C): return False
        if any(under(px+a, py+b, z) for a, b in bolts): return False
        for a, b in bolts:
            hit = False
            for lo, hi, inv, S in cs:
                if lo[0]+16 < px+a < hi[0]-16 and lo[1]+16 < py+b < hi[1]-16:
                    l = (inv@A(px+a, py+b, z, 1))[:2]; w = [S[0] ^ CS.circle(24, 16).translate(tuple(l)), S[1] ^ CS.circle(24, 16).translate(tuple(l))]
                    if w[0].area() < 60 or any((q ^ CS.circle(6, 12).translate(tuple(l))).area() > .2 for q in S): return False
                    hit = True
            if not hit: return False
        return True
    for r in sorted(((dx, dy) for dx in ((0,) if only_y else range(-reach, reach+1, 6)) for dy in range(-reach, reach+1, 2)), key=lambda q: abs(q[0])+abs(q[1])):
        if ok(x+r[0], y+r[1]): return x+r[0], y+r[1], True
    if tag: print(f'no footing for {tag} near ({x:.0f}, {y:.0f}, {z:.0f})')
    return x, y, False
s.part('grating_bar_clamp', box(70, 26, 6, (0, 0, -3), .6)-cyl(11.4, 20, (0, 0, -12), n=16), 'galv')
def clampdown(x, y, z, bolts, t):
    """M10 bolts through the grating, t = height of the seat of their heads over the deck"""
    for a, b in bolts: s.bolted(10, [mat((x+a, y+b, z+t+.2))], L=round(t+30+6+12)); s.put('grating_bar_clamp', at=(x+a, y+b, z-30.3), rot=(0, 0, 90)); s.put(s.kind('nut_m10', lambda: nut(10), 'zinc_bolt'), at=(x+a, y+b, z-36.5), rot=(180, 0, 0))

# ================================================================ on the cylinder tops: what the hero picture looks down on
s.part('box_post', union(box(120, 100, 8, (0, 0, 4), 1), box(50, 50, 800, (0, 0, 407), 2), *[yz(poly([(0, 0), (45, 0), (0, 60)]), -3, 3).rotate((0, 0, a)).translate((25*cos(a+90), 25*sin(a+90), 7.5)) for a in (0, 180)]), 'paint_green')
s.part('head_body', union(lathe([(0, 0), (22, 0), (26, 8), (43, 16), (45, 22), (45, 50), (43, 54), (0, 54)], 28), cyl(28, 24, (38, 0, 34), 'x')), 'cast'); s.part('head_cap', union(lathe([(0, 0), (47, 0), (47, 14), (38, 25), (15, 29), (0, 29)], 28), *[box(6, 9, 13, (46*cos(a), 46*sin(a), 7)).rotate((0, 0, 0)) for a in range(0, 360, 45)]), 'cast')
s.part('head_chain', union(*[tube(7, 4.4, 1.8, (52, 0, 30+5.2*i), 'x' if i % 2 else 'y', n=8) for i in range(6)]), 'stainless'); s.part('head_neck', union(cyl(16, 70), M.extrude(hexagon(27), 14), M.extrude(hexagon(24), 12).translate((0, 0, 56)), cyl(16, 9, (0, 0, -8))), 'stainless')
s.part('thermowell_boss', lathe([(8.3, 0), (24, 0), (24, 5), (20, 22), (18, 26), (8.3, 26)], 20), 'steel')
def head(at, to, roll=0, neck=True):
    """thermocouple connection head on its neck tube and welded boss. Returns where its conduit starts and in which direction"""
    T = aim(at, to, roll); s.put('thermowell_boss', T=T); s.put('head_neck', T=T@mat((0, 0, 34.5))); s.put('head_body', T=T@mat((0, 0, 105))); s.put('head_cap', T=T@mat((0, 0, 159.5))); s.put('head_chain', T=T@mat((0, 0, 118), (0, 0, 112.5))@mat((-1, 0, 0)))
    s.put('conduit_fitting', T=T@mat((62.2, 0, 139), (0, 90, 0))); return (T@A(62+44, 0, 139, 1))[:3], (T@A(1, 0, 0, 0))[:3]
def conduit(key, pts, d=20, r=None, amp=3, seed=1, mat_='hose'):
    if key not in s.P: s.part(key, corr(pts, d, r or 3.5*d, 7, amp, seed), mat_)
    s.put(key)
JT = dict(x=-1090, y=605, z=8900, w=300, h=320, d=140)      # the junction box of a cylinder top
s.part('cable_plug', union(cyl(22, 30, c=2), M.extrude(hexagon(24), 10).translate((0, 0, 4)), lathe([(0, 29), (9, 29), (7.6, 52), (0, 52)], 12)), 'plastic_black')
s.part('edge_connector', union(cyl(26, 3, (0, 0, -1)), cyl(30, 40, (0, 0, -40), c=2), M.extrude(hexagon(34), 12).translate((0, 0, .4)), cyl(27, 34, (0, 0, 12), c=2), cyl(17, 12, (0, 0, 46))), 'stainless'); s.part('edge_connector_bracket', cut(union(box(60, 34, 6, (-30, 0, 3), 1), box(6, 34, 62, (-3, 0, 37), 1)), [cyl(30.6, 20, (-10, 0, 40), 'x'), cyl(11, 20, (-22, 0, -5)), cyl(11, 20, (-48, 0, -5))]), 'stainless')
PORT = {(q['sub'], q['name'], q['cyl']): q for q in ports(with_='wiring')}
def tops(i):
    """top of a cylinder: a small box on two posts. In: stroke sensor of the exhaust valve, by a connector at the edge of the cover, and temperature sensor of the cover. Out: one cable straight down the wall to the box on the block"""
    j = JT; Y = j['y']; xb, zb = j['x'], j['z']; DK = 8516
    with s.frame(at=(0, CYL[i], 0), cyl=i+1):
        jbox(300, 320, 140, 3, fuelside(xb, Y, zb), no=i, ds=[7, 10, 0], strut=.2); yq = Y-75
        xp = xb+66.9; pq = (566,) if i == 13 else (328, 476)      # one side of the valve tubes; nothing within 170 of a tie rod
        for y in pq:
            x_, y_, ok = footing(xp, CYL[i]+y, DK, [(-40, 0), (40, 0)], (60, 50), f'box_post of cylinder {i+1}', 14, True); yq = y_-CYL[i] if y == pq[0] else yq; s.put('box_post', at=(xp, y_-CYL[i], DK+.3)); ok and clampdown(xp, y_-CYL[i], DK, [(-40, 0), (40, 0)], 8.3)
        for z in (zb+17, zb+303): put_strut((xp-25.7, min(pq[0]-27, Y-155), z), (xp-25.7, max(pq[-1]+27, Y+(155 if i == 13 else 90)), z), (-1, 0, 0))
        G = [(xb+y, Y-x) for x, y in gx(300, 3)]; ye = 159; yf = Y-150
        fit((-1171, yf-.3, 8990), (0, -1, 0)); conduit('conduit_valve_stroke_to_top_box'+('_last' if i == 13 else ''), [(-1171, yf-31.5, 8990)]+([(-1171, yf-95, 8990), (-1060, yf-140, 8990)] if i == 13 else [(-1171, yf-62, 8990)])+[(-955, yf-(140 if i == 13 else 62), 8990), (-955, ye+60, 9020), (-955, ye, 9100), (-900, ye, 9174.4), (-798.4, ye, 9174.4)], 20, 50, 0)
        s.put('edge_connector_bracket', T=mat((-758, ye, 9134.4))); s.put('edge_connector', at=(-757.8, ye, 9174.4), to=(1, 0, 0))
        for x in (-780, -806): s.bolted(10, [mat((x, ye, 9140.4))], L=18); s.port('tapped_hole_m10', (x, ye, 9134.4), (0, 0, -1), 'cover', 10, 'tapped hole M10, 16 deep, for the bracket of the edge connector')
        # stroke sensor of the exhaust valve (for the engine control; the alarm list does not name it): plug on its connector, the cable down beside the valve to the edge of the cover, so that valve and cover lift without a cable across the arches
        w = PORT.get(('valve', 'stroke_sensor', i+1)); e, n = (A(*w['at'])-A(0, CYL[i], 0), A(*w['to'])) if w else (A(-195, 338, 10321), A(-.5, .86603, 0)); s.put('cable_plug', at=e+n*.3, to=n)
        armoured('cable_valve_stroke_to_cover_edge', lay([e+n*52.6, e+n*115, A(-300, 470, 10200), A(-300, 470, 9440), A(-615, 460, 9400), A(-618, 420, 9260), A(-618, ye+30, 9250), A(-635, ye, 9174.2), A(-684, ye, 9174.2)], 60, 0, step=22), 11)
        nt = 'cable_cover_temperature_to_top_box'; yt = 672
        if nt not in s.P: s.part(nt, rope(lay([(-825, 745, 8730), (-825, 745, 8694), (-860, yt, 8694), (-1000, yt, 8740), (G[1][0], G[1][1], 8800), (G[1][0], G[1][1], zb-14)], 40, 0), 5, 8), 'cable_black')
        s.put(nt)
        s.put('earth_lug', at=(xp+8.3, yq-28.2+3, zb-190), rot=(90, 0, 0)); s.bolted(8, [mat((xp+8.3, yq-27, zb-190), (90, 0, 0))], L=12); braid(f'box_earth_top_{round(yq-Y+200)}', [(xb-63, yf-14, zb+16), (xb-60, yf-23, zb-50), (xb+30, min(yf, yq-30)-8, zb-100), (xp+8.3, yq-33.2, zb-126), (xp+8.3, yq-28.2, zb-157.6)])
def braid(key, pts, d=6):
    if key not in s.P: s.part(key, corr(pts, d, 25, 5, 0, 1, 6), 'copper')
    s.put(key)

# ================================================================ block side, seen from the second platform: box, transmitter rack, solenoid valves, heads in the sensor bosses of the block
def shape(pts, y0, y1): return xz(poly(pts), y0, y1)
s.part('manifold_block', cut(box(44, 62, 66, (0, 0, 33), 2), [cyl(12, 70, (0, -35, 18), 'y', n=10), cyl(8, 70, (0, -35, 50), 'y', n=10)]), 'stainless')      # three-way valve block under each transmitter
s.part('manifold_valve', union(M.extrude(hexagon(19), 12), cyl(12, 26), cyl(5, 46, n=8), cyl(6, 44, (-22, 0, 44), 'x', c=1, n=8)), 'stainless')
s.part('transmitter_cell', union(cyl(56, 26, (0, 0, 0), 'z', 2), cyl(34, 40, (0, 0, 24)), M.extrude(hexagon(40), 14).translate((0, 0, 40))), 'stainless')
s.part('transmitter_housing', union(cyl(78, 88, (-44, 0, 0), 'x', 3), cyl(46, 44, (0, 0, -52)), cyl(30, 48, (0, 0, 0)), box(30, 40, 12, (0, 0, 36), 2)), 'paint_grey')
s.part('transmitter_window', cyl(56, 4, (0, 0, 0)), 'glass'); s.part('transmitter_dial', cyl(54, 1.5), 'dial'); s.part('transmitter_cover', union(tube(84, 58, 16, c=2), *[box(10, 5, 14, (41.5*cos(a), 41.5*sin(a), 7)).rotate((0, 0, 0)) for a in range(0, 360, 30)]), 'paint_grey'); s.part('transmitter_back_cover', union(cyl(77, 14, c=2), box(60, 8, 6, (0, 0, 16), 1)), 'paint_grey')
s.part('tag_plate', plate(rrect(56, 20, 3), 1.2), 'plate_text')
s.part('compression_union', union(M.extrude(hexagon(17), 13), cyl(11, 26, n=12), M.extrude(hexagon(17), 11).translate((0, 0, 15)))-cyl(8.8, 40, (0, 0, -5), n=12), 'stainless')
for nm_, d_ in (('bulkhead_union', 8),): s.part(nm_, union(M.extrude(hexagon(19), 9), cyl(14, 34, (0, 0, -17.6), n=16), M.extrude(hexagon(17), 11).translate((0, 0, 11)), M.extrude(hexagon(18), 6).translate((0, 0, -11.6)))-cyl((d_+.6)/cos(15), 40, (0, 0, -30), n=12)-cyl(d_-2, 60, (0, 0, -30), n=12), 'stainless')
def transmitter(T):
    """pressure transmitter on its three-valve manifold; T: foot of the manifold, +Z up, +X towards the reader. Returns gland position (local) for its cable"""
    with s.frame(T=T):
        s.put('manifold_block'); s.put('compression_union', at=(0, 0, 0), rot=(180, 0, 0))
        for y in (-18, 18): s.put('manifold_valve', at=(22, y, 20), rot=(0, 90, 0))
        s.put('manifold_valve', at=(22, 0, 50), rot=(0, 90, 0)); s.put('transmitter_cell', at=(0, 0, 66.5)); s.put('transmitter_housing', at=(0, 0, 184)); s.put('transmitter_dial', at=(44.2, 0, 184), rot=(0, 90, 0)); s.put('transmitter_window', at=(46, 0, 184), rot=(0, 90, 0)); s.put('transmitter_cover', at=(44.2, 0, 184), rot=(0, 90, 0)); s.put('transmitter_back_cover', at=(-44.2, 0, 184), rot=(0, -90, 0)); s.put(gland(7), at=(0, 0, 232.4)); s.put('tag_plate', T=frm((28.1, 0, 79.5), (0, 1, 0), (1, 0, 0)))
def sol(): return union(box(30, 26, 58, (0, 0, 29), 1.5), box(22, 24, 30, (-24, 0, 24), 2))
s.part('solenoid_body', sol(), 'stainless'); s.part('solenoid_coil', union(box(32, 29, 40, (0, 0, 78.5), 3), cyl(12, 10, (0, 0, 98)), M.extrude(hexagon(14), 5).translate((0, 0, 107))), 'plastic_black'); s.part('solenoid_plug', union(box(22, 27, 30, (27.5, 0, 80), 2), cyl(12, 13, (27, 0, 53), n=12)), 'cable_grey'); s.part('solenoid_lamp', cyl(5, 2.5, n=10), 'lamp_glow'); s.part('solenoid_screw', capscrew(4, 0), 'zinc_bolt')
s.part('push_in_fitting', union(M.extrude(hexagon(14), 6), cyl(12, 17, n=14), cyl(14, 3, (0, 0, 17), n=14))-cyl(8.3, 30, (0, 0, 4), n=10), 'plastic_black'); s.part('silencer', union(M.extrude(hexagon(15), 5), lathe([(0, 5), (7, 5), (7, 26), (4, 32), (0, 32)], 12)), 'bronze')
s.part('air_manifold', cut(box(50, 262, 34, c=1.5), [cyl(16, 270, (8, -135, 0), 'y', n=12)]), 'stainless')
HOSE = ['cable_black', 'hose', 'plastic_red', 'cable_black', 'hose', 'cable_black']
def wallbolt(d, x, y, z, L, wall=-1168):
    """bolt screwed into the wall of the cylinder block; the tapped hole is the block's, declared here so that its owner can drill it. x = where the head sits"""
    s.bolted(d, [mat((x, y, z), (0, -90, 0))], L=L); s.port(f'tapped_hole_m{d}', (wall, y, z), (1, 0, 0), 'block', d, f'tapped hole M{d}, {round(L-(wall-x))+4} deep, for a bolt of the wiring')
def wall_struts(u0, u1, zs):
    """channels bolted across a recess of the block wall; u0..u1 along the engine (local y)"""
    for z in zs:
        put_strut((-1168.5, u0, z), (-1168.5, u1, z), (-1, 0, 0))
        for y in (u0+15, u1-15):
            if abs(y) > 700 or z > 5800: wallbolt(12, -1171.2, y, z, 26); continue
            wallbolt(12, -1171.2, y, z, 50, -1142); s.put(s.kind('strut_spacer_m12', lambda: tube(24, 13, 26, n=20), 'zinc_bolt'), at=(-1168.25, y, z), to=(1, 0, 0))      # there the wall stands 26 back
ZB = 5172                                              # foot of the block-side box
s.part('trunking', cut(box(1218, 60, 60, (0, 0, 0), .8), [box(1280, 56, 56), box(14, 5, 62, (606, -30, 0))]+[cyl(13.2 if y != 778 else 26.6, 9, (y-188, -12 if y in (548.5, 645.5, 742.5) else 0, 26), n=16) for y in (548.5, 645.5, 675, 706, 721, 742.5, 752, 778)]), 'galv'); s.part('trunking_lid_joint', box(26, 63, 63)-box(30, 60.6, 60.6), 'galv')
def cab(nm, pts, d, mt='cable_black', r=None, amp=2, seed=0, bore=0):
    """a cable built once, placed wherever its name is asked for"""
    if nm not in s.P: s.part(nm, pipe_(lay(pts, r or 5*d, amp, seed), d/2, bore/2) if bore else rope(lay(pts, r or 5*d, amp, seed), d/2, 7 if d < 9 else 8), mt)
    s.put(nm)
def fit(at, to): s.put('conduit_fitting', at=at, to=to)
def blockside(i):
    op = 112 if i == 9 else 0; XT = -1227
    with s.frame(at=(0, CYL[i], 0), cyl=i+1):
        wall_struts(-812, -462, (ZB+40, ZB+340)); jbox(300, 380, 160, 13, fuelside(-1210.5, -640, ZB), open_=op, ds=[7]*8+[9]*4+[7], strut=1); g = gx(300, 13)
        chain('block_sensors', 1, i, [(-1210.5+y, -640-x) for x, y in g[8:12]], ZB-28, lambda X, y, gx_: [(X, y, 4850), (gx_, y, 4850)], 9, 7)
        def home(lv):                                     # from the lid of the trunking to a gland of the box: the first in lies lowest, one above the other, so that none crosses
            xk = XT+12*(3 < lv < 7); z = 5013.2+7.6*{2: 0, 3: 1, 7: 2, 1: 3, 0: 4, 4: 0, 5: 1, 6: 2}[lv]; ye = -640-g[{2: 0, 3: 1, 7: 2, 1: 3, 0: 4, 4: 5, 5: 6, 6: 7}[lv]][0]; return [(xk, None, z), (xk, ye, z), (-1254.5, ye, z), (-1254.5, ye, ZB-12)]
        def feed(nm, pts, yg, lv, mt='cable_black', r=24):
            h = home(lv); xk = h[0][0]; cab(nm, pts+[(xk, yg, 5096), (xk, yg, h[0][2])]+h[1:], 7, mt, r, 0); s.put('grommet', at=(xk, yg, 5067.4))
        # heads in the four bosses of the block (its holes for sensors), their conduits to the box or down to the trunking
        for y in (-640, 640): head((-1148.5, y, 5750), (-1, 0, 0), roll=-90)
        X = -1287.5; ztop = ZB+380; fit((X, -640, ztop+.2), (0, 0, 1)); conduit('conduit_scavenge_temperature_1_to_block_box', [(X, -640, 5656.5), (X, -640, ztop+31)], 20, amp=0)
        b4 = PORT.get(('block', 'sensor_boss_4', i+1)); b4 = A(*b4['at'])-A(0, CYL[i], 0) if b4 else A(-1148, -640, 6330)
        b3 = PORT.get(('block', 'sensor_boss_3', i+1)); b3 = A(*b3['at'])-A(0, CYL[i], 0) if b3 else A(-1148, 495, 6440)
        for q in ((-1148.3, b3[1], b3[2]), (-1148.3, b4[1], b4[2])): s.put('slim_sensor', at=q, to=(-1, 0, 0))
        S1, S2 = [(A(*PORT[('block', f'lubricator_solenoid_{k}', i+1)]['at'])-A(0, CYL[i], 0)) if ('block', f'lubricator_solenoid_{k}', i+1) in PORT else A(-1276.5, y, 6210.6) for k, y in ((1, 70), (2, -40))]
        for y in (-705, -735, -765): s.put(gland(6.5), at=(X, y, ztop+.2))
        cab('cable_scavenge_sensor_4_to_block_box', [(-1248.7, b4[1], b4[2]), (-1264, b4[1], b4[2]), (-1264, b4[1]-30, b4[2]-24), (-1238, b4[1]-44, 6290), (-1234, b4[1]-70, 6272), (-1234, -735, 6270), (-1231, -735, 6170), (-1262, -735, 5960), (X, -735, 5680), (X, -735, ztop+14)], 6.5, 'cable_black', 60, 3, 61)
        for k, (S, y, z) in enumerate(((S1, -705, 6148), (S2, -765, 6164))):
            s.put('cable_plug_slim', at=S-A(0, 0, .3), to=(0, 0, -1)); cab(f'cable_lubricator_valve_{k+1}_to_block_box', [tuple(S-A(0, 0, 28.5)), (S[0], S[1], z), (S[0]-8, S[1]-60, z), (-1290, -420, z), (-1290, y, z), (-1290, y, 5900), (X, y, 5700), (X, y, ztop+14)], 6.5, 'cable_grey' if k else 'cable_black', 60, 2, 62+k)
        TB = PORT.get(('block', 'sensor_terminal_box', i+1)); TB = A(*TB['at'])-A(0, CYL[i], 0) if TB else A(-1162.3, 349, 6306); s.put('cable_plug_slim', at=TB+A(0, 0, .3))
        feed('cable_liner_temperature_to_block_box'+('_last' if i == 13 else ''), [tuple(TB+A(0, 0, 28.6)), (TB[0], TB[1], TB[2]+56), (-1176, TB[1]+70, TB[2]+56), (-1176, 467, TB[2]+56), (-1178, 467, 6322), (-1190, 630, 6322), (-1190, 690, 6322), (-1300, 690, 6322), (-1300, 800, 6270), (-1300, 800, 5138), (-1300, 706, 5126)] if i == 13 else [tuple(TB+A(0, 0, 28.6)), (TB[0], TB[1], TB[2]+56), (-1176, TB[1]+70, TB[2]+56), (-1176, 640, TB[2]+56), (-1300, 700, TB[2]+44), (-1300, 800, 6430), (-1300, 800, 5138), (-1300, 706, 5126)], 706, 1, 'cable_grey')
        feed('cable_scavenge_sensor_3_to_block_box', [(-1248.7, b3[1], b3[2]), (-1264, b3[1], b3[2]), (-1264, b3[1]+20, b3[2]-20), (-1264, b3[1]+30, 6246), (-1264, 816, 6246), (-1264, 816, 6120), (-1276, 806, 6040), (-1276, 806, 5152), (-1276, 675, 5148)], 675, 0)
        yt = JT['y']+32; xt = JT['x']-44;  yw = 748.2; feed('cable_top_box_to_block_box'+('_last' if i == 13 else ''), [(xt, yt, JT['z']-12), (xt, yt, 8790), (-1172.8, yw, 8730), (-1172.8, yw, 6700), (-1262, yw, 6600), (-1262, yw, 6400), (-1318, yw, 6330), (-1318, 824, 6240), (-1318, 824, 5200), (-1318, 721, 5112)], 721, 7)
        for z in (6980, 6760): s.put('cable_saddle_9_one', T=frm((-1172.8, yw, z), (0, -1, 0), (0, 0, 1)))
        # transmitters
        wall_struts(462, 812, (ZB+8, ZB+74)); s.put(s.kind('rack_plate', lambda: box(4, 340, 100, (-2, 0, 50), .8), 'paint_green'), at=(-1210, 632, ZB-8)); held(8, [mat((-1214.2, 632+y, ZB-8+z), (0, -90, 0)) for y in (-83.5, 110.5) for z in (16, 82)], 25, 13.9, 2)
        for k in range(3):
            y = 500+97*k; transmitter(mat((-1236.4, y, ZB+30), (0, 0, 180)))
            nm = f'impulse_pipe_{k+1}'; zi = ZB-40-20*k
            if nm not in s.P: s.part(nm, sweep([(-1236.4, y, ZB+20), (-1236.4, y, zi), (-1236.4, 474, zi), (-1192, 474, zi)], 8, 22, 5, n=10), 'steel')
            s.put(nm); s.put('compression_union', at=(-1168.3, 474, zi), rot=(0, -90, 0))
            zc = ZB+30+184+48.2+15; feed(f'cable_pressure_transmitter_{k+1}_to_block_box', [(-1236.4, y, zc), (-1236.4, y, zc+52), (-1240, y+48.5, zc+52), (-1250, y+48.5, ZB+110)], y+48.5, (6, 5, 4)[k], 'cable_grey' if k == 1 else 'cable_black', 22)
        # solenoid valves on their air manifold
        wall_struts(462, 812, (5877, 6027)); s.put(s.kind('valve_plate', lambda: cut(box(4, 350, 290, (-2, 0, -30), .8), [cyl(9, 9, (-7, y, z), 'x', n=10) for y in (-150, 150) for z in (-75, 75)]), 'paint_green'), at=(-1210, 637, 5952)); held(8, [mat((-1214, 637+y, 5952+z), (0, -90, 0)) for y in (-150, 150) for z in (-75, 75)], 25, 13.7, 2)
        with s.frame(at=(-1214.5-17, 660, 5937)):
            s.put('air_manifold', rot=(0, 90, 0)); s.bolted(6, [mat((-17.2, y, 0), (0, -90, 0)) for y in (-122, 122)], L=45, head='cap'); [s.put(s.kind('nut_m6', lambda: nut(6), 'zinc_bolt'), T=mat((-17.2, y, 0), (0, -90, 0))@mat((0, 0, -38.6), (180, 0, 0))) for y in (-122, 122)]
            for k in range(6):
                y = -100+40*k; T = mat((-17.3, y, -4), (0, -90, 0))@mat(rot=(0, 0, 180)); s.put('solenoid_body', T=T); s.put('solenoid_coil', T=T); s.put('solenoid_plug', T=T); s.put('solenoid_lamp', T=T@mat((27, 0, 95)))
                s.put('push_in_fitting', at=(-10, y, 25.2)); s.put('solenoid_screw', T=T@mat((-28, 0, 39.2))); s.put(s.kind('cable_air_valve_to_valve_box', lambda: rope(lay([(-97, 0, -46), (-97, 0, -68), (-45, 0, -74), (-45, 0, -90)], 12), 2.75, 8), 'cable_black'), at=(0, y, 0))
            s.put('silencer', at=(0, -131.2, 0), rot=(90, 0, 0)); s.put('compression_union', at=(0, 131.2, 0), rot=(-90, 0, 0))
        s.put(s.kind('valve_terminal_box', lambda: cut(union(box(64, 236, 44, (-32.2, 0, 0), 4), box(4, 240, 48, (-60, 0, 0), 1)), [cyl(6.4, 20, (-28, -100+40*k-0, 15), n=8) for k in range(6)]), 'paint_grey'), at=(-1214.2-0, 660, 5822)); s.put(gland(7), at=(-1246, 778.2, 5822), rot=(-90, 0, 0))
        feed('cable_air_valves_to_block_box', [(-1246, 790, 5822), (-1246, 819, 5822), (-1238, 803, 5765), (-1238, 803, 5690), (-1232, 766, 5560), (XT, 752, 5120)], 752, 3)
        for k in range(6):                                # six hoses side by side, the one with the longest way over the others
            y = 560+40*k; x = -1241.5; dh = 10 if i == 13 else 0; y2 = 708+21*k+dh; h_ = 6010+11*(5-k); nm = f'hose_air_valve_{k+1}_to_bulkhead'+('_last' if dh else '')
            if nm not in s.P: s.part(nm, pipe_(lay([(x, y, 5972), (x, y, h_), (x, y2, h_), (x, y2, 6400), (-1195, y2, 6480), (-1195, y2, 6526)], 22, 0), 3.9, 2.7, 10), HOSE[k])
            s.put(nm); s.put('bulkhead_union', at=(-1195, y2, 6540.3))
        ta = 'air_supply_tube'+('_last' if dh else '')
        if ta not in s.P: s.part(ta, sweep([(-1231.5, 796, 5937), (-1231.5, 822, 5937), (-1231.5, 830+dh, 6250), (-1195, 834+dh, 6470), (-1195, 834+dh, 6526)], 8, 24, 6, n=10), 'copper')
        s.put(ta); s.put('bulkhead_union', at=(-1195, 834+dh, 6540.3)); s.put(s.kind('cable_tie_air_hoses', lambda: strap([(0, -708-21*k, 7.8) for k in range(6)], 0).rotate((90, 0, 0)), 'plastic_black'), at=(-1241.5, 0, 6250))
        s.put(s.kind('hose_plate', lambda: cut(union(box(42, 145, 5, (-24, 0, 0), .8), box(5, 145, 60, (-2.7, 0, -30), .8)), [cyl(14.8, 9, (-27, y_-771, -5), n=16) for y_ in [708+21*k for k in range(6)]+[834]]), 'paint_green'), at=(-1168.3, 771+dh, 6537.4)); [wallbolt(6, -1173.8, 800, z, 18) for z in (6496, 6520)]
        s.label((-1214.3, 637, 6056), (-1, 0, 0), 140, 34)
        # conduits of the two left-hand heads
        conduit('conduit_scavenge_temperature_2_to_trunking', [(X, 640, 5656.5), (X, 640, 5600), (X, 788, 5545), (-1262, 786, 5300), (XT, 778, 5130), (XT, 778, 5098.6)], 20, 45, 0); fit((XT, 778, 5067.3), (0, 0, 1))
        h = home(2); cab('cable_scavenge_temperature_2_to_block_box', [(XT, 778, 5082), (XT, 778, h[0][2])]+h[1:], 7, 'cable_grey', 20, 0)
        s.put('trunking', at=(XT, 188, 5037), rot=(0, 0, 90)); [s.put('trunking_lid_joint', at=(XT, y, 5037), rot=(0, 0, 90)) for y in (-200, 212, 510)]
        for y in (-330, 100, 420): s.put(s.kind('trunking_bracket', lambda: union(box(5, 40, 124, (-2.7, 0, 0), .6), box(26.3, 40, 84, (12.85, 0, 20), .6), *[box(82, 40, 4, (-44, 0, k*32.4), .4) for k in (-1, 1)], *[xz(poly([(-4, k*33), (-60, k*33), (-4, k*(33+24))]), -2, 2) for k in (-1, 1)]), 'paint_green'), at=(-1168.3, y, 5037)); [wallbolt(8, -1173.6, y+q, 5084.6, 48, -1142) for q in (-14, 14)]
        s.put(s.kind('cable_tie_block_feeds', lambda: strap([(12*(k > 4), 5013.2-5037+7.6*(k % 5), 7) for k in range(8)], 0), 'plastic_black'), at=(XT, -470, 5037))
s.part('slim_sensor', union(cyl(24, 3, (0, 0, -1)), cyl(29.4, 30, (0, 0, -30), n=16), M.extrude(hexagon(36), 16).translate((0, 0, .3)), cyl(24, 40, (0, 0, 16)), cyl(17, 18, (0, 0, 55)), box(19, 19, 30, (0, 0, 77), 3), cyl(13, 0+12, (0, 0, 88), n=12)), 'stainless')
s.part('cable_saddle_9_one', union(tube(12.8, 9.6, 12, (0, 0, -6), n=14) ^ box(99, 99, 99, (0, -49.5+4, 0)), box(21, 2, 12, (6, 3.2, 0))-box(11, 9, 20)), 'galv')
s.part('cable_saddle_9', union(tube(14, 9.6, 12, (0, 0, -6), n=14) ^ box(99, 99, 99, (0, -49.5+4, 0)), box(34, 2, 12, (0, 3.2, 0))-box(12, 9, 20)), 'galv')
s.part('cable_plug_slim', union(cyl(16, 12, c=1), lathe([(0, 11), (7, 11), (5.6, 28), (0, 28)], 12)), 'plastic_black')
s.part('grommet', union(tube(14.2, 7.8, 2.6, n=16), tube(12.6, 7.8, 4, (0, 0, -3.4), n=16)), 'rubber')
def railside(i):
    """cables between the control boxes on the rail unit (fuel declares their glands), through the tray under the third platform"""
    G = [(q['at'][0], q['at'][1]-CYL[i], q['at'][2]) for (sb, nm, c), q in PORT.items() if sb == 'fuel' and nm.startswith('control_box_cable') and c == i+1] or [(-2060, 325+42*k, 7267.5) for k in range(6)]
    with s.frame(at=(0, CYL[i], 0), cyl=i+1): dy = 90; chain('injection_control', 0, i, [(q[0], q[1]-dy) for q in G], G[0][2], lambda X, y, gx_: (lambda v: [(X, v, 6946), (TR[0][0]+182, v, 6946), (TR[0][0]+182, v, 6828), (gx_, v, 6828)]+[(gx_, v, 7480), (gx_, y+dy, 7700)])(y+(-8 if gx_ < -2705 else 8)), 9, 6, tip=-.3, dy=dy)
# ================================================================ what carries the trays
s.part('tray_edge_clip', union(box(3, 40, TH+31, (1.9, 0, (TH+31)/2-27)), box(16, 40, 3, (-4.6, 0, TH+2.3))), 'galv'); s.part('tray_edge_clip_short', union(box(3, 40, TH+18, (1.9, 0, (TH+18)/2-14)), box(16, 40, 3, (-4.6, 0, TH+2.3))), 'galv')
def saddle(t, y, half, tf, js=None, side=0, nm=''):
    """what a tray rests on: a saddle clamped to the flange of a beam (half: half its width, tf: its thickness) without a hole in it, and clips that grip the edges of the tray from outside, so that nothing stands in the way of the cables.
    js: where the clips sit along the tray; side: only this edge of the flange is free, because a runner of the grating lies on the other half"""
    x, z, W = TR[t]; z0 = z-30; zs = {0: 6868, 2: 7074}[t]; H = z0-zs-.6; low = H < 30; yo = half+10; e = W/2+16 if low else W/2-24; js = js or ((0,) if low else (-82, 82)); q_ = [(k*e, j*yo) for k in (-1, 1) for j in ((side,) if side else (-1, 1))]
    def body():
        if low:
            ya, yb = (-yo-11, yo+11) if not side else sorted((-side*7, side*(yo+11))); m, l = (ya+yb)/2, yb-ya
            return cut(union(box(W-1, min(l, 100), H, (0, m, H/2), .6), *[box(42, l, H, (k*(W/2+8), m, H/2), .6) for k in (-1, 1)]), [box(44, 48, 60, (k*(W/2+21.5), j, 0)) for k in (-1, 1) for j in js])
        ear = [box(26, 2*yo+22, 6, (k*e, 0, 3), .6) for k in (-1, 1)]
        return union(box(2*e, 60, 6, (0, 0, 3)), *ear, *[box(6, 60, H-8, (k*(e-26), 0, H/2)) for k in (-1, 1)], box(W-1, 210, 5, (0, 0, H-2.5)), *[box(4, 210, 30, (k*(W/2-2.5), 0, H-15)) for k in (-1, 1)])
    s.put(s.kind(f'tray_saddle_{TNAME[t]}{nm}', body, 'paint_green'), at=(x, y, zs+.3))
    s.bolted(10, [mat((x+a, y+b, zs+.5+(H if low else 6))) for a, b in q_], L=round((H if low else 6)+tf+24))
    for a, b in q_:
        c = 1 if b > 0 else -1; s.put(s.kind(f'beam_clamp_jaw_{tf}', lambda: cut(union(box(30, 34, 9, (0, -3, -tf-5), .6), box(30, 7, tf+9, (0, 11.4, -(tf+9.6)/2-.3), .6)), cyl(11.4, 90, (0, 0, -80), n=16)), 'galv'), at=(x+a, y+b, zs), rot=(0, 0, 0 if c > 0 else 180)); s.put(s.kind('nut_m10', lambda: nut(10), 'zinc_bolt'), at=(x+a, y+b, zs-tf-9.8), rot=(180, 0, 0))
    for k in (-1, 1):
        for j in js: s.put('tray_edge_clip_short' if low else 'tray_edge_clip', at=(x+k*W/2, y+j, z0), rot=(0, 0, 0 if k > 0 else 180)); (lambda Q: s.bolted(6, Q, L=20) if low else held(8, Q, 17, 8.3))([mat((x+k*(W/2+3.6), y+j, z0-(8 if low else 16)), (0, 90*k, 0))])
def tray_seat(W, r=210): return union(box(W-1, r, 5, (0, 0, -2.5)), *[box(4, r, 30, (k*(W/2-2.5), 0, -15)) for k in (-1, 1)])      # the channel a tray lies in; its clips are bolted to the two sides
def clips(t, y):
    x, z, W = TR[t]; z0 = z-30
    for k in (-1, 1):
        for j in (-82, 82): s.put('tray_edge_clip', at=(x+k*W/2, y+j, z0), rot=(0, 0, 0 if k > 0 else 180)); held(8, [mat((x+k*(W/2+3.6), y+j, z0-16), (0, 90*k, 0))], 17, 8.3)
def arm(y):
    """arm of the block tray: square tube welded to the top rail of the crankcase wall (X -1222, Z 4720..4769), a channel for the tray on its end"""
    x, z, W = TR[1]; z0 = z-30; L = -1222.6-(x-W/2)
    s.put(s.kind('block_tray_arm', lambda: union(box(L, 50, 42, (L/2-W/2, 0, -26), 1.5)-box(L+9, 44, 36, (L/2-W/2, 0, -26)), box(3, 48, 40, (-W/2+2.5, 0, -26)), tray_seat(W)), 'paint_green'), at=(x, y, z0-.3)); clips(1, y)
    s.put(s.kind('block_tray_arm_weld', lambda: weld([(0, -25, 21), (0, 25, 21)], 5), 'paint_green'), at=(-1223, y, z0-25.5)); s.put('block_tray_arm_weld', at=(-1223, y, z0-25.5-41))
def hanger(y, half, tf):
    """a frame clamped to the bottom flange of a beam (Z 3938); the tray lies on its cross-piece. No hole in the beam"""
    x, z, W = TR[3]; z0 = z-30; zs = 3938; D = zs-.3-(z0-.3); e = W/2+12; yo = half+10
    s.put(s.kind('cooler_tray_hanger', lambda: union(*[box(26, 2*yo+22, 6, (k*e, 0, D-3), .6) for k in (-1, 1)], *[box(6, 60, D+36, (k*(W/2+22), 0, (D-36)/2)) for k in (-1, 1)], box(W+50, 60, 6, (0, 0, -33)), tray_seat(W)), 'paint_green'), at=(x, y, z0-.3)); clips(3, y)
    for k in (-1, 1):
        for c in (-1, 1):
            X = x+k*(e-1.5); s.bolted(10, [mat((X, y+c*yo, zs-6.5), (180, 0, 0))], L=40); s.put(jaw(tf), at=(X, y+c*yo, zs), rot=(180, 0, 0 if c < 0 else 180)); s.put(s.kind('nut_m10', lambda: nut(10), 'zinc_bolt'), at=(X, y+c*yo, zs+tf+9.8))
def hanger_flat(y, half=45, tf=10):
    """the same without the channel, over the tee of the cooling-water main (its top at Z 3864): the tray is bolted to the two legs through its sides"""
    x, z, W = TR[3]; z0 = z-30; zs = 3938; D = zs-z0; e = W/2+12; yo = half+10; l = W/2+10
    s.put(s.kind('cooler_tray_hanger_flat', lambda: union(*[box(26, 2*yo+22, 6, (k*e, 0, D-3), .6) for k in (-1, 1)], *[box(6, 60, D+4.6, (k*l, 0, (D-4.6)/2)) for k in (-1, 1)], *[tube(16, 8.6, l-3-W/2-.1, n=16).rotate((0, 90*k, 0)).translate((k*(W/2+.1), 0, 32)) for k in (-1, 1)], box(2*l+5, 60, 4.6, (0, 0, -2.6))), 'paint_green'), at=(x, y, z0-.3))
    for k in (-1, 1):
        s.bolted(8, [mat((x+k*(W/2-2.1), y, z0+31.7), (0, -90*k, 0))], L=26); s.put(s.kind('nut_m8', lambda: nut(8), 'zinc_bolt'), at=(x+k*(l+3.1), y, z0+31.7), to=(k, 0, 0))
        for c in (-1, 1):
            X = x+k*(e-1.5); s.bolted(10, [mat((X, y+c*yo, zs-6.5), (180, 0, 0))], L=40); s.put(jaw(tf), at=(X, y+c*yo, zs), rot=(180, 0, 0 if c < 0 else 180)); s.put(s.kind('nut_m10', lambda: nut(10), 'zinc_bolt'), at=(X, y+c*yo, zs+tf+9.8))
def jaw(tf): return s.kind(f'beam_clamp_jaw_{tf}', lambda: cut(union(box(30, 34, 9, (0, -3, -tf-5), .6), box(30, 7, tf+9, (0, 11.4, -(tf+9.6)/2-.3), .6)), cyl(11.4, 90, (0, 0, -80), n=16)), 'galv')
def supports():
    for t in (0, 2):
        for k, y in enumerate(seats(t)):
            c = min(k+1, 14) if k < 7 else min(max(k, 7), 14); a, b = next(((a, b) for q, _, a, b in RUNS if q == t and a < y < b), (0, 0))
            if a < y < b:
                with s.frame(cyl=c): saddle(t, y, 120 if t == 2 else 45, 20 if t == 2 else 10, *(((60,), 1, '_one_sided') if t == 2 and y-a < 160 else ((-60,), -1, '_one_sided_b') if t == 2 and b-y < 160 else ()))
    near = lambda y: min(range(14), key=lambda i: abs(CYL[i]-y))+1
    for y in ARM:
        with s.frame(cyl=near(y)): arm(y)
    for q in HANG:
        with s.frame(cyl=near(q[0])): hanger(*q)
    with s.frame(cyl=near(10620)): hanger_flat(10620)

# ================================================================ exhaust side of the cylinder tops: a box on the scavenge receiver, fed from the tray at (2300, 7120)
s.part('strut_foot_weld', weld([(-20, 0, 0), (20, 0, 0)], 4), 'paint_green')
def exhtop(i):
    X0, Yc, Zc = 1985, 40, 7440
    with s.frame(at=(0, CYL[i], 0), cyl=i+1):
        put_strut((X0-26, Yc-150, 6970.5), (X0-26, Yc+150, 6970.5)); [s.put('strut_foot_weld', at=(X0-26, Yc+q*150.5, 6971)) for q in (-1, 1)]
        for y in (Yc-75, Yc+75): s.put('box_post', at=(X0-26, y, 7012), rot=(0, 0, 90)); held(10, [mat((X0-26, y+b, 7020.1)) for b in (-40, 40)], 30, 17.8, 2)
        jbox(300, 320, 140, 13, exhside(X0, Yc, Zc), no=i, ds=[11]*6+[9, 7]+[7*(i in TCBOX)]*3+[7*any(abs(i-q) == 1 and i == q+1 for q in NOEXH)], ear_=75); g = gx(300, 13); G = [(X0-y, Yc+x) for x, y in g]
        chain('scavenge_fire', 2, i, G[:6], Zc-28, lambda X, y, gx_: [(X, y, 7162), (gx_, y, 7162)], 11)
        # the fire sensor of the scavenge receiver (air: gland at (1912, -130, 7050))
        F_ = PORT.get(('air', 'fire_sensor', i+1)); FIRE = A(*F_['at'])-A(0, CYL[i], 0) if F_ else A(1912, -130, 6996.5); nm = 'cable_fire_sensor_to_receiver_box'+('' if abs(FIRE[1]+130) < 1 else '_h2'); x, y = G[6]
        if nm not in s.P: s.part(nm, rope(lay([(FIRE[0]+30, FIRE[1], FIRE[2]), (FIRE[0]+95, FIRE[1], FIRE[2]), (x, FIRE[1]+60, 7086), (x, y, 7086), (x, y, Zc-12)], 45, 2, 9), 4.5, 7), 'cable_black')
        s.put(nm); s.put(s.kind('cable_entry_ring', lambda: union(cyl(15, 28, c=1), M.extrude(hexagon(20), 10)), 'brass'), at=(FIRE[0]+.3, FIRE[1], FIRE[2]), to=(1, 0, 0))
# ================================================================ local control panel (T p. 9, lower photograph, letter A): a flat cabinet on a frame beside the servo-oil filter and the supply unit, a gauge board next to it. No desk, no levers, no telegraph
def dialface(d):
    r = d/2; return union(cyl(d, 1.2), *[box(r*.16, r*.025+.6, .6, (r*.80, 0, 1.4)).rotate((0, 0, a)) for a in range(-45, 226, 27)], *[box(r*.09, r*.012+.4, .6, (r*.835, 0, 1.4)).rotate((0, 0, a)) for a in np.arange(-31.5, 226, 27)])
for d in (70, 96, 160): s.part(f'panel_dial_{d}', cyl(d*.93, 1.2, (0, 0, 5)), 'dial'); s.part(f'panel_dial_scale_{d}', union(*[box(d*.075, d*.013+.5, .5, (d*.40, 0, 6.5)).rotate((0, 0, a)) for a in range(-45, 226, 27)], *[box(d*.045, d*.007+.4, .5, (d*.415, 0, 6.5)).rotate((0, 0, a)) for a in np.arange(-36, 226, 13.5)], sweep([(d*.44*cos(a), d*.44*sin(a), 6.5) for a in range(-45, 226, 9)], .9, 0, n=6)), 'plastic_black'); s.part(f'panel_bezel_{d}', lathe([(d*.465, 0), (d*.56, 0), (d*.56, 8), (d*.52, 14), (d*.475, 14), (d*.465, 9)], 48), 'plastic_black'); s.part(f'panel_needle_{d}', union(box(d*.46, d*.022, 1.2, (d*.15, 0, 9)), cyl(d*.09, 4, (0, 0, 7))), 'plastic_red' if d > 100 else 'plastic_black'); s.part(f'panel_glass_{d}', cyl(d*.928, 1.6, (0, 0, 11.6)), 'glass')
def dial(T, d, a):
    for q in ('dial', 'dial_scale', 'bezel', 'glass'): s.put(f'panel_{q}_{d}', T=T)
    s.put(f'panel_needle_{d}', T=T@mat(rot=(0, 0, a)))
s.part('lamp_window_frame', cut(box(136, 152, 12, (0, 0, 6), 1.5), [box(56, 40, 20, (-32+64*i, -48+48*j, 8)) for i in range(2) for j in range(3)]), 'plastic_black'); s.part('lamp_window', box(54.4, 38.4, 5, (0, 0, 6.5), .8), 'dial'); s.part('lamp_window_lit', box(54.4, 38.4, 5, (0, 0, 6.5), .8), 'lamp_glow'); s.part('lamp_window_red', box(54.4, 38.4, 5, (0, 0, 6.5), .8), 'plastic_red')
s.part('push_button', union(lathe([(0, 0), (15, 0), (15, 5), (12, 7), (12, 5), (0, 5)], 20), cyl(20, 9, (0, 0, 3), c=1.5)), 'stainless')
for nm, m in (('green', 'paint_green'), ('red', 'plastic_red'), ('white', 'paint_white'), ('yellow', 'paint_yellow')): s.part(f'button_cap_{nm}', cyl(17, 3.4, (0, 0, 12.1), c=1), m)
s.part('selector_switch', union(lathe([(0, 0), (17, 0), (17, 6), (13, 9), (0, 9)], 22), box(34, 9, 15, (0, 0, 15), 2.5)), 'plastic_black'); s.part('key_switch', union(lathe([(0, 0), (16, 0), (16, 6), (12, 9), (0, 9)], 22), box(12, 2, 24, (0, 0, 20)), cyl(20, 2.2, (0, -1.1, 40), 'y')), 'steel')
s.part('emergency_stop_base', union(cyl(92, 12, c=2), cyl(58, 26)), 'paint_yellow'); s.part('emergency_stop_button', lathe([(0, 26.3), (18, 26.3), (18, 38), (31, 40), (34, 46), (31, 54), (18, 59), (0, 60)], 32), 'plastic_red'); s.part('emergency_stop_guard', cut(box(112, 112, 84, (0, 0, 42), 4), [box(104, 104, 84, (0, 0, 37))]), 'glass'); s.part('emergency_guard_hinge', union(cyl(9, 100, (-50, 61, 6), 'x'), box(100, 9, 5, (0, 61, 2.5))), 'steel'); s.part('seal_wire_loop', sweep([(0, -57, 10), (0, -68, 6), (8, -72, 20), (6, -62, 30), (0, -57, 26)], 1.6, 6, n=6), 'copper')
s.part('tag_strip', plate(rrect(80, 16, 2), 1), 'plastic_black'); s.part('display_case', box(190, 130, 22, (0, 0, 11), 4)-box(160, 90, 20, (0, 8, 22)), 'plastic_black'); s.part('display_glass', box(159, 89, 2, (0, 8, 14)), 'glass'); s.part('display_text', union(*[box(w, 5, .5, (x, y, 12.3)) for x, y, w in ((-40, 40, 60), (30, 40, 40), (-30, 24, 80), (40, 24, 30), (-45, 8, 50), (20, 8, 60), (-20, -10, 100))]), 'lamp_glow')
s.part('box_post_cabinet', union(box(120, 100, 8, (0, 0, 4), 1), box(50, 50, 1410, (0, 0, 712), 2), *[yz(poly([(0, 0), (45, 0), (0, 60)]), -3, 3).rotate((0, 0, a)).translate((25*cos(a+90), 25*sin(a+90), 7.5)) for a in (0, 180)]), 'paint_green')
s.part('gauge_board', union(box(376, 3, 260, (0, -23.5, 130), .6), *[box(376, 25, 3, (0, -12.5, z)) for z in (1.5, 258.5)], *[box(3, 25, 260, (q*186.5, -12.5, 130)) for q in (-1, 1)], *[box(40, 3, 32, (q*150, -1.5, z)) for q in (-1, 1) for z in (-13, 273)]), 'plastic_black')
PX, PC, PZ = -1970, 8561, 4240          # face of the posts; middle of the cabinet along the engine; its foot, 400 above the platform. The jacket doors of the cylinder behind begin at Z 5250, above it
def stand():
    xb = PX-41.2
    for y in (8434, 8640): x_, y_, ok = footing(PX+25, y, F1_, [(-46, 0), (46, 0)], (60, 50), 'post of the control panel', 40, True); s.put('box_post_cabinet', at=(x_, y_, F1_+.3)); clampdown(x_, y_, F1_, [(-46, 0), (46, 0)], 8.3)
    for z in (PZ-10, PZ+670, PZ+985): put_strut((PX, 8335, z), (PX, 8765, z), (-1, 0, 0))
    T = fuelside(xb, PC, PZ); jbox(420, 660, 200, 12, T, warnp=False, name=False, ds=[9]*3+[10]*8+[9], strut=.2); P = lambda x, z: T@mat((x, -221.1, z), (90, 0, 0))
    dial(P(-95, 570), 96, 150); s.put('tag_strip', T=P(-95, 502)); s.put('lamp_window_frame', T=P(70, 560))
    for i in range(2):
        for j in range(3): s.put('lamp_window_lit' if (i, j) == (0, 2) else 'lamp_window_red' if (i, j) == (1, 0) else 'lamp_window', T=P(70-32+64*i, 560-48+48*j))
    for q in ('case', 'glass', 'text'): s.put('display_'+q, T=P(-80, 415))
    for k in range(4): s.put('push_button', T=P(50+36*k, 430)); s.put('button_cap_'+('green', 'red', 'green', 'red')[k], T=P(50+36*k, 430))              # start and stop of the two control-oil pumps
    for k in range(5): x = -150+42*k; s.put('push_button', T=P(x, 315)); s.put('button_cap_'+('green', 'white', 'yellow', 'white', 'red')[k], T=P(x, 315))
    for k in range(3): s.put('selector_switch', T=P(50+44*k, 375)@mat(rot=(0, 0, 40-40*k)))
    s.put('key_switch', T=P(138, 315)); dial(P(-80, 160), 160, 60); s.put('tag_strip', T=P(-80, 48)); E = P(100, 200); [s.put('emergency_stop_'+q, T=E) for q in ('base', 'button', 'guard')]; s.put('emergency_guard_hinge', T=E); s.put('seal_wire_loop', T=E); s.label((xb-221.2, PC-90, PZ+80), (-1, 0, 0), 140, 34)
    # the gauge board over it: electric gauges, two rows of four
    B = fuelside(xb, PC, PZ+710); s.put('gauge_board', T=B); held(8, [B@mat((q*150, -3.2, 274), (90, 0, 0)) for q in (-1, 1)], 25, 12.6, 1); s.bolted(8, [B@mat((q*150, -3.2, -8), (90, 0, 0)) for q in (-1, 1)], L=16); [s.put(s.kind('strut_tapped_block_weld', lambda: box(40, 24, 21, (0, 12, 0), .8), 'paint_green'), T=B@mat((q*150, .4, -8.6))) for q in (-1, 1)]
    for r in range(2):
        for k in range(4): dial(B@mat((-132+88*k, -25.2, 196-116*r), (90, 0, 0)), 70, (150, 95, 120, 60, 170, 110, 80, 135)[k+4*r]); s.put('tag_strip', T=B@mat((-132+88*k, -25.2, 143-116*r), (90, 0, 0)))
    # its eight cables to the driving end: up behind the cabinet, over the edge of the block tray and along it, four and four one above the other
    g = [(xb+y, PC-x) for x, y in gx(420, 12)]; x0 = TR[1][0]+43.2; D_ = 10; cs = [(-16.2+10.8*(k % 4), 6.6+10.4*(k//4), D_) for k in range(8)]
    for k in range(8):
        a, b_, _ = cs[k]; x, y = g[(10, 8, 7, 6, 5, 4, 1, 0)[k]]; yr = {5: 8572, 6: 8583, 7: 8594}.get(k, y); h = PZ-78-14*{5: 2, 6: 1}.get(k, 0);         # the last three rise before the main of the filtered servo oil turns out
        cab(f'cable_control_panel_to_driving_end_box_{k+1}', [(x, y, PZ-12), (x, y, h), (PX+92, y, h)]+([(PX+92, yr, h)] if yr != y else [])+[(PX+92, yr, 4850), (x0+a, yr, 4850), (x0+a, yr, floor(1)+b_), (x0+a, ENDS[1][1]-4, floor(1)+b_)], D_, 'cable_black' if k % 3 else 'cable_grey', 34, 0); CARGO.setdefault((1, 0), ([], []))[1].append((x0+a-TR[1][0], b_, D_))
    for y in np.arange(9300, 23500, 620): s.put(s.kind('cable_tie_control_panel', lambda: strap(cs, 0), 'plastic_black'), at=(x0, y, floor(1)))
    # the four actuators that set the racks of the fuel pumps, two pumps each (alarm list XS5046A to 49A): round the end of the supply unit to the cabinet
    A4 = sorted(P2('fuel', 'fuel_quantity_actuator', [(x, y, z) for x, z in ((-3095, 4731), (-1961, 4864)) for y in (9452, 10252)]), key=lambda q: (q[0] < -2500, q[1]*(1 if q[0] < -2500 else -1))); zl = PZ-90; yv = 9190
    for k, q in enumerate(A4):
        gl = g[(2, 3, 11, 9)[k]]; xl = -2110-12*k; zz = (4905, 4925, 4825, 4796)[k]; xs = (-1712, q[0], q[0], -3190)[k]; q = q-A(7 if k > 1 else 0, 0, 0)
        s.put('cable_plug_slim', at=q+A(0, 0, .3)); cab(f'cable_fuel_quantity_actuator_{k+1}_to_control_panel', [tuple(q+A(0, 0, 28.7)), (q[0], q[1], zz)]+([(xs, q[1], zz)] if k in (0, 3) else [])+[(xs, yv, zz), (xl, yv, zz), (xl, yv, zl), (xl, gl[1], zl), (gl[0], gl[1], zl), (gl[0], gl[1], PZ-12)], 9, 'cable_grey' if k % 2 else 'cable_black', 26, 0)
def motors():
    """motor of the servo-oil filter and the two motors of the control-oil pumps: each cable up to the block tray and home to the free end"""
    for nm, q, dx, b in [('servo_oil_filter_motor', P2('fuel', 'filter_motor', [(-2090, 8000, 4960)])[0], 29, 8.6)]+[(f'control_oil_pump_motor_{k+1}', q, (43.5, 36.2)[k], (8.6, 21.4)[k]) for k, q in enumerate(sorted(P2('fuel', 'control_oil_pump_motor', [(-2149, 6850, 4540), (-2149, 6300, 4540)]), key=lambda q: -q[1]))]:
        s.put('cable_plug', at=q+A(.3, 0, 0), to=(1, 0, 0)); x, zf = TR[1][0]+dx, floor(1)+b; zt = max(q[2], 4850)
        cab(f'cable_{nm}_to_free_end_box', [tuple(q+A(52.6, 0, 0))]+([(-1880, q[1], q[2]), (-1880, q[1], zt)] if zt > q[2]+40 else [])+[(x, q[1], zt), (x, q[1], zf), (x, ENDS[1][0]+4, zf)], 14, 'cable_black', 60, 0); CARGO.setdefault((1, 0), ([], []))[0].append((dx, b, 14))

# ================================================================ what waits at the free end: the duct of the cover sensors, the conduit of the exhaust thermocouples, the oil-mist tubes
def rigid(key, pts, d, r=None): s.put(s.part(key, sweep(pts, d, r or 3.2*d, d-3.2, n=16), 'galv'))
def coupling(at, to, d=34): s.put(s.kind(f'conduit_coupling_{d}', lambda: cut(union(cyl(d+9, 46, (0, 0, -23), c=1.5), M.extrude(hexagon(d+12), 14).translate((0, 0, -7))), [cyl(d+.7, 60, (0, 0, -30))]), 'zinc_bolt'), at=at, to=to)
s.part('conduit_fitting_34', union(M.extrude(hexagon(50), 10), cyl(42, 30, c=1))-cyl(34.7, 40, (0, 0, 4))-cyl(28, 60, (0, 0, -9)), 'zinc_bolt')
s.part('mist_post', union(box(120, 100, 8, (0, 0, 4), 1), box(50, 50, 1690, (0, 0, 852), 2), *[yz(poly([(0, 0), (45, 0), (0, 60)]), -3, 3).rotate((0, 0, a)).translate((25*cos(a+90), 25*sin(a+90), 7.5)) for a in (0, 180)]), 'paint_green')
s.part('mist_measuring_head', cut(union(box(180, 60, 150, (0, -30, 0), 6), cyl(90, 19, (0, -59, 20), (0, -1, 0)), box(150, 6, 30, (0, -62, -50), 1)), [cyl(76, 9, (0, -72, 20), (0, -1, 0))]), 'paint_grey'); s.part('mist_measuring_window', cyl(75, 3), 'glass'); s.part('mist_measuring_display', union(*[box(5, 34, .8, (-26+13*k, 0, 0)) for k in range(5)], box(66, 3, .8, (0, -18, 0))), 'lamp_glow')
def freeend():
    with s.frame(cyl=1):
        w = PORT.get(('cover', 'sensor_duct', 0)) or PORT.get(('cover', 'sensor_duct', 1)); x, y, z = w['at'] if w else (-1146, -557.5, 7494); coupling((x, y, z), (0, -1, 0))
        rigid('cover_sensor_conduit', [(x, y-.4, z), (x, -600, z), (-1300, -600, z-30), (-1330, -686, z-190), (-1330, -686, 6060), (-1354, -686, 5960), (-1354, -690, 5740), (-1330, -862, 5580), (-1290, -862, 5470), (-1290, -862, 5370), (-1290, -822, 5370)], 34, 70); s.put('conduit_fitting_34', at=(-1290, -790.4, 5370), to=(0, -1, 0))
        w = PORT.get(('exhaust', 'thermocouple_conduit_end', 1)) or PORT.get(('exhaust', 'thermocouple_conduit_end', 0)); x, y, z = w['at'] if w else (REC_X-625, -560, REC_Z+926); coupling((x, y-14, z), (0, -1, 0)); Rk = math.hypot(x-REC_X, z-REC_Z)-2.5; a0 = math.degrees(math.atan2(z-REC_Z, x-REC_X)); Yk = -777; on_ = lambda a: (REC_X+Rk*cos(a), Yk, REC_Z+Rk*sin(a))
        rigid('exhaust_thermocouple_conduit', [(x, y-.4, z), (x, y-110, z)]+[on_(a) for a in np.arange(a0+4, 180, 5)]+[(1252, Yk, 9850), (1252, -892, 9700), (1252, -892, 7990), (1252, -480, 7990), (2055, -480, 7990), (2055, -480, 7600), (2055, -141, 7600)], 34, 100); s.put('conduit_fitting_34', at=(2055, -110.4, 7600), to=(0, -1, 0))
        for a in [min(np.arange(a0+4, 180, 5), key=lambda q: abs(q-w)) for w in (142, 160, 175)]: p_ = A(*on_(a)); s.clamp(tuple(p_), (-sin(a), 0, cos(a)), 34, tuple(-A(cos(a), 0, sin(a))*(Rk-REC_CLAD-8)))
        # oil-mist detector on the lower platform at the free end, its back to the end wall: the seven sampling tubes of the rank come over it and down into its top
        xc, back, zb = -347, -1311, 4540; jbox(320, 640, 200, 3, mat((xc, back, zb)), ds=[9], top=[(-58.5+19.5*k, -52-18*(k % 2)) for k in range(7)], ear_=105)
        for x in (xc-105, xc+105): x_, y_, _ = footing(x, back+25.7, F1_, [(-46, 0), (46, 0)], (60, 50), 'post of the oil-mist detector', 40); s.put('mist_post', at=(x_, back+25.7, F1_+.3)); clampdown(x_, back+25.7, F1_, [(-46, 0), (46, 0)], 8.3)
        for k in range(7):
            zk = 4480+24*k; yk = -1200-13*((6-k)//2); up = 14.5*(k % 2); xk = xc-58.5+19.5*k; yg = back-52-18*(k % 2); s.put(s.kind('mist_union', lambda: union(M.extrude(hexagon(19), 14), cyl(16, 22, n=14), M.extrude(hexagon(17), 8).translate((0, 0, 20)))-cyl(12.4, 40, (0, 0, 8))-cyl(10, 20, (0, 0, -5)), 'brass'), at=(xk, yg, zb+640.3)); s.put(s.kind('tube_sleeve_12', lambda: tube(17, 12.3, 30, (0, 0, -15)), 'brass'), at=(-1289.9, -1180.5, zk), to=(0, 1, 0))
            cab(f'mist_tube_{k+1}', [(-1289.9, -1181, zk), (-1289.9, yk, zk)]+([(-1304.4, yk, zk+20)] if up else [])+[(-1289.9-up, yk, 5290+up), (xk, yk, 5290+up), (xk, yg, 5290+up), (xk, yg, zb+640+14)], 12, 'copper', 24, 0, bore=10)
        T = mat((xc-20, back-200-21.4, zb+442)); s.put('mist_measuring_head', T=T); s.put('mist_measuring_window', T=T@mat((0, -73, 20), (90, 0, 0))); s.put('mist_measuring_display', T=T@mat((0, -72.5, 20), (90, 0, 0)))
        g = gx(320, 3); x0, y0 = xc+g[0][0], back+g[0][1]; xe = TR[1][0]+100.2
        cab('cable_oil_mist_detector_to_block_tray', [(x0, y0, zb-12), (x0, y0, 4400), (x0, -1122, 4400), (-1515, -1122, 4400), (-1515, -1122, 4811), (-1515, -936, 4817), (xe+12.8, -936, 4817)], 9, 'cable_black', 45, 1, 81); s.put(gland(9), at=(xe, -936, 4817), to=(1, 0, 0))

# ================================================================ turbochargers: speed, vibration and bearing temperature (turbo declares the glands)
def turbos():
    for k, y0 in enumerate(TC_Y):
        with s.frame(at=(0, y0, 0)):
            G = []; down = False                             # down: the junction box of the turbocharger has its glands underneath, side by side along the shaft
            for j, nm in enumerate(('speed_cable', 'vibration_cable', 'bearing_temperature_cable')):
                m = [q for (sb, n, c), q in PORTL if sb == 'turbo' and n == nm and abs(q['at'][1]-y0) < 1500]; G.append(A(*m[0]['at'])-A(0, y0, 0) if m else A(4346+34*j, 279.2, 8774)); down |= bool(m) and m[0]['to'][2] < -.9
            xw, yb_, zb_ = 4525.6, -170, 6953; T = exhside(xw, yb_, zb_); jbox(240, 110, 110, 0, T, warnp=False, name=False, bolts=False); [s.put(s.kind('turbo_box_weld', lambda: weld([(0, -14, 0), (0, 14, 0)], 4), 'paint_green'), at=(xw+1, yb_+q*85, zb_+c)) for q in (-1, 1) for c in (-12.5, 122.5)]; s.label((xw+110+21.2, yb_-30, zb_+52), (1, 0, 0), 100, 40); xg = xw+55.4; ztb = zb_+110
            for j, g in enumerate(G):
                s.put('cable_plug_slim', at=g-A(0, 0, .3), to=(0, 0, -1)); yj = -617+12*(j-1); ye = yb_-30+30*j; zj = g[2]-90-14*j; gx_ = g[0]; xj = 4744-12*(2-j)
                cab(f'cable_turbocharger_{("speed", "vibration", "bearing_temperature")[j]}_to_turbo_box', [tuple(g-A(0, 0, 28.7)), (gx_, g[1], g[2]-40), (gx_-(7 if j == 0 else 0), g[1], g[2]-52), (gx_-(7 if j == 0 else 0), g[1], zj), (4744, g[1], zj), (4744, yj, zj-90), (4744, yj, 7330), (xj, yj+40, 7250), (xj, ye, 7190), (xg, ye, 7190), (xg, ye, ztb+12.8)], 8, ('cable_black', 'cable_grey', 'cable_black')[j], 34, 2, 40+j); s.put(gland(8), at=(xg, ye, ztb+.2))
            for z in (8330, 7950, 7550): s.put(s.kind('cable_strap_three', lambda: strap([(0, -12, 8), (0, 0, 8), (0, 12, 8)], 0).rotate((90, 0, 0)), 'plastic_black'), at=(4744, -617, z))
            put_strut((4751, -617, 6970.2), (4751, -617, 8420.2), (1, 0, 0)); [s.put('strut_foot_weld', at=(4771.5, -617+q*21, 6970.7)) for q in (-1, 1)]        # upright on the cooler's roof that the three cables are tied to
            # one cable home in a flexible conduit, over the cooler roof to the box on the scavenge receiver
            i = next(q for q in range(14) if CYL[q]-60 > y0+960); yb = CYL[i]-110-y0; c = CROSS[k]-y0; yh = yb_+82; s.put('conduit_fitting', at=(xg, yh, ztb+.3))
            nm = f'conduit_turbocharger_{k+1}_to_receiver_box'; s.part(nm, corr([(xg, yh, ztb+30.6), (xg, yh, 7135), (4690, yh+40, 7135), (4730, yh+110, 6984), (4730, c, 6984), (2790, c, 6984), (2700, c, 6990), (2530, c, 7060), (2500, c, 7175), (2093, c, 7175)]+([(2093, yb-330, 7175)] if yb-330 > c+60 else [])+[(2055, yb-120, 7560), (2055, yb-110, 7600), (2055, yb-30.7, 7600)], 20, 70, 20, 0, 90+k, 8), 'hose'); s.put(nm); s.put('conduit_fitting', at=(2055, yb-.4, 7600), to=(0, -1, 0))
            for x in (4300, 3700, 3300): s.put(s.kind('roof_saddle_20', lambda: union(tube(26, 20.8, 14, (0, 0, -7), n=16) ^ box(99, 99, 99, (0, 49.5-9, 0)), *[box(5.5, 4, 14, (k*10.25, -10.1, 0)) for k in (-1, 1)], box(64, 2.5, 14, (0, -13, 0))-box(20, 9, 20)), 'galv'), T=frm((x, c, 6984), (0, 1, 0), (1, 0, 0)))
PORTL = list(PORT.items())+[((q['sub'], q['name'], 0), q) for q in ports(with_='wiring') if q['sub'] == 'turbo']

# ================================================================ main-bearing thermometers along the bedplate, and the turning gear
def bedheads():
    H = [A(*q['at']) for q in ports('bedplate', 'wiring') if q['name'] == 'bearing_temp_head'] or [A(-2253, y+240, -1215) for y in PLANES]; xt, zt = -2272.3, -1315; yl = lambda h: min(h[1]+74, 24304)       # the trunking ends before the bracket of the turning gear; bearing 1 comes back to it
    y0, y1 = -1043.5, 24330; yg, yi = 24262, 24212; J = [y0]+PLANES[1:]+[y1]                      # on to main bearing 1 behind the thrust block
    for k, (a, b) in enumerate(zip(J, J[1:])):
        L = round(b-a-3); hs = [q-(a+b)/2 for q in (yl(h) for h in H) if a < q < b]; nm = f'bedplate_trunking_{k+1}'
        if nm not in s.P: s.part(nm, cut(box(L, 60, 60, c=.8), [box(L+9, 56, 56)]+[cyl(13.2, 9, (q, 0, 26), n=16) for q in hs]+[cyl(20, 9, (q-(a+b)/2, 0, 26), n=16) for q in (yg, yi) if a < q < b]), 'galv')
        s.put(nm, at=(xt, (a+b)/2, zt), rot=(0, 0, 90))
        if k: s.put('trunking_lid_joint', at=(xt, a, zt), rot=(0, 0, 90))
        for q in (.3, .7): s.put(s.kind('trunking_packing_weld', lambda: box(3.8, 60, 26), 'galv'), at=(-2238.1, a+(b-a)*q, zt))             # packing strip between the foot shelf and the trunking, welded to both
    # bearing 1 is the one at the driving end. Every cable runs in the trunking to the terminal box; those that come from farther lie lower, so none crosses another
    yz_ = y0-14
    for k, h in enumerate(sorted(H, key=lambda q: -q[1])):
        s.put('cable_plug_slim', at=h-A(.3, 0, 0), to=(-1, 0, 0)); yk = yl(h); cx, cz = -24.6+4.4*(k % 6), -25.8+4.4*(k//6)
        s.put(s.part(f'cable_main_bearing_{k+1}_temperature_to_terminal_box', rope(lay([tuple(h-A(28.7, 0, 0)), tuple(h-A(52, 0, 0))]+([tuple(h+A(-46, 55, -30)), (xt, yk, h[2]-55)] if yk > h[1] else [tuple(h+A(-50, -50, 8)), (-2259, h[1]-95, h[2]+8), (-2259, yk+8, h[2]+4), (xt, yk, h[2]-20)])+[(xt, yk, zt+12), (xt+cx, yk-60, zt+cz), (xt+cx, yz_, zt+cz)], 24, 0), 1.8, 7), 'cable_black')); s.put('grommet', at=(xt, yk, zt+30.2))
    # terminal box on the end plate of the bedplate; the trunking opens into its side. What goes on from it to the ship is not drawn: its glands are closed
    yc = y0-151.5; jbox(300, 320, 140, 4, fuelside(-2240.4, yc, -1410), bolts=False); s.put(s.kind('box_packing_weld', lambda: box(2.2, 20, 240), 'paint_green'), at=(-2239.2, -1237, -1250))
    g14 = s.kind('grommet_14', lambda: union(tube(24, 14.8, 2.6, n=16), tube(19.4, 14.8, 4, (0, 0, -3.4), n=16)), 'rubber')
    for nm, y, xr, d, dz, df in (('turning_gear_supply', yg, -2866, 14, -28+7.3, (-2866, 24760, 175)), ('turning_gear_interlock', yi, -2900, 9, -28+14.6+4.9, (-2737, 25420, 295))):       # over the motor's outer side, down in front of its bracket and in the trunking to the terminal box
        q = P2('bedplate', nm, [df])[0]; pl, l = ('cable_plug', 52.7) if d == 14 else ('cable_plug_slim', 28.7); s.put(pl, at=q-A(0, 0, .3), to=(0, 0, -1)); s.put(g14, at=(xt, y, zt+30.2))
        cab(f'cable_{nm}_to_terminal_box', [tuple(q-A(0, 0, l)), (q[0], q[1], q[2]-120), (xr, q[1]-30, q[2]-160), (xr, y, -300 if d == 14 else -240), (xr, y, -1180), (xt, y, -1180), (xt, y, zt+dz), (xt+19, y-90, zt+dz), (xt+19, yz_, zt+dz)], d, 'cable_black', 30, 0, 7)

# ================================================================ round the auxiliary blowers; what the coolers, the by-pass valve and the shaft line send
def P2(sb, nm, d): return [A(*q['at']) for q in ports(sb, 'wiring') if q['name'] == nm] or [A(*q) for q in d]
def blowers():
    x = TR[2][0]; M_ = sorted(P2('air', 'blower_motor_cable', [(2570, 5308, 7562), (2570, 17522, 7562)]), key=lambda q: q[1])
    for k, (a, b) in enumerate(BLOW):
        ya, yb, yc = a+85+38*(k == 1), b-85, [y for y in PLANES if a < y < b][0]; m = min(M_, key=lambda q: abs(q[1]-BLOWER['y'][k]-40)); m = m if abs(m[1]-BLOWER['y'][k]) < 600 else A(2570, BLOWER['y'][k]+40, 7562); bx = min((ya, yb), key=lambda y: abs(y-m[1]))
        with s.frame(cyl=min(range(14), key=lambda i: abs(CYL[i]-BLOWER['y'][k]))+1):
            for j, z in enumerate((7200, 7262, 7324) if k == 1 else (7158, 7220, 7282)):
                zl = 7075; xj = 2773+36*j if k == 1 else 2800; yj = yb+35*(k == 1); zu = 68*(k == 1); rigid(f'conduit_past_blower_{k+1}{"abc"[j]}', [(x+155.7, ya, z), (xj, ya, z)]+([(xj, 11680, z), (xj, 11780, zl)]+[(xj, yj, zl), (xj, yj, z+zu), (x+155.7, yj, z+zu)] if k == 1 else [(xj, yb, z), (x+155.7, yb, z)]), 34, 100); [s.put('conduit_fitting_34', at=(x+150.3, y, h), to=(1, 0, 0)) for y, h in ((ya, z), (yj, z+zu))]
            s.put('cable_plug', at=m-A(0, 0, .3), to=(0, 0, -1)); cab(f'cable_blower_motor_{k+1}_to_end_box', [tuple(m-A(0, 0, 52.7)), (m[0], m[1], 7400), (m[0], bx, 7400), (x+162, bx, 7400)], 14, 'cable_black', 60, 0, 71+k); s.put(gland(14), at=(x+150.2, bx, 7400), to=(1, 0, 0))
            if k == 1: continue
            F_ = PORT.get(('air', 'fire_sensor', NOEXH[k//2]+1)); F = A(*F_['at']) if F_ else A(1912, CYL[NOEXH[k//2]]-130, 6996.5); s.put('cable_entry_ring', at=(F[0]+.3, F[1], F[2]), to=(1, 0, 0)); s.put(gland(7), at=(x-150.2, bx, 7200), to=(-1, 0, 0))
            cab(f'cable_fire_sensor_{k//2+1}_to_end_box', ([(F[0]+28.8, F[1], F[2]), (1958, F[1], F[2]), (2006, F[1]-30, F[2]), (2006, 17975, F[2])] if k else [(F[0]+30, F[1], F[2]), (2000, F[1], F[2]), (2010, 4830, F[2]+70)])+[(2060, bx, 7200), (x-162, bx, 7200)], 7, 'cable_black', 36, 0, 75+k)
    # actuator of the by-pass valve on the receiver: a short cable to a conduit that lies on the lagging, goes along the receiver and down beside it into the end box behind the last blower
    q_ = [q for q in ports('exhaust', 'wiring') if q['name'] == 'bypass_actuator_signal']; b, n = (A(*q_[0]['at']), A(*q_[0]['to'])) if q_ else (A(3130.7, 18722, 11417.2), A(-.574, 0, -.819)); R = REC_CLAD+60; y1, y2 = b[1], BLOW[-1][1]-85; on = lambda a, y, r=R: (REC_X+r*cos(a), y, REC_Z+r*sin(a))
    s.put('cable_plug_slim', at=b+.3*n, to=tuple(n)); cab('cable_bypass_actuator_to_conduit', [tuple(b+28.7*n), tuple(b+75*n), on(47, y1, R+20), on(43, y1), on(39, y1)], 9, 'cable_black', 40, 0, 77); s.put('conduit_bush_34', at=on(40, y1), to=(-sin(40), 0, cos(40)))
    rigid('bypass_actuator_conduit', [on(a, y1) for a in (39.98, 36, 33, 30)]+[on(30, y2)]+[on(a, y2) for a in range(26, -57, -4)]+[(REC_X+.545*R, y2, REC_Z-R), (REC_X+.545*R, y2, 7750), (x, y2, 7750), (x, y2, 7447)], 34, 100); s.put('conduit_fitting_34', at=(x, y2, 7442.3))
    for y in (18480, 18180): s.clamp(on(30, y), (0, 1, 0), 34, tuple(-A(cos(30), 0, sin(30))*(R-REC_CLAD-8)))
s.part('conduit_bush_34', cut(union(cyl(42, 22, (0, 0, -12), c=1.5), cyl(38, 12, (0, 0, 10), c=2)), [cyl(34.7, 12, (0, 0, -12.2)), cyl(24, 60, (0, 0, -20))]), 'zinc_bolt')
def servopumps():
    """the actuators of the six servo-oil pumps on the supply unit (alarm list FS2061A to 66A): each cable to a box on two posts beside the unit, and one from there to the block tray and home to the free end"""
    G = [q for q in ports('fuel', 'wiring') if q['name'] == 'servo_pump_box']
    if len(G) != 6: print('servo pump boxes not found'); return
    xb, yc, zb = -1970.7, 13405, 4360; jbox(240, 150, 110, 7, fuelside(xb, yc, zb), warnp=False, name=False, ds=[9]*7); g = [(xb+y, yc-x) for x, y in gx(240, 7)]; L_ = sorted(g[:6], key=lambda q: q[1])
    for y in (yc-75, yc+75): x_, y_, ok = footing(xb+25.7, y, F1_, [(-40, 0), (40, 0)], (60, 50), 'post of the supply unit box', 24, True); s.put('box_post', at=(x_, y_, F1_+.3)); clampdown(x_, y_, F1_, [(-40, 0), (40, 0)], 8.3)
    o = [2, 1, 3, 0, 4, 5]                                # the highest first: it lies on top and nearest to the unit, so that no cable crosses another
    for j, i in enumerate(o):
        q, n = A(*G[i]['at']), A(*G[i]['to']); gl = L_[j]; yp = 12884+10*j; xl = -2150; h = zb-70-13*j; e = q+n*75
        s.put('cable_plug_slim', at=q+8*n, to=tuple(n)); cab(f'cable_servo_oil_pump_{i+1}_to_supply_box', [tuple(q+36.4*n), tuple(e), (e[0], yp, e[2]), (xl, yp, e[2]), (xl, yp, h), (xl, gl[1], h), (gl[0], gl[1], h), (gl[0], gl[1], zb-12)], 9, 'cable_grey' if j % 2 else 'cable_black', 24, 0)
    x, y = g[6]; T1 = TR[1][0]+16; zl = floor(1)+6.1
    cab('cable_supply_box_to_free_end_box', [(x, y, zb-12), (x, y, zb-155), (-1880, y, zb-155), (-1880, y, 4850), (T1, y, 4850), (T1, y-60, zl), (T1, ENDS[1][0]+4, zl)], 9, 'cable_black', 30, 0); CARGO.setdefault((1, 0), ([], []))[0].append((16, 6.1, 9))
def coolers():
    """level alarm under each cooler and the box of its alarms on the outer wall: two cables, clipped to the cooler's own ribs and walls, into the tray that hangs outside it"""
    La = sorted(P2('air', 'cooler_alarm_box', [(5385, y+765, 4866) for y in TC_Y]), key=lambda q: q[1]); Lb = sorted(P2('air', 'condensate_level_alarm', [(3360, y-198, 2220) for y in TC_Y]), key=lambda q: q[1]); x0, z0 = TR[3][0], floor(3)
    Q = [(4479.1, 2420), (4899.4, 2800), (5009.9, 2900), (5068.6, 3000), (5303.1, 3400), (5344, 3470)]                    # points of the sloping floor from outside, Y at the middle
    for k, (a, b) in enumerate(zip(La, Lb)):
        c = TC_Y[k]; xm = x0-68.2+14.4*k; ya = c+705; yb = c-60; zr = 3950
        with s.frame(cyl=min(range(14), key=lambda i: abs(CYL[i]-c))+1):
            s.put('cable_plug_slim', at=a-A(0, 0, .3), to=(0, 0, -1)); s.put('cable_plug_slim', at=b+A(.3, 0, 0), to=(1, 0, 0)); n = lambda i: (lambda d: A(d[1], -d[0])/math.hypot(*d))(A(*Q[i+1])-A(*Q[i])); O = [A(*Q[i])+4.8*n(min(i, 4)) for i in range(6)]
            cab(f'cable_cooler_{k+1}_alarm_to_free_end_box', [tuple(a-A(0, 0, 28.7)), (a[0], a[1], a[2]-70), (5412.8, ya, a[2]-140), (5412.8, ya, zr), (xm-4, ya, zr), (xm-4, ya, z0+3.7), (xm-4, ENDS[3][0]+4, z0+3.7)], 7, 'cable_black', 40, 0, 82)
            cab(f'cable_cooler_{k+1}_condensate_alarm_to_free_end_box', [tuple(b+A(28.7, 0, 0)), (3450, b[1], b[2]), (3560, yb, 2343.4), (4400, yb, 2343.4)]+[(p[0], yb, p[1]) for p in O]+[(5354.9, yb, 3480), (5354.9, yb, 3800), (5413.2, yb, 3860), (5413.2, yb, zr), (xm+4, yb, zr), (xm+4, yb, z0+3.7), (xm+4, ENDS[3][0]+4, z0+3.7)], 7, 'cable_grey', 40, 0, 83)
            for x in (3700, 4300): s.put('cable_saddle_9', T=frm((x, yb, 2343.4), (0, 1, 0), (1, 0, 0)))
            for i in (0,): p = (O[i]+O[i+1])/2; d = A(*Q[i+1])-A(*Q[i]); s.put('cable_saddle_9', T=frm((p[0], yb, p[1]), (0, 1, 0), (d[0], 0, d[1])))
            s.put('cable_saddle_9', T=frm((5354.9, yb, 3700), (0, 1, 0), (0, 0, 1))); [s.put('cable_saddle_9', T=frm((5412.8, ya, z), (0, 1, 0), (0, 0, 1))) for z in (4700, 3900)]
            CARGO.setdefault((3, 0), ([], []))[0].extend([(xm-4+8*j-x0, 3.7, 7) for j in (0, 1)]); DROPS[3].extend([ya, yb])
def shutdown():
    """the solenoid of the emergency stop on the fuel rail (fuel declares its gland): down inside the rail box, under the platform like the cables of the control boxes, and in the rail tray to the free-end box"""
    q = P2('fuel', 'fuel_shutdown_valve', [(-2172, 11094, 8096)])[0]; x0 = TR[0][0]+122; zl = floor(0)+6.1; y = q[1]-22; xv = q[0]+60
    cab('cable_fuel_shutdown_valve_to_free_end_box', [(q[0]+.3, q[1], q[2]), (xv, q[1], q[2]), (xv, y, q[2]-100), (xv, y, 7380), (-2560, y, 7380), (-2560, y, 6826), (TR[0][0]+182, y, 6826), (TR[0][0]+182, y, 6946), (x0, y, 6946), (x0, y-150, zl), (x0, ENDS[0][0]+4, zl)], 9, 'cable_black', 36, 0); CARGO.setdefault((0, 0), ([], []))[0].append((122, 6.1, 9))
    for k in range(1, 14): s.put(s.kind('cable_tie_shutdown_valve', lambda: strap([(0, 6.1, 9)], 0), 'plastic_black'), at=(x0, y-200-840*k, floor(0)))
def shaftends():
    """crank-angle boxes at the free end and speed pick-ups at the flywheel: from the gland into a conduit that comes up from the tank top"""
    foot = s.part('floor_conduit_foot', plate(rrect(102, 102, 10)-circ(0, 0, 35)-CS.batch_boolean([circ(x, y, 11, 12) for x in (-40, 40) for y in (-40, 40)], m3.OpType.Add), 6), 'galv')
    for nm, who in (('crank_angle_box_fuel', 'crank_angle_fuel_side'), ('crank_angle_box_exhaust', 'crank_angle_exhaust_side'), ('speed_pickup_box', 'speed_pickup')):
        for w in [q for q in ports('shaft', 'wiring') if q['name'] == nm]:
            q, n = A(*w['at']), A(*w['to']); zf = -1840 if q[0] > 1860 else Z_FLOOR; dn = n[2] < -.9; x, y = (q[0], q[1]) if dn else (q[0], q[1]-85); up = dn and q[0] > 1860; zt = 6 if up else round(q[2]-(110 if dn else 150)); L = round(zt-zf-.4)
            s.put('cable_plug_slim', at=q+.3*n, to=tuple(n)); s.put(foot, at=(x, y, zf+.4)); s.put(s.kind(f'floor_conduit_{L}', lambda: tube(34, 30, L-1), 'galv'), at=(x, y, zf+1.4)); [s.put(s.kind('floor_conduit_weld', lambda: weld([(-50, 0, 0), (50, 0, 0)], 5), 'galv'), at=(x, y+b, zf+1)) for b in (-51.5, 51.5)]; s.put('conduit_bush_34', at=(x, y, zf+L+.8))
            if up: s.put(s.kind('floor_conduit_collar', lambda: plate((rrect(110, 110, 10) ^ CS.square((87, 110)).translate((-27, -55)))-circ(0, 0, 42.6), 5), 'galv'), at=(x, y, .3))      # it comes up through the floor plate beside the flywheel's guard: a collar closes the hole and holds its upper end
            cab(f'cable_{who}_to_floor_conduit', [tuple(q+28.7*n)]+([] if dn else [(q[0], y, q[2])])+[(x, y, zt-8)], 9, 'cable_black', 40, 0)
for i in range(14): tops(i); blockside(i); railside(i)
for i in range(14):
    if i not in NOEXH: exhtop(i)
# ================================================================ sensors of the maker's alarm list, our own shapes: each stands on the hole its neighbour drilled (his port with the tag of the signal) and ends in a plug or a gland
def seam(r, sink): return cut(lathe([(r-3, -sink), (r+3, -sink), (r+5, -sink+2), (r+.6, 5), (r-3, 5)], 24), [cyl(2*r-5.8, 60, (0, 0, -30), n=24)])      # weld round a boss; `sink`: how far it reaches down the round of the pipe
for q_, r_, k_ in (('large', 13, 1.5), ('middle', 13, 4), ('small', 10, 6)): s.part(f'alarm_boss_weld_{q_}', seam(r_, k_), 'steel')
for q_, r_, d_ in (('pressure', 13, 8), ('pressure_small', 10, 8), ('temperature', 13, 14.6)): s.part(f'alarm_boss_{q_}', cut(lathe([(d_/2, .3), (r_, .3), (r_, 24), (r_-2, 26), (d_/2, 26)], 24)), 'steel')
s.part('alarm_pressure_transmitter', union(M.extrude(hexagon(24), 13).translate((0, 0, 26.2)), lathe([(0, 26.2), (4, 18), (4, 26.2), (9, 39), (9, 48), (17, 52), (17, 106), (15, 109), (11, 109), (11, 117), (0, 117)], 28)), 'stainless')
s.part('alarm_difference_switch', union(M.extrude(hexagon(24), 13).translate((0, 0, 26.2)), lathe([(0, 26.2), (4, 18), (4, 26.2), (9, 39), (9, 48), (17, 52), (17, 106), (15, 109), (11, 109), (11, 117), (0, 117)], 28), box(30, 30, 40, (0, 0, 78), 2)), 'stainless')
s.part('alarm_resistance_thermometer', union(cyl(13, 4, (0, 0, 24)), cyl(14, 76, (0, 0, -50), c=2), M.extrude(hexagon(24), 12).translate((0, 0, 26.2)), lathe([(0, 26.2), (7, 36), (7, 62), (22, 66), (24, 70), (24, 98), (21, 102), (11, 102), (11, 110), (0, 110)], 28)), 'stainless')
s.part('alarm_level_boss', cut(lathe([(10.1, .3), (17, .3), (17, 20), (15, 22), (10.1, 22)], 24)), 'steel'); s.part('alarm_level_boss_weld', seam(17, 6), 'steel')
s.part('alarm_level_switch', union(cyl(18, 4, (0, 0, 20)), cyl(19.4, 42, (0, 0, -20)), *[box(6, 4, 14, (0, q*5, -26), 1) for q in (-1, 1)], M.extrude(hexagon(32), 12).translate((0, 0, 22.2)), lathe([(0, 22.2), (12, 34), (17, 38), (17, 100), (15, 103), (11, 103), (11, 111), (0, 111)], 28)), 'stainless')
s.part('alarm_level_boss_wall', cut(lathe([(13.8, .3), (22, .3), (22, 22), (20, 24), (13.8, 24)], 24)), 'steel'); s.part('alarm_level_boss_wall_weld', seam(22, 1.5), 'steel')
s.part('alarm_level_switch_wall', union(cyl(26.4, 80, (0, 0, -54)), *[box(8, 5, 40, (0, q*7, -72), 1) for q in (-1, 1)], M.extrude(hexagon(38), 12).translate((0, 0, 24.2)), lathe([(0, 24.2), (14, 36), (19, 40), (19, 102), (17, 105), (11, 105), (11, 113), (0, 113)], 28)), 'stainless')
s.part('alarm_gas_thermocouple', union(cyl(21, 350, (0, 0, -320), c=4), lathe([(0, 29), (10, 29), (10, 60), (23, 64), (25, 68), (25, 104), (22, 108), (11, 108), (11, 116), (0, 116)], 28), M.extrude(hexagon(30), 14).translate((0, 0, 26.2))), 'stainless'); s.part('alarm_boss_gas', cut(lathe([(10.8, .3), (20, .3), (20, 24), (18, 26), (10.8, 26)], 24)), 'steel'); s.part('alarm_boss_gas_weld', seam(20, 2), 'steel')
s.part('alarm_gas_cover_plate', plate(circ(0, 0, 74)-circ(0, 0, 21.6)-CS.batch_boolean([circ(29*cos(a), 29*sin(a), 5, 8) for a in (45, 135, 225, 315)], m3.OpType.Add), 2).translate((0, 0, .4)), 'stainless')
s.part('crank_oil_temperature_gland', union(cyl(19.4, 48, (0, 0, -47), n=24), M.extrude(hexagon(30), 9).translate((0, 0, .3)), lathe([(0, 9), (12, 9), (12, 30), (11, 32), (0, 32)], 24)), 'brass', 'M20 through both plates of the crankcase wall'); s.part('crank_oil_temperature_nut', M.extrude(hexagon(30), 7)-cyl(19.8, 20, (0, 0, -5), n=24), 'brass')
s.part('crank_oil_temperature_stem', cyl(10, 68, (0, 0, -115), n=16), 'stainless'); s.part('crank_oil_catching_cup', cut(box(62, 44, 60, (0, 0, -82), 2), [box(58, 60, 60, (0, 10, -80)), cyl(10.6, 80, (0, 0, -125), n=16)]), 'stainless', 'open upwards: oil thrown off the crank bearing runs over the stem in it')
s.part('fuel_contact_thermometer_band', tube(50, 41.8, 16, (0, 0, -8), n=32), 'stainless'); s.part('fuel_contact_thermometer', union(cut(box(24, 20, 24, (0, 0, 34)), [cyl(50.6, 60, (0, -30, 0), 'y', n=32)]), M.extrude(hexagon(19), 8).translate((0, 0, 46)), cyl(16, 30, (0, 0, 46), c=1)), 'stainless')
ALARM = {}                                             # tag -> point and direction where its cable leaves
def alarms():
    """one sensor for every hole; a hole that its owner has not declared yet gets none"""
    P = collections.defaultdict(dict)
    for q in ports(with_='wiring'): P[q['sub']].setdefault(q['name'], (A(*q['at']), A(*q['to'])))
    own = {tag: (sub, A(*at), A(*to)) for tag, sub, at, to, _, _ in TAPS}; near = lambda y: min(range(14), key=lambda i: abs(CYL[i]-y))+1
    def at_(tag):
        for sub in ('pipes', 'fuel', 'cover', 'shaft', 'exhaust', 'turbo', 'air', 'frame'):
            if tag in P[sub]: return (sub, *P[sub][tag])
        return own[tag] if own.get(tag, ('',))[0] in ('exhaust', 'turbo', 'air', 'frame', 'shaft') else None
    SMALL = ('PS26', 'PT2083', 'PT434', 'PS434', 'PT272'); LARGE = ('PT11', 'PS11', 'PT136', 'PT20', 'PS20', 'PT4301', 'PT44', 'TE11', 'TE137', 'TE138', 'TE20', 'TE40'); miss = []
    for tag in [q[0] for q in TAPS]+['PT2041A', 'PT2042A', 'PT2711A']:
        w = at_(tag)
        if not w: miss.append(tag); continue
        sub, a, n = w; sm = tag.startswith(SMALL) or tag == 'PT2051A' and False; wd = 'small' if sm else 'large' if tag.startswith(LARGE) and tag not in ('PT2083A', 'PT2051A') and not re.match('TE11[23]', tag) else 'middle'
        a = a+n*{'PS1101S': .9, 'PT1101A': .9, 'PT4301C': .7}.get(tag, 0)          # a painted band lies under the boss
        with s.frame(T=aim(tuple(a), tuple(n)), cyl=near(a[1])):
            if tag[-4:] == '_low':                       # the other side of the difference: a tube round the pipe to the switch
                s.put('alarm_boss_pressure'); s.put('alarm_boss_weld_middle'); s.put('compression_union', at=(0, 0, 26.2)); continue
            if tag[:4] == 'TE22':
                s.put('crank_oil_temperature_gland'); s.put('crank_oil_temperature_nut', at=(0, 0, -40.6)); s.put('crank_oil_temperature_stem'); s.put('crank_oil_catching_cup'); top = 32
            elif tag[0] == 'T' and tag[1] == 'T':
                d = 76.2 if sub == 'exhaust' else 0
                s.put('alarm_boss_gas', at=(0, 0, -d)); s.put('alarm_boss_gas_weld', at=(0, 0, -d)); s.put('alarm_gas_thermocouple'); top = 116
                if d: s.put('alarm_gas_cover_plate')
            elif tag[0] == 'L':
                k = '_wall' if sub == 'air' else ''; s.put('alarm_level_boss'+k); s.put(f'alarm_level_boss{k}_weld'); s.put('alarm_level_switch'+k); top = 113 if k else 111
            elif tag[:2] == 'TE': s.put('alarm_boss_temperature'); s.put(f'alarm_boss_weld_{wd}'); s.put('alarm_resistance_thermometer'); top = 110
            elif tag[-5:] == '_high':
                s.put('alarm_boss_pressure'); s.put('alarm_boss_weld_middle'); s.put('alarm_difference_switch'); top = 117; tag = tag[:-5]
                if tag+'_low' in P[sub]:
                    e = P[sub][tag+'_low'][0]-a; v = lambda x, y, z: (np.linalg.inv(aim((0, 0, 0), tuple(n)))[:3, :3]@A(x, y, z)).tolist(); w_ = lambda x, y, z: tuple(v(x, y, z)); s.put('compression_union', at=w_(0, -78, -17.6), to=w_(0, 0, -1))
                    cab('impulse_tube_piston_oil_difference', [w_(0, -78, -30), w_(0, -78, -100), w_(-100, -78, -100), w_(-100, 175, -100), w_(0, 175, -100), w_(0, e[1]+38, -100)], 8, 'stainless', 24, 0, bore=6)
            else: s.put('alarm_boss_pressure'+('_small' if sm else '')); s.put(f'alarm_boss_weld_{wd}'); s.put('alarm_pressure_transmitter'); top = 117
            s.put('cable_plug_slim', at=(0, 0, top+.3))
        ALARM[tag] = (a+n*(top+29), n)
    for j, (x, y) in enumerate((x, y) for x in (-2850, -1990) for y in PUMP_Y):          # fuel after each pump: a sensor held to the pipe by a band, no hole in a pipe under full pressure
        with s.frame(at=(x, y, 5444), cyl=near(y)): s.put('fuel_contact_thermometer_band', rot=(0, 90, 0)); s.put('fuel_contact_thermometer'); s.put('cable_plug_slim', at=(0, 0, 76.3))
        ALARM[f'TE{3431+j}A'] = (A(x, y, 5444+105), A(0, 0, 1))
    for tag, side in (('TE4521A', 'fuel'), ('TS4521S', 'exhaust')):
        if tag not in P['bedplate']: miss.append(tag); continue
        a, o = P['bedplate'][tag][0], P['bedplate'][tag+'_out'][0]; g = math.copysign(1, a[0]); s.put(s.kind('thrust_pad_probe', lambda: cyl(8, 56, (0, 0, -56), c=1, n=16), 'stainless'), at=tuple(a), to=(0, -1, 0))
        s.put(s.part(f'thrust_pad_probe_cable_{side}_way_out', rope(lay([tuple(a+A(0, .3, 0)), (a[0], o[1], o[2]), (o[0]-g*20, o[1], o[2])], 7, 0, step=12), 2, 8), 'stainless')); s.put(s.kind('thrust_pad_probe_gland', lambda: union(cyl(18, 3, (0, 0, -1)), M.extrude(hexagon(24), 9).translate((0, 0, .3)), cyl(19.4, 26, (0, 0, -26), n=24), lathe([(0, 9), (11, 9), (11, 26), (9, 30), (0, 30)], 20))-cyl(4.6, 40, (0, 0, -40), n=12), 'brass'), at=tuple(o), to=(g, 0, 0)); s.put('cable_plug_slim', at=tuple(o+A(g*30.3, 0, 0)), to=(g, 0, 0)); ALARM[tag] = (o+A(g*59, 0, 0), A(g, 0, 0))
    print('alarm sensors', len(ALARM), 'waiting for a hole:', ' '.join(miss))
PUMP_Y = (9640, 9990, 10440, 10790)

# ================================================================ crankcase walls: on each side a small box between two doors takes the sensor cables of its two neighbours; from box to box one conduit, over the doors
def crankcase():
    """A box hangs on the edge flange of every A-frame, both sides. In: the probes of the crosshead guides, the crank-bearing oil, and what running leads through the wall. A conduit joins it to the next box, high over the doors; nothing passes the gear bay, so each half of the engine is a chain of its own"""
    IN = [q for q in ports('frame', 'wiring') if q['name'].startswith('probe_wall_gland')]+[q for q in ports('running', 'wiring') if q['name'].split('_out')[0].split('_wall_gland')[0] in ('temperature_sensor', 'flow_sensor', 'wear_sensor')]
    C = [(A(*q['at']), A(*q['to']), 'crosshead_probe' if q['sub'] == 'frame' else q['name'].split('_wall_gland')[0]) for q in IN]+[(a, n, 'crank_oil_temperature') for tag, (a, n) in ALARM.items() if tag[:4] == 'TE22']; h, foot, dp = 220, 60, 100
    for g, side in ((1, 'exhaust'), (-1, 'fuel')):
        wall = lambda k: frm((g*1832, PLANES[k], 1450), (0, g, 0), (-g*.2030, 0, .97918))
        for k, y in enumerate(PLANES):
            T = wall(k); I = np.linalg.inv(T); m = []; gap_ = k in (7, 8); sh = 0 if not gap_ else (-45 if k == 7 else 48)*g; w = 200 if gap_ else 240
            for a, n, what in C:
                if a[0]*g > 0 and abs(a[1]-y) < 300: q = I@np.r_[a, 1]; m.append((q[0], -q[1], q[2], what, a, I[:3, :3]@n))
            L = []                                       # nested loops under the box: from above in lanes on the wall, what comes from below goes to the innermost gland
            for sg in (-1, 1):
                M_ = sorted([q for q in m if q[0]*sg > 0], key=lambda q: -q[2]); up = [q for q in M_ if q[2] > -100]
                for j, q in enumerate(up): L.append((q, sg, j, [x for x, _ in gx(w, 6 if w == 240 else 5)][::-sg][j]))
                for q in M_[len(up):]: L.append((q, sg, None, [x for x, _ in gx(w, 6 if w == 240 else 5)][::-sg][len(up)]))
            G = gx(w, 6 if w == 240 else 5); ds = [7 if any(abs(e[3]-x) < 1 for e in L) else 0 for x, _ in G]; F_ = [j for j, q in enumerate(ds) if not q]
            for j in F_[::-1][:len(FIRSTLAST.get((side, k), ()))]: ds[j] = -1; CRANKFREE.setdefault((side, k), []).append(((T@A(sh+G[j][0], -41.9+G[j][1], foot-.2, 1))[:3], T[:3, :3]@A(0, 0, -1)))
            if g < 0 and k == 7: CRANK7.append(((T@A(sh, -41.9-50, foot+h+.3, 1))[:3], T[:3, 2]))
            with s.frame(T=T, cyl=min(range(14), key=lambda i: abs(CYL[i]-y))+1):
                jbox(w, h, dp, len(G), mat((sh, -41.9, foot)), warnp=False, name=True, ds=ds, strut=.5)
                for v in (foot-10, foot+h+10): put_strut((sh-w/2-3, -.4, v), (sh+w/2+3, -.4, v), (0, -1, 0)); [s.put('strut_foot_weld', at=(sh+e*(w/2-24), -.8, v+f*21)) for e in (-1, 1) for f in (-1, 1)]
                for (u, o, v, what, a, n), sg, j, x in L:
                    x += sh; wb = 41.9+44; P0 = [(u, -o, v), (u, -o-24, v)] if what != 'crank_oil_temperature' else [(u, -o, v), (u, -wb, v)]
                    if j is None: P_ = P0+[(u, -wb+14, v+90), (x, -wb, foot-140), (x, -wb, foot-12.2)]
                    else:
                        b = foot-62-13*j; l = sg*(160+14*j if (g, k) != (-1, 6) else 163+10*j); P_ = P0+([(l, -4.6, v-(46 if (g, k) != (-1, 6) else 78)), (l, -4.6, max(foot+30, b+90)), (l, -wb, b)] if what != 'crank_oil_temperature' else [(u, -wb, b)])+[(x, -wb, b), (x, -wb, foot-12.2)]
                        if what != 'crank_oil_temperature':
                            for z in np.arange(foot+70+20*j, v-(70 if (g, k) != (-1, 6) else 160), 170): s.put(s.kind('cable_saddle_7', lambda: union(tube(11.4, 7.6, 12, (0, 0, -6), n=14) ^ box(99, 99, 99, (0, -49.5+3.4, 0)), box(11, 2, 12, (0, 3.1, 0))-box(9, 9, 20)), 'galv'), T=frm((l, -4.6, z), (1, 0, 0), (0, 0, 1)))
                    cab(f'cable_{what}_to_crankcase_box_{side}_{k+1}_{"fore" if sg*g < 0 else "aft"}'+('_'+str(j+1) if j else ''), P_, 7, 'cable_black', 24, 0)
                hv, hw = (1277, 36) if g > 0 else (731, 30); d = 1680*g; zt = foot+h
                for e in (-1, 1):
                    if 0 <= k+e*g <= 15 and {k, k+e*g} != {7, 8} and not (g < 0 and {k, k+e*g} == {6, 7}): s.put('conduit_fitting', at=(sh+50*e, -41.9-50, zt+.3)); 
                if g*1 > 0 and k < 15 and k != 7 or g < 0 and k > 0 and k not in (7, 8):          # to the neighbour on my +X; on the fuel side the bracket of the supply unit bars the way to the seventh
                    k2 = k+g; s2 = (0 if k2 not in (7, 8) else (-45 if k2 == 7 else 48)*g); wd = 41.9+50; nm = f'conduit_crankcase_boxes_{side}_{sh:g}_{s2:g}'
                    if nm not in s.P: s.part(nm, corr([(sh+50, -wd, zt+31.5), (sh+50, -wd, zt+75), (sh+50, -hw, zt+210), (sh+50, -hw, hv), (1680+s2-50, -hw, hv), (1680+s2-50, -hw, zt+210), (1680+s2-50, -wd, zt+75), (1680+s2-50, -wd, zt+31.5)], 20, 70, 14, 0, 5, 8), 'hose')
                    s.put(nm); foot_ = s.kind(f'crankcase_conduit_saddle_{hw}', lambda: union(tube(26, 20.8, 14, (0, 0, -7), n=16), box(8, hw-12.2, 14, (0, 12+(hw-12.2)/2-.4, 0)), box(46, 3, 14, (0, hw-2.1, 0))), 'galv')
                    for x, z, r in [(sh+50, zz, 0) for zz in np.linspace(zt+240, hv-90, 2)]+[(xx, hv, 1) for xx in np.linspace(270, 1410, 4)]+[(1680+s2-50, zz, 0) for zz in np.linspace(zt+240, hv-90, 2)]:
                        s.put(foot_, T=frm((x, -hw, z), (0, 0, -1) if r else (1, 0, 0), (1, 0, 0) if r else (0, 0, 1)))

# ================================================================ where the alarm sensors go: six groups of small boxes, and the ways of their cables
WAYS = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'wiring_ways.json')      # corners of every such cable, found once by a search through the free space of the solids; a cable whose sensor has moved more than 2 mm since is left out and named
JOBS = []
def way(key, a, da, b, db, d, off=((0, 0, 0),), **k):
    """points from a to b (both where the cable leaves its gland), or None as long as no way is known"""
    a, b = [round(float(q), 1) for q in a], [round(float(q), 1) for q in b]; JOBS.append(dict(name=key, a=a, da=[float(q) for q in da], b=b, db=[float(q) for q in db], d=d, off=[list(map(float, o)) for o in off], **k)); w = KNOWN.get(key)
    if not w or max(abs(p-q) for u, v in ((w['pts'][0], a), (w['pts'][-1], b)) for p, q in zip(u, v)) > 2: LOST.append(key); return None
    if len(off) == 1: holders(key, d)
    return [tuple(q) for q in w['pts']]
import json; KNOWN = json.load(open(WAYS)) if os.path.exists(WAYS) else {}; LOST = []
def draw(nm, pts, d, mt='cable_black'): cab(nm, pts, d, mt, 3.6*d, 0)
def holders(key, d):
    """the holders of a cable, each a short stem from the nearest surface with a ring round the cable, welded on"""
    for p, q in KNOWN.get(key, {}).get('sup', ()):
        p, q = A(*p), A(*q); L = round(float(np.linalg.norm(q-p))); w = [a for a in np.diff(np.array(KNOWN[key]['pts']), axis=0)]; T = frm(p, q-p, KNOWN[key]['axis'][KNOWN[key]['sup'].index([p.tolist(), q.tolist()])])
        s.put(s.kind(f'cable_holder_weld_{d}_{L}', lambda: union(tube(d+6, d+.7, 10, (0, 0, -5), n=16), cyl(6, L-d/2-1, (d/2+1.2, 0, 0), 'x', n=10)-cyl(d+1, 30, (0, 0, -15), n=16), cyl(16, 3, (L-3, 0, 0), 'x', n=12)), 'galv'), T=T)
def alarmboxes():
    UP, DN = (0, 0, 1), (0, 0, -1); near = lambda y: min(range(14), key=lambda i: abs(CYL[i]-y))+1
    def hung(nm, T, ng, tags, h=150, **k_):
        """box with its glands: [(tag, d)] from the left; tags without a sensor yet keep a closed gland. Returns the gland mouths"""
        inv = lambda q: (T@A(*q, 1))[:3]; g = gx(240, ng); D_ = [d if tag in ALARM or tag.startswith('>') else 0 for tag, d in tags]; jbox(240, h, 110, ng, T, warnp=False, ds=D_, **k_); E = {}
        for (x, y), (tag, d) in zip(g, tags):
            q = inv((x, y, -12)); E[tag] = q
            if tag in ALARM:
                k = f'cable_{tag}_to_{nm}'; w = way(k, *ALARM[tag], q, DN, d); w and draw(k, w, d)
        return E
    def posts(P, z, tag):
        for x, y in P: x_, y_, ok = footing(x, y, z, [(-40, 0), (40, 0)], (60, 50), f'post of the {tag}', 40, True); s.put('box_post', at=(x_, y_, z+.3)); ok and clampdown(x_, y_, z, [(-40, 0), (40, 0)], 8.3)
    def drop(key, q, t, dx, y, d, z=None):                 # from a gland to a point over a tray, straight down into its lane
        x = TR[t][0]+dx; zl = z or floor(t)+d/2+1.6; w = way(key, q, DN, (x, y, zl+110), UP, d, skip=r'wiring\.(tray_cover|cable_)|gallery\.(grating|panel_clip|panel_bolt)', bad=[[TR[t][0]-TR[t][2]/2-22, TR[t][0]+TR[t][2]/2+22, y-900, y+900, TR[t][1]-60, TR[t][1]+62]]); return w and w+[(x, y, zl)]
    # fuel pumps and oil rails, on the platform behind the pumps
    with s.frame(cyl=6):
        x, y, z = -3300, 8100, 4360; posts([(x+25.7, y-75), (x+25.7, y+75)], F1_, 'fuel sensor box')
        E = hung('fuel_sensor_box', fuelside(x, y, z), 12, [(f'TE{q}A', 7) for q in (3431, 3432, 3433, 3434, 3435, 3436, 3437, 3438)]+[('PT3421A', 7), ('PT2083A', 7), ('>home', 9), ('-', 0)])
        w = drop('way_fuel_sensor_box_to_tray', E['>home'], 1, 58, 7500, 9)
        if w: draw('cable_fuel_sensor_box_to_free_end_box', w+[(w[-1][0], ENDS[1][0]+4, w[-1][2])], 9)
    # leakage and servo oil of the supply unit
    with s.frame(cyl=8):
        x, y, z = -1970.7, 13760, 4360; posts([(x+25.7, y-75), (x+25.7, y+75)], F1_, 'supply sensor box')
        E = hung('supply_sensor_box', fuelside(x, y, z), 9, [('PT2041A', 7), ('PT2042A', 7), ('PT2051A', 7), ('LS2055A', 7), ('LS2085A', 7), ('LS3426A', 7), ('>home', 9), ('>crankcase', 9), ('-', 0)])
        w = drop('way_supply_sensor_box_to_tray', E['>home'], 1, 13, 14100, 9)
        if w: draw('cable_supply_sensor_box_to_driving_end_box', w+[(w[-1][0], ENDS[1][1]-4, w[-1][2])], 9)
        if CRANK7: q, n = CRANK7[0]; s.put(gland(9), at=q, to=tuple(n)); w = way('cable_crankcase_box_fuel_8_to_supply_sensor_box', q+n*12.2, n, E['>crankcase'], DN, 9); w and draw('cable_crankcase_box_fuel_8_to_supply_sensor_box', w, 9)
    # driving end: air spring, leakage of the last cylinders
    with s.frame(cyl=14):
        x, y, z = -1970.7, 23550, 4360; posts([(x+25.7, y-75), (x+25.7, y+75)], F1_, 'driving end sensor box')
        E = hung('driving_end_sensor_box', fuelside(x, y, z), 7, [('PT4341A', 7), ('PS4341S', 7), ('PT2047A', 7), ('LS4352A', 7), ('>home', 9), ('-', 0), ('-', 0)]); w = drop('way_driving_end_sensor_box_to_tray', E['>home'], 1, 2, 23250, 9, floor(1)+20.5)
        if w: draw('cable_driving_end_sensor_box_to_driving_end_box', w+[(w[-1][0], ENDS[1][1]-4, w[-1][2])], 9)
    # free end: control air, starting air, crosshead oil, leakage of the first cylinders; one cable goes on to the box of the oil-mist detector
    with s.frame(cyl=1):
        x, y, z = -347, -1311, 4200      # on the two posts of the oil-mist detector, under it
        E = hung('free_end_sensor_box', mat((x, y, z)), 9, [('PT4301C', 7), ('LS4351A', 7), ('PT2046A', 7), ('PT2021A', 7), ('PT4401A', 7), ('PT4411A', 7), ('PT4421A', 7), ('>home', 9), ('-', 0)], ear_=105)
        g = gx(320, 3)[1]; w = way('cable_free_end_sensor_box_to_oil_mist_box', E['>home'], DN, (-347+g[0], -1311+g[1], 4540-12), DN, 9); w and draw('cable_free_end_sensor_box_to_oil_mist_box', w, 9)
    # exhaust side: a box on the aft wall of every cooler, and one for the cooling water at the engine inlet; a single cable goes from each to the next, home to the free end
    B = []
    for k, c in enumerate(TC_Y):
        with s.frame(cyl=near(c+1276)):
            yw = c+1276.3; z = 2950; x = 4750
            for v in (z-10, z+160): put_strut((x-123, yw+.4, v), (x+123, yw+.4, v), (0, 1, 0)); [s.put('strut_foot_weld', at=(x+e*96, yw+.8, v+f*21)) for e in (-1, 1) for f in (-1, 1)]
            B.append((c+1276, f'cooler_sensor_box_{k+1}', hung(f'cooler_sensor_box_{k+1}', mat((x, yw+41.9, z), (0, 0, 180)), 6, [('>out', 9), ('>in', 9 if k < 3 else 0), (f'TE{1381+k}A', 7), (f'TE{4031+k}A', 7), (f'LS{4075+k}A', 7), ('-', 0)], strut=.5)))
    with s.frame(cyl=7):
        x, y, z = 5250, 11140, 4750; posts([(x-25.7, y-75), (x-25.7, y+75)], GAL_EXH[0][0], 'cooling water sensor box')
        B.append((y, 'cooling_water_sensor_box', hung('cooling_water_sensor_box', exhside(x, y, z), 7, [('>out', 9), ('>in', 9), ('PT1101A', 7), ('PS1101S', 7), ('TE1111A', 7), ('PT1361A', 7), ('TE1371A', 7)])))
    B.sort(key=lambda q: q[0])
    for i, (y, nm, E) in enumerate(B):
        a = drop(f'way_{nm}_out_to_tray', E['>out'], 3, -25, y-140, 9, floor(3)+10.95)
        if i == 0: b, to = [(TR[3][0]-25, ENDS[3][0]+4, floor(3)+10.95)], 'free_end_box'
        else: b = drop(f'way_{B[i-1][1]}_in_to_tray', B[i-1][2]['>in'], 3, -25, B[i-1][0]+140, 9, floor(3)+10.95); b, to = b and b[::-1], B[i-1][1]
        if a and b: draw(f'cable_{nm}_to_{to}', a+b, 9)
    # the free end's bearing oil and the axial damper go to the first boxes on the crankcase walls, the thrust pads to the last ones
    for key, tags in FIRSTLAST.items():
        for (q, n), tag in zip(CRANKFREE.get(key, []), tags):
            s.put(gland(7 if tag in ALARM else 0), at=q, to=tuple(n)); k = f'cable_{tag}_to_crankcase_box_{key[0]}_{key[1]+1}'; w = tag in ALARM and way(k, *ALARM[tag], q+n*12, n, 7); w and draw(k, w, 7)
    # receiver boxes: cooling water after every cylinder; turbocharger oil and the two gas temperatures of each turbocharger
    X0, Zc = 1985, 7440; G = gx(300, 13); at = lambda i, j: A(X0-G[j][1], CYL[i]+40+G[j][0], Zc-12); own = [i for i in range(14) if i not in NOEXH]
    if f'TE1121A' in ALARM:
        i0 = own[0]; w = way('cable_cylinder_water_temperature_to_receiver_box', ALARM[f'TE{1121+i0}A'][0]-A(0, CYL[i0], 0), ALARM[f'TE{1121+i0}A'][1], at(i0, 7)-A(0, CYL[i0], 0), DN, 7, [(0, CYL[i], 0) for i in own])
        for i in own:
            if w:
                with s.frame(at=(0, CYL[i], 0), cyl=i+1): draw('cable_cylinder_water_temperature_to_receiver_box', w, 7); holders('cable_cylinder_water_temperature_to_receiver_box', 7)
        for i in NOEXH:
            with s.frame(cyl=i+1): j = i+1 if i+1 in own else i-1; k = f'cable_TE{1121+i}A_to_receiver_box_{NO(j)}'; w = way(k, *ALARM[f'TE{1121+i}A'], at(j, 11), DN, 7); w and draw(k, w, 7)
    for k, i in enumerate(TCBOX):
        for j, tag in ((8, f'PS{2611+k}S'), (9, f'TT{3721+k}A'), (10, f'TT{3731+k}A')):
            if tag in ALARM:
                with s.frame(cyl=i+1): n_ = f'cable_{tag}_to_receiver_box_{NO(i)}'; w = way(n_, *ALARM[tag], at(i, j), DN, 7); w and draw(n_, w, 7)
    if 'PS2541S' in ALARM:
        w = way('cable_piston_oil_difference_to_block_box', *ALARM['PS2541S'], A(-1290.5, -640-gx(300, 13)[12][0], ZB-12), DN, 7, [(0, y, 0) for y in CYL])
        for i in range(14):
            if w and f'PS{2541+i}S' in ALARM:
                with s.frame(at=(0, CYL[i], 0), cyl=i+1): draw('cable_piston_oil_difference_to_block_box', w, 7); holders('cable_piston_oil_difference_to_block_box', 7)
    print('cables of the alarm sensors:', len(JOBS), 'ways asked, not known yet or moved:', len(LOST), ' '.join(LOST[:12]))
    if os.environ.get('WIRING_JOBS'): json.dump(JOBS, open(os.environ['WIRING_JOBS'], 'w')); print('jobs written, nothing built'); sys.exit()      # what the search for the ways starts from
FIRSTLAST = {('exhaust', 0): ('PT2001A', 'PS2002S', 'TE2011A', 'PT2711A'), ('fuel', 0): ('PT2721A', 'PT2722A'), ('fuel', 15): ('TE4521A',), ('exhaust', 15): ('TS4521S',)}; CRANKFREE = {}; CRANK7 = []

stand(); motors(); servopumps(); coolers(); shutdown()
for q_ in RUNS: build_tray(*q_)
supports(); freeend(); turbos(); bedheads(); blowers(); shaftends(); alarms(); crankcase(); alarmboxes()
s.drill(play=.05, work=['box_post*', 'mist_post*', 'tray_saddle_*', 'strut_tapped_block*'])      # threads
s.drill(play=.6, skip=[k for k in s.P if k.startswith(('cable_', 'hose_air', 'box_seal', 'conduit_')) and not k.startswith(('cable_tray', 'cable_saddle', 'conduit_foot'))])
s.save()
