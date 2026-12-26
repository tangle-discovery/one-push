"""The journal shrunk into the crank web: contact pressure by finite elements on the outline of the web in the dense solids (plane stress, NGSolve, two meshes),
Lame ring by hand beside it, and the slip torque against the largest torque any journal carries. Inputs: params/structure.json (shrink_*), dense/out/shaft.npz.
The web stays elastic everywhere, so no plastic run is needed. Slip torque needs only the mean pressure: usage: python analysis/structure/shrink.py"""
import sys; from fe import *
sys.path[:0] = [ROOT+'/analysis/engine', ROOT+'/dense']; from stiffness import solids, L as LAY
from manifold3d import Manifold, Mesh as Tri
from netgen.occ import *; from ngsolve import *
SetNumThreads(2); E, nu = 206e9, .3; pi = math.pi
def cut(name, at=None):
    """box of a piece of throw 4, which has no counterweight, and the outlines of its cut at half its length (or `at`), in metres: along the crank, across it"""
    v = solids((name,), LAY.PLANES[3]-50, LAY.PLANES[4]+50, LAY.DEG[3], LAY.PLANES[3])[0].reshape(-1, 3)[:, [2, 0, 1]]; k, i = np.unique(np.round(v, 6), axis=0, return_inverse=True); lo, hi = v.min(0), v.max(0)
    return lo, hi, [np.array(p) for p in Manifold(Tri(k.astype(np.float32), i.reshape(-1, 3).astype(np.uint32))).slice(float((lo[2]+hi[2])/2 if at is None else at)).to_polygons()]
lo, hi, W_ = cut('crank_web'); jl, jh, J_ = cut('main_journal'); out_ = max(W_, key=lambda p: np.ptp(p[:, 0])); bore = [p for p in W_ if p is not out_]; r = LAY.R/1e3
d, dl, sy = LAY.D_JOURNAL/1e3, P['shrink_interference'], P['crank_yield']; R = d/2; bj = min(np.ptp(p[:, 0]) for p in J_)/2 if len(J_) > 1 else 0.; L = (jh[2]-jl[2]-LAY.L_JOURNAL/1e3)/2; hr = float(out_[:, 1].max()); pb = min(np.ptp(p[:, 0]) for p in bore if p[:, 0].min() > R)/2; tip = float(hi[0])
q_ = [out_[0]]
for p in out_[1:]:                                                                # the outline without its shortest facets
    if np.hypot(*(p-q_[-1])) > .06: q_.append(p)
pts = [(float(y), float(x)) for x, y in q_]; pts = pts[::-1] if sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(pts, pts[1:]+pts[:1])) < 0 else pts       # across, along; anticlockwise, or the face is inside out
def fem(h):
    w = WorkPlane().MoveTo(*pts[0])
    for q in pts[1:]: w = w.LineTo(*q)
    web = w.Close().Face()-WorkPlane().Circle(0, r, pb).Face()-WorkPlane().Circle(0, 0, R).Face(); jr = WorkPlane().Circle(0, 0, R).Face()-WorkPlane().Circle(0, 0, bj).Face()
    web.faces.name = 'web'; jr.faces.name = 'journal'; m = Mesh(OCCGeometry(Glue([web, jr]), dim=2).GenerateMesh(maxh=h, grading=.3)); m.Curve(3)
    V = VectorH1(m, order=3); u, v = V.TnT(); eps = lambda u: .5*(Grad(u)+Grad(u).trans); e0 = m.MaterialCF({'journal': dl/d}, default=0)*Id(2)   # the journal is dl too big: free expansion strain
    sg = lambda e: E/(1-nu*nu)*((1-nu)*e+nu*Trace(e)*Id(2)); vm = lambda s: sqrt(s[0, 0]**2+s[1, 1]**2-s[0, 0]*s[1, 1]+3*s[0, 1]**2)
    a = BilinearForm(V, symmetric=True); a += InnerProduct(sg(eps(u)), eps(v))*dx; a += 1.*u*v*dx; a.Assemble(); inv = a.mat.Inverse(inverse='sparsecholesky'); g = GridFunction(V)
    f = LinearForm(V); f += InnerProduct(sg(e0), eps(v))*dx; f.Assemble(); g.vec.data = inv*f.vec; s = sg(eps(g)-e0)
    p = -Integrate(Trace(s)*m.MaterialCF({'journal': 1}, default=0), m)/(2*pi*R*R)                                                          # equilibrium of the journal: integral of x.traction
    ring = [vm(s)(m(1.004*R*math.cos(t), 1.004*R*math.sin(t))) for t in np.radians(np.arange(0, 360, 3))]
    n = [-(s[0, 0]*math.cos(t)**2+s[1, 1]*math.sin(t)**2+2*s[0, 1]*math.sin(t)*math.cos(t))(m(1.001*R*math.cos(t), 1.001*R*math.sin(t))) for t in np.radians(np.arange(0, 360, 3))]
    return dict(h=h, ndof=V.ndof, pressure_MPa=p/1e6, pressure_least_MPa=min(n)/1e6, pressure_most_MPa=max(n)/1e6, web_von_mises_most_MPa=max(ring)/1e6, yielded_share_of_web=Integrate(IfPos(vm(s)-.999*sy, 1, 0)*m.MaterialCF({'web': 1}, default=0), m)/Integrate(m.MaterialCF({'web': 1}, default=0), m))
