"""The tracks a hand-led cutter leaves on the flanks and rims of the crank webs, worked out stroke by stroke, not drawn as colour.
Our own rule, made after looking at the maker's photographs of such webs: a web is cleaned in patches; in each patch the strokes, 15 to 38 mm wide, run side by side along arcs round a point near or far, each a shallow trough with its own tilt, the bites of the cutter inside, and it ends where the hand lifted, a little sooner or later than its neighbour. A later patch cuts away what was there before.
sheet(seed) -> slopes across x and z, and the direction of the stroke (as cos and sin of twice its angle), one value a STEP millimetres. atlas() lays 8 different webs side by side; materials.py picks one for every web and every side of it by its number, so no two that are seen together look alike."""
import numpy as np
W, H, STEP, NX, NZ = 2100, 2900, 1.0, 4, 2                             # a sheet in mm, one value every mm, sheets across and up
O, P = (0., -434.), (0., 816.)                                          # journal and pin as they lie on a web
def _noise(rng, shape, cell):
    """smooth noise about 0, spread about 1, with bumps some `cell` values wide"""
    h, w = shape; g = rng.standard_normal((int(h/cell)+4, int(w/cell)+4)).astype(np.float32); y, x = np.arange(h, dtype=np.float32)/cell, np.arange(w, dtype=np.float32)/cell; i, j = y.astype(int), x.astype(int); f = lambda t: t*t*(3-2*t); a, b = f(y-i)[:, None], f(x-j)[None]
    r = lambda k: g[k][:, j]*(1-b)+g[k][:, j+1]*b
    return (r(i)*(1-a)+r(i+1)*a)*1.4
def _soft(a, r):
    """three running means one after the other, near enough a bell curve r wide"""
    for ax in (0, 1):
        for _ in range(3): b = np.moveaxis(a, ax, 0); c = np.cumsum(np.concatenate([np.repeat(b[:1], r, 0), b, np.repeat(b[-1:], r, 0)]), 0, dtype=np.float64); c = np.concatenate([np.zeros_like(c[:1]), c]); a = np.moveaxis(((c[2*r:]-c[:-2*r])/(2*r))[:b.shape[0]].astype(np.float32), 0, ax)
    return a
