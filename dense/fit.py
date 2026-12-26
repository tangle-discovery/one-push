"""Soft gives way to hard: the true recess, cut-out or spot face where one of my parts stands in another of my own.
  from fit import seat;  seat(s, [('soft glob', 'hard glob', how), ...])        after s.drill(), before s.save()

how='body': the soft part is cut to the very shape of the hard one (wool pressed round a bolt head, sheet cut round a buckle, casting recessed for a boss).
how=number: the hard part is a fastener; a round spot face is cut along its own axis, that many mm wider than its head all round, over the height of the head or nut.
Only pairs that dense/meet.py would call a fault are cut (mean depth above .2 mm and more than 30 mm3), so nothing changes where the seats are right. Pieces of one kind that end with different cuts become kinds of their own,
NAME_f2, NAME_f3 ... A soft part is never cut away by more than `most` of its volume: then the place itself is wrong, it is printed and left for a cure by hand."""
import collections, fnmatch
import numpy as np, manifold3d as m3
from kit import solid, cyl, cut, union
def seat(s, rules, most=.25, spare=(), crumb=60.):
    """spare: globs that a rule for '*' leaves alone (the rod its own nuts sit on); crumb: rests of a cut under this many mm3, and under a fiftieth of the piece, are dropped"""
    man, sig = {}, {}
    def m(n):
        if n not in man: man[n] = solid(*s.P[n][:2])
        return man[n]
    B = {n: (v[0].min(0).astype(float), v[0].max(0).astype(float)) for n, v in s.P.items()}; lo, hi = np.empty((len(s.I), 3)), np.empty((len(s.I), 3))
    for i, (n, T, _) in enumerate(s.I): a, b = B[n]; c = T[:3, :3]@((a+b)/2)+T[:3, 3]; h = np.abs(T[:3, :3])@((b-a)/2); lo[i], hi[i] = c-h, c+h
    def tool(k, how):
        if how == 'body': return m(k)
        v = s.P[k][0]; r = float(np.hypot(v[:, 0], v[:, 1]).max()); top = float(v[v[:, 2] > -.5][:, 2].max()); return cyl(2*(r+how), top+.2, (0, 0, -.1), n=24)
    need = collections.defaultdict(dict); names = {n for n, _, _ in s.I}
    for A, Bg, how in rules:
        ka, kb = {n for n in names if fnmatch.fnmatchcase(n, A) and ':' not in n}, {n for n in names if fnmatch.fnmatchcase(n, Bg)}; ia = [i for i, q in enumerate(s.I) if q[0] in ka]; jb = np.array([j for j, q in enumerate(s.I) if q[0] in kb], int)
        if A == '*': ka -= kb; ka = {n for n in ka if not any(fnmatch.fnmatchcase(n, q) for q in spare)}; ia = [i for i in ia if s.I[i][0] in ka]                       # everything that is not itself a fastener
        if not ia or not len(jb): print(f'  {s.name}.seat: nothing matches {A} / {Bg}'); continue
        jb = jb[np.argsort(lo[jb, 1])]; ly = lo[jb, 1]; ext = (hi[jb, 1]-ly).max()
        for i in ia:
            J = jb[np.searchsorted(ly, lo[i, 1]-ext):np.searchsorted(ly, hi[i, 1], 'right')]; a, T, _ = s.I[i]
            for j in J[(lo[J] < hi[i]).all(1) & (hi[J] > lo[i]).all(1)]:
                b, U, _ = s.I[j]
                if i == j or b in ka: continue
                R = np.linalg.inv(T)@U; key = (a, b, how, tuple(np.round(R[:3].ravel(), 2)))
                if key not in sig: x = m(a) ^ m(b).transform(R[:3]); V = 0 if x.is_empty() else x.volume(); sig[key] = V > 30 and 2*V/x.surface_area() > .2
                if sig[key]: need[i][key[1:]] = R
    sets = collections.defaultdict(lambda: collections.defaultdict(list)); total = collections.Counter(n for n, _, _ in s.I); made = cuts = 0
    for i, h in need.items(): sets[s.I[i][0]][frozenset(h)].append(i)
    for k, g in sets.items():
        body = m(k); keep = s.P[k]; free = total[k]-sum(map(len, g.values())); new = {}
        for q, (h, js) in enumerate(sorted(g.items(), key=lambda e: -len(e[1]))):
            b = cut(body, [tool(x[0], x[1]).transform(need[js[0]][x][:3]) for x in h]); parts = [w for w in b.decompose() if w.volume() > max(60., min(crumb, b.volume()/50))]; b = union(parts) if len(parts) > 1 else parts[0] if parts else b
            if b.volume() < (1-most)*body.volume(): print(f'  {s.name}.seat: {k} would lose {100*(1-b.volume()/body.volume()):.0f} % to {sorted({x[0] for x in h})} at {np.round(s.I[js[0]][1][:3, 3]).tolist()}: left as it is'); continue
            me = b.to_mesh(); t = k if q == 0 and not free else f'{k}_f{q+1+(free > 0)}'; new[t] = (np.asarray(me.vert_properties)[:, :3].astype(np.float32), np.asarray(me.tri_verts).astype(np.uint32), *keep[2:]); cuts += len(h); made += t != k
            for j in js: s.I[j] = (t, *s.I[j][1:])
        s.P.update(new)
        if not any(n == k for n, _, _ in s.I): s.P.pop(k)
    print(f'{s.name}: {cuts} seats and cut-outs in {len(sets)} kinds ({made} new kinds) for {sum(map(len, need.values()))} places')
