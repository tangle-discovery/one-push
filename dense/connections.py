"""Every pipe that ends on the engine: the maker's list and places against our solids.   python dense/connections.py   prints the table, writes dense/connections.md and connections.json; ends with 1 while a line is open

Sources, all in the RT-flex96C-B Marine Installation Manual, part 1:
  M = Pipe Connection Plan 14RT-flex96C-B, drawing DAAD017923 b (2011), p. 16-138 to 16-141, and its forerunner 107.407.532/.534/107.359.559 (2008), p. 16-37 to 16-40. Both are drawn for MET turbochargers.
  T = Pipe Connection Plan 10RT-flex96C-B with three TPL85-B, internal oil system, p. 16-41 to 16-43: used only where a line belongs to the turbochargers, because ours are TPL85-B.
All numbers are printed on these sheets, none is scaled; they are kept once, in maker.json (entries `pipe.*`). X to the exhaust side, Y from cylinder 14 to cylinder 1, Z above the shaft, mm. The place is the middle of the face of the flange on the engine.
On these sheets the engine ends at a flange, with a blank mating flange bolted on, which the yard drills for its own pipe; screwed connections come complete. The ship's side begins there.
Our solid meets a line when pipes.py declares a port `conn_<number>` within 5 mm of the place, facing the same way within 5 degrees, with the same nominal bore."""
import json, os, sys
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
# number, what, sheet, how ours runs. Place, facing, bore and flange are not repeated here: they come from maker.json
WHAT = [
 ('1', 'cylinder cooling water in', 'M', 'one main outside the platform, fed in the middle; the branch passes under the upper platform'),
 ('2', 'cylinder cooling water out', 'M', 'the same'),
 ('5', 'cooler water in', 'M', 'two mains outside the coolers under the lower platform, fed in the middle'),
 ('7', 'cooler water out, with air vent', 'M', 'the same'),
 ('11', 'oily water from the air receiver', 'M', 'collects the drains of the air receiver; the cocks in the scavenge space drain into the receiver'),
 ('12', 'draining of jackets and coolers', 'M', 'small drain main under both jacket mains'),
 ('13', 'flushing oil of the automatic filter', 'M', 'pipe from the place of the automatic filter to the edge'),
 ('14', 'washing water in, turbochargers and coolers', 'M', 'small main with a branch to each turbocharger and cooler'),
 ('16', 'air vent of the jacket water', 'M', 'from the high point of the outlet main, over the exhaust receiver'),
 ('19', 'condensate of separators and coolers', 'M', 'main falls to the driving end'),
 ('20', 'washing water from the coolers', 'M', 'main falls to the driving end'),
 ('21', 'washing water from the turbochargers', 'T', 'main falls to the driving end and takes the casing drains of the turbochargers'),
 ('23', 'common dirty oil, exhaust side', 'M', 'short pipe to the edge'),
 ('23b', 'common dirty oil, fuel side', 'M', 'short pipe to the edge'),
 ('24', 'system oil in', 'M', 'enters at the free end on the exhaust side; the way along the engine is not on the sheets and is ours'),
 ('25', 'dirty oil from the piston underside, driving half', 'M', 'main under the lower platform in two halves'),
 ('25b', 'dirty oil from the piston underside, free half', 'M', 'the same'),
 ('26', 'cylinder oil in', 'M', 'main under the upper platform'),
 ('27', 'crosshead oil in', 'M', 'a main of its own on the fuel side, crossing at the free end; the way is ours'),
 ('28', 'dirty oil of the rod glands, driving end', 'M', 'main under the lower platform, to both ends'),
 ('28b', 'dirty oil of the rod glands, free end', 'M', 'the same'),
 ('29', 'oil drain of the bedplate at cylinder 1', 'M', 'flange under the bedplate'),
 ('29b', 'oil drain of the bedplate at cylinder 5', 'M', 'the same'),
 ('29c', 'oil drain of the bedplate at cylinder 8', 'M', 'the same'),
 ('29d', 'oil drain of the bedplate at cylinder 11', 'M', 'the same'),
 ('30a', 'vent of the turbochargers, sealing air and oil mist', 'M', 'one main over the turbocharger platform, falling to the free end'),
 ('30c', 'vent of the crankcase', 'M', 'from the free end of the frame, held on the block'),
 ('31', 'fuel in', 'M', 'straight to the supply unit'),
 ('32', 'fuel out', 'M', 'straight from the supply unit'),
 ('33', 'fuel leakage of the rail unit, dirty', 'M', 'a pipe of its own under the upper platform'),
 ('34', 'fuel leakage of rail and supply unit, clean', 'M', 'a pipe of its own beside it'),
 ('35', 'carbon dioxide in, against fire in the air spaces', 'M', 'main with a branch to each piston underside'),
 ('37a', 'servo oil leakage of the supply unit, clean', 'M', 'from the floor of the servo gear casing, one of two pipes of their own'),
 ('37b', 'servo oil leakage of the supply unit, dirty', 'M', 'from the floor of the servo gear casing, one of two pipes of their own'),
 ('38', 'heating in, for fuel and leakage pipes', 'M', 'heating line beside the leakage pipes'),
 ('39a', 'heating out, leakage pipes', 'M', 'return of the same'),
 ('39b', 'heating out, fuel in and out', 'M', 'return of the heating of the fuel pipes'),
 ('40', 'working air in, for washing the coolers', 'M', 'small main beside the washing water'),
 ('41', 'starting air in', 'M', 'pipe to the flange of the starting air main'),
 ('42', 'starting air for control and air spring, 30 bar', 'M', 'reserve for the control air, through one reducing valve'),
 ('43', 'control air, 8 bar', 'M', 'through one reducing valve to the control air main'),
]
M_ = {q['id'][5:]: q['value'] for q in json.load(open(os.path.join(H, 'maker.json')))['entries'] if q['id'].startswith('pipe.')}
L = [(n, w, M_[n]['dn'], M_[n].get('flange'), M_[n]['at'], M_[n]['facing'], src, do) for n, w, src, do in WHAT]
LEFT_OUT = {'3, 4, 6, 8, 9, 10': 'empty lines of the maker\'s list', '15': 'vent of the condensate, optional', '17, 18': 'turbocharger oil in and out: only on engines with an outside oil system (p. 16-5); the 14-cylinder sheets say internal, so ours is fed and drained on the engine',
 '22': 'horizontal oil drain, optional; 29 is the standard', '30b': 'separate vent for each turbocharger, an addition to 30a', '36': 'empty', '44, 45': 'gas outlet and exhaust bypass: turbo and exhaust'}
