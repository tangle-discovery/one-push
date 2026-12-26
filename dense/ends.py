"""Does every pipe end on something, and does it stand at the height where the published drawing has it? THE WHOLE ENGINE.
  . ~/shop/env.sh; python dense/ends.py [--jobs 4] [--folder dir] [--all] [--dropped]          exit 1 while anything is open or out of place

OPEN ENDS. The end of a pipe, duct, casing or flange is a flat ring. Eight points stand 6 mm in front of every such ring (inside radius above 15 mm); the end is met when at least four of them have another piece within
6.5 mm, that is a neighbour that faces it between 0 and 12 mm away. Every other end is OPEN and fails, unless OPEN below names it, with the greatest number of such places and the reason why it is open on the real machine.
What the test does not see: an end that is not a flat round ring, a blind end inside a solid drawn in one piece, a bore under 30 mm.

HEIGHTS. That two flanges meet proves nothing when both stand wrong together. HEIGHT below holds the levels and axes of the gas path as the maker's drawing has them (params/engine.json, params/cad.json), and what stands above
the published height of the engine (10 925, dimension D, top of the valve actuator) must be named in ABOVE with a ceiling of its own. The check of the older solids had neither: it asked only whether files opened and volumes agreed."""
import sys, os, json, re, time, argparse, collections, fnmatch, multiprocessing as mp
os.environ.setdefault('OMP_NUM_THREADS', '1')
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); from layout import *; import nouns
SKIP = ('lagging', 'cladding', 'gasket', 'rubber', 'oil', 'glass', 'plate_text')
# [cut]: looked at on the solid itself, cut before and behind the ring and through the bore 60 mm ahead (24 December); the others rest on the drawing
OPEN = [
    ('fuel.gear_casing', 1, 'inner edge of the hole in the top of the gear casing, over the wheel: opens into the casing [cut]'),
    ('fuel.arch_coupling', 39, 'collar and lower face of the lower flange of the arch: below it stands the piston of the control unit, whose height changes with the cylinder: no loose pipe [cut]'),
    ('fuel.arch_crown_coupling_*', 28, 'shoulder on the outside of the coupling, the pipe runs on through its bore [cut]'),
    ('fuel.drain_funnel', 14, 'funnel, open above: drips fall in [cut]'),
    ('cover.drain_funnel', 14, 'funnel, open above: drips fall in [cut]'),
    ('fuel.injector_leak_banjo', 84, 'ring round the injector, its upper face: no mouth [cut]'),
    ('cover.tundish_drain_pipe', 14, 'shoulder under the collar of the drain pipe: the pipe itself runs on below it [cut]'),
    ('turbo.bearing_casing', 12, 'shoulders on the outside of the bearing casing: no mouth [cut]'),
    ('block.scavenge_opening_bellmouth', 28, 'shoulder and rounded lip of the inlet ring: air passes through it [cut]'),
    ('shaft.journal_with_coupling_flange', 2, 'back of the coupling flange, where its bolts stand: no mouth [cut]'),
    ('pipes.jacket_inlet_tee', 14, 'step of the flange on the outside of the tee, the tee runs on [cut]'),
    ('bedplate.hold_down_socket', 104, 'lower end of the socket round a holding-down bolt: its nut stands below it in the tank [cut]'),
    ('air.shaft_coupling', 9, "face of the coupling on the blower's shaft: no pipe [cut]"),
    ('frame.oil_mist_suction_funnel', 14, 'suction funnel of the oil mist detector, open into the crankcase [cut]'),
    ('block.scavenge_drain_strainer', 14, 'shoulder of the strainer: its basket stands 36 up from here [cut]'),
    ('running.return_oil_box', 14, 'hole in the floor of the box, seen from inside: the drain plug is screwed into it from below [cut]'),
    ('block.oil_accumulator', 28, 'shoulder of the bottle where its neck begins [cut]'),
    ('gallery.pump_tank_filler', 1, 'step of the filler neck under its cap, the neck runs on [cut]'),
    ('hall.bottle_neck', 9, 'lower end of the neck, open into the air bottle it is welded into [cut]'),
    ('cover.start_air_inlet_elbow', 1, 'the maker\'s connection 41, edge of the engine: starting air comes in from the ship here; its flange 370 with gasket and bolts stands ready'),
    ('valve.bellows_flange', 14, 'rim of the neck inside the bellows: the plies are welded round its outside, the gas passes the liner'),
    ('valve.bellows_flange_outer', 14, 'the same rim at the other end'),
    ('valve.bellows_liner_sleeve', 14, 'inner sleeve of the bellows: fixed at the cage, free at the other end so that the bellows can move'),
    ('cover.main_blind_flange', 2, 'broken outer edge of the blind flange, no pipe'),
    ('cover.start_air_main_spool_last', 1, "underside of the collar at the root of the safety valve's branch, held by the clamp: no mouth"),
    ('cover.outlet_valve_body', 14, 'shoulder under the neck of the butterfly valve, where the shaft comes out'),
    ('cover.main_starting_valve_disc', 1, 'collar on the spindle of the main starting valve'),
    ('fuel.servo_pump_flange', 6, "inner end of the spigot that carries the pump's shaft; the pinion turns in front of it"),
    ('fuel.arch_joint_flange', 28, 'narrow lip behind the flange, under the lagging: no mouth'),
    ('fuel.fuel_collector', 1, 'step in the bore: 110 wide for the deliveries, 36 for the pipes to the rail'),
    ('fuel.servo_riser_block', 1, 'step in the bore: 100 for the riser, 72 for the two branches'),
    ('fuel.valve_control_return_pipe', 14, 'mouth inside the common return, whose wall is drilled: the oil falls into the main (dense/through.py)'),
    ('fuel.injection_servo_return_pipe', 14, 'the same'),
    ('fuel.servo_relief_pipe_*', 2, 'the same, from the safety valves of the servo oil'),
    ('exhaust.gas_guide_sleeve', 9, 'inner sleeve of an expansion joint: its free end lies loose inside the next length so that the hot lengths can grow'),
    ('exhaust.gas_bellows_sleeve', 4, 'inner sleeve of the gas bellows: fixed at one end, free at the other'),
    ('turbo.uptake_bellows_sleeve', 4, 'inner sleeve of the uptake bellows: fixed at one end, free at the other'),
    ('turbo.diffuser_back_ring', 4, 'the slit between wheel and diffuser: air space, no joint'),
    ('turbo.exhaust_diffuser_*', 8, 'diffuser behind the turbine wheel: its rims stand free in the gas'),
    ('turbo.drain_flange', 4, 'water drain of the turbine casing, opened by hand only while the turbine is washed'),
    ('turbo.gas_casing_drain_boss', 4, 'outer rim of the same drain; the pipe is screwed into its bore'),
    ('turbo.washing_hose_coupling', 8, 'hose coupling for turbine washing; the hose is fitted only for that'),
    ('exhaust.manhole_neck_flange', 2, 'inner rim of the manhole: opens into the receiver'),
    ('exhaust.soot_blind_flange', 2, 'blind flange with a cock in its middle, back of the rim'),
    ('air.motor_flange_shield', 3, 'end shield of the blower motor, the rim round the shaft: no pipe'),
    ('bedplate.pan_drain_flange', 12, 'the maker\'s oil drain, bore 600, edge of the engine: the ship\'s drain to the tank under it is bolted on here'),
    ('bedplate.drain_nozzle', 4, 'the pipe inside that same drain flange, flush with its face'),
    ('bedplate.hold_down_socket_sleeve', 26, 'conical seat under the tank top: a ring round the bolt, its lower face stands free in the tank round the nut'),
    ('bedplate.cap_vent_plug', 17, 'socket screwed into the top of a bearing cap: its upper rim, the hexagon stands on it and nothing is joined to it'),
    ('frame.tie_rod_tube', 32, 'upper end of the tube round a tie rod: it opens into the wider bore for the rod in the cylinder block, air space'),
    ('running.return_nozzle_pipe', 14, 'warm oil of the piston: one end per cylinder dips in the slotted standpipe and slides up and down in it with the crosshead, so it can touch nothing'),
    ('running.return_box_drain_pipe', 14, 'warm oil of the piston, behind the feelers: one end per cylinder pours free into the crankcase, over the oil pan'),
    ('air.blower_inlet_cone', 3, 'inlet cone of the auxiliary blower: its lip runs into the wheel with a gap'),
    ('hall.uptake_top_pipe', 4, 'end of the exhaust pipe above the roof: the gas leaves into the open air'),
    ('hall.uptake_coaming', 8, 'upstand on the roof round the hole for the hot pipe, its upper and its lower rim: air gap, the pipe grows and moves in it'),
    ('hall.uptake_rain_skirt', 4, 'skirt on the exhaust pipe that hangs over the upstand: open below, so that rain runs off outside and air can pass'),
]
# Heights are above the shaft. H12, H21: Sulzer RTA96C Marine Installation Manual (sources: params/engine.json), end elevations, pages H-16 and H-25. H12 gives the receiver's axis as 10 426 up and 2 400 out, the turbochargers' as
# 8 184 and 4 020, and dimension D = 10 925 to the top of the valve actuator. Its receiver circle, scaled between the lines 0 and 10 426, reaches 11 490 +-12: the receiver stands about 565 above D on the maker's own drawing.
# The same three pairs of figures (10 426 / 2 400, 8 184 / 4 020, 10 925) stand on the maker's outline of this very engine, 14RT-flex96C-B with four turbochargers, drawing DAAD021978, RT-flex96C-B Marine Installation Manual page 18-27.
# Scaled there on its lines (37.05 mm a dot between shaft and 10 426): the receiver's body reaches 11 426, its flanges 11 501, that is 501 and 576 above dimension D.
# layout.py holds the printed figures since the change "New places"; the tolerances of 5 leave room for roundness only. The difference is printed.
HEIGHT = [
    ('exhaust receiver, axis', 'exhaust.receiver_shell_course_*', 'Z axis', 10426, 5, 'H12, dimension'),
    ('exhaust receiver, axis athwart', 'exhaust.receiver_shell_course_*', 'X axis', 2400, 5, 'H12, dimension'),
    ('exhaust receiver, top of the cladding', 'exhaust.cladding_sheet_*', 'Z top', 11426, 35, 'outline 14RT-flex96C-B, scaled +-12'),
    ('turbocharger, shaft', 'turbo.rotor_shaft', 'Z axis', 8184, 5, 'H12, dimension'),
    ('turbocharger, shaft athwart', 'turbo.rotor_shaft', 'X axis', 4020, 5, 'H12, dimension'),
    ('gas inlet of the turbine, middle', 'exhaust.flange_620_790', 'Z bottom', 8184-395, 5, 'H12: the inlet lies on the shaft; flange 790 across'),
    ('exhaust valve actuator, top', 'valve.*', 'Z top', 10925, 25, 'H12, dimension D'),
]
ABOVE = [
    (['exhaust.bypass_*', 'exhaust.butterfly_*', 'exhaust.actuator_*', 'exhaust.*_406_*', 'wiring.bypass_*', 'wiring.cable_bypass_*', 'wiring.cable_plug_slim', 'pipes.bypass_air_tube*', 'pipes.tube_union_10', 'exhaust.hex_m24*', 'exhaust.nut_m24*', 'exhaust.hex_m12*', 'exhaust.band_buckle*', 'exhaust.cladding_screw'], 12625, 'exhaust gas bypass valve, leaning 55 degrees to its blanked flange, the limit of our delivery'),
    (['turbo.*'], 12625, 'uptakes to the ship\'s flange at Z 12600'),
    (['exhaust.lifting_lug*', 'exhaust.shackle_*', 'exhaust.lug_collar'], 11680, 'lifting lugs and shackles on the receiver, assumed'),
    (['pipes.connection_flange_32_115', 'pipes.connection_blank_32_115'], 11612, 'pipe connection 16, printed by the maker: middle at Z 11554 (P1 p. 16-138), flange 115 across, so its rim is at 11611.5'),
    (['exhaust.gauge_*', 'exhaust.*conduit*', 'exhaust.pressure_gauge_pipe*', 'exhaust.line_bracket*', 'exhaust.tee_box_lid', 'exhaust.thermocouple_lead', 'exhaust.gland_steel', 'exhaust.coupler*', 'wiring.*', 'pipes.*'], 11600, 'gauge and cable lines along the receiver'),
    (['exhaust.*'], 11520, 'the receiver itself, its cladding and the boxes over its joints; maker\'s outline: body 11 426, flanges 11 501 +-12'),
    (['fuel.*'], 10990, 'hydraulic pipes over the valve actuators'),
    (['gallery.*'], 13500, 'cranes, davits and their chains'),
]
K, I, R, ALL = [], [], {}, False
def load(folder):
    global K, I
    K, I = [], []
    for s in SUBS+['hall']:
        if not os.path.exists(f'{folder}/{s}.npz'): continue
        d = np.load(f'{folder}/{s}.npz'); b = len(K); K += [(s, q['name'], q['material'], d[f'v{i}'].astype(float), d[f'f{i}'].astype(int)) for i, q in enumerate(json.loads(str(d['meta'])))]; I += [(b+int(p), T, int(c)) for p, T, c in zip(d['part'], d['T'].astype(float), d['cyl'])]
