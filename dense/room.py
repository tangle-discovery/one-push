"""Least room between moving pieces and everything else, exact triangles: python3 dense/room.py CYL FROM TO STEP [regex of the names that move]; LIM=mm, FARM_CPUS=processes. Prints every pair of different groups nearer than LIM at its tightest angle."""
import sys,os,json,re,collections,multiprocessing as mp; os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0,"dense")
import numpy as np, manifold3d as m3, motion; from layout import *
cyl,a0,a1,st=int(sys.argv[1]),float(sys.argv[2]),float(sys.argv[3]),float(sys.argv[4]); rx=re.compile(sys.argv[5] if len(sys.argv)>5 else '.'); LIM=float(os.environ.get('LIM','6')); Y=CYL[cyl-1]; S=[]; Z={}
for s in ['shaft','running','piston','frame','bedplate','block','pipes','wiring']:
    z=Z[s]=np.load(f'dense/out/{s}.npz'); m=[q['name'] for q in json.loads(str(z['meta']))]; G=motion.groups(s); n=len(m); bb=[(z[f'v{i}'].min(0),z[f'v{i}'].max(0)) for i in range(n)]
    for i,T,c,g in zip(z['part'],z['T'].astype(float),z['cyl'],G):
        lo,hi=bb[i]; C=np.array([[x,y,w,1] for x in(lo[0],hi[0]) for y in(lo[1],hi[1]) for w in(lo[2],hi[2])],float); W=(C@T.T)[:,:3]
        if W[:,1].max()<Y-830 or W[:,1].min()>Y+830 or W[:,2].min()>5300 or 'oil_pool' in m[i]: continue
        S.append((s,m[i],i,T,int(c),g,C))
_c={}
def body(s,i):
    if (s,i) not in _c: b=m3.Manifold(m3.Mesh(Z[s][f'v{i}'].astype('f4'),Z[s][f'f{i}'].astype('u4'))); _c[s,i]=b if b.status()==m3.Error.NoError and b.num_tri() else None
    return _c[s,i]
mv=np.array([q[5] not in('still',None) for q in S]); hit=np.array([bool(rx.search(q[1])) for q in S])
def one(a):
    d=motion.STORED+(a-motion.alpha(cyl,motion.STORED)); T=[motion.pose(q[5],q[4] or cyl,d)@q[3] if m_ else q[3] for q,m_ in zip(S,mv)]; B=[(q[6]@t.T)[:,:3] for q,t in zip(S,T)]; lo=np.array([b.min(0) for b in B]); hi=np.array([b.max(0) for b in B]); mem={}; out=[]
    def f(k):
        if k not in mem: b=body(S[k][0],S[k][2]); mem[k]=None if b is None else b.transform(np.ascontiguousarray(T[k][:3]))
        return mem[k]
    for i in np.flatnonzero(mv&hit):
        for j in np.flatnonzero((lo<hi[i]+LIM).all(1)&(hi>lo[i]-LIM).all(1)):
            if j==i or (S[i][5]==S[j][5] and S[i][4]==S[j][4]) or (mv[j] and hit[j] and j<i): continue
            p,q=f(i),f(j)
            if p is None or q is None: continue
            g=p.min_gap(q,LIM)
            if g<=0: x=p^q; g=-2*x.volume()/max(x.surface_area(),1e-9) if x.num_tri() else 0
            if g<LIM: out.append((round(g,2),a,S[i][0]+'.'+S[i][1],S[j][0]+'.'+S[j][1],S[i][5],S[j][5]))
    return out
if __name__=='__main__':
    for q in S: body(q[0],q[2])
    R={}
    with mp.get_context('fork').Pool(int(os.environ.get('FARM_CPUS','3'))) as p:
        for o in p.imap_unordered(one,np.arange(a0,a1,st).tolist()):
            for x in o: k=x[2:]; R[k]=min(R.get(k,(9e9,)),x)
    print('cylinder position',cyl,'angles',a0,a1,st,'pairs nearer than',LIM,':',len(R))
    for x in sorted(R.values()): print(*x)
