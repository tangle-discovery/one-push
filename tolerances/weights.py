"""Weights and lengths of our solids against the figures the maker prints. Volume times density, by the rule of dense/parts.py (a note [mass N kg: ...] counts instead of the volume there).
    . ~/shop/env.sh; python tolerances/weights.py       -> weights.json, weights.md     exit code 1: a line misses its limit, 2: a line names a solid that is not there
    python tolerances/weights.py --test                 a lighter and a missing part must be caught
Limits: 5 per cent for one body, 10 for an assembly, 1 for a length. WHICH SOLIDS BELONG TO A LINE IS DECIDED FROM THE WORDS OF THE TABLE, before the sum is looked at, and stands below with its reason.
A miss is a question to the part's owner, never a wish for metal: nobody adds material only to meet a number. What the crankshaft's webs weigh proves nothing, they were drawn to meet its printed total."""
import fnmatch, json, os, sys
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.dirname(os.path.abspath(__file__))+'/../dense']
import numpy as np, parts
from measure import S, HERE
import motion
motion.npz = lambda n: f'{S.out}/{n}.npz'; groups = motion.groups                    # the same solids as everything else here
FX = 'Wärtsilä RT-flex96C-B Marine Installation Manual, version a2, part 2, p. 18-3, column of 14 cylinders'; RT = 'Sulzer RTA96C Marine Installation Manual, issue V.04, the camshaft sister of this engine, '
JOINT = None
# id, words of the printed line, printed kg, printed length mm or None, source, one body or assembly, owner, solids {sub: (in, out)}, pieces it is divided by, side of the joint, reason
ALL14 = 14
ship = ['tank_top*', 'resin_chock*', 'hold_down_*', 'side_stopper*', 'turning_*', 'thrust_sleeve*', 'thrust_pad*', 'main_shell*', 'white_metal*', 'main_bearing_cap*', 'main_stud*', 'bearing_oil*', 'crankcase_grating*', 'oil_pan*', 'pan_joint*', 'grating*', 'slip_ring*', 'pinion_*', 'outer_bearing*', 'engaging_lever*', 'shift_*', 'lever_*', 'side_*', 'stopper*', 'wedge*']
LINES = [
 ('bedplate_drive', 'bedplate including bearing girders, driving-end half', 123500, 13270, FX, 'assembly', 'bedplate', {'bedplate': (['*'], ship)}, 1, 'DE', 'everything welded or bolted into the bedplate itself; left out: what the ship gives (tank top, chocks, bolts, stoppers), turning gear, thrust pads, shells, caps and studs, which the table of spares lists alone, oil pan, gratings'),
 ('bedplate_free', 'bedplate including bearing girders, free-end half', 107500, 12600, FX, 'assembly', 'bedplate', {'bedplate': (['*'], ship)}, 1, 'FE', 'as above'),
 ('shaft_drive', 'crankshaft, driving-end half', 214600, 13990, FX, 'assembly', 'shaft', {'shaft': (['main_journal', 'crankpin', 'crank_web_*', 'counterweight*', 'journal_with_coupling_flange', 'thrust_shaft', 'free_end_shaft'], [])}, 1, 'DE', 'the forgings and the weights bolted on; left out: gear wheel, flywheel, damper, coupling bolts, which come on later. The webs were drawn to meet the total, so this line shows only how the weight is shared out'),
 ('shaft_free', 'crankshaft, free-end half', 200000, 12950, FX, 'assembly', 'shaft', {'shaft': (['main_journal', 'crankpin', 'crank_web_*', 'counterweight*', 'journal_with_coupling_flange', 'thrust_shaft', 'free_end_shaft'], [])}, 1, 'FE', 'as above'),
 ('frame_drive', 'engine frame, complete (one welded block), driving-end half', 105000, 12390, FX, 'assembly', 'frame', {'frame': (['*'], ['tie_rod*', 'bearing_cap_*'])}, 1, 'DE', 'columns, walls, rails, doors and relief valves, for it says complete; left out: tie rods, which have their own line, and the lifting gear of the bearing caps'),
 ('frame_free', 'engine frame, complete (one welded block), free-end half', 106000, 12390, FX, 'assembly', 'frame', {'frame': (['*'], ['tie_rod*', 'bearing_cap_*'])}, 1, 'FE', 'as above'),
 ('tie_rod', 'tie rod', 1220, 9550, FX, 'body', 'frame', {'frame': (['tie_rod'], [])}, 32, '', 'the bare rod; the sheet does not say whether the nuts (103 kg for two) are in it'),
 ('block', 'cylinder block, complete with studs', 260400, 24780, FX, 'assembly', 'block, cover', {'block': (['cylinder_block*', 'block_end_closure*', 'gear_bay_*', 'fitted_joint_*', 'joint_bolt_*', 'end_closure_*', 'core_hole_*', 'block_foot_*', 'piston_underside_door_*', 'door_*', 'deck_*', 'scavenge_opening_*'], []), 'cover': (['cover_stud'], [])}, 1, '', 'the iron boxes, what closes them, their bolts and the studs of the covers; left out: liner_support_ring (a loose ring that comes in with the liner), liner, water jackets, lubricators'),
 ('liner', 'cylinder liner', 9620, 3240, FX, 'body', 'block', {'block': (['cylinder_liner'], [])}, 14, '', 'the bare liner'),
 ('cover', 'cylinder cover, complete with starting and fuel valve and the upper ring of the water guide', 10250, 2660, FX, 'assembly', 'cover, valve, fuel', {'cover': (['cylinder_cover', 'water_guide_jacket', 'guide_jacket_*', 'jacket_bolt*', 'injector_bush*', 'flank_bore_plug', 'cooling_bore_plug', 'starting_valve*', 'relief_valve*', 'relief_*', 'indicator_cock', 'cover_lifting_eye', 'cover_dowel', 'cover_joint_ring'], []), 'fuel': (['injector_*'], []), 'valve': (['*'], ['bellows*', 'thermo_*', 'exhaust_flange*', 'exhaust_gasket', 'mattress*'])}, 14, '', 'the words name only starting and fuel valve, but 2.66 m of length can only be cover and exhaust valve together, so the valve with its drive is in; left out: studs, insulation, pipes'),
 ('rod', 'connecting rod, complete', 7900, 4170, FX, 'assembly', 'running', {'running': ('rod', [])}, 14, '', 'everything that moves with the rod (dense/motion.py, group rod): rod, both caps, shells, studs, nuts'),
 ('crosshead', 'crosshead, complete with guide shoes', 7420, 1430, FX, 'assembly', 'running', {'running': ('crosshead', [])}, 14, '', 'everything of the running gear that moves with the crosshead: pin, shoes, strips, oil arm'),
 ('piston', 'piston, complete with rod', 5450, 4120, FX, 'assembly', 'piston', {'piston': ('crosshead', ['cooling_oil_*', 'crown_soot*', 'compression_shim*'])}, 14, '', 'everything of the piston that moves, rings too; left out: oil inside, soot, shims, the gland, which stands still. Length from the foot of the rod to the top of the crown; the studs in the foot reach some 136 further down')]
