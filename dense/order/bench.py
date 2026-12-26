"""ON THE BENCH: how piston with rod, and cover with exhaust valve, come to pieces and together again.     . ~/shop/env.sh;  python dense/order/bench.py [piston cover ...] [--cyl 4] [--folder dense/out]     (--bad: only the planted faults;  --list: the lines, no sweeps;  --fresh: judge everything again)
Read down: taking apart. Read up, every way backwards: putting together; each way is swept a second time from its end back to its seat. Nothing of this machine has been built and nobody has done this work: the lines are a proposal.
NOT PROVED: no unit is judged on the final shapes. PISTON and COVER WITH VALVE have not been swept at all with the present rules; earlier results with a too generous allowance for threads are void. Only at position 4 of 14, on the solids of 24 December (block 26164d622403, valve b95498a76d20): liner, 59 moves, none blocked; expansion piece, 3 moves, none blocked. bench.jsonl is empty for that reason.
A LINE (L below) is one thing a mechanic does: the kinds by exact name (# stands for a number), the way as directions and millimetres in the frame of the piece on its stand, by hand, hoist or crane, the tool with its size, and who says so. Every piece of the unit falls into exactly one line; a piece that no line or that two lines name stops the program.
  how   each: one after another (the order inside the line is found and written down); one: all of the line as one lift
  fused kinds that never leave the piece they sit on (coats, welds, inlays): they go with the nearest piece of the line       ride  kinds that travel along and are taken off by a later line
  maybe the only lines that may find nothing: the pilot air pipe, which leaves before the cover when the tie rods are cleared
  lays  the lift is laid down on its own and called so; later lines with alone=NAME work on it, and nothing else stands in their way       park  the piece is only shifted; it stands there until the line that takes it away
Directions: up down fuel exhaust free driving (the engine's axes: +Z -Z -X +X -Y +Y), out in (from and to the axis of the cylinder), off back (along the piece's own axis: a screw off its thread, and the other way), or three numbers.
Length None: its own length past every stud or bolt that passes through it, and 30 mm. 'past KIND': until it is above the top of that piece.
THE TEST. The unit stands alone, in the order of the lines. Every way is swept without a gap (sweep.py: 0.3 mm deep, 0.6 mm across). Only in its own thread may a screw bite sideways, by the depth of that thread: in the one piece it is screwed into, along its own axis, while the thread holds. At the end of its way a piece must be loose: free for 30 mm to at least one side. Before a screw goes, its tool must stand on it; a piece taken by hand must leave room for a fist (90 across, 120 long; for tweezers, long pliers and a chisel 16 across, 150 long) at the end of its way; no hand line may weigh over 25 kg.
JUDGED BY A RULE, not swept rigid: rings and springs that open, stretch or fold (RULES). A rubber ring may be squeezed by a quarter of its cord while it slides (usual squeeze 10 to 25 %, assumed); such bites are counted, not hidden. Lagging, hose, cable and gasket give nothing: what they stop is blocked. The rule says how far it must open and how far the material allows; then the OPENED shape is swept over its way like any other piece. An opened shape is a round one, the same all round; a real ring opens more at its gap.
Not covered: force and friction, rust, slings, the stands themselves, how a heavy piece is turned over, dirt. Tools without a drawn or described size are named and not tested."""
import os, sys, re, json, argparse, time, collections, hashlib, inspect
if __name__ == '__main__': os.environ.setdefault('ORDER_MEMO', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cache', 'bench.npz'))
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.dirname(HERE)]
import engine, sweep, order, prove, meet
from calm import calm
from layout import CYL, NO
RHO = order.RHO; HAND = 25.; FIST = (90., 120.); JOURNAL = os.path.join(HERE, 'bench.jsonl')
X = 'X92DF maintenance manual (younger sister, not our engine) 2020-10, '; J = 'RTA96C installation manual V.04, tool list p. '; O = 'ours'
AX = dict(up=(0, 0, 1), down=(0, 0, -1), fuel=(-1, 0, 0), exhaust=(1, 0, 0), free=(0, -1, 0), driving=(0, 1, 0))
# ==================================================================== what opens, and how far it may
# E in N/mm2, stress in N/mm2. Strengths are handbook orders of size, ASSUMED: no data sheet of these parts exists. Rubber: 50 % for the moment it is put on, ASSUMED (a nitrile ring breaks at several times that; the maker's handbook could not be opened from here)
STIFF = dict(ground=(150e3, 350, 'piston ring iron'), cast=(110e3, 200, 'grey iron'), bronze=(110e3, 250, 'bronze'), steel=(206e3, 1200, 'spring steel'), stainless=(195e3, 1200, 'spring wire'))
def rule(how, mm, mat, v, f):
    """(True or False, words): may this ring open by mm on its radius? v, f: the ring in its own frame, axis Z"""
    r = np.hypot(v[:, 0], v[:, 1]); a, b = r.min(), r.max(); m = (a+b)/2; t = b-a
    g = meet.m3.Manifold(meet.m3.Mesh(np.ascontiguousarray(v, np.float32), np.ascontiguousarray(f, np.uint32))); cut = g.status() == meet.m3.Error.NoError and g.genus() == 0
    if how == 'stretch':
        e = 100*mm/a; ok = mat in ('rubber', 'gasket') and e <= 50; return ok, f'stretched over the edge: opens {mm:g} mm on the radius, {e:.1f} % of {a:.1f}; allowed {.5*a:.1f} mm, 50 % (assumed) for rubber'+('' if mat in ('rubber', 'gasket') else f'; but it is {mat}')
    if how == 'fold':
        e = 100*t/(2*m/3); ok = mat == 'rubber' and e <= 50; return ok, f'folded inwards out of its groove, {-mm:g} mm on the radius: bent to a third of its radius the cord strains {e:.1f} %; allowed 50 % (assumed), that is {-.6*m:.0f} mm'
    if how == 'unhook':
        ok = mat == 'stainless'; n = 300; D, d = 6.6, 1.7; tau = 71e3*d*(2*np.pi*mm/n)/(np.pi*D*D)*1.33; return ok and tau < 600, f'garter spring, unhooked at its joint: pulled {mm:g} mm out of its groove all round first, {tau:.0f} N/mm2 more shear in the wire; allowed 600 (assumed), that is {mm*600/tau:.0f} mm'
    if how == 'wrap':
        q = v[v[:, 0] < 0]; w = np.hypot(q[:, 0], q[:, 1]); t = np.ptp(w); s = 195e3*t/2*(1/w.min()-1/(w.min()+mm)) if mat == 'stainless' else 0; return mat == 'lagging' or mat == 'stainless' and s <= 200, f'slotted {"sheet" if mat != "lagging" else "fibre mat"} {t:.1f} thick, bent open from radius {w.min():.0f} to {w.min()+mm:.0f}'+(f': {s:.0f} N/mm2 (E t / 2 x change of curvature); allowed 200 (assumed: soft stainless)' if mat != 'lagging' else ': a mat bends by hand, no strength asked (assumed)')
    if how == 'cut': return mat in ('stainless', 'steel'), 'lock wire or its lead: cut with pliers and drawn out piece by piece, never used again'
    if how in ('spread', 'squeeze'):
        if not cut: return False, f'{mat} ring without a gap: it cannot be {"opened" if how == "spread" else "closed"}'
        E_, S, w = STIFF[mat]; gap = 2*np.pi*abs(mm); s = E_*t*gap/(3*np.pi*m*m); top = abs(mm)*S/s; return s <= S, f'{w}, {"opened" if how == "spread" else "squeezed"} at its gap by {gap:.0f} mm ({abs(mm):g} mm on the radius): {s:.0f} N/mm2 in its back (3 pi F r^3 / E I); allowed {S} (assumed), that is {top:.1f} mm'
    raise SystemExit(f'ERROR: no rule called {how}')
def opened(v, mm, how=''):
    if how == 'wrap':          # slot towards +X, its back stays where it was, the length round it stays the same
        r = np.hypot(v[:, 0], v[:, 1]); a = r.min(); q = np.arctan2(v[:, 1], -v[:, 0])*a/(a+mm); return np.c_[mm-(r+mm)*np.cos(q), (r+mm)*np.sin(q), v[:, 2]]
    r = np.hypot(v[:, 0], v[:, 1]); s = (r+mm)/np.maximum(r, 1e-6); return np.c_[v[:, 0]*s, v[:, 1]*s, v[:, 2]]
# ==================================================================== the lines
def L(id, do, pick, way=(), how='each', by='hand', tool='hand', who=O, fused='', ride='', lays=None, alone=None, park=False, rule=None, at=None, ends=False, people=1, why='', lift=None, maybe=False):
    return dict(id=id, do=do, pick=pick.split(), way=[tuple(w) for w in way], how=how, by=by, tool=tool, who=who, fused=fused.split(), ride=ride.split(), lays=lays, alone=alone, park=park, rule=rule, at=at, ends=ends, people=people, why=why, lift=lift, maybe=maybe)