def rings(v, f):
    """flat rings of a mesh: middle, outward normal, inner and outer radius"""
    a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]; n = np.cross(b-a, c-a); A = np.linalg.norm(n, axis=1); ok = A > 1e-6; n, f, A = n[ok]/A[ok, None], f[ok], A[ok]/2; key = np.c_[np.round(n, 2)*100, np.round((n*v[f[:, 0]]).sum(1), 0)].astype(int); u, inv, cnt = np.unique(key, axis=0, return_inverse=True, return_counts=True); inv = inv.reshape(-1); o = np.argsort(inv, kind='stable'); e = np.r_[0, np.cumsum(cnt)]; out = []
    for g in np.where(cnt >= 16)[0]:
        ix = o[e[g]:e[g+1]]; P = v[np.unique(f[ix])]; N = n[ix].mean(0); N /= np.linalg.norm(N); area = A[ix].sum(); c0 = (P.min(0)+P.max(0))/2
        for _ in range(8): q = P-c0; q -= np.outer(q@N, N); r = np.linalg.norm(q, axis=1); far = r > r.max()*.97; c0 = c0+q[far].mean(0)*.5 if far.sum() > 5 else c0
        r = np.linalg.norm(np.cross(P-c0, N), axis=1); ro, ri = r.max(), r.min()
        if ri > 15 and abs(area/(np.pi*(ro*ro-ri*ri))-1) < .08:
            C = c0+N*((P-c0)@N).mean(); h = np.cross(N, [0, 0, 1.] if abs(N[2]) < .9 else [1., 0, 0]); h /= np.linalg.norm(h); w = np.cross(N, h); X = np.stack([(v-C)@h, (v-C)@w], 1)[f]; D = ((v-C)@N)[f]; x, y = X[..., 0], X[..., 1]; s = np.stack([x[:, i]*y[:, (i+1) % 3]-x[:, (i+1) % 3]*y[:, i] for i in range(3)], 1)
            on = ((s > 0).all(1) | (s < 0).all(1)) & (D.max(1) > -ri) & (D.min(1) < 6)          # the part's own metal across the axis, just behind or before the ring: a blank cover, a step on a solid, no pipe end
            if not on.any(): out.append((C, N, ri, ro))
    return out