import contextlib, json, os
@contextlib.contextmanager
def guests(s, want):
    """for the length of a `with`, pieces of other subsystems stand among mine, so that drill() and seat() cut my parts for them: want = {'gallery': ['*bolt*'], ...}. Read from dense/out as last built; nothing of theirs is changed or kept"""
    for o, globs in want.items():
        p = f'{os.path.dirname(os.path.abspath(__file__))}/out/{o}.npz'
        if not os.path.exists(p): print(f'  {s.name}: {o} is not built, its pieces are not seen'); continue
        d = np.load(p); meta = json.loads(str(d['meta'])); ok = {}
        for i, q in enumerate(meta):
            if any(fnmatch.fnmatchcase(q['name'], g) for g in globs): ok[i] = f'{o}:_{q["name"].replace("bracket", "brkt").replace("plate", "plt")}'; s.P[ok[i]] = (d[f'v{i}'], d[f'f{i}'], q['material'], '')
        for i, T in zip(d['part'], d['T']):
            if int(i) in ok: s.I.append((ok[int(i)], np.array(T, float), 0))
    try: yield s
    finally: s.I[:] = [q for q in s.I if ':' not in q[0]]; [s.P.pop(n) for n in list(s.P) if ':' in n]
def gripped(s, name, soft=('oil', 'lamp_glow', 'lagging', 'gasket', 'rubber', 'glass')):
    """A sheet screw joins two sheets, or a sheet and something thicker. One that passes a single sheet and ends in wool joins nothing: it is taken out. Call it after land(), before drill(). Prints how many went and which sheets have none left"""
    man = {}
    def m(n):
        if n not in man: man[n] = solid(*s.P[n][:2])
        return man[n]
    v = np.asarray(s.P[name][0]); q = v[v[:, 2] < -.5]; r = float(np.hypot(q[:, 0], q[:, 1]).max()); z0 = float(q[:, 2].min()); H = np.arange(-.3, z0, -.4); ring = m3.CrossSection.circle(r+.45, 48)-m3.CrossSection.circle(r+.01, 48); A = ring.area()
    B = {n: (w[0].min(0).astype(float), w[0].max(0).astype(float)) for n, w in s.P.items()}; lo, hi = np.empty((len(s.I), 3)), np.empty((len(s.I), 3))
    for i, (n, T, _) in enumerate(s.I): a, b = B[n]; c = T[:3, :3]@((a+b)/2)+T[:3, 3]; h = np.abs(T[:3, :3])@((b-a)/2); lo[i], hi[i] = c-h, c+h
    J = np.array([j for j, (n, _, _) in enumerate(s.I) if n != name and s.P[n][2] not in soft]); memo = {}; out = set(); had, left = collections.Counter(), collections.Counter()
    for i, (n, T, _) in enumerate(s.I):
        if n != name: continue
        grip = []; deep = False
        for j in J[((lo[J] < hi[i]) & (hi[J] > lo[i])).all(1)]:
            k, U, _ = s.I[j]; R = np.linalg.inv(T)@U; key = (k, tuple(np.round(R[:3].ravel(), 2)))
            if key not in memo: b = m(k).transform(np.ascontiguousarray(R[:3])); memo[key] = [z for z in H if (b.slice(float(z)) ^ ring).area() > .3*A]
            if memo[key]: grip.append(k); deep |= min(memo[key]) < .68*z0
        for k in set(grip): had[k] += 1
        if len(grip) > 1 or deep:
            for k in set(grip): left[k] += 1
        else: out.add(i)
    s.I[:] = [q for i, q in enumerate(s.I) if i not in out]; print(f'{s.name}: {len(out)} of {name} taken out, they joined nothing; without any now: {sorted(k for k in had if not left[k])}')