UNITS = {}
# -------------------------------------------------------------------- piston with rod. Heights in "at" count from the middle of the crosshead pin; the gland box is set on the plates of the stand, its drip nose 760 up the rod
def piston():
    s = [L('eye_plugs', 'Screw the four plugs out of the lifting threads of the crown and clean the threads.', 'lifting_thread_plug', [('up', None)], tool='key 14', why='The suspension device needs them.', who=J+'J-23, tap 94348 for these threads; plugs: ours'),
     *[L(f'ring_{n+1}', f'Open the {w} piston ring with the expander and lift it off over the crown.', k, [('up', 'past crown_forging')], tool='expander 94338', rule=('spread', 25), at=(lambda c, n=n: abs(c[:, 2]-(4450-130-42*n)) < 15), why='The upper rings leave first: a ring is never drawn over another groove that still holds one.', who=X+'8.8.1, p. 562 to 563; expander: '+J+'J-20', people=2) for n, (w, k) in enumerate((('top', 'piston_ring_top_relieved'), ('second', 'piston_ring_gas_tight'), ('third', 'piston_ring_grooved'), ('lowest', 'piston_ring_grooved')))],
     L('skirt_wires', 'Cut the lock wires of the skirt bolts and draw them out.', 'skirt_bolt_lockwire', rule=('cut', 0), tool='pliers'),
     L('skirt_bolts', 'Hold the skirt on the hoist and take its 24 bolts out from below.', 'skirt_bolt skirt_bolt_second', [('off', None)], tool='socket 36 + long pliers', why='They hold the skirt to the crown.', people=2),
     L('skirt_down', 'Part the skirt from the crown with two jacking screws in the notches and lower it 160 mm round the rod.', 'skirt_casting', [('down', 160)], how='one', by='hoist', tool='jacking screw 94363', ride='skirt_joint_oring skirt_bore_oring skirt_rubbing_band', park=True, why='The holes to the oil sleeves of the crown lie behind it.', who=J+'J-24, jacking screws 94363 for parting crown and skirt; how far: ours', people=2),
     L('sleeves_in', 'Push the twelve oil sleeves 17 mm inwards, out of the inner ring of the crown, with a pin 16 thick through the oil holes of that ring.', 'drum_feed_sleeve', [('in', 17)], ride='feed_sleeve_oring', park=True, tool='pin 16', why='They reach from the drum on the rod into the crown and would hold it.'),
     L('crown_wires', 'Cut the lock wires of the crown nuts.', 'crown_stud_lockwire', rule=('cut', 0), tool='pliers'),
     L('crown_nuts', 'Loosen the twelve nuts under the flange of the rod crosswise and turn them off downwards.', 'rod_crown_nut rod_crown_nut_second', [('off', None)], tool='socket 65', why='They hold the crown to the rod.', who='ours; the sister loosens hers with jacks: '+X+'8.7.3, p. 543', people=2),
     L('crown_sleeves', 'Draw the twelve sleeves off the studs.', 'stud_elastic_sleeve', [('down', None)]),
     L('crown_off', 'Screw the suspension device to the crown, lift the crown straight up off the rod and lay it down on its top on wood.', 'crown_forging', [('up', 700)], how='one', by='crane', tool='device 94341', fused='crown_scorched_skin crown_soot_layer ring_groove_upper_hardfacing ring_groove_lower_hardfacing', ride='outer_jet_plate jet_plate_screw outer_jet crown_joint_oring crown_joint_outer_oring rod_crown_stud', lays='crown', why='The jets on the drum stand under it: straight up until they are clear.', who=X+'8.7.4 steps 3 to 7, p. 545; device: '+J+'J-21', people=3),
     L('crown_rings', 'Take the two rubber rings out of the joint face of the crown.', 'crown_joint_oring crown_joint_outer_oring', [('down', None)], alone='crown', who=X+'8.7.5 (new rings), p. 548; ours'),
     L('crown_studs', 'Only when one is damaged: screw the elastic studs out of the crown with two nuts locked on the thread, never with a pipe wrench.', 'rod_crown_stud', [('down', None)], alone='crown', tool='two nuts 65', who=X+'8.7.4, warning on p. 544'),
     L('jet_plate_screws', 'Take the 18 screws of the jet plate out.', 'jet_plate_screw', [('down', 130)], alone='crown', tool='key 8'),
     L('jet_plate', 'Draw the jet plate with its 36 jets straight out of the crown.', 'outer_jet_plate', [('down', 220)], how='one', ride='outer_jet', alone='crown', lays='jet plate', why='Do not strike the jets.', who=X+'8.7.4, warning on p. 544; the plate: ours', people=2),
     L('outer_jets', 'If a jet is worn, screw it off the plate.', 'outer_jet', [('off', None)], alone='jet plate', tool='tube 22', who=X+'8.7.4 step 12, p. 545'),
     L('skirt_off', 'Lift the skirt up over the flange of the rod and set it down on wood.', 'skirt_casting', [('up', 900)], how='one', by='crane', tool='slings', ride='skirt_joint_oring skirt_bore_oring skirt_rubbing_band', lays='skirt', who=X+'8.7.4 step 9, p. 545', people=2),
     L('skirt_joint_ring', 'Take the rubber ring out of the upper face of the skirt.', 'skirt_joint_oring', [('up', None)], alone='skirt'),
     L('skirt_bore_rings', 'Fold the two rubber rings out of the bore of the skirt.', 'skirt_bore_oring', [('up', 'past skirt_casting')], alone='skirt', rule=('fold', -5)),
     L('bands', 'Open the two bronze bands at their cut and lift them off the skirt, only when they are worn.', 'skirt_rubbing_band', [('up', 'past skirt_casting')], alone='skirt', rule=('spread', 5), people=2),
     L('inner_jets', 'If a jet is worn, screw it off the drum.', 'inner_jet_long inner_jet_short', [('off', None)], tool='tube 22', who=X+'8.7.4 step 12, p. 545'),
     L('sleeves', 'Draw the twelve oil sleeves out of the drum.', 'drum_feed_sleeve', [('out', None)], ride='feed_sleeve_oring', lays='sleeves'),
     L('sleeve_rings', 'Roll the two rubber rings off each sleeve.', 'feed_sleeve_oring', [('off', 70)], alone='sleeves', rule=('stretch', 2.6)),
     L('drum_screws', 'Take the twelve screws of the jet plate on the drum out.', 'inner_jet_plate_screw', [('off', None)], tool='key 10', who=X+'8.7.4 step 10 (eight screws there), p. 545'),
     L('drum_plate', 'Lift the jet plate off the drum.', 'inner_jet_plate', [('up', None)], how='one', who=X+'8.7.4 step 11, p. 545'),
     L('drum_bolts', 'Take the six bolts inside the drum out.', 'drum_leg_bolt', [('off', None)], tool='socket 24'),
     L('drum', 'Lift the drum off the head of the rod and off the end of the oil tube.', 'jet_drum_pan', [('up', 120)], how='one', ride='tube_top_oring', lays='drum'),
     L('tube_top_ring', 'Take the rubber ring out of the neck of the drum.', 'tube_top_oring', [('down', None)], alone='drum', rule=('fold', -5.2)),
     L('dowels', 'Draw the two dowels out of the head of the rod, only when they are damaged.', 'crown_locating_dowel', [('up', None)], tool='puller'),
     # the gland box
     L('ring_screws', 'Take the six screws that hang the box in its ring out.', 'gland_box_screw', [('off', None)], tool='socket 30'),
     L('ring_nuts', 'Take the nuts off the two joint bolts of the outer ring.', 'gland_ring_joint_nut', [('off', None)], tool='socket 30'),
     L('ring_bolts', 'Draw the two joint bolts of the outer ring out.', 'gland_ring_joint_bolt', [('off', None)], tool='hand'),
     L('floor_ring_down', 'Stretch the upper rubber ring out of the groove of the outer ring and let it hang round the box below that ring.', 'gland_floor_oring', [('down', 45)], park=True, rule=('stretch', 7), at=lambda c: c[:, 2] > 1000, who=X+'7.4.1 step 2, p. 277 (O-rings first); the way: ours'),
     L('ring_half_fuel', 'Draw the half of the outer ring on the fuel side off.', 'gland_ring_half_fuel_side', [('fuel', 500)], how='one', by='hoist', tool='slings', people=2),
     L('ring_half_exhaust', 'Draw the other half off with its two dowels.', 'gland_ring_half_exhaust_side', [('exhaust', 500)], how='one', by='hoist', tool='slings', ride='gland_joint_dowel@ring', lays='ring half', people=2),
     L('ring_dowels', 'Draw the dowels out of the half ring, only when they are damaged.', 'gland_joint_dowel', [('fuel', None)], alone='ring half', at=lambda c: abs(c[:, 1]) > 310, tool='puller'),
     L('lip_ring', 'Stretch the rubber ring off the neck of the box and lift it over the head of the rod.', 'gland_lip_oring', [('up', 'past piston_rod')], rule=('stretch', 84)),
     L('floor_ring_up', 'Lift the hanging rubber ring over the neck of the box and the head of the rod.', 'gland_floor_oring', [('up', 'past piston_rod')], at=lambda c: c[:, 2] > 960, why='Crown and skirt are gone: the ring leaves whole.'),
     L('floor_ring_low', 'Stretch the lower rubber ring out of its groove and lift it over box and rod.', 'gland_floor_oring', [('up', 'past piston_rod')], rule=('stretch', 8), at=lambda c: c[:, 2] < 960, who=X+'7.4.1 step 2, p. 277'),
     L('box_nuts', 'Take the four nuts off the joint bolts of the box.', 'gland_joint_nut', [('off', 150)], tool='socket 36', who=X+'7.4.1 step 3, p. 277'),
     L('box_bolts', 'Draw the four joint bolts of the box out.', 'gland_joint_bolt', [('off', None)], who=X+'7.4.1 step 3, p. 277'),
     L('box_half_fuel', 'Push the half of the box on the fuel side away from the rod; the scraper rings stay on the rod, held by their springs.', 'gland_box_half_fuel_side', [('fuel', 500)], how='one', by='hoist', tool='slings', who=X+'7.4.1 steps 4 and 5, p. 277', people=2),
     L('box_half_exhaust', 'Push the other half away with its two dowels.', 'gland_box_half_exhaust_side', [('exhaust', 500)], how='one', by='hoist', tool='slings', ride='gland_joint_dowel@box', lays='box half', who=X+'7.4.1 steps 4 and 5, p. 277', people=2),
     L('box_dowels', 'Draw the dowels out of the half box, only when they are damaged.', 'gland_joint_dowel', [('fuel', None)], alone='box half', at=lambda c: abs(c[:, 1]) < 310, tool='puller')]
    G = X+'7.4.1 step 6, p. 277; hook for the springs: assembly tool 94233, p. 276'; near = lambda z, d: (lambda c: abs(c[:, 2]-z) < d)
    for n, (z, k) in enumerate(((1240, 'dirt'), (1211, 'seal'), (1171, 'seal'), (1132, 'seal'), (1092, 'seal'), (1049.2, 'oil'), (1021, 'oil'), (974.2, 'oil'), (946, 'oil'), (906, 'oil'))):
        w = f'ring set {n+1} from the top'; h = 'garter_spring'
        if k == 'seal': s += [L(f'gland_{n+1}_spring_up', f'Hold the segments of {w} on the rod and unhook the upper spring.', h, rule=('unhook', 6.5), at=near(z+20.8, 3), tool='hook 94233', who=G), L(f'gland_{n+1}_upper', f'Lift the three upper segments of {w} 12 mm off their pins and take them away from the rod.', 'seal_ring_upper_segment', [('up', 12), ('out', 150)], at=near(z+21, 6), who=G), L(f'gland_{n+1}_pins', f'Take the three pins out of the lower segments of {w}.', 'seal_segment_locating_pin', [('up', None)], at=near(z+14, 6), tool='tweezers', who=G),
              L(f'gland_{n+1}_spring_low', f'Hold the lower segments of {w} and unhook the lower spring.', h, rule=('unhook', 6.5), at=near(z+6.8, 3), tool='hook 94233', who=G), L(f'gland_{n+1}_lower', f'Take the three lower segments of {w} away from the rod.', 'seal_ring_lower_segment', [('out', 150)], at=near(z+7, 6), who=G)]
        else: s += [L(f'gland_{n+1}_spring', f'Hold the segments of {w} on the rod and unhook the spring.', h, rule=('unhook', 6.5), at=near(z+14, 3), tool='hook 94233', who=G), L(f'gland_{n+1}_segments', f'Take the four {"dirt" if k == "dirt" else "oil"} scraper segments of {w} away from the rod.', f'{k}_scraper_segment', [('out', 150)], at=near(z+14, 6), who=G)]
    return s+[
     L('circlip', 'Lay the rod down on two trestles; close the circlip under the seat of the oil tube and take it out of the foot.', 'tube_seat_circlip', [('down', 60)], rule=('squeeze', -2.6), tool='circlip pliers'),
     L('tube_seat', 'Draw the seat of the oil tube with its two rubber rings out of the foot.', 'oil_tube_seat', [('down', None)], how='one', ride='tube_seat_oring', lays='tube seat', tool='puller'),
     L('tube_seat_rings', 'Roll the two rubber rings off the seat.', 'tube_seat_oring', [('up', 'past oil_tube_seat')], alone='tube seat', rule=('stretch', 6)),
     L('oil_tube', 'Draw the oil tube with its five spacers out at the head of the rod.', 'oil_tube', [('up', 3800)], how='one', by='hoist', tool='slings', ride='oil_tube_spacer spacer_locking_screw', lays='oil tube', people=2),
     L('spacer_screws', 'Turn the locking screws of the spacers out.', 'spacer_locking_screw', [('out', None)], alone='oil tube', tool='screwdriver'),
     L('spacers', 'Slide the spacers off the upper end of the tube, the uppermost first.', 'oil_tube_spacer', [('up', 'past oil_tube')], alone='oil tube'),
     L('spigot_ring', 'Roll the rubber ring off the spigot under the foot.', 'rod_spigot_oring', [('down', 60)], rule=('stretch', 5)),
     L('foot_plugs', 'Screw the four plugs out of the threads in the sides of the foot.', 'foot_thread_plug', [('off', None)], tool='key 14'),
     L('plate_rivets', 'Only when the plate must be renewed: drive its four rivets out.', 'rod_number_plate_rivet', [('off', None)], tool='chisel'),
     L('plate', 'Take the number plate off.', 'rod_number_plate_#', [('exhaust', None)]),
     L('rod', 'The bare rod stays on its trestles.', 'piston_rod', ends=True)]