def dist(P, A, B, C):
    """least distance of every point from a set of triangles"""
    P = P[:, None]; ab, ac = B-A, C-A; n = np.cross(ab, ac); nn = (n*n).sum(1)+1e-12; h = ((P-A)*n).sum(2)/nn; q = P-A-h[..., None]*n; g = (np.cross(ab, q)*n).sum(2)/nn; b = (np.cross(q, ac)*n).sum(2)/nn; D = np.where((g >= 0) & (b >= 0) & (b+g <= 1), np.abs(h)*np.sqrt(nn), 1e9)
    for X, Y in ((A, B), (B, C), (C, A)): e = Y-X; t = np.clip(((P-X)*e).sum(2)/((e*e).sum(1)+1e-12), 0, 1); D = np.minimum(D, np.linalg.norm(P-X-t[..., None]*e, axis=2))
    return D.min(1)
def boxes():
    global LO, HI, ORD, LY, EXT
    B = np.array([(q[3].min(0), q[3].max(0)) for q in K]); k = np.array([i[0] for i in I]); T = np.array([i[1] for i in I]); m, h = (B[k, 0]+B[k, 1])/2, (B[k, 1]-B[k, 0])/2; c = np.einsum('nij,nj->ni', T[:, :3, :3], m)+T[:, :3, 3]; h = np.einsum('nij,nj->ni', np.abs(T[:, :3, :3]), h); LO, HI = c-h, c+h
