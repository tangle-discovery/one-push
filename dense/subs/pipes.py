"""PIPES: every pipe on the engine from the maker's connections (maker.json, `pipe.*`) to the parts they serve: mains, branches, valves, clamps and their feet.
Millimetres, frame of layout.py.   python dense/subs/pipes.py  -> dense/out/pipes.npz and pipes.ports.json (ports `conn_<number>` are the maker's connections, `deck_hole_*` openings we need, `tapped_hole_*` the seats of our feet)
Published (RT-flex96C-B marine installation manual): place, facing, bore and flange of each connection. Everything between a connection and the engine, every small bore, clamp and valve is OURS, laid so that it does its job and leaves the ways of the overhaul free. Nothing here has been built."""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kit import *; from layout import *
s = Sub('pipes'); OFF = {}; _part, _put = s.part, s.put
def part(name, body, material, note=''):
    """a kind modelled away from its own place gets its origin in its own middle, so that cutting, exploding and the box filter treat it rightly"""
    if not isinstance(body, tuple) and not body.is_empty():
        b = np.array(body.bounding_box()).reshape(2, 3); c, e = b.mean(0), b[1]-b[0]
        if np.any(np.abs(c) > .75*e+30): body = body.translate(tuple(-c)); OFF[name] = mat(c)
    return _part(name, body, material, note)
def put(name, at=(0, 0, 0), rot=(0, 0, 0), T=None, to=None, roll=0):
    T = T if T is not None else aim(at, to, roll) if to is not None else mat(at, rot)
    if not np.isfinite(T).all(): raise ValueError(f'{name}: no place')
    return _put(name, T=T@OFF[name] if name in OFF else T)
s.part, s.put = part, put; K = s.kind; V3 = lambda *a: np.array(a, float)
G, C, W, B_ = 'paint_green', 'cast_paint', 'paint_red', 'zinc_bolt'
# ================================================================ sizes: flange outside, bolt circle, thickness, bolts, bolt size
FT = {356: (540, 495, 24, 16, 22), 324: (485, 440, 24, 16, 20), 273: (430, 390, 22, 12, 20), 219: (340, 295, 22, 12, 20), 168: (285, 240, 20, 8, 20), 140: (250, 210, 20, 8, 16), 114: (220, 180, 18, 8, 16), 89: (200, 160, 18, 8, 16), 76: (185, 145, 16, 4, 16), 60: (150, 115, 15, 4, 14), 60.3: (174, 134, 13, 4, 16), 76.1: (190, 150, 14, 4, 16), 324.2: (416, 372, 24, 16, 20), 89.2: (144, 120, 16, 8, 12), 114.2: (228, 188, 16, 8, 16), 88.9: (200, 160, 18, 8, 20), 48.1: (133, 103, 12, 4, 12), 273.1: (416, 365, 24, 12, 20), 324.1: (495, 434, 26, 12, 24), 219.1: (362, 311, 21, 12, 20), 114.1: (228, 188, 18, 8, 16), 60.2: (140, 105, 15, 4, 14), 42: (110, 84, 12, 4, 12), 48: (115, 90, 12, 4, 12), 34: (95, 70, 11, 4, 10)}
def F(od): q = FT[od]; return dict(od=q[0], pcd=q[1], t=q[2], n=q[3], d=q[4])
WALL = lambda od: max(2.5, .022*od+2)
HN = lambda od: 14+.11*od+FT[od][2]                    # length of a welding-neck flange
def fr(at, z, x=None):
    """frame at `at`, local Z along z, local X as near as can be to x"""
    z = V3(*z); z /= np.linalg.norm(z); x = V3(*(x if x is not None else ((0, 0, 1) if abs(z[2]) < .9 else (1, 0, 0)))); x = x-z*(x@z); x /= np.linalg.norm(x); T = np.eye(4); T[:3, 0], T[:3, 1], T[:3, 2], T[:3, 3] = x, np.cross(z, x), z, at; return T
def bead(pts, w=6): return sweep(pts, w, 0, n=6)   # light weld bead
MX = mat(rot=(0, 90, 0))                               # local Z -> local X
def hexb(d, L):
    """light bolt: washer, hexagon head, shank"""
    return union(cyl(1.9*d, .16*d, n=14), M.extrude(hexagon(HEX(d)), .66*d).translate((0, 0, .15*d)), cyl(d, L+.1, (0, 0, -L), n=8))
def nutt(d, up=.45, below=0):
    """stud with its nut and washer as one body: the thread end that shows above, `below` of shank under the seat"""
    return union(cyl(1.9*d, .16*d, n=14), M.extrude(hexagon(HEX(d)), .85*d).translate((0, 0, .15*d)), cyl(.9*d, (1+up)*d, n=8), *([cyl(d, below+.1, (0, 0, -below), n=8)] if below else []))
def bolts(d, Ts, L): n = K(f'bolt_m{d}x{L:.0f}', lambda: hexb(d, L), B_); [s.put(n, T=T) for T in Ts]
THRD = set()                # bolts and studs that hold in a thread cut in the last part they enter: that hole is drawn tight, all others with air
def tbolts(d, Ts, L): THRD.add(f'bolt_m{d}x{L:.0f}'); bolts(d, Ts, L)
def tstuds(d, Ts, L): THRD.add(f'stud_m{d}x{L:.0f}'); studs(d, Ts, L)
TAPW = ['multi_clamp_bar*', 'tube_comb_bar*', 'turbo_oil_clamp_*', 'turbo_vent_pad*', 'tube_foot*', 'drip_pipe_bracket*', 'vent_pipe_support*', 'gear_spray_oil_arm*', 'sight_glass_body*', 'gearbox*', 'butterfly_body*', 'jacket_inlet_tee*']      # my parts with threads in them
def nuts(d, Ts): n = K(f'nut_m{d}', lambda: union(cyl(1.9*d, .16*d, n=14), M.extrude(hexagon(HEX(d)), .85*d).translate((0, 0, .15*d)))-cyl(d*1.03, 3*d, (0, 0, -d), n=16), B_); [s.put(n, T=T) for T in Ts]      # goes on a bolt
def studs(d, Ts, L): n = K(f'stud_m{d}x{L:.0f}', lambda: nutt(d, below=L), B_); [s.put(n, T=T) for T in Ts]      # stands in the floor or in a tapped hole: L from the nut's seat down
def wstuds(d, Ts, L, k=''): n = K(f'stud_m{d}x{L:.0f}{k}_welded', lambda: cyl(d, L+1.45*d, (0, 0, -L), n=14), B_); [s.put(n, T=T) for T in Ts]; nuts(d, Ts)      # stands on an oil-tight wall that is not drilled, and stays there; its nut and washer come off over its end
FLIP = mat(rot=(180, 0, 0))
def neck(od):
    f = F(od); w = WALL(od); h = HN(od); hub = min(od/2+.055*od+4, f['pcd']/2-1.1*f['d']); q = f['pcd']/2-.95*f['d']
    p = [(od/2-w, 0), (q, 0), (q, -2), (f['od']/2-1.5, -2), (f['od']/2, -3.5), (f['od']/2, -f['t']+1.5), (f['od']/2-1.5, -f['t']), (hub, -f['t']), (od/2, -h), (od/2-w, -h)]
    return cut(lathe(p, 48 if od > 100 else 32), [cyl(f['d']*1.12, f['t']+4, (f['pcd']/2*cos(a), f['pcd']/2*sin(a), -f['t']-2), n=8) for a in ring_a(f['n'])])
def ring_a(n, a0=None): return [360*i/n+(180/n if a0 is None else a0) for i in range(n)]
def rg(n, r, z=0, a0=None): return ring(n, r, z, 180/n if a0 is None else a0)
def wring(od, w=6): return lathe([(od/2-.6*w*.5+w*.62*cos(a), w*.8*sin(a)) for a in range(-90, 91, 30)], 32 if od < 120 else 44)
OWN = {273.1: 'cooler_bend_', 60.3: 'oil_pipe_'}      # flanges of lengths that come off by themselves carry a name of their own: the bend with a cooler's insert, the oil pipe with a cartridge
def flangeon(at, to, od, m=G, x=None):
    """one welding-neck flange; its joint face looks along `to` at `at`; with weld bead"""
    T = fr(at, to, x); q_ = OWN.get(od, ''); s.put(K(f'{q_}flange_{int(od)}' if q_ else f'weldneck_flange_{od}', lambda: neck(od), G), T=T); s.put(K(f'{q_}flange_weld_{int(od)}' if q_ else f'flange_weld_{od}', lambda: wring(od), G), T=T@mat((0, 0, -HN(od)))); return T
def joint(at, to, od, a=True, b=True, blind=False, wafer=0, tapped=0, gasket=True, x=None):
    """flange pair, gasket mid plane at `at`. a: our flange on the side -to; b: flange on the side +to; blind: a blank flange there; wafer: something of this thickness between"""
    f = F(od); t = fr(at, to, x); to = t[:3, 2]; at = V3(*at); g = 1.5+wafer/2; w_ = tuple(np.round((s.stack[-1]@np.r_[at, 1.])[:3]).astype(int))+(od,)
    if a and b and not wafer and not blind:
        if w_ in JOINTS: return f                      # the pipe on the other side has made it
        JOINTS.add(w_)
    if a: flangeon(at-to*g, to, od, x=x)
    if b and not blind: flangeon(at+to*g, -to, od)
    if blind: s.put(K(f'blank_flange_{od}'+(f'_bore_{blind:.0f}' if blind is not True else ''), lambda: cut(lathe([(0, 0), (f['pcd']/2-.95*f['d'], 0), (f['pcd']/2-.95*f['d'], -2), (f['od']/2, -2), (f['od']/2, -f['t']), (f['od']/2-2, -f['t']-2), (0, -f['t']-2)], 40), [cyl(f['d']*1.12, f['t']+6, (f['pcd']/2*cos(q), f['pcd']/2*sin(q), -f['t']-4), n=8) for q in ring_a(f['n'])]+([cyl(blind, f['t']+8, (0, 0, -f['t']-4), n=28)] if blind is not True else [])), G), T=fr(at+to*g, -to))      # blind as a number: bored, the feed of a smaller pipe is welded to it
    for z in () if not gasket else ((0,) if not wafer else (-wafer/2-.5, wafer/2+.5)): s.put(K(f'{OWN[od]}gasket_{int(od)}' if od in OWN else f'flange_gasket_{od}', lambda: tube(f['pcd']-1.95*f['d'], od-2*WALL(od), 2.6, (0, 0, -1.3)), 'gasket') if not wafer else K(f'wafer_gasket_{od}', lambda: tube(f['pcd']-1.95*f['d'], od-2*WALL(od), 1.8, (0, 0, -.9)), 'gasket'), T=t@mat((0, 0, z)))
    R = rg(f['n'], f['pcd']/2); e = f['t']+g
    if tapped: bolts(f['d'], [t@mat((0, 0, -e))@FLIP@q for q in R], e+g+tapped); return f      # the neighbour's flange is tapped: heads on our side
    bolts(f['d'], [t@mat((0, 0, e+(2 if blind else 0)))@q for q in R], 2*e+1.35*f['d']+(2 if blind else 0)); nuts(f['d'], [t@mat((0, 0, -e))@FLIP@q for q in R]); return f
ENDS = []; JOINTS = set()
def end(at, to, od, how): T = s.stack[-1]; ENDS.append(((T@np.r_[np.array(at, float), 1.])[:3], T[:3, :3]@V3(*to), od, how))
def run(key, pts, od, ends='NN', r=None, m=G, n=None, x=None):
    """a pipe along pts. ends: P flange pair here, S our flange against a flange that is there already, T the same with tapped holes, B blank, N welded or plain, W our flange with no bolts"""
    P = [V3(*p) for p in pts]; D0 = P[1]-P[0]; D0 /= np.linalg.norm(D0); D1 = P[-1]-P[-2]; D1 /= np.linalg.norm(D1); h = HN(od) if od in FT else 0
    if ends[0] != 'N': P[0] = P[0]+D0*(h+1.5)
    if ends[1] != 'N': P[-1] = P[-1]-D1*(h+1.5)
    w = WALL(od); s.put(K(key, lambda: sweep(P, od, r, od-2*w if od > 24 else 0, n or (10 if od < 16 else 14 if od < 30 else 20 if od < 80 else 28 if od < 200 else 40)), m))
    for e, p, d in ((ends[0], pts[0], -D0), (ends[1], pts[-1], D1)):
        end(p, d, od, e)
        if e == 'P': joint(p, d, od)
        if e == 'S': joint(p, d, od, b=False, x=x)
        if e == 'T': joint(p, d, od, b=False, tapped=16)
        if e == 'B': joint(p, d, od, blind=True)
        if e == 'W': flangeon(V3(*p)-d*1.5, d, od)
        if e == 'G': joint(p, d, od, b=False, gasket=False)
    return P
def main(name, x, z, od, y0, y1, js, m=G):
    """straight main along Y with flange pairs at the Ys in js; the lengths repeat"""
    Y = [y0]+[j for j in js if y0+300 < j < y1-300]+[y1]; h = HN(od)+1.5
    for a, b in zip(Y, Y[1:]):
        p, q = a+(h if a != y0 or name[0] == '!' else 0), b-(h if b != y1 else 0); L = round(q-p, 1); s.put(K(f'{name.strip("!")}_{L:.0f}', lambda: tube(od, od-2*WALL(od), L, axis='y', n=44 if od > 200 else 32 if od > 80 else 20), m), at=(x, p, z))
    for j in Y[1:-1]: joint((x, j, z), (0, 1, 0), od)
def blankend(x, z, od, y, sgn=1, bore=True): joint((x, y+sgn*(HN(od)+1.5), z), (0, sgn, 0), od, blind=bore)
# ---------------------------------------------------------------- marks
def band(at, along, od, col='paint_white', w=None):
    w = w or (90 if od > 150 else 50); s.put(K(f'colour_band_{od}_{col}', lambda: tube(od*1.0035+2.4, od*1.0035+.3, w, (0, 0, -w/2), n=40), col), T=fr(at, along))
def arrow(at, along, od, face, col='plastic_black'):
    k = min(1., od/160); L, h = 190*k, 34*k
    def mk(): a = poly([(-L/2, -h/2), (L*.12, -h/2), (L*.12, -h*1.25), (L/2, 0), (L*.12, h*1.25), (L*.12, h/2), (-L/2, h/2)]); p = M.extrude(a, od).transform(np.array([[0, 0, 1, 0], [0, -1, 0, 0], [1, 0, 0, 0]], float)); return p ^ tube(od*1.0025+3, od*1.0025+.3, 2*L, (0, 0, -L), n=48)
    s.put(K(f'flow_arrow_{od}_{col}', mk, col), T=fr(at, along, face))
def mark(at, along, od, face, col='paint_white', cl=0):
    a = V3(*along); a /= np.linalg.norm(a); q = V3(*at); band(q-a*(150 if od > 150 else 95*min(1., od/160)+25), a, od, col); arrow(q+a*(20 if od > 150 else 10), a, od, face)
# ---------------------------------------------------------------- supports
def ubolt(at, along, od, to, pad=0):
    """saddle welded to a flat seat od/2+t away along `to`, with two raised lugs that take the U-bolt, so that nothing pierces the seat: two nuts under the lugs, and the pipe lifts out. Returns the seat distance"""
    d = 8 if od < 40 else 10 if od < 80 else 12 if od < 130 else 16 if od < 260 else 20; T = fr(at, along, to); t = max(6, .05*od); H = max(od/2+t, 30 if od < 40 else 0); r = od/2+d/2+.6; lt = max(6, .5*d); xw = H-t-1.35*d-lt-3; nr = od in (48, 89, 114, 168); p = 3 if nr else 5; W2 = r+(1. if nr else 1.5)*d; w = 40+.12*od      # narrow where pipes lie side by side
    s.put(K(f'pipe_saddle_{od}', lambda: cut(union(box(H-od*.32, od*.90, w, (H-(H-od*.32)/2, 0, 0), 1), box(t, 2*(W2+p), w, (H-t/2, 0, 0), 1), *[box(lt, W2+p-r+1.5*d, w, (xw+lt/2, q*(W2+p+r-1.5*d)/2, 0), 1) for q in (-1, 1)], *[box(H-xw, p, w, ((H+xw)/2, q*(W2+p/2), 0), .5) for q in (-1, 1)]), cyl(od+.8, 400, (0, 0, -200), n=40), *[cyl(d*1.15, lt+4, (xw-2, q*r, 0), 'x', n=10) for q in (-1, 1)]), G), T=T)
    s.put(K(f'u_bolt_{od}', lambda: sweep([(xw+lt+1.3*d, r, 0), (0, r, 0)]+[(-r*sin(a), r*cos(a), 0) for a in range(15, 180, 15)]+[(0, -r, 0), (xw+lt+1.3*d, -r, 0)], d, 0, n=10), B_), T=T)
    for q in (-1, 1): s.put(K(f'u_bolt_nut_m{d}', lambda: union(M.extrude(hexagon(HEX(d)), .8*d), cyl(1.9*d, .16*d, n=14))-cyl(d*1.03, 9*d, (0, 0, -d), n=16), B_), T=T@mat((xw+lt, q*r, 0))@MX)
    return H
def seatnuts(at, along, od, to, t): pass               # the saddle is welded to its seat, its nuts sit under its own lugs
def block(at, along, od, to, foot=True):
    """split block clamp with two bolts; flat side towards `to`; returns the distance to its seat"""
    e = 6 if od < 30 else 10; H = od/2+e; w = 26 if od < 30 else 36 if od < 70 else 50; b = 8 if od < 50 else 12; y = od/2+1.15*b+2; T = fr(at, along, to)
    h = lambda: cut(box(H-.8, 2*y+2.6*b, w, (.4+(H-.8)/2+.4, 0, 0), 2), cyl(od+.3, 200, (0, 0, -100), n=20 if od < 60 else 64), *[cyl(b*1.1, 200, (-100, q*y, 0), 'x', n=8) for q in (-1, 1)])
    n = K(f'block_clamp_{od}', h, 'paint_green' if od > 30 else 'plastic_black'); s.put(n, T=T); s.put(n, T=T@mat(rot=(0, 0, 180)))
    s.put(K(f'block_clamp_strap_{od}', lambda: box(4, 2*y+2.6*b, w, (-H-2.2, 0, 0), 1), 'galv'), T=T); tbolts(b, [T@mat((-H-4.4, q*y, 0), (0, -90, 0)) for q in (-1, 1)], 2*H+5+b); return H
