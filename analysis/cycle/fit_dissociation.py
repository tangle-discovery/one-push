"""Energy taken up by dissociation of lean diesel products: the four constants of hDiss() in model/cycle.js. Cantera GRI-3.0 equilibrium."""
import cantera as ct, numpy as np
from scipy.optimize import least_squares
g=ct.Solution('gri30.yaml')
C,H=0.865,0.133
o2=C/12.011+H/4.032; 
rows=[]
for lam in (1.0,1.1,1.3):
  n={'CO2':C/12.011,'H2O':H/2.016,'O2':o2*(lam-1),'N2':o2*lam*.7808/.2095,'AR':o2*lam*.0097/.2095}
  for p in (50e5,100e5,145e5):
    for T in range(1800,3001,100):
      g.TPX=T,p,n; h0=g.enthalpy_mass; g.equilibrate('TP'); 
      rows.append((lam,p,T,g.enthalpy_mass-h0,g['O2'].X[0],g['NO'].X[0]))
r=np.array(rows)
f=lambda c:(c[0]*1e9*np.exp(-c[1]*1e4/r[:,2])*(r[:,1]/1e7)**-c[2]*r[:,0]**-c[3]-r[:,3])/1e4
s=least_squares(f,[1,2.5,.3,.5],x_scale='jac');print(s.x,'rms kJ/kg',np.sqrt(np.mean((f(s.x)*10)**2)),r[:,3].max()/1e3)
for l in(1.0,1.1,1.3): 
  q=r[(r[:,0]==l)&(r[:,1]==1e7)&np.isin(r[:,2],[2200,2600,3000])];print(np.round(q[:,2:],5))
