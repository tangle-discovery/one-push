"""Do the switches of the order's programs stop on a name that matches nothing, and do the programs say first what they do?   python dense/order/prove_test.py     the last part loads the solids; exit 1 when one check fails"""
import collections, os, subprocess, sys, json, tempfile; H = os.path.dirname(os.path.abspath(__file__)); bad = 0
O = json.load(open(H+'/unit.json')); C = O['unit']['position']; first = next(q for q in O['steps'] if q['moves']); kind = next(iter(first['moves'][0]['pieces']))
P = ['prove.py', '--order', H+'/unit.json', '--list', '--out', os.path.join(tempfile.gettempdir(), 'part.json')]; W = ['whole.py', '--unit', '4']
def run(name, args, fails, say, lacks=None):
    global bad
    r = subprocess.run(([sys.executable, H+'/'+args[0]] if args[0].endswith('.py') else ['bash', H+'/'+args[0]])+args[1:], capture_output=True, text=True, timeout=300); t = r.stdout+r.stderr; ok = (r.returncode != 0) == fails and say in t and not (lacks and lacks in t) and 'Traceback' not in t; bad += not ok; print('ok    ' if ok else 'FAILED', name, '' if ok else f'| exit {r.returncode}: {t[-400:]}')
E = 'matches nothing'
run('prove: a step that is not there', P+['--step', 'tie_chekc'], True, E)
run('prove: one right step and one wrong', P+['--step', first['id']+',nonsense'], True, E)
run('prove: an empty step', P+['--step', ''], True, E)
run('prove: a step of another cylinder', P+['--step', first['id'].rsplit('_', 1)[0]+'_9'], True, E)
run('prove: a cylinder that is not there', P+['--cyl', '15'], True, 'positions 1 to 14')
run('prove: a cylinder the file does not hold', P+['--cyl', str(C % 14+1)], True, 'leave no step')
run('prove: a kind that is not there', P+['--kind', 'frame.no_such_nut'], True, E)
run('prove: a part may not overwrite the whole proof', ['prove.py', '--order', H+'/unit.json', '--list', '--step', first['id']], True, 'needs its own --out')
run('prove: a folder without solids', P+['--folder', H], True, 'no solids')
run('prove: a right step, named alone', P+['--step', first['id']], False, 'PROVES A PART ONLY: 1 steps: '+first['id'])
run('prove: the same without its cylinder', P+['--step', first['id'].rsplit('_', 1)[0]], False, 'PROVES A PART ONLY: 1 steps: '+first['id'])
run('prove: a right kind', P+['--kind', kind], False, 'PROVES A PART ONLY')
run('prove: the whole file, solids named', P, False, f'PROVES the whole file: {len(O["steps"])} steps')
run('prove: the solids are printed', P, False, 'SOLIDS')
run('whole: a last step that is not there', W+['--to', 'tie_chekc'], True, E)
run('whole: a cylinder that is not there', ['whole.py', '--unit', '0'], True, 'positions 1 to 14')
run('order: a last step that is not there', ['order.py', '--to', 'tie_chekc'], True, E)
run('prove: a share that is not there', P+['--part', '5/4'], True, 'k from 1 to n')
run('prove: a journal that is not there', P+['--also', '/no/such.jsonl'], True, 'no such journal')
run('farm: a word it does not know', ['far.sh', 'untt', 'unit'], True, 'nothing was sent')
run('farm: neither unit nor whole', ['far.sh', 'prove', 'untt', '4'], True, 'nothing was sent')
run('farm: no number of parts', ['far.sh', 'prove', 'unit'], True, 'nothing was sent')
run('farm: steps without names', ['far.sh', 'steps', 'tie_check'], True, 'nothing was sent')
os.environ['DRY'] = '1'; run('farm: three parts, dry', ['far.sh', 'prove', 'unit', '3'], False, '-3-of-3'); del os.environ['DRY']
sys.path.insert(0, H); import switch, whole
ids = [q['id'] for q in O['steps']]; cost = [1+len(q['moves']) for q in O['steps']]; got = [s for k in range(1, 7) for s in switch.share('--part', f'{k}/6', ids, cost)]; ok = got == ids; bad += not ok; print('ok    ' if ok else 'FAILED', 'six shares together are every step, each once and in order')
k = [u['id']+'_4' for u in whole.UNIT]; ok = switch.chosen('--to', 'tie_check', k) == ['tie_check_4']; bad += not ok; print('ok    ' if ok else 'FAILED', 'whole: --to tie_check ends at tie_check_4 (the fault of 24 December: it ran to the end)')
# the judge itself, on the real solids: every fault an examiner found in it on 24 December is planted here
import numpy as np, prove, fleet; from calm import calm; calm(1); from engine import Engine; E = Engine(None, 1); nm = np.array(E.name, object)[E.k]; at = lambda n, c=4: [int(i) for i in np.flatnonzero(nm == n) if E.cyl[i] == c]
def case(name, ok, say=''):
    global bad
    bad += not ok; print('ok    ' if ok else 'FAILED', name, '|', say, flush=True)
