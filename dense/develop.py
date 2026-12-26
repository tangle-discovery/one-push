"""The darkroom: linear light in, photograph out. Nothing is painted in or taken away; the same recipe over the whole frame.
  blender -b -P dense/develop.py -- JOBS.json FOLDER       every shot of JOBS.json whose NAME.exr lies in FOLDER -> NAME.jpg (and NAME.png with "png": 1)
Keys of a shot: ev (stops), clean (share of the picture that has its last grain taken out, 0..1), look (AgX contrast), bloom (light that spreads in the lens), fall (darker corners), grain (of 255), warmth, sat."""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, OpenImageIO as oiio, PyOpenColorIO as ocio, bpy
from views import VIEWS
def blur(a, s):
    """gaussian through the frequency plane, the frame's edge repeated"""
    h, w = a.shape[:2]; p = int(3*s)+1; b = np.pad(a, ((p, p), (p, p), (0, 0)), mode='edge'); fy, fx = np.fft.fftfreq(b.shape[0])[:, None], np.fft.rfftfreq(b.shape[1])[None]; g = np.exp(-2*(np.pi*s)**2*(fx**2+fy**2))
    return np.stack([np.fft.irfft2(np.fft.rfft2(b[..., i])*g, b.shape[:2]) for i in range(3)], -1)[p:p+h, p:p+w].astype(np.float32)
def read(path):
    i = oiio.ImageInput.open(path); s = i.spec(); a = i.read_image('float').reshape(s.height, s.width, s.nchannels); n = list(s.channelnames); i.close(); L = {}
    for k, c in enumerate(n): q = c.split('.'); L.setdefault(q[0] if len(q) > 1 else '', {})[q[-1]] = a[..., k]
    return {k: np.stack([v[c] for c in 'RGB'], -1) if 'R' in v else next(iter(v.values())) for k, v in L.items()}
def develop(V, src, dst):
    L = read(src); d = V.get('clean', .5); a = L['plain']*(1-d)+L['clean']*d; a = np.nan_to_num(np.maximum(a, 0)); h, w = a.shape[:2]; full = V.get('w', 1920)
    k = V.get('bloom', .035); a = a*(1-k)+k*(.6*blur(np.minimum(a, 40), full/500)+.4*blur(np.minimum(a, 40), full/90)) if k else a
    if 'crop' not in V: y, x = np.mgrid[0:h, 0:w]; r2 = (((x-w/2)/(w/2))**2+((y-h/2)/(w/2))**2); a = a*(1/(1+V.get('fall', .10)*r2)**2)[..., None]
    m = V.get('warmth', 0.); a = a*np.array((1+.10*m, 1, 1-.12*m))*2.**V.get('ev', 0)
    c = ocio.Config.CreateFromFile(os.path.join(bpy.utils.system_resource('DATAFILES'), 'colormanagement', 'config.ocio')); t = ocio.DisplayViewTransform(src='Linear Rec.709', display='sRGB', view='AgX'); look = V.get('look', 'AgX - Medium High Contrast'); vp = ocio.LegacyViewingPipeline(); vp.setDisplayViewTransform(t)
    if look: vp.setLooksOverrideEnabled(True); vp.setLooksOverride(look)
    q = a.astype(np.float32).copy(order='C'); vp.getProcessor(c, c.getCurrentContext()).getDefaultCPUProcessor().applyRGB(q); q = np.clip(q, 0, 1); s = V.get('sat', 1.); g = q@np.array((.2126, .7152, .0722), np.float32); q = np.clip(g[..., None]+(q-g[..., None])*s, 0, 1)
    G = V.get('grain', 1.6)
    if G: r = np.random.default_rng(1); n = blur(r.standard_normal((h, w, 1)).astype(np.float32).repeat(3, -1), .6)[..., :1]; n /= n.std(); q = np.clip(q+n*G/255*(.35+.65*np.sin(np.pi*g))[..., None], 0, 1)
    for p in [dst+'.jpg']+([dst+'.png'] if V.get('png') else []):
        o = oiio.ImageOutput.create(p); s = oiio.ImageSpec(w, h, 3, 'uint16' if p.endswith('png') else 'uint8'); s.attribute('Compression', 'jpeg:%d' % V.get('quality', 93)); o.open(p, s); o.write_image(q.astype(np.float32).copy(order='C')); o.close()
    print('DEVELOPED', dst, h, w, 'mean', float(g.mean().round(3)), flush=True); return float(g.mean()), float(g.std())
if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--')+1:]; J = json.load(open(a[0]))
    for j in J:
        if os.path.exists(f"{a[1]}/{j['name']}.exr"): m, d = develop({**VIEWS[j['view']], **j}, f"{a[1]}/{j['name']}.exr", f"{a[1]}/{j['name']}"); min(m, d) < .01 and print('FAILED', j['name'], 'black or empty')
