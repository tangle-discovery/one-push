"""Dimensioned drawings of today's machine, from the solids. Every number on a sheet is read off the mesh, every fit comes from tolerances/fits.json.
    . ~/shop/env.sh; python drawings/draw.py [NAME...]      -> drawings/NN-name.svg, drawings/index.json      exit code 1: writing overlaps somewhere
STUDY, NOT FOR MANUFACTURE, NOTHING BUILT. Sheets are A2, sizes in millimetres; each view says where the eye stands.
The solids are the mirror image of the engine (dense/real.py): here they are turned back, so left and right are the maker's."""
import fnmatch, html, json, math, os, sys, textwrap
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path[:0] = [ROOT+'/tolerances', ROOT+'/dense']
import numpy as np, numba
from manifold3d import Manifold, Mesh, Error
from measure import S
import layout as L, parts as PARTS
W, H = 594, 420; ZONE = (14, 14, 396, 392); COL = 414; FS = 3.2                       # sheet, field for the views, left edge of the column of words, size of writing
POS = 4; NOW = np.diag((1., -1., 1., 1.)); FITS = json.load(open(ROOT+'/tolerances/fits.json')); GEN = lambda l: .05+.1*l/1000
X, Y, Z = np.eye(3)
FROM = dict(front=((X, Z), 'seen from the driving end'), side=((Y, Z), 'seen from the exhaust side'), top=((X, Y), 'seen from above, free end at the top'), lying=((Z, -Y), 'laid down, upper end to the right'), shaft=((Y, Z), 'seen from the exhaust side, driving end to the left'))
# ------------------------------------------------------------------ geometry
@numba.njit(cache=True)
def paint(v, f, z, s, ox, oy):
    h, w = z.shape
    for t in range(len(f)):
        a, b, c = v[f[t, 0]], v[f[t, 1]], v[f[t, 2]]; ax, ay = (a[0]-ox)*s, (a[1]-oy)*s; bx, by = (b[0]-ox)*s, (b[1]-oy)*s; cx, cy = (c[0]-ox)*s, (c[1]-oy)*s
        d = (bx-ax)*(cy-ay)-(cx-ax)*(by-ay)
        if abs(d) < 1e-12: continue
        for j in range(max(0, int(math.floor(min(ay, by, cy)-.5))), min(h, int(math.ceil(max(ay, by, cy)+.5)))):
            for i in range(max(0, int(math.floor(min(ax, bx, cx)-.5))), min(w, int(math.ceil(max(ax, bx, cx)+.5)))):
                x, y = i+.5, j+.5; p = ((bx-x)*(cy-y)-(cx-x)*(by-y))/d; q = ((cx-x)*(ay-y)-(ax-x)*(cy-y))/d; r = 1-p-q
                if p < -1e-6 or q < -1e-6 or r < -1e-6: continue
                e = p*a[2]+q*b[2]+r*c[2]
                if e > z[j, i]: z[j, i] = e
def edges(v, f, sharp=math.cos(math.radians(24))):
    """sharp edges and outlines, eye along z"""
    u, inv = np.unique(np.round(v, 3), axis=0, return_inverse=True); f = inv.reshape(-1)[f]; f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]; n = np.cross(u[f[:, 1]]-u[f[:, 0]], u[f[:, 2]]-u[f[:, 0]]); a = np.linalg.norm(n, axis=1); keep = a > 1e-4; f, n = f[keep], n[keep]/a[keep, None]
    e = np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1); t = np.tile(np.arange(len(f)), 3); o = np.lexsort(e.T[::-1]); e, t = e[o], t[o]; i = np.flatnonzero((e[1:] == e[:-1]).all(1)); A, B = n[t[i]], n[t[i+1]]; face = lambda q: q[:, 2] > 1e-3; dot = (A*B).sum(1)
    return u[e[i[(dot < sharp) & (face(A) | face(B)) | (face(A) != face(B)) & (dot < .99999)]]]
