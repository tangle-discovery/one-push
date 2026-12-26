"""Exhaust gas receiver, its insulation and cladding, the four gas pipes to the turbochargers, the feet, the bypass.
Main dimensions from layout.py. Everything else here (plate thicknesses, screw pitch, ring spacing, foot design) is assumed unless marked."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kit import *; from layout import *
s = Sub('exhaust'); rng = np.random.default_rng(96)
X0, Z0 = REC_X, REC_Z; R0 = REC_R; T_SH = 14                    # shell plate 14, assumed
RB = REC_CLAD-2.4; TS = 1.2; LAP = 40; RAISE = 2.1                    # sheet outside radius, thickness, overlap and how far the overlap stands up
JY = REC_JOINTS                                                 # one joint, two lengths
GAPJ = 240                                                      # half the open gap in the cladding at a joint
DR = np.array(EXH_DIR)/np.linalg.norm(EXH_DIR); P0 = np.array(EXH_P0, float)
OUTY = [y+REC_OUT['y'] for y in TC_Y]
BY_Y, BY_R = REC_BYPASS['y'], 262                              # the bypass leaves the receiver here; radius over its cladding
BYT = mat((X0, BY_Y, Z0))@mat(rot=(0, 90-REC_BYPASS['deg'], 0))@mat((0, 0, -Z0)); BYD = BYT[:3, 2]          # its own upright frame leaned over about the drum's axis; its direction
DRAIN = [1680, 8400, 14350, 21060]; DIALS = [(4700, 14), (7100, -14), (12500, 14), (19780, 14)]
INSP = [(3800, -2), (10400, 3), (17000, -4), (19390, 0)]          # inspection covers (y, angle), between the uptakes, where a man can stand
# drains at the lowest line; dial thermometers (y, angle)
YA, YB = -1046, CYL[13]+1027                                    # tangent lines of the two dished ends, as the maker's outline draws them
YTOD = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0]], float)          # turns (x, y, z) into (x, z, -y): a part turned about Z becomes one turned about Y
# the gas pipe to a turbine: straight from the drum onto the rotor axis, leaning. OT: its frame with the origin on the rotor axis and +Z up along the pipe; OV: the same turned so that +X runs down the pipe from the first flange pair (at 0)
LEAN = REC_OUT['lean']; OT = mat((TC_X, 0, TC_Z))@mat(rot=(0, -LEAN, 0)); OX, OZ = OT[:3, 0], OT[:3, 2]; ORG = np.array([TC_X, 0, TC_Z]); J1 = math.hypot(REC_OUT['x']-TC_X, REC_OUT['z']-TC_Z); J2 = J1-500
OV = OT@mat((0, 0, J1))@np.array([[0, 0, 1, 0], [0, 1, 0, 0], [-1, 0, 0, 0], [0, 0, 0, 1.]]); CXU, CZU = float((np.array([X0, 0, Z0])-ORG)@OX), float((np.array([X0, 0, Z0])-ORG)@OZ); XC, ZC = J1-CZU, CXU          # the drum's axis in OT and in OV
def dp(r, a, y): return (X0+r*cos(a), y, Z0+r*sin(a))           # a point on the drum: radius, angle from +X towards +Z, Y
def dT(r, a, y, roll=0): return aim(dp(r, a, y), (cos(a), 0, sin(a)), roll)      # seat on the drum, +Z outwards
def ringY(prof, n=96): return lathe(prof, n).transform(YTOD)    # turned about Y: outline in (radius, y), centred on the drum axis at y=0
def drumtube(ro, ri, y0, y1, n=120): return ringY([(ri, y0), (ro, y0), (ro, y1), (ri, y1)], n).translate((X0, 0, Z0))
def cyl_of(y): return int(np.argmin([abs(y-c) for c in CYL]))+1
def pieces(b, least=2e3): return [t for t in b.decompose() if t.volume() > least]
def rot_about(a): return (0, -a, 0)                             # turns a drum part from angle 0 to angle a

# ================================================================ a rolled sheet with its laps, bead and dents
def slab(P, N, t):
    """closed sheet of thickness t (an array of the grid's shape) from a grid of outer points P[i,j] and outward normals N[i,j]"""
    a, b = P.shape[:2]; V = np.concatenate([P.reshape(-1, 3), (P-N*t[..., None]).reshape(-1, 3)]); i, j = np.meshgrid(np.arange(a-1), np.arange(b-1), indexing='ij'); q = (i*b+j).ravel(); k = a*b
    F = [np.c_[q, q+b, q+b+1], np.c_[q, q+b+1, q+1], np.c_[k+q, k+q+b+1, k+q+b], np.c_[k+q, k+q+1, k+q+b+1]]
    e = np.r_[np.arange(b), np.arange(1, a)*b+b-1, (a-1)*b+np.arange(b-2, -1, -1), np.arange(a-2, 0, -1)*b]; f = np.roll(e, -1); F += [np.c_[e, k+f, k+e], np.c_[e, f, k+f]]
    F = np.concatenate(F)
    return solid(V, F)
def sm(q): q = np.clip(q, 0, 1); return q*q*(3-2*q)
def dents(L, W, seed, nd):
    """where a ladder or a spanner has struck: middle across and along, half sizes, depth"""
    g = np.random.default_rng(seed+90001); return [(g.uniform(.16, .84)*W, g.uniform(.2, .75)*L, g.uniform(28, 85), g.uniform(20, 48), g.uniform(1.6, 4.6)) for _ in range(nd)]
def wobble(U, V, L, W, seed, nd, wave):
    """what rolls, hands and heat do to thin sheet; U across (round the drum), V along. A rolled sheet bends one way only: its unevenness runs in straight lines along the drum, as the passes of the rolls left it.
    One wide shallow hollow where it was leant on; nd dents with a crease round them, the metal beside the crease pushed up a little"""
    g = np.random.default_rng(seed); p = g.uniform(0, 6.28, 4); q = U+V*g.uniform(-.03, .03); d = wave*(.75*np.sin(q/g.uniform(48, 60)+p[0])+.55*np.sin(q/g.uniform(27, 34)+p[1])*np.sin(q/190+p[2])-.75)
    d = d-g.uniform(.4, 1.5)*np.exp(-((U-g.uniform(.3, .7)*W)/g.uniform(170, 260))**2-((V-g.uniform(.35, .65)*L)/g.uniform(120, 220))**2)
    for u0, v0, sa, sb, am in dents(L, W, seed, nd): r = np.hypot((U-u0)/sa, (V-v0)/sb); d = d-am*np.clip(1-r, 0, 1)**1.2+.14*am*np.exp(-((r-1.1)/.16)**2)
    return np.clip(d, -7.5, .3)
SCREW0, SCREWP = 4.3, 360/44                                    # the screws of a girth lap stand at 4.3 degrees from the sheet's edge and every 8.18
def clear(grid, more, least, lo, hi):
    """grid lines plus further ones, none closer together than `least`; the further ones win"""
    more = sorted(q for q in more if lo < q < hi); keep = []
    for q in more:
        if not keep or q-keep[-1] >= least: keep.append(q)
    return sorted([q for q in grid if all(abs(q-w) >= least for w in keep)]+keep)
def sheet(span, L, seed=0, ylap=True, thlap=True, r=RB, nd=1, wave=.9, step=3., bead=True):
    """rolled sheet from angle 0 to span and y 0 to L, plus its overlaps over the next sheet (both ways). Local drum axes: axis = Y, angle from +X to +Z"""
    ld = math.degrees(LAP/r); W = math.radians(span)*r; D_ = dents(L, W, seed, nd); k = max(4, int(span/step)); th = list(np.linspace(0, span-.5, k+1)) if span != 90 else [0, 1.4]+[SCREW0+SCREWP*i/4 for i in range(-1, 42) if SCREW0+SCREWP*i/4 < span-1.2]+[span-.5]
    if span == 90: th = clear(th, [math.degrees((u0+q*sa)/r) for u0, _, sa, _, _ in D_ for q in (-1.15, -1, -.6, -.25, 0, .25, .6, 1, 1.15)], .35, 2, span-2)
    th += [span-.12, span+ld*.5, span+ld-.4, span+ld-.36, span+ld] if thlap else [span]
    y = clear(list(np.linspace(0, L-44, max(3, int((L-44)/62)+1))), [v0+q*sb for _, v0, _, sb, _ in D_ for q in (-1.15, -1, -.6, -.25, 0, .25, .6, 1, 1.15)] if span == 90 else [], 5, 20, L-60)+([L-34, L-31.5, L-28, L-24.5, L-21, L-17.5, L-15] if bead else []); y += [L-9, L-3, L+LAP*.5, L+LAP-9, L+LAP-8.5, L+LAP] if ylap else [L-7, L-6.5, L]
    TH, Y = np.meshgrid(np.array(th), np.array(y), indexing='ij'); arc = np.radians(TH)*r
    w = sm((Y-42)/70)*sm((L-46-Y)/70)*sm((arc-42)/80)*sm((W-24-arc)/80); R_ = r+wobble(arc, Y, L, W, seed, nd, wave)*w
    if ylap: R_ += RAISE*np.clip((Y-(L-9))/6, 0, 1)
    if thlap: R_ += RAISE*np.clip((TH-(span-.5))/.38, 0, 1)
    # between two screws the free edge of a lap gapes a little: held down at the screw, up to .8 mm open half way to the next
    if ylap: R_ += .8*np.clip((Y-L)/LAP, 0, 1)*np.sin(np.pi*(TH-SCREW0)/SCREWP)**2*((TH > SCREW0-.1) & (TH < span-1))
    if thlap: k_ = max(2, round(L/150)); R_ += .7*np.clip((TH-span)/ld, 0, 1)*np.cos(np.pi*np.clip((Y-LAP-30)/(L-LAP-90), 0, 1)*k_)**2*((Y > LAP+20) & (Y < L-44))
    if bead: q = np.abs(Y-(L-24.5))/9.5; R_ += 5.5*np.sqrt(np.clip(1-q**2, 0, 1))
    hem = np.where((Y > L+LAP-8.8) if ylap else (Y > L-6.8), 1.1, 0.)
    if thlap: hem = np.maximum(hem, np.where(TH > span+ld-.38, 1.1, 0.))
    N = np.stack([np.cos(np.radians(TH)), 0*TH, np.sin(np.radians(TH))], -1); P = N*(R_+hem)[..., None]; P[..., 1] = Y; b = slab(P, N, TS+hem)
    if thlap: a0, a1 = span-.35, span+4; b = b-M.extrude(poly([(1.2*r*cos(a), -1.2*r*sin(a)) for a in (a0, a1)]+[(.8*r*cos(a), -.8*r*sin(a)) for a in (a1, a0)]), LAP+6).transform(YTOD).translate((0, -2, 0))      # the lap's corner is notched, so that two laps never lie on each other
    return b

# ================================================================ small hardware of the cladding
s.part('cladding_screw', union(lathe([(0, 0), (6.4, 0), (6.4, 1.1), (0, 1.1)], 12), M.extrude(hexagon(8), 4.2).translate((0, 0, .9)), cyl(4.2, 12, (0, 0, -11.5), n=6)), 'stainless')
s.part('band_buckle', union(box(46, 24, 2, (0, 0, 1), .5), box(10, 27, 7, (-12, 0, 5), 1.5), box(10, 27, 7, (12, 0, 5), 1.5), cyl(6, 40, (-20, 0, 6), 'x', n=8), M.extrude(hexagon(11), 6).rotate((0, 90, 0)).translate((18, 0, 6))), 'stainless')
s.part('cladding_rivet', sphere(8) ^ box(9, 9, 3.4, (0, 0, 1.7)), 'steel')
s.part('latch_base', cut(union(box(62, 30, 2, (0, 0, 1), .5), box(34, 3, 13, (6, 11, 7)), box(34, 3, 13, (6, -11, 7)), cyl(7, 25, (14, -12.5, 9), 'y', n=10)), [cyl(5, 9, (-24, 9, -2), n=8), cyl(5, 9, (-24, -9, -2), n=8)]), 'stainless')
s.part('latch_lever', union(box(74, 17, 2.4, (-12, 0, 16), .6), box(14, 17, 2.4, (-54, 0, 17.5), .6), box(8, 6, 4, (14, 0, 14))), 'stainless')
s.part('latch_loop', union(sweep([(4, -9.5, 13), (62, -9.5, 8), (62, 9.5, 8), (4, 9.5, 13)], 4, 5, n=7), cyl(4, 19, (4, -9.5, 13), 'y', n=7)), 'stainless')
s.part('latch_hook', union(box(26, 26, 2, (70, 0, 1), .5), hull(box(4, 24, 6, (67, 0, 3)), box(3, 24, 1, (64.5, 0, 5.5)))), 'stainless')
def latch(T):
    for k in ('latch_base', 'latch_lever', 'latch_loop', 'latch_hook'): s.put(k, T=T)
    for y in (9, -9): s.put('cladding_rivet', T=T@mat((-24, y, 1.9)))
s.part('box_handle', union(sweep([(-62, 0, 3), (-62, 0, 44), (62, 0, 44), (62, 0, 3)], 11, 16, n=10), *[box(30, 26, 3, (x, 0, 1.5), .8) for x in (-70, 70)]), 'stainless')
def handle(T):
    s.put('box_handle', T=T)
    for x in (-79, 79): s.put('cladding_rivet', T=T@mat((x, 0, 2.8)))

# ================================================================ steel: the two lengths of shell, in rolled courses
def along(i, a): return P0+DR*a+np.array([0, CYL[i], 0])        # a point on the axis of stub i, a mm from the valve cage centre
def shell():
    s.part('shell_girth_weld', ringY([(R0-.3, -8), (R0+3, -3), (R0+3, 3), (R0-.3, 8)], 96), 'steel')
    s.part('shell_girth_weld_root', ringY([(R0-T_SH+.3, 5), (R0-T_SH+.3, -5), (R0-T_SH-3, 0)], 96), 'steel')
    ends = [YA]+[q for j in JY for q in (j-230, j+230)]+[YB]; k = 0
    for a, b in zip(ends[::2], ends[1::2]):
        w = [p for p in PLANES if a+300 < p < b-300 and all(abs(p-o) > 340 for o in OUTY)]
        w = [a]+sorted(w+[o+420 for o in OUTY if a+300 < o+420 < b-300])+[b]
        for y0, y1 in zip(w, w[1:]):
            q = drumtube(R0, R0-T_SH, y0+(.2 if y0 != a else 0), y1-(.2 if y1 != b else 0), 96); h = [cyl(602, 1050, along(i, 1250), tuple(DR), n=48) for i in range(N) if y0-320 < CYL[i] < y1+320]+[cyl(622, CZU-J1-300, tuple(ORG+OZ*J1+(0, o, 0)), tuple(OZ), n=64) for o in OUTY if y0-330 < o < y1+330]+[cyl(408, 400, tuple(np.array([X0, BY_Y, Z0])+BYD*800), tuple(BYD), n=48)]*(y0 < BY_Y < y1)+[cyl(61, 200, (X0, d, Z0-R0-100), n=20) for d in DRAIN if y0 < d < y1]+[cyl(20.4, 200, dp(R0-100, a, d), (cos(a), 0, sin(a)), n=14) for d, a in DIALS if y0 < d < y1]
            k += 1; n = s.part(f'receiver_shell_course_{k:02d}', max(pieces(cut(q, h)), key=lambda t: t.volume()).translate((0, -y0, 0)), 'hot_steel'); s.cylno = cyl_of((y0+y1)/2); s.put(n, at=(0, y0, 0))
            if y1 != b: s.put('shell_girth_weld', at=(X0, y1, Z0)); s.put('shell_girth_weld_root', at=(X0, y1, Z0))
            s.cylno = 0
shell()

# ================================================================ what goes through the cladding: cutters, with their reach in y and angle
CUT = []                                                        # (solid, y0, y1, a0, a1)
R_STUBCLAD, R_OUTCLAD = 372, 392
for i in range(N): CUT.append((cyl(2*R_STUBCLAD+6, 1300, along(i, 1150), tuple(DR), n=72), CYL[i]-380, CYL[i]+380, 145, 212))
for o in OUTY: CUT.append((cyl(2*R_OUTCLAD+6, CZU-J1-60, tuple(ORG+OZ*(J1-100)+(0, o, 0)), tuple(OZ), n=72), o-400, o+400, 299, 359))
FEET = REC_FEET
F0, F1 = -640, 430; FW = 105                                    # the foot's neck in x about the drum axis, and its half width along Y
for y, k in FEET: CUT.append((bx((X0+F0, y-FW, Z0-1200), (X0+F1, y+FW, Z0-600)), y-FW, y+FW, 228, 304))
LUGS = [-300, 1260, 2940, 4620, 6980, 8820, 10240, 12330, 14770, 16450, 17950, 19810, 21490, 22400]
for y in LUGS: CUT.append((box(150, 60, 400, (X0, y, Z0+1040)), y-30, y+30, 84, 96))
EXTRA = []                                                      # further openings, as tests on (x-X0, y, z-Z0)
CUT.append((cyl(2*BY_R+6, 600, tuple(np.array([X0, BY_Y, Z0])+BYD*600), tuple(BYD), n=64), BY_Y-270, BY_Y+270, REC_BYPASS['deg']-16, REC_BYPASS['deg']+16)); EXTRA.append(lambda x, y, z, m: x*BYD[0]+z*BYD[2] > 0 and math.hypot(x*BYD[2]-z*BYD[0], y-BY_Y) < BY_R+m)
for y, a in DIALS: CUT.append((cyl(40, 300, dp(R0-20, a, y), (cos(a), 0, sin(a)), n=24), y-20, y+20, a-1, a+1)); EXTRA.append(lambda x, y_, z, m, y=y, a=a: abs(y_-y) < 40+m and abs(math.degrees(math.atan2(z, x))-a) < 2.2+m/18)
for y in DRAIN: CUT.append((cyl(90, 400, (X0, y, Z0-1200), n=32), y-45, y+45, 267, 273)); EXTRA.append(lambda x, y_, z, m, y=y: z < 0 and math.hypot(x, y_-y) < 45+m)
def uncut(y0, y1, a0, a1):
    return [b for b, p, q, c, d in CUT if q > y0 and p < y1+LAP and abs(((c+d)/2-(a0+a1)/2+180) % 360-180) < (d-c)/2+(a1-a0)/2+3]
def hit(p, m=9):                                                # is a point of the drum inside an opening?
    q = np.array(p, float)
    for i in range(N):
        v = q-P0-(0, CYL[i], 0)
        if abs(v[1]) < 420 and q[0] < X0 and np.linalg.norm(v-DR*(v@DR)) < R_STUBCLAD+m: return True
    if q[0] > X0 and any(abs(q[1]-y) < 320+m and abs(math.degrees(math.atan2(q[2]-Z0, q[0]-X0))-a) < 22+m/18 for y, a in INSP): return True
    return any((q-ORG)@OZ < CZU and math.hypot(q[1]-o, (q-ORG)@OX) < R_OUTCLAD+m for o in OUTY) or any(abs(q[1]-y) < FW+m and F0-m < q[0]-X0 < F1+m and q[2] < Z0-600 for y, k in FEET) or any(abs(q[1]-y) < 30+m and abs(q[0]-X0) < 75+m and q[2] > Z0 for y in LUGS) or any(f(q[0]-X0, q[1], q[2]-Z0, m) for f in EXTRA)

# ================================================================ cladding of the drum: courses between seams at cylinder +-500, open at the joints
YC0, YC1 = YA-70, YB+70; courses = []; start = None
marks = [YC0]+[c+q for c in CYL for q in (-500, 500)]+[YC1]
for a, b in zip(marks, marks[1:]):
    j = [q for q in JY if a <= q <= b]; a = start or a; start = None
    if j:
        if j[0]-GAPJ-a >= 300: courses.append((a, j[0]-GAPJ, 'end'))
        else: courses[-1] = (courses[-1][0], j[0]-GAPJ, 'end')
        if b-j[0]-GAPJ >= 300: courses.append((j[0]+GAPJ, b, ''))
        else: start = j[0]+GAPJ
    else: courses.append((a, b, 'end' if b == YC1 else ''))
def screwrow(pts):                                              # (radius, angle, y)
    for r, a, y in pts:
        if not hit(dp(r, a, y)): s.put('cladding_screw', T=dT(r, a, y, rng.uniform(0, 360)))
def carrier(y, starts=30):
    for q in (0, 180):
        H = uncut(y-17, y+17-LAP, q+13, q+193)
        if H:
            for t in pieces(cut(move(CARRIER, (X0, y, Z0), rot_about(q+13)), H)): s.put(s.part(f'cladding_carrier_piece_{len(s.P)}', t.translate((0, -y, 0)), 'galv'), at=(0, y, 0))
        else: s.put('cladding_carrier_ring', at=(X0, y, Z0), rot=rot_about(q+13))
    for i in range(12):
        if not hit(dp(RB+1.4, 30*i+4, y), 30): s.put('carrier_standoff', T=dT(R0+.2, 30*i+4, y, 90))
def halfring(prof, gap=1.): return ringY(prof) ^ box(4000, 4000, 2000, (0, 0, 1000+gap/2))
CARRIER = halfring([(R0+84, -2), (R0+84, 2), (R0+97, 2), (R0+97, 16), (R0+101.5, 16), (R0+101.5, -2)]); s.part('cladding_carrier_ring', CARRIER, 'galv')
s.part('carrier_standoff', union(cyl(12, 83.4, (0, 0, .2), n=8), box(34, 34, 4, (0, 0, 2.2), 1), box(30, 8, 10, (0, 0, 78))), 'galv')
BANDS = []; variants = {}
def cladding():
    for ci, (y0, y1, kind) in enumerate(courses):
        L = y1-y0; A = L > 900; ph = (45 if A else 72)+[0, 7, -6, 3][ci % 4]; end = kind == 'end'; s.cylno = cyl_of((y0+y1)/2)
        for q in range(4):
            a0 = ph+90*q; H = uncut(y0, y1, a0, a0+90); v = int(rng.integers(0, 4 if A else 3))
            if H:
                b = max(pieces(cut(move(sheet(90, L, 1000+ci*4+q, not end, bead=y1 != YC1), (X0, y0, Z0), rot_about(a0)), H)), key=lambda t: t.volume()); s.put(s.part(f'cladding_sheet_cut_{ci+1:02d}_{q+1}', b.translate((0, -y0, 0)), 'cladding'), at=(0, y0, 0))
            else:
                key = (round(L), end, v)
                if key not in variants: variants[key] = s.part(f'cladding_sheet_{round(L)}_{"end_" if end else ""}{"abcd"[v]}', sheet(90, L, 7*len(variants)+3, not end, nd=[0, 1, 0, 2][v], bead=y1 != YC1), 'cladding')
                s.put(variants[key], at=(X0, y0, Z0), rot=rot_about(a0))
            k = max(2, round(L/150)); screwrow([(RB+RAISE, a0+90+math.degrees(LAP*.4/RB), y0+LAP+30+(L-LAP-90)*(i+.5)/k) for i in range(k)])       # lengthwise lap
        yy = y1+LAP*.4 if not end else y1-46; m = 44                                                                                        # girth lap, about 150 apart
        screwrow([(RB+(RAISE if not end else 0), a, yy) for a in (ph+4.3+360*i/m for i in range(m)) if 2.6 < (a-ph) % 90 < 89])
        BANDS.extend([(y0+62, ph), (y1-70, ph)] if A else [(y0+L*.36, ph), (y0+L*.76, ph)] if L > 450 else [(y0+L*.5, ph)])
        if ci == 0: carrier(YA+18)
        elif courses[ci-1][2] == 'end': carrier(y0+26)
        carrier(y1-2 if not end else y1-46 if y1 != YC1 else YB-18); s.cylno = 0
def band0():                                                    # stainless band that rides over the four lengthwise laps
    lo, hi = RB+1.5, RB+4.6; P = [(90*j+a, r) for j in range(4) for a, r in [(-.9, lo), (-.4, hi), (2.4, hi), (2.8, lo)]+[(a, lo) for a in np.arange(6, 88, 3.4)]]
    o = np.array([(r*cos(a), -r*sin(a)) for a, r in P]); i = np.array([((r-.9)*cos(a), -(r-.9)*sin(a)) for a, r in P]); return M.extrude(poly(o, [i]), 19).translate((0, 0, -9.5)).transform(YTOD)
def bands():
    b0 = band0(); s.part('cladding_band', b0, 'stainless')
    for j, (y, ph) in enumerate(BANDS):
        s.cylno = cyl_of(y); H = uncut(y-10, y+10-LAP, 0, 359.9)
        if H:
            for k, e in enumerate(pieces(cut(move(b0, (X0, y, Z0), rot_about(ph)), H), 4000)): s.put(s.part(f'cladding_band_piece_{j+1}_{k+1}', e.translate((0, -y, 0)), 'stainless'), at=(0, y, 0))
        else: s.put('cladding_band', at=(X0, y, Z0), rot=rot_about(ph))
        for a in (22+17*(j % 3), 128+11*(j % 2), 325):
            if not hit(dp(RB+1.4, a, y), 95): s.put('band_buckle', T=dT(RB+1.6, a, y, 90))
        s.cylno = 0
cladding(); bands()

# ================================================================ stiffening rings, and wool: pressed mats laid in quarters under the sheets
RINGS = [y for y in [c+q for c in CYL for q in (-640, 640)] if all(abs(y-j) > 280 for j in JY)]
def stiffeners():
    b = halfring([(R0+.6, -8), (R0+62, -8), (R0+62, -38), (R0+74, -38), (R0+74, 38), (R0+62, 38), (R0+62, 8), (R0+.6, 8)]); s.part('stiffening_ring_half', b, 'hot_steel')
    for y in RINGS:
        s.cylno = cyl_of(y)
        for q in (0, 180):
            H = uncut(y-40, y+40-LAP, q+7, q+187)
            if H:
                for t in pieces(cut(move(b, (X0, y, Z0), rot_about(q+7)), H), 2e4): s.put(s.part(f'stiffening_ring_piece_{len(s.P)}', t.translate((0, -y, 0)), 'hot_steel'), at=(0, y, 0))
            else: s.put('stiffening_ring_half', at=(X0, y, Z0), rot=rot_about(q+7))
        s.cylno = 0
def wool():
    base = {}; quarter = M.extrude(poly([(1, -1), (3000, -1), (3000, -3000), (1, -3000)]), 9000).translate((0, 0, -100)).transform(YTOD)
    for ci, (y0, y1, kind) in enumerate(courses):
        s.cylno = cyl_of((y0+y1)/2); a, b = max(y0, YA)+38, min(y1-(46 if kind == 'end' else 0), YB-18)-20; e = [a]+[q for r_ in RINGS if a < r_ < b for q in (r_-40, r_+40)]+[b]
        for u, w in zip(e[::2], e[1::2]):
            if w-u < 50: continue
            for q in range(4):
                a0 = 20+90*q; H = uncut(u, w-LAP, a0, a0+90); key = round(w-u)
                if key not in base: base[key] = ringY([(R0+.35, 0), (R0+88, 0), (R0+93, 6), (R0+93, w-u-6), (R0+88, w-u), (R0+.35, w-u)], 180) ^ quarter
                if H:
                    for t in pieces(cut(move(base[key], (X0, u, Z0), rot_about(a0)), H), 1e5): s.put(s.part(f'wool_mat_cut_{len(s.P)}', t.translate((0, -u, 0)), 'lagging'), at=(0, u, 0))
                else: s.put(s.kind(f'wool_mat_{key}', lambda: base[key], 'lagging'), at=(X0, u, Z0), rot=rot_about(a0))
        s.cylno = 0
stiffeners(); wool()

# ================================================================ inlet stubs: pipe, weld, flange, wool, sheet, collar, removable box, thermocouple
TX = aim(tuple(P0), tuple(DR)); INV = np.linalg.inv(TX)         # stub frame of a cylinder: +Z along the stub, X along the engine, Y upwards
DRUM = lambda r: cyl(2*r, 3000, (X0, -1500, Z0), 'y', n=180).transform(INV[:3, :])
def onto(r, a, R):                                              # s where the line at radius r, angle a round the stub meets the drum of radius R, and the drum's normal there (stub frame)
    c = INV@np.array([X0, 0, Z0, 1.]); y = r*sin(a); h = math.sqrt(R*R-(y-c[1])**2); s_ = c[2]-h; p = np.array([r*cos(a), y, s_]); return p, np.array([0, y-c[1], s_-c[2]])/R
def saddle(ri, ro, r0, r1, h=0):                                # flat collar lying on the drum round the stub, with an upstand of height h
    b = tube(2*ro, 2*ri, 1300, (0, 0, 1000), n=72) ^ (DRUM(r1)-DRUM(r0))
    if h: b = b+(tube(2*ri+3, 2*ri, 1300, (0, 0, 1000), n=72) ^ (DRUM(r0+h)-DRUM(r0)))+(tube(2*ro, 2*ro-5, 1300, (0, 0, 1000), n=72) ^ (DRUM(r1+2.6)-DRUM(r0)))+(tube(2*ri+9, 2*ri, 1300, (0, 0, 1000), n=96) ^ (DRUM(r0+h)-DRUM(r0+h-7)))
    return max(pieces(b, 1), key=lambda t: -t.bounding_box()[2]*1e6+t.volume())
S1 = EXH_REC_S; F = EXH_FL
def first(b): return min(pieces(b, 5e4), key=lambda t: t.bounding_box()[2])
s.part('stub_flange', cut(lathe([(F['id']/2, S1+1.5), (345, S1+1.5), (345, S1+3.5), (F['od']/2-1.5, S1+3.5), (F['od']/2, S1+5), (F['od']/2, S1+38.5), (F['od']/2-1.5, S1+40), (F['id']/2, S1+40)], 80), [cyl(27, 60, (F['pcd']/2*cos(a), F['pcd']/2*sin(a), S1-10), n=14) for a in (9+18*i for i in range(20))]), 'hot_steel')
s.part('stub_flange_weld', lathe([(300.4, S1+40.2), (312, S1+40.4), (308, S1+47), (300.4, S1+52)], 64), 'steel')
s.part('stub_pipe', cut(first(tube(600, 576, 1100, (0, 0, S1+40.3), n=72)-DRUM(R0-T_SH-3)), cyl(30, 200, tuple(200*np.array([cos(62), sin(62), 0])+(0, 0, 1660)), (cos(62), sin(62), 0))), 'hot_steel')
s.part('stub_saddle_weld', weld([tuple(onto(304, a, R0+3)[0]) for a in np.linspace(0, 360, 49)], 9), 'steel')
def stub_wool():
    b = first(lathe([(303, S1+44), (338, S1+44), (338, S1+92), (364, S1+96), (364, 2320), (303, 2320)], 64)-DRUM(R0+16)); b = b-cyl(60, 400, tuple(280*np.array([cos(62), sin(62), 0])+(0, 0, 1660)), (cos(62), sin(62), 0)); return b
sw = stub_wool(); s.part('stub_wool_half_upper', sw ^ box(2000, 1000, 6000, (0, 500.6, 0)), 'lagging'); s.part('stub_wool_half_lower', sw ^ box(2000, 1000, 6000, (0, -500.6, 0)), 'lagging')
def bead_ring(r, z, h=5): return lathe([(r-.6, z-9), (r+.2, z-9), (r+h*.7, z-5), (r+h, z), (r+h*.7, z+5), (r+.2, z+9), (r-.6, z+9)], 96)
def stub_clad():
    b = first(union(tube(2*R_STUBCLAD, 2*R_STUBCLAD-2.6, 1000, (0, 0, S1+100), n=96), bead_ring(R_STUBCLAD, S1+205), bead_ring(R_STUBCLAD, S1+420), bead_ring(R_STUBCLAD, S1+640), tube(2*R_STUBCLAD+2, 2*R_STUBCLAD-2, 9, (0, 0, S1+100), n=96))-DRUM(RB+7.6)); return b-cyl(50, 300, tuple(330*np.array([cos(62), sin(62), 0])+(0, 0, 1660)), (cos(62), sin(62), 0))
s.part('stub_cladding_sheet', stub_clad(), 'cladding'); STRIP = sorted((M.extrude(poly([((R_STUBCLAD+q)*cos(a), (R_STUBCLAD+q)*sin(a)) for q, aa in ((.1, np.linspace(96, 102.4, 5)), (2.1, np.linspace(102.4, 96, 5))) for a in aa]), 900).translate((0, 0, S1+110))-solid(*s.P['stub_cladding_sheet'][:2])-DRUM(RB+7.6)).decompose(), key=lambda q: q.bounding_box()[2]); STRIP = [s.part(f'stub_lap_strip_{k+1}', q, 'cladding') for k, q in enumerate(q for q in STRIP if q.volume() > 2e3)]          # covers the lengthwise joint between the beads; its screws go into the sheet
s.part('stub_collar', saddle(R_STUBCLAD+5.5, 440, RB+5.4, RB+7.2, 52), 'cladding', 'covers the joint of branch and receiver, 60 wide'); s.part('stub_collar_packing', saddle(R_STUBCLAD+20, 418, RB+2.2, RB+5.3), 'gasket')
RBX, SB0, SB1 = 512, 782, S1+178                                 # box over the whole bellows, on every cylinder: an engine that can be started has them all on
def boxhalf(sign):                                              # half of the removable box, from 160 mm outside the valve's own flange to the receiver stub
    R_, z0, z1 = RBX, SB0, SB1; o = [(R_, z0)]+[q for z in (838, 1040, 1216, 1407) for q in ((R_, z-9), (R_+3.5, z-5), (R_+5, z), (R_+3.5, z+5), (R_, z+9))]+[(R_, z1-9), (R_-9, z1), (R_STUBCLAD+7, z1), (R_STUBCLAD+7, z1-2), (R_-10, z1-2), (R_-2, z1-10), (R_-2, z0)]
    return max(pieces((lathe(o, 120) ^ box(2000, 1100, 9000, (0, sign*550.8, 0))), 1), key=lambda q: q.volume())
def boxwool(sign): return max(pieces((lathe([(RBX-26, SB0+14), (RBX-3, SB0+14), (RBX-3, SB1-12), (RBX-12, SB1-3), (383, SB1-3), (383, SB1-26), (RBX-26, SB1-26)], 72) ^ box(2000, 1100, 9000, (0, sign*551.5, 0))), 1), key=lambda q: q.volume())
s.part('bellows_box_upper', boxhalf(1), 'cladding'); s.part('bellows_box_lower', boxhalf(-1), 'cladding'); s.part('bellows_box_wool_upper', boxwool(1), 'lagging'); s.part('bellows_box_wool_lower', boxwool(-1), 'lagging')
for k, w in ((1, 'upper'), (-1, 'lower')): s.part(f'bellows_box_edge_{w}', tube(2*(RBX-2.4), 2*(RBX-28), 2, (0, 0, SB0+3), n=96) ^ box(2000, 1100, 9000, (0, k*551, 0)), 'hot_steel', 'brown with heat')
def boxhalf_set(which, i):                                      # a half with its lining, handles and the halves of its latches
    s.put(f'bellows_box_{which}'); s.put(f'bellows_box_wool_{which}'); s.put(f'bellows_box_edge_{which}')
    for a in ((58, 122) if which == 'upper' else (238, 302)):
        for z in (970, 1345): handle(aim(((RBX+.3)*cos(a), (RBX+.3)*sin(a), z-30), (cos(a), sin(a), 0), 90))
s.part('thermowell_boss', union(cyl(44, 34, (0, 0, 0)), cyl(54, 8, (0, 0, 0)))-cyl(20.4, 60, (0, 0, -4)), 'steel'); s.part('thermowell', union(cyl(20, 250, (0, 0, -130), c=4), cyl(33, 95, (0, 0, 20)) if False else M.extrude(hexagon(32), 16).translate((0, 0, 34.5)), cyl(15, 86, (0, 0, 50))), 'stainless')
s.part('thermocouple_head', union(lathe([(0, 0), (13, 0), (13, 14), (22, 20), (40, 26), (42, 30), (42, 56), (0, 56)], 32), hull(cyl(26, 4, (20, 0, 38), 'x', n=16), cyl(30, 2, (44, 0, 38), 'x', n=16)), cyl(22, 12, (44, 0, 38), 'x', n=14)), 'cast'); s.part('thermocouple_lid', union(lathe([(0, 56.3), (44, 56.3), (44, 66), (40, 72), (0, 74)], 32), box(70, 7, 6, (0, 0, 75), 1), box(7, 12, 14, (-46, 0, 58), 1)), 'cast')
s.part('gland_brass', union(M.extrude(hexagon(24), 8), lathe([(5.2, 8), (10, 8), (10, 16), (7, 21), (5.2, 21)], 16)), 'brass')
TCW = aim((302*cos(62), 302*sin(62), 1660), (cos(62), sin(62), 0))
for i in range(N):
    with s.frame(at=(0, CYL[i], 0), cyl=i+1):
        with s.frame(T=TX):
            for k in ('stub_flange', 'stub_flange_weld', 'stub_pipe', 'stub_saddle_weld', 'stub_wool_half_upper', 'stub_wool_half_lower', 'stub_cladding_sheet', 'stub_collar', 'stub_collar_packing', *STRIP): s.put(k)
            for a in range(8, 360, 18): p, n_ = onto(411, a, RB+7.3); s.put('cladding_screw', T=aim(tuple(p), tuple(n_), a*7))
            for z in (S1+190, S1+300, S1+520, S1+700): s.put('cladding_screw', T=aim(((R_STUBCLAD+2.2)*cos(99.2), (R_STUBCLAD+2.2)*sin(99.2), z), (cos(99.2), sin(99.2), 0), i*31))
            boxhalf_set('upper', i); boxhalf_set('lower', i)
            for a in (0, 180):
                for z in (900, 1140, 1330): latch(aim(((RBX+.4)*cos(a), 0, z), (cos(a), 0, 0), 90 if a == 0 else -90)@mat((-32, 0, 0)))
            for k in ('thermowell_boss', 'thermowell'): s.put(k, T=TCW@mat((0, 0, .2)))
            s.put('thermocouple_head', T=TCW@mat((0, 0, 136), (0, 0, 60))); s.put('thermocouple_lid', T=TCW@mat((0, 0, 136), (0, 0, 60))); s.put('gland_brass', T=TCW@mat((0, 0, 136), (0, 0, 60))@mat((56, 0, 38), (0, 90, 0)))
            s.label((R_STUBCLAD*cos(80)*1.004, R_STUBCLAD*sin(80)*1.004, S1+370), (cos(80), sin(80), 0), 90, 50, 90)

# ================================================================ dished ends: head, manhole with its bolts, wool, a dish of wedge sheets over it all, to the outline of the maker (Y -1440 and 24171)
HD = 240                                                        # depth of the steel head; the manhole in its middle is ours, under the sheets: no sheet shows one
def head_y(r): return -HD*max(0, 1-(r/R0)**2.5)**.55
def dished():
    o = [(R0*q, head_y(R0*q)) for q in (1, .999, .995, .985, .97, .945, .91, .86, .79, .7, .6, .5, .42, 322.6/R0)]; i = [(r*(R0-T_SH)/R0, y+14) for r, y in o]; i[0] = (R0-T_SH, 0); return ringY(o+[(322.6, o[-1][1]-3), (322.6, o[-1][1]+14)]+i[::-1][0:], 96)
s.part('dished_end', dished(), 'hot_steel'); s.part('dished_end_weld', ringY([(R0-.3, -7), (R0+3.4, -2), (R0+3.4, 3), (R0-.3, 8)], 96), 'steel')
MH = -55                                                        # the manhole's own zero, from the head's tangent line
s.part('manhole_neck_flange', ringY([(306, -145), (321, -145), (321, -198), (400, -198), (400, -228), (345, -228), (345, -230), (306, -230)], 80)-union([cyl(27, 80, (360*cos(a), -240, 360*sin(a)), 'y', n=12) for a in range(0, 360, 15)]), 'hot_steel')
s.part('manhole_neck_weld', ringY([(321.4, -197.4), (334, -197.4), (330, -186), (321.4, -182)], 64), 'steel'); s.part('manhole_gasket', ringY([(307, -230.2), (343, -230.2), (343, -232.8), (307, -232.8)], 64), 'gasket')
s.part('manhole_cover', cut(ringY([(0, -233), (400, -233), (400, -261), (398, -263), (0, -263)], 80), [cyl(27, 80, (360*cos(a), -290, 360*sin(a)), 'y', n=12) for a in range(0, 360, 15)]), 'hot_steel'); s.part('manhole_bolt', hexbolt(24, 88), 'black_bolt'); s.part('manhole_nut', nut(24), 'black_bolt')
s.part('manhole_shield_wool', ringY([(0, -152.3), (292, -152.3), (301, -159), (301, -226), (0, -226)], 48), 'lagging'); s.part('manhole_shield_plate', ringY([(0, -147), (305.7, -147), (305.7, -152), (0, -152)], 96), 'hot_steel')
DR0, DY0, DD = RB+5.2, -78, 310                                 # the sheets: half an ellipse of revolution on a short skirt
def dish(r): return DY0-DD*math.sqrt(max(0, 1-(r/DR0)**2))
def slope(r): return DD*r/DR0**2/math.sqrt(1-(r/DR0)**2)
def on_dish(r, b, o=0, turn=0):                                 # a frame on the sheets, o mm out along the normal
    k = slope(r); q = math.hypot(1, k); return aim(((r+o*k/q)*cos(b), dish(r)-o/q, (r+o*k/q)*sin(b)), (k*cos(b), -1, k*sin(b)), turn)
def skin(o): return [((DR0*cos(t_)+o*cos(t_)*DD/(q := math.hypot(DD*cos(t_), DR0*sin(t_)))), DY0-DD*sin(t_)-o*DR0*sin(t_)/q) for t_ in np.linspace(0, 90, 46)]      # the dish set off by o
def pie(seed):                                                  # one twelfth of the dish, its skirt over the drum's first sheet
    path = [(DR0, -28), (DR0, -36), (DR0, -52), (DR0, DY0)]+[(DR0*cos(t_), DY0-DD*sin(t_)) for t_ in (4, 8, 12, 17, 23, 30, 38, 46, 54, 62, 70, 77, 83.6)]; path = np.array(path); T = np.gradient(path, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; Nn = np.c_[-T[:, 1], T[:, 0]]; Nn = np.where((Nn@np.array([.3, -1]))[:, None] < 0, -Nn, Nn)
    span = 30.; f = [0, .03, .08, .16, .26, .38, .5, .62, .74, .84, .9]; U = [(a*span, 0) for a in f]+[(span, d) for d in (-34, -30, -26, -21, -16, -12, -8, -5, -2, 1, 17, 27, 27.5, 32)]
    R_ = path[:, 0]; PH = np.array([[a+math.degrees(d*min(1, r/330)/r) for r in R_] for a, d in U]); D = np.array([[(d if a == span else -999) for r in R_] for a, d in U]); L_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]
    arc = np.radians(PH)*R_[None]; LL = np.repeat(L_[None], len(U), 0); wide = np.radians(span)*R_[None]; w = sm((LL-75)/80)*sm((L_[-1]-LL-10)/60)*sm((arc-30)/60)*sm((wide-40-arc)/60); off = wobble(arc, LL, L_[-1], 480, seed, 1, .7)*w+RAISE*np.clip((D+6)/6, 0, 1)+np.where(np.abs(D+21) < 9.5, 5*np.sqrt(np.clip(1-(np.abs(D+21)/9.5)**2, 0, 1)), 0)*sm((LL-60)/20); hem = np.where((D > 27.2) | (LL < 8.5), 1.1, 0.)
    N = np.stack([np.cos(np.radians(PH))*Nn[None, :, 0], np.repeat(Nn[None, :, 1], len(U), 0), np.sin(np.radians(PH))*Nn[None, :, 0]], -1); P = np.stack([np.cos(np.radians(PH))*R_[None], np.repeat(path[None, :, 1], len(U), 0), np.sin(np.radians(PH))*R_[None]], -1)+N*(off+hem)[..., None]
    return slab(P, N, TS+hem)
SN = (735*cos(255), 735*sin(255)); NOZ = cyl(150, 400, (735, -390, 0), 'y', n=32)
for v in range(4): s.part(f'end_wedge_sheet_{"abcd"[v]}', pie(60+v), 'cladding')
s.part('end_wedge_sheet_with_nozzle', pie(67).transform(mat(rot=rot_about(-15))[:3, :])-NOZ, 'cladding'); s.part('end_hub_cap', ringY([(0, dish(0)-7), (60, dish(60)-6.6), (138, dish(138)-5.4), (152, dish(152)-4.6), (152, dish(152)-3), (138, dish(138)-3.8), (60, dish(60)-5), (0, dish(0)-5.4)], 72), 'cladding')
s.part('manhole_cover_wool', ringY([(0, MH-263.4), (322, MH-263.4), (322, dish(322)+12), (200, dish(200)+12), (0, dish(0)+12)], 48), 'lagging')
ew2 = ringY([(R0-6, -20), (R0+80, -20)]+[(R0+80, max(y for r, y in skin(-12) if r <= R0+80)+4)]+[(r, y) for r, y in skin(-12) if 424 < r <= R0+80]+[(424, dish(424)+13), (424, head_y(424)-3)]+[(R0*q, head_y(R0*q)-5) for q in (.5, .6, .7, .79, .86, .91, .945, .97, .985)], 72)-cyl(156, 600, (SN[0], -500, SN[1]), 'y', n=24)
s.part('end_wool_half', ew2 ^ box(4000, 4000, 2000, (0, 0, 1000.6)), 'lagging'); s.part('end_wool_half_with_nozzle', ew2 ^ box(4000, 4000, 2000, (0, 0, -1000.6)), 'lagging')
def end():
    for k in ('dished_end', 'dished_end_weld', 'manhole_cover_wool', 'end_wool_half', 'end_wool_half_with_nozzle', 'end_hub_cap'): s.put(k)
    for k in ('manhole_neck_flange', 'manhole_neck_weld', 'manhole_gasket', 'manhole_cover', 'manhole_shield_wool', 'manhole_shield_plate'): s.put(k, at=(0, MH, 0))
    for i in range(12):
        a = 30*i; s.put('end_wedge_sheet_with_nozzle', rot=rot_about(a+15)) if i == 8 else s.put(f'end_wedge_sheet_{"abcd"[(i*7+i//3) % 4]}', rot=rot_about(a))
        for r in (945, 850, 735, 610, 480, 330): s.put('cladding_screw', T=on_dish(r, a+math.degrees(15*min(1, r/330)/r), RAISE+.4, r))
        for q in range(4): b = a+4+7.3*q; s.put('cladding_screw', T=aim(((DR0-.6)*cos(b), -50, (DR0-.6)*sin(b)), (cos(b), 0, sin(b)), q*23))
    for a in range(0, 360, 15): s.put('manhole_bolt', T=aim((360*cos(a), MH-263.2, 360*sin(a)), (0, -1, 0))); s.put('manhole_nut', T=aim((360*cos(a), MH-197.6, 360*sin(a)), (0, 1, 0)))
    for a in range(20, 360, 40): s.put('cladding_screw', T=on_dish(145, a, 5.6, a))
    T = on_dish(640, 75, 1.4); s.label(tuple(T[:3, 3]), tuple(T[:3, 2]), 180, 110)
with s.frame(at=(X0, YA, Z0), cyl=1): end()
with s.frame(at=(X0, YB, Z0), rot=(0, 0, 180), cyl=14): end()

# ================================================================ joint of the two lengths: flanges, many bolts, a bellows of three plies, inner sleeve, closing rings brown with heat
def ushape(k, n=5, W=260., r0=REC_R-2.5, H=46.):
    t = 1.5; o = 1.0+k*(t+.4); p = W/n; q = p/4; P = [(r0, -196)]
    for i in range(n):
        y = -W/2+i*p
        P += [(r0+q*(1-cos(a)), y+q*sin(a)) for a in (0, 30, 60, 90)]; P += [(r0+H-q*(1-sin(a)), y+p/2-q*cos(a)) for a in (0, 30, 60, 90, 120, 150, 180)]; P += [(r0+q*(1-cos(a)), y+p-q*sin(a)) for a in (90, 60, 30)]
    P += [(r0, W/2), (r0, 196)]; P = np.array(P); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; N_ = np.c_[T[:, 1], -T[:, 0]]; a, b = P+N_*(o-3), P+N_*(o-3+t); return ringY([tuple(x) for x in a]+[tuple(x) for x in b[::-1]], 80)
for k in range(3): s.part(f'expansion_bellows_ply_{k+1}', ushape(k), 'stainless')
HOLES = [360*(i+.5)/48 for i in range(48)]
s.part('length_flange', cut(ringY([(R0-T_SH, 199), ((R0+27), 199), ((R0+27), 201), ((R0+81), 201), ((R0+81), 229.8), (R0-T_SH, 229.8)], 96), [cyl(23, 60, ((R0+50)*cos(a), 180, (R0+50)*sin(a)), 'y', n=10) for a in HOLES]), 'hot_steel')
s.part('bellows_ring_flange', cut(ringY([((R0+1.4), 196), ((R0+27), 196), ((R0+27), 194), ((R0+81), 194), ((R0+81), 166), ((R0+1.4), 166)], 96), [cyl(23, 60, ((R0+50)*cos(a), 150, (R0+50)*sin(a)), 'y', n=10) for a in HOLES]), 'hot_steel')
s.part('length_gasket', ringY([(R0+2, 196.2), (R0+26, 196.2), (R0+26, 198.8), (R0+2, 198.8)], 80), 'gasket'); s.part('length_flange_weld', ringY([(R0+.4, 230), (R0+11, 230), (R0+7, 238), (R0+.4, 241)], 80), 'steel')
s.part('length_bolt', hexbolt(20, 84), 'black_bolt'); s.part('length_nut', nut(20), 'black_bolt'); s.part('gas_guide_sleeve', ringY([(R0-35, -214), (R0-14.4, -214), (R0-14.4, -202), (R0-29, -202), (R0-29, 168), (R0-35, 168)], 96), 'hot_steel')
s.part('cladding_closing_ring', ringY([(R0+.4, 247), (RB-1.6, 247), (RB-1.6, 263), (RB-3.2, 263), (RB-3.2, 248.6), (R0+.4, 248.6)], 180), 'hot_steel')
def jbox(): 
    o = [(RB+7, -300), (RB+58, -286), (RB+62, -280), (RB+62, -232), (RB+67, -226), (RB+67, -216), (RB+62, -210), (RB+62, -50), (RB+67, -44), (RB+67, 44), (RB+62, 50), (RB+62, 210), (RB+67, 216), (RB+67, 226), (RB+62, 232), (RB+62, 280), (RB+58, 286), (RB+7, 300)]; i = [(r-1.6 if r < RB+60 else r-1.6, y*.995) for r, y in o]
    return ringY(o+i[::-1], 120) ^ M.extrude(poly([(1, -1), (3000, -1), (3000, -3000), (1, -3000)]), 900).translate((0, 0, -450)).transform(YTOD)
s.part('joint_box_quarter', jbox(), 'cladding')
for ji, y in enumerate(JY):
    with s.frame(at=(X0, y, Z0), cyl=cyl_of(y-900)):
        for k in range(3): s.put(f'expansion_bellows_ply_{k+1}')
        s.put('gas_guide_sleeve')
        for r in (0, 180):
            with s.frame(rot=(0, 0, r)):
                for k in ('length_flange', 'bellows_ring_flange', 'length_gasket', 'length_flange_weld', 'cladding_closing_ring'): s.put(k)
                for a in HOLES: s.put('length_bolt', T=aim(((R0+50)*cos(a), 230, (R0+50)*sin(a)), (0, 1, 0), a)); s.put('length_nut', T=aim(((R0+50)*cos(a), 165.8, (R0+50)*sin(a)), (0, -1, 0), a))
                for a in range(5, 360, 20): s.put('cladding_screw', T=aim(((RB+2)*cos(a), 251, (RB+2)*sin(a)), (cos(a), 0, sin(a)), a))
        if True:
            for q in range(4):
                s.put('joint_box_quarter', rot=rot_about(45+90*q))
                for yy in (-150, 150): b = 45+90*q; latch(aim(((RB+62.4)*cos(b), yy, (RB+62.4)*sin(b)), (cos(b), 0, sin(b)), 0)@mat(rot=(0, 0, 0))@mat((-32, 0, 0)))
                for d in (22, 68): b = 45+90*q+d; handle(aim(((RB+67.4)*cos(b), 0, (RB+67.4)*sin(b)), (cos(b), 0, sin(b)), 90))

# ================================================================ lifting lugs along the top
s.part('lifting_lug', cut(union(yz(poly([(-15, R0+.6), (15, R0+.6), (15, R0+265), (-15, R0+265)]), -70, 70), box(140, 46, 10, (0, 0, R0+6))) ^ union(cyl(140, 80, (0, -40, R0+195), 'y'), box(140, 80, 200, (0, 0, R0+95))), cyl(62, 80, (0, -40, R0+203), 'y')).translate((0, 0, 0))-cyl(2*R0+.8, 400, (0, -200, 0), 'y', n=180), 'steel')
def frame_collar(w, l, m=42, r=RB):                             # flat collar round a square opening at the top of the drum: opening w in x, l in y
    return ((box(w+2*m, l+2*m, 400, (0, 0, 1040))-box(w, l, 500, (0, 0, 1040))) ^ ringY([(r+5.4, -900), (r+6.8, -900), (r+6.8, 900), (r+5.4, 900)], 240))+((box(w+3, l+3, 400, (0, 0, 1040))-box(w, l, 500, (0, 0, 1040))) ^ ringY([(r+5.4, -900), (r+24, -900), (r+24, 900), (r+5.4, 900)], 240))
s.part('lug_collar', frame_collar(148, 52, 34), 'cladding')
s.part('shackle_bow', sweep([(-34, 0, 0), (-34, 0, 40), (-48, 0, 90), (0, 0, 150), (48, 0, 90), (34, 0, 40), (34, 0, 0)], 24, 30, n=12)+union(*[tube(50, 27, 22, (x-11, 0, 0), 'x') for x in (-34, 34)]), 'galv'); s.part('shackle_pin', union(cyl(25, 124, (-52, 0, 0), 'x', c=2), cyl(40, 12, (60, 0, 0), 'x')), 'black_bolt')
for i, y in enumerate(LUGS):
    s.cylno = cyl_of(y)
    with s.frame(at=(X0, y, Z0)):
        s.put('lifting_lug'); s.put('lug_collar')
        for x, yy in ((-92, -44), (0, -44), (92, -44), (-92, 44), (0, 44), (92, 44), (-92, 0), (92, 0)): a = 90-math.degrees(math.asin(x/(RB+6.4))); s.put('cladding_screw', T=aim(((RB+6.9)*cos(a), yy, (RB+6.9)*sin(a)), (cos(a), 0, sin(a)), x))
        if i in (1, 4, 9, 12): s.put('shackle_bow', T=mat((0, 0, R0+184.9), (0, 0, 90))); s.put('shackle_pin', T=mat((0, 0, R0+184.9), (0, 0, 90)))
    s.cylno = 0

# ================================================================ feet: saddle on the shell, columns, base on the scavenge receiver; fixed in the middle of each length, leaf plates or rollers elsewhere
ZB = SCAV['z'][1]; ZT = 9212; CX = (1880, 2620)                 # scavenge receiver top; underside of the saddle plate; the two columns of a foot, clear of the cable tray at X 2150..2450
SHELLR = lambda r: cyl(2*r, 4000, (X0, -2000, Z0), 'y', n=180)
def arcpoly(r, x0, x1, zlow, k=24): return [(X0+x, Z0-math.sqrt(r*r-x*x)) for x in np.linspace(x0, x1, k)]+[(X0+x1, zlow), (X0+x0, zlow)]
s.part('saddle_pad', drumtube(R0+16, R0+.6, -98, 98, 180) ^ bx((X0+F0+14, -500, Z0-1200), (X0+F1-14, 500, Z0-500)), 'steel')
s.part('saddle_web', cut(xz(arcpoly(R0+16.6, F0+30, F1-30, ZT+30.5), -11, 11), [cyl(130, 60, (X0+x, -30, ZT+130), 'y', n=32) for x in (-420, 300)]), 'paint_green')
def srib(x): return bx((X0+x-8, -58.4, ZT+30.5), (X0+x+8, 58.4, Z0-500))-SHELLR(R0+16.6)
for k, x in enumerate((-560, -330, -110, 110, 220, 385)): s.part(f'saddle_rib_{k+1}', max(pieces(srib(x)), key=lambda q: -q.bounding_box()[2]), 'paint_green')
s.part('saddle_plate', cut(bx((X0+F0-6, -150, ZT), (X0+F1+6, 150, ZT+30), 3), [cyl(26, 60, (x+dx, dy, ZT-10), n=12) for x in CX for dx in (-95, 95) for dy in (-105, 105)]), 'paint_green')
s.part('saddle_weld', union(*[weld([(X0+F0+40, k*15, ZT+33), (X0+F1-40, k*15, ZT+33)], 7) for k in (1,)]), 'paint_green')
op = bx((X0+F0-1, -FW-1, 0), (X0+F1+1, FW+1, Z0-600))
s.part('saddle_opening_collar', max(pieces(((bx((X0+F0-46, -FW-46, 0), (X0+F1+46, FW+46, Z0-300))-op) ^ drumtube(RB+6.8, RB+5.4, -400, 400, 240))+((bx((X0+F0-2.6, -FW-2.6, 0), (X0+F1+2.6, FW+2.6, Z0-300))-op) ^ drumtube(RB+24, RB+5.4, -400, 400, 240))), key=lambda q: q.volume()), 'cladding')
s.part('foot_head_block', cut(union(box(240, 300, 26, (0, 0, -13.3), 2), box(210, 84, 120, (0, 0, -86), 4)), [cyl(26, 60, (dx, dy, -40), n=12) for dx in (-95, 95) for dy in (-105, 105)]+[cyl(21, 200, (dx, -100, z), 'y', n=12) for dx in (-70, 0, 70) for z in (-70, -115)]), 'paint_green')
s.part('leaf_plate', cut(xz(rrect(200, 1990, 20), -7, 7, 1.5), [cyl(21, 40, (dx, -20, k*z), 'y', n=12) for dx in (-70, 0, 70) for z in (922, 967) for k in (-1, 1)]), 'steel')
s.part('leaf_clamp_strip', cut(box(204, 16, 100, c=2), [cyl(21, 40, (dx, -20, z), 'y', n=12) for dx in (-70, 0, 70) for z in (-22.5, 22.5)]), 'paint_green')
s.part('base_beam', union(bx((1752, -120, ZB+16), (2744, 120, ZB+36), 2), bx((1752, -120, ZB+84), (2744, 120, ZB+104), 2), bx((1760, -10, ZB+35), (2736, 10, ZB+85)), *[bx((x-7, -112, ZB+35), (x+7, 112, ZB+85)) for x in (1764, 1880, 2070, 2430, 2620, 2732)])-union([cyl(33, 60, (x, y, ZB), n=14) for x in (1815, 1980, 2520, 2685) for y in (-80, 80)]), 'paint_green')
s.part('foot_shim', cut(box(300, 236, 2.6, c=.3), box(38, 120, 9, (-82.5, 100, 0)), box(38, 120, 9, (82.5, 100, 0)), box(38, 120, 9, (-82.5, -100, 0)), box(38, 120, 9, (82.5, -100, 0))), 'stainless'); s.part('foot_chock', cut(box(300, 236, 10, c=1), [cyl(34, 30, (x, y, -15), n=14) for x in (-82.5, 82.5) for y in (-80, 80)]), 'steel')
H = 9212-(ZB+104)                                               # clear height between base beam and saddle plate
def column(h): return cut(union(box(280, 300, 24, (0, 0, 12), 2), box(280, 300, 24, (0, 0, h-12), 2), box(14, 180, h-46, (0, 0, h/2)), box(200, 16, h-46, (0, 92, h/2)), box(200, 16, h-46, (0, -92, h/2)), *[box(184, 170, 12, (0, 0, z)) for z in (h*.25, h*.5, h*.75)], *[hull(box(12, 50, 4, (k*105, 0, q)), box(12, 50, 90, (k*40, 0, q+(43 if q < 100 else -43)))) for k in (-1, 1) for q in (26, h-26)]), [cyl(26, h+40, (dx, dy, -20), n=12) for dx in (-95, 95) for dy in (-105-20, 105+20)])
s.part('fixed_column', column(H-.6), 'paint_green'); s.part('roller_column', column(H-.6-118), 'paint_green')
s.part('roller_plate', box(280, 300, 28, c=2), 'steel'); s.part('foot_roller', tube(60, 11.8, 240, (-120, 0, 0), 'x', c=3), 'ground'); s.part('roller_keeper', cut(box(8, 270, 40, c=1), [cyl(12, 30, (-15, y, 0), 'x', n=10) for y in (-90, 0, 90)]), 'steel'); s.part('roller_axle', cyl(11, 262, (-131, 0, 0), 'x'), 'steel')
def angle(L, w=80, t=8): return M.extrude(poly([(0, 0), (w, 0), (w, t), (t, t), (t, w), (0, w)]), L)
BR = math.hypot(CX[1]-CX[0]-150, 1200); s.part('foot_brace', cut(angle(BR), [cyl(22, 40, (45, -10, z), 'y', n=12) for z in (30, 90, BR-30, BR-90)]), 'paint_green'); s.part('brace_gusset', cut(yz(poly([(-90, -110), (90, -110), (90, 60), (40, 110), (-90, 110)]), -5, 5, 1), [cyl(22, 40, (-20, y, z), 'x', n=12) for y, z in ((40, 50), (0, -20))]), 'paint_green')
for y, kind in FEET:
    with s.frame(at=(0, y, 0), cyl=cyl_of(y)):
        s.put('saddle_pad'); s.put('saddle_opening_collar'); s.put('saddle_plate'); s.put('saddle_web', at=(0, -70, 0)); s.put('saddle_web', at=(0, 70, 0)); s.put('saddle_weld', at=(0, 70, 0)); s.put('saddle_weld', at=(0, -100, 0))
        for k in range(6): s.put(f'saddle_rib_{k+1}')
        for x in np.linspace(F0-22, F1+22, 9):
            for q in (-1, 1): a = -math.degrees(math.acos(x/(RB+7.4))); s.put('cladding_screw', T=aim((X0+(RB+6.9)*cos(a), q*(FW+24), Z0+(RB+6.9)*sin(a)), (cos(a), 0, sin(a)), x))
        s.put(s.kind('base_beam_fixed', lambda: union(solid(*s.P['base_beam'][:2]), *[bx((x-130, -150, ZB+74), (x+130, 150, ZB+104), 2) for x in CX]), 'paint_green') if kind == 'fix' else 'base_beam')          # under the fixed columns wider and 30 thick: their bolts stand 125 from the middle
        for x in (1897.5, 2602.5): s.put('foot_chock', at=(x, 0, ZB+5.2)); s.put('foot_shim', at=(x, 0, ZB+11.7)); s.put('foot_shim', at=(x, 0, ZB+14.5))
        s.bolted(30, [mat((x, q*80, ZB+36.2)) for x in (1815, 1980, 2520, 2685) for q in (-1, 1)], L=68)
        for x in CX:
            up = [(x+dx, dy) for dx in (-95, 95) for dy in (-105, 105)]
            if kind == 'flex':
                s.put('foot_head_block', at=(x, 0, ZT-.2)); s.put('foot_head_block', at=(x, 0, ZB+104.2), rot=(180, 0, 0)); s.bolted(24, [mat((a, b, ZT-26.6), (180, 0, 0)) for a, b in up], L=78); s.bolted(24, [mat((a, b, ZB+130.6)) for a, b in up], L=60)
                s.many('nut_m24_foot' if 'nut_m24_foot' in s.P else s.part('nut_m24_foot', nut(24), 'black_bolt'), [mat((a, b, ZT+30.2)) for a, b in up])
                zm = (ZT+ZB+104)/2
                for q in (-1, 1):
                    s.put('leaf_plate', at=(x, q*49.4, zm)); 
                    for z, k in ((ZT-92.7, 1), (ZB+104+92.7, -1)):
                        s.put('leaf_clamp_strip', at=(x, q*64.8, zm+k*944.5)); s.bolted(20, [mat((x+dx, q*73, zm+k*(944.5+dz)), (-90*q, 0, 0)) for dx in (-70, 0, 70) for dz in (-22.5, 22.5)], L=64)
            else:
                fx = kind == 'fix'; up = [(x+dx, dy) for dx in (-95, 95) for dy in (-125, 125)]
                s.put('fixed_column' if fx else 'roller_column', at=(x, 0, ZB+104.3+(0 if fx else 118))); s.bolted(24, [mat((a, b, ZT-24.6), (180, 0, 0)) for a, b in up], L=78); s.bolted(24, [mat((a, b, ZB+128.6+(0 if fx else 118))) for a, b in up], L=50)
                if not fx:
                    s.put('roller_plate', at=(x, 0, ZB+118.4)); s.put('roller_plate', at=(x, 0, ZB+207.8))
                    for r in (-90, 0, 90): s.put('foot_roller', at=(x, r, ZB+163)); s.put('roller_axle', at=(x, r, ZB+163))
                    for k in (-1, 1): s.put('roller_keeper', at=(x+k*126, 0, ZB+163))
        if kind == 'fix':
            for k in (-1, 1):
                a, b = (CX[0]+75, k*100.5, 7500), (CX[1]-75, k*100.5, 8700); q = (b, a) if k < 0 else (a, b)
                d = np.array([CX[1]-CX[0]-150, 0, 1200.]); z = d/np.linalg.norm(d); yv = np.array([0, k, 0.]); xv = np.cross(yv, z); T = np.eye(4); T[:3, 0], T[:3, 1], T[:3, 2], T[:3, 3] = xv, yv, z, (CX[0]+75-xv[0]*40, k*112, 7500-xv[2]*40); s.put('foot_brace', T=T)
                for x, zz in ((CX[0]+75, 7560), (CX[1]-75, 8640)): s.put('brace_gusset', at=(x, k*106, zz), rot=(0, 0, 90)); s.bolted(20, [mat((x+dx, k*121, zz+dz), (-90*k, 0, 0)) for dx, dz in ((-25, -30), (25, 25))], L=30)
            s.label((CX[1], 100.2, 8200), (0, 1, 0), 160, 90)

# ================================================================ brackets on the cylinder block beside the covers, stays to the feet, heat shield over the hot water main
# the jack 94180 for the tie rods is 500 across (printed): nothing within 257 of the rod's axis (X 920) from the deck up to Z 8290, room to lift the jack over the rod's end (7520) and set it down.
# So the bracket is a portal: two hollow legs beside the jack, a transom over it, the post on the transom, inboard of the saddles of the jacket water main at X 1148. The first one, at the end of the block, has one leg only
JR, LEG, FOOT = 257, (192, 222), 286                            # the block's lifting eyes begin 291 from the axis
def bracket(dy):                                                # dy: the tie rod's place along the engine, seen from the bracket
    post = [bx((1092, -52, 8368), (1104, 52, 9190)), bx((1134, -52, 8368), (1146, 52, 9190)), bx((1103, -7, 8368), (1135, 7, 9190)), bx((1064, -60, 9185), (1166, 60, 9205), 2)]
    if abs(dy) > 300:                                           # the last one stands far from the rod: a plain foot
        return cut(union(bx((1062, -138, Z_JACKET1+.4), (1146, 138, Z_JACKET1+26), 2), *[bx((a, -b, Z_JACKET1+25), (c, b, 8370)) for a, b, c in ((1092, 52, 1104), (1134, 52, 1146), (1103, 7, 1135))], *post, *[yz(poly([(k*50, Z_JACKET1+24), (k*132, Z_JACKET1+24), (k*132, Z_JACKET1+50), (k*50, Z_JACKET1+190)]), 1137, 1146) for k in (-1, 1)]), [cyl(26, 60, (1112, y, Z_JACKET1-10), n=12) for y in (-80, 80)])
    K = (1,); f = lambda k, a, b: sorted((dy+k*a, dy+k*b)); legs, holes_ = [], []
    for k in K:
        (a, b), (c, d), (e, g) = f(k, *LEG), f(k, LEG[0], FOOT), f(k, LEG[0]+5, LEG[1]-5)
        legs += [bx((1092, a, Z_JACKET1+25), (1146, b, 8292))-bx((1097, e, Z_JACKET1+26), (1141, g, 8291)), bx((1062, c, Z_JACKET1+.4), (1166, d, Z_JACKET1+26), 2)]; holes_ += [cyl(22, 60, (x, dy+k*256, Z_JACKET1-10), n=12) for x in (1084, 1142)]
    two = abs(dy) < 1; lo, hi = (dy-LEG[1] if two else -52), dy+LEG[1]         # an ordinary bracket has a second leg towards the free end, a piece of its own: it is unbolted when the jack of the tie rods goes out that way
    if two: legs += [bx((1062, dy-FOOT, 8290), (1166, dy-LEG[1]+4, 8312), 2)]; holes_ += [cyl(22, 60, (x, dy-256, 8270), n=12) for x in (1084, 1142)]
    return cut(union(*legs, *post, bx((1092, lo, 8290), (1146, hi, 8370))-bx((1098, lo+6, 8296), (1140, hi-6, 8364))), holes_+[cyl(2*JR, 60, (TIE_X, dy, Z_JACKET1-10), n=96)])
def fore_leg():
    a, b, c = -LEG[1], -LEG[0], -FOOT; y = -256
    return cut(union(bx((1092, a, Z_JACKET1+25), (1146, b, 8271))-bx((1097, a+5, Z_JACKET1+26), (1141, b-5, 8270)), bx((1062, c, Z_JACKET1+.4), (1166, b, Z_JACKET1+26), 2), bx((1062, c, 8270), (1166, b, 8290), 2)), [cyl(22, 60, (x, y, z), n=12) for x in (1084, 1142) for z in (Z_JACKET1-10, 8250)])
def bracket_bolts(dy): return (24, [(1112, q) for q in (-80, 80)], 60) if abs(dy) > 300 else (20, [(x, dy+k*256) for k in ((1,) if abs(dy) > 1 else (-1, 1)) for x in (1084, 1142)], 50)          # the same four places for the leg that unbolts
# the arm is a fork: its two prongs carry the ends of the heat shields on either side of the flange pair which the hot water main has at every bracket
def arm(ks): return cut(union(bx((1146.4, -108, 9108), (1152.4, 108, 9180)), *[union(bx((1146.4, min(k*72, k*106), 9108), (1650, max(k*72, k*106), 9114)), bx((1150, k*80-3, 9108), (1640, k*80+3, 9150))-xz(poly([(1300, 9130), (1700, 9114.5), (1700, 9200), (1300, 9200)]), k*80-9, k*80+9)) for k in ks]), [cyl(17, 40, (1130, y, 9162), 'x', n=12) for y in (-26, 26)])
for n_, ks in (('shield_arm', (-1, 1)), ('shield_arm_first', (1,)), ('shield_arm_last', (-1,))): s.part(n_, arm(ks), 'galv')      # at the two ends there is a shield on one side only
def shield(L): 
    p = [(1236, 9085), (1246, 9116), (1330, 9117.5), (1340, 9123), (1350, 9117.5), (1500, 9117.5), (1510, 9123), (1520, 9117.5), (1640, 9116), (1652, 9080)]; return xz(p+[(x-(1.6 if i < 2 else -1.6 if i > 7 else 0), z-1.5) for i, (x, z) in enumerate(p)][::-1], 0, L)
s.part('stay_eye', cut(union(cyl(70, 24, (0, -12, 0), 'y', n=28), cyl(38, 80, (25, 0, 0), 'x', n=20)), cyl(31, 40, (0, -20, 0), 'y', n=20)), 'steel'); s.part('stay_clevis', cut(union(*[hull(cyl(76, 12, (0, y, 0), 'y', n=28), box(10, 12, 76, (-50, y+6, 0))) for y in (-26, 14)], box(12, 90, 80, (-55, 0, 0), 2)), cyl(31, 80, (0, -40, 0), 'y', n=20)), 'paint_green'); s.part('stay_pin', union(cyl(30, 72, (0, -34, 0), 'y', c=2), cyl(44, 8, (0, -42, 0), 'y'), cyl(5, 46, (-23, 33, 0), 'x', n=8)), 'zinc_bolt')
STZ = 9285; SX0, SX1 = 1172, X0+F0+16-61                      # axis height of the stays and their two pins
s.part('stay_turnbuckle', union(tube(64, 32, 190, (-95, 0, 0), 'x', c=3), M.extrude(hexagon(70), 40).rotate((0, 90, 0)).translate((-20, 0, 0))-cyl(32, 90, (-45, 0, 0), 'x')), 'steel'); s.part('stay_rod', thread(36, 144).rotate((0, 90, 0)), 'zinc_bolt')
s.part('stay_post', union(bx((1066, -48, 9205.4), (1164, 48, 9218), 1), bx((1097, -45, 9217), (1110.3, 45, 9330)), *[xz(poly([(1068, 9217), (1098, 9217), (1098, 9318)]), y, y+8) for y in (-40, 32)]), 'paint_green'); s.part('saddle_end_plate', bx((X0+F0+16.3, -92, ZT+31), (X0+F0+29.7, 92, ZT+190), 1), 'paint_green')
def yclip(p): return min(max(p, Y0+145), 22975)              # the first bracket stands clear of the block's lifting eye, the last one of the flange at the end of the jacket water main (Y 23030) and of the last cover's outlet flange (Y 23070)
SG = 72                                                         # the shields end this far from the middle of a bracket: the flanges between them stay free for the spanner
BP = [yclip(p) for p in PLANES]; FP = {y for y, k in FEET}
for j, y in enumerate(BP):
    with s.frame(at=(0, y, 0), cyl=cyl_of(y)):
        dy = min((p-y for p in PLANES), key=abs); s.put(s.kind('block_bracket' if abs(dy) < 1 else f'block_bracket_{"first" if y < 0 else "last"}', lambda: bracket(dy), 'paint_green')); d_, q_, l_ = bracket_bolts(dy); s.bolted(d_, [mat((a, b, Z_JACKET1+26.3)) for a, b in q_], L=l_); [(s.put(s.kind('block_bracket_leg', fore_leg, 'paint_green')), s.bolted(20, [mat((x, -256, 8312.2)) for x in (1084, 1142)], L=64), [s.put(s.kind('leg_nut_m20', lambda: nut(20), 'zinc_bolt'), T=mat((x, -256, 8269.8), (180, 0, 0))) for x in (1084, 1142)]) for _ in [0] if abs(dy) < 1]; s.put('shield_arm_first' if j == 0 else 'shield_arm_last' if j == len(BP)-1 else 'shield_arm'); s.bolted(16, [mat((1152.6, q, 9162), (0, 90, 0)) for q in (-26, 26)], L=16)
        if y in FP:
            s.put('stay_post'); s.put('saddle_end_plate'); s.put('stay_turnbuckle', at=((SX0+SX1)/2, 0, STZ))
            for x, r in ((SX0, 0), (SX1, 180)):
                with s.frame(at=(x, 0, STZ), rot=(0, 0, r)): s.put('stay_clevis'); s.put('stay_pin'); s.put('stay_eye'); s.put('stay_rod', at=(105.2, 0, 0))
    if j+1 < len(BP):
        L = BP[j+1]-y-2*SG; c_ = [c-y-SG for c in CYL if y < c < y+L]; n = s.kind(f'water_main_heat_shield_{L:.0f}_{round(c_[0]) if c_ else 0}', lambda: cut(shield(L), [bx((1200, c-508, 9000), (1396, c-430, 9300)) for c in c_]), 'galv')
        with s.frame(at=(0, y+SG, 0), cyl=cyl_of(y+L/2)): s.put(n); s.bolted(8, [mat((x, q, 9117.7)) for x in (1290, 1430) for q in (22, L-22)], L=14); s.bolted(8, [mat((1580, q, 9117.2)) for q in (22, L-22)], L=9)

# ================================================================ gas pipes to the turbochargers
def wrapped(pts, r_in, r_out, seed, pitch=170, puff=9, bend_r=None, n=60, dens=21, slit=None):
    """insulation blanket tied round a pipe: bulges between the ties, uneven like cloth. slit: the angle of its lengthwise joint, 2 wide, where it is opened and taken off. Returns the solid and the places of its ties"""
    p = bend(pts, bend_r or 1); q = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; k = max(6, int(q[-1]/dens)); u = np.linspace(0, q[-1], k+1); c = np.c_[[np.interp(u, q, p[:, i]) for i in range(3)]].T; T = np.gradient(c, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]
    m = max(1, round(q[-1]/pitch)); g = np.random.default_rng(seed); a = np.arange(n)*2*np.pi/n; ph = g.uniform(0, 6.28, (4,)); h = np.array([0, 1., 0]) if abs(T[0][1]) < .8 else np.array([1., 0, 0]); uu = h-T[0]*(h@T[0]); uu /= np.linalg.norm(uu); O, I = [], []; frames = []
    for i in range(k+1):
        uu = uu-T[i]*(uu@T[i]); uu /= np.linalg.norm(uu); w = np.cross(T[i], uu); s_ = u[i]/q[-1]*m; b = abs(math.sin(math.pi*s_))**.6 if i not in (0, k) else 0
        r = r_out-puff+puff*b*(1+.35*np.sin(3*a+ph[0]+2.1*s_))+2.2*np.sin(7*a+ph[1]+5*s_)*b+(-10 if i in (0, k) else 0); O.append(c[i]+(r*np.cos(a))[:, None]*uu+(r*np.sin(a))[:, None]*w); I.append(c[i]+(r_in*np.cos(a))[:, None]*uu+(r_in*np.sin(a))[:, None]*w); frames.append((c[i], T[i], uu.copy()))
    O, I = np.array(O), np.array(I); L = k+1; V = np.concatenate([O.reshape(-1, 3), I.reshape(-1, 3)]); F = []; i = np.arange(n); j = (i+1) % n; B = L*n
    for e in range(k): F += [np.c_[e*n+i, e*n+j, (e+1)*n+j], np.c_[e*n+i, (e+1)*n+j, (e+1)*n+i], np.c_[B+e*n+i, B+(e+1)*n+j, B+e*n+j], np.c_[B+e*n+i, B+(e+1)*n+i, B+(e+1)*n+j]]
    F += [np.c_[i, B+j, j], np.c_[i, B+i, B+j]]; e = k*n; F += [np.c_[e+i, e+j, B+e+j], np.c_[e+i, B+e+j, B+e+i]]
    ties = []
    for z in range(1, m): x = z/m*q[-1]; i = int(np.argmin(abs(u-x))); ties.append(frames[i])
    b = solid(V, np.concatenate(F))
    if slit is not None:
        G = []
        for x, t, h_ in [(c[0]-T[0]*30, *frames[0][1:]), *frames, (c[-1]+T[-1]*30, *frames[-1][1:])]:
            o = h_*cos(slit)+np.cross(t, h_)*sin(slit); y = np.cross(t, o); G.append([x+o*r+y*e for r in (r_in-15, r_out+40) for e in (-1, 1)])
        b = cut(b, [m3.Manifold.hull_points(np.array(p+q)) for p, q in zip(G, G[1:])])
    return b, ties
def torus(R_, d, n=48, k=8): t = np.linspace(0, 360, n, endpoint=False); return lathe([(R_+d/2*cos(a), d/2*sin(a)) for a in range(0, 360, 360//k)], n)
def arcpts(a, c, b, r, k=14):                                   # a to b round the corner c with bend radius r (right angle), as dense points
    a, c, b = (np.array(q, float) for q in (a, c, b)); u = (a-c)/np.linalg.norm(a-c); v = (b-c)/np.linalg.norm(b-c); m = c+(u+v)*r; return [tuple(q) for q in [a]+[m-v*r*cos(w)-u*r*sin(w) for w in np.linspace(0, 90, k+1)]+[b]]
XT, ZTC, YO, YT = TC_X, TC_Z, REC_OUT['y'], TC_GAS_IN['y']; GF = dict(od=790, pcd=725, n=20, d=27, t=36); RL = 440; YF = YT-YO          # bend radius; the turbine's flange as seen from the pipe's plane
def put_joint(at, to): s.joint(at, to, 620, GF, id=600, material='hot_steel', hot=True)
def vdrum(r): return cyl(2*r, 3000, (XC, -1500, ZC), 'y', n=240)
def vtube(ro, ri): return cut(vdrum(ro), vdrum(ri)) ^ box(3000, 1400, 4000, (XC+1500, 0, 0))
s.part('outlet_stub', (cyl(620, -37.7-XC-300, (XC+300, 0, 0), 'x', n=64)-cyl(600, 2000, (XC+200, 0, 0), 'x', n=64))-vdrum(R0-T_SH-2), 'hot_steel')
s.part('outlet_saddle_weld', weld([(XC+math.sqrt((R0+3)**2-(314*sin(a)-ZC)**2), 314*cos(a), 314*sin(a)) for a in np.linspace(0, 360, 73)], 9), 'steel')
def ductweld(at, to): s.put(s.kind('gas_pipe_flange_weld', lambda: lathe([(309.7, -.2), (322, -.2), (317, 8), (309.7, 13)], 64), 'steel'), at=at, to=to)
s.part('gas_elbow', sweep(arcpts((0, 0, J2-37.8), (0, 0, 0), (0, YF+39.3, 0), RL), 620, 0, 600, n=56), 'hot_steel')
def gb(k):
    t = 1.6; o = 1+k*2; W_ = (J1-J2)-76; P = [(302, -.2)]; n = 6; p = (W_-90)/n; q = p/4
    for i in range(n): y = 45+i*p; P += [(302+q*(1-cos(a)), y+q*sin(a)) for a in (0, 45, 90)]+[(302+40-q*(1-sin(a)), y+p/2-q*cos(a)) for a in (0, 45, 90, 135, 180)]+[(302+q*(1-cos(a)), y+p-q*sin(a)) for a in (90, 45)]
    P += [(302, W_-45), (302, W_+.2)]; P = np.array(P); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; N_ = np.c_[T[:, 1], -T[:, 0]]; a, b = P+N_*o, P+N_*(o+t); return lathe([tuple(x) for x in a]+[tuple(x) for x in b[::-1]], 64)
for k in range(2): s.part(f'gas_bellows_ply_{k+1}', gb(k), 'stainless')
s.part('gas_bellows_sleeve', union(tube(588, 580, 408, (0, 0, 0), n=64), tube(604, 580, 7, (0, 0, -.2), n=64)), 'hot_steel')
s.part('gas_bellows_blanket', wrapped([(0, 0, 8), (0, 0, J1-J2-84)], 352, 392, 5, 140, 10, slit=207.5)[0], 'lagging'); GBB, GBT = wrapped([(0, 0, 8), (0, 0, J1-J2-84)], 352, 392, 5, 140, 10)
def on_cloth(c, n_, r0=360, r1=420):                            # where a line from the axis leaves the blanket of the bellows
    x = GBB ^ aimed(cyl(7, r1-r0, (0, 0, r0), n=8), tuple(c), tuple(n_)); return float((np.asarray(x.to_mesh().vert_properties)[:, :3]-c).dot(n_).max())
def outbox(k):                                                  # removable box over the flange pair at the receiver
    R_ = 432; RCL = 392; o = [(R_, XC+200), (R_, -20), (R_+4.5, -15), (R_+4.5, -6), (R_, 0), (R_, 66), (R_+4.5, 72), (R_+4.5, 81), (R_, 86), (R_, 104), (R_-9, 112), (RCL+2.5, 112), (RCL+2.5, 110), (R_-10, 110), (R_-2, 102), (R_-2, XC+200)]
    return (lathe(o, 96).transform(np.array([[0, 0, 1, 0], [1, 0, 0, 0], [0, 1, 0, 0]], float))-vdrum(RB+7.2)) ^ box(9000, 3000, 2000, (0, 0, k*1000.7))
s.part('outlet_box_upper', max(pieces(outbox(1), 1), key=lambda q: q.volume()), 'cladding'); s.part('outlet_box_lower', max(pieces(outbox(-1), 1), key=lambda q: q.volume()), 'cladding')
s.part('outlet_collar', max(pieces((cyl(2*480, 1000, (XC+150, 0, 0), 'x', n=96)-cyl(2*432.6, 1100, (XC+100, 0, 0), 'x', n=96)) ^ vtube(RB+6.8, RB+5.4), 1), key=lambda q: q.volume()), 'cladding')
s.part('outlet_wool', max(pieces((cyl(2*427, -80-XC-150, (XC+150, 0, 0), 'x', n=72)-cyl(621, 2000, (XC+100, 0, 0), 'x', n=72))-vdrum(RB+9), 1), key=lambda q: q.volume()), 'lagging')
s.part('outlet_wool_inner', max(pieces((cyl(2*389, 1000, (XC+150, 0, 0), 'x', n=72)-cyl(652, 1100, (XC+100, 0, 0), 'x', n=72)) ^ vtube(RB-2, R0+17), 1), key=lambda q: q.volume()), 'lagging')
# the bend: tied blankets, stained
bl, TIES = wrapped(arcpts((0, 0, J2-52), (0, 0, 0), (0, YF+44.4, 0), RL), 313, 388, 11, 185, 13, .01, 60, 24, slit=207.5); TIES = [q for q in TIES if q[0][1] > YF+104]
s.part('lower_bend_blanket', bl.trim_by_plane((0, 1, 0), YF+92), 'lagging', 'white blankets wrapped and tied')
s.part('blanket_tie_wire', union(torus(381, 6, 64), sweep([(381, 0, 0), (394, 6, 4), (400, -8, 10)], 5, 2, n=6), sweep([(381, 0, 0), (396, -10, -6), (392, -26, -14)], 5, 2, n=6)), 'steel'); s.part('blanket_lacing_hook', union(cyl(16, 2.5), sweep([(0, 0, 1), (0, 0, 9), (9, 0, 9), (9, 0, 4)], 4, 2, n=6)), 'stainless')
bl2 = wrapped([(0, 0, 0), (0, 0, 124)], 395.6, 441, 21, 41.3, 13, None, 72, 5.2, slit=15)[0]; s.part('flange_blanket', bl2, 'lagging')
s.part('blanket_strap', union(tube(887, 881, 14, (0, 0, -7), n=96), box(5, 46, 20, (444, 0, 0), 1), box(4, 26, 26, (448, 0, 0), 1)), 'stainless')
for o, y0 in zip(OUTY, TC_Y):
    with s.frame(at=(0, o, 0), cyl=cyl_of(o)):
        with s.frame(T=OV):
            for k in ('outlet_stub', 'outlet_saddle_weld', 'outlet_wool', 'outlet_wool_inner', 'outlet_box_upper', 'outlet_box_lower', 'outlet_collar'): s.put(k)
            put_joint((0, 0, 0), (1, 0, 0)); ductweld((-37.8, 0, 0), (-1, 0, 0))
            for k in (-1, 1):
                for xx in (-130, 33, 94): latch(aim((xx, k*432.4, 0), (0, k, 0), 0)@mat((0, -32, 0), (0, 0, 90)))
            for a in (60, 120, 240, 300): handle(aim((40, 432.4*cos(a), 432.4*sin(a)), (0, cos(a), sin(a)), 0))
            for a in range(12, 360, 24): z_ = 458*sin(a)-ZC; x_ = math.sqrt((RB+6.9)**2-z_*z_); s.put('cladding_screw', T=aim((XC+x_, 458*cos(a), 458*sin(a)), (x_, 0, z_), a))
        with s.frame(T=OT):
            put_joint((0, 0, J2), (0, 0, -1)); ductweld((0, 0, J2-37.8), (0, 0, -1))
            for k in ('gas_bellows_ply_1', 'gas_bellows_ply_2', 'gas_bellows_sleeve', 'gas_bellows_blanket'): s.put(k, at=(0, 0, J2+38))
            s.put('flange_blanket', at=(0, 0, J2-64), rot=(0, 0, 70))
            for q in (41.3, 82.7): s.put('blanket_strap', at=(0, 0, J2-64+q), rot=(0, 0, 25+q))
            for k in ('gas_elbow', 'lower_bend_blanket'): s.put(k)
            for c, t_, u_, w_ in [(*q, 0) for q in TIES]+[(q[0]+(0, 0, J2+38), q[1], q[2], 7) for q in GBT]:      # the lower bend, then the bellows
                s.put('blanket_tie_wire' if not w_ else s.kind('blanket_tie_wire_388', lambda: union(torus(388, 6, 64), sweep([(388, 0, 0), (401, 6, 4), (407, -8, 10)], 5, 2, n=6), sweep([(388, 0, 0), (403, -10, -6), (399, -26, -14)], 5, 2, n=6)), 'steel'), T=aim(tuple(c), tuple(t_), 40)); w = np.cross(t_, u_)
                for a in (200, 215): n_ = u_*cos(a)+w*sin(a); s.put('blanket_lacing_hook', T=aim(tuple((q := c+np.array(t_)*(18 if a == 200 else -18))+n_*(on_cloth(q-(0, 0, J2+38), n_)-.3 if w_ else 386.5)), tuple(n_), a))
    with s.frame(at=(0, y0, 0), cyl=cyl_of(o)):                 # flange to the turbine: ours, its gasket, bolts through the turbine's own flange (40 thick)
        s.put(s.kind('flange_620_790', lambda: M(), 'hot_steel'), at=(XT, YT+3, ZTC), to=(0, -1, 0)); s.put(s.kind('gasket_620_790', lambda: M(), 'gasket'), at=(XT, YT+1.5, ZTC), to=(0, -1, 0)); ductweld((XT, YT+39.2, ZTC), (0, 1, 0)); B = aim((XT, YT+39.3, ZTC), (0, 1, 0)); s.bolted(24, [B@q for q in ring(20, 362.5, a0=9)], L=108, mat_='black_bolt'); s.many('nut_m24_foot', [aim((XT, YT-40.3, ZTC), (0, -1, 0))@q for q in ring(20, 362.5, a0=9)])

# ================================================================ protection grid inside, before every outlet: it stops broken pieces on their way to the turbine
ZO = 0; GX0, GX1 = XC+455, XC+950; GR = 262; G24 = np.arange(0, 360, 15)
s.part('grid_root_ring', cut(tube(599.6, 2*GR-30, 16, (GX1, 0, ZO), 'x', c=2, n=64), [cyl(17, 40, (GX1-10, GR*cos(a), ZO+GR*sin(a)), 'x', n=12) for a in G24]), 'hot_steel'); s.part('grid_end_ring', cut(tube(2*GR+40, 2*GR-30, 16, (GX0-16, 0, ZO), 'x', c=2, n=64), [cyl(17, 40, (GX0-26, GR*cos(a), ZO+GR*sin(a)), 'x', n=12) for a in G24]), 'hot_steel')
s.part('grid_bar', cyl(16, GX1-GX0+30, (GX0-15, 0, 0), 'x', c=2), 'hot_steel'); GB = [-220, -147, -73, 0, 73, 147, 220]
for k, h in enumerate(GB[3:]): w = math.sqrt((GR-16)**2-h*h)-1; s.part(f'grid_end_bar_{k+1}', cyl(14, 2*w, (0, -w, 0), 'y', c=1), 'hot_steel')
for o in OUTY:
    with s.frame(T=mat((0, o, 0))@OV, cyl=cyl_of(o)):
        s.put('grid_root_ring'); s.put('grid_end_ring')
        for a in G24: s.put('grid_bar', at=(0, GR*cos(a), ZO+GR*sin(a)))
        for h in GB: k = GB.index(abs(h))-2; s.put(f'grid_end_bar_{k}', at=(GX0-8.3, 0, ZO+h)); s.put(f'grid_end_bar_{k}', at=(GX0+6.2, h, ZO), rot=(90, 0, 0))

# ================================================================ cable and gauge lines along the top, brackets on the sheets, thermocouple leads
AL = 124; nT = np.array([cos(AL), 0, sin(AL)]); tT = np.array([-sin(AL), 0, cos(AL)]); BASE = np.array([X0, 0, Z0])
s.part('line_bracket', cut(union(box(44, 226, 3, (0, 0, 72), .6), box(3, 226, 14, (20.5, 0, 65)), box(3, 226, 14, (-20.5, 0, 65)), *[box(30, 4, 70, (0, k*106, 36)) for k in (-1, 1)], *[box(34, 36, 3, (0, k*121, 1.9), .6) for k in (-1, 1)]), [cyl(5, 30, (0, k*128, -5), n=8) for k in (-1, 1)]), 'galv')
def clip(d): return cut(union(tube(d+6, d+.4, 22, (-11, 0, d/2+.4), 'x'), box(22, d+34, 3, (0, 0, 1.5), .5), *[box(22, 2.8, d/2+.4, (0, k*(d/2+1.6), d/4+.2)) for k in (-1, 1)])-box(40, 200, 40, (0, 0, -20)), box(30, d+.4, 8, (0, 0, 2)))
HL = 73.8                                                       # top of the brackets above the sheets: the lines clear the boxes over the joints
LINES = [('thermocouple_conduit', 34, 0, 'galv'), ('spare_conduit', 22, -64, 'galv'), ('pressure_gauge_pipe', 12, 88, 'copper')]
for n, d, o, m in LINES: s.part(f'{n}_clip', clip(d), 'stainless' if d == 12 else 'galv')
s.part('conduit_coupler', union(tube(41, 34.4, 60, (0, 0, -30), c=1.5), tube(45, 34.4, 12, (0, 0, -6))), 'galv'); s.part('conduit_tee_box', cut(union(box(74, 90, 62, c=6), cyl(48, 130, (0, -65, 0), 'y', c=2), cyl(28, 26, (28, 0, 4), (1, 0, .4))), cyl(34.4, 200, (0, -100, 0), 'y')), 'cast'); s.part('tee_box_lid', union(box(68, 84, 5, (0, 0, 34), 2), *[cyl(8, 3, (x, y, 36)) for x in (-28, 28) for y in (-35, 35)]), 'cast'); s.part('coupler_12', union(M.extrude(hexagon(19), 14).translate((0, 0, -20)), M.extrude(hexagon(19), 14).translate((0, 0, 6)), M.extrude(hexagon(17), 14).translate((0, 0, -7)))-cyl(12.2, 60, (0, 0, -30)), 'brass')
def LP(y, tang, up): return tuple(BASE+nT*(RB+up)+tT*tang+np.array([0, y, 0]))
def LM(y, tang, up): T = np.eye(4); T[:3, 0] = (0, 1, 0); T[:3, 2] = nT; T[:3, 1] = np.cross(nT, (0, 1., 0)); T[:3, 3] = LP(y, tang, up); return T           # local X along the engine, Z outwards, Y round the drum
YL = [-560]+PLANES[1:-1]+[23380]
for i, (a, b) in enumerate(zip(YL, YL[1:])):
    s.cylno = cyl_of((a+b)/2)
    for n, d, o, m in LINES:
        k = f'{n}_{b-a:.0f}'
        if k not in s.P: s.part(k, tube(d, d-(5 if d > 12 else 3), b-a-1, (0, .5, 0), 'y', n=16), m)
        s.put(k, at=LP(a, o, HL+d/2))
        if i: s.put('conduit_coupler' if d == 34 else s.kind('conduit_coupler_22', lambda: tube(28, 22.4, 46, (0, 0, -23), c=1.5), 'galv') if d == 22 else 'coupler_12', at=LP(a, o, HL+d/2), to=(0, 1, 0))
    s.cylno = 0
s.part('gland_steel', union(M.extrude(hexagon(24), 8), lathe([(5.2, 8), (10, 8), (10, 16), (7, 21), (5.2, 21)], 16)), 'zinc_bolt')
for i, c in enumerate(CYL):
    s.cylno = i+1
    for y in (c-260, c+260):
        s.put('line_bracket', T=LM(y, 0, 0))
        for k in (-1, 1): s.put('cladding_screw', T=LM(y, k*128, 3.5))
        for n, d, o, m in LINES:
            s.put(f'{n}_clip', T=LM(y, o, HL-.2))
            for k in (-1, 1): s.put('cladding_screw', T=LM(y, o+k*(d/2+11), HL+3))
    T = LM(c+70, 0, HL+17); 
    H_ = mat((0, c, 0))@TX@TCW@mat((0, 0, 136), (0, 0, 60)); a = (H_@np.array([76, 0, 38, 1]))[:3]; d = H_[:3, 0]; e = np.array(LP(c+70, 0, HL+17)); w = T[:3, 1]; g_ = w@(a-e) > 0; w = w if g_ else -w; R9 = mat(rot=(0, 0, 90 if g_ else -90)); s.put('conduit_tee_box', T=T@R9); s.put('tee_box_lid', T=T@R9); w = (w+.4*nT)/math.hypot(1, .4); e = e+nT*4+(w-.3714*nT)/.9285*28-w*26*0
    s.put('gland_steel', at=tuple(e+w*26.2), to=tuple(w)); o_ = np.array([0, c, 0])
    if i == 0: s.part('thermocouple_lead', sweep([tuple(a-o_), tuple(a+d*70-o_), tuple(a*.45+e*.55+nT*150+tT*40-o_), tuple(e+w*110-o_), tuple(e+w*36-o_)], 10.2, 60, n=10), 'hose')
    s.put('thermocouple_lead', at=(0, c, 0)); s.cylno = 0
s.cylno = 1; e = np.array(LP(-560, 88, HL+6)); s.put(s.part('gauge_pipe_end', sweep([tuple(e+(0, -.2, 0)), tuple(e+(0, -150, 0)), tuple(e+(0, -150, -60)+nT*132), tuple(e+(0, -150, -18.2)+nT*132)], 12, 26, 9, n=12), 'copper')); s.gauge(tuple(e+(0, -126, 110)+nT*132), (0, -1, 0), 160); s.cylno = 14
for n, d, o, m in LINES[:2]: s.put(s.part(f'{n}_end_cap', union(cyl(d+9, 26, (0, 0, -22), c=2), M.extrude(hexagon(d), 6).translate((0, 0, 3)))-cyl(d+.4, 23, (0, 0, -23)), 'galv'), at=LP(23380, o, HL+d/2), to=(0, 1, 0))
s.port('receiver_pressure_tapping', at=LP(23380, 88, HL+6), to=(0, 1, 0), with_='pipes', od=12); s.cylno = 1
s.port('thermocouple_conduit_end', at=LP(-560, 0, HL+17), to=(0, -1, 0), with_='wiring', od=34); s.cylno = 0

# ================================================================ dial thermometers, warning plates, inspection boxes on the walkway side
s.part('dial_pocket', union(cyl(20, 330, (0, 0, -100), c=3), M.extrude(hexagon(36), 20).translate((0, 0, 196)), cyl(40, 12, (0, 0, 0)), lathe([(9, 104), (46, 104), (46, 106), (24, 118), (9, 120)], 28)), 'stainless')
TRI = [(-90, -78), (90, -78), (0, 78)]
s.part('warning_plate_hot', plate(poly(TRI).offset(8, m3.JoinType.Round), 2, .4), 'paint_yellow'); s.part('warning_border_hot', plate(poly(TRI, [poly([(-70, -66), (70, -66), (0, 56)])]), .8), 'plastic_black')
for k, x in enumerate((-22, 0, 22)): s.part(f'warning_wave_{k+1}', plate(poly([(x-3, -50), (x-11, -34), (x+5, -14), (x-3, 4), (x+4, 4), (x+12, -14), (x-4, -34), (x+4, -50)]), .8), 'plastic_black')
def warn(T):
    s.put('warning_plate_hot', T=T)
    for k in ('warning_border_hot', 'warning_wave_1', 'warning_wave_2', 'warning_wave_3'): s.put(k, T=T@mat((0, 0, 2)))
    for x, y in ((-91, -79), (91, -79), (0, 80)): s.put('cladding_rivet', T=T@mat((x, y, 1.9)))
for y, a in DIALS:
    s.cylno = cyl_of(y); T = dT(R0+.5, a, y); s.put('dial_pocket', T=T); s.gauge(tuple((T@np.array([0, 0, 218, 1]))[:3]+np.array([12, 0, 0])), (.96, 0, .28), 130); s.cylno = 0
def door(w=640, l=560, h=46):
    b = lambda dl, dw: box(400, l+dl, w+dw, (X0+RB, 0, Z0)); d = lambda ro, ri: drumtube(RB+ro, RB+ri, -500, 500, 240)
    return union((b(0, 0)-b(-4, -4)) ^ d(h, 5.6), b(0, 0) ^ d(h, h-1.8), b(-120, -120) ^ d(h+9, h-1), (b(76, 76)-b(3, 3)) ^ d(7, 5.6), (b(6, 6)-b(-2, -2)) ^ d(7, 5.6))
s.part('inspection_box', door(), 'cladding')
for y, a in INSP:
    with s.frame(at=(X0, y, Z0), rot=rot_about(a), cyl=cyl_of(y)):
        with s.frame(at=(-X0, 0, -Z0)):
            s.put('inspection_box'); c = lambda y_, z_, r_: aim((X0+math.sqrt(r_*r_-z_*z_), y_, Z0+z_), (math.sqrt(r_*r_-z_*z_), 0, z_), 0)
            for z_ in (-120, 120): handle(c(0, z_, RB+55.4))
            for z_ in np.linspace(-330, 330, 6):
                for q in (-1, 1): s.put('cladding_screw', T=c(q*300, z_, RB+7))
            for y_ in (-200, -70, 70, 200):
                for q in (-1, 1): s.put('cladding_screw', T=c(y_, q*338, RB+7))
            for z_ in (-150, 150):
                for q in (-1, 1): latch(aim((X0+math.sqrt((RB+30)**2-z_**2), q*280.3, Z0+z_), (0, q, 0), 90)@mat((-30, 0, 0)))
for y, a in ((60, 14), (3200, -12), (6900, 12), (9750, 12), (13100, 10), (18780, 12), (22350, 10)):
    if not hit(dp(RB+1.4, a, y), 110): s.cylno = cyl_of(y); warn(dT(RB+1.4, a, y, 0)); s.cylno = 0
for i in range(N): s.cylno = i+1; s.label(dp(RB+3.4, 138, CYL[i]-150), (cos(138), 0, sin(138)), 130, 70); s.cylno = 0
with s.frame(at=(X0, YA, Z0), cyl=1): warn(on_dish(700, 105, 1.6))

# ================================================================ drains at the lowest line, their collecting pipe and the soot-water tank; soot-washing nozzles on both ends
def pair(at, to, od, t2=None):                                  # flange on a pipe end, gasket, bolts through it and through the neighbour's equal flange, nuts
    f = fl(od); T = aim(at, to); s.put(s.kind(f"flange_{od:g}_{f['od']}", lambda: flange(f['od'], od, f['t'], f['pcd'], f['n'], f['d']), 'steel'), T=T@mat((0, 0, -1.5))); s.put(s.kind(f"gasket_{od:g}_{f['od']}", lambda: tube(f['pcd']-1.9*f['d'], od, 3, (0, 0, -1.5)), 'gasket'), T=T)
    q = ring(f['n'], f['pcd']/2, a0=180/f['n']); s.bolted(f['d'], [T@mat((0, 0, -f['t']-1.6), (180, 0, 0))@x for x in q], L=round(2*f['t']+4+1.1*f['d'])); s.many(s.kind(f"nut_m{f['d']}", lambda: nut(f['d']), 'zinc_bolt'), [T@mat((0, 0, (t2 or f['t'])+1.6))@x for x in q]); return f['t']
ZF, ZC_ = 9322, 8960; VL = 2.6*60+60; TY = 22400
s.part('drain_nozzle', cut(tube(60, 51, Z0-R0+30-ZF-15, (0, 0, ZF+15), n=24), cyl(2*(R0-T_SH-1), 200, (0, -100, Z0), 'y', n=200)), 'steel'); s.part('drain_rosette', lathe([(31, 0), (72, 0), (72, 1.6), (44, 9), (31, 9)], 32), 'cladding')
s.part('drain_tee_weld', torus(34, 9, 24), 'steel')
s.pipe('soot_drain_collector', [(X0, 1500, ZC_), (X0, TY, ZC_-40)], 76, 'paint_green', joints=(.14, .34, .52, .70), ends=False)
for y in DRAIN:
    s.cylno = cyl_of(y); o = -40*(y-1500)/(TY-1500)
    s.put('drain_nozzle', at=(X0, y, 0)); s.put('drain_rosette', at=(X0, y, Z0-RB-1.6), rot=(180, 0, 0)); pair((X0, y, ZF), (0, 0, -1), 60); s.valve((X0, y, ZF-1.5-VL/2), (0, 0, 1), 60, up=(1, 0, 0), body='cast_paint'); pair((X0, y, ZF-3-VL), (0, 0, 1), 60); zt = ZF-3-VL-fl(60)['t']+.2; s.put(s.part(f'drain_drop_pipe_{DRAIN.index(y)+1}', tube(60, 52, zt-ZC_-o-37, (0, 0, ZC_+o+37), n=24), 'steel'), at=(X0, y, 0)); s.put('drain_tee_weld', at=(X0, y, ZC_+o+38)); s.cylno = 0
s.put(s.part('collector_end_cap', union(cyl(86, 14, c=2), M.extrude(hexagon(46), 30)), 'steel'), at=(X0, 1499, ZC_), to=(0, -1, 0))
for y, k in FEET:
    if 1500 < y < TY: s.cylno = cyl_of(y); o = -40*(y-1500)/(TY-1500); s.clamp((X0, y, ZC_+o), (0, 1, 0), 76, (0, 0, ZT-ZC_-o)); s.cylno = 0
f76 = fl(76); VE = 2.6*76+60; ye = TY+f76['t']+1.5; s.cylno = 13; pair((X0, ye, ZC_-40), (0, 1, 0), 76); s.valve((X0, ye+1.5+VE/2, ZC_-40), (0, 1, 0), 76, up=(0, 0, 1), body='cast_paint'); pair((X0, ye+3+VE, ZC_-40), (0, -1, 0), 76)
f60 = fl(60); yr = ye+3+VE+1.5+f76['t']; s.put(s.part('drain_reducer', lathe([(33, 0), (38, 0), (38, 12), (30, 58), (30, 70), (25.5, 70), (25.5, 58), (33, 12)], 28), 'steel'), at=(X0, yr+.2, ZC_-40), to=(0, 1, 0)); s.put(f"flange_60_{f60['od']}", at=(X0, yr+70.4+f60['t'], ZC_-40), to=(0, 1, 0))
s.port('soot_tank_drain', at=(X0, yr+70.4+f60['t'], ZC_-40), to=(0, 1, 0), with_='pipes', od=60, what='closed; led to the ship when the receiver is washed'); s.cylno = 0
s.part('soot_nozzle_collar', cut(union((cyl(206, 400, (SN[0], -480, SN[1]), 'y', n=48) ^ ringY(skin(RAISE+2.4)+skin(RAISE+.4)[::-1], 96)), tube(122, 115.2, 60, (0, 0, 0), n=48).rotate((90, 0, 0)).translate((SN[0], dish(735)+15, SN[1]))-ringY([(0, 100), (DR0, 100)]+skin(RAISE+.6), 96)), cyl(115.2, 600, (SN[0], -500, SN[1]), 'y', n=48)), 'cladding')
def soot():                                                     # in the end's own frame
    x, z = SN; LN = 235; y0 = head_y(735)+2; f = fl(114); yf = y0-LN-f['t']-1.5+8; s.put(s.kind('soot_nozzle', lambda: tube(114, 102, LN, n=32), 'steel'), at=(x, y0, z), to=(0, -1, 0)); s.put('soot_nozzle_collar')
    pair((x, yf, z), (0, -1, 0), 114); s.put(s.kind('soot_blind_flange', lambda: cut(union(cyl(f['od'], f['t'], c=1.5), cyl(44, f['t']+30), M.extrude(hexagon(50), 22).translate((0, 0, f['t']+24))), cyl(20, 120, (0, 0, -9)), *[cyl(f['d']*1.12, 60, T[:3, 3]-(0, 0, 9), n=12) for T in ring(f['n'], f['pcd']/2, a0=180/f['n'])]), 'steel'), at=(x, yf-1.5, z), to=(0, -1, 0))
    s.put(s.kind('washing_cock', lambda: union(cyl(34, 70), sphere(54, (0, 0, 40)), cyl(20, 44, (0, 0, 40), 'x'), hull(box(10, 24, 20, (44, 0, 40)), box(8, 18, 8, (52, 0, -60))), cyl(42, 16, (0, 0, 68)), lathe([(0, 84), (17, 84), (21, 92), (17, 100), (21, 108), (17, 116), (12, 120), (0, 120)], 20)), 'brass'), at=(x, yf-1.5-f['t']-46.4, z), to=(0, -1, 0))
with s.frame(at=(X0, YA, Z0), cyl=1): soot()
with s.frame(at=(X0, YB, Z0), rot=(0, 0, 180), cyl=14): soot()

# ================================================================ bypass (exhaust waste gate), place and lean as on the maker's outline: stub on the drum, butterfly valve with its actuator, bellows, end flange with a blank: the limit of the engine's delivery, the pipe beyond it is the shipyard's
BJ1, BJ2 = 11619, 11839; BE = Z0+math.hypot(REC_BYPASS['x']-X0, REC_BYPASS['z']-Z0)          # flange faces, as heights in the frame that leans with it
dr = lambda r: cyl(2*r, 1400, (0, -700, Z0), 'y', n=240)
s.part('bypass_stub', tube(406, 390, BJ1-31.7-11200, (0, 0, 11200), n=64)-dr(R0-T_SH-1), 'hot_steel'); s.part('bypass_saddle_weld', weld([(206*cos(a), 206*sin(a), Z0+math.sqrt((R0+3)**2-(206*cos(a))**2)) for a in np.linspace(0, 360, 37)], 8), 'steel')
s.part('bypass_stub_wool', tube(2*(BY_R-1.7), 407, 11515-11200, (0, 0, 11200), n=48)-dr(R0+17), 'lagging')
s.part('bypass_stub_sheet', union(tube(2*BY_R, 2*BY_R-2.6, 11538-11200, (0, 0, 11200), n=96), bead_ring(BY_R, 11496), tube(2*BY_R-2, 420, 1.6, (0, 0, 11536), n=72))-dr(RB+7.8), 'cladding')
s.part('bypass_collar', (tube(620, 2*BY_R+1.4, 700, (0, 0, 11000), n=96) ^ (dr(RB+6.8)-dr(RB+5.4)))+(tube(2*BY_R+4.4, 2*BY_R+1.4, 700, (0, 0, 11000), n=96) ^ (dr(RB+30)-dr(RB+5.4))), 'cladding')
s.part('butterfly_valve_body', cut(union(tube(452, 390, BJ2-BJ1-63.6, (0, 0, BJ1+31.8), n=64), cyl(128, 508, (0, -254, BJ1+110), 'y', c=3), *[cyl(150, 18, (0, y, BJ1+110), 'y', c=2) for y in (-254, 236)]), cyl(390, 400, (0, 0, BJ1-60), n=64), cyl(48.6, 700, (0, -350, BJ1+110), 'y')), 'cast_paint')
s.part('butterfly_shaft', union(cyl(48, 690, (0, -252, BJ1+110), 'y', c=2), box(34, 60, 34, (0, 460, BJ1+110))), 'stainless'); s.part('butterfly_disc', cut(union(cyl(380, 18, (0, 0, -9), c=6, n=64), hull(cyl(92, 300, (0, -150, 4), 'y'), cyl(60, 360, (0, -180, 0), 'y'))), cyl(48.6, 500, (0, -250, 0), 'y')), 'hot_steel'); s.part('butterfly_end_cover', cyl(150, 14, (0, -268.4, BJ1+110), 'y', c=2), 'cast_paint'); s.part('butterfly_gland', cut(union(cyl(120, 14, (0, 254.4, BJ1+110), 'y', c=2), cyl(80, 26, (0, 254.4, BJ1+110), 'y', c=2)), cyl(48.6, 80, (0, 220, BJ1+110), 'y')), 'cast_paint')
s.part('actuator_bracket', cut(union(*[box(14, 110, 130, (k*60, 310, BJ1+110), 2) for k in (-1, 1)], box(146, 12, 130, (0, 366, BJ1+110), 1)), cyl(60, 90, (0, 330, BJ1+110), 'y')), 'paint_green')
s.part('actuator_housing', cut(union(box(150, 118, 158, (0, 432, BJ1+110), 6), *[cyl(150, 130, (k*75-(130 if k < 0 else 0), 432, BJ1+110), 'x', c=3) for k in (-1, 1)], *[cyl(164, 14, (k*205-7, 432, BJ1+110), 'x', c=2) for k in (-1, 1)], *[box(260, 6, 162, (0, y, BJ1+110)) for y in (400, 432, 464)]), cyl(50, 300, (0, 300, BJ1+110), 'y')), 'cast_paint')
s.part('actuator_position_box', union(box(130, 84, 96, (0, 533.1, BJ1+110), 6), cyl(66, 24, (0, 575, BJ1+110), 'y', c=5), cyl(22, 24, (30, 534, BJ1+38)), cyl(22, 24, (-30, 534, BJ1+38))), 'paint_grey')
with s.frame(T=BYT, cyl=cyl_of(BY_Y)):
    for k in ('bypass_stub', 'bypass_saddle_weld', 'bypass_stub_wool', 'bypass_stub_sheet', 'bypass_collar', 'butterfly_valve_body', 'butterfly_shaft', 'butterfly_end_cover', 'butterfly_gland', 'actuator_bracket', 'actuator_housing', 'actuator_position_box'): s.put(k)
    s.put('butterfly_disc', at=(0, 0, BJ1+110), rot=(0, 24, 0))
    for z in (BJ1, BJ2): s.joint((0, 0, z), (0, 0, 1), 406, id=390, material='hot_steel', hot=True)
    for y, d in ((-268.6, -1), (268.6, 1)): s.bolted(12, [aim((58*cos(a) if d < 0 else 50*cos(a), y, BJ1+110+(58*sin(a) if d < 0 else 50*sin(a))), (0, d, 0)) for a in range(30, 360, 60)], L=26)
    s.bolted(12, [aim((k*212.2, 432+60*cos(a), BJ1+110+60*sin(a)), (k, 0, 0)) for k in (-1, 1) for a in range(45, 360, 90)], L=20); s.bolted(12, [aim((k*76, 372.2, BJ1+110+z), (0, 1, 0)) for k in (-1, 1) for z in (-52, 52)], L=11) if False else None
    for a in range(10, 360, 30): z = Z0+math.sqrt((RB+6.9)**2-(289*cos(a))**2); s.put('cladding_screw', T=aim((289*cos(a), 289*sin(a), z), (289*cos(a), 0, z-Z0), a))
    a, b = BJ2+31.7, BE-31.7; m_ = (a+b)/2; W_ = [(m_-120+40*q+dz, rr) for q in range(6) for dz, rr in ((2, 204), (12, 240), (28, 240), (38, 204))]
    s.put(s.part('bypass_bellows', lathe([(195, a), (203, a), (203, m_-126)]+[(rr, z) for z, rr in W_]+[(203, m_+126), (203, b), (195, b), (195, m_+126)]+[(rr-3, z+((2 if k % 4 == 1 else -2) if rr > 210 else 0)) for k, (z, rr) in reversed(list(enumerate(W_)))]+[(195, m_-126)], 64), 'stainless'))
    half = lambda g, k: g ^ box(900, 900, 2000, (0, k*450.8, (a+b)/2)).rotate((0, 0, 40))          # two halves, held by the two bands
    for k in (-1, 1): s.put(s.part(f'bypass_bellows_wool_{(k+3)//2}', half(tube(2*BY_R-10, 480.6, b-a-150, (0, 0, a+75), n=48), k), 'lagging')); s.put(s.part(f'bypass_bellows_sheet_{(k+3)//2}', half(union(tube(2*BY_R, 2*BY_R-2.6, b-a-140, (0, 0, a+70), n=96), *[tube(2*BY_R-2, 407, 1.6, (0, 0, z)) for z in (a+70.2, b-71.8)]), k), 'cladding'))
    for z in (a+120, b-120): s.put(s.kind('bypass_band', lambda: tube(2*BY_R+3, 2*BY_R+.8, 19, (0, 0, -9.5), n=72), 'stainless'), at=(0, 0, z)); s.put('band_buckle', T=aim(((BY_R+1.6)*cos(100), (BY_R+1.6)*sin(100), z), (cos(100), sin(100), 0), 0))
    f = fl(406); hb = [T[:3, 3] for T in ring(f['n'], f['pcd']/2, a0=180/f['n'])]
    s.put(f"flange_406_{f['od']}", at=(0, 0, BE-1.5)); s.put(f"gasket_406_{f['od']}", at=(0, 0, BE))
    s.put(s.part('bypass_blank_flange', cut(cyl(f['od'], f['t'], c=1.5, n=72), *[cyl(f['d']*1.12, 90, (q[0], q[1], -20), n=14) for q in hb]), 'steel'), at=(0, 0, BE+1.6))
    s.bolted(f['d'], [mat((q[0], q[1], BE+1.8+f['t'])) for q in hb], L=2*f['t']+3+f['d'], mat_='black_bolt'); s.many(f"nut_m{f['d']}", [mat((q[0], q[1], BE-1.5-f['t']), (180, 0, 0)) for q in hb])
BP_ = lambda *q: tuple((BYT@np.array([*q, 1.]))[:3])
s.port('bypass_actuator_air', at=BP_(-30, 534, BJ1+38), to=tuple(-BYD), with_='pipes', od=10); s.port('bypass_actuator_signal', at=BP_(30, 534, BJ1+38), to=tuple(-BYD), with_='wiring', od=12)
if __name__ == '__main__':
    from fit import seat, guests, land, wells, bores, gripped
    land(s, [('data_plate_*', ['rivet_5'], ['*sheet*', 'fixed_column*', '*_collar', 'manhole_cover_pad', 'end_hub_cap'], 12), ('warning_plate_hot', ['warning_*', 'cladding_rivet'], '*sheet*', 10), ('box_handle', ['cladding_rivet'], ['manhole_cover_pad', 'joint_box*', 'outlet_box*', 'bellows_box_[ul]*', 'inspection_box'], 6), ('blanket_lacing_hook', [], 'lower_bend_blanket', 12)])
    gripped(s, 'cladding_screw')
    s.drill(skip=('cladding_screw', '*rivet*', 'leg_nut*'))
    with guests(s, dict(valve=['bellows_*'], pipes=['thermo_*_140'])): seat(s, [('bellows_box_wool*', 'valve:_*', 'body'), ('water_main_heat_shield*', 'pipes:_*', 'body')])
    seat(s, [(w, '*', 'body') for w in ('*wool*', '*blanket', '*packing')]+                                    # wool and cloth lie round whatever stands in them
            [('cover_hinge_arm', 'manhole_bolt', 2), ('foot_brace*', 'hex_m20*', 1), ('saddle_end_plate*', 'nut_*', 1), ('*', 'hex_m*', .5), ('*', 'nut_m*', .5)]+         # spot faces under heads and nuts
            [('joint_box*', q, 'body') for q in ('flange_*', 'outlet_*', 'nut_*', 'band_buckle')]+[]+
            [('*sheet*', q, 'body') for q in ('band_buckle', '*collar', 'end_hub_cap', 'cladding_carrier_*', 'warning_*', 'data_plate*', 'line_bracket*', 'latch_*')]+[('cladding_band*', 'band_buckle', 'body'), ('outlet_collar*', 'band_buckle', 'body'), ('saddle_opening_collar', 'end_*sheet*', 'body'), ('saddle_opening_collar', 'outlet_collar*', 'body'), ('wool_mat*', 'outlet_wool_inner', 'body')]+
            [(q, 'latch_*', 'body') for q in ('bellows_box_[lu]*', 'outlet_box*')]+[('outlet_box*', 'box_handle', 'body'), ('latch_loop', 'latch_base', 'body'), ('*', 'manhole_bolt', 2), ('*_ring', 'length_bolt', 1)]+
            [('receiver_shell_course*', 'stub_pipe*', 'body'), ('dished_end', 'soot_nozzle', 'body'), ('outlet_stub*', 'grid_root_ring', 'body'), ('grid_end_ring', 'grid_end_bar*', 'body'), ('soot_drain_collector*', 'drain_drop_pipe*', 'body'), ('soot_drain_collector*', 'clamp_*', 'body')]+
            [(q, 'cladding_screw', 'body') for q in ('cladding_carrier_*', 'end_*sheet*', 'elbow_sheet*', '*_collar*', 'line_bracket', 'data_plate*', 'manhole_cover')]+
            [('cladding_band*', 'warning_plate_hot', 'body'), ('joint_box_quarter*', 'saddle_opening_collar*', 'body')]+
            [('shackle_bow', 'shackle_pin', 'body'), ('stay_clevis*', 'stay_eye*', 'body'), ('cover_hinge_bracket', 'cladding_screw', 'body'), ('end_*sheet*', 'cover_hinge_bracket*', 'body'), ('cladding_sheet_cut_29*', 'end_pie_sheet*', 'body'), ('cladding_sheet_*_end_*', 'end_pie_sheet*', 'body'), ('actuator_bracket*', 'butterfly_gland*', 'body'), ('soot_blind_flange*', 'washing_cock', 'body'), ('pipe_lug*', 'blanket_tie_wire', 'body'), ('water_main_heat*', 'shield_arm*', 'body'), ('cover_hinge_arm*', 'manhole_cover_pad', 'body'),
             ('gauge_case*', 'gauge_stem*', 'body'), ('gauge_case*', 'dial_pocket', 'body'), ('gauge_dial*', 'gauge_needle*', 'body'), ('valve_bonnet*', 'valve_spindle*', 'body'), ('handwheel*', 'valve_spindle*', 'body'), ('handwheel*', 'valve_bonnet*', 'body')], spare=('hex_m*', '*nut*', '*stud*', '*bolt*', '*rod*'), crumb=1000.)
    wells(s, [('gas_elbow*', None, 125, 100), ('lower_bend_blanket*', 54, 90, 200), ('lower_bend_blanket*', 78, 0, 200)])
    bores(s, [('drain_drop_pipe_*', (0, 0, ZC_), (0, 0, 1), 52, 20, 80, ['soot_drain_collector*', 'drain_tee_weld*']), ('soot_nozzle', (0, 0, 0), (0, 0, 1), 102, 80, 20, ['dished_end*'])])
    s.save()
