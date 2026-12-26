"""Builds a ready OpenFOAM case:  python3 flow/case.py engine|t50 MESH [--dir D]     MESH: a row of MESHES below
Fixed parts (scavenge space with ports, upper cage with branch) are meshed by snappyHexMesh from the solids' own surface; the moving part comes from mesher.py.
Coupling: ports to bore by cyclicACMI (the piston covers and uncovers the ports by its own motion), lower to upper cage by cyclicAMI; the seat is interior faces or walls, see assemble."""
import os, sys, json, re, subprocess, shutil, numpy as np
from mesher import *
HERE = os.path.dirname(os.path.abspath(__file__)); OF = ([] if 'FARM_CPUS' in os.environ else ['nice', '-n', '10'])+[HERE+'/lib/foam']
#            n    nA  mid ring gap edge seat pass  scav: base, port level, wall level   exhaust: base, level
MESHES = dict(rough=dict(n=48, nA=34, nMid=2, nRing=6, nGap=6, nEdge=2, nSeat=2, nPass=14, scav=(.16, 3, 1), exh=(.07, 1)),
              coarse=dict(n=96, nA=56, nMid=4, nRing=11, nGap=8, nEdge=2, nSeat=2, nPass=20, scav=(.12, 3, 1), exh=(.05, 1)),
              medium=dict(n=128, nA=76, nMid=5, nRing=15, nGap=11, nEdge=3, nSeat=3, nPass=27, scav=(.09, 3, 1), exh=(.0375, 1)),
              fine=dict(n=192, nA=110, nMid=8, nRing=22, nGap=16, nEdge=4, nSeat=4, nPass=40, scav=(.062, 3, 1), exh=(.026, 1)))
PATCHES = ['crown', 'linerSide', 'portFace', 'cageTop', 'cageFace', 'linerWall', 'linerUp', 'valve', 'coverWall', 'cageWall', 'exhWall', 'scavWall', 'portShut', 'seatIn', 'seatOut', 'inlet', 'outlet']
HEAD = 'FoamFile {{ version 2.0; format ascii; class {}; object {}; }}\n'
def w(path, cls, body): os.makedirs(os.path.dirname(path), exist_ok=True); open(path, 'w').write(HEAD.format(cls, os.path.basename(path))+body)
def run(cmd, cwd, log):
    with open(log, 'w') as f: r = subprocess.run(OF+cmd, cwd=cwd, stdout=f, stderr=subprocess.STDOUT)
    if r.returncode: print(open(log, errors='replace').read()[-2500:], flush=True); raise SystemExit(f'{" ".join(cmd)} failed, see {log}')
# ---------------------------------------------------------------- reading and writing meshes
def readfoam(f, kind):
    t = open(f).read(); t = t[t.index('(', t.index('// * *') if '// * *' in t else 0)+1:t.rindex(')')]
    if kind == 'v': return np.fromstring(t.replace('(', ' ').replace(')', ' '), sep=' ').reshape(-1, 3)
    if kind == 'i': return np.fromstring(t, sep=' ', dtype=int)
    if kind == 'f': return [np.array(q.split(), int) for q in re.findall(r'\d+\(([^)]*)\)', t)]
def readmesh(d):
    b = re.sub(r'//.*', '', open(d+'/boundary').read()); b = b[b.index('(')+1:]; pat = [(m[1], int(re.search(r'nFaces\s+(\d+)', m[2])[1]), int(re.search(r'startFace\s+(\d+)', m[2])[1])) for m in re.finditer(r'(\w+)\s*\{([^}]*)\}', b)]
    return dict(p=readfoam(d+'/points', 'v'), f=readfoam(d+'/faces', 'f'), o=readfoam(d+'/owner', 'i'), n=readfoam(d+'/neighbour', 'i'), pat=pat)
