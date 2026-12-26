"""True cuts for the pictures. Takes away one or more corners of space, cuts every solid piece that crosses, and gives the new flat faces their own material.
  python dense/section.py NAME --away 'x<0, y<CYL[3]' [--away ...] [--subs bedplate,frame] [--whole kind,kind] [--cut kind,kind] [--split]
Every --away is one corner: everything for which ALL its conditions hold is taken away (x, y, z in layout millimetres; names from layout.py such as CYL[3], PLANES[4], TC_Y[0], Z_BED1 may be used; a slanted plane is written n(1,0,.5)<200). Several --away are added up.
Writes dense/out_cut/NAME.npz, one file with everything, in the format of kit.Sub.save; kinds are called SUBSYSTEM.kind there (load(['NAME'], ..., folder='.../out_cut'); shot.py NAME --folder .../out_cut).
--split writes dense/out_cut/NAME/SUBSYSTEM.npz instead, with the plain kind names: bl.load(names, material, move=..., folder='.../out_cut/NAME') then works like out/, for a cut and exploded view.
The new faces are kinds of their own, `KIND__cut`, placed with their piece: material cutface_red for castings, plates and painted parts, cutface_steel for forged, turned and ground ones; bronze, white metal, copper, rubber, gaskets, lagging and so on keep their own material.
Never cut, by drawing custom: bolts, studs, nuts, pins, shafts, rods, spindles, tie rods, rolling elements, instruments, handwheels (WHOLE below; --whole adds kinds or subsystems by the start of their name, --cut takes kinds out of the list). Such a piece stays when its middle is not in the corner taken away (on the plane counts as staying). Open meshes are treated the same way.
Fast: only crossing pieces are baked, and equal pieces cut in the same place once."""
import sys, os, re, json, time, argparse, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, manifold3d as m3
from collections import defaultdict
import layout; from layout import SUBS
from check import FAST, KIT, manifold, hullpts, HERE, M
WHOLE = re.compile(r'(^|_)(crankshaft|crank_?throw|throws?|crank_?webs?|crank_?pin|journals?|shafts?|rotor_shaft|piston_rod|connecting_rod|con_?rod|crosshead_pin|tie_?rods?|push_?rods?|spindles?|valve_stem|rollers?|balls?|gear_?teeth|handwheels?|keys?|plungers?|lamps?|bulbs?|springs?)(_\d+)?$'); SMALL = 60      # and everything smaller than 60 mm
RED = 'cast cast_paint paint_grey paint_green paint_cream paint_red paint_yellow paint_white steel galv cladding'.split(); STEEL = 'turned ground chrome forged stainless black_bolt zinc_bolt hot_steel'.split()
def face(mat): return 'cutface_red' if mat in RED else 'cutface_steel' if mat in STEEL else mat
def corner(text):
    """'x<0, y<CYL[3]' -> [(n, d)] meaning n.p < d"""
    out = []; env = {k: getattr(layout, k) for k in dir(layout) if k[0] != '_'}
    for c in re.split(r',(?![^(\[]*[)\]])', text):
        l, op, r = re.match(r'\s*(.+?)\s*([<>])\s*(.+)', c).groups(); n = np.array(eval(l[1:], {}, {}), float) if l[0] == 'n' else np.eye(3)['xyz'.index(l.lower())]; k = np.linalg.norm(n); d = float(eval(r, {'math': math}, env))
        out.append((n/k, d/k) if op == '<' else (-n/k, -d/k))
    return out
