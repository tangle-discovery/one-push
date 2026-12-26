"""The whole crankshaft as an elastic body on seventeen oil films, turning. Each throw is the block of throw.py (its stiffness in every direction, from the solids), set at its crank angle; journals bend, lean and lift in their films; nothing is shared out by halves any more.
   . ~/shop/env.sh; python analysis/engine/bend.py [--loads 1,.75,.5] [--level 3] [--grid 72x8]     writes films.json (numbers) and films_LOAD.npz (every angle; not in git), then report2.py makes the page's file
Published (maker's alignment model): clearance 0.35 mm on the radius, seat of a bearing 5.0e9 N/m, places of bearing 1, thrust collar and coupling. Assumed: 0.035 Pa s, 300 mm of solid steel behind each shell, how a seat resists leaning, straight bores, oil at 5 bar from a groove in the upper shell; the intermediate shaft ends in a bearing 9 m behind the flywheel. Shaft without inertia of its own bending (its lowest bending note lies far above the forces that matter)."""
import os
for k_ in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'): os.environ[k_] = '1'       # the seventeen films are solved side by side; threads inside each only get in the way
import sys, os, json, math, time

import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import train as T, oil, numba
numba.set_num_threads(min(int(os.environ.get('FARM_CPUS', 2)), 17, numba.config.NUMBA_NUM_THREADS))
L, N, NB = T.L, T.N, T.L.N+3                                                       # sixteen of the machine and the maker's number 1 behind the thrust collar
_e = L.PLANES[-1]; MAKER = dict(collar=(L.THRUST_Y-_e)/1e3, bearing_1=(L.BEARING_1-_e)/1e3, face=(L.DRIVE_END['coupling_y']-_e)/1e3, flange_d=L.COUPLING_FL['d']/1e3, flange_l=L.COUPLING_FL['t']/1e3, clearance=L.BEARING_CLEAR/2e3, collar_N=43743., seat=5e9, bar=.620, weight_per_cylinder_N=434348.)      # RT-flex96C-B Marine Installation Manual part 2, p. 21-21, table 4.1; distances from the bearing behind cylinder 1; clearance on the radius
AS = dict(ring=.3, clearance=None, viscosity=.035, seat=MAKER['seat'], supply=5e5, line_span=9., line_lift=0.); G0 = 9.81; RJ = L.D_JOURNAL/2e3; BR = T.S['bearings']['main']; WB, OFF_ = (np.array([q[k] for q in BR])/1e3 for k in ('width', 'off')); LS = float(np.median(WB))       # carrying width of each bearing, from the solids; the rigid films take the usual one for all
if len(WB) != NB: raise SystemExit('solids.json has not one width for each main bearing')
if len({(q['clearance'], q['journal']) for q in BR}) > 1 or abs(BR[0]['clearance']/1e3-MAKER['clearance']) > 5e-6 or abs(BR[0]['journal']/2e3-RJ) > 1e-6: raise SystemExit('main bearings of the solids, layout.py and the maker\'s model differ in clearance or journal')
AS['clearance'] = BR[0]['clearance']/1e3
def arg(n, d): return sys.argv[sys.argv.index('--'+n)+1] if '--'+n in sys.argv else d
def throw(level=None):
    k = level or next(k for k in (3, 2, 1) if os.path.exists(f'{H}/throw_{k}.json')); q = json.load(open(f'{H}/throw_{k}.json')); D = np.array(q['compliance'])
    if D.shape[1] != 12: raise SystemExit('throw.py must run again: this result has no weight and spin in it')
    D[:, :8] = (D[:, :8]+D[:8, :8].T[:, :])/2; return D, np.array(q['web_opening']), q
