"""The moving mesh of the cylinder, valve gap and lower cage: one block-structured body of revolution whose points know where they stand for every valve lift and every piston height.
Because the cells only stretch (none appears or vanishes) the motion itself loses no gas. Used by case.py; millimetres in, metres out.
Layout in the (r, z) plane:   A  column from the crown up to the valve face (r < Re) and to a slanted line from the valve edge to the liner (r > Re)
                              B  curved channel from the liner wall along the cover, through the seat gap, round the back of the valve and up the cage to the plane zif, where the fixed mesh of the upper cage begins"""
import numpy as np
def polyline(P): P = np.asarray(P, float); s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; k = np.r_[True, np.diff(s) > 1e-9]; return P[k], s[k]
def at(P, s, q): return np.c_[np.interp(q, s, P[:, 0]), np.interp(q, s, P[:, 1])]
def spacing(n, a, m, b):
    """n cells in [0,1]: first size a, middle m, last b (relative sizes)"""
    t = (np.arange(n)+.5)/n; w = np.exp(np.interp(t, [0, .45, .75, 1], np.log([a, m, m, b]))); return np.r_[0, np.cumsum(w)]/w.sum()
class Profile:
    def __init__(s, f):
        d = np.load(f); s.__dict__.update({k: d[k] for k in d.files}); s.R = float(s.R); s.zif = float(s.zif); s.Re = float(s.rv[-1])
        s.crown = lambda r: np.interp(r, s.rc, s.zc)
        s.face = lambda r: np.interp(r, s.rv, s.zv)
        s.stem = float(s.rb[-1])
        i = np.argsort(s.ru)[::-1]; ru, zu = s.ru[i], s.zu[i]                       # from the liner inwards
        s.zwall = float(np.interp(-s.R, -ru, zu)); U = [(s.R, s.zwall)]+[(r, z) for r, z in zip(ru, zu) if r < s.R-1e-6]
        s.thr = len(U); U += [(r, z) for z, r in zip(s.zw, s.rw) if z > zu[-1]+1e-6]                     # U[thr] first point of the seat bore = throat
        s.U, s.sU = polyline(U)
        s.sThr = s.sU[np.argmin(np.hypot(*(s.U-np.array(U[s.thr])).T))]
    def lower(s, L, zi):
        """valve side of channel B at lift L: from the edge up the back of the valve and along the stem to zif"""
        z0 = s.zv[-1]; k = s.zb > z0+.5; V = np.r_[[(s.Re, z0)], np.c_[s.rb[k], s.zb[k]]]; V = np.r_[V, [(s.stem, s.zif+400)]]; V[:, 1] -= L
        V, q = polyline(V); return V, q, float(np.interp(s.zif, V[:, 1], q))