UNITS['piston'] = dict(lines=piston, step='piston_out', stand='stand 94350 on the platform: foot between the supports, gland box on the plates ('+X+'8.7.2, p. 539; stand: '+J+'J-23)')
# -------------------------------------------------------------------- cover with exhaust valve and water guide jacket. Heights in "at" are those of the engine
def cover():
    under = lambda c: (abs(c[:, 0]-388) < 3) & ((abs(c[:, 1]-450) < 3) | (abs(c[:, 1]-512) < 3))
    V = 'valve'; V2 = X+'7.9.2, p. 357'; rv = lambda c: c[:, 0] > 300; sv = lambda c: (c[:, 0] < -300) & (c[:, 1] < 0); r = lambda c: np.hypot(c[:, 0], c[:, 1])
    return [
     # the water guide jacket first: the cover hangs on the eye of the valve
     L('jacket_bolts', 'Take the 16 bolts of the water guide jacket out from below.', 'jacket_bolt_m16', [('off', None)], tool='socket 24', why='The cover can then be lifted off its jacket.', who=X+'7.5.1 step 21, p. 289', people=2),
     L('jacket', 'Lift the cover with the valve 200 mm; the jacket stays on its wooden support.', 'water_guide_jacket', [('down', 200)], how='one', by='crane', tool='94265', ride='guide_jacket_o_ring guide_jacket_face_ring', lays='jacket', who=X+'7.5.1 step 22, p. 289; device 94265: '+J+'J-15', people=3),
     L('jacket_face_ring', 'Take the rubber ring out of the upper face of the jacket.', 'guide_jacket_face_ring', [('up', None)], alone='jacket'),
     L('jacket_ring', 'Fold the large rubber ring out of the bore of the jacket.', 'guide_jacket_o_ring', [('up', 'past water_guide_jacket')], alone='jacket', rule=('fold', -7.5)),
     # valve off the cover
     L('cage_caps', 'Screw the caps off the four studs of the valve cage.', 'cage_stud_cap', [('off', None)], tool='tube 30'),
     L('cage_nuts', 'Stretch the studs with the two jacks, two opposite ones at a time, and turn the four nuts off.', 'cage_stud_nut', [('off', None)], tool='jack 94252', why='They hold the valve down in the cover.', who=X+'7.9.1 step 1.4, p. 353; jacks: '+J+'J-14', people=2),
     L('cage_washers', 'Lift the washers off the studs.', 'cage_stud_washer', [('up', None)]),
     L('foot_screws', 'Take out the two screws that were put back in the holes of the pipe feet.', 'cover.bolt_m12x30', [('off', None)], tool='socket 19', at=lambda c: c[:, 2] > 0),
     L('cock_guard', 'Take the guard off the indicator cock.', 'cock_guard', [('up', None)]),
     L('funnel', 'Take the drain funnel off.', 'drain_funnel', [('up', None)]),
     L('conduit_end', 'Lift the end of the cable conduit off the cover, with its union nut.', 'service_pipe_conduit_top', [('up', 260)], how='one', ride='edge_union_nut_22', lays='conduit'),
     L('conduit_nut', 'Slide the union nut off its lower end.', 'edge_union_nut_22', [('down', 60)], alone='conduit'),
     L('drain_pipe', 'Lift the end of the drain pipe of the cock off the cover, with its union nut.', 'service_pipe_cock_drain_top', [('up', 260)], how='one', ride='edge_union_nut_25', lays='drain pipe', why='Its union at the edge was undone before the cover was lifted.'),
     L('drain_pipe_nut', 'Slide the union nut off its lower end.', 'edge_union_nut_25', [('down', 60)], alone='drain pipe'),
     L('pilot_banjo', 'Screw the union of the pilot air pipe out of the top of the starting valve.', 'banjo_union', [('off', None)], tool='spanner', who=X+'7.7.1 (control air pipe first), p. 337; the union: ours', maybe=True),
     L('pilot_pipe', 'Lift the end of the pilot air pipe off the cover, with its union nut.', 'service_pipe_pilot_top', [('up', 260)], how='one', ride='edge_union_nut_20', lays='pilot pipe', who=X+'7.7.1 (control air pipe first), p. 337; the pipe: ours', maybe=True),
     L('pilot_pipe_nut', 'Slide the union nut off its lower end.', 'edge_union_nut_20', [('down', 60)], alone='pilot pipe', maybe=True),
     L('cock_wheel_nut', 'Turn the nut of the handwheel off.', 'cock_wheel_nut', [((0, -.6, .8), None)], tool='spanner of 19'),
     L('cock_wheel', 'Draw the handwheel off its spindle.', 'cock_handwheel', [((0, -.6, .8), 110)], why='The flange of the valve passes over it.'),
     L('valve_off', 'Hang the crane on the eye of the valve, lift the valve straight up out of the cover and let it down on its wooden support.', 'valve_cage', [('up', 700)], how='one', by='crane', tool='eye of the valve', lays=V, why='The cover is stripped without it.', who=X+'7.5.1 steps 25 to 27, p. 289; 7.9.1 steps 3.1 to 3.3, p. 353', people=3,
       ride='valve.actuator_# valve.actuator_cover valve.actuator_cylinder valve.actuator_liner valve.actuator_piston valve.actuator_piston_ring valve.air_cylinder_oring valve.air_piston_ring valve.air_spring_cylinder valve.air_spring_piston valve.cage_cover_seal valve.cap_m10_34 valve.cap_m12_46 valve.cap_m5_14 valve.clamp_foot_10_# valve.clamp_foot_12_# valve.clamp_half_10 valve.clamp_half_12 valve.core_hole_cover valve.core_hole_gasket valve.data_plate_#x# valve.drain_cock valve.guide_bush valve.guide_oil_pipe valve.hex_m12_190 valve.hex_m12_84 valve.hex_m14_32 valve.hex_m14_36 valve.hex_m16_82 valve.hex_m30_110 valve.hex_m8_16 valve.hex_m8_19 valve.nut_m8 valve.leak_oil_block valve.liner_clamp_ring valve.non_return_valve_cap valve.number_# valve.number_plate valve.number_plate_post valve.pipe_nipple_16 valve.rivet_5 valve.safety_valve_body valve.sealing_air_pipe valve.sealing_air_ring valve.seat_gasket valve.seat_oring valve.seat_ring valve.shut_off_lever valve.shut_off_spindle valve.sight_glass_oil valve.sight_glass_pane valve.sight_glass_ring valve.spindle_clamp_ring valve.spindle_clamp_screw valve.spindle_cone_half valve.spring_air_block valve.stem_chrome_layer valve.stem_seal valve.stem_seal_ring valve.stroke_sensor_body valve.stroke_target_cone valve.thermo_case_# valve.thermo_glass_# valve.thermo_pocket_# valve.valve_spindle valve.vane_wheel valve.vent_plug valve.water_outlet_gasket valve.water_outlet_neck valve.window_glass valve.window_ring'.replace('valve.actuator_# ', '')),
     L('water_pieces', 'Lift the two water transfer pieces with their rings out of the top of the cover.', 'water_transfer_piece', [('up', None)], ride='water_transfer_oring', lays='water pieces'),
     L('water_rings', 'Roll the two rubber rings off each piece.', 'water_transfer_oring', [('up', 60)], alone='water pieces', rule=('stretch', .5)),
     L('cage_studs', 'Only when one is damaged: screw the studs of the cage out of the cover.', 'cage_stud', [('off', None)], tool='two nuts 110'),
     # the cover, on its stand
     L('stud_washers', 'Lift the eight washers of the cover studs out of their seats.', 'stud_washer', [('up', None)]),
     L('eyes', 'Turn the two lifting eyes out with a bar.', 'cover_lifting_eye', [('off', None)], tool='bar'),
     L('eye_plug', 'Screw the plug out of the third thread.', 'lifting_hole_plug', [('off', None)], tool='key 24'),
     L('cover_dowel', 'Draw the dowel out, only when it is damaged.', 'cover_dowel', [('up', None)], tool='puller'),
     L('sensor', 'Screw the temperature sensor out.', 'cover_temperature_sensor', [('off', None)], tool='spanner 36@18'),
     L('pins', 'Pull the six pins of the insulation.', 'insulation_pin', [('off', None)], tool='pliers'),
     L('insulation', 'Draw the three lagging cassettes away from the flanks.', 'cover_insulation_front cover_insulation_side cover_insulation_side_2', [('out', 150)], by='hoist', people=2),
     L('blankets', 'Take the three blankets off the flanks.', 'insulation_blanket', [('out', 60)]),
     L('plate_screws', 'Take the four screws of the number plate out.', 'cover.screw_m8', [('off', None)], tool='key 6'),
     L('number', 'Take the number plate off.', 'cover.number_plate', [('off', None)], fused='cover.number_#'),
     L('data_rivets', 'Only when a data plate must be renewed: chisel its rivets off.', 'cover.rivet_5', [('off', None)], tool='chisel'),
     L('data_plates', 'Take the two data plates off.', 'cover.data_plate_120x60 cover.data_plate_120x80', [('off', None)]),
     L('flank_plugs', 'Screw the 25 plugs out of the drillings of the flanks to clean the bores.', 'flank_bore_plug', [('off', None)], tool='socket 34'),
     L('bore_plugs', 'Screw the 48 plugs out of the mouths of the cooling bores in the neck and clean the bores.', 'cooling_bore_plug', [('off', None)], tool='key 13', why='The jacket no longer covers them.'),
     L('bushes', 'Draw the three injector bushes out of their pockets, along the pocket.', 'injector_bush', [('off', None)], ride='injector_bush_ring', lays='bush', tool='puller'),
     L('bush_rings', 'Roll the rubber ring off each bush.', 'injector_bush_ring', [('back', 40)], alone='bush', rule=('stretch', 3.4)),
     # starting valve
     L('sv_nuts', 'Take the four nuts of the starting valve off.', 'nut_m24', [('off', None)], tool='ring 36 + long pliers', who=X+'7.7.1 step 4, p. 337'),
     L('sv_washers', 'Take their washers off.', 'washer_m24', [('off', None)], tool='long pliers'),
     L('sv_off', 'Draw the starting valve out along its own axis.', 'starting_valve_body', [('off', 750)], how='one', by='hoist', tool='slings', ride='starting_valve_spindle starting_valve_guide starting_valve_spring starting_valve_spring_plate starting_valve_piston starting_valve_piston_ring starting_valve_locknut starting_valve_top cover.bolt_m8x35@starting', lays='starting valve', who=X+'7.7.1 step 5, p. 337', people=2),
     L('sv_gasket', 'Lift the copper ring out of its seat.', 'starting_valve_seal_ring', [('off', None)], who=X+'7.7.1 step 6, p. 337'),
     L('sv_studs', 'Only when one is damaged: screw the four studs out.', 'stud_m24', [('off', None)], tool='two nuts 36'),
     L('sv_screws', 'In the vice: take the six screws of the top out.', 'cover.bolt_m8x35', [('off', None)], at=sv, alone='starting valve', tool='socket 13', who=X+'7.7.2 step 2, p. 341'),
     L('sv_top', 'Lift the top off.', 'starting_valve_top', [('off', None)], alone='starting valve', who=X+'7.7.2 step 3, p. 341'),
     L('sv_locknut', 'Hold the disc and turn the nut off the spindle.', 'starting_valve_locknut', [('off', None)], alone='starting valve', tool='key ring 38', who=X+'7.7.2 step 4, p. 341'),
     L('sv_piston', 'Draw the piston with its ring off the spindle.', 'starting_valve_piston', [('off', None)], ride='starting_valve_piston_ring', alone='starting valve', lays='starting piston', who=X+'7.7.2 step 5, p. 341'),
     L('sv_ring', 'Open the piston ring at its gap and take it off.', 'starting_valve_piston_ring', [('off', 40)], alone='starting piston', rule=('spread', 2.4)),
     L('sv_plate', 'Take the spring plate out.', 'starting_valve_spring_plate', [('off', 'past starting_valve_spindle')], alone='starting valve'),
     L('sv_spring', 'Take the spring out.', 'starting_valve_spring', [('off', 'past starting_valve_spindle')], alone='starting valve', who=X+'7.7.2 step 6, p. 341'),
     L('sv_spindle', 'Draw the spindle out at the seat.', 'starting_valve_spindle', [('back', None)], alone='starting valve', who=X+'7.7.2 step 7, p. 341'),
     L('sv_guide', 'Draw the guide out upwards.', 'starting_valve_guide', [('off', 340)], alone='starting valve', tool='puller'),
     # relief valve
     L('rv_nuts', 'Take the four nuts of the relief valve off.', 'cover.nut_m20', [('off', None)], tool='socket 30', who=X+'7.8.1 step 3 (two screws there), p. 349'),
     L('rv_washers', 'Take their washers off.', 'washer_m20', [('off', None)], tool='long pliers'),
     L('rv_off', 'Draw the relief valve out along its own axis.', 'relief_valve_body', [('off', 520)], how='one', ride='relief_valve_disc relief_valve_guard relief_valve_spring relief_spring_plate relief_adjusting_screw relief_locknut relief_seal_cap seal_wire lead_seal cover.bolt_m8x22@relief', lays='relief valve', who=X+'7.8.1 step 4, p. 349'),
     L('rv_studs', 'Only when one is damaged: screw the four studs out.', 'cover.stud_m20', [('off', None)], tool='two nuts 30'),
     L('rv_seal', 'Cut the seal wire and take lead and wire away.', 'seal_wire lead_seal', rule=('cut', 0), alone='relief valve', tool='pliers', why='A new seal is set after the valve has been set on the test bench 94272.', who='ours; test bench: '+J+'J-16'),
     L('rv_cap', 'Screw the seal cap off.', 'relief_seal_cap', [('off', None)], alone='relief valve', tool='strap'),
     L('rv_locknut', 'Loosen the locknut and turn it off.', 'relief_locknut', [('off', None)], alone='relief valve', tool='socket 41'),
     L('rv_screw', 'Turn the setting screw back until the spring is slack, then out.', 'relief_adjusting_screw', [('off', None)], alone='relief valve', tool='socket 24', why='The spring must be slack before the guard is opened.'),
     L('rv_guard_screws', 'Take the six screws of the guard out.', 'cover.bolt_m8x22', [('off', None)], at=rv, alone='relief valve', tool='socket 13'),
     L('rv_guard', 'Lift the guard off.', 'relief_valve_guard', [('off', 'past relief_valve_disc')], alone='relief valve'),
     L('rv_plate_up', 'Take the upper spring plate off.', 'relief_spring_plate', [('off', 'past relief_valve_disc')], at=lambda c: c[:, 2] > 9270, alone='relief valve'),
     L('rv_spring', 'Take the spring off.', 'relief_valve_spring', [('off', 'past relief_valve_disc')], alone='relief valve'),
     L('rv_plate_low', 'Take the lower spring plate off.', 'relief_spring_plate', [('off', 'past relief_valve_disc')], at=lambda c: c[:, 2] < 9270, alone='relief valve'),
     L('rv_disc', 'Draw the valve disc out of its body.', 'relief_valve_disc', [('off', None)], alone='relief valve'),
     # indicator cock
     L('cock_chain', 'Unhook the chain of the cap.', 'cock_cap_chain', [('up', None)]),
     L('cock_cap', 'Screw the cap off the outlet.', 'cock_outlet_cap', [('off', None)]),
     L('cock_gland', 'Screw the gland nut off along the spindle.', 'cock_gland_nut', [((0, -.6, .8), 110)], tool='spanner of 40'),
     L('cock_spindle', 'Draw the spindle out.', 'cock_spindle', [((0, -.6, .8), None)]),
     L('cock', 'Screw the cock off its adapter.', 'indicator_cock', [('up', None)], tool='pipe spanner'),
     L('cock_adapter', 'Screw the adapter out of the cover.', 'cock_adapter', [('up', None)], tool='spanner 60@27'),
     # water outlet
     L('outlet_shaft', 'Draw the shaft of the butterfly valve out.', 'outlet_valve_shaft', [('up', None)]),
     L('outlet_disc', 'Take the disc out.', 'outlet_valve_disc', [('exhaust', None)]),
     L('outlet_body', 'Take the body of the butterfly valve with its rubber liner off the elbow.', 'outlet_valve_body', [('exhaust', 100)], how='one', ride='outlet_valve_liner', lays='butterfly', who=X+'7.5.1 step 6 (water pipe first), p. 288; ours'),
     L('outlet_liner', 'Press the rubber liner out of the body.', 'outlet_valve_liner', [('exhaust', None)], alone='butterfly'),
     L('elbow_bolt_free', 'Take the bolt nearer the free end of the engine, one of two under the bend of the elbow out: up out of the flange, then aside.', 'bolt_m16_in_cover', [('up', 66), ('free', 120)], at=lambda c: under(c) & (c[:, 1] < 480), tool='spanner 24'),
     L('elbow_bolt_driving', 'Take the other of the two bolts under the bend of the elbow out: up out of the flange, then aside.', 'bolt_m16_in_cover', [('up', 66), ('driving', 120)], at=lambda c: under(c) & (c[:, 1] > 480), tool='spanner 24'),
     L('elbow_bolts', 'Take the other six bolts of the elbow out.', 'bolt_m16_in_cover', [('off', None)], at=lambda c: ~under(c), tool='socket 24'),
     L('elbow', 'Lift the elbow off the cover.', 'cover_water_elbow', [('up', None)]),
     L('elbow_gasket', 'Take its gasket off.', 'elbow_gasket', [('up', None)]),
     L('cover', 'The bare cover stays on its stand.', 'cylinder_cover', fused='stamp_#', ends=True)]+[dict(l, alone=l['alone'] or V) for l in valve()]