def skew(l): return np.array([[0, 0, -l], [0, 0, 0], [l, 0, 0.]])                    # r x (0, l, 0)
def beam(l, d, d0=0., E=206e9, nu=.3):
    """shaft piece as a block like a throw's: compliance of its far end, near end held (6 x 6), with shear"""
    A = math.pi/4*(d*d-d0*d0); I = math.pi/64*(d**4-d0**4); G = E/2/(1+nu); C = np.zeros((6, 6)); b = l**3/3/E/I+l/(.9*G*A)
    C[0, 0] = C[2, 2] = b; C[1, 1] = l/E/A; C[4, 4] = l/G/2/I; C[3, 3] = C[5, 5] = l/E/I; C[0, 5] = C[5, 0] = -l*l/2/E/I; C[2, 3] = C[3, 2] = l*l/2/E/I; return C
class Shaft:
    """nodes: 17 journal middles (from the free end; the last is the maker's number 1), then coupling face and line bearing. Unknown per node: 3 shifts, 3 turnings (world axes)"""
    def __init__(s, level=None, seat=AS['seat']):
        s.D, s.op, s.info = throw(level); s.Kt = np.linalg.inv(s.D[:6, :6]); lt = 1.68; s.lt = lt; s.nn = NB+2
        P = np.array(L.PLANES)/1e3; lump = T.LUMP; s.yf = lump[-1]['y']; PD = T.PD; s.G = np.zeros((6, 12)); s.G[:3, :3] = -np.eye(3); s.G[:3, 3:6] = -skew(lt); s.G[3:, 3:6] = -np.eye(3); s.G[:, 6:] = np.eye(6)
        m, zc = s.info['mass_kg'], s.info['centre_z']; g = s.info['mass_kg']; Rk = L.R/1e3; at = np.array((0, -lt/2, 0.))
        fm = [((0, 0, -1.), (0, 0, Rk)), ((-1., 0, 0), (0, 0, Rk)), ((m, 0, 0), (0, 0, zc)), ((0, m, 0), (0, 0, zc)), ((0, 0, m), (0, 0, zc)), ((0, 0, m*zc), (0, 0, 0))]
        s.QA = np.array([np.r_[f, np.cross(np.array(p)-at, f)] for f, p in fm]).T                     # resultant of each load, moment about the near end
        s.eq = np.vstack([s.G.T@s.Kt@s.D[:6, 6:]]); s.eq[:6] += s.QA                                # what a load on the throw does at its two ends
        s.Kel = s.G.T@s.Kt@s.G; s.first = [i if i < 7 else i+1 for i in range(N)]; s.kg = m; s.seat = seat
        def put(K, a, b, C, l): g_ = np.zeros((6, 12)); g_[:3, :3] = -np.eye(3); g_[:3, 3:6] = -skew(l); g_[3:, 3:6] = -np.eye(3); g_[:, 6:] = np.eye(6); k = g_.T@np.linalg.inv(C)@g_; i = np.r_[6*a:6*a+6, 6*b:6*b+6]; K[np.ix_(i, i)] += k
        n = 6*s.nn; s.K0 = np.zeros((n, n)); s.f0 = np.zeros(n); d = PD['intermediate_shaft_d']/1e3; names = T.S['by_name_t']; m1 = MAKER
        def weigh(a, b, kg, l): f = kg*G0/2; s.f0[6*a+2] -= f; s.f0[6*b+2] -= f; s.f0[6*a+3] -= f*l/6; s.f0[6*b+3] += f*l/6      # evenly spread weight
        for a, b, l, D_, d0, kg in ((7, 8, P[8]-P[7], 2*RJ, .1, lump[N+1]['kg']), (15, 16, m1['bearing_1'], 2*RJ, 0, None), (16, 17, m1['face']-m1['bearing_1'], 2*RJ, 0, None), (17, 18, AS['line_span'], d, 0, None)): put(s.K0, a, b, beam(l, D_, d0), l); weigh(a, b, kg or 7850*math.pi/4*D_**2*l, l)
        s.K0[6*18, 6*18] += 5e9; s.K0[6*18+2, 6*18+2] += 5e9; s.K0[6*17+1, 6*17+1] += 5e9; s.K0[6*17+4, 6*17+4] += 1e14      # line bearing; thrust bearing; torque is taken at the coupling
        def W(node, kg, y): s.f0[6*node+2] -= kg*G0; s.f0[6*node+3] -= kg*G0*y          # a weight at y beyond the node: moment about x = y Fz
        W(0, lump[0]['kg']+T.S['shaft']['damper_ring_kg'], lump[0]['y']-P[0]); W(15, m1['collar_N']/G0, m1['collar']); W(17, 1e3*sum(v for k, v in names.items() if k.startswith('flywheel'))+7850*math.pi/4*(m1['flange_d']**2-4*RJ*RJ)*m1['flange_l'], -.1)
        s.f0[6*18+2] += 5e9*AS['line_lift']                                    # the yard sets this bearing higher or lower than the engine's line
        s.mast = np.array([6*b+k for b in range(NB) for k in (0, 2, 5, 3)]); s.slav = np.setdiff1d(np.arange(n), s.mast); s.sgn = np.tile([1, 1, -1, 1], NB)      # slopes dx/dy = -turn about z, dz/dy = turn about x
    def rot(s, i, deg): a = math.radians(deg+T.OFF[i])*T.D; c, q = math.cos(a), math.sin(a); return np.array([[c, 0, q], [0, 1, 0], [-q, 0, c]])      # crank frame -> world
    def at(s, deg, pin, w):
        """stiffness felt by the journals and the loads on them at one angle. pin[i] = force on crankpin i (world x, z); w = speed, rad/s"""
        K = s.K0.copy(); f = s.f0.copy(); s.q = []
        for i in range(N):
            R = s.rot(i, deg); B = np.zeros((12, 12)); [B.__setitem__((slice(3*k, 3*k+3),)*2, R) for k in range(4)]; e = 6*s.first[i]; j = np.arange(e, e+12); K[np.ix_(j, j)] += B@s.Kel@B.T
            p = R.T@np.array((pin[i][0], 0, pin[i][1])); g = R.T@np.array((0, 0, -G0)); q = np.r_[-p[2], -p[0], g, w*w]; s.q.append(q); f[j] += B@s.eq@q
        s.Kf = K; s.ff = f; m, l = s.mast, s.slav; X = np.linalg.solve(K[np.ix_(l, l)], np.c_[K[np.ix_(l, m)], f[l]]); S = K[np.ix_(m, m)]-K[np.ix_(m, l)]@X[:, :-1]; g = f[m]-K[np.ix_(m, l)]@X[:, -1]
        S = S*s.sgn[:, None]*s.sgn; g = g*s.sgn; C = np.zeros(4*NB); C[0::4] = C[1::4] = 1/s.seat; C[2::4] = C[3::4] = 1/(s.seat*WB*WB/6)      # seat: stiff against leaning as a bed of springs under two thirds of the shell would be
        A = np.eye(4*NB)+S*C; return np.linalg.solve(A, S), np.linalg.solve(A, g), C
    def after(s, deg, film):
        """whole shape from the film forces: shifts and turnings of all nodes, push on each throw's end, movement of each crankpin, opening of the webs"""
        f = s.ff.copy(); f[s.mast] += film*s.sgn; u = np.linalg.solve(s.Kf, f); out = []; op = []; fb = []
        for i in range(N):
            R = s.rot(i, deg); e = 6*s.first[i]; v = np.concatenate([R.T@u[e+k:e+k+3] for k in (0, 3, 6, 9)]); q = s.q[i]; Fb = s.Kt@(s.G@v-s.D[:6, 6:]@q); load = np.r_[Fb, q]
            d = s.D[6:8]@load; at = v[:3]+np.cross(v[3:6], (0, s.lt/2, L.R/1e3)); out.append((at[0]-d[1], at[2]-d[0])); op.append(s.op@load); fb.append(load)
        return u, np.array(out), np.array(op), np.array(fb)
