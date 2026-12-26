"""THE MAKER'S FRAME. Everything that leaves the workshop (pictures, page, STEP, drawings, films) passes through here, nothing else converts.
The builders' frame (layout.py) counts Y from the free end with +X to the exhaust side and Z up: that is the mirror image of the real engine, whose exhaust side is on the RIGHT seen from the driving end
(RTA96C Marine Installation Manual p. B-4, Fig. B2; RT-flex96C-B Marine Installation Manual part 2, p. 18-27). The true frame counts Y from cylinder 1 at the DRIVING end towards the free end: x = x, y = CYL[13]-y, z = z.
A mirror and a change of handedness at once: distances, contacts, clearances and the order of assembly are the same in both frames; what differs is which side is which, the hand of screws, and writing.
Writing is therefore drawn reversed in the workshop, by kit.reads(outline), and reads right here.
    from real import load, point, turn            load('piston') -> the dictionary of out/piston.npz in the true frame, same format, all matrices proper rotations
    python dense/real.py                          the test"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from layout import CYL
HERE = os.path.dirname(os.path.abspath(__file__)); L = np.diag((1., -1., 1., 1.)); W = L.copy(); W[1, 3] = CYL[13]
def point(p): p = np.asarray(p, float); return p*(1, -1, 1)+(0, CYL[13], 0)
def direction(d): return np.asarray(d, float)*(1, -1, 1)
def turn(T): """placement matrices, one or many"""; return W@np.asarray(T, float)@L
def convert(d):
    d = dict(d); n = sum(k[0] == 'v' and k[1:].isdigit() for k in d)
    for i in range(n): d[f'v{i}'] = d[f'v{i}']*np.array((1, -1, 1), np.float32); d[f'f{i}'] = d[f'f{i}'][:, ::-1].copy()
    d['T'] = turn(d['T']).astype(np.float32); return d                    # cyl stays the POSITION from the free end; people read layout.NO(cyl-1)
def load(name, folder=None): return convert(np.load(f'{folder or HERE+"/out"}/{name}.npz'))
if __name__ == '__main__':
    import layout as Q, math
    a = np.load(HERE+'/out/shaft.npz'); b = load('shaft'); i = int(a['part'][0]); v = a[f'v{i}']@a['T'][0][:3, :3].T+a['T'][0][:3, 3]; w = b[f'v{i}']@b['T'][0][:3, :3].T+b['T'][0][:3, 3]
    vol = lambda v, f: (v[f[:, 0]]*np.cross(v[f[:, 1]], v[f[:, 2]])).sum()/6
    from_drive = lambda x, y: x                                           # seen from the driving end one looks along +y of the true frame, z up: right is +x
    p0, p1 = [np.array((Q.TURN*Q.R*math.sin(t), 0, Q.R*math.cos(t))) for t in (0, .1)]
    bad = 0
    for t, ok in (('the same points', np.abs(point(v)-w).max() < .05), ('solids stay solids, not inside out', vol(a[f'v{i}'].astype(float), a[f'f{i}'])*vol(b[f'v{i}'].astype(float), b[f'f{i}']) > 0), ('no matrix mirrors', abs(np.linalg.det(b['T'][:, :3, :3].astype(float))-np.sign(np.linalg.det(a['T'][:, :3, :3].astype(float)))).max() < 1e-3),
                  ('exhaust on the right seen from the driving end', from_drive(*point((1000, 0, 0))[:2]) > 0 and point((0, CYL[13], 0))[1] == 0), ('clockwise seen from the driving end: after top centre the crank goes right', point(p1)[0] > point(p0)[0])): print('ok   ' if ok else 'WRONG', t); bad += not ok
    sys.exit(bad > 0)