V = lambda idx, legs, stand: prove.verdict(E, idx, legs, stand); ways = lambda i, s=1: tuple(s*E.T[i][:3, 2])
cover, studs = at('cover.cylinder_cover'), at('cover.cover_stud')
v = V(cover, [(1, 0, 0, 8), (0, 0, 1, 800)], studs); case('a cover 8 mm out of line over its studs is blocked', v[0] == 'blocked', f"{v[0]}, {len({q['blocker'] for q in v[1]})} studs bitten, {max([q['wide'] for q in v[1]], default=0)} wide")
v = V(cover, [(0, 0, 1, 800)], studs); case('the same cover straight up is clear', v[0] == 'clear', v[0])
n = at('cover.hydraulic_stud_nut')[0]; own = min(studs, key=lambda j: np.linalg.norm((E.c[j]-E.c[n])[:2])); v = V([n], [(0, 0, 1, 900)], [own]); case('a nut along the thread it sits on is clear', v[0] == 'clear', v[0]); v = V([n], [(3, 0, 0, 3), (0, 0, 1, 900)], [own]); case('a nut pushed 3 mm sideways on its stud is refused', v[0] in ('blocked', 'shares space'), v[0])
clip, bolts = [int(i) for i in np.flatnonzero(nm == 'gallery.grating_clip')], [int(i) for i in np.flatnonzero(nm == 'gallery.grating_clip_bolt')]; got = []
for b in bolts[::40]:
    j = min(clip, key=lambda k: np.linalg.norm(E.c[k]-E.c[b]))
    if not ((E.lo[j] < E.hi[b]) & (E.hi[j] > E.lo[b])).all(): continue          # the clip next to it, not the one it holds
    r = [V([b], [(0, 0, s, 90)], [j])[0] for s in (1, -1)]; got.append(r)