def valve():
    V2 = X+'7.9.2, p. 357'; V3 = X+'7.9.2, p. 358'; P2 = 'ours; the pipes come off first: '+X+'7.9.1 step 1.2, p. 353'; outer = lambda c: np.hypot(c[:, 0], c[:, 1]) > np.where(c[:, 0] < -300, 432, 430)
    return [
     # what is fixed on the outside
     L('v_clamp_nuts', 'Hold the four bolts of the two pipe clamps and take their nuts off.', 'valve.nut_m8', [('off', None)], tool='socket 13 + long pliers', who=P2),
     L('v_clamp_bolts', 'Take the four bolts of the two pipe clamps out.', 'hex_m8_19', [('off', None)], tool='socket 13 + long pliers', who=P2),
     L('v_clamp_out', 'Take the outer half of each clamp off.', 'clamp_half_10 clamp_half_12', [('out', 60)], at=lambda c: outer_half(c), who=P2),
     L('v_pipes', 'Undo the unions and draw the sealing-air pipe and the oil pipe of the guide outwards out of them.', 'sealing_air_pipe guide_oil_pipe', [('out', 120)], tool='two spanners 27 and 30', who=P2),
     L('v_clamp_in', 'Take the inner halves off.', 'clamp_half_10 clamp_half_12', [('out', 60)], at=lambda c: ~outer_half(c), who=P2),
     L('v_clamp_feet', 'Take the feet of the clamps off.', 'clamp_foot_10_# clamp_foot_12_#', [('out', 60)], who=P2),
     L('v_nipples', 'Screw the four unions out.', 'pipe_nipple_16', [('off', None)], tool='tube 27', who=P2),
     L('v_sensor', 'Screw the stroke sensor out along its slant and lay it in a soft box.', 'stroke_sensor_body', [('off', None)], tool='spanner 60@22', who=X+'7.9.2 step 1.6, p. 357'),
     L('v_glass_screws', 'Take the six small screws of the sight glass out.', 'cap_m5_14', [('off', None)], tool='key 4'),
     L('v_glass_ring', 'Take the ring of the sight glass off.', 'sight_glass_ring', [('off', None)]),
     L('v_glass', 'Take the glass out.', 'sight_glass_pane', [('off', None)]),
     L('v_block_screws', 'Take the eight screws of the spring-air block and the leak-oil block out.', 'cap_m12_46', [('off', None)], tool='key 10'),
     L('v_leak_block', 'Take the leak-oil block off and pour it empty.', 'leak_oil_block', [('off', None)], fused='sight_glass_oil'),
     L('v_air_block', 'Take the spring-air block off.', 'spring_air_block', [('off', 120)], how='one', ride='non_return_valve_cap shut_off_spindle shut_off_lever', lays='air block'),
     L('v_nrv', 'Screw the cap of the non-return valve out of the block.', 'non_return_valve_cap', [('off', None)], alone='air block', tool='socket 30', who=X+'7.9.8 step 7, p. 377 (check of that valve)'),
     L('v_lever', 'Draw the lever off the shut-off spindle.', 'shut_off_lever', [('off', None)], alone='air block'),
     L('v_shut_off', 'Screw the shut-off spindle out.', 'shut_off_spindle', [('off', None)], alone='air block', tool='spanner 22@12'),
     L('v_window_screws', 'Take the six screws of the window out.', 'cap_m10_34', [('off', None)], tool='key 8'),
     L('v_window', 'Take the ring of the window off.', 'window_ring', [('off', None)]),
     L('v_window_glass', 'Take the glass out.', 'window_glass', [('off', None)]),
     L('v_number_screws', 'Take the four screws of the number plate out.', 'hex_m8_16', [('off', None)], tool='socket 13'),
     L('v_number', 'Take the number plate off.', 'valve.number_plate', [('off', None)], fused='valve.number_#'),
     L('v_posts', 'Take the two posts of the plate off.', 'number_plate_post', [('off', None)]),
     L('v_rivets', 'Only when a data plate must be renewed: chisel its rivets off.', 'valve.rivet_5', [('off', None)], tool='chisel'),
     L('v_plates', 'Take the three data plates off.', 'data_plate_64x40 data_plate_80x60 data_plate_90x60', [('off', None)]),
     L('v_safety', 'Screw the safety valve of the spring air out.', 'safety_valve_body', [('off', None)], tool='spanner 38@18'),
     L('v_cocks', 'Screw the two drain cocks out.', 'drain_cock', [('off', None)], tool='spanner 26@14'),
     L('v_thermo_case', 'Unscrew the thermometer from its pocket and draw it out.', 'valve.thermo_case_#', [('off', 150)], ride='valve.thermo_glass_#', lays='thermometer'),
     L('v_thermo', 'Slide the glass out of its case.', 'valve.thermo_glass_#', [('up', None)], alone='thermometer'),
     L('v_thermo_pocket', 'Screw the pocket out of the cage.', 'valve.thermo_pocket_#', [('off', None)], tool='spanner 30@28'),
     # the drive
     L('v_plug', 'Screw the plug out of the top and the lifting eye in.', 'vent_plug', [('off', None)], tool='key 19'),
     L('v_damper', 'Screw the damper out of the top of the housing.', 'actuator_cover', [('off', None)], tool='pin spanner', who='ours; the sister takes hers out to set it: '+X+'7.9.8 step 4.1, p. 375'),
     L('v_housing_bolts', 'Take the ten bolts of the housing out.', 'hex_m30_110', [('off', None)], tool='short socket 46', who=X+'7.9.2 step 1.2, p. 357'),
     L('v_housing', 'Lift the housing of the drive straight up over the target cone and lay it down on its side.', 'actuator_cylinder', [('up', 900)], how='one', by='crane', tool='chain 94019B', ride='actuator_liner actuator_piston actuator_piston_ring liner_clamp_ring hex_m12_190', lays='housing', who=X+'7.9.2 step 1.3, p. 357', people=2),
     L('v_liner_bolts', 'Take the eight long bolts of the clamp ring out.', 'hex_m12_190', [('off', None)], alone='housing', tool='socket 19'),
     L('v_liner_clamp', 'Draw the clamp ring out of the housing and hold the piston back.', 'liner_clamp_ring', [('down', None)], alone='housing', people=1),
     L('v_piston', 'Let the piston of the drive slide out of its liner.', 'actuator_piston', [('down', 700)], ride='actuator_piston_ring', alone='housing', lays='drive piston'),
     L('v_piston_rings', 'Take the two rings off the piston, the upper one first.', 'actuator_piston_ring', [('up', 'past actuator_piston')], alone='drive piston', rule=('spread', 3.9)),
     L('v_liner', 'Draw the liner out of the housing.', 'actuator_liner', [('down', None)], alone='housing', by='hoist', tool='puller', people=2),
     # air spring and spindle
     L('v_target', 'Lift the target cone of the stroke sensor off the end of the spindle.', 'stroke_target_cone', [('up', 520)]),
     L('v_spring_bolts', 'Take the eight bolts of the air cylinder out.', 'hex_m16_82', [('off', None)], tool='socket 24', who=X+'7.9.2 step 1.8, p. 357'),
     L('v_spring_cylinder', 'Lift the air cylinder up over its piston.', 'air_spring_cylinder', [('up', 400)], how='one', by='crane', tool='chain 94019B', ride='air_cylinder_oring', lays='air cylinder', who=X+'7.9.2 steps 1.9 to 1.12, p. 357', people=2),
     L('v_cylinder_ring', 'Take the rubber ring out of the foot of the air cylinder.', 'air_cylinder_oring', [('down', None)], alone='air cylinder', who=X+'7.9.2 step 1.7, p. 357'),
     L('v_clamp_screws', 'Take the six screws of the clamp ring on the air piston out.', 'spindle_clamp_screw', [('off', None)], tool='socket 24'),
     L('v_clamp_ring', 'Lift the clamp ring off the split cone.', 'spindle_clamp_ring', [('up', 'past valve_spindle')]),
     L('v_piston_down', 'Press the air piston 70 mm down the stem.', 'air_spring_piston', [('down', 70)], how='one', by='hoist', tool='thrust pin 94259', ride='air_piston_ring', park=True, why='The split cone comes free only when the piston no longer presses on it.', who=X+'7.9.2 step 2.2, p. 357; tool: '+J+'J-14 says only that it is for the valve'),
     L('v_cones', 'Take the two halves of the split cone out of the groove of the stem.', 'spindle_cone_half', [('out', 120)], who=X+'7.9.2 step 2.2, p. 357'),
     L('v_air_piston', 'Lift the air piston off the stem.', 'air_spring_piston', [('up', 'past valve_spindle')], how='one', by='hoist', tool='slings', ride='air_piston_ring', lays='air piston', who=X+'7.9.2 step 2.3, p. 357', people=2),
     L('v_air_rings', 'Open the two rings of the air piston at their gap and take them off, the upper one first.', 'air_piston_ring', [('up', 'past air_spring_piston')], alone='air piston', rule=('spread', 7.6)),
     L('v_cage_off', 'Set the disc of the spindle on wood and lift the cage up off the spindle; the spindle does not move.', 'valve_cage', [('up', 1900)], how='one', by='crane', tool='chain 94019B', ride='valve.hex_m12_84 stem_seal_ring stem_seal sealing_air_ring guide_bush seat_ring seat_oring seat_gasket cage_cover_seal valve.hex_m14_36 water_outlet_neck water_outlet_gasket valve.hex_m14_32 core_hole_cover core_hole_gasket', lays='cage', who=X+'7.9.2 steps 2.5 to 2.9, p. 357', people=3),
     L('v_vane', 'Only when it must be renewed: warm the vane wheel and draw it off over the stem.', 'vane_wheel', [('up', 'past valve_spindle')], tool='puller', by='hand'),
     L('v_spindle', 'The bare spindle stays standing on its disc.', 'valve_spindle', fused='stem_chrome_layer', ends=True),
     # the cage
     L('v_seal_bolts', 'Take the eight bolts of the stem gland out.', 'hex_m12_84', [('off', None)], alone='cage', tool='socket 19', who=X+'7.9.2 step 3.1, p. 358'),
     L('v_seal_ring', 'Lift the gland of the stem out.', 'stem_seal_ring', [('up', None)], how='one', ride='stem_seal', alone='cage', lays='gland', who=X+'7.9.2 step 3.2, p. 358'),
     L('v_seal', 'Fold the stem seal out of the gland.', 'stem_seal', [('up', 'past stem_seal_ring')], alone='gland', rule=('fold', -16), who=X+'7.9.2 step 3.3, p. 358'),
     L('v_air_ring', 'Lift the ring for the sealing air out.', 'sealing_air_ring', [('up', 100)], alone='cage', tool='hook'),
     L('v_bush', 'Press the guide bush up with the two jack screws and lift it out.', 'guide_bush', [('up', 450)], alone='cage', tool='jack screws 94263', who=X+'7.9.2 steps 3.4 to 3.6, p. 358; screws M16 x 150: '+J+'J-15'),
     L('v_neck_bolts', 'Take the six bolts of the water neck out.', 'hex_m14_36', [('off', None)], alone='cage', tool='socket 22'),
     L('v_neck', 'Take the water neck off.', 'water_outlet_neck', [('off', None)], alone='cage'),
     L('v_neck_gasket', 'Take its gasket off.', 'water_outlet_gasket', [('off', None)], alone='cage'),
     L('v_core_bolts', 'Take the 18 bolts of the three core-hole covers out.', 'hex_m14_32', [('off', None)], alone='cage', tool='socket 22'),
     L('v_core_covers', 'Take the three covers off and look into the water space.', 'core_hole_cover', [('off', None)], alone='cage'),
     L('v_core_gaskets', 'Take their gaskets off.', 'core_hole_gasket', [('off', None)], alone='cage'),
     L('v_cage_seal', 'Turn the cage over in the rotation device and take the rubber ring out of the face of its flange.', 'cage_cover_seal', [('down', 1300)], alone='cage', by='hand', tool='hook', who=X+'7.9.1 step 3.4, p. 354; device 94290: '+J+'J-17'),
     L('v_seat_ring', 'Stretch the rubber ring out of the groove of the seat and draw it off.', 'seat_oring', [('down', 130)], alone='cage', rule=('stretch', 7), who=X+'7.9.1 step 3.4, p. 354'),
     L('v_seat', 'Draw the seat out of the cage with the extracting device.', 'seat_ring', [('down', 250)], how='one', by='crane', tool='device 94261', alone='cage', who=X+'7.9.3 steps 2 to 6, p. 361; device: '+J+'J-14', people=2),
     L('v_seat_gasket', 'Take the copper ring from between seat and cage.', 'seat_gasket', [('down', None)], alone='cage'),
     L('v_cage_bare', 'The bare cage stays in the rotation device.', 'valve_cage', alone='cage', ends=True)]
