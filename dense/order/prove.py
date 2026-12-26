"""PROOF OF THE ORDER, on the solids of the whole engine.   . ~/shop/env.sh;  python dense/order/prove.py [--order dense/order/order.json] [--folder dense/out] [--jobs 4]     (--bad: only the bad cases)
Reads order.json and the solids and nothing else; it does not know how the order was found. Writes proof.json and the list for the owners, REFUSALS.md. Leaves with 1 when anything is blocked or a bad case is not caught.
DOWN. The complete engine stands. Step by step every body goes its way, leg by leg, past everything that still stands (sweep.py: every ray, whole leg at once, 0.3 mm deep, 0.6 mm across; both numbers are explained there).
UP. The same list from the bottom. What stands when a body arrives is what stood when it left: both are counted from the file, piece by piece, so the same swept space decides both ways. What is new going up: is the piece HELD? It is let fall 8 mm: if it strikes nothing it would drop, and the step must name what carries it.
TOOLS. Before a fastener goes, its tool must stand on it. Hexagon and socket screws: a socket, outside 1.3 x the flats + 4 mm, 60 mm long and a ratchet head above it, pushed on over 120 mm (assumed, usual sizes); if that has no room, an open spanner, a slim socket with a hand on its handle, or a ring spanner with a hand on its shank, all three with the greatest head, thickness and the length that ISO 2725-1, ISO 3318 and ISO 7738 print, spanners swept over 30 degrees without a gap (see `_swing`, `_slim`); a nut that cannot turn where it sits is held by its neighbour while the screw is turned (see `captive`). Hydraulic jacks: outside diameter from the maker's tool list
(RTA96C Marine Installation Manual V.04, section J), heights and the narrower foot scaled by us from the pictures there and so an estimate (see JACK). Only 94215 (cover studs) has no size printed: 300 mm assumed.
WAYS THAT TURN. Rod and top bearing cover leave by lists of poses (guide.py): their skins are measured against everything that stands over the whole way, without a gap between poses; proved room is the distance read less 11.7 mm for what a grid cannot see. While the rod rides on its pin the shaft is not asked: that is every working turn's own question.
CRANE. The hook of the drawn hall stands 13000 mm above the shaft (published least: 12950, and 12880 in H-7 of the same manual) and reaches from X -3700 to 2100. Top of the load at the end of its lift plus the tackle over it, read off drawing H4, must stay under the hook.
SOFT AND SPRUNG. Rubber, cable, hose and lagging bend; a rigid sweep cannot judge them when it says no: when such a piece itself moves it is listed as NOT JUDGED with its reason. A stiff piece stopped by a mat, hose or cable is BLOCKED: that one goes first; only a rubber lip up to 5 mm in the way counts as not judged. A piston ring may be sprung over its land only if it is cut (a closed ring has a hole through it, genus 1, and never may).
OUT. A small piece is swept clear of its hole and by its own length plus 30 mm; from there it is carried. Whether there is a way from there out of the engine at that moment is asked in cubes of 40 mm (wayout.py).
NOT COVERED: force and friction, heat, dirt, the slings, staging and jacks that are named but not drawn, and room for a hand: that is tested on the benches only, not on the engine."""
import functools, hashlib, os, sys, re, json, argparse, time, collections, multiprocessing as mp
import numpy as np
from engine import Engine, HERE, SOFT, solids, calm
import sweep, guide
import switch
from order import FAST, HOOK, RHO, MIM, HOISTS, MASS
from layout import CYL, DEG
# hydraulic jacks: (outside diameter, height, where from). PRINTED in section J of the RTA96C installation manual are the diameters of 94180, 94314, 94315, 94340 and the length 296 of the double block 94114; NO height is printed for any.
# Heights are SCALED BY US from the same pictures, an estimate: picture width against the printed size, the ellipse of the lid gives the angle of view (29 to 31 degrees), body and eyebolt corrected by its cosine: 94180 365 + 75, 94314 308 + 85, 94315 is drawn by the same picture, 94340 152 + 43, 94114 about 295; then 10 % added against misreading.
# (Before 24 Dec 16:30 this table had 559, 427, 317, 244: the whole height of the picture taken as height, eyebolt, depth of the lid and all.)  The foot is narrower than the body in every picture (0.75 of it, the lowest quarter to third): the tool here has a foot 0.75 wide and a quarter high, also an estimate.
JACK = {'94215': (300, 400, 'diameter and height ASSUMED: the tool list prints none'), '94340': (160, 215, MIM+'J-21; height scaled'), '94314': (330, 435, MIM+'J-18; height scaled'), '94315': (245, 325, MIM+'J-18; height scaled'), '94180': (500, 485, MIM+'J-12; height scaled'), '94114': (148, 325, MIM+'J-7: a pair of jacks in one block 296 mm long, taken as two of 148; height scaled'), '94252': (190, 280, 'diameter and height ASSUMED: the tool list prints none')}
REACH = (-3700, 2100)                                   # how far athwart the hook of the drawn hall goes (hall, ASKS.md)
CRANE_KG = 11500          # the travelling crane of the drawn hall
UNJ = {'soft': 'it bends or stretches itself: a rigid sweep cannot say', 'lip': 'only a rubber ring or lip is in the way, by no more than 5 mm: it gives', 'ring': 'cut ring, sprung over its land with the ring expander 94338'}
def cylinder(r, z0, z1, n=32, r2=None, zm=None):
    """a turned tool about Z: radius r (r2 above zm)"""
    from kit import lathe
    s = lathe([(0, z0), (r, z0), (r, z1), (0, z1)] if r2 is None else [(0, z0), (r, z0), (r, zm), (r2, zm), (r2, z1), (0, z1)], n).to_mesh(); return np.asarray(s.vert_properties)[:, :3].astype(float), np.asarray(s.tri_verts).astype(np.int64)
def socket(r, z0, z1, bore=0):
    if not bore: return cylinder(r, z0, z1)
    from kit import lathe
    return bored(lathe([(0, z0), (r, z0), (r, z1), (0, z1)], 24), bore, z0, z1)
def flats(V, m, sign, head, grip, a):
    """width across the flats where the tool grips; the box of the piece may show a round washer face below the hexagon instead"""
    q = V-m; q = q[q[:, 2]*sign > head-.25*a]; g = np.arange(0, np.pi, np.pi/36); w = q[:, :2]@np.stack([np.cos(g), np.sin(g)]); w = float((w.max(0)-w.min(0)).min()) if len(q) > 5 else a
    return w if .6*a < w < a else a
def slab(x0, x1, w, z0, z1, bore=0):
    from kit import bx
    s = bx((x0, -w/2, z0), (x1, w/2, z1))
    if bore: return bored(s, bore, z0, z1)
    s = s.to_mesh(); return np.asarray(s.vert_properties)[:, :3].astype(float), np.asarray(s.tri_verts).astype(np.int64)
def bored(s, r, z0, z1):
    """a tool with the hole for the thread that stands out of a nut: sockets are hollow, open spanners go round"""
    from kit import lathe
    q = (s-lathe([(0, z0-1), (r, z0-1), (r, z1+1), (0, z1+1)], 24)).to_mesh(); return np.asarray(q.vert_properties)[:, :3].astype(float), np.asarray(q.tri_verts).astype(np.int64)
