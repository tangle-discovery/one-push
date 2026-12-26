"""Mass, centre and inertia of everything that moves in the crank train, computed from the solids in dense/out (signed tetrahedra; densities from dense/parts.py). Writes solids.json.
   . ~/shop/env.sh; python analysis/engine/solids.py        no size or mass is typed in here; the published masses are read from params/engine.json only to compare."""
import os, sys, json, math, re
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); ROOT = H+'/../..'; sys.path.insert(0, ROOT+'/dense')
import layout as L
sys.argv += [] if '--from' in sys.argv else ['--from', 'out']      # always the present solids, whatever folder motion.json was last written from
from motion import groups, npz, MO
from parts import MAT
# What the printed weight of the crankshaft can take in. RT-flex96C-B Marine Installation Manual, version a2, p. 18-3, weighs "Crankshaft" in two parts and "Flywheel" by itself, and does not say more.
# So: the forged and shrunk shaft. The wheels, the damper, bolts, covers and the small counterweights are weighed apart (crankshaft_fittings_kg); the manual does not say whether they are in its figure
def made_from(subs=('shaft', 'running', 'piston', 'bedplate')):
    """which build of the solids: time of the file (UTC) and the beginning of its sha256"""
    import hashlib, time; return {s: time.strftime('%Y-%m-%d %H:%M:%S', time.gmtime(os.path.getmtime(npz(s))))+' '+hashlib.sha256(open(npz(s), 'rb').read()).hexdigest()[:12] for s in subs}
def of_solids(m): return 'Solids used, by the time of their build (UTC) and the beginning of their sha256: '+', '.join(f'{k} {v}' for k, v in m.items())+'.'
FORGED = re.compile(r'(crank_web(_counterweighted)?_\d+|crankpin|main_journal|journal_with_coupling_flange|thrust_shaft|free_end_shaft)$')
FITTED = re.compile(r'(counterweight_\d+|crank_gear_wheel_half(_b)?|gear_wheel_clamp_ring_half|coupling_(bolt|nut)|journal_end_cover|web_lifting_plug|hex_m56_210|nut_m56|clamp_screw_\w+)$')
JOURNALS = 'main_journal', 'journal_with_coupling_flange', 'thrust_shaft', 'free_end_shaft'
def bearing_sizes():
    """mm, measured on the white metal and on what turns in it. width: where white metal and a journal of full diameter lie over each other; the journals are cut under beside the webs, and there
    no film carries. shell: the white metal alone. off: middle of that width from the middle plane of the bearing. clearance: on the radius, up and down; across: the same at the sides, where the bore is an ellipse. main: from the free end"""
    D_ = {}
    def data(sub):
        if sub not in D_: d = np.load(npz(sub)); D_[sub] = d, [q['name'] for q in json.loads(str(d['meta']))]
        return D_[sub]
    def bore(e):
        """half height and half width of the bore: a circle or an ellipse"""
        x, z = np.abs(e[:, 0]), np.abs(e[:, 2]); R_ = np.hypot(x, z); b = float(np.median(R_[x < .3*R_])); k = (x > .6*R_) & (x < .98*R_); return b, float(np.median(x[k]/np.sqrt(1-(z[k]/b)**2)))
    def shells(sub, start):
        d, M = data(sub); W = []
        for i, n in enumerate(M):
            if n == start or n.startswith(start) and n[len(start):].lstrip('_').isdigit():
                v = d[f'v{i}'].astype(float); r = np.hypot(v[:, 0], v[:, 2]); # corners of the bore at its end face: they lie on the true curve
                for t in d['T'][d['part'] == i].astype(float): y = v[:, 1]*t[1, 1]+t[1, 3]; W.append((float(t[1, 3]), y.min(), y.max(), *bore(v[(v[:, 1] > v[:, 1].max()-.1) & (r < r.min()+1)])))
        return sorted(W)
    def rounds(sub, names, R):
        """stretches along the shaft where these pieces have the radius R"""
        d, M = data(sub); W = []
        for i, n in enumerate(M):
            if n not in names: continue
            v = d[f'v{i}'].astype(float); f = d[f'f{i}']; on = np.abs(np.hypot(v[:, 0], v[:, 2])-R) < .03; y = v[f[on[f].all(1)]][:, :, 1]; y = y[np.ptp(y, axis=1) > 1]
            for t in d['T'][d['part'] == i].astype(float):
                J = []
                for a, b in sorted(map(tuple, np.sort(np.c_[y.min(1), y.max(1)]*t[1, 1]+t[1, 3], axis=1))):
                    if J and a <= J[-1][1]+.05: J[-1][1] = max(J[-1][1], b)
                    else: J.append([a, b])
                W += J
        return W
    out = {}
    for name, sh, (sj, pins), R in (('crankpin', ('running', 'bottom_end_white_metal_lower'), ('shaft', ('crankpin',)), L.D_PIN/2), ('crosshead', ('running', 'crosshead_white_metal_lower'), ('running', ('crosshead_pin',)), L.D_XH/2), ('main', ('bedplate', 'white_metal_lower'), ('shaft', JOURNALS), L.D_JOURNAL/2)):
        J = rounds(sj, pins, R); q = []
        for y, a, b, up, side in shells(*sh):
            c = max(((max(a, p), min(b, e)) for p, e in J), key=lambda x: x[1]-x[0])
            if c[1]-c[0] < 50: raise SystemExit(f'{name} bearing at {y:.0f}: no journal of {2*R:g} mm in it')
            q.append(dict(at=round(y, 1), width=round(float(c[1]-c[0]), 1), shell=round(float(b-a), 1), off=round(float(sum(c)/2-y), 1), journal=2*R, clearance=round(up-R, 2), **(dict(across=round(side-R, 2)) if abs(side-up) > .02 else {})))
        if name != 'main' and any({**x, 'at': 0} != {**q[0], 'at': 0} for x in q): raise SystemExit(f'the {name} bearings are not all alike')
        out[name] = q if name == 'main' else q[0]
    return out