FLOW = {'1': 655, '2': 655, '5': 1016, '7': 1016, '24': 1157, '27': 154, '31': 36}      # m3/h at full power, 14 cylinders, p. 7-2 to 7-4; 31 is the booster pump
BORE = {15: 12, 25: 20, 34: 25, 42: 32, 48: 40, 60: 50, 76: 65, 89: 80, 114: 100, 140: 125, 168: 150, 219: 200, 273: 250, 324: 300, 356: 350, 406: 400, 457: 450, 610: 600}
def ours():
    f = os.path.join(H, 'out', 'pipes.ports.json'); d = {}
    for q in (json.load(open(f)) if os.path.exists(f) else []): d.setdefault(q['name'], []).append(q)
    return d
def table():
    d = ours(); rows = []
    for n, what, dn, fl, at, to, src, do in L:
        new = d.get('conn_'+n); q = new[0] if new else None
        far = None if q is None else float(np.linalg.norm(np.subtract(q['at'], at))); b = None if q is None else BORE.get(q['od'], q['od'])
        ok = bool(new) and far <= 5 and b == dn and float(np.dot(q['to'], to)) > .996
        rows.append(dict(number=n, what=what, dn=dn, flange=fl, at=[round(float(v), 1) for v in at], facing=[round(float(v), 3) for v in to], source=src, flow=FLOW.get(n), ours=q and dict(port=q['name'], od=q['od'], at=q['at']), off=None if far is None else round(far), meets=ok, do=do))
    return rows
def main():
    R = table(); f = lambda p: '{:.0f}, {:.0f}, {:.0f}'.format(*p); out = ['# Pipes that end on the engine: the maker\'s list against ours', '', 'Written by `python dense/connections.py` from the solids; do not edit. Sources and meaning of the columns: top of that file.', '',
        '| no. | pipe | maker: bore | maker: place X, Y, Z | m3/h | ours: outside | ours: place | apart | meets | how ours runs |', '|---|---|---|---|---|---|---|---|---|---|']
    for r in R:
        o = r['ours']; out.append(f"| {r['number']} | {r['what']} | {r['dn']} | {f(r['at'])} | {r['flow'] or ''} | {o['od'] if o else 'none'} | {f(o['at']) if o else ''} | {r['off'] if o else ''} | {'yes' if r['meets'] else 'no'} | {r['do']} |")
    n = sum(r['meets'] for r in R); no = sum(r['ours'] is None for r in R); bore = sum(r['ours'] is not None and BORE.get(r['ours']['od'], r['ours']['od']) == r['dn'] for r in R)
    end = f"{len(R)} connections of the maker's: {n} met by ours, {len(R)-n} open. Of all {len(R)}, {no} have no connection of their own among our ports, {bore} have the right bore."
    out += ['', end, '', 'Lines left out:']+[f'- {k}: {v}' for k, v in LEFT_OUT.items()]
    open(os.path.join(H, 'connections.md'), 'w').write('\n'.join(out)+'\n'); json.dump(R, open(os.path.join(H, 'connections.json'), 'w'), indent=1); print('\n'.join(out[4:])); return 0 if n == len(R) else 1
if __name__ == '__main__': sys.exit(main())