class View:
    """pieces seen along one direction, cut or not. pieces: [(sub, kind, 4x4 in the sheet's frame)]; cut: depth of the cutting plane; clip: window ((x0, x1), (y0, y1)) in the view"""
    def __init__(s, pieces, eye, name='', axis='v', cut=None, clip=None, dia=(), rows=(), cols=(), big=1):
        (r, u), s.where = FROM[eye]; R = np.array([r, u, np.cross(r, u)]); s.name, s.axis, s.big = name, axis, big; s.dia, s.rows, s.cols = list(dia), list(rows), list(cols); s.faces, s.T = [], []
        for n, (sub, kind, M) in enumerate(pieces):
            v, f = S.mesh(sub, kind); M = NOW@M; v = (v@M[:3, :3].T+M[:3, 3])@R.T; v[:, 2] -= cut or 0; m = Manifold(Mesh(np.ascontiguousarray(v, np.float32), np.ascontiguousarray(f[:, ::-1], np.uint32)))
            if m.status() != Error.NoError: raise SystemExit(f'draw: {sub}.{kind} is not a closed solid')
            if clip: (x0, x1), (y0, y1) = clip; m = m.trim_by_plane((1, 0, 0), x0).trim_by_plane((-1, 0, 0), -x1).trim_by_plane((0, 1, 0), y0).trim_by_plane((0, -1, 0), -y1)
            if cut is not None: s.faces.append((n, m.translate((0, 0, .02)).slice(0).to_polygons())); m = m.trim_by_plane((0, 0, -1), 0)
            if not m.is_empty(): q = m.to_mesh(); s.T.append((np.asarray(q.vert_properties, float)[:, :3], np.asarray(q.tri_verts, np.int64)))
        if not s.T: raise SystemExit(f'draw: nothing in view {name}')
        a = np.concatenate([t[0] for t in s.T]); s.lo, s.hi = a.min(0), a.max(0)
    def drawn(s, scale):
        """visible edges, as pieces of line"""
        px = 9*scale; w = np.ceil((s.hi-s.lo)[:2]*px).astype(int)+4; z = np.full((w[1], w[0]), -1e9); o = s.lo[:2]-2/px; out = []; eps = max(1.5, 2.2/px)
        for v, f in s.T: paint(v, f, z, px, o[0], o[1])
        for v, f in s.T:
            E = edges(v, f)
            if not len(E): continue
            l = np.linalg.norm((E[:, 1]-E[:, 0])[:, :2], axis=1)*px; E, l = E[l > .6], l[l > .6]
            for (a, b), k in zip(E, np.clip(np.ceil(l/2).astype(int), 1, 4000)):
                p = a+(b-a)*((np.arange(k)+.5)/k)[:, None]; i = ((p[:, 0]-o[0])*px).astype(int); j = ((p[:, 1]-o[1])*px).astype(int); see = np.zeros(k, bool)
                for di, dj in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)): see |= p[:, 2] >= z[np.clip(j+dj, 0, w[1]-1), np.clip(i+di, 0, w[0]-1)]-eps
                q = np.flatnonzero(np.diff(np.r_[0, see.astype(int), 0])); out += [(a+(b-a)*c/k, a+(b-a)*d/k) for c, d in zip(q[::2], q[1::2])]
        return out
# ------------------------------------------------------------------ paper
class Sheet:
    def __init__(s): s.o = []; s.late = []; s.boxes = []; s.clash = []
    def line(s, a, b, w=.18, dash='', c='#000'): s.o.append(f'<path d="M{a[0]:.2f} {a[1]:.2f}L{b[0]:.2f} {b[1]:.2f}" stroke="{c}" stroke-width="{w}"'+(f' stroke-dasharray="{dash}"' if dash else '')+'/>')
    def text(s, x, y, t, size=FS, at='start', turn=0, bold=False, c='#000', back=False):
        """every piece of writing keeps its box: two that touch are reported and fail the run"""
        wd = len(t)*size*.58; x0 = x-(wd if at == 'end' else wd/2 if at == 'middle' else 0); b = (x-size*.8, y-wd/2, x+size*.22, y+wd/2) if turn else (x0, y-size*.8, x0+wd, y+size*.22)
        s.clash += [(t, u) for q, u in s.boxes if b[0] < q[2]-.1 and q[0] < b[2]-.1 and b[1] < q[3]-.1 and q[1] < b[3]-.1]+([(t, 'edge of the sheet')] if b[0] < 10 or b[2] > W-8 or b[1] < 10 or b[3] > H-10 else []); s.boxes.append((b, t))
        if back: s.late.append(f'<rect x="{b[0]:.2f}" y="{b[1]:.2f}" width="{b[2]-b[0]:.2f}" height="{b[3]-b[1]-.3:.2f}" fill="#fff" stroke="none"/>')          # a line behind a number is cut
        (s.late if back else s.o).append(f'<text x="{x:.2f}" y="{y:.2f}" font-size="{size}" text-anchor="{at}"'+(f' transform="rotate(-90 {x:.2f} {y:.2f})"' if turn else '')+(' font-weight="bold"' if bold else '')+f' fill="{c}" stroke="none">{html.escape(t)}</text>')
    def arrow(s, p, d): (x, y), n = p, (-d[1], d[0]); s.o.append(f'<path d="M{x:.2f} {y:.2f}L{x-d[0]*2.6+n[0]*.45:.2f} {y-d[1]*2.6+n[1]*.45:.2f}L{x-d[0]*2.6-n[0]*.45:.2f} {y-d[1]*2.6-n[1]*.45:.2f}Z" fill="#000" stroke="none"/>')
