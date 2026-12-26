"""A SEARCH AID, NOT A PROOF (the proof of every step is dense/order/prove.py). Do the parts of turbochargers, coolers and exhaust receiver come out along a straight way?   python dense/pull.py [--unit 1..4 | --receiver]     exit 1 while anything stands in a way
Each row of PULLS: what moves, what has been taken off before (its own fasteners always have: those that stand within 2 mm of the box of a moving or of an already removed piece; every other screw or stud of the engine counts as standing in the way), the way (direction, mm). The moving solids are pushed along the whole way at once (order/sweep.py: a bite wider than 0.6 mm is found) against every other solid of the engine. Not looked at: the engine room (its runway beams and hoists), a receiver length against the rest of the exhaust system, and about 300 pipes, trays, clamps and cables round each turbocharger that count as taken off first, for the insert also the water boxes of the neighbouring cooler.
The free lengths are set against the maker's marks "space for removal" on the outline drawings of the RT-flex96C-B: 637 mm at the silencer with TPL85-B turbochargers (drawing 107.405.834), 1000 mm with MET83MB (DAAD021978), both in the RT-flex96C-B Marine Installation Manual, pages 18-19 and 18-27.
Which casing comes off first is our own reading of this design, not a maker's instruction: none for this turbocharger was opened. The way of the cooler insert follows the runways on the outline DAAD021978: four beams athwart at Y 3785, 5455, 16455, 18126 out to X 5889, two in each of the bays between coolers 1 and 2 and 3 and 4. So the insert is drawn lengthwise into that bay and then goes out athwart over the side; the manual (18.1.6) only asks for a lifting facility, the opening in the end wall is seen in the Technology Review 2007, p. 19."""
import sys, os, re, time, collections; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, HERE+'/order']
import numpy as np, meet, sweep
from layout import *
FAST = r'(^|_)(hex|nut|washer|stud|bolt|cap|rivet|screw|eye_bolt|lock|pin|dowel_pin|tab_washer)(_|$)|_bolt|_nut|_screw|_washer|_stud'
SIL = r'turbo\.(silencer_(?!tie_rod)|felt_|panel_screw|warning_|turbocharger_number|data_plate_180x90)'; VOL = r'turbo\.(compressor_volute|compressor_insert|volute_|noise_lagging|mat_|thermo_|air_outlet_(gasket|flange)|diffuser_vane)'
ROT = r'turbo\.(rotor_|turbine_(disc|blade)|blade_locking|disc_balancing|thrust_(collar)|oil_slinger|shaft_|compressor_wheel|nose_nut|gas_side_sealing|turbine_side_lab|wheel_back)'; WBX = r'air\.(water_box|water_nozzle|box_|waterbox|zinc_|tubesheet_gasket|data_plate|vent_cock|drain_cock)'+r'|pipes\.(lt_(in|out)_bend_upper(_[a-z])?|cooler_bend_(flange|flange_weld|gasket)_273)$'      # the water bend between cooler and valve, flanged at both ends, comes off with the water box
WSH = r'turbo\.(compressor_washing_tube|washing_nozzle|clamp_(half|foot)_16|clamp_foot_16_16|pipe_union_16|silencer_tie_rod)'
BUN = r'air\.(fin_block|cooler_tube|bundle_(support|side)|tube_sheet|insert_lifting)'
RAILS = r'|air\.floating_sheet_seal|gallery\.(lift_out_|rail_spigot|knee_spigot|(top|knee)_rail_2730$)'      # the railing of 4230 before a bay lifts out of its sockets
CAR = ROT+r'|turbo\.(bearing_|thrust_|sump_|compressor_(back|side)|turbine_side|wheel_|oil_(?!outlet|inlet_(pipe|flange))|rotation_|level_|hand_hole|dip_|gauge_|data_plate_80|emergency|exhaust_diffuser_hub|saddle|sensor_|maker|tank_|junction|cable_|run_down|charge_air_gauge|sealing_|speed_|vibration|pressure_|shaft|diffuser_back|wash_tube|thermo_|cable_gland|pipe_union|drain_cock|pump_)'
SERV = r'(turbo|pipes|wiring)\.(.*(cable|pipe|tube|clamp|clip|union|conduit|hose).*|oil_.*(flange|collar)|foot_.*|washing_.*|sensor.*|gas_casing_drain.*)$'
RUN = (3785, 5455, 16455, 18126); RUN_X = 5889                    # the maker's runways, scaled +-15: middles along the engine, outer ends
# name, moving, taken off before, box about (TC_X, TC_Y, TC_Z) that the moving pieces lie in, direction, way, services that are unhooked first
PULLS = [('silencer', SIL, WSH, ((-1000, -2490, -1000), (1000, -1387, 1000)), (0, -1, 0), 637), ('compressor casing', VOL, SIL+'|'+WSH, ((-1000, -1690, -1100), (1100, -737, 1000)), (0, -1, 0), 700),
         ('compressor wheel', r'turbo\.compressor_wheel$', SIL+'|'+VOL+'|'+WSH+r'|turbo\.(nose_nut|compressor_wheel_nose)', ((-500, -1390, -500), (500, -787, 500)), (0, -1, 0), 700),
         ('cooler insert into the bay (water boxes with their nozzles off; over its rails)', BUN, WBX+RAILS, ((-600, -1300, -3900), (1400, 1300, -2700)), 'bay', 0),
         ('cooler insert out over the side, hung from the two beams of the bay', BUN, WBX+RAILS, ((-600, -1300, -3900), (1400, 1300, -2700)), 'side', 0),
         ('cartridge with rotor', CAR, SIL+'|'+VOL+'|'+WSH+'|'+SERV, ((-1000, -1490, -1100), (1000, 480, 1120)), (0, -1, 0), 1060),
         ('gas bellows', r'exhaust\.gas_bellows_(ply|sleeve)', r'exhaust\.(gas_bellows_blanket|flange_blanket|blanket_|outlet_box|latch|box_handle)', ((-1100, 750, 750), (0, 1650, 1700)), (.906, 0, .423), 900),
         ('plug of the gas thermocouple drawn off, its cable bends aside', r'wiring\.cable_plug_slim$', r'(?!)', ((-900, 600, -500), (500, 1900, 1100)), (0, 1, 0), 60),
         ('gas elbow with its thermocouple (cable unplugged), after the bellows', r'exhaust\.gas_elbow$|wiring\.alarm_(boss_gas|boss_gas_weld|gas_thermocouple|gas_cover_plate)$', r'exhaust\.(gas_bellows|lower_bend|flange_blanket|blanket_|gasket_620|gas_pipe_flange|flange_620)', ((-900, 600, -500), (500, 1700, 1100)), (0, 1, 0), 500),
         ('nozzle ring, after elbow, inlet casing and its lagging', r'turbo\.nozzle_', r'exhaust\.(gas_|lower_bend|flange_|blanket_|gasket_620|outlet_box)|turbo\.(gas_inlet|washing_|inlet_|cladding|latch_|clamp_|thermo_|pipe_union)', ((-600, 400, -600), (600, 600, 600)), (0, 1, 0), 700)]
