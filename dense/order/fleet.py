"""The same question as engine.path, asked for thousands of bodies at once: what stands in the way of this body on these legs, when everything that left before move t is gone?
Every worker looks for neighbours by box, then asks the exact sweep (sweep.py). Answers are kept under the shapes, how they lie to each other, the leg and the text of sweep.py, so equal bays cost nothing and a bay that differs by 0.05 mm is measured.
gone[i] = number of the move with which piece i left (infinity: still there). A task sees the pieces with gone > t."""
import os, sys, hashlib, multiprocessing as mp, time
import numpy as np
import engine, sweep
from engine import Engine, RULE, calm
FMEMO = os.environ.get('FLEET_MEMO', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cache', 'fleet.npz')); CELL = 400.; INF = np.inf
class Memo:
    """sorted keys with their answers; a few layers, joined when they are many"""
    def __init__(s, f=FMEMO):
        s.f = f; s.L = []
        if os.path.exists(f):
            z = np.load(f)
            if int(z['rule']) == RULE: s.L = [(z['key'], z['res'])]
    def get(s, k):
        """(known?, answers)"""
        ok = np.zeros(len(k), bool); r = np.zeros((len(k), 6), np.float32)
        for K, R in s.L:
            if not len(K): continue
            p = np.minimum(np.searchsorted(K, k), len(K)-1); h = K[p] == k; r[h] = R[p[h]]; ok |= h
        return ok, r
    def add(s, k, r):
        o = np.argsort(k); s.L.append((k[o], r[o].astype(np.float32)))
        while len(s.L) > 1 and (len(s.L[-2][0]) < 3*len(s.L[-1][0]) or len(s.L) > 9): a, b = s.L.pop(), s.L.pop(); K = np.concatenate([a[0], b[0]]); R = np.concatenate([a[1], b[1]]); K, u = np.unique(K, return_index=True); s.L.append((K, R[u]))
    def __len__(s): return sum(len(K) for K, _ in s.L)
    def save(s):
        if not s.L: return
        K = np.concatenate([a for a, _ in s.L]); R = np.concatenate([b for _, b in s.L]); K, u = np.unique(K, return_index=True); s.L = [(K, R[u])]; os.makedirs(os.path.dirname(os.path.abspath(s.f)), exist_ok=True); t = f'{s.f}.{os.getpid()}.npz'; np.savez(t, key=K, res=R[u], rule=RULE); os.replace(t, s.f)
class Fleet:
    def __init__(s, E, jobs): s.E = E; s.jobs = jobs; s.memo = Memo(); s.gone = np.full(E.n, INF); s.rebin(); s.asked = s.new = 0
    def rebin(s):
        """pieces by slices of 400 mm along the shaft"""
        E = s.E; a, b = np.floor(E.lo[:, 1]/CELL).astype(int), np.floor(E.hi[:, 1]/CELL).astype(int); s.b0 = a.min(); s.nb = b.max()-s.b0+1; n = b-a+1; who = np.repeat(np.arange(E.n), n); first = np.repeat(np.cumsum(n)-n, n); cell = np.repeat(a, n)+np.arange(n.sum())-first-s.b0; o = np.argsort(cell, kind='stable'); s.who = who[o]; s.at = np.searchsorted(cell[o], np.arange(s.nb+1))
    def near(s, lo, hi, t):
        E = s.E; a, b = max(0, int(np.floor(lo[1]/CELL))-s.b0), min(s.nb-1, int(np.floor(hi[1]/CELL))-s.b0)
        if b < a: return np.empty(0, int)
        J = s.who[s.at[a]:s.at[b+1]]; J = J[(s.gone[J] > t) & (E.lo[J] < hi-.2).all(1) & (E.hi[J] > lo+.2).all(1)]; return np.unique(J) if b > a else J
    def keys(s, i, J, u, d, L, allow):
        E = s.E; A = E.T[i][:3, :3]; n = len(J); r = np.einsum('ji,njk->nik', A, E.T[J][:, :3, :3]); t = (E.T[J][:, :3, 3]-E.T[i][:3, 3]-u)@A; e = A.T@d
        q = np.empty((n, 20), np.int64); q[:, 0] = RULE; q[:, 1] = E.fp[E.k[i]]; q[:, 2] = E.fp[E.k[J]]; q[:, 3:12] = np.round(r.reshape(n, 9)*1e4); q[:, 12:15] = np.round(t*20); q[:, 15:18] = np.round(e*1e4); q[:, 18] = round(min(L, 1e7)*10); q[:, 19] = np.round(allow*100)
        return np.array([int.from_bytes(hashlib.blake2b(x.tobytes(), digest_size=8).digest(), 'little', signed=True) for x in q], np.int64)
    def pairs(s, body, legs, t, turns=True):
        """every pair of boxes that can meet on the way: arrays key, i, j, leg, [ux uy uz dx dy dz L allow]"""
        E = s.E; body = np.asarray(body, int); K, I, JJ, G, X = [], [], [], [], []; u = np.zeros(3); own = np.zeros(0, int) if len(body) < 2 else np.sort(body)
        for g, (x, y, z, L) in enumerate(legs):
            d = np.array((x, y, z), float); d /= np.linalg.norm(d); m, p = np.minimum(0, d*L), np.maximum(0, d*L); J0 = s.near(E.lo[body].min(0)+u+m, E.hi[body].max(0)+u+p, t); J0 = J0[J0 != body[0]] if len(body) == 1 else J0[~np.isin(J0, own)]; skew = (np.abs(d) < .999).all(); R = sweep.basis(d) if skew else None
            if skew and len(J0): A = R@E.T[J0][:, :3, :3]; cj = np.einsum('nij,nj->ni', A, E.m[E.k[J0]])+E.T[J0][:, :3, 3]@R.T; ej = np.einsum('nij,nj->ni', np.abs(A), E.h[E.k[J0]])
            for i in body:
                if not len(J0): break
                w = ((E.lo[J0] < E.hi[i]+u+p-.2) & (E.hi[J0] > E.lo[i]+u+m+.2)).all(1)
                if skew: A = R@E.T[i][:3, :3]; c = A@E.m[E.k[i]]+R@(E.T[i][:3, 3]+u); e = np.abs(A)@E.h[E.k[i]]; top = np.array([0, 0, L]); w &= ((cj-ej < c+e+top) & (cj+ej > c-e)).all(1)
                J = J0[w]
                if not len(J): continue
                al = np.zeros(len(J))
                if turns: al = E.allowed(i, J, u, d)
                K.append(s.keys(i, J, u, d, L, al)); n = len(J); I.append(np.full(n, i)); JJ.append(J); G.append(np.full(n, g)); X.append(np.c_[np.tile(np.r_[u, d, L], (n, 1)), al])
            u = u+d*L
        if not K: return None
        return np.concatenate(K), np.concatenate(I), np.concatenate(JJ), np.concatenate(G), np.concatenate(X)
    def ask(s, tasks, turns=True, full=False):
        """tasks = [(body, legs or a function number, t)] -> for each (legs, [(mover, blocker, leg, width, reach, point)]). legs may be ('way', k): the k-th way of planner.ways, found by the worker"""
        global _S; _S = s; out = [None]*len(tasks); n = len(tasks)
        if not n: return out
        size = max(1, min(200, n//(s.jobs*5)+1)); ch = [(a, tasks[a:a+size], turns, full) for a in range(0, n, size)]; P = _pool(s.jobs, n > 40); rows = []
        for a, res, un in (P.imap_unordered(_one, ch) if P else map(_one, ch)):
            for k, r in enumerate(res): out[a+k] = r
            if un is not None: rows.append(un)
        if P: P.close(); P.join()
        if rows:
            K = np.concatenate([r[0] for r in rows]); M = np.concatenate([r[1] for r in rows]); u, first, inv = np.unique(K, return_index=True, return_inverse=True); todo = M[first]; s.asked += len(K); s.new += len(u); o = np.argsort(s.E.k[todo[:, 1].astype(int)]*10000+s.E.k[todo[:, 2].astype(int)] % 10000); c = max(1, min(300, len(u)//(s.jobs*8)+1)); cuts = [todo[o[a:a+c]] for a in range(0, len(u), c)]; P = _pool(s.jobs, len(u) > 60)
            R = np.empty((len(u), 6), np.float32); R[o] = np.concatenate(list(P.imap(_two, cuts) if P else map(_two, cuts)))
            if P: P.close(); P.join()
            s.memo.add(u, R); r = R[inv]; hit = np.flatnonzero(r[:, 0] > 0)
            for q in hit: x = M[q]; out[int(x[0])][1].append(s.row(int(x[1]), int(x[2]), int(x[3]), x[4:7], r[q]))
        return out
    def row(s, i, j, g, u, r): return (i, j, g, float(r[0]), float(r[1]), (s.E.T[i][:3, :3]@r[2:5]+s.E.T[i][:3, 3]+u).round().astype(int).tolist())
_S = None; WAYS = None
def _pool(n, yes): return mp.get_context('fork').Pool(n, initializer=calm) if yes and n > 1 else None
def _one(c):
    s = _S; a, T, turns, full = c; res, ks, ms = [], [], []
    for n, (body, legs, t) in enumerate(T):
        if legs and legs[0] == 'way': legs = WAYS(s, body, legs[1], t)
        if legs is None: res.append(None); continue
        q = s.pairs(body, legs, t, turns); hits = []
        if q is not None:
            K, I, J, G, X = q; ok, r = s.memo.get(K)
            for p in np.flatnonzero(ok & (r[:, 0] > 0)): hits.append(s.row(int(I[p]), int(J[p]), int(G[p]), X[p, :3], r[p]))
            w = ~ok
            if w.any(): ks.append(K[w]); ms.append(np.c_[np.full(w.sum(), a+n), I[w], J[w], G[w], X[w]])
        res.append((legs, hits))
    return a, res, (np.concatenate(ks), np.concatenate(ms)) if ks else None
def _two(M):
    E = _S.E; out = np.zeros((len(M), 6), np.float32)
    for n, x in enumerate(M):
        i, j = int(x[1]), int(x[2]); T = E.T[i].copy(); T[:3, 3] += x[4:7]; A = np.linalg.inv(T); r = sweep.hit(E.V[E.k[i]], E.F[E.k[i]], np.eye(4), E.V[E.k[j]], E.F[E.k[j]], A@E.T[j], A[:3, :3]@x[7:10], x[10], x[11]); p = r[2] if r[2] is not None else (0, 0, 0); out[n] = (r[0], r[1], *p, r[3])
    return out
