"""Runs a case through its stages on N processors; can be stopped and started again at any time:  python3 flow/march.py RUNDIR [-n N] [--until DEG] [--minutes M]
Stages: seat shut (its faces are walls) and seat open (they are interior faces). The cells are the same, so between stages the state of every cell is handed over as it stands: no mass, momentum or energy is added or lost.
What is not handed over is the face flux (recomputed from the cells) and the turbulent viscosity (recomputed from k and epsilon)."""
import sys, os, argparse, signal, time
from case import *
import setup as S
from fields import Run, NAMES, collect
def stages(e, B):
    """(from, to, seat, largest Courant number, largest step in degrees)"""
    co = B['co']; cut = {e['th0'], e['th1']}; n = int(e['th1']//360)+1
    for j in range(n): cut |= {e[k]+360*j+d for k, d in (('seat_open', 0), ('seat_open', 25), ('seat_shut', 0))} | {356+360*j, 420+360*j}
    c = sorted(x for x in cut if e['th0'] <= x <= e['th1']); out = []
    for a, b in zip(c[:-1], c[1:]):
        if b-a < 1e-6: continue
        m = ((a+b)/2) % 360; op = e['seat_open'] < m < e['seat_shut']; early = op and m < e['seat_open']+25; out.append((a, b, 'open' if op else 'shut', min(co, B.get('co_blow', 2.5)) if early else co, .1 if (m > 356 or m < 60) else .2))
    return out
def handover(R, t, F, state, B, n):
    D = R.D; dst = D+'/constant/polyMesh'; shutil.rmtree(dst, ignore_errors=True); shutil.copytree(f'{D}/mesh/{state}/constant/polyMesh', dst); [shutil.rmtree(f'{D}/{d}') for d in os.listdir(D) if re.fullmatch(r'[0-9.]+(e[+-]?\d+)?', d)]
    S.fields(D, F, B['inlet'], B['outlet'], B['Tw'], R.J['cells'], B['turb'], f'{t:.9g}'); points(dst, R.points(R.theta(t)))
    [shutil.rmtree(f'{D}/{d}') for d in os.listdir(D) if d.startswith('processor')]
    if n > 1:
        p = parts(D, n); c = np.bincount(p, minlength=n); print('cells per processor', c.min(), int(c.mean()), c.max(), flush=True)
        with open(D+'/constant/cellDecomposition', 'w') as f: f.write(HEAD.format('labelList', 'cellDecomposition')+f'{len(p)}\n(\n'); np.savetxt(f, p, fmt='%d'); f.write(')\n')
        w(D+'/system/decomposeParDict', 'dictionary', f'numberOfSubdomains {n}; method manual; manualCoeffs {{ dataFile "cellDecomposition"; }}\n'); run(['decomposePar', '-force'], D, D+'/log.decompose')
def main():
    a = argparse.ArgumentParser(); a.add_argument('dir'); a.add_argument('-n', type=int, default=int(os.environ.get('FARM_CPUS', 2))); a.add_argument('--until', type=float, default=1e9); a.add_argument('--minutes', type=float, default=1e9); a.add_argument('--steps', type=int, default=0, help='stop after this many steps: for trials'); a.add_argument('--try', dest='trial', default='', help='process counts to try for 20 steps each on a copy, e.g. 8,16; the fewest that lose less than a fifth of the best speed are kept'); a = a.parse_args(); D = os.path.abspath(a.dir); B = json.load(open(D+'/bc.json')); T0 = time.time(); child = []
    if not a.steps: print('machine number', machine(), flush=True)
    open(D+'/pid', 'w').write(str(os.getpid())); R = Run(D); n = a.n
    if a.trial: n = trial(D, a.trial.split(','), n, min(15, .25*a.minutes/len(a.trial.split(',')))); T0 = time.time() if a.minutes > 1e8 else T0
    asked = []
    def stop(*_): asked.append(1); [c.terminate() for c in child]
    signal.signal(signal.SIGTERM, stop); shutil.copy(HERE+'/case/libflowEngine.so', D)
    z = np.load(D+'/last.npz'); t = float(z['t']); collect(D, R.J['cells'], t)             # what an interrupted stage had written
    slow = None; falls = 0
    while True:
        z = np.load(D+'/last.npz'); t = float(z['t']); th = R.theta(t); st = [s for s in stages(R.e, B) if s[1] > th+1e-4 and th < a.until-1e-4]; left = a.minutes*60-(time.time()-T0)
        if not st: print('done at', round(th, 3)); return
        if left < 120: print('time is up at', round(th, 3)); return
        s = st[0]; end = min(s[1], a.until); F = {k: z[k] for k in NAMES}
        if abs((th-R.e['seat_open']+180) % 360-180) < 1e-3 and th > R.e['th0']+90:                # the valve opens for the next turn: what new air there is outside the scavenge space is old air from here on (same gas, other name)
            q = np.ones(len(F['p']), bool); q[slice(*R.J['scavengeSpace'])] = False; F['airO'] = F['airO']+F['airN']*q; F['airN'] = F['airN']*~q
        if slow and th >= slow[0]-1e-4: slow = None
        if slow: end = min(end, slow[0]); s = (*s[:3], min(s[3], slow[1]), s[4])
        S.controls(D, t, (end-R.e['th0'])/R.om, dict(shut=4e-6, open=4e-6)[s[2]], (end-th)/np.ceil((end-th)/B['write']-1e-6)/R.om, s[3], s[4]/R.om, s[2]); handover(R, t, F, s[2], B, n)
        print(f'{th:.3f} -> {end:.3f} deg, seat {s[2]}, Co {s[3]}, {n} processors, at {time.strftime("%H:%M")}', flush=True); log = f'{D}/log.{th:.2f}'; k = 1
        while os.path.exists(log): log = f'{D}/log.{th:.2f}.{k}'; k += 1
        with open(log, 'w') as f: child[:] = [subprocess.Popen(OF+(['-n', str(n)] if n > 1 else [])+['sprayDyMFoam'], cwd=D, stdout=f, stderr=subprocess.STDOUT)]
        t1 = time.time(); c = child[0]; said = t1; seen = False; told = 0; last = None
        while c.poll() is None:
            time.sleep(2); left = a.minutes*60-(time.time()-T0)
            if time.time() > told+(60 if not told else 1800) and time.time()-t1 > 60: told = time.time(); last = crowd(D, last)
            if a.steps and int(subprocess.run(['grep', '-a', '-c', '^crank', log], capture_output=True, text=True).stdout.strip() or 0) >= a.steps: crowd(D, None); c.terminate(); c.wait(); print('STEP', pace(log)); return
            if not seen and time.time()-t1 > 20:                                     # no run without the friction correction (lib/transpose.C): look into the solver itself
                L = loaded(D); seen = bool(L)
                if L and not all(L): os.killpg(os.getpgid(c.pid), 15) if os.getpgid(c.pid) != os.getpgid(0) else c.terminate(); raise SystemExit('the solver runs without the friction correction: refused')
                if L: open(D+'/corrected.txt', 'a').write(f'{th:.3f} deg: friction correction loaded in {len(L)} of {len(L)} processes\n')
            if left < 60 and c.poll() is None and a.steps: c.terminate(); c.wait(); print('STEP', pace(log)); return            # a trial that ran out of its time
            if left < 60 and c.poll() is None:                                       # stopAt writeNow: the solver ends by itself after writing
                q = open(D+'/system/controlDict').read(); open(D+'/system/controlDict', 'w').write(q.replace('stopAt endTime', 'stopAt writeNow')); c.wait(); break
            if time.time()-said > 300: said = time.time(); print(' ', where(log), flush=True)
        print(' ', where(log), f'{(time.time()-t1)/60:.1f} min', flush=True); t2 = collect(D, R.J['cells'], t)
        if asked: print('stopped as asked; last stored state', round(R.theta(t2 or t), 3), flush=True); return
        if c.returncode or t2 is None or (left > 60 and R.theta(t2) < end-1e-3):
            # a stretch that will not go at this Courant number goes again from the last stored state with a smaller one, until two degrees past the place; written down in retries.txt
            fell = subprocess.run(['grep', '-a', '^crank', log], capture_output=True, text=True, errors='replace').stdout.split('\n'); fell = float(fell[-2].split()[1]) if len(fell) > 1 else th; falls += 1; slow = (max(fell+2, slow[0] if slow else 0), s[3]*.55)
            open(D+'/retries.txt', 'a').write(f'stopped at {fell:.2f} deg with Courant number {s[3]:.2f}; again from {R.theta(t2 or t):.2f} with {slow[1]:.2f} up to {slow[0]:.2f}\n'); print(open(D+'/retries.txt').read().split('\n')[-2], flush=True)
            if falls > 8 or slow[1] < .5: print(subprocess.run(['grep', '-a', '-B45', '-m1', 'stack trace', log], capture_output=True, text=True, errors='replace').stdout[-3500:]); raise SystemExit(f'solver stopped at {R.theta(t2 or t):.3f}, see {log}')
def solvers(D):
    """process numbers of this run's solver"""
    o = []
    for p in os.listdir('/proc'):
        try:
            if p.isdigit() and open(f'/proc/{p}/comm').read().strip() == 'sprayDyMFoam' and os.path.realpath(f'/proc/{p}/cwd').startswith(os.path.realpath(D)+os.sep) or p.isdigit() and os.path.realpath(f'/proc/{p}/cwd') == os.path.realpath(D) and open(f'/proc/{p}/comm').read().strip() == 'sprayDyMFoam': o.append(int(p))
        except OSError: pass
    return o
def crowd(D, last):
    """numbers only: may the solver's processes run where they want, are they held back, do they wait for a core? Returns the counters, so that the next call speaks of the time between"""
    rd = lambda p: open(p).read(); P = solvers(D); now = {}; cores = set()
    for p in P:
        try: x = rd(f'/proc/{p}/schedstat').split(); now[p] = (int(x[0])/1e9, int(x[1])/1e9); cores.add(re.search(r'Cpus_allowed_list:\s*(\S+)', rd(f'/proc/{p}/status'))[1])
        except (OSError, TypeError): pass
    d = [[a-b for a, b in zip(now[p], (last or {}).get(p, (0, 0)))] for p in now]; run_, wait = (sum(q[i] for q in d) for i in (0, 1)); held = 'not readable'
    try:
        g = [q.split(':')[2].strip() for q in rd('/proc/self/cgroup').split('\n') if q.startswith('0::')]; f = next(q for q in ('/sys/fs/cgroup'+(g[0] if g else '')+'/cpu.stat', '/sys/fs/cgroup/cpu.stat', '/sys/fs/cgroup/cpu/cpu.stat') if os.path.exists(q)); c = dict(q.split() for q in rd(f).strip().split('\n')); held = f"{c.get('nr_throttled', '?')} of {c.get('nr_periods', '?')} periods, {int(c.get('throttled_usec', int(c.get('throttled_time', 0))//1000))/1e6:.0f} s in all"
    except (OSError, StopIteration, ValueError, IndexError): pass
    print(f'  crowding: {len(now)} processes, may use cores {" / ".join(sorted(cores)) or "?"}; load {os.getloadavg()[0]:.0f} on {os.cpu_count()}; computing {run_:.0f} s, ready but waiting for a core {wait:.0f} s ({100*wait/max(run_+wait, 1e-9):.0f} %); held back by its limit: {held}', flush=True); return now
def pace(log):
    """seconds a step by the clock and by the processor, first five steps left out; MPICH waits by spinning, so waiting for a neighbour counts as computing"""
    q = open(log, errors='replace').read(); g = lambda k: [float(x) for x in re.findall(k+r' = ([0-9.]+) s', q)]; c, e = g('ClockTime'), g('ExecutionTime'); m = min(len(c), len(e)); k = min(5, m-2)
    return f'{(c[m-1]-c[k])/(m-1-k):.2f} s by the clock, {(e[m-1]-e[k])/(m-1-k):.2f} s of processor, {m} steps' if m > 2 else 'none'
def machine():
    """a number that tells one machine from another and says nothing about it: drawn by lot the first time a run comes there"""
    f = HERE+'/runs/.machine'; os.makedirs(HERE+'/runs', exist_ok=True)
    if not os.path.exists(f): open(f, 'w').write(str(int.from_bytes(os.urandom(2), 'big') % 900+100))
    return open(f).read().strip()
def trial(D, counts, n, minutes):
    """the same twenty steps with each number of processes, on a copy; keeps the fewest that lose less than a fifth of the best speed. '16/18' means 16 processes held to 18 of the allowed cores: shows what asking for fewer would cost, and is never kept"""
    o = {}
    for spec in counts:
        k, _, few = spec.partition('/'); k = int(k); mine = sorted(os.sched_getaffinity(0)); hold = (lambda c=mine[:int(few)]: os.sched_setaffinity(0, c)) if few else None
        T = f'{D}-try'; shutil.rmtree(T, ignore_errors=True); shutil.copytree(D, T, ignore=lambda d, names: [q for q in names if q.startswith(('processor', 'log.', 'postProcessing', 'walls_', 'frames')) or re.fullmatch(r'[0-9.]+(e[+-]?\d+)?', q)])
        q = subprocess.run([sys.executable, os.path.abspath(__file__), T, '-n', str(k), '--steps', '20', '--minutes', f'{max(minutes, 2.2):.1f}'], capture_output=True, text=True, preexec_fn=hold).stdout; print('\n'.join(l for l in q.split('\n') if 'crowding' in l), flush=True); v = re.findall(r'STEP ([0-9.]+) s', q)
        if v and not few: o[k] = float(v[-1])
        print(f'  trial: {k} processes'+(f' on {few} cores' if few else '')+f', {v[-1] if v else "no result, "+q[-300:]} s a step', flush=True); shutil.rmtree(T, ignore_errors=True)
    n = min(k for k in o if o[k] <= 1.25*min(o.values())) if o else n; open(D+'/speed.txt', 'a').write(f'{time.strftime("%H:%M")} seconds a step by number of processes: {o}, kept {n}\n'); print('  kept', n, 'processes', flush=True); return n
def loaded(D):
    """for every solver process of this run: is the friction correction in its memory?"""
    o = []
    for p in os.listdir('/proc'):
        try:
            if p.isdigit() and open(f'/proc/{p}/comm').read().strip() == 'sprayDyMFoam' and os.path.realpath(f'/proc/{p}/cwd').startswith(os.path.realpath(D)): o.append('foam-transpose' in open(f'/proc/{p}/maps').read())
        except OSError: pass
    return o
def where(log):
    q = subprocess.run(['tail', '-c', '30000', log], capture_output=True, text=True, errors='replace').stdout; g = lambda p: (re.findall(p, q) or ['?'])[-1]; N = subprocess.run(['grep', '-a', '-c', '^crank', log], capture_output=True, text=True).stdout.strip()
    return f'crank {g(r"crank ([0-9.]+)")[:8]} step {N} dt {g(r"deltaT = ([0-9.e-]+)")[:8]} Co {g(r"max: ([0-9.e-]+)")[:5]} T {g(r"T gas min/max +(.*)")} seconds {g(r"ClockTime = (.*) s")}'
if __name__ == '__main__': main()
