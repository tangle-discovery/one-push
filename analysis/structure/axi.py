"""Axisymmetric heat flow + thermo-elastic stress of a polygon section, in NGSolve and in CalculiX, each with its own mesh.
section: list of closed loops, first the outline then holes; a loop is a list of (r, z, edge name to the next point).
heat: {edge: ('flux', q) or ('film', h, T)}; press: {edge: p}; fix: {edge: 'z' | 'r' | 'plane'}  ('plane' = edge stays straight and force-free on average in r, NGSolve and CalculiX)."""
from fe import *
def ngs(section, mat, heat, press, fix, h, order=3, Tref=20.):
    from netgen.occ import WorkPlane, Axes, OCCGeometry, Segment, Wire, Face, Pnt
    import ngsolve as n
    n.SetNumThreads(1)
    def face(loop):
        e = []
        for i, (r, z, nm) in enumerate(loop):
            q = loop[(i+1) % len(loop)]; s = Segment(Pnt(r, z, 0), Pnt(q[0], q[1], 0)); s.edges.name = nm; e.append(s)
        return Face(Wire(e))
    f = face(section[0])
    for hole in section[1:]: f = f-face(hole)
    for loop in section:                                 # names are set on the finished face: cutting holes drops them
        for i, (r, z, nm) in enumerate(loop):
            q = loop[(i+1) % len(loop)]
            for ed in f.edges:
                c = ed.center
                if abs((q[0]-r)*(c.y-z)-(q[1]-z)*(c.x-r)) < 1e-9 and min(r, q[0])-1e-7 <= c.x <= max(r, q[0])+1e-7 and min(z, q[1])-1e-7 <= c.y <= max(z, q[1])+1e-7: ed.name = nm
    m = n.Mesh(OCCGeometry(f, dim=2).GenerateMesh(maxh=h)); r = n.x
    V = n.H1(m, order=order); u, v = V.TnT(); a = n.BilinearForm(V); L = n.LinearForm(V); a += r*mat['k']*n.grad(u)*n.grad(v)*n.dx
    for e, b in heat.items():
        if b[0] == 'flux': L += r*b[1]*v*n.ds(e)
        else: a += r*b[1]*u*v*n.ds(e); L += r*b[1]*b[2]*v*n.ds(e)
    a.Assemble(); L.Assemble(); T = n.GridFunction(V); T.vec.data = a.mat.Inverse(V.FreeDofs())*L.vec
    dz = '|'.join(e for e, c in fix.items() if 'z' in c); Ur = n.H1(m, order=order); Uz = n.H1(m, order=order, dirichlet=dz); pl = [e for e, c in fix.items() if c == 'plane']
    X = n.FESpace([Ur, Uz]+([n.NumberSpace(m)] if pl else [])); tr, te = X.TnT(); E, nu = mat['E'], mat['nu']; mu, la = E/2/(1+nu), E*nu/(1+nu)/(1-2*nu); al = mat['alpha']; th = al*(T-Tref)
    ep = lambda w: (n.grad(w[0])[0], n.grad(w[1])[1], w[0]/(r+1e-9), n.grad(w[0])[1]+n.grad(w[1])[0])
    e1, e2 = ep(tr), ep(te); A = n.BilinearForm(X); F = n.LinearForm(X); d1 = e1[0]+e1[1]+e1[2]
    A += r*(la*d1*(e2[0]+e2[1]+e2[2])+2*mu*(e1[0]*e2[0]+e1[1]*e2[1]+e1[2]*e2[2])+mu*e1[3]*e2[3])*n.dx; F += r*(3*la+2*mu)*th*(e2[0]+e2[1]+e2[2])*n.dx; nn = n.specialcf.normal(2)
    for e, p in press.items(): F += -r*p*(nn[0]*te[0]+nn[1]*te[1])*n.ds(e)
    if pl: A += 1e16*(tr[0]-tr[2])*(te[0]-te[2])*n.ds('|'.join(pl))
    if not dz: A += 1e3*tr[1]*te[1]*n.dx
    A.Assemble(); F.Assemble(); g = n.GridFunction(X); g.vec.data = A.mat.Inverse(X.FreeDofs())*F.vec; w = g.components; e = ep(w); dd = e[0]+e[1]+e[2]-3*th
    s = [la*dd+2*mu*(e[i]-th) for i in range(3)]+[mu*e[3]]; vm = n.sqrt(.5*((s[0]-s[1])**2+(s[1]-s[2])**2+(s[2]-s[0])**2)+3*s[3]**2)
    return lambda p: dict(T=T(m(*p)), vm=vm(m(*p))/1e6, sr=s[0](m(*p))/1e6, sz=s[1](m(*p))/1e6, st=s[2](m(*p))/1e6, ur=w[0](m(*p))*1e3)