def number(x): return f'{x:.2f}'.rstrip('0').rstrip('.')
def room(v): return 30 if v.dia else 4, 5+7*len(v.cols), max(5+7*len(v.rows), 6), 9        # left, right, below, above, mm on paper
def tag(d, key): return f"{key(d)} "+('\u2300' if d['dia'] else '')+number(d['v'])
def place(sh, v, x, y, sc, key):
    """x, y: left upper corner of the view with its margins; sizes are written as key letter and number"""
    ml, mr, mb, mt = room(v); X0 = x+ml-v.lo[0]*sc; Y0 = y+mt+v.hi[1]*sc; P = lambda p: (X0+p[0]*sc, Y0-p[1]*sc); wd, ht = (v.hi-v.lo)[:2]*sc; x0, x1, y0, y1 = x+ml, x+ml+wd, y+mt, y+mt+ht
    t = [f'{v.name}, 1:{number(1/sc)}', v.where]; one = f'{t[0]}, {t[1]}'; c = max(x+len(one)*.87+1, x0+wd/2)
    sh.text(max(x0+wd/2, 14+len(one)*.87), y+3, one, 3, 'middle')
    for n, polys in v.faces:
        d = ''.join('M'+'L'.join('%.2f %.2f' % P(q) for q in p)+'Z' for p in polys if len(p) > 2)
        if d: sh.o.append(f'<path d="{d}" fill="url(#h{n % 6})" fill-rule="evenodd" stroke-width=".35"/>')
    sh.o.append('<path stroke-width=".25" d="'+''.join('M%.2f %.2fL%.2f %.2f' % (*P(a), *P(b)) for a, b in v.drawn(sc))+'"/>'); a = P((0, 0))
    if v.axis == 'v': sh.line((a[0], y0-2), (a[0], y1+2), .13, '6 1.2 1 1.2')
    if v.axis == 'h': sh.line((x0-2, a[1]), (x1+2, a[1]), .13, '6 1.2 1 1.2')
    if v.dia:                                                                   # diameters: a line across the piece, its number in the left margin
        D = sorted(v.dia, key=lambda d: -d['at']); ys = [P((0, d['at']))[1] for d in D]; t = list(ys); step = 5
        for i in range(1, len(t)): t[i] = max(t[i], t[i-1]+step)
        for i in range(len(t)-1, -1, -1): t[i] = min(t[i], y1+mb-2-step*(len(t)-1-i))
        for d, a, b in zip(D, ys, t): l, r = P((-d['r'], 0))[0], P((d['r'], 0))[0]; sh.line((l, a), (r, a), .13, c='#a00000'); sh.arrow((l, a), (-1, 0)); sh.arrow((r, a), (1, 0)); sh.o.append(f'<path d="M{l:.2f} {a:.2f}L{x0-3:.2f} {a:.2f}L{x0-6:.2f} {b:.2f}" stroke="#a00000" stroke-width=".13"/>'); sh.text(x0-6.8, b+1, tag(d, key), FS, 'end')
    for i, d in enumerate(sorted(v.cols, key=lambda d: d['v'])):                    # upright sizes in the right margin
        c = x1+7*(i+1); a, b = P((0, d['a']))[1], P((0, d['b']))[1]; a, b = max(a, b), min(a, b); t = tag(d, key); w_ = len(t)*FS*.29; m = (a+b)/2 if a-b > 2*w_+1 or y1-y0 < 4*w_ else b-w_-1.5 if b-2*w_-1.5 > y0-4 else a+w_+1.5
        for q in (a, b): sh.line((x1+.8, q), (c+1, q), .1, c='#777')
        sh.line((c, a), (c, b), .13); sh.arrow((c, a), (0, 1)); sh.arrow((c, b), (0, -1)); sh.text(c-.9, m, t, FS, 'middle', turn=1, back=True)
    for i, d in enumerate(sorted(v.rows, key=lambda d: d['v'])):                    # level sizes below
        c = y1+7*(i+1); a, b = sorted((P((d['a'], 0))[0], P((d['b'], 0))[0])); t = tag(d, key); m = (a+b)/2
        for q in (a, b): sh.line((q, y1+.8), (q, c+1), .1, c='#777')
        sh.line((a, c), (b, c), .13); sh.arrow((a, c), (-1, 0)); sh.arrow((b, c), (1, 0)); sh.text(max(m, x+len(t)*FS*.29+1), c-.9, t, FS, 'middle', back=True)