TRI = {}
def tri(k):
    if k not in TRI: t = K[k][3][K[k][4]].astype(np.float32); TRI[k] = t, t.min(1), t.max(1)
    return TRI[k]
def look(ns):
    out = []
    for n in ns:
        k, T, c = I[n]
        for c0, N, ri, ro in R[k]:
            C = T[:3, :3]@c0+T[:3, 3]; W = T[:3, :3]@N; h = np.cross(W, [0, 0, 1.] if abs(W[2]) < .9 else [1., 0, 0]); h /= np.linalg.norm(h); w = np.cross(W, h); a = np.arange(8)*np.pi/4+.2; e = min(6, (ro-ri)/2)
            for rr in ((ri+ro)/2, ri+e, ro-e):                       # the middle of the ring; then its inner edge (a flange whose neck is a pipe of its own) and its outer edge
                P = C+rr*(np.cos(a)[:, None]*h+np.sin(a)[:, None]*w)+W*6; l, u = P.min(0)-6.6, P.max(0)+6.6; J = np.where(((LO < u) & (HI > l)).all(1))[0]; best = np.full(8, 1e9); J = J[J != n]
                for j in J[np.argsort(-(HI[J]-LO[J]).min(1))]:
                    kk, U, _ = I[j]; X = (P-U[:3, 3])@U[:3, :3]; t, tl, th = tri(kk); q = ((tl < X.max(0)+6.6) & (th > X.min(0)-6.6)).all(1)
                    if q.any():
                        t = t[q]
                        for z in range(0, len(t), 4000): best = np.minimum(best, dist(X, t[z:z+4000, 0], t[z:z+4000, 1], t[z:z+4000, 2]))
                    if (best < 6.5).sum() >= 4: break
                if (best < 6.5).sum() >= 4: break
            if (best < 6.5).sum() < 4: out.append((f'{K[k][0]}.{K[k][1]}', c, C, W, ri, ro))
    return out
