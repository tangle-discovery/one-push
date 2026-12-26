"""THE SHARED LAYOUT. Every main dimension, axis, joint face, bolt circle and port between subsystems.
Millimetres. X athwart: +X exhaust (turbocharger) side, -X fuel (rail) side. Y along the shaft, from the free end (cylinder 1, Y=0) to the propeller. Z up, crank axis at Z=0.
Only the lead edits this file. Main dimensions come from params/engine.json (published by the maker or measured on the maker's drawing); ports marked A are assumed so that builders fit.
Import: from layout import *"""
import math
MAKER = 1                                             # the engine on the maker's own sheets (dense/MAKER.md). Every number with its sheet and error: dense/maker.json
# ---------------------------------------------------------------- cylinders and motion
N = 14; PITCH = 1680; GAP = 910                      # a gear bay between cylinders 7 and 8
CYL = [i*PITCH+(GAP if i >= 7 else 0) for i in range(N)]          # Y of cylinder 1..14
Y0, Y1 = -840, 23590                                  # end planes of the cylinder block row
GAPY = (10920, 11830)                                 # the gear bay, centre 11375
PLANES = [CYL[0]-840]+[y+840 for y in CYL[:7]]+[CYL[7]-840]+[y+840 for y in CYL[7:]]   # 16 main-bearing / A-frame / tie-rod planes
DEG = [352, 122.5, 222, 96.1, 245.6, 323, 19.5, 200.1, 66.8, 276.6, 141.5, 171.3, 300.2, 41.1]   # crank angle after top dead centre of cylinder 1..14 at the pictured instant (model/)
VLIFT = [0, .0033, .140, 0, .0789, 0, 0, .140, 0, 0, .1228, .140, 0, 0]                            # exhaust valve lift at that instant, metres: dense/motion.py valve_lift with the present timing (opens 120.0, shuts 262.2)
BORE, STROKE, R, ROD = 960, 2500, 1250, 2900
NO = lambda i: N-i                                      # the number a person reads for the cylinder at position i: the maker counts from the driving end (RTA96C Marine Installation Manual, p. B-4), positions here count from the free end
TURN = 1                                              # after top centre the crank swings to the exhaust side (+X): clockwise seen from the driving end, exhaust on the right there, as the maker has it (RTA96C manual p. B-1, B-4). THIS frame is the mirror image of the real engine: see real.py
def pin(i):  # crankpin centre (x, z) of cylinder index i
    a = math.radians(DEG[i]); return TURN*R*math.sin(a), R*math.cos(a)
def zx(i):   # crosshead pin centre height
    a = math.radians(DEG[i]); return R*math.cos(a)+math.sqrt(ROD**2-(R*math.sin(a))**2)
def rod_tilt(i):  # rotation about +Y (degrees) that takes a rod standing upright on its crankpin to the crosshead pin
    x, z = pin(i); return math.degrees(math.atan2(-x, zx(i)-z))