def snappy(name, geo, part, patches, inside, base, lev, wall, refine):
    d = f'{HERE}/case/{name}/{part}_{base}_{lev}'
    import hashlib, inspect; mark = hashlib.sha256(open(geo, 'rb').read()+repr((patches, inside, base, lev, wall, refine)).encode()+inspect.getsource(snappy).encode()).hexdigest(); q = d+'/constant/polyMesh/owner.done'      # a stored mesh counts only if shape and settings are the same to the byte
    if os.path.exists(q) and open(q).read() == mark: return d+'/constant/polyMesh'
    shutil.rmtree(d, ignore_errors=True); os.makedirs(d+'/constant/triSurface'); shutil.copy(geo, d+f'/constant/triSurface/{part}.stl')
    v = np.array([l.split()[1:] for l in open(geo) if l.startswith('vertex')], float); lo, hi = v.min(0)-.51*base, v.max(0)+.47*base; k = np.ceil((hi-lo)/base).astype(int); hi = lo+k*base
    X = lambda i: ' '.join(f'{q:.6f}' for q in (hi[0] if i & 1 else lo[0], hi[1] if i & 2 else lo[1], hi[2] if i & 4 else lo[2]))
    w(d+'/system/blockMeshDict', 'dictionary', 'scale 1; vertices (%s); blocks (hex (0 1 3 2 4 5 7 6) (%d %d %d) simpleGrading (1 1 1)); edges (); boundary (); mergePatchPairs ();' % (' '.join(f'({X(i)})' for i in range(8)), *k))
    w(d+'/system/controlDict', 'dictionary', 'application snappyHexMesh; startFrom startTime; startTime 0; stopAt endTime; endTime 1; deltaT 1; writeControl timeStep; writeInterval 1; writeFormat ascii; writePrecision 10;')
    w(d+'/system/fvSchemes', 'dictionary', 'ddtSchemes { default none; } gradSchemes { default none; } divSchemes { default none; } laplacianSchemes { default none; } interpolationSchemes { default none; } snGradSchemes { default none; }'); w(d+'/system/fvSolution', 'dictionary', '')
    w(d+'/system/surfaceFeatureExtractDict', 'dictionary', f'{part}.stl {{ extractionMethod extractFromSurface; includedAngle 150; writeObj no; }}')
    reg = ' '.join(f'{p} {{ level ({l} {l}); patchInfo {{ type patch; }} }}' for p, l in patches.items())
    w(d+'/system/snappyHexMeshDict', 'dictionary', f'''castellatedMesh true; snap true; addLayers false;
geometry {{ {part}.stl {{ type triSurfaceMesh; name body; regions {{ {' '.join(f'{p} {{ name {p}; }}' for p in patches)} }} }} {refine[0]} }}
castellatedMeshControls {{ maxLocalCells 6000000; maxGlobalCells 6000000; minRefinementCells 0; nCellsBetweenLevels 2; maxLoadUnbalance 0.1; allowFreeStandingZoneFaces false; resolveFeatureAngle 30;
 features ({{ file "{part}.eMesh"; level {wall}; }}); refinementSurfaces {{ body {{ level ({wall} {wall}); regions {{ {reg} }} }} }} refinementRegions {{ {refine[1]} }} locationInMesh ({inside[0]} {inside[1]} {inside[2]}); }}
snapControls {{ nSmoothPatch 3; tolerance 2.0; nSolveIter 60; nRelaxIter 6; nFeatureSnapIter 12; implicitFeatureSnap false; explicitFeatureSnap true; multiRegionFeatureSnap false; }}
addLayersControls {{ relativeSizes true; layers {{}} expansionRatio 1; finalLayerThickness .3; minThickness .1; nGrow 0; featureAngle 60; nRelaxIter 3; nSmoothSurfaceNormals 1; nSmoothNormals 3; nSmoothThickness 10; maxFaceThicknessRatio .5; maxThicknessToMedialRatio .3; minMedialAxisAngle 90; nBufferCellsNoExtrude 0; nLayerIter 50; }}
meshQualityControls {{ maxNonOrtho 65; maxBoundarySkewness 20; maxInternalSkewness 4; maxConcave 80; minVol 1e-13; minTetQuality 1e-15; minArea -1; minTwist .02; minDeterminant .001; minFaceWeight .05; minVolRatio .02; minTriangleTwist -1; nSmoothScale 4; errorReduction .75; }}
mergeTolerance 1e-6;''')
    for c in (['blockMesh'], ['surfaceFeatureExtract'], ['snappyHexMesh', '-overwrite'], ['checkMesh']): run(c, d, d+f'/log.{c[0]}')
    open(d+'/constant/polyMesh/owner.done', 'w').write(mark); print(open(d+'/log.checkMesh').read()[-900:]); return d+'/constant/polyMesh'