def find(k):
    s, nm, m, v, f = K[k]; r = rings(v, f) if len(f) < 80000 else []; why = nouns.sieve(nm, m, len(f), SKIP); return (k, [], [(why, max(len(r), len(f) >= 80000))]) if why else (k, r, [])
def reach(glob):
    """lowest and highest corner of all pieces of the kinds a glob names, on the true vertices"""
    lo, hi, n = np.full(3, 1e9), np.full(3, -1e9), 0
    for k, T, _ in I:
        if fnmatch.fnmatchcase(f'{K[k][0]}.{K[k][1]}', glob): v = K[k][3]@T[:3, :3].T+T[:3, 3]; lo, hi, n = np.minimum(lo, v.min(0)), np.maximum(hi, v.max(0)), n+1
    return lo, hi, n
def heights():
    bad = 0; print('\nheights of the gas path, mm above the shaft (or athwart where it says X): ours, published or measured on the maker\'s drawing, difference')
    for name, glob, what, want, tol, ref in HEIGHT:
        lo, hi, n = reach(glob); ax = 0 if what.startswith('X') else 2
        if not n: print(f'  GONE  {name}: no piece is called {glob}'); bad += 1; continue
        q = dict(top=hi[ax], bottom=lo[ax], axis=(lo[ax]+hi[ax])/2)[what.split()[-1]]; ok = abs(q-want) <= tol; bad += not ok; print(f'  {"ok   " if ok else "WRONG"} {name:46s} {what:9s}{q:9.1f} {want:9.1f} {q-want:+7.1f}  (+-{tol:g}) {ref}')
    z = collections.defaultdict(float)
    for n, (k, T, _) in enumerate(I):
        if K[k][0] != 'hall' and HI[n, 2] > Z_TOP+1: h = (K[k][3]@T[2, :3]).max()+T[2, 3]; q = f'{K[k][0]}.{K[k][1]}'; z[q] = max(z[q], h)
    over = {q: h for q, h in z.items() if h > Z_TOP+1}; used = collections.defaultdict(float); lost = []
    for q, h in over.items():
        r = next((i for i, a in enumerate(ABOVE) if any(fnmatch.fnmatchcase(q, g) for g in a[0])), None)
        if r is None: lost.append((h, q))
        else: used[r] = max(used[r], h)
    print(f'\nabove the published height of the engine, {Z_TOP}:')
    for i, (g, top, why) in enumerate(ABOVE): h = used.get(i, 0.); ok = h <= top; bad += not ok; print(f'  {"ok   " if ok else "WRONG"} up to {h:8.1f}, allowed {top:8.1f}: {why}')
    for h, q in sorted(lost, reverse=True)[:ALL and 9999 or 40]: print(f'  WRONG {q} reaches {h:.1f}, {h-Z_TOP:.1f} above it, and no line of ABOVE names it')
    return bad+len(lost)