# published sizes of hand tools by width across the flats s, in mm; between two rows the larger, over the last row in proportion
#   sockets: greatest outside diameter d1, ISO 2725-1:2007 tables 1 to 5 (square drive 6.3 up to s 16, 12.5 up to 34, 20 up to 60, 25 over it)
#   heads:   greatest widths b1 (open) and b2 (ring), ISO 3318:2016 table 1.   wrenches: least length of the medium series, greatest thickness e1 (open) and e2 (ring), ISO 7738:2015 table 1
SOCKET = {3.2: 5.9, 4: 6.9, 5: 8.2, 5.5: 8.8, 7: 11, 8: 12.2, 10: 14.7, 11: 16, 13: 18.5, 15: 21.5, 16: 22.2, 18: 25.5, 21: 29.2, 24: 33, 27: 36.7, 30: 40.5, 34: 46.5, 36: 50.8, 41: 57.1, 46: 63.3, 50: 68.3, 55: 74.6, 60: 84.5, 65: 90.1, 70: 96.5}
OPEN = {3.2: 14, 4: 15, 5: 18, 5.5: 19, 7: 22, 8: 24, 10: 28, 11: 30, 13: 34, 15: 39, 16: 41, 17: 42, 18: 45, 19: 47, 21: 51, 22: 53, 24: 57, 27: 64, 30: 70, 32: 74, 34: 78, 36: 83, 41: 93, 46: 104, 50: 112, 55: 123, 60: 133, 65: 140}
RING = {3.2: 7, 4: 8, 5: 10, 5.5: 10.5, 7: 12.5, 8: 14, 10: 17, 11: 18.5, 13: 21.5, 15: 24.5, 16: 26, 17: 27, 18: 29, 19: 31, 21: 33.5, 22: 35, 24: 38, 27: 42.5, 30: 47, 32: 50, 34: 53, 36: 56, 41: 63.5, 46: 71, 50: 77, 55: 84.5, 60: 92, 65: 102}
LONG = {3.2: 55, 4: 55, 5: 65, 5.5: 70, 7: 80, 8: 90, 10: 110, 11: 115, 13: 135, 15: 150, 16: 160, 17: 170, 18: 180, 19: 185, 21: 205, 22: 215, 24: 230, 27: 255, 30: 285, 32: 300, 34: 320, 36: 335, 41: 380, 46: 425, 50: 460, 55: 560, 60: 595}
THICK = {3.2: 3.3, 4: 3.5, 5: 4, 5.5: 4.2, 7: 5, 8: 5, 10: 6, 11: 6.5, 13: 7, 15: 8, 16: 8, 17: 8.5, 18: 9, 19: 9, 21: 10, 22: 10.5, 24: 11, 27: 12.5, 30: 13.5, 32: 14.5, 34: 15, 36: 15.5, 41: 17.5, 46: 19.5, 50: 21, 55: 22, 60: 24}
THICK2 = {3.2: 5, 4: 5.5, 5: 6, 5.5: 6.3, 7: 7, 8: 8, 10: 9, 11: 9.5, 13: 11, 15: 12, 16: 12.5, 17: 13, 18: 14, 19: 14.5, 21: 15.5, 22: 16, 24: 17.5, 27: 19, 30: 20, 32: 21, 34: 22.5, 36: 23.5, 41: 26.5, 46: 29.5, 50: 32, 55: 33, 60: 35}
def size(tab, a): a = round(float(a), 1); q = [k for k in tab if k >= a-.3]; return tab[min(q)] if q else tab[max(tab)]*a/max(tab)
def mesh(q): q = q.to_mesh(); return np.asarray(q.vert_properties)[:, :3].astype(float), np.asarray(q.tri_verts).astype(np.int64)
@functools.lru_cache(4000)
def _swing(kind, a, bore, deg):
    """an open or ring spanner of the standards' sizes in all its places over 30 degrees at once (a head of twelve points, or an open one turned over, needs no more), as one solid. Z = 0 is the under side of the tool.
    The hand holds the ring spanner over its last 90 mm (at most .6 of its length), 60 wide and 60 high: hand, width of the shank and the 15 degrees by which it rises are ASSUMED"""
    from kit import lathe, bx
    import manifold3d as m3; ring = kind == 'ring'; b, e, L = size(RING if ring else OPEN, a), size(THICK2 if ring else THICK, a), size(LONG, a); r = max(bore, .3*a if ring else 0); r2 = size(RING, a)/2; body = [lathe([(0, 0), (b/2, 0), (b/2, e), (0, e)], 48)]; w = 2*r2          # no width of the shank is printed in the sheets we could open: it is ASSUMED as wide as the ring head over its whole length, wider than a common spanner (the examiner assumes the same)
    if ring:
        n, up = min(90., .6*L), np.tan(np.pi/12); rise = lambda x: e/2+(x-.4*b)*up; f = .3*e; bar = m3.Manifold.extrude(m3.CrossSection([[(.4*b, rise(.4*b)-f), (L, rise(L)-f), (L, rise(L)+f), (.4*b, rise(.4*b)+f)]]), w).rotate((90, 0, 0)).translate((0, w/2, 0)); arm = [bar, bx((L-n, -30, rise(L-n/2)-30), (L, 30, rise(L-n/2)+30))]
    else: arm = [bx((0, -w/2, 0), (L-r2, w/2, e))]          # L is the whole length of the wrench: from the middle of this head to the end it is shorter by about half the other head
    for q in np.arange(0, 30.1, 30/max(4, int(np.ceil(np.radians(30)*L/(.8*w))))): body += [x.rotate((0, 0, float(q+deg))) for x in arm]
    s = m3.Manifold.batch_boolean(body, m3.OpType.Add); return mesh(s-lathe([(0, -1), (r, -1), (r, 400), (0, 400)], 24) if r else s)
def swing(kind, a, bore, deg): return _swing(kind, round(float(a), 1), round(float(bore), 2), deg)
@functools.lru_cache(400)
def _slim(a, grip, bore):
    """a socket of the standard's greatest outside diameter, 45 long, on a bar to 100 over the head; there the hand on a handle: 90 across and 110 high up to 13 across the flats, over it a ratchet that swings over all the room round it (handle, hand and ratchet assumed)"""
    from kit import lathe
    d = size(SOCKET, a)/2; far = 45 if a <= 13.3 else 1.1*size(LONG, a); bar = min(d, 13 if a > 16 else 6.5); top = grip+100; s = lathe([(0, 0), (d, 0), (d, 45), (bar, 45), (bar, top), (far, top), (far, top+(110 if a <= 13.3 else 60)), (0, top+(110 if a <= 13.3 else 60))], 32); return mesh(s-lathe([(0, -1), (bore, -1), (bore, 40), (0, 40)], 24) if bore else s)