# ------------------------------------------------------------------ sizes, read off the solids
def fitof(kind, d):
    out = {}
    for q in FITS['fits']:
        for p in q['pairs']:
            for w, o in (('shaft', 'hole'), ('hole', 'shaft')):
                if p[w] == kind and p['d_'+w] and abs(p['d_'+w]-d) < .03 and q['kind'] != 'bolt': out.setdefault(q['id'], (q, ('in ' if w == 'shaft' else 'takes ')+p[o].replace('_', ' '), p['clearance']))
    return sorted(out.values(), key=lambda t: q_in(t[0], t[2]))[:2]
def q_in(q, c): return q['smallest']-.006 <= c <= q['largest']+.006
def rounds(sub, kind, axis, n, z=0.):
    """the n largest round faces about an axis, each diameter once"""
    out = []; q = -1 if axis == 'y' else 1
    for r in S.round(sub, kind, axis):
        if len(out) < n and r.r > 6 and not any(abs(o['r']-r.r) < .15 for o in out): out.append(dict(r=round(r.r, 3), at=q*(r.a+r.b)/2+z, a=q*r.a+z, b=q*r.b+z, kind=kind, what='bore' if r.hollow else 'outside', v=round(2*r.r, 2), dia=True))
    return out
def length(a, b, what, kind, dia=False): return dict(a=a, b=b, v=round(abs(b-a), 2), what=what, kind=kind, dia=dia)
def across(d, z=0.): return dict(length(z-d['r'], z+d['r'], d['what'], d['kind'], True), v=d['v'])
def span(sub, kind, i, what, z=0.): lo, hi = S.box(sub, kind); q = -1 if i == 1 else 1; return length(q*lo[i]+z, q*hi[i]+z, what, kind)
def near(sub, kind, M, keep=lambda p: np.hypot(p[0], p[1]) < 3): Q = np.linalg.inv(M); return [(sub, kind, Q@T) for T in S.at(sub, kind) if keep((Q@T)[:3, 3])]
def T4(sub, kind): return S.at(sub, kind, POS)[0]
# ------------------------------------------------------------------ the sheets
def throw():
    p = T4('shaft', 'crankpin')[:3, 3]; y = p[1]; w = p*(1, 0, 1); R = float(np.linalg.norm(w)); w = w/R; M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = np.cross(Y, w), Y, w, (0, y, 0)
    wk = next(q['name'] for q in S.sub('shaft')['m'] if q['name'].endswith(f'_{POS}') and q['name'].startswith('crank_web')); c = lambda q: abs(q[1]) < 1000; webs = near('shaft', wk, M, c); P = webs+near('shaft', 'crankpin', M, c)+near('shaft', 'main_journal', M, c); lo, hi = S.box('shaft', wk); t = hi[1]-lo[1]; ys = sorted(-float(q[2][1, 3]) for q in webs)
    pin, jo = rounds('shaft', 'crankpin', 'y', 2), rounds('shaft', 'main_journal', 'y', 2); v = S.mesh('shaft', wk)[0]@webs[0][2][2, :3]+webs[0][2][2, 3]
    a = View(P, 'side', 'Section through the shaft', 'h', cut=0, cols=[across(pin[0], R), across(jo[0]), across(jo[1]), length(0, R, 'throw: centre of shaft to centre of pin', 'crankpin')], rows=[length(ys[0]-t/2, ys[0]+t/2, 'web, thickness', wk), length(ys[0], ys[1], 'web to web, middles', wk), length(ys[0]+t/2, ys[1]-t/2, 'between the webs', wk)])
    b = View([q for q in P if q[1] != 'main_journal'], 'front', 'View of the web', rows=[length(-hi[0], hi[0], 'web, width', wk)], cols=[length(float(v.min()), float(v.max()), 'web, height', wk)])
    return f'Crankshaft throw, cylinder {L.NO(POS-1)}', [('shaft', wk), ('shaft', 'crankpin'), ('shaft', 'main_journal')], [a, b], 'The two journals are shrunk into the webs; web and pin are one forging. Drawn with the pin upright.'
def bearing():
    M = T4('bedplate', 'main_bearing_cap'); c = lambda q: np.abs(q).max() < 5; P = sum((near('bedplate', k, M, c) for k in ('main_shell_lower', 'main_shell_upper', 'white_metal_lower', 'white_metal_upper_a', 'white_metal_upper_b', 'main_bearing_cap')), [])+sum((near('bedplate', k, M, lambda q: abs(q[1]) < 200 and abs(q[2]) < 5) for k in ('main_stud', 'main_stud_nut')), [])
    r = lambda k: [across(d) for d in rounds('bedplate', k, 'y', 1)]; a = View(P, 'front', 'Cross-section', cut=0, rows=r('white_metal_lower')+r('main_shell_lower')+[span('bedplate', 'main_bearing_cap', 0, 'cap, width')], cols=[span('bedplate', 'main_bearing_cap', 2, 'cap, height')])
    b = View(P, 'side', 'Section along the shaft', '', cut=0, rows=[span('bedplate', 'white_metal_lower', 1, 'white metal, length'), span('bedplate', 'main_shell_lower', 1, 'shell, length'), span('bedplate', 'main_bearing_cap', 1, 'cap, length')])
    return 'Main bearing: shells and cap', [('bedplate', k) for k in ('main_shell_lower', 'white_metal_lower', 'main_bearing_cap', 'main_stud')], [a, b], 'Steel shells lined with white metal. The lower one lies in the girder of the bedplate, which is not drawn here.'
