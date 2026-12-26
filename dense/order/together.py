"""Putting together: a list of its own.     python dense/order/together.py [--order dense/order/unit.json]   prints it
Its moves are the moves of taking apart, each one backwards and in the opposite order (prove.py has swept them: the same space, travelled the other way). What a list read backwards forgets stands in EXTRA: new rubber, oil, tensions, venting, tests, turning by hand. Looks and measurements are not repeated; making safe is undone last.
Entry {"back": step} = the moves of that step backwards, with `do` for the reader; every other entry is a job without a move."""
import os, json, argparse
from order import X92, MIM, HERE
RT50 = 'WinGD RT-flex50-D Operation Manual 0460-1, pdf p. 131'
J = lambda id, do, who, why='', new=(), due=None: dict(id=id, do=do, who=who, **({'why': why} if why else {}), **({'new': list(new)} if new else {}), **({'due': due} if due else {}))
# before: done before the moves of that step go backwards; after: done when they are back; say: the sentence for the moves themselves
EXTRA = {
 'rod_out': dict(say='Bring the connecting rod in through the door, big end first, lay it on the crank pin where it stands low on the fuel side, and turn the crank back over the top and the exhaust side to the bottom, the top end following on its hoist until the rod stands upright.', before=[J('oil_pin', 'Clean the crank pin, look at its oil holes, oil pin and shell.', X92+'8.5.3; oiling: ours')]),
 'crosshead_up': dict(say='Let the crosshead with its shoes down on the top of the rod.', who=X92+'8.5.3; oiling: ours', before=[J('oil_shell_top', 'Oil the lower shell of the top end bearing and the rails.', 'ours')]),
 'bottom_end_studs': dict(say='Put the studs of the bottom end with their upper nuts back into the rod.'),
 'crankcase_small': dict(say='Fit oil arm, return cup, standpipe and sensors again; lock their bolts.', before=[J('cup_seal', 'Lay out new tab washers and lock wire.', 'ours', new=['running.oil_arm_lockwire'])]),
 'liner_jacket': dict(say='Lower the water guide jacket over the collar of the liner.', before=[J('jacket_ring', 'New O-rings in the water guide jacket, oiled.', 'ours', new=['block.guide_jacket_o_ring'])]),
 'top_end_caps': dict(say='Bring the cover of the top end bearing in through the door and let it down over the elastic studs on to its four dowels.', before=[J('oil_crosshead', 'Oil the crosshead pin and the white metal of the cover.', 'ours')], who=X92+'8.5.14 steps 1 to 16'),
 'top_end_nuts': dict(say='Put the nuts on the elastic studs of the top end bearing and tighten them with the jacks to their pressure, all alike.', who=X92+'8.5.14 step 17 and 4.2; tool: '+MIM+'J-18', after=[J('play_top', 'Measure the play of the top end bearing.', X92+'8.6.3')]),
 'bottom_end_cap': dict(say='Lift the cap of the bottom end bearing with its shell up against the rod.', before=[J('oil_bottom', 'Oil crank pin and lower shell.', 'ours')], who=X92+'8.5.10'),
 'bottom_end_nuts': dict(say='Put the nuts on the elastic studs of the bottom end and tighten them with the jacks to their pressure.', who=X92+'8.5.10 and 4.2; tool: '+MIM+'J-18', after=[J('play_bottom', 'Measure the play of the bottom end bearing.', 'ours')]),
 'main_shell_upper': dict(say='Lay the upper shell on the journal.', before=[J('oil_main', 'Oil journal and shell.', 'ours')]),
 'main_nuts': dict(say='Put the nuts on the studs of the main bearing and tighten both pairs together with the double jacks to their pressure.', who=X92+'6.5.2 and 4.2; tool: '+MIM+'J-7', after=[J('play_main', 'Measure the play of the main bearing.', 'ours')]),
 'liner_out': dict(say='Lower the liner with new rubber rings into block and support ring.', before=[J('liner_rings', 'Clean the seats of the liner in block and support ring; put on new O-rings and oil them.', X92+'7.1.9', new=['block.liner_o_ring'])], who=X92+'7.1.9'),
 'quills': dict(say='Screw the lubricating quills back.', after=[J('cylinder_oil', 'Pump cylinder oil until it comes out of every quill, free of air.', X92+'8.7.6, preliminary: function test of the cylinder lubrication')]),
 'piston_out': dict(say='Lift the piston out of its support, lower it with rod and gland box through the ring compressor into the liner until the foot stands on the crosshead pin.', who=X92+'8.7.6 steps 13 to 20', before=[
   J('new_rings', 'Put new piston rings on with the expander, gaps turned away from each other.', X92+'8.8.6; expander: '+MIM+'J-20; turning the gaps: ours', new=['piston.piston_ring_gas_tight', 'piston.piston_ring_2', 'piston.piston_ring_3']),
   J('new_gland', 'Build the rings of the gland box round the rod, bolt its halves together, put new O-rings on the box and oil them.', X92+'7.4.3 and 8.7.6 step 8', new=['the scraper rings and gaskets that are worn', 'the O-rings of the gland box']),
   J('oil_piston', 'Clean and oil piston, rings, liner and the bore of the gland box; set the ring compressor 94342 on the liner.', X92+'8.7.6 steps 1 to 6'),
   J('crank_top', 'Turn the crank to top dead centre, nobody inside.', X92+'8.7.6 step 7')]),
 'push_up': dict(say='Turn the crank slowly to bottom dead centre: the piston follows it down and the gland box settles in its bore on its dowel.', who=X92+'8.7.6 steps 21 and 22'),
 'gland_bolts': dict(say='Oil the four bolts of the gland box, tighten them and bend new locking plates over.', who=X92+'8.7.6 steps 23 to 26 (150 Nm there, for that engine)', before=[J('lock_new', 'Lay out new locking plates.', X92+'8.7.6 step 24', new=['piston.gland_flange_lock_plate'])]),
 'foot_nuts': dict(say='Take the distance holders off, put the nuts on the studs of the rod foot and tighten them with the jacks, two opposite ones at a time, to their pressure.', who=X92+'8.7.6 steps 27 and 28, 4.2; tool: '+MIM+'J-21'),
 'antipolishing_ring': dict(say='Take the ring compressor off and lower the oiled antipolishing ring into the liner.', who=X92+'8.7.6 steps 29 to 35'),
 'joint_ring': dict(say='Lay a new joint ring on the liner.', new=['cover.cover_joint_ring'], who='ours'),
 'cover_off': dict(say='Lower the cover with valve and water jacket over the studs on to the ring.', who=X92+'7.5.5 steps 10 to 15', before=[J('cover_rings', 'Clean sealing faces and grooves of the cover, put new O-rings on the water jacket and oil them; clean and oil the threads of the studs.', X92+'7.5.5 steps 1 to 4', new=['the O-rings of the water jacket'])]),
 'cover_nuts': dict(say='Put the nuts on the eight studs, lower the ring of jacks over them and tighten all eight together to their pressure.', who=X92+'7.5.5 steps 16 to 25, 4.2'),
 'expansion_piece': dict(say='Lower the expansion piece between valve cage and exhaust receiver the way it came out.', who=X92+'7.5.5 step 32', before=[J('gas_gaskets', 'Lay out new gaskets for both flanges of the expansion piece.', 'ours', new=['valve.cage_flange_gasket', 'valve.exhaust_flange_gasket'])]),
 'injectors': dict(say='Slide the three injection valves in along their own axes and tighten their clamps evenly.', before=[J('injector_test', 'Test each injection valve on the bench: opening pressure, spray, no drip; new O-rings.', X92+'7.6.2 to 7.6.4; O-rings: ours', new=['fuel.injector_o_ring'], due='5000 h')]),
 'foot_caps': dict(say='Put the caps on the four studs of the rod foot.'),
 'return_spout': dict(say='Screw the oil return spout to the rod foot and lock its bolts.'),
 'liner_water': dict(say='Screw the two temperature sensors into the liner, fit the cooling-water bends with new gaskets.', new=['block.jacket_water_gasket']),
 'main_cap': dict(say='Bring the main bearing cap in through the door, over the journal and down on its studs.', who=X92+'6.5.2'),
 'bottom_end_locks': dict(say='Lock the nuts of the bottom end and put the caps on.'), 'top_end_locks': dict(say='Screw the locking plates on the nuts of the top end bearing.'),
 'toggle_off': dict(say='Hang the toggle pipes between wall and crosshead, new O-rings at their joints.', new=['the O-rings of the toggle joints']),
 'cover_caps': dict(say='Put the caps on the eight studs.'), 'railing_pins': dict(say='Put the locking pins into the posts of the railing.'), 'railing_spigots_a': dict(say='Slide the pegs out into the next rail.'), 'railing_spigots_b': dict(say='Slide the pegs out into the next rail.'), 'railing': dict(say='Set the railing of this bay back into its sockets.'),
 'small_pipes': dict(say='Connect the air, leak-oil and drain tubes to cover and valve.', who=X92+'7.5.5 step 27'), 'water_pipes': dict(say='Fit the cooling-water outlet pipes of cover and valve cage with new gaskets.', who=X92+'7.5.5 steps 26 and 31', new=['pipes.flange_gasket_89', 'valve.flange_gasket_89']),
 'expansion_bolts': dict(say='Bolt both flanges of the expansion piece, crosswise and in turns.', who=X92+'7.5.5 step 32; crosswise: ours'), 'expansion_ties': dict(say='Put the tie bars of the bellows back, nuts with the play they had: the bellows must be free to stretch.'), 'expansion_lagging': dict(say='Close the lagging round the expansion piece.'),
 'pedestal_off': dict(say='Raise the outer piece of the pedestal from the floor with two hoists and bring its lugs between the hangers.'), 'pedestal_pins': dict(say='Drive the hinge pins in.'), 'stair_flight': dict(say='Bring the lower flight of stairs back before the landing.'), 'stair_bolts': dict(say='Bolt the flight at foot and head.'), 'cage_bolts': dict(say='Turn the bolts of the cage flange, which came along in the flange, into the cage and tighten them crosswise and in turns.', who=X92+'7.5.5 step 32; crosswise: ours'), 'water_nuts': dict(say='Put the nuts on and tighten them crosswise.'), 'water_bolts': dict(say='Push the bolts through the flanges of the two outlet pipes, new gaskets between.', new=['pipes.wafer_gasket_89']), 'starting_lagging': dict(say='Lay the two halves of the lagging round the bend and close the bands.'), 'underside_doors': dict(say='Hang the two doors of the space under the piston, new gaskets if the old ones are hard, and tighten the lever nuts evenly.'), 'door_fuel_low': dict(say='Hang the crankcase door on its hinges and close the dogs, new gasket if the old one is hard.', who='ours'),
 'cables': dict(say='Plug the sensors in and clip their cables.'), 'grating_top': dict(say='Lay the gratings back over the fuel pipes and clip them down.'), 'tie_caps': dict(say='Put the caps on the tie rods.'),
 'fuel_pipes': dict(say='Fit the three high-pressure fuel pipes and the leak pipes.', who=X92+'7.5.5 step 29'),
 'valve_oil_pipe': dict(say='Fit the hydraulic pipe of the exhaust valve.', who=X92+'7.5.5 step 28', before=[J('oil_pipe_rings', 'New O-rings at both ends of the hydraulic pipe.', 'ours', new=['the O-rings of its flanges'])]),
 'starting_air': dict(say='Fit the starting-air branch pipe between flame arrester and starting valve.', before=[J('air_gaskets', 'New gaskets at both flanges of the starting-air branch.', 'ours', new=['cover.gasket_162_100'])]),
}
def last(unit):
    """after the last piece is on, before the engine turns by itself"""
    return [J('count_tools', 'Count tools, cloths and old parts out of crankcase, scavenge space and gallery; take the work platforms out.', 'ours'),
     J('water_back', 'Open the cooling water slowly, vent cover, valve cage and liner until no air comes, and look for leaks at every new ring.', 'ours', 'Air left in the jacket lets the liner get hot.'),
     J('oil_back', 'Start the bearing oil; see oil run from crosshead, bottom end and gland, and look for leaks with the door still open.', 'ours'),
     J('servo_back', 'Fill servo oil and control oil, vent the hydraulic pipe of the exhaust valve, raise the pressure in steps and look for leaks.', 'ours'),
     J('fuel_back', 'Fill the fuel rail, vent it, raise the pressure in steps; the leak pipes must stay dry.', 'ours'),
     J('valve_test', 'Open and shut exhaust valve, injectors and starting valve of this cylinder one by one from the control panel.', 'ours', 'An RT-flex can do this with the engine standing.'),
     J('turn_round', 'Take the lock off the turning gear, turn the engine two full turns with the indicator valves open and oil running; watch the current of the motor, listen, look into the crankcase.', 'ours', 'What touches is found at a crawl and not at speed.'),
     J('door_shut', 'Shut the crankcase door, new gasket if the old one is hard.', 'ours'),
     J('gear_out', 'Take the turning gear out, set the propeller shaft free, open the starting air.', 'ours, making safe undone in the opposite order'),
     J('gas_free', 'Give the extinguishing gas free again when the last person is out; take the signs off.', 'ours'),
     J('blow', 'Blow the cylinder through with starting air, indicator valves open; then shut them.', 'ours'),
     J('run_in', 'Start at low load, stop after a few minutes, wait 20 minutes, open the door and feel bearings and shoes; then run new rings and liner in by the plan of the maker.', 'waiting time: '+RT50+'; the rest ours', 'After this short run the bearings can be felt by hand.'),
     J('tie_later', 'Read the tension of what was tightened again after the first run.', 'ours')]
