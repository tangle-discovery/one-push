"""Fields, models and controls of a case. Called by case.py; everything a run needs is written here.
Gas: three species of ideal gas with NASA polynomials: airN (air that came in during this turn), airO (air left from before), prod (stoichiometric products of marine fuel). airN and airO are the same gas with two names, so the fresh charge can be followed."""
import os, json, numpy as np
from case import w, HERE, run, OF
FOAM = os.environ.get('FOAM_ENV', os.path.expanduser('~/shop/mamba/envs/foam'))
MOL = dict(CO2=72.0, H2O=66.0, N2=395.0); AIR = dict(O2=.21, N2=.79)            # mole numbers per kg of fuel, C 0.865 H 0.133 by mass; argon counted as nitrogen
W = dict(CO2=44.01, H2O=18.015, N2=28.014, O2=31.998); AFR = 14.42
def nasa(name):
    L = open(FOAM+'/etc/thermoData/therm.dat').read().split('\n'); i = next(k for k, l in enumerate(L) if l.startswith({'N2': 'N2 REF', 'O2': 'O2 REF'}.get(name, name+' ')) and l.rstrip().endswith('1')); g = lambda l, n: [float(l[15*j:15*j+15].replace(' ', '') or 0) for j in range(n)]
    a = g(L[i+1], 5)+g(L[i+2], 5)+g(L[i+3], 4); return np.array(a[:7]), np.array(a[7:14])
def gas(mix):
    n = np.array(list(mix.values())); n = n/n.sum(); hi = sum(x*nasa(k)[0] for x, k in zip(n, mix)); lo = sum(x*nasa(k)[1] for x, k in zip(n, mix)); return sum(x*W[k] for x, k in zip(n, mix)), hi, lo
def vec(a): return '('+' '.join(f'{x:.9g}' for x in a)+')'
def table(x, y): return '('+' '.join(f'({a:.9g} {b:.7g})' for a, b in zip(x, y))+')'
def lift(th, evo, evc, dO, dC, Lm):
    y = np.clip(np.minimum((np.mod(th, 360)-evo)/dO, (evc-np.mod(th, 360))/dC), 0, 1); return Lm*y*y*(3-2*y)
def cp(t, a): return sum(a[i]*t**i for i in range(5))
def thermo(D):
    wa, ha, la = gas(AIR); wp, hp, lp = gas(MOL); sp = lambda W_, h, l: f'{{ elements {{ O 1; }} specie {{ molWeight {W_:.4f}; }} thermodynamics {{ Tlow 200; Thigh 5000; Tcommon 1000; highCpCoeffs {vec(h)}; lowCpCoeffs {vec(l)}; }} transport {{ As 1.4584e-06; Ts 110.33; }} }}'
    w(D+'/constant/thermo.gas', 'dictionary', f'airN {sp(wa, ha, la)}\nairO {sp(wa, ha, la)}\nprod {sp(wp, hp, lp)}\n'); w(D+'/constant/reactions', 'dictionary', 'elements (O); species (airN airO prod); reactions {}\n')
    w(D+'/constant/thermophysicalProperties', 'dictionary', 'thermoType { type hePsiThermo; mixture reactingMixture; transport sutherland; thermo janaf; energy sensibleEnthalpy; equationOfState perfectGas; specie specie; }\ninertSpecie prod; chemistryReader foamChemistryReader; foamChemistryFile "<constant>/reactions"; foamChemistryThermoFile "<constant>/thermo.gas"; liquids {} solids {}\n')
    w(D+'/constant/combustionProperties', 'dictionary', 'combustionModel none; active no;\n'); w(D+'/constant/chemistryProperties', 'dictionary', 'chemistryType { solver none; } chemistry off; initialChemicalTimeStep 1e-7;\n'); w(D+'/constant/radiationProperties', 'dictionary', 'radiation off; radiationModel none;\n'); w(D+'/constant/g', 'uniformDimensionedVectorField', 'dimensions [0 1 -2 0 0 0 0]; value (0 0 0);\n')
    w(D+'/constant/sprayCloudProperties', 'dictionary', 'solution { active false; } constantProperties {} subModels {} cloudFunctions {}\n'); w(D+'/constant/surfaceFilmProperties', 'dictionary', 'surfaceFilmModel none; regionName none; active false;\n')