def rod():
    M = T4('running', 'connecting_rod'); c = lambda q: abs(q[1]) < 900 and abs(q[0]) < 900; ks = ['connecting_rod', 'bottom_end_cap', 'crosshead_bearing_cap', 'bottom_end_shell_upper', 'bottom_end_shell_lower', 'crosshead_shell_lower', 'crosshead_shell_upper', 'bottom_end_stud']; P = [q for k in ks for q in near('running', k, M, c)]; zc = float(near('running', 'crosshead_bearing_cap', M, c)[0][2][2, 3]); r = lambda k, z=0.: [across(d, z) for d in rounds('running', k, 'y', 1)]
    a = View(P, 'front', 'Cross-section', cut=0, cols=[length(0, zc, 'between the centres of the two bearings', 'connecting_rod'), span('running', 'connecting_rod', 2, 'rod forging, height')]+r('crosshead_shell_lower', zc), rows=r('bottom_end_shell_lower')+[span('running', 'connecting_rod', 0, 'bottom end, width')])
    b = View(P, 'side', 'View', rows=[span('running', 'bottom_end_cap', 1, 'cap, along the shaft'), span('running', 'connecting_rod', 1, 'upper end, along the shaft')])
    return 'Connecting rod with its caps', [('running', k) for k in ('connecting_rod', 'bottom_end_cap', 'crosshead_bearing_cap', 'bottom_end_shell_lower')], [a, b], 'Drawn upright. The white metal inside the shells is not drawn.'
def crosshead():
    M = T4('running', 'crosshead_pin'); c = lambda q: np.abs(q).max() < 900; P = [q for k in ('crosshead_pin', 'guide_shoe', 'guide_shoe_bush', 'guide_shoe_white_metal', 'guide_shoe_white_metal_l') for q in near('running', k, M, c)]; lo, hi = S.box('running', 'guide_shoe'); r = lambda k, n: [across(d) for d in rounds('running', k, 'y', n)]
    a = View(P, 'side', 'Section through the pin', 'h', cut=0, cols=r('crosshead_pin', 1)+r('guide_shoe_bush', 2), rows=[span('running', 'crosshead_pin', 1, 'pin, length'), length(-hi[1], -lo[1], 'shoe, along the shaft', 'guide_shoe')])
    b = View(P, 'front', 'View on the end', rows=[span('running', 'guide_shoe', 0, 'shoe without its white metal, width')], cols=[span('running', 'guide_shoe', 2, 'shoe, height')])
    return 'Crosshead pin and guide shoes', [('running', k) for k in ('crosshead_pin', 'guide_shoe', 'guide_shoe_bush', 'guide_shoe_white_metal')], [a, b], 'The shoes slide between rails on the frame, white metal on both faces.'
def turned(title, sub, kinds, note, n=5, nl=3, second=('top', 'View')):
    """a part turned about the upright axis: section, second view, sizes found by themselves"""
    M = T4(sub, kinds[0]); P = [q for k in kinds for q in near(sub, k, M)]; z = lambda k: float(near(sub, k, M)[0][2][2, 3]); ds = [d for k in kinds for d in rounds(sub, k, 'z', n if k == kinds[0] else 1, z(k))]; lo, hi = S.box(sub, kinds[0]); long = [d for d in sorted(ds, key=lambda d: d['a']-d['b']) if d['b']-d['a'] < .97*(hi[2]-lo[2])][:nl]
    a = View(P, 'front', 'Section', cut=0, dia=ds, cols=[span(sub, kinds[0], 2, 'height, all')]+[length(d['a'], d['b'], f"face of \u2300{number(d['v'])}, height", d['kind']) for d in long]); return title, [(sub, k) for k in kinds], [a, View(P, second[0], second[1])], note