def calculix(section, mat, heat, press, fix, h, Tref=20., name='axi'):
    import gmsh
    gmsh.initialize(); gmsh.option.setNumber('General.Terminal', 0); o = gmsh.model.geo; lab = {}; loops = []
    for loop in section:
        p = [o.addPoint(r, z, 0, h) for r, z, _ in loop]; l = [o.addLine(p[i], p[(i+1) % len(p)]) for i in range(len(p))]; loops.append(o.addCurveLoop(l))
        for t, (_, _, nm) in zip(l, loop): lab.setdefault(nm, []).append(t)
    o.addPlaneSurface(loops); o.synchronize(); gmsh.model.mesh.generate(2); gmsh.model.mesh.setOrder(2)
    t, c, _ = gmsh.model.mesh.getNodes(); X = dict(zip(map(int, t), c.reshape(-1, 3))); _, el, en = gmsh.model.mesh.getElements(2); E = [(int(i), list(map(int, m))) for i, m in zip(el[0], en[0].reshape(-1, 6))]
    ed = {nm: [tuple(map(int, m)) for q in ts for m in gmsh.model.mesh.getElements(1, q)[2][0].reshape(-1, 3)] for nm, ts in lab.items()}; gmsh.finalize()
    E = [(i, m if np.cross(X[m[1]]-X[m[0]], X[m[2]]-X[m[0]])[2] > 0 else [m[0], m[2], m[1], m[5], m[4], m[3]]) for i, m in E]
    side = {frozenset((m[a], m[b])): (i, k+1) for i, m in E for k, (a, b) in enumerate(((0, 1), (1, 2), (2, 0)))}
    base = '*NODE,NSET=NALL\n'+''.join('%d,%.9g,%.9g,0\n' % (i, x[0], x[1]) for i, x in X.items())
    el = lambda ty: f'*ELEMENT,TYPE={ty},ELSET=ALL\n'+''.join('%d,%s\n' % (i, ','.join(map(str, m))) for i, m in E)
    mt = f"*MATERIAL,NAME=M\n*ELASTIC\n{mat['E']},{mat['nu']}\n*EXPANSION,ZERO={Tref}\n{mat['alpha']}\n*CONDUCTIVITY\n{mat['k']}\n*SOLID SECTION,ELSET=ALL,MATERIAL=M\n"
    bc = ''
    for nm, b in heat.items():
        bc += '*DFLUX\n' if b[0] == 'flux' else '*FILM\n'
        for m in ed[nm]: i, k = side[frozenset(m[:2])]; bc += f'{i},S{k},{b[1]}\n' if b[0] == 'flux' else f'{i},F{k},{b[2]},{b[1]}\n'
    f = ccx(name+'_heat', base+el('CAX6')+mt+f'*INITIAL CONDITIONS,TYPE=TEMPERATURE\nNALL,{Tref}\n*STEP\n*HEAT TRANSFER,STEADY STATE\n'+bc+'*NODE FILE\nNT\n*END STEP\n')
    Tn = {i: v[0] for i, v in frd(f, 'NDTEMP').items()}
    m2 = '*BOUNDARY\n'; eq = ''
    for nm, c in fix.items():
        ns = sorted({i for m in ed[nm] for i in m})
        if 'z' in c: m2 += ''.join(f'{i},2,2\n' for i in ns)
        if c == 'plane': eq += ''.join(f'*EQUATION\n2\n{i},1,1.,{ns[0]},1,-1.\n' for i in ns[1:])
    pr = ''.join('*DLOAD\n'+''.join('%d,P%d,%g\n' % (*side[frozenset(m[:2])], p) for m in ed[nm]) for nm, p in press.items())
    f = ccx(name+'_stress', base+el('CAX6')+eq+mt+f'*INITIAL CONDITIONS,TYPE=TEMPERATURE\nNALL,{Tref}\n'+m2+'*STEP\n*STATIC\n*TEMPERATURE\n'+''.join(f'{i},{t}\n' for i, t in Tn.items() if i in X)+pr+'*NODE FILE\nU\n*EL FILE\nS\n*END STEP\n')
    S = frd(f, 'STRESS'); U = frd(f, 'DISP'); ids = [i for i in X if i in S and i in Tn]; Y = np.array([X[i][:2] for i in ids])
    def at(p): i = ids[int(np.argmin(((Y-np.array(p))**2).sum(1)))]; s = S[i]; return dict(T=Tn[i], vm=mises(s)/1e6, sr=s[0]/1e6, sz=s[1]/1e6, st=s[2]/1e6, ur=U[i][0]*1e3)
    return at
if __name__ == '__main__':       # check on a thick cylinder: pressure and a radial heat flow against Lame and the log formula
    a, b, q, p = .48, .72, 3e5, 14.5e6; sec = [[(a, 0, 'bot'), (b, 0, 'out'), (b, .2, 'top'), (a, .2, 'in')]]; M = dict(E=206e9, nu=.3, alpha=0, k=40.)
    ex = dict(T=80+q*a/(b*5000)+q*a/40*math.log(b/a), st=p*(b*b+a*a)/(b*b-a*a)/1e6)
    for nm, f in (('NGSolve', ngs), ('CalculiX', calculix)): g = f(sec, M, {'in': ('flux', q), 'out': ('film', 5000, 80)}, {'in': p}, {'bot': 'z'}, .03); v = g((a+1e-6, .1)); print(nm, {k: round(v[k], 2) for k in ('T', 'st')}, 'exact', {k: round(x, 2) for k, x in ex.items()})