def groove(phi, y): g = (np.minimum(phi, 360-phi) < 3)[:, None]&(np.abs(y) < .4)[None, :]; return g         # an axial pocket at the top of the upper shell. Assumed
def run(c, level=None, ni=72, nj=8, step=.12, turns=2, every=1, seat=AS['seat'], clearance=AS['clearance'], mu=AS['viscosity'], quiet=False, ring=None, sub=2, start=None):
    """ring None: rigid round bores (oil.py). ring in metres: every shell backed by that much steel, journals of steel too (elastic.py)"""
    t0 = time.time(); S = Shaft(level, seat); E = T.engine(c); w = E['rpm']*math.pi/30; pin = np.array([T.at(E['f']['pin'], i) for i in range(N)]); degs = np.arange(0, 360, every); n = len(degs); K = np.zeros((n, 4*NB, 4*NB)); X = np.zeros((n, 4*NB)); store = []
    for a, d in enumerate(degs): K[a], X[a], C = S.at(d, pin[:, d], w)
    if T.D < 0: flip = np.tile([-1, 1, -1, 1], NB); K = K*flip[:, None]*flip; X = X*flip
    g = np.broadcast_to(groove(np.arange(ni)*360/ni, (np.arange(nj)+.5)/nj-.5), (NB, ni, nj)).copy(); U_ = np.full((n, NB), w*RJ); more = {}
    if ring:
        import elastic; G_ = {l: elastic.give(RJ, l, ring, ni, nj) for l in set(WB)}; fl = [elastic.Film(RJ, WB[b], clearance, mu, AS['supply'], g[b], G_[WB[b]], ni, nj, OFF_[b]) for b in range(NB)]; q = elastic.march(fl, X, U_, K, every/(c['rpm']*6), start[0].copy() if start is not None else np.zeros((NB, 4)), turns, sub, say=None if quiet else 180); e, h, p, f, bad, cuts = (q[k] for k in ('orbit', 'film', 'peak', 'force', 'bad', 'steps')); more = dict(middle=q['middle'], give=q['give'])
    else: e, h, p, f, bad, cuts = oil.march(X, U_, every/(c['rpm']*6), RJ, LS, clearance, mu, AS['supply'], g, K, True, turns, step, 5e-7, np.zeros((NB, 4)), ni, nj)
    if T.D < 0: e = e*[-1, 1, -1, 1]; f = f*[-1, 1, -1, 1]
    U, PP, OP, FB = [], [], [], []
    for a, d in enumerate(degs): S.at(d, pin[:, d], w); u, q, o, b = S.after(d, f[a].ravel()); U.append(u); PP.append(q); OP.append(o); FB.append(b)
    r = dict(deg=degs, orbit=e, film=h, peak=p, force=f, shape=np.array(U).reshape(n, -1, 6), pin=np.array(PP), opening=np.array(OP), block=np.array(FB), half=np.moveaxis(E['B'], 0, 1)[degs], bad=bad, cuts=cuts, level=S.info['level'], kg=S.kg, load=c['load'], **more)
    if not quiet: print(f"load {c['load']}, {'rigid bores' if not ring else f'steel {ring*1e3:.0f} mm'}: smallest film {h.min()*1e6:.2f} um (journal {h.min(0).argmin()+1} from the free end), most oil pressure {p.max()/1e5:.0f} bar, most load {np.hypot(f[..., 0], f[..., 1]).max()/1e6:.2f} MN against {np.hypot(*r['half'].T).max()/1e6:.2f} by halves; {bad} unsettled of {cuts} steps, {time.time()-t0:.0f} s", flush=True)
    return r