def ports():
    v, f = S.mesh('block', 'cylinder_liner'); m = Manifold(Mesh(np.ascontiguousarray(v, np.float32), np.ascontiguousarray(f, np.uint32))); hs = [h for h in np.arange(v[:, 2].min()+20, v[:, 2].max()-20, 20) if len(m.slice(float(h)).to_polygons()) > 20]; hs = [h for h in hs if h-hs[0] < 200]; z = float(np.median(hs))          # the lowest row of openings: the ports, not the cooling bores
    t, p, (a, b), n = turned('Cylinder liner', 'block', ['cylinder_liner'], 'Air enters through the slanted ports near the lower end. Their slant gives the air its swirl; the level section shows it in the maker\'s hand.', 6); return t, p, [a, View([('block', 'cylinder_liner', np.eye(4))], 'top', 'Level section through the ports', cut=z)], n
def piston():
    P = [('piston', k, np.eye(4)) for k in ('piston_rod', 'crown_forging', 'skirt_casting')]; lo, hi = S.box('piston', 'crown_forging'); rl, rh = S.box('piston', 'piston_rod'); sk = S.box('piston', 'skirt_casting'); r = rounds('piston', 'piston_rod', 'z', 3)
    a = View(P, 'front', 'Section', cut=0, dia=r, cols=[length(rl[2], rh[2], 'piston rod, length', 'piston_rod'), length(rl[2], hi[2], 'foot of the rod to the top of the crown', 'crown_forging')])
    f = View(P, 'front', 'Crown and skirt', cut=0, clip=((-520, 520), (float(sk[0][2])-60, float(hi[2])+20)), dia=rounds('piston', 'crown_forging', 'z', 3)+rounds('piston', 'skirt_casting', 'z', 2), cols=[length(lo[2], hi[2], 'crown, height', 'crown_forging'), span('piston', 'skirt_casting', 2, 'skirt, height')], big=2.5)
    return 'Piston crown and piston rod', [('piston', k) for k in ('crown_forging', 'piston_rod', 'skirt_casting')], [a, f], 'Oil cools the crown through the bored rod. Rings and bolts are not drawn.'
def tie():
    M = S.at('frame', 'tie_rod')[0]; P = [q for k in ('tie_rod', 'tie_rod_nut', 'tie_rod_washer') for q in near('frame', k, M)]; lo, hi = S.box('frame', 'tie_rod'); d = rounds('frame', 'tie_rod', 'z', 1)[0]; v = S.mesh('frame', 'tie_rod')[0]; r = float(np.hypot(*v[v[:, 2] > hi[2]-500][:, :2].T).max()); z = max(float(q[2][2, 3]) for q in P if q[1] == 'tie_rod_nut'); n0, n1 = S.box('frame', 'tie_rod_nut'); nut = rounds('frame', 'tie_rod_nut', 'z', 3); bore = next(q for q in nut if q['what'] == 'bore'); out = next(q for q in nut if q['what'] != 'bore')
    a = View(P, 'lying', 'Whole rod', 'h', rows=[length(lo[2], hi[2], 'length, all', 'tie_rod')], big=.25)
    b = View(P, 'front', 'Upper end', cut=0, clip=((-250, 250), (float(hi[2])-760, float(hi[2])+20)), dia=[dict(d, r=round(r, 3), at=float(hi[2])-60, what='thread, over its crests', v=round(2*r, 2)), dict(d, at=float(hi[2])-690), dict(bore, at=z+45), dict(out, at=z+110)], cols=[span('frame', 'tie_rod_nut', 2, 'nut, height', z)])
    return 'Tie rod', [('frame', k) for k in ('tie_rod', 'tie_rod_nut', 'tie_rod_washer')], [a, b], 'Thirty-two of them hold block, frame and bedplate together. The thread is drawn as rings, coarser than it would be cut.'
def cam():
    k = 'pump_camshaft'; P = [('fuel', k, np.eye(4))]; lo, hi = S.box('fuel', k); v = S.mesh('fuel', k)[0]; r = np.hypot(v[:, 0], v[:, 2]); ys = np.unique(np.round(v[r > r.max()-60, 1], 1)); n = min(np.split(ys, np.flatnonzero(np.diff(ys) > 150)+1), key=lambda q: abs(q.mean())); c = float(n.mean()); i = int(np.argmax(np.where((v[:, 1] >= n.min()-1) & (v[:, 1] <= n.max()+1), r, 0)))
    w = v[(v[:, 1] >= n.min()-1) & (v[:, 1] <= n.max()+1)]
    b = View(P, 'front', 'Section through one cam', '', cut=c, cols=[length(float(w[:, 2].min()), float(w[:, 2].max()), 'this cam, height as it stands', k)], big=2.5); a = View(P, 'shaft', 'Camshaft', 'h', rows=[length(-hi[1], -lo[1], 'length, all', k), length(-n.max(), -n.min(), 'cam, width', k)], cols=[across(d) for d in rounds('fuel', k, 'y', 1)])
    return 'Camshaft of the fuel pumps', [('fuel', k)], [a, b], f'Its cams lift the plungers of the fuel pumps. The cam that is cut reaches {number(float(r[i]))} from the centre at its highest. A true sheet would give the profile as a table of lift against angle; that table is not made yet.'
