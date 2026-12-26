"""Machined seats for parts that sit in other parts, see let_in. Used by subs/cover.py, valve.py, fuel.py."""
import re, collections
import numpy as np, manifold3d as m3
from kit import solid, cut, union, reads, cyl
M = m3.Manifold
# where the oil pipe of the exhaust valve meets the actuator, from the cylinder's axis, and the way the joint faces. Level, so that the pipe comes in at the end of ONE quarter bend, as on the photographs (LOOK.md, 3), and stays below the published top of the valve, 10 925 over the shaft
ACT_PORT, PORT_DIR = (-184, 0, 10749), (-1., 0., 0.)
def let_in(s, rules):
    """Seats, pockets and bores: wherever a named part stands in a named heavier one, the heavier one is machined to take it. rules: (work, tool, air, 'hull' or 'true'), names as regular expressions.
    hull: the smooth outline of the tool, grown by `air`; true: its own shape (long, hollow or bent parts); out: the outline of a screw, open along the way it is drawn (its own +Z, as long as its shank). Works that get different pockets become kinds of their own, NAME_v2 ..."""
    sol = {}; hul = {}; box_ = {n: (v[0].min(0), v[0].max(0)) for n, v in s.P.items()}
    def m(n):
        if n not in sol: sol[n] = solid(*s.P[n][:2])
        return sol[n]
    def h(n, g, out=False):
        if (n, g, out) not in hul: v = np.asarray(s.P[n][0], float); v = np.concatenate([v, v[v[:, 2] > .5]+(0, 0, 2-v[:, 2].min())]) if out else v; hul[n, g, out] = M.hull_points(np.concatenate([v+np.array((a, b, c))*g for a in (1, -1) for b in (1, -1) for c in (1, -1)]) if g else v)
        return hul[n, g, out]
    lo, hi = [], []
    for n, T, _ in s.I: a, b = box_[n]; c, e = (a+b)/2, (b-a)/2; c = T[:3, :3]@c+T[:3, 3]; e = np.abs(T[:3, :3])@e; lo.append(c-e); hi.append(c+e)
    lo, hi = np.array(lo), np.array(hi); names = np.array([i[0] for i in s.I]); need = collections.defaultdict(dict); seen = {}
    for w, q, g, how in rules:
        J = np.array([bool(re.fullmatch(w, n)) for n in names]); K = np.array([bool(re.fullmatch(q, n)) for n in names])
        if not J.any() or not K.any(): print('let_in: nothing for', w, q); continue
        Kx = np.flatnonzero(K)
        for j in np.flatnonzero(J):
            for k in Kx[(lo[Kx] < hi[j]).all(1) & (hi[Kx] > lo[j]).all(1)]:
                if k == j: continue
                R = np.linalg.inv(s.I[j][1])@s.I[k][1]; key = (names[k], g, how, tuple(np.round(R[:3].ravel(), 1)))
                if (names[j], key) not in seen: x = m(names[j]) ^ m(names[k]).transform(R[:3]); seen[names[j], key] = x.volume() > 20
                if seen[names[j], key]: need[j][key] = R
    sets = collections.defaultdict(lambda: collections.defaultdict(list)); total = collections.Counter(names); made = 0
    for j, e in need.items(): sets[names[j]][frozenset(e)].append(j)
    for n, G in sets.items():
        base = m(n); mt, note = s.P[n][2:4]; keep = total[n] > sum(map(len, G.values()))
        for q, (e, js) in enumerate(sorted(G.items(), key=lambda x: -len(x[1]))):
            b = cut(base, [(h(k[0], k[1], k[2] == 'out') if k[2] in ('hull', 'out') else m(k[0])).transform(need[js[0]][k][:3]) for k in e]); parts = [x for x in b.decompose() if x.volume() > (min(200, .02*base.volume()) if len(base.decompose()) > 1 else .05*base.volume())];          # one body stays one body: the disc a pipe leaves standing inside its own bore goes too
            b = union(parts) if len(parts) > 1 else parts[0] if parts else base
            if not parts: print('let_in: nothing would be left of', n)
            name = n if q == 0 and not keep else f'{n}_v{q+1+keep}'; me = b.to_mesh(); body = (np.asarray(me.vert_properties)[:, :3].astype(np.float32), np.asarray(me.tri_verts), mt, note); made += 1
            s.P[name] = body
            for j in js: s.I[j] = (name, *s.I[j][1:])
    print(f'let_in: {made} kinds machined for {sum(len(e) for e in need.values())} seats')
def lettering(text, h):
    """outline of a line of capitals, h high, middle at 0, 0, passed through kit.reads"""
    from matplotlib.textpath import TextPath; from matplotlib.font_manager import FontProperties
    P = [q[:-1] for q in TextPath((0, 0), text, size=h/.73, prop=FontProperties(family='DejaVu Sans', weight='bold')).to_polygons() if len(q) > 3]
    c = m3.CrossSection([np.array(q[::-1], float) for q in P]).simplify(h/200); b = c.bounds()
    return reads(c.translate((-(b[0]+b[2])/2, -(b[1]+b[3])/2)))
def engrave(body, text, h, at, to, up, deep=.8):
    """letters h high cut `deep` into a flat face of body at `at`; to = outward normal, up = where the head of the letters points"""
    z = np.array(to, float)/np.linalg.norm(to); y = np.array(up, float); y = y-(y@z)*z; y /= np.linalg.norm(y); R = np.column_stack([np.cross(y, z), y, z, np.array(at, float)-z*deep])
    b = cut(body, M.extrude(lettering(text, h), deep+2).transform(R)); print(f'engraved {text!r}: {(body.volume()-b.volume())/1000:.2f} cm3'); return b

def pierce(s, holes):
    """Round holes that a neighbour asks for: (kind as a regular expression, point on the outer face, direction out of the part, diameter, depth). Every piece of the kind that has metal there is drilled in its own shape;
    pieces of one kind that want different holes become kinds of their own, NAME_v2 ... A hole that meets no metal is an error."""
    need = collections.defaultdict(dict)
    for w, at, to, d, L in holes:
        n = 0; at, to = np.array(at, float), np.array(to, float); to /= np.linalg.norm(to); b = cyl(d, L+6, tuple(at-to*L), tuple(to), n=16)
        for j, (k, T, *_) in enumerate(s.I):
            if not re.fullmatch(w, k): continue
            R = np.linalg.inv(T); q = b.transform(R[:3])
            if (q ^ solid(*s.P[k][:2])).volume() > d*d: need[j][tuple(np.r_[(R@np.array([*at, 1]))[:3], (R[:3, :3]@to)*100].round(0)+0.)] = q; n += 1
        assert n, f'no metal of {w} at {at}'
    for k in {s.I[j][0] for j in need}:
        G = collections.defaultdict(list); [G[frozenset(need.get(j, {}))].append(j) for j, i in enumerate(s.I) if i[0] == k]; base = s.P[k]
        for q, (e, js) in enumerate(sorted(G.items(), key=lambda x: (len(x[0]) > 0, -len(x[1])))):
            name = k if q == 0 else f'{k}_v{q+1}'
            if e: me = cut(solid(*base[:2]), list(need[js[0]].values())).to_mesh(); s.P[name] = (np.asarray(me.vert_properties)[:, :3].astype(np.float32), np.asarray(me.tri_verts), *base[2:4])
            for j in js: s.I[j] = (name, *s.I[j][1:])
