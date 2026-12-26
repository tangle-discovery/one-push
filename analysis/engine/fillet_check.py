"""Does the stress model of the crank throw (throw.py) find a stress somebody measured? Stepped shafts under torque, solved with the same elements, the same
three mesh sizes in the fillet (as parts of its radius) and the same way of reading the stress, against strain-gauge readings:
  A. Weigand, NACA Technical Memorandum 1179 (1947), table I: seventeen solid steel shafts;
  Torsional stress concentration factor for hollow stepped shafts, master's thesis, Virginia Polytechnic Institute, table on p. 38: one solid and eight hollow.
    python analysis/engine/fillet_check.py      -> fillet_check.json, validation/engine/fillet.md"""
import sys, os, json, math, time
import numpy as np
from netgen.occ import *
from ngsolve import *
H_ = os.path.dirname(os.path.abspath(__file__)); E, NU = 206e3, .3
MESH = [k/50*(50/24)**.5 for k in (14.5, 9.8, 6.4)]                                  # element size over fillet radius, as throw.py has them for a radius of 50 mm
W = [(.25, .5, 1.17), (.25, .667, 1.18), (.25, .824, 1.21), (.25, .9, 1.13), (.214, .5, 1.24), (.214, .7, 1.22), (.214, .824, 1.19), (.214, .9, 1.13), (.15, .5, 1.33), (.15, .7, 1.22), (.15, .8, 1.20), (.15, .9, 1.13),
     (.107, .5, 1.43), (.107, .6, 1.43), (.107, .7, 1.38), (.107, .8, 1.26), (.107, .9, 1.19)]
T = [(.5, 0, 1.160), (.5, .25, 1.151), (.5, .375, 1.148), (.5, .5, 1.123), (.5, .625, 1.113), (.375, .25, 1.162), (.375, .375, 1.160), (.375, .5, 1.132), (.375, .625, 1.114)]
CASES = [dict(source='NACA TM 1179', radius=r, step=s, bore=0, measured=k) for r, s, k in W]+[dict(source='thesis', radius=r, step=.5, bore=b, measured=k) for r, b, k in T]
def solve(c, level):
    for k in (1, .94, .88, .82, .75):                                                    # the mesh maker gives up on some shapes; a slightly smaller element helps
        try: return solve_(c, level, k)
        except Exception as e: last = e
    raise last
