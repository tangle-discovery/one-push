"""The rows of dense/know/gallery.json, judged like the others. To be run once, after the owner of that file has committed his changes.
  python validation/whys/gallery_rows.py         shows what would change      python validation/whys/gallery_rows.py write         writes it
A row is found by its name, so that rows may have moved; a row whose name is not here is named and left open."""
import json, os, sys
P = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))) + '/dense/know/gallery.json'
PLAIN = ('plain mechanics, read and judged, not tried', 'read twice against what the piece does in our solids; no run and no source')
STAY = ('source opened', 'Marine Installation Manual part 1, section 5.3.1, pdf p. 56: the stays reduce "transmitted vibration and lateral rocking"')
R = {          # name: (without, does or None)
'Grating panel': ('There would be no floor beside the cylinder covers.', 'The floor of the platforms: upright flat bars with gaps between them.'),
'Chequer plate': ('There would be no solid floor here.', 'Solid floor plate with raised lozenges, over the rail unit and over the pedestal at the supply unit.'),
'Grating clip with hook bolt': ('The panel would only lie on its beams.', 'A saddle sits over two bars and a bolt goes down between them to a jaw that grips the flange of the beam.'),
'Toe board and edge strip': ('The edges and holes of the floor would have no strip.', 'An upright strip round the edges and holes of the floor.'),
'Rail post': ('Hand rail and knee rail would have nothing to stand on.', 'Holds the hand and knee rails; bolted to the back of the edge channel, outside the floor.'),
'Low guard of the pedestal': ('The edge of the pedestal would have no bar.', 'A bar 420 mm above the working pedestal, under the edge girder of the platform above.'),
'Lift-out rail post with socket and pin': ('This length of rail could not be lifted out.', 'Beside the cylinder covers the posts stand in sockets: pull the pins and one length of rail lifts away. The rail at the outer edge of the lower platform between two coolers is of the same kind.'),
'Hand rail and knee rail': ('There would be nothing to hold at the edge of the platform.', None),
'Edge and floor channel': ('The edges of the panels would have nothing under them.', None),
'Angle cleat with bolts and nuts': ('The channels would only lie on the brackets.', None),
'Platform bracket': ('This strip of platform would have no arm under it.', None),
'Bracket bolt': ('The bracket would have nothing to hold it on the engine.', None),
'Diagonal strut with its feet': ('The wall bolts of the arm would have to carry its load alone.', None),
'Platform post': ('This end of the platform would have no post under it.', 'Carries platform beams down to the floor plates or to the beam of the platform below.'),
'Platform cross beam': ('These channels would have no beam to lie on.', None),
'Edge girder of the lower platform': ('The outer ends of the floor beams would have nothing to lie in.', None),
'Girder bolt': ('Floor beam and edge girder would not be joined.', None),
'Runway for the cooler inserts': ('The insert would have no beams to hang from in this bay.', None),
'Hinge of the working pedestal': ('The outer piece of the pedestal could not swing down.', None),
'Latch of the working pedestal': ('The outer piece would hang straight down from its hinges.', None),
'Arm of the inner pedestal': ('This end of the inner piece would have no hold.', None),
'Steps between two levels': ('There would be a step of nearly 40 cm between the two platforms.', None),
'Stair': ('There would be no stairs from the floor plates to the platforms.', None),
'Ladder to the working pedestal': ('There would be no ladder from the lower platform to the pedestal.', 'A short ladder down from the lower platform to the pedestal before the supply unit.'),
'Through bolt with plate for the grating': ('The foot would only stand on the bars.', None),
'Collar round an opening': ('The hole in the floor would have no rim.', None),
'Service ladder': ('There would be no ladder before the crankcase doors.', None),
'Footboard behind the covers': ('There would be nothing to walk on along this side of the covers.', None),
'Tube lamp with wire guard': ('This part of the walkway would have no lamp.', 'Lights the walkway and the engine doors beside it; a wire basket goes round the glass.'),
'Lamp carrier and mast': ('The lamps would have nothing to be fixed to.', None),
'Lighting conduit': ('The cables of the lamps would lie bare.', None),
'Powder extinguisher with bracket': ('There would be no extinguisher here.', 'Nine kilograms of powder on a bracket, for burning oil.'),
'Signs and deck numbers': ('The platforms would carry no signs and no numbers.', None),
'Spanner board': ('A missing spanner would leave no empty peg.', None),
'Tool chest': ('Gaskets, rags and small tools would have no chest.', 'Holds gaskets, rags and small tools on the platform.'),
'Hand cart with the hydraulic pump': ('The jacks would have no pump beside them.', 'Pumps oil to very high pressure for the jacks that stretch the studs.'),
'Stud jack': ('The cover stud would have no jack to stretch it.', None),
'Oil drums in a spill tray': ('There would be no oil for topping up here, and no tray under it.', 'Two 200 litre drums of oil for topping up, standing in a tray.'),
'Supports of the lateral stay': ('The stay would have nothing to be fixed to at its two ends.', None),
'Friction stay': ('The top of the engine would have no stay to the ship here.', 'Steel girders pressed together over friction shims by two bolts with disc springs, between the engine and the ship.')}
s = open(P).read(); D = json.loads(s); n = 0
for r in D:
    if r['name'] not in R: print('left open, not judged:', r['name']); continue
    w, d = R[r['name']]; r['without'] = w; r['does'] = d or r['does']; r['why_kind'], r['why_ref'] = STAY if r['name'] == 'Friction stay' else PLAIN; n += 1
print(n, 'of', len(D), 'rows'); [print('no such row now:', k) for k in R if k not in [r['name'] for r in D]]; T = [r['without'] for r in D]; print(len(T) - len(set(T)), 'twice;', [r['name'] for r in D if len(r['without']) < 25 or len(r['does']) < 25], 'too short')
if 'write' in sys.argv: open(P, 'w').write(json.dumps(D, indent=1, ensure_ascii=False) + ('\n' if s.endswith('\n') else ''))
