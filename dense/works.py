"""The erection hall of an engine works, for the exploded view only: columns, crane girders, roof trusses, window bands, high-bay lamps. Scenery, never counted. Millimetres.  python dense/works.py -> out/works.npz, out/works_lights.json"""
from kit import *; import random; random.seed(2)
s = Sub('works'); K = s.kind; LIGHTS = []; HX, YA, YB, ZF, ZC, ZT = 27000, -44000, 92000, -11500, 20500, 33000
def beam(L, h, w, t): return union(box(w, L, t, (0, L/2, t/2)), box(w, L, t, (0, L/2, h-t/2)), box(.6*t, L, h-t, (0, L/2, h/2)), *[box(w-8, 14, h-2*t, (0, q, h/2)) for q in np.arange(1500, L, 1500)])
bays = np.arange(YA, YB+1, 8500)
for y in bays:
    for q in (-1, 1):
        x = q*HX
        s.put(K('column', lambda: union(*[box(260, 520, ZT-ZF, (k*620, 0, (ZT-ZF)/2)) for k in (-1, 1)], *[box(1260, 90, 90, (0, k*200, z)) for k in (-1, 1) for z in range(600, ZT-ZF, 1500)], *[box(1900, 90, 90).rotate((0, 50 if j % 2 else -50, 0)).translate((0, k*200, z+750)) for k in (-1, 1) for j, z in enumerate(range(600, ZT-ZF-1500, 1500))], box(1900, 900, 60, (0, 0, 30))), 'paint_grey'), at=(x, y, ZF))
        s.put(K(f'corbel{q}', lambda: hull(box(900, 500, 200, (-q*1000, 0, 0)), box(100, 500, 1200, (-q*640, 0, -500))), 'paint_grey'), at=(x, y, ZC-1500)); s.bolted(48, [mat((x+a*800, y+b*330, ZF+60)) for a in (-1, 1) for b in (-1, 1)])
    # roof truss
    def truss():
        L = 2*HX; n = 22; d = L/n; b = [box(L, 300, 260, (0, 0, 130)), box(L, 300, 260, (0, 0, 3330))]
        for i in range(n): x0 = -L/2+i*d; b.append(box(math.hypot(d, 3200), 150, 150).rotate((0, -math.degrees(math.atan2(3200, d))*(1 if i % 2 else -1), 0)).translate((x0+d/2, 0, 1730))); b.append(box(130, 150, 3200, (x0, 0, 1730)))
        return union(b)
    s.put(K('truss', truss, 'paint_grey'), at=(0, y, ZT-3500))
L = YB-YA
for q in (-1, 1):
    s.put(K('crane_beam', lambda: beam(L, 1500, 600, 40), 'paint_yellow'), at=(q*(HX-1000), YA, ZC-1400)); s.put(K('crane_rail', lambda: box(110, L, 150, (0, L/2, 75)), 'steel'), at=(q*(HX-1000), YA, ZC+100))
for x in np.arange(-HX+3300, HX, 3300): s.put(K('purlin', lambda: beam(L, 300, 150, 14), 'paint_grey'), at=(x, YA, ZT))
for x in np.arange(-HX, HX, 3000):
    for i, y in enumerate(bays[:-1]): lit = int(round((x+HX)/3000)) % 5 == 2; s.put(K('roof_light' if lit else 'roof_sheet', lambda: box(2960, 8460, 40, (1480, 4250, 0)), 'lamp_glow' if lit else 'paint_white'), at=(x, y, ZT+320)); LIGHTS += [dict(at=[float(x)+1500, float(y)+4250, ZT+250.], to=[0, 0, -1], y=[0, 1, 0], size=[2900, 8400], w=1., sky=1)] if lit else []
