"""What the results need from every stored moment of a run, a few hundred kB each, so that a run may go on in another folder or on another machine without its raw fields:  python3 flow/digest.py RUNDIR
RUNDIR/digest/<time>.npz: the measuring sheet of the experiment, or swirl and the page's grids of the engine.
  --pack FILE    digests, then packs all records of the run with its last state into FILE
  --unpack FILE  puts them into RUNDIR (made by the same set-up) when they are further on than what is there"""
import sys, os, glob, io, shutil, tarfile, numpy as np; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), 'validation')]
from case import HERE
from fields import Run
GRIDS = ((24, 32), (14, 20)); KEEP = ('last.npz', 'case.json', 'bc.json', 'corrected.txt', 'retries.txt', 'speed.txt', 'pieces.txt')
def make(D):
    R = Run(D); os.makedirs(D+'/digest', exist_ok=True); eng = bool(R.J.get('fuel_kg_per_turn'))
    if eng: import reduce; R.prof = {k: v.copy() for k, v in np.load(HERE+'/case/engine/profile.npz').items()}
    else: import compare
    for t, f in R.times:
        o = f'{D}/digest/{t:.9f}.npz'; th = R.theta(t)
        if os.path.exists(o): continue
        if eng:
            s, sl = reduce.swirl(R, th, f); q = dict(swirl=s, slices=sl)
            for n, nz in GRIDS:
                ins, U, T, Y = reduce.grid(R, th, f, n, nz, R.J['bore_m']); q.update({f'ins{n}': ins, f'U{n}': U.astype(np.float32), f'T{n}': T.astype(np.float32), f'Y{n}': Y.astype(np.float32)})
        else: q = dict(sheet=compare.sheet(R, f, th, .083-R.e['Lmax']))
        np.savez_compressed(o+'.part.npz', **q); os.replace(o+'.part.npz', o)
    return times(D)
def times(D): return sorted((float(os.path.basename(f)[:-4]), f) for f in glob.glob(D+'/digest/*[0-9].npz'))
def pack(D, to):
    make(D); os.makedirs(os.path.dirname(to) or '.', exist_ok=True)
    with tarfile.open(to+'.part', 'w:gz', compresslevel=4) as z:
        for k in KEEP+('digest', 'postProcessing')+tuple(os.path.basename(f) for f in glob.glob(D+'/walls_*.dat')):
            if os.path.exists(f'{D}/{k}'): z.add(f'{D}/{k}', k)
    os.replace(to+'.part', to); print('packed', round(os.path.getsize(to)/1e6, 1), 'MB')
def unpack(D, frm):
    t = lambda b: float(np.load(b)['t']); R = Run(D)
    with tarfile.open(frm) as z:
        new = t(io.BytesIO(z.extractfile('last.npz').read())); here = t(D+'/last.npz')
        if new <= here+1e-9: print(f'goes on from {R.theta(here):.2f} deg as it stands here'); return
        for d in ('digest', 'postProcessing', 'frames'): shutil.rmtree(f'{D}/{d}', ignore_errors=True)
        for f in glob.glob(D+'/walls_*.dat'): os.remove(f)
        z.extractall(D, filter='data'); print(f'goes on from {R.theta(new):.2f} deg, brought along')
if __name__ == '__main__':
    D = os.path.abspath(sys.argv[1]); a = sys.argv[2:]; pack(D, a[1]) if a[:1] == ['--pack'] else unpack(D, a[1]) if a[:1] == ['--unpack'] else print(len(make(D)), 'moments')