def controls(D, t0, t1, dt, write, co, dtmax, state):
    f = lambda n, body: f'{n} {{ libs (fieldFunctionObjects); writeControl timeStep; writeInterval 1; log no; writeFields no; {body} }}\n'
    fl = lambda p: f(f'flux_{p}', f'type surfaceFieldValue; regionType patch; name {p}; operation sum; fields (phi);'); zone = lambda n, r, op, x: f(n, f'type volFieldValue; {r}; operation {op}; {x}'); cyl = 'regionType cellZone; name cylinder'; al = 'regionType all'; q = 'weightField rho; fields (airN airO prod h K);'
    sp = lambda n, p: f(n+'_species', f'type surfaceFieldValue; regionType patch; name {p}; operation weightedSum; weightField phi; fields (airN airO prod h K);')
    w(D+'/system/controlDict', 'dictionary', f'''application sprayDyMFoam; startFrom startTime; startTime {t0:.9g}; stopAt endTime; endTime {t1:.9g}; deltaT {dt:.4g}; writeControl adjustableRunTime; writeInterval {write:.12g}; purgeWrite 0; writeFormat binary; writePrecision 12; timeFormat general; timePrecision 9; runTimeModifiable yes; adjustTimeStep yes; maxCo {co}; maxDeltaT {dtmax:.4g};
libs ("./libflowEngine.so");
functions
{{
{''.join(fl(p) for p in ('portFace', 'inlet', 'outlet', 'linerSide'))}
{f('flux_seat', 'type surfaceFieldValue; regionType '+('faceZone; name seat' if state == 'open' else 'patch; name seatIn')+'; operation sum; fields (phi);')}
{zone('mass', cyl, 'volIntegrate', 'fields (rho);')}{zone('species', cyl, 'weightedVolIntegrate', q)}{zone('mean', cyl, 'volAverage', 'fields (p);')}
{zone('all', al, 'volIntegrate', 'fields (rho p);')}{zone('allSpecies', al, 'weightedVolIntegrate', q)}{zone('peak', al, 'max', 'fields (T);')}{zone('low', al, 'min', 'fields (T p);')}
{sp('out', 'outlet')}{sp('in', 'inlet')}{sp('port', 'linerSide')}
yPlus {{ libs (fieldFunctionObjects); type yPlus; writeControl writeTime; log no; }}
}}
''')
def schemes(D):
    w(D+'/system/fvSchemes', 'dictionary', '''ddtSchemes { default Euler; } gradSchemes { default Gauss linear; limited cellLimited Gauss linear 1; }
divSchemes { default none; div(phi,U) Gauss linearUpwindV limited; div(phid,p) Gauss limitedLinear 1; div(phi,K) Gauss limitedLinear 1; div(phi,k) Gauss upwind; div(phi,epsilon) Gauss upwind; div(phi,omega) Gauss upwind; div(U) Gauss linear; div(((rho*nuEff)*dev2(T(grad(U))))) Gauss linear; div(phi,Yi_h) Gauss multivariateSelection { airN limitedLinear01 1; airO limitedLinear01 1; prod limitedLinear01 1; h limitedLinear 1; }; div(meshPhi,p) Gauss limitedLinear 1; }
laplacianSchemes { default Gauss linear limited corrected 0.5; } interpolationSchemes { default linear; } snGradSchemes { default limited corrected 0.5; } wallDist { method meshWave; updateInterval 20; }\n''')
    w(D+'/system/fvSolution', 'dictionary', '''solvers
{
 "(rho|rhoFinal)" { solver diagonal; }
 "p.*" { solver PBiCGStab; preconditioner DILU; tolerance 1e-9; relTol 0.01; } "p.*Final" { solver PBiCGStab; preconditioner DILU; tolerance 1e-10; relTol 0.001; }
 "(U|k|epsilon|omega|h|airN|airO|prod|Yi).*" { solver PBiCGStab; preconditioner DILU; tolerance 1e-9; relTol 0.01; } "(U|k|epsilon|omega|h|airN|airO|prod|Yi).*Final" { solver PBiCGStab; preconditioner DILU; tolerance 1e-10; relTol 0.001; }
 "pcorr.*" { solver PBiCGStab; preconditioner DILU; tolerance 1e-6; relTol 0.01; }
}
PIMPLE { transonic yes; nOuterCorrectors 2; nCorrectors 3; nNonOrthogonalCorrectors 1; momentumPredictor yes; correctPhi no; checkMeshCourantNo no; moveMeshOuterCorrectors no; pMin 1e4; pMax 4e7; }
relaxationFactors { equations { ".*" 1; } fields { ".*" 1; } }\n''')
CON = dict(linerSide='type cyclicACMI;', portFace='type cyclicACMI;', cageTop='type cyclicAMI;', cageFace='type cyclicAMI;'); MOVING = ('crown', 'valve', 'linerWall', 'linerUp', 'coverWall', 'cageWall', 'seatIn', 'seatOut'); FIXED = ('exhWall', 'scavWall', 'portShut')
def field(D, t, name, cls, dim, val, bc, moving, fixed, n):
    """val: number, tuple, or one value per cell"""
    if isinstance(val, np.ndarray): v = f'nonuniform List<{"vector" if val.ndim > 1 else "scalar"}>\n{len(val)}\n(\n'+'\n'.join(vec(q) if val.ndim > 1 else f'{q:.12g}' for q in val)+'\n)'
    else: v = 'uniform '+(vec(val) if isinstance(val, tuple) else f'{val:.8g}')
    v0 = '(0 0 0)' if 'Vector' in cls else f'{float(np.mean(val)):.8g}'; B = {**{"crown": ""}, **{k: x+f' value uniform {v0};' for k, x in CON.items()}, **{k: moving for k in MOVING}, **{k: fixed for k in FIXED}, **bc}
    w(f'{D}/{t}/{name}', cls, f'dimensions {dim};\ninternalField {v};\nboundaryField\n{{\n'+'\n'.join(f' {k} {{ {x} }}' for k, x in B.items())+'\n}\n')
