"""The parts list of the whole machine: dense/parts.csv, one line for every kind of piece.   python dense/parts.py
Count = pieces placed. Mass = volume of the closed solid times a usual density for the material (table MAT; both are our choice, not the maker's). Size = the piece's own box, longest side first."""
import os, re, csv, json, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from layout import SUBS
from motion import npz
# material of the builders -> (words, density g/cm3)
MAT = dict(cast=('cast iron or cast steel, bare', 7.2), cast_paint=('cast iron, painted', 7.2), paint_grey=('steel, painted grey', 7.85), paint_green=('steel, painted green', 7.85), paint_blue=('steel, painted navy blue', 7.85), paint_cream=('steel, painted cream', 7.85), paint_red=('steel, painted red', 7.85), paint_yellow=('steel, painted yellow', 7.85), paint_white=('steel, painted white', 7.85),
  turned=('steel, turned', 7.85), ground=('steel, ground', 7.85), chrome=('steel, chromium plated', 7.85), forged=('forged steel', 7.85), steel=('steel', 7.85), stainless=('stainless steel', 7.9), galv=('steel, galvanised', 7.85), black_bolt=('high-tensile steel, blackened', 7.85), zinc_bolt=('steel, zinc plated', 7.85), brass=('brass', 8.5), bronze=('bronze', 8.8), copper=('copper', 8.9), white_metal=('white metal (tin-based bearing alloy)', 7.4),
  rubber=('rubber', 1.2), gasket=('gasket sheet', 1.8), cladding=('aluminium-zinc coated sheet steel', 7.85), lagging=('mineral wool', .15), glass=('glass', 2.5), dial=('aluminium, printed', 2.7), plate_text=('aluminium, engraved', 2.7), cable_black=('copper cable, black sheath', 2.5), cable_grey=('copper cable, grey sheath', 2.5), hose=('rubber hose with braid', 2.5), plastic_red=('plastic, red', 1.2), plastic_black=('plastic, black', 1.2), lamp_glow=('lamp', .5), hot_steel=('heat-resisting steel', 7.9), oil=('oil', .9))
NAMES = [(r'^hex_m(\d+)_(\d+)', r'hexagon bolt M\1 x \2'), (r'^cap_m(\d+)_(\d+)', r'socket-head screw M\1 x \2'), (r'^stud_m(\d+)_0', r'stud M\1'), (r'^stud_m(\d+)_(\d+)_(\d+)', r'stud M\1, \2 and \3 long'), (r'^nut_m(\d+)', r'nut M\1'), (r'^washer_m(\d+)', r'washer M\1'), (r'^bolt_m(\d+)x(\d+)', r'bolt M\1 x \2'), (r'^capscrew_m(\d+)', r'socket-head screw M\1'), (r'^flange_([\d.]+)_([\d.]+)', r'pipe flange \2 for pipe \1'), (r'^gasket_([\d.]+)_([\d.]+)', r'flange gasket \2 for pipe \1'),
  (r'^clamp_half_([\d.]+)', r'half of pipe clamp \1'), (r'^clamp_foot_([\d.]+)_(\d+)', r'foot of pipe clamp \1, \2 high'), (r'^cable_clip_([\d.]+)', r'cable clip \1'), (r'^thermo_(pocket|case|glass)_(\d+)', r'thermometer \2, \1'), (r'^gauge_(case|dial|needle|glass|stem)_(\d+)', r'pressure gauge \2, \1'), (r'^valve_(body|bonnet|spindle)_(\d+)', r'stop valve \2, \1'), (r'^handwheel_(\d+)', r'handwheel \1'), (r'^data_plate_(\d+)x(\d+)', r'data plate \1 x \2'), (r'^rivet_(\d+)', r'rivet \1')]
def words(kind):
    for a, b in NAMES:
        m = re.match(a, kind)
        if m: return m.expand(b)+(' ('+kind[m.end():].strip('_').replace('_', ' ')+')' if kind[m.end():].strip('_') else '')
    return re.sub(r'\bm(\d+)\b', r'M\1', re.sub(r'\s+', ' ', re.sub(r'(?<=\d)p(?=\d)', '.', kind).replace('_', ' '))).strip()
def given(note):
    """a solid that stands for something lighter (fins, wool, a coil) says so in its note: [mass 4550 kg: printed, manual part 1 p. 2-3]. That mass counts instead of volume times density; the text stays in the list"""
    q = re.search(r'\[mass ([\d.]+) kg: [^\]]+\]', note or ''); return float(q[1]) if q else None
def volume(v, f): a, b, c = (v[f[:, i]].astype(float)-v.mean(0) for i in range(3)); return abs(float((a*np.cross(b, c)).sum()))/6
def rows():
    try: MO = json.load(open(HERE+'/motion.json'))['kinds']
    except OSError: MO = {}
    R = []
    for s in SUBS:
        if not os.path.exists(npz(s)): print('missing', s); continue
        d = np.load(npz(s)); n = np.bincount(d['part'], minlength=9999)
        for i, q in enumerate(json.loads(str(d['meta']))):
            if not n[i]: continue
            v, f = d[f'v{i}'], d[f'f{i}']; w, rho = MAT.get(q['material'], (q['material'], 7.85)); kg = given(q.get('note', '')) or volume(v, f)*rho/1e6; size = np.sort(v.max(0)-v.min(0))[::-1]; g = MO.get(s, {}).get(q['name'], 'still')
            R.append(dict(name=words(q['name']), subsystem=s, material=w, count=int(n[i]), kg=kg, size=size, kind=q['name'], moves=g if isinstance(g, str) else '/'.join(sorted(set(g))), note=q.get('note', '')))
    return R
if __name__ == '__main__':
    R = rows(); R.sort(key=lambda r: (SUBS.index(r['subsystem']), -r['kg']*r['count'])); p = HERE+'/parts.csv'
    with open(p+'.tmp', 'w', newline='') as h:
        c = csv.writer(h); c.writerow(['part', 'subsystem', 'material', 'count', 'mass of one, kg', 'mass of all, kg', 'length mm', 'width mm', 'height mm', 'moves with', 'kind in dense/out', 'note'])
        for r in R: c.writerow([r['name'], r['subsystem'], r['material'], r['count'], f"{r['kg']:.4g}", f"{r['kg']*r['count']:.4g}", *(f'{x:.1f}' if x < 10 else f'{x:.0f}' for x in r['size']), '' if r['moves'] == 'still' else r['moves'].replace('_', ' '), r['kind'], r['note']])
    os.replace(p+'.tmp', p); t = {}
    for r in R: a = t.setdefault(r['subsystem'], [0, 0, 0]); a[0] += 1; a[1] += r['count']; a[2] += r['kg']*r['count']/1000
    print('  '.join(f'{s} {a[2]:.0f} t' for s, a in t.items())); print(f"{len(R)} kinds, {sum(r['count'] for r in R)} pieces, {sum(a[2] for a in t.values()):.0f} t: dense/parts.csv")