def outer_half(c):
    """of the two halves of a pipe clamp the one farther from the axis"""
    r = np.hypot(c[:, 0], c[:, 1]); g = c[:, 1] > 0; o = np.zeros(len(c), bool)
    for q in (g, ~g): w = np.flatnonzero(q); o[w[r[w] > r[w].mean()]] = True
    return o
UNITS['cover'] = dict(lines=cover, step='cover_off', stand='wooden support beside the engine; the crane holds cover and valve on the eye of the valve ('+X+'7.5.1, p. 289)')
# -------------------------------------------------------------------- expansion piece, and liner
def bellows():
    return [
     L('b_cage_gasket', 'Set the expansion piece down on wood and take the gasket off its lower flange.', 'cage_flange_gasket', [('back', None)], who='ours; new gaskets: '+X+'7.9.1 step 2.7, p. 353'),
     L('b_gasket', 'Take the gasket off its upper flange.', 'exhaust_gasket', [('off', None)]),
     L('b_body', 'The two flanges, the three plies and the gas sleeve are welded to one piece: look at the plies, it goes back whole or is renewed whole.', 'bellows_flange', fused='bellows_flange_outer bellows_liner_sleeve bellows_ply_# cage_flange_bolt', ends=True, why='The 24 bolts of the lower flange are not welded but cannot leave it: the bellows stands behind their heads. They stay hanging in it.')]
UNITS['expansion piece'] = dict(lines=bellows, step='expansion_piece', stand='two timbers on the platform; it keeps the slope of the engine here')
def liner():
    W = X+'7.1.2 steps 16 to 19, p. 213'
    return [
     L('l_rings', 'While the liner still hangs on the crane: stretch the three rubber rings out of their grooves, the lowest first, and roll them down off its foot.', 'liner_o_ring', [('down', 1140)], rule=('stretch', 8), why='Standing on its foot the liner lets no ring off: the collar above is wider.', who=W, people=2),
     L('l_springs', 'Pull the five springs of the bandage and unhook them from their eyes.', 'bandage_spring', [('exhaust', 60)], tool='hook', why='They hold sheet and mat round the liner.', who=W),
     L('l_sheet', 'Open the sheet at its slot, two people, until it passes the liner, and draw it off sideways.', 'bandage_sheet', [('fuel', 1400)], rule=('wrap', 215), who=W, people=2),
     L('l_mat', 'Open the fibre mat at its slot and draw it off the same way.', 'insulating_bandage', [('fuel', 1400)], rule=('wrap', 215), who=W, people=2),
     L('l_throttles', 'Screw the 48 throttles out of the mouths of the cooling bores and clean the bores.', 'cooling_bore_throttle', [('off', None)], tool='tube 17'),
     L('l_liner', 'The bare liner stays upright on its foot.', 'cylinder_liner', ends=True)]