def _line(rng, n=4096): return rng.standard_normal(n).astype(np.float32)
def sheet(seed):
    rng = np.random.default_rng(seed); w, h = int(W/STEP), int(H/STEP); x = (np.arange(w, dtype=np.float32)+.5)*STEP-W/2; z = ((np.arange(h, dtype=np.float32)+.5)*STEP-H/2)[:, None]; x = x[None]
    hgt = np.zeros((h, w), np.float32); ang = np.zeros((h, w), np.float32)
    n = int(rng.integers(8, 12))
    X, Z, HG, C2, S2, w0, h0 = x, z, hgt, ang, ang.copy(), w, h
    for k in range(n):
        c = np.array((rng.uniform(-950, 950), rng.uniform(-1350, 1350))) if k > 1 else np.zeros(2); size = rng.uniform(380, 800) if k > 1 else 9e3
        i0, i1, j0, j1 = [int(np.clip(v, 0, m)) for v, m in ((c[0]+W/2-size*1.5-200, w0), (c[0]+W/2+size*1.5+200, w0), (c[1]+H/2-size*1.5-200, h0), (c[1]+H/2+size*1.5+200, h0))]; x, z, hgt, c2, s2 = X[:, i0:i1], Z[j0:j1], *[g[j0:j1, i0:i1] for g in (HG, C2, S2)]; w, h = i1-i0, j1-j0      # only where the patch lies
        how = rng.random() if k else .1                                              # round the journal, round the pin, or round a far point: nearly straight
        if how < .38: q = np.array(O)
        elif how < .55: q = np.array(P)
        else: a = np.arctan2(*(np.array(O)-c)[::-1])+rng.normal(0, .22); q = c+rng.uniform(700, 2600)*np.array((np.cos(a), np.sin(a)))     # mostly along the same sweep round the journal, now and then across it
        q = q+rng.normal(0, 90, 2); dx, dz = x-q[0], z-q[1]; r = np.sqrt(dx*dx+dz*dz); th = np.arctan2(dz, dx); wide = rng.uniform(15, 38); mean = float(np.hypot(*(c-q)))+200; along = th*np.minimum(r, mean*1.6)
        wander = _noise(rng, (h, w), 620)*22+_noise(rng, (h, w), 150)*2.5; t = (r+wander)/wide; i = np.floor(t); d = t-i-.5; i = i.astype(np.int32) & 4095
        # the patch: a blob with a ragged edge, each stroke let go at its own moment
        rr = np.sqrt((x-c[0])**2+(z-c[1])**2)+_noise(rng, (h, w), 180)*size*.16; late = _line(rng)[i]*70; soft = np.clip((size-late-rr)/(210+120*np.abs(_line(rng)[i])), 0, 1); soft = soft*soft*(3-2*soft); on = soft > 0
        tilt = _line(rng)[i]*.062*(1+.6*np.sin(along/260+_line(rng)[i]*3)); deep = .65+.45*np.abs(_line(rng)[i]); y = 4*d*d*(1-.35*4*d*d)*deep*wide/72+tilt*d*wide
        feed = rng.uniform(7, 12); s = (along+_line(rng)[i]*20)/feed+6*d*d; y += -.075*(.35+.65*np.clip(.5+_noise(rng, (h, w), 130)*.6, 0, 1))*np.abs(np.sin(np.pi*s))
        fine = _line(rng, 65536); f = (r+wander*.98)/2.2; j = np.floor(f).astype(np.int64); u = f-j; j = j & 65535; y += .012*(fine[j]*(1-u)+fine[(j+1) & 65535]*u)
        y += _noise(rng, (h, w), 95)*.42+_noise(rng, (h, w), 38)*.055     # the hand presses, lets go
        f = soft[on]; hgt[on] = hgt[on]*(1-f)+y[on]*f; c2[on] = c2[on]*(1-f)-np.cos(2*th[on])*f; s2[on] = s2[on]*(1-f)-np.sin(2*th[on])*f
    C2, S2 = _soft(C2, 45), _soft(S2, 45)                                      # the light turns with the hand, not from one stroke to the next
    gz, gx = np.gradient(HG, STEP); lim = .20
    return np.stack([lim*np.tanh(gx/lim), lim*np.tanh(gz/lim), C2, S2], -1).astype(np.float32)
def atlas(seed=96):
    a = np.zeros((NZ*int(H/STEP), NX*int(W/STEP), 4), np.float32); h, w = int(H/STEP), int(W/STEP)
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(NX*NZ) as ex:
        for k, q in enumerate(ex.map(sheet, [seed*100+k for k in range(NX*NZ)])): j, i = divmod(k, NX); a[j*h:(j+1)*h, i*w:(i+1)*w] = q
    return a
DIGIT = {'0': [[(.5, 1), (.12, .75), (.1, .3), (.45, 0), (.85, .25), (.88, .75), (.5, 1)]], '1': [[(.25, .72), (.55, 1), (.5, 0)]], '2': [[(.12, .75), (.45, 1), (.85, .75), (.5, .4), (.1, 0), (.9, .04)]], '3': [[(.15, .9), (.6, 1), (.8, .75), (.45, .52), (.88, .3), (.5, 0), (.1, .12)]], '4': [[(.6, 1), (.1, .35), (.92, .38)], [(.65, .62), (.6, 0)]], '5': [[(.85, 1), (.25, .97), (.18, .55), (.6, .62), (.88, .3), (.5, 0), (.1, .1)]], '6': [[(.75, 1), (.25, .6), (.15, .2), (.5, 0), (.82, .25), (.5, .48), (.2, .25)]], '7': [[(.1, .97), (.9, 1), (.4, 0)], [(.3, .5), (.75, .52)]], '8': [[(.75, .85), (.4, 1), (.2, .75), (.8, .28), (.45, 0), (.15, .25), (.78, .8)]], '9': [[(.8, .7), (.45, .5), (.15, .75), (.5, 1), (.82, .75), (.7, 0)]],
    'v': [[(.0, .45), (.3, 0), (1.1, 1.1)]], 'x': [[(.1, .9), (.9, .05)], [(.85, .95), (.12, 0)]], '-': [[(.1, .5), (.9, .52)]], '>': [[(0, .5), (1.6, .5)], [(1.2, .8), (1.65, .5), (1.2, .2)]], 'o': [[(.5, 1.1), (0, .7), (.05, .1), (.6, -.1), (1.1, .3), (1.05, .9), (.4, 1.12)]]}