def lame(D): return dl/d*E/((D*D+d*d)/(D*D-d*d)+nu+(d*d+4*bj*bj)/(d*d-4*bj*bj)-nu)
def hub(p):   # the plain ring that would press as hard
    a, b = d*1.01, d*6
    for _ in range(60): m = (a+b)/2; a, b = (m, b) if lame(m) < p else (a, m)
    return a
def torques():
    """Largest torque in any crank journal over a turn, mean plus vibration at the same journal, at every speed up to the rated one on the propeller curve; the
    governor holds power where a cylinder is out. All fourteen firing is searched every 0.5 rpm; the 28 one-cylinder cases at rated speed, then the picked ones every 1 rpm."""
    s = """import {P,cycle} from './analysis/torsion/load.mjs';import {torsion} from './model/dynamics.js';const M={},cy=(n,f)=>M[n+'_'+f]??=cycle({load:Math.max(.05,(n/P.rpm)**3),rpm:n,...(f?{faults:{nCut:1}}:{})});
    const go=(n,f,a)=>{const m=torsion(P,{cycleAt:()=>cy(n,f),rpmMin:n,rpmMax:n,...a}).crankTorque[0],t=Math.max(...m);return [t,m.indexOf(t),n]},big=q=>q.reduce((a,b)=>b[0]>a[0]?b:a),span=(d,f,a)=>{const o=[];for(let n=20;n<=P.rpm+1e-6;n+=d)o.push(go(n,f,a));return big(o)};
    const out=[['all fourteen firing',...span(.5,0,{})]];for(const [w,k] of [['no fuel in ','cutCylinders'],['running gear out of ','runningGearRemoved']]){const c=[];for(let i=1;i<=14;i++)c.push([...go(P.rpm,1,{[k]:[i]}),i]);const i=big(c)[3];out.push([w+i,...span(1,1,{[k]:[i]})])}
    out.push(['running gear out of 1',...span(1,1,{runningGearRemoved:[1]})]);console.log(JSON.stringify(out))"""
    return json.loads(subprocess.run(['node', '--input-type=module', '-e', s], cwd=ROOT, capture_output=True, text=True, check=True).stdout)
if __name__ == '__main__':
    F = [fem(.06), fem(.03)]; p = F[1]['pressure_MPa']*1e6; mean = P['power_cyl']*P['n_cyl']/(P['rpm']*2*pi/60); T = torques(); mu0, lo, hi = P['shrink_friction'], *P['shrink_friction_range']
    cap = lambda mu, q=p: mu*q*pi*d*d*L/2; name = lambda j: 'free end' if j == 0 else 'after cylinder %d' % j
    need = lambda S, mu: S*T[0][1]/(mu*pi*d*d*L/2)/p*dl*1e3                          # interference is proportional to pressure while elastic
    out = dict(interference_mm=dl*1e3, interference_per_diameter='1/%.0f' % (d/dl), engaged_length_mm=L*1e3, length_over_diameter=L/d, fem=F, lame_full_hub_MPa=lame(2*hr)/1e6, equivalent_hub_mm=hub(p)*1e3, web_yield_MPa=sy/1e6,
      friction=mu0, friction_range=[lo, hi], slip_torque_MNm={str(m): cap(m)/1e6 for m in (lo, mu0, hi)}, mean_torque_MNm=mean/1e6,
      largest_torque=[dict(case=n, MNm=t/1e6, journal=name(j), rpm=n_, margin=cap(mu0)/t, margin_range=[cap(lo)/t, cap(hi)/t]) for n, t, j, n_ in T], margin=cap(mu0)/T[0][1], margin_range=[cap(lo)/T[0][1], cap(hi)/T[0][1]],
      class_factor=2.0, meets_class_factor=cap(mu0)/T[0][1] >= 2, interference_for_factor_2_mm=need(2, mu0), web_von_mises_at_that_MPa=F[1]['web_von_mises_most_MPa']*need(2, mu0)/dl/1e3, interference_at_first_yield_mm=dl*1e3*sy/1e6/F[1]['web_von_mises_most_MPa'], friction_needed_for_factor_2=2*T[0][1]/cap(1))
    print(json.dumps(out, indent=1, default=lambda v: round(float(v), 3))); save('shrink', out)