UNITS['liner'] = dict(lines=liner, step='liner_out', stand='hanging on device 94201 ('+J+'J-12) for the first line, then upright on timbers')
PLACE = dict(ring=lambda c: abs(c[:, 1]) > 310, box=lambda c: abs(c[:, 1]) < 310, starting=lambda c: (c[:, 0] < -300) & (c[:, 1] < 0), relief=lambda c: c[:, 0] > 300)          # ride 'KIND@ring': only the pieces that lie there
# ==================================================================== one unit on its stand
def rx(k): return re.compile(('^' if '.' in k else r'^\w+\.')+re.escape(k).replace('\\#', r'\d+')+r'(_h\d+)?$')          # KIND or subsystem.KIND; _h2: the same part with other holes
class Bench:
    def __init__(s, E, idx, name, cyl, lines=None):
        s.E = E; s.idx = np.array(sorted(int(i) for i in idx)); s.name = name; s.cyl = cyl; s.y = CYL[cyl-1]; s.keep = E.T[s.idx].copy(); s.lines = lines or UNITS[name]['lines'](); s.kn = np.array([E.name[k].split('.')[1] for k in E.k], object); s.fn = np.array(E.name, object)[E.k]; s.F = s; s.t = 0; s.z0 = 0.
        s.here = np.zeros(E.n, bool); s.here[s.idx] = True; s.group = np.full(E.n, None, object); s.absent = [l['id'] for l in s.lines if l['maybe'] and not len(s.find(l['pick']))]; s.lines = [l for l in s.lines if l['id'] not in s.absent]; s.squeezed = set(); s.thin = False; s.sense()
    def stand(s):
        """the unit as it stands on its bench: the gland box lies on the plates of the stand, not where it was in the engine"""
        E = s.E
        if s.name == 'piston':
            rod = s.idx[s.kn[s.idx] == 'piston_rod'][0]; s.z0 = float(E.T[rod][2, 3]); g = [i for i in s.idx if re.match(r'gland_|garter|seal_|oil_scraper|dirt_', s.kn[i])]; E.T[g, 2, 3] += s.z0+760-4676
        else: s.z0 = 0.
        E.boxes(s.idx)
    def back(s): s.E.T[s.idx] = s.keep; s.E.boxes(s.idx)
    def local(s, i): i = np.asarray(i, int); return s.E.c[i]-np.array([0, s.y, s.z0])
    def find(s, kinds, at=None, among=None):
        among = s.idx if among is None else among; out = []
        for q in kinds:
            k, _, p = q.partition('@'); w = among[[bool(rx(k).match(n)) for n in s.fn[among]]] if len(among) else among
            if p: w = w[PLACE[p](s.local(w))]
            out.append(w)
        w = np.unique(np.concatenate(out)) if out else np.empty(0, int)
        return w[at(s.local(w))] if at is not None and len(w) else w
    def sense(s):
        """every piece in exactly one line that takes it away; every kind named exists"""
        s.stand(); n = collections.Counter(); bad = []; s.who = {}
        for l in s.lines:
            w = s.find(l['pick'], l['at']); l['_w'] = w; f = s.find(l['fused']); r = s.find(l['ride'])
            for q in l['pick']+l['fused']+l['ride']:
                if not len(s.find([q])): bad.append(f"line {l['id']}: no `{q}` in this unit")
            if not len(w) and l['pick']: bad.append(f"line {l['id']} names no piece")
            if l['park'] or l['lays'] and any(m is not l and not m['park'] and np.isin(w, s.find(m['pick'], m['at'])).any() for m in s.lines): f = f[:0]; w = w[:0]
            for i in [*w, *f]: n[int(i)] += 1; s.who.setdefault(int(i), []).append(l['id'])
        for i in s.idx:
            if n[int(i)] != 1: bad.append(f"{s.E.id(i)}: "+('no line takes it away' if not n[int(i)] else f"{n[int(i)]} lines take it away: {', '.join(s.who[int(i)])}"))
        s.back()
        if bad: raise SystemExit(f'ERROR: {s.name}: {len(bad)} faults in the lines; nothing was judged.\n  '+'\n  '.join(bad[:60]))
    # ---------------------------------------------------------------- geometry
    def near(s, lo, hi, t=0): E = s.E; J = np.flatnonzero(s.there); return J[((E.lo[J] < hi-.2) & (E.hi[J] > lo+.2)).all(1)]
    def kg(s, w): return float(sum(s.E.vol[s.E.k[i]]*RHO.get(s.E.mat[s.E.k[i]], 7850)*1e-9 for i in w))
    def way(s, l, b):
        """legs of one body: directions made numbers, lengths worked out"""
        E = s.E; i = int(b[0]); A = E.T[i][:3, :3]; out = []; off = np.zeros(3); lo, hi = E.lo[i], E.hi[i]
        for d, L_ in l['way']:
            if isinstance(d, tuple): u = np.array(d, float)
            elif d in AX: u = np.array(AX[d], float)
            elif d in ('off', 'back'): u = A[:, 2]*(1 if d == 'off' else -1)
            else:
                m = re.match(r'(out|in)([+-]\d+)?$', d); c = (E.V[E.k[i]]@A.T+E.T[i][:3, 3]).mean(0)-np.array([0, s.y, 0]); u = np.array([c[0], c[1], 0]); u /= np.linalg.norm(u); q = np.radians(float(m.group(2) or 0)); u = np.array([u[0]*np.cos(q)-u[1]*np.sin(q), u[0]*np.sin(q)+u[1]*np.cos(q), 0])*(1 if m.group(1) == 'out' else -1)
            u = u/np.linalg.norm(u)
            if isinstance(L_, str): h = s.find([L_.split()[1]], among=np.flatnonzero(s.there)); L_ = float(E.hi[h][:, 2].max()-lo[2]-off[2]+10)*np.sign(u[2])
            elif L_ is None:
                w = 2*float(np.abs(u@A)@E.h[E.k[i]]); mid = float(u@E.c[i])-w/2; J = s.near(lo, hi); J = J[(J != i) & ~np.isin(J, b)]; J = J[[bool(re.search(r'stud|bolt|dowel|screw|hex_|tie_bar|(^|_)cap_m', q)) for q in s.kn[J]]] if len(J) else J
                if len(J): par = np.abs(E.T[J][:, :3, 2]@u) > .99; J = J[par]
                far = (E.c[J]@u+(np.abs(np.einsum('nij,i->nj', E.T[J][:, :3, :3], u))*E.h[E.k[J]]).sum(1)).max()-mid if len(J) else 0; L_ = float(np.ceil(max(w, far)+30))
            out.append((*np.round(u, 6).tolist(), float(round(L_, 1)))); off = off+u*L_
        return out
    def thread(s, i, d):
        """(piece, how deep it may bite, how far the thread holds) of the ONE piece that this one is screwed into: it stands on the same line, the two share the thread where they sit, and the way goes along it. Else None"""
        E = s.E; a = E.allow_k[E.k[i]]; T = E.T[i]; z = T[:3, 2]
        if not a or abs(z@d) < .999: return None
        J = s.near(E.lo[i], E.hi[i]); J = J[J != i]; ask = lambda j, u: E.ask([(i, int(j), tuple(d), .01, 0.)])[0][0] if not u else s.at(i, d*u, lambda: E.ask([(i, int(j), tuple(d), .01, 0.)])[0][0]); W = [(ask(j, 0), j) for j in J if not E.soft[E.k[j]]]; W = [q for q in W if q[0] > 0]
        if not W: return None
        j = int(max(W)[1]); lo, hi = 0., float(2*np.abs(d@T[:3, :3])@E.h[E.k[i]])+1          # the length over which they share it, halved until it is known to 0.2 mm
        while hi-lo > .2: m = (lo+hi)/2; lo, hi = (m, hi) if ask(j, m) > 0 else (lo, m)
        return j, a, hi
    def at(s, i, u, f):
        """f() with the piece i shifted by u"""
        E = s.E; keep = E.T[i, :3, 3].copy(); E.T[i, :3, 3] += u; E.boxes(np.array([i])); q = f(); E.T[i, :3, 3] = keep; E.boxes(np.array([i])); return q
    def hits(s, b, legs, shape=None, back=False):
        """[(mover, blocker, leg, width, depth, place)] on these legs, against all that stands here; back: from the end of the way to the seat. The pieces stand on their seats"""
        E = s.E; b = np.asarray(b, int); J = s.there.copy(); J[b] = False; J = np.flatnonzero(J); out = []; th = s.thread(int(b[0]), np.array(legs[0][:3])) if shape is None and len(legs) and s.there[b[0]] else None
        if th and th[0] in b: th = None
        for i in map(int, b):
            u = np.zeros(3); V = E.V[E.k[i]] if shape is None else np.ascontiguousarray(shape)
            for n, (x, y, z, L_) in enumerate(legs):
                d = np.array((x, y, z), float); P = V@E.T[i][:3, :3].T+E.T[i][:3, 3]+u; lo, hi = P.min(0)+np.minimum(0, d*L_), P.max(0)+np.maximum(0, d*L_)
                for j in map(int, J[((E.lo[J] < hi) & (E.hi[J] > lo)).all(1)]):
                    G = [(0., L_, 0.)]
                    if th and i == b[0] and n == 0 and j == th[0]: e = min(th[2], L_); G = [(0., e, th[1])]+([(e, L_-e, 0.)] if L_-e > .01 else [])          # in its own thread it may bite, as long as the thread holds, and not after
                    for g, l, al in G:
                        w, e = (u+d*(g+l), -d) if back else (u+d*g, d)
                        if shape is None: q = s.at(i, w, lambda: E.ask([(i, j, tuple(e), l, al)])[0]); q = (q[0], q[1], E.T[i][:3, :3]@np.array(q[2:5])+E.T[i][:3, 3]+w)
                        else: T = E.T[i].copy(); T[:3, 3] += w; q = sweep.hit(V, E.F[E.k[i]], T, E.V[E.k[j]], E.F[E.k[j]], E.T[j], e, l)
                        if q[0] > 0: out.append((i, j, n, float(q[0]), float(q[1]), np.asarray(q[2]).round().astype(int).tolist()))
                u = u+d*L_
        return s.firm(out)
    def firm(s, H):
        """without the bites that are only the squeeze of a rubber ring: up to a quarter of its cord, across the way or along it. They are counted. Lagging, hose, cable and gasket do not give way: what they stop is blocked"""
        E = s.E; out = []
        for q in H:
            c = min([2*E.h[E.k[i]].min() for i in q[:2] if E.mat[E.k[i]] == 'rubber'], default=0)
            if c and min(q[3], q[4]) <= .25*c+.3: s.squeezed.add(q[:2])
            else: out.append(q)
        return out
    def loose(s, b, legs, shape):
        """at the end of its way: free for 30 mm to one side, and the sides that are free"""
        E = s.E; keep = E.T[b].copy(); E.T[b, :3, 3] += sum((np.array(l[:3])*l[3] for l in legs), np.zeros(3)); E.boxes(b); ok = None
        for q in range(8):
            u = np.array(legs[-1][:3]); f = sweep.basis(u)[:2]; d = f[0]*np.cos(q*np.pi/4)+f[1]*np.sin(q*np.pi/4)
            if not s.hits(b, [(*d, 30.)], shape): ok = d; break
        fist = ok is not None and s.fist(b, np.array(legs[-1][:3]), s.thin); E.T[b] = keep; E.boxes(b); return ok is not None, fist
    def fist(s, b, u, thin=False):
        """room for a hand that holds the piece: 90 across, 120 long, from ahead of it, from above or from a side; tweezers or long pliers: 16 across, 150 long"""
        E = s.E; lo, hi = E.lo[b].min(0), E.hi[b].max(0); c, h = (lo+hi)/2, (hi-lo)/2
        for d in [u, np.array([0, 0, 1.])]+[np.array([np.cos(q*np.pi/4), np.sin(q*np.pi/4), 0]) for q in range(8)]:
            R = sweep.basis(d); T = np.eye(4); T[:3, :3] = np.stack([R[0], np.cross(d, R[0]), d], 1); e = min(h[k]/abs(d[k]) for k in range(3) if abs(d[k]) > 1e-6); T[:3, 3] = c+d*e; V, F = prove.cylinder(*((8, 1, 150) if thin else (FIST[0]/2, 1, FIST[1])), 24)
            if not s.stick(b, V, F, T, d, 0.): return True
        return False
    def stick(s, b, V, F, T, d, L_, skip=()):
        E = s.E; P = V@T[:3, :3].T+T[:3, 3]; lo, hi = P.min(0)+np.minimum(0, d*L_), P.max(0)+np.maximum(0, d*L_); J = s.near(lo, hi); J = J[~np.isin(J, b) & ~np.isin(J, list(skip))]; out = []
        for j in J:
            r = sweep.hit(V, F, T, E.V[E.k[j]], E.F[E.k[j]], E.T[j], d, L_, 0, .3, .5)
            if r[0] > 0: out.append((int(j), round(float(r[0]), 1)))
        return out
    def tool(s, l, i):
        """None: nothing to test; []: it has room; else what stands in it"""
        E = s.E; m = re.match(r'(socket|short socket|spanner|ring|key|tube|jack) (\d+(?:\.\d+)?)(?:@(\d+))?$', l['tool'].split(' + ')[0])
        if not m: return None
        if m.group(1) == 'jack': return [(j, w) for j, w in prove.Proof.room(s, i, l['tool'])]
        a = float(m.group(2)); T = E.T[i].copy(); V = E.V[E.k[i]]; z = T[:3, 2]; ax = np.array([0, 0, 1.]); top, low = float(m.group(3) or V[:, 2].max()), V[:, 2].min(); r = np.hypot(V[:, 0]-0, V[:, 1]-0); J = s.near(E.c[i]-9*a-200, E.c[i]+9*a+200); o = E.T[J][:, :3, 3]-T[:3, 3]; same = [j for j in J if abs(E.T[j][:3, 2]@z) > .999 and np.linalg.norm((q := E.T[j][:3, 3]-T[:3, 3])-z*(q@z)) < 3 and ((w := ((E.V[E.k[j]]@E.T[j][:3, :3].T+E.T[j][:3, 3]-T[:3, 3])@T[:3, :3]))[:, 2] <= top-.36*a).__or__((np.hypot(w[:, 0], w[:, 1]) < .5*a-.3) & (w[:, 2] < top+(1e9 if m.group(1) in ('spanner', 'ring', 'tube') else 60))).all()]          # what stands on its axis: a socket is hollow, it goes over a stud or stem thinner than the hexagon, 60 deep; an open or ring spanner goes round it
        if m.group(1) == 'key': W, F = prove.cylinder(.6*a+1, top+.5, top+100, 24); return s.stick([i], W, F, T, z, 40., same)
        def swings(kind, over):
            """the spanner of the standards (ISO 3318, ISO 7738: prove.swing), swept over 30 degrees as one solid, in 24 directions; its upper face level with the hexagon, or standing over it, or its under side on the washer face. over: how far over the hexagon it must be lifted to come off, 0 for an open one that comes from the side"""
            e = prove.size(prove.THICK2 if kind == 'ring' else prove.THICK, a); best = None
            hx = V[(V[:, 2] > top-.45*a) & (V[:, 2] < top+.2)]; rc = np.hypot(hx[:, 0], hx[:, 1]).max(); wide = V[(r > rc+.3) & (V[:, 2] < top-.2)]; foot = float(wide[:, 2].max()) if len(wide) else float(V[(r > .5*a) & (V[:, 2] < top+.2), 2].min())
            for z0 in sorted({round(top-e, 2), round(top-.36*a, 2), round(foot+.3, 2)}):
                if z0 < foot-.01: continue          # it would lie in the washer face or in what the hexagon stands on
                down = max(.01, top-z0+over) if over else .01
                G = T.copy(); G[:3, 3] += z*z0
                for q in range(24):
                    W, F = prove.swing(kind, a, 0, 15*q); b = s.stick([i], W, F, G, z, down, same)
                    if not b: return []
                    best = b if best is None or len(b) < len(best) else best
            return best
        if m.group(1) == 'ring':          # a ring spanner with a hand on it, set on from above over the whole thread that stands out of the nut
            out = max([0.]+[float((((E.V[E.k[j]]@E.T[j][:3, :3].T+E.T[j][:3, 3]-T[:3, 3])@z).max())-top) for j in same]); return swings('ring', 2+out)
        if m.group(1) == 'short socket':          # 65 long over the head with a ratchet on it (sizes assumed): it comes in from one side above the head, goes down over it, and the ratchet swings over 30 degrees
            W, F = prove.cylinder(max(.65*a+2, prove.size(prove.SOCKET, a)/2), top-.36*a, top+65); b = s.stick([i], W, F, T, z, .5*a, same); G = T.copy(); G[:3, 3] += z*.5*a; D = [T[:3, :3]@np.array([np.cos(q*np.pi/6), np.sin(q*np.pi/6), 0]) for q in range(12)]; b = b or min((s.stick([i], W, F, G, d, 160.) for d in D), key=len)
            W, F = prove.slab(0, 8*a, 45, top+62, top+95); ok = []; best = None
            for q in range(24): c, u = np.cos(q*np.pi/12), np.sin(q*np.pi/12); G = T.copy(); G[:3, :3] = T[:3, :3]@np.array([[c, -u, 0], [u, c, 0], [0, 0, 1]]); t = s.stick([i], W, F, G, z, 0.01, same); ok.append(not t); best = t if best is None or len(t) < len(best) else best
            return b or ([] if any(ok[q] and ok[q-1] and ok[q-2] for q in range(24)) else best)
        if m.group(1) == 'tube':          # a long tube spanner over the whole piece, down to its hexagon: the lowest height with just six corners
            q = V[(r > a*.55) & (r < a*.62)]; g = np.round(q[:, 2], 1); six = [k for k in np.unique(g) if len(np.unique(np.round(np.degrees(np.arctan2(q[g == k, 1], q[g == k, 0]))) % 360)) == 6]; q = q[g >= six[0]] if six else q; W, F = prove.cylinder(max(.65*a+2, prove.size(prove.SOCKET, a)/2), q[:, 2].min()+.3*a, top+100, 32); return s.stick([i], W, F, T, z, float(top-low), same)
        head = V[(V[:, 2] > top-.45*a) & (V[:, 2] < top+.2)]; ac = 2*np.hypot(head[:, 0], head[:, 1]).max()*np.cos(np.pi/6)
        if abs(ac/a-1) > .12: s.faults.append(f"{E.id(i)}: the line says {l['tool']}, drawn are {ac:.1f} across the flats")
        W, F = prove.cylinder(max(.65*a+2, prove.size(prove.SOCKET, a)/2), top-.36*a, top+90); b = s.stick([i], W, F, T, z, 120., same) if m.group(1) == 'socket' else [(-1, 0)]
        if not b: return []
        o = swings('open', 0); return [] if not o else [w for w in b if w[0] >= 0]+o          # an open spanner; first what stops the socket, then the spanner
    # ---------------------------------------------------------------- the work
    def bodies(s, l):
        """what moves as one: lists of pieces, the leading one first; and the pieces that ride along"""
        E = s.E; w = l['_w'][s.here[l['_w']]]; w = w[np.argsort(-E.vol[E.k[w]], kind='stable')]; ex = s.find(l['fused']+l['ride'], among=np.flatnonzero(s.here & (s.group == l['alone'])))
        if l['how'] == 'one': return [np.array([*w, *ex], int)] if len(w) else []
        B = {int(i): [int(i)] for i in w}
        for e in ex: d = np.maximum(0, np.maximum(E.lo[w]-E.c[e], E.c[e]-E.hi[w])); B[int(w[np.argmin(np.linalg.norm(d, axis=1)+1e-3*np.linalg.norm(E.c[w]-E.c[e], axis=1))])].append(int(e))
        a = lambda i: np.degrees(np.arctan2(E.c[i][1]-s.y, E.c[i][0])) % 360
        return [np.array(b) for b in sorted(B.values(), key=lambda b: (-round(E.c[b[0]][2]/5), round(a(b[0]))))]
    def judge(s, l):
        """one line on all that stands: the record that goes to the journal"""
        E = s.E; s.there = s.here & (s.group == l['alone']); s.faults = []; s.squeezed = set(); s.thin = l['tool'].split(' + ')[-1] in ('tweezers', 'long pliers', 'chisel'); B = s.bodies(l); R = []; no_tool = []; no_hand = []; tested = 0; rules = None; todo = list(B); wait = []
        def one(b, last):
            nonlocal rules
            shape = None; legs = s.way(l, b) if l['way'] else []; i = int(b[0])
            if l['rule']:
                ok, words = rule(*l['rule'], E.mat[E.k[i]], E.V[E.k[i]], E.F[E.k[i]]); rules = words
                if not ok: return dict(legs=legs, by=[], rule=words, refused=True, loose=True, fist=True)
                if l['rule'][0] == 'cut': return dict(legs=[], by=[], rule=words, loose=True, fist=True)
                shape = opened(E.V[E.k[i]], l['rule'][1], l['rule'][0])
            h = s.hits(b, legs or [(0., 0., 1., .5)], shape); r = dict(legs=legs, by=h, rule=rules, loose=True, fist=True)
            if legs and (not h or last): r['loose'], r['fist'] = s.loose(b, legs, shape) if not (l['park'] or l['ends']) else (True, True)
            return r
        while todo:
            again = []
            for b in todo:
                if not l['ends']:
                    t = s.tool(l, int(b[0]))
                r = one(b, False) if not l['ends'] else dict(legs=[], by=[], rule=None, loose=True, fist=True)
                own = r['by'] and all(any(q[1] in c for c in todo if c is not b) for q in r['by'])
                if own and len(todo) > 1: again.append(b); continue
                if t0(l) and t is not None:
                    tested += 1
                    if t: no_tool.append((E.id(b[0]), [(E.id(j) if j >= 0 else '-', w) for j, w in t[:4]]))
                if r['by'] and not r.get('refused') and l['way']: r = one(b, True)
                if l['by'] == 'hand' and not r['fist']: no_hand.append(E.id(b[0]))
                R.append((b, r)); s.leave(l, b, r)
            if len(again) == len(todo):          # they lock each other: the first goes as blocked, the rest is tried again
                b = again.pop(0); r = one(b, True); R.append((b, r)); s.leave(l, b, r)
            todo = again
        m = [s.kg(b) for b, _ in R]
        if l['by'] == 'hand' and not l['ends'] and m and max(m) > HAND*l['people']: s.faults.append(f"by hand, but {max(m):.0f} kg for {l['people']}")
        return dict(unit=s.name, line=l['id'], pieces=int(sum(len(b) for b, _ in R)), moves=[dict(b=[E.id(i) for i in b], out=r['legs'], **({'rule': r['rule']} if r['rule'] else {}), **({'refused': True} if r.get('refused') else {}), **({'stuck': True} if not r['loose'] else {}),
            **({'by': [dict(mover=E.id(q[0]), blocker=E.id(q[1]), leg=q[2]+1, wide=round(q[3], 1), deep=round(min(q[4], 1e5), 1), at=q[5]) for q in sorted(r['by'], key=lambda q: -q[3])[:6]]} if r['by'] else {})) for b, r in R], mass=round(max(m), 2) if m else 0, tools=tested, no_tool=no_tool, no_hand=no_hand, faults=s.faults, squeezed=len(s.squeezed))
    def leave(s, l, b, r):
        E = s.E
        if l['ends']: return
        if l['lays']: s.group[b] = l['lays']; s.there[b] = False
        elif l['park']: E.T[b, :3, 3] += sum((np.array(q[:3])*q[3] for q in r['legs']), np.zeros(3)); E.boxes(b)
        else: s.here[b] = False; s.there[b] = False
    def key(s, l):
        """all that decides a line: its words, the code, and the shape and place of every piece that stands with it"""
        E = s.E; J = np.flatnonzero(s.here & (s.group == l['alone'])); w = {k: v for k, v in l.items() if k not in ('_w', 'at', 'do', 'why', 'who', 'lift', 'maybe')}; h = hashlib.sha256(CODE); h.update(json.dumps([w, s.cyl, [E.id(i) for i in J]], sort_keys=True).encode()); q = np.round((E.T[J]-np.array([[0, 0, 0, 0], [0, 0, 0, s.y], [0, 0, 0, 0], [0, 0, 0, 0]]))*np.array([1e4, 1e4, 1e4, 20])).astype(np.int64)
        [h.update(np.ascontiguousarray(v).tobytes()) for v in (E.fp[E.k[J]], q, np.isin(J, l['_w']))]; return h.hexdigest()[:20]
    def run(s, journal=None, say=True, path=None, stamp=None, only=None):
        """every line in turn. journal: records known from before"""
        s.stand(); out = []; s.places = []
        try:
            for l in s.lines:
                s.places.append(s.placed(l))
                k = s.key(l); r = (journal or {}).get(k); t = time.time()
                if r: s.replay(l, r)
                else:
                    r = json.loads(json.dumps(dict(key=k, solids=stamp, **s.judge(l)), default=lambda v: v.item())); r['seconds'] = round(time.time()-t, 1)
                    if journal is not None: journal[k] = r
                    if path:
                        with open(path, 'a') as f: f.write(json.dumps(r, separators=(',', ':'))+'\n')
                out.append((l, r)); say and show(l, r)
            left = [s.E.id(i) for i in s.idx if s.here[i] and s.group[i] is None and not any(l['ends'] and (i in l['_w'] or i in s.find(l['fused'])) for l in s.lines)]
            if left: raise SystemExit(f'ERROR: still standing at the end: {left[:20]}')
        finally: s.back()
        return out
    def placed(s, l):
        """[(pieces, shift)]: what stands in the group of this line and is not at its place in the engine: set down lower by stand(), or parked by a line before"""
        E = s.E; J = np.flatnonzero(s.here & (s.group == l['alone'])); K = s.keep[np.searchsorted(s.idx, J)]; D = E.T[J]-K; d = collections.OrderedDict()
        if np.abs(D[:, :3, :3]).max(initial=0) > 1e-9: raise SystemExit(f"ERROR: {s.name}, line {l['id']}: a piece stands turned; `places` knows only shifts")
        for i, v in zip(J, np.round(D[:, :3, 3], 3)+0.):
            if np.abs(v).max() > .001: d.setdefault(tuple(v.tolist()), []).append(int(i))
        return [(w, v) for v, w in d.items()]
    def replay(s, l, r):
        s.there = s.here & (s.group == l['alone'])
        for m in r['moves']: s.leave(l, np.array([s.E.at[s.E.kind[q.split('#')[0]]][int(q.split('#')[1])] for q in m['b']]), dict(legs=m['out']))