def multi(at, along, n, pitch, d, across, to, ov=60):
    """one clamp for n parallel tubes: comb below, comb above, bolts between the tubes, on a flat bar"""
    e = 5; H = d/2+e; w = (n-1)*pitch+d+34; T = fr(at, along, to); 
    if abs(T[:3, 1]@V3(*across)) < .5: raise ValueError('multi: across')
    h = lambda: cut(box(H-.5, w, 24, (.25+(H-.5)/2, 0, 0), 1), *[cyl(d+.3, 90, (0, (i-(n-1)/2)*pitch, -45), n=12) for i in range(n)]); k = K(f'multi_clamp_{n}x{d}_{pitch}', h, 'plastic_black'); s.put(k, T=T); s.put(k, T=T@mat(rot=(0, 0, 180)))
    s.put(K(f'multi_clamp_top_{n}x{d}_{pitch}', lambda: box(3, w, 24, (-H-1.7, 0, 0), .5), 'galv'), T=T); s.put(K(f'multi_clamp_bar_{n}x{d}_{pitch}'+('' if ov == 60 else f'_{ov}'), lambda: box(8, w+ov, 40, (H+4.3, 0, 0), 1), G), T=T)
    js = [-(w/2-8), w/2-8]+([((n//2)-(n-1)/2-.5)*pitch] if n > 3 else []); tbolts(6, [T@mat((-H-3.4, j, 0), (0, -90, 0)) for j in js], 2*H+11.6); return H+8.6
def bracket(at, out, reach, h=None, w=90, wall=None, k='', bolts_=True):
    """cantilever from a wall: foot plate with four bolts, T-section arm, gusset below. `at` on the wall at the height of the arm's top; arm runs `reach` along `out`"""
    h = h or min(320, .55*reach+60); T = fr(at, (0, 0, 1), out)
    def mk(): a = union(box(12, w+70, h+40, (6, 0, -h/2), 2), box(reach, w, 10, (reach/2, 0, -5), 1), xz([(6, -5), (reach-10, -5), (reach-10, -45), (6+.1*reach, -h+6), (6, -h+6)], -5, 5)); return union(a, bead([(13, 7, -14), (13, 7, -h+10)], 6), bead([(13, -7, -14), (13, -7, -h+10)], 6), bead([(20, 7, -12), (reach-14, 7, -12)], 6), bead([(20, -7, -12), (reach-14, -7, -12)], 6))
    s.put(K(f'wall_bracket_{reach:.0f}_{h:.0f}_{w:.0f}{k}', mk, G), T=T); B = [T@mat((12.2, q*(w/2+17), z), (0, 90, 0)) for q in (-1, 1) for z in (-2, -h+2)]
    if wall: wstuds(16, B, 12.6)      # welded to the oil-tight wall, which is not drilled: no hole is asked for
    elif bolts_: bolts(16, B, 40)
def post(x, y, z0, z1, w=120, foot=True, m=G):
    """H-section post on the floor or a deck: base plate with four anchor bolts, gussets, top plate"""
    H = z1-z0
    def mk(): t = 8; return union(box(w, t, H-28, (0, w/2-t/2, H/2)), box(w, t, H-28, (0, -w/2+t/2, H/2)), box(t*.8, w-t, H-28, (0, 0, H/2)), box(w+110, w+110, 16, (0, 0, 8), 2), box(w+20, w+20, 14, (0, 0, H-7), 1), *[xz([(q*w/2, 15), (q*(w/2+48), 15), (q*w/2, 130)], v-4, v+4) for q in (-1, 1) for v in (-w/2+4, w/2-4)], *[yz([(q*w/2, 15), (q*(w/2+48), 15), (q*w/2, 130)], -4, 4) for q in (-1, 1)], bead([(w/2-8, -w/2-3, 18), (-w/2+8, -w/2-3, 18)], 7), bead([(w/2-8, w/2+3, 18), (-w/2+8, w/2+3, 18)], 7))
    s.put(K(f'pipe_post_{w}_{H:.0f}', mk, m), at=(x, y, z0)); wstuds(16, [mat((x+a*(w/2+38), y+b*(w/2+38), z0+16)) for a in (-1, 1) for b in (-1, 1)], 16.3)
def boss_on_slope(z, od, side, L):
    """welded pad between the leaning crankcase wall and an upright flange: from the wall's outer face at height z to x = side*(face+L)"""
    d = od; sl = math.degrees(math.atan((wall_x(424)-wall_x(4770))/(4770-424))); q = d*.5*math.tan(math.radians(sl)); return cut(cyl(d, L+q+4, (-q-4, 0, 0), 'x', n=32), box(400, 900, 900, (-200, 0, 0)).rotate((0, -sl, 0)))
wallo = lambda z: wall_x(z)+33.6                       # outer face of the crankcase side wall, 33 thick (with air of 0.6 mm)
# ================================================================ valves. Local frame: Z along the pipe, X towards the wheel
def yoke_stem(T, H, od, D, wheel, rising=1.0):
    k = f'{od}'; a = .55*od
    g = 6 if od < 60 else 8 if od < 100 else 12; bd = BD(od)
    s.put(K(f'valve_yoke_{k}', lambda: cut(union(cyl(1.55*od, .13*od+6), lathe([(0, .1*od), (.52*od, .1*od), (.45*od, .3*od), (.30*od, .42*od), (.30*od, .62*od), (0, .62*od)], 24), *[hull(box(.13*od+4, .34*od, 4, (q*.42*od, 0, .2*od)), box(.12*od+4, .22*od, 4, (q*.40*od, 0, 1.25*od))) for q in (-1, 1)], box(1.0*od, .3*od, .16*od+4, (0, 0, 1.32*od), 2), cyl(.36*od+8, .30*od, (0, 0, 1.2*od), n=20)), cyl(.17*od+7, 3*od, n=14), *[cyl(bd*1.12, .13*od+12, (.64*od*cos(a), .64*od*sin(a), -3), n=8) for a in ring_a(8)], *[cyl(g*.97, .1*od, (0, q*.27*od, .54*od), n=8) for q in (-1, 1)]), C), T=T@mat((H, 0, 0))@MX)
    s.put(K(f'valve_gland_{k}', lambda: union(hull(cyl(.36*od, .07*od+4, (0, 0, .70*od), n=16), cyl(.12*od+g+2, .07*od+4, (0, .27*od, .70*od), n=10), cyl(.12*od+g+2, .07*od+4, (0, -.27*od, .70*od), n=10)), cyl(.26*od+4, .18*od, (0, 0, .62*od), n=16))-cyl(.17*od+7, od, (0, 0, .5*od), n=14)-cyl(g*1.12, od, (0, .27*od, .5*od), n=8)-cyl(g*1.12, od, (0, -.27*od, .5*od), n=8), 'bronze'), T=T@mat((H, 0, 0))@MX)
    [s.put(K(f'gland_stud_{k}', lambda: union(M.extrude(hexagon(HEX(g)), .8*g), cyl(g*.95, 1.8*g+.21*od+4, (0, 0, -.21*od-4), n=8)), B_), T=T@mat((H+.77*od+4, 0, 0))@MX@mat((0, q*.27*od, 0))) for q in (-1, 1)]
    top = 1.62*od+rising*.32*od; s.put(K(f'valve_stem_{k}_{rising:g}', lambda: thread(.17*od+5, .75*od+rising*.32*od-.0385*D-4.3, 3+.02*od).translate((0, 0, .87*od))+cyl(.17*od+4, .5*od, (0, 0, .4*od), n=14), 'stainless'), T=T@mat((H, 0, 0))@MX)
    s.put(K(f'handwheel_{D:.0f}_{wheel}', lambda: handwheel(D), wheel), T=T@mat((H+top+.02*D, 0, 0))@MX); q = max(8, round(.09*od/2)*2); s.put(K(f'wheel_nut_{q}', lambda: union(M.extrude(hexagon(1.5*q), q*.8), cyl(1.9*q, 3, (0, 0, -2.9), n=14)), B_), T=T@mat((H+top+.02*D+.0585*D+6.85, 0, 0))@MX)
    return H+top
BD = lambda od: 6 if od < 45 else 8 if od < 60 else 10 if od < 100 else 14 if od < 200 else 20      # bonnet studs
def bonnetnuts(T, H, od, n=8):
    d = BD(od); studs(d, [T@mat((H, 0, 0))@MX@q for q in ring(n, .64*od, .13*od+6, 180/n)], .27*od+10+1.4*d); nuts(d, [T@mat((H-.14*od-4, 0, 0))@MX@FLIP@q for q in ring(n, .64*od, 0, 180/n)])
def globe(at, along, od, up, wheel=W, rising=1.0, faces=True):
    """globe valve; at = its middle; returns half its face-to-face length. Joints on both sides are made by the pipes (ends S)"""
    f = F(od); T = fr(at, along, up); L = LG(od); H = .72*od+16
    def mk():
        b = union(hull(sphere(1.42*od), sphere(1.05*od, (-.16*od, 0, .34*od)), sphere(1.05*od, (-.16*od, 0, -.34*od))), cyl(1.10*od, L-2*f['t']+2, (0, 0, -L/2+f['t']-1), n=28), cyl(.86*od, H, (0, 0, 0), 'x', n=28), cyl(1.55*od, .14*od+4, (H-.14*od-4, 0, 0), 'x', n=32), box(1.3*od, .09*od+4, L-2*f['t'], (-.1*od, 0, 0), 2), cyl(.36*od, 1.0*od, (-.93*od, 0, 0), 'x', n=16))
        for q, z in ((0, 1), (180, -1)): b = b+flange(f['od'], od*.4, f['t'], f['pcd'], f['n'], f['d']).rotate((q, 0, 0)).translate((0, 0, z*L/2))
        return cut(b, cyl(.82*od, L+4, (0, 0, -L/2-2), n=28), cyl(.66*od, 2*od, (0, 0, 0), 'x', n=24), *[cyl(1.1*BD(od), 60+od, (0, 0, 0), 'x', n=8).translate((H-od*.3, .64*od*cos(a), .64*od*sin(a))) for a in ring_a(8)])
    s.put(K(f'globe_valve_body_{od}', mk, C), T=T); s.put(K(f'valve_plug_{od}', lambda: cyl(.6*od, .12*od, (.05*od, 0, 0), 'x', n=20)+cyl(.17*od+4, H+.4*od-.06*od, (.06*od, 0, 0), 'x', n=14), 'stainless'), T=T); bonnetnuts(T, H, od); s.put(K(f'valve_drain_plug_{od}', lambda: M.extrude(hexagon(.24*od), .10*od+5), B_), T=T@mat((-.93*od, 0, 0), (0, -90, 0))); yoke_stem(T, H, od, 1.35*od+70, wheel, rising); return L/2
LG = lambda od: round(2.1*od+80)
def gate(at, along, od, up, wheel=W, rising=1.6):
    f = F(od); T = fr(at, along, up); L = LT(od); H = 1.12*od+16
    def mk():
        b = union(cyl(min(1.22*od, f['pcd']-1.95*f['d']-3), L-2*f['t']+2, (0, 0, -L/2+f['t']-1), n=36), hull(box(1.72*od, 1.30*od, .46*od, (.02*od, 0, 0), .12*od)), cyl(1.0*od, H, (0, 0, 0), 'x', n=32), cyl(1.55*od, .14*od+4, (H-.14*od-4, 0, 0), 'x', n=36), *[box(1.62*od, 14, .6*od, (.055*od, q*.45*od, 0), 2) for q in (-1, 0, 1)], *[box(16, 1.34*od, .62*od, (x*od, 0, 0), 2) for x in (-.45, .75)])
        for q, z in ((0, 1), (180, -1)): b = b+flange(f['od'], od*.4, f['t'], f['pcd'], f['n'], f['d']).rotate((q, 0, 0)).translate((0, 0, z*L/2))
        return cut(b, cyl(.9*od, L+4, (0, 0, -L/2-2), n=36), box(1.5*od, od*.96, .26*od, (.75*od, 0, 0)), *[cyl(1.1*BD(od), 60+.4*od, (0, 0, 0), 'x', n=8).translate((H-od*.3, .64*od*cos(a), .64*od*sin(a))) for a in ring_a(8)])
    s.put(K(f'gate_valve_body_{od}', mk, C), T=T); s.put(K(f'gate_wedge_{od}', lambda: cyl(.88*od, .16*od, (.55*od, 0, -.08*od), n=32)+cyl(.17*od+4, H+.4*od-.6*od, (.6*od, 0, 0), 'x', n=14), 'stainless'), T=T); bonnetnuts(T, H, od); s.label(T[:3, 3]+T[:3, 1]*(.65*od+.1)+T[:3, 0]*.1*od, T[:3, 1], 120, 60) if od > 100 else None; yoke_stem(T, H, od, 1.1*od+110, wheel, rising); return L/2
LT = lambda od: round(1.0*od+150)
WAF = lambda od: 74 if od == 89 else round(.13*od+30)      # the long pattern at the covers: the open disc stays inside its body, so the outlet pipe comes off sideways
def butterfly(at, along, od, up, op='gear', side=1, ab=(True, True), opened=70):
    """butterfly valve between two pipe flanges, with their bolts through; op gear or lever. at = middle"""
    f = F(od); w = WAF(od); T = fr(at, along, up); joint(at, along, od, a=ab[0], b=ab[1], wafer=w); r = f['pcd']/2-.62*f['d']; H = f['od']/2+.18*od+20
    s.put(K(f'butterfly_body_{od}', lambda: cut(union(cyl(2*r, w-1, (0, 0, -w/2+.5), n=44), *[cyl(2.1*f['d'], w-1, (f['pcd']/2*cos(a), f['pcd']/2*sin(a), -w/2+.5), n=14) for a in ring_a(f['n'])], cyl(min(w-4, .2*od+22), H, (0, 0, 0), 'x', n=20), cyl(min(w-4, .2*od+22), r+18, (-r-18, 0, 0), 'x', n=20), box(12, .2*od+66, max(w, .2*od+30), (H-6, 0, 0), 1)), cyl(od-2*WALL(od), w+4, (0, 0, -w/2-2), n=40), *[cyl(f['d']*1.1, w+4, (f['pcd']/2*cos(a), f['pcd']/2*sin(a), -w/2-2), n=8) for a in ring_a(f['n'])]), C), T=T)
    s.put(K(f'butterfly_seat_{od}', lambda: tube(od-2*WALL(od)-.4, od-2*WALL(od)-9, w-2, (0, 0, -w/2+1), n=40), 'rubber'), T=T); q = od-2*WALL(od)-10; s.put(K(f'butterfly_disc_{od}', lambda: union(lathe([(0, -.07*od), (.2*od, -.06*od), (q/2-2, -4), (q/2, 0), (q/2-2, 4), (.2*od, .06*od), (0, .07*od)], 40), cyl(.09*od+6, q-.6, (-q/2+.3, 0, 0), 'x', n=12)), 'stainless'), T=T@mat(rot=(opened, 0, 0)))
    T2 = T@mat((H, 0, 0)); b = .2*od+66; tbolts(10, *(([T2@mat((-12, q*(b/2-10), 0), (0, -90, 0)) for q in (-1, 1)], 22) if op == 'gear' else ([T2@mat((5.6, q*(b/2-10), 0), (0, 90, 0)) for q in (-1, 1)], 17)))      # the gear is screwed on from behind, the notch plate from the front
    if op == 'gear':
        g = .30*od+60; k = f'{od}'
        s.put(K(f'gearbox_{k}', lambda: union(hull(box(.55*g, 1.25*g, g, (.276*g, 0, 0), 5), box(.3*g, 1.25*g, .9*g, (.42*g, 0, 0), 5)), cyl(.8*g, .14*g, (.55*g, 0, 0), 'x', n=28, c=2), cyl(.42*g, 1.1*g, (.28*g, .34*g*1, .35*g), 'z', n=20)), C), T=T2@mat(rot=(0 if side > 0 else 180, 0, 0)))
        S2 = T2@mat(rot=(0 if side > 0 else 180, 0, 0)); s.put(K(f'position_pointer_{k}', lambda: union(box(4, .5*g, .1*g, (.71*g, .08*g, 0), 1), cyl(.2*g, 5, (.69*g, 0, 0), 'x', n=16)), 'paint_white'), T=S2); [s.put(K('screw_m6', lambda: capscrew(6), B_), T=S2@mat((.69*g, .33*g*cos(a), .33*g*sin(a)), (0, 90, 0))) for a in (45, 135, 225, 315)]
        D = .55*od+90; s.put(K(f'gear_shaft_{k}', lambda: cyl(.12*g+6, 2*(.2387*g-.65*(.045*D+3)-.1), (.28*g, .34*g, 1.4525*g), 'z', n=14), 'stainless'), T=S2); s.put(K(f'handwheel_{D:.0f}_{W}', lambda: handwheel(D), W), T=S2@mat((.28*g, .34*g, 1.93*g))); s.put(K('wheel_nut_14', lambda: union(M.extrude(hexagon(21), 11.2), cyl(26.6, 3, (0, 0, -2.9), n=14)), B_), T=S2@mat((.28*g, .34*g, 1.93*g+.0585*D+6.85)))
    else:
        L = 170+.9*od; s.put(K(f'notch_plate_{od}', lambda: plate(cut2(circ(0, 0, 150+.2*od), circ(0, 0, 24)), 5).rotate((0, 90, 0)), 'galv'), T=T2@mat((.5, 0, 0))); s.put(K(f'butterfly_lever_{od}', lambda: union(cyl(40, 26, (0, 0, 0), 'x', c=2), hull(box(12, 30, 20, (16, 0, 10)), box(12, 26, 10, (40, 0, .45*L))), hull(box(12, 26, 10, (40, 0, .45*L)), box(12, 26, 10, (40, 0, L-100)))), W), T=T2@mat((6, 0, 0))@mat(rot=(opened+90 if side > 0 else opened-90, 0, 0))); s.put(K('lever_grip', lambda: lathe([(0, 0), (13, 0), (16, 10), (16, 100), (12, 112), (0, 112)], 14), 'plastic_black'), T=T2@mat((6, 0, 0))@mat(rot=(opened+90 if side > 0 else opened-90, 0, 0))@mat((40, 0, L-100+5)))
        s.put(K('lever_nut', lambda: nutt(14), B_), T=T2@mat((32.3, 0, 0))@MX)
    return w/2
def cut2(a, b): return a-b
def cock(at, along, d, up, col=W, opened=False):
    """small ball valve with lever; at = middle; length 3 d + 24"""
    T = fr(at, along, up); L = 3*d+24; s.put(K(f'ball_cock_open_{d}' if opened else f'ball_cock_{d}', lambda: union(M.extrude(hexagon(1.7*d+4), L).translate((0, 0, -L/2)) ^ union(cyl(1.9*d+8, L-2, (0, 0, -L/2+1), n=20), cyl(1.6*d, L, (0, 0, -L/2), n=20)), cyl(2.1*d+4, 1.6*d+4, (0, 0, -.8*d-2), n=20), cyl(.9*d+6, 1.4*d+10, (0, 0, 0), 'x', n=14))-(cyl(d-2*WALL(d), L+4, (0, 0, -L/2-2), n=20) if opened else M()), 'brass'), T=T)
    s.put(K(f'cock_lever_{d}', lambda: union(box(4, 16, 90+2*d, (1.4*d+12, 0, 38+d), 1), box(6, 20, 50, (1.4*d+12, 0, 66+2*d), 2), M.extrude(hexagon(14), 9).rotate((0, 90, 0)).translate((1.4*d+13, 0, 0))), col), T=T); return L/2
def pocket(at, to, L=160, cast=False):
    """thermometer in a welded boss, on a casting in a screwed one"""
    T = fr(at, to); s.put(K('screwed_boss', lambda: lathe([(9, -14), (12, -14), (12, 0), (22, 0), (24, 6), (19, 22), (9, 22)], 18), 'brass') if cast else K('weld_boss', lambda: lathe([(9, -4), (22, -4), (24, 6), (19, 22), (9, 22)], 18), G), T=T); s.thermometer(T[:3, 3]+T[:3, 2]*22, T[:3, 2], L)
def tap(at, to, d=15, face=None, L=120, gauge=100, m='copper', up=90):
    """gauge tapping: boss, cock, pipe with a loop, gauge"""
    T = fr(at, to); t = T[:3, 2]; at = V3(*at); s.put(K('weld_boss', lambda: lathe([(9, -4), (22, -4), (24, 6), (19, 22), (9, 22)], 18), G), T=T); s.put(K(f'tap_nipple', lambda: union(cyl(16, 41, n=12), M.extrude(hexagon(24), 14).translate((0, 0, 20))), 'brass'), T=T@mat((0, 0, 18))); face = V3(*face); c = at+t*(22+36+34); cock(c, t, 14, face, 'paint_red')
    if t[2] < .9:
        q0 = c+t*33; q1 = q0+t*70; q2 = q1+V3(0, 0, up); n_ = f'gauge_siphon_side_{up}_'+'_'.join(f'{round(v*10)}' for v in s.stack[-1][:3, :3]@t).replace('-', 'm'); s.put(K(n_, lambda: sweep([(0, 0, 0), tuple(q1-q0), tuple(q2-q0)], 12, 30, n=10), 'copper'), at=q0); f_ = face/np.linalg.norm(face); s.gauge(q2+V3(0, 0, .8*gauge)-f_*.15*gauge, face, gauge); return
    s.put(K('gauge_siphon', lambda: sweep([(0, 0, 0), (0, 0, 30)]+[(9*a/360, 30*sin(a), 60-30*cos(a)) for a in range(20, 360, 20)]+[(9, 0, 34), (9, 0, 129.8)], 12, 0, n=10), 'copper'), T=fr(c+t*33, t, face)); p = (fr(c+t*33, t, face)@np.r_[9, 0, 130, 1.])[:3]; f_ = face/np.linalg.norm(face); s.gauge(p+V3(0, 0, .8*gauge)-f_*.15*gauge, face, gauge)
# ================================================================ tubes in ranks
def offs(P, U):
    """vertex offsets for one unit of rank width; U = rank direction on each length"""
    D = [(b-a)/np.linalg.norm(b-a) for a, b in zip(P, P[1:])]; O = [V3(*U[0])]
    for i in range(1, len(P)-1):
        A = np.vstack([np.eye(3)-np.outer(D[i-1], D[i-1]), np.eye(3)-np.outer(D[i], D[i])]); O.append(np.linalg.lstsq(A, np.r_[V3(*U[i-1]), V3(*U[i])], rcond=None)[0])
    return O+[V3(*U[-1])]
def rank(name, pts, U, n, pitch, d, r=None, m='copper', to=None, every=0):
    """n parallel tubes along pts, stacked along U (one vector, or one per length), same bend radius. A multi clamp every so many mm, with `to` per length"""
    P = [V3(*p) for p in pts]; U = [V3(*u) for u in (U if hasattr(U[0], '__len__') else [U]*(len(P)-1))]; O = offs(P, U); r = r or 4*d
    for i in range(n): q = (i-(n-1)/2)*pitch; s.put(K(f'{name}_{i+1}', lambda: sweep([p+o*q for p, o in zip(P, O)], d, r, 0, 8 if d < 16 else 12), m))
    hs = []
    if every and to is not None:
        to = to if to[0] is None or hasattr(to[0], '__len__') else [to]*(len(P)-1)
        for a, b, u, t in zip(P, P[1:], U, to):
            L = np.linalg.norm(b-a); k = (b-a)/L; e = r+90 if L > 2.2*r+260 else L/2; N = max(1, int(math.ceil((L-2*e)/every))+1) if L > 2.2*r+260 else 1
            if t is None or L < 1.6*r+40: continue
            for j in range(N): z = e+(L-2*e)*j/(N-1) if N > 1 else L/2; multi(a+k*z, k, n, pitch, d, u, t); hs.append((a+k*z, k, u, t))
    return hs
def tee_small(at, along, d, out=None): s.put(K(f'compression_tee_{d}', lambda: union(cyl(1.5*d, 4*d, (0, 0, -2*d), n=12), cyl(1.5*d, 2*d, (0, 0, 0), 'x', n=12), *[M.extrude(hexagon(2*d), .9*d).translate((0, 0, z)) for z in (-2.1*d, 1.2*d)], M.extrude(hexagon(2*d), .9*d).rotate((0, 90, 0)).translate((1.2*d, 0, 0)))-cyl(d+.3, 6*d, (0, 0, -3*d), n=12), 'brass'), T=fr(at, along, out))
def tundish(at, od=48, h=110):
    """open funnel over a drain pipe; its foot at `at`"""
    s.put(K(f'tun_dish_{od}', lambda: lathe([(od/2-3, 0), (od/2, 0), (od/2, 20), (od*1.25, 20+h*.6), (od*1.25, h), (od*1.25+4, h), (od*1.25+4, h+4), (od*1.25-3, h+4), (od*1.25-3, 20+h*.62), (od/2-3, 22)], 28), G), at=at)
PT = ports(with_='pipes')
def Q(sub, name, *dflt):
    """the neighbour's declared faces: [(at, to)]; until he has written his file, the places of the layout"""
    q = [(V3(*x['at']), V3(*x['to'])) for x in PT if x['sub'] == sub and x['name'] == name]; return q or [(V3(*a), V3(*b)) for a, b in dflt]
def coupling(d, at, to):
    """straight screwed coupling over the ends of two pipes"""
    k = K(f'pipe_coupling_{d}', lambda: union(M.extrude(hexagon(1.65*d+4), .7*d+8).translate((0, 0, -.35*d-4)), M.extrude(hexagon(1.5*d+4), .5*d+6).translate((0, 0, .35*d+5)), M.extrude(hexagon(1.5*d+4), .5*d+6).translate((0, 0, -.85*d-11)), cyl(1.3*d, 2*d+20, (0, 0, -d-10), n=20))-cyl(d+.4, 3*d+40, (0, 0, -1.5*d-20), n=20), B_); s.put(k, T=fr(at, to))
for d_ in (100,): K(f'gauge_stem_{d_}', lambda: union(cyl(.14*d_, .295*d_), M.extrude(hexagon(.22*d_), .16*d_).translate((0, 0, .1*d_))), 'brass')      # the kit's stem, ending under the case instead of in it
def plabel(c, along, od, face, w=140, h=70, roll=0, off=0):
    """data plate lying on a pipe: c a point on the pipe's axis, face the direction it looks"""
    a = V3(*along); a /= np.linalg.norm(a); f_ = V3(*face); f_ = f_-a*(f_@a); f_ /= np.linalg.norm(f_); s.label(V3(*c)+f_*(od/2+off+.1), f_, w, h, roll)
NODRILL = ['u_bolt_*', '*_cap_[0-9]*', '*_main_*', '*_drop*_[a-d]', 'weldneck*', '*_pipe', '*_pipe_[a-z]', '*_tube_[0-9]*', 'valve_*_oil_[ab]*', 'valve_spring_air*', 'handwheel*']
def ranked(name, pts, U, spec, r=None):
    """parallel tubes of different bore and metal: spec = [(offset, d, material), ...]; the bend radius is common"""
    P = [V3(*p) for p in pts]; U = [V3(*u) for u in (U if hasattr(U[0], '__len__') else [U]*(len(P)-1))]; O = offs(P, U)
    for i, (q, d, m) in enumerate(spec): s.put(K(f'{name}_{i+1}', lambda: sweep([p+o*q for p, o in zip(P, O)], d, r or 4*d, 0, 8 if d < 13 else 10 if d < 17 else 12), m))
def comb(at, along, spec, across, to, key, edge=13):
    """split clamp for such a rank; tubes sit on one level; returns the distance to its seat"""
    dm = max(q[1] for q in spec); H = dm/2+5; a, b = spec[0][0]-spec[0][1]/2-edge, spec[-1][0]+spec[-1][1]/2+edge; w, c = b-a, (a+b)/2; T = fr(at, along, to); sg = 1 if T[:3, 1]@V3(*across) > 0 else -1; T = T if sg > 0 else T@mat(rot=(0, 0, 0)); h = lambda e: cut(box(H-.5, w, 24, (e*(.25+(H-.5)/2), sg*c, 0), 1), *[cyl(d+.3, 90, (0, sg*q, -45), n=12) for q, d, m in spec])
    for e in (1, -1): s.put(K(f'tube_comb_{key}_{"seat" if e > 0 else "top"}_{sg}', lambda: h(e), 'plastic_black'), T=T)
    s.put(K(f'tube_comb_strap_{key}_{sg}', lambda: box(3, w, 24, (-H-1.7, sg*c, 0), .5), 'galv'), T=T); s.put(K(f'tube_comb_bar_{key}_{sg}', lambda: box(8, w, 36, (H+4.3, sg*c, 0), 1), G), T=T); tbolts(6, [T@mat((-H-3.4, sg*j, 0), (0, -90, 0)) for j in (a+6, b-6)], 2*H+11.6); return H+8.6
# >>> PLACE
SL = math.degrees(math.atan((wall_x(424)-wall_x(4770))/(4770-424))); TS = math.tan(math.radians(SL))
PB = [y+(230 if y != PLANES[7] else 255) for y in PLANES[:-1]]+[PLANES[-1]-230]      # the gallery's beams over the fuel side: underside Z 6708 above, a slope at Z 3500..3550 below
MK = {e['id'][5:]: e['value'] for e in json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'maker.json')))['entries'] if e['id'].startswith('pipe.') and 'facing' in e['value']}      # the maker's connections: place, facing, bore, flange; the one source
ODN = {20: 25, 12: 15, 25: 34, 32: 42, 40: 48, 50: 60, 65: 76, 80: 89, 100: 114, 125: 140, 150: 168, 200: 219, 300: 324, 350: 356, 450: 457, 600: 610}
SHAPES = {}
def shaped(key, sig):
    """one name for one shape: the same name again only for the same shape, else _b, _c, ..."""
    L = SHAPES.setdefault(key, [])
    if sig not in L: L.append(sig)
    i = L.index(sig); return key if i == 0 else f'{key}_{chr(97+i)}' if i < 26 else f'{key}_{i}'
BORES = []      # (point, direction, diameter, length, number of the branch in s.I): what is taken out of the wall of a main where a branch leaves it, so that it flows
ALARM = {p['name'][6:]: p for p in PT if p['sub'] == 'wiring' and p['name'].startswith('alarm_') and p['with_'] == 'pipes'}; MINE = {}
def alarm(tag, at, to):
    """the hole of one of the maker's alarm sensors where my pipe has room for it; wiring follows my port"""
    MINE[tag] = (V3(*at), V3(*to)/np.linalg.norm(to)); s.port(tag, tuple(at), tuple(to), 'wiring', {True: 20, False: 8}[tag.startswith('LS')] if not tag.startswith('TE') else 14.5, 'hole for the boss of the maker\'s sensor '+tag)
BENDS = []; RES = lambda od: 14 if od < 30 else 32 if od < 45 else 40 if od < 50 else 12      # straight length kept at each end, so that no bend starts in a union, socket, flange or weld
def bent(key, q, od, r, at, cuts):
    """centre line with round corners. Every bend has the radius of a long elbow (1.5 times the nominal bore; small tube 1.5 times the outside) or more where the legs leave room: at an end the bend may use the whole leg up to the weld, between two bends the leg is shared. What stays under that is noted in BENDS, except a corner inside the main that the pipe is welded to"""
    el = 1.5*{48: 40, 60: 50, 76: 65, 89: 80, 114: 100, 139: 125, 168: 150, 219: 200, 273: 250, 324: 300, 356: 350}.get(int(od), od); r = max(r or 0, el); q = [V3(*p) for p in q]; n = len(q); W = []; A = []
    for a, p, c in zip(q, q[1:], q[2:]): u, v = a-p, c-p; w = math.acos(max(-1, min(1, float(u@v)/np.linalg.norm(u)/np.linalg.norm(v)))); W.append(w); A.append(0 if math.pi-w < .02 else r/math.tan(w/2))
    L = [float(np.linalg.norm(b_-a_)) for a_, b_ in zip(q, q[1:])]; L_ = list(L); L[0] -= min(RES(od), .6*L[0]); L[-1] -= min(RES(od), .6*L[-1]); mi = [0]+[0 if not a else el/math.tan(w/2) for a, w in zip(A, W)]+[0]; T_ = [0]+A+[0]
    for k in range(n-1):                                # both bends of a leg first get what 1.5 asks for, then share the rest
        have = .995*L[k]
        if T_[k]+T_[k+1] > have:
            a, c = min(mi[k], T_[k]), min(mi[k+1], T_[k+1]); f = (have-a-c)/max(1e-9, T_[k]+T_[k+1]-a-c)
            if f >= 0: T_[k], T_[k+1] = a+f*(T_[k]-a), c+f*(T_[k+1]-c)
            else: T_[k], T_[k+1] = a*have/max(1e-9, a+c), c*have/max(1e-9, a+c)
    o = [q[0]]
    for k in range(1, n-1):
        w = W[k-1]; b_ = q[k]; t = T_[k]; u = (q[k-1]-b_)/L_[k-1]; v = (q[k+1]-b_)/L_[k]
        if t <= 0: o.append(b_); continue
        e = t*math.tan(w/2); inside = any(np.linalg.norm(np.cross(V3(*d), at+b_-V3(*c)))/np.linalg.norm(d) < D/2 for c, d, D in cuts)
        if e < el-.5 and not inside: BENDS.append((round(e/od, 2), key, od, round(math.degrees(math.pi-w)), tuple(int(x) for x in at+b_), round(L[k-1]), round(L[k])))
        m_ = (u+v)/np.linalg.norm(u+v); ce = b_+m_*(e/math.sin(w/2)); s0, s1 = b_+u*t-ce, b_+v*t-ce; g = math.pi-w; K_ = max(3, int(g/.20)); o += [ce+(math.sin((1-i/K_)*g)*s0+math.sin(i/K_*g)*s1)/math.sin(g) for i in range(K_+1)]
    o.append(q[-1]); f = [o[0]]
    for p in o[1:]:
        if np.linalg.norm(p-f[-1]) > .01: f.append(p)
    return f
def pipe(key, pts, od, ends='NN', r=None, m=G, cuts=(), n=None):
    """like run, in the engine's frame, but the shape is named by itself; cuts: (point, direction, diameter) of a main that the end is fitted to"""
    P = [V3(*p) for p in pts]; D0 = P[1]-P[0]; D0 /= np.linalg.norm(D0); D1 = P[-1]-P[-2]; D1 /= np.linalg.norm(D1); h = HN(od) if od in FT else 0; Q0, Q1 = P[0].copy(), P[-1].copy()
    if ends[0] not in 'NM': P[0] = P[0]+D0*(h+1.5)
    if ends[1] not in 'NM': P[-1] = P[-1]-D1*(h+1.5)
    o = P[0].copy(); sig = (od, r, m, tuple(tuple(np.round(p-o, 1)) for p in P), tuple((tuple(np.round(V3(*c)-o, 1)), tuple(d), D) for c, d, D in cuts)); w = WALL(od); q = [p-o for p in P]; q = bent(key, q, od, r, o, cuts)
    def mk():
        b = sweep(q, od, 0, od-2*w if od > 20 else od-3 if od >= 10 else 0, n or (10 if od < 16 else 14 if od < 30 else 20 if od < 80 else 28 if od < 200 else 40))
        return cut(b, *[cyl(D+.6, 2400, n=60).transform((fr(V3(*c)-o, d)@mat((0, 0, -1200)))[:3]) for c, d, D in cuts]) if cuts else b
    s.put(K(shaped(key, sig), mk, m), at=tuple(o)); W_ = s.stack[-1]
    for c, d, D in cuts:                                # the branch opens into the main: its bore goes on through the main's wall
        d = V3(*d)/np.linalg.norm(d); off = lambda p: float(np.linalg.norm(np.cross(p-V3(*c), d))); e, g = (P[0], D0) if off(P[0]) <= off(P[-1]) else (P[-1], -D1); a = e if off(e) < D/2-14 else e-g*30
        BORES.append((W_@mat(tuple(a)), W_[:3, :3]@g, od-2*w if od > 20 else od-3, .9*D+40 if od > 30 else D/2+14, len(s.I)-1))
    for e, p, d in ((ends[0], Q0, -D0), (ends[1], Q1, D1)):
        end(p, d, od, e)
        if e == 'P': joint(p, d, od)
        if e == 'S': joint(p, d, od, b=False)
        if e == 'T': joint(p, d, od, b=False, tapped=16)
        if e == 'B': joint(p, d, od, blind=True)
        if e == 'W': flangeon(V3(*p)-d*1.5, d, od)
    return P
def line(name, p0, p1, od, js=(), m=G, ends='NN'):
    """straight main from p0 to p1, any fall, with flange pairs at the Ys in js"""
    p0, p1 = V3(*p0), V3(*p1); D = p1-p0; h = HN(od)+1.5; at = lambda y: p0+D*(y-p0[1])/D[1]; Y = [p0[1]]+sorted((j for j in js if min(p0[1], p1[1])+300 < j < max(p0[1], p1[1])-300), reverse=bool(D[1] < 0))+[p1[1]]; u = D/np.linalg.norm(D)
    for a, b in zip(Y, Y[1:]):
        A = at(a)+u*(h if a != Y[0] else 0); B = at(b)-u*(h if b != Y[-1] else 0); L = round(float(np.linalg.norm(B-A)), 1); s.put(K(shaped(f'{name}_{L:.0f}', (L, od, m)), lambda: tube(od, od-2*WALL(od), L, n=44 if od > 200 else 32 if od > 80 else 20), m), T=fr(A, u))
    for j in Y[1:-1]: joint(at(j), u, od)
    for p, d, e in ((p0, -u, ends[0]), (p1, u, ends[1])):
        end(p, d, od, e)
        if e == 'B': joint(p+d*h, d, od, blind=True)
        if e == 'P': joint(p+d*h, d, od)
    return at
def saddleweld(p, axis, OD, d, out, w=6):
    """weld bead where a branch of diameter d leaves a main of diameter OD at p on its axis, going along out"""
    T = fr(p, axis, out); R = OD/2; k = d/2
    s.put(K(f'branch_weld_{round(OD)}_{round(d)}', lambda: sweep([(math.sqrt(max(R*R-(k*sin(a))**2, 0)), k*sin(a), k*cos(a)) for a in range(0, 361, 20)], w, 0, n=6), G), T=T)
OB = [y+(610 if y < 0 else 580 if y == 11830 else 130 if y == 20230 else 330) for y in PLANES if y not in (10920, 23590)]+[10250]      # brackets of the oil main, clear of its branches
def lerp(p, q, y): p, q = V3(*p), V3(*q); return tuple(p+(q-p)*(y-p[1])/(q[1]-p[1]))
def conn(nr, what, od=None, t=None, mate=True, lab=True):
    """one of the maker's connections: flange of his size with his face at his place, gasket, blank mating flange, bolts. Returns the point where our pipe begins, and the facing"""
    v = MK[nr]; at, to = V3(*v['at']), V3(*v['facing']); to = to/np.linalg.norm(to); od = od or ODN[v['dn']]; s.port('conn_'+nr, tuple(at), tuple(to), 'hall', od, what)
    if isinstance(v['flange'], str):                   # a screwed valve ends the pipe
        d = od; T = fr(at-to*98, to, (0, 0, 1))        # the maker gives a tube end behind a valve; ours is capped until the ship's pipe is there
        s.put(K(f'end_valve_{d}', lambda: cut(union(M.extrude(hexagon(1.6*d+6), 26).translate((0, 0, -24)), cyl(1.5*d+8, 60, (0, 0, -20), n=20), M.extrude(hexagon(1.6*d+6), 31).translate((0, 0, 39)), cyl(.9*d+6, 1.4*d+16, (0, 0, 10), 'x', n=14)), cyl(d-4, 200, (0, 0, -100), n=16), cyl(d+.4, 40, (0, 0, -63), n=16), cyl(d+.4, 40, (0, 0, 52), n=16)), 'brass'), T=T)
        s.put(K(f'end_valve_lever_{d}', lambda: union(box(4, 16, 90, (1.4*d+18, 0, 45), 1), box(6, 20, 50, (1.4*d+18, 0, 70), 2), M.extrude(hexagon(14), 9).rotate((0, 90, 0)).translate((1.4*d+19, 0, 10))), 'paint_red'), T=T)
        s.put(K(f'connection_tube_{d}', lambda: tube(d, d-(3 if d < 20 else 4), 45.8, (0, 0, 52.2), n=28), 'steel'), T=T); s.put(K(f'end_valve_cap_{d}', lambda: M.extrude(hexagon(1.6*d+6), 24).translate((0, 0, -16))-cyl(d+.4, 30, (0, 0, -29.8), n=24), 'brass'), T=fr(at, to)) if mate else None
        end(at, to, od, 'cap'); return at-to*(98+23.4), to
    O, pc, n, hole = v['flange']; hole = int(hole[1:])*1.1 if isinstance(hole, str) else hole; bd = max(q for q in (10, 12, 14, 16, 20, 22, 24, 27, 30) if q < hole); t = t or max(12, round(.028*O+8)); w = WALL(od); h = t+14+.06*od+min(20, .1*O*.5); q = pc/2-.95*bd-1; T = fr(at, to); R = rg(n, pc/2)
    def nk(): hub = min(od/2+.05*od+4, pc/2-1.1*bd); return cut(lathe([(od/2-w, 0), (q, 0), (q, -2), (O/2-1.5, -2), (O/2, -3.5), (O/2, -t+1.5), (O/2-1.5, -t), (hub, -t), (od/2, -h), (od/2-w, -h)], 56), [cyl(hole, t+4, (pc/2*cos(a), pc/2*sin(a), -t-2), n=10) for a in ring_a(n)])
    s.put(K(f'connection_flange_{v["dn"]}_{O}'+(f'_{t}' if mate == 'ship' else ''), nk, G), T=T); s.put(K(f'flange_weld_{od}', lambda: wring(od), G), T=T@mat((0, 0, -h)))
    if mate == 'ship': bolts(bd, [T@mat((0, 0, t+.7))@r for r in R], 2*t+.7+1.35*bd); nuts(bd, [T@mat((0, 0, -t))@FLIP@r for r in R])      # the ship's own flange and gasket are bolted on already
    elif mate:
        s.put(K(f'connection_gasket_{v["dn"]}_{O}', lambda: tube(2*q-1, od-2*w, 2.6, (0, 0, .2)), 'gasket'), T=T); s.put(K(f'connection_blank_{v["dn"]}_{O}', lambda: cut(lathe([(0, 0), (q, 0), (q, 2), (O/2, 2), (O/2, t), (O/2-2, t+2), (0, t+2)], 56), [cyl(hole, t+6, (pc/2*cos(a), pc/2*sin(a), -2), n=10) for a in ring_a(n)]), 'steel'), T=T@mat((0, 0, 3)))
        bolts(bd, [T@mat((0, 0, t+5))@r for r in R], 2*t+5+1.35*bd); nuts(bd, [T@mat((0, 0, -t))@FLIP@r for r in R])
    end(at, to, od, 'conn'); plabel(at-to*(h+90), to, od, (0, 0, 1) if abs(to[2]) < .5 else (1, 0, 0), round(min(120, 1.4*od)), 40) if od > 60 and lab else None
    return at-to*h, to
def hanger(p, along, od, zb, slope=0., dy=0, k='', ox=0, b=52):
    """pipe under a beam along X: a plate bolted to the beam's lower flange at height zb over the pipe, a web, a seat plate, the U-bolt from below. slope: rise of the beam's underside with X; dy: the pipe's clamp stands so far off the beam's middle"""
    x, y, z = p; H = od/2+max(6, .05*od); z0 = z+H+.4; h = zb-.4-z0; d = 12 if od > 60 else 10; ex = abs(V3(*along)[1]) > .7; sx, sy = 2*(od/2+2.6*d+5), 44+.12*od; f = lambda X: h+slope*X
    ubolt(p, along, od, (0, 0, 1))
    if h < 12: return                                  # the saddle sits on the beam itself
    n = shaped(f'pipe_hanger_{round(od)}{k}', (round(h, 1), round(slope, 3), ex, dy, ox, b)); lx, ly = (sx, sy) if ex else (sy, sx)
    s.put(K(n, lambda: union(box(lx, ly, 8, (0, 0, 4), 1), xz([(ox-b, f(ox-b)-9), (ox+b, f(ox+b)-9), (ox+b, f(ox+b)), (ox-b, f(ox-b))], -30 if dy == 56 else -23, 23), *([hull(box(8, min(ly, 46)-4, 1, (0, 0, 7.5)), box(8, 40, 1, (0, 0, f(0)-9)))] if h > 24 and not ox else [xz([(ox+b-14, 7), (ox+b-4, 7), (ox+b-4, h-8), (ox+b-14, h-8)], -23, 23)] if ox else [])), G), at=(x, y, z0))
    nn = V3(-slope, 0, 1); nn /= np.linalg.norm(nn); B = [fr(V3(x+ox+q*(b-16), y-(21 if dy == 56 else 0), z0+f(ox+q*(b-16))-9)-nn*.3, -nn) for q in (-1, 1)]; wstuds(d, B, 9.7)      # welded under the beam, whose flange is not drilled
def deckhole(nm, x, y, z, od, plate=True):
    if plate: collar(x, y, od, z)
    s.port(f'deck_hole_{nm}_{z}', (x, y, z), (0, 0, 1), 'gallery', round(od+26), 'round hole for the collar of this pipe')
def collar(x, y, od, z): o = round(od); s.put(K(f'deck_collar_{o}', lambda: union(tube(o+22, o+12, 130, (0, 0, -60), n=32), tube(o+56, o+13, 5, (0, 0, 0), n=32)), G), at=(x, y, z+.6))
def stool(p, along, od, z0, w=None, bolts_=True, k='', x0=0.):
    """pipe on a seat at z0: base plate, web, top plate, U-bolt; x0 shifts the foot"""
    x, y, z = p; H = od/2+max(6, .05*od); h = z-H-.4-z0-.3; w = w or od+60; ex = abs(V3(*along)[1]) > .7; n = shaped(f'pipe_stool_{round(od)}{k}', (round(h, 1), w, ex, round(x0))); d = 10 if od < 80 else 12 if od < 200 else 16
    s.put(K(n, lambda: union(box(w+60, 90, 10, (x0, 0, 5), 1), hull(box(w-10, 8, 1, (x0, 0, 9.5)), box(w-10, 8, 1, (0, 0, h-8))), box(w, 80, 10, (0, 0, h-5), 1), *[hull(box(8, 70, 1, (q*w*.3+x0, 0, 9.5)), box(8, 70, 1, (q*w*.3, 0, h-9))) for q in (-1, 1)]), G), at=(x, y, z0+.3), rot=(0, 0, 0 if ex else 90)); ubolt(p, along, od, (0, 0, -1))
    if bolts_: wstuds(d, [mat((x, y, z0+10.4))@mat(rot=(0, 0, 0 if ex else 90))@mat((x0+q*(w/2+16), v, 0)) for q in (-1, 1) for v in (-28, 28)], 10.2)
def slope_bracket(z, y, side, reach, h=None, w=90):
    """cantilever from the leaning crankcase wall: foot plate lying on the slope, T arm at height z reaching `reach`, gusset below"""
    h = h or min(330, .5*reach+80)
    def mk():
        f = lambda zz: -zz*TS; ft = xz([(f(20), 20), (f(20)+12, 20), (f(-h-20)+12, -h-20), (f(-h-20), -h-20)], -(w+70)/2, (w+70)/2)
        a = union(ft, box(reach-6, w, 10, ((reach+6)/2, 0, -5), 1), xz([(8, -4), (reach-10, -4), (reach-10, -45), (f(-h)+.12*reach, -h+6), (f(-h)+8, -h+6)], -5, 5), box(8, w, 60, (reach-4, 0, -30), 1))
        return union(a, *[bead([(18, q*8, -13), (reach-14, q*8, -13)], 7) for q in (-1, 1)], *[bead([(f(-14)+15, q*8, -14), (f(-h)+15, q*8, -h+10)], 7) for q in (-1, 1)])
    T = mat((side*wallo(z), y, z), (0, 0, 0 if side > 0 else 180)); s.put(K(shaped(f'sloped_bracket_{reach:.0f}_{h:.0f}_{w}', (reach, h, w)), mk, G), T=T)
    B = [T@fr((-zz*TS+12.5, q*(w/2+18), zz), (cos(SL), 0, sin(SL))) for q in (-1, 1) for zz in (2, -h+2)]; wstuds(16, B, 12.6)      # welded to the oil-tight wall, which is not drilled: no hole is asked for
JY = [PLANES[k] for k in (1, 3, 5, 7, 9, 11, 13)]; NP = [y for y in PLANES if y not in JY]
def cy(i): return s.frame(at=(0, 0, 0), cyl=i+1)
W_BOSS = K('weld_boss', lambda: lathe([(9, -4), (22, -4), (24, 6), (19, 22), (9, 22)], 18), G); U18 = K('straight_union_18', lambda: union(M.extrude(hexagon(23.6), 40).translate((0, 0, -20)), cyl(22, 60, (0, 0, -30), n=14))-cyl(18.3, 80, (0, 0, -40), n=14), B_); TU12 = K('tube_union_12', lambda: union(M.extrude(hexagon(20), 14), M.extrude(hexagon(18), 11).translate((0, 0, 15)), cyl(16, 26, n=12))-cyl(12.3, 40, (0, 0, 5), n=12)-cyl(9, 20, (0, 0, -5), n=12), 'brass')
# ---------------------------------------------------------------- system oil
XH = (-1400, 4640, 168)                                # crosshead oil along the FUEL side, because the oil levers and the frame's inlets are there: one crossing at the free end instead of fourteen through the crankcase. The layout still has it at (1860, 2780)
def zone_oil():
    """system oil: from the maker's connection 24 at the free end down to the main over the doors of the exhaust side; a feed without a valve into every main bearing, a branch to every guide; servo oil round the free end to the supply unit"""
    x, z, od = MAINS['lube_main']; a, u = conn('24', 'system oil in, from the ship\'s pumps, coolers and filters'); pipe('system_oil_inlet', [a, (2000, -1465, a[2]), (2230, -1465, z), (2230, -1024, z)], od, 'NP', r=350); M_ = (V3(2000, -1465, a[2])+V3(2230, -1465, z))/2; e_ = V3(2230, -1465, z)-V3(2000, -1465, a[2]); e_ /= np.linalg.norm(e_); n_ = np.cross(e_, (0, 1, 0)); n_ *= np.sign(n_[0]); alarm('PT2001A', M_-e_*60+V3(0, -od/2, 0), (0, -1, 0)); alarm('PS2002S', M_+e_*60+V3(0, -od/2, 0), (0, -1, 0)); alarm('TE2011A', M_+n_*od/2, n_); h = HN(od)+1.5
    YE = 24190; at = line('lube_oil_main', (x, -1024+h, z), (x, YE, z), od, [y-420 for y in JY[0:]]); joint((x, YE+h, z), (0, 1, 0), od, blind=105)
    mark((x, 200, z), (0, 1, 0), od, (1, 0, .3)); [mark((x, y-20, z), (0, 1, 0), od, (1, 0, .3)) for y in CYL[1::2]]; [plabel((x, y+180, z), (0, 1, 0), od, (1, 0, .36), 160, 70) for y in CYL[1::2]]
    for p in OB: slope_bracket(z-od/2-.05*od-.6, p, 1, 830, 290); ubolt((x, p, z), (0, 1, 0), od, (0, 0, -1))
    for a, u in Q('bedplate', 'bearing_oil_inlet', *[((x, y, 2502), (0, 0, 1)) for y in PLANES]):
        joint(a+u*1.5, u, 114, a=False); end(a, -u, 114, 'S'); z0 = a[2]+3+HN(114); s.put(K('bearing_oil_nozzle', lambda: cut(tube(114, 105, z-z0, n=32), cyl(od+.6, 400, (0, -200, z-z0), 'y', n=60)), G), at=(x, a[1], z0)); saddleweld((x, a[1], z), (0, 1, 0), od, 114, (0, 0, -1), 8)
        if abs(a[1]+840) < 5: alarm('PT2711A', (x+57, a[1], (z0+z-math.sqrt(od*od/4-57*57))/2), (1, 0, 0)); ALARM['PT2711A'] = dict(od=8)
    for a, u in Q('frame', 'frame_oil_inlet', *[((1913, y, 1060), (.979, 0, .203)) for y in PLANES]):      # guides
        q = 240 if round(a[1]) in (-840, 11830) else -240; y = a[1]; b = a+u*2
        pipe('guide_oil_pipe_up', [(x, y+q, z-200.3), (x, y+q, 1800)], 89, 'NP'); BORES.append((s.stack[-1]@mat((x, y+q, z-od/2+16)), V3(0, 0, -1), 80, 40, -1)); s.put(K('riser_saddle', lambda: cut(cyl(120, 60, (0, 0, -200), n=32), cyl(od+.6, 400, (0, -200, 0), 'y', n=60), cyl(82, 300, (0, 0, -260), n=24)), G), at=(x, y+q, z))
        pipe('guide_oil_pipe', [(x, y+q, 1800), (x, y+q, 1120), (2050, y, b[2]+28), b], 89, 'PN', r=100); s.put(K('pad_weld_89', lambda: wring(89, 7), G), T=fr(a+u*7, u)); end(a, -u, 89, 'weld'); mark((x, y+q, 1500), (0, 0, -1), 89, (1, 0, 0))
    # the end of the main: main bearing 1, and across the driving end wall the thrust bearing
    b, bu = Q('bedplate', 'bearing_1_oil_in', ((2261, 24500, -400), (1, 0, 0)))[0]; y0 = YE+2*HN(od)+3-FT[od][2]+2; end(b, -bu, 114, 'S')
    yf_ = YE+HN(od)+3+F(od)['t']+2.2; s.put(K('pipe_weld_114', lambda: wring(114), G), T=fr((x, yf_+4.6, z), (0, 1, 0))); pipe('bearing_1_oil_stub', [(x, yf_, z), (x, b[1], z), (2440, b[1], z-160), (2440, b[1], 2300)], 114, 'NP', r=120); pipe('bearing_1_oil_pipe', [(2440, b[1], 2300), (2440, b[1], 1000)], 114, 'PP'); pipe('bearing_1_oil_pipe_low', [(2440, b[1], 1000), (2440, b[1], b[2]), b+bu*1.5], 114, 'PS', r=110)
    a, u = Q('bedplate', 'thrust_oil_in', ((-2266, 24226, -700), (-1, 0, 0)))[0]; end(a, -u, 76, 'S'); yc = 24060
    pipe('thrust_oil_pipe_a', [(x, yc, z+od/2-.5), (x, yc, 3080), (0, yc, 3080)], 76, 'NP', cuts=[((x, yc, z), (0, 1, 0), od)]); s.put(K('pipe_weld_76', lambda: wring(76), G), T=mat((x, yc, z+od/2+1))); pipe('thrust_oil_pipe_b', [(0, yc, 3080), (-2420, yc, 3080), (-2420, yc, 1200)], 76, 'PP', r=95); pipe('thrust_oil_pipe_c', [(-2420, yc, 1200), (-2420, yc, 200), (-2420, a[1], -40), (-2420, a[1], a[2]), a+u*1.5], 76, 'PS', r=95); mark((800, yc, 3080), (-1, 0, 0), 76, (0, 1, 0))
    # servo oil: the only other consumer on the far side of the engine; under the maker's leakage pipes, over the casing of the free end
    a, u = Q('fuel', 'servo_oil_in', ((-2255, 7248, 3220), (0, 0, -1)))[0]; d = 219; X = 1965; zc, yc = 2135, -1230; xf = -1700; zf = 3000
    pipe('servo_oil_take_off', [(x, -420, z-od/2+30), (x, -420, 2335), (X, -560, zc), (X, yc, zc), (1500, yc, zc)], d, 'NP', cuts=[((x, -420, z), (0, 1, 0), od)]); saddleweld((x, -420, z), (0, 1, 0), od, d, (0, 0, -1), 8)
    pipe('servo_oil_crossing', [(1500, yc, zc), (xf, yc, zc), (xf, yc, zf), (xf, -700, zf)], d, 'PP', r=240); line('servo_oil_main', (xf, -700+HN(d)+1.5, zf), (xf, 6200-HN(d)-1.5, zf), d, [2650]); pipe('servo_oil_riser', [(xf, 6200, zf), (xf, 6620, zf), (a[0], a[1], a[2]-337), a+u*1.5], d, 'PN', r=165); s.put(K('pipe_weld_219', lambda: wring(219, 8), G), T=fr(a+u*8, u)); end(a, -u, 219, 'weld')
    for X_ in (-1100, 1100): bracket((X_, -1030.4, zc-od*0-d/2-11.5), (0, -1, 0), 330, h=110, wall='frame'); ubolt((X_, yc, zc), (1, 0, 0), d, (0, 0, -1))
    for y in [p+(520 if p < 0 else 330) for p in PLANES if p < 5600]: slope_bracket(zf-d/2-.05*d-.6, y, -1, 330, 200); ubolt((xf, y, zf), (0, 1, 0), d, (0, 0, -1)); mark((xf, y+400, zf), (0, 1, 0), d, (-1, 0, -.3))
def zone_crosshead():
    """crosshead and piston-cooling oil: a supply of its own (154 m3/h, higher pressure) from connection 27, across the free end, along the fuel side over the doors, a branch to the oil lever of every cylinder"""
    x, z, od = XH; a, u = conn('27', 'crosshead and piston-cooling oil in, from the booster pumps'); yc = -1320; zc = 2700
    pipe('crosshead_oil_inlet', [a, (a[0], -1690, a[2]), (1715, yc, a[2]), (1715, yc, zc), (1200, yc, zc)], od, 'NP', r=240); pipe('crosshead_oil_crossing', [(1200, yc, zc), (x, yc, zc), (x, yc, 3300)], od, 'PP', r=240); pipe('crosshead_oil_rise', [(x, yc, 3300), (x, yc, z), (x, -850, z)], od, 'PP', r=240); deckhole('crosshead_oil', x, yc, 3840, od); alarm('PT2021A', (x, yc-od/2, 4250), (0, -1, 0)); s.port('deck_hole_crosshead_inlet_4230', (1715, yc, 4230), (0, 0, 1), 'gallery', 260, 'the inlet comes in at Z 4312 and goes down here: leave the deck, its beam and the level steps open over X 1500..2260, Y -2300..-1150')
    js = [y-420 if y not in (10920, 13510) else 10500 if y == 10920 else 12900 for y in JY]; line('crosshead_oil_main', (x, -850+HN(od)+1.5, z), (x, 23110, z), od, js, ends='NB')
    for X_ in (-1040, 1040): bracket((X_, -1030.4, zc-od/2-9), (0, -1, 0), 400, h=130, wall='frame'); ubolt((X_, yc, zc), (1, 0, 0), od, (0, 0, -1))
    for y in [q+300 for q in PLANES if q not in (10920, 11830, 23590)]+[23020]: slope_bracket(z-od/2-.05*od-.6, y, -1, 300, 130, 80); ubolt((x, y, z), (0, 1, 0), od, (0, 0, -1))
    for i, (a, u) in enumerate(sorted(Q('frame', 'crosshead_oil_inlet', *[((-1241, y, 4300), (-1, 0, 0)) for y in CYL]), key=lambda q: q[0][1])):
        with cy(i): crosshead_branch(a, u, x, z, od)
        if i % 2: mark((x, a[1]+(680 if i < 13 else -250), z), (0, 1, 0), od, (-1, 0, .2))
def crosshead_branch(a, u, x, z, od):
    y = a[1]; end(a, -u, 114, 'weld'); xe = -1530; zj = 4470
    xe = x-202; xj = a[0]-25.4-58; pipe('crosshead_oil_branch', [(x-40, y, z), (xe, y, z), (xe, y, a[2]), (xj, y, a[2])], 114, 'NP', cuts=[((x, y, z), (0, 1, 0), od)]); saddleweld((x, y, z), (0, 1, 0), od, 114, (-1, 0, 0)); pipe('crosshead_oil_branch_low', [(xj, y, a[2]), (a[0]-25.4, y, a[2])], 114, 'PN'); zr = (z+a[2])/2; s.put(K('restriction_disc_114', lambda: tube(114-2*WALL(114)+.2, 60, 6), 'steel'), at=(xe, y, zr-3))
    n_ = 2541+min(range(14), key=lambda i: abs(CYL[i]-y)); [alarm(f'PS{n_}S_{h_}', (xe+2.5, y+q_*57, zr+dz_), (0, q_, 0)) for h_, q_, dz_ in (('high', -1, 50), ('low', 1, -50))]
    s.put(K('crosshead_frame_pad', lambda: cut(boss_on_slope(4300, 200, 1, 24.4), cyl(101, 200, (-60, 0, 0), 'x', n=28)), G), at=(-wallo(4300), y, 4300), rot=(0, 0, 180)); s.put(K('pad_weld_114', lambda: wring(114, 7), G), T=fr((a[0]-25, y, a[2]), (1, 0, 0)))
# ---------------------------------------------------------------- water
def cone_tee(key, od, OD, L, bod, blen, to, m=G, ecc=0):
    """length of main widened to OD between two cones, with the branch bod standing out along local X; axis local Z, middle at the origin"""
    w = WALL(OD); c = (OD-od)*.9
    def mk():
        o = lathe([(0, -L/2), (od/2, -L/2), (OD/2, -L/2+c), (OD/2, L/2-c), (od/2, L/2), (0, L/2)], 56); i = lathe([(0, -L/2-1), (od/2-WALL(od), -L/2-1), (od/2-WALL(od), -L/2), (OD/2-w, -L/2+c), (OD/2-w, L/2-c), (od/2-WALL(od), L/2), (od/2-WALL(od), L/2+1), (0, L/2+1)], 56)
        if ecc: o, i = [union(hull(cyl(a_, 1, (0, 0, -L/2-e_), n=56), cyl(b_, 1, (ecc, 0, -L/2+c), n=56)), cyl(b_, L-2*c, (ecc, 0, -L/2+c), n=56), hull(cyl(b_, 1, (ecc, 0, L/2-c-1), n=56), cyl(a_, 1, (0, 0, L/2-1+e_), n=56))) for a_, b_, e_ in ((od, OD, 0), (od-2*WALL(od), OD-2*w, 1))]      # shifted away from a tie rod's jack
        return cut(union(o, cyl(bod, blen, (0, 0, 0), 'x', n=56)), i, cyl(bod-2*WALL(bod), blen+5, (0, 0, 0), 'x', n=48))
    s.put(K(key, mk, m), T=to); return L/2
def zone_ht():
    """cylinder cooling water: both mains fed in the middle from the maker's connections 1 and 2; the branch out into every cover, the tee with its valve under every liner jacket, the vent over them to connection 16"""
    # ---- in: main on the block's shoulder
    x, z, od = MAINS['ht_in']; w = WAF(114); zt = 7400-1.5-w-3; h = HN(od)+1.5; L2 = 330; ends = []; JT = 16; yi = 11950; ymo = 11420; yo_ = 10330
    for i, y in enumerate(CYL):
        with s.frame(at=(0, y, 0), cyl=i+1):
            def tee():
                f = F(114.1); b = union(cyl(od, 2*L2-6, (0, -L2+3, 0), 'y', n=44), cyl(250, zt-z+110, (0, 0, -110), n=40, c=6), *[box(20, 250, 150, (q*118, 0, -20), 3) for q in (-1, 1)], cyl(120, 40, (0, 0, -od/2-22), n=28, c=3))
                for q in (0, 180): b = b+neck(od).rotate((90 if q else -90, 0, 0)).translate((0, (L2-1.5)*(-1 if q else 1), 0))
                return cut(b, cyl(od-16, 2*L2+4, (0, -L2-2, 0), 'y', n=40), cyl(106, 200, (0, 0, 0), n=28), cyl(262, 90, (0, 0, zt-z), n=40), *[cyl(15, 40, (f['pcd']/2*cos(a), f['pcd']/2*sin(a), zt-z-34), n=8) for a in ring_a(8)])+(cyl(249, 34, (0, 0, zt-z-34), n=40)-cyl(106, 90, (0, 0, zt-z-60), n=28)-union(*[cyl(15, 60, (f['pcd']/2*cos(a), f['pcd']/2*sin(a), zt-z-31), n=8) for a in ring_a(8)]))
            s.put(K('jacket_inlet_tee', tee, C), at=(x, 0, z)); f = F(114.1)      # wafer valve on the tee's flat; the neighbour's flange clamps it at Z 7400
            s.put(K('jacket_valve_body', lambda: cut(union(cyl(236, w, n=40), cyl(44, 236, (0, 0, w/2), 'x', n=18), box(10, 80, 60, (232, 0, w/2), 1)), cyl(106, w+4, (0, 0, -2), n=28), *[cyl(18, w+4, (f['pcd']/2*cos(a), f['pcd']/2*sin(a), -2), n=8) for a in ring_a(8)]), C), at=(x, 0, zt+1.5)); s.put(K('jacket_valve_gasket', lambda: tube(152, 107, 1.4, (0, 0, .05)), 'gasket'), at=(x, 0, zt)); s.put(K('jacket_flange_gasket', lambda: tube(152, 107, 2.6, (0, 0, .2)), 'gasket'), at=(x, 0, 7397))
            s.put(K('jacket_valve_disc', lambda: union(lathe([(0, -7), (48, -3), (51, 0), (48, 3), (0, 7)], 32), cyl(14, 105.7, (-52.85, 0, 0), 'x', n=10)), 'stainless'), at=(x, 0, zt+1.5+w/2), rot=(75, 0, 0))
            q = mat((x+237.5, 0, zt+1.5+w/2)); s.put(K('notch_plate_114', lambda: plate(circ(0, 0, 150)-circ(0, 0, 24), 5).rotate((0, 90, 0)), 'galv'), T=q); lv = q@mat((6, 0, 0))@mat(rot=(-90+(12 if i % 4 else 30), 0, 0)); Lv = 250
            s.put(K('jacket_valve_lever', lambda: union(cyl(40, 26, (0, 0, 0), 'x', c=2), hull(box(12, 30, 20, (16, 0, 10)), box(12, 26, 10, (40, 0, .45*Lv))), hull(box(12, 26, 10, (40, 0, .45*Lv)), box(12, 26, 10, (40, 0, Lv-100)))), W), T=lv); s.put(K('lever_grip', lambda: lathe([(0, 0), (13, 0), (16, 10), (16, 100), (12, 112), (0, 112)], 14), 'plastic_black'), T=lv@mat((40, 0, Lv-95))); s.put(K('lever_nut', lambda: nutt(14), B_), T=lv@mat((26.3, 0, 0))@MX)
            end((x, 0, 7400), (0, 0, 1), 114, 'S'); tstuds(16, [mat((x+f['pcd']/2*cos(a), f['pcd']/2*sin(a), 7400.3+JT)) for a in ring_a(8)], 7400.3+JT-zt+26); pocket((x, 215, z+od/2), (0, 0, 1), 120, cast=True); s.put(K('drain_plug_m30', lambda: union(M.extrude(hexagon(46), 24), cyl(60, 5)), B_), at=(x, 0, z-od/2-22), rot=(180, 0, 0))
        ends += [(y-L2, y+L2)]
    joint((x, ends[0][0], z), (0, 1, 0), od, blind=True, a=False) if 0 else endcap(x, ends[0][0], z, od, -1); YE = 23290; T3 = 560
    Y = [(a[1], b[0]) for a, b in zip(ends, ends[1:])]+[(ends[-1][1], YE)]
    for j, (a, b) in enumerate(Y, 1):
        p, q = a+h, b-(h if j < 14 else 0); parts = [(p, q)] if not a < yi < b else [(p, yi-T3/2), (yi+T3/2, q)]
        for p_, q_ in parts: s.put(K(f'ht_in_main_{q_-p_:.0f}', lambda: tube(od, od-2*WALL(od), q_-p_, axis='y', n=44), G), at=(x, p_, z))
        flangeon((x, a+1.5, z), (0, -1, 0), od)
        if j < 14: flangeon((x, b-1.5, z), (0, 1, 0), od)
        if not a < yi < b and j < 14: mark((x, (a+b)/2+232, z), (0, 1 if a > yi else -1, 0), od, (.8, 0, 1))
        for y, d in ((a, 1), (b, -1)):
            if j == 14 and y == b: continue
            f = F(od); e = f['t']+1.5; t = fr((x, y, z), (0, 1, 0)); s.put(K(f'flange_gasket_{od}', lambda: tube(f['pcd']-1.95*f['d'], od-2*WALL(od), 2.6, (0, 0, -1.3)), 'gasket'), T=t); R_ = rg(12, 195); bolts(20, [t@mat((0, 0, e))@r for r in R_], 2*e+27); nuts(20, [t@mat((0, 0, -e))@FLIP@r for r in R_])
    for (px, ym, _), u in Q('air', 'ht_in_stand_seat', *[((1330, (a+b)/2-70, 6971), (0, 0, 1)) for a, b in Y[:-1]]):
        s.put(K('ht_in_foot', lambda: union(box(150, 90, 12, (0, 0, 6), 1), box(250, 60, 10, (0, 0, 7260-136.5-13.7-6971-5), 1), *[box(8, 70, 7260-136.5-13.7-6971-14, (q_*50, 0, (7260-136.5-13.7-6971)/2), 0) for q_ in (-1, 1)]), G), at=(x, ym, 6971)); end((1330, ym, 6970.6), (0, 0, -1), 0, 'seat'); ubolt((x, ym, z), (0, 1, 0), od, (0, 0, -1))
    blankend(x, z, od, YE, bore=42)
    cone_tee('ht_in_tee', od, 324, T3, 324, 240, fr((x, yi, z), (0, 1, 0), (1, 0, 0)), ecc=14); a, u = conn('1', 'cylinder cooling water in, from the ship\'s pump: 655 m3/h'); zl = 6140
    xv, yr = 3350, 12050; pipe('ht_in_branch_a', [a, (5500, a[1], a[2]), (5160, a[1], zl), (4980+HN(324.2)+1.5, a[1], zl)], 324, 'NN', r=330); pipe('ht_in_branch_b', [(4980, a[1], zl), (4720, a[1], zl), (xv, yr, zl), (xv, yr, z), (2660, yi, z), (2480, yi, z)], 324.2, 'PP', r=250); pipe('ht_in_branch_c', [(2480, yi, z), (x+240, yi, z)], 324.2, 'PN'); [alarm(t_, (x_, a[1], a[2]+162), (0, 0, 1)) for t_, x_ in (('PT1101A', 5950), ('PS1101S', 5710), ('TE1111A', 5790))]; mark((5700, a[1], a[2]), (-1, 0, 0), 324, (0, 0, -1)); s.put(K('pipe_weld_324', lambda: wring(324, 8), G), T=fr((x+240, yi, z), (1, 0, 0)))
    s.port('deck_hole_ht_in_7000', (xv, yr, 7000), (0, 0, 1), 'gallery', 390, 'cylinder cooling water in goes up here'); pocket((4900, a[1], zl+162), (0, 0, 1), 140)
    # ---- out: under the exhaust receiver
    x, z, od = MAINS['ht_out']; Y0, Y1 = -690, 23520; endcap2 = Y0-HN(od)-1.5; js = [y for y in JY]
    yb = ymo; T3 = 440
    line('ht_out_main', (x, Y0, z), (x, yb-T3/2, z), od, js, ends='BN'); line('ht_out_main', (x, yb+T3/2, z), (x, Y1, z), od, js, ends='NB'); cone_tee('ht_out_tee', od, 324, T3, 324, 240, fr((x, yb, z), (0, 1, 0), (0, 0, -1)))
    a, u = conn('2', 'cylinder cooling water out, to the ship\'s heat exchanger'); pipe('ht_out_branch_a', [a, (4300, a[1], a[2])], 324, 'NP'); pipe('ht_out_branch_b', [(4300, a[1], a[2]), (3950, a[1], a[2]), (3290, yo_, a[2]), (3290, yo_, 6812)], 324, 'PP', r=250); pipe('ht_out_branch_c', [(3290, yo_, 6812), (3290, yo_, 8300), (2720, yo_, 8300)], 324, 'PP', r=330); pipe('ht_out_branch_d', [(2720, yo_, 8300), (x, yo_, 8300), (x, yb, 8300), (x, yb, z-240)], 324, 'PN', r=330); s.put('pipe_weld_324', at=(x, yb, z-240)); mark((4600, a[1], a[2]), (1, 0, 0), 324, (0, 0, -1)); s.port('deck_hole_ht_out_7000', (3290, yo_, 7000), (0, 0, 1), 'gallery', 390, 'cylinder cooling water out comes down here')
    for (px, yy, Z0), u in Q('air', 'ht_out_stand_seat', *[((1525, y+230 if y < 23000 else y-230, 6971), (0, 0, 1)) for y in PLANES]):
        if abs(yy-12060) < 20 or abs(yy-11150) < 20: continue      # the branches in and out stand there; the main spans 4.3 m, held in the middle by its branch
        Z0 = 6971; Z1 = z-od/2-13.7
        def mk(): H = Z1-Z0; w = 100; return union(box(w, 8, H-20, (0, 46, H/2)), box(w, 8, H-20, (0, -46, H/2)), box(7, 92, H-20, (0, 0, H/2)), box(188, 188, 16, (0, 0, 8), 2), box(330, 150, 14, (-110, 0, H-7), 1), xz([(-46, H-12), (-262, H-12), (-262, H-50), (-46, H-330)], -5, 5), xz([(48, 14), (90, 14), (48, 160)], -4, 4), xz([(-48, 14), (-90, 14), (-48, 160)], -4, 4), bead([(-54, 8, H-18), (-255, 8, H-18)], 7), bead([(-54, -8, H-18), (-255, -8, H-18)], 7), bead([(-46, -53, 18), (46, -53, 18)], 7), bead([(-46, 53, 18), (46, 53, 18)], 7))
        end((1525, yy, 6970.6), (0, 0, -1), 0, 'seat'); s.put(K('ht_out_stand', mk, G), at=(1610, yy, Z0)); wstuds(16, [mat((1610+a*74, yy+b*74, Z0+16)) for a in (-1, 1) for b in (-1, 1)], 16.3); ubolt((x, yy, z), (0, 1, 0), od, (0, 0, -1))
    OUTS = [(q[0], 'cover') for q in Q('cover', 'water_outlet', *[((1100, y+420, z), (1, 0, 0)) for y in CYL])]+[(q[0], 'valve') for q in Q('valve', 'cooling_water_out', *[((1100, y-420, z), (1, 0, 0)) for y in CYL])]
    for a, who in OUTS:
        i = int(np.argmin(np.abs(np.array(CYL)-a[1]))); q = a[1]-CYL[i]; w = WAF(89); xm = a[0]+1.5+w/2
        with s.frame(at=(0, CYL[i], 0), cyl=i+1):
            end((a[0], q, z), (-1, 0, 0), 89, 'S'); butterfly((xm, q, z), (1, 0, 0), 89, (0, 0, 1), 'lever', side=1, ab=(False, True), opened=78 if i % 5 else 60); x0 = xm+w/2+1.5+HN(89)
            s.put(K('ht_outlet_stub', lambda: cut(tube(89, 80, x-130-x0, (x0, 0, z), 'x', n=28), cyl(od+.6, 400, (x, -200, z), 'y', n=44)), G), at=(0, q, 0)); s.put(K('ht_branch_weld', lambda: sweep([(x-math.sqrt(136.5**2-(44.5*sin(a))**2)-1, 44.5*cos(a), z+44.5*sin(a)) for a in range(0, 361, 20)][:-1]+[(x-137.5, 44.5, z)], 7, 0, n=6), G), at=(0, q, 0)); pocket((x0+20, q, z+44), (0, 0, 1), 140)
            plabel((x, q+(-1 if q > 0 else 1)*150, z), (0, 1, 0), od, (-.45, 0, 1), 130, 45)
    for i, y in enumerate(CYL):
        if abs(y-60-yb) > 500: mark((x, y+(10 if y < yb else -10), z), (0, 1 if y < yb else -1, 0), od, (-.6, 0, 1))
        e_ = V3(cos(28), 0, sin(28)); q_ = V3(x, y+200, z)+e_*od/2; s.put('weld_boss', T=fr(q_, e_)); cock(q_+e_*55.5, e_, 14, (0, 1, 0)); s.put(K('cock_end_plug', lambda: union(M.extrude(hexagon(24), 12), cyl(18, 3, (0, 0, 11), n=12)), 'brass'), T=fr(q_+e_*89, e_))
    # ---- vent: along over the main, with a small rise to the middle, out over the exhaust receiver to connection 16
    vx, vz = x+90, z+250; yv = 7700; YV = [-1130]+[y+800 for y in JY[1::2]]+[23340]
    for p, q in zip(YV, YV[1:]): s.put(K(f'ht_vent_main_{q-p-4:.0f}', lambda: tube(48, 42, q-p-4, axis='y', n=20), G), at=(vx, p+2, vz))
    for y in YV[1:-1]: coupling(48, (vx, y, vz), (0, 1, 0))
    for y, d in ((-1128-HN(48)-1.7, -1), (23338+HN(48)+1.7, 1)): joint((vx, y+d*0, vz), (0, d, 0), 48, blind=True)
    for y in CYL: BORES.append((mat((vx, y+540, vz)), V3(0, 0, 1), 13, 40, -1))      # the vent of every cover, through the cover's own saddle
    for y in NP[1:-1]: pipe('ht_vent_riser', [(x+46, y, z+od/2-10), (x+46, y, z+190), (vx, y, vz-22)], 34, 'NN', r=40, cuts=[((x, y, z), (0, 1, 0), od), ((vx, y, vz), (0, 1, 0), 48)])
    for k, y in enumerate(PLANES):                     # on the arms of the heat shield
        yy = y+88; s.put(K('vent_main_pad', lambda: box(60, 50, vz-30.4-9123.6, (0, 0, (vz-30.4-9123.6)/2), 1), G), at=(vx, yy, 9123.3)) if 0 < k < 15 else None; ubolt((vx, yy, vz), (0, 1, 0), 48, (0, 0, -1)) if 0 < k < 15 else None
    a, u = conn('16', 'air and steam of the cylinder cooling water, to the ship\'s expansion tank'); pipe('ht_vent_pipe_a', [(vx-22, yv, vz), (1300, yv, vz), (1300, yv, 10300)], 42, 'NN', r=70, cuts=[((vx, yv, vz), (0, 1, 0), 48)]); coupling(42, (1300, yv, 10304), (0, 0, 1)); pipe('ht_vent_pipe_b', [(1300, yv, 10308), (1300, yv, a[2]), (2200, yv, a[2]), (2200, a[1], a[2]), a], 42, r=90)
    # ---- draining: along the feet of the receiver's brackets to connection 12
    dx, dz, dd = 1400, 4402.2, 76; a, u = conn('12', 'water drained from jackets and coolers, before an overhaul'); js = [y-500 for y in JY]
    line('drain_water_main', (dx, -640, dz), (dx, 23260, dz), dd, js, ends='BN'); pipe('drain_water_end', [(dx, 23260, dz), (dx, 23500, dz), (a[0], 23720, a[2]), a], dd, r=140)
    for y in PLANES[1:-1]: ubolt((dx, y, dz), (0, 1, 0), dd, (0, 0, -1))
    x, z, od = MAINS['ht_in']; yf_ = YE+HN(od)+3+F(od)['t']+2.2; s.put(K('pipe_weld_42', lambda: wring(42, 4), G), T=fr((x, yf_+4.6, z), (0, 1, 0))); pipe('jacket_drain_pipe', [(x, yf_, z), (x, 23570, z), (x, 23570, 5400)], 42, r=80); cock((x, 23570, 5400-75), (0, 0, 1), 42, (0, 1, 0)); pipe('jacket_drain_pipe_low', [(x, 23570, 5250), (x, 23570, 4800), (dx, 23360, 4490), (dx, 23360, dz)], 42, r=60, cuts=[((dx, 23360, dz), (0, 1, 0), dd)])
def endcap(x, y, z, od, d): joint((x, y, z), (0, d, 0), od, a=False, blind=True)
def zone_lt():
    """charge-air cooler water: two mains one over the other outside the coolers, fed in the middle from connections 5 and 7, a branch up to every cooler and one down from it, each with a valve"""
    [alarm(f'TE138{k_}A', (x_, y_, 3650-136.5), (0, 0, -1)) for k_, x_, y_ in ((1, 4300, -640), (2, 5480, 9880), (3, 4300, 12030), (4, 5480, 22550))]
    for nm, nr, what in (('lt_in', '5', 'cooler water in, from the ship\'s pump: 1016 m3/h'), ('lt_out', '7', 'cooler water out, to the ship; its air goes with it')):
        x, z, od = MAINS[nm]; a, u = conn(nr, what); yb = a[1]; T3 = 1000; sg = -1 if nm == 'lt_in' else 1; Y0, Y1 = (2650, 19300) if sg < 0 else (-795, 22950)      # each main ends behind its last cooler
        js = [4150, 8500, 13400, 17700, 20400]; line(nm+'_main', (x, Y0, z), (x, yb-T3/2, z), 324.2, js, ends='BN'); line(nm+'_main', (x, yb+T3/2, z), (x, Y1, z), 324.2, js, ends='NB'); cone_tee('lt_tee', od, 457, T3, 457, a[0]-x, fr((x, yb, z), (0, 1, 0), (1, 0, 0)))
        for y in (5000, 8000, 14100, 17000): mark((x, y, z), (0, (1 if y > yb else -1)*(-sg), 0), od, (1, 0, .2))
        for k, (p, u) in enumerate(sorted(Q('air', 'cooler_water_in' if sg < 0 else 'cooler_water_out', *[((3800 if sg < 0 else 5000, y+sg*1520, 4576 if sg < 0 else 5153), (0, sg, 0)) for y in TC_Y]), key=lambda q: q[0][1])):
            y = p[1]+u[1]*380; end(p, -u, 273, 'S'); X = p[0]; w = WAF(273); zv = 3560 if sg < 0 else 4560; zj = zv+w/2+0
            joint(p+u*1.5, -u, 273.1, b=False); pipe(f'{nm}_bend_upper', [p+u*(3.1+HN(273.1)), (X, y, p[2]), (X, y, zv+w/2+1.5+HN(273))], 273, 'NN', r=235); butterfly((X, y, zv), (0, 0, 1), 273, (-1, 0, 0) if sg < 0 else (0, 1, 0), 'gear', side=1); zz = zv-w/2-1.5-HN(273)
            pipe(f'{nm}_branch', [(X, y, zz), (X, y, z), (x-120, y, z)], 273, 'NN', r=250, cuts=[((x, y, z), (0, 1, 0), od)]); saddleweld((x, y, z), (0, 1, 0), od, 273, (-1, 0, 0), 8)
            s.port(f'deck_hole_{nm}_4230', (X, y, 4230), (0, 0, 1), 'gallery', 330, 'cooler water passes here; the bend above comes off with the cooler\'s insert'); pocket((X, y+137*u[1], z+(-330 if zz < z else 330)), (0, u[1], .1), 140) if sg > 0 else None
    # stands: posts from the tank top beside the engine's feet, a frame that carries the lower main and, over it, the upper one
    x, zi, od = MAINS['lt_in']; zo = MAINS['lt_out'][1]; H = od/2+.05*od+.5; Z1 = zi-H; Zu = zo-H
    for y in LT_POSTS:
        post(x, y, Z_FLOOR+20.3, Z1-14, 150); s.port('deck_hole_lt_post_0', (x, y, 0), (0, 0, 1), 'hall', 190, 'post of the cooler water mains goes down through the floor plates to the tank top')
        s.put(K('lt_twin_frame', lambda: union(box(446, 164, 14, (0, 0, 7), 1), *[box(12, 60, Zu-Z1-13, (q*217, 0, 13+(Zu-Z1-13)/2)) for q in (-1, 1)], box(446, 130, 14, (0, 0, Zu-Z1+7), 1)), G), at=(x, y, Z1-13.8)); bolts(12, [mat((x+a*55, y+b*52, Z1+.4)) for a in (-1, 1) for b in (-1, 1)], 45); nuts(12, [mat((x+a*55, y+b*52, Z1-28.1))@FLIP for a in (-1, 1) for b in (-1, 1)])
        if 2700 < y < 19250: ubolt((x, y, zi), (0, 1, 0), od, (0, 0, -1))
        ubolt((x, y, zo), (0, 1, 0), od, (0, 0, -1))
LT_POSTS = (100, 2150, 3800, 5300, 7250, 8900, 12700, 14900, 16500, 18100, 19900, 21500)
# ---------------------------------------------------------------- drains and vents of the exhaust side
def zone_low():
    """under the floor plates: condensate (connection 19) and washing water (connection 20) of the coolers, falling to the driving end; beside the oil main: the oily water of the air receiver (connection 11)"""
    a, u = conn('19', 'condensate of the air coolers and their water separators'); od = 140; p0, p1 = (2576, 380, -215), (2576, a[1]-0, a[2]); js = [3300, 8200, 13200, 18200]
    ye = 23500; pe = (2576, 23600, a[2]); at = line('condensate_main', p0, lerp(p0, pe, ye), od, js, ends='BN'); pipe('condensate_end', [lerp(p0, pe, ye), pe, a], od); b, u = conn('20', 'washing water from the coolers'); q0 = (2380, 380, -512); qe = (2380, 23600, b[2]); al = line('cooler_wash_main', q0, lerp(q0, qe, ye), 89, [j-300 for j in js], ends='BN'); pipe('cooler_wash_end', [lerp(q0, qe, ye), qe, b], 89)
    for y in (1700, 4600, 6900, 9900, 12400, 14500, 16800, 19300, 21200, 23350):
        c, w = at(y), al(y); Z0 = Z_FLOOR+20.3; zt = w[2]-89/2-6.4; X = 2490
        post(X, y, Z0, zt-10, 100); s.put(K('drain_cross_arm', lambda: union(box(430, 90, 10, (0, 0, 5), 1), xz([(-205, 1), (-61.5, 1), (-61.5, -80)], -4, 4), xz([(205, 1), (61.5, 1), (61.5, -80)], -4, 4)), G), at=(X, y, zt-9.7)); ubolt(tuple(w), (0, 1, 0), 89, (0, 0, -1)); stool(tuple(c), (0, 1, 0), od, zt+.3, w=100, k='_low', bolts_=False)
    for y in (2600, 10300, 15400, 20900): mark(at(y), tuple(at(y+500)-at(y-500)), od, (0, 0, 1)); mark(al(y), tuple(al(y+500)-al(y-500)), 89, (0, 0, 1))
    for k, (p, u) in enumerate(sorted(Q('air', 'condensate_drain', *[((3030, y-420, 1986), (0, 0, -1)) for y in TC_Y]), key=lambda q: q[0][1])):
        x, y, z = p; c, w = at(y), al(y); end(p, -u, 60, 'S'); joint(p+u*1.5, -u, 60.2, b=False, tapped=16)      # the foot of the cooler: one opening, two ways out, each with its valve
        zt = 1500; s.put(K('cooler_drain_cross', lambda: union(tube(60, 52, z-1.5-HN(60.2)-300, (0, 0, 300-zt+0), n=28) if 0 else tube(60, 52, z-3.2-HN(60.2)-(zt-198.3), (0, 0, -198.3), n=28), sweep([(20, 0, 60), (90, 0, 20), (170, 0, -60), (170, 0, -198.3)], 60, 70, 52, 20)), G), at=(x, y, zt))
        L = LG(60)/2; zv = zt-200-HN(60)-1.5-L
        for X_, nm in ((x, 'condensate'), (x+170, 'cooler_wash')): joint((X_, y, zt-200-HN(60)), (0, 0, -1), 60, b=False); globe((X_, y, zt-200-HN(60)-1.5-L), (0, 0, 1), 60, (0, 1, 0) if X_ == x else (0, -1, 0))
        zb = zv-L-1.5
        pipe('condensate_drain_pipe', [(x, y, zb), (x, y, c[2]+130), (c[0], y, c[2])], 60, 'SN', r=90, cuts=[(tuple(c), (0, 1, 0), od)]); pipe('cooler_wash_pipe', [(x+170, y, zb), (x+170, y, 480), (x+170, y+190, 340), (x+170, y+190, c[2]+160), (w[0], y+190, c[2]+150), (w[0], y+190, w[2])], 60, 'SN', r=90, cuts=[(tuple(w), (0, 1, 0), 89)])
        s.port('deck_hole_cooler_drains_0', (x+85, y, 0), (0, 0, 1), 'hall', 300, 'condensate and washing water of a cooler go down side by side')
    # the receiver's own drains, beside the oil main, on its brackets
    a, u = conn('11', 'oily water from the air receiver', lab=False); x, z, od = 2520, 2652, 89; YB = OB; at = line('receiver_drain_main', (x, 6150, z+7), (x, 20430, z-7), od, [9000, 12700, 17800], ends='BN'); zs = MAINS['lube_main'][1]-178-17.8-.6
    for y in YB:
        if 6200 < y < 20400: q = at(y); H = q[2]-od/2-6-.4-zs; s.put(K(shaped('receiver_drain_shim', round(H, 1)), lambda: box(110, 88, H-.4, (0, 0, H/2), .5), G), at=(x, y, zs)); ubolt(tuple(q), (0, 1, 0), od, (0, 0, -1))
    pipe('receiver_drain_end', [(x, 20430, z-7), (x, 20613, z-7), (2400, 20613, z-250), (2400, 20613, 1300)], od, 'NP', r=110); pipe('receiver_drain_foot', [(2400, 20613, 1300), (2400, 20613, 850), (2320, 20613, 650), (2320, 20613, a[2]), a], od, 'PN', r=60); mark((2400, 20613, 900), (0, 0, -1), od, (1, 0, 0))
    for p, u in Q('air', 'receiver_drain', *[((2480, y, 4043), (0, 0, -1)) for y in (6500, 17400)]):
        X, y, z = p; end(p, -u, 60, 'S'); q = at(y); pipe('receiver_drain_pipe', [p+u*1.5+u*0, (X, y, 3200), (x, y, 3000), tuple(q)], 60.2, 'TN', r=80, cuts=[(tuple(q), (0, 1, 0), od)])
    # the scavenge space's own drains: block's fourteen cocks end in tails that are welded to these two mains and carry them; one drop each into the oily water main above
    xs, zd, od = 1317, 4894, 76
    for (y0, y1), yd in (((-330, 9910), 9700), ((12340, 22580), 12540)):
        line('scavenge_drain_main', (xs, y0, zd), (xs, y1, zd), od)
        for y, d in ((y0, -1), (y1, 1)): s.put(K('scavenge_drain_main_cap', lambda: cyl(76, 6, n=32), G), T=fr((xs, y+d*.2, zd), (0, d, 0)))
        q = at(yd); pipe('scavenge_drain_drop', [(xs, yd, zd), (xs, yd, 4560), (x, yd, 3860), tuple(q)], 60, 'NN', r=90, cuts=[((xs, yd, zd), (0, 1, 0), od), (tuple(q), (0, 1, 0), 89)])
        saddleweld((xs, yd, zd), (0, 1, 0), od, 60, (0, 0, -1)); saddleweld(tuple(q), (0, 1, 0), 89, 60, (0, 0, 1))
    for p, u in Q('block', 'scavenge_drain', *[((1273, y-250, zd), (1, 0, 0)) for y in CYL]):
        end(p, -u, 48, 'N'); s.put(K('scavenge_drain_saddle', lambda: cut(cyl(60, 26, n=32), cyl(43, 60, (0, 0, -10), n=28), cyl(76.4, 200, (0, -100, 42.6), 'y', n=60)), G), T=fr((p[0]+1.4, p[1], p[2]), (1, 0, 0), (0, 0, 1))); BORES.append((mat((p[0]-1, p[1], p[2])), V3(1, 0, 0), 42, 26, -1))
def zone_turbo():
    """turbocharger oil from the engine's own main, one riser and one return for each, so that no other main is needed; their air vent (connection 30a) and the drains of their casings (connection 21)"""
    TI = sorted(Q('turbo', 'oil_in', *[((3520, y-640, 7714), (-1, 0, 0)) for y in TC_Y]), key=lambda q: q[0][1]); TO = sorted(Q('turbo', 'oil_out', *[((3520, y-390, 7289), (-1, 0, 0)) for y in TC_Y]), key=lambda q: q[0][1]); lx, lz, ld = MAINS['lube_main']; ps, pd = 60.3, 76.1; vx, vz, vd = 2828, 7550, 168
    a, u = conn('30a', 'vent of the turbochargers\' bearing oil: sealing air and oil mist, to the open air'); line('turbo_vent_main', (vx, 21500, vz+20), (vx, -480+HN(vd)+1.5, vz-5), vd, [16500, 11100, 5400], ends='BN')
    pipe('turbo_vent_end', [(vx, -480, vz-5), (vx, -1160, vz-5), (2980, -1221, vz-170), (2980, -1221, a[2]), a], vd, 'PN', r=200); s.port('deck_hole_turbo_vent_7000', (2980, -1230, 7000), (0, 0, 1), 'gallery', 230, 'vent of the turbochargers goes down here to connection 30a')
    for y in VENT_Y: s.put(K('turbo_vent_foot', lambda: union(box(120, 180, 14, (-330, 0, 7), 1), box(12, 100, 430, (-330, 0, 228)), hull(box(12, 60, 60, (-330, 0, 400)), box(40, 60, 12, (0, 0, 434))), box(676, 90, 12, (8, 0, 448), 1), xz([(-324, 280), (-324, 443), (300, 443)], -5, 5), box(236, 70, 7.6, (226, 0, 457.8), .5)), G), at=(vx, y, 6970.4)); zz = vz-5+25*(y+400)/21900; Hs = zz-84-8.4-.4-(6970.4+454.3); s.put(K(shaped('turbo_vent_shim', round(Hs, 1)), lambda: box(170, 88, Hs, (0, 0, Hs/2), .5), G), at=(vx, y, 6970.4+454.2)); ubolt((vx, y, zz), (0, 1, 0), vd, (0, 0, -1)); tstuds(16, [mat((vx-330+a_*40, y+b_*65, 6984.8)) for a_ in (-1, 1) for b_ in (-1, 1)], 34.6); seat('turbo_vent_pad', lambda: cut(box(120, 180, 230, (0, 0, -115)), box(98, 158, 230, (0, 0, -141))), (vx-330, y, 6970.1), (0, 0, .3))      # a welded box on the round of the receiver, its lid 26 thick and tapped
    for y in (3700, 9000, 17800): mark((vx, y, vz-5+25*(y+400)/21900), (0, -21900, -25), vd, (1, 0, .3))
    for k, ((ia, _), (oa, _)) in enumerate(zip(TI, TO)):
        yc = TC_Y[k]; X0 = ia[0]-1.5; zi, zo = ia[2], oa[2]; yi, yo = ia[1], oa[1]; ys, yd = yc-1614, yc-1480; xr = 2960; end(ia, (1, 0, 0), 60, 'S'); end(oa, (1, 0, 0), 76, 'S')
        # supply: take-off on the main, a valve, up the side of the receiver, orifice at the bearing
        zv = 3420; L = LG(ps)/2+1.5
        pipe('turbo_oil_take_off', [(lx, ys, lz), (lx, ys, 3050), (xr, ys, 3190), (xr, ys, zv-L)], ps, 'NS', r=80, cuts=[((lx, ys, lz), (0, 1, 0), ld)]); globe((xr, ys, zv), (0, 0, 1), ps, (0, -1, 0)); pipe('turbo_oil_riser', [(xr, ys, zv+L), (xr, ys, 5600)], ps, 'SP')
        pipe('turbo_oil_inlet', [(xr, ys, 5600), (xr, ys, zi-170), (xr, yi, zi-170), (3200, yi, zi-170), (3200, yi, zi), (X0, yi, zi)], ps, 'PS', r=95); mark((xr, ys, 5000), (0, 0, 1), ps, (1, .4, 0)); plabel((xr, ys, 5900), (0, 0, 1), ps, (1, 0, 0), 50, 100)
        s.put(K('orifice_plate_60', lambda: union(tube(88, 18, 1.2, (0, 0, -.6)), box(24, 60, 1.2, (0, 70, 0))), 'stainless'), T=fr((X0+.0, yi, zi), (1, 0, 0))) if 0 else None
        # return: sight glass, vent off its top, down beside the supply and into the crankcase
        pipe('turbo_oil_outlet', [(X0, yo, zo), (3420, yo, zo)], pd, 'SS'); sg = 3420-1.5-85
        s.put(K('sight_glass_body', lambda: cut(union(cyl(96, 170, (0, 0, -85), n=28), cyl(120, 130, (0, 0, 0), 'x', n=28).translate((-65, 0, 0)), *[flange(190, 60, 14, 150, 4, 16).rotate((q, 0, 0)).translate((0, 0, z_)) for q, z_ in ((0, 85), (180, -85))]), cyl(66, 180, (0, 0, -90), n=24), cyl(76, 200, (-100, 0, 0), 'x', n=24)), C), T=fr((sg, yo, zo), (1, 0, 0), (0, .3, 1)))
        for q in (-1, 1): s.put(K('sight_glass_ring', lambda: cut(cyl(120, 14, n=28), cyl(70, 40, (0, 0, -5), n=24)), 'brass'), T=fr((sg, yo, zo), (1, 0, 0), (0, .3, 1))@mat((q*65.5, 0, 0), (0, 90*q, 0))); s.put(K('sight_glass_pane', lambda: cyl(75, 9.4, n=24), 'glass'), T=fr((sg, yo, zo), (1, 0, 0), (0, .3, 1))@mat((q*56, 0, 0), (0, 90*q, 0))); tbolts(8, [fr((sg, yo, zo), (1, 0, 0), (0, .3, 1))@mat((q*79.8, 0, 0), (0, 90*q, 0))@r for r in ring(6, 48)], 22)
        ye = 6500-0 if k == 1 else yd; pipe('turbo_oil_return', [(sg-86.5, yo, zo), (xr+112, yo, zo), (xr, yd, zo-60), (xr, yd, 5700)], pd, 'SP', r=90)
        yw = 6650 if k == 1 else yd; pw = V3(wallo(4035)+20, yw, 4035); pipe('turbo_oil_return_low', [(xr, yd, 5700), (xr, yd, 4045), *([(2800, yd, 4045), (2620, yw, 4042)] if k == 1 else []), pw], pd, 'PN', r=95); s.put(K('turbo_return_pad', lambda: cut(boss_on_slope(4035, 140, 1, 20), cyl(66, 200, (-60, 0, 0), 'x', n=24)), G), at=(wallo(4035), yw, 4035)); s.put(K('pipe_weld_76', lambda: wring(76), G), T=fr((pw[0]+3, yw, 4035), (1, 0, 0)))
        s.port('turbo_oil_return', (wallo(4035)-.6, yw, 4035), (-1, 0, 0), 'frame', 66, 'hole of 66 in the wall: oil of one turbocharger back into the crankcase; my pad is welded round it')
        vy = yo+300; vzz = vz-5+25*(vy+400)/21900; s.put(K('pipe_weld_60', lambda: wring(60), G), T=fr((xr+130, vy, zo-60*(vy-yo)/(yd-yo)+34 if 0 else zo-10), (0, 0, 1))) if 0 else None
        pipe('turbo_vent_pipe', [(xr+216, yo, zo+20), (xr+216, yo, vzz), (vx, yo, vzz)], 48, 'NN', r=60, cuts=[((xr+216, yo, zo), (1, 0, 0), pd), ((vx, yo, vzz), (0, 1, 0), vd)])
        for yy, od, zz in ((ys, ps, 6490), (yd, pd, 6490), (ys, ps, 4720), (yd, pd, 4720)): block((xr, yy, zz), (0, 0, 1), od, (-1, 0, 0))
        for zz in (6490, 4720):
            xw = wallx(yc-1660, zz, 2687)+26.2; Lb = xr-48.4-xw; s.put(K(shaped('turbo_oil_clamp_bar', round(Lb, 1)), lambda: union(box(12, 380, 60, (-6, 0, 0), 1), box(7.8, 60, 50, (3.8, -62, 0), .5), box(Lb-14, 60, 10, (-(Lb+2)/2, -117, 0), 1), box(12, 130, 110, (6-Lb, -117, 0), 1)), G), at=(xr-48.4, ys+67, zz)); seat('turbo_oil_clamp_pad', lambda: box(100, 130, 110, (-50, 0, 0)), (xw-.1, ys-50, zz), (.3, 0, 0)); B = [fr((xw+12.2, ys-50+a_, zz+b), (1, 0, 0)) for a_ in (-45, 45) for b in (-36, 36)]; tstuds(12, B, 32.2)
        s.port('deck_hole_turbo_oil_4230', (xr, (ys+yd)/2, 4230), (0, 0, 1), 'gallery', 220, 'oil to and from one turbocharger, side by side')
    # drains of the casings: over the platform beside the gas casing, down outside the cooler, under the platform to the driving end
    a, u = conn('21', 'washing water from the turbochargers'); x, z0, z1, od = 5480, 6620, 6613, 76; at = line('turbo_wash_main', (x, 1200, z0), (x, 24060, z1), od, [y+700 for y in (3360, 8400, 14350, 19390)], ends='BN'); pipe('turbo_wash_end', [(x, 24060, z1), (x, 24140, z1-1), (a[0], 24330, a[2]), a], od, r=110)
    for y in (3785, 5455, 16455, 18126): q = at(y); s.port('web_hole_turbo_wash', tuple(q), (0, 1, 0), 'gallery', 100, 'hole of 100 in the web of the runway: washing water of the turbochargers'); s.put(K('hole_bush_76', lambda: tube(99.4, 76.6, 24, (0, 0, -12), n=36), 'rubber'), T=fr(q, (0, 1, 0)))
    for y in (4200, 5880, 10920, 11830, 16870, 18550, 23390):      # under the brackets of the upper platform
        q = at(y); zs = q[2]+od/2+6.4; h = 6668-.4-zs; s.put(K(shaped('turbo_wash_shim', round(h, 1)), lambda: box(150, 50, h-.4, (0, 0, h/2), .5), G), at=(x, y, zs)); ubolt(tuple(q), (0, 1, 0), od, (0, 0, 1))
    for p, u in Q('turbo', 'casing_drain', *[((4478, y+50, 7174), (1, 0, 0)) for y in TC_Y]):
        f0 = p-u*13.0; joint(f0+u*1.5, -u, 48.1, b=False, x=(0, -.5, .87)); q = at(p[1]); pipe('turbo_casing_drain', [f0+u*(3.1+HN(48.1)), (x+10, p[1], p[2]-24), (x+10, p[1], q[2]+20)], 48, 'NN', r=90, cuts=[((x, p[1], q[2]), (0, 1, 0), od)]); end(p, -u, 48, 'S'); s.port('deck_hole_turbo_wash_7000', (x+10, p[1], 7000), (0, 0, 1), 'gallery', 70, 'washing water of one turbocharger goes down outside the cooler')
def airview():
    """the outer wall of the air receiver, from the solids of air: the clamps of the turbocharger oil stand on it"""
    if AIR: return AIR
    f = f'{OUT}/air.npz'; AIR.update(wall=[])
    if not os.path.exists(f): return AIR
    d = np.load(f); M_ = json.loads(str(d['meta'])); B_x = [(d[f'v{i}'].min(0), d[f'v{i}'].max(0)) for i in range(len(M_))]
    for k, T in zip(d['part'], d['T']):
        n = M_[k]['name']
        if not n.startswith('receiver'): continue
        c = np.array([[B_x[k][a][0], B_x[k][b][1], B_x[k][e][2]] for a in (0, 1) for b in (0, 1) for e in (0, 1)])@T[:3, :3].T+T[:3, 3]; lo, hi = c.min(0), c.max(0)
        if hi[0] > 2600 and hi[2]-lo[2] > 300: AIR['wall'].append((k, T, lo, hi))
    AIR['data'] = d; return AIR
AIR = {}
def seat(name, mk, at, off):
    """a pad of ours welded to the receiver: the block mk() with its outer face at `at`, cut to the shape of all that air has there (off: the air of a weld seat); only the body that touches the outer face stays"""
    airview(); q = V3(*at); b = mk().translate(tuple(q)); bb = b.bounding_box()
    if 'data' in AIR:
        d = AIR['data']; M_ = [m['name'] for m in json.loads(str(d['meta']))]
        if 'box' not in AIR:
            c = [(d[f'v{i}'].min(0), d[f'v{i}'].max(0)) for i in range(len(M_))]; T_ = d['T'].astype(float); m_ = np.array([(a+e)/2 for a, e in c])[d['part']]; h_ = np.array([(e-a)/2 for a, e in c])[d['part']]
            m_ = np.einsum('nij,nj->ni', T_[:, :3, :3], m_)+T_[:, :3, 3]; h_ = np.einsum('nij,nj->ni', abs(T_[:, :3, :3]), h_); AIR['box'] = (m_-h_, m_+h_)
        lo, hi = AIR['box']
        for i in np.where((lo < np.array(bb[3:])+1).all(1) & (hi > np.array(bb[:3])-1).all(1))[0]:
            k = d['part'][i]; w = solid(d[f'v{k}'], d[f'f{k}']).transform(d['T'][i][:3].astype(float)); b = b-w.translate(off)-w
    t = np.argmax(np.abs(off)); P = [p for p in b.decompose() if p.bounding_box()[3+t] > at[t]-.05]; b = max(P, key=lambda p: p.volume()).translate(tuple(-q)); v = b.bounding_box()
    s.put(K(shaped(name, (round(b.volume(), -2), *[round(x) for x in v])), lambda: b, G), at=tuple(at))
def wallx(y, z, dflt):
    """outer face of the receiver's wall there"""
    A = airview(); b = [dflt] if not A['wall'] else []
    for k, T, lo, hi in A['wall']:
        if lo[1] < y < hi[1] and lo[2] < z < hi[2]:
            c = solid(A['data'][f'v{k}'], A['data'][f'f{k}']).transform(T[:3]) ^ box(300, 150, 110, (2650, y, z))
            if c.volume() > 1: b.append(c.bounding_box()[3])
    return max(b) if b else dflt
VENT_Y = (400, 1500, 3000, 4480, 5750, 7000, 8400, 9800, 10060, 13000, 14500, 15500, 16900, 18920, 21350)      # between the feet of the exhaust receiver, the blowers, the vents and the risers
# ---------------------------------------------------------------- small service lines
LINE3 = dict(cyl=(3010, 42), water=(3068, 25), air=(3112, 25))      # they share the arms of the turbochargers' vent main
def zone_services():
    """cylinder oil (26), washing water and working air (14, 40), heating (38, 39a, 39b), extinguishing gas (35)"""
    zc = lambda od: 6970.4+462.6-1+od/2+6+.3; u_ = (0, 1, 0)
    xc, dc = LINE3['cyl']; zz = zc(dc); a, u = conn('26', 'cylinder oil in, from the ship\'s day tank'); c = Q('block', 'cylinder_oil_supply', ((-1236, -840, 6490), (0, -1, 0)))[0][0]; c = c if c[0] > -1260 else V3(-1236, -840, 6490)
    pipe('cylinder_oil_inlet', [a, (5600, a[1], a[2]), (5400, 9560, a[2]), (xc, 9560, a[2]), (xc, 9560, zz), (xc, 9300, zz)], 42, r=85); s.port('deck_hole_cylinder_oil_7000', (xc, 9560, 7000), (0, 0, 1), 'gallery', 60, 'cylinder oil comes up here')
    coupling(42, (xc, 9298, zz), u_); pipe('cylinder_oil_line', [(xc, 9296, zz), (xc, 5002, zz)], 42); coupling(42, (xc, 5000, zz), u_); pipe('cylinder_oil_line', [(xc, 4998, zz), (xc, 304, zz)], 42); coupling(42, (xc, 302, zz), u_)
    pipe('cylinder_oil_line_end', [(xc, 300, zz), (xc, -780, zz), (xc, -900, 7200), (2680, -1090, 7200), (2680, -1090, 6560), (2400, -1190, 6557), (1200, -1190, 6552)], 42, r=85); s.port('deck_hole_cylinder_oil_7000', (2680, -1090, 7000), (0, 0, 1), 'gallery', 60, 'cylinder oil goes down again to pass the free end'); coupling(42, (1198, -1190, 6552), (1, 0, 0)); L = LG(42)/2+1.5
    yv = -1190; xe = c[0]; cock((-500, yv, 6545), (1, 0, 0), 42, (0, -1, 0), opened=True); pipe('cylinder_oil_crossing', [(1196, yv, 6552), (-425, yv, 6545)], 42); pipe('cylinder_oil_feed', [(-575, yv, 6545), (xe, yv, 6540), (xe, yv+40, c[2]), (xe, c[1]-34, c[2])], 42, r=60); coupling(42, (xe, c[1]-32, c[2]), u_); end(c, (0, 1, 0), 42, 'union')
    for nr, nm, what, d_ in (('14', 'water', 'washing water in, for turbochargers and coolers', (6637, -1700, -1300)), ('40', 'air', 'working air in, for washing the coolers', (6590, -1640, -1240))):
        x, d = LINE3[nm]; a, u = conn(nr, what); z1, y1, y2 = d_; zz = zc(d); y9 = 160 if nm == 'water' else 20; xt = 3400 if nm == 'water' else 3600
        pipe(f'washing_{nm}_inlet', [a, *([] if nm == 'water' else [(a[0], -1750, a[2])]), (a[0], y1, a[2] if nm == 'water' else z1), (xt, y1, z1), (x, y2, z1) if nm == 'water' else (xt, y2, z1), *([] if nm == 'water' else [(x, y2, z1)]), (x, y2, zz), (x, y9, zz)], d, r=60); s.port('deck_hole_washing_7000', (x, y2, 7000), (0, 0, 1), 'gallery', 44, 'washing water or working air comes up here')
        ys = [y9+2]+[q+(0 if nm == 'water' else 100) for q in (6200, 12200, 18000)]
        for p, q in zip(ys, ys[1:]+[21400]): coupling(d, (x, p, zz), u_); pipe(f'washing_{nm}_line', [(x, p+2, zz), (x, q-2 if q < 21400 else q, zz)], d)
        s.put(K('tube_cap_25', lambda: union(M.extrude(hexagon(36), 18).translate((0, 0, -8)), cyl(28, 16, n=16)), 'brass'), at=(x, 21408.3, zz), to=u_); end((x, 21400, zz), u_, d, 'cap')
        for k, y in enumerate(TC_Y):
            yk = y-1010+(0 if nm == 'water' else 220); s.put(K(f'weld_boss_{d}', lambda: cut(lathe([(0, -8), (14, -8), (14, 22), (0, 22)], 24), cyl(d+.2, 80, (0, -40, -d/2), 'y', n=24), cyl(18, 80, (0, 0, -40), n=18)), G), at=(x, yk, zz+d/2)); cock((x, yk, zz+d/2+55.4), (0, 0, 1), 14, (0, 1, 0)); s.put(K('hose_nozzle_14', lambda: cut(union(M.extrude(hexagon(24), 14), cyl(16, 44, n=14), *[cyl(19, 4, (0, 0, 20+8*i_), 13/19, n=14) if 0 else cyl(19, 3, (0, 0, 20+8*i_), n=14) for i_ in range(3)]), cyl(9, 60, (0, 0, -2), n=12)), 'brass'), at=(x, yk, zz+d/2+88.6))
    for y in VENT_Y:
        for nm, (x, d) in LINE3.items():
            if nm != 'cyl' or y < 9290: h = block((x, y, zc(d)), u_, d, (0, 0, -1), foot=False) if 0 else tubeclip((x, y, zc(d)), d)
    # heating: two lines under the beams of the upper platform, each end of the engine takes its half of the rail unit
    a, u = conn('38', 'heating in, steam or thermal oil, for fuel and leakage pipes'); xs, xr = -2900, -2975; zs = 6708-24-6-.4; pipe('heating_supply_inlet', [a, (a[0], -1735, a[2]), (-2740, -1735, a[2]), (-2740, -1350, 6640), (xs, -1200, zs), (xs, -864, zs)], 48, r=100)
    b, u = conn('39a', 'heating out of the leakage and rail heating'); pipe('heating_return_outlet', [b, (b[0], -1120, b[2]), (b[0], -1120, 6200), (xr, -1120, 6350), (xr, -1110, zs), (xr, -744, zs)], 48, r=95); deckhole('heating_return', b[0], -1120, 3840, 48)
    for x, y0, nm in ((xs, -860, 'supply'), (xr, -740, 'return')):
        coupling(48, (x, y0-2, zs), u_); ys = [y0]+[q-420+(0 if nm == 'supply' else 130) for q in (3360, 8400, 12670, 17710)]+[23750]
        for p, q in zip(ys, ys[1:]): pipe(f'heating_{nm}_line', [(x, p, zs), (x, q-(4 if q < 23700 else 0), zs)], 48); coupling(48, (x, q-2, zs), u_) if q < 23700 else None
        s.put(K('tube_cap_48', lambda: union(M.extrude(hexagon(62), 30), cyl(56, 36, n=20)).translate((0, 0, -14))-cyl(48.4, 15, (0, 0, -15), n=24), B_), at=(x, 23749.9, zs), to=u_); end((x, 23750, zs), u_, 48, 'cap')
        for y in PB: ubolt((x, y+(24 if nm == 'supply' else -24), zs), u_, 48, (0, 0, 1))
    UN = lambda p, to: s.put(K('straight_union_18', lambda: union(M.extrude(hexagon(23.6), 40).translate((0, 0, -20)), cyl(22, 60, (0, 0, -30), n=14))-cyl(18.3, 80, (0, 0, -40), n=14), B_), at=tuple(p), to=to)
    for nm, x, dy, z1 in (('heating_in', xs, 130, 6580), ('heating_out', xr, 150, 6540)):
        for p, u in Q('fuel', nm, *[((-2166 if x == xs else -2194, y, 7570), (0, d, 0)) for y, d in ((-826, -1), (23576, 1))]):
            y = p[1]+u[1]*dy; UN(p, tuple(u)); end(p, -u, 18, 'union'); pipe(f'rail_{nm}_tube', [p+u*.5, (p[0], y, p[2]), (p[0], y, z1), (x, y, z1), (x, y, zs-20)], 18, r=50, m='steel', n=12, cuts=[((x, y, zs), u_, 48)])
    a, u = conn('39b', 'heating out of the two fuel pipes'); pipe('fuel_heating_drop', [(xs, 9200, zs-20), (xs, 9200, 6400), (-3620, 9200, 6300), (-3620, 9200, 5000)], 25, r=60, m='steel', cuts=[((xs, 9200, zs), u_, 48)]); cock((-3620, 9200, 4950.5), (0, 0, 1), 25, (-1, 0, 0), opened=True); pipe('fuel_heating_tube', [(-3620, 9200, 4901), (-3620, 9200, a[2]), (-3620, a[1], a[2]), a], 25, r=50, m='steel'); s.port('deck_hole_fuel_heating_3840', (-3620, 9200, 3840), (0, 0, 1), 'gallery', 44, 'heating of the fuel pipes goes down here')
    # extinguishing gas: into the space under every piston
    x, z, d = CO2; a, u = conn('35', 'carbon dioxide in, against fire under the pistons and in the air receiver', t=16, mate='ship'); pipe('extinguishing_inlet', [a, (a[0], -1250, a[2]), (x, -1200, z), (x, -960, z)], d, r=100); ys = [-960]+[y-420 for y in JY]+[23000]
    for p, q in zip(ys, ys[1:]): coupling(d, (x, p-2, z), u_); pipe('extinguishing_main', [(x, p, z), (x, q-(4 if q < 23000 else 0), z)], d)
    joint((x, 23000+HN(d)+1.7, z), u_, d, blind=True)
    for y in PB[1:-1]: co2hanger(x, y, z, d)
    for i, (p, u) in enumerate(sorted(Q('block', 'extinguishing_inlet', *[((-1232, y-405, 6107), (0, 0, -1)) for y in CYL]), key=lambda q: q[0][1])):
        with cy(i): s.put(K('tube_union_27', lambda: union(M.extrude(hexagon(41), 18), M.extrude(hexagon(38), 14).translate((0, 0, 19)), cyl(33, 34, n=14))-cyl(27.3, 60, (0, 0, -1), n=14), B_), T=fr(p+u*.4, u)); end(p, -u, 27, 'union'); pipe('extinguishing_branch', [p+u*1, (p[0], p[1], 6000), (x-60, p[1], 6000), (x-60, p[1], z-34), (x-0, p[1], z-0)], 27, r=50, cuts=[((x, p[1], z), u_, d)])
CO2 = (-1900, 6440, 48)
def tubeclip(p, od):
    """one-hole strap over a small pipe on a flat arm"""
    s.put(K(f'pipe_strap_{od}', lambda: union(cut(union(cyl(od+6, 24, (0, -12, 0), 'y', n=24), box(od+6, 24, od/2+6, (0, 0, -(od/2+6)/2))), cyl(od+.4, 40, (0, -20, 0), 'y', n=24))), 'galv'), at=tuple(p))
def co2hanger(x, y, z, d):
    H = d/2+6.4; ubolt((x, y, z), (0, 1, 0), d, (0, 0, 1)); zt = 6708-.4; X = -140
    s.put(K('extinguishing_hanger', lambda: union(box(220, 50, 8, (-62, 0, 4), 1), box(8, 50, zt-z-H-8, (X, 0, (zt-z-H)/2)), box(100, 50, 9, (X-20, 0, zt-z-H-4.5), 1), xz([(X+3, 7), (X+45, 7), (X+3, 60)], -4, 4)), G), at=(x, y, z+H)); B = [fr((x+X-20+q, y, zt-9.3), (0, 0, -1)) for q in (-36, 36)]; wstuds(10, B, 9.7)
def zone_leak():
    """fuel side: leakage of the rail unit, dirty (33) and clean (34), and control air, side by side under the beams of the upper platform; dirty oil of the glands (28, 28b) and of the piston undersides (25, 25b) under the lower one, each in two halves because the supply unit stands between; the common drip connections (23, 23b); flushing oil (13)"""
    u_ = (0, 1, 0); jd = [y-300 for y in JY]
    x, z, od = MAINS['leak_dirty']; od = 89.2; a, u = conn('33', 'fuel leakage of the rail unit, dirty'); h = HN(od)+1.5; line('leak_dirty_main', (x, -420+h, z), (x, 23150, z), od, jd, ends='NB'); pipe('leak_dirty_drop_a', [(x, -420, z), (x, -935, z), (a[0], -935, z-20), (a[0], -935, 4300)], od, 'PP', r=100); pipe('leak_dirty_drop_b', [(a[0], -935, 4300), (a[0], -935, a[2]), a], od, 'PN', r=110); deckhole('leak_dirty', a[0], -935, 3840, od)
    x2, z2, _ = MAINS['leak_clean']; XC = -2060; b, u = conn('34', 'fuel leakage of rail unit and supply unit, clean'); line('leak_clean_main', (x2, -330, z2), (x2, 23030, z2), od, [j-160 for j in jd], ends='NB'); pipe('leak_clean_drop_a', [(x2, -330, z2), (x2, -455, z2), (XC, -455, z2-20), (XC, -455, 4550)], od, 'NP', r=60); pipe('leak_clean_drop_b', [(XC, -455, 4550), (XC, -455, 3250), (b[0], -455, 3050), (b[0], -455, b[2]), b], od, 'PN', r=110); deckhole('leak_clean', XC, -455, 3840, od)
    for y in PB[1:-1]: hanger((x, y-28, z), u_, od, 6708, dy=-28); hanger((x2, y+28, z2), u_, od, 6708, dy=28)
    for y in CYL[1:12:3]: mark((x, y+300, z), (0, -1, 0), od, (0, 0, -1)); mark((x2, y+500, z2), (0, -1, 0), od, (0, 0, -1))
    for nm, X, Z, d, key in (('leak_oil_from_injectors', x, z, 40, 'injector_leak_pipe'), ('leak_oil_from_tank', x2, z2, 26, 'tank_leak_pipe')):
        for i, (p, u) in enumerate(sorted(Q('fuel', nm, *[((X, y-(330 if d == 40 else 440), 6612 if d == 40 else 6640), (0, 0, -1)) for y in CYL]), key=lambda q: q[0][1])):
            with cy(i): end(p, -u, d, 'weld'); pipe(key, [p+u*.6, (X, p[1], Z)] if not (d == 26 and i == 0) else [p+u*.6, (X, p[1], p[2]-32), (X, -372, Z+30), (X, -372, Z)], d, r=30 if d == 26 else None, m='steel', cuts=[((X, p[1], Z), u_, od)] if not (d == 26 and i == 0) else [((X, -372, Z), u_, od)]); s.put(K(f'pipe_weld_{d}', lambda: wring(d, 4), G), at=tuple(p+u*4.5)) if p[2]-Z > 60 else None
    for i, (p, u) in enumerate(Q('fuel', 'fuel_relief_drain', *[((-2520, y, 6300), (0, 0, -1)) for y in (11015, 11735)])):
        y = 10800 if p[1] < 11300 else 11620; end(p, -u, 38, 'weld'); s.put(K('pipe_weld_38', lambda: wring(38, 4), G), at=tuple(p+u*4.5)); pipe('fuel_relief_pipe', [p+u*.8, (p[0], p[1], 6150), (p[0], y, 6150), (x2, y, 6140), (x2, y, z2)], 38, r=55, m='steel', cuts=[((x2, y, z2), u_, od)])
    for p, u in Q('cover', 'starting_air_drain', *[((-1505, y, 5998), (0, 0, -1)) for y in (-120, 22630)]): end(p, -u, 18, 'union'); s.put('straight_union_18', at=tuple(p)); pipe('starting_air_drain_tube', [p+u*.5, (p[0], p[1], p[2]-70), (x, p[1], p[2]-70), (x, p[1], z)], 18, r=40, m='copper', cuts=[((x, p[1], z), u_, od)])
    # drips of the 14 tundishes on the cylinder tops (cover): off the deck, over the three mains, into two collecting pipes and down into the drain main of the glands
    k1_ = K('drip_sleeve_48', lambda: tube(60, 48.8, 60).translate((0, 0, -30)), 'rubber'); k3_ = K('drip_sleeve_short_48', lambda: tube(60, 48.8, 50).translate((0, 0, -25)), 'rubber'); k2_ = K('drip_sleeve_band_48', lambda: tube(64, 60.2, 10).translate((0, 0, -5)), 'stainless'); xc, zc, dc = -2110, 6570, 60
    def sleeve(p, d, k=None, e=21): s.put(k or k1_, T=fr(p, d)); [s.put(k2_, T=fr(tuple(V3(*p)+V3(*d)*q), d)) for q in (-e, e)]
    for y0_, y1_, yd in ((170, 10800, 170), (13230, 23300, 22985)):
        line('tundish_drain_main', (xc, y0_, zc), (xc, y1_, zc+8), dc, [5300 if y0_ < 9000 else 17900], ends='NB' if y0_ < 9000 else 'BB'); zq = zc+8*(yd-y0_)/(y1_-y0_)
        pipe('tundish_drain_drop_a', ([(xc, y0_, zc), (xc, yd-110, zc-1)] if y0_ < 9000 else [(xc, yd, zq)])+[(xc, yd-110 if y0_ < 9000 else yd, 4300)], dc, 'NP', cuts=[] if y0_ < 9000 else [((xc, yd, zq), u_, dc)]); ye = yd-110 if y0_ < 9000 else yd
        pipe('tundish_drain_drop_b', [(xc, ye, 4300), (xc, ye, 3720), (-1960, ye, 3600), (-1960, ye, 3470)], dc, 'PN', cuts=[((-1960, ye, 3470), u_, 60)]); deckhole('tundish_drain', xc, ye, 3840, dc)
        for y in PB[1:-1]:
            if y0_+60 < y < y1_-60: hanger((xc, y+56, zc+8*(y+56-y0_)/(y1_-y0_)), u_, dc, 6708, dy=56)
    for i, y in enumerate(CYL):
        yt = y+632.5; zm = zc+8*((yt if i < 13 else 23010)-(170 if i < 7 else 13230))/(10610 if i < 7 else 10070); yy = yt+15 if i < 13 else 23010; p, u = min(Q('cover', 'tundish_drain', *[((-765, q+632.5, 7165), (0, 0, -1)) for q in CYL]), key=lambda q: abs(q[0][1]-yt)); d0 = [(-765, yt, 7056), (-850, yt+15, 7055)] if i < 13 else [(-765, yt, 7056), (-825, 23310, 7055), (-825, yy, 7055)]
        with cy(i):
            sleeve(tuple(p+u*9), (0, 0, -1), k3_, 17)      # short, so that it slides down off the joint before the bend
            pipe('tundish_drain_pipe', [p+u*1, *d0, (-1150, yy, 7054)], 48); sleeve((-1150.5, yy, 7054), (-1, 0, 0)); pipe('tundish_drain_branch', [(-1151, yy, 7054), (-1350, yy, 7050), (-1350, yy, 6684), (xc, yy, 6672), (xc, yy, zm)], 48, cuts=[((xc, yy, zm), u_, dc)])
    # control air
    x, z, od = MAINS['control_air']; ys = [-270]+[y-60 for y in JY]+[23200]
    for p, q in zip(ys, ys[1:]): coupling(od, (x, p-2, z), u_); pipe('control_air_main', [(x, p, z), (x, q-(4 if q < 23200 else 0), z)], od)
    joint((x, 23200+HN(od)+1.7, z), u_, od, blind=8)
    for y in PB: hanger((x, y, z), u_, od, 6708) if -300 < y < 23000 else None
    # under the lower platform
    beam = [y for y in PB if y < 8000 or y > 13500]
    for nm, (x, z, od), lo, hi, nrs, what, zb, port_, fb in (('gland_drain', (-1960, *MAINS['gland_drain'][1:]), (-770, 8950), (12990, 23520), ('28b', '28'), 'dirty oil of the piston rod glands', 3543.9, 'gland_drain', (48, 0)), ('under_piston_drain', MAINS['under_drain'], (-150, 9060), (13120, 23300), ('25b', '25'), 'dirty oil from the piston undersides', 3501.2, 'dirty_oil_drain', (34, 505))):
        zg = z-30 if nm == 'gland_drain' else z-14; P_ = sorted(Q('block', port_, *[((-1168, y+fb[1], 4893 if fb[1] == 0 else 4900), (-1, 0, 0)) for y in CYL]), key=lambda q: q[0][1])
        for half, (y0, y1) in enumerate((lo, hi)):
            js = [1300, 4900, 7000] if half == 0 else [15000, 18500, 21700]; js = [j+(0 if nm == 'gland_drain' else 400 if j == 7000 else 200 if j < 18000 or j > 19000 else -230) for j in js]; line(nm+'_main', (x, y0, zg), (x, y1, zg), od, js, ends='BB')
            nr = nrs[half]; a, u = conn(nr, what); ye = a[1]
            if nm == 'gland_drain': pipe('gland_drain_outlet', [(x, ye+(0 if half else 0), zg), (x-200, ye, zg-4), (-4090, ye, zg-46), (a[0]+90, ye, a[2]-17), a], od, r=60, cuts=[] if 0 else [((x, ye, zg), u_, od)]) if 0 else pipe('gland_drain_outlet', [(x, ye+(60 if half == 0 else -60), zg), (x, ye, zg), (-4090, ye, zg-40), a], od, r=58) if 0 else pipe('gland_drain_outlet', [(x-20, ye+(20 if half == 0 else -20), zg), (-2100, ye, zg-4), tuple(a-u*70), a], od, r=60, cuts=[((x, ye, zg), u_, od)])
            else: pipe('under_piston_drain_outlet', [(x-20, ye, zg-16), (-3900, ye, zg-34), tuple(a-u*110), a], od, r=80, cuts=[((x, ye, zg), u_, od)])
            for y in beam[1:]:
                if min(y0, y1)-80 < y < max(y0, y1)+(80 if nm == 'gland_drain' else 0) and (half == 0) == (y < 9500): hanger((x, y, zg), u_, od, 3548) if nm == 'gland_drain' else hanger((x, y, zg), u_, od, zb-.6, slope=-.427, b=36)
            yb = min(beam, key=lambda q: abs(q-ye)); X = -3300; zq = zg-4+(a[2]-u[2]*70-zg+4)*(X+2100)/(a[0]-u[0]*70+2100) if nm == 'gland_drain' else zg-16-18*(x-20-X)/(x-20+3900)
            strap_out(X, ye, yb, zq+0, od)
        for i, (p, u) in enumerate(P_):
            with cy(i):
                d, _ = fb; y = p[1]; end(p, -u, d, 'socket'); s.put(K(f'drain_socket_{d}', lambda: union(M.extrude(hexagon(1.6*d+8), 26), cyl(1.25*d, 40, n=16))-cyl(d+.4, 90, (0, 0, -10), n=20), G), T=fr(p+u*.6, u)); p0 = p+u*4
                if d == 48:
                    if i == 6: P2 = [(-1262, y, p[2]), (-1262, 10180, 4870), (-1500, 10160, 4745), (-1500, 9000, 4700), (-1700, 8830, 4500), (-1700, 8830, 3640), (x, 8830, zg+10), (x, 8830, zg)]
                    elif i == 7: P2 = [(-1262, y, p[2]), (-1262, 13130, 4860), (-1262, 13130, 4440), (-1700, 13130, 4410), (-1700, 13130, 3640), (x, 13130, zg+10), (x, 13130, zg)]
                    else: P2 = [(-1262, y, p[2]), (-1262, y+150, 4860), (-1262, y+150, 4440), (-1700, y+150, 4410), (-1700, y+150, 3640), (x, y+150, zg+20), (x, y+150, zg)]
                else: P2 = [(-1262, y, p[2]), (-1300, y, 4870), (-1566, y, 4740), (-1566, 10220, 4730), (-1580, 9700, 4718), (-1580, 9060, 4700), (-1762, 8970, 4300), (-1762, 8970, 3560), (x, 8970, zg+20), (x, 8970, zg)] if i == 6 else [(-1262, y, p[2]), (-1262, y, 4440), (-1540, y, 4380), (x+10, y, zg+60), (x, y, zg)]
                pipe(nm+'_branch', [p0]+P2, d, r=50, cuts=[((x, P2[-1][1], zg), u_, od)])
    # the two common drips
    for nr, what, X, yk in (('23', 'drip oil, exhaust side: the oil main is emptied here', 2300, 11375), ('23b', 'drip oil, fuel side', -2300, 11375)):
        sg = 1 if X > 0 else -1; zz = -680; h = block((X, yk, zz), (0, 0, 1), 34, (-sg, 0, 0)); L_ = abs(X)-h-.2-2240.2
        s.put(K('drip_pipe_bracket', lambda: union(box(8, 80, 68, (L_-4, 0, 0), 1), box(10, 44, 180, (5, 24, 0), 1), *[box(L_-9, 40, 8, ((L_-9)/2+4.5, 20, q*30), .5) for q in (-1, 1)]), G), T=fr((sg*2240.2, yk, zz), (0, 0, sg), (sg, 0, 0)))
        B = [fr((sg*2250.4, yk+24, zz+q*70), (sg, 0, 0)) for q in (-1, 1)]; wstuds(12, B, 10.4, '_drip')
        a, u = conn(nr, what); pipe('drip_drain_pipe', [a, (X, yk, 420)], 34); tundish((X, yk, 420), 34, 90); s.port('deck_hole_drip_0', (X, yk, 0), (0, 0, 1), 'hall', 60, 'drip pipe goes through the floor plates')
    lx, lz, ld = MAINS['lube_main']; s.put('weld_boss', T=fr((lx, 11375, lz-ld/2), (0, 0, -1))); cock((lx, 11375, lz-ld/2-55), (0, 0, -1), 14, (1, 0, 0)); pipe('oil_main_drain_tube', [(lx, 11375, lz-ld/2-88), (lx, 11375, 2300), (2300, 11375, 2200), (2300, 11375, 500)], 14, r=50, m='steel')
    # leakage of the supply unit's servo pumps: two outlets side by side at the floor in the end face of their gear casing, along the wall over the doors (which stay free over their full width), down between two doors
    zf, yb, y0 = 3020, 13180, 12195; zq = zf-20*(yb-y0-HN(114)-30)/(13525-y0-HN(114)-30); zs = zq-57-6-.6; zd_ = zs+.6+6+30
    slope_bracket(zs, yb, -1, 1945+50-wallo(zs), 150, 80)
    for nr, what, od, x0, yd, zd in (('37a', 'servo oil leakage of the supply unit, clean', 114, -1740, 13525, 2050), ('37b', 'servo oil leakage of the supply unit, dirty', 60, -1945, 13407, None)):
        a, u = conn(nr, what); yj = y0+HN(od)+30; zc = zq if zd else zd_; sl = 20/(yd-yj); z0 = zc+sl*(yb-yj); z1 = z0-20
        s.port('servo_leakage_out', (x0, y0, z0), (0, 1, 0), 'fuel', od, f'{what}: please cut a hole of {od-10} in the end face of the servo gear casing here, my stub is welded to it'); end((x0, y0+.6, z0), (0, -1, 0), od, 'weld'); s.put(K(f'pipe_weld_{od}', lambda: wring(od), G), T=fr((x0, y0+5.2, z0), (0, 1, 0)))
        low = [(a[0], yd, 2250), (a[0], a[1], zd)] if zd else []
        pipe('servo_leakage_stub', [(x0, y0+.4, z0), (x0, yj, z0)], od, 'NP'); pipe('servo_leakage_pipe', [(x0, yj, z0), (x0, yj+HN(od)+40, z0), (x0, yd, z1), (a[0], yd, z1-25), *low, a], od, 'PN')
        ubolt((x0, yb, zc), u_, od, (0, 0, -1))
        if zd: alarm('LS2055A', (a[0]-57, a[1], 1800), (-1, 0, 0)); alarm('LS2085A', (a[0]-57, a[1], 1500), (-1, 0, 0))
    # flushing oil of the filter
    a, u = conn('13', 'flushing oil of the automatic filter'); p, u = Q('fuel', 'filter_flushing_oil', ((-2725, 8000, 4100), (-1, 0, 0)))[0]; end(p, -u, 25, 'union'); xk = -2860; s.put(K('tube_union_34', lambda: union(M.extrude(hexagon(50), 22), cyl(42, 36, n=16))-cyl(34.4, 60, (0, 0, -1), n=16), 'brass'), T=fr(p+u*.4, u)); pipe('filter_flushing_pipe', [p+u*1, (xk, p[1], p[2]), (xk, 7700, p[2]), (xk, 7700, a[2]+10), (xk, a[1], a[2]+8), a], 34, r=38); deckhole('filter_flushing', xk, 7700, 3840, 34); strap_out(-3300, a[1], 7790, a[2]+8*(a[0]+3300)/(a[0]-xk), 34)
    s.port('conn_41', tuple(V3(*MK['41']['at'])), tuple(MK['41']['facing']), 'hall', 219, 'starting air in, 25 or 30 bar: flange, gasket and bolts stand in the solids of cover')
    for nr in ('29', '29b', '29c', '29d'): s.port('conn_'+nr, tuple(V3(*MK[nr]['at'])), (0, 0, -1), 'hall', 610, 'system oil out of the bedplate into the tank under the engine: the flange is the bedplate\'s')
    for p, u in Q('bedplate', 'oil_pan_drain'): end(p, -u, 600, 'conn')
def strap_out(X, y, yb, z, od):
    """hanger for a pipe that runs outboard beside a beam: plate under the beam's flange, arm along the engine, strap down"""
    zt = 3548-.4; H = max(od/2+max(6, .05*od), 30 if od < 40 else 0); h = zt-(z+H+.4); dy = yb-y; ubolt((X, y, z), (1, 0, 0), od, (0, 0, 1))
    s.put(K(shaped(f'outrigger_hanger_{round(od)}', (round(h, 1), round(dy))), lambda: union(box(60, 2*(od/2+34), 8, (0, 0, 4), 1), box(60, 90, 10, (0, dy, h-5), 1), hull(box(8, 40, 1, (0, 0, 7.5)), box(8, 60, 1, (0, dy, h-9.5)))), G), at=(X, y, z+H+.4)); wstuds(12, [fr((X+q*20, yb+q*26, zt-10.3), (0, 0, -1)) for q in (-1, 1)], 10.7)
# ---------------------------------------------------------------- tubes of the exhaust valves, control air, vents and the rest
def zone_valves():
    """spring air, leak oil and lubricating oil of every exhaust valve: three tubes side by side from the cage over the cover, down between cover and rail box, out through the block's shoulder. A union at the cover's edge and one above the platform: the upper part comes off with the cover"""
    NM = ('spring_air', 'leak_oil', 'actuator_oil'); P = {}
    for nm in NM: q = [x for x in PT if x['sub'] == 'valve' and x['name'] == nm]; P[nm] = (V3(*q[0]['at']), V3(*q[0]['to'])) if q else {'spring_air': (V3(-192.5, -173.3, 10150), V3(-.743, -.669, 0)), 'leak_oil': (V3(-243.4, -88.6, 10378), V3(-.94, -.342, 0)), 'actuator_oil': (V3(-243.4, 88.6, 10378), V3(-.94, .342, 0))}[nm]
    xs, zr, xd, xo, xe = -505, 9560, -1012, -1224, -1350; Yi = dict(spring_air=-112, leak_oil=-80, actuator_oil=-48); XC = dict(spring_air=-914, leak_oil=-882, actuator_oil=-850); YD = dict(spring_air=590, leak_oil=622, actuator_oil=654); UX = dict(spring_air=-700, leak_oil=-770, actuator_oil=-700)
    U22 = K('tube_union_22', lambda: union(M.extrude(hexagon(32), 18), M.extrude(hexagon(30), 14).translate((0, 0, 19)), cyl(26, 34, n=14))-cyl(22.3, 60, (0, 0, -1), n=14), B_); S22 = K('straight_union_22', lambda: union(M.extrude(hexagon(32), 20, ).translate((0, 0, -30)), M.extrude(hexagon(34), 22).translate((0, 0, -9)), M.extrude(hexagon(32), 20).translate((0, 0, 14)), cyl(28, 66, (0, 0, -33), n=14))-cyl(22.3, 80, (0, 0, -40), n=14), B_)
    DJ = -62      # lower part 62 forward: the jack of the tie rod behind needs 255 round its axis up to Z 8030
    for i, y in enumerate(CYL):
        with cy(i):
            for j, nm in enumerate(NM):
                q0, u = P[nm]; q0 = q0+V3(0, y, 0); yy = y+Yi[nm]; ys_ = -10 if i < 13 else -226; m = 'copper' if nm == 'spring_air' else 'steel'; xc, yd, xu, zu = XC[nm], y+YD[nm]+ys_, UX[nm], 8800+70*(j % 2); low1 = i == 13 and nm == 'actuator_oil'; end(q0, -u, 22, 'union'); s.put(U22, T=fr(q0+u*.4, u))
                pipe(f'valve_{nm}_a', [q0+u, q0+u*110, (xs, yy, q0[2]), (xs, yy, zr), (xu+1, yy, zr)], 22, r=70, m=m, n=12); s.put(S22, at=(xu, yy, zr), to=(1, 0, 0))
                pipe(f'valve_{nm}_b', [(xu-1, yy, zr), (xc, yy, zr)]+([(xc, yy+130, zr), (xc, yy+230, 9500), (xc, yd, 9500), (xd, yd, 9500)] if low1 else [(xc, yd, zr), (xd, yd, zr)])+[(xd, yd, zu+1)], 22, r=45, m=m, n=12); s.put(S22, at=(xd, yd, zu))
                if nm == 'spring_air': X, _, Z = *MAINS['control_air'][:1], 0, MAINS['control_air'][1]; low = [(xo, yd, 6635), (X, yd, 6635), (X, yd, Z)]; cu = [((X, yd, Z), (0, 1, 0), 48)]
                elif nm == 'leak_oil': X, Z, _ = MAINS['leak_dirty']; low = [(xo, yd, 6635), (X, yd, 6635), (X, yd, Z)]; cu = [((X, yd, Z), (0, 1, 0), 89)]
                else: X, Z, _ = XH; yl = y+430; yw = y+320; low = [(xo, yd, 6640), (xe, yd, 6600), (xe, yd, 6170), (xe, yl, 6000), (xe, yl, 5040), (xe, yw, 4930), (X, yw, 4800), (X, yw, Z)]; yd_ = low[-1][1]; cu = [((X, yd_, Z), (0, 1, 0), 168)]
                pipe(f'valve_{nm}_c', ([(xd, yd, zu-1), (xd, yd, 8340), (xd, yd+DJ, 8100), (xd, yd+DJ, 7165), (xo, yd+DJ, 7165), (xo, yd+DJ, 7100), (xo, yd, 6960)] if i < 13 else [(xd, yd, zu-1), (xd, yd, 7075), (xo, yd, 7075)] if nm != 'spring_air' else [(xd, yd, zu-1), (xd, yd, 7240), (xd, yd+8, 7170), (xd, yd+8, 7075), (xo, yd+8, 7075), (xo, yd+8, 7010), (xo, yd, 6950)])+low, 22, r=45, m=m, n=12, cuts=cu)
            ys_ = -10 if i < 13 else -226; yb = y+622+ys_; xb = xd+24.7
            dj = DJ if i < 13 else 0
            s.put(K(shaped('valve_tube_bar', dj), lambda: union(*([box(8, 60, 660, (4, 0, 8670), 1), hull(box(8, 60, 1, (4, 0, 8340.5)), box(8, 60, 1, (4, dj, 8099.5))), box(8, 60, 1070, (4, dj, 7565), 1)] if dj else [box(8, 60, 9000-7030, (4, 0, (9000+7030)/2), 1)]), box(8, 60, 80, (4, dj, 7060.6), 1), box(56, 60, 12, (28, dj, 7026.7), 1), xz([(8, 7032), (50, 7032), (8, 7110)], dj-4, dj+4)), G), at=(xb, yb, 0)); studs(12, [mat((xb+34, yb+dj+a*18, 7033)) for a in (-1, 1)], 33); [s.port('tapped_hole_m12', (xb+34, yb+dj+a*18, 7020), (0, 0, 1), 'block', 12, 'M12, 24 deep, in the deck: foot of the bar for the exhaust valve tubes') for a in (-1, 1)]
            for zz, dq in ((8950, 0), (8390 if dj else 8330, 0), (8064 if dj else 7800, dj), *(((7300, 0),) if not dj else ())): multi((xd, yb+dq, zz), (0, 0, 1), 3, 32, 22, (0, 1, 0), (1, 0, 0), ov=16)
            for zz in (6892, 6200) if i < 13 else (6892,):
                if zz > 6500: multi((xo, yb, zz), (0, 0, 1), 3, 32, 22, (0, 1, 0), (1, 0, 0), ov=20); dy_ = 60 if i < 13 else 58; s.put(K(shaped('valve_tube_side_foot', dy_), lambda: union(box(30.4, 90, 60, (15.2, 0, 0), 1), box(8, dy_+97, 140, (26.4, (dy_+7)/2, 0), 1)), G), at=(xo+24.7, yb, zz)); B = [fr((-1168.5-8.2, yb+dy_+q*32, zz+v*54), (-1, 0, 0)) for q in (-1, 1) for v in (-1, 1)]; studs(12, B, 28.7)
                else: h = block((xe, y+654+ys_, zz), (0, 0, 1), 22, (1, 0, 0)); s.put(K('tube_foot_22', lambda: union(box(46, 56, 40, (23, 0, 0), 1), box(12, 194, 56, (46.7, 69, -2), 1), box(182-h-.8-41, 8, 56, ((182-h-.8+41)/2, 158.5, -2)), box(8, 56, 140, (182-h-4.8, 162, 0), 1)), G), at=(xe+h+.3, y+654+ys_, zz)); B = [fr((-1168.5-8.2, y+816+ys_, zz+q*48), (-1, 0, 0)) for q in (-1, 1)]; studs(12, B, 28.7)      # beside the opening of the door
                [s.port('tapped_hole_m12', tuple(b[:3, 3]+(8.4, 0, 0)), (-1, 0, 0), 'block', 12, 'M12, 24 deep, in the side: tubes of the exhaust valve') for b in B]
            s.port('deck_hole_valve_tubes_8516', (xd, yb, 8516), (0, 0, 1), 'gallery', 130, 'round hole for the three tubes of the exhaust valve')
            s.put(K('valve_tube_stand', lambda: union(box(48, 90, 12, (0, 0, 6), 1), box(8, 38, zr-Z_COVER1-26, (0, 0, (zr-Z_COVER1-26)/2+0)), box(60, 130, 8, (0, 0, zr-Z_COVER1-28.8), 1), bead([(-5, -17, 13), (-5, 17, 13)], 6)), G), at=(-635, y-80, Z_COVER1+.4)); bolts(12, [mat((-635, y-80+b*33, Z_COVER1+12.6)) for b in (-1, 1)], 24); multi((-635, y-80, zr), (1, 0, 0), 3, 32, 22, (0, 1, 0), (0, 0, -1))
            s.put(K('valve_tube_upright', lambda: union(box(8, 70, 1005, (4, 0, 547.5), 1), box(12, 50, 100, (-4.1, 0, 51), 1), box(28, 100, 12, (-12.5, 0, 6), 1)), G), at=(xs+24.7, y-80, Z_COVER1+.4)); bolts(10, [mat((xs+12, y-80+b*39, Z_COVER1+12.6)) for b in (-1, 1)], 24)
            for zz in (9760, 10030): multi((xs, y-80, zz), (0, 0, 1), 3, 32, 22, (0, 1, 0), (1, 0, 0))
            for a_ in (-1, 1): s.port('tapped_hole_m12', (-635, y-80+a_*33, Z_COVER1), (0, 0, 1), 'cover', 12, 'M12, 14 deep: stand of the exhaust valve tubes'); s.port('tapped_hole_m10', (xs+12, y-80+a_*39, Z_COVER1), (0, 0, 1), 'cover', 10, 'M10, 14 deep: upright of the exhaust valve tubes')
def zone_control():
    """control air (43) and, as its reserve, starting air (42) through one small unit on the block's end: strainers, reducing valves, gauges; from there the main along the fuel side, the starting valves and the bypass actuator"""
    yw = -991.5; yp = -1012; yf = -1148
    s.put(K('control_air_plate', lambda: union(box(470, 10, 520, (0, -5, 0), 2), *[cyl(30, 10.5, (x, 9.7, z), (0, -1, 0), n=16) for x in (-205, 205) for z in (-230, 230)]), 'paint_green'), at=(-300, yp, 5370)); bolts(12, [fr((-300+x, yp-10.3, 5370+z), (0, -1, 0)) for x in (-205, 205) for z in (-230, 230)], 51); [s.port('tapped_hole_m12', (-300+x, yw, 5370+z), (0, -1, 0), 'block', 12, 'M12 in the end closure: plate of the control air unit') for x in (-205, 205) for z in (-230, 230)]
    red = lambda: union(box(70, 80, 90, (0, 0, 0), 8), cyl(64, 60, (0, 0, 45), n=28), lathe([(0, 100), (26, 100), (20, 150), (12, 158), (0, 158)], 24), cyl(18, 20, (0, 0, 156), n=14), lathe([(0, -44), (29, -44), (29, -120), (18, -136), (0, -136)], 24)); K('air_reducing_valve', red, 'cast_paint')
    for nr, x, what in (('42', -190, 'starting air, 25 or 30 bar, for control and air spring in reserve'), ('43', -400, 'control air, 7 to 8 bar, from the ship\'s dryer')):
        a, u = conn(nr, what); z0 = a[2]; zr = 5420 if nr == '43' else 5420; s.put('air_reducing_valve', at=(x, yf+20, zr)); s.put(K('reducing_valve_foot', lambda: union(box(60, 66, 10, (0, 0, 0), 1), box(80, 8, 60, (0, 33.5, 0), 1)), G), at=(x, yf+20+44.2+.0+25-0+0, zr)) if 0 else s.put(K('reducing_valve_block', lambda: box(60, 65.4, 60, (0, 32.7, 0), 3), 'steel'), at=(x, yf+20+40.2, zr))
        pipe(f'control_air_inlet_{nr}', [a, (x-60, a[1], z0), (x-60, yf+20, z0+(40 if nr == '43' else 60)), (x-60, yf+20, zr), (x-35.4, yf+20, zr)] if 0 else [a, (x-(66 if nr == "43" else 75), a[1], z0), (x-(66 if nr == "43" else 75), a[1]+20, zr), (x-35.4, yf+20, zr)], 15, r=26, m='copper')
        s.gauge((x+0, yf-80+58, zr+210), (0, -1, 0), 80) if 0 else None
    pipe('control_air_link', [(-190, yf+20, 5596.4), (-190, yf+20, 5650), (-370.2, yf+20, 5650)], 22, m='copper', r=33); pipe('control_air_link_b', [(-400, yf+20, 5596.4), (-400, yf+20, 5650)], 22, m='copper', cuts=[((-400, yf+20, 5650), (1, 0, 0), 48)]); s.put(K('pipe_end_plate_48', lambda: tube(48, 21, 8), G), T=fr((-378, yf+20, 5650), (1, 0, 0))); L_ = -520
    x, z, od = MAINS['control_air']; pipe('control_air_rise', [(-378, yf+20, 5650), (-1200, yf+20, 5650), (-2152, -1040, 5650), (-2152, -1040, 6480), (-2152, -387, 6540), (x, -387, z), (x, -274, z)], od, r=48)
    h = block((-450, yf+20, 5650), (1, 0, 0), 48, (0, 1, 0)) if 0 else None
    # starting valves
    a, u = Q('cover', 'control_air_in', ((-1145, -572, 7280), (0, -1, 0)))[0]; end(a, -u, 34, 'union'); s.put(K('tube_union_34', lambda: union(M.extrude(hexagon(50), 22), cyl(42, 36, n=16))-cyl(34.4, 60, (0, 0, -1), n=16), 'brass'), T=fr(a+u*.4, u)); xk = -1204; pipe('start_pilot_air', [a+u, (a[0], a[1]-84, a[2]), (xk, a[1]-84, 7078), (xk, -250, 7078), (-1230, -190, 7078), (-1230, -190, 6820), (-1360, -190, 6800), (-1360, -190, 6660), (x, -190, 6645), (x, -190, z)], 34, r=44, m='copper', cuts=[((x, -190, z), (0, 1, 0), od)])
    # the bypass actuator: a small tube along the arms of the vent main
    a, u = Q('exhaust', 'bypass_actuator_air', ((3082, 18722, 11452), (-.574, 0, -.819)))[0]; d = 10; xl = 3146; zl = 6970.4+462.6-1+5+6.3; U10 = K('tube_union_10', lambda: union(M.extrude(hexagon(17), 12), M.extrude(hexagon(15), 10).translate((0, 0, 13)), cyl(13.6, 25, n=12))-cyl(10.4, 40, (0, 0, 5), n=12)-cyl(7, 20, (0, 0, -5), n=12), 'brass'); s.put(U10, T=fr(a+u*.4, u)); end(a, -u, 10, 'union')
    s.put('weld_boss', at=(-700, yf+20-0, 5650+24)) if 0 else None; pipe('bypass_air_tube', [(-450, yf+20, 5674), (-450, yf+20, 5700), (-450, -1290, 5700), (-450, -1290, 6440), (xl, -1330, 6440), (xl, -1330, zl), (xl, 9000, zl)], d, r=30, m='copper', n=10, cuts=[((-450, yf+20, 5650), (1, 0, 0), 48)]); s.put(K('compression_joint_10', lambda: union(M.extrude(hexagon(17), 40).translate((0, 0, -20)))-cyl(10.3, 60, (0, 0, -30), n=12), 'brass'), at=(xl, 9001, zl), to=(0, 1, 0)); pipe('bypass_air_tube_far', [(xl, 9002, zl), (xl, 10110, zl), (xl, 10140, zl+77), (3085, 10200, zl+77), (3085, 10460, zl+77), (xl, 10520, zl+77), (xl, 10560, zl), (xl, 18930, zl), (xl, 18930, 9060), (3440, 18930, 9500), (3462, 18930, 10426), (3400, 18930, 10790), (3215, 18930, 11110), (3190, a[1]+40, 11140), (3100, a[1], 11270), a+u*65, a+u*5.6], d, r=30, m='copper', n=10); s.port('deck_hole_washing_7000', (xl, -1330, 7000), (0, 0, 1), 'gallery', 30, 'air tube of the bypass actuator comes up here')
    for y in VENT_Y: tubeclip((xl, y, zl), d) if y < 18700 else None
def zone_rest():
    """vent of the crankcase (30c), oil mist samples, pressure gauge and soot drain of the exhaust receiver, fuel in and out (31, 32)"""
    a, u = Q('frame', 'crankcase_vent', ((-870, -1360, 4932), (0, 0, 1)))[0]; b, w = conn('30c', 'vent of the crankcase, to the open air'); end(a, -u, 114, 'S'); joint(a-u*1.7, -u, 114.2, b=False, gasket=False); pipe('crankcase_vent_pipe', [a+u*(HN(114.2)), (a[0], a[1], 6300), (b[0], -1700, b[2]), b], 114, r=200)
    h = block((a[0], a[1], 5500), (0, 0, 1), 114, (0, 1, 0)); yb = a[1]+h; s.put(K('vent_pipe_support', lambda: union(box(180, 12, 60, (0, 6, 0), 1), box(60, -991.5-yb-18.3, 10, (0, 9+(-991.5-yb-18.3)/2, 0), 1), box(8, -991.5-yb-18.3, 60, (0, 9+(-991.5-yb-18.3)/2, 0)), box(180, 10, 120, (0, -991.5-yb-5.3, 0), 1)), G), at=(a[0], yb+.3, 5500)); B = [fr((a[0]+q*70, -991.5-10.2, 5500+v*42), (0, -1, 0)) for q in (-1, 1) for v in (-1, 1)]; studs(16, B, 30.4); [s.port('tapped_hole_m16', tuple(c[:3, 3]+(0, 10.2, 0)), (0, -1, 0), 'block', 16, 'M16 in the end closure: arm of the crankcase vent') for c in B]
    # oil mist: one tube for two cylinders, in a rank along the wall to the detector's place at the free end
    n, pt, d, xm, zm = 7, 24, 12, -1330, 4060; SP = [(q*pt, 12, 'copper') for q in range(-3, 4)]
    for q, _, _ in SP: pipe(f'oil_mist_tube', [(xm, -900, zm+q), (xm, 23280, zm+q)], d, m='copper'); s.put(K(f'tube_blind_nut_{d}', lambda: union(M.extrude(hexagon(1.8*d), 1.3*d), cyl(1.5*d, .6*d, (0, 0, 1.2*d), n=12)), 'brass'), at=(xm, 23280.2, zm+q), to=(0, 1, 0))
    for y in [p+v for p in PLANES for v in (-560, 0, 560) if -850 < p+v < 23250]:
        h = comb((xm, y, zm), (0, 1, 0), SP, (0, 0, 1), (1, 0, 0), 'mist'); s.put(K('mist_tube_pad', lambda: cut(box(70, 40, 60, (35, 0, 0), 1), box(400, 900, 900, (-xm-h-wallo(zm)+200-.4, 0, 0)).rotate((0, 0, 0)) if 0 else xz([(-xm-h-wallo(zm)+TS*(-60)*-1*0-(z_-0)*0+(-TS*z_)*-1*1, z_) if 0 else (-xm-h-.3-wallo(zm+z_)-.2, z_) for z_ in (-40, 40)]+[(200, 40), (200, -40)], -60, 60)), G), at=(xm+h+.3, y, zm))
    for i, (p, u) in enumerate(sorted(Q('frame', 'oil_mist_sample', *[((-1255, y-330, 4230), (-1, 0, 0)) for y in CYL]), key=lambda q: q[0][1])):
        zz = zm+(i % 7-3)*pt; end(p, -u, 12, 'socket')
        with cy(i): tee_small((xm, p[1], zz), (0, 1, 0), d, (-1, 0, 0)); pipe('oil_mist_sample', [(xm-34, p[1], zz), (xm-66, p[1], zz), (xm-66, p[1], p[2]), p+u*8], d, m='copper', r=30); s.put(K('mist_socket', lambda: cut(cyl(34, 30, (-6, 0, 0), 'x', n=14)+M.extrude(hexagon(38), 14).rotate((0, 90, 0)).translate((12, 0, 0)), box(60, 90, 90, (-30, 0, 0)).rotate((0, -SL, 0)), cyl(12.4, 60, (3, 0, 0), 'x', n=12), cyl(20, 40, (-36, 0, 0), 'x', n=14)), 'brass'), at=tuple(p), rot=(0, 0, 180))
    # exhaust receiver
    (x, y, zt0), _ = Q('exhaust', 'receiver_pressure_tapping', ((1725, 23380, 11270), (0, 1, 0)))[0]; end((x, y, zt0), (0, -1, 0), 12, 'union'); X, Z, r = REC_X, REC_Z, 1012; pt_ = [(x, y+5.6, zt0), (x, y+75, zt0)]; a0 = math.degrees(math.atan2(zt0-Z, x-X)); pt_ += [(X+r*cos(q), y+75, Z+r*sin(q)) for q in np.linspace(a0+4, 200, 12)]+[(1430, y+75, 9800), (1430, y+75, 9480), (1500, y+75, 9480), (1500, y+75, 9569.8)]; pipe('receiver_gauge_tube', pt_, 12, r=36, m='copper', n=10); s.put(TU12, T=fr((x, y+.3, zt0), (0, 1, 0))); s.gauge((1500, y+90, 9650), (0, -1, 0), 100)
    for q in (140, 165, 190): e_ = V3(cos(q), 0, sin(q)); s.put(K('cladding_tube_clip', lambda: union(box(30, 26, 2, (0, 0, 1), .3), tube(17, 13.2, 14, (0, -7, 8.6), 'y', n=24)), 'galv'), T=fr(V3(X, y+75, Z)+e_*(r-9.3), e_, (0, 1, 0)))
    for p, u in Q('exhaust', 'soot_tank_drain', ((2400, 22775, 8920), (0, 1, 0))): end(p, -u, 60, 'S'); joint(p+u*1.5, -u, 60.3, b=False); s.put(K('soot_drain_nipple', lambda: tube(60.3, 52, 58, n=28), G), T=fr(p+u*(3.2+HN(60.3)), u)); cock(p+u*(1.5+HN(60.3)+60+102), u, 60, (0, 0, 1)); s.put(K('hose_cap_60', lambda: union(M.extrude(hexagon(84), 24), cyl(74, 36, n=20)), 'brass'), T=fr(p+u*(1.5+HN(60.3)+60+102+102.6), u))
    # fuel
    for nr, nm, what in (('31', 'fuel_supply', 'fuel in, from the booster unit'), ('32', 'fuel_return', 'fuel out, back to the mixing tube')):
        b, w = conn(nr, what); p, u = Q('fuel', nm, ((-3520 if nr == '31' else -3360, 8900 if nr == '31' else 9075, 3445), (-1, 0, 0)))[0]; f0 = p+u*1.6; flangeon(f0, -u, 88.9); end(p, -u, 80, 'S'); p0 = f0+u*HN(88.9); pipe(nm+'_pipe', [p0, b], 89, m='steel'); L = abs(p0[0]-b[0]); zu = 3445
        x0, x1 = min(p0[0]-70, -3520 if nr == '31' else -3600), b[0]+170; s.put(K(shaped('fuel_pipe_cladding', round(x0-x1)), lambda: cut(tube(152, 150.4, x0-x1, (x1-x0, 0, 0), 'x', n=36)), 'cladding'), at=(x0, p[1], zu)); s.put(K(shaped('fuel_pipe_lagging', round(x0-x1)), lambda: tube(150, 89.8, x0-x1-4, (x1-x0+2, 0, 0), 'x', n=30), 'lagging'), at=(x0, p[1], zu))
        xh = -3707-25-4.2; s.put(K('fuel_pipe_hanger', lambda: union(box(8, 70, 200, (0, 0, 78+128), 1), tube(172, 152.6, 30, (-15, 0, 0), 'x', n=36), hull(box(8, 70, 20, (0, 0, 110)), box(8, 40, 10, (0, 0, 82)))-cyl(153, 60, (-30, 0, 0), 'x', n=36)), G), at=(xh, p[1], zu)); wstuds(12, [fr((xh-4.2, p[1]+q*22, 3759), (-1, 0, 0)) for q in (-1, 1)], 8.4); mark((b[0]+160, p[1], zu), (1 if nr == '31' else -1, 0, 0), 89, (0, 0, -1)) if 0 else None
def zone_instruments():
    """thermometers and gauges of the mains, where the man on the platform or the floor reads them"""
    x, z, od = MAINS['lube_main']
    for y in (-150, 23450): pocket((x+od/2*.94, y, z+od/2*.342), (.94, 0, .342), 160)
    tap((x+od/2, 260, z), (1, 0, 0), face=(0, -1, 0), up=70); x, z, od = XH; pocket((x-od/2*.94, -420, z+od/2*.342), (-.94, 0, .342), 140); tap((x, -1320-od/2, 4120), (0, -1, 0), face=(-1, 0, 0), up=70)
    for nm, y, yt in (('lt_in', 11750, 11840), ('lt_out', 9640, 9500)): x, z, od = MAINS[nm]; pocket((x-od/2*.94, y, z+od/2*.342), (-.94, 0, .342), 140); tap((x-od/2, yt, z), (-1, 0, 0), face=(0, -1, 0), up=70)
    x, z, od = MAINS['ht_in']; tap((x+od/2, 10930, z), (1, 0, 0), face=(0, -1, 0), up=70)
def zone_gear_spray():
    """oil for the sprays on the gear meshes (shaft): ours. From the crosshead oil main down the crankcase wall between door 7 and the door of the gear case; a cock at the platform, unions above, below and at the foot, so that the sloping length comes off"""
    x, z, od = MAINS['crosshead_main'] if 'crosshead_main' in MAINS else (-1400, 4640, 168); Y = 10862; d = 42; a, u = Q('shaft', 'gear_spray_oil_in', ((-2137.55, 11475, 590), (-1, 0, 0)))[0]
    p1, p2 = V3(-1577, Y, 3700), V3(-2300, Y, 590); e = (p2-p1)/np.linalg.norm(p2-p1); at = lambda zz: p1+e*((zz-p1[2])/e[2]); n = V3(-e[2], 0, e[0]); n = n if n[0] > 0 else -n
    pipe('gear_spray_oil_tap', [(x, Y, z-od/2+30), (x, Y, 4445)], d, cuts=[((x, Y, z), (0, 1, 0), od)]); saddleweld((x, Y, z), (0, 1, 0), od, d, (0, 0, -1)); L = 3*d+24; T = fr((x, Y, 4370), (0, 0, 1), (-1, 0, 0))
    s.put(K(f'ball_cock_open_{d}', lambda: (union(M.extrude(hexagon(1.7*d+4), L).translate((0, 0, -L/2)) ^ union(cyl(1.9*d+8, L-2, (0, 0, -L/2+1), n=20), cyl(1.6*d, L, (0, 0, -L/2), n=20)), cyl(2.1*d+4, 1.6*d+4, (0, 0, -.8*d-2), n=20), cyl(.9*d+6, 1.4*d+10, (0, 0, 0), 'x', n=14))-cyl(d-2*WALL(d), L+4, (0, 0, -L/2-2), n=20)), 'brass'), T=T)
    s.put(K(f'cock_lever_{d}', lambda: union(box(4, 16, 90+2*d, (1.4*d+12, 0, 38+d), 1), box(6, 20, 50, (1.4*d+12, 0, 66+2*d), 2), M.extrude(hexagon(14), 9).rotate((0, 90, 0)).translate((1.4*d+13, 0, 0))), W), T=T)
    c1, c2 = at(3550), at(730)
    pipe('gear_spray_oil_upper', [(x, Y, 4295), (x, Y, 4200), tuple(p1), tuple(c1-e)], d); coupling(d, tuple(c1), tuple(e)); pipe('gear_spray_oil_slope', [tuple(c1+e), tuple(c2-e)], d); coupling(d, tuple(c2), tuple(e))
    pipe('gear_spray_oil_foot', [tuple(c2+e), tuple(p2), (p2[0], 11249, a[2])], d); coupling(d, (p2[0], 11250, a[2]), (0, 1, 0)); pipe('gear_spray_oil_elbow', [(p2[0], 11251, a[2]), (p2[0], a[1], a[2]), tuple(a+u*2)], d); s.put(K('gear_spray_oil_sleeve', lambda: tube(54, d+.4, 60).translate((0, 0, -30)), G), T=fr(tuple(a+u*1), (-1, 0, 0))); end(a, -u, d, 'union')
    for zz in (3130, 1950, 1150):
        p = at(zz); H = block(tuple(p), tuple(e), d, tuple(n)); D_ = 0
        while p[0]+n[0]*D_ < -wallo(p[2]+n[2]*D_): D_ += .1
        D_ = round(D_-.3, 1); s.put(K(shaped('gear_spray_oil_arm', (D_,)), lambda: union(box(10, 78, 50, (H+.2+5, 0, 0), 1), box(D_-H-14, 12, 50, ((D_+H)/2, 0, 0)), box(10, 110, 70, (D_-5, 0, 0), 1), *[bead([(D_-11, q*8, -24), (D_-11, q*8, 24)], 6) for q in (-1, 1)]), G), T=fr(tuple(p), tuple(e), tuple(n)))
def openbranches():
    """bore every branch through the wall of the main it leaves; pieces that then differ become kinds of their own, NAME_oN"""
    import re, collections
    no = re.compile('weld|flange|arrow|band|bolt|nut|saddle|bracket|clamp|gasket|plate'); man = {}; need = collections.defaultdict(list); miss = 0
    box_ = {n: (v[0].min(0), v[0].max(0)) for n, v in s.P.items()}; lo, hi = [], []
    for n, T, _ in s.I: a, b = box_[n]; c, h = (a+b)/2, (b-a)/2; c = T[:3, :3]@c+T[:3, 3]; h = np.abs(T[:3, :3])@h; lo.append(c-h); hi.append(c+h)
    lo, hi = np.array(lo), np.array(hi)
    for tag in [q for q in ALARM if q not in MINE]: alarm(tag, ALARM[tag]['at'], ALARM[tag]['to'])      # where wiring's place is good, my port says the hole is there
    for tag, p in ALARM.items(): o, u = MINE[tag]; u = u/np.linalg.norm(u); BORES.append((mat(tuple(o+u*2)), -u, p['od'], 16 if 'PT44' not in tag else 30, tag))
    for k_, (n_, T_, _) in enumerate(s.I):              # every welded boss (thermometer, gauge, cock) opens into the pipe it stands on
        if n_.startswith('weld_boss') or n_ == 'screwed_boss': BORES.append((mat(tuple(T_[:3, 3]+T_[:3, 2]*2)), -T_[:3, 2]/np.linalg.norm(T_[:3, 2]), 25.2 if n_ == 'screwed_boss' else 16, (14, 20, 28, 45), k_))
    for A, g, d, L, me in BORES:
        tag = me if isinstance(me, str) else None; me = -1 if tag else me
        p = A[:3, 3]
        if isinstance(L, tuple):                        # as deep as the wall is thick and no deeper
            for L in L:
                tip = cyl(d, 2, n=12).transform(fr(tuple(p+g*(L-2)), tuple(g))[:3]); pt = p+g*(L-1); J_ = [j for j in np.where((lo < pt+d).all(1) & (hi > pt-d).all(1))[0] if not no.search(s.I[j][0])]
                for j in J_:
                    if s.I[j][0] not in man: man[s.I[j][0]] = solid(*s.P[s.I[j][0]][:2])
                if not any((man[s.I[j][0]]^tip.transform(np.linalg.inv(s.I[j][1])[:3])).volume() > 20 for j in J_ if 'thermo' not in s.I[j][0]): break
        q = p+g*L; a, b = np.minimum(p, q)-d/2, np.maximum(p, q)+d/2; C = cyl(d, L, n=max(10, seg(d/2))).transform(fr(tuple(p), tuple(g))[:3]); got = 0
        for j in np.where((lo < b).all(1) & (hi > a).all(1))[0]:
            n, T, _ = s.I[j]
            if j == me or (no.search(n) and not (tag and n.startswith('control_air_plate'))): continue
            if n not in man: man[n] = solid(*s.P[n][:2])
            R_ = np.linalg.inv(T); x = C.transform(R_[:3])
            if (man[n]^x).volume() > (.785*d*d*2 if tag else 30): need[j].append((x, tuple(np.round((R_@fr(tuple(p), tuple(g)))[:3].ravel(), 1))+(d, round(L)))); got += 1
        if tag and got != 1: print('  ALARM', tag, 'walls', got, [int(v) for v in p])
        if not got and me >= 0 and not getattr(openbranches, 'quiet', 0): miss += 1; print('  no wall found for the bore of', s.I[me][0], [int(v) for v in p])
    sets = collections.defaultdict(lambda: collections.defaultdict(list))
    for j, h in need.items(): sets[s.I[j][0]][frozenset(x[1] for x in h)].append(j)
    for k, g in sets.items():
        for i, (_, js) in enumerate(g.items()):
            t = f'{k}_o{i+1}'; me = cut(man[k], [x[0] for x in need[js[0]]]); parts = [w for w in me.decompose() if w.volume() > 30]; me = (union(parts) if len(parts) > 1 else me).to_mesh(); s.P[t] = (np.asarray(me.vert_properties)[:, :3].astype(np.float32), np.asarray(me.tri_verts).astype(np.uint32), *s.P[k][2:])
            for j in js: s.I[j] = (t, *s.I[j][1:])
    print('branches opened into their mains:', len(BORES)-miss, 'of', len(BORES), 'in', len(need), 'pieces')

FAILED = []
def build(*z):
    import time, traceback
    only = os.environ.get('PIPES_ONLY'); z = [f for f in z if f.__name__ in only.split(',')] if only else z      # a quick try of some zones, nothing is saved
    for f in z:
        t = time.time(); n = len(s.I)
        try: f(); print(f.__name__, len(s.I)-n, 'pieces', round(time.time()-t, 1), 's')
        except Exception: traceback.print_exc(); print('FAILED', f.__name__); FAILED.append(f.__name__)
build(zone_oil, zone_crosshead, zone_ht, zone_lt, zone_low, zone_turbo, zone_services, zone_leak, zone_valves, zone_control, zone_rest, zone_instruments, zone_gear_spray)
print('BENDS under the radius of a long elbow, 1.5 times the nominal bore:', len(BENDS)); [print('  bend', *b_) for b_ in sorted(BENDS)]
def report():
    """which of the neighbours' ports do we meet"""
    A = np.array([e[0] for e in ENDS]); D = np.array([e[1] for e in ENDS]); from collections import defaultdict; ok, no = defaultdict(int), defaultdict(list)
    for q in PT:
        d = np.linalg.norm(A-np.array(q['at']), axis=1); k = np.flatnonzero(d < 6); hit = any(D[j]@np.array(q['to']) < -.9 for j in k); n = f"{q['sub']}.{q['name']}"
        if hit: ok[n] += 1
        else: no[n].append((round(float(d.min())), [round(v) for v in q['at']]))
    print('PORTS MET', dict(ok)); print('NOT MET', {k: (len(v), v[:2]) for k, v in no.items()})
if FAILED: sys.exit('a zone could not be laid, nothing is saved: '+' '.join(FAILED))
if not os.environ.get('PIPES_ONLY'): openbranches(); THREAD = '^('+'|'.join(sorted(THRD))+'|gland_stud_.*|screw_m6)$'; s.drill(play=.05, fast=THREAD, work=TAPW, skip=NODRILL); s.drill(play=.6, fast=THREAD, skip=NODRILL+TAPW); s.drill(play=.6, skip=NODRILL+sorted(THRD)); s.save()
report()