def integrals(v, f):
    """volume, first moments, 3x3 second moments of a closed mesh about its own origin"""
    a, b, c = (v[f[:, i]] for i in range(3)); d = np.einsum('ij,ij->i', a, np.cross(b, c))/6; s = a+b+c
    M2 = sum(np.einsum('i,ij,ik->jk', d, p, p) for p in (a, b, c, s))/20
    return d.sum(), (d[:, None]*s).sum(0)/4, M2
def pieces(sub, want):
    d = np.load(npz(sub)); m = json.loads(str(d['meta'])); g = groups(sub); I = {}
    for p, T, c, q in zip(d['part'], d['T'].astype(float), d['cyl'], g):
        if q not in want: continue
        if p not in I:
            v = d[f'v{p}'].astype(float)/1e3; I[p] = [x*(MAT.get(m[p]['material'], ('', 7.85))[1]*1e3) for x in integrals(v, d[f'f{p}'])]
        M, S, Q = I[p]; R, t = T[:3, :3], T[:3, 3]/1e3; s = np.sign(np.linalg.det(R)); M = abs(M); k = 1 if I[p][0] > 0 else -1
        S1 = R@S*k; yield m[p]['name'], q, int(c), M, S1+M*t, R@Q@R.T*k+np.outer(S1, t)+np.outer(t, S1)+M*np.outer(t, t)
class Sum:
    def __init__(s): s.m = 0.; s.S = np.zeros(3); s.Q = np.zeros((3, 3))
    def add(s, M, S, Q): s.m += M; s.S = s.S+S; s.Q = s.Q+Q
    def c(s): return s.S/s.m
    def Jy(s, x=0., z=0.): return float(s.Q[0, 0]+s.Q[2, 2]-2*x*s.S[0]-2*z*s.S[2]+s.m*(x*x+z*z))       # about an axis along the shaft through (x, z)
