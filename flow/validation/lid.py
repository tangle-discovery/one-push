"""Does friction come out the same whichever way a box lies?  python3 flow/validation/lid.py  (a minute or two)
The packaged OpenFOAM 2412 overwrites one entry of a transposed tensor, which spoils friction in every flow with a z direction; flow/lib/foam loads a correction, flow/lib/transpose.C (fault found by another crew). This is the check for OUR solver, sprayDyMFoam with our
gas and schemes: a sliding-lid box of air (Reynolds number 100) lying in x-y, standing in x-z and in y-z, corrected and as shipped. The strongest back flow under the lid, over lid speed, must be the same six times; without the correction it is not. Writes flow/validation/lid.json"""
import sys, os, json, shutil, subprocess; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from case import *
import setup as S
from fields import field
N, UL, MU = 20, 30., .35
def one(D, a, b, shipped):
    """lid slides along axis a, stands at the end of axis b"""
    shutil.rmtree(D, ignore_errors=True); c = 3-a-b; sgn = 1 if (a, b, c) in ((0, 1, 2), (1, 2, 0), (2, 0, 1)) else -1; P = []
    for z in ((0, .1) if sgn > 0 else (.1, 0)):
        for x, y in ((0, 0), (1, 0), (1, 1), (0, 1)): q = [0, 0, 0]; q[a], q[b], q[c] = x, y, z; P.append('(%g %g %g)' % tuple(q))
    w(D+'/system/blockMeshDict', 'dictionary', f'vertices ({" ".join(P)}); blocks (hex (0 1 2 3 4 5 6 7) ({N} {N} 1) simpleGrading (1 1 1)); edges (); boundary (lid {{ type wall; faces ((3 7 6 2)); }} fixed {{ type wall; faces ((0 4 7 3)(2 6 5 1)(1 5 4 0)); }} fb {{ type empty; faces ((0 3 2 1)(4 5 6 7)); }});')
    S.thermo(D); S.schemes(D); t = open(D+'/constant/thermo.gas').read(); open(D+'/constant/thermo.gas', 'w').write(t.replace('As 1.4584e-06', f'As {MU/(300**.5/(1+110.33/300)):.6g}'))
    w(D+'/constant/dynamicMeshDict', 'dictionary', 'dynamicFvMesh staticFvMesh;\n'); w(D+'/constant/turbulenceProperties', 'dictionary', 'simulationType laminar;\n'); w(D+'/constant/fvOptions', 'dictionary', '\n'); lid = [0, 0, 0]; lid[a] = UL; z = 'type zeroGradient;'
    f = lambda n, cls, d, v, l, x: w(f'{D}/0/{n}', cls, f'dimensions {d}; internalField uniform {v}; boundaryField {{ lid {{ {l} }} fixed {{ {x} }} fb {{ type empty; }} }}\n')
    f('U', 'volVectorField', '[0 1 -1 0 0 0 0]', '(0 0 0)', f'type fixedValue; value uniform ({lid[0]} {lid[1]} {lid[2]});', 'type noSlip;'); f('p', 'volScalarField', '[1 -1 -2 0 0 0 0]', 1e5, z, z); T = 'type fixedValue; value uniform 300;'; f('T', 'volScalarField', '[0 0 0 1 0 0 0]', 300, T, T)
    for n, v in (('airN', 1), ('airO', 0), ('prod', 0), ('Ydefault', 0)): f(n, 'volScalarField', '[0 0 0 0 0 0 0]', v, z, z)
    f('alphat', 'volScalarField', '[1 -1 -1 0 0 0 0]', 0, 'type calculated; value uniform 0;', 'type calculated; value uniform 0;')
    w(D+'/system/controlDict', 'dictionary', f'application sprayDyMFoam; startFrom startTime; startTime 0; stopAt endTime; endTime .5; deltaT 1e-3; writeControl timeStep; writeInterval 500; writeFormat binary; writePrecision 10; timeFormat general; adjustTimeStep no; maxCo 5; runTimeModifiable no;\n')
    for c_, e in ((['blockMesh'], '1'), (['sprayDyMFoam'], '1' if shipped else '')):
        with open(f'{D}/log.{c_[0]}', 'w') as o: r = subprocess.run(OF+c_, cwd=D, stdout=o, stderr=subprocess.STDOUT, env=dict(os.environ, FOAM_AS_SHIPPED=e))
        if r.returncode: raise SystemExit(open(f'{D}/log.{c_[0]}').read()[-1500:])
    return float(field(D+'/0.5/U', N*N)[:, a].min()/UL)
if __name__ == '__main__':
    W = HERE+'/case/lid'; R = {f'{"as shipped" if s else "corrected"}, {n}': round(one(f'{W}/{n}{s}', a, b, s), 5) for s in (0, 1) for n, a, b in (('x-y', 0, 1), ('x-z', 0, 2), ('y-z', 1, 2))}; v = [R[k] for k in R if k[0] == 'c']
    R['corrected runs agree'] = bool(np.ptp(v) < 1e-4); json.dump(R, open(HERE+'/validation/lid.json', 'w'), indent=1); print(json.dumps(R, indent=1))