def land(s, rules):
    """A thing that stands a little off what carries it is moved onto it:  land(s, [('anchor glob', ['goes along', ...], 'carrier glob', limit), ...])   before seat().
    Every anchor that has no carrier within .8 mm is moved along that one of its own six axes on which it meets one soonest, to .2 mm, by `limit` mm at most; pieces that go along are those whose middle lies in the anchor's box grown by 25 mm. It moves things by millimetres only; one that finds nothing is counted and stays"""
    man = {}
    def m(n):
        if n not in man: man[n] = solid(*s.P[n][:2])
        return man[n]
    def box(i): n, T, _ = s.I[i]; v = s.P[n][0]; a, b = v.min(0).astype(float), v.max(0).astype(float); c = T[:3, :3]@((a+b)/2)+T[:3, 3]; h = np.abs(T[:3, :3])@((b-a)/2); return c-h, c+h
    X = np.array([np.r_[box(i)] for i in range(len(s.I))]); lo, hi = X[:, :3], X[:, 3:]; seen = {}
    hit = lambda g, n: any(fnmatch.fnmatchcase(n, q) for q in ([g] if isinstance(g, str) else g))
    for A, along, on, limit in rules:
        ia = [i for i, q in enumerate(s.I) if hit(A, q[0])]; jb = np.array([i for i, q in enumerate(s.I) if hit(on, q[0])], int); al = np.array([i for i, q in enumerate(s.I) if along and hit(along, q[0])], int); moved = lost = 0; most = 0
        if not ia or not len(jb): print(f'  {s.name}.land: nothing matches {A} / {on}'); continue
        for i in ia:
            a, T, _ = s.I[i]; J = jb[(lo[jb] < hi[i]+limit+1).all(1) & (hi[jb] > lo[i]-limit-1).all(1)]; J = [j for j in J if j != i]; Ri = np.linalg.inv(T); rel = [(s.I[j][0], Ri@s.I[j][1]) for j in J]; key = (a, tuple(sorted((n, *np.round(R[:3].ravel(), 2)) for n, R in rel)))
            if key not in seen:
                B = [m(n).transform(R[:3]) for n, R in rel]; best = None; g0 = min([m(a).min_gap(b, limit+2) for b in B], default=99)
                if g0 > .8 and B:
                    for d in np.r_[np.eye(3), -np.eye(3)]:
                        t = 0.
                        while t <= limit:
                            g = min(m(a).translate(tuple(d*t)).min_gap(b, limit+2) for b in B)
                            if g < .25: break
                            t += max(g-.2, .02)
                        if t <= limit and (best is None or t < best[0]): best = (t, d)
                seen[key] = 0 if g0 <= .8 else best
            q = seen[key]
            if q == 0: continue
            if q is None: lost += 1; continue
            w = T[:3, :3]@(q[1]*q[0]); c = (lo[al]+hi[al])/2 if len(al) else np.empty((0, 3)); go = [i]+[int(x) for x in al[((c > lo[i]-25) & (c < hi[i]+25)).all(1)] if x != i]; moved += 1; most = max(most, q[0])
            for x in go: n, U, cy = s.I[x]; U = U.copy(); U[:3, 3] += w; s.I[x] = (n, U, cy); lo[x] += w; hi[x] += w
        print(f'  {s.name}.land: {A}: {moved} moved by up to {most:.1f} mm'+(f', {lost} find no {on} within {limit}' if lost else ''))
