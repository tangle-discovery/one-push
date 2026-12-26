"""One test of the order file with a fixed time, and its verdicts written into the file.
    python dense/order/once.py --order dense/order/order.json --minutes 60 --jobs 32        judges, and at the end of the time stamps the file
    python dense/order/once.py --order dense/order/order.json --stamp                       only stamps, from the journal of a run that was cut off
The judge is prove.py: the same exact sweep, against everything that still stands at that move. First the cylinder at position 4 (--cyl), then the shared pieces, then the other cylinders, then the benches. Every portion goes into the journal the moment it is judged.
A move gets `verdict`: 'passed', 'blocked' or 'not judged'; a blocked one `by`, up to three pieces that stand in it. 'passed' is said of the WAY only: no tool, no hand, no hoist, no way out of the room, and nothing about what holds the piece.
A piece that shares space with a neighbour where it sits counts as blocked. A passed move takes for granted that everything named before it is gone, also what was itself blocked.
A step gets `test`, the file gets `test`: moves, passed, blocked, not judged, the same for the pieces, check sums of the solids, minutes."""
import argparse, collections, json, os, sys, time
def stamp(f, jf, minutes=None):
    O = json.load(open(f)); J = {}; head = {}
    for l in open(jf) if os.path.exists(jf) else ():
        try: r = json.loads(l)
        except ValueError: continue          # the line that was cut off
        if 'solids' in r: head = r
        for k, n, v, by in r.get('rows', ()): J[k, n] = (v, by)
        for k, n, l in r.get('ways', ()): O['steps'][k]['moves'][n]['out'] = l
    if head and head['solids'] != O['solids']: raise SystemExit('ERROR: the journal is of other solids than the order file: nothing was stamped')
    size = lambda p: sum(b-a+1 for v in p.values() for a, b in ((int(q.split('-')[0]), int(q.split('-')[-1])) for q in str(v).split(',')))
    tot = {k: collections.Counter() for k in ('engine', 'engine pieces', 'bench', 'bench pieces')}
    for k, st in enumerate(O['steps']):
        w = 'bench' if st['id'].startswith('bench_') else 'engine'; c = collections.Counter()
        for n, m in enumerate(st['moves']):
            v, by = J.get((k, n), ('not judged', [])); m['verdict'] = v; m.pop('blocked', None); m.pop('by', None); c[v] += 1; tot[w][v] += 1; tot[w+' pieces'][v] += size(m['pieces'])
            if v == 'blocked': m['by'] = by
        st['test'] = {q: c[q] for q in ('passed', 'blocked', 'not judged')}
    O['about'] = O.get('about', '').replace('The ways are drawn by rule and not swept against the other pieces: a piece may pass through another one on the page.', 'Each move on the engine was tested once against everything that still stood; `verdict` says how it went, and a move without \'passed\' may pass through other pieces.')
    T = lambda c: dict(all=sum(c.values()), **{q.replace(' ', '_'): c[q] for q in ('passed', 'blocked', 'not judged')})
    O['test'] = dict(what='the way of each move, swept once against everything that still stands; no tools, hands, hoists or way out of the room', moves=T(tot['engine']), pieces=T(tot['engine pieces']), bench_moves=T(tot['bench']), bench_pieces=T(tot['bench pieces']), minutes=minutes if minutes is not None else head.get('minutes'), solids=O['solids']); O['proven'] = False
    json.dump(O, open(f+'.new', 'w'), separators=(',', ':')); os.replace(f+'.new', f); print(json.dumps({k: v for k, v in O['test'].items() if k != 'solids'}), flush=True)