def fields(D, F, inlet, outlet, Tw, n, turb='kEpsilon', t='0'):
    """F: dict of cell arrays p, T, U, airN, airO, prod, k, epsilon"""
    z = 'type zeroGradient;'; s, v = 'volScalarField', 'volVectorField'; g = lambda *a: field(D, t, *a, n)
    g('p', s, '[1 -1 -2 0 0 0 0]', F['p'], dict(inlet=f'type uniformTotalPressure; rho rho; psi thermo:psi; gamma 1.4; p0 table {table(*inlet["p"])}; value uniform {inlet["p"][1][0]:.8g};', outlet=f'type uniformFixedValue; uniformValue table {table(*outlet["p"])}; value uniform {outlet["p"][1][0]:.8g};'), z, z)
    pio = 'type pressureInletOutletVelocity; value uniform (0 0 0);'; g('U', v, '[0 1 -1 0 0 0 0]', F['U'], dict(inlet=pio, outlet=pio), 'type movingWallVelocity; value uniform (0 0 0);', 'type noSlip;')
    io = lambda x: f'type inletOutlet; inletValue uniform {x:.8g}; value uniform {x:.8g};'; T = lambda x: f'type fixedValue; value uniform {x:.6g};' if not isinstance(x, str) else x
    g('T', s, '[0 0 0 1 0 0 0]', F['T'], dict(inlet=io(inlet['T']), outlet=io(outlet['T']), **{k: T(x) for k, x in Tw.items()}), z, z)
    for q in ('airN', 'airO', 'prod'): g(q, s, '[0 0 0 0 0 0 0]', F[q], dict(inlet=io(inlet.get(q, 0.)), outlet=io(outlet.get(q, 0.))), z, z)
    g('Ydefault', s, '[0 0 0 0 0 0 0]', 0., dict(inlet=z, outlet=z), z, z)
    kw = 'type kqRWallFunction; value uniform 1;'; ew = 'type epsilonWallFunction; value uniform 100;'; nw = 'type nutkWallFunction; value uniform 0;'; aw = 'type compressible::alphatJayatillekeWallFunction; Prt 0.85; value uniform 0;'; c0 = 'type calculated; value uniform 0;'
    g('k', s, '[0 2 -2 0 0 0 0]', F['k'], dict(inlet=io(4.), outlet=io(50.)), kw, kw); g('epsilon', s, '[0 2 -3 0 0 0 0]', F['epsilon'], dict(inlet=io(60.), outlet=io(3000.)), ew, ew); g('nut', s, '[0 2 -1 0 0 0 0]', 0., dict(inlet=c0, outlet=c0), nw, nw); g('alphat', s, '[1 -1 -1 0 0 0 0]', 0., dict(inlet=c0, outlet=c0), aw, aw)
    w(D+'/constant/turbulenceProperties', 'dictionary', f'simulationType RAS; RAS {{ RASModel {turb}; turbulence on; printCoeffs on; }}\n')
