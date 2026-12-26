"""Oil films of the two bearings of the connecting rod, round the turn, between elastic steel (elastic.py): the crankpin, and the crosshead pin, which only rocks. Loads from train.py, places in the frame of the rod.
Widths and clearances are measured on the solids (solids.json: where white metal and full journal lie over each other). Crankpin: oil from the two pockets at the horns of the shell, 280 long and 80 up and down from the
split, as dense/subs/running.py draws them. Crosshead: the lower shell, nine axial grooves 16 degrees apart; the rod swings farther than that, so every place of the pin passes a groove. The grooves are 17 mm wide: one cell of 15.7 at 180 cells round, three of 7.9 at 360. `crosshead` has the oil hole of 56 mm in the
middle of the lower shell, as three cells of 16 by 58 mm side by side (2740 against 2463 mm2) held at supply pressure; `crosshead_plain` is the same without it. Not in it: the two pads of the upper half, the steel missing in hole and grooves.
   python analysis/engine/rocking.py [quick] [only-crankpin | only-crosshead]      writes rocking.json and rocking_LOAD.npz
   python analysis/engine/rocking.py join FOLDER...                                puts the results of several runs together"""
import os, sys, json, math
for k in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'): os.environ[k] = '2'       # every case is a process of its own
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); import train as T, elastic as Q
L, D = T.L, T.D; BR = T.S['bearings']; AS = dict(viscosity=.035, pin_clearance=BR['crankpin']['clearance']/1e3, pin_ring=.2, pin_supply=5e5, crosshead_clearance=BR['crosshead']['clearance']/1e3, crosshead_ring=.2, crosshead_supply=12e5)      # clearances and widths: the solids; the rest assumed
def cases(E):
    f = E['f']; b = f['lean']; c, s = np.cos(b), np.sin(b); X = lambda F: (F[:, 0]*c-F[:, 1]*s, F[:, 0]*s+F[:, 1]*c); turned = lambda F: (D*F[0], F[1])      # as train.films: across and along the rod
    p = turned(X(f['pin'])); w = f['w']; low = lambda phi, y: (np.abs((phi % 180)-90) < math.degrees(math.asin(80/(L.D_PIN/2))))[:, None]&(np.abs(y) < 140/BR['crankpin']['width'])[None, :]       # pockets at both ends of the split; the push is at phi = 180
    N = turned(X(-np.c_[f['guide'], T.BASE['mc']*(f['ac']+T.G0)+f['gas']])); R = L.D_XH/2e3
    nine = lambda phi, y: (np.abs((phi-180+8) % 16-8) < 1.05)[:, None]&(np.abs(phi-180) < 67)[:, None]&(np.abs(y) < .45)[None, :]
    hole = lambda phi, y: nine(phi, y)|(np.abs(phi-180) < 3)[:, None]&(np.abs(y) < 28/BR['crosshead']['width'])[None, :]
    out = dict(crankpin=dict(F=p, U=(w-D*f['dlean'])*L.D_PIN/2e3, R=L.D_PIN/2e3, L=BR['crankpin']['width']/1e3, c=AS['pin_clearance'], ring=AS['pin_ring'], ps=AS['pin_supply'], g=low, across=BR['crankpin'].get('across') and BR['crankpin']['across']/1e3), crosshead=dict(F=N, U=-D*f['dlean']*R, R=R, L=BR['crosshead']['width']/1e3, c=AS['crosshead_clearance'], ring=AS['crosshead_ring'], ps=AS['crosshead_supply'], g=hole)); out['crosshead_plain'] = dict(out['crosshead'], g=nine); return out
def one(q):
    """one bearing at one load on one grid"""
    c, n, ni, nj, sub = q; q = cases(T.engine(c))[n]
    r = Q.single(*q['F'], q['U'], 1/(c['rpm']*6), q['R'], q['L'], q['c'], AS['viscosity'], Q.give(q['R'], q['L'], q['ring'], ni, nj), q['ps'], q['g'], ni=ni, nj=nj, sub=sub, across=q.get('across'))
    return (c['load'], n, ni, nj, sub), dict(load=c['load'], bearing=n, grid=f'{ni} x {nj}', steps_per_degree=sub, smallest_film_um=round(float(r['film'].min()*1e6), 2), at_deg=int(r['film'].argmin()), film_in_the_middle_um=round(float(r['middle'].min()*1e6), 2), most_pressure_bar=round(float(r['peak'].max()/1e5)), most_load_kN=round(float(np.hypot(*q['F']).max()/1e3)), unsettled=int(r['bad'])), {a: r[a].astype(np.float32) for a in ('orbit', 'film', 'middle', 'row', 'round', 'edge', 'peak')}
