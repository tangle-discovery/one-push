"""Which pieces have mouths: the last noun of a name says what a piece is. One rule for ends.py and through.py.
weldneck_flange_89, bearing_oil_pipe, jacket_water_riser carry something; flange_weld_114, drain_pipe_hanger, tube_nut do not. (Until 24 December every name with weld, bearing, jacket, gear or cover anywhere in it was dropped, and with it some thousands of true mouths.)
The rule only chooses where to look. It never says that something is in order: what it leaves out is printed by kind and count, and a name with no noun of either list is NOT KNOWN: it is looked at like a pipe and named as such, until its noun stands in one of the two lists.
  python3 dense/nouns.py      the test of the rule"""
import re, collections
PIPES = '''pipe tube end branch stub elbow uptake duct bend riser rise main diffuser sleeve outlet inlet flange nozzle neck header hose casing collector reducer tee manifold chimney vent union coupling coupler nipple connector socket jet
throttle boss fitting funnel arch oil air return crossing sample drain drop tail standpipe conduit line pur suction delivery link joint weldolet banjo telltale bellmouth filler bellows lance pocket tundish adapter'''.split()
OTHERS = '''weld bolt clamp nut locknut wire cable clip band sheet wool blanket mattress lagging label plate support bracket hanger foot seat saddle collar screw stud washer gasket rosette strap cap plug post stand rail bar cladding cover trim comb
hex ring body case disc course bush handwheel blank web pin shaft rod ply bonnet valve rim head block piston wheel sensor housing counterweighted seal eye bearing bezel spacer wall girder motor stay piece lever base top cylinder yoke actuator gland lantern
probe frame pulley button jacket lid liner layer hardfacing guide guard cock spindle cage needle turnbuckle rotor labyrinth metal transmitter shield hoist hook mast bung grommet switch eyebolt hub cowl brake grip spider hood crankpin star axle flywheel
pickup carrier quill solenoid arm forging skin casting silencer cone slide holder tank camshaft roller tappet cup barrel plunger rack gear bell stick vessel hinge alarm impeller stool core fan leg brass rung peg handle pad dish turn cell
thermometer thermocouple bowl skirt drum journal domain pump filter gauge lamp crane key film'''.split()
NOUN = {**dict.fromkeys(OTHERS, False), **dict.fromkeys(PIPES, True)}
PLACE = re.compile('_gear_bay')      # says where a piece stands, not what it is
def flows(name):
    """True: a pipe or a fitting of one; False: something else; None: not known"""
    w = [NOUN[q] for q in re.split('[_0-9.]+', PLACE.sub('', name)) if q in NOUN]; return w[-1] if w else None
def sieve(name, material, triangles, skip):
    """why a kind is not looked at, or None"""
    return 'mesh of 80000 triangles and more' if triangles >= 80000 else 'last noun is not that of a pipe or fitting' if flows(name) is False else f'material {material}' if material in skip else None
def report(F, K, many, only=(), full=False):
    """F: (kind, its mouths, [(rule, rings thrown out)]); prints what is looked at, what is not known, what each rule threw out"""
    cnt = collections.Counter(); out = collections.defaultdict(collections.Counter); new = collections.Counter()
    for k, r, l in F:
        s, nm = K[k][:2]
        if not many[k] or only and s not in only: continue
        cnt[s] += len(r)*many[k]; [out[w, s].update({nm: n*many[k]}) for w, n in l if n]
        if r and flows(nm) is None: new[f'{s}.{nm}'] += len(r)*many[k]
    print('mouths looked at:', ', '.join(f'{s} {n}' for s, n in sorted(cnt.items())), '; together', sum(cnt.values()))
    print('NOT KNOWN, looked at all the same (put the noun into dense/nouns.py):', ', '.join(f'{n} {q}' for n, q in new.most_common()) or 'none')
    print(f'flat rings thrown out, by rule and kind, number of places{"" if full else "; the first 8 kinds of each, all with --dropped"}:')
    for (w, s), c in sorted(out.items()): L = c.most_common(None if full else 8); print(f'  {w} | {s} {sum(c.values())}: ' + ', '.join(f'{n} {q}' for n, q in L)+(f' and {len(c)-len(L)} kinds more' if len(c) > len(L) else ''))
def test():
    T = dict(weldneck_flange_89=1, bearing_oil_pipe=1, jacket_water_riser=1, jacket_water_bend=1, service_pipe_jacket_drain=1, cover_outlet_pipe=1, toggle_link_1_bearing_oil_pipe=1, gear_spray_pipe_lower=1, sensor_cable_duct_gear_bay=1, hydraulic_arch_3_lower=1, washing_water_line=1, valve_spring_air_a=1,
             flange_weld_114=0, drain_pipe_hanger=0, tube_nut=0, feed_flange_bolt=0, main_stud=0, servo_drive_gear=0, hex_m16_40=0, some_new_thing_7=None)
    n = [q for q, want in T.items() if flows(q) != (want if want is None else bool(want))]; print(f'  {"FAIL" if n else "ok  "} names: {n or "the last noun decides, an unknown one shows itself"}'); return len(n)
if __name__ == '__main__': raise SystemExit(test() > 0)