def main():
    p = argparse.ArgumentParser(); p.add_argument('--order', required=True); p.add_argument('--minutes', type=float, default=60); p.add_argument('--jobs', type=int, default=4); p.add_argument('--cyl', type=int, default=4); p.add_argument('--steps', help='only these steps, for a trial: a,b'); p.add_argument('--stamp', action='store_true'); a = p.parse_args(); t0 = time.time(); jf = os.path.splitext(a.order)[0]+'.test.jsonl'
    if a.stamp: return stamp(a.order, jf)
    import numpy as np, fleet, prove, whole; from engine import Engine, solids
    O = json.load(open(a.order)); now = solids(None)
    if O['solids'] != now: raise SystemExit('ERROR: the order was made on other solids: nothing was judged')
    E = Engine(None, a.jobs); prove.RULES = prove._rules(); s = prove.Proof(E, O); s.F = F = fleet.Fleet(E, a.jobs); s.stamp = now; s.read(); PL = whole.Planner(E, a.jobs); fleet.WAYS = None; s.tooling = lambda *q: None; J = open(jf, 'w'); put = lambda d: (J.write(json.dumps(d, separators=(',', ':'), default=lambda v: v.item())+'\n'), J.flush(), os.fsync(J.fileno()))
    put(dict(solids=now, minutes=a.minutes)); at = {id(st): k for k, st in enumerate(O['steps'])}; only = set(a.steps.split(',')) if a.steps else None; W = collections.OrderedDict()
    if s.lost or s.twice: print('names without a piece', s.lost[:20], 'named twice', s.twice[:20], flush=True)
    full = F.ask; quick = lambda T, turns=True, **k: full(T, turns, **k) if turns else [(q[1], [None]) for q in T]          # what holds a piece is not asked here
    for m in s.M:
        if only and m['st']['id'] not in only: continue
        c = {int(E.cyl[i]) for i in m['idx']}; near = c <= {0, a.cyl} or 'position' in O.get('unit', {}); W.setdefault((3 if m['bench'] else 2 if not near else 0 if a.cyl in c or 'position' in O.get('unit', {}) else 1, at[id(m['st'])], repr(m['state']), m.get('on'), bool(m['guide'])), []).append(m)
    L = []
    for k, ms in sorted(W.items(), key=lambda q: q[0][:2]): n = 1 if k[4] else 300; L += [(k, ms[i:i+n]) for i in range(0, len(ms), n)]
    done = 0; stood = None; end = lambda: time.time()-t0 > 60*a.minutes; WAY = {}; last = {}
    def ready(k, m0):
        nonlocal stood
        F.gone = PL.gone = s.benches[m0['on']] if m0['bench'] else s.gone; st = m0['st']
        if stood != m0['state'] or m0['bench'] and st.get('places') or k[4]: s.stand(m0['state']); stood = m0['state']
        if m0['bench'] and st.get('places'): s.lay(st, m0['on'], m0['t']); stood = False
        PL.who, PL.at, PL.b0, PL.nb = F.who, F.at, F.b0, F.nb; PL.people = st.get('people') or 1
    def judge(k, ms, how):
        """the one test, for the first and for every later asking; its verdict goes into the journal, the last one counts"""
        nonlocal stood
        m0 = ms[0]; ready(k, m0); F.ask = full if k[4] else quick; s.rows = []; s.crane = []; s.loose = []; s.close = []; s.step(ms, m0['state'], m0['bench'], collections.defaultdict(collections.Counter)); F.ask = full; bad = collections.defaultdict(list); rows = []
        if k[4]: stood = False
        for r in s.rows: bad[r['move']].append(r)
        for m in ms:
            R = bad.get(m['n'], []); hit = [r for r in R if r['verdict'] in ('blocked', 'shares space')]; v = 'blocked' if hit else 'not judged' if any(r['verdict'] == 'not judged' for r in R) else 'passed'; rows.append((k[1], m['n'], v, list(dict.fromkeys(q['blocker'] for r in hit for q in r['by']))[:3])); last[k[1], m['n']] = v
        put(dict(rows=rows, **(dict(ways=[[k[1], m['n'], [list(map(float, l)) for l in m['legs']]] for m in ms]) if how else {}))); return rows
    for n, (k, ms) in enumerate(L):
        if end(): print(f'TIME IS UP: {n} of {len(L)} portions judged', flush=True); break
        t1 = time.time(); rows = judge(k, ms, False); done += len(ms); c = collections.Counter(q[2] for q in rows); print(f"{n+1} of {len(L)} {ms[0]['st']['id']}: {len(ms)} moves {dict(c)} {time.time()-t1:.0f} s, {done} in {time.time()-t0:.0f} s", flush=True)
        if F.new-s.kept > 200000: F.memo.save(); s.kept = F.new
    else:          # time is left: another way for what is blocked, found by search, then put to the same test
        for k, ms in L:
            B = [m for m in ms if last[k[1], m['n']] == 'blocked' and not m['stays'] and not m['rule'] and not m['guide']]; got = 0
            if end(): print('TIME IS UP while looking for other ways', flush=True); break
            if not B: continue
            t1 = time.time(); ready(k, B[0]); old = {m['n']: m['legs'] for m in B}; T = [(m, l) for m in B for l in whole.ways_of(PL, m['idx'], m['t']) if not (len(l) == len(m['legs']) and np.allclose(l, m['legs'], atol=1))]; new = {}
            for (m, l), q in zip(T, full([(m['idx'], l, m['t']) for m, l in T])):
                if not q[1]: new.setdefault(m['n'], l)
            for m in B:          # then up to three straight legs, as a hand does it
                if m['n'] in new or PL.mass(m['idx']) > whole.HAND*min(2, PL.people) or end(): continue
                b = np.asarray(m['idx']); PL.here = PL.gone > m['t']; PL.t = m['t']+.5; PL.left = {0: (b, 0, {})}; w, _ = PL.round_about([0])
                if w: new[m['n']] = w[0]
            C = [m for m in B if m['n'] in new]
            for m in C: m['legs'] = [tuple(map(float, l)) for l in new[m['n']]]
            if C: got = sum(q[2] == 'passed' for q in judge(k, C, True))
            print(f"again {B[0]['st']['id']}: {len(B)} blocked, {len(C)} other ways found, {got} of them passed the test, {time.time()-t1:.0f} s", flush=True)
    J.close(); F.memo.save(); stamp(a.order, jf, round((time.time()-t0)/60, 1))
if __name__ == '__main__': main()
