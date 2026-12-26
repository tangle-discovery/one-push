"""Read the vector curves of the Wartsila technology review (p.10) into CSV.
usage: python digitise_tr.py TR.pdf OUTDIR   (PDF address: sources/README.md)"""
import sys, os
import numpy as np
try: import pymupdf as fitz
except ImportError: import fitz
page = fitz.open(sys.argv[1])[9]; out = sys.argv[2]
def bez(it):
    if it[0] == 'l': return [(it[1].x, it[1].y), (it[2].x, it[2].y)]
    if it[0] == 'c':
        p = np.array([(q.x, q.y) for q in it[1:5]]); t = np.linspace(0, 1, 9)[:, None]
        return [tuple(v) for v in (1-t)**3*p[0]+3*t*(1-t)**2*p[1]+3*t*t*(1-t)*p[2]+t**3*p[3]]
    return []
curves = []
for d in page.get_drawings():
    r = d['rect']
    if d.get('color') and len(d['items']) > 40 and r.width > 200 and r.x0 > 230:
        pts = sorted({(round(x, 3), round(y, 3)) for it in d['items'] for x, y in bez(it)})
        curves.append(np.array(pts))
def at(c, x): return np.interp(x, c[:, 0], c[:, 1])
SRC = "# Source: Wartsila RT-flex96C and RTA96C Technology Review, 01.2007, p.10 (vector curves read from the PDF; estimated reading error 0.1 g/kWh and 0.003 FSN)\n"
X = lambda L: 261.4+(L-50)/50*(496.1-261.4)
Y = lambda y: 4-(y-39.6)/(171.4-39.6)*14
with open(os.path.join(out, 'rtflex96c_bsfc_vs_load.csv'), 'w') as f:
    f.write(SRC+"# Values are relative to the R1 100% load figure of 171 g/kWh (p.23; LHV 42.7 MJ/kg, ISO conditions, tolerance +5%). Load along the propeller curve.\n")
    f.write("load_pct,bsfc_rta_g_kWh,bsfc_flex_basic_g_kWh,bsfc_flex_delta_g_kWh\n")
    for L in range(50, 101, 5): f.write(f"{L},"+",".join(f"{171+Y(at(c, X(L))):.2f}" for c in curves[:3])+"\n")
XS = lambda L: 263.3+L/100*(497.1-263.3)
YS = lambda y: 0.40*(375.2-y)/(375.2-243.7)
with open(os.path.join(out, 'rta96c_smoke_vs_load.csv'), 'w') as f:
    f.write(SRC+"# Measured filter smoke number, marine diesel oil.\nload_pct,fsn_rta96c,fsn_rtflex96c\n")
    for L in (5,10,15,20,25,30,40,50,60,70,75,80,90,100): f.write(f"{L},"+",".join(f"{YS(at(c, XS(L))):.3f}" for c in curves[3:5])+"\n")