def solve_(c, level, finer):
    r, R, b = c['radius'], .5/c['step'], c['bore']/2; h = R-.5; e = math.acos(max(0, 1-h/r)); L = 1.6; P = lambda y, q: Pnt(0, y, q); arc = lambda a: P(r*math.sin(a), .5+r-r*math.cos(a)); y1 = r*math.sin(e)
    w = [Segment(P(-L, .5), P(0, .5)), ArcOfCircle(P(0, .5), arc(e/2), arc(e))]+([Segment(arc(e), P(y1, R))] if h > r+1e-9 else [])+[Segment(P(y1, R), P(y1+L, R)), Segment(P(y1+L, R), P(y1+L, b)), Segment(P(y1+L, b), P(-L, b)), Segment(P(-L, b), P(-L, .5))]
    s = Glue([Face(Wire(w)).Rotate(Axis(Pnt(0, 0, 0), gp_Dir(0, 1, 0)), t).Revolve(Axis(Pnt(0, 0, 0), gp_Dir(0, 1, 0)), 180) for t in (0, 180)])       # two halves: the mesh maker fails on some round faces that close on themselves
    for f in s.faces:
        k = [v.p.y for v in f.vertices]; q = max(math.hypot(v.p.x, v.p.z) for v in f.vertices); f.name = 'A' if max(k) < -L+1e-6 else 'B' if min(k) > y1+L-1e-6 else 'fillet' if min(k) > -1e-6 and max(k) < y1+1e-6 and q > .5+1e-6 and min(k) < y1-1e-6 else 'other'
        if f.name == 'fillet': f.maxh = MESH[level]*r*finer
    assert sum(f.name == 'fillet' for f in s.faces) == 2
    m = Mesh(OCCGeometry(s).GenerateMesh(maxh=.3*finer, grading=.35*finer**2, curvaturesafety=1.5, segmentsperedge=.5)); m.Curve(3); V = VectorH1(m, order=2); u, v = V.TnT(); mu, lam = E/2/(1+NU), E*NU/(1+NU)/(1-2*NU); eps = lambda w: .5*(Grad(w)+Grad(w).trans); sig = lambda w: 2*mu*eps(w)+lam*Trace(eps(w))*Id(3)
    a = BilinearForm(V, symmetric=True); a += InnerProduct(sig(u), eps(v))*dx; a += 1e-3*E*(u*v)*ds('A'); t = CF((z, 0, -x)); f = LinearForm(V)
    for n, g in (('A', -1), ('B', 1)): f += g/Integrate(x*x+z*z, m, BND, definedon=m.Boundaries(n), order=6)*(t*v)*ds(n, bonus_intorder=3)
    pre = Preconditioner(a, 'bddc'); a.Assemble(); f.Assemble(); g = GridFunction(V); g.vec.data = CGSolver(a.mat, pre.mat, printrates=False, precision=1e-9, maxiter=2000)*f.vec; sg = sig(g); o = 2e-3*r; top = 0          # as deep under the surface as throw.py reads (0.1 mm at 50)
    for p in np.radians(np.arange(0, 360, 6)):
        for q in np.radians(np.arange(1, math.degrees(e), 2)):
            rr = .5+r-(r+o)*math.cos(q); M = np.array(sg(m(rr*math.sin(p), (r+o)*math.sin(q), rr*math.cos(p)))).reshape(3, 3); l = np.linalg.eigvalsh(M); top = max(top, (l[2]-l[0])/2)
    return top*math.pi*(1-c['bore']**4)/16, m.ne
def exact(c):
    """the same shaft as a plane problem: the twist angle psi obeys div(r^3 grad psi) = 0, shear stress = G r grad psi; elements of order 6"""
    r, R, b = c['radius'], .5/c['step'], c['bore']/2; h = R-.5; e = math.acos(max(0, 1-h/r)); L = 1.6; y1 = r*math.sin(e); arc = lambda a: Pnt(r*math.sin(a), .5+r-r*math.cos(a), 0)
    p = [Pnt(-L, .5, 0), Pnt(0, .5, 0), arc(e), Pnt(y1, R, 0), Pnt(y1+L, R, 0), Pnt(y1+L, b, 0), Pnt(-L, b, 0)]; w = [Segment(p[0], p[1]), ArcOfCircle(p[1], arc(e/2), p[2])]+([Segment(p[2], p[3])] if h > r+1e-9 else [])+[Segment(p[k], p[k+1]) for k in (3, 4, 5)]+[Segment(p[6], p[0])]
    s = Face(Wire(w))
    for k, g in enumerate(s.edges):
        c0 = g.center
        if c0.x < -L+1e-6: g.name = 'A'
        elif c0.x > y1+L-1e-6: g.name = 'B'
        elif 0 < c0.x < y1 and c0.y > .5+1e-9: g.name = 'fillet'; g.maxh = r/12
    m = Mesh(OCCGeometry(s, dim=2).GenerateMesh(maxh=.12, grading=.3)); m.Curve(6); V = H1(m, order=6, dirichlet='A'); u, v = V.TnT(); a = BilinearForm(V, symmetric=True); a += y**3*grad(u)*grad(v)*dx; a.Assemble(); f = LinearForm(V); f += y**3*v*ds('B'); f.Assemble(); g = GridFunction(V); g.vec.data = a.mat.Inverse(V.FreeDofs())*f.vec
    M = 2*math.pi*(R**4-b**4)/4; t = y*Norm(grad(g)); top = max(t(m(r*math.sin(q), .5+r-r*math.cos(q)-1e-9)) for q in np.radians(np.linspace(.05, math.degrees(e)-.05, 400))); return top*math.pi*(1-c['bore']**4)/16/M