K = lambda id, words, kg, page, sub, kinds, n, owner, why='one piece', l=None, kind='body', out=(): LINES.append((id, words, kg, l, RT+page, kind, owner, {sub: (kinds, list(out))}, n, '', why))
K('main_shell', 'main bearing shell', 247, 'p. K-2 and K-4', 'bedplate', ['main_shell_lower', 'white_metal_lower'], 16, 'bedplate', 'one half with its lining: a whole ring of this size would weigh twice as much')
K('main_shell_drive', 'main bearing shell, driving end', 185, 'p. K-2 and K-4', 'bedplate', ['main_shell_lower_2', 'white_metal_lower_2'], 1, 'bedplate', 'as above, the short one')
K('main_cap', 'main bearing cover', 1001, 'p. K-2 and K-4', 'bedplate', ['main_bearing_cap'], 16, 'bedplate')
K('main_cap_drive', 'main bearing cover, driving end', 927, 'p. K-2 and K-4', 'bedplate', ['main_bearing_cap_2'], 1, 'bedplate')
K('main_stud', 'elastic bolt of the main bearing', 11.7, 'p. K-2', 'bedplate', ['main_stud'], 68, 'bedplate')
K('main_nut', 'round nut of the main bearing', 2.8, 'p. K-2', 'bedplate', ['main_stud_nut'], 68, 'bedplate', 'one piece. The same manual prints it 130 across and 95 high (p. K-4), as ours is drawn: steel of that size cannot weigh 2.8 kg, so its two figures disagree')
K('thrust_pad', 'thrust pad', 161, 'p. K-2 and K-5', 'bedplate', ['thrust_pad', 'thrust_pad_white_metal'], 14, 'bedplate', 'the pad with its lining')
K('cover_bare', 'cylinder cover without valves', 6890, 'p. K-2 and K-8', 'cover', ['cylinder_cover', 'injector_bush*', 'flank_bore_plug', 'cooling_bore_plug'], 14, 'cover', 'the cover with the plugs and bushes that stay in it')
K('cover_stud', 'elastic stud of the cylinder cover', 166, 'p. K-2 and K-9', 'cover', ['cover_stud'], 112, 'cover', 'the stud alone, the nut has its own line')
K('cover_nut', 'nut of the cover stud', 13.2, 'p. K-2', 'cover', ['hydraulic_stud_nut'], 112, 'cover')
K('valve', 'exhaust valve, complete with its drive', 3050, 'p. K-2 and K-12', 'valve', ['*'], 14, 'valve', 'cage, spindle, air spring, drive; left out: the bellows and the exhaust pipe joint behind the valve. The sister\'s drive is another one, and printed for one classification society only', kind='assembly', out=['bellows*', 'thermo_*', 'exhaust_flange*', 'exhaust_gasket', 'mattress*'])
K('top_end_cap', 'upper half of the top-end bearing of the connecting rod', 854, 'p. K-2 and K-14', 'running', ['crosshead_bearing_cap'], 14, 'running')
K('top_end_shell', 'shell of the top-end bearing', 202, 'p. K-3 and K-14', 'running', ['crosshead_shell_lower', 'crosshead_white_metal_lower'], 14, 'running', 'the lower half with its lining')
K('bottom_cover', 'lower bearing cover of the connecting rod', 1095, 'p. K-3 and K-14', 'running', ['bottom_end_cap'], 14, 'running')
K('bottom_stud', 'elastic stud of the bottom end', 70, 'p. K-3 and K-14', 'running', ['bottom_end_stud'], 28, 'running')
K('bottom_shell', 'shell of the bottom end', 91, 'p. K-3 and K-14', 'running', ['bottom_end_shell_lower', 'bottom_end_white_metal_lower'], 14, 'running', 'one half with its lining')
K('top_stud', 'elastic stud of the top end', 25.6, 'p. K-3', 'running', ['crosshead_stud_m80'], 56, 'running')
SAID = [('scavenge air receiver', 'the table prints none for 14 cylinders (12 cylinders: 21.45 m, 36.15 t); nothing to compare with'), ('flywheel', 'prints 4.17 m across for all and no mass for 14 cylinders')]
OVER = dict(frame_drive='column_*_flange*', frame_free='column_*_flange*', bedplate_drive='thrust_housing_lower|section_joint_flange')          # the printed length is taken over the welded block; doors, plates and vent pipes stand out further and are told beside it
LIMIT = dict(body=5., assembly=10.); LONG = 1.
def table(patch=None):
    out = []; d = S.sub('bedplate'); joint = 11375.; own = {}
    for n in ('bedplate', 'shaft', 'frame', 'block', 'cover', 'valve', 'fuel', 'running', 'piston'):
        q = S.sub(n); g = groups(n) if n in ('running', 'piston') else None; own[n] = {}
        for i, m in enumerate(q['m']):
            v, f = q['d'][f'v{i}'], q['d'][f'f{i}']; kg = parts.given(m.get('note', '')) or parts.volume(v, f)*parts.MAT.get(m['material'], ('', 7.85))[1]/1e6; w = np.flatnonzero(q['part'] == i) if 'part' in q else np.flatnonzero(q['d']['part'] == i); T = q['d']['T'][w].astype(float)
            c = (v.min(0)+v.max(0))/2; y = T[:, 1, :3]@c+T[:, 1, 3]; h = np.abs(T[:, :3, :3])@((v.max(0)-v.min(0))/2); C = T[:, :3, :3]@c+T[:, :3, 3]
            own[n][m['name']] = dict(kg=kg, y=y, lo=C-h, hi=C+h, group=[g[j] for j in w] if g else None, long=float((v.max(0)-v.min(0)).max()))
    if patch: patch(own)
    for id, words, kg, l, src, kind, owner, sel, n, side, why in LINES:
        tot, used, lo, hi, lost = 0., [], [], [], []
        for sub, (inn, no) in sel.items():
            if isinstance(inn, list): lost += [f'{sub}.{p}' for p in inn if not fnmatch.filter(own[sub], p)]
            for k, q in own[sub].items():
                if any(fnmatch.fnmatchcase(k, p) for p in no): continue
                w = np.array([a == inn for a in q['group']]) if isinstance(inn, str) else np.full(len(q['y']), any(fnmatch.fnmatchcase(k, p) for p in inn))
                if id == 'bedplate_drive': w &= q['y'] < own['bedplate']['thrust_housing_lower']['hi'][:, 1].max()          # behind the thrust housing stands only the turning gear
                if side: w &= (q['y'] > joint) if side == 'DE' else (q['y'] <= joint)
                if w.any(): tot += q['kg']*w.sum(); used.append((round(q['kg']*w.sum()/n, 2), f'{sub}.{k}')); lo.append(q['lo'][w]); hi.append(q['hi'][w])
        ends = [min(((q[:, 1].min(), k) for q, (_, k) in zip(lo, used)))[1], max(((q[:, 1].max(), k) for q, (_, k) in zip(hi, used)))[1]] if n == 1 and l and used else None; r = tot/n; miss = 100*(r-kg)/kg; L = None
        if l and used:
            if id == 'tie_rod' or id == 'liner': L = own[used[0][1].split('.')[0]][used[0][1].split('.')[1]]['long']
            elif id in OVER: w = [(a, b) for a, b, (_, k) in zip(lo, hi, used) if any(fnmatch.fnmatchcase(k.split('.')[1], p) for p in OVER[id].split('|'))]; L = float(max(b[:, 1].max() for a, b in w)-min(a[:, 1].min() for a, b in w)); why += f'; length taken over {OVER[id].replace("|", " and ")}, over everything that stands out it is {np.concatenate(hi)[:, 1].max()-np.concatenate(lo)[:, 1].min():.0f}'
            elif n == 1: L = float(np.concatenate(hi)[:, 1].max()-np.concatenate(lo)[:, 1].min())
            else: L = longest(own, sel, id)
        bad = ([f'names solids that are not there: {", ".join(lost)}'] if lost else [])+([f'weight {miss:+.1f} per cent, limit {LIMIT[kind]:g}'] if abs(miss) > LIMIT[kind] else [])+([f'length {100*(L-l)/l:+.1f} per cent, limit {LONG:g}'] if L and abs(L-l)/l*100 > LONG else [])
        out.append(dict(id=id, printed=words, printed_kg=kg, ours_kg=round(r, 1), miss_percent=round(miss, 1), printed_length_mm=l, ours_length_mm=None if L is None else round(L), length_ends_at=ends, limit_percent=LIMIT[kind], kind=kind, owner=owner, reason=why, source=src, heaviest=[[k, m] for m, k in sorted(used, reverse=True)[:8]], kinds=len(used), wrong=bad, missing=bool(lost)))
    return sorted(out, key=lambda q: -abs(q['miss_percent'])/q['limit_percent'])