def slim(a, grip, bore): return _slim(round(float(a), 1), round(float(grip), 1), round(float(bore), 2))
TURNS = ('socket', 'spanner', 'ring', 'key')          # tools that turn a screw: whatever the step calls it, the place is tried with all of them
LISTS = ('rows', 'tools', 'loose', 'crane', 'close')
class Proof:
    def __init__(s, E, O): s.E = E; s.O = O; s.mix = None; s.rows = []; s.tools = []; s.loose = []; s.unj = []; s.crane = []; s.close = []; s.tool_memo = {}
    # ------------------------------------------------------------------ the tool
    def room(s, i, tool):
        """[] when the tool can stand on piece i, else [(blocker, width)] of its best place"""
        E = s.E; T = E.T[i]; k = E.k[i]; h, m = E.h[k], E.m[k]; ax = T[:3, 2]; reach = 700 if tool.startswith('jack') else 9*2*h[:2].min()+200; J = s.F.near(E.c[i]-reach, E.c[i]+reach, s.t)
        off = (E.T[J][:, :3, 3]-T[:3, 3]); r = np.linalg.norm(off-np.outer(off@ax, ax), axis=1); same = (np.abs(E.T[J][:, :3, 2]@ax) > .999) & (r < 3); near = np.array([bool(FAST.search(E.name[E.k[j]].split('.')[1])) or 'washer' in E.name[E.k[j]] or 'stud' in E.name[E.k[j]] or tool.startswith('jack') and E.name[E.k[j]] == 'frame.tie_rod' for j in J], bool) if len(J) else same; on = J[same & near & (J != i)]; J = J[~(same & near) & (J != i)]
        host = {j for j in J if 'nipple' in E.name[E.k[j]] and r.min() < 200}; best = None
        def test(M, V, F, d, L, up=0.):
            q = V@M[:3, :3].T+M[:3, 3]+up*M[:3, 2]; M = M.copy(); M[:3, 3] += up*M[:3, 2]; lo, hi = q.min(0)+np.minimum(0, d*L), q.max(0)+np.maximum(0, d*L); c = J[((E.lo[J] < hi) & (E.hi[J] > lo)).all(1)]; out = []
            for j in c:
                if j in host: continue
                w = sweep.hit(V, F, M, E.V[E.k[j]], E.F[E.k[j]], E.T[j], d, L, 0, .3, .2)
                if w[0] > 0: out.append((int(j), round(w[0], 1)))
            return out
        for sign in (1, -1):
            R = T.copy(); R[:3, :3] = T[:3, :3]@np.diag([1, sign, sign]); R[:3, 3] = T[:3, :3]@m+T[:3, 3]; z = R[:3, 2]          # frame at the piece's middle, z outward
            if tool.startswith('jack'):
                D, H, _ = JACK[tool.split()[1]]; nut = 2*h[:2].min(); V, F = cylinder(max(.375*D, nut/2+6), -h[2]+2, H-h[2], 40, D/2, .25*H-h[2])          # heights count from the foot of the jack, which stands where the nut stands
                b = test(R, V, F, z, float(H))
            else:
                a = 2*h[:2].min(); head = h[2]; grip = min(.36*a, 2*h[2]-1)                                             # a hexagon head is 0.4 of its width high (ISO 4014), a nut 0.53: the tool grips 0.36 and does not touch the seat
                if E.name[k].split('.')[1].startswith('cap_'): V, F = cylinder(.32*a, head+.5, head+60, 24); b = test(R, V, F, z, 40.); a, wrench = 2*h[:2].min(), False          # a socket head takes a key from above, as wide as its hole
                else:
                    th = re.search(r'nut_m(\d+)', E.name[k]); bore = float(th[1])/2+.75 if th and float(th[1]) < a-2 else 0          # the thread that stands out of a nut goes into the socket
                    V, F = socket(.65*a+2, head-grip, head+90, bore); b = test(R, V, F, z, 120.); wrench = True
                if b and wrench: a = flats(E.V[k], m, sign, head, grip, a); base = head-grip          # sizes of the standards go by the width across the flats, not by the box round the piece
                if b and wrench:
                    for q in range(24):
                        w = test(R, *swing('open', a, bore, 15*q), z, 0., base)
                        if not w: b = []; break
                        if len(w) < len(b): b = w
                if b and wrench and not test(R, *slim(a, grip, bore), z, 45., base): b = []
                if b and wrench:          # the ring goes on over the thread that stands out
                    out = max([0.]+[float(((E.V[E.k[j]]@E.T[j][:3, :3].T+E.T[j][:3, 3]-R[:3, 3])@z).max())-head for j in on])
                    for q in range(36):
                        if not test(R, *swing('ring', a, bore, 10*q), z, grip+2.+out, base): b = []; break
            if not b: return []
            if best is None or len(b) < len(best): best = b
        if best and s.captive(i, J, ax): return []
        return best
    def captive(s, i, J, ax):
        """a nut that cannot turn where it sits (turned by 30 degrees it bites into what stands beside it) needs no tool when the screw through it has room for one at its head"""
        E = s.E; T = E.T[i]; k = E.k[i]
        if not re.match(r'nut_m\d', E.name[k].split('.')[1]): return False
        c, u = np.cos(np.pi/6), np.sin(np.pi/6); G = T.copy(); G[:3, :3] = T[:3, :3]@np.array([[c, -u, 0], [u, c, 0], [0, 0, 1]]); G[:3, 3] = T[:3, :3]@E.m[k]+T[:3, 3]-G[:3, :3]@E.m[k]; near = [j for j in J if ((E.lo[j] < E.hi[i]+9) & (E.hi[j] > E.lo[i]-9)).all()]
        if not any(sweep.hit(E.V[k], E.F[k], G, E.V[E.k[j]], E.F[E.k[j]], E.T[j], ax, 0., 0, .3, .5)[0] > 0 for j in near): return False
        for j in s.F.near(E.c[i]-60, E.c[i]+60, s.t):
            o = E.T[j][:3, 3]-T[:3, 3]
            if j != i and re.search(r'bolt|screw|hex_m', E.name[E.k[j]].split('.')[1]) and not re.search('u_bolt|stud', E.name[E.k[j]]) and abs(E.T[j][:3, 2]@ax) > .999 and np.linalg.norm(o-(o@ax)*ax) < 1 and not s.room(int(j), 'socket'): return True
        return False
    def carried(s, m):
        """who holds this body until it is fixed, as the step says it: one sentence for the whole step, or one for each name"""
        c = m['st'].get('carried'); return c if not isinstance(c, dict) else next((t for rx, t in c.items() if re.search(rx, s.E.name[s.E.k[m['idx'][0]]])), None)
    def kg(s, idx): E = s.E; return float(sum(MASS.get(E.name[E.k[i]]) or E.vol[E.k[i]]*RHO.get(E.mat[E.k[i]], 7850)*1e-9 for i in idx))
    def way_out(s, i, tool, ways):
        """[] when the jack, standing on piece i, leaves on one of the ways of the step; else what stops it on the best one"""
        E = s.E; h = E.h[E.k[i]]; D, H, _ = JACK[tool.split()[1]]; V, F = cylinder(max(.375*D, 2*h[:2].min()/2+6), -h[2]+2, H-h[2], 40, D/2, .25*H-h[2]); J = s.F.near(E.c[i]-1300, E.c[i]+1300, s.t); ax = E.T[i][:3, 2]; r = np.linalg.norm((E.T[J][:, :3, 3]-E.c[i])-np.outer((E.T[J][:, :3, 3]-E.c[i])@ax, ax), axis=1); own = np.array([('rod' in E.name[E.k[j]] or 'nut' in E.name[E.k[j]] or 'washer' in E.name[E.k[j]]) for j in J], bool) & (r < 3); best = None
        for W in ways:
            M = np.eye(4); M[:3, 3] = E.c[i]; out = {}
            for n, (*d, L) in enumerate(W):
                d = np.array(d, float); d /= np.linalg.norm(d); q = V+M[:3, 3]; lo, hi = q.min(0)+np.minimum(0, d*L), q.max(0)+np.maximum(0, d*L)
                for j in J[~own if n == 0 else slice(None)]:
                    if (E.lo[j] < hi).all() and (E.hi[j] > lo).all():
                        w = sweep.hit(V, F, M, E.V[E.k[j]], E.F[E.k[j]], E.T[j], d, L, 0, .3, .5)
                        if w[0] > 0: out[int(j)] = max(out.get(int(j), 0), round(float(w[0]), 1))
                M[:3, 3] += d*L
            if not out: return []
            if best is None or sum(out.values()) < sum(best.values()): best = out
        return sorted(best.items(), key=lambda q: -q[1])
    def tool_key(s, i, tool):
        """the same nut in the same surroundings: kinds and relative places of everything near"""
        E = s.E; q = 700 if tool.startswith('jack') else 9*2*E.h[E.k[i]][:2].min()+200; J = s.F.near(E.c[i]-q, E.c[i]+q, s.t); return (tool, E.fp[E.k[i]], hash(np.round(E.T[i][:3, :3], 3).tobytes()), hash(np.c_[E.fp[E.k[J]], np.round(E.T[J][:, :3, 3]-E.T[i][:3, 3]), np.round(E.T[J][:, :3, :3].reshape(-1, 9), 2)].tobytes()))
    # ------------------------------------------------------------------ the file, read
    def read(s):
        """every move with its number, its pieces and the state of the machine it happens in (crank, pieces hanging in hoists). Leaving is counted here, from the file alone"""
        E = s.E; s.gone = np.full(E.n, np.inf); s.bgone = np.full(E.n, -1.); seen = np.zeros(E.n, int); s.M = []; s.lost = []; s.twice = []; s.crane = []; state = (None, ()); pos = s.O.get('unit', {}).get('position', 0); done = False
        s.stand_on = []; s.benches = {}
        for st in s.O['steps']:
            if st.get('tool_on'): s.stand_on.append((dict(st), E.unpack(st['tool_on'])[0], len(s.M)-.5))
            if st.get('crank') is not None: state = ((st.get('crank_of', pos), st['crank']), state[1])
            onb = st['id'].startswith('bench_'); had = set()
            for n, mv in enumerate(st['moves']):
                idx, no = E.unpack(mv['pieces']); s.lost += no; idx = np.array(idx, int)
                if not len(idx): continue
                t = len(s.M); s.M.append(dict(st=st, n=n, idx=idx, legs=[tuple(l) for l in mv['out']], guide=mv.get('guide'), state=state, bench=onb, t=t, stays=bool(mv.get('stays')), rule=mv.get('rule'), open=mv.get('open')))
                if onb:          # what stands on this bench: the unit, or a group laid down beside it that its lines name with `alone`
                    s.bgone[idx] = t; k = (st.get('bench'), st.get('unit'), st.get('alone')) if st.get('unit') else st['id']; s.M[-1]['on'] = k; s.benches.setdefault(k, np.full(E.n, -1.))[idx] = t; continue
                if mv.get('stays'): state = (state[0], state[1]+(t,)); continue
                s.twice += [E.id(i) for i in idx[seen[idx] > 0]]; seen[idx] += 1; s.gone[idx] = t
        b = s.bgone >= 0; one = np.zeros(E.n, bool)
        for q in s.O.get('made', ()): one[E.unpack(q['pieces'])[0]] = True
        s.lump = sorted({E.id(i) for m in s.M if len(m['idx']) > 1 and not m['stays'] for i in m['idx'] if not one[i] and (m['bench'] or not b[i])})          # moved as one with others, and no line says why it is one
        head = lambda m: E.name[E.k[m['idx'][0]]].split('.')[1]; s.bare = [(m['st']['id'], E.id(m['idx'][0])) for m in s.M if len(m['idx']) and re.search(r'(^|_)(bolt|nut|screw|hex|cap_m\d)', head(m)) and not re.search('washer|lock|nipple', head(m)) and not str(m['st'].get('tool', '')).startswith(TURNS+('jack', 'tube'))]          # screws that leave in a step whose tool nobody tries
        s.seen = np.flatnonzero(seen); s.never = np.flatnonzero(seen == 0); print(f"{len(s.M)} moves; {len(s.seen)} of {E.n} pieces leave, {len(s.twice)} named twice, {len(s.lost)} names without a piece, {len(s.lump)} moved as one with others and nobody says why", flush=True)
    def stand(s, state):
        E = s.E; crank, hang = state; P = []; E.T[:] = E.T0          # turn() moves only what hangs on the shaft: without this a piece parked on a bench would lie there twice as far off in the next step
        at = {}
        for t in hang:
            m = s.M[t]; E.T[m['idx']] = E.T0[m['idx']]; E.turn(*(m['state'][0] or (1, None))); new = np.array([guide.after(at.get(int(i), E.T[i]), m['legs'], m['guide'] or ()) for i in m['idx']]); P.append((m['idx'], new)); at.update({int(i): T for i, T in zip(m['idx'], new)})          # a piece hung twice starts from where it hung          # where it hung when the crank stood as it did then
        E.turn(*(crank or (1, None)))
        for i, T in P: E.T[i] = T
        E.boxes(); s.F.rebin()
    def lay(s, st, on, t):
        """what stands on this bench beside its place in the engine when the step begins: bench.py says where, and may name only what stands there"""
        E = s.E; at = E.T[:, :3, 3].copy(); had = set()          # set, never added: the shift counts from where stand() has put the piece
        for q in st['places']:
            i, lost = E.unpack(q['pieces']); i = np.array(i, int); bad = lost+[E.id(j) for j in i if s.benches[on][j] < t]
            if bad: raise SystemExit(f"ERROR: step {st['id']}: `places` names {len(bad)} pieces that do not stand on its bench, first {bad[:4]}. Nothing was judged after it.")
            if had & set(i.tolist()): raise SystemExit(f"ERROR: step {st['id']}: `places` names a piece twice, first {E.id(min(had & set(i.tolist())))}. Nothing was judged after it.")
            had |= set(i.tolist()); E.T[i, :3, 3] = at[i]+np.array(q['shift'], float)
        E.boxes(); s.F.rebin()
    def opened(s, m):
        """a ring or spring that opens, stretches or folds goes its way in the opened shape: that shape is swept rigid. -> what stops it"""
        import bench; E = s.E; i = int(m['idx'][0]); k = E.k[i]; how, mm = m['open']; V = np.asarray(bench.opened(E.V[k].copy(), mm, how), float); T = E.T[i].copy(); out = []; W = V@T[:3, :3].T+T[:3, 3]; lo, hi = W.min(0), W.max(0)
        for n, l in enumerate(m['legs']):
            d = np.array(l[:3], float)/np.linalg.norm(l[:3]); e = d*l[3]; a, b = np.minimum(lo, lo+e), np.maximum(hi, hi+e); J = np.flatnonzero((s.F.gone > m['t']) & (E.lo < b).all(1) & (E.hi > a).all(1)); J = J[~np.isin(J, m['idx'])]; A = np.linalg.inv(T)
            for j in J:
                r = sweep.hit(V, E.F[k], np.eye(4), E.V[E.k[j]], E.F[E.k[j]], A@E.T[j], A[:3, :3]@d, l[3], 0.)
                if r[0] > 0: out.append((i, int(j), n, float(r[0]), float(r[1]), [round(float(q)) for q in (T@np.append(r[2], 1))[:3]]))
            T[:3, 3] += e; lo, hi = lo+e, hi+e
        return out
    # ------------------------------------------------------------------ down and up
    def judge(s, idx, by):
        """what a rigid sweep cannot decide: (reason or None)"""
        E = s.E
        if all(E.soft[E.k[i]] for i in idx): return UNJ['soft']          # it bends itself; a stiff piece stopped by a mat, a hose or a cable is blocked: that goes first
        if all(E.mat[E.k[q[1]]] == 'rubber' and q[3] <= 5 for q in by): return UNJ['lip']
        if any('piston_ring' in E.name[E.k[i]] for i in idx):
            import meet; g = meet.solid(int(E.k[idx[0]])); return UNJ['ring'] if g is not None and g.genus() == 0 else None
        return None
    def guided(s, m, tally):
        """a move with turning parts (guide.py, parts), each judged on what stands; afterwards the shaft stands where the move left it"""
        E = s.E; c, now = m['state'][0] or (0, 0); stands = s.F.gone > m['t']; idx = m['idx']; by = []
        for n, room, H in guide.parts(E, idx, m['legs'], m['guide'], stands, lambda L: s.F.ask([(idx, L, m['t'])], False)[0][1], lambda a: s.shaft(c, a)):
            if room is not None: s.close.append((m['st']['id'], n, room))
            by += [dict(mover=E.id(q[0]), blocker=E.id(q[1]), leg=n, wide=round(float(q[2]), 1), deep=round(min(float(q[3]), 1e6), 1), at=[int(v) for v in q[4]], rest=False, note=q[5]) for q in H]
        if any(g.get('hinge') for g in m['guide']): tally[m['st']['id']]['not judged'] += 1; s.rows.append(dict(step=m['st']['id'], kg=s.kg(idx), move=m['n'], body=E.id(idx[0]), parts=len(idx), verdict='not judged', why='it turns on a hinge: pin and hangers of that hinge touch it all the way and are left out; everything else is judged', by=[]))
        s.stand(m['state'])
        if by: tally[m['st']['id']]['blocked'] += 1; s.rows.append(dict(step=m['st']['id'], kg=s.kg(idx), move=m['n'], body=E.id(idx[0]), parts=len(idx), verdict='blocked', why=None, by=by[:40]))
    def shaft(s, c, a):
        """only what turns with the shaft; hung loads and the body on its way stay"""
        E = s.E; w = E.G.astype(str) == 'shaft'; T = E.T.copy(); E.turn(c, a); q = E.T[w].copy(); E.T[:] = T; E.T[w] = q; E.boxes()
    def turning(s, was, now, t):
        """the crank turns while pieces hang in hoists: at every degree the hung pieces are moved 17 mm (half a degree at 1.95 m, the farthest point of web and pin) in eight directions across the shaft; whatever turns must stay out of that"""
        E = s.E; (c, a), (_, b) = was[0], now[0]; F = s.F; n = max(1, abs(b-a)); seen = {}; D = [(np.cos(q*np.pi/4), 0., np.sin(q*np.pi/4), 17.) for q in range(8)]
        for q in range(int(n)+1):
            s.stand(((c, a+(b-a)*q/n), now[1])); T = [(s.M[h]['idx'], [d], t-.5) for h in now[1] for d in D]
            for (idx, _, _), r in zip(T, F.ask(T, False)):
                for x in r[1]:
                    if str(E.G[x[1]]) != 'still' and E.G[x[1]] is not None: k = (int(x[0]), int(x[1])); seen[k] = max(seen.get(k, (0,)), (x[3], round(a+(b-a)*q/n), x[4], x[5]))
        if seen: st = s.M[t]['st']; s.rows.append(dict(step=st['id']+' (crank turning)', kg=0., move=0, body=E.id(next(iter(seen))[0]), parts=1, verdict='blocked', why=None, by=[dict(mover=E.id(i), blocker=E.id(j), leg=1, wide=round(v[0], 1), deep=round(v[2], 1), at=v[3], rest=False, crank=v[1]) for (i, j), v in sorted(seen.items(), key=lambda q: -q[1][0])[:40]]))
        print(f'  crank {c} turned {a} to {b} with {len(now[1])} loads hanging: {len(seen)} touches', flush=True)
    def run(s):
        """DOWN: every move against all that stands. UP is the same list read upwards: what stands when a body arrives is what stood when it left, so the same swept space decides; what is asked anew is whether it stays where it is put.
        Step by step: each one is written to the journal the moment it is judged, and one that is there already under the same key is taken from it"""
        import fleet; E = s.E; s.F = F = fleet.Fleet(E, E.jobs); s.read(); groups = collections.OrderedDict(); [groups.setdefault((m['bench'] and m['st']['id'], m['state']), []).append(m) for m in s.M]; tally = collections.defaultdict(collections.Counter); last = (None, ()); todo = []
        for (onb, state), L in groups.items():
            was = last if not onb and state[1] and state[1] == last[1] and state[0] != last[0] and state[0][0] == last[0][0] else None; last = last if onb else state; per = collections.OrderedDict(); [per.setdefault(m['st']['id'], []).append(m) for m in L]
            for n, ms in enumerate(per.values()): ms = [m for m in ms if s.wanted(m)]; todo += [(onb, state, was if n == 0 else None, ms, None)] if ms else []
        todo += [(None, (None, ()), None, [dict(st=st, idx=[i], t=t, legs=[], guide=None) for i in idx], t) for st, idx, t in s.stand_on if s.only is None or st['id'] in s.only[0]]          # tools set on pieces that stay
        if s.mix is not None: todo = [todo[i] for i in np.random.default_rng(s.mix).permutation(len(todo))]          # the test asks in another order: every step must be judged the same whatever was judged before it
        stood = False
        for n, (onb, state, was, L, tool) in enumerate(todo):
            t0 = time.time(); st = L[0]['st']; F.gone = s.benches[L[0]['on']] if onb else s.gone
            if stood != state or tool is not None: s.stand(state); stood = state if tool is None else False
            if onb and st.get('places'): s.lay(st, L[0]['on'], L[0]['t']); stood = False
            key = s.key(L, state, was, onb, tool); old = s.journal.get(key); say = f"{n+1} of {len(todo)} {st['id']}, crank {state[0]}{' bench' if onb else ''}{', tools' if tool is not None else ''}: {len(L)} moves"
            if old: s.took += 1
            else:
                if s.known: s.open.append(st['id']+(' (tools)' if tool is not None else '')); continue
                had = {q: len(getattr(s, q)) for q in LISTS}; c = collections.defaultdict(collections.Counter)
                if was: F.gone = s.gone; s.turning(was, state, L[0]['t']); s.stand(state)
                if tool is not None: s.tooling(L, F, c)
                else: s.step(L, state, onb, c)
                old = dict(key=key, step=st['id'], tally={k: dict(v) for k, v in c.items()}, solids=s.stamp, seconds=round(time.time()-t0), **{q: getattr(s, q)[h:] for q, h in had.items()}); [getattr(s, q).__delitem__(slice(h, None)) for q, h in had.items()]; old = json.loads(json.dumps(old, default=lambda v: v.item())); s.write(old); say += f", {old['seconds']} s"; stood = stood if not any(m['guide'] for m in L) else False
                if F.new-s.kept > 100000: F.memo.save(); s.kept = F.new
            for q in LISTS: getattr(s, q).extend(old[q])
            for k, v in old['tally'].items(): tally[k].update(v)
            b = collections.Counter(x['blocker'].split('#')[0] for r in old['rows'] if r['verdict'] == 'blocked' for x in r['by'][:1]); print(f"  {say}{'' if say.endswith(' s') else ', as before'} | {dict(collections.Counter(r['verdict'] for r in old['rows'])) or 'clear'}{', tools without room '+str(len(old['tools'])) if old['tools'] else ''} {', '.join(f'{k} {v}' for k, v in b.most_common(4))}", flush=True)
        F.memo.save(); [print(f"{i:22s}", dict(c), flush=True) for i, c in tally.items()]; print(f'{len(todo)} steps: {s.took} taken from the journal, {len(todo)-s.took} judged now', flush=True)
    def outside(s):
        """does what was moved clear also get out of the engine? wayout.py says how that is asked. -> [(step, piece, kg, why)]"""
        import wayout; E = s.E; t0 = time.time(); s.stand((None, ())); M = [m for m in s.M if not m['bench'] and not m['stays'] and not m['guide'] and s.wanted(m)]; out = []
        if not M: return out
        room = wayout.Room(E.lo.min(0), E.hi.max(0), len(s.M))
        for i in range(E.n): T = E.T[i]; k = E.k[i]; g = s.gone[i]; room.put(E.V[k]@T[:3, :3].T+T[:3, 3], E.F[k], wayout.NEVER if not np.isfinite(g) else int(g))
        for m in M:
            u = sum((np.array(l[:3], float)/np.linalg.norm(l[:3])*l[3] for l in m['legs']), np.zeros(3)); lo, hi = E.lo[m['idx']].min(0)+u, E.hi[m['idx']].max(0)+u; w = float(np.sort(hi-lo)[1]); kg = s.kg(m['idx']); hand = kg <= 25*max(1, m['st'].get('people') or 1)
            if not hand and room.above(lo, hi, m['t']) or room.when(lo, hi, w, m['t']) <= m['t']: continue
            out.append(dict(step=m['st']['id'], body=E.id(m['idx'][0]), kg=round(kg, 1), at=[round(float(q)) for q in (lo+hi)/2]))
        print(f"WAY OUT: {len(M)} bodies asked, for {len(out)} no way found from where the sweep leaves them, {time.time()-t0:.0f} s:", dict(collections.Counter(q['step'] for q in out).most_common(12)), flush=True); return out
    # ------------------------------------------------------------------ the journal
    known = False; open = (); journal = {}; path = None; stamp = {}; took = 0
    def write(s, r):
        s.journal[r['key']] = r
        if s.path:
            with open(s.path, 'a') as f: f.write(json.dumps(r, separators=(',', ':'))+'\n'); f.flush(); os.fsync(f.fileno())
    def read_journal(s, *files):
        """what earlier runs or other parts have judged; a line cut off by a stop is left out"""
        for f in files:
            for l in open(f) if os.path.exists(f) else ():
                try: r = json.loads(l); s.journal[r['key']] = r
                except (ValueError, KeyError): print('journal', f, ': one line is cut off and is judged again', flush=True)
    def key(s, L, state, was, onb, tool):
        """all that decides a step: the rules (code), its lines in the order file, crank and hung loads, and every piece near its way: kind by shape, place, and whether it stands, leaves within the step, or is gone"""
        E = s.E; F = s.F; lo, hi = np.full(3, np.inf), np.full(3, -np.inf); t0, t1 = min(m['t'] for m in L), max(m['t'] for m in L)
        for m in L:
            i = np.asarray(m['idx'], int); a, b = E.lo[i].min(0), E.hi[i].max(0); d = np.zeros(3); C = np.array([[x, y, z, 1] for x in (a[0], b[0]) for y in (a[1], b[1]) for z in (a[2], b[2])]); P = [C[:, :3]]
            for *v, l in m['legs']: v = np.array(v, float); d = d+v/np.linalg.norm(v)*l; P.append(C[:, :3]+d)
            for g in m['guide'] or ():
                for q in g['way']: P.append(guide.pose(C[:, :3], np.array(g['axis'], float), np.array(g['pivot'], float), np.array(q, float))); e = np.array(q[:3], float)
                if g.get('then'):
                    H = guide.lift(g['way'][-1], np.array(g['axis'], float), np.array(g['pivot'], float)); X = (C@H.T)[:, :3]
                    for *v, l in g['then']: v = np.array(v, float); X = X+v/np.linalg.norm(v)*l; P.append(X)
            P = np.concatenate(P); lo, hi = np.minimum(lo, P.min(0)), np.maximum(hi, P.max(0))
        pad = 1400. if tool is not None or any(str(m['st'].get('tool', '')).startswith('jack') for m in L) else 900. if any(str(m['st'].get('tool', '')).startswith(TURNS) for m in L) else 150.; J = np.flatnonzero(((E.lo < hi+pad) & (E.hi > lo-pad)).all(1)); g = F.gone[J]; when = np.where(g > t1, 1e6, np.where(g < t0, -1, g-t0)); keep = when >= 0; J, when = J[keep], when[keep]; h = hashlib.sha256()
        clean = [{k: v for k, v in L[0]['st'].items() if k != 'moves'}, [[m['legs'], m['guide'], m.get('rule'), bool(m.get('stays')), [E.id(i) for i in m['idx']]] for m in L], state[0], was and was[0], bool(onb), tool is not None, s.O['hook'], [[s.M[q]['legs'], s.M[q]['guide'], s.M[q]['state'][0], E.pack(s.M[q]['idx'])] for q in state[1]]]
        h.update(RULES.encode()); h.update(json.dumps(clean, sort_keys=True, default=lambda v: v.item()).encode()); [h.update(np.ascontiguousarray(v).tobytes()) for v in (E.fp[E.k[J]], np.round(E.T[J]*np.array([[1e4, 1e4, 1e4, 20]]*3+[[1, 1, 1, 1]])).astype(np.int64), when)]; h.update('\n'.join(f'{E.name[k]} {E.mat[k]}' for k in E.k[J]).encode())
        if was: h.update(np.round(E.T[E.G.astype(str) != 'still']*20).astype(np.int64).tobytes())
        return h.hexdigest()[:24]
    def step(s, L, state, onb, tally):
        """the moves of one step, with the machine standing in `state`"""
        E = s.E; F = s.F; s.rows += [dict(step=m['st']['id'], kg=s.kg(m['idx']), move=m['n'], body=E.id(m['idx'][0]), parts=len(m['idx']), verdict='blocked' if by else 'judged by rule', why=m['rule']+('; swept in its opened shape' if m['open'] else ''), by=[dict(mover=E.id(q[0]), blocker=E.id(q[1]), leg=q[2]+1, wide=round(q[3], 1), deep=round(min(q[4], 1e6), 1), at=q[5], rest=False) for q in by[:40]]) for m in L if m['rule'] for by in [[q for q in s.opened(m) if not (E.mat[E.k[q[1]]] == 'rubber' and q[3] <= 5)] if m['open'] else []]]; s.tooling([m for m in L if m['rule']], F, tally); L = [m for m in L if not m['rule']]
        if not L: return
        R = F.ask([(m['idx'], m['legs'], m['t']) for m in L]); bad = [(m, r[1]) for m, r in zip(L, R) if r[1]]
        for m in L:
            if m['guide']: s.guided(m, tally)
        Q = F.ask([(m['idx'], [(*m['legs'][0][:3], .01)], m['t']) for m, _ in bad]); D = F.ask([(m['idx'], [(0., 0., -1., 8.)], m['t']) for m in L], False); air = [m for m, r in zip(L, D) if not r[1]]; near = F.ask([(m['idx'], [d], m['t']) for m in air for d in ((1., 0., 0., 1.), (-1., 0., 0., 1.), (0., 1., 0., 1.), (0., -1., 0., 1.), (0., 0., 1., 1.))], False)
        for (m, by), r in zip(bad, Q):
            rest = {(q[0], q[1]) for q in r[1]}; st = m['st']; u = st.get('unjudged') or s.judge(m['idx'], by); v = 'not judged' if u else 'shares space' if all((q[0], q[1]) in rest for q in by) else 'blocked'; tally[st['id']][v] += 1; by = sorted(by, key=lambda q: -q[3])
            s.rows.append(dict(step=st['id'], kg=s.kg(m['idx']), move=m['n'], body=E.id(m['idx'][0]), parts=len(m['idx']), verdict=v, why=u, by=[dict(mover=E.id(q[0]), blocker=E.id(q[1]), leg=q[2]+1, wide=round(q[3], 1), deep=round(min(q[4], 1e6), 1), at=q[5], rest=(q[0], q[1]) in rest) for q in by[:40]]))
        for n, m in enumerate(air): s.loose.append((m['st']['id'], E.id(m['idx'][0]), s.carried(m), any(near[5*n+q][1] for q in range(5)), float(sum(E.vol[E.k[i]]*RHO.get(E.mat[E.k[i]], 7850) for i in m['idx'])*1e-9)))
        for m in L:
            tally[m['st']['id']]['moves'] += 1
            if m['st'].get('hoist') and s.kg(m['idx']) > 25:          # not under the travelling crane: height of the hook, way of the trolley and load of the beam that is there
                h = HOISTS[m['st']['hoist']]; lo, hi = E.lo[m['idx']].min(0), E.hi[m['idx']].max(0); up = np.cumsum([0.]+[l[2]*l[3] for l in m['legs']]).max(); x = float(lo[0]+hi[0])/2; xs = [x]+list(x+np.cumsum([l[0]*l[3] for l in m['legs']])); top = float(hi[2]+up)+m['st'].get('hook', 500); kg = s.kg(m['idx'])
                if m['st']['hoist'] == 'runway': xs = xs[-1:]          # it is drawn on its own rails first and hangs on the beams only for the last leg
                off = min(abs(float(lo[1]+hi[1])/2+sum(l[1]*l[3] for l in m['legs'])-y) for y in h['y']) if 'y' in h else 0.
                s.crane.append(dict(step=m['st']['id'], body=E.id(m['idx'][0]), aside=round(off), hoist=h['name'], hook_needed=round(top), hook=h['hook'], x=round(max(xs, key=abs)), reach=h['x'], mass=round(kg), load=h['load'], ok=bool(top <= h['hook'] and h['x'][0] <= min(xs) and max(xs) <= h['x'][1] and kg <= h['load'] and off <= h.get('aside', 0))))
            elif not m['bench']:
                if w := s.load(m): s.crane.append(w)
                if w := s.under(m): s.crane.append(w)
        s.tooling(L, F, tally)
    kept = 0; only = None
    def under(s, m):
        """height of the hook and reach of the travelling crane, for every load it carries: the step names it (`hook` = its tackle in mm, else 500, assumed) or its `lift` does. `reach` [x0, x1] in the step replaces the crane's own when a second hoist takes one end, and the step says so. None = not on this crane"""
        E, st = s.E, m['st']; by = st.get('lift') or ''; kg = s.kg(m['idx'])
        if not st.get('hook') and not (('engine room crane' in by or 'crane of the engine room' in by) and 'works' not in by and 'yard' not in by and kg > 25*max(1, st.get('people') or 1)): return None
        lo, hi = E.lo[m['idx']].min(0), E.hi[m['idx']].max(0); at = np.array([np.zeros(3)]+[np.array(l[:3], float)/np.linalg.norm(l[:3])*l[3] for l in m['legs']]).cumsum(0); top = float(hi[2]+at[:, 2].max())+(st.get('hook') or 500); xs = float(lo[0]+hi[0])/2+at[:, 0]; r = st.get('reach') or REACH
        return dict(step=st['id'], body=E.id(m['idx'][0]), hook_needed=round(top), hook=s.O['hook'], x=[round(float(xs.min())), round(float(xs.max()))], reach=list(r), mass=round(kg), ok=bool(top <= s.O['hook'] and r[0] <= xs.min() and xs.max() <= r[1]))
    def load(s, m):
        """a load no crew carries by hand must have something named that carries it, strong enough: None when it has. The crane of the engine room takes 11.5 t; what is heavier needs the crane of the works or the yard, and the step must say so"""
        kg, st = s.kg(m['idx']), m['st']; by = st.get('lift') or ''; crew = 25*max(1, st.get('people') or 1); far = 'works' in by or 'yard' in by
        if kg <= crew or m['stays'] and not any(l[2] > 0 for l in m['legs']): return None
        t = re.findall(r'(?:sling for|chain hoist|hoists?|block) (\d+(?:\.\d+)?) t', by); can = st['can_kg'] if st.get('can_kg') else np.inf if far else min([CRANE_KG]+[1000*float(q) for q in t]) if by and not by.startswith('by hand') else crew
        return None if kg <= can else dict(step=st['id'], body=s.E.id(m['idx'][0]), mass=round(kg), load=round(can), lift=by or 'nothing named', ok=False)
    def wanted(s, m): return s.only is None or m['st']['id'] in s.only[0] and (s.only[1] is None or any(s.E.name[s.E.k[i]] in s.only[1] for i in m['idx']))
    def tooling(s, L, F, tally):
        """a tool on every nut and screw head, in the room there is when it is its turn"""
        global _P; _P = s; E = s.E; W = []
        for m in L:
            f = int(m['idx'][0]); f = next((int(i) for i in m['idx'] if len(m['idx']) <= 3 and FAST.search(E.name[E.k[i]].split('.')[1])), f); nm = E.name[E.k[f]].split('.')[1]; tool = m['st'].get('tool', 'hand')
            if (tool.startswith('jack') and re.search(r'nut(?!_oil_nipple|_washer|_lock|_witness)', nm)) or (tool.startswith(TURNS+('jack',)) and not tool.startswith('ring expander')) and FAST.search(nm) and not re.search(r'rivet|stud|plug_|pin$|u_bolt|nut_oil_nipple|washer|lock_plate|witness', nm): W.append((f, tool if tool.startswith('jack') and re.search(r'nut(?!_oil_nipple|_washer|_lock|_witness)', nm) else 'socket', m))
        P = mp.get_context('fork').Pool(E.jobs, initializer=calm) if len(W) > 40 and E.jobs > 1 else None; do = P.imap if P else lambda f, x, c=1: map(f, x)
        key = list(do(_tkey, [(f, t, m['t']) for f, t, m in W], 50)); P and (P.close(), P.join()); first = {}
        for k, (f, t, m) in zip(key, W):
            if k not in s.tool_memo and k not in first: first[k] = (f, t, m['t'])
        P = mp.get_context('fork').Pool(E.jobs, initializer=calm) if len(first) > 20 and E.jobs > 1 else None; do = P.imap if P else lambda f, x, c=1: map(f, x)
        for k, r in zip(first, do(_troom, list(first.values()), 4)): s.tool_memo[k] = r
        P and (P.close(), P.join())
        for k, (f, t, m) in zip(key, W):
            tally[m['st']['id']]['tools'] += 1
            if s.tool_memo[k]: tally[m['st']['id']]['no room'] += 1; s.tools.append(dict(step=m['st']['id'], piece=E.id(f), tool=t, by=s.tool_memo[k][:6], at=E.c[f].round().astype(int).tolist()))
            elif m['st'].get('tool_ways') and t.startswith('jack'):          # it stands; does it also get there and away?
                s.t = m['t']; b = s.way_out(f, t, m['st']['tool_ways']); tally[m['st']['id']]['tool ways'] += 1
                if b: tally[m['st']['id']]['no way for the tool'] += 1; s.tools.append(dict(step=m['st']['id'], piece=E.id(f), tool=t+' (its way there)', by=[(E.name[E.k[j]], w) for j, w in b[:6]], at=E.c[f].round().astype(int).tolist()))