def case(c):
    SetNumThreads(1); c['exact'] = exact(c)
    try: c['found'], c['solids'] = map(list, zip(*[solve(c, k) for k in range(3)]))
    except Exception as e: c['failed'] = f'{type(e).__name__}: {str(e)[:80]}'; print('NOT SOLVED', c, flush=True); return c
    c['miss'] = c['found'][-1]/c['measured']-1; print(f"{c['source']:14s} radius {c['radius']:.3f} step {c['step']:.3f} bore {c['bore']:.3f} measured {c['measured']:.3f} found", *['%.3f' % q for q in c['found']], f"plane {c['exact']:.3f} {100*c['miss']:+.1f} %", flush=True); return c
if __name__ == '__main__':
    import multiprocessing as mp; t0 = time.time(); J = CASES if 'one' not in sys.argv else CASES[12:13]
    with mp.get_context('spawn').Pool(min(len(J), int(os.environ.get('FARM_CPUS', 2))), maxtasksperchild=1) as P: CASES[:] = list(P.imap(case, J))
    if 'one' in sys.argv: sys.exit()
    json.dump(CASES, open(f'{H_}/fillet_check.json', 'w'), indent=1); LOST = [c for c in CASES if 'failed' in c]; CASES[:] = [c for c in CASES if 'failed' not in c]; C = sorted(CASES, key=lambda c: -abs(c['miss'])); ms = np.array([c['miss'] for c in CASES]); ge = [max(abs(c['found'][k]/c['exact']-1) for c in CASES) for k in range(3)]
    open(f'{H_}/../../validation/engine/fillet.md', 'w').write(f"""# Stress in a fillet: the model against measured shafts

The stress in the crankpin's fillet comes from `analysis/engine/throw.py`. Here the same elements, the same mesh sizes (as parts of the fillet's radius) and the same way of reading the stress are used on stepped shafts under torque, where strain gauges have measured it. Nothing is fitted.

Largest miss {100*abs(ms).max():.1f} %, mean {100*ms.mean():+.1f} %, over {len(C)} shafts. {'Every shaft in the two sources was solved.' if not LOST else 'NOT solved, because no mesh could be made: '+'; '.join(str(c) for c in LOST)+'.'} Against the nearly exact answer of the same shaft as a plane problem (elements of order 6) the three meshes are off by up to {100*ge[0]:.1f}, {100*ge[1]:.1f} and {100*ge[2]:.1f} %; that answer itself misses the measurements by up to {100*max(abs(c['exact']/c['measured']-1) for c in C):.1f} %.

Worst miss first. Factor = largest shear stress over that of the plain thin shaft; radius and bore as parts of the thin diameter, step = thin over thick diameter.

| source | fillet radius | step | bore | measured | coarse | middle | fine | plane | miss of fine |
|---|---|---|---|---|---|---|---|---|---|
"""+'\n'.join(f"| {c['source']} | {c['radius']:.3f} | {c['step']:.3f} | {c['bore']:.3f} | {c['measured']:.3f} | "+' | '.join('%.3f' % q for q in c['found'])+f" | {c['exact']:.3f} | {100*c['miss']:+.1f} % |" for c in C)+"""

**What this does not show.** The crankpin's fillet is sharper (0.05 of the diameter against 0.107 here), is turned into the web and is loaded mostly in bending. No measured factor for such a recessed fillet could be opened: the rule that gives them, IACS UR M53, is on sites this machine cannot reach.

Sources: NACA Technical Memorandum 1179, table I, column "measured" (its author gives his smoothed values an accuracy of about 5 %). Thesis: Torsional stress concentration factor for hollow stepped shafts, Virginia Polytechnic Institute, table on page 38, column "measured".
""")
    print(open(f'{H_}/../../validation/engine/fillet.md').read()[:900])
