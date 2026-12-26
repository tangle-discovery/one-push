"""What volume do the dense solids shut in at top dead centre, and what compression ratio is that?   . ~/shop/env.sh; python analysis/clearance/chamber.py   -> chamber.json
Piston, liner, cover, cage, valve (closed) and injectors of one cylinder are put on a grid of cubes; the space is what can be reached from above the middle of the crown without passing anything narrower than about 24 mm, so the bores of the starting valve and the indicator stay out. The thin ring of gas beside the piston is too narrow for the grid."""
import json, math, os, sys
import numpy as np
from scipy import ndimage
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H+'/../engine', H+'/../../dense']
from stiffness import L, npz
from motion import groups, pose
def main(h, pos=1):
    lo, hi = np.array((-.64, L.CYL[pos-1]/1e3-.64, 7.6)), np.array((.64, L.CYL[pos-1]/1e3+.64, 9.3)); ts = []; deg = L.DEG[0]-L.DEG[pos-1]
    for s in ('piston', 'block', 'cover', 'valve', 'fuel'):
        d = np.load(npz(s)); g = groups(s); u = d['part']
        for p, T, c, q in zip(u, d['T'].astype(float), d['cyl'], g):
            T = pose(q, int(c), deg+(360 if q.startswith(('pump', 'plunger')) else 0))@T if q in ('crosshead', 'valve') else T; v = (d[f'v{p}'].astype(float)@T[:3, :3].T+T[:3, 3])/1e3
            if int(c) != pos or (v.max(0) < lo).any() or (v.min(0) > hi).any(): continue
            f = d[f'f{p}']; ts.append(v[f[:, ::-1] if np.linalg.det(T[:3, :3]) < 0 else f])
    D = fast(ts, lo, hi, h); i = D.shape[0]//2; col = D[i, i]; z0 = int(np.flatnonzero(col[:int((8.62-7.6)/h)] > .5).max())+3
    free = D < .5; lab, _ = ndimage.label(ndimage.binary_erosion(free, iterations=max(2, round(.012/h)))); k = lab[i, i, z0+3]; R = ndimage.binary_dilation(lab == k, iterations=max(2, round(.012/h)), mask=free); zs = np.flatnonzero(R.any((0, 1))); touch = [bool(R[0].any() or R[-1].any() or R[:, 0].any() or R[:, -1].any()), bool(R[..., 0].any()), bool(R[..., -1].any())]
    ring = ndimage.binary_dilation(R)*(1-D); vol = float(ring.sum())*h**3*1e3; sw = math.pi*(L.BORE/2e3)**2*L.STROKE*1e0; print(f'grid {h*1e3:.0f} mm: {len(ts)} pieces, {vol:.1f} litres from Z {7600+zs[0]*h*1e3:.0f} to {7600+zs[-1]*h*1e3:.0f}; open to the sides, bottom, top: {touch}; ratio {(sw+vol)/vol:.2f}', flush=True); return vol, (sw+vol)/vol, touch
def fast(ts, lo, hi, h):
    from stiffness import fill
    n = np.round((hi-lo)/h).astype(np.int64); D = np.zeros(n)
    for t in ts:                                                                   # small pieces on their own piece of the grid
        a = np.maximum(0, np.floor((t.min((0, 1))-lo)/h).astype(int)-1); b = np.minimum(n, np.ceil((t.max((0, 1))-lo)/h).astype(int)+1)
        a[2] = 0
        if (b <= a).any(): continue
        d = np.zeros(b-a); fill(t, lo+a*h, h, (b-a).astype(np.int64), 2, d); D[a[0]:b[0], a[1]:b[1], a[2]:b[2]] += np.clip(d, 0, 1)
    return np.clip(D, 0, 1)
if __name__ == '__main__':
    r = [main(h) for h in (.008, .005)]; E = json.load(open(H+'/../../params/engine.json')); want = E['compression_ratio_geom']['value']; print('the cycle model uses', want)
    json.dump(dict(made_by='analysis/clearance/chamber.py', kind='computed', litres=round(r[1][0], 1), litres_coarse=round(r[0][0], 1), ratio_of_the_solids=round(r[1][1], 2), ratio_asked=want, leaks=r[1][2]), open(H+'/chamber.json', 'w'), indent=1)