def still(level=None, seat=AS['seat'], gear=True, at=range(0, 360, 10)):
    """engine stopped, pistons, crossheads and rods hanging on the pins (gear), journals lying in the bottom of straight bores: loads of the bearings and opening of the webs round a turn"""
    S = Shaft(level, seat); F, O = [], []; pin = np.tile([0, -(T.BASE['mc']+T.BASE['mr'])*G0 if gear else 0], (N, 1))
    for d in at:
        K, X, C = S.at(d, pin, 0.); q = np.arange(NB)*4+1; on = np.ones(NB, bool)          # held up and down only; a bearing cannot pull
        z = np.zeros(4*NB)
        for _ in range(20):
            hold = np.zeros(4*NB, bool); hold[q[on]] = True; hold[0::4] = True; fr = ~hold; z[:] = 0; z[fr] = np.linalg.solve(K[np.ix_(fr, fr)], X[fr]); f = K@z-X; new = on&(f[q] > 0)|(~on)&(z[q] < 0)
            if (new == on).all(): break
            on = new
        f[fr] = 0; F.append(f[q]); O.append(S.after(d, f)[2])
    return np.array(F), np.array(O)
def align(level=None, want=75e3):
    """height of the first line bearing at which bearing 1 carries what the maker recommends there (10 to 140 kN), cylinder 1 at top"""
    d = int(round((-T.OFF[N-1] % 360)/10))*10 % 360; g = []
    for x in (0., 1e-3): AS['line_lift'] = x; g.append(still(level, at=[d])[0][0, -1])
    AS['line_lift'] = (want-g[0])/(g[1]-g[0])*1e-3; return AS['line_lift']
