"""Running gear: connecting rod, crosshead, guide shoes, toggle lever, piston-oil return. One set per cylinder at its own crank angle.
Main dimensions: layout.py (published or measured on the maker's drawing). Everything marked A is assumed so that parts fit.
Frames: ROD = origin on the crankpin centre, Z up the rod to the crosshead pin 2900 above.  XH = origin on the crosshead pin centre, never turned.
Fit, calculated (one full turn in steps of 1 degree): the palm clears the web backs by 57, the elbow of the toggle lever clears the crankcase wall by 49."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from kit import *; from layout import *; from broken import broken
s = Sub('running')
YP = lambda b: b.rotate((-90, 0, 0))                  # a part turned about Z -> turned about Y
def yc(d, y0, y1, x=0, z=0, c=0, n=None): return cyl(d, y1-y0, (x, y0, z), 'y', c, n)
def arc(cx, cz, r, a0, a1, n=10): return [(cx+r*cos(a0+(a1-a0)*i/n), cz+r*sin(a0+(a1-a0)*i/n)) for i in range(n+1)]
def bez(p, q, r, n=8): return [tuple((1-t)**2*np.array(p)+2*t*(1-t)*np.array(q)+t*t*np.array(r)) for t in (i/n for i in range(n+1))]
def sym(half): return half+[(-x, z) for x, z in half[::-1]]        # right half of an outline, bottom to top -> whole
def loft(secs):
    k = len(secs[0]); V = np.concatenate(secs); F = []; i = np.arange(k); j = (i+1) % k; L = len(secs)
    for a in range(L-1): F += [np.c_[a*k+i, a*k+j, (a+1)*k+j], np.c_[a*k+i, (a+1)*k+j, (a+1)*k+i]]
    o = np.arange(1, k-1); F += [np.c_[0*o, o+1, o], np.c_[0*o, o, o+1]+(L-1)*k]; return solid(V, np.concatenate(F))
def sup(rx, ry, p, z, n=64):                          # superellipse: p=2 oval, p=8 nearly a rectangle
    a = (np.arange(n)+.5)*2*np.pi/n; c, q = np.cos(a), np.sin(a); return np.c_[rx*np.sign(c)*abs(c)**(2/p), ry*np.sign(q)*abs(q)**(2/p), np.full(n, z)]
def tabwasher(d):                                     # A: washer with one tab bent up against the head
    af = HEX(d); return union(tube(2.1*d, 1.08*d, 2.2, n=20), box(.9*d, 2.2, .62*d, (0, af/2+1.6, .31*d)), box(.9*d, max(3, 1.05*d-af/2+1), 2.2, (0, (af/2+1.05*d)/2, 1.1)))
def plug(d, w=8): return union(cyl(1.45*d, .3*d, c=.04*d, n=24), cyl(d, w*2+.1, (0, 0, -w*2), n=18))-M.extrude(hexagon(.62*d), .5*d).translate((0, 0, -.12*d))
def mouth(r, y, d, c=5, z=0): return YP(lathe([(r-9, 0), (r+c, 0), (r-9, c+9)], 128)).translate((0, y, z)) if d > 0 else YP(lathe([(r-9, 0), (r-9, -c-9), (r+c, 0)], 128)).translate((0, y, z))     # cutter: 45 degree chamfer at the end of a bore, going into the work along d
L = ROD; HY = 184                                     # half width of the bottom end, between webs that stand at +-190
RJ, RB = D_PIN/2+BEARING_CLEAR/2, 525                              # shell bore, shell seat (shell 30 thick)
BX, ZS = 588, 262                                     # M110 studs, their nut seats above and below the joint
CR, XB = D_XH/2, D_XH/2+15; SX, SY = 625, 440; TX, TY = 545, 335; ZP = L-XB-190; ZLOW = 2670-L; ZCAP = 178       # small end: pin, shell seat, half widths, M80 studs, palm underside, stud seats
Y1, YH = 668, 701                                     # outer end of the shoes' running faces (the rails end at 677) and of their hubs, which pass the recessed middle of the frames; pin ends at 682
HOLES_PALM = [(q*SX, t*165, L-120, q) for q in (1, -1) for t in (1, -1)]
# ================================================================ connecting rod
def inside(x, z, X=676):                              # pull a point of the palm in until, with the rod 25.6 degrees over, it stays within X of the middle: the side strips of the shoes begin at 688
    r, f = math.hypot(x, z-L), math.degrees(math.atan2(x, L-z)); m = X/sin(min(90, f+25.6)); return (x*min(1, m/r), L+(z-L)*min(1, m/r))
def rod_body():
    foot = xz(sym([(705, 2), (705, 236)]+bez((698, 252), (548, 330), (398, 735), 10)), -HY, HY, 7)
    # shank round, 360, parallel from 1200 to 1950: width and parallel middle scaled from the maker's sheet (RT-flex96C-B manual, removal sheet p. 18-27); that it is round is ours, the sheet shows one view only
    Z = [(690, 420, 9, HY), (735, 398, 8, HY), (770, 350, 6, HY), (810, 308, 4.6, HY), (860, 268, 3.6, HY), (930, 230, 2.8, 183.5), (1020, 201, 2.3, 182), (1110, 186, 2.08, 181), (1200, 180, 2, 180), (1950, 180, 2, 180), (2010, 185, 2.08, 180.5), (2070, 199, 2.3, 182), (2120, 220, 2.8, 183.5), (2165, 250, 3.8, HY), (2200, 284, 5, HY), (2225, 314, 6.5, HY), (2243, 340, 9, HY), (2300, 340, 9, HY)]
    sh = loft([sup(rx, ry, p, z, 96) for z, rx, p, ry in Z])
    palm = xz(sym([inside(*q) for q in bez((345, ZP), (560, ZP+60), (SX-3, ZP+392), 14)]+[inside(SX, ZP+400), inside(SX, ZP+425), (SX, L-2)]), -SY, SY, 6) ^ yz([(-SY, ZP+118), (-HY-14, ZP), (HY+14, ZP), (SY, ZP+118), (SY, L), (-SY, L)], -SX-9, SX+9, 5)
    c = [yc(2*RB, -999, 999, n=128), yc(2*XB, -999, 999, 0, L, n=128), cyl(56, L, n=28), yc(2*(RB+12), -20, 20, n=128) ^ bx((-600, -30, 40), (600, 30, 600)), box(2*RB+16, 2*HY+9, 7, (0, 0, 0)), mouth(RB, -HY, 1), mouth(RB, HY, -1), mouth(XB, -SY, 1, z=L), mouth(XB, SY, -1, z=L)]
    c += [cyl(12.1/cos(180/24), 40, (q*706-(39 if q > 0 else 0), y, 205), 'x', n=24) for q in (1, -1) for y in (-22, 22)]
    for q in (1, -1):
        c += [cyl(118, 900, (q*BX, 0, -9), n=32), cyl(222, 700, (q*BX, 0, ZS), n=48)]+[cyl(25.02, 40, (q*650, t*140, 1), n=20) for t in (1, -1)]
        for t in (1, -1): c += [cyl(87, 600, (q*TX, t*TY, L-400), n=28), cyl(172, 500, (q*TX, t*TY, L+ZLOW-500), n=40), cyl(21.02, 40, (q*598, t*258, L-41), n=16)]
    c += [_hx(*h) for h in HOLES_BIG if h[2] > 0]+[_hx(*h) for h in HOLES_PALM]
    return cut(union(foot, sh, palm), c)
HOLES_BIG = [(q*705, t, z, q) for q in (1, -1) for t in (118, -118) for z in (120, -150)]
def _hx(x, t, z, q, d=48): return cyl((d-.3)/cos(180/24), 46, (x-45 if q > 0 else x-1, t, z), 'x', n=24)      # the plug of 47.6 or 29.6 holds in it
s.part('connecting_rod', rod_body(), 'forged')
def big_cap():
    b = xz(sym([(0, -675), (322, -675)]+bez((345, -672), (590, -610), (697, -263), 12)+[(705, -250), (705, -2)])[1:-1], -HY, HY, 7)
    c = [yc(2*RB, -999, 999, n=128), box(2*RB+16, 2*HY+9, 7), mouth(RB, -HY, 1), mouth(RB, HY, -1)]+[cyl(12.1/cos(180/24), 40, (q*706-(39 if q > 0 else 0), y, -205), 'x', n=24) for q in (1, -1) for y in (-22, 22)]
    for q in (1, -1): c += [cyl(118, 900, (q*BX, 0, -890), n=32), cyl(222, 700, (q*BX, 0, -ZS-700), n=48)]+[cyl(25.02, 40, (q*650, t*140, -41), n=20) for t in (1, -1)]+[cyl(39, 60, (q*150, t*90, -676), n=16) for t in (1, -1)]
    c += [_hx(*h) for h in HOLES_BIG if h[2] < 0]+[box(420, 120, 14, (0, 0, -675)), cyl(40, 200, (0, 0, -680), n=20)]
    return cut(b, c)
s.part('bottom_end_cap', big_cap(), 'forged')
def half(r, R_, y, up, zz=.5): b = yc(2*R_, -y, y, n=128)-yc(2*r, -y-9, y+9, n=128); return b ^ (bx((-R_-9, -y-9, zz), (R_+9, y+9, R_+9)) if up else bx((-R_-9, -y-9, -R_-9), (R_+9, y+9, -zz)))
RW = RJ+5                                             # white metal 5 thick in a steel back. A
for up, n in ((1, 'upper'), (0, 'lower')):
    k = [cyl(24, 2400, (-1200, 0, 55), 'x', n=16)] if up else [cyl(30, 1200, (0, t, -1200), n=16) for t in (-90, 90)]
    s.part(f'bottom_end_shell_{n}', cut(half(RW+.05, RB+.1, 178, up), k), 'steel')
    # the half the rod presses on the pin is plain, as the sheet shows the shell (RTA96C manual V.04, p. K-14): the oil goes round behind it in a groove of the rod's seat, 40 wide and 12 deep, and through a hole at either horn into the pockets. Groove and holes: ours
    g = [bx((q*(RJ+6)-14 if q > 0 else -RJ-6, -140, -80), (RJ+6 if q > 0 else -RJ-6+14, 140, 80)) for q in (1, -1)]       # oil pockets at the horns
    s.part(f'bottom_end_white_metal_{n}', cut(half(RJ, RW, 178, up), k+g+[yc(2*RJ, -999, 999, n=128).scale(((RJ+.1)/RJ, 1, 1))]), 'white_metal')
def shim(t): return plate(poly([(532, -178), (704, -178), (704, -30), (728, -24), (728, 24), (704, 30), (704, 178), (532, 178)]), t, holes=[circ(BX, 0, 120), circ(650, 140, 25), circ(650, -140, 25), circ(716, 0, 9)])
s.part('bottom_end_shim_2mm', shim(1.9), 'brass'); s.part('bottom_end_shim_1p5', shim(1.5), 'stainless')
def big_stud():                                       # M110, waisted, thread at both ends, 830 long
    h = ZS+12+110+52; t = 150; w = [(0, 0), (43, 0), (43, 2*(h-t)), (0, 2*(h-t))]; return union(thread(110, t, 9).translate((0, 0, -h)), lathe([(0, -h+t-1), (52, -h+t-1), (50, -h+t+24), (44, -h+t+60), (44, -60), (54, -34), (54, 34), (44, 60), (44, h-t-60), (50, h-t-24), (52, h-t+1), (0, h-t+1)], 32), thread(110, t, 9).translate((0, 0, h-t)))
s.part('bottom_end_stud', big_stud(), 'black_bolt')
s.part('bottom_end_seat_washer', lathe([(57, 0), (104, 0), (106, 2), (106, 7), (100, 12), (57, 12)], 40), 'ground')
def hnut(d, od, h): return cut(lathe([(d*.5, 0), (od/2-5, 0), (od/2, 5), (od/2, h*.44), (od/2-4, h*.44+3), (od/2-4, h*.44+9), (od/2, h*.44+12), (od/2, h-14), (od/2-12, h), (d*.5+8, h), (d*.5, h-6)], 48), [cyl(.16*d, od, (0, 0, .24*h), (cos(a), sin(a), 0), n=12).translate((od*.37*cos(a), od*.37*sin(a), 0)) for a in range(0, 360, 45)])
s.part('bottom_end_hydraulic_nut', hnut(110, 202, 110), 'black_bolt')
s.part('stud_thread_cap', lathe([(0, 54), (0, 66), (50, 66), (62, 60), (64, 54), (64, 0), (56.5, 0), (56.5, 54)], 36)-union([cyl(9, 40, (64.6*cos(a), 64.6*sin(a), 40), n=8) for a in range(0, 360, 20)]+[cyl(8.6, 40, (0, y, 27), 'y', n=10) for y in (-80, 40)]), 'galv')
s.part('bottom_end_nut_lock', cut(union(bx((705.2, -38, 172), (717, 38, 286), 2), hull(bx((705.2, -38, 270), (717, 38, 280), 1), bx((705.2, -20, 300), (717, 20, 318), 1)), cyl(15.5, 26, (680, 0, ZS+38.4), 'x', c=1.5, n=16)), [cyl(13.2, 40, (700, y, 205), 'x', n=12) for y in (-22, 22)]), 'steel'); s.part('nut_lock_bolt_m12', hexbolt(12, 38, False), 'zinc_bolt'); s.part('nut_lock_tab_washer', tabwasher(12), 'steel')
s.part('stud_cap_set_screw', capscrew(8, 5), 'black_bolt')
s.part('bottom_end_dowel', cyl(25, 70, (0, 0, -35), c=2, n=20), 'ground')
s.part('lifting_hole_plug_m48', plug(47.6, 15), 'steel'); s.part('cap_drain_plug', plug(38.6, 12), 'brass'); s.part('return_box_drain_plug', plug(38.6, 12), 'brass')
# ---------------- crosshead bearing, in the rod's frame about the pin centre
def xh_cap():                                         # one piece, 1250 x 615 x 880: two arches at y 232..440, joined along both flanks; between them the window for the piston rod's foot, the oil arm and the return cup
    b = [xz(sym([(XB-60, 2), (SX, 2), (SX, ZCAP), (484, ZCAP), (472, ZCAP+10), (466, 270), (452, 350)]+[(p[0], min(p[1], 615)) for p in arc(0, 0, 621, 47, 90, 12)[:-1]]), 232, SY, 6)]
    b.append(b[0].mirror((0, 1, 0)))
    b.append(xz([(485*cos(a), 485*sin(a)) for a in (20, 15, 10, 5, .3)]+[(SX, 2), (SX, 180), (548, 226)], -240, 240, 0))                     # exhaust side: clear of the shims' tongue under the piston rod, 25.6 degrees over
    b.append(xz([(-485*cos(a), 485*sin(a)) for a in (.3, 5, 10)]+[(-SX+10, 74), (-SX, 66), (-SX, 2)], -240, 240, 0))                       # fuel side: lower, the oil arm and the pipe of the return cup pass above it
    c = []
    for g in (1, -1):
        c += [yc(2*XB, 0, g*999, n=128) if g > 0 else yc(2*XB, -999, 0, n=128) , mouth(XB, g*232, g), mouth(XB, g*SY, -g)]+[cyl(87, 900, (q*TX, g*TY, -9), n=28) for q in (1, -1)]+[cyl(178, 500, (q*TX, g*TY, ZCAP), n=40) for q in (1, -1)]+[cyl(21.02, 40, (q*598, g*258, 1), n=16) for q in (1, -1)]
        c += [cyl(30, 60, (0, g*TY, 577), n=14)]+[_hx(q*SX, g*TY, 90, q, 30) for q in (1, -1)]+[cyl(12.6, 30, (q*TX+x, g*419.5, ZCAP-26), n=10) for q in (1, -1) for x in (-42, 42)]
    return cut(union(*b), c)
s.part('crosshead_bearing_cap', xh_cap(), 'forged')
GR = [(CR*sin(a), -CR*cos(a)) for a in range(-64, 65, 16)]      # nine axial oil grooves 1/9 of the arc apart: the pin only rocks
s.part('crosshead_shell_lower', cut(half(CR+5.05, XB+.1, 436, 0), cyl(56, 900, (0, 0, -900), n=24), *[cyl(16, 900, (0, 0, 0), (x, y, z), n=10) for y in (0,) for x, z in GR[1::2]]), 'steel')
s.part('crosshead_white_metal_lower', cut(half(CR+.25, CR+5, 436, 0), [yc(17, -392, 392, x, z, n=12) for x, z in GR]+[cyl(56, 900, (0, 0, -900), n=24)]), 'white_metal')
s.part('crosshead_shell_upper', half(CR+5.05, XB+.1, 100, 1), 'steel'); s.part('crosshead_white_metal_upper', cut(half(CR+.25, CR+5, 100, 1), [yc(2*CR+.75, -999, 999, 0, .225, n=128)]), 'white_metal')      # bored .225 off centre: .75 across, .85 up and down together with the lower half (tolerances/fits.md)
for n, t in (('1p9', 1.9), ('1p2', 1.2)): s.part(f'crosshead_shim_{n}', plate(poly([(472, 236), (622, 236), (622, 310), (640, 316), (640, 354), (622, 360), (622, 436), (472, 436)]), t, holes=[circ(TX, TY, 88), circ(598, 258, 21)]), 'brass' if t > 1.5 else 'stainless')
def top_stud(): a, b = ZLOW-92, ZCAP+13+68+44; return union(thread(80, 118, 6.5).translate((0, 0, a)), lathe([(0, a+117), (37.5, a+117), (33, a+150), (33, -50), (40, -30), (40, 30), (33, 50), (33, b-160), (37.5, b-129), (0, b-129)], 28), thread(80, 130, 6.5).translate((0, 0, b-130)))
s.part('crosshead_stud_m80', top_stud(), 'black_bolt'); s.part('crosshead_nut_m80', nut(80, 68), 'black_bolt'); s.part('crosshead_stud_washer', lathe([(41, 0), (64, 0), (66, 2), (66, 11), (64, 13), (41, 13)], 36), 'ground')
s.part('crosshead_nut_lock_plate', plate([(-60, 0), (60, 0), (60, 33), (-60, 33)], 24, 1.5, holes=[circ(-42, 17, 13), circ(42, 17, 13)]), 'steel')
s.part('lock_plate_screw_m12', hexbolt(12, 46, False), 'zinc_bolt'); s.part('lock_plate_tab_washer_m12', tabwasher(12), 'steel')
s.part('crosshead_cap_dowel', cyl(21, 60, (0, 0, -30), c=2, n=16), 'ground'); s.part('cap_lifting_plug_m30', plug(29.6, 10), 'steel')
# ================================================================ crosshead pin
BA = 46; KB = 27                                     # KB: bolts of the arm, either side of its middle
SAD_Y = (68, 200)                                     # the oil arm sits on the pin's bare middle, this angle above the horizontal, bolts at these Y. A
CUPA = 44; CUPB = [(-455*cos(CUPA), y, 455*sin(CUPA)) for y in (-72, -122)]     # bolts of the return cup's foot
OILZ = -300; sphere_ = lambda d, at: M.sphere(d/2, 24).translate(at)
def pin_():
    # one thickness from end to end, as WinGD's X92DF has it (Maintenance Manual 2020-10, fig. 8-51 and 8-52): so it slides through a shoe and through the hole in the column
    e = 682; p = YP(lathe([(0, -e), (446, -e), (450, -e+4), (450, e-4), (446, e), (0, e)], 128)); ax = lambda p0, p1, d, n=16: aimed(cyl(d, float(np.linalg.norm(np.subtract(p1, p0))), n=n), p0, tuple(np.subtract(p1, p0))); far = lambda a, b, k: tuple(np.array(a)+(np.array(b)-np.array(a))*k)
    c = [bx((-460, -230, ROD_FOOT_Z), (460, 230, 460)), bx((-52, -252, ROD_FOOT_Z), (52, 252, 460)), *[cyl(40.02, 60, (0, y, ROD_FOOT_Z-24), n=24) for y in (-170, 170)], *[cyl(64.4, 115, (x, y, ROD_FOOT_Z-105), n=32) for x in (-208.8, 208.8) for y in (-150, 150)], cyl(142, 60, (0, 0, ROD_FOOT_Z-47), n=32)]
    c += [yc(442, *q, c=6, n=56) for q in ((-e-1, -215), (215, e+1))]                       # hollow ends, for weight
    c += [yc(90, -999, 999, 0, OILZ, n=24)]+[yc(111, *q, 0, OILZ, n=32) for q in ((-e-1, -e+42), (e-42, e+1))]      # bearing oil runs the length of the pin low down, plugged at both ends
    c += [ax((0, y, OILZ), far((0, y, OILZ), (CR*sin(a), y, -CR*cos(a)), 1.2), 26, 12) for y in (-330, -110, 110, 330) for a in (-32, 0, 32)]+[ax((0, y, OILZ), far((0, y, OILZ), (g*443, y, -78), 1.1), 20, 12) for y in (-576, 576) for g in (1, -1)]     # to the big shell, and to the two shoes
    p1, p2 = (-CR*cos(BA), 108, CR*sin(BA)), (-CR*cos(BA), 160, CR*sin(BA)); q1, q2 = (0, 0, 40), (0, 160, OILZ)
    c += [cyl(84, 400, (0, 0, 0), n=28), sphere_(84, (0, 0, 0)), ax(q1, far(q1, p1, 1.08), 46, 20), ax(q2, far(q2, p2, 1.06), 30)]          # piston oil: from the arm to the middle and up into the rod; bearing oil: from the arm down to the long bore. The two never meet
    c += [aimed(cyl(24.6, 66, n=12), (-470*cos(BA)+k*KB*sin(BA), y, 470*sin(BA)+k*KB*cos(BA)), (cos(BA), 0, -sin(BA))) for k in (1, -1) for y in SAD_Y]+[aimed(cyl(16.6, 70, n=10), q, (cos(CUPA), 0, -sin(CUPA))) for q in CUPB]
    c += [bx((404, g*463.5-8.5, -260), (460, g*463.5+8.5, 260)) if x > 0 else bx((-460, g*463.5-8.5, -260), (-404, g*463.5+8.5, 260)) for g in (1, -1) for x in (1, -1)]      # flat slots for the holding plates of the shoes
    return cut(p, c)
s.part('crosshead_pin', pin_(), 'ground')
s.part('pin_bore_plug', union(cyl(110, 26, c=2), cyl(50, 3, (0, 0, 25.9)))-M.extrude(hexagon(27), 30).translate((0, 0, 14)), 'steel')
# two plates on each shoe, in a slot of the pin's flank, keep the pin from wandering out of the shoe; without them the pin can be drawn through (X92DF, 8.6.2 step 44)
s.part('shoe_holding_plate', bx((410, 457.9, -150), (515, 469.9, 150), 2)-union([yc(17, 440, 490, 490, z, n=14) for z in (-110, 110)]), 'steel'); s.part('shoe_plate_bolt_m16', hexbolt(16, 42, False), 'zinc_bolt'); s.part('shoe_plate_tab_washer', tabwasher(16), 'steel')
# ================================================================ guide shoes. Built for +Y; the other one is the same turned half round
def shoe():
    q, lo, hi = 735, -600, 608; hub = yc(1044, 452, YH, c=5, n=96)-bx((-340, 440, 498), (340, 720, 700))
    fp = [bx((g*q if g < 0 else q-62, 452, lo), (g*q+62 if g < 0 else q, Y1, hi), 6) for g in (1, -1)]
    top = bez((q-40, hi-70), (430, hi-110), (300, 430), 8); bot = bez((300, -430), (430, lo+110), (q-40, lo+70), 8)
    web = xz(sym(bot+top), 535, 585)
    rim = []
    for g in (1, -1):
        for a, o in ((top, -1), (bot, 1)): p = [(g*x, z) for x, z in a]; rim.append(xz(p+[(x, z+o*42) for x, z in p[::-1]], 478, 642, 5))
    rib = [xz([(g*380, z-15), (g*(q-60), z-20), (g*(q-60), z+20), (g*380, z+15)], 470, 650, 4) for g in (1, -1) for z in (-250, 0, 250)]
    b = union([hub, web]+fp+rim+rib)
    c = [yc(925.8, 400, 720, n=128)]+[bx((400, 440, -152), (600, 470.2, 152)) if g > 0 else bx((-600, 440, -152), (-400, 470.2, 152)) for g in (1, -1)]
    c += [xz(CS.batch_hull([CS.circle(40, 20).translate((g*(500-w), z)) for w in (-60, 30)]), 500, 620) for g in (1, -1) for z in (-370, 370)] 
    c += [yc(60, 500, 620, g*604, z, n=24) for g in (1, -1) for z in (-125,)]
    c += [cyl(26.6, 100, (0, 560, 440), n=16)]+[cyl(15.8, 70, (g*170, 560, 436), n=12) for g in (1, -1)]+[cyl(17, 60, (g*705, 451, z), 'y', n=10) for g in (1, -1) for z in STRIP_Z]
    c += [cyl(8.4, 24, (g*716, y, z), n=8) for g in (1, -1) for y in WIPE_Y for z in (hi-23, lo-1)]
    c += [cyl(8.4, 30, (g*699+x, 649, lo-1), n=8) for g in (1, -1) for x in (-15, 15)]
    c += [cyl(8, 420, (g*340, 560, z), (g, 0, 0), n=12) for g in (1, -1) for z in (-286, 4, 294)]          # oil from the bush out to the slots
    return cut(b, c)
NZS = 366; STRIP_Z = [sg*z for sg in (1, -1) for z in (60, 185, 310, 540)]; WIPE_Y = [474, 520, 566, 612]
s.part('guide_shoe', shoe(), 'cast')
s.part('guide_shoe_bush', YP(tube(926, 900.3, 207, c=2, n=128)-cyl(21, 600, (0, -600, 87), 'y', n=12))-union([cyl(8, 420, (g*340, 560, z), (g, 0, 0), n=12) for g in (1, -1) for z in (-286, 4, 294)]), 'bronze')
SLOT_Z = (-286, 4, 294)                               # oil slots of the running face: short, thin, far apart, none along, a small hole in the middle of each, as the photograph in the Technology Review p. 15 shows them; about 290 apart, scaled there; three is ours
def liner():                                          # white metal on the running face, along +X
    b = bx((735.1, 456, -590), (749.6, 664, 598), 2.5); c = [box(8, 160, 6, (751, 560, z), 1.5) for z in SLOT_Z]+[cyl(8, 60, (720, 560, z), 'x', n=12) for z in SLOT_Z]; return cut(b, c)
s.part('guide_shoe_white_metal', liner(), 'white_metal')
def strip(): return cut(bx((688, 424.2, 20), (806, 450.4, 582), 4), [cyl(18, 60, (705, 420, z), 'y', n=12) for z in STRIP_Z[:4]]+[cyl(28, 18, (705, 423, z), 'y', n=16) for z in STRIP_Z[:4]]+[box(60, 6, 10, (790, 451, z), 1) for z in range(90, 560, 90)])
s.part('guide_side_strip', strip(), 'bronze'); s.part('guide_side_strip_with_strut', cut(strip(), [cyl(10.2, 60, (x, 420, NZS+z), 'y', n=10) for x, z in ((724, 22), (740, -22))]), 'bronze'); s.part('guide_side_strip_shim', cut(bx((688, 450.5, 24), (734, 451.9, 578)), [cyl(18, 60, (705, 420, z), 'y', n=12) for z in STRIP_Z[:4]]), 'stainless')
s.part('side_strip_screw_m16', capscrew(16, 60), 'black_bolt')
s.part('shoe_wiper', cut(bx((676, 456, 0), (749.9, 630, 6), 1), [cyl(9, 20, (716, y, -5), n=10) for y in WIPE_Y]), 'rubber'); s.part('shoe_wiper_keeper', cut(bx((690, 456, 6), (744, 630, 13), 1.5), [cyl(9, 20, (716, y, 0), n=10) for y in WIPE_Y]), 'brass')
s.part('wiper_screw_m8', capscrew(8, 34), 'zinc_bolt')
# ---------------- layer by layer: put them together
def rod_set(i):
    n = i+1
    s.put('connecting_rod'); s.put('bottom_end_cap')
    for u in ('upper', 'lower'): s.put(f'bottom_end_shell_{u}'); s.put(f'bottom_end_white_metal_{u}')
    for q in (0, 180):
        s.put('bottom_end_shim_2mm', at=(0, 0, 0), rot=(0, 0, q)); s.put('bottom_end_shim_1p5', at=(0, 0, -1.6), rot=(0, 0, q)); x = BX if q == 0 else -BX; s.put('bottom_end_stud', at=(x, 0, 0))
        for r in (0, 180):
            with s.frame(at=(x, 0, 0), rot=(r, 0, 0)): s.put('bottom_end_seat_washer', at=(0, 0, ZS)); s.put('bottom_end_hydraulic_nut', at=(0, 0, ZS+12)); s.put('stud_thread_cap', at=(0, 0, ZS+122.3)); s.put('stud_cap_set_screw', at=(0, 64.3 if r else -64.3, ZS+149.3), rot=(-90 if r else 90, 0, 0))
        for r in (0, 180):
            with s.frame(rot=(r, 0, q)):
                s.put('bottom_end_nut_lock')
                for y in (-22, 22): s.put('nut_lock_tab_washer', at=(717.1, y, 205), rot=(0, 90, 0)); s.put('nut_lock_bolt_m12', at=(719.4, y, 205), rot=(0, 90, 0))
        for t in (140, -140): s.put('bottom_end_dowel', at=(650 if q == 0 else -650, t, 0))
    for x, t, z, q in HOLES_BIG+HOLES_PALM: s.put('lifting_hole_plug_m48', at=(x, t, z), rot=(0, 90*q, 0))
    for q in (1, -1):
        for t in (1, -1): s.put('cap_drain_plug', at=(q*150, t*90, -675), rot=(180, 0, 0))
    with s.frame(at=(0, 0, L)):
        s.put('crosshead_shell_lower'); s.put('crosshead_white_metal_lower')
        for r in (0, 180):
            with s.frame(rot=(0, 0, r)):
                if not r: s.put('crosshead_bearing_cap')
                s.put('cap_lifting_plug_m30', at=(0, TY, 615)); s.put('crosshead_shell_upper', at=(0, 336, 0)); s.put('crosshead_white_metal_upper', at=(0, 336, 0))
                for q in (1, -1):
                    s.put('crosshead_stud_m80', at=(q*TX, TY, 0)); s.put('crosshead_stud_washer', at=(q*TX, TY, ZCAP)); s.put('crosshead_nut_m80', at=(q*TX, TY, ZCAP+13)); s.put('crosshead_stud_washer', at=(q*TX, TY, ZLOW), rot=(180, 0, 0)); s.put('crosshead_nut_m80', at=(q*TX, TY, ZLOW-13), rot=(180, 0, 0))
                    s.put('crosshead_nut_witness_mark', at=(q*TX+14, TY+62.1, ZCAP)); s.put('crosshead_nut_lock_plate', at=(q*TX, TY+67.5, ZCAP+.1)); s.put('crosshead_cap_dowel', at=(q*598, 258, 0)); s.put('cap_lifting_plug_m30', at=(q*SX, TY, 90), rot=(0, 90*q, 0))
                    for x in (-42, 42): s.put('lock_plate_tab_washer_m12', at=(q*TX+x, TY+84.5, ZCAP+24.2), rot=(0, 0, 180)); s.put('lock_plate_screw_m12', at=(q*TX+x, TY+84.5, ZCAP+26.6))
                s.put('crosshead_shim_1p9', at=(0, 0, 0)); s.put('crosshead_shim_1p2', at=(0, 0, -1.3))
                s.put('crosshead_shim_1p9_l'); s.put('crosshead_shim_1p2_l', at=(0, 0, -1.3))
for n in ('1p9', '1p2'): s.part(f'crosshead_shim_{n}_l', M(m3.Mesh(s.P[f'crosshead_shim_{n}'][0], s.P[f'crosshead_shim_{n}'][1])).mirror((1, 0, 0)), s.P[f'crosshead_shim_{n}'][2])
def xh_set(i):
    s.put('crosshead_pin')
    for r in (0, 180):
        with s.frame(rot=(0, 0, r)):
            s.put('pin_bore_plug', at=(0, 640.3, OILZ), rot=(-90, 0, 0))
            for g in (0, 180):
                s.put('shoe_holding_plate', T=mat() if not g else np.diag([-1., 1, -1, 1]))
                for z in (-110, 110): T = aim((490 if not g else -490, 457.8, z), (0, -1, 0)); s.put('shoe_plate_tab_washer', T=T); s.put('shoe_plate_bolt_m16', T=T@mat((0, 0, 2.3)))
            s.put('guide_shoe'); s.put('guide_shoe_bush', at=(0, 473, 0))
            s.put('guide_shoe_white_metal'); s.put('guide_shoe_white_metal_l')
            for g in ('', '_l'):
                for v, z in (('', 608.1), ('_d', -600.1)): s.put('shoe_wiper'+g+v, at=(0, 0, z)); s.put('shoe_wiper_keeper'+g+v, at=(0, 0, z))
                for v in ('', '_d'): s.put('guide_side_strip_with_strut' if (r, g, v) == (180, '', '') else 'guide_side_strip'+g+v); s.put('guide_side_strip_shim'+g+v)
            for g in (1, -1):
                for y in WIPE_Y: s.put('wiper_screw_m8', at=(g*716, y, 621.1)); s.put('wiper_screw_m8', at=(g*716, y, -613.1), rot=(180, 0, 0))
                for z in STRIP_Z: s.put('side_strip_screw_m16', at=(g*705, 440.5, z), rot=(90, 0, 0))
def mir(n, ax, new): v, f, m, _ = s.P[n]; s.part(new, M(m3.Mesh(v, f)).mirror(ax), m)
mir('guide_shoe_white_metal', (1, 0, 0), 'guide_shoe_white_metal_l')
for n in ('shoe_wiper', 'shoe_wiper_keeper', 'guide_side_strip', 'guide_side_strip_shim'): mir(n, (1, 0, 0), n+'_l'); mir(n, (0, 0, 1), n+'_d'); mir(n+'_l', (0, 0, 1), n+'_l_d')
# ================================================================ small tools for the rest
STROKE = {'0': '00 20 24 04 00', '1': '03 14 10', '2': '04 24 22 02 00 20', '3': '04 24 20 00/12 22', '4': '20 24 01 21', '5': '24 04 02 22 20 00', '6': '24 04 00 20 22 02', '7': '04 24 10', '8': '00 20 24 04 00/02 22', '9': '20 24 04 02 22', 'C': '24 04 00 20', 'Y': '04 12 24/12 10', 'L': '04 00 20', 'R': '00 04 24 22 02/12 20', 'O': '00 20 24 04 00', 'D': '00 04 14 23 21 10 00', 'X': '00 24/04 20', 'H': '00 04/20 24/02 22', 'W': '04 00 12 20 24', 'V': '04 10 24', 'K': '00 04/24 02 20', 'J': '24 20 00 01', 'Z': '04 24 00 20', 'Q': '00 20 24 04 00/11 20', ' ': '', '-': '02 22', 'M': '00 04 12 24 20', 'P': '00 04 24 22 02', 'S': '24 04 02 22 20 00', 'T': '04 24/14 10', 'E': '24 04 00 20/02 12', 'A': '00 04 24 20/02 22', 'F': '00 04 24/02 12', 'U': '04 00 20 24', 'N': '00 04 20 24', 'I': '10 14', 'G': '24 04 00 20 22 12', 'B': '00 04 14 13 12 22 20 00/02 12', '.': '10 11'}
OUTY = np.array([[-1., 0, 0, 0], [0, 0, 1, 0], [0, 1, 0, 0], [0, 0, 0, 1]])     # a face seen from +Y: X to the left, Y up, Z out
def lettering(txt, h, t, w=None):                     # raised or stamped letters: strokes on a 2 x 4 grid
    g = h/4; w = w or .17*h; o = []; x0 = -(len(txt)*3.1-1.1)*g/2
    for k, c in enumerate(txt):
        for path in STROKE[c].split('/') if STROKE[c] else []:
            q = [(x0+(k*3.1+int(a[0]))*g, (int(a[1])-2)*g) for a in path.split()]; o += [m3.CrossSection.batch_hull([circ(*p, w, 8), circ(*r_, w, 8)]) for p, r_ in zip(q, q[1:])]
    return M.extrude(reads(m3.CrossSection.batch_boolean(o, m3.OpType.Add)), t)
def stamped(w, h, lines, t=3):
    b = plate(rrect(w, h, 6), t, .5, holes=[circ(x*(w/2-9), y*(h/2-9), 5.4, 10) for x in (1, -1) for y in (1, -1)]); return cut(b, [lettering(q, z, 2).translate((0, y, t-.7)) for q, y, z in lines])
s.part('crosshead_nut_witness_mark', union(box(7, .5, 52, (0, .25, 40)), box(7, 28.7, .5, (0, 14.6, 24.4))), 'paint_yellow')
s.part('plate_rivet', lathe([(0, 0), (4.6, 0), (3.6, 2.4), (0, 3.2)], 10), 'steel')
def plate_at(name, w, h, T, t=3):
    s.put(name, T=T)
    for x in (1, -1):
        for y in (1, -1): s.put('plate_rivet', T=T@mat((x*(w/2-9), y*(h/2-9), t-.4)))
def lockwire(name, a, b, d=2.4):                      # twisted pair from bolt head a to bolt head b, a turn round each
    a, b = np.array(a, float), np.array(b, float); u = (b-a)/np.linalg.norm(b-a); Ln = np.linalg.norm(b-a); k = max(8, int(Ln/9)); z = np.array([0, 0, 1.]); v = np.cross(z, u); q = np.linspace(0, 1, k+1); r = d*.62
    o = [sweep(np.array([a+u*Ln*x+r*(v*math.cos(p+f)+z*math.sin(p+f)) for x, p in zip(q, q*Ln/22*2*math.pi)]), d, 0, n=6) for f in (0, math.pi)]
    o += [sphere(d*2.1, a), sphere(d*2.1, b)]; return s.part(name, union(o), 'stainless')
BETA = math.degrees(math.atan2(wall_x(424)-wall_x(4770), 4770-424))
def bead(pts, w, *off): return cut(weld(pts, w), list(off))      # a weld bead without the metal it lies against
def circle(r, z=0, da=15): return [(r*cos(a), r*sin(a), z) for a in range(0, 361, da)]
def wallT(z, y, off=0):                               # on the inner face of the fuel-side crankcase wall: X up the slope, Y towards the free end, Z into the crankcase
    T = np.eye(4); T[:3, 0], T[:3, 1], T[:3, 2] = (sin(BETA), 0, cos(BETA)), (0, -1, 0), (cos(BETA), 0, -sin(BETA)); T[:3, 3] = np.array([-wall_x(z), y, z])+T[:3, 2]*(off-.2); return T
# ================================================================ toggle lever: oil from the wall to the moving crosshead. 980 and 590 between centres: RTA96C manual V.04, p. K-16
AX, AZ = -1253, 3310; RBH = 727; BXH, BZH = -RBH*cos(BA), RBH*sin(BA); L1, L2 = 980, 590; EY1, EY2 = 280, 205; EW = 70      # fixed joint; crosshead joint about the pin; link lengths; where the eyes stand in Y; their width
def bush(L, W):                                       # bronze of a hinge; at each (z, width, bore) six windows with a groove inside and outside, so that the oil passes whatever way the pin stands
    return cut(tube(96, 80.3, L, c=1.5, n=40), [tube(99, 91, w, (0, 0, z-w/2), n=40) for z, w, _ in W]+[tube(85.3, 60, w, (0, 0, z-w/2), n=40) for z, w, _ in W]+[cyl(d, 99, (0, 0, z), (cos(q), sin(q), 0), n=14) for z, _, d in W for q in range(0, 360, 60)])
def eye(): return cut(union(lathe([(48, 0), (74, 0), (80, 6), (80, EW-6), (74, EW), (48, EW)], 48).rotate((-90, 0, 0)), cyl(68, 104, (0, EW/2, 26), 'x', c=3, n=32) - yc(97, -9, 99), cyl(54, 104, (0, EW/2, -44), 'x', c=2, n=24)-yc(97, -9, 99), box(48, 16, 70, (79, EW/2, -12), 3)), yc(96.4, -9, 99, n=40), cyl(50, 200, (0, EW/2, 26), 'x', n=24), cyl(33, 200, (0, EW/2, -44), 'x', n=16), *[yc(10.4, y0, y1, 61*cos(a), 61*sin(a), n=8) for a in range(30, 360, 60) for y0, y1 in ((-9, 20), (EW-20, EW+9))])
s.part('toggle_link_eye', eye(), 'forged'); s.part('toggle_joint_bush', YP(bush(EW-4, [(33, 32, 30)])), 'bronze')
for k, Q in ((1, L1), (2, L2)):
    s.part(f'toggle_link_{k}_main_pipe', tube(60.3, 50, Q-209, (104.5, 0, 26), 'x', n=28), 'steel'); s.part(f'toggle_link_{k}_bearing_oil_pipe', tube(42.4, 33, Q-209, (104.5, 0, -44), 'x', n=24), 'steel')
s.part('toggle_weld_60', bead(circle(31), 7, cyl(60.4, 60, (0, 0, -.4), n=28), cyl(200, 60, (0, 0, -60.5))).rotate((0, 90, 0)), 'steel'); s.part('toggle_weld_42', bead(circle(22, 0, 20), 6, cyl(42.5, 60, (0, 0, -.4), n=24), cyl(200, 60, (0, 0, -60.5))).rotate((0, 90, 0)), 'steel')
s.part('toggle_pipe_yoke_half', cut(union(bx((-16, -34.5, -40), (16, -1, 52), 4), bx((-16, -24, -88), (16, -1, 77), 3)), cyl(60.8, 60, (-30, 0, 26), 'x', n=28), cyl(43, 60, (-30, 0, -44), 'x', n=20), *[cyl(11, 90, (0, -80, z), 'y', n=10) for z in (-74, 65)]), 'steel')
s.part('yoke_bolt_m10', hexbolt(10, 58), 'zinc_bolt'); s.part('yoke_nut_m10', union(nut(10), washer(10)), 'zinc_bolt')
s.part('swivel_pin', YP(cut(cyl(80, 145, c=2, n=40), cyl(52, 119, (0, 0, 13), n=24), *[cyl(30, 90, (0, 0, y), (cos(a), sin(a), 0), n=14) for y in (35, 110) for a in (0, 120, 240)], *[tube(84, 70, 30, (0, 0, y-15), n=40) for y in (35, 110)], *[cyl(8.4, 30, (28*cos(a), 28*sin(a), z), n=8) for a in range(0, 360, 60) for z in (-9, 124)])), 'ground')
s.part('swivel_seal', YP(tube(150, 100, 4.6, c=1, n=40)), 'rubber'); s.part('swivel_seal_wide', YP(tube(158, 100, 9.4, c=1, n=40)), 'rubber'); s.part('swivel_seal_carrier', YP(tube(159, 150.6, 4.6, n=40)), 'brass')
def cover(b=7): return cut(lathe([(0, 0), (74, 0), (76, 2), (76, 10), (72, 14), (48, 14), (44, 18), (0, 18)], 48), [cyl(11, 40, (61*cos(a), 61*sin(a), -9), n=10) for a in range(30, 360, 60)])
s.part('swivel_cover', cover(), 'turned'); s.part('swivel_cover_bolt_m10', hexbolt(10, 30), 'zinc_bolt'); s.part('swivel_grease_plug', union(M.extrude(hexagon(19), 8), cyl(26, 2.4, n=16)), 'brass'); s.part('swivel_cover_gasket', tube(148, 82, .9, n=32), 'gasket')
def end_of(y, side):                                  # a cover with six bolts on one face of a joint, in the frame of the part it is bolted to; side -1: towards the free end
    T = mat((0, y, 0), (90 if side < 0 else -90, 0, 0)); s.put('swivel_cover_gasket', T=T@mat((0, 0, .1))); s.put('swivel_cover', T=T@mat((0, 0, 1.1))); s.put('swivel_grease_plug', T=T@mat((0, 0, 19.2)))
    for a in range(30, 360, 60): s.put('swivel_cover_bolt_m10', T=T@mat((61*cos(a), 61*sin(a), 15.2)))
def seal_at(y, at): s.put('swivel_seal', at=(at[0], y+.2, at[1])); s.put('swivel_seal_carrier', at=(at[0], y+.2, at[1]))
def link(k, Q, y):                                    # in its own frame: origin on the first joint, +X to the second
    s.put('toggle_link_eye', at=(0, y, 0)); s.put('toggle_link_eye_far', at=(Q, y, 0)); c = y+EW/2
    for x in (0, Q): s.put('toggle_joint_bush', at=(x, y+2, 0))
    s.put(f'toggle_link_{k}_main_pipe', at=(0, c, 0)); s.put(f'toggle_link_{k}_bearing_oil_pipe', at=(0, c, 0))
    for x, r in ((104.4, 0), (Q-104.4, 180)): s.put('toggle_weld_60', at=(x, c, 26), rot=(0, 0, r)); s.put('toggle_weld_42', at=(x, c, -44), rot=(0, 0, r))
    for x in ((.3*Q, .5*Q, .7*Q) if k == 1 else (.5*Q,)):
        s.put('toggle_pipe_yoke_half', at=(x, c, 0)); s.put('toggle_pipe_yoke_other_half', at=(x, c, 0))
        for z in (-74, 65): s.put('yoke_bolt_m10', at=(x, c-24, z), rot=(90, 0, 0)); s.put('yoke_nut_m10', at=(x, c+24, z), rot=(-90, 0, 0))
mir('toggle_link_eye', (1, 0, 0), 'toggle_link_eye_far'); mir('toggle_pipe_yoke_half', (0, 1, 0), 'toggle_pipe_yoke_other_half')
# arm on the crosshead pin, in a frame whose Z is the radius at BA above the horizontal and whose Y is the engine's
def oil_arm():
    foot = box(120, 172, 60, (0, 136, 474), 6); y0, y1 = 125, 195
    b = union(foot, hull(box(78, 116, 6, (0, 134, 500)), box(104, 66, 4, (0, 160, 657))), YP(lathe([(0, 0), (76, 0), (80, 4), (80, 66), (76, 70), (0, 70)], 48)).translate((0, y0, RBH)), *[hull(box(12, 120, 4, (x, 134, 505)), box(12, 40, 4, (x*1.45, 160, 643))) for x in (-38, 38)])
    c = [yc(2*CR+.4, 0, 300, n=128), yc(96.4, y0-9, y1+9, 0, RBH, n=40), aimed(cyl(40, 311, n=20), (0, 108, 430), (0, 60, 297)), cyl(30, 330, (0, 160, 430), n=16)]+[yc(10.4, y0-9, y0+20, 61*cos(a), RBH+61*sin(a), n=8) for a in range(0, 360, 60)]+[cyl(27, 99, (k*KB, y, 430), n=14) for k in (1, -1) for y in SAD_Y]+[cyl(50, 142, (k*KB, y, 494), n=28) for k in (1, -1) for y in SAD_Y]+[yc(6.6, 60, 200, k*KB, 511, n=10) for k in (1, -1)]+[yc(170, 40, y0-.05, 0, RBH, n=40)]
    c.append(box(600, 600, 400, (0, 0, 349+200)).translate((10, 0, 0)).rotate((0, 90-BA, 0)))                    # room for the foot of the piston rod and its shims, X -290 and Z 349 of the pin
    return cut(b, c)
s.part('crosshead_oil_arm', oil_arm(), 'forged'); s.part('oil_arm_bolt_m24', hexbolt(24, 84, False), 'black_bolt')
lockwire('oil_arm_lockwire', (0, SAD_Y[0]+16, 0), (0, SAD_Y[1]-16, 0))
s.part('swivel_bush_wide', YP(bush(250, [(174, 36, 34), (217, 12, 10)])), 'bronze')
# fixed bearing on the wall, in the wall's frame about the joint: X up the slope, Y to the free end, Z inwards
TW = wallT(AZ, 0); q_ = np.array([AX, 0, AZ])-TW[:3, 3]; AXW, AZW = float(q_@TW[:3, 0]), float(q_@TW[:3, 2])      # where the joint stands above the wall
def fixed_bearing():
    y0, y1 = 360, 622; hubz = AZW; b = [bx((-245, -632, .4), (245, -455, 26), 4), yc(172, -y1, -y0, 0, hubz, c=6, n=48)]
    for y in (-525, -562): b.append(plate([(-215, 24), (215, 24), (215, 48), (92, hubz-10), (70, hubz+40), (-70, hubz+40), (-92, hubz-10), (-215, 48)], 18, 2).rotate((90, 0, 0)).translate((0, y+9, 0)))
    b.append(bx((-12, -610, 20), (12, -470, hubz-60), 2)); b += [weld([(-212, y+q*11, 28), (212, y+q*11, 28)], 9) for y in (-525, -562) for q in (1, -1)]
    b.append(cyl(116, 130, (0, -540, hubz), 'x', c=3, n=36)); b.append(cyl(40, 96, (0, -583, hubz), (-1, 0, 0), n=20))
    c = [yc(96.4, -y1-9, -y0+9, 0, hubz, n=40), cyl(82, 200, (0, -540, hubz), 'x', n=28), cyl(20, 200, (0, -583, hubz), (-1, 0, 0), n=12)]+[cyl(26, 60, (x, y, -9), n=14) for x in (-225, 225, -118, 118) for y in (-481, -606)]+[yc(10.4, -y1-9, -y1+20, 61*cos(a), hubz+61*sin(a), n=8) for a in range(30, 360, 60)]
    return cut(union(b), c)
s.part('toggle_wall_bearing', fixed_bearing(), IN := 'paint_cream'); s.part('wall_bearing_bolt_m24', hexbolt(24, 0, False), 'zinc_bolt'); s.part('wall_bearing_tab_washer', tabwasher(24), 'steel')
s.part('swivel_pin_long', YP(cut(cyl(80, 342, c=2, n=40), cyl(52, 316, (0, 0, 13), n=24), *[cyl(30, 90, (0, 0, y), (cos(a), sin(a), 0), n=14) for y in (35, 262) for a in (0, 120, 240)], *[tube(84, 70, 30, (0, 0, y-15), n=40) for y in (35, 262)])), 'ground')
# feed pipe from the branch at Z 4300 (owner: pipes) up over the elbow's path and down to the bearing
F0 = wallT(4300, 0); fp = fl(88.9); ft = fp['t']; Ty = wallT(4300, 0)
def ptw(z, y, off): T = wallT(z, y, off); return T[:3, 3]
P0 = ptw(4300, 0, 2.2+fp['t']); top_z = 4585; n_ = TW[:3, 2]; t_ = TW[:3, 0]; Aj = np.array([AX, 540, AZ])
feed = [P0, ptw(4300, 0, 105), ptw(top_z, 0, 105), ptw(top_z, 540, 105), Aj+t_*330, Aj+t_*131.5]
s.part('crosshead_oil_feed_pipe', sweep(feed, 88.9, 95, 78), 'steel')
s.part('feed_flange', flange(fp['od'], 78, fp['t'], fp['pcd'], fp['n'], fp['d']), 'steel'); s.part('feed_flange_gasket', tube(fp['pcd']-1.9*fp['d'], 80, 1.5), 'gasket'); s.part('feed_flange_stud', stud(fp['d'], 1.6*fp['d'], fp['t']+2.1), 'zinc_bolt', 'welded to the wall'); s.part('feed_flange_nut', union(nut(fp['d']).translate((0, 0, .15*fp['d'])), washer(fp['d'])), 'zinc_bolt')
s.part('feed_foot_weld', tube(1.5*fp['d'], .94*fp['d']+.04, 3, n=16), 'steel'); s.part('feed_pipe_weld', bead(circle(45.5), 8, cyl(89, 60, (0, 0, -.4), n=40), cyl(300, 60, (0, 0, -59.9))), 'steel')
FEEDC = [(ptw(4445, 0, 105), t_, 105), (ptw(top_z, 270, 105), np.array([0, 1., 0]), 105)]
for z_ in (4330, 3990):
    a_, b_ = ptw(top_z, 540, 105), Aj+t_*330; f_ = (a_[2]-z_)/(a_[2]-b_[2]); o_ = a_+(b_-a_)*f_; FEEDC.append((o_, b_-a_, float((o_-ptw(z_, 540, 0))@n_)))
HS = np.array([AX, 583, AZ])-t_*96.5
s.part('seal_drain_hose', sweep([HS, HS-t_*95, ptw(AZ-300, 583, 30), ptw(AZ-560, 583, 30), ptw(AZ-700, 570, 60)], 20, 60, 13, n=12), 'hose'); s.part('hose_ferrule', union(tube(26, 20.8, 34, n=16), M.extrude(hexagon(28), 12)-cyl(20.8, 20, (0, 0, -1), n=16)), 'brass')
# ================================================================ return of the piston oil: cup under the spout on the rod's foot (owner: piston), pipe to a slotted standpipe, sensors
SX_, SY_, NZ = -1000, -330, 366                      # standpipe axis; nozzle height above the pin
SP0, SP1 = 1840, 4600
def cup():
    b = union(cyl(94, 94, (-356, 0, 322), c=3, n=32), hull(cyl(94, 30, (-356, 0, 322), n=32), aimed(box(70, 40, 24, (0, 0, 0), 3), (-452*cos(CUPA), -140, 452*sin(CUPA)), (-cos(CUPA), 0, sin(CUPA)))), cyl(62, 66, (-356, 0, 372), (-1, 0, 0), c=2, n=28))
    c = [yc(2*CR+.4, -300, 300, n=128), cyl(68, 60, (-358, 0, 399.4), n=28), cyl(52, 60, (-358, 0, 381), n=24), cyl(41, 120, (-352, 0, 372), (-1, 0, 0), n=20)]+[aimed(cyl(17.5, 200, n=12), (-400*cos(CUPA), y, 400*sin(CUPA)), (-cos(CUPA), 0, sin(CUPA))) for _, y, _ in CUPB]+[aimed(cyl(34, 200, n=18), (-466*cos(CUPA), y, 466*sin(CUPA)), (-cos(CUPA), 0, sin(CUPA))) for _, y, _ in CUPB]
    return cut(b, c)
s.part('piston_oil_return_cup', cup(), 'cast'); s.part('return_cup_bolt_m16', hexbolt(16, 40), 'zinc_bolt')
s.part('return_nozzle_pipe', union(sweep([(-422.6, 0, 372), (-655, 0, 372), (-760, SY_, NZ), (-985, SY_, NZ), (-1003, SY_, NZ-52)], 48.3, 60, 40), weld([(-426, 25*cos(a), 372+25*sin(a)) for a in range(0, 361, 24)], 5)), 'stainless')
s.part('return_pipe_strut', cut(union(bx((-842, -424, NZ-34), (-712, -412, NZ+34), 2), bx((-800, -414, NZ-16), (-784, SY_-24.6, NZ+16)), bx((-836, SY_-46, NZ-9), (-748, SY_-24.6, NZ+9), 1), bx((-828, SY_-46, NZ-42), (-796, SY_-36, NZ+42), 1)), *[cyl(10, 40, (-812, SY_-60, NZ+z), 'y', n=12) for z in (-28.9, 28.9)], *[cyl(11, 40, (x, -430, NZ+z), 'y', n=10) for x in (-724, -740) for z in (-22, 22)]), 'steel'); s.part('strut_bolt_m10', hexbolt(10, 24), 'zinc_bolt')
s.part('strut_u_bolt', sweep([(-812, SY_-58, NZ+28.9), (-812, SY_+28.9, NZ+28.9), (-812, SY_+28.9, NZ-28.9), (-812, SY_-58, NZ-28.9)], 9, 28.8, n=8), 'zinc_bolt'); s.part('u_bolt_nut_m9', union(nut(9), washer(9)), 'zinc_bolt')
def standpipe(): return cut(tube(139.7, 127, SP1-SP0, n=48), bx((0, -30, 90), (99, 30, SP1-SP0-12)), *[cyl(60, 99, (0, 0, z), 'x', n=20) for z in (90, SP1-SP0-12)])
s.part('slotted_standpipe', standpipe(), 'stainless'); s.part('standpipe_slot_edge', union(sweep([(65, q*33, z) for q, z in ((1, 60), (1, SP1-SP0-30))], 6, 0, n=8)), 'stainless'); s.part('standpipe_cap', union(cyl(152, 6), tube(152, 141, 26, (0, 0, -25.9)), cyl(18, 14, (0, 0, 5.9))), 'stainless')
def funnel():                                         # box under the standpipe with the flow plate, 200 square
    b = union(bx((-112, -112, -200), (112, 112, -190)), *[bx((x-4, -112, -200), (x+4, 112, 0)) for x in (-108, 108)], *[bx((-112, y-4, -200), (112, y+4, 0)) for y in (-108, 108)], plate(rrect(280, 280, 14), 12, 1.5, holes=[circ(0, 0, 142)]+[circ(x*122, y*122, 13) for x in (1, 0, -1) for y in (1, 0, -1) if x or y]).translate((0, 0, -.1)), cyl(60, 22, (0, 0, -211), n=24), cyl(76.1, 34, (-111, 0, -104), (-1, 0, 0), n=32))
    return cut(b, cyl(39.6, 60, (0, 0, -230), n=16), cyl(66, 60, (-100, 0, -104), (-1, 0, 0), n=28))
s.part('return_oil_box', funnel(), 'steel'); s.part('return_box_gasket', plate(rrect(278, 278, 14), 1.6, holes=[circ(0, 0, 142)]+[circ(x*122, y*122, 13) for x in (1, 0, -1) for y in (1, 0, -1) if x or y]), 'gasket')
s.part('return_box_bolt_m12', hexbolt(12, 42), 'zinc_bolt'); s.part('return_box_nut_m12', union(nut(12), washer(12)), 'zinc_bolt')
s.part('standpipe_square_flange', plate(rrect(280, 280, 14), 14, 1.5, holes=[circ(0, 0, 140.2)]+[circ(x*122, y*122, 13) for x in (1, 0, -1) for y in (1, 0, -1) if x or y]), 'steel'); s.part('standpipe_weld', bead(circle(71, 0, 12), 8, cyl(139.9, 60, (0, 0, -30), n=48), cyl(300, 60, (0, 0, -60))), 'steel')
s.part('flow_sensor_body', union(cyl(58, 20, n=24), M.extrude(hexagon(50), 22).translate((0, 0, 19.9)), cyl(44, 62, (0, 0, 41), c=3, n=24), cyl(30, 20, (0, 0, 102), n=16)), 'stainless'); s.part('flow_sensor_plug', union(M.extrude(hexagon(30), 14), cyl(24, 34, (0, 0, 13.9), n=16)), 'plastic_black')
s.part('temperature_sensor_pocket', union(M.extrude(hexagon(36), 18), cyl(18, 80, (0, 0, -79.9), n=14), cyl(22, 40, (0, 0, 17.9), n=16)), 'stainless'); s.part('temperature_sensor_head', union(cyl(62, 42, (0, 0, 0), c=5, n=28), cyl(68, 9, (0, 0, 41.9), c=2, n=28), cyl(24, 38, (20, 0, 20), 'x', n=16)), 'cast_paint')
SUP = [4500, 4085, 2450]
drain = [(SX_-172, SY_, SP0-117.8), (-1500, SY_, SP0-135), (-1660, SY_, 1440)]
FSX, TSX = -1225, -1290; zd = lambda x: SP0-117.8-(-1172-x)*17.2/328      # the drain pipe's height at x
s.part('return_box_drain_pipe', cut(union(sweep(drain, 76.1, 110), cyl(62, 62, (FSX, SY_, zd(FSX)), n=24), cyl(46, 62, (TSX, SY_, zd(TSX)), n=20)), sweep([(-1160, SY_, zd(-1160)), *drain[1:-1], (-1667, SY_, 1429)], 68, 110), cyl(41, 99, (FSX, SY_, zd(FSX)), n=20), cyl(24, 99, (TSX, SY_, zd(TSX)), n=14)), 'steel'); # supports of the standpipe: foot on the wall, arm, half clamp
XR = -1350; ZR = SUP[2]-46+20                          # hanger rod, and the bolt that holds it to the web of the lowest bracket
def hanger():
    z = zd(XR); a = (-1, 0, -.052); return cut(union(cyl(94, 30, (XR+15, 0, z+.8), a, n=36), cyl(16, ZR-38-z-42, (XR, 0, z+42), n=16), M.extrude(hexagon(27), 26).translate((XR, 0, z+44)), M.extrude(hexagon(24), 14).translate((XR, 0, z+74)), hull(cyl(16, 6, (XR, 0, ZR-44), n=16), bx((XR-15, -13.3, ZR-25), (XR+15, -7.3, ZR-21))), bx((XR-15, -13.3, ZR-25), (XR+15, -7.3, ZR+16), 1)), cyl(76.7, 60, (XR+30, 0, z+1.6), a, n=36), cyl(11, 40, (XR, -20, ZR), 'y', n=10))
s.part('drain_pipe_hanger', hanger(), 'galv'); s.part('hanger_bolt_m10', hexbolt(10, 33), 'zinc_bolt'); s.part('hanger_nut_m10', union(washer(10), nut(10).translate((0, 0, 1.6))), 'zinc_bolt')
def bracket(z):                                       # built in place, about the wall point at height z
    d = wall_x(z)-1000; T = wallT(z, 0)[:3, :].copy(); T[:, 3] = 0; b = bx((-95, -85, .2), (95, 85, 15), 2)
    a = union(bx((10, -45, -7), (d-72, 45, 7)), bx((10, -7, -46), (d-90, 7, 0)), bx((d-88, -100, -30), (d-72, 100, 30), 2)); a = cut(a, *[cyl(13, 60, (d-100, y, 0), 'x', n=10) for y in (-86, 86)])
    b = cut(b.transform(T), []) ; keep_ = bx((-200, -200, -200), (d+99, 200, 200))-M.cube((900, 900, 900), True).translate((0, 0, -450)).transform(T); return cut(union(b, a ^ keep_), ([cyl(11, 40, (XR+wall_x(z), -20, -26), 'y', n=10)] if z == SUP[2] else [])+[cyl(17.5, 60, (x, y, -9), n=12).transform(T) for x in (-72, 72) for y in (-62, 62)])
for k, z in enumerate(SUP): s.part(f'standpipe_bracket_{k+1}', bracket(z), 'paint_cream')
s.part('standpipe_clamp_half', cut(union(tube(156, 140.4, 60, (0, 0, -30), n=48) ^ bx((-66, 20, -31), (18, 99, 31)), bx((-71.7, 40, -30), (-60, 104, 30), 1)), cyl(140.4, 99, (0, 0, -50), n=48), cyl(13, 60, (-90, 90, 0), 'x', n=10)), 'galv')
s.part('wall_foot_bolt_m16', hexbolt(16, 0), 'zinc_bolt'); s.part('clamp_bolt_m12', hexbolt(12, 41), 'zinc_bolt'); s.part('clamp_nut_m12', nut(12), 'zinc_bolt')
s.part('sensor_cable_clip', union(tube(16, 11.5, 12, (0, 0, -6), n=14), box(3.2, 10, 12, (7.9, 0, 0))), 'galv')
# ================================================================ oil tray on each shoe: catches what the gland's scrapers let fall and leads it to the shoe's bush
def tray():
    b = bx((-330, 474, 500), (330, 650, 566))-bx((-327.5, 476.5, 502.5), (327.5, 647.5, 600)); return cut(union(b, tube(26, 19, 34, (0, 560, 467), n=16)), cyl(19, 40, (0, 560, 490), n=14), *[cyl(17, 40, (g*170, 560, 490), n=10) for g in (1, -1)], *[bx((g*330-9, 520, 540), (g*330+9, 600, 600)) for g in (1, -1)])
s.part('shoe_oil_tray', tray(), 'stainless'); s.part('tray_stud_m16', union(thread(16, 40, 2).translate((0, 0, 100)), cyl(15, 42, (0, 0, 59), n=12)), 'zinc_bolt'); s.part('tray_nut_m16', union(washer(16, 40, 3), nut(16).translate((0, 0, 3))), 'zinc_bolt')
s.part('tray_strainer', cut(cyl(84, 3, n=28), [cyl(5, 9, (r*cos(a), r*sin(a), -3), n=8) for r, n in ((10, 6), (20, 12), (31, 18)) for a in (360*k/n for k in range(n))]), 'stainless')
# ================================================================ bearing-wear sensors under the shoes: at bottom dead centre the target stops 3 above the sensor's nose
ZT_ = zx(0)*0+(ROD-R)-600-22                          # target face at bottom dead centre
s.part('wear_target_plate', cut(bx((-24, -17, -12), (24, 17, -.2), 1), *[union(cyl(9, 40, (x, 0, -20), n=10), cyl(15, 6, (x, 0, -14), n=12)) for x in (-15, 15)]), 'stainless'); s.part('target_screw_m8', capscrew(8, 24), 'zinc_bolt')
s.part('wear_sensor', union(thread(18, 98, 2).translate((0, 0, -100)), cyl(16, 3, (0, 0, -2.1), n=16), cyl(13, 26, (0, 0, -125.9), n=12)), 'brass'); s.part('wear_sensor_nose', cyl(14, 2, (0, 0, .9), n=16), 'plastic_red'); s.part('wear_sensor_nut', M.extrude(hexagon(24), 7)-cyl(18.1, 20, (0, 0, -5), n=14), 'zinc_bolt')
ZS_ = ZT_+22-12.2-3                                    # nose of the sensor
s.part('wear_sensor_bracket', cut(union(bx((-905, 667, ZS_-150), (-790, 679.6, ZS_-40), 2), bx((-905, 631, ZS_-75), (-676, 676, ZS_-63), 1.5), hull(bx((-852, 668, ZS_-146), (-842, 676, ZS_-68)), bx((-852, 636, ZS_-80), (-842, 676, ZS_-70)))), cyl(18.8, 40, (-699, 649, ZS_-90), n=14), *[cyl(13.5, 40, (-880, 650, ZS_+z), 'y', n=10)+cyl(19.4, 8, (-880, 676, ZS_+z), 'y', n=16) for z in (-137, -99)]), 'steel'); s.part('sensor_bracket_stud', stud(12, 20, 13), 'zinc_bolt', 'welded to the leg of the column'); s.part('sensor_bracket_nut', union(nut(12).translate((0, 0, 1.8)), washer(12)), 'zinc_bolt'); s.part('sensor_foot_weld', tube(18, .94*12+.04, 3, n=16), 'steel')
BOXZ = 2260; Tb = wallT(BOXZ, SY_, .4)@mat(rot=(0, 0, -90))            # box on the wall between the two doors, glands up
def boxpt(x, y, z): return (Tb@np.array([x, y, z, 1.]))[:3]
def up(q): return [(XR-8, SY_+q*15, 2090), (XR-8, SY_+q*15, 2335), (XR-45, SY_+q*16.5, 2405), (XR-95, SY_+q*16.5, 2425), (boxpt(0, 0, 22)[0]+36, SY_+q*16.5, 2425), boxpt(q*16.5, 112, 22), boxpt(q*16.5, 82, 22)]
s.part('flow_sensor_cable', sweep([(FSX, SY_, zd(FSX)+234.5), (FSX, SY_, zd(FSX)+285)]+up(1), 11, 34, n=8), 'cable_black')
s.part('temperature_sensor_cable', sweep([(TSX, SY_-58.5, zd(TSX)+140.3), (TSX, SY_-100, zd(TSX)+140.3), (TSX-14, SY_-70, zd(TSX)+250)]+up(-1), 11, 34, n=8), 'cable_grey')
s.part('sensor_cable_tie', M.extrude(m3.CrossSection.batch_hull([circ(0, 0, 22), circ(-8, 15, 16), circ(-8, -15, 16)])-circ(0, 0, 16.6, 16)-circ(-8, 15, 11.8, 12)-circ(-8, -15, 11.8, 12), 14), 'stainless')
def sbox():                                           # junction box: width X, height Y, lid outward
    b = union(box(150, 110, 44, (0, 0, 22), 3), *[box(26, 30, 5, (q*84, 0, 2.5), 1) for q in (1, -1)]); return cut(b, bx((-70, -50, 5), (70, 50, 60)), *[cyl(20, 40, (x, 30, 22), 'y', n=16) for x in (-16.5, 16.5)], *[cyl(9, 30, (q*89, 0, -9), n=10) for q in (1, -1)])
s.part('sensor_box', sbox(), 'cast_paint'); s.part('sensor_box_lid', cut(plate(rrect(150, 110, 7), 4, .8), *[cyl(6.6, 20, (x*66, y*46, -5), n=10) for x in (1, -1) for y in (1, -1)]), 'cast_paint'); s.part('sensor_box_screw_m6', capscrew(6, 5), 'zinc_bolt'); s.part('sensor_box_bolt_m8', hexbolt(8, 4), 'zinc_bolt')
s.part('sensor_cable_gland', union(M.extrude(hexagon(28), 12), cyl(25, 26, (0, 0, 11.9), c=3, n=18))-cyl(11.6, 60, (0, 0, -9), n=12), 'brass')
s.part('sensor_box_plate', stamped(90, 36, [('PISTON OIL', 6, 9), ('FLOW - TEMP', -7, 7)], 1.5), 'plate_text'); s.part('wear_sensor_box_plate', stamped(90, 36, [('XHEAD WEAR', 0, 9)], 1.5), 'plate_text')
def boxed(T, xs, lab, flip=0, four=0):
    s.put('sensor_box_four' if four else 'sensor_box', T=T); [s.put('sensor_cable_gland', T=T@mat((x, -55.1, 22), (90, 0, 0))) for x in ((-16.5, 16.5) if four else ())]; s.put('sensor_box_lid', T=T@mat((0, 0, 44.2))); s.put(lab, T=T@mat((0, 0, 48.3), (0, 0, flip)))
    for x in (1, -1):
        s.put('sensor_box_bolt_m8', T=T@mat((x*89, 0, 5.1)))
        for y in (1, -1): s.put('sensor_box_screw_m6', T=T@mat((x*66, y*46, 48.3)))
    for x in (-16.5, 16.5): s.put('sensor_cable_gland', T=T@mat((x, 55.1, 22), (-90, 0, 0)))
Tl = np.array([[-1., 0, 0, -1090], [0, 0, -1, 679.6], [0, -1, 0, ZS_+70], [0, 0, 0, 1]])     # on the leg plate of the frame, glands down; no deeper than 44: the crank webs pass at 620
s.part('wear_sensor_cable', sweep([(-699, 649, ZS_-127), (-699, 649, ZS_-190), (-770, 662, ZS_-200), (-945, 670, ZS_-175), (-1073.5, 657.6, ZS_-150), (-1073.5, 657.6, ZS_-14)], 11, 40, n=8), 'cable_black')
# ---- out of the crankcase: one gland M20 per cable through the wall, beside the doors; the frame drills for it (ports with_ frame), wiring goes on from its outer end. Places and routes: ours
WTH, GH_ = 32.3, 8                                     # thickness of the wall square to it; how far the gland's thread stands inside
s.part('sensor_wall_gland', union(cyl(19.9, WTH+GH_+.4, (0, 0, -WTH-GH_), n=24), M.extrude(hexagon(30), 9).translate((0, 0, .3)), cyl(26, 3, (0, 0, 9), n=20), M.extrude(hexagon(27), 13).translate((0, 0, 11.9)), cyl(17, 5, (0, 0, 24.8), n=18)), 'brass', 'M20, tight against oil; the cable is potted in it'); s.part('sensor_wall_gland_nut', M.extrude(hexagon(30), 6)-cyl(19.9, 20, (0, 0, -5), n=24), 'brass')
s.part('sensor_box_four', sbox()-union(*[cyl(20, 40, (x, -70, 22), 'y', n=16) for x in (-16.5, 16.5)]), 'cast_paint', 'two cables in, two out')
s.part('sensor_cable_post', union(tube(17, 12.6, 12, (0, 0, -6), n=14), box(31, 10, 12, (22.8, 0, 0), .5)), 'galv')      # holds a cable 38 off the wall
GLO = [(-304, -125), (-304, -170)]                    # the two glands, in the box's own frame: 634 off the cylinder's middle, below the box
s.part('temperature_sensor_cable_out', sweep([boxpt(-16.5, -82, 22), boxpt(-16.5, -125, 22), boxpt(-304, -125, 40), boxpt(-304, -125, GH_-.4)], 11, 28, n=8), 'cable_grey')
s.part('flow_sensor_cable_out', sweep([boxpt(16.5, -82, 22), boxpt(16.5, -170, 22), boxpt(-304, -170, 40), boxpt(-304, -170, GH_-.4)], 11, 28, n=8), 'cable_black')
ZWG = 1105; Twg = wallT(ZWG, 634)
s.part('wear_sensor_cable_out', sweep([(-1106.5, 657.6, ZS_-14), (-1106.5, 657.6, ZS_-85), (-1210, 664, ZS_-85), (-1320, 670.1, ZWG-40), (-1420, 670.1, ZWG), (-1640, 670.1, ZWG), tuple((Twg@np.array([0, 0, 75, 1.]))[:3]), tuple((Twg@np.array([0, 0, GH_-.2, 1.]))[:3])], 11, 30, n=8), 'cable_black')
def wall_gland(T, name):
    """T on the inner face of the wall, Z into the crankcase"""
    G = T@mat((0, 0, .2-WTH), (180, 0, 0)); s.put('sensor_wall_gland', T=G); s.put('sensor_wall_gland_nut', T=G@mat((0, 0, -WTH-6.4)))
    s.port(name, G[:3, 3], G[:3, 2], 'frame', 20, 'hole for the gland M20 of a sensor cable, square through the wall; the gland is mine'); s.port(name+'_out', G[:3, 3]+G[:3, 2]*29.8, G[:3, 2], 'wiring', 9, 'the sensor cable leaves the crankcase here')
def sensors(i):
    for r in (0, 180):                                # fuel side on the shaft end's frame, exhaust side on the other
        with s.frame(rot=(0, 0, r)):
            s.put('wear_sensor_bracket'); s.put('wear_sensor_cable'); s.put('wear_sensor', at=(-699, 649, ZS_)); s.put('wear_sensor_nose', at=(-699, 649, ZS_))
            s.put('wear_sensor_nut', at=(-699, 649, ZS_-62.8)); s.put('wear_sensor_nut', at=(-699, 649, ZS_-82.2)); boxed(Tl, (-16.5, 16.5), 'wear_sensor_box_plate', 180); s.put('wear_sensor_cable_out'); wall_gland(Twg, 'wear_sensor_wall_gland_'+('exhaust' if r else 'fuel')); [s.put('sensor_cable_clip', at=(x, 670.1, ZWG), to=(-1, 0, 0), roll=180) for x in (-1470, -1620)]
            for z in (-137, -99): s.put('sensor_bracket_stud', at=(-880, 666.9, ZS_+z), rot=(90, 0, 0)); s.put('sensor_bracket_nut', at=(-880, 666.9, ZS_+z), rot=(90, 0, 0)); s.put('sensor_foot_weld', at=(-880, 679.9, ZS_+z), rot=(90, 0, 0))
            s.put('sensor_cable_clip', at=(-945, 669.6, ZS_-175), to=(-1, 0, .14), roll=180)
    s.put('flow_sensor_cable'); s.put('temperature_sensor_cable'); boxed(Tb, (-16.5, 16.5), 'sensor_box_plate', four=1); s.put('flow_sensor_cable_out'); s.put('temperature_sensor_cable_out')
    for (x, y), n in zip(GLO, ('temperature', 'flow')): wall_gland(Tb@mat((x, y, -.4)), n+'_sensor_wall_gland'); s.put('sensor_cable_post', T=Tb@mat((-270, y, 38), (0, 90, 0)))
    for z in (2110, 2210, 2310): s.put('sensor_cable_tie', at=(XR, SY_, z))
    for x in (-1470, -1530):
        for q in (1, -1): s.put('sensor_cable_clip', T=mat((x, SY_+q*16.5, 2425), (0, 90, 0))@mat(rot=(0, 0, -90*q)))
# ================================================================ number plates
for i in range(N): s.part(f'rod_number_plate_{i+1}', stamped(170, 74, [(f'CYL {NO(i)}', 13, 26), ('CONNECTING ROD', -20, 10)]), 'plate_text'); s.part(f'cap_number_plate_{i+1}', stamped(110, 50, [(f'NO {NO(i)}', 0, 22)]), 'plate_text')
s.part('fuel_side_mark_plate', stamped(170, 74, [('FUEL SIDE', 0, 20)]), 'plate_text'); s.part('exhaust_side_mark_plate', stamped(170, 74, [('EXH SIDE', 14, 18), ('7900 KG', -17, 13)]), 'plate_text')
_v, _f, _m, _ = s.P['guide_shoe']; _q = union(M(m3.Mesh(_v, _f)), *[lettering(w, 44, 8.5, 9).translate((x, z, 584.4)).transform(OUTY[:3, :]) for w, x, z in (('96C', 604, 122), ('GS', -604, 122))]).to_mesh(); s.P['guide_shoe'] = (np.asarray(_q.vert_properties)[:, :3].astype(np.float32), np.asarray(_q.tri_verts).astype(np.uint32), _m, '')
def rod_marks(i):
    for g in (1, -1):
        T = mat((g*SX, 0, L-120), (90, 0, 90*g)); plate_at(f'rod_number_plate_{i+1}', 170, 74, T); plate_at('fuel_side_mark_plate' if g < 0 else 'exhaust_side_mark_plate', 170, 74, mat((g*SX, 0, L-220), (90, 0, 90*g)))
        for z in (120, -138): plate_at(f'cap_number_plate_{i+1}', 110, 50, mat((g*705, 0, z), (90, 0, 90*g)))
def xh_oil(i):                                        # what the crosshead carries
    s.port('piston_rod_foot', (0, 0, ROD_FOOT_Z), (0, 0, 1), 'piston', od=300, what='flat on the crosshead pin: 4 tapped holes M68 at x +-209, y +-150, 105 deep, clear of the slanting oil bore; spigot bore 142 x 47; two dowel holes 40 at y +-170, 24 deep; oil bore 84 on the axis')
    s.port('piston_oil_return', (-358, 0, 399.4), (0, 0, 1), 'piston', od=52, what='ledge in the cup that takes the spout of the rod foot; the spout dips 16 in')
    B = mat(rot=(0, BA-90, 0))
    s.put('crosshead_oil_arm', T=B); s.put('swivel_bush_wide_short', at=(BXH, 127, BZH)); s.put('swivel_pin', at=(BXH, 127.5, BZH)); seal_at(200, (BXH, BZH))
    for k in (1, -1):
        for y in SAD_Y: s.put('oil_arm_bolt_m24', T=B@mat((k*KB, y, 494.2)))
        s.put('oil_arm_lockwire', T=B@mat((k*KB, 0, 511)))
    s.put('piston_oil_return_cup'); s.put('return_nozzle_pipe'); s.put('return_pipe_strut'); s.put('strut_u_bolt')
    for z in (-28.9, 28.9): s.put('u_bolt_nut_m9', at=(-812, SY_-46.1, NZ+z), rot=(90, 0, 0))
    for x in (-724, -740):
        for z in (-22, 22): s.put('strut_bolt_m10', at=(x, -412, NZ+z), rot=(-90, 0, 0)) if x == (-724 if z > 0 else -740) else None
    for q in CUPB: s.put('return_cup_bolt_m16', at=(-466*cos(CUPA), q[1], 466*sin(CUPA)), to=(-cos(CUPA), 0, sin(CUPA)))
    for r in (0, 180):
        with s.frame(rot=(0, 0, r)):
            s.put('shoe_oil_tray'); s.put('tray_strainer', at=(0, 560, 502.6))
            for g in (1, -1): s.put('tray_stud_m16', at=(g*170, 560, 379)); s.put('tray_nut_m16', at=(g*170, 560, 502.6))
    for x0 in (1, -1):
        for y in (1, -1):
            s.put('wear_target_plate', at=(x0*699, y*649, -600))
            for x in (-15, 15): s.put('target_screw_m8', at=(x0*699+x, y*649, -608), rot=(180, 0, 0))
def fixed(i):                                         # what stands still on the wall and the frame, about (0, CYL, 0)
    z = zx(i); Bz = z+BZH; dx, dz = BXH-AX, Bz-AZ; D = math.hypot(dx, dz); m = (L1*L1-L2*L2+D*D)/(2*D); h = math.sqrt(L1*L1-m*m); ex, ez = AX+dx/D*m-dz/D*h, AZ+dz/D*m+dx/D*h
    with s.frame(T=wallT(AZ, 0)@mat((AXW, 0, 0))):
        s.put('toggle_wall_bearing')
        for x in (-225, 225, -118, 118):
            for y in (-481, -606): s.put('wall_bearing_tab_washer', at=(x, y, 26.1)); s.put('wall_bearing_bolt_m24', at=(x, y, 28.4))
    s.put('swivel_bush_wide', at=(AX, 366, AZ)); s.put('swivel_pin_long', at=(AX, 280, AZ)); s.put('swivel_seal_wide', at=(AX, 350.3, AZ))
    with s.frame(T=wallT(AZ, 0)@mat((AXW, 0, AZW))): end_of(-622, -1)
    s.put('crosshead_oil_feed_pipe'); Fw = aim(ptw(4300, 0, 2), tuple(-F0[:3, 2])); s.put('feed_flange', T=Fw); s.put('feed_flange_gasket', T=Fw@mat((0, 0, .1)))
    for q in ring(fp['n'], fp['pcd']/2, a0=180/fp['n']): s.put('feed_flange_stud', T=Fw@mat((0, 0, -fp['t']-.2), (180, 0, 0))@q); s.put('feed_foot_weld', T=Fw@q@mat((0, 0, -1.4))); s.put('feed_flange_nut', T=Fw@mat((0, 0, -fp['t']-.2), (180, 0, 0))@q)
    s.put('feed_pipe_weld', T=Fw@mat((0, 0, -fp['t']), (180, 0, 0))); s.put('feed_pipe_weld', at=Aj+t_*130, to=t_)
    for a_, d_, o_ in FEEDC: s.clamp(a_, d_, 88.9, tuple(-n_*(o_-(.1 if o_ == 105 else 1.2))))
    s.put('seal_drain_hose'); s.put('hose_ferrule', at=HS, to=-t_)
    for z_ in (AZ-400, AZ-540): s.clamp(ptw(z_, 583, 30), t_, 20, tuple(-n_*30))
    with s.frame(at=(AX, 0, AZ), rot=(0, math.degrees(math.atan2(-(ez-AZ), ex-AX)), 0)):
        link(1, L1, EY1); end_of(280, -1)
        with s.frame(at=(L1, 0, 0)): end_of(350, 1)
    with s.frame(at=(ex, 0, ez), rot=(0, math.degrees(math.atan2(-(Bz-ez), BXH-ex)), 0)):
        link(2, L2, EY2); end_of(205, -1)
        with s.frame(at=(L2, 0, 0)): end_of(275, 1)
    with s.frame(at=(BXH, 0, Bz), rot=(0, BA-60, 0)): end_of(125, -1)      # turned by half a step: the oil bore of the arm runs between two bolts
    s.put('swivel_pin', at=(ex, 205, ez)); seal_at(275, (ex, ez))
    # standpipe
    with s.frame(at=(SX_, SY_, SP0)):
        s.put('slotted_standpipe', at=(0, 0, 0)); s.put('standpipe_cap', at=(0, 0, SP1-SP0+.2)); s.put('standpipe_square_flange', at=(0, 0, 0)); s.put('standpipe_weld', at=(0, 0, 14.2)); s.put('return_box_gasket', at=(0, 0, -1.7)); s.put('return_oil_box', at=(0, 0, -13.8))
        for q in (1, -1): s.put('standpipe_slot_edge', T=np.diag([1., q, 1, 1])) if q > 0 else s.put('standpipe_slot_edge_l')
        for x in (1, 0, -1):
            for y in (1, 0, -1):
                if x or y: s.put('return_box_bolt_m12', at=(x*122, y*122, 14)); s.put('return_box_nut_m12', at=(x*122, y*122, -13.9), rot=(180, 0, 0))
        s.put('return_box_drain_plug', at=(0, 0, -224.9), rot=(180, 0, 0))
    s.put('return_box_drain_pipe'); s.put('flow_sensor_body', at=(FSX, SY_, zd(FSX)+62.2)); s.put('flow_sensor_plug', at=(FSX, SY_, zd(FSX)+184.4)); s.put('temperature_sensor_pocket', at=(TSX, SY_, zd(TSX)+62.2)); s.put('temperature_sensor_head', at=(TSX, SY_, zd(TSX)+120.3), rot=(0, 0, -90)); s.joint((SX_-160, SY_, SP0-117.8), (1, 0, 0), 76.1); s.put('drain_pipe_hanger', at=(0, SY_, 0)); s.put('hanger_bolt_m10', at=(XR, SY_-13.4, ZR), rot=(90, 0, 0)); s.put('hanger_nut_m10', at=(XR, SY_+7.1, ZR), rot=(-90, 0, 0))
    for k, z in enumerate(SUP):
        s.put(f'standpipe_bracket_{k+1}', at=(-wall_x(z), SY_, z)); s.put('standpipe_clamp_half', at=(SX_, SY_, z)); s.put('standpipe_clamp_half', at=(SX_, SY_, z), rot=(180, 0, 0)); T = wallT(z, SY_, 15)
        for y in (-90, 90): s.put('clamp_bolt_m12', at=(SX_-60, SY_+y, z), rot=(0, 90, 0)); s.put('clamp_nut_m12', at=(SX_-88, SY_+y, z), rot=(0, -90, 0))
        for x in (-72, 72):
            for y in (-62, 62): s.put('wall_foot_bolt_m16', T=T@mat((x, y, 0)))
mir('standpipe_slot_edge', (0, 1, 0), 'standpipe_slot_edge_l'); s.part('swivel_bush_wide_short', YP(bush(66, [(33, 32, 30)])), 'bronze')
# ================================================================ all fourteen
for i in range(N):
    with s.frame(at=(pin(i)[0], CYL[i], pin(i)[1]), rot=(0, rod_tilt(i), 0), cyl=i+1): rod_set(i); rod_marks(i)
    with s.frame(at=(0, CYL[i], zx(i)), cyl=i+1): xh_set(i); xh_oil(i)
    with s.frame(at=(0, CYL[i], 0), cyl=i+1): fixed(i); sensors(i)
# ================================================================ what the cutter has touched; the rest keeps the skin of the forge or of the mould
def skin():
    seat = lambda d, x, y, z: cyl(d, 3, (x, y, z-1.5), n=48); slab = lambda y, a, b: [bx((-730, q*y-1.6, a), (730, q*y+1.6, b)) for q in (1, -1)]
    s.machined('connecting_rod', bx((-712, -190, 1), (712, 190, 9)), bx((-630, -SY-4, L-9), (630, SY+4, L-1)), *slab(HY, 0, 760), *slab(SY, L-400, L+1), *[seat(226, q*BX, 0, ZS) for q in (1, -1)], *[cyl(121, 280, (q*BX, 0, -8), n=36) for q in (1, -1)],
        *[seat(176, q*TX, t*TY, L+ZLOW) for q in (1, -1) for t in (1, -1)], *[cyl(90, 420, (q*TX, t*TY, L-400), n=32) for q in (1, -1) for t in (1, -1)], bx((-262, -190, 860), (262, 190, 2130)))
    s.machined('connecting_rod', yc(2*RB+3, -HY-12, HY+12, n=96) ^ bx((-600, -300, 1), (600, 300, 700)), yc(2*XB+3, -SY-12, SY+12, 0, L, n=96) ^ bx((-600, -500, L-600), (600, 500, L-1)), material='ground')
    s.machined('bottom_end_cap', bx((-712, -190, -9), (712, 190, -1)), *slab(HY, -700, 0), *[seat(226, q*BX, 0, -ZS) for q in (1, -1)], *[cyl(121, 280, (q*BX, 0, -272), n=36) for q in (1, -1)])
    s.machined('bottom_end_cap', yc(2*RB+3, -HY-12, HY+12, n=96) ^ bx((-600, -300, -700), (600, 300, -1)), material='ground')
    s.machined('crosshead_bearing_cap', bx((-630, -SY-4, 1), (630, SY+4, 3.4)), *[bx((-640, g*y-1.6, 0), (640, g*y+1.6, 700)) for g in (1, -1) for y in (232, SY)], *[seat(180, q*TX, g*TY, ZCAP) for q in (1, -1) for g in (1, -1)], *[cyl(90, 190, (q*TX, g*TY, -2), n=32) for q in (1, -1) for g in (1, -1)])
    s.machined('crosshead_bearing_cap', union(yc(2*XB+3, 222, SY+10, n=96), yc(2*XB+3, -SY-10, -222, n=96)) ^ bx((-600, -460, 3), (600, 460, 600)), material='ground')
    s.machined('guide_shoe', *[bx((g*735-2, 440, -640), (g*735+2, 720, 640)) for g in (1, -1)], *[bx((g*706-32, 449, -640), (g*706+32, 455, 640)) for g in (1, -1)], yc(929, 440, 720, n=96), yc(1050, YH-1.6, YH+1.6, n=96), yc(1050, 450.4, 453.6, n=96), *[bx((g*497-103, 466, -156), (g*497+103, 473, 156)) for g in (1, -1)])
    s.machined('crosshead_pin', *[yc(446, a, b, n=48) for a, b in ((-690, -212), (212, 690))], *[yc(114, a, b, 0, OILZ, n=32) for a, b in ((-690, -636), (636, 690))], bx((-470, -260, ROD_FOOT_Z-250), (470, 260, 300)))
skin()
s.drill(axes={'swivel_cover_bolt_m10': (10, -30, .2), 'shoe_plate_bolt_m16': (16, -42, .2)}); broken(s, {r'guide_shoe|connecting_rod|bottom_end_cap|crosshead_bearing_cap': 2, r'crosshead_pin|crosshead_oil_arm|toggle_wall_bearing.*': 1.5, r'return_oil_box.*|standpipe_square_flange.*|standpipe_bracket.*|shoe_holding_plate.*|guide_side_strip(_with_strut|_l|_d|_l_d)?': 1}); s.save()
