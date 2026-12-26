"""Does anything in one cylinder of the dense machine touch anything else as the crank turns? Every moving piece of one position (dense/motion.py says how it moves) against everything within REACH mm.
   . ~/shop/env.sh; bash dense/build.sh --run python analysis/clearance/clearance.py [step in degrees, 15]    -> clearance.json, clearance.md
Straight facets stand for round surfaces: a gap is good to about half a millimetre. A running fit (pin in its shell, ring in its liner) shows as a gap of about nothing and is listed apart."""
import json, os, re, sys, time
import numpy as np
from manifold3d import Manifold, Mesh, Error
H = os.path.dirname(os.path.abspath(__file__)); STEP = float(sys.argv[1]) if len(sys.argv) > 1 else 15.; sys.argv = sys.argv[:1]; sys.path.insert(0, H+'/../../dense')
import layout as L
from motion import groups, npz, pose, STORED
POS, REACH = 4, 25.
FITS = re.compile(r'shell|white_metal|liner|gland|seal|scraper|ring|guide|slip|bush|shoe|strip|garter|journal|crankpin|crosshead_pin|swivel|valve_|spindle|vane|air_spring|piston_|pipe|toggle|thrust|stem_|actuator_cylinder')      # names of surfaces that are meant to run on one another
def crown():
    """how far the crown stands below the cover at top dead centre, mm (tolerances/fits.py reads it)"""
    def get(s, n):
        d = np.load(npz(s)); m = [q['name'] for q in json.loads(str(d['meta']))]; o = []
        for p, T, c in zip(d['part'], d['T'].astype(float), d['cyl']):
            if m[p] in n and int(c) == POS: q = Manifold(Mesh(d[f'v{p}'].astype(np.float32), d[f'f{p}'].astype(np.uint32))); o.append(q.transform(T[:3]))
        return o
    P = pose('crosshead', POS, STORED-L.DEG[POS-1]); A = [a.transform(P[:3]) for a in get('piston', ('crown_forging',))]; B = get('cover', ('cylinder_cover',)); lo, hi = 0., 200.
    while hi-lo > .05: z = (lo+hi)/2; free = all((a.translate((0, 0, z)) ^ b).volume() < 1. for a in A for b in B); lo, hi = (z, hi) if free else (lo, z)      # lifted straight up until it bites
    return round(lo, 1)
def main():
    y = L.CYL[POS-1]; Q = []; V, F, M = {}, {}, {}
    for s in ('shaft', 'running', 'piston', 'bedplate', 'frame', 'block', 'cover', 'valve'):
        d = np.load(npz(s)); m = [q['name'] for q in json.loads(str(d['meta']))]
        for p, T, c, g in zip(d['part'], d['T'].astype(float), d['cyl'], groups(s)):
            k = (s, int(p)); V.setdefault(k, d[f'v{p}']); w = V[k][:, 1].min()
            lo, hi = V[k].min(0), V[k].max(0); m_, h_ = (lo+hi)/2, (hi-lo)/2; a = T[:3, :3]@m_+T[:3, 3]; b = np.abs(T[:3, :3])@h_
            if a[1]+b[1] < y-900 or a[1]-b[1] > y+900: continue
            if g not in ('still', 'shaft') and int(c) != POS: continue
            F[k] = d[f'f{p}']; Q.append((k, m[p], T, g))
    def man(k):
        if k not in M: q = Manifold(Mesh(np.ascontiguousarray(V[k], np.float32), np.ascontiguousarray(F[k], np.uint32))); M[k] = q if q.status() == Error.NoError else None
        return M[k]
    G = np.array([q[3] for q in Q]); lo0 = np.array([V[q[0]].min(0) for q in Q], float); hi0 = np.array([V[q[0]].max(0) for q in Q], float); mid, half = (lo0+hi0)/2, (hi0-lo0)/2; best = {}; t0 = time.time(); mv = np.flatnonzero(G != 'still')
    for deg in np.arange(0, 360, STEP):
        P = {g: pose(g, POS, STORED+deg) for g in set(G)}; T = np.array([P[q[3]]@q[2] for q in Q]); c = np.einsum('nij,nj->ni', T[:, :3, :3], mid)+T[:, :3, 3]; e = np.einsum('nij,nj->ni', np.abs(T[:, :3, :3]), half)
        for i in mv:
            near = np.flatnonzero((np.abs(c-c[i]) < e+e[i]+REACH).all(1) & (G != G[i]) & ((G == 'still') | (np.arange(len(Q)) > i)))
            for j in near:
                key = tuple(sorted((Q[i][1], Q[j][1]))); lim = min(REACH, best.get(key, (REACH,))[0]); a, b = man(Q[i][0]), man(Q[j][0])
                if lim <= 0 or a is None or b is None: continue
                g = float(a.transform(T[i][:3]).min_gap(b.transform(T[j][:3]), lim))
                if g < lim: best[key] = (g, float((STORED+deg-STORED+L.DEG[POS-1]) % 360), Q[i][3], Q[j][3])
        print(f'{deg:.0f} deg, {len(best)} pairs, {time.time()-t0:.0f} s', flush=True)
    R = sorted((round(g, 2), round(a, 1), *k, x, z) for k, (g, a, x, z) in best.items()); write(R)
def write(R):
    R = [tuple(r) for r in R]; fit = [r for r in R if r[0] < 1.5 and FITS.search(r[2]) and FITS.search(r[3])]; hit = [r for r in R if r[0] < .3 and r not in fit]; rest = [r for r in R if r not in fit and r not in hit]
    json.dump(dict(made_by='analysis/clearance/clearance.py', kind='computed', position=POS, step_deg=STEP, reach_mm=REACH, touching=hit, close=rest, running_fits=fit, extra=dict(crown_rises_to_cover_mm=crown())), open(H+'/clearance.json', 'w'), indent=1); row = lambda r: f'| {r[2]} | {r[3]} | {r[0]} | {r[1]:.0f} |'; hd = '| piece | piece | smallest gap, mm | at, degrees after top |\n|---|---|---:|---:|'
    W = ['# Gaps in one cylinder as the crank turns', '', f'Made by `analysis/clearance/clearance.py` from the dense solids: position {POS} from the free end, a step of {STEP:.0f} degrees, everything nearer than {REACH:.0f} mm. Names are sorted, not who moves against whom. Computed; facets make it good to about half a millimetre.', '', f'**{len(hit)} pairs touch that are not running fits.**', '', hd, *map(row, hit), '', '## The closest that do not touch', '', hd, *map(row, rest[:40]), '', f'## Running fits ({len(fit)})', '', hd, *map(row, fit)]
    open(H+'/clearance.md', 'w').write('\n'.join(W)+'\n'); print(len(hit), 'touch;', len(rest), 'close;', len(fit), 'fits'); [print(r) for r in hit[:40]]
if __name__ == '__main__':
    if STEP == 0: j = json.load(open(H+'/clearance.json')); STEP = j['step_deg']; write(sorted(j['touching']+j['close']+j['running_fits']))      # step 0: write the page and the crown's gap again from the last run
    else: main()