def build(pro, n, nA, nCore, nMid, nRing, nGap, nEdge, nSeat, nPass, Lk, rs, edge, first=(1, 4, 1.6)):
    """n points round (multiple of 4). Returns points for every lift in Lk (piston at TDC), the piston share a of every point, cells and patches."""
    c = n//4; Re, R = pro.Re, pro.R
    # ---- plan view: square core blended into circles, then rings
    g = np.linspace(-1, 1, c+1); X, Y = np.meshgrid(g, g, indexing='ij'); s = np.maximum(abs(X), abs(Y)); per = np.zeros_like(X)
    with np.errstate(all='ignore'):
        a = np.where(abs(X) >= abs(Y), np.where(X >= 0, 0+Y/X, 4+Y/X), np.where(Y > 0, 2-X/Y, 6-X/Y)); a = np.nan_to_num(a)
    th = a*np.pi/4; w = s**2; rc = nCore; P0 = np.stack([(1-w)*.78*X*rc+w*s*rc*np.cos(th), (1-w)*.78*Y*rc+w*s*rc*np.sin(th)], -1)
    idc = np.arange((c+1)**2).reshape(c+1, c+1)
    # outer edge of the core in order of angle, starting at theta = -45 degrees (corner c,0)
    ed = np.r_[idc[c, :-1], idc[::-1, c][:-1], idc[0, ::-1][:-1], idc[:-1, 0]]; thE = th.reshape(-1)[ed]
    rm = np.linspace(rc, Re, nMid+1)[1:]; fr = spacing(nRing, 1, 1.35, .8); rr = Re+(R-Re)*fr[1:]; rad = np.r_[rm, rr]
    plan = [P0.reshape(-1, 2)]+[np.c_[q*np.cos(thE), q*np.sin(thE)] for q in rad]; plan = np.concatenate(plan); nc2 = (c+1)**2; ring = lambda j: ed if j < 0 else nc2+j*n+np.arange(n)
    quads = [np.stack([idc[:-1, :-1], idc[1:, :-1], idc[1:, 1:], idc[:-1, 1:]], -1).reshape(-1, 4)]
    for j in range(len(rad)): u, v = ring(j-1), ring(j); quads.append(np.stack([u, v, np.roll(v, -1), np.roll(u, -1)], -1))
    quads = np.concatenate(quads); rp = np.hypot(*plan.T); np2 = len(plan)
    # ---- column A
    eta = spacing(nA, *first); zcr = pro.crown(rp); LK = np.asarray(Lk, float); K = len(LK); PA = np.zeros((K, nA+1, np2, 3)); share = np.zeros((nA+1, np2)); share[:] = (1-eta)[:, None]
    zi0 = .5*(pro.crown(R)+pro.zwall); top = np.zeros((K, np2)); zis = []
    for k, L in enumerate(LK):
        zi = zi0-L; zE = pro.zv[-1]-L; zis.append(zi); top[k] = np.where(rp <= Re+1e-6, pro.face(np.minimum(rp, Re))-L, zE+(zi-zE)*(rp-Re)/(R-Re))
        PA[k, :, :, :2] = plan; PA[k, :, :, 2] = zcr+(top[k]-zcr)*eta[:, None]
    # ---- channel B: nodes i along the stream (0 at the liner), j from the valve side (0) to the cover side (nGap)
    e = edge; sE = np.interp(-e['rE'], -pro.U[:len(pro.U)][pro.sU <= pro.sThr][:, 0], pro.sU[pro.sU <= pro.sThr]); sRim = np.interp(-e['rRim'], -pro.U[pro.sU <= pro.sThr][:, 0], pro.sU[pro.sU <= pro.sThr])
    fr_in = 1-fr[::-1]                                                         # ring nodes from the liner inwards
    q = np.r_[fr_in*sE, sE+(sRim-sE)*np.linspace(0, 1, nEdge+1)[1:], sRim+(pro.sThr-sRim)*np.linspace(0, 1, nSeat+1)[1:], pro.sThr+(pro.sU[-1]-pro.sThr)*spacing(nPass, .5, 1.1, 1.1)[1:]]; Ui = at(pro.U, pro.sU, q); Ui[:nRing+1, 0] = R-(R-e['rE'])*fr_in
    Ui[:nRing+1, 1] = np.interp(-Ui[:nRing+1, 0], -pro.U[pro.sU <= pro.sThr][:, 0], pro.U[pro.sU <= pro.sThr][:, 1]); nI = len(q); iThr = nRing+nEdge+nSeat; gz = np.linspace(0, 1, nGap+1); PB = np.zeros((K, nI, nGap+1, 2))
    for k, L in enumerate(LK):
        V, sv, send = pro.lower(L, zis[k]); sRt = float(np.interp(e['zRim']-L, V[:, 1], sv)); sCt = float(np.interp(e['zThr']-L, V[:, 1], sv))
        zE = V[0, 1]; W0 = np.c_[R-(R-Re)*fr_in, zE+(zis[k]-zE)*(1-fr_in)]
        qs = np.r_[sRt*np.linspace(0, 1, nEdge+1)[1:], sRt+(sCt-sRt)*np.linspace(0, 1, nSeat+1)[1:], sCt+(send-sCt)*spacing(nPass, .5, 1.1, 1.1)[1:]]
        W = np.r_[W0, at(V, sv, qs)]; PB[k] = W[:, None]*(1-gz)[:, None]+Ui[:, None]*gz[:, None]
        if 'smooth' in e: smooth(PB[k], iThr, e['smooth'])
    # every corner of every cell of the section, at every lift, must turn the same way
    q0, q1, q2, q3 = PB[:, :-1, :-1], PB[:, 1:, :-1], PB[:, 1:, 1:], PB[:, :-1, 1:]; x = lambda a, b, c: ((b-a)[..., 0]*(c-a)[..., 1]-(b-a)[..., 1]*(c-a)[..., 0])/(np.linalg.norm(b-a, axis=-1)*np.linalg.norm(c-a, axis=-1)+1e-30); W_ = -np.stack([x(q0, q1, q3), x(q1, q2, q0), x(q2, q3, q1), x(q3, q0, q2)], -1); bad = np.argwhere(W_.min(-1) <= 0)
    if len(bad): print('crossed cells (lift, along, across):', [(float(LK[a]), int(b)-iThr, int(c)) for a, b, c in bad[:20]], len(bad))
    build.crossed = len(bad); build.sine = float(W_.min()); build.sine_low = float(W_[:3].min()); build.sine_seat = float(W_[:3, max(iThr-nSeat, 0):iThr+2].min())
    # ---- number all points: A first, then B without the nodes it shares with A (j = 0, i <= nRing)
    idA = np.arange((nA+1)*np2).reshape(nA+1, np2); N0 = idA.size; idB = -np.ones((nI, nGap+1, n), int); J = len(rad)-1
    for i in range(nRing+1): idB[i, 0] = idA[nA, ring(J-i)] if J-i >= 0 else idA[nA, ed]
    free = idB < 0; idB[free] = N0+np.arange(free.sum()); npt = N0+free.sum(); P = np.zeros((K, npt, 3)); al = np.zeros(npt); P[:, :N0] = PA.reshape(K, N0, 3); al[:N0] = share.reshape(-1)
    for k in range(K):
        x = np.stack([PB[k][:, :, None, 0]*np.cos(thE), PB[k][:, :, None, 0]*np.sin(thE), np.repeat(PB[k][:, :, None, 1], n, 2)], -1); P[k][idB[free]] = x[free]
    # ---- cells
    lo, hi = idA[:-1], idA[1:]; CA = np.concatenate([np.concatenate([lo[k][quads], hi[k][quads]], 1) for k in range(nA)])
    i, j, t = np.meshgrid(np.arange(nI-1), np.arange(nGap), np.arange(n), indexing='ij'); t1 = (t+1) % n
    CB = np.stack([idB[i, j, t], idB[i, j, t1], idB[i+1, j, t1], idB[i+1, j, t], idB[i, j+1, t], idB[i, j+1, t1], idB[i+1, j+1, t1], idB[i+1, j+1, t]], -1); inCyl = (i < iThr).reshape(-1); CB = CB.reshape(-1, 8)
    order = np.r_[np.where(inCyl)[0], np.where(~inCyl)[0]]; CB = CB[order]; cells = np.concatenate([CA, CB]); nCyl = len(CA)+int(inCyl.sum())
    S = {}; m = np.zeros(npt, bool)
    def mark(name, ids): q = m.copy(); q[np.asarray(ids).reshape(-1)] = True; S[name] = q
    mark('crown', idA[0]); zb = pro.crown(R)-pro.S+eta*(zi0-LK[0]-pro.crown(R)+float(pro.S)); kp = int(np.searchsorted(zb, pro.portTop+6))           # only the lowest rings of the bore ever come down to the ports
    mark('linerSide', idA[:kp+1, ring(J)]); mark('linerUp', idA[kp:, ring(J)]); mark('valve', np.r_[idA[nA][rp <= Re+1e-6], idB[nRing:, 0].reshape(-1)]); mark('coverWall', np.r_[idB[0].reshape(-1), idB[:iThr+1, nGap].reshape(-1)]); mark('cageWall', idB[iThr:, nGap]); mark('cageTop', idB[-1])
    thrFace = np.stack([idB[iThr, :-1][:, :], np.roll(idB[iThr, :-1], -1, 1), np.roll(idB[iThr, 1:], -1, 1), idB[iThr, 1:]], -1).reshape(-1, 4)
    return dict(P=P/1000., a=al, cells=cells, nCyl=nCyl, sets=S, throat=thrFace, Lk=LK/1000.)
