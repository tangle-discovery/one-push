"""Read the dotted performance curves of the RTA96C Marine Installation Manual (Fig. L5, p. L-15, PDF page 383).
usage: python digitise_mim_perf.py MIM.pdf OUT.csv"""
import sys
import numpy as np
try: import pymupdf as fitz
except ImportError: import fitz
doc = fitz.open(sys.argv[1]); pix = max((fitz.Pixmap(doc, i[0]) for i in doc[382].get_images()), key=lambda p: p.width*p.height)
a = np.frombuffer(pix.samples, np.uint8).reshape(pix.height, pix.stride)[:, :pix.width*pix.n:pix.n] > 127
grid_x = [i for i in range(a.shape[1]) if a[500:2600, i].mean() > .8]
grid_y = [i for i in range(a.shape[0]) if a[i, 280:1600].mean() > .8]
b = a.copy()
for i in grid_x: b[:, max(0, i-1):i+2] = False
for i in grid_y: b[max(0, i-1):i+2, :] = False
gx = lambda n: 408+(n-80)*(1226-408)/20           # px of speed n (80 and 100 rpm marks)
def line(y, v0, y0, v1, y1): return v0+(y-y0)*(v1-v0)/(y1-y0)
# guide points read by eye from the image (rpm, px in the half-size image); the code then centres on the dots within 9 px
G = {"pmax_bar": ([(79,312),(83.6,290),(87,268),(88,262),(90,244),(92,236),(95,232),(98,234),(100,231),(101.6,224)], 140, 441, 30, 969),
 "pcomp_bar": ([(79,423),(84,397),(86,385),(90,359),(95,320),(100,278),(101,269)], 140, 441, 30, 969),
 "pscav_barg": ([(78.5,575),(85,533),(90,494),(95,446),(100,388),(101.6,367)], 2.4, 777, .2, 1305),
 "t_exh_before_tc_C": ([(78.5,715),(82,718),(86,717),(90,709),(93.5,699),(98,684),(101,670)], 500, 1305, 200, 1593),
 "t_exh_after_tc_C": ([(78,745),(82,749),(88,754),(92,757),(96,755),(99,750),(101,743)], 500, 1305, 200, 1593),
 "tc_speed_rpm": ([(78,1014),(84,985),(90,964),(95,948),(98,935),(101.6,917)], 18000, 1497, 6000, 2073),
 "load_indicator": ([(78.7,1107),(85,1072),(90,1047),(95,1018),(101,979)], 9, 1929, 4, 2409),
 "bsfc_g_kWh": ([(80.5,1224),(82,1236),(84,1254),(86,1266),(88,1276),(90,1281),(92,1281),(94,1276),(96,1265),(98,1251),(100,1235),(101.8,1213)], 175, 2409, 165, 2601)}
out = {}
for k, (g, *s) in G.items():
    n = np.array([p[0] for p in g], float); yg = 2*np.array([p[1] for p in g], float)
    guide = np.poly1d(np.polyfit(n, yg, min(5, len(n)-2))); x0, x1 = gx(n[0]), gx(n[-1])
    for w in (13, 9, 6):
        P = []
        for x in range(int(x0), int(x1)+1):
            c = guide(80+(x-408)*20/818); q = np.where(b[int(c-w):int(c+w+1), x])[0]
            if len(q) and np.ptp(q) < 6: P.append((80+(x-408)*20/818, int(c-w)+q.mean()))
        P = np.array(P); guide = np.poly1d(np.polyfit(P[:, 0], P[:, 1], 5)); r = P[:, 1]-guide(P[:, 0]); ok = abs(r) < 3*np.median(abs(r))+1
        guide = np.poly1d(np.polyfit(P[ok, 0], P[ok, 1], 5))
    r = P[ok, 1]-guide(P[ok, 0])
    out[k] = (n[0], n[-1], guide, s); print(k, ok.sum(), 'rms px %.2f' % r.std())
if len(sys.argv) > 2:
    with open(sys.argv[2], 'w') as f:
        f.write("""# Source: Sulzer RTA96C Marine Installation Manual, Wartsila Switzerland, 25.72.07.40 issue V.04, Fig. L5 "Performance curves", p. L-15 (PDF p.383)
# https://web.archive.org/web/20130618201312/http://www.wartsila.com/file/Wartsila/en/1278518526267a1267106724867-Wartsila-O-E-RTA96C-MIM.pdf
# Read from the scanned dotted curves by sources/digitise_mim_perf.py. Estimated reading error: 1 bar, 0.02 bar, 3 degC, 60 rpm, 0.2 g/kWh.
# CAUTION: the figure is the specimen sheet of the official shop-trial report, curves drawn in but engine number, rating and fuel left blank.
# 102 rpm is ruled as nominal speed. Its BSFC at 100% is about 3 g/kWh above the guide figure of 171 and its Pmax is below the 145 bar guide figure:
# treat as one real-looking engine at site conditions, not as the ISO guarantee. Load assumes the propeller law (n/102)^3; the sheet plots speed only.
# Blank = the drawn curve does not reach that speed. Pressures in cylinder: bar as plotted (gauge or absolute not stated). Scavenge pressure: gauge (0.8 bar at 45% load).
""")
        f.write("rpm,load_pct_propeller_law,"+",".join(out)+"\n")
        for n in (79, 80, 82, 84, 86, 88, 90, 92, 94, 96, 98, 100, 101, 101.6):
            row = []
            for k, (x0, x1, c, s) in out.items():
                row.append(f"{line(c(n), *s):.5g}" if x0-.05 <= n <= x1+.05 else "")
            f.write(f"{n},{100*(n/102)**3:.1f},"+",".join(row)+"\n")