def points(d, P):
    with open(d+'/points', 'w') as f: f.write(HEAD.format('vectorField', 'points')+f'{len(P)}\n(\n'); np.savetxt(f, P, fmt='(%.12g %.12g %.12g)'); f.write(')\n')
def writemesh(D, P, F, own, nei, patches, extra):
    d = D+'/constant/polyMesh'; os.makedirs(d, exist_ok=True); points(d, P)
    with open(d+'/faces', 'w') as f: f.write(HEAD.format('faceList', 'faces')+f'{len(F)}\n(\n'+'\n'.join(f'{len(q)}('+' '.join(map(str, q))+')' for q in F)+'\n)\n')
    for n, a in (('owner', own), ('neighbour', nei)):
        with open(d+'/'+n, 'w') as f: f.write(HEAD.format('labelList', n)+f'{len(a)}\n(\n'); np.savetxt(f, a, fmt='%d'); f.write(')\n')
    s = len(nei); b = []
    for n, k in patches: b.append(f'{n} {{ {extra.get(n, "type wall;")} nFaces {k}; startFace {s}; }}'); s += k
    w(d+'/boundary', 'polyBoundaryMesh', f'{len(b)}\n(\n'+'\n'.join(b)+'\n)\n')
def assemble(D, m, T, stat, start):
    """polyMesh out of the moving block and the two fixed meshes, twice over the same cells and points: D/mesh/open, where the seat throat is ordinary interior faces, and D/mesh/shut, where it is two walls"""
    P = [start]; np_ = len(P[0]); nc = T['nCells']; F = [list(T['faces'])]; O = [T['owner']]; N = [T['neigh']]; pat = [(n, list(f), o) for n, f, o in T['patches']]; J = dict(cylinder=[0, int(m['nCyl'])], lowerCage=[int(m['nCyl']), int(nc)])
    for name, s in stat:
        ni = len(s['n']); F.append([q+np_ for q in s['f'][:ni]]); O.append(s['o'][:ni]+nc); N.append(s['n']+nc)
        for n, k, st in s['pat']:
            if k: pat.append((n, [q+np_ for q in s['f'][st:st+k]], s['o'][st:st+k]+nc))
        k = max(s['o'].max(), s['n'].max())+1; J[name] = [int(nc), int(nc+k)]; nc += k; P.append(s['p']); np_ += len(s['p'])
    q = {n: (f, o) for n, f, o in pat}; q['linerWall'] = q['linerSide']; q['portShut'] = q['portFace']                          # coupled-with-blockage patches need their faces twice
    acmi = lambda b, c: f'type cyclicACMI; neighbourPatch {b}; nonOverlapPatch {c}; transform noOrdering; matchTolerance 1e-3;'; ami = lambda b: f'type cyclicAMI; neighbourPatch {b}; transform noOrdering; matchTolerance 1e-3; lowWeightCorrection 0.2;'
    ex = dict(inlet='type patch;', outlet='type patch;', linerSide=acmi('portFace', 'linerWall'), portFace=acmi('linerSide', 'portShut'), cageTop=ami('cageFace'), cageFace=ami('cageTop')); zones = [k for k in J]
    for state in ('open', 'shut'):
        F0, O0, N0 = F[0], O[0], N[0]; seat = None
        if state == 'open':                                                    # interior faces have to be in the order of owner, then neighbour
            f, o = q['seatIn']; n_ = q['seatOut'][1]; O1 = np.r_[O0, o]; N1 = np.r_[N0, n_]; r = np.lexsort((N1, O1)); F1 = list(F0)+list(f); F0 = [F1[i] for i in r]; O0, N0 = O1[r], N1[r]; seat = np.where(r >= len(T['faces']))[0]
        names = [n for n in PATCHES if n in q and not (state == 'open' and n in ('seatIn', 'seatOut'))]; assert set(names) | {'seatIn', 'seatOut'} == set(q), set(names) ^ set(q)
        faces = F0+sum(F[1:], []); own = np.concatenate([O0]+O[1:])
        for n in names: faces += q[n][0]; own = np.r_[own, q[n][1]]
        d = f'{D}/mesh/{state}'; writemesh(d, np.concatenate(P), faces, own, np.concatenate([N0]+N[1:]), [(n, len(q[n][0])) for n in names], ex)
        with open(d+'/constant/polyMesh/cellZones', 'w') as f:
            f.write(HEAD.format('regIOobject', 'cellZones')+f'{len(zones)}\n(\n')
            for z in zones: a, b = J[z]; f.write(f'{z} {{ type cellZone; cellLabels List<label> {b-a} ('+' '.join(map(str, range(a, b)))+'); }\n')
            f.write(')\n')
        if seat is not None:
            with open(d+'/constant/polyMesh/faceZones', 'w') as f: f.write(HEAD.format('regIOobject', 'faceZones')+f'1\n(\nseat {{ type faceZone; faceLabels List<label> {len(seat)} ('+' '.join(map(str, seat))+f'); flipMap List<bool> {len(seat)} ('+' '.join('0' for _ in seat)+'); }\n)\n')
    # processors: each coupled pair has to live on one (the solver's demand), so group 1 = both sides of the ports, 2 = both sides of the cage joint; the rest is cut freely, see parts()
    X = np.concatenate([start[m['cells']].mean(1)]+[centres_of(s) for _, s in stat]); g = np.zeros(nc, np.int8); g[np.r_[q['linerSide'][1], q['portFace'][1]]] = 1; g[np.r_[q['cageTop'][1], q['cageFace'][1]]] = 2; np.savez(D+'/mesh/groups.npz', X=X, g=g)
    np.save(D+'/mesh/fixed_points.npy', np.concatenate(P[1:])); J.update(cells=int(nc), points=int(np_), moving_points=len(m['a'])); return J
