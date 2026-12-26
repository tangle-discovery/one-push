"""The reasons (`why`) of the steps in dense/order, judged. Writes order_why.json.   python validation/whys/order_why.py
Sources opened: X92 = WinGD X92DF Maintenance Manual, issue 002, 2020-10, a younger sister engine; OM50 = WinGD RT-flex50-D Operation Manual, issue 014, 2022-02, a smaller sister engine. Neither is the manual of this engine."""
import json, os
H = os.path.dirname(os.path.abspath(__file__)); O = H + '/../../dense/order/'
X, M = 'X92DF Maintenance Manual, printed p. ', 'RT-flex50-D Operation Manual, 0460-1, pdf p. 131'
# file, step, verdict, how it is known, new words (None: keep)
V = [l for l in [
('order','safe_stop','TRUE',M+': "at least 20 minutes, to prevent ignition by access to fresh air". The manual says it for a stop because running gear is suspected of overheating; that we wait after every stop is our own, stricter rule',None),
('order','safe_gas','ONLY PARTLY',X+'50: "no fire extinguisher gases can be automatically released". That it suffocates is not said there',"The maker of a younger sister engine asks that this gas cannot come by itself while people are in the engine room."),
('order','safe_gear','TRUE',X+'87: "Water current (for instance if the ship is tugged) can cause the propeller shaft to turn"',None),
('order','safe_oil','NOT TESTED','ours; no source opened for gas from hot oil','People have to stand on that floor.'),
('order','safe_air','TRUE',X+'204: "Poisonous gas can stay in the cylinder liner. There is a risk of suffocation."',None),
('order','door_fuel_low','TRUE',M+', the 20 minutes, there for suspected overheating, here after every stop; the rest is plain',None),
('order','tie_check','ONLY PARTLY',X+'68: "All main bearing clearances are only applicable when the tie rod studs are tight." Main bearings, not every bearing','The clearances of the main bearings hold only with tight tie rods, so this comes before any measuring.'),
('order','cables','NOT TESTED','that they would tear is a guess','They cross from the cover, which leaves, to the platform, which stays.'),
('order','injectors','NOT TESTED','nothing shows that they break','Their tips stand out below the cover, and the cover is set down on that side.'),
('order','look_cover','ONLY PARTLY','now or not at all is too much','With the cover on the engine these faces cannot be seen.'),
('order','joint_ring','NOT TESTED','ours; no page opened that says so','It lies loose on the liner now that the cover is off.'),
('order','look_edge','NOT TESTED',X+'533 asks for this look at this moment, but gives no reason','The maker of a younger sister engine asks for this look before the piston is drawn; he gives no reason.'),
('order','look_guides','ONLY PARTLY','plain','Once the bearings are open, these gaps can no longer be measured.'),
('order','look_piston','ONLY PARTLY',X+'561, for the sister engine: under 10 mm the burn is ground smooth, over 10 mm the crown is built up again by welding','On a younger sister engine a burn of less than ten millimetres is ground smooth and a deeper one is welded up; the limit of this engine we have not seen.'),
('order','look_gland','NOT TESTED',X+'281 says only to compare the wear with the limits and to replace worn parts','Worn parts of the gland can be changed now.'),
('order','quills','NOT TESTED','that they would be sheared off is a guess','They go through the support ring into the liner, which leaves.'),
('order','shoe_1','ONLY PARTLY','renewed on the bench: not shown','Its sliding faces can be looked over on the bench.'),
('order','pin_out','WRONG CAUSE','our solids: the crosshead pin is 900 mm thick, the crankpin 992. It is not the largest journal; the lathe has no source','Outside, the whole pin can be looked over.'),
('order','rod_out','ONLY PARTLY','one way was found with the crank turning (dense/rodway.json); that it is the only one was not shown','This is the way we found: the turning crank carries the foot of the rod past the shaft.'),
('lines','mist_tubes','NOT TESTED','a guess','They are thin and can be bent.'),
('lines','sensors','NOT TESTED','a guess','They are small and can be broken.'),
('lines','alarm_sensors','NOT TESTED','a guess','They are small and stick out of the pipes.'),
('lines','oil_store_','NOT TESTED','heaviest: not weighed','They stand loose on the platform that goes next.'),
('lines','bracing','ONLY PARTLY','Marine Installation Manual part 1, section 5.3.1, pdf p. 56: the stays reduce "transmitted vibration and lateral rocking"','The engine stands on its own bolts; the stays are there against vibration and rocking.'),
('lines','cover_studs','NOT TESTED','a guess','They stand up out of the block, which is lifted later.'),
('lines','receiver_sections','WRONG CAUSE','not weighed; the scavenge receiver on the same side comes later and carries it','It stands on the scavenge receiver, which leaves after it.'),
('lines','rail_risers','WRONG CAUSE','our solids have two rising pipes for fuel and two for servo oil','It joins the supply unit to the rail.'),
('lines','receiver_doors','WRONG CAUSE','the scavenge receiver holds air, not exhaust gas, while the engine runs','Nobody knows what gas stands inside until it is measured.'),
('lines','receiver_walkway','NOT TESTED','a guess','It lies in the section that is lifted later.'),
('lines','lubricators','NOT TESTED','a guess','It hangs on the side of the block, which is lifted later.'),
('lines','crankcase_doors','TRUE',M+', there for suspected overheating, here after every hot stop',None),
('lines','cap_shackles','NOT TESTED','a guess','They hang loose under the column that is lifted.'),
('lines','pickups','NOT TESTED','set by hundredths: no source','They sit close to parts that are moved next.'),
('lines','gears','NOT TESTED','no source that the pumps of a common rail need a fixed timing to the crank','Mark two teeth that mesh before the first is moved, so that they can be put back as they were.'),
('whole','charger_cartridge','ONLY PARTLY','ours; never is too much','Rotor and bearing casing leave as one piece.'),
('together','run_in','NOT TESTED','no source that a warm bearing shows in the first minutes; the waiting time: '+M,'After this short run the bearings can be felt by hand.')]]
if __name__ == '__main__':
    s = ''.join(open(O + f + '.py').read() for f in ('order', 'lines', 'whole', 'together'))
    for f, i, *_ in V:
        if i.split('_')[0] not in s: print('no such step', i)
    json.dump([dict(file=f'dense/order/{f}.py', step=i, verdict=v, known_by=h, replacement=r) for f, i, v, h, r in V], open(H + '/order_why.json', 'w'), indent=1, ensure_ascii=False)
    import collections; print(len(V), dict(collections.Counter(v[2] for v in V)))
    print('\n'.join(f'{f}.py {i}: "{r}"' for f, i, v, h, r in V if r))
