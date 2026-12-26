"""Measure the scaled cross-section of the RTA96C (Marine Installation Manual, Fig. B1, p. B-1, PDF page 23).
Scale comes from the crank throw (1250 mm) and is checked on two published widths.  usage: python measure_section.py MIM.pdf"""
import sys, json
import numpy as np
from scipy.optimize import least_squares, brentq
try: import pymupdf as fitz
except ImportError: import fitz
doc = fitz.open(sys.argv[1]); pix = max((fitz.Pixmap(doc, i[0]) for i in doc[22].get_images()), key=lambda p: p.width*p.height)
a = np.frombuffer(pix.samples, np.uint8).reshape(pix.height, pix.stride)[:, :pix.width*pix.n:pix.n] > 127   # True = ink
def runs(v): d = np.diff(np.r_[0, v.astype(int), 0]); return list(zip(np.where(d == 1)[0], np.where(d == -1)[0]))
def circle(cx, cy, r0, r1, ink, angs=range(0, 360, 3)):
    P = []
    for t in np.radians(list(angs)):
        r = np.arange(r0, r1); m = a[(cy+r*np.sin(t)).round().astype(int), (cx+r*np.cos(t)).round().astype(int)] == ink
        if m.any(): i = np.argmax(m); P.append((cx+r[i]*np.cos(t), cy+r[i]*np.sin(t)))
    P = np.array(P); return least_squares(lambda c: np.hypot(P[:, 0]-c[0], P[:, 1]-c[1])-c[2], (cx, cy, (r0+r1)/2), loss='soft_l1').x
main, pin, xh = circle(914, 2050, 50, 110, True), circle(1126, 2050, 10, 50, True), circle(916, 1615, 2, 30, True)
k = 1250/(pin[0]-main[0]); z = lambda y: (main[1]-y)*k          # mm per px; height above the crank axis
w = runs(a[2150]); out = {"scale_mm_per_px": k}
out["check_bedplate_width (4480)"] = (1296-537)*k; out["check_seating_z (-1800)"] = z(2355)
dz = (main[1]-xh[1])*k; L = np.hypot(dz, 1250); s0 = 1250+L-dz     # crank drawn at 90 deg
out["rod_length"] = L
rim = 859.0; out["crosshead_to_crown_rim"] = (xh[1]-rim)*k; out["rod_foot_above_pin_axis"] = (xh[1]-1552.5)*k
joint = 605.7; out["z_liner_top"] = z(joint); out["z_liner_bottom"] = z(1155.5); out["check_liner_length (3237)"] = (1155.5-joint)*k
tdc = rim-s0/k; bdc = tdc+2500/k; out["crown_rim_above_joint_at_TDC"] = (joint-tdc)*k
ptop, pbot = 1002.0, 1027.7; out["port_height"] = (pbot-ptop)*k; out["port_top_below_TDC_rim"] = (ptop-tdc)*k; out["port_bottom_below_BDC_rim"] = (pbot-bdc)*k
x = lambda al: 1250*(1-np.cos(al))+L-np.sqrt(L*L-(1250*np.sin(al))**2)
for e, n in ((0, ""), (10, "_if_10mm_later"), (-10, "_if_10mm_earlier")): out["port_open_deg"+n] = np.degrees(brentq(lambda t: x(t)-out["port_top_below_TDC_rim"]-e, 1.5, 3.1))
# clearance volume: chamber profile above the joint (white space around the axis), minus the crown standing above the joint, plus the bowl
cx = 915.5; V = 0.
for y in range(560, 606):
    row = a[y]; l = int(cx); r = int(cx)
    if row[l]: continue
    while not row[l-1]: l -= 1
    while not row[r+1]: r += 1
    V += np.pi*((r-l+2)*k/2)**2*k
A = np.pi/4*960**2; bowl = 0.
bowl = np.pi*400**2*20.                                        # shallow dish, about 20 mm mean over 800 mm: read by eye
Vc = V-A*(joint-tdc)*k+bowl; Vs = A*2500
out["clearance_volume_litre"] = Vc/1e6; out["compression_ratio_geom"] = 1+Vs/Vc
out["CR_range_for_plus_minus_10mm_rod"] = [1+Vs/(Vc+A*10), 1+Vs/(Vc-A*10)]
r = [q for q in runs(a[1400]) if 860 < q[0] < 960]; out["piston_rod_d"] = (r[-1][1]-r[0][0])*k; out["piston_rod_bore"] = (r[-1][0]-r[0][1])*k
out["crankpin_bore"] = 2*pin[2]*k
for n, y in (("z_bedplate_top", 1980), ("z_column_top", 1246), ("z_jacket_top", 866), ("z_cover_top", 509), ("z_valve_actuator_top", 195), ("z_exhaust_manifold_top", 116), ("z_exhaust_manifold_axis", 300), ("z_gland_centre", 1205)): out[n] = z(y)
for m, v in out.items(): print(f"{m:36s}", v if isinstance(v, list) else round(float(v), 3))
