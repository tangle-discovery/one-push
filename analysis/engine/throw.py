"""One real throw of the dense crankshaft in three dimensions (NGSolve, curved second-order solids), as a block with twelve loads:
six on the middle of the far journal (the near one held), a push on the crankpin along and across the crank, its own weight in three directions and its own spin.   Farm:
   python analysis/engine/throw.py shape      (after every change of the shaft's solids)
   farm run machine-throw --cpus 24 --hours 3 --send analysis/engine/throw.py analysis/engine/throw_shape.json --get 'analysis/engine/throw_[123].*' -- python analysis/engine/throw.py 3
Writes throw_1.json, throw_2.json ... (one for each mesh) and throw_1.npz ...: the 8 x 12 compliance (what the first eight places do under each of the twelve loads) and, for each load, the stress in the crankpin fillets.
Shape: outline of the web and profiles of pin and journal are read from the solids; fillets are true arcs of the radius the solid has. Left out: the 14 mm rounding of the web's edges, tapped holes, counterweights. The journals are one with the web (shrink fit that does not slip); the press fit's own stress is not in here."""
import sys, os, re, json, math, time
import numpy as np
from netgen.occ import *
from ngsolve import *
H_ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H_)
SH = H_+'/throw_shape.json'                                                    # outline, profiles and cuts read from the solids by `throw.py shape`; the solves need only this file
E, NU, RHO = 206e9, .3, 7850; PI2 = 2*math.pi; Y_ = gp_Dir(0, 1, 0); Rk = 1.25; YJ = .84
def read_shape():
    from stiffness import solids, L; from manifold3d import Manifold, Mesh as Tri
    _cut = re.search(r'^B0, BT, CR, CO, CI = ([\d., ]+)', open(H_+'/../../dense/subs/shaft.py').read(), re.M); B0, BT, CR, CO, CI = [float(x)/1e3 for x in _cut[1].split(',')]      # slope of the web's tip and cones behind the journal, as the solid is built
    def tris(n):                                                                        # from the first throw that carries no counterweight
        for i in (4, 5, 3, 2, 9, 10):
            t = [solids((k,), L.PLANES[i]-50, L.PLANES[i+1]+50, L.DEG[i], L.PLANES[i]) for k in ('crank_web', n)]
            if len(t[0]) == 2 and t[1]: return t[1][0]*1.-np.array((0, YJ, 0))
        raise SystemExit('no plain throw found in dense/out/shaft.npz')
    def profile(n, z):
        v = np.unique(np.round(tris(n).reshape(-1, 3), 5), axis=0); p = np.unique(np.round(np.c_[v[:, 1], np.hypot(v[:, 0], v[:, 2]-z)], 4), axis=0); return p
    def outline():
        t = tris('crank_web'); v = t.reshape(-1, 3)[:, [2, 0, 1]]; k, i = np.unique(np.round(v, 6), axis=0, return_inverse=True); m = Manifold(Tri(k.astype(np.float32), i.reshape(-1, 3).astype(np.uint32))); y = float(v[:, 2].min())+.145                                    # between the cones of the inner face and the slope of the tip: here the outline is whole
        p = max(m.slice(y).simplify(.0012).to_polygons(), key=lambda q: np.ptp(q[:, 0])); q = np.array([(a[1], a[0]) for a in p]); q = q if .5*np.sum(q[:, 0]*np.roll(q[:, 1], -1)-np.roll(q[:, 0], -1)*q[:, 1]) > 0 else q[::-1]; return q, float(v[:, 2].min()), float(v[:, 2].max()), m.volume()
    q, y0, y1, vol = outline(); wv = tris('crank_web').reshape(-1, 3); rr = np.hypot(wv[:, 0], wv[:, 2]-Rk); hw = wv[:, 1].min(); wv, k_ = np.unique(np.round(wv, 6), axis=0, return_index=True); rr = rr[k_]; g, k_ = np.unique(np.round(np.c_[wv[:, 1], rr][(rr > L.D_PIN/2e3+1e-4) & (rr < L.D_PIN/2e3+.09) & (wv[:, 1] > hw+1e-5) & (wv[:, 1] < hw+.045)], 4), axis=0, return_counts=True); g = g[k_ > 30]      # a point of a turned profile stands there all the way round, a cut edge only here and there
    jp = profile('main_journal', 0); a = np.abs(jp[:, 0]); jg = jp[(jp[:, 1] > .45) & (jp[:, 1] < L.D_JOURNAL/2e3+1e-4) & (a > .5) & (a < .7)]
    json.dump(dict(pin=profile('crankpin', Rk).tolist(), web_groove=g.tolist(), journal_groove=np.unique(np.round(np.c_[np.abs(jg[:, 0]), jg[:, 1]], 4), axis=0).tolist(), journal=profile('main_journal', 0).tolist(), outline=q.tolist(), web=[y0, y1], web_volume=vol, cuts=[B0, BT, CR, CO, CI], journal_radius=L.D_JOURNAL/2e3, tip=L.R_WEB_TIP/1e3), open(SH, 'w')); print(SH, os.path.getsize(SH), 'bytes')