def together(b, journal, path):
    """putting together: every move swept a second time, from its end back to its seat, against the pieces that stand there at that moment (the same as when it left). Returns how many, and the blocked ones"""
    E = b.E; b.here[b.idx] = True; b.group[:] = None; b.stand(); out = []; n = 0
    try:
        for l in b.lines:
            k = b.key(l); r = journal[k]; q = journal.get('back '+k); b.there = b.here & (b.group == l['alone']); bad = []; m_ = 0
            for m in r['moves']:
                i = np.array([E.at[E.kind[a.split('#')[0]]][int(a.split('#')[1])] for a in m['b']])
                if q is None and m['out'] and not m.get('refused'):
                    shape = opened(E.V[E.k[i[0]]], l['rule'][1], l['rule'][0]) if l['rule'] else None; h = b.hits(i, m['out'], shape, True); m_ += 1
                    if h: bad.append(dict(b=m['b'][0], by=[dict(blocker=E.id(x[1]), wide=round(float(x[3]), 1), deep=round(float(min(x[4], 1e5)), 1), at=np.asarray(x[5]).tolist()) for x in h[:4]]))
                b.leave(l, i, dict(legs=m['out']))
            if q is None:
                q = journal['back '+k] = dict(key='back '+k, unit=b.name, line=l['id'], moves=m_, blocked=bad)
                if path:
                    with open(path, 'a') as f: f.write(json.dumps(q, separators=(',', ':'), default=lambda v: v.item())+'\n')
            n += q['moves']; out += [(l['id'], x) for x in q['blocked']]
    finally: b.back()
    return n, out
def t0(l): return not l['ends'] and l['rule'] is None
def bad_of(r): return [m for m in r['moves'] if m.get('by') or m.get('refused') or m.get('stuck')]
def show(l, r):
    b = bad_of(r); n = len(r['moves']); print(f"{r['unit']:8s} {l['id']:18s} {r['pieces']:4d} pieces {n:3d} moves "+(f"{len(b)} BLOCKED" if b else 'by rule' if l['rule'] else 'clear')+(f", {len(r['no_tool'])} of {r['tools']} without room for the {l['tool']}" if r['no_tool'] else '')+(f", {len(r['no_hand'])} without room for a hand" if r['no_hand'] else ''), flush=True)
    for m in b[:3]:
        if m.get('refused'): print('        ', m['b'][0], 'REFUSED:', m['rule'])
        elif not m.get('by'): print('        ', m['b'][0], 'is not loose at the end of its way', m['out'])
        for q in m.get('by', [])[:3]: print('        ', q['mover'], '<-', q['blocker'], f"leg {q['leg']}, {q['wide']} wide, {q['deep']} deep at", q['at'], m['out'])
    for a, w in r['no_tool'][:2]: print('         tool on', a, 'meets', w)
    for q in sorted(set(r['no_hand']))[:2]: print('         no hand gets at', q)
    for f in sorted(set(r['faults']))[:3]: print('         FAULT', f)
    sys.stdout.flush()
CODE = hashlib.sha256((''.join(inspect.getsource(q) for q in (rule, opened, Bench, sweep, prove.cylinder, prove.slab, prove._swing.__wrapped__, prove.size, engine))+repr((HAND, FIST, prove.SOCKET, prove.OPEN, prove.RING, prove.LONG, prove.THICK, prove.THICK2))).encode()).digest()
# ==================================================================== for whole.py
def strip(P, name, idx, cyl):
    """the lines of one unit as steps of order.json; P: the planner of whole.py. Nothing of P is changed. Each step carries `places`: how far from their place in the engine the pieces of its group stand when it begins. The verdicts come from the journal when nothing has changed, else they are measured here and written to it"""
    b = Bench(P.E, idx, name, cyl); steps = []
    J = read(JOURNAL); R = b.run(J, False, JOURNAL); nb, wrong = together(Bench(P.E, idx, name, cyl), J, JOURNAL)
    for n, (l, r) in enumerate(R):
        s = dict(id=f"bench_{name.replace(' ', '_')}_{n+1:02d}", bench=name, do=l['do'], why=l['why'] or 'It is next on the way to the parts under it.', who=l['who'], people=l['people'], tool=l['tool'].split('@')[0], lift={'crane': 'engine room crane', 'hoist': 'chain hoist'}.get(l['by']), pieces=r['pieces'], mass=r['mass'], moves=[])
        if l['alone']: s['alone'] = l['alone']
        if l['lays']: s['lays'] = l['lays']
        if b.places[n]: s['places'] = [dict(pieces=P.E.pack(w), shift=list(v)) for w, v in b.places[n]]
        for m in r['moves']:
            if not m['out'] and not m.get('rule'): continue
            q = dict(pieces=P.E.pack([P.E.at[P.E.kind[a.split('#')[0]]][int(a.split('#')[1])] for a in m['b']]), out=m['out'])
            if l['lays'] or l['park']: q['stays'] = True
            if m.get('rule'): q['rule'] = m['rule']
            if m.get('rule') and m['out']: q['open'] = list(l['rule'])          # opened(corners, mm, how) gives the shape that was swept
            if m.get('by') or m.get('refused') or m.get('stuck'): q['blocked'] = sorted({a['blocker'] for a in m.get('by', [])}) or ['its own ring' if m.get('refused') else 'no way out at the end']
            back = [x for q_, x in wrong if q_ == l['id'] and x['b'] == m['b'][0]]
            if back and 'blocked' not in q: q['blocked'] = sorted({a['blocker'] for x in back for a in x['by']})
            s['moves'].append(q)
        steps.append(s)
    return known(P.E, steps, idx)
def known(E, steps, idx):
    """`places` may name only pieces that stand in the group of their step: counted again from the steps themselves"""
    group = {int(i): None for i in idx}
    for s in steps:
        for q in s.get('places', ()):
            i, lost = E.unpack(q['pieces']); bad = lost+[E.id(j) for j in i if j not in group or group[j] != s.get('alone')]
            if bad: raise SystemExit(f"ERROR: step {s['id']}: `places` names {len(bad)} pieces that do not stand in its group ({s.get('alone') or 'the unit itself'}), first {bad[:4]}. Nothing was written.")
        for m in s['moves']:
            for j in E.unpack(m['pieces'])[0]:
                if s.get('lays'): group[j] = s['lays']
                elif not m.get('stays'): group.pop(j, None)
    return steps
def read(path):
    out = {}
    for q in open(path) if os.path.exists(path) else ():
        try: r = json.loads(q); out[r['key']] = r
        except (ValueError, KeyError): pass
    return out
# ==================================================================== alone
READS = ('piston', 'cover', 'valve', 'block', 'fuel', 'wiring', 'pipes')          # where the pieces of the units come from
def lone(folder, cyl):
    """the engine for the bench: a unit stands there alone, so only the subsystems it is made of are read, and each of those must be there"""
    keep = engine.SUBS, meet.load; engine.SUBS = READS; meet.load = lambda f: lean(f, cyl)
    try: return engine.Engine(folder, 1)
    finally: engine.SUBS, meet.load = keep
def lean(folder, cyl):
    """the solids of one cylinder, places of all: meet.load for a small computer. A kind with no piece in this cylinder is a dummy"""
    K = []; k_, T_, c_ = [], [], []; dv, df = np.array([[0, 0, 0], [1, 0, 0], [0, 1, 0], [0, 0, 1]], np.float32), np.array([[0, 2, 1], [0, 1, 3], [0, 3, 2], [1, 2, 3]], np.int32)
    for s in READS:
        d = np.load(f'{folder}/{s}.npz'); b = len(K); p = d['part']; c = d['cyl']; need = set(p[c == cyl].tolist())
        for i, q in enumerate(json.loads(str(d['meta']))): v, f = (d[f'v{i}'], d[f'f{i}']) if i in need else (dv, df); K.append((s, q['name'], q['material'], v, f, int.from_bytes(hashlib.blake2b(np.ascontiguousarray(v).tobytes()+np.ascontiguousarray(f).tobytes(), digest_size=7).digest(), 'big')))
        k_.append(p+b); T_.append(d['T'].astype(float)); c_.append(c)
    k, T, c = map(np.concatenate, (k_, T_, c_)); B = np.array([[q[3].min(0), q[3].max(0)] for q in K], float); m, h = (B[:, 0]+B[:, 1])/2, (B[:, 1]-B[:, 0])/2; C = np.einsum('nij,nj->ni', T[:, :3, :3], m[k])+T[:, :3, 3]; H = np.einsum('nij,nj->ni', np.abs(T[:, :3, :3]), h[k]); meet.K = K; meet.I = dict(k=k, T=T, c=c, lo=C-H, hi=C+H, m=m, h=h); return meet.I
def units(E, cyl):
    """the pieces of every unit of this cylinder: what the steps of order.py before it leave on it"""
    o = order.Order(E, cyl); out = {}
    for u in order.UNIT:
        if not u.get('pick') or u.get('kind') in ('look', 'job') or any(q[0] in ('running', 'pedestal') and isinstance(q[2], str) for q in u['pick']): continue
        i = o.pick(u['pick'], u.get('leave')); i = i[o.here[i]]
        for n, q in UNITS.items():
            if q['step'] == u['id']: out[n] = i
        if not u.get('park'): o.here[i] = False
    return out
