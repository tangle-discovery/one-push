"""Quick software look, a few seconds, one thread, for judging form (first written by the exhaust builder):
  bash dense/look.sh NAMES --cam x,y,z --at x,y,z [--fov 35 --w 900 --h 600] [--cut 'x=0' (everything at x<0 is sliced away) | 'x>0' (everything at x>0)] (repeatable: --cut 'x=0;y>3360')
     [--box x0,x1,y0,y1,z0,z1 (pieces whose origin lies inside)] [--only part,part] [--skip regex] [--out file.png] [--folder DIR]
--cut is a true slice: inner sides of cut solids show red. No shadows or reflections; use --cycles for those."""
import sys, json, argparse, math, re, os, time, numpy as np, numba as nb
from PIL import Image
from scipy.ndimage import uniform_filter
t0 = time.time(); D = os.path.dirname(os.path.abspath(__file__)); src = open(D+'/bl.py').read(); i = src.index('COL = dict('); COL = eval(src[i+6:src.index('\n', i)])
v = sys.argv[1:]; w = []
while v: q = v.pop(0); w.append(q+'='+v.pop(0) if q in ('--cam', '--at', '--box', '--cut', '--only', '--out', '--folder', '--skip') and v else q)
p = argparse.ArgumentParser(); p.add_argument('names'); p.add_argument('--fov', type=float, default=35); p.add_argument('--w', type=int, default=900); p.add_argument('--h', type=int, default=600); p.add_argument('--spp')
for k in ('cam', 'at', 'cut', 'box', 'only', 'skip', 'out', 'folder'): p.add_argument('--'+k)
a = p.parse_args(w); V = lambda s: np.array([float(x) for x in s.split(',')]); cam, at = V(a.cam), V(a.at); f = at-cam; f /= np.linalg.norm(f); r = np.cross(f, (0, 0, 1.) if abs(f[2]) < .999 else (0, 1., 0)); r /= np.linalg.norm(r); u = np.cross(r, f); SS = 2; W, H = a.w*SS, a.h*SS; F = W/2/math.tan(math.radians(a.fov)/2)
cl = []
for c in (a.cut or '').split(';'):
    c = c.strip()
    if c: k = 'xyz'.index(c[0]); g = 1. if c[1] == '>' else -1.; cl.append([g*(k == 0), g*(k == 1), g*(k == 2), g*float(c[2:])])
CL = np.array(cl or [[0, 0, 0, 1.]]); B = V(a.box) if a.box else None; only = a.only.split(',') if a.only else None
@nb.njit(cache=True)
def ras(P, f, col, cam, r, u, fw, F, W, H, Z, C, N, CL):
    n = len(P); q = np.empty((n, 3)); inn = np.zeros(len(CL))
    for i in range(n):
        x = P[i, 0]-cam[0]; y = P[i, 1]-cam[1]; z = P[i, 2]-cam[2]; d = x*fw[0]+y*fw[1]+z*fw[2]; q[i, 2] = d; dd = max(d, 1.); q[i, 0] = W/2+F*(x*r[0]+y*r[1]+z*r[2])/dd; q[i, 1] = H/2-F*(x*u[0]+y*u[1]+z*u[2])/dd
    for t in range(len(f)):
        a, b, c = f[t, 0], f[t, 1], f[t, 2]
        if q[a, 2] < 30 or q[b, 2] < 30 or q[c, 2] < 30: continue
        x0 = int(max(0, math.floor(min(q[a, 0], q[b, 0], q[c, 0])))); x1 = int(min(W-1, math.ceil(max(q[a, 0], q[b, 0], q[c, 0])))); y0 = int(max(0, math.floor(min(q[a, 1], q[b, 1], q[c, 1])))); y1 = int(min(H-1, math.ceil(max(q[a, 1], q[b, 1], q[c, 1]))))
        if x0 > x1 or y0 > y1: continue
        A = (q[b, 0]-q[a, 0])*(q[c, 1]-q[a, 1])-(q[c, 0]-q[a, 0])*(q[b, 1]-q[a, 1])
        if abs(A) < 1e-9: continue
        e1x = P[b, 0]-P[a, 0]; e1y = P[b, 1]-P[a, 1]; e1z = P[b, 2]-P[a, 2]; e2x = P[c, 0]-P[a, 0]; e2y = P[c, 1]-P[a, 1]; e2z = P[c, 2]-P[a, 2]; nx = e1y*e2z-e1z*e2y; ny = e1z*e2x-e1x*e2z; nz = e1x*e2y-e1y*e2x; L = math.sqrt(nx*nx+ny*ny+nz*nz)+1e-12; nx /= L; ny /= L; nz /= L
        back = ((P[a, 0]-cam[0])*nx+(P[a, 1]-cam[1])*ny+(P[a, 2]-cam[2])*nz) > 0; ia, ib, ic = 1/q[a, 2], 1/q[b, 2], 1/q[c, 2]
        for y in range(y0, y1+1):
            for x in range(x0, x1+1):
                px = x+.5; py = y+.5; wb = ((px-q[a, 0])*(q[c, 1]-q[a, 1])-(q[c, 0]-q[a, 0])*(py-q[a, 1]))/A; wc = ((q[b, 0]-q[a, 0])*(py-q[a, 1])-(px-q[a, 0])*(q[b, 1]-q[a, 1]))/A; wa = 1-wb-wc
                if wa < 0 or wb < 0 or wc < 0: continue
                iz = wa*ia+wb*ib+wc*ic
                if iz <= Z[y, x]: continue
                X = (wa*ia*P[a, 0]+wb*ib*P[b, 0]+wc*ic*P[c, 0])/iz; Y = (wa*ia*P[a, 1]+wb*ib*P[b, 1]+wc*ic*P[c, 1])/iz; ZZ = (wa*ia*P[a, 2]+wb*ib*P[b, 2]+wc*ic*P[c, 2])/iz; gone = False
                for k in range(len(CL)):
                    if CL[k, 0]*X+CL[k, 1]*Y+CL[k, 2]*ZZ > CL[k, 3]: gone = True
                if gone: continue
                Z[y, x] = iz; C[y, x, 0] = col[0]; C[y, x, 1] = col[1]; C[y, x, 2] = col[2]
                if back: N[y, x, 0] = 9
                else: N[y, x, 0] = nx; N[y, x, 1] = ny; N[y, x, 2] = nz
