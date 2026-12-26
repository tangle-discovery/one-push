"""python page/app/sight.py ASKS.json OUT.json: where to stand so that nothing is in the way. For every question that wants a free view the wished place of the eye is tried first, then places round it, nearer and farther; five rays from each to the piece, against all solids. The nearest free place wins; if none is free the question is not offered. True frame."""
import os, json, sys, re
from pathlib import Path
import numpy as np
D = Path(__file__).resolve().parents[2]/'dense'; SOLIDS = D/os.environ.get('SOLIDS', 'out'); sys.path.insert(0, str(D)); import layout, real
asks = json.load(open(sys.argv[1])); rays, tag = [], []; places = []
for q in asks:
    at, pos = np.array(q['at'], float), np.array(q['pos'], float); d = pos-at; r = np.linalg.norm(d); yaw, el = np.arctan2(d[1], d[0]), np.arcsin(d[2]/r)
    for k in (1, .75, .55):
        for a in (0, 14, -14, 28, -28, 48, -48, 75, -75):
            for b in (0, 15, -15, 32, -32):
                e = np.clip(el+np.radians(b), -1.2, 1.2); y = yaw+np.radians(a); u = np.array((np.cos(e)*np.cos(y), np.cos(e)*np.sin(y), np.sin(e))); side = np.cross(u, (0, 0, 1)); side /= np.linalg.norm(side)+1e-9; up = np.cross(side, u); n = len(places)
                places.append((q['id'], at+u*r*k, abs(a)+1.2*abs(b)+60*abs(np.log(k))))
                for w in (0*u, side*130, -side*130, up*130, -up*130): rays.append((at+w*.6+u*60, at+w*1.5+u*(r*k*1.06+350))); tag.append(n)
A = np.array([a for a, _ in rays]); V = np.array([b for _, b in rays])-A; tag = np.array(tag); ids = np.array([p[0] for p in places])[tag]; shut = np.zeros(len(rays), bool); own = {q['id']: set(q['light']) for q in asks}; ball = [(np.array(q['at'], float), np.linalg.norm(np.array(q['pos'])-q['at'])*1.06+500) for q in asks]
for s in layout.SUBS+['hall'] if isinstance(layout.SUBS, list) else [*layout.SUBS, 'hall']:
    if not (SOLIDS/f'{s}.npz').exists(): continue
    d = real.load(s, str(SOLIDS)); meta = json.loads(str(d['meta'])); P, T = d['part'], d['T'].astype(float)
    for i, m in enumerate(meta):
        j = np.flatnonzero(P == i)
        if not len(j): continue
        v = d[f'v{i}'].astype(float); lo, hi = v.min(0)-1, v.max(0)+1; free = np.flatnonzero(~shut & np.array([f"{s}.{m['name']}" not in own[q] for q in ids])) if any(f"{s}.{m['name']}" in o for o in own.values()) else np.flatnonzero(~shut)
        if not len(free): continue
        R, t = T[j, :3, :3], T[j, :3, 3]; c, h = np.einsum('nij,j->ni', R, (lo+hi)/2)+t, np.linalg.norm(hi-lo)/2; k = np.any([np.linalg.norm(c-b, axis=1) < h+r for b, r in ball], axis=0); R, t, c, j = R[k], t[k], c[k], j[k]
        if not len(j): continue
        a, w = A[free], V[free]; near = np.empty((0, 2), int); ww = (w*w).sum(1)
        for x0 in range(0, len(j), 200):                                                # spheres first, then boxes, then triangles
            e = c[None, x0:x0+200]-a[:, None]; u = np.clip((e*w[:, None]).sum(2)/ww[:, None], 0, 1); g = np.argwhere(np.linalg.norm(e-u[..., None]*w[:, None], axis=2) < h); near = np.vstack([near, g+(0, x0)])
        if not len(near): continue
        oa = np.einsum('nji,nj->ni', R[near[:, 1]], a[near[:, 0]]-t[near[:, 1]]); ob = np.einsum('nji,nj->ni', R[near[:, 1]], w[near[:, 0]])+1e-9; t1, t2 = (lo-oa)/ob, (hi-oa)/ob; ok = np.minimum(t1, t2).max(1).clip(0) <= np.maximum(t1, t2).min(1).clip(None, 1); F = v[d[f'f{i}'].astype(int)]; e1, e2 = F[:, 1]-F[:, 0], F[:, 2]-F[:, 0]
        for n in np.flatnonzero(ok):
            r = free[near[n, 0]]
            if shut[r]: continue
            p = np.cross(ob[n], e2); det = (e1*p).sum(1); det = np.where(np.abs(det) < 1e-9, 1e-9, det); z = oa[n]-F[:, 0]; x = (z*p).sum(1)/det; q = np.cross(z, e1); y = (q@ob[n])/det; k = (q*e2).sum(1)/det
            shut[r] = ((x >= 0) & (y >= 0) & (x+y <= 1) & (k > 0) & (k < 1)).any()
out = {}
for q in asks:
    best = min(((shut[tag == n].sum(), p[2], n) for n, p in enumerate(places) if p[0] == q['id'] and not shut[np.flatnonzero(tag == n)[0]]), default=None, key=lambda x: (x[0] > 1, x[0]*25+x[1]))
    if best is None or best[0] > 2: out[q['id']] = None; print('sight:', q['id'], 'cannot be seen from anywhere near'); continue
    out[q['id']] = np.round(places[best[2]][1]).tolist(); print('sight:', q['id'], f'{5-best[0]} of 5 rays free, turned by', round(best[1]))
json.dump(out, open(sys.argv[2], 'w'))