def longest(own, sel, id):
    """length of an assembly of one cylinder along its own long way, from the pieces themselves"""
    pick = dict(cover=[('cover', 'cylinder_cover', 0), ('valve', 'actuator_cylinder', 0), ('valve', 'actuator_cover', 0)], rod=[('running', 'connecting_rod', 0), ('running', 'bottom_end_cap', 0), ('running', 'crosshead_bearing_cap', 0), ('running', 'bottom_end_stud', 0)], crosshead=[('running', 'crosshead_pin', 1), ('running', 'guide_shoe', 1), ('running', 'crosshead_end_cover', 1)], piston=[('piston', 'piston_rod', 0), ('piston', 'crown_forging', 0)])[id]
    s0, k0, _ = pick[0]; M = np.linalg.inv(S.at(s0, k0, 4)[0]); a, b = [], []; ax = 1 if id == 'crosshead' else 2
    for s, k, _ in pick:
        if s in own and k in own[s]:
            for T in S.at(s, k, 4): v = S.mesh(s, k)[0]; Q = M@T; z = v@Q[ax, :3]+Q[ax, 3]; a.append(z.min()); b.append(z.max())
    return float(max(b)-min(a))
def write(R):
    json.dump(dict(made_by='tolerances/weights.py', solids=S.stamps(), limits_percent=dict(LIMIT, length=LONG), lines=R, not_compared=[dict(line=a, why=b) for a, b in SAID]), open(HERE+'/weights.json', 'w'), indent=1, ensure_ascii=False); t = lambda x: f'{x:,.0f}'.replace(',', ' ') if x > 100 else f'{x:g}'; bad = sum(bool(q['wrong']) for q in R)
    M = ['# Our weights against the maker\'s', '', f'{len(R)} printed lines, {len(R)-bad} met, {bad} missed. Made by `python tolerances/weights.py`; worst first, measured against the limit: 5 per cent for one body, 10 for an assembly, 1 for a length. Weight is the volume of our solids times a usual density.', '', 'Two warnings. The webs of the crankshaft were drawn to meet its printed total weight, so that line proves nothing about them. And a miss is a question, not an order: metal is not added only to meet a number.', '', '| printed line | printed kg | ours kg | miss | printed length | ours | verdict |', '|---|---:|---:|---:|---:|---:|---|']
    M += [f"| {q['printed']} | {t(q['printed_kg'])} | {t(q['ours_kg'])} | {q['miss_percent']:+.1f} % | {q['printed_length_mm'] or ''} | {q['ours_length_mm'] or ''} | {'**'+'; '.join(q['wrong'])+'**' if q['wrong'] else 'met'} |" for q in R]+['', '## Which solids are counted, and why', '']+[f"- *{q['printed']}*: {q['reason']}. {q['kinds']} kinds, heaviest: {', '.join(f'{k} {t(m)}' for k, m in q['heaviest'][:5])} kg. {'The length runs from '+q['length_ends_at'][0]+' to '+q['length_ends_at'][1]+'. ' if q['length_ends_at'] else ''}Source: {q['source']}." for q in R]+['', '## Printed, but not compared', '']+[f'- {a}: {b}' for a, b in SAID]
    open(HERE+'/weights.md', 'w').write('\n'.join(M)+'\n')
if __name__ == '__main__':
    R = table()
    if '--test' in sys.argv:
        g = {q['id']: q for q in R}; ok = [q for q in R if not q['wrong'] and q['kind'] == 'body'][0]['id']; line = next(q for q in LINES if q[0] == ok); s, (ks, _) = next(iter(line[7].items())); bad = 0
        def light(o): o[s][ks[0]]['kg'] *= .85
        def gone(o): del o[s][ks[0]]
        for name, p in (('15 per cent lighter', light), ('left out', gone)): q = next(q for q in table(p) if q['id'] == ok); print('caught' if q['wrong'] else 'MISSED', f'{s}.{ks[0]}', name, q['wrong']); bad += not q['wrong']
        sys.exit(bad > 0)
    write(R)
    for q in R: print(f"{'MISS' if q['wrong'] else 'met '} {q['id']:17s} {q['owner']:18s} printed {q['printed_kg']:9g} ours {q['ours_kg']:9g} {q['miss_percent']:+6.1f} %  length {q['printed_length_mm'] or '-'} / {q['ours_length_mm'] or '-'}  {'; '.join(q['wrong'])}")
    sys.exit(2 if any(q['missing'] for q in R) else 1 if any(q['wrong'] for q in R) else 0)