case('a hook bolt goes through its clip neither with its head nor with its hook', len(got) > 10 and all(r == ['blocked', 'blocked'] for r in got), f'{len(got)} bolts, {got[:2]}')
lid, fl = at('valve.bellows_mattress_half'), at('valve.exhaust_flange_bolt'); r = [V([i], [(*ways(i, s), 150.)], lid) for i in fl for s in (1, -1)]; r = [q[0] for q in r if q[0] != 'clear']; case('a bolt under a lagging mat is blocked, not unjudged', bool(r) and set(r) == {'blocked'}, str(collections.Counter(r)))
v = V(lid[:1], [(1, 0, 0, 900)], [i for i in range(E.n) if E.cyl[i] == 4 and nm[i].startswith('valve.') and i not in lid]); case('the mat itself, pushed through the valve, is not judged', v[0] == 'not judged', v[0])
good = dict(whole_file=True, not_judged_yet=[], order_made_on_other_solids=[], crane=[], bad_cases=[dict(case='x', caught=True)]); case('a proof without a fault is well', prove.unwell(good) == [])
st = lambda q, n=1: dict(id=q, moves=[1]*n); L = dict(steps=[st('a'), st('b'), st('look', 0)], together=[dict(back='b'), dict(back='a')]); case('putting together, every step once and backwards', prove.back(L) == [])
for q, tg in (('a step that never comes back', ['b']), ('a step that comes back twice', ['b', 'a', 'a']), ('steps that come back in the wrong order', ['a', 'b']), ('no list at all', [])): r = prove.back({**L, 'together': [dict(back=i) for i in tg]}); case(q, len(r) == 1, str(r))
def loads(idx, **k): P = prove.Proof(E, None); return P.load(dict(idx=np.array(idx), st=dict(id='t', **k), legs=[(0, 0, 1, 500)], stays=False))
r = loads(cover, people=4); case('a cover carried by hand is refused', bool(r), str(r)); case('the same on the crane passes', loads(cover, people=4, lift='engine room crane') is None)
blk = [int(i) for i in np.flatnonzero(np.char.startswith(nm.astype(str), 'block.cylinder_block'))][:1]; r = loads(blk, lift='engine room crane'); case('a cylinder block on the 11.5 t crane is refused', bool(r), str(r)); case('the same on the crane of the yard passes', loads(blk, lift='crane of the works or the yard') is None)
def hook(up, x=0, **k): P = prove.Proof(E, dict(hook=13000)); return P.under(dict(idx=np.array(cover), st=dict(id='t', people=3, **k), legs=[(0, 0, 1, up)]+([(1, 0, 0, x)] if x else [])))
top = float(E.hi[cover].max(0)[2]); case('a lift that ends 100 over the hook is refused, 100 under it passes', not hook(13100-500-top, lift='engine room crane')['ok'] and hook(12900-500-top, lift='engine room crane')['ok']); case('a load carried 3000 to the exhaust side is out of reach', not hook(500, 3000, lift='engine room crane')['ok']); case('the crane is asked also when the step names no tackle, and not for another hoist', hook(500, lift='chain hoist 3.2 t') is None)
prove.RULES = prove._rules()
def small(steps, only=None): P = prove.Proof(E, dict(steps=steps, together=[], hook=13000)); P.only = only; P.journal = {}; P.open = []; return P
def bst(i, idx, legs, **k): return dict(id=i, do='', tool='hand', people=2, moves=[dict(pieces=E.pack([j]), out=legs) for j in idx], **k)
def parked(shift, who=cover): P = small([bst('bench_t_4', [n], [[0, 0, 1, 900]], bench='t', unit=4, places=[dict(pieces=E.pack(who), shift=shift)]), bst('bench_u_4', cover, [[0, 0, 1, 900]], bench='t', unit=4)]); P.run(); return [r['verdict'] for r in P.rows if r['step'] == 'bench_t_4']
up, up2, up3, off = [parked(q) for q in ([0, 0, 600], [0, 0, 600], [0, 0, 600], [3000, 0, 0])]; case('a cover parked 600 higher on the bench stops the nut under it', up == ['blocked'], str(up)); case('asked three times the answer is the same three times', up == up2 == up3, f'{up} {up2} {up3}'); case('the same cover parked 3000 aside does not', off == [], str(off))
def answers(P): return sorted(json.dumps(q, sort_keys=True, default=lambda v: v.item()) for k in prove.LISTS for q in getattr(P, k))
places = dict(a=[0, 0, 600], b=[3000, 0, 0], c=[0, 0, 600], d=[0, 0, 0], e=[0, 0, 600]); one = [bst(f'bench_{q}_4', [ws[0]], [[0, 0, 1, 900]], bench=q, unit=4, places=[dict(pieces=E.pack(cover), shift=v)]) for (q, v), ws in zip(places.items(), [[n]]*5)]
gear = [x for q, v in zip(one, places) for x in (q, bst(f'bench_{v}2_4', cover, [[0, 0, 1, 900]], bench=v, unit=4))]
engine_steps = [dict(id=f'e{k}', do='', tool='socket', people=2, crank=c, crank_of=4, moves=[dict(pieces=E.pack([int(j)]), out=[[0, 0, 1, 300]]) for j in js]) for k, (c, js) in enumerate(((90, at('piston.foot_stud_cap')[:3]), (0, at('cover.hydraulic_stud_nut')[1:4]), (90, at('piston.foot_stud_cap')[3:6])))]; whole = gear[:4]+engine_steps[:1]+gear[4:]+engine_steps[1:]
def asked(steps, mix=None, only=None, e=None): P = prove.Proof(e or E, dict(steps=steps, together=[], hook=13000, unit=dict(position=4))); P.only = (only, None) if only else None; P.mix = mix; P.journal = {}; P.open = []; P.run(); return P
first = answers(asked(whole)); mixed = [answers(asked(whole, k)) for k in (1, 2, 3)]; case('a small unit, bench and engine, judged forwards and in three shuffled orders gives the same list', len(first) > 3 and all(m == first for m in mixed), f'{len(first)} lines; {[len(m) for m in mixed]}')
alone = sorted(x for q in whole for x in answers(asked(whole, only=[q['id']], e=Engine(None, 1)))); case('every step of it alone in a new engine gives the same as in the row', alone == first, f'{len(alone)} lines and {len(first)}')
try: parked([0, 0, 600], own and [own]); case('a stranger in `places` stops the program', False)
except SystemExit as e: case('a stranger in `places` stops the program', 'do not stand on its bench' in str(e), str(e)[:90])
n0 = [int(i) for i in np.flatnonzero(nm == 'cover.nut_m6')[:1]]
for q, want in (('hand', 1), ('spanner', 0), ('ring spanner', 0), ('socket', 0)): r = small([dict(id='x', do='', tool=q, people=2, moves=[dict(pieces=E.pack(n0), out=[[0, 0, 1, 1]])])]); r.F = fleet.Fleet(E, 1); r.read(); case(f'a nut that leaves in a step with the tool "{q}" is {"" if want else "not "}listed as one whose tool nobody tries', len(r.bare) == want, str(r.bare))
def tool_room(i, stand): P = prove.Proof(E, None); P.F = fleet.Fleet(E, 1); P.t = 0; P.F.gone[:] = -1; P.F.gone[stand] = np.inf; return P.room(i, 'socket')
def beside(nut, wall, n):          # the first n places where the piece `nut` has the piece `wall` within 125 mm and no tool has room with all that stands round it; and the same places with only that piece gone
    N, B, r = np.flatnonzero(nm == nut), np.flatnonzero(nm == wall), []
    for i in N:
        near = np.flatnonzero((E.lo < E.c[i]+300).all(1) & (E.hi > E.c[i]-300).all(1)); near = near[near != i]; w = near[np.isin(near, B)]
        if not len(w) or not ((E.lo[w] < E.c[i]+125) & (E.hi[w] > E.c[i]-125)).all(1).any(): continue
        a = tool_room(int(i), near)
        if a and any(j in w for j, _ in a): r.append((E.id(int(i)), a[0][1], tool_room(int(i), np.setdiff1d(near, w))))
        if len(r) == n: break
    return r
