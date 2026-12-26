"""Second code for the crank throw: same idealisation as crank_ngs.py, own mesh (gmsh), CalculiX quadratic tetrahedra. Args: mesh size, fillet size."""
import sys; from fe import *; import gmsh, itertools
r, pit, dj, dp, bore = P['stroke']/2, P['cyl_pitch'], P['main_journal_d'], P['crankpin_d'], P['crankpin_bore']
Lj, Lp, rf, Rh, Rp = .435, .390, .062, .83, .585; tw = (pit-Lj-Lp)/2; y1 = Lp/2; y2 = y1+tw
def mesh(h, hf):
    gmsh.initialize(); gmsh.option.setNumber('General.Terminal', 0); gmsh.option.setNumber('General.NumThreads', 2); o = gmsh.model.occ
    cyl = lambda z, R, a, L: (3, o.addCylinder(0, a, z, 0, L, 0, R))
    a = math.asin((Rh-Rp)/r); c, s = math.cos(a), math.sin(a); q = [o.addPoint(x, y1, z) for x, z in ((Rh*c, Rh*s), (Rp*c, r+Rp*s), (-Rp*c, r+Rp*s), (-Rh*c, Rh*s))]
    f = o.addPlaneSurface([o.addCurveLoop([o.addLine(q[i], q[(i+1) % 4]) for i in range(4)])]); b = [e for e in o.extrude([(2, f)], 0, tw, 0) if e[0] == 3]
    def ring(z, R, yw, sg):
        p = [o.addPoint(0, yw, z+R-.005), o.addPoint(0, yw, z+R+rf), o.addPoint(0, yw+sg*rf, z+R), o.addPoint(0, yw+sg*rf, z+R-.005)]; m = o.addPoint(0, yw+sg*rf, z+R+rf)
        l = o.addCurveLoop([o.addLine(p[0], p[1]), o.addCircleArc(p[1], m, p[2]), o.addLine(p[2], p[3]), o.addLine(p[3], p[0])]); return [e for e in o.revolve([(2, o.addPlaneSurface([l]))], 0, 0, z, 0, 1, 0, 2*math.pi) if e[0] == 3]
    parts = [cyl(0, Rh, y1, tw), cyl(r, Rp, y1, tw), cyl(r, dp/2, 0, y1+.01), cyl(0, dj/2, y2-.01, pit/2-y2+.01)]+b+ring(r, dp/2, y1, -1)+ring(0, dj/2, y2, 1)
    v, _ = o.fuse(parts[:1], parts[1:]); v, _ = o.cut(v, [cyl(r, bore/2, -.1, y1+tw+.2)]); o.synchronize()
    fid = gmsh.model.mesh.field; T = fid.add('MathEval')
    fid.setString(T, 'F', f'{hf}+{h/.35}*Max(0,Min(Sqrt((Sqrt(x^2+(z-{r})^2)-{dp/2})^2+(y-{y1})^2),Sqrt((Sqrt(x^2+z^2)-{dj/2})^2+(y-{y2})^2))-.075)'); g = fid.add('Min'); C = fid.add('MathEval'); fid.setString(C, 'F', str(h)); fid.setNumbers(g, 'FieldsList', [T, C]); fid.setAsBackgroundMesh(g)
    for k in ('MeshSizeFromPoints', 'MeshSizeExtendFromBoundary'): gmsh.option.setNumber('Mesh.'+k, 0)
    gmsh.option.setNumber('Mesh.Algorithm3D', 10); gmsh.model.mesh.generate(3); gmsh.model.mesh.setOrder(2)
    X, E = tets(gmsh); tri = []
    for d, t in gmsh.model.getEntities(2):
        et, el, en = gmsh.model.mesh.getElements(2, t)
        for a, n in zip(et, en):
            if a == 9: tri += [list(map(int, m)) for m in n.reshape(-1, 6)]
    gmsh.finalize(); return X, E, tri
