"""The run's own records against crank angle, with its mass and energy balance:  python3 flow/series.py RUNDIR  (prints the balance; `load` is used by reduce.py)"""
import sys, os, glob, json, numpy as np
def dat(D, name):
    """one function object's record, restarts joined (later start wins)"""
    out = None
    for d in sorted(glob.glob(f'{D}/postProcessing/{name}/*'), key=lambda q: float(os.path.basename(q))):
        for f in sorted(glob.glob(d+'/*.dat')):
            L = [q.split() for q in open(f) if q[0] != '#' and q.strip()]
            if not L: continue
            n = min(len(q) for q in L); a = np.array([[float(x) for x in q[:n]] for q in L]); out = a if out is None else np.concatenate([out[out[:, 0] < a[0, 0]-1e-12][:, :min(out.shape[1], n)], a[:, :min(out.shape[1], n)]])
    return out
def wall(D):
    """heat into the gas through every wall, W: file walls_<start>.dat of the plug-in, restarts joined; a wall that is not there in a stage gives nothing"""
    F = []; names = set()
    for f in sorted(glob.glob(D+'/walls_*.dat'), key=lambda q: float(q[q.rindex('walls_')+6:-4])):
        L = open(f).read().split('\n'); h = L[0].split()[2:]; a = np.array([[float(x) for x in q.split()] for q in L[1:] if len(q.split()) == len(h)+1]).reshape(-1, len(h)+1); F.append((h, a)); names |= set(h)
    out = {}
    for n in names:
        q = [np.c_[a[:, 0], a[:, h.index(n)+1] if n in h else np.zeros(len(a))] for h, a in F if len(a)]; r = q[0]
        for x in q[1:]: r = np.concatenate([r[r[:, 0] < x[0, 0]-1e-12], x])
        out[n] = r
    return out
def enthalpy(T, Y):
    """sensible enthalpy above 298.15 K, J/kg, and gas constant of the mixture; Y: shares of air and burnt gas"""
    import setup as S
    h = 0; R = 0
    for y, mix in zip(Y, (S.AIR, S.MOL)):
        W, a, b = S.gas(mix); H = lambda t, c: sum(c[i]*t**(i+1)/(i+1) for i in range(5)); f = lambda t: np.where(t > 1000, H(t, a)+a[5]-b[5], H(t, b)); h = h+y*8314.46/W*(f(T)-H(298.15, b)); R = R+y*8314.46/W
    return h, R
def exact(D, J):
    """content of the cylinder and of everything at the stored moments, summed over the cells: needed for runs whose own record summed over volume and not over mass"""
    from fields import Run; from case import place, down, readmesh, volumes_of; from mesher import volumes; import importlib
    R = Run(D); o = D+'/exact.npz'
    if os.path.exists(o) and len(np.load(o)['t']) == len(R.times): return np.load(o)
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'validation')); M = importlib.import_module('engine_case' if J.get('fuel_kg_per_turn') else 't50_case'); vf = np.concatenate([volumes_of(readmesh(d)) for d in M.static(J['mesh'])]); C = np.load(D+'/block.npz')['cells']; nc = J['cylinder'][1]; E = dict(t=[], cyl=[], all=[])
    for t, f in R.times:
        q = {k: np.load(f)[k].astype(float) for k in ('p', 'T', 'U', 'airN', 'airO', 'prod')}; th = R.theta(t); V = np.r_[volumes(place(R.m, R.lift(th), down(th, R.e['r'], R.e['l'])), C), vf]; assert len(V) == len(q['p']), (len(V), len(q['p']))
        h, Rg = enthalpy(q['T'], (q['airN']+q['airO'], q['prod'])); m = q['p']/(Rg*q['T'])*V; z = np.stack([m*q['airN'], m*q['airO'], m*q['prod'], m*h, m*.5*(q['U']**2).sum(1), m, q['p']*V]); E['t'].append(t); E['cyl'].append(z[:, :nc].sum(1)); E['all'].append(z.sum(1))
    np.savez(o, **{k: np.array(v) for k, v in E.items()}); return np.load(o)
def load(D):
    J = json.load(open(D+'/case.json')); e = J['engine']; om = 6*e['rpm']; s = dat(D, 'species'); t = s[:, 0]; at = lambda n, c=1: np.interp(t, *(lambda a: (a[:, 0], a[:, c]))(dat(D, n)))
    q = np.radians(e['th0']+om*t); down = e['r']*(1-np.cos(q))+e['l']-np.sqrt(e['l']**2-(e['r']*np.sin(q))**2)
    R = dict(t=t, th=e['th0']+om*t, down=down, m=at('mass'), airN=s[:, 1], airO=s[:, 2], prod=s[:, 3], H=s[:, 4], K=s[:, 5], p=at('mean'), all=at('all'), all_p=at('all', 2), Tmax=at('peak'))
    for k in ('seat', 'portFace', 'inlet', 'outlet', 'linerSide'): R['m_'+k] = at('flux_'+k)
    for k in ('out', 'in', 'port'):
        a = dat(D, k+'_species'); R.update({f'{k}_{n}': np.interp(t, a[:, 0], a[:, i+1]) for i, n in enumerate(('airN', 'airO', 'prod', 'h', 'K')[:a.shape[1]-1])})
    a = dat(D, 'allSpecies'); R.update({f'all_{n}': np.interp(t, a[:, 0], a[:, i+1]) for i, n in enumerate(('airN', 'airO', 'prod', 'h', 'K')[:a.shape[1]-1])})
    if not any('weightedVolIntegrate' in L for L in open(sorted(glob.glob(D+'/postProcessing/allSpecies/*/*.dat'))[0]).read(3000).split('\n')):
        X = exact(D, J); ok = X['t'] <= t[-1]+1e-9; R['known_at'] = np.array(X['t'][ok]); g = lambda i, w: np.interp(t, X['t'][ok], X[w][ok, i]); R.update(airN=g(0, 'cyl'), airO=g(1, 'cyl'), prod=g(2, 'cyl'), H=g(3, 'cyl'), K=g(4, 'cyl'), all_airN=g(0, 'all'), all_airO=g(1, 'all'), all_prod=g(2, 'all'), all_h=g(3, 'all'), all_K=g(4, 'all')); R['stored'] = X['t'][ok]; R['m_stored'] = X['cyl'][ok, 5]
    R['wall'] = {k: np.interp(t, v[:, 0], v[:, 1]) for k, v in wall(D).items()}; return J, R
def cum(t, y): return np.r_[0, np.cumsum(y[1:]*np.diff(t))]      # the solver is implicit in time, so the flux of a step is the one at its end
if __name__ == '__main__':
    J, R = load(sys.argv[1]); t = R['t']; f = lambda k: cum(t, R[k])
    print('crank %.2f -> %.2f, %d steps' % (R['th'][0], R['th'][-1], len(t))); cyl = R['m']-R['m'][0]+f('m_seat')+f('m_linerSide'); tot = R['all']-R['all'][0]+f('m_inlet')+f('m_outlet')
    print('mass in cylinder %.4f -> %.4f kg; unaccounted cylinder %.3e kg, whole %.3e kg (fuel not taken off)' % (R['m'][0], R['m'][-1], cyl[-1], tot[-1])); print('p %.3f -> %.3f bar' % (R['p'][0]/1e5, R['p'][-1]/1e5))
    print('out by seat %.4f, in by ports %.4f, new air in cylinder %.4f' % (f('m_seat')[-1], -f('m_linerSide')[-1], R['airN'][-1])); print('wall heat now W', {k: round(float(v[-1])) for k, v in R['wall'].items()})
