"""Who is in front: front(V, F, kind, T, eye, at, w, h, fov) -> h x w piece numbers, -1 where nothing is. A small depth picture of every piece, for pack.py."""
import math, numpy as np, numba as nb
@nb.njit(cache=True)
def _draw(q, f, me, W, H, Z, I):
    for t in range(len(f)):
        a, b, c = f[t, 0], f[t, 1], f[t, 2]
        if q[a, 2] < 30 or q[b, 2] < 30 or q[c, 2] < 30: continue
        x0 = max(0, int(math.floor(min(q[a, 0], q[b, 0], q[c, 0])))); x1 = min(W-1, int(max(q[a, 0], q[b, 0], q[c, 0]))); y0 = max(0, int(math.floor(min(q[a, 1], q[b, 1], q[c, 1])))); y1 = min(H-1, int(max(q[a, 1], q[b, 1], q[c, 1])))
        A = (q[b, 0]-q[a, 0])*(q[c, 1]-q[a, 1])-(q[c, 0]-q[a, 0])*(q[b, 1]-q[a, 1])
        if x0 > x1 or y0 > y1 or abs(A) < 1e-9: continue
        for y in range(y0, y1+1):
            for x in range(x0, x1+1):
                px = x+.5; py = y+.5; v = ((px-q[a, 0])*(q[c, 1]-q[a, 1])-(q[c, 0]-q[a, 0])*(py-q[a, 1]))/A; w = ((q[b, 0]-q[a, 0])*(py-q[a, 1])-(px-q[a, 0])*(q[b, 1]-q[a, 1]))/A
                if v < 0 or w < 0 or v+w > 1: continue
                z = (1-v-w)/q[a, 2]+v/q[b, 2]+w/q[c, 2]
                if z > Z[y, x]: Z[y, x] = z; I[y, x] = me
def front(V, F, kind, T, eye, at, w, h, fov, SS=2):
    eye = np.array(eye, float); f = np.array(at, float)-eye; f /= np.linalg.norm(f); r = np.cross(f, (0, 0, 1.)); r /= np.linalg.norm(r); R = np.stack([r, np.cross(r, f), f]); W, H = w*SS, h*SS; a = w/h; tan = math.tan(math.radians(fov)/2)
    if a > 1.5: tan *= 1.5/a                                      # as fovFor() in main.js
    k = H/2/tan; Z = np.zeros((H, W)); I = np.full((H, W), -1, np.int64); mid = [((v.min(0)+v.max(0))/2, np.linalg.norm(np.ptp(v, axis=0))/2) for v in V]
    for i in range(len(kind)):
        c, q = mid[kind[i]]; p = R@(T[i, :3, :3]@c+T[i, :3, 3]-eye)
        if p[2] < -q or q*k/max(p[2]-q, 1) < .4 or abs(p[0])-q*1.5 > max(p[2]+q, 1)*W/2/k or abs(p[1])-q*1.5 > max(p[2]+q, 1)*H/2/k: continue
        x = (V[kind[i]].astype(float)@T[i, :3, :3].T+T[i, :3, 3]-eye)@R.T; z = np.maximum(x[:, 2], 1); _draw(np.stack([W/2+k*x[:, 0]/z, H/2-k*x[:, 1]/z, x[:, 2]], 1), F[kind[i]].astype(np.int64), i, W, H, Z, I)
    return I