_P = None
def _rules():
    """the code that judges: when it changes, nothing earlier counts"""
    import inspect; import fleet; h = hashlib.sha256(); [h.update(inspect.getsource(q).encode()) for q in (Proof, cylinder, bored, socket, slab, flats, size, _swing.__wrapped__, _slim.__wrapped__, sweep, guide, fleet, _troom, sys.modules[Engine.__module__])]; h.update(repr((TURNS, JACK, SOCKET, OPEN, RING, LONG, THICK, THICK2, HOISTS, MASS, RHO, REACH, FAST.pattern, sorted(SOFT))).encode()); return h.hexdigest()
def _tkey(a): f, tool, t = a; _P.t = t; return _P.tool_key(f, tool)
def _troom(a): f, tool, t = a; _P.t = t; return [(_P.E.name[_P.E.k[j]], w) for j, w in _P.room(f, tool)]
# ==================================================================== three bad cases that must be caught
def bad_cases(E):
    """wrong orders on the real solids. Each must be refused, and its right twin must pass"""
    P = Proof(E, None); all_ = np.ones(E.n, bool); r = []; at = lambda k, c=None: [i for i in E.at[E.kind[k]] if c is None or E.cyl[i] == c]
    b = at('valve.exhaust_flange_bolt', 4); lid = at('valve.bellows_mattress_half', 4); A = lambda i: (*E.T[i][:3, 2], 150.)
    under = [i for i in b if any(q[1] in lid for q in E.path([i], all_, [A(i)]))]; free = all_.copy(); free[lid] = False; still = [i for i in under if any(q[1] in lid for q in E.path([i], free, [A(i)]))]
    r.append(('a bolt under a lid: flange bolts of the expansion piece before its lagging is off', len(under) > 0 and not still, f'{len(under)} of {len(b)} bolts refused; with the lagging off the lagging stops {len(still)}'))
    ring = at('piston.piston_ring_gas_tight', 4)[0]; crown = at('piston.crown_forging', 4); up = [q for q in E.path([ring], all_, [(0, 0, 1, 400.)]) if q[1] in crown]; none = all_.copy(); none[crown] = False; none[[i for i in range(E.n) if E.cyl[i] == 4 and E.name[E.k[i]].startswith('piston.')]] = False
    from kit import tube; import meet, manifold3d; closed = tube(959, 890, 19); g = closed.genus(); cut = meet.solid(int(E.k[ring])).genus()
    r.append(('a ring outside its groove, already closed: pushed over the land of the crown', bool(up) and g == 1, f'crown bites {up[0][3] if up else 0:.0f} mm into the ring; a closed ring has genus {g} and may not be sprung; the drawn ring has genus {cut}: {"cut, may be sprung" if cut == 0 else "NOT CUT, a fault of the drawing"}'))
    cap = [i for i in at('frame.tie_rod_cap') if E.c[i][2] > 7000 and E.c[i][0] < 0 and abs(E.c[i][1]-PLANE4) < 60]; main = [i for k in E.kind if k.startswith('cover.start_air_main_spool') for i in at(k) if E.lo[i][1] < PLANE4 < E.hi[i][1]]; hit = lambda: [q for i in cap for q in E.path([i], all_, [(0, 0, 1, 600.)]) if q[1] in main]
    before = hit(); keep = E.T[main].copy(); E.T[main, 0, 3] += -1030-E.c[main][:, 0]; E.T[main, 2, 3] += 7720-E.c[main][:, 2]; E.boxes(main); after = hit(); E.T[main] = keep; E.boxes(main)
    r.append(('a cap under a main: tie-rod cap with the starting-air main put back over it (X -1030, Z 7720)', bool(cap) and bool(after), f'main bites {after[0][3] if after else 0:.0f} mm into the way of the cap; where the main lies now it stops {len(before)} caps'))
    for t, ok, w in r: print('CAUGHT ' if ok else 'MISSED ', t, '|', w, flush=True)
    return r