def crane(y, hook_x, hook_z):
    for k in (-1, 1): s.put(K('bridge', lambda: union(box(2*HX-2600, 900, 2100, (0, 0, 0), 10), *[box(30, 930, 2060, (x, 0, 0)) for x in np.arange(-HX+3000, HX-2000, 2500)], box(2*HX-2600, 1300, 40, (0, 0, 1050))), 'paint_yellow'), at=(0, y+k*1900, ZC+1500))
    for q in (-1, 1): s.put(K('end_truck', lambda: box(900, 7000, 1000, (0, 0, 0), 20), 'paint_yellow'), at=(q*(HX-1000), y, ZC+800)); [s.put(K('truck_wheel', lambda: cyl(800, 180, (-90, 0, 0), 'x', c=12), 'forged'), at=(q*(HX-1000), y+r, ZC+650)) for r in (-2700, -1700, 1700, 2700)]
    s.put(K('crab', lambda: union(box(4200, 4800, 500, (0, 0, 0), 20), cyl(1500, 3200, (-1600, 0, 1100), 'x', c=20), box(900, 1500, 1300, (1500, -900, 900), 30), box(700, 700, 1100, (-1500, 1200, 800), 30)), 'paint_yellow'), at=(hook_x, y, ZC+2900)); n = ZC+2700-hook_z
    for a in (-500, -300, -100, 100, 300, 500): s.put(K(f'rope_{n}', lambda: cyl(45, n, n=8), 'steel'), at=(hook_x+a, y, hook_z))
    s.put(K('block', lambda: union(cyl(1300, 520, (-260, 0, 0), 'x', c=20), box(700, 900, 1500, (0, 0, -150), 30), cyl(240, 700, (0, 0, -1500)), tube(900, 520, 260, (-130, 0, -1850), 'x')-box(600, 600, 420, (0, 480, -1600))), 'paint_yellow'), at=(hook_x, y, hook_z))
crane(62000, 9000, 6000); crane(76000, -12000, 15000)
# walls: sheets and long window bands
for q in (-1, 1):
    for y in bays[:-1]:
        for z0, z1, m in ((ZF, ZF+4000, 'paint_grey'), (ZF+4000, ZF+11000, 'plastic_black'), (ZF+11000, ZT-9000, 'paint_white'), (ZT-9000, ZT-4000, 'plastic_black'), (ZT-4000, ZT+300, 'paint_white')):
            s.put(K(f'wall_{z0}_{m}', lambda: box(60, 8460, z1-z0-30, (0, 4250, (z1-z0)/2)) if m != 'paint_white' else union(box(20, 8460, z1-z0-30, (0, 4250, (z1-z0)/2)), *[hull(box(20, 210, z1-z0-30, (0, 160+j*300, (z1-z0)/2)), box(20, 110, z1-z0-30, (-q*55, 160+j*300, (z1-z0)/2))) for j in range(28)]), m), at=(q*(HX+900), y, z0))
            if m == 'plastic_black': s.put(K(f'mullions_{z0}', lambda: union(*[box(110, 70, z1-z0, (0, 60+j*1060, (z1-z0)/2)) for j in range(9)], *[box(110, 8480, 70, (0, 4250, k)) for k in np.linspace(35, z1-z0-35, 6)]), 'paint_grey'), at=(q*(HX+840), y, z0))
        pass
for x in np.arange(-HX, HX, 6000):
    for z in np.arange(ZF, ZT, 5000): s.put(K('end_sheet', lambda: box(5970, 60, 4970, (3000, 0, 2500)), 'paint_white'), at=(x, YB+300, z)); s.put('end_sheet', at=(x, YA-300, z))
    s.put(K('end_post', lambda: box(300, 500, ZT-ZF, (0, 0, (ZT-ZF)/2)), 'paint_grey'), at=(x, YB, ZF))
s.put(K('big_door', lambda: union(box(14000, 200, 15000, (0, 0, 7500), 20), *[box(300, 260, 15000, (x, -40, 7500)) for x in range(-6000, 6001, 3000)]), 'paint_green'), at=(-12000, YB-100, ZF))
# high-bay lamps under the trusses
for y in bays[:-1:1]:
    for x in np.arange(-19200, 19201, 9600):
        s.put(K('bay_shade', lambda: lathe([(120, 0), (430, -480), (440, -480), (150, 30), (150, 260), (0, 260), (0, 0)][::-1]), 'galv'), at=(x, y+4200, ZT-4300)); s.put(K('bay_disc', lambda: cyl(800, 20), 'lamp_glow'), at=(x, y+4200, ZT-4770)); s.put(K('bay_rod', lambda: cyl(40, 900), 'steel'), at=(x, y+4200, ZT-4040)); LIGHTS.append(dict(at=[float(x), float(y+4200), ZT-4800.], to=[0, 0, -1], y=[0, 1, 0], size=[800, 800], w=1., bay=1))
