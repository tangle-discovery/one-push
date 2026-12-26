"""Best 14-cylinder angles: error bars, unevenness and quantities that were NOT used in the fit. Writes firing14.json."""
import json, os, subprocess
import numpy as np
from scipy.optimize import least_squares
import infer_14 as Q
x = np.radians([0.0, 229.49, 130.0, 255.92, 106.41, 28.95, 332.5, 151.9, 285.16, 75.41, 210.51, 180.72, 51.76, 310.94])
f = lambda v: Q.res(np.r_[0, v]); r = least_squares(f, x[1:]); cov = np.linalg.inv(r.jac.T@r.jac); sd = np.degrees(np.sqrt(np.diag(cov))); x = np.r_[0, r.x] % (2*np.pi); a = np.degrees(x)
o = np.argsort(x); iv = np.diff(np.r_[a[o], 360])
print('chi2 %.2f, %d numbers, 13 angles' % ((r.fun**2).sum(), len(r.fun))); print('order', '-'.join(map(str, o+1))); print('angle ', np.round(a, 2).tolist()); print('+/-   ', np.round(np.r_[0, sd], 2).tolist()); print('intervals', np.round(iv, 1).tolist())
s = lambda k, w=1: abs(np.sum(w*np.exp(-1j*k*x)))
# H4 shares its phase sum with F4V, which is in the fit: it checks our slider-crank, not the angles. H3 and H5 are true hold-outs.
H = {k: Q.G[k]*v for k, v in {3: 182.8/53.2, 4: 676.0/214.4, 5: 606.9/152.1}.items()}   # maker's N_k times our lever H_k/N_k
for k in H: print(('H%d check on slider-crank' if k == 4 else 'H%d hold-out') % k + ': table %g, predicted %.0f kNm' % (Q.T[f'MLH{k}'][14], s(k)*H[k]))
for (k, w, tg, sg), q in zip(Q.C, r.fun): print('F' if w else 'M/X', k, 'target %.3f got %.3f' % (tg, tg+q*sg), end='; ')
json.dump(dict(order=(o+1).tolist(), angles_deg=np.round(a, 2).tolist(), sd_deg=np.round(np.r_[0, sd], 2).tolist(), intervals_deg=np.round(iv, 2).tolist(), chi2=float((r.fun**2).sum()), rival_chi2=794), open(Q.D+'/firing14.json', 'w'), indent=1)