for a, b in (('cover.nut_m6', 'cover.service_upright'), ('cover.bolt_m8x22', 'gallery.kick_strip_2450')): r = beside(a, b, 2); case(f'no tool of the standards goes on {a} beside {b}; with that piece away one does', len(r) > 0 and all(q[2] == [] for q in r), str(r))
def walled(gap):          # a real nut with nothing round it but a real flat bar, set up on both sides of it, `gap` from its middle: asks for no drawing in which such a place happens to be left
    i = int(np.flatnonzero(nm == 'cover.nut_m6')[0]); W = [int(j) for j in np.flatnonzero(np.char.startswith(nm.astype(str), 'gallery.kick_strip_24'))[:2]]; keep = E.T[W].copy(); z = E.T[i][:3, 2]; a = np.cross(z, np.eye(3)[int(np.argmin(np.abs(z)))]); a /= np.linalg.norm(a); b = np.cross(z, a)
    for j, s in zip(W, (1, -1)):
        h, m = E.h[E.k[j]], E.m[E.k[j]]; o = np.argsort(h); R = np.zeros((3, 3)); R[:, o[0]], R[:, o[1]], R[:, o[2]] = a, z, b
        if np.linalg.det(R) < 0: R[:, o[2]] *= -1
        E.T[j, :3, :3] = R; E.T[j, :3, 3] = E.c[i]+s*(gap+h[o[0]])*a-R@m
    E.boxes(np.array(W)); r = tool_room(i, W); E.T[W] = keep; E.boxes(np.array(W)); return r
r7, r60 = walled(6.5), walled(60.); case('a nut 6.5 mm from a bar on either side has no room for any tool, 60 mm away it has', len(r7) > 0 and r60 == [], f'{r7} {r60}')
cap = at('piston.foot_stud_cap')[:1]; doors = [int(i) for i in np.flatnonzero(np.char.startswith(nm.astype(str), 'frame.door_')) if abs(E.c[i][1]-5040) < 900 and E.c[i][2] < 5000]; B = bst('b', cap, [[0, 0, 1, 60]])
P = small([B]); P.F = fleet.Fleet(E, 1); P.read(); r = P.outside(); case('a cap taken off inside the closed crankcase has no way out', len(r) == 1, str(r)); P = small([dict(id='a', do='', tool='hand', people=2, moves=[dict(pieces=E.pack(doors), out=[[-1, 0, 0, 3000]])]), B], (['b'], None)); P.F = fleet.Fleet(E, 1); P.read(); r = P.outside(); case('with the doors of this cylinder off it has one', r == [], f'{len(doors)} pieces of the doors; {r}')
for k, w in dict(together_wrong=['x'], blocked=1, not_judged=1, hang_in_the_air=1, order_made_on_other_solids=['pipes'], tools_without_room=1, screws_without_tested_tool=1, not_judged_yet=['a_4'], whole_file=False, crane=[1], share_space_at_rest=1, bad_cases=[dict(case='x', caught=False)]).items(): case(f'not well: {k}', len(prove.unwell({**good, k: w})) == 1, '; '.join(prove.unwell({**good, k: w})))
print('all checks passed' if not bad else f'{bad} FAILED'); sys.exit(bad > 0)
