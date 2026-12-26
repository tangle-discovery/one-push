"""The whole engine as one instanced GLB for the record: out/engine_dense.glb.   . ~/shop/env.sh; python dense/export.py [--subs a,b] [--mb 55] [--folder dir] [--out file.glb]
One mesh per kind, one node per piece (extras.cyl = cylinder), grouped by subsystem; metres, Y up as glTF wants it. Positions are 16-bit (KHR_mesh_quantization: a step of size/65535, under 0.4 mm on the longest pipe), no normals (viewers then shade flat).
If it would be larger than --mb, kinds are simplified, the ones with the most triangles first, with a growing tolerance (0.2 to 3 mm); the closed form is kept. What was done stands in asset.extras."""
import sys, os, re, json, math, struct, argparse, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from check import manifold, HERE
from layout import SUBS
import real
def quat(R):
    K = np.array([[R[0, 0]-R[1, 1]-R[2, 2], 0, 0, 0], [R[0, 1]+R[1, 0], R[1, 1]-R[0, 0]-R[2, 2], 0, 0], [R[0, 2]+R[2, 0], R[1, 2]+R[2, 1], R[2, 2]-R[0, 0]-R[1, 1], 0], [R[2, 1]-R[1, 2], R[0, 2]-R[2, 0], R[1, 0]-R[0, 1], R[0, 0]+R[1, 1]+R[2, 2]]])/3; w, V = np.linalg.eigh(K); return V[:, -1]
def main():
    p = argparse.ArgumentParser(); p.add_argument('--subs'); p.add_argument('--mb', type=float, default=55); p.add_argument('--folder', default=HERE+'/out'); p.add_argument('--out', default=HERE+'/out/engine_dense.glb'); a = p.parse_args(); t0 = time.time()
    COL = eval(re.search(r'^COL = (dict\(.*\))$', open(HERE+'/bl.py').read(), re.M).group(1)); D = []; done = []
    for s in a.subs.split(',') if a.subs else SUBS:
        f = f'{a.folder}/{s}.npz'
        if not os.path.exists(f): print('missing', s); continue
        d = real.load(s, a.folder); D.append((s, [(q['name'], q['material'], d[f'v{i}'], d[f'f{i}']) for i, q in enumerate(json.loads(str(d['meta'])))], d['part'], d['T'].astype(float), d['cyl']))
    size = lambda v, f: len(v)*8+len(f)*3*(2 if len(v) < 65535 else 4)
    nodes_mb = sum(len(q[2]) for q in D)*135/1e6; total = lambda: nodes_mb+sum(size(v, f) for q in D for _, _, v, f in q[1])/1e6; tol = .2; first = total()
    while total() > a.mb and tol < 3.1:
        big = sorted(((len(k[3]), i, j) for i, q in enumerate(D) for j, k in enumerate(q[1]) if len(k[3]) > 400), reverse=True)
        for n, i, j in big:
            if total() <= a.mb: break
            s, m, v, f = D[i][1][j]; r = manifold(np.ascontiguousarray(v, np.float32), np.ascontiguousarray(f, np.uint32))
            if r is None: continue
            g = r.simplify(min(tol, float((v.max(0)-v.min(0)).max())/150)).to_mesh(); V, F = np.asarray(g.vert_properties)[:, :3], np.asarray(g.tri_verts)
            if 0 < len(F) < n: D[i][1][j] = (s, m, V, F)
        done.append(f'simplified to {tol:.1f} mm: {total():.1f} MB'); tol *= 1.8
    mats = sorted({k[1] for q in D for k in q[1]}); buf = []; at = 0; views, acc, meshes, nodes, groups = [], [], [], [], []
    def push(b, target, stride=None):
        nonlocal at; v = dict(buffer=0, byteOffset=at, byteLength=len(b), target=target); v.update(byteStride=stride) if stride else None; views.append(v); buf.append(b+b'\0'*(-len(b) % 4)); at += len(buf[-1]); return len(views)-1
    for s, K, P, T, C in D:
        kids = []; base = len(meshes); Q = []
        for name, m, v, f in K:
            lo = v.min(0).astype(float); e = float((v.max(0)-lo).max()) or 1.; q = np.zeros((len(v), 4), np.uint16); q[:, :3] = np.round((v-lo)/e*65535); f = f[:, :]; big = len(v) >= 65535
            pv = push(q.tobytes(), 34962, 8); iv = push(f.astype(np.uint32 if big else np.uint16).tobytes(), 34963); acc.append(dict(bufferView=pv, componentType=5123, count=len(v), type='VEC3', min=[int(x) for x in q[:, :3].min(0)], max=[int(x) for x in q[:, :3].max(0)])); acc.append(dict(bufferView=iv, componentType=5125 if big else 5123, count=len(f)*3, type='SCALAR'))
            meshes.append(dict(name=f'{s}.{name}', primitives=[dict(attributes=dict(POSITION=len(acc)-2), indices=len(acc)-1, material=mats.index(m))])); Q.append((lo, e/65535))
        for i, t, c in zip(P, T, C):
            lo, e = Q[i]; R = t[:3, :3]; o = R@lo+t[:3, 3]; n = dict(mesh=base+int(i), translation=[round(float(x), 2) for x in o])
            if np.linalg.det(R) > 0 and abs(R@R.T-np.eye(3)).max() < 1e-3:
                q = quat(R); n['scale'] = [float(f'{e:.7g}')]*3
                if abs(q[3]) < .999999: n['rotation'] = [round(float(x), 6) for x in q]
            else: W = np.eye(4); W[:3, :3] = R*e; W[:3, 3] = o; n = dict(mesh=n['mesh'], matrix=[float(f'{x:.7g}') for x in W.T.ravel()])
            if c: n['extras'] = dict(cyl=int(c))
            nodes.append(n); kids.append(len(nodes)-1)
        nodes.append(dict(name=s, children=kids)); groups.append(len(nodes)-1)
    nodes.append(dict(name='engine_dense', children=groups, scale=[.001]*3, rotation=[-math.sqrt(.5), 0, 0, math.sqrt(.5)]))
    J = dict(asset=dict(version='2.0', generator='dense/export.py', extras=dict(pieces=sum(len(q[2]) for q in D), kinds=len(meshes), note='; '.join(done) or 'not simplified')), extensionsUsed=['KHR_mesh_quantization'], extensionsRequired=['KHR_mesh_quantization'], scene=0, scenes=[dict(nodes=[len(nodes)-1])], nodes=nodes, meshes=meshes, accessors=acc, bufferViews=views, buffers=[dict(byteLength=at)],
        materials=[dict(name=m, doubleSided=True, pbrMetallicRoughness=dict(baseColorFactor=[*COL.get(m, (.5, .5, .5, .5, 0))[:3], 1], roughnessFactor=COL.get(m, (.5,)*5)[3], metallicFactor=COL.get(m, (0,)*5)[4])) for m in mats])
    j = json.dumps(J, separators=(',', ':')).encode(); j += b' '*(-len(j) % 4); b = b''.join(buf); os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with open(a.out+'.tmp', 'wb') as h: h.write(struct.pack('<4sII', b'glTF', 2, 28+len(j)+len(b))+struct.pack('<I4s', len(j), b'JSON')+j+struct.pack('<I4s', len(b), b'BIN\0')+b)
    os.replace(a.out+'.tmp', a.out); print(f'{a.out}: {J["asset"]["extras"]}, {os.path.getsize(a.out)/1e6:.1f} MB (json {len(j)/1e6:.1f}; before simplifying {first:.0f}), {time.time()-t0:.1f} s')
if __name__ == '__main__': main()
