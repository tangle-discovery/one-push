"""Puts the findings of the outside lot (lot_outside.json) into the rows and cuts, in all rows, tests and checks named in `made` that nobody did and no source names.
  python validation/whys/outside_apply.py [write]        Only the eight groups in MINE."""
import json, glob, os, re, sys
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); W = 'write' in sys.argv
T = r"(?:\b(?:tested|load-tested|crack-tested|pressure-tested|proof-loaded|proved|calibrated|X-ray(?:ed)?|ultrasound|searched for cracks|crack tested|checked|inspected|tried on|measured by)\b)"
CUT = re.compile(r"(?:,\s*(?:and |then )?|;\s*|\s+and\s+(?=(?:load-|crack-|pressure-)?(?:tested|calibrated|checked|proved)|load tested|pressure tested|crack tested))[^,;.]*?" + T + r"[^,;.]*")
N = ' The lettering we drew cannot be read.'          # every data_plate_* of the kit has the same row of marks
MORE = {('pipes', 53): dict(made='Pipe 76, bent and flanged, in three pieces.'),
('air', 40): dict(does='Plates meant for the name of a part, its limits and its next test.' + N, without='The parts would have no plates.', made='Sheet etched and lacquered, riveted at the corners.'),
('exhaust', 17): dict(name='plates of the receiver', does='Plates meant for the number of the cylinder or the name of the part.' + N, without='The receiver and its branches would have no plates.', made='Sheet printed and riveted at the corners.', size='size chosen for reading at two metres, assumed; no readable text on them'),
('pipes', 42): dict(does='Plates meant for the names of pipe and valve.' + N, without='Pipe and valve would have no plates on them.', size='45 to 200 wide, assumed; no readable text on them'),
('wiring', 28): dict(does='Plate meant for what is in the box and which drawing shows it.' + N, without='The box would have no name plate on it.', made='Etched sheet, held by four blind rivets.'),
('fuel', 56): dict(made='Letters etched into sheet, holes punched, fixed with small rivets.'), ('air', 19): dict(made='Soft metal cast round a threaded steel core.'),
('exhaust', 8): dict(made='Cold-headed from wire, with rolled threads.'), ('pipes', 80): dict(made='Bent from flat bar, drilled, welded to a foot plate and painted.'),
('pipes', 116): dict(made='Painted steel pipe with flanges and a cock at each low point.'), ('pipes', 119): dict(made='Painted steel pipe laid with a fall, flanged.'),
('pipes', 120): dict(made='Painted tube with screwed couplings and a cock at each place.'), ('pipes', 125): dict(made='Painted steel pipe with a fall, flanged for cleaning.'),
('turbo', 1): dict(made='Milled from one forging on a five-axis machine.'), ('turbo', 46): dict(made='Arms welded from plate, cans from tube, springs coiled.'),
('fuel', 16): dict(made='Forged in one piece with its shank, thread rolled.'), ('hall', 10): dict(made='Bottles forged, pipe bent and flanged, and all of it mounted on the rack.')}
MINE = 'air exhaust fuel gallery hall pipes turbo wiring'.split()          # the other eight groups are gone through by another reader
D = {g: json.load(open(g)) for g in (f'{R}/dense/know/{s}.json' for s in MINE)}; a = 0
for r in json.load(open(R + '/validation/whys/lot_outside.json'))['rows']:
    if r['verdict'] != 'falls' or os.path.basename(r['file'])[:-5] not in MINE: continue
    q = D[R + '/' + r['file']][r['index']]; assert q['name'] == r['name'] or q['name'] == r['change'].get('name', {}).get('new'), r['name']
    for f, c in r['change'].items():
        o, k = (q['size'], 'from') if f == 'size.from' else (q, f)
        if o[k] == c['new']: continue
        assert o[k] == c['old'] or (os.path.basename(r['file'])[:-5], r['index']) in MORE, (r['file'], r['index'], f); o[k] = c['new']; a += 1
print(a, 'fields from the outside lot')
for (s, i), c in MORE.items():
    q = D[f'{R}/dense/know/{s}.json'][i]
    for f, v in c.items():
        if f == 'size': q['size']['from'] = v
        else: q[f] = v
n = 0
for g, d in D.items():
    if os.path.basename(g)[:-5] not in MINE: continue
    for i, q in enumerate(d if isinstance(d, list) else []):
        m = re.sub(r'\s+([.,;])', r'\1', CUT.sub('', q['made'])).strip()
        if not m.endswith('.'): m += '.'
        if m != q['made'] and (re.search(T, q['made'])):
            n += 1; print(os.path.basename(g)[:-5], i, '|', q['made'], '\n      ->', m, '' if len(m) >= 40 else 'SHORT', 'STILL' if re.search(T, m) else ''); q['made'] = m
print(n, 'rows cut')
if W:
    for g, d in D.items():
        s = open(g).read(); t = json.dumps(d, indent=1, ensure_ascii=False) + ('\n' if s.endswith('\n') else '')
        if t != s: open(g, 'w').write(t)
