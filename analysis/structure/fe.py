"""Small helpers shared by the structure checks: parameters, gmsh -> CalculiX decks, reading results back."""
import json, os, subprocess, tempfile, math
import numpy as np
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '../..'))
WORK = os.environ.get('MACHINE_WORK', os.path.join(tempfile.gettempdir(), 'machine_fe')); os.makedirs(WORK, exist_ok=True)
def params(*files):
    U = dict(mm=1e-3, bar=1e5, MPa=1e6, GPa=1e9, kW=1e3, t=1e3); o = {}
    for f in files or ('engine.json', 'dynamics.json', 'structure.json'):
        p = os.path.join(ROOT, 'params', f)
        if not os.path.exists(p): continue
        for k, e in json.load(open(p)).items():
            if isinstance(e, dict) and 'value' in e: v = e['value']; o[k] = v*U.get(e.get('unit'), 1) if isinstance(v, (int, float)) and not isinstance(v, bool) else v
    return o
P = params()
def save(name, d):
    f = os.path.join(ROOT, 'analysis/structure', 'results.json'); a = json.load(open(f)) if os.path.exists(f) else {}
    a[name] = d; json.dump(a, open(f, 'w'), indent=1, default=float)
def peaks(rows):   # cycle peak loads from the live model, one JSON line
    s = "import {P,cycle} from './analysis/torsion/load.mjs';import {forces} from './model/dynamics.js';const c=cycle({load:1}),f=forces(P,c),m=a=>[Math.min(...a),Math.max(...a)];const film=(k,Tw,z=-1)=>{let a=0,b=0;const n=c.T.length;for(let i=0;i<n;i++){const h=c.qWall[k][i]/(c.T[i]-Tw);if(h>0&&isFinite(h)&&c.x[i]>z){a+=h/n;b+=h*c.T[i]/n}}return [a,b/a-273.15]};console.log(JSON.stringify({gasFilm:film('crown',c.summary.crownSurfaceT),linerFilm:Array.from(c.summary.linerHeights,z=>film('crown',c.summary.crownSurfaceT,z)),pmax:c.summary.pmax,pscav:c.pScav,rod:m(f.rod),guide:m(f.guide),radial:m(f.radial),tangential:m(f.tangential),crankpin:m(f.crankpin),main:m(f.main),piston:m(f.piston),torque:m(f.torque),meanTorque:f.meanTorque,heat:c.heatWall,crownT:c.summary.crownSurfaceT,valveT:c.summary.valveTemp,linerT:c.summary.linerSurfaceT,linerH:c.summary.linerHeights}))"
    return json.loads(subprocess.run(['node', '--input-type=module', '-e', s], cwd=ROOT, capture_output=True, text=True, check=True).stdout)
def ccx(name, text):
    f = os.path.join(WORK, name); open(f+'.inp', 'w').write(text)
    r = subprocess.run(['ccx', '-i', f], cwd=WORK, capture_output=True, text=True, env={**os.environ, 'OMP_NUM_THREADS': '2'})
    if not os.path.exists(f+'.frd') or 'ERROR' in r.stdout: raise RuntimeError(r.stdout[-1500:])
    return f+'.frd'
def frd(path, block):
    """Last result block of that name: {node: [components]}"""
    out, on = {}, False
    for l in open(path):
        if l.startswith(' -4'): on = l.split()[1] == block; out = {} if on else out
        elif l.startswith(' -3'): on = False
        elif on and l.startswith(' -1'): out[int(l[3:13])] = [float(l[13+12*i:25+12*i]) for i in range((len(l.rstrip())-13)//12)]
    return out
def mises(s): x, y, z, a, b, c = s[:6]; return math.sqrt(.5*((x-y)**2+(y-z)**2+(z-x)**2)+3*(a*a+b*b+c*c))
def tets(gmsh, vols=None):
    """nodes {tag: xyz}, list of (tag, 10 nodes in CalculiX order) of the second-order mesh"""
    t, c, _ = gmsh.model.mesh.getNodes(); X = dict(zip(map(int, t), c.reshape(-1, 3))); E = []
    for v in vols or [x[1] for x in gmsh.model.getEntities(3)]:
        et, el, en = gmsh.model.mesh.getElements(3, v)
        for a, b, n in zip(et, el, en):
            if a == 11: E += [(int(i), [int(q) for q in m]) for i, m in zip(b, n.reshape(-1, 10))]
    return X, [(i, m[:8]+[m[9], m[8]]) for i, m in E]
def deck(X, E, nsets, body, name='ALL'):
    s = '*NODE,NSET=NALL\n'+''.join('%d,%.9g,%.9g,%.9g\n' % (i, *x) for i, x in X.items())+f'*ELEMENT,TYPE=C3D10,ELSET={name}\n'+''.join('%d,%s\n' % (i, ','.join(map(str, m))) for i, m in E)
    for n, v in nsets.items(): v = list(v); s += f'*NSET,NSET={n}\n'+''.join(','.join(map(str, v[i:i+8]))+'\n' for i in range(0, len(v), 8))
    return s+body