def run(h, hf):
    X, E, tri = mesh(h, hf); used = {i for _, m in E for i in m}; X = {i: x for i, x in X.items() if i in used}; tri = [t for t in tri if all(i in used for i in t)]
    pm = [i for i, x in X.items() if abs(x[1]) < 1e-6]; jm = [i for i, x in X.items() if abs(x[1]-pit/2) < 1e-6]; hold = [i for i in jm if abs(X[i][2]) < .03]
    F = {}; tot = 0
    for t in tri:                                        # cosine pressure on the outer half of the pin
        p = [X[i] for i in t[:3]]; m = sum(p)/3
        if abs(math.hypot(m[0], m[2]-r)-dp/2) < .004 and m[1] < Lp/2-rf and m[2] > r:
            A = np.linalg.norm(np.cross(p[1]-p[0], p[2]-p[0]))/2; q = (m[2]-r)/(dp/2)*A; e = np.array([m[0], 0, m[2]-r])/(dp/2)
            for i in t[3:]: F[i] = F.get(i, 0)+q/3*e
            tot += q*e[2]
    s = 'ALL'; mat = '*MATERIAL,NAME=S\n*ELASTIC\n206E9,.3\n*DENSITY\n7850\n*SOLID SECTION,ELSET=ALL,MATERIAL=S\n'
    bend = '*STEP\n*STATIC,SOLVER=SPOOLES\n*BOUNDARY\nPM,2,2\nPM,1,1\nHOLD,3,3\n*CLOAD\n'+''.join(f'{i},{d+1},{-.5e6/tot*v[d]:.6g}\n' for i, v in F.items() for d in (0, 2))+'*NODE FILE\nU\n*EL FILE\nS\n*END STEP\n'
    jt = {}; I = 0
    for t in tri:
        p = [X[i] for i in t[:3]]; m = sum(p)/3
        if abs(m[1]-pit/2) < 1e-6:
            A = np.linalg.norm(np.cross(p[1]-p[0], p[2]-p[0]))/2
            for i in t[3:]: jt[i] = jt.get(i, 0)+A/3; I += A/3*(X[i][0]**2+X[i][2]**2)
    tri3 = [min(pm, key=lambda i: (X[i][0]-dp/2.2*math.sin(a))**2+(X[i][2]-r-dp/2.2*math.cos(a))**2) for a in (0, 2.1, 4.2)]      # three y supports stop rigid rocking, no reaction
    twist = f'*STEP\n*STATIC,SOLVER=SPOOLES\n*BOUNDARY\nPM,1,1\nPM,3,3\n'+''.join(f'{i},2,2\n' for i in tri3)+'*CLOAD\n'+''.join(f'{i},1,{1e6/I*A*X[i][2]:.6g}\n{i},3,{-1e6/I*A*X[i][0]:.6g}\n' for i, A in jt.items())+'*NODE FILE\nU\n*EL FILE\nS\n*END STEP\n'
    out = dict(h=h, h_fillet=hf, nodes=len(X))
    for nm, st in (('bend', bend), ('twist', twist)):
        f = ccx('crank_'+nm, deck(X, E, dict(PM=pm, HOLD=hold), mat+st)); S = frd(f, 'STRESS'); U = frd(f, 'DISP'); b = {}
        for k, z, R, yw, sg in (('pin', r, dp/2, y1, -1), ('journal', 0, dj/2, y2, 1)):
            b[k] = max(mises(S[i]) for i, x in X.items() if i in S and abs(math.hypot(math.hypot(x[0], x[2]-z)-R-rf, x[1]-yw-sg*rf)-rf) < 1.5e-3 and R-1e-3 < math.hypot(x[0], x[2]-z) < R+rf and (x[1]-yw)*sg > 0)/1e6
        out[nm] = b
        if nm == 'twist': th = sum(A*(X[i][2]*U[i][0]-X[i][0]*U[i][2]) for i, A in jt.items())/I; out['k_twist'] = 1e6/(2*th)
    return out
if __name__ == '__main__':
    res = []
    for h, hf in ((.16, .03), (.13, .02), (.12, .014))[:int(sys.argv[1]) if len(sys.argv) > 1 else 2]: res.append(run(h, hf)); print(json.dumps(res[-1], default=lambda v: round(float(v), 3)), flush=True)
    save('crank_calculix', res)
