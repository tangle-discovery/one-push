"""The third lot (seed 1250) against the solids: counts and places.   . ~/shop/env.sh; python validation/whys/lot3_look.py"""
import io, contextlib, sys, os, collections; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
with contextlib.redirect_stdout(io.StringIO()): import lot_look as L
S, f = L.S, L.f
def c(s, p): return dict(collections.Counter(n for n, *_ in s.at(p)))
Sh, A, V, W, C, P, F, Ru = S('shaft'), S('air'), S('valve'), S('wiring'), S('cover'), S('pipes'), S('fuel'), S('running')
print('journals', c(Sh, 'main_journal|journal_with_coupling_flange|free_end_shaft|journal_end_cover|crankpin.*'))
print('boxes', sum(c(W, 'box_door_.*').values()), 'hinges', c(W, '.*hinge.*'))
print('blowers', c(A, 'delivery_.*|flap_spindle|blower_volute'))
print('air duct', c(A, 'diffuser_.*|bellows_flange'))
print('air main', [(n, f(a), f(b)) for n, a, b, _ in C.at('main_drain_.*|starting_air_main.*|air_main.*')][:8])
q = V.at('seat_gasket')[0]; print('seat gasket', f(q[1]), f(q[2]), 'verts', len(V.z[f"v{V.m.index('seat_gasket')}"]))
import numpy as np; v = V.z[f"v{V.m.index('seat_gasket')}"]; print('   radii', sorted({round(float(r)) for r in np.hypot(v[:, 0], v[:, 1])})[:12])
print('conduit past blower', [(n, f(a), f(b)) for n, a, b, _ in W.at('conduit_past_blower_1.*')])
print('pumps, filters', c(F, 'control_pump_motor.*|filter_.*')); print('reducing', c(P, 'air_reducing_valve|reducing_valve_block|pipe_end_plate_48'))
print('feeler boxes', c(Ru, 'sensor_box.*|sensor_wall_gland.*')); print('slim, bypass cable', c(W, 'slim_sensor|cable_bypass.*'), 'main valve', c(C, 'main_starting_valve_.*'))