def wells(s, rules, of='wiring', start='alarm_'):
    """Holes that a neighbour asks for by a port `start`..., with_ my name: `at` on my outer face, `to` out of my part, `od` the hole.  wells(s, [(glob, width or None for the port's od, how far inwards, how far outwards), ...])   after seat(), before s.save()
    Every hole is cut in the pieces the glob names; a port that meets none of them is printed, with the metal taken out of each"""
    from kit import ports
    P = [p for p in ports(of, s.name) if p['name'].startswith(start)]
    if not P: print(f'  {s.name}.wells: {of} declares no port {start}* for me'); return
    _holes(s, P, rules)
def bores(s, mouths):
    """What a branch stands on is opened below it:  bores(s, [(glob of the branch, middle of the hole in the branch's own frame, its direction, diameter, how far down, how far up, [globs of what is cut]), ...])   after seat()"""
    for g, at, to, d, dn, up, on in mouths:
        P = [dict(name=n, at=(T@np.r_[at, 1])[:3].tolist(), to=(T[:3, :3]@np.array(to, float)).tolist(), od=d) for n, T, _ in s.I if fnmatch.fnmatchcase(n, g)]
        if not P: print(f'  {s.name}.bores: nothing is called {g}'); continue
        _holes(s, P, [(q, None, dn, up) for q in on])
def _holes(s, P, rules):
    man, need, met = {}, collections.defaultdict(list), collections.Counter(); from kit import aim
    for i, (n, T, _) in enumerate(s.I):
        for g, w, dn, up in rules:
            if not fnmatch.fnmatchcase(n, g): continue
            if n not in man: man[n] = solid(*s.P[n][:2])
            I = np.linalg.inv(T)
            for p in P:
                to = np.array(p['to'], float); t = cyl(w or p['od'], dn+up, n=24).transform((I@aim(tuple(np.array(p['at'], float)-to*dn), tuple(to)))[:3]); x = man[n] ^ t
                if not x.is_empty() and x.volume() > 20: need[i].append((tuple(np.round((I@np.r_[p['at'], 1])[:3], 1)), w or p['od'], t)); met[p['name']] += 1; print(f"  {s.name}: hole {p['od']} of {p['name']} in {n}: {x.volume():.0f} mm3")
    sets = collections.defaultdict(lambda: collections.defaultdict(list))
    for i, h in need.items(): sets[s.I[i][0]][tuple(sorted(q[:2] for q in h))].append(i)
    for k, g in sets.items():
        keep = s.P[k]; free = sum(n == k for n, _, _ in s.I) > sum(map(len, g.values()))
        for q, js in enumerate(g.values()):
            b = cut(man[k], [h[2] for h in need[js[0]]]); l = [w for w in b.decompose() if w.volume() > min(1000., b.volume()/50)]; b = union(l) if len(l) > 1 else l[0]; me = b.to_mesh(); t = k if q == 0 and not free else f'{k}_w{q+1}'
            s.P[t] = (np.asarray(me.vert_properties)[:, :3].astype(np.float32), np.asarray(me.tri_verts).astype(np.uint32), *keep[2:])
            for j in js: s.I[j] = (t, *s.I[j][1:])
    for p in P:
        if not met[p['name']]: print(f"  {s.name}: NO METAL at {p['name']} {p['at']}")
