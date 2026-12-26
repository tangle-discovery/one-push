"""Mass lost where the moving mesh meets the fixed ones:  python3 flow/check_joints.py RUNDIR [--to DEG]
ports = air that entered the cylinder less air that left the ports; cage = what is then still missing between seat, cage and outlet. Share = largest loss / all the gas that went through that joint, both ways counted. Nothing is corrected for it."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import series, numpy as np
def joints(J, Q, to=None):
    k = Q['th'] <= (to or 1e9)+1e-6; t = Q['t'][k]; q = lambda n: Q[n][k]; cum = lambda y: series.cum(t, y); F = 0
    if J.get('fuel_kg_per_turn'): F = cum(np.interp(q('th'), J['fuel_theta'], J['fuel_rate'], left=0, right=0)*6*J['engine']['rpm'])
    port = -cum(q('m_linerSide'))-cum(q('m_portFace')); cyl = q('m')-q('m')[0]+cum(q('m_seat'))+cum(q('m_linerSide'))-F; cage = q('all')-q('all')[0]+cum(q('m_inlet'))+cum(q('m_outlet'))-F-port-cyl; o = {}
    for n, g, f in (('ports', port, 'm_linerSide'), ('cage', cage, 'm_outlet')): i = int(abs(g).argmax()); thr = float(cum(abs(q(f)))[-1]); o[n] = dict(lost_g=round(float(g[i])*1000, 2), at_deg=round(float(q('th')[i]), 1), through_kg=round(thr, 4), share_percent=round(100*abs(float(g[i]))/thr, 3) if thr > 1e-3 else None)
    return dict(from_deg=round(float(q('th')[0]), 1), to_deg=round(float(q('th')[-1]), 1), **o)
if __name__ == '__main__':
    J, Q = series.load(sys.argv[1]); print(joints(J, Q, float(sys.argv[sys.argv.index('--to')+1]) if '--to' in sys.argv else None))
