"""One crank throw, NGSolve (first code). Mass, inertia, torsional stiffness, fillet stress from pin load and from torque; two meshes.
Web outline is a simplification: hull of a hub circle and a pin-end circle, radii chosen so that the throw weighs the published 26.4 t."""
import sys; from fe import *
from netgen.occ import *; from ngsolve import *
SetNumThreads(2)
r, pit, dj, dp, bore = P['stroke']/2, P['cyl_pitch'], P['main_journal_d'], P['crankpin_d'], P['crankpin_bore']
Lj, Lp = .435, .390; tw = (pit-Lj-Lp)/2; rf = .062; E, nu, rho = 206e9, .3, 7850
Rh, Rp = .83, .585                                   # web hub and pin-end radii (assumed, tuned to the published throw mass)
def shape(rf=rf):
    """axis along y, pin at +z; half throw 0<=y<=pitch/2 from pin mid-plane to journal mid-plane"""
    Y = gp_Dir(0, 1, 0)
    def cyl(z, R, y0, L): return Cylinder(Pnt(0, y0, z), Y, r=R, h=L)
    y1 = Lp/2; y2 = y1+tw
    a = math.asin((Rh-Rp)/r); c, s = math.cos(a), math.sin(a)
    pts = [(Rh*c, Rh*s), (Rp*c, r+Rp*s), (-Rp*c, r+Rp*s), (-Rh*c, Rh*s)]
    e = [Segment(Pnt(pts[i][0], y1, pts[i][1]), Pnt(pts[(i+1) % 4][0], y1, pts[(i+1) % 4][1])) for i in range(4)]
    block = Face(Wire(e)).Extrude(Vec(0, tw, 0))
    web = cyl(0, Rh, y1, tw)+cyl(r, Rp, y1, tw)+block
    pin = cyl(r, dp/2, 0, y1+.01); jr = cyl(0, dj/2, y2-.01, pit/2-y2+.01)
    def ring(z, R, yw, sg):                            # quarter-round fillet as a solid of revolution
        pr = [Pnt(0, yw, z+R-.005), Pnt(0, yw, z+R+rf), Pnt(0, yw+sg*rf, z+R), Pnt(0, yw+sg*rf, z+R-.005)]
        m = Pnt(0, yw+sg*rf*(1-math.sqrt(.5)), z+R+rf*(1-math.sqrt(.5)))
        fw = Face(Wire([Segment(pr[0], pr[1]), ArcOfCircle(pr[1], m, pr[2]), Segment(pr[2], pr[3]), Segment(pr[3], pr[0])]))
        return fw.Revolve(Axis(Pnt(0, 0, z), Y), 360)
    s = web+pin+jr+ring(r, dp/2, y1, -1)+ring(0, dj/2, y2, 1)-cyl(r, bore/2, -.1, y1+tw+.2)
    for fc in s.faces:
        c0 = fc.center
        if abs(c0.y) < 1e-6: fc.name = 'pinmid'
        elif abs(c0.y-pit/2) < 1e-6: fc.name = 'jmid'
    return s
def solve(h, order=2):
    s = shape(); g = OCCGeometry(s); m = g.GenerateMesh(maxh=h, curvaturesafety=3.2 if h < .13 else 1.7, grading=.3); mesh = Mesh(m); mesh.Curve(order)
    mass = 2*Integrate(CF(rho), mesh); J = 2*Integrate(rho*(x*x+z*z), mesh); mu = 2*Integrate(rho*z, mesh)
    V = VectorH1(mesh, order=order); mu_, lam = E/2/(1+nu), E*nu/(1+nu)/(1-2*nu)
    eps = lambda u: .5*(Grad(u)+Grad(u).trans); sig = lambda u: 2*mu_*eps(u)+lam*Trace(eps(u))*Id(3)
    u, v = V.TnT(); yc = pit/2; pen = 1e15
    out = dict(h=h, ndof=V.ndof, mass=mass, J=J, unbalance_kg=mu/r)
    vm = lambda u: sqrt(1.5*InnerProduct(sig(u)-Trace(sig(u))/3*Id(3), sig(u)-Trace(sig(u))/3*Id(3)))
    pinsurf = IfPos(dp/2+.004-sqrt(x*x+(z-r)**2), 1, 0)*IfPos(Lp/2-rf-.002-y, 1, 0)
    for case in ('bend', 'twist', 'twist_held'):
        a = BilinearForm(V, symmetric=True); a += InnerProduct(sig(u), eps(v))*dx; f = LinearForm(V)
        if case == 'bend':          # symmetric about pin mid-plane: half of the 1 MN radial pin load on this half, journal mid-plane simply held in z, free to tilt
            a += pen*u[1]*v[1]*ds('pinmid'); 
            a += 1e14*u[0]*v[0]*ds('pinmid')
            a += 1e6*InnerProduct(u, v)*ds('jmid')
            NH = IfPos(z-r, 1, 0)*(z-r)/(dp/2); w = Integrate(pinsurf*NH*NH*ds, mesh)
            f += -.5e6/w*pinsurf*NH*v[2]*(z-r)/(dp/2)*ds   # cosine pressure on the outer half of the pin, toward the journal
            a += 5e13*u[2]*v[2]*IfPos(4e-4-z*z, 1, 0)*ds('jmid')
        else:                       # antisymmetric twist: pin mid-plane keeps x=z=0 displacement about the pin (antisymmetry), journal turns
            a += pen*(u[0]*v[0]+u[2]*v[2])*ds('pinmid'); a += 1e4*u[1]*v[1]*ds('pinmid')
            if case == 'twist_held': a += 5e13*(u[0]*v[0]+u[2]*v[2])*IfPos(.05-sqrt(x*x+z*z), 1, 0)*ds('jmid')   # bearings hold the journal centre
            Ip = Integrate((x*x+z*z)*ds('jmid'), mesh); f += 1e6/Ip*(z*v[0]-x*v[2])*ds('jmid')
        with TaskManager():
            a.Assemble(); f.Assemble(); gf = GridFunction(V); gf.vec.data = a.mat.Inverse(V.FreeDofs(), inverse='sparsecholesky')*f.vec
        S = vm(gf); pts = []
        best = {'pin': 0, 'journal': 0}                # stress sampled along the two fillet arcs, every 5 degrees round and 7.5 across
        for nm, zc, R, yw, sg in (('pin', r, dp/2, Lp/2, -1), ('journal', 0, dj/2, Lp/2+tw, 1)):
            for ph in range(0, 360, 5):
                for q in [i*7.5 for i in range(1, 12)]:
                    rr = R+rf-(rf+2e-4)*math.cos(math.radians(q)); yy = yw+sg*(rf-(rf+2e-4)*math.sin(math.radians(q)))
                    try: best[nm] = max(best[nm], S(mesh(rr*math.sin(math.radians(ph)), yy, zc+rr*math.cos(math.radians(ph)))))
                    except Exception: pass
        out[case] = {k: v/1e6 for k, v in best.items()}
        if case != 'bend':
            th = Integrate((z*gf.components[0]-x*gf.components[2])*ds('jmid'), mesh)/Ip; out['k_'+case] = 1e6/(2*th)
    return out
if __name__ == '__main__':
    hs = [float(a) for a in sys.argv[1:]] or [.2, .12]; res = []
    for h in hs: q = solve(h); res.append(q); print(json.dumps(q, default=lambda v: round(float(v), 4)), flush=True)
    save('crank_ngsolve', res)