from layout import PLANES; PLANE4 = PLANES[4]
# ==================================================================== the list for the owners
CURE = os.path.join(HERE, 'cures.json')
def refusals(P, bad, to):
    """one line for each kind that is stopped in a step: its worst neighbour among the first three on its way, and how many more stand behind; the weightiest first (kilograms of the load times the root of how often), the ten weightiest of all on top"""
    cure = json.load(open(CURE)) if os.path.exists(CURE) else {}; base = lambda q: re.sub(r'_\d+( |$)', r'\1', q); kind = lambda q: q.split('#')[0]; sub = lambda q: q.split('.')[0]; G = {}; S = {}; T = {}
    def put(D, key, mover, kg, first, all_):
        g = D.setdefault(key, dict(n=set(), kg=0., best=None, all=set(), steps=set())); g['n'].add(mover); g['kg'] = max(g['kg'], kg); g['all'] |= all_
        for q in first:
            if g['best'] is None or q[0] > g['best'][0]: g['best'] = q
        return g
    for r in P.rows:
        if r['verdict'] not in ('blocked', 'shares space'): continue
        way = sorted([q for q in r['by'] if not q['rest']], key=lambda q: (q['leg'], -q['deep'])); put(G, (kind(r['body']), base(r['step'])), r['body'], r['kg'], [(q['wide'], kind(q['blocker']), kind(q['mover']), q) for q in way[:3]], {kind(q['blocker']) for q in way}) if way else None
        for q in r['by']:
            if q['rest']: put(S, (kind(q['mover']),), q['mover'], r['kg'] if r['parts'] == 1 else 0, [(q['wide'], kind(q['blocker']), kind(q['mover']), q)], {kind(q['blocker'])})
    for r in P.tools: put(T, (kind(r['piece']), base(r['step']), r['tool']), r['piece'], 100. if r['tool'].startswith('jack') else .1, [(w, b, None, r) for b, w in r['by']], {b for b, _ in r['by']})
    pt = lambda q: '('+', '.join(map(str, q))+')'; rank = lambda D: sorted(D.items(), key=lambda q: -q[1]['kg']*len(q[1]['n'])**.5)
    def more(g):
        o = g['all']-{g['best'][1]}; s = sorted({sub(q) for q in o}); return f"; {len(o)} more kind{'s' if len(o) > 1 else ''} on the way ({', '.join(s)})" if o else ''
    def line(k, g):
        w, b, m, q = g['best']; c = next((v for x, v in cure.items() if re.search(x, f'{k[1]} {m} {b}')), ''); body = f", with `{m}`" if m != k[0] else ''
        return f"- `{k[0]}` ({len(g['n'])}x, {g['kg']:.4g} kg, step {k[1]}, leg {q['leg']}{body}) stopped by `{b}`: w {w:.1f}, d {q['deep']:.0f}; at {pt(q['at'])}{more(g)}"+(f'. Cure: {c}' if c else '')
    gl = rank(G); sl = rank(S); tl = rank(T)
    out = ['# What refuses, by owner', '', f"Written by `python dense/order/prove.py`; do not edit, it is written anew each time. {'Unit: cylinder position %d (number %d of the maker).' % (P.O['unit']['position'], P.O['unit']['makers_number']) if 'unit' in P.O else 'The whole engine; the fourteen cylinders are counted together.'} Coordinates in the engine's frame, millimetres. Solids (first signs of their check sums): {', '.join(k+' '+v for k, v in P.O.get('proved_on', {}).items())}.", 'Read: *what moves* (how many, weight of the load, step, leg of the way), stopped by *the worst of the first three things on its way*, bite across the way (w) and how far it reaches past it along the way (d), where; then how many more kinds stand on that way. A bite is what a neighbour must give, plus 1 to 2 mm of air.', 'One line for each moving piece, heavy and frequent ones first. It stands under the subsystem of the worst neighbour; the cure may be in the other one. A line under "Cure" is judgement, the numbers are measured.', '', '## The ten weightiest', '']+[line(k, g) for k, g in gl[:10]]+['']
    for s in sorted({sub(g['best'][1]) for _, g in gl+sl+tl}):
        out.append(f'## {s}'); out += [line(k, g) for k, g in gl if sub(g['best'][1]) == s]
        o = sorted({k[0] for k, g in gl if sub(g['best'][1]) != s and any(sub(q) == s for q in g['all'])})
        if o: out.append('- also on the way of, though not the worst there: '+', '.join(f'`{q}`' for q in o))
        for k, g in tl:
            if sub(g['best'][1]) == s: out.append(f"- no room for the {k[2]} on `{k[0]}` ({len(g['n'])}x, step {k[1]}): `{g['best'][1]}` stands {g['best'][0]:.0f} mm into it; near {pt(g['best'][3]['at'])}{more(g)}")
        x = [f"`{k[0]}` in `{g['best'][1]}` {len(g['n'])}x, {g['best'][0]:.1f} across at {pt(g['best'][3]['at'])}" for k, g in sl if sub(g['best'][1]) == s]
        if x: out.append('- Standing in each other before anything moves (a hole, a recess or a thread is missing or too small; meet.py lists them too): '+'; '.join(x))
        out.append('')
    for c in P.crane:
        if not c['ok'] and 'hook_needed' not in c: out.insert(6, f"- LOAD: step {c['step']}: `{c['body']}`, {c['mass']} kg, carried by {c['lift']}, good for {c['load']} kg.")
        elif not c['ok']: out.insert(6, f"- CRANE: step {c['step']} needs the hook at {c['hook_needed']} mm (it stands at {c['hook']}) and at X {c['x']} (it reaches {c.get('reach', REACH)[0]} to {c.get('reach', REACH)[1]})"+(f"; `{c['body']}`, {c['mass']} kg on the {c['hoist']} for {c['load']} kg, {c['aside']} mm beside it." if c.get('hoist') else '.'))
    n = collections.Counter((r['step'], r['body'].split('#')[0], r['why']) for r in P.rows if r['verdict'] == 'not judged'); out += ['## Not judged', '']+[f'- {c}x `{b}` in {s}: {w}' for (s, b, w), c in n.items()]
    l = collections.Counter((re.sub(r'_\d+$', '', a), b.split('#')[0]) for a, b, c, d, m in P.loose if not c and not d); out += ['', '## Hangs in the air: touches nothing that stands when it is put in its place', '']+[f'- {c}x `{b}` in {a}' for (a, b), c in l.most_common()]; w = collections.Counter((re.sub(r'_\d+$', '', a), b.split('#')[0]) for a, b, c, d, m in P.loose if not c and d and m > 25); out += ['', '## Heavier than 25 kg, touches but would slide down: stays on the hook until its bolts are in', '']+[f'- {c}x `{b}` in {a}' for (a, b), c in w.most_common()]; open(to, 'w').write('\n'.join(out)+'\n')