def main():
    """every case is a process of its own; what is done is written at once, so a run that is stopped keeps it"""
    import multiprocessing as mp; quick = 'quick' in sys.argv; WHICH = [k for k in ('crankpin', 'crosshead') if 'only-'+k in sys.argv] or ['crankpin', 'crosshead']; C = {c['load']: c for c in T.cycles((1, .75, .5))}; J = []; keep = {l: {} for l in C}; out = dict(made_by='analysis/engine/rocking.py', kind='computed', solids=T.S['made_from'], bearings={k: BR[k] for k in WHICH}, assumed=AS, runs=[])
    for n, grids in (('crankpin', ((48, 6, 2), (72, 8, 2), (96, 12, 2), (72, 8, 4), (120, 16, 2))), ('crosshead_plain', ((180, 6, 2), (180, 10, 2), (180, 15, 2), (360, 6, 2), (180, 6, 4))), ('crosshead', ((180, 15, 2),))):
        if n.split('_')[0] not in WHICH: continue
        J += [(c, n, *g) for l, c in C.items() for g in (grids[:1] if quick else grids if l == 1 else grids[1:2] if n == 'crankpin' else grids if n == 'crosshead' else ())]
    J.sort(key=lambda q: -q[2]*q[3]*q[4]); done = {}; order = sorted(J, key=lambda q: (-q[0]['load'], q[1], q[4], q[2]*q[3]))
    with mp.get_context('spawn').Pool(min(len(J), int(os.environ.get('FARM_CPUS', 2))), maxtasksperchild=1) as P:
        for (l, n, ni, nj, sub), row, a in P.imap_unordered(one, J):
            print(row, flush=True); done[l, n, ni, nj, sub] = row; out['runs'] = [done[k] for k in ((q[0]['load'], *q[1:]) for q in order) if k in done]; out['missing'] = len(J)-len(done)
            if l == 1: keep[l].update({f'{n}_{ni}x{nj}x{sub}_{k}': a[k] for k in ('film', 'middle', 'row', 'round', 'edge')}); np.savez_compressed(f'{H}/rocking_{round(100*l)}.npz', **keep[l])       # the curve of every grid, to see whether they tell the same story
            if quick or l != 1 or (ni, nj, sub) in ((120, 16, 2), (180, 15, 2)): keep[l].update({f'{n}_{k}': v for k, v in a.items()}); np.savez_compressed(f"{H}/rocking_{round(100*l)}.npz", **keep[l])
            json.dump(out, open(H+'/rocking.json', 'w'), indent=1)
def join(where):
    """results of runs on the same solids into one; where a bearing is no longer the one on the solids, stop"""
    J = [json.load(open(w+'/rocking.json')) for w in where]; out = J[0]
    for q in J[1:]:
        if q['assumed'] != out['assumed']: raise SystemExit('the runs rest on different assumptions')
        if q['solids'] != out['solids']: out['solids_of_'+'_and_'.join(q['bearings'])] = q['solids']       # another build; that the bearing itself is the same is tested below
        out['runs'] += q['runs']; out['bearings'].update(q['bearings']); out['missing'] += q['missing']
    T.same_bearings(out['bearings'], 'rocking.json')
    for l in (100, 75, 50): np.savez_compressed(f'{H}/rocking_{l}.npz', **{k: v for w in where for k, v in np.load(f'{w}/rocking_{l}.npz').items()})
    json.dump(out, open(H+'/rocking.json', 'w'), indent=1); print(len(out['runs']), 'runs,', out['missing'], 'missing')
if __name__ == '__main__': join(sys.argv[2:]) if sys.argv[1:2] == ['join'] else main()
