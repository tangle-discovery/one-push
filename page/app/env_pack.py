"""panorama of the room (EXR from env.py) -> env.webp: each colour c stored as sqrt(c/(1+c)).   python env_pack.py IN.exr OUT.webp"""
import sys, os, numpy as np; from PIL import Image
def paint(W=512, at=(-800, 9500, 11600)):
    """without a render: the hall as a painted box, its lamps where hall.py hangs them, the engine as a dim floor"""
    import json; at = np.array(at, float); H = W//2; v, u = np.mgrid[0:H, 0:W]; az = (u+.5)/W*2*np.pi-np.pi; el = (v+.5)/H*np.pi; d = np.stack([np.sin(az)*np.sin(el), np.cos(az)*np.sin(el), np.cos(el)], -1); lo, hi = np.array([-9200, -9600, -1860.]), np.array([12200, 31500, 14600.])
    with np.errstate(divide='ignore'): t = np.where(d > 0, (hi-at)/d, (lo-at)/d)
    k = t.argmin(-1); p = at+d*t.min(-1)[..., None]; up = d[..., 2]; rng = np.random.default_rng(3); n = rng.normal(0, 1, (H//8+1, W//8+1)); n = np.asarray(Image.fromarray(n.astype(np.float32)).resize((W, H), Image.BICUBIC))*.06
    c = np.array([.86, .81, .66])*(.72+.28*np.clip((p[..., 2:3]+2000)/14000, 0, 1)); c = np.where((k == 2)[..., None] & (up > 0)[..., None], np.array([.80, .77, .66]), c); beam = (k == 2) & (up > 0) & ((p[..., 1] % 3400 < 420) | (p[..., 0] % 5200 < 300)); c[beam] *= .55; c = c*(1+n[..., None])
    low = np.clip(-up*2.2, 0, 1)[..., None]; c = c*(1-low)+np.array([.20, .235, .20])*(1+3*n[..., None])*low; pipe = (k != 2) & (np.abs(p[..., 2] % 2300-500) < 130); c[pipe] = [.62, .63, .64]
    for q in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../dense/out/hall_lights.json'))):
        o = np.array(q['at'])-at; to = -np.array(q.get('to', -o/np.linalg.norm(o)), float); r = np.linalg.norm(o); face = max(0., float(to@(o/r))) if 'to' in q else 1; y = np.array(q.get('y', (0, 1, 0)), float); x = np.cross(y, to); w = q.get('size', [200, 200]); den = d@to; h = np.where(den > 1e-3, (o@to)/np.where(den > 1e-3, den, 1), 0)
        if o@to <= 0: continue
        e = d*h[..., None]-o; soft = r*2*np.pi/W*.8; m = np.clip((w[0]/2+soft-np.abs(e@x))/(2*soft), 0, 1)*np.clip((w[1]/2+soft-np.abs(e@y))/(2*soft), 0, 1)*(den > 1e-3); m *= min(1, w[0]/(2*soft))
        c += m[..., None]*np.array([1, .95, .86])*(60 if q.get('flood') else 34)
    return c
if sys.argv[1] == 'paint': c = paint()
else: # a small reader for what Blender writes: half floats, ZIP in blocks of 16 lines
    import struct, zlib; d = open(sys.argv[1], 'rb').read(); i = 8; h = {}
    while d[i]:
        j = d.index(b'\0', i); k = d.index(b'\0', j+1); n, = struct.unpack('<i', d[k+1:k+5]); h[d[i:j].decode()] = d[k+5:k+5+n]; i = k+5+n
    i += 1; x0, y0, x1, y1 = struct.unpack('<4i', h['dataWindow']); W, H = x1-x0+1, y1-y0+1; names = [q[-1:].decode() for q in h['channels'].split(b'\0') if q[-1:] in (b'A', b'B', b'G', b'R')]; assert h['compression'] == b'\3' and names == list('ABGR'), names
    out = np.zeros((H, 4, W), np.float16)
    for at in struct.unpack(f'<{(H+15)//16}Q', d[i:i+8*((H+15)//16)]):
        y, n = struct.unpack('<2i', d[at:at+8]); rows = min(16, H-(y-y0)); raw = d[at+8:at+8+n]
        if n < rows*W*8: q = np.frombuffer(zlib.decompress(raw), np.uint8).astype(np.int64); q[1:] -= 128; q = np.cumsum(q).astype(np.uint8); m = (len(q)+1)//2; r = np.empty_like(q); r[0::2], r[1::2] = q[:m], q[m:]; raw = r.tobytes()
        out[y-y0:y-y0+rows] = np.frombuffer(raw, '<f2').reshape(rows, 4, W)
    c = out[:, ::-1].transpose(0, 2, 1)[..., :3].astype(float)
print(c.shape, 'mean', c.mean((0, 1)), 'max', c.max()); e = np.sqrt(np.clip(c, 0, 200)/(1+np.clip(c, 0, 200))); Image.fromarray((e*255+.5).astype(np.uint8)).save(sys.argv[2], quality=88, method=6); print(os.path.getsize(sys.argv[2]), 'bytes')