def build(O):
    """the list for the plan O (the dictionary of unit.json or order.json)"""
    out = []; base = lambda q: q.rsplit('_', 1)[0] if q.rsplit('_', 1)[-1].isdigit() else q; bench = {base(st['id'][6:]): st for st in O['steps'] if st['id'].startswith('bench_')}; shut = []
    for st in reversed(O['steps']):
        b = base(st['id'])
        if b.startswith('bench_') or st.get('kind') == 'look' or not st['moves'] and b != 'push_up': continue          # a look is done once; making safe is undone at the end
        x = EXTRA.get(b, {}); L = []
        if b in bench: q = bench[b]; L.append(dict(back=q['id'], do=q['do'].replace('strip', 'put together').replace('to single parts', 'from its parts'), who=q['who']))
        L += x.get('before', []); L.append(dict(back=st['id'], do=x.get('say', 'Fit again, last piece first: '+st['do']), who=x.get('who', 'ours: the moves of taking apart, backwards'), **({'new': x['new']} if 'new' in x else {}), **({'due': st['due']} if 'due' in st else {}))); L += x.get('after', [])
        if b == 'door_fuel_low': shut += L
        else: out += L
    for q in last(O.get('unit')): out += shut if q['id'] == 'door_shut' and shut else [q]
    return out
if __name__ == '__main__':
    a = argparse.ArgumentParser(); a.add_argument('--order', default=HERE+'/unit.json'); a = a.parse_args()
    for n, q in enumerate(build(json.load(open(a.order))), 1): print(f"{n:3d} {'back ' if 'back' in q else 'job  '} {q['do']}"+(f"  NEW: {', '.join(q['new'])}" if 'new' in q else '')+f"  [{q['who']}]")