def back(O):
    """is the list for putting together the list for taking apart, backwards? A count, no sweep: a way swept one way is the same space the other way, with the same pieces standing. -> what is wrong"""
    B = [q['back'] for q in O.get('together') or () if 'back' in q]; S = [q['id'] for q in O['steps'] if q['moves'] and q.get('kind') != 'look']; c = collections.Counter(B); d = collections.Counter(S)
    if not O.get('together'): return ['the order file holds no list for putting together']
    bad = [f'step {q} never comes back' for q in S if not c[q]]+[f'step {q} comes back {n} times' for q, n in c.items() if n > 1]+[f'{q} comes back but never left' for q in c if q not in d]+[f'two steps are named {q}' for q, n in d.items() if n > 1]; b = [q for q in B if not q.startswith('bench_')]; f = [q for q in S if not q.startswith('bench_')][::-1]
    if not bad and b != f: k = next(i for i in range(len(f)) if b[i] != f[i]); bad.append(f'putting together leaves the opposite order at {b[k]}; {f[k]} was due')
    return bad
def unwell(h):
    """every reason why a proof is not a proof; an empty list means well"""
    n = lambda k, w: [f'{h[k]} {w}'] if h.get(k) else []
    return ([] if h['whole_file'] else ['only a part of the order was asked'])+([f"{len(h['not_judged_yet'])} steps not judged on these solids"] if h['not_judged_yet'] else [])+([f"the order was made on other solids: {', '.join(h['order_made_on_other_solids'])}"] if h['order_made_on_other_solids'] else [])+n('blocked', 'moves blocked')+n('share_space_at_rest', 'pieces share space where they sit')+n('not_judged', 'moves not judged')+n('tools_without_room', 'tools without room')+n('screws_without_tested_tool', 'screws leave in a step whose tool is not tried')+n('no_way_out', 'bodies moved clear, but no way found out of the engine')+n('hang_in_the_air', 'pieces held by nothing')+n('named_twice', 'pieces named twice')+n('names_without_piece', 'names without a piece')+n('one_without_reason', 'pieces moved as one without a reason')+([f"{len(h['crane'])} loads beyond hook, reach or what carries them"] if h['crane'] else [])+h.get('together_wrong', [])+[f"bad case not caught: {q['case']}" for q in h['bad_cases'] if not q['caught']]