def zcrown(i): return zx(i)+4450                      # rim of the piston crown
# ---------------------------------------------------------------- levels
Z_PAN, Z_BED0, Z_BED1, Z_COL1, Z_JACKET1 = -2594, -1800, 424, 4770, 7020      # oil pan bottom; bedplate bottom, top; column top = cylinder block bottom; block top
Z_LINER1, Z_SEAT, Z_COVER1, Z_CAGE1 = 8564, 8778.5, 9134, 10050               # liner top = cover joint; valve seat; cover top; valve cage top = actuator base
Z_TOP = 10925                                         # top of the valve actuator, published height above the shaft
Z_FLOOR = -1860                                       # tank top under the chocks, foot of the bedplate
FLOOR_PLATES = 0                                      # engine-room floor plates beside the engine, at shaft height; the well round the bedplate is open below
BED_X = 2240                                          # half width of the bedplate (published 4480 overall)
# ---------------------------------------------------------------- bedplate, bearings, shaft
D_JOURNAL = D_PIN = 990; D_XH = 900; L_JOURNAL = 440; L_PIN = 380; T_WEB = 430; R_WEB_TIP = 1790; WEB_HALF = 967; WEB_BACK = 921   # throw spans Y = +-620 about its cylinder; web back stands 921 below the shaft
D_SHELL, L_SHELL = 1080, 410; GIRDER_HALF = 175       # main bearing shell outside; bearing girder is 350 thick, centred on each PLANE
MAIN_STUD = dict(d=64, n=4, x=(-640, 640), dy=(-110, 110))          # main bearing cap studs: 4 per cap
HOLD_DOWN = dict(d=64, x=(-2150, 2150))               # holding-down bolts, 65 a side, 26 in thrust sleeves: every Y is in maker.json (bolts.y); chocks 45 thick, Z -1800..-1845
# ---------------------------------------------------------------- A-frames, guides, tie rods
FRAME_HALF = 160                                      # an A-frame (double column) is 320 thick, centred on each PLANE; clear bay between two frames: 1360
def wall_x(z): return 2012+(1110-2012)*(z-424)/(4770-424)   # inner face of the sloping side wall of the crankcase, both sides; wall 33 thick outward: 2045 at Z 424, 1143 at 4770 (scaled from the sheets)
DOOR = dict(fuel=(548, 2077), exh=(532, 2062), w=1080)      # ONE door a cylinder on each side, on the sloping wall: Z of its lower and upper edge
RELIEF = dict(z=1313, r=580, side=1)                  # round relief valve in the exhaust-side door of every cylinder; none on the fuel side
DOOR_GEAR = dict(y=(10990, 11760), exh=(767, 3003), fuel=(787, 1924))   # gear bay
GUIDE_X = 750; GUIDE_Z = (1660, 4600)                 # faces of the guide rails, on the frame sides at Y = PLANE +-(160..388)
TIE_X, TIE_D, TIE_Z = 920, 144, (-2030, 7520)         # tie rods at X=+-920 in every PLANE, in a tube through frame and block; nuts at both ends
# ---------------------------------------------------------------- running gear (cylinder i, crosshead pin at (0, CYL[i], zx(i)))
XH_PIN_L = 1364; SLIP_Y = (452, 702); SLIP_Z = (-622, 630)   # crosshead pin length; the slippers in Y (both ends) and in Z about the pin centre
ROD_FOOT_Z = 354                                      # the piston rod foot (650 wide, 160 thick) stands on the pin's flat 354 above the pin centre
D_PROD = 370; GLAND_Z = (4906, 5260); GLAND_R = 341   # piston rod; stuffing box in the block floor (floor 4770..4940), bore radius 341
# ---------------------------------------------------------------- cylinder block, liner, cover
BLOCK_X = 1168                                        # half width of the block; walls about 45 thick; top deck 7020, openings radius 600 for the liner
LINER_R = dict(bore=480, low=578, mid=586, collar=722); LINER_Z = (5327, 8564); COLLAR_Z = 8126                       # collar 8126..8564
SUPPORT_Z = (7020, 8126); SUPPORT_R = 730             # the liner support ring between block top and collar
PORTS = dict(n=32, z=(6068.6, 6220.6), w=58)          # scavenge ports
QUILL_Z = (7925, 7765); QUILL_N = 8                   # two planes of eight lubricating quills, heads to radius 816
COVER_R = 825; STUD_PCR = 798; STUD_D = 105; STUD_N = 8; STUD_A0 = 22.5     # cover: eight-sided, 1650 across flats, 570 high; studs at 22.5+45k degrees, from Z 6780 to 9308, hydraulic nuts on Z_COVER1
# seen from above (angles from +X towards +Y): what stands on the cover, outside the valve cage (radius 447 with studs to 460)
INJECTOR = [(30, 542), (150, 542), (270, 542)]        # (angle, radius of the top end) at Z 9376; tip radius 375 at Z 8706
START_VALVE = (210, 480); RELIEF_VALVE = (0+330, 500) # starting-air valve to Z 9403; cylinder relief valve to Z 9463; indicator cock at angle 90
# ---------------------------------------------------------------- exhaust
EXH_DIR = (.7944, 0, .6074); EXH_P0 = (0, 0, 9328)    # the exhaust branch leaves the valve cage along this line (37.4 degrees up, towards +X)
EXH_CAGE_S, EXH_REC_S = 620, 1250                     # PORT: flange face of the cage at 620 along it, of the receiver stub at 1250. Between them the bellows (owner: exhaust_valve)
EXH_FL = dict(od=820, id=576, pcd=750, n=20, d=24, t=40)      # that flange on both sides
REC_X, REC_Z, REC_R, REC_CLAD = 2400, 10426, 894, 1000        # exhaust receiver axis (printed on the maker's outline of this engine, 14RT-flex96C-B, drawing DAAD021978, RT-flex96C-B Marine Installation Manual p. 18-27), shell radius (ours: what the lagging leaves), radius over the cladding (scaled there, 1000 +-12); Y from -1070 to 23820
REC_FEET = [(-690, 'roll'), (840, 'flex'), (2520, 'flex'), (4200, 'flex'), (6120, 'fix'), (7560, 'flex'), (9240, 'flex'), (10640, 'flex'), (12300, 'flex'), (13510, 'flex'), (15190, 'flex'), (16350, 'flex'), (18550, 'fix'), (20230, 'flex'), (21910, 'flex'), (23440, 'roll')]     # feet of the exhaust receiver on the scavenge receiver. Each length is held once, where the same sheet shows its broad pedestal (middles 5880 and 18550; the first stands aside for a blower). A
REC_JOINTS = [11830]                                  # the receiver is in two lengths with one joint bellows, over the tie-rod plane at the driving end of the gear bay: 11833 +-10 scaled on the same sheet
REC_BYPASS = dict(y=18188, x=3520, z=12026, deg=55)   # exhaust waste gate: leaves the receiver radially, 55 degrees above the horizontal towards +X; middle of its end flange. Printed on the same sheet (1202 from the maker's cylinder 3; 1120 out, 1600 up)
# ---------------------------------------------------------------- turbochargers, coolers, scavenge receiver
# TC_Y = middle of the coolers, scaled +-10 on the same sheet (their end plates stand on cylinder lines, 2520 apart); TC_X, TC_Z printed there. That sheet is drawn with MET83MB turbochargers; ours are of the TPL85-B class,
# which the maker also lists for fourteen cylinders. Their places along the engine are on his outline of the 12RT-flex96C-B with three TPL85-B, drawing 107.405.834, same manual p. 18-19: gas outlet over the middle of the cooler (scaled +-10),
# pipe from the receiver 1194.5 further towards the driving end, end of the silencer 2323 towards the free end (both printed)
TC_Y = [1260, 7980, 13930, 20650]; TC_X, TC_Z = 4020, 8184     # rotor axis runs along Y. Relative to TC_Y: silencer -2323..-1460, compressor casing -1464..-910, bearing casing -912..-423, turbine casing -423..710; outside radius about 870
TC_GAS_IN = dict(y=710, id=600, od=790, pcd=725, n=20, d=27)   # PORT: axial gas inlet flange of the turbine at TC_Y+710, facing +Y, on the rotor axis. A
REC_OUT = dict(y=1194.5, x=3386.1, z=9543.5, lean=25, id=600, od=790, pcd=725, n=20, d=27)  # PORT inside the owner exhaust: middle of the first flange pair of the gas pipe, facing (sin 25, 0, -cos 25). The pipe lies in the plane TC_Y+1194.5 (printed), straight from the receiver onto the rotor axis, 25 degrees off the vertical; the sheet scales to about 30 at the stub and 15 at the bellows. A
TC_GAS_OUT = dict(y=0, z=9180, id=900, od=1120, pcd=1040, n=28, d=27)          # PORT: turbine outlet flange facing up at (TC_X, TC_Y, 9180). Owner turbo carries the clad uptake from it to Z 12600. A
TC_AIR_OUT = dict(x=4565, y=-1187, z=7220, id=620, od=790, pcd=725, n=20, d=24) # PORT: compressor volute outlet facing down at (4565, TC_Y-1187, 7220). Owner air makes the diffuser down to the cooler. A
TC_SEAT_Z = 7220                                      # the turbocharger's feet stand on a bracket owned by air, on top of the cooler casing at X 3500..4530
COOLER = dict(x=(2240, 5420), y=(-1276, 1276), z=(1986, 6970))  # casing relative to TC_Y, with the inner third of its end plates (32 thick, X 2240 from Z 3490 to 3880, open between them), belly at Z 2400, condensate trap below it to 1986; water boxes to y +-1405, their flanges +-1520. Insert flat, 2809 x 1738 x 885 (SAC247F, printed, manual part 1 p. 2-3), X 3540..5278, Z 4422..5307; place and belly scaled +-15 on p. 18-27
COOLER_TO_REC = dict(x=2767, y=(-600, 600), z=(4800, 6300))     # PORT: opening from cooler to receiver
# below Z 4770 the crankcase side wall reaches out to X 1285 at Z 4390: the receiver's lower inner edge is shaped round it
SCAV = dict(x=(1168, 2752), z=(4390, 6970), y=(-864, 23614))    # scavenge receiver, bolted to the block; opening to every cylinder radius 420 at Z 5700; manhole on the outer wall in cylinders without a cooler
BLOWER = dict(y=[5268, 11375, 17482], x=(1668, 2708), z=(6970, 8109))  # three auxiliary blowers on the receiver top (the maker lists three of 159 kW for fourteen cylinders), motor upright. Places A
# ---------------------------------------------------------------- fuel side
RAIL = dict(x=(-2792, -1200), z=(7000, 8516), y=(-1043, 23795), split=(11125, 11625), servo=(-1660, 7800), fuel=(-2250, 7800))      # rail unit: a box on the upper platform, both rails side by side (x, z); two lengths, cylinder positions 1-7 and 8-14. Control-oil and return pipes inside: owner fuel
RAIL_SUPPORT = dict(x=(-1968, -1168), z=(6580, 8040)) # brackets bolted to the block side in every PLANE
INJ_CTRL = (-1778, 7350, 7780); VALVE_CTRL = (-1748, 7997, 8270)      # injection control unit and exhaust-valve control unit per cylinder: (x, z0, z1), about the cylinder's Y
HP_START = [(-1700, -160, 8000), (-1700, 0, 8000), (-1700, 160, 8000)]       # PORT: three high-pressure pipes start here (relative to the cylinder) and end on the injector tops
ACT_PORT = (-300, 60, 10690)                          # PORT: hydraulic pipe from the valve control unit meets the actuator here (relative to the cylinder)
SUPPLY = dict(x=(-3270, -1640), y=(9243, 12870), z=(2950, 5570), axis=(-2400, 3750), pump_y=(9640, 9990, 10440, 10790), lean=(-30, 20), servo_r=620)     # supply unit: eight fuel pumps in a Vee on the free-end side of its gear, over the maker's cylinder 8; servo pumps on the other side of it, along the shaft
# ---------------------------------------------------------------- mains: (x, z, outside diameter). They run the length of the engine unless said otherwise. Owner: pipes, except where named
MAINS = dict(
  lube_main=(2230, 2780, 356),        # system oil: exhaust side, between crankcase wall and cooler belly, over the doors; Y -1900..24300, from the maker's inlet DN350 at the free end (2000, 3702). The line along the engine is ours; no valve at any main bearing
  xh_oil=(1860, 2780, 168),           # crosshead and piston-cooling oil, beside it, next to the wall
  start_air=(-1250, 7720, 216),       # starting air main (owner: cover), a branch to every starting valve, in saddles through the rail brackets: outboard of the tie rods, so that caps, nuts and the jack come straight up at X -920. A
  ht_in=(1330, 7260, 273),            # cylinder cooling water in, on the block top, a branch to every liner jacket
  ht_out=(1420, 8930, 273),           # cylinder cooling water out, under the exhaust receiver, a branch from every cover and cage
  lt_in=(5720, 3132, 324), lt_out=(5720, 3650, 324),   # charge-air cooler water, one over the other outside the coolers, under the lower platform; Y -850..22800; DN450 only at the connections (Y 11190, 10640)
  condensate=(2576, -350, 140), wash_drain=(2380, -450, 89),           # fall towards the driving end
  leak_dirty=(-1700, 6560, 89), leak_clean=(-1820, 6560, 89), control_air=(-1950, 6560, 48),   # under the beams of the upper platform
  gland_drain=(-1900, 3500, 60), under_drain=(-1800, 3420, 76))        # under the lower platform, each in two halves; nothing passes the supply unit