def main():
    global R, ALL
    p = argparse.ArgumentParser(); p.add_argument('--jobs', type=int, default=4); p.add_argument('--folder', default=HERE+'/out'); p.add_argument('--all', action='store_true'); p.add_argument('--dropped', action='store_true'); a = p.parse_args(); t0 = time.time(); ALL = a.all; load(a.folder); boxes()
    with mp.get_context('fork').Pool(a.jobs) as q: F = list(q.imap_unordered(find, range(len(K)), 40)); R = {k: r for k, r, _ in F if r}
    if nouns.test(): return 1
    nouns.report(F, K, collections.Counter(i[0] for i in I), full=a.dropped)
    ns = [n for n, i in enumerate(I) if i[0] in R]; ns.sort(key=lambda n: I[n][0])
    with mp.get_context('fork').Pool(a.jobs) as q: found = [x for y in q.imap_unordered(look, [ns[i::97] for i in range(97)]) for x in y]
    G = collections.defaultdict(list); used = collections.Counter(); bad = 0
    for x in found: G[(x[0], round(x[5]))].append(x)
    print(f'{len(I)} pieces, {sum(len(R[I[n][0]]) for n in ns)} ends of {len(R)} kinds looked at, {len(found)} face nothing within 12 mm')
    for (nm, ro), l in sorted(G.items(), key=lambda q: -q[0][1]):
        r = next((i for i, o in enumerate(OPEN) if fnmatch.fnmatchcase(nm, o[0])), None); x = min(l, key=lambda x: tuple(x[2].round())); at = f'({", ".join(f"{q:.0f}" for q in x[2])}) facing ({", ".join(f"{q:.2f}" for q in x[3])})'
        if r is not None: used[r] += len(l); (print(f'  named {nm}, {len(l)} at {at}: {OPEN[r][2]}') if a.all else None); continue
        bad += 1; print(f'  OPEN  {nm}, outside {2*ro}, inside {2*x[4]:.0f}, {len(l)} times, first at {at}, position {x[1]}')
    for i, o in enumerate(OPEN):
        if used[i] > o[1]: bad += 1; print(f'  OPEN  {o[0]}: {used[i]} ends, only {o[1]} are named')
        if not used[i]: print(f'  note: no open end of {o[0]} any more, its line can go')
    n = heights(); print(f'\n{bad} kinds of open end without a reason, {n} heights wrong, {time.time()-t0:.0f} s'); return bad+n
if __name__ == '__main__': sys.exit(1 if main() else 0)