def bar():
    """a throw against the maker's bar of the same stiffness"""
    D, _, q = throw(); C = beam(1.68, MAKER['bar']); out = {}
    for n, a in (('push along the crank', 2), ('push across it', 0), ('bending moment, pin in the plane', 3), ('bending moment, pin across', 5)): out[n] = (D[a, a], C[a, a])
    return out
if __name__ == '__main__':
    lv = int(arg('level', 0)) or None; print({k: f'{a:.3e} against {b:.3e}, {100*(a/b-1):+.0f} %' for k, (a, b) in bar().items()}); print('line bearing raised by %.2f mm' % (align(lv)*1e3)); F, O = still(lv); own = np.array([[np.interp((a-T.OFF[i]) % 360, np.arange(0, 361, 10), np.r_[O[:, i], O[0, i]]) for a in (0, 180, 90, 270)] for i in range(N)])*1e3
    print('stopped: load of each bearing, kN, least', (F.min(0)/1e3).round(), 'most', (F.max(0)/1e3).round(), 'cylinder 1 at top, from the driving end', (F[int(round((-T.OFF[N-1] % 360)/10)) % 36, ::-1]/1e3).round(), '\nweb opening, mm, top less bottom', (own[:, 0]-own[:, 1]).round(3), 'side to side', (own[:, 2]-own[:, 3]).round(3), flush=True)
    if 'still' in sys.argv:                                                        # no oil film in it: what checked.py shows of the stopped engine
        json.dump(dict(made_by='analysis/engine/bend.py still', kind='computed', solids=T.S['made_from'], line_lift_mm=AS['line_lift']*1e3, still=dict(least=(F.min(0)/1e3).round().tolist(), most=(F.max(0)/1e3).round().tolist(), top=(F[int(round((-T.OFF[N-1] % 360)/10)) % 36]/1e3).round().tolist(), web_vertical=(own[:, 0]-own[:, 1]).round(3).tolist(), web_sideways=(own[:, 2]-own[:, 3]).round(3).tolist()), bar={k_: [a_, b_] for k_, (a_, b_) in bar().items()}), open(H+'/still.json', 'w'), indent=1); sys.exit()
    S_ = Shaft(lv)
    # the study: every case a process of its own (`case K`), then `join`. Three grids at full load, the finest shown; the rest on the middle grid
    MID, FINE = dict(ni=72, nj=8), dict(ni=96, nj=12); B = AS['ring']
    CASES = [('elastic, grid 96 x 12', 1, True, dict(FINE, ring=B)), ('elastic, grid 72 x 8', 1, False, dict(MID, ring=B)), ('elastic, grid 60 x 6', 1, False, dict(ni=60, nj=6, ring=B)),
        ('elastic, grid 96 x 12', .75, True, dict(FINE, ring=B)), ('elastic, grid 96 x 12', .5, True, dict(FINE, ring=B)), ('elastic, steps half as long', 1, False, dict(MID, ring=B, sub=4)), ('elastic, three turns', 1, False, dict(MID, ring=B, turns=3)),
        ('elastic, half the steel', 1, False, dict(MID, ring=B/2)), ('elastic, twice the steel', 1, False, dict(MID, ring=2*B)), ('elastic, seat half as stiff', 1, False, dict(MID, ring=B, seat=AS['seat']/2)), ('elastic, seat twice as stiff', 1, False, dict(MID, ring=B, seat=AS['seat']*2)),
        ('elastic, oil 0.025 Pa s', 1, False, dict(MID, ring=B, mu=.025)), ('elastic, clearance 0.25 mm', 1, False, dict(MID, ring=B, clearance=.25e-3)), ('rigid, grid 48 x 6', 1, False, dict(ni=48, nj=6)), ('rigid, grid 72 x 8', 1, False, dict(MID)), ('rigid, grid 108 x 12', 1, False, dict(ni=108, nj=12))]
    if 'count' in sys.argv: print('cases', len(CASES)); sys.exit()
    if 'case' in sys.argv:
        k = int(sys.argv[sys.argv.index('case')+1]); name, load, keep, how = CASES[k]; c = T.cycles((load,))[0]
        if how.get('ring'): how['start'] = run(c, lv, ni=48, nj=6, quiet=True)['orbit']                                  # begin near the answer
        r = run(c, lv, **how); f = np.hypot(r['force'][..., 0], r['force'][..., 1]); row = dict(run=name, load=load, smallest_film_um=(r['film'].min(0)*1e6).round(2).tolist(), at_deg=r['film'].argmin(0).tolist(), most_pressure_bar=(r['peak'].max(0)/1e5).round().tolist(), most_load_kN=(f.max(0)/1e3).round().tolist(), unsettled=int(r['bad']), steps=int(r['cuts']))
        if keep: np.savez_compressed(f"{H}/films_{round(100*load)}.npz", still_load=F, still_opening=O, bearings=json.dumps(BR), solids=json.dumps(T.S['made_from']), **{q: v.astype(np.float32) if isinstance(v, np.ndarray) and v.dtype == float else v for q, v in r.items()})
        json.dump(dict(row, made_from=T.S['made_from'], throw=r['level'], line_lift=AS['line_lift']), open(f'{H}/bend_case_{k}.json', 'w')); sys.exit()
    if 'join' in sys.argv:
        J = [json.load(open(f'{H}/bend_case_{k}.json')) for k in range(len(CASES)) if os.path.exists(f'{H}/bend_case_{k}.json')]; missing = [CASES[k][:2] for k in range(len(CASES)) if not os.path.exists(f'{H}/bend_case_{k}.json')]
        for q in J:
            if q.pop('made_from') != T.S['made_from'] or q.pop('throw') != S_.info['level'] or abs(q.pop('line_lift')-AS['line_lift']) > 1e-9: raise SystemExit(q['run']+': solved with other solids or another throw')
        json.dump(dict(made_by='analysis/engine/bend.py', solids=T.S['made_from'], bearings=BR, missing=missing, line_lift_mm=AS['line_lift']*1e3, throw_mesh=S_.info['level'], still=dict(least=(F.min(0)/1e3).round().tolist(), most=(F.max(0)/1e3).round().tolist(), top=(F[int(round((-T.OFF[N-1] % 360)/10)) % 36]/1e3).round().tolist(), web_vertical=(own[:, 0]-own[:, 1]).round(3).tolist(), web_sideways=(own[:, 2]-own[:, 3]).round(3).tolist()), bar={k_: [a_, b_] for k_, (a_, b_) in bar().items()}, runs=J), open(H+'/bend.json', 'w'), indent=1); print('bend.json:', len(J), 'cases; missing', missing)
