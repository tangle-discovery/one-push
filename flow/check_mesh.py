"""Is the gas of a set-up engine case the gas of the engine?  python3 flow/check_mesh.py RUNDIR -> flow/result/mesh-check-MESH.json, exit 1 if not
1 areas on both sides of every joint between the moving and the fixed meshes; 2 volume of the cylinder's cells through the turn against bore, stroke, rod and the compression ratio measured on the solids (valve shut; a 48-sided bore is 0.29 % smaller than a round one); with the valve open cylinder and seat passage together may lose only the stem that comes in; 3 one connected body of gas, open only at the
named faces; 4 (after a run) mass balance is in reduce.py."""
import sys; from case import *
from mesher import volumes
from fields import Run
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
D = os.path.abspath(sys.argv[1]); R = Run(D); J = json.load(open(D+'/case.json')); G = json.load(open(HERE+'/geometry_engine.json')); e = R.e; cells = np.load(D+'/block.npz')['cells']; nc = J['cylinder'][1]; bore = J['bore_m']; A = np.pi*bore**2/4; S = 2*e['r']
Vc = A*S/(G['compression_ratio_full_stroke']-1); out = dict(cells=J['cells'], volumes=[]); bad = []
top = G['ports']['height_mm'][1]/1000
for th in (0, 90, 120, 146.6, 180, 213.4, 262, 300, 360):
    v = volumes(place(R.m, R.lift(th), down(th, e['r'], e['l'])), cells); V = float(v[:nc].sum()); X = Vc+A*down(th, e['r'], e['l']); st = G['stem_radius_mm']/1000; nl = J['lowerCage'][1]; W = float(v[:nl].sum()); W0 = float(volumes(place(R.m, R.lift(0), down(th, e['r'], e['l'])), cells)[:nl].sum())-np.pi*st**2*(R.lift(th)-R.lift(0)); d = V/X-1; w = W/W0-1; out['volumes'].append([th, round(R.lift(th)*1000, 1), round(V, 5), round(float(X), 5), round(d*100, 3), round(W, 5), round(W0, 5), round(w*100, 3)])
    print('%6.1f deg  lift %5.1f mm  cylinder cells %.5f m3  worked out %.5f m3  difference %+.3f %%  with the gas round the valve %.5f, must be %.5f: %+.3f %%  smallest cell %.2e m3' % (th, R.lift(th)*1000, V, X, d*100, W, W0, w*100, v.min()))
    if v.min() <= 0: bad.append(f'cell without volume at {th}')
    if abs(w) > .003 or (R.lift(th) < .002 and abs(d) > .006): bad.append(f'volume at {th}')
M = readmesh(D+'/mesh/open/constant/polyMesh'); P, own, nei = M['p'], np.asarray(M['o']), np.asarray(M['n']); out['patches'] = {}
def vec(f): p = P[np.asarray(f)]; q = p-p[0]; return np.cross(q[1:-1], q[2:]).sum(0)/2
for n, k, i0 in M['pat']:
    if k: v = np.array([vec(M['f'][i]) for i in range(i0, i0+k)]); out['patches'][n] = dict(faces=k, area_m2=round(float(np.linalg.norm(v, axis=1).sum()), 5)); print('%-22s %6d faces %.5f m2' % (n, k, out['patches'][n]['area_m2']))
E = coo_matrix((np.ones(len(nei)), (own[:len(nei)], nei)), (J['cells'],)*2); k, l = connected_components(E, False); out['bodies_before_joining'] = [int((l == i).sum()) for i in range(k)]; print('bodies of cells before the joints are closed:', out['bodies_before_joining'])
out['faults'] = bad; json.dump(out, open(f"{HERE}/result/mesh-check-{J['mesh']}.json", 'w'), indent=1); print('faults:', bad or 'none'); sys.exit(bool(bad))