def toys():
    """small bodies made for the test: the examiner's cases (examine.py), each with its right twin"""
    m3 = meet.m3; cy = lambda q, h, z=0, n=48: m3.Manifold.cylinder(h, q, q, n).translate((0, 0, z)); bx = lambda x, y, z: m3.Manifold.cube((x, y, z), True); out = []
    def go(parts, line, gone=()):
        E = engine.Engine.__new__(engine.Engine); E.name, E.mat, E.V, E.F, T = [], [], [], [], []
        for n, m, q, p in parts:
            if n in gone: continue
            g = q.to_mesh(); E.name.append('t.'+n); E.mat.append(m); E.V.append(np.asarray(g.vert_properties)[:, :3].astype(float)); E.F.append(np.asarray(g.tri_verts).astype(np.int64)); M = np.eye(4); M[:3, 3] = p; M[1, 3] += CYL[0]; T.append(M)
        E.n = len(E.name); E.k = np.arange(E.n); E.T = np.array(T); E.cyl = np.ones(E.n, int); E.kind = {q: i for i, q in enumerate(E.name)}; E.at = {i: np.array([i]) for i in range(E.n)}; E.ord = np.zeros(E.n, int); E.jobs = 1; E.memo = {}; E.new = 0; E.thr = {}; E.fp = np.arange(E.n)+1; b = np.array([[v.min(0), v.max(0)] for v in E.V]); E.m, E.h = b.mean(1), (b[:, 1]-b[:, 0])/2; E.vol = np.ones(E.n)
        E.allow_k = np.array([E._thread(i) for i in range(E.n)]); E.soft = np.array([q in engine.SOFT for q in E.mat]); E.boxes(); ls = [line, L('rest', '', ' '.join(q[2:] for q in E.name if q[2:] not in line['pick']), ends=True)]; r = Bench(E, np.arange(E.n), 'toy', 1, ls).run(None, False)[0][1]; return sorted({q['blocker'][2:-2] for m in r['moves'] for q in m.get('by', [])})+[f'no room for the {line["tool"]}' for _ in r['no_tool']]+[m['rule'] for m in r['moves'] if m.get('refused')]
    up = lambda k, h, **q: L('x', '', k, [('up', h)], **q); bolt = cy(12, 8, 40, 6)+cy(6, 41); plate = bx(100, 100, 40).translate((0, 0, 20))-cy(5.8, 42, -1); P = [('bolt_m12', 'steel', bolt, (0, 0, 0)), ('plate', 'steel', plate, (0, 0, 0)), ('lid', 'steel', bx(100, 100, 2), (0, 0, 65)), ('wool', 'lagging', bx(100, 100, 30), (0, 0, 90))]
    out += [('a bolt under a lid 2 mm thick, 16 mm over its head', go(P, up('bolt_m12', 200), ('wool',)), go(P, up('bolt_m12', 200), ('lid', 'wool'))), ('a bolt under a mat of lagging', go(P, up('bolt_m12', 200), ('lid',)), go(P, up('bolt_m12', 15.9)))]
    ring = cy(30, 8)-cy(20.2, 10, -1); shaft = cy(20, 300)+cy(26, 20)+cy(26, 20, 280); Q = [('ring', 'steel', ring, (0, 0, 100)), ('shaft', 'steel', shaft, (0, 0, 0))]; out.append(('a closed ring drawn over the collar of its shaft', go(Q, up('ring', 400)), go(Q, up('ring', 150)))); out.append(('a closed ring drawn sideways off its shaft', go(Q, L('x', '', 'ring', [('exhaust', 400)])), go(Q, up('ring', 150)))); out.append(('a closed ring opened by the rule for cut rings', go(Q, up('ring', 400, rule=('spread', 7))), go(Q, up('ring', 150))))
    out.append(('a plate 2 mm deep in the side of a stud that only stands beside it', go([('plate_a', 'steel', bx(40, 40, 5), (0, 0, 0)), ('stud_m30', 'steel', cy(15, 100), (33, 0, -20))], up('plate_a', 200)), go([('plate_a', 'steel', bx(40, 40, 5), (0, 0, 0)), ('stud_m30', 'steel', cy(15, 100), (36, 0, -20))], up('plate_a', 200))))
    clip = lambda x: [*P[:2], ('clip', 'steel', bx(10, 20, 4), (x, 0, 70))]; out.append(('the head of a bolt that bites 1 mm into a clip on its way', go(clip(16.), up('bolt_m12', 200)), go(clip(18.), up('bolt_m12', 200))))
    step = lambda q: [P[0], ('plate', 'steel', plate+(bx(100, 100, 6).translate((0, 0, 90))-cy(q, 10, 85)), (0, 0, 0))]; out.append(('a bolt that is out of its thread and strikes a ledge of the same piece by 1 mm', go(step(11.), up('bolt_m12', 200)), go(step(12.5), up('bolt_m12', 200))))
    nut = cy(12/np.cos(np.pi/6)*.79, 10, 0, 6)-cy(6.2, 12, -1); W = lambda x, h=60: [('nut_m12', 'steel', nut, (0, 0, 0)), ('stud_m12', 'steel', cy(6.4, 40), (0, 0, -20)), ('wall_a', 'steel', bx(4, 400, 400), (x, 0, 0)), ('wall_b', 'steel', bx(4, 400, 400), (-x, 0, 0)), ('post_a', 'steel', bx(10, 10, 400), (0, 2*x, 0)), ('post_b', 'steel', bx(10, 10, 400), (0, -2*x, 0)), ('roof', 'steel', bx(900, 900, 4), (0, 0, h))]
    out.append(('a nut between two walls under a roof, where no spanner turns', go(W(20), up('nut_m12', 25, tool='spanner 19')), go(W(300), up('nut_m12', 25, tool='spanner 19'))))
    for w, bad, good in out: print('CAUGHT ' if bad and not good else 'MISSED ', w, '| stopped by', bad, '| done rightly:', good or 'clear', flush=True)
    return all(bad and not good for _, bad, good in out)
def planted(E, U, cyl):
    """faults that must be caught, each next to its right twin"""
    out = [toys()]; I = U['piston']; ids = lambda ls: [l['id'] for l in ls]
    def go(lines, line, want=True):
        r = [r for l, r in Bench(E, I, 'piston', cyl, lines).run(None, False) if l['id'] == line][0]; return bool(bad_of(r)), sorted({q['blocker'].split('#')[0] for m in r['moves'] for q in m.get('by', [])}) or [m['rule'] for m in r['moves'] if m.get('refused')][:1]
    base = [l for l in piston()]; right = {}
    def cut(keep, swap=lambda ls: ls):
        """only the lines asked for are judged; all others are taken as done"""
        class Q(Bench):
            def judge(s, l):
                if l['id'] in keep: return super().judge(l)
                s.there = s.here & (s.group == l['alone']); s.faults = []; B = s.bodies(l); R = []
                for b in B: legs = s.way(l, b) if l['way'] and (l['park'] or l['lays']) else []; s.leave(l, b, dict(legs=legs)); R.append(dict(b=[E.id(i) for i in b], out=legs))
                return dict(unit=s.name, line=l['id'], pieces=0, moves=R, mass=0, tools=0, no_tool=[], no_hand=[], faults=[])
        r = {l['id']: r for l, r in Q(E, I, 'piston', cyl, swap(piston())).run(None, False)}; return r[keep[0]]
    def move(a, before):
        def f(ls): l = next(q for q in ls if q['id'] == a); ls = [q for q in ls if q is not l]; n = ids(ls).index(before); return ls[:n]+[l]+ls[n:]
        return f
    def change(a, **kw):
        def f(ls): next(q for q in ls if q['id'] == a).update(kw); return ls
        return f
    why = lambda r: (sorted({q['blocker'].split('#')[0] for m in r['moves'] for q in m.get('by', [])}) or [m['rule'] for m in r['moves'] if m.get('refused')])[:3]
    T = [('a line in the wrong order: the crown lifted before its oil sleeves are pushed in', cut(['crown_off'], move('crown_off', 'sleeves_in')), cut(['crown_off'])),
         ('a bolt under a lid: bolts of the drum before the jet plate over them is off', cut(['drum_bolts'], move('drum_bolts', 'drum_plate')), cut(['drum_bolts'])),
         ('a closed ring moved sideways off its groove: the rubber ring on the neck of the gland box', cut(['lip_ring'], change('lip_ring', rule=None, way=[('exhaust', 400)])), cut(['lip_ring'])),
         ('a closed metal ring opened by the rule for cut rings: a sleeve treated as a piston ring', cut(['crown_sleeves'], change('crown_sleeves', rule=('spread', 1))), cut(['crown_sleeves']))]
    i = [int(q) for q in I if E.name[E.k[q]] == 'piston.gland_box_half_fuel_side']; j = [int(q) for q in I if E.name[E.k[q]] == 'piston.piston_rod']; pack = E.pack
    st = lambda w, **k: [dict(id='test', moves=[], places=[dict(pieces=pack(w), shift=[0., 0., 5.])], **k)]; res = []
    for w, k in ((j, {}), (i, dict(alone='crown')), (i, {})):
        try: known(E, st(w, **k), i); res.append('taken')
        except SystemExit as e: res.append(str(e)[:110])
    ok = res[0] != 'taken' and res[1] != 'taken' and res[2] == 'taken'; out.append(ok); print('CAUGHT ' if ok else 'MISSED ', '`places` names a piece that is not in the group of its step | stopped by', res[:2], '| done rightly:', res[2], flush=True)
    for w, bad, good in T: ok = bool(bad_of(bad)) and not bad_of(good); out.append(ok); print('CAUGHT ' if ok else 'MISSED ', w, '| stopped by', why(bad), '| done rightly:', 'blocked by '+str(why(good)) if bad_of(good) else 'clear', flush=True)
    for w, f in (('a piece that no line names', lambda ls: [l for l in ls if l['id'] != 'foot_plugs']), ('a piece that two lines name', lambda ls: ls[:1]+ls)):
        try: Bench(E, I, 'piston', cyl, f(piston())); ok = False; q = 'nothing'
        except SystemExit as e: ok = True; q = str(e).split('\n')[1].strip()
        out.append(ok); print('CAUGHT ' if ok else 'MISSED ', w, '|', q, flush=True)
    return all(out)
def main():
    p = argparse.ArgumentParser(); p.add_argument('unit', nargs='*'); p.add_argument('--cyl', type=int, default=4); p.add_argument('--folder', default=os.path.join(os.path.dirname(HERE), 'out')); p.add_argument('--bad', action='store_true'); p.add_argument('--list', action='store_true'); p.add_argument('--fresh', action='store_true'); p.add_argument('--journal', default=JOURNAL); a = p.parse_args(); calm(); t = time.time()
    names = a.unit or list(UNITS); wrong = [q for q in names if q not in UNITS]
    if wrong: raise SystemExit(f'ERROR: no unit {wrong}; there are {list(UNITS)}. Nothing was done.')
    if not 1 <= a.cyl <= len(CYL): raise SystemExit(f'ERROR: --cyl {a.cyl}: positions are 1 to {len(CYL)}. Nothing was done.')
    if a.list:
        for n in names: print(f"\n{n}: on {UNITS[n]['stand']}"); [print(f"  {k+1:2d} {l['id']:18s} {l['do']}  [{', '.join(l['pick'])}; {' '.join(f'{d} {q}' for d, q in l['way']) or '-'}; {l['by']}, {l['tool']}; {l['who']}]") for k, l in enumerate(UNITS[n]['lines']())]
        return
    times = {q: time.strftime('%H:%M', time.gmtime(os.path.getmtime(f'{a.folder}/{q}.npz'))) for q in READS if os.path.exists(f'{a.folder}/{q}.npz')}; stamp = {q: v for q, v in engine.solids(a.folder).items() if q in times}; print('solids', {q: f'{stamp[q]} of {times[q]}' for q in times}, flush=True)
    E = lone(a.folder, a.cyl); U = units(E, a.cyl); J = {} if a.fresh else read(a.journal); k = 'planted '+hashlib.sha256(CODE+(stamp['piston']+inspect.getsource(piston)+inspect.getsource(planted)+inspect.getsource(toys)).encode()).hexdigest()[:20]
    if a.bad or k not in J:
        J[k] = dict(key=k, caught=planted(E, U, a.cyl)); E.save()
        with open(a.journal, 'a') as f: f.write(json.dumps(J[k])+'\n')
    fail = not J[k]['caught']; print('planted faults:', 'all caught' if not fail else 'NOT ALL CAUGHT')
    if a.bad: sys.exit(1 if fail else 0)
    for n in names:
        R = Bench(E, U[n], n, a.cyl).run(J, True, a.journal, stamp); nb, wrong = together(Bench(E, U[n], n, a.cyl), J, a.journal); E.save(); mv = [m for _, r in R for m in r['moves']]; b = [m for m in mv if m.get('by') or m.get('refused') or m.get('stuck')]; nt = sum(len(r['no_tool']) for _, r in R); nh = sum(len(r['no_hand']) for _, r in R); ft = sum(len(r['faults']) for _, r in R); un = sorted({l['tool'] for l, r in R if not r['tools'] and l['tool'] not in ('hand', 'slings') and not l['ends']})
        gone = Bench(E, U[n], n, a.cyl).absent; gone and print(f"{n}: not in this unit, taken off before it: {', '.join(gone)}")
        print(f'{n}: together again, every way swept backwards: {nb} moves, {len(wrong)} blocked'); [print('        ', q, x) for q, x in wrong[:6]]; back = len(wrong)
        by = collections.Counter(q for m in b for q in {x['blocker'].split('#')[0] for x in m.get('by', [])}); fail |= bool(b or nt or nh or ft or back)
        print(f"== {n}, position {a.cyl} (number {NO(a.cyl-1)} of the maker): {len(R)} lines, {len(U[n])} pieces, {len(mv)} moves, {len(b)} blocked {dict(by.most_common(8))}; {sum(bool(m.get('rule')) for m in mv)} moves judged by a rule; tools: {sum(r['tools'] for _, r in R)} tried, {nt} without room; {nh} without room for a hand; {ft} faults in tool size or weight; tools not tested: {', '.join(un)}", flush=True)
    print(f'{time.time()-t:.0f} s'); sys.exit(1 if fail else 0)
if __name__ == '__main__': main()