TRAYS = [(-3255, 6914, 300), (-1660, 4813, 200), (2300, 7120.3, 300), (5535, 3903, 172)]   # cable trays along the engine: (x, z, width)
# ---------------------------------------------------------------- galleries: (top of grating, inner x, outer x)
GAL_FUEL = [(3840, -1500, -4640), (7000, -1205, -4640), (8516, 1020, -2792)]   # platforms: 8516 covers rail box and cylinder covers; inner edges follow the engine
GAL_EXH = [(4230, 1000, 6020), (7000, 1160, 6020)]    # exhaust side; the lower one in pieces round the coolers
GAL_Y = dict(upper=(-2300, 25050), lower=(-2300, 25700), rail=(-1400, 24150))   # ends of the straight parts; bulges at the ends in maker.json (plat.*)
LADDER_Y = dict(upper=[(5972, 7921), (18643, 20592)], rail=[(6950, 9267), (14580, 16897)], x_main=(-5562, -4862), x_rail=(-3547, -2827))   # stairs, fuel side
# ---------------------------------------------------------------- ends
FREE_END = dict(y=(-2043, -1018), r=1920, flange_r=2000, damper_r=1050); DRIVE_END = dict(y=(23590, 25890), thrust=(23630, 24780), flywheel=(25155, 25365), flywheel_r=1979, flywheel_teeth=(222, 18), coupling_y=25370)   # flywheel scaled from P2 18-27: 1979 is the rim (foot of the teeth); (teeth, module) are ours: 222 and 33 of module 18 give pitch radii 1998 and 297 where the sheet draws 2000 and 295, axes 2295 apart, pinion tip 315 from the sheets; block length A
# published: RT-flex96C-B Marine Installation Manual part 2, p. 21-21, fig. 4.1 and table 4.1, row 8-14 RT-flex96C-B: from the bearing behind cylinder 1 (maker's main bearing 2, here PLANES[15]) 295 to the thrust collar, 615 more to MAIN BEARING 1, 870 more to the after face of the coupling flange (1458 across, 210 thick); shaft 990; clearance .7 on the diameter; seat stiffness 5.0e9 N/m
THRUST_Y, BEARING_1, COUPLING_FL = 23885, 24500, dict(d=1458, t=210); BEARING_CLEAR = .7
NB = lambda k: 17-k                                   # maker's number of the main bearing in PLANES[k]: 17 at the free end .. 2 behind cylinder 1; number 1 stands at BEARING_1, in the thrust block, without frame or tie rods
GEARS = dict(y=(11175, 11575), wheel_r=1830, idler=(-1244.38, 2530.60, 990), supply=(-2400, 3750, 690))     # pitch radii, module 20: crank wheel 183 teeth, intermediate wheel 99 (x, z, r), supply-unit wheel 69, in mesh, in the gear bay. Idler and supply wheel from the sheets; 183 teeth are ours: the smallest number that can reach is 179, with 183 the idler's case stays inside the pedestal at X -2445 and the crank wheel inside the bedplate's joint flange. Supply unit turns 183/69 = 2.652 times the shaft
TURN_GEAR = dict(motor=(-2616, 237, 195), pinion=(-2267, -355, 315), pinion_teeth=(33, 18), y=(24405, 26015))   # pinion r 315 is its tip. turning gear, fuel side at the driving end: (x, z, r)
SUBS = ['bedplate', 'frame', 'shaft', 'running', 'block', 'piston', 'cover', 'valve', 'fuel', 'turbo', 'air', 'exhaust', 'gallery', 'pipes', 'wiring']
