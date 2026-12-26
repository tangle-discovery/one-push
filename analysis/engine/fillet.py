"""Stress in the crankpin fillets of all fourteen throws round the turn: the stress shapes of throw_3.npz (each of twelve loads, 5280 places in the two fillets) times the loads bend.py found on each throw at each angle, plus the twist vibration of train.py.
   python analysis/engine/fillet.py      after bend.py; writes fillet.json"""
import sys, os, json, math, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); import train as T, bend as B
def mises(s): return np.sqrt(.5*((s[..., 0]-s[..., 1])**2+(s[..., 1]-s[..., 2])**2+(s[..., 2]-s[..., 0])**2)+3*(s[..., 3:]**2).sum(-1))
def principal(s): m = np.zeros(s.shape[:-1]+(3, 3)); m[..., 0, 0], m[..., 1, 1], m[..., 2, 2] = s[..., 0], s[..., 1], s[..., 2]; m[..., 0, 1] = m[..., 1, 0] = s[..., 3]; m[..., 1, 2] = m[..., 2, 1] = s[..., 4]; m[..., 0, 2] = m[..., 2, 0] = s[..., 5]; return np.linalg.eigvalsh(m)
def main():
    out = dict(made_by='analysis/engine/fillet.py', kind='computed', unit='MPa', left_out='press fit of the journals, residual and surface effects; rod pressure as a cosine over half the pin; axial vibration', loads=[]); st = {k: np.load(f'{H}/throw_{k}.npz') for k in (2, 3)}; line = T.chain()
    for ld in (100, 75, 50):
        f = f'{H}/films_{ld}.npz'
        if not os.path.exists(f): continue
        q = np.load(f); T.same_bearings(json.loads(str(q['bearings'])) if 'bearings' in q else None, f); E = T.engine(T.cycles((ld/100,))[0]); tq = T.along(E, line)[0]; per = []                     # tq[k] = torque between stations k and k+1, with vibration
        for m in ((3, 2) if ld == 100 else (3,)):
            S = st[m]['stress']; ph, al = np.degrees(st[m]['phi']), np.degrees(st[m]['arc']); rows = []
            for i in range(T.N):
                b = q['block'][:, i, :].astype(float).copy(); t_ = -T.D*tq[i+1]; assert abs(t_.mean()/b[:, 4].mean()-1) < .02, (t_.mean(), b[:, 4].mean()); b[:, 4] = t_      # torque handed on towards the propeller, now with its vibration
                a = np.arange(0, 360, 5); s = np.einsum('ta,spqak->tspqk', b[a], S.astype(float), optimize=True)/1e6
                v = mises(s); w = np.unravel_index(v.argmax(), v.shape); lo, hi = s.min(0), s.max(0); amp = mises((hi-lo)/2); x = np.unravel_index(amp.argmax(), amp.shape); one = principal(s[(slice(None),)+x]); d = one[:, 2].max()-one[:, 0].min()
                rows.append(dict(position=i+1, cylinder=T.NO[i], most_mises=round(float(v.max()), 1), at_own_angle=round(float((a[w[0]]+T.OFF[i]) % 360)), place=dict(side='driving end' if w[1] else 'free end', round_pin_deg=float(ph[w[2]]), up_the_arc_deg=round(float(al[w[3]]))), swing_mises=round(float(amp.max()), 1), most_tension=round(float(one[:, 2].max()), 1), most_squeeze=round(float(one[:, 0].min()), 1)))
            per.append(rows)
        worst = max(per[0], key=lambda r: r['swing_mises']); print(ld, '% load, worst throw:', worst, 'on the coarser mesh:' if len(per) > 1 else '', max(r['swing_mises'] for r in per[1]) if len(per) > 1 else '', max(r['most_mises'] for r in per[1]) if len(per) > 1 else ''); out['loads'].append(dict(load=ld/100, throws=per[0], coarser_mesh=dict(swing_mises=max(r['swing_mises'] for r in per[1]), most_mises=max(r['most_mises'] for r in per[1])) if len(per) > 1 else None))
    json.dump(out, open(H+'/fillet.json', 'w'), indent=1)
if __name__ == '__main__': main()