def groove(F_, R0):
    """the fillet turned into the web, read from the corners of the web's solid: an arc from the pin's surface to the bottom, a smaller corner, a wall"""
    g = np.array(F_['web_groove']); yb = float(g[:, 0].max()); at = g[g[:, 0] > yb-1e-4]; rf = float(at[:, 1].min())-R0; rw = float(g[:, 1].max()); rc = rw-R0-rf; y1 = yb-rf
    on = g[(g[:, 1] < R0+rf+1e-5)]; off = np.abs(np.hypot(on[:, 0]-y1, on[:, 1]-R0-rf)-rf); low = g[g[:, 1] > rw-1e-4][:, 0].max()
    if len(on) < 6 or off.max() > 2.5e-4 or abs(low-(yb-rc)) > 5e-4: raise SystemExit(f'the groove in the web is not an arc, a corner and a wall: {off.max()*1e3:.2f} mm off')
    return rf, y1, yb, rc, rw
def shape():
    F_ = json.load(open(SH)); B0, BT, CR, CO, CI = F_['cuts']; pin = np.array(F_['pin']); r = pin[:, 1]; hw = float(pin[:, 0].max())+2e-4; bore = float(r[r < .4].max()); R0 = float(r[(r > .4)].min()); rf, y1, yb, rc, rw = groove(F_, R0); rl = R0; wy0 = F_['web'][0]          # running radius; fillet: arc about (y1, R0+rf)
    P = lambda y, q: Pnt(0, y, Rk+q); arc = lambda b: (y1+rf*math.sin(b), R0+rf-rf*math.cos(b)); b0 = math.asin((wy0-y1)/rf); e = yb+.012; M = arc(b0/2); N_ = arc(b0); V_ = lambda s, q: P(s*q[0], q[1])
    w = [Segment(P(-e, bore), P(-e, N_[1])), Segment(P(-e, N_[1]), V_(-1, N_)), ArcOfCircle(V_(-1, N_), V_(-1, M), P(-y1, R0)), Segment(P(-y1, R0), P(y1, R0)), ArcOfCircle(P(y1, R0), V_(1, M), V_(1, N_)), Segment(V_(1, N_), P(e, N_[1])), Segment(P(e, N_[1]), P(e, bore)), Segment(P(e, bore), P(-e, bore))]
    ps = Face(Wire(w)).Revolve(Axis(Pnt(0, 0, Rk), Y_), 360)
    for f in ps.faces:
        lo, hi = f.bounding_box; k = max(abs(lo.y), abs(hi.y)); f.name = 'run' if lo.y < -.8*y1 and hi.y > .8*y1 and hi.x > .4 else 'fillet' if abs(k-wy0) < 1e-3 and hi.x > R0 else 'other'
    c = math.sqrt(.5); o = wy0-.009; G_ = [Segment(P(o, N_[1]), V_(1, N_)), ArcOfCircle(V_(1, N_), V_(1, arc((b0+math.pi/2)/2)), P(yb, R0+rf)), ArcOfCircle(P(yb, R0+rf), P(yb-rc+rc*c, R0+rf+rc*c), P(yb-rc, rw)), Segment(P(yb-rc, rw), P(o, rw)), Segment(P(o, rw), P(o, N_[1]))]
    ring_ = Face(Wire(G_)).Revolve(Axis(Pnt(0, 0, Rk), Y_), 360)
    for f in ring_.faces: k = [v.p.y for v in f.vertices]; f.name = 'other' if max(k) < yb-1e-4 else 'fillet' if min(k) < yb-rc-1e-4 else 'corner'       # by its corners: the box of a turned face is too large
    q = np.array(F_['outline']); wy0, wy1 = F_['web']; vol = F_['web_volume']; wire = lambda s: Wire([Segment(Pnt(s*a[0], 0, a[1]), Pnt(s*b[0], 0, b[1])) for a, b in zip(q, np.roll(q, -1, 0))])
    J = F_['journal_radius']; jp = np.array(F_['journal']); jb = float(jp[jp[:, 1] < .1][:, 1].min()); parts = []
    WEB_KG = []
    for s in (1, -1):
        slab = Face(wire(1)).Extrude(Vec(0, wy1-wy0-.012, 0)).Move(Vec(0, wy0+.006, 0)); tip = F_['tip']; t2 = [(0, wy0), (tip-.028, wy0), (tip, wy0+.028), (tip, wy1-.075), (tip-.062, wy1), (0, wy1)]
        turn = Face(Wire([Segment(Pnt(0, a[1], a[0]), Pnt(0, b[1], b[0])) for a, b in zip(t2, t2[1:]+t2[:1])])).Revolve(Axis(Pnt(0, 0, 0), Y_), 360); big = Face(wire(1)).Extrude(Vec(0, wy1-wy0, 0)).Move(Vec(0, wy0, 0))      # the pads are not cut by slope or cones
        pads = Cylinder(Pnt(0, wy0, 0), Y_, r=.61, h=.02)+Cylinder(Pnt(0, wy0, Rk), Y_, r=rw+.027, h=.02)+Cylinder(Pnt(0, wy1-.02, 0), Y_, r=.64, h=.02)
        yo = lambda q: wy1-.006-max(0, (q-B0)*BT/(tip-B0)); outside = Face(Wire([Segment(Pnt(0, a[0], a[1]), Pnt(0, b[0], b[1])) for a, b in zip(sl, sl[1:]+sl[:1])])).Extrude(Vec(2.4, 0, 0)).Move(Vec(-1.2, 0, 0)) if (sl := [(wy1+.01, B0), (wy1, B0), (yo(B0+.024), B0+.024), (yo(1.9), 1.9), (wy1+.01, 1.9)]) else None
        ring = lambda q: Face(Wire([Segment(Pnt(0, a[1], a[0]), Pnt(0, b[1], b[0])) for a, b in zip(q, q[1:]+q[:1])])).Revolve(Axis(Pnt(0, 0, 0), Y_), 360)*Box(Pnt(-1.2, 0, -1.1), Pnt(1.2, .9, .33)); cone = lambda d: .5*d/(.967-CR); e_ = .5
        slab = slab-outside-ring([(CR, wy1-.006), (CR+e_, wy1-.006-cone(CO)), (CR+e_, wy1+.009), (CR, wy1+.009)])-ring([(CR, wy0+.006), (CR, wy0-.009), (CR+e_, wy0-.009), (CR+e_, wy0+.006+cone(CI))])
        web = (slab*turn)+(pads*big); web = web-ring_-Cylinder(Pnt(0, 0, Rk), Y_, r=bore, h=2)-Cylinder(Pnt(0, 0, 0), Y_, r=J, h=2)
        y_in = wy0+.004
        rec = sorted((abs(a), b) for a, b in F_['journal_groove']); js = [(y_in, J)]+rec+[(YJ, J), (YJ, jb), (y_in, jb)]
        jr = Face(Wire([Segment(Pnt(0, a[0], a[1]), Pnt(0, b[0], b[1])) for a, b in zip(js, js[1:]+js[:1])])).Revolve(Axis(Pnt(0, 0, 0), Y_), 360)
        for f in jr.faces: f.name = 'other'
        for f in jr.faces:
            lo, hi = f.bounding_box
            if lo.y > YJ-1e-6: f.name = 'B'
        half = web+jr; WEB_KG.append(web.mass*RHO)
        parts.append(half if s == 1 else half.Rotate(Axis(Pnt(0, 0, 0), gp_Dir(0, 0, 1)), 180))
    whole = parts[0]+parts[1]+ps
    n = 0
    for f in whole.faces:
        lo, hi = f.bounding_box
        if lo.y > YJ-1e-6: f.name = 'B'
        elif hi.y < -YJ+1e-6: f.name = 'A'
    if abs(WEB_KG[0]/(vol*RHO)-1) > .006: raise SystemExit(f'web of the model {WEB_KG[0]:.0f} kg, of the solid {vol*RHO:.0f}: the shape is no longer the same')
    return whole, dict(corner_radius=rc, corner_at=[yb-rc, rw-rc], fillet_radius=rf, groove_radius=rl, arc_from=y1, web_face=hw, web_steel_kg=vol*RHO, web_kg_here=WEB_KG[0], cone=[CR, CI], bore=bore, running_radius=R0)
