"""Does dense/meet.py catch what it must?  python dense/meet_test.py   Builds an eight-body stand-in with a floor, all other subsystems empty, and compares with what is known by hand."""
import sys, os, json, tempfile, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, kit; from kit import *; from layout import SUBS, Z_FLOOR, FLOOR_PLATES
D = tempfile.mkdtemp(); kit.OUT = D; Z = Z_FLOOR
def put(name, parts):
    s = Sub(name)
    for n, b, at in parts: s.part(n, b, 'steel'); s.put(n, at=at)
    s.save()
put('bedplate', [('chock', box(1000, 1000, 100, (0, 0, 50)), (0, 0, Z)), ('plate_with_hole', box(400, 400, 50, (0, 0, 25))-cyl(26, 60, (0, 0, -5)), (0, 0, Z+100.5))])
put('frame', [('good_bolt', cyl(24, 50), (0, 0, Z+100.5+.2)), ('buried_bolt', cyl(24, 50), (120, 0, Z+100.5)), ('sunk_block', box(100, 100, 40, (0, 0, 20)), (-120, 120, Z+140.5))])
F = FLOOR_PLATES
put('hall', [('floor_plate', box(600, 600, 8, (0, 0, -4))-cyl(120, 30, (150, 0, -15)), (0, 5000, F))])
put('shaft', [('floating_ball', sphere(80), (0, 0, Z+400)), ('foot_on_plate', box(80, 80, 40, (0, 0, 20)), (-150, 5000, F)), ('foot_over_hole', box(80, 80, 40, (0, 0, 20)), (150, 5000, F)), ('foot_beside_plate', box(80, 80, 40, (0, 0, 20)), (700, 5000, F))])
for s in SUBS:
    if s not in ('bedplate', 'frame', 'shaft'): put(s, [('stand', box(50, 50, 100, (0, 0, 50)), (3000+300*SUBS.index(s), 0, Z))])
r = subprocess.run([sys.executable, os.path.dirname(os.path.abspath(__file__))+'/meet.py', '--folder', D, '--jobs', '1'], env=dict(os.environ, MEET_MEMO=D+'/memo.npz'), capture_output=True, text=True); h = json.load(open(D+'/meet/summary.json')); t = open(D+'/meet/frame.md').read(); fl = open(D+'/meet/shaft.md').read()
want = [('two faults, both between subsystems', h['faults_between'] == 2 and h['faults_inside'] == 0), ('the bolt in solid metal', 'buried_bolt' in t), ('the sunk block, 10 mm in: 100 cm3', 'sunk_block' in t and '100.0 cm3' in t), ('the bolt in its hole is left alone', 'good_bolt' not in t), ('ball, foot over a hole and foot beside the plate float, nothing else does', h['floating'] == 3 and all(q in fl for q in ('floating_ball', 'foot_over_hole', 'foot_beside_plate'))), ('the foot on the floor plate stands', 'foot_on_plate' not in fl), ('a fault makes the program fail', r.returncode == 1)]
for w, ok in want: print('ok   ' if ok else 'WRONG', w)
sys.exit(not all(ok for _, ok in want))