SHEETS = [('crankshaft-throw', throw), ('main-bearing', bearing), ('connecting-rod', rod), ('crosshead', crosshead), ('piston', piston), ('cylinder-liner', ports), ('cylinder-cover', lambda: turned('Cylinder cover', 'cover', ['cylinder_cover'], 'The exhaust valve closes the hole in the middle; the smaller pockets take injectors, starting valve and relief valve.', 6)),
    ('exhaust-valve', lambda: turned('Exhaust valve spindle and seat', 'valve', ['valve_spindle', 'stem_chrome_layer', 'seat_ring'], 'Shown closed on its seat ring.', 4, 2, ('top', 'View'))), ('tie-rod', tie), ('fuel-cam', cam)]
def know(sub, kind): return next((r for r in json.load(open(f'{ROOT}/dense/know/{sub}.json')) if any(fnmatch.fnmatchcase(kind, k) for k in r.get('kinds', []))), {})
def arrange(vs):
    """largest common scale at which the views stand side by side or one above the other"""
    for s in (1, 2, 2.5, 4, 5, 7.5, 10, 12.5, 15, 20, 25, 30, 40, 50):
        size = [((v.hi[0]-v.lo[0])*v.big/s+sum(room(v)[:2]), (v.hi[1]-v.lo[1])*v.big/s+sum(room(v)[2:])) for v in vs]; a, b = zip(*size)
        if sum(a)+10*(len(vs)-1) <= ZONE[2] and max(b) <= ZONE[3]: return s, size, True
        if max(a) <= ZONE[2] and sum(b)+10*(len(vs)-1) <= ZONE[3]: return s, size, False
    raise SystemExit('draw: the views do not fit the sheet')