def smooth(G, iThr, it):
    for _ in range(it): G[1:-1, 1:-1] = .5*G[1:-1, 1:-1]+.125*(G[:-2, 1:-1]+G[2:, 1:-1]+G[1:-1, :-2]+G[1:-1, 2:])
FACES = np.array([[0, 3, 2, 1], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]])
def orient(P, C):
    """make every hexahedron right-handed"""
    a, b, d, e = (P[C[:, k]] for k in (0, 1, 3, 4)); v = np.einsum('ij,ij->i', np.cross(b-a, d-a), e-a); C = C.copy(); q = v < 0; C[q] = C[q][:, [0, 3, 2, 1, 4, 7, 6, 5]]; return C
def topology(m):
    """cells -> faces, owner, neighbour, patches (OpenFOAM order). The seat throat is given apart, as a pair of patches on the same points (first one: outward from the cylinder)."""
    C = orient(m['P'][0], m['cells']); nC = len(C); F = C[:, FACES].reshape(-1, 4); own = np.repeat(np.arange(nC), 6); key = np.sort(F, 1); npt = len(m['a'])
    h = (key[:, 0].astype(np.int64)*npt+key[:, 1])*1000003+key[:, 2]*7919+key[:, 3]; o = np.lexsort((own, h)); h_ = h[o]; same = h_[1:] == h_[:-1]; a = o[:-1][same]; b = o[1:][same]; assert (key[a] == key[b]).all() and (own[a] < own[b]).all()
    paired = np.zeros(len(F), bool); paired[a] = paired[b] = True; tk = np.sort(m['throat'], 1); isT = np.isin(h_[:-1][same], (tk[:, 0].astype(np.int64)*npt+tk[:, 1])*1000003+tk[:, 2]*7919+tk[:, 3]); assert isT.sum() == len(tk)
    ta, tb = a[isT], b[isT]; a, b = a[~isT], b[~isT]; r = np.lexsort((own[b], own[a])); a, b = a[r], b[r]; faces = [F[a]]; owner = [own[a]]; neigh = own[b]; pat = []; bf = np.where(~paired)[0]
    pat.append(('seatIn', F[ta], own[ta])); m_ = F[tb]; key2 = {tuple(k): i for i, k in enumerate(np.sort(m_, 1))}; ix = np.array([key2[tuple(k)] for k in np.sort(F[ta], 1)]); pat.append(('seatOut', F[ta][:, [0, 3, 2, 1]], own[tb][ix]))
    left = np.ones(len(bf), bool)
    for n in ('crown', 'linerSide', 'linerUp', 'valve', 'coverWall', 'cageWall', 'cageTop'):
        q = left & m['sets'][n][F[bf]].all(1); left &= ~q; pat.append((n, F[bf[q]], own[bf[q]]))
    assert not left.any(), f'{left.sum()} faces without a patch'
    return dict(faces=faces[0], owner=owner[0], neigh=neigh, patches=pat, nCells=nC)
def volumes(P, C):
    """volume of hexahedra split into tetrahedra about the mean point"""
    x = P[C]; c = x.mean(1); v = 0
    for f in FACES:
        q = x[:, f]; m = q.mean(1)
        for i in range(4): v = v+np.einsum('ij,ij->i', np.cross(q[:, i]-m, q[:, (i+1) % 4]-m), m-c)/6
    return abs(v)
