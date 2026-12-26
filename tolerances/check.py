"""Fails when a clearance drawn in the solids lies outside its fit, or a pair of faces is missing, or a chain of sizes does not close.
    . ~/shop/env.sh; python tolerances/check.py          exit code 0: all inside, 1: something outside (named), 2: it could not measure
    python tolerances/check.py --test                    plants faults in copies held in memory; each must be caught, and a mended part must pass. 0: the check works
The ranges live in fits.py with their origins. A range is changed only when a better source is opened, never to make this pass."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, fits as F
from fits import S
def wider(d, i=(0, 1)):
    """thicker by d on the diameter about its own axis (i: the two coordinates across it)"""
    def g(v): r = np.hypot(v[:, i[0]], v[:, i[1]]); k = 1+np.where(r > 1, d/2/np.maximum(r, 1), 0); v[:, i[0]] *= k; v[:, i[1]] *= k; return v
    return g
def move(*d): return lambda v: v+np.array(d, float)
def state(): F.build(); return {q['id']: q for q in F.F}
def test():
    Y = (0, 2); base = state()
    print('as it stands:', sum(bool(q['wrong']) for q in base.values()), 'outside of', len(base))
    FAULTS = [('main journal 0.4 too thick', {('shaft', 'main_journal'): wider(.4, Y)}, 'main_bearing'), ('main journal 0.4 too thin', {('shaft', 'main_journal'): wider(-.4, Y)}, 'main_bearing'), ('main journal beside its bearing by 0.6', {('shaft', 'main_journal'): move(.6, 0, 0)}, 'main_bearing'), ('white metal of the main bearing gone', {('bedplate', k): move(0, 0, 9000) for k in [q['name'] for q in S.sub('bedplate')['m']] if k.startswith('white_metal_')}, 'main_bearing'),
        ('crosshead pin 0.5 too thin', {('running', 'crosshead_pin'): wider(-.5, Y)}, 'crosshead_vertical'), ('crown 9 too wide', {('piston', 'crown_forging'): wider(9)}, 'crown'), ('bronze bands 0.5 too wide', {('piston', 'skirt_rubbing_band'): wider(.5)}, 'bands'), ('oil piston of the valve 0.3 too thin', {('valve', 'actuator_piston'): wider(-.3)}, 'actuator'), ('thread of the rod foot studs 1 too thin', {('piston', 'foot_stud'): wider(-1)}, 'foot_thread'), ('servo pump shaft 0.3 too thick', {('fuel', 'servo_pump_rotor'): wider(.3)}, 'servo_bearing')]
    MEND = [('journal made 1.77 thicker than its hole', {('shaft', k): wider(2.37, Y) for k in ('main_journal', 'free_end_shaft', 'journal_with_coupling_flange', 'thrust_shaft')}, 'shrink'), ('plunger lapped to 0.064', {('fuel', 'fuel_pump_plunger'): wider(.336)}, 'plunger'), ('valve stem at -0.35', {('valve', 'stem_chrome_layer'): wider(.44)}, 'valve_stem'), ('roller pin at 0.05', {('fuel', 'pump_roller_pin'): wider(.95, Y)}, 'roller_pin')]
    bad = 0
    for L, want in ((FAULTS, True), (MEND, False)):
        for name, p, id in L:
            if want and base[id]['wrong']: print(f'cannot tell  {name}: {id} is outside already'); bad += 1; continue
            if not want and not base[id]['wrong']: print(f'no need      {name}: {id} is inside already'); continue
            S.patch.clear(); S.patch.update(p); q = state()[id]; S.patch.clear(); ok = bool(q['wrong']) == want; bad += not ok
            print(('caught      ' if want else 'accepted    ') if ok else 'MISSED      ', name, '->', id, q['drawn'], q['wrong'], flush=True)
    print('the check works' if not bad else f'{bad} FAILED: the check cannot be trusted'); return bad > 0
if __name__ == '__main__':
    if '--test' in sys.argv: sys.exit(test())
    try:
        q = state(); import stacks; stacks.build()
    except Exception as e: print('could not measure:', type(e).__name__, e); sys.exit(2)
    b = [x for x in q.values() if x['wrong']]; k = [x for x in stacks.OUT if not x['closes_root_of_squares']]
    for x in b: print(f"OUTSIDE {x['id']:22s} {x['owner']:14s} {x['name']}: {'; '.join(x['wrong'])}")
    for x in k: print(f"OPEN    {x['id']:22s} {x['name']}: {x['root_of_squares']} against {x['allowed']}")
    print(f"{len(q)} fits, {len(b)} outside; {len(stacks.OUT)} chains, {len(k)} do not close"); sys.exit(bool(b or k))