def verdict(E, idx, legs, standing, tool='hand'):
    """one move judged by the same code as in a run, with only `standing` there: 'clear', or the verdict and what is in the way"""
    import fleet; P = Proof(E, None); P.F = fleet.Fleet(E, 1); P.F.gone[:] = -1; P.F.gone[np.asarray(standing, int)] = np.inf; idx = np.asarray(idx, int); P.F.gone[idx] = 0
    P.step([dict(st=dict(id='test', tool=tool), n=0, idx=idx, legs=[tuple(map(float, l)) for l in legs], guide=None, state=(None, ()), bench=False, t=0, stays=False, rule=None, open=None)], (None, ()), False, collections.defaultdict(collections.Counter))
    return (P.rows[0]['verdict'], P.rows[0]['by']) if P.rows else ('clear', [])
def main():
    p = argparse.ArgumentParser(); p.add_argument('--order', default=HERE+'/order.json'); p.add_argument('--folder'); p.add_argument('--jobs', type=int, default=4); p.add_argument('--out', default=HERE+'/proof.json'); p.add_argument('--bad', action='store_true', help='only the three wrong orders that must be caught'); p.add_argument('--step', help='only these steps, a,b: tie_check_4 or, for every cylinder, tie_check'); p.add_argument('--cyl', type=int, help='only the steps of the cylinder at this position'); p.add_argument('--kind', help='only the moves that carry a piece of these kinds, frame.tie_rod_cap'); p.add_argument('--journal', help='file that takes every step as it is judged; a new run goes on from it (default: --out with .steps.jsonl)'); p.add_argument('--also', help='journals of other parts, a,b: their steps count when nothing near them has changed'); p.add_argument('--known', action='store_true', help='only put together what journals hold; steps they do not hold are named and stay open'); p.add_argument('--same', action='store_true', help='stop at once, before anything is swept, when the order was made on other solids'); p.add_argument('--fresh', action='store_true', help='put the old journal aside and judge everything again'); p.add_argument('--part', help='k/n: the k-th of n shares of the steps asked for, for n machines'); p.add_argument('--list', action='store_true', help='say what would be proved, and stop'); a = p.parse_args(); t = time.time()
    for q in [q for q in (a.also or '').split(',') if q]:
        if not os.path.exists(q): raise SystemExit(f'ERROR: --also {q}: there is no such journal. Nothing was done.')
    folder = a.folder or os.path.join(os.path.dirname(HERE), 'out'); switch.cylinder('--cyl', a.cyl); O = json.load(open(a.order)); ids = [q['id'] for q in O['steps']]; want = switch.chosen('--step', a.step, ids); part = bool(a.step or a.cyl is not None or a.kind or a.part)
    if a.cyl is not None: want = [q['id'] for q in O['steps'] if q['id'] in want and (q.get('unit') == a.cyl or O.get('unit', {}).get('position') == a.cyl)]
    kinds = None
    if a.kind: kinds = set(switch.chosen('--kind', a.kind, sorted({k for q in O['steps'] for m in [*q['moves'], {'pieces': q.get('tool_on') or {}}] for k in m['pieces']}))); want = [q['id'] for q in O['steps'] if q['id'] in want and any(kinds & set(m['pieces']) for m in [*q['moves'], {'pieces': q.get('tool_on') or {}}])]
    if part: want = [q['id'] for q in O['steps'] if q['id'] in want and (q['moves'] or q.get('tool_on'))]
    if not want: raise SystemExit(f'ERROR: --step {a.step} --cyl {a.cyl} --kind {a.kind} together leave no step with anything to prove: nothing was done.')
    if a.part: by = {}; [by.__setitem__(q['id'], by.get(q['id'], 0)+20+len(q['moves'])+300*sum(len(m.get('guide') or ()) for m in q['moves'])) for q in O['steps'] if q['id'] in want]; want = switch.share('--part', a.part, list(by), list(by.values()))
    stamp = solids(a.folder); switch.files(folder, stamp); print('ORDER FILE', a.order, '| made on the solids', O.get('solids', 'NOT SAID')); switch.show('PROVES A PART ONLY' if part else 'PROVES the three wrong orders only; the file holds' if a.bad else 'PROVES the whole file', want)
    if part and os.path.abspath(a.out) == os.path.join(HERE, 'proof.json'): raise SystemExit('ERROR: a part of the order needs its own --out: proof.json and REFUSALS.md stand for the whole. Nothing was done.')
    if a.list: return
    if a.jobs == 1: calm()          # with more, only the workers: they would inherit the few cores
    E = Engine(a.folder, a.jobs); bad = bad_cases(E); E.save()
    if a.bad: sys.exit(0 if all(q[1] for q in bad) else 1)
    made = O.get('solids'); other = sorted(q for q in stamp if made.get(q) != stamp[q]) if isinstance(made, dict) else ['no check sums in the order file'];
    if a.same and other: raise SystemExit(f"ERROR: the order was made on other solids: {', '.join(other)}. Nothing was judged.")
    O['proved_on'] = stamp; print('the order was made on other solids:', ', '.join(other)) if other else None; P = Proof(E, O); P.known = a.known; P.open = []; P.only = (set(want), kinds) if part else None; global RULES; RULES = _rules(); P.stamp = stamp; P.path = a.journal or os.path.splitext(a.out)[0]+'.steps.jsonl'
    if a.fresh and os.path.exists(P.path): os.replace(P.path, P.path+'.old')
    P.read_journal(P.path, *[q for q in (a.also or '').split(',') if q]); print(f'JOURNAL {P.path}: {len(P.journal)} steps judged before', flush=True); P.run(); inside = P.outside(); print(f'OPEN, not judged on these solids: {len(P.open)} steps:', ', '.join(P.open)) if P.open else None; refusals(P, bad, os.path.join(os.path.dirname(os.path.abspath(a.out)), 'REFUSALS-UNIT.md' if 'unit' in O else 'REFUSALS.md')); V = collections.Counter(r['verdict'] for r in P.rows); nb, ns, nu, mv = V['blocked'], V['shares space'], V['not judged'], sum(map(P.wanted, P.M))
    head = dict(not_judged_yet=P.open, part=dict(steps=want, kinds=sorted(kinds or [])) if part else None, solids=stamp, order_made_on_other_solids=other, moves=mv, pieces=len(P.seen), of=E.n, clear=mv-nb-nu-ns-V['judged by rule'], judged_by_rule=V['judged by rule'], blocked=nb, share_space_at_rest=ns, not_judged=nu, tools_without_room=len(P.tools), screws_without_tested_tool=len(P.bare), crane=[c for c in P.crane if not c['ok']], lifts_under_the_hook=sum(c['ok'] for c in P.crane), no_way_out=len(inside), left_inside=inside[:400], hang_in_the_air=sum(not q[2] and not q[3] for q in P.loose), held_until_bolted=sum(not q[2] and q[3] for q in P.loose), named_twice=len(P.twice), names_without_piece=len(P.lost), one_without_reason=len(P.lump), turning_ways=[dict(step=a, leg=b, clear_by=c) for a, b, c in P.close], bad_cases=[dict(case=x, caught=y, how=z) for x, y, z in bad], seconds=round(time.time()-t)); json.dump(dict(summary=head, refused=P.rows, tools=P.tools), open(a.out, 'w'), separators=(',', ':')); print(json.dumps(head)); head['together_wrong'] = back(O); head['whole_file'] = not part and ('unit' in O or len(P.seen) == E.n); why = unwell(head); print('NOT PROVED: '+'; '.join(why) if why else 'PROVED: every move of the file, both ways, on these solids'); sys.exit(1 if why else 0)
if __name__ == '__main__': main()