def main():
    N = L.N; rod = [Sum() for _ in range(N)]; xh = [Sum() for _ in range(N)]; other = Sum(); wt = {}
    for sub in ('running', 'piston'):
        for n, g, c, M, S, Q in pieces(sub, ('rod', 'crosshead', 'toggle', 'toggle_1', 'toggle_2')):
            (rod[c-1] if g == 'rod' else xh[c-1] if g == 'crosshead' else other).add(M, S, Q)
            if g == 'crosshead' and c == 1: wt['piston' if sub == 'piston' else 'crosshead'] = wt.get('piston' if sub == 'piston' else 'crosshead', 0)+M
    s_ = float(np.sign(sum(rod[i].c()[0]*math.sin(math.radians(L.DEG[i])) for i in range(N)))); w_ = MO['swing']      # to which side the crank stands after top centre in the stored rods and in the stored shaft
    if not s_ == w_ == L.TURN: print(f'stored swing: rods {s_:+.0f}, shaft {w_:+.0f}, layout.TURN {L.TURN:+d}: a builder is behind; masses do not depend on it')
    out = dict(_doc='made by analysis/engine/solids.py from dense/out; kg, m, kg m2; index 0 = free end; unbalance = [along the crank, across it in the direction of motion], kg m', cylinders=[])
    for i in range(N):
        a = math.radians(L.DEG[i]); px, pz = s_*L.R*math.sin(a)/1e3, L.R*math.cos(a)/1e3; cz = L.zx(i)/1e3; r = rod[i]; ux, uz = -px*1e3/L.ROD, (cz-pz)*1e3/L.ROD; c = r.c()
        out['cylinders'].append(dict(crosshead_kg=xh[i].m, crosshead_centre_x=float(xh[i].c()[0]), rod_kg=r.m, rod_centre_from_pin=float((c[0]-px)*ux+(c[2]-pz)*uz), rod_centre_off_line=float((c[0]-px)*uz-(c[2]-pz)*ux), rod_inertia=r.Jy(c[0], c[2])))
    tot = Sum(); th = [Sum() for _ in range(N)]; cap = {}
    names = {}; half = [0., 0.]; ends_ = [1e9, -1e9]; joint = (L.PLANES[7]+L.PLANES[8])/2                     # driving half and free half meet at the coupling between positions 7 and 8
    lump = [Sum() for _ in range(N+3)]                                             # free end, 14 throws, gear bay, driving end
    for sub in ('shaft', 'bedplate'):
        for n, g, c, M, S, Q in pieces(sub, ('shaft',)):
            if n.startswith('damper_') and not n.startswith(('damper_inner_star', 'damper_hub_bolt', 'damper_spring_leaf')): k = 'damper_ring'
            else: k = None
            y = S[1]/M*1e3; tot.add(M, S, Q); names[n] = names.get(n, 0)+M
            if FORGED.match(n): half[int(y > joint)] += M
            i = int(np.argmin([abs(y-q) for q in L.CYL])); w = 'throw' if abs(y-L.CYL[i]) < 660 else 'other'
            if k: cap.setdefault(k, Sum()).add(M, S, Q)
            if y < L.PLANES[0]-300: lump[0].add(M, S, Q) if not k else None
            elif w == 'throw': lump[i+1].add(M, S, Q); th[i].add(M, S, Q)
            elif y > L.PLANES[-1]+300: lump[N+2].add(M, S, Q)
            elif L.PLANES[7]+230 < y < L.PLANES[8]-230: lump[N+1].add(M, S, Q)
            else:                                                                    # a journal: half to each neighbour
                j = int(np.argmin([abs(y-p) for p in L.PLANES])); nb = [k for k in range(N) if abs(L.CYL[k]-L.PLANES[j]) < 850]
                for k_ in nb: lump[k_+1].add(M/len(nb), S/len(nb), Q/len(nb))
    def crank_(s, k): a = math.radians(L.DEG[min(max(k-1, 0), N-1)]); return [float(w_*s.S[0]*math.sin(a)+s.S[2]*math.cos(a)), float(w_*s.S[0]*math.cos(a)-s.S[2]*math.sin(a))]
    out['shaft'] = dict(mass=tot.m, moment_about_axis=[float(tot.S[0]), float(tot.S[2])], inertia=tot.Jy(), damper_ring_inertia=cap['damper_ring'].Jy(), damper_ring_kg=cap['damper_ring'].m,
        lumps=[dict(name=n, kg=s.m, y=float(s.c()[1]), unbalance=crank_(s, k), inertia=s.Jy()) for k, (n, s) in enumerate(zip(['free end']+[f'cylinder position {i+1}' for i in range(N)]+['gear bay', 'driving end'], lump))])
    d = np.load(npz('shaft')); m = [q['name'] for q in json.loads(str(d['meta']))]; W = []
    for k, n in enumerate(m):                                                      # leaf springs of the damper: length, width, thickness, inner end from the shaft axis
        if n.startswith('damper_spring_leaf'): v = d[f'v{k}'].astype(float); T = d['T'][d['part'] == k].astype(float); w = v@T[0][:3, :3].T+T[0][:3, 3]; W.append([round(float(x), 2) for x in np.sort(np.ptp(v, axis=0))[::-1]]+[round(float(np.hypot(w[:, 0], w[:, 2]).min()), 1), len(T)])
    out['shaft']['damper_leaves'] = W; out['other_moving_kg'] = other.m; out['by_name_t'] = {k: round(v/1e3, 2) for k, v in sorted(names.items(), key=lambda q: -q[1])[:40]}
    out['crankshaft_kg'] = sum(v for k, v in names.items() if FORGED.match(k)); out['crankshaft_fittings_kg'] = {k: v for k, v in names.items() if FITTED.match(k)}
    d = np.load(npz('shaft'))
    for i, q in enumerate(json.loads(str(d['meta']))):
        if FORGED.match(q['name']):
            for t in d['T'][d['part'] == i].astype(float): y = d[f'v{i}'].astype(float)@t[1, :3]+t[1, 3]; ends_[0], ends_[1] = min(ends_[0], y.min()), max(ends_[1], y.max())
    out['crankshaft_halves_kg'] = half; out['crankshaft_halves_mm'] = [round(joint-ends_[0]), round(ends_[1]-joint)]
    c0 = out['cylinders'][0]; out['piston_kg'], out['crosshead_only_kg'] = wt['piston'], wt['crosshead']
    out['bearings'] = bearing_sizes(); out['made_from'] = made_from()
    f = lambda x: round(x, 6) if isinstance(x, float) else {k: f(v) for k, v in x.items()} if isinstance(x, dict) else [f(v) for v in x] if isinstance(x, list) else x
    json.dump(f(out), open(H+'/solids.json', 'w'), indent=1)
    E = {**json.load(open(ROOT+'/params/dynamics.json')), **json.load(open(ROOT+'/params/engine.json'))}; r = L.R/1e3; mr = c0['rod_kg']*(1-c0['rod_centre_from_pin']*1e3/L.ROD)
    R = [('crankshaft, forged and shrunk', out['crankshaft_kg'], E['crankshaft_mass']['value']),
         ('piston with rod', wt['piston'], E['piston']['value']['assembly_mass_kg']), ('crosshead with shoes', wt['crosshead'], E['crosshead_mass']['value']), ('connecting rod', c0['rod_kg'], E['conrod']['value']['mass_kg']),
         ('mass moving up and down', c0['crosshead_kg']+c0['rod_kg']-mr, E['m_reciprocating']['value']), ('inertia of a turning engine', tot.Jy()-cap['damper_ring'].Jy()-lump[0].Jy()+N*(mr+(c0['crosshead_kg']+c0['rod_kg']-mr)/2)*r*r, E['engine_inertia_14cyl']['value'])]
    for n, a, b in sorted(R, key=lambda q: -abs(q[1]/q[2]-1)): print(f'{n:45s} solids {a:10.0f}  published/inferred {b:10.0f}  {100*(a/b-1):+.1f} %')
    print({k: round(v, 4) for k, v in c0.items()}); print('unbalance per throw, kg at crank radius, along the crank:', [round((w_*s.S[0]*math.sin(math.radians(L.DEG[i]))+s.S[2]*math.cos(math.radians(L.DEG[i])))/r) for i, s in enumerate(th)]); print('lumps J', [round(s.Jy()) for s in lump], 'kg', [round(s.m) for s in lump], 'ring', round(cap['damper_ring'].Jy()))
if __name__ == '__main__': main()