# on the floor: trestles with shafts, crates, racks
for i in range(64):
    x = random.choice((-1, 1))*random.uniform(15500, 24000); y = random.uniform(YA+3000, YB-4000); k = i % 4
    if k == 0: s.put(K('crate', lambda: union(box(3200, 2200, 1900, (0, 0, 1050)), *[box(3260, 120, 1960, (0, q, 1050)) for q in (-1000, 0, 1000)], *[box(200, 2300, 140, (q, 0, 70)) for q in (-1300, 0, 1300)]), 'lagging'), at=(x, y, ZF), rot=(0, 0, random.choice((0, 90))))
    if k == 1: s.put(K('rack', lambda: union(*[box(120, 120, 4200, (a*2500, b*600, 2100)) for a in (-1, 0, 1) for b in (-1, 1)], *[box(5200, 1300, 90, (0, 0, z)) for z in (500, 1700, 2900, 4100)]), 'paint_grey'), at=(x, y, ZF), rot=(0, 0, 90)); [s.put(K('rack_box', lambda: box(900, 1000, 700, (0, 0, 350), 20), 'paint_red' if j % 5 == 0 else 'paint_grey', ), at=(x+random.uniform(-90, 90), y-2000+(j % 4)*1300, ZF+545+(j//4)*1200)) for j in range(12)]
    if k == 2: s.put(K('trestle', lambda: union(*[box(300, 1800, 260, (q, 0, 900)) for q in (-2200, 2200)], *[box(200, 200, 800, (q, r, 400)) for q in (-2200, 2200) for r in (-700, 700)]), 'paint_yellow'), at=(x, y, ZF), rot=(0, 0, 90)); s.put(K('spare_shaft', lambda: lathe([(0, 0), (700, 0), (700, 200), (370, 260), (370, 5200), (420, 5200), (420, 6000), (0, 6000)]), 'turned'), at=(x, y-3000, ZF+1450), to=(0, 1, 0))
    if k == 3: s.put(K('stage', lambda: union(*[box(100, 100, 5200, (a*1900, b*1100, 2600)) for a in (-1, 1) for b in (-1, 1)], box(4000, 2400, 90, (0, 0, 4000)), box(4000, 2400, 90, (0, 0, 2000)), *[box(4000, 50, 50, (0, b*1100, 5100)) for b in (-1, 1)]), 'paint_yellow'), at=(x, y, ZF), rot=(0, 0, 90))
# along the walls: a gallery with rails, pipes on brackets, cable ladders, tube lamps below the gallery
for q in (-1, 1):
    x = q*(HX-2300)
    s.put(K('wall_walk', lambda: union(box(2600, L, 60, (0, L/2, 0)), *[box(120, L, 260, (r*1240, L/2, -150)) for r in (-1, 1)]), 'paint_grey'), at=(x, YA, ZF+6500))
    for h in (550, 1100): s.put(K('walk_rail', lambda: cyl(48, L, (0, 0, 0), 'y'), 'paint_yellow'), at=(x-q*1250, YA, ZF+6530+h))
    s.put(K('walk_post', lambda: cyl(48, 1100), 'paint_yellow'), at=(x-q*1250, YA+20, ZF+6530)); [s.put('walk_post', at=(x-q*1250, y, ZF+6530)) for y in np.arange(YA+1500, YB, 1500)]
    for d, h, dx, m in ((420, 9200, 500, 'galv'), (270, 10000, 600, 'paint_red'), (220, 5700, 700, 'galv'), (160, 5300, 300, 'paint_white'), (610, 12600, 300, 'galv')):
        s.put(K(f'wall_pipe_{d}', lambda: cyl(d, L, (0, 0, 0), 'y', c=2), m), at=(q*(HX-dx-900), YA, ZF+h)); [s.put(K(f'pipe_flange_{d}', lambda: cyl(d+150, 60, (0, 0, 0), 'y', c=3), m), at=(q*(HX-dx-900), y, ZF+h)) for y in np.arange(YA+3000+d*3, YB, 6000)]; [s.put(K(f'pipe_arm_{dx}', lambda: box(dx+900, 100, 100, (0, 0, 0)), 'paint_grey'), at=(q*(HX-(dx+900)/2), y, ZF+h-d/2-50)) for y in bays]
    for y in np.arange(YA+3000, YB-2000, 4250): s.put(K('walk_lamp', lambda: box(180, 1500, 70, (0, 0, 0), 10), 'lamp_glow'), at=(x, y, ZF+6150)); LIGHTS.append(dict(at=[float(x), float(y), ZF+6100.], to=[0, 0, -1], y=[0, 1, 0], w=1.))
# round the engine: a barrier, tool cabinets, pallets with parts, drums, a cable drum, a hose on the floor
for q in (-1, 1):
    for y in np.arange(-9000, 36001, 3000):
        s.put(K('fence_post', lambda: union(cyl(60, 1100), cyl(420, 40)), 'paint_yellow'), at=(q*12400, y, ZF)); [s.put(K('fence_bar', lambda: cyl(42, 2940, (0, 30, 0), 'y'), 'paint_yellow'), at=(q*12400, y, ZF+h)) for h in (560, 1060) if y < 36000 and abs(y-15000) > 100]
for i in range(26):
    q = 1 if i % 2 else -1; x, y, k = q*random.uniform(13400, 15200), -8000+i*1750+random.uniform(-400, 400), i % 5
    if k == 0: s.put(K('tool_cabinet', lambda: union(box(600, 1300, 950, (0, 0, 620), 12), *[box(20, 1220, 130, (r*306, 0, 260+j*165), 4) for r in (-1, 1) for j in range(5)], box(660, 1360, 40, (0, 0, 1115), 6), *[cyl(150, 50, (a*230-25, b*500, 75), 'x') for a in (-1, 1) for b in (-1, 1)]), 'paint_red'), at=(x, y, ZF))
    if k in (1, 3):
        s.put(K('pallet', lambda: union(*[box(1200, 95, 22, (0, c*117-350, 133)) for c in range(7)], *[box(1200, 100, 122, (0, c, 61)) for c in (-350, 0, 350)]), 'lagging'), at=(x, y, ZF))
        if k == 1: [s.put(K('drum', lambda: union(cyl(572, 880), *[cyl(594, 14, (0, 0, h)) for h in (0, 290, 580, 866)]), 'paint_white' if j else 'paint_grey'), at=(x+(-300 if j else 300), y, ZF+144)) for j in (0, 1)]
        else: [s.put(K('ring_on_pallet', lambda: tube(960, 800, 60, (0, 0, 0)), 'turned'), at=(x, y, ZF+144+j*62)) for j in range(6)]
    if k == 2: s.put(K('cable_drum', lambda: union(cyl(1500, 60, (-400, 0, 0), 'x', c=4), cyl(1500, 60, (340, 0, 0), 'x', c=4), cyl(700, 700, (-350, 0, 0), 'x')), 'lagging'), at=(x, y, ZF+750)); s.put(K('cable_turns', lambda: tube(1180, 701, 670, (-335, 0, 0), 'x'), 'rubber'), at=(x, y, ZF+750))
    if k == 4: s.put(K('board', lambda: union(box(60, 1500, 1100, (0, 0, 1350), 6), *[box(50, 50, 1900, (-55, b*600, 950)) for b in (-1, 1)], *[box(700, 60, 50, (0, b*600, 25)) for b in (-1, 1)]), 'paint_white'), at=(x, y, ZF))
json.dump(LIGHTS, open(OUT+'/works_lights.json', 'w')); s.save(); print(len(LIGHTS), 'lights')