def run(level, order=2):
    t0 = time.time(); s, info = shape(); J_R = json.load(open(SH))['journal_radius']; hf = (.0145, .0098, .0064)[level-1]*(info['fillet_radius']/.024)**.5; hb = (.16, .115, .08)[level-1]
    for f in s.faces:
        if f.name in ('fillet', 'corner'): f.maxh = hf
        elif f.name == 'other' or f.name is None:
            lo, hi = f.bounding_box; k = [math.hypot(v.p.x, v.p.z) for v in f.vertices]; c = [abs(v.p.y) for v in f.vertices]      # the relief of the journal under the edge of the shrink fit: a gap of 8 mm between round faces, which large flat elements would cut through
            if k and min(k) > J_R-.02 and max(k) < J_R+.02 and min(c) > .5 and max(c) < .66: f.maxh = .045
        elif f.name == 'run': f.maxh = .1 if level == 1 else .07 if level == 2 else .05
    print('faces', {n: sum(f.name == n for f in s.faces) for n in ('A', 'B', 'fillet', 'run')}, info, flush=True)
    m = Mesh(OCCGeometry(s).GenerateMesh(maxh=hb, grading=.35, curvaturesafety=1.5, segmentsperedge=.5)); m.Curve(order+1); print(f'mesh {level}: {m.ne} solids, {time.time()-t0:.0f} s', flush=True)
    V = VectorH1(m, order=order); u, v = V.TnT(); mu, lam = E/2/(1+NU), E*NU/(1+NU)/(1-2*NU); eps = lambda w: .5*(Grad(w)+Grad(w).trans); sig = lambda w: 2*mu*eps(w)+lam*Trace(eps(w))*Id(3)
    A, B = m.Boundaries('A'), m.Boundaries('B'); a = BilinearForm(V, symmetric=True); a += InnerProduct(sig(u), eps(v))*dx; a += 1e5*(u*v)*ds('A')
    ar = Integrate(CF(1), m, BND, definedon=A); I = Integrate(x*x, m, BND, definedon=A, order=6); X = CF((x, 0, z))
    # shapes of traction for a force (3) and a moment (3) on an end face; the same shapes weigh the displacement, so work is exact
    ex, ey, ez = CF((1, 0, 0)), CF((0, 1, 0)), CF((0, 0, 1)); T = [ex/ar, ey/ar, ez/ar, -z/I*ey, (z*ex-x*ez)/(2*I), x/I*ey]             # moments about x, y, z: r x t with r = (x, 0, z)
    nr = CF((x, 0, z-Rk))/info['running_radius']; run_ = m.Boundaries('run'); cz = nr[2]; cx = nr[0]; w0 = IfPos(cz, cz, 0); wz = Integrate(w0*cz, m, BND, definedon=run_, order=6); w1 = IfPos(cx, cx, 0); wx = Integrate(w1*cx, m, BND, definedon=run_, order=6)
    pz, px = -w0*nr/wz, -w1*nr/wx                                                  # rod's push: cosine pressure on the outer half, 1 N towards the shaft; and on the side at +x, 1 N towards -x
    # loads: the six at B, then the pin along the crank inwards (0,0,-1) and across it (-1,0,0). Statics gives what end A must hold
    ld = [(np.array(f, float), np.array(mm, float), np.array((0, YJ, 0.))) for f, mm in [((1, 0, 0), (0, 0, 0)), ((0, 1, 0), (0, 0, 0)), ((0, 0, 1), (0, 0, 0)), ((0, 0, 0), (1, 0, 0)), ((0, 0, 0), (0, 1, 0)), ((0, 0, 0), (0, 0, 1))]]+[(np.array((0, 0, -1.)), np.zeros(3), np.array((0, 0, Rk))), (np.array((-1., 0, 0)), np.zeros(3), np.array((0, 0, Rk)))]
    at = np.array((0, -YJ, 0.)); rhs = []; body = [RHO*CF((1, 0, 0)), RHO*CF((0, 1, 0)), RHO*CF((0, 0, 1)), RHO*CF((x, 0, z))]      # per 1 m/s2 along x, y, z; per (rad/s)2 of spin
    for b in body: f0 = np.array([Integrate(b[k], m) for k in range(3)]); m0 = np.array([Integrate(y*b[2]-z*b[1], m), Integrate(z*b[0]-x*b[2], m), Integrate(x*b[1]-y*b[0], m)]); ld.append((f0, m0, np.zeros(3)))
    for i, (F, M, p) in enumerate(ld):
        f = LinearForm(V); f += body[i-8]*v*dx if i > 7 else ((T[i]*v)*ds('B', bonus_intorder=3) if i < 6 else ((pz if i == 6 else px)*v)*ds('run', bonus_intorder=4)); RF, RM = -F, -(M+np.cross(p-at, F)); f += sum((float(c)*T[k] for k, c in enumerate(np.r_[RF, RM])), CF((0, 0, 0)))*v*ds('A', bonus_intorder=3); f.Assemble(); rhs.append(f)
    big = V.ndof > 1.2e6; pre = Preconditioner(a, 'bddc') if big else None; a.Assemble(); inv = CGSolver(a.mat, pre.mat, printrates=False, precision=1e-9, maxiter=2000) if big else a.mat.Inverse(V.FreeDofs(), inverse='sparsecholesky'); G = []; print(f'{V.ndof} unknowns, matrix ready {time.time()-t0:.0f} s', flush=True)
    for f in rhs: g = GridFunction(V); g.vec.data = inv*f.vec; r = f.vec.CreateVector(); r.data = f.vec-a.mat*g.vec; G.append(g); print(f'  residual {Norm(r)/Norm(f.vec):.1e} {time.time()-t0:.0f} s', flush=True)
    D = np.zeros((8, 12)); OP = np.zeros(12)
    for j, g in enumerate(G):
        dA = np.array([Integrate(T[k]*g, m, BND, definedon=A, order=6) for k in range(6)]); dB = np.array([Integrate(T[k]*g, m, BND, definedon=B, order=6) for k in range(6)])
        dp = np.array([Integrate((pz if k == 0 else px)*g, m, BND, definedon=run_, order=8) for k in (0, 1)]); mv = lambda p: dA[:3]+np.cross(dA[3:], p-at)
        D[:6, j] = dB-np.r_[mv(np.array((0, YJ, 0.))), dA[3:]]; q = mv(np.array((0, 0, Rk))); D[6, j] = dp[0]+q[2]; D[7, j] = dp[1]+q[0]; yb = info['web_face']+.0082+(math.hypot(.15, .835)-info['cone'][0])*info['cone'][1]/(.967-info['cone'][0]); OP[j] = np.mean([g(m(x_, yb, -.835))[1]-g(m(x_, -yb, -.835))[1] for x_ in (-.15, .15)])      # how far the webs open at the gauge buttons opposite the pin
    ph = np.radians(np.arange(0, 360, 3)); al = np.radians(np.r_[np.arange(3, 90, 4), np.arange(92, 179, 5)]); S = np.zeros((2, len(ph), len(al), 12, 6)); rf, rl, y1 = info['fillet_radius'], info['groove_radius'], info['arc_from']; o = 1e-4; ij = [(0, 0), (1, 1), (2, 2), (0, 1), (1, 2), (0, 2)]
    for j, g in enumerate(G):
        sg = sig(g)
        for s_ in (0, 1):
            for p_, f_ in enumerate(ph):
                for q_, b_ in enumerate(al):                                       # b = 0 where the arc leaves the pin, 90 at the bottom of the groove; 90 to 180 round its smaller corner up to the wall
                    rr, yy = (rl+rf-(rf+o)*math.cos(b_), y1+(rf+o)*math.sin(b_)) if b_ < math.pi/2 else (info['corner_at'][1]+(info['corner_radius']+o)*math.sin(b_-math.pi/2), info['corner_at'][0]+(info['corner_radius']+o)*math.cos(b_-math.pi/2)); yy *= 1 if s_ else -1; p3 = rr*math.sin(f_), yy, Rk+rr*math.cos(f_)
                    if not m.Contains(*p3):
                        if math.cos(f_) < 0: raise SystemExit(f'no steel in the fillet at {math.degrees(f_):.0f} degrees round, {math.degrees(b_):.0f} up the arc')
                        continue                              # towards the tip the arc runs out over the rim of the web: no steel there, the stress stays 0
                    w = sg(m(*p3)); S[s_, p_, q_, j] = [w[3*a_+b2] for a_, b2 in ij]
    mass = Integrate(CF(RHO), m); np.savez_compressed(f'{H_}/throw_{level}.npz', stress=S.astype(np.float32), phi=ph, arc=al); KT = 1/D[4, 4]
    out = dict(info, centre_z=s.center.z, level=level, fillet_mesh_mm=hf*1e3, solids=m.ne, unknowns=V.ndof, seconds=round(time.time()-t0), mass_kg=mass, asymmetry=float(np.abs(D[:, :8]-D[:, :8].T).max()/np.abs(D[:, :8]).max()), twist_free_ends=KT, compliance=D.tolist(), web_opening=OP.tolist()); json.dump(out, open(f'{H_}/throw_{level}.json', 'w'), indent=1)
    vm = lambda j: np.sqrt(.5*((S[..., j, 0]-S[..., j, 1])**2+(S[..., j, 1]-S[..., j, 2])**2+(S[..., j, 2]-S[..., j, 0])**2)+3*(S[..., j, 3:]**2).sum(-1)).max()*1e6/1e6
    print({k: v for k, v in out.items() if k not in ('compliance', 'web_opening')}, '\nlargest von Mises in the fillets per MN: pin push inwards %.2f MPa, across %.2f; per MN m of torque %.2f' % (vm(6), vm(7), vm(4)), flush=True)
if __name__ == '__main__':
    if 'shape' in sys.argv: read_shape(); sys.exit()
    SetNumThreads(int(os.environ.get('FARM_CPUS', 3)))
    with TaskManager():
        for k in range(1, int(sys.argv[1])+1 if len(sys.argv) > 1 else 2): run(k)