BAY = {i: (RUN[j]+RUN[j+1])/2-TC_Y[i] for i, j in ((0, 0), (1, 0), (2, 2), (3, 2))}      # from the middle of a cooler to the middle of its bay
def main():
    u = [int(sys.argv[i+1]) for i, a in enumerate(sys.argv) if a == '--unit'] or ([] if '--receiver' in sys.argv else [1, 2, 3, 4]); t0 = time.time(); meet.load(HERE+'/out'); I, K = meet.I, meet.K; nm = np.array([f'{K[k][0]}.{K[k][1]}' for k in I['k']]); lo, hi = I['lo'], I['hi']; bad = 0; fast = np.array([bool(re.search(FAST, n.split('.')[1])) for n in nm]); sub = np.array([n.split('.')[0] for n in nm])
    UNIT = '--unit' in sys.argv; has = lambda rx: np.array([bool(re.match(rx, n)) for n in nm])
    def foreign(S, G):
        """of the pieces S: everything but the fasteners that belong to the pieces G (moving, or taken off before)"""
        S, G = np.asarray(S, int), np.asarray(G, int); keep = ~fast[S]
        for n in np.where(fast[S])[0]: keep[n] = not ((lo[G] < hi[S[n]]+2) & (hi[G] > lo[S[n]]-2)).all(1).any()
        return S[keep]
    def way(name, M, may, d, L, slide=0):
        d = np.array(d, float); T = {i: I['T'][i].copy() for i in M}; hits = collections.defaultdict(list); S = np.where(((lo < hi[M].max(0)+d*L) & (hi > lo[M].min(0))).all(1) & (sub != 'hall') & may)[0]; S = foreign(S[~np.isin(S, M)], np.concatenate([M, np.where(~may)[0]]))
        if not len(M): print(f'GONE    {name}: nothing called so'); return 1
        for i in M: T[i][1, 3] += slide*('sleeve' in nm[i])
        for j in S:
            for i in M:
                if ((lo[i] < hi[j]) & (hi[i]+d*L > lo[j])).all():
                    w = sweep.hit(np.asarray(K[I['k'][i]][3], float), np.asarray(K[I['k'][i]][4]), T[i], np.asarray(K[I['k'][j]][3], float), np.asarray(K[I['k'][j]][4]), I['T'][j], d, L, 0, .3, .2)
                    if w[0]: hits[nm[j]].append((w[1], nm[i], w[2])); break
        print(f'{"BLOCKED" if hits else "free   "} {name}: {len(M)} pieces, {L} mm, {len(S)} pieces near the way')
        for n, v in sorted(hits.items(), key=lambda q: -len(q[1]))[:14]: print(f'         {n}, {len(v)} times, meets {v[0][1]} at ({", ".join(f"{x:.0f}" for x in v[0][2])})')
        return bool(hits)
    for q in u:
        o = np.array([TC_X, TC_Y[4-q], TC_Z], float)
        gone = []                                                       # single pieces an earlier way of this list took off
        for name, mv, off, (a, b), d, L in PULLS:
            sh = np.zeros(3)                                            # where the pieces stand before this leg of their way
            if d == 'bay': v = BAY[4-q]; d, L = (0, np.sign(v), 0), abs(v)
            elif d == 'side': sh = np.array([0, BAY[4-q], 0.]); d, L = (1, 0, 0), RUN_X-(o[0]+400)
            d = np.array(d, float); inb = ((lo >= o+a) & (hi <= o+b)).all(1); M = np.where(inb & np.array([bool(re.match(mv, n)) for n in nm]))[0]
            if name == 'compressor casing': M = np.array([i for i in M if not ('.thermo_' in nm[i] and lo[i][1] > o[1]-900)], int)      # the oil thermometers of the bearing casing stay: they must be passed
            if not len(M): print(f'GONE   turbocharger {q}, {name}: nothing called so'); bad += 1; continue
            l, h = lo[M].min(0)+sh+np.minimum(d*L, 0), hi[M].max(0)+sh+np.maximum(d*L, 0); S = np.where(((lo < h) & (hi > l)).all(1) & (sub != 'hall'))[0]; S = S[~np.isin(S, M) & ~np.isin(S, gone)]; S = foreign(S, np.concatenate([M, np.array(gone, int), [j for j in np.where(((lo < h+3000) & (hi > l-3000)).all(1))[0] if re.match(off, nm[j])]]).astype(int)); S = [j for j in S if not (re.match(off, nm[j]) and (lo[j] > o-3100).all() and (hi[j] <= o+3100).all()) and not (re.match(off, nm[j]) and name.startswith('cooler insert'))]
            hits = collections.defaultdict(list)
            for j in S:
                for i in M:
                    if not ((lo[i]+sh+np.minimum(d*L, 0) < hi[j]) & (hi[i]+sh+np.maximum(d*L, 0) > lo[j])).all(): continue
                    Ti = I['T'][i].copy(); Ti[:3, 3] += sh
                    w = sweep.hit(np.asarray(K[I['k'][i]][3], float), np.asarray(K[I['k'][i]][4]), Ti, np.asarray(K[I['k'][j]][3], float), np.asarray(K[I['k'][j]][4]), I['T'][j], d, L, 0, .3, .2)
                    if w[0]: hits[nm[j]].append((w[1], nm[i], w[2])); break
            if name.startswith('plug of') and not hits: gone += list(M)
            bad += bool(hits); print(f'{"BLOCKED" if hits else "free  "} turbocharger {q}, {name}: {len(M)} pieces, {L:.0f} mm along {tuple(round(float(x), 2) for x in d)}, {len(S)} pieces near the way')
            for n, v in sorted(hits.items(), key=lambda q: -len(q[1]))[:14]: print(f'         {n}, {len(v)} times, meets {v[0][1]} at ({", ".join(f"{x:.0f}" for x in v[0][2])})')
    JY, E = REC_JOINTS, [-2100, *REC_JOINTS, 24900]                              # joints of the receiver
    for n, y in enumerate(JY if not UNIT else []): bad += way(f'receiver joint at Y {y}, bellows and sleeve upward (the sleeve first slid 20 mm into the bellows'+')', np.where((sub == 'exhaust') & (lo[:, 1] > y-240) & (hi[:, 1] < y+240) & has(r'exhaust\.(expansion_bellows_ply|bellows_ring_flange|gas_guide_sleeve)'))[0], ~has(r'exhaust\.(cladding|carrier|band_|latch|joint_box|box_handle|length_gasket|shield|wool|conduit|coupler|gauge_|line_br|.*conduit.*|thermocouple|warning|data_|saddle|arm_|pressure_gauge_pipe|outlet_collar'+r')|wiring\.'), (0, 0, 1), 1300, slide=20)
    for n in range(len(E)-1 if not UNIT else 0):
        M = np.where((sub == 'exhaust') & (lo[:, 1] > E[n]) & (hi[:, 1] < E[n+1]) & has(r'exhaust\.(receiver_shell|stub_pipe|outlet_stub|length_flange|stiffening_ring|dished_end|arm_plate|lifting_lug)'))[0]
        bad += way(f'receiver length {len(E)-1-n} (counted from the driving end) upward, its lagging, branches and bypass and the thin pipes and cables on it taken off', M, (sub != 'exhaust') & ~has(r'(valve\.(bellows|exhaust_gasket).*|wiring\..*|pipes\.(receiver_gauge|tube_union|cladding_tube|bypass_air|ht_vent_pipe_b$|connection_(flange|gasket|blank)_32_115$|flange_weld_42$|.*exhaust).*)'), (0, 0, 1), 1300)
    print(f'{bad} ways not free, {time.time()-t0:.0f} s'); return bad
if __name__ == '__main__': sys.exit(1 if main() else 0)