def sheet(no, slug, make):
    title, parts, vs, note = make(); s, size, level = arrange(vs); sh = Sheet(); X0, Y0, w, h = ZONE; keys = {}; table = []
    def key(d):
        q = (d['kind'], d['what'], d['v'], d['dia'])
        if q not in keys: keys[q] = chr(65+len(keys)); table.append((keys[q], d))
        return keys[q]
    x = X0+(w-sum(a for a, b in size)-10*(len(vs)-1))/2 if level else X0; y = Y0 if level else Y0+(h-sum(b for a, b in size)-10*(len(vs)-1))/2
    for v, (a, b) in zip(vs, size): place(sh, v, x if level else X0+(w-a)/2, Y0+(h-b)/2 if level else y, v.big/s, key); x += a+10; y += b+10
    sh.line((COL-4, 10), (COL-4, H-10), .35); mark = [len(q) for q in (sh.o, sh.late, sh.boxes, sh.clash)]
    for g in (1.4, 1.3, 1.2, 1.1, 1.):                                               # the words as large as the column allows
        del sh.o[mark[0]:], sh.late[mark[1]:], sh.boxes[mark[2]:], sh.clash[mark[3]:]; y = 20; sh.text(COL, y, 'Sizes', 4.2*g, bold=True); y += 5*g; sh.text(COL, y, 'mm, measured on the solid. Fits: hole minus shaft, minus = grip', 2.6*g); y += 5.5*g
        for k, d in table:
            ft = fitof(d['kind'], d['v']) if d['dia'] else []; sh.text(COL, y, k, 3*g, bold=True); sh.text(COL+6*g, y, ('\u2300' if d['dia'] else '')+number(d['v']), 3*g, bold=True); sh.text(COL+27*g, y, f"{d['kind'].replace('_', ' ')}: {d['what']}", 2.5*g)
            if ft: ls = [t for q, w, c in ft for t in (f"{w}: {q['smallest']:g} to {q['largest']:g} wanted, {c:g} drawn"+('' if q_in(q, c) else ', OUTSIDE'), f"range {q['origin'].split(':')[0].split(',')[0].split(' in words')[0].split(' low end')[0]}; surface Ra 0.8, assumed")]
            else: ls = [f"+/- {GEN(d['v']):.2f} and surface Ra 6.3, both assumed"]
            for t in ls: y += 3.3*g; sh.text(COL+27*g, y, t, 2.3*g, c='#a00000' if 'OUTSIDE' in t else '#444')
            y += 4.6*g
        y += 1.5*g; sh.text(COL, y, 'Parts', 4.2*g, bold=True); y += 5*g; info = []
        for sub, k in parts:
            i = next(q for q in S.sub(sub)['m'] if q['name'] == k); word, rho = PARTS.MAT.get(i['material'], (i['material'], 7.85)); kg = PARTS.given(i.get('note', '')) or S.volume(sub, k)*rho/1e6; z = know(sub, k).get('size') or {}; info.append(dict(part=f'{sub}.{k}', material=word, mass_kg=round(kg, 1), pieces=len(S.at(sub, k))))
            sh.text(COL, y, f"{k.replace('_', ' ')}: {word}, {number(round(kg, 1 if kg < 100 else 0))} kg", 2.6*g, bold=True); y += 3.4*g; ls = textwrap.wrap(f"Origin of size: {z.get('how', 'not stated')}. {z.get('from', '')}", int(122/g))
            if len(ls) > 4: ls = ls[:4]; ls[3] = ls[3][:int(95/g)]+' ... (dense/know)'
            for t in ls: sh.text(COL, y, t, 2.2*g, c='#333'); y += 2.9*g
            y += 1.8*g
        for t in textwrap.wrap(note, int(105/g)): y += 3.2*g; sh.text(COL, y, t, 2.5*g)
        if y <= 352 and not sh.clash[mark[3]:]: break
    if y > 352: sh.clash.append(('words run into the title block', f'{y:.0f}'))
    t0 = 356; sh.o.append(f'<rect x="{COL-4}" y="{t0}" width="{W-10-COL+4}" height="{H-10-t0}" stroke-width=".5"/>'); sh.line((COL-4, t0+13), (W-10, t0+13), .25); sh.line((COL-4, t0+27), (W-10, t0+27), .25); st = S.stamps(); u = sorted({q for q, _ in parts}); sh.clash += [('fits.json is older than the solid, run tolerances/fits.py first', q) for q in u if FITS['solids'].get(q, {}).get('sha256') != st[q]['sha256']]
    sh.text(COL, t0+9, title, 5.2, bold=True); sh.text(COL, t0+19, 'STUDY, NOT FOR MANUFACTURE', 4.2, bold=True, c='#a00000'); sh.text(COL, t0+24.5, 'Nothing built. Drawn and computed only; not a maker\'s drawing.', 2.9); sh.text(W-14, t0+19, f'Sheet {no} of {len(SHEETS)}', 3.2, 'end'); sh.text(COL, t0+32, 'Wärtsilä RT-flex96C, 14 cylinders, digital study', 2.9); sh.text(COL, t0+36.5, 'True hand: exhaust side on the right seen from the driving end.', 2.6)
    for i, q in enumerate(u): sh.text(COL, t0+41+3.8*i, f"Solid {q}: built {st[q]['built'][:16]}, sha256 {st[q]['sha256']}", 2.6)
    hatch = ''.join(f'<pattern id="h{i}" width="{p}" height="{p}" patternUnits="userSpaceOnUse" patternTransform="rotate({a})"><path d="M0 0V{p}" stroke="#555" stroke-width=".2"/></pattern>' for i, (a, p) in enumerate(((45, 2.4), (-45, 2.4), (45, 1.5), (-45, 1.5), (30, 2), (-30, 2))))
    name = f'{no:02d}-{slug}.svg'; open(f'{HERE}/{name}', 'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}mm" height="{H}mm" viewBox="0 0 {W} {H}" font-family="DejaVu Sans, Arial, sans-serif" fill="none" stroke="#000" stroke-linecap="round" stroke-linejoin="round"><title>{html.escape(title)}: study, not for manufacture, nothing built</title><defs>{hatch}</defs><rect width="{W}" height="{H}" fill="#fff" stroke="none"/><rect x="10" y="10" width="{W-20}" height="{H-20}" stroke-width=".5"/>'+'\n'.join(sh.o+sh.late)+'</svg>\n')
    return dict(sheet=name, title=title, scale=f'1:{number(s)}', sizes=[dict(key=k, part=d['kind'], what=d['what'], mm=d['v']) for k, d in table], parts=info, solids={q: st[q] for q in u}), sh.clash
if __name__ == '__main__':
    want = sys.argv[1:]; bad = 0; p = HERE+'/index.json'; idx = {q['sheet']: q for q in json.load(open(p))['sheets']} if os.path.exists(p) else {}
    for i, (slug, make) in enumerate(SHEETS, 1):
        if want and slug not in want: continue
        d, clash = sheet(i, slug, make); idx[d['sheet']] = d; bad += bool(clash); print(d['sheet'], d['scale'], f"{os.path.getsize(HERE+'/'+d['sheet'])//1024} kB", 'WRONG: '+str(clash[:4]) if clash else 'clear', flush=True)
        json.dump(dict(made_by='drawings/draw.py', status='study, not for manufacture, nothing built', sheets=[idx[k] for k in sorted(idx)]), open(p, 'w'), indent=1, ensure_ascii=False)
    sys.exit(bool(bad))
