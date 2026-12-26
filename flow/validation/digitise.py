"""Reads the measured points out of the figures of the open paper by Nemati et al. 2020 (SAE 2020-01-2012, accepted version, https://backend.orbit.dtu.dk/ws/portalfiles/portal/216343231/Nemati_2020.pdf).
  python3 -I flow/validation/digitise.py PAPER.pdf      -> flow/validation/measured.json     (the paper itself is not kept in the repository)
Figure 2: scavenge-box pressure (measured). Figure 3: cylinder pressure (stars, measured). Figure 4: axial and tangential velocity at radius 195 mm (dots with bars, PIV by Hult et al.), and the authors' own URANS lines.
Reading error: half a printed mark, see 'reading_error'. Axes are calibrated on the printed grid lines."""
import sys, os, io, json, numpy as np
from PIL import Image
from scipy import ndimage as nd
import pymupdf
HAND = dict(axial=[[130, 6.5, None, None], [140, 51.4, 49., 53.2], [150, 23.5, 22., 24.7], [160, 25.1, 23.6, 26.6], [170, 26.4, 23.7, 28.9], [180, 25.9, 22.6, 29.5], [190, 21.4, 19.5, 23.7], [200, 22.5, 20.4, 24.1], [210, 24., 22.3, 25.6], [220, 19.9, 18.5, 21.1], [230, -3.2, -6.4, -.6], [240, -.6, -3.7, 2.], [250, 3.3, -3.4, 9.8]],
    tangential=[[130, 9.7, None, None], [140, 9.95, 8.6, 11.2], [150, 9.8, 8.5, 11.2], [160, 9.65, 8.8, 10.8], [170, 16.25, 11.15, 21.7], [180, 26.95, 22.9, 30.95], [190, 22.6, 19.4, 25.7], [200, 19.9, 16.8, 22.8], [210, 17.15, 14.85, 19.3], [220, 13.9, 11.35, 16.3], [230, 15.55, 11.7, 19.3], [240, 11.3, 7.3, 15.], [250, 10.1, 3.85, 15.9]])
d = pymupdf.open(sys.argv[1]); G = lambda p, i: np.array(Image.open(io.BytesIO(d.extract_image(d[p].get_images()[i][0])['image'])).convert('RGB')).astype(int)
lin = lambda a, b, c, e: (lambda q: b+(q-a)*(e-b)/(c-a))
out = {'source': __doc__.split('\n')[0], 'table_1': dict(bore_mm=500, stroke_mm=2200, rod_mm=2885, evo=128, evc=257, ports=30, port_angle_deg=20, rpm=77.5, load=.25, exhaust_bar=1.4)}
def line(im, mask, X, Y, x0, x1, y0, y1):
    """mean height of a drawn curve in every pixel column"""
    o = []
    for x in range(x0, x1):
        q = np.where(mask[y0:y1, x])[0]
        if len(q): o.append((X(x), Y(y0+(q.min()+q.max())/2)))
    return np.array(o)
# ---- figure 3, cylinder pressure
im = G(3, 0); X, Y = lin(159, 150, 765, 270), lin(49, 2.7, 648, 1.2); dark = im.max(2) < 110; dark[:, :102] = 0; dark[682:] = 0; dark[290:415, 260:480] = 0
# stars are 7-9 px; the printed samples stand every degree (5.05 px)
pts = []
for th in np.arange(138, 281, 1.):
    x = 159+(th-150)*5.05; c = int(round(x)); s = dark[:, max(c-2, 103):c+3].sum(1); w = np.where(s > 0)[0]
    if len(w) == 0: continue
    g = np.split(w, np.where(np.diff(w) > 12)[0]+1); g = max(g, key=lambda q: s[q].sum()); pts.append((float(th), float(np.average(g, weights=s[g]))))
