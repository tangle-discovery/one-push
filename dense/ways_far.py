"""All sweeps of ways_bed.py side by side, on the shared machine:   bash dense/far.sh run ways-bed 8 'python -u dense/ways_far.py'
Result in dense/out/check of that job: w_NN.log for each part and ways_bed.txt, first the checksums of the solids. Ends with 1 when a part does."""
import os, sys, glob, hashlib, subprocess, concurrent.futures as cf
H = os.path.dirname(os.path.abspath(__file__)); O = H+'/out/check'; os.makedirs(O, exist_ok=True); [os.remove(f) for f in glob.glob(O+'/w_*.log')+glob.glob(O+'/ways_bed.txt')]
P = ['caps=17,16,15 shells=17,16,15', 'caps=14,13,12 shells=14,13,12', 'caps=11,10,9 shells=11,10,9', 'caps=8,7,6 shells=8,7,6', 'caps=5,4,3 shells=5,4,3', 'caps=2,1 shells=2,1', 'pads', 'planted hood pinion casing', 'tie', 'support=1,7', 'support=8,14']
def one(q):
    n, t = q; f = f'{O}/w_{n:02d}.log'
    with open(f, 'w') as g: x = subprocess.run([sys.executable, '-u', H+'/ways_bed.py', *t.split()], stdout=g, stderr=subprocess.STDOUT).returncode
    print(f'part {n} ({t}): exit {x}', flush=True); return n, t, x
if __name__ == '__main__':
    with cf.ThreadPoolExecutor(8) as p: R = list(p.map(one, enumerate(P, 1)))
    with open(O+'/ways_bed.txt', 'w') as g:
        for s in sorted(glob.glob(H+'/out/*.npz')): g.write(hashlib.md5(open(s, 'rb').read()).hexdigest()+'  '+os.path.basename(s)+'\n')
        for n, t, x in R: g.write(open(f'{O}/w_{n:02d}.log').read()+f'part {n} ({t}): exit {x}\n')
    print(open(O+'/ways_bed.txt').read()[-6000:]); sys.exit(int(any(x for _, _, x in R)))