Z = np.zeros((H, W)); C = np.full((H, W, 3), .75); N = np.zeros((H, W, 3)); N[..., 0] = 8; n = 0; hf = math.hypot(W, H)/2/F
for s in a.names.split(','):
    fn = f'{a.folder or D+"/out"}/{s}.npz'
    if not os.path.exists(fn): print('MISSING', s); continue
    d = np.load(fn); m = json.loads(str(d['meta'])); part, T = d['part'], d['T'].astype(float)
    for k, q in enumerate(m):
        if (a.skip and re.search(a.skip, q['name'])) or (only and not any(q['name'].startswith(o) for o in only)): continue
        v = d[f'v{k}'].astype(float); fa = d[f'f{k}'].astype(np.int64); c = np.array(COL.get(q['material'], (1, 0, 1, .5, 0))[:3]); ce = (v.min(0)+v.max(0))/2; R = np.linalg.norm(v-ce, axis=1).max()
        for M in T[part == k]:
            if B is not None and not all(B[2*i] <= M[i, 3] <= B[2*i+1] for i in range(3)): continue
            o = M[:3, :3]@ce+M[:3, 3]-cam; dz = o@f; lat = np.linalg.norm(o-dz*f)
            if dz < -R or lat-R*1.6 > max(dz, 0)*hf+R: continue                         # outside the picture
            if dz > 0 and R*F/dz < .8: continue                                          # smaller than a pixel
            if any(L[:3]@(o+cam)-R > L[3] for L in CL): continue
            ras(v@M[:3, :3].T+M[:3, 3], fa, c, cam, r, u, f, F, W, H, Z, C, N, CL); n += 1
yy, xx = np.mgrid[0:H, 0:W]; d = f[None, None]+r*((xx+.5-W/2)/F)[..., None]-u*((yy+.5-H/2)/F)[..., None]; d /= np.linalg.norm(d, axis=-1, keepdims=True); nrm = lambda q: np.array(q)/np.linalg.norm(q); l1, l2 = nrm([-.5, -.5, .75]), nrm([.8, -.3, .2])
k = .28+.55*np.clip(N@l1, 0, 1)+.25*np.clip(N@l2, 0, 1); R = d-2*(d*N).sum(-1, keepdims=True)*N; sp = np.clip(R@l1, 0, 1)**12*.35+.15*np.clip(R[..., 2], 0, 1); I = C*k[..., None]+sp[..., None]; b = N[..., 0] == 9; I[b] = C[b]*.45+np.array([.28, .05, .03]); e0 = N[..., 0] == 8; I[e0] = .62
z = np.where(Z > 0, 1/np.maximum(Z, 1e-9), 1e6); e = np.zeros((H, W))
for ax in (0, 1): g = np.abs(np.diff(z, axis=ax)); q = g > np.minimum(z.take(range(g.shape[ax]), ax), 1e8)*.004+6; e[:g.shape[0], :g.shape[1]] = np.maximum(e[:g.shape[0], :g.shape[1]], q)
ao = np.ones((H, W)); zc = np.where(Z > 0, z, 0)
for wd in (14, 44): q = np.clip((zc-uniform_filter(zc, wd))/(.012*wd*np.maximum(z, 1)/F*60+1), 0, 1); ao *= 1-.42*q          # hollows are darker
I *= np.where(e0, 1, ao)[..., None]*(1-.45*e)[..., None]; I = np.clip(I, 0, 1)**.5; I = I.reshape(a.h, SS, a.w, SS, 3).mean((1, 3)); o = a.out or f'{D}/shots/{a.names.split(",")[0]}.png'; Image.fromarray((I*255).astype(np.uint8)).save(o); print('SHOT', o, n, 'pieces drawn,', round(time.time()-t0, 1), 's')