def chalk(text, seed, n=512, wide=.055):
    """a few signs written by hand with chalk or a paint stick: lines that wobble, thin out and skip over the grooves. -> how much of it lies on every point, 0..1"""
    rng = np.random.default_rng(seed); g = np.zeros((n, n), np.float32); y, x = np.mgrid[0:n, 0:n].astype(np.float32)/n; size = min(.5, .84/max(1, len(text)*.72)); lean = rng.uniform(-.12, .22); q = .5-len(text)*size*.36
    for ch in text:
        for line in DIGIT.get(ch, []):
            p = np.array(line)+rng.normal(0, .035, (len(line), 2)); t = np.linspace(0, len(p)-1, 14*len(p)); w = [np.interp(t, np.arange(len(p)), p[:, k]) for k in (0, 1)]; w = [np.convolve(np.pad(a, 4, mode='edge'), np.ones(9)/9, 'valid') for a in w]; X = q+(w[0]*.62+w[1]*lean)*size; Y = .5-size/2+w[1]*size+rng.normal(0, .02)
            for a in range(len(X)-1):
                dx, dy = X[a+1]-X[a], Y[a+1]-Y[a]; k = np.clip(((x-X[a])*dx+(y-Y[a])*dy)/(dx*dx+dy*dy+1e-9), 0, 1); d = np.hypot(x-X[a]-k*dx, y-Y[a]-k*dy); g = np.maximum(g, np.clip(1.6-d/(wide*size*(.75+.2*np.sin(a*.5)))*1.3, 0, 1))
        q += size*.72
    return g*np.clip(.62+.55*_noise(rng, (n, n), 2.2)+.35*_noise(rng, (n, n), 14), 0, 1)
SIGNS = ['7', '12', '4v', 'x', '3-1', 'v', '>', '9', '11', 'o', '2-8', '5', 'v7', '6', '14', '1>']
def marks():
    """sixteen such marks, four by four"""
    return np.vstack([np.hstack([chalk(SIGNS[4*j+i], 7*j+i) for i in range(4)]) for j in range(4)]).astype(np.float32)
def kept():
    """atlas and marks, worked out once and kept in out_cut/"""
    import os; p = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out_cut', 'cutter.npz'); me = open(os.path.abspath(__file__).replace('.pyc', '.py')).read()
    if os.path.exists(p):
        z = np.load(p)
        if str(z['by']) == me: return z['atlas'], z['marks']
    a, m = atlas(), marks(); os.makedirs(os.path.dirname(p), exist_ok=True); np.savez(p, by=me, atlas=a, marks=m); return a, m
if __name__ == '__main__':                                             # python dense/cutter.py keep: worked out for the pictures; OUT.png [seed]: one sheet under a lamp, to look at while changing the rule
    import sys
    if sys.argv[1] == 'keep': kept(); print('tracks and marks ready'); sys.exit()
    from PIL import Image
    if sys.argv[1] == 'marks': Image.fromarray((255*marks()).astype(np.uint8)[::-1]).save(sys.argv[2]); sys.exit()
    a = sheet(int(sys.argv[2]) if len(sys.argv) > 2 else 9600); h, w = a.shape[:2]; X, Z = np.meshgrid(np.linspace(-1.05, 1.05, w), np.linspace(-1.45, 1.45, h)); n = np.stack([-a[..., 0], np.ones((h, w)), -a[..., 1]], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); p = np.stack([X, 0*X, Z], -1)
    un = lambda v: v/np.linalg.norm(v, axis=-1, keepdims=True); l, e = np.array((-1.4, 3.2, 1.2))-p, np.array((.9, 3.4, -.6))-p; hv = un(un(l)+un(e)); th = np.arctan2(a[..., 3], a[..., 2])/2; t = np.stack([np.cos(th), 0*th, np.sin(th)], -1); t = un(t-n*(t*n).sum(-1, keepdims=True)); b = np.cross(n, t); at, ab = .10, .36
    q = ((hv*t).sum(-1)/at)**2+((hv*b).sum(-1)/ab)**2+(hv*n).sum(-1)**2; v = 1/(np.pi*at*ab*q*q)/(l*l).sum(-1)*1.1; Image.fromarray((255*np.clip(v/(1+v*.4), 0, 1)**.45).astype(np.uint8)[::-1]).save(sys.argv[1])