def parts(D, n):
    """cell -> processor: coupled pairs whole on processors 0 and 1, everything else by halving along the longest side"""
    q = np.load(D+'/mesh/groups.npz'); X, g = q['X'], q['g']; N = len(g); part = -np.ones(N, int); avg = N/n
    if n < 3: part = np.where(g == 2, n-1, 0); part = np.where((g == 0) & (X[:, 2] > np.median(X[:, 2])), n-1, part); return part
    for k in (1, 2):
        i = g == k; part[i] = k-1; need = int(avg-i.sum())
        if need > 0:                                                            # fill up with neighbours of the group
            from scipy.spatial import cKDTree
            d = cKDTree(X[i]).query(X)[0]; free = np.where(part < 0)[0]; free = free[g[free] == 0]; part[free[np.argsort(d[free])[:need]]] = k-1
    def cut(idx, a, b):
        if b-a == 1: part[idx] = a; return
        c = (a+b)//2; ax = np.argmax(np.ptp(X[idx], axis=0)); o = idx[np.argsort(X[idx, ax], kind='stable')]; j = int(round(len(idx)*(c-a)/(b-a))); cut(o[:j], a, c); cut(o[j:], c, b)
    cut(np.where(part < 0)[0], 2, n); return part
def motion(D, m):
    d = D+'/constant/motion'; os.makedirs(d, exist_ok=True)
    with open(d+'/a', 'w') as f: f.write(f'{len(m["a"])}\n(\n'); np.savetxt(f, m['a'], fmt='%.10g'); f.write(')\n')
    for k, P in enumerate(m['P']):
        with open(d+f'/P{k}', 'w') as f: f.write(f'{len(P)}\n(\n'); np.savetxt(f, P, fmt='(%.10g %.10g %.10g)'); f.write(')\n')

def down(th, r, l): q = np.radians(th); return r*(1-np.cos(q))+l-np.sqrt(l*l-(r*np.sin(q))**2)
def place(m, L, s):
    """points of the moving block at lift L and piston s metres below top dead centre"""
    k = int(np.clip(np.searchsorted(m['Lk'], L)-1, 0, len(m['Lk'])-2)); f = (L-m['Lk'][k])/(m['Lk'][k+1]-m['Lk'][k]); P = (1-f)*m['P'][k]+f*m['P'][k+1]; P[:, 2] -= m['a']*s; return P
