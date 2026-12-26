"""Crankshaft fatigue in the manner of IACS UR M53: nominal and fillet stresses from bending and torsion, fatigue strength, acceptability factor Q >= 1.15.
The shrink fit has its own script, shrink.py. The M53 fatigue-strength formula is quoted from memory: the rule text was not opened (host blocked). Fillet stresses come from our finite elements, not the rule's charts."""
from fe import *
R = json.load(open(ROOT+'/analysis/structure/results.json')); k = peaks(0)
def T():   # torsional stress amplitude in the crankshaft and mean torque, from the live torsion model
    s = "import {P,cycle} from './analysis/torsion/load.mjs';import {torsion} from './model/dynamics.js';const c=cycle({load:1});const o={};for(const [n,a] of [['normal',{}],['cut',{cutCylinders:[5]}]]){const t=torsion(P,{cycle:c,rpmMin:101.5,rpmMax:102.5,step:.5,...a});o[n]=Math.max(...t.crankStress)}console.log(JSON.stringify(o))"
    return json.loads(subprocess.run(['node', '--input-type=module', '-e', s], cwd=ROOT, capture_output=True, text=True, check=True).stdout)
def main():
    dj, pit = P['main_journal_d'], P['cyl_pitch']; Lj, Lp = .435, .390; tw = (pit-Lj-Lp)/2; B = 2*.70
    sb = R.get('crank_calculix', R['crank_ngsolve'])[-1]; n = R['crank_ngsolve'][-1]
    lo, hi = k['radial']; dF = (hi-lo)/2; M = dF/2*(pit/2-(Lp+tw)/2); W = B*tw*tw/6; nom = M/W         # simply supported throw, web centre
    fb = sb['bend']['pin']*1e6/1e6*dF; tq = T(); Wp = math.pi*dj**3/16; ft = sb['twist']['pin']*1e6/1e6*Wp   # von Mises per N m of torque
    uts = P['crank_uts']/1e6; rf = 62; D = 990
    sdw = 1.05*(.42*uts+39.3)*(.264+1.073*D**-.2+(785-uts)/4900+196/uts*math.sqrt(1/rf))
    out = dict(radial_MN=[lo/1e6, hi/1e6], nominal_web_bending_MPa=nom/1e6, fillet_bending_MPa=fb/1e6, bending_factor=fb/nom, strength_MPa=sdw, code_gap=dict(bend=n['bend']['pin']/sb['bend']['pin']-1, twist=n['twist']['pin']/sb['twist']['pin']-1))
    for nm, ta in tq.items(): st = ft*ta; add = 10; e = math.hypot(fb/1e6+add, st/1e6); out[nm] = dict(torsion_nominal_MPa=ta/1e6, fillet_torsion_vm_MPa=st/1e6, equivalent_MPa=e, Q=sdw/e)
    print(json.dumps(out, indent=1, default=lambda v: round(float(v), 3))); save('crank_fatigue', out)
main()
