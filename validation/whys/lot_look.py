"""The twenty drawn rows (lot.py) against the solids: how many there are, where they stand, what they touch.   . ~/shop/env.sh; python validation/whys/lot_look.py"""
import json, os, re, numpy as np
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))) + '/dense/out/'
class S:
    def __init__(s, n): s.z = np.load(f'{R}{n}.npz'); s.m = [q['name'] for q in json.loads(str(s.z['meta']))]; s.p, s.T, s.c = s.z['part'], s.z['T'].reshape(len(s.z['part']), -1), s.z['cyl']
    def at(s, pat):
        out = []
        for i in range(len(s.p)):
            n = s.m[s.p[i]]
            if re.fullmatch(pat, n):
                v = s.z[f'v{s.p[i]}']; t = s.T[i]; t = t.reshape(4, 4) if t.size == 16 else t.reshape(3, 4); w = v @ t[:3, :3].T + t[:3, 3]; out.append((n, w.min(0), w.max(0), int(s.c[i])))
        return out
f = lambda a: ' '.join(f'{x:.0f}' for x in a)
def say(t, L, k=3): print(f'{t}: {len(L)}'); [print('    ', n, f(a), '..', f(b), 'cyl', c) for n, a, b, c in L[:k]]
P, W, V, C, B, X, T, F, Fr = (S(n) for n in ('pipes', 'wiring', 'valve', 'cover', 'bedplate', 'exhaust', 'turbo', 'fuel', 'frame'))
noz = P.at('bearing_oil_nozzle.*|bearing_1_oil_pipe'); say('oil nozzles to main bearings', noz, 0); print('   Y', sorted(round((a[1] + b[1]) / 2) for _, a, b, _ in noz)); sh = B.at('main_bearing_shell_lower.*|lower_shell.*|.*shell.*lower.*'); print('   shells', len(sh), sorted(round((a[1] + b[1]) / 2) for _, a, b, _ in sh))
say('thrust oil pipes', P.at('thrust_oil_pipe_.*|thrust_drain_pipe.*'), 6)
say('contact thermometers', W.at('fuel_contact_thermometer'), 0); say('fuel pumps', F.at('fuel_pump_plunger'), 0)
say('hose plates', W.at('hose_plate.*'), 0); say('hoses', W.at('hose_air_valve.*'), 0); say('bulkhead unions', W.at('bulkhead_union'), 0)
s, p = V.at('bellows_liner_sleeve')[0], V.at('bellows_ply_1')[0]; print('sleeve', f(s[1]), '..', f(s[2]), '| folds', f(p[1]), '..', f(p[2]))
for q in ('speed_sensor_cable', 'vibration_sensor_cable', '.*temperature_cable', 'pressure_transmitter'): say(q, T.at(q), 0)
say('flanges 620', X.at('flange_620_790.*'), 0); say('gaskets 620', X.at('gasket_620_790'), 0)
a = C.at('actuator_piston')[0]; d = C.at('main_starting_valve_disc')[0]; e = lambda q: sorted(q[2] - q[1])[1:]; print('actuator piston', e(a), 'disc', e(d), 'force piston at 7 bar / disc at 30 bar', (e(a)[1] ** 2 * 7) / (e(d)[1] ** 2 * 30))
say('crank oil cups', W.at('crank_oil_catching_cup.*'), 0); say('sampling sleeves', W.at('tube_sleeve_12'), 0); say('position sensors', F.at('quantity_sensor'), 0); say('measuring pistons', F.at('quantity_piston'), 0)
say('starting handwheel', C.at('.*handwheel.*'), 2); say('pads on the receiver', P.at('turbo_(vent|oil_clamp)_pad.*'), 0); say('block brackets', X.at('block_bracket.*'), 0); say('grating clamps', W.at('grating_bar_clamp'), 0)