def make(name, mesh, pro, edge, Lk, eng, scav, exh, D):
    """whole case but the fields. eng: rpm, r, l, th0 (crank at t = 0), th1, evo, evc, dO, dC, Lmax (m)"""
    import setup as S
    M = MESHES[mesh]; m = build(pro, M['n'], M['nA'], .67*pro.Re, M['nMid'], M['nRing'], M['nGap'], M['nEdge'], M['nSeat'], M['nPass'], Lk, None, edge); assert not build.crossed; T = topology(m); shutil.rmtree(D, ignore_errors=True); os.makedirs(D)
    lift = lambda a: S.lift(np.asarray(a, float), eng['evo'], eng['evc'], eng['dO'], eng['dC'], eng['Lmax'])
    # the mesh never closes the gap below Lk[0]: the seat is opened and shut (as faces) at the angles that keep the time integral of the lift
    a_ = np.arange(eng['evo'], eng['evc'], .002); Lf = lift(a_); L0 = m['Lk'][0]; i = np.argmax(Lf >= L0); j = len(Lf)-np.argmax(Lf[::-1] >= L0)-1; eng['seat_open'] = round(float(a_[i]-Lf[:i].sum()*.002/L0), 3); eng['seat_shut'] = round(float(a_[j]+Lf[j:].sum()*.002/L0), 3)
    start = place(m, max(float(lift([eng['th0']])[0]), L0), down(eng['th0'], eng['r'], eng['l'])); J = assemble(D, m, T, [('scavengeSpace', readmesh(scav)), ('upperCage', readmesh(exh))], start); motion(D, m); C = m['cells']; V = volumes(start, C); assert V.min() > 0
    tl = np.arange(0, 360.01, .25); w(D+'/constant/dynamicMeshDict', 'dictionary', f"""dynamicFvMesh dynamicMotionSolverFvMesh; motionSolverLibs (); motionSolver engineMotion;
engineMotionCoeffs {{ rpm {eng['rpm']}; crankRadius {eng['r']}; rodLength {eng['l']}; thetaAtZero {eng['th0']}; stations ({' '.join(f'{x:.6g}' for x in m['Lk'])}); lift {S.table(tl, S.lift(tl, eng['evo'], eng['evc'], eng['dO'], eng['dC'], eng['Lmax']))}; }}\n""")
    J.update(mesh=mesh, engine=eng, lift_stations_m=list(m['Lk']), volume_cylinder_start=float(V[:m['nCyl']].sum())); json.dump(J, open(D+'/case.json', 'w'), indent=1); np.savez(D+'/block.npz', P=m['P'], a=m['a'], cells=C, Lk=m['Lk'], nCyl=m['nCyl'])
    S.thermo(D); S.schemes(D); return J, m, start[C].mean(1)
def centres(d): return centres_of(readmesh(d))
def volumes_of(s):
    """cell volumes of a fixed mesh (pyramids from the face means)"""
    V = np.zeros(max(s['o'].max(), s['n'].max())+1); ni = len(s['n'])
    for i, q in enumerate(s['f']):
        x = s['p'][q]; c = x.mean(0); d = x-c; a = .5*np.cross(d, np.roll(d, -1, 0)); v = float((a*(x+np.roll(x, -1, 0)+c)/3).sum())/3; V[s['o'][i]] += v
        if i < ni: V[s['n'][i]] -= v
    return V
def centres_of(s):
    """rough cell centres of a fixed mesh (mean of face means)"""
    n = max(s['o'].max(), s['n'].max())+1; fc = np.array([s['p'][q].mean(0) for q in s['f']]); c = np.zeros((n, 3)); k = np.zeros(n); np.add.at(c, s['o'], fc); np.add.at(k, s['o'], 1); ni = len(s['n']); np.add.at(c, s['n'], fc[:ni]); np.add.at(k, s['n'], 1); return c/k[:, None]