out['p_cyl_bar'] = [[t, round(float(Y(y)), 3)] for t, y in pts]
# ---- figure 2, scavenge box pressure
im = G(3, 1); X, Y = lin(143, 135, 769, 270), lin(79.5, 1.57, 653.5, 1.48); m = im.sum(2) < 330; m[:, :114] = 0; m[684:] = 0
q = line(im, m, X, Y, 114, 822, 40, 684); t = np.arange(128.5, 281.1, .5); out['p_scav_bar'] = [[float(a), round(float(b), 4)] for a, b in zip(t, np.interp(t, q[:, 0], q[:, 1]))]
# ---- figure 4
im = G(4, 0); dark = im.max(2) < 110
for key, y0, y1, X, Y, box in (('axial', 45, 686, lin(133.5, 135, 787.5, 255), lin(80, 50, 625, -10), (60, 175, 605, 805)), ('tangential', 830, 1497, lin(128, 135, 785, 255), lin(839, 36, 1460, 4), (855, 970, 595, 790))):
    a = dark.copy(); a[:y0] = 0; a[y1:] = 0; a[:, :100] = 0; a[box[0]:box[1], box[2]:box[3]] = 0
    lab, n = nd.label(a, np.ones((3, 3))); dots, bars = [], []
    for i, s in enumerate(nd.find_objects(lab)):
        h, w = s[0].stop-s[0].start, s[1].stop-s[1].start; c = ((s[1].start+s[1].stop-1)/2, (s[0].start+s[0].stop-1)/2)
        if 7 <= h <= 11 and 7 <= w <= 11: dots.append(c)
        elif 2 <= h <= 4 and 8 <= w <= 12: bars.append(c)
    r = []
    for x, y in sorted(dots):
        th = X(x); b = sorted(Y(q[1]) for q in bars if abs(q[0]-x) < 5); r.append([round(float(th), 1), round(float(Y(y)), 2)]+[round(float(v), 2) for v in b])
    # dots under a drawn curve cannot be separated by colour: the full set was read by eye on the enlarged figure, [crank angle, mean, lower bar, upper bar]; the ones found by colour check it
    hand = HAND[key]; dev = [abs(q[1]-min(hand, key=lambda h: abs(h[0]-q[0]))[1]) for q in r]; assert len(dev) >= 7 and max(dev) < .35, dev
    out[key+'_m_s'] = hand; out[key+'_eye_against_colour_m_s'] = round(max(dev), 2)
    red = (im[:, :, 0] > 200) & (im[:, :, 1] < 80) & (im[:, :, 2] < 80); red[box[0]:box[1], box[2]:box[3]] = 0; q = line(im, red, X, Y, 100, 815, y0, y1); t = np.arange(np.ceil(q[0, 0]), 258, 2.); out['authors_urans_'+key] = [[float(a), round(float(v), 2)] for a, v in zip(t, np.interp(t, q[:, 0], q[:, 1]))]
im = G(3, 0); X, Y = lin(159, 150, 765, 270), lin(49, 2.7, 648, 1.2); red = (im[:, :, 0] > 200) & (im[:, :, 1] < 110) & (im[:, :, 2] < 140); red[290:415, 260:480] = 0; q = line(im, red, X, Y, 102, 800, 40, 680); t = np.arange(140, 278, 2.); out['authors_urans_p'] = [[float(a), round(float(v), 3)] for a, v in zip(t, np.interp(t, q[:, 0], q[:, 1]))]
out['reading_error'] = dict(p_cyl_bar=.01, p_scav_bar=.001, velocity_axial_m_s=.3, velocity_tangential_m_s=.15, crank_deg=.3)
out['p_cyl_start_bar'] = [[129.1, 3.85], [129.1, 3.745], [130.5, 3.7], [131.2, 3.7], [132.1, 3.606], [132.1, 3.54], [133.2, 3.378], [134.1, 3.35], [134.1, 3.22], [135.1, 3.12], [136.2, 2.99], [136.2, 2.775], [137.2, 2.74], [138.1, 2.61]]
out['p_cyl_start_note'] = 'measured points at the start of the blow-down, read by hand off figure A.2a of Nemati et al. 2022 (Applied Thermal Engineering 216, 119037, page 14; same engine, same 25 % load), picture 9.4 points a degree and 246 points a bar; reading error 0.03 bar and 0.3 degrees; two values at one angle are two printed points'
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'measured.json'), 'w')); print({k: v if len(str(v)) < 1500 else str(v)[:900] for k, v in out.items()})