def cut(corners, subs=None, whole=(), uncut=(), folder=None):
    """-> {subsystem: dict(kinds=[(name, material, v, f, note)], I=[(kind index, T, cyl)])}; corners: list of lists of (n, d)"""
    R = {}; folder = folder or HERE+'/out'; stat = defaultdict(int)
    for s in subs or [q for q in SUBS if os.path.exists(f'{folder}/{q}.npz')]:
        d = np.load(f'{folder}/{s}.npz'); meta = json.loads(str(d['meta'])); P, T, C = d['part'], d['T'].astype(float), d['cyl']; K, I, idx, baked = [], [], {}, {}
        def kind(key, make):
            if key not in idx: idx[key] = len(K); K.append(make())
            return idx[key]
        for i, q in enumerate(meta):
            w = np.flatnonzero(P == i)
            if not len(w): continue
            v, f = np.ascontiguousarray(d[f'v{i}'], np.float32), np.ascontiguousarray(d[f'f{i}'], np.uint32); h = hullpts(v).astype(float); W = np.einsum('nij,kj->nki', T[w, :3, :3], h)+T[w, None, :3, 3]; mid = (h.min(0)+h.max(0))/2; Cn = np.einsum('nij,j->ni', T[w, :3, :3], mid)+T[w, :3, 3]; n = q['name']; sk = d[f'm{i}'] if f'm{i}' in d and q.get('faces') else None
            keepwhole = (FAST.search(n) or KIT.search(n) or WHOLE.search(n) or (h.max(0)-h.min(0)).max() < SMALL or any(n.startswith(x) or s == x for x in whole)) and not any(n.startswith(x) for x in uncut); solid_ = None
            own = lambda: kind((i,), lambda: (n, q['material'], v, f, q.get('note', ''), sk, q.get('faces')))
            for a, k in enumerate(w):
                todo = []; gone = False
                for cn in corners:
                    lo = [(W[a]@m).min()-e for m, e in cn]; hi = [(W[a]@m).max()-e for m, e in cn]
                    if min(-x for x in lo) <= .01: continue                         # wholly on the staying side of one plane
                    if max(hi) <= .01: gone = True; break                          # wholly in the corner
                    todo.append([(m, e) for (m, e), x in zip(cn, hi) if x > .01])
                if gone: stat['taken away'] += 1; continue
                if not todo: I.append((own(), T[k], C[k])); stat['untouched'] += 1; continue
                if not keepwhole and solid_ is None: tagged = skinned(v, f, sk) if sk is not None else None; solid_ = tagged or manifold(v, f) or False; stat['machined faces lost'] += sk is not None and not tagged
                if keepwhole or not solid_:
                    if any(all(Cn[a]@m < e-1 for m, e in cn) for cn in corners): stat['whole, taken away'] += 1; continue
                    I.append((own(), T[k], C[k])); stat['whole by custom' if keepwhole else 'whole because open'] += 1; continue
                key = (i, tuple(tuple(tuple(np.round(m@T[k][:3, :3], 5)+0.)+(round(float(e-m@T[k][:3, 3]), 1)+0.,) for m, e in cn) for cn in todo))
                if key not in baked:
                    r = solid_; ids = set(); inv = np.linalg.inv(T[k]); size = float(np.abs(W[a]-Cn[a]).max())*2+50
                    for cn in todo:
                        b = M.cube((2*size,)*3, True).translate(tuple(Cn[a]))
                        for m, e in cn: b = b.trim_by_plane(tuple(-m), float(-e))
                        b = b.transform(inv[:3, :4]).as_original(); ids.add(b.original_id()); r = r-b
                    if r.is_empty() or r.volume() < 1e-3: baked[key] = ()
                    else:
                        g = r.to_mesh(); V, F = np.asarray(g.vert_properties)[:, :3], np.asarray(g.tri_verts); ri, ro = np.asarray(g.run_index)//3, np.asarray(g.run_original_id); new = np.zeros(len(F), bool); fid = np.asarray(g.face_id) if sk is not None and tagged else None
                        for x, o in enumerate(ro): new[ri[x]:ri[x+1]] = int(o) in ids
                        out = []
                        for sel, nm, mt in ((~new, n, q['material']), (new, n+'__cut', face(q['material']))):
                            if sel.any(): u, j = np.unique(F[sel], return_inverse=True); K.append((nm, mt, V[u].astype(np.float32), j.reshape(-1, 3).astype(np.uint32), q.get('note', ''), fid[sel].astype(np.uint8) if fid is not None and sel is not new else None, q.get('faces'))); out.append(len(K)-1)
                        baked[key] = tuple(out); stat['cuts made'] += 1
                for x in baked[key]: I.append((x, T[k], C[k]))
                stat['cut'] += 1
        R[s] = dict(kinds=K, I=I)
    return R, dict(stat)
def skinned(v, f, m):
    """the closed solid with the machined-face number of every triangle carried as face_id, so that it is still known after the cut; None if this mesh needs repair first"""
    try: q = m3.Mesh(v, f, face_id=m.astype(np.uint32)); q.merge(); s = M(q); return s if s.status() == m3.Error.NoError and not s.is_empty() else None
    except Exception: return None
def write(path, K, I):
    d = {}
    for i, k in enumerate(K):
        d[f'v{i}'], d[f'f{i}'] = k[2], k[3]
        if k[5] is not None: d[f'm{i}'] = k[5]
    d['meta'] = np.array(json.dumps([dict(name=k[0], material=k[1], note=k[4], **({'faces': k[6]} if k[5] is not None else {})) for k in K])); d['part'] = np.array([i[0] for i in I], np.int32); d['T'] = np.array([i[1] for i in I], np.float32).reshape(-1, 4, 4); d['cyl'] = np.array([i[2] for i in I], np.int16)
    os.makedirs(os.path.dirname(path), exist_ok=True); np.savez(path+'.tmp.npz', **d); os.replace(path+'.tmp.npz', path)
if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('name'); p.add_argument('--away', action='append', required=True); p.add_argument('--subs'); p.add_argument('--whole', default=''); p.add_argument('--cut', default=''); p.add_argument('--split', action='store_true'); p.add_argument('--folder'); a = p.parse_args(); t0 = time.time(); sp = lambda s: [x for x in s.split(',') if x]
    R, st = cut([corner(x) for x in a.away], sp(a.subs) if a.subs else None, sp(a.whole), sp(a.cut), a.folder)
    if a.split:
        for s, r in R.items(): write(f'{HERE}/out_cut/{a.name}/{s}.npz', r['kinds'], r['I'])
    else:
        K, I = [], []
        for s, r in R.items(): I += [(i+len(K), T, c) for i, T, c in r['I']]; K += [(f'{s}.{k[0]}', *k[1:]) for k in r['kinds']]
        write(f'{HERE}/out_cut/{a.name}.npz', K, I)
    print(f'{a.name}: {sum(len(r["I"]) for r in R.values())} pieces, {st}, {time.time()-t0:.1f} s')
