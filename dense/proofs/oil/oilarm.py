"""Does oil get from the feed pipe on the wall through the three hinges and the arm to the tube in the piston rod, with no way out into the crankcase? python3 oilarm.py FOLDER. A ball of 6 mm is rolled, box by box, each box ending in a pipe where the next begins. SHUT=name of a bush: the planted fault. NEW=file of shapes to try in place of the built ones."""
import os
import sys,json,re,numpy as np,manifold3d as mf; sys.path.insert(0,__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'..','..')); from calm import calm; calm(1)
from layout import *; from scipy import ndimage as nd; from PIL import Image,ImageDraw
AT={}; NEW=dict(np.load(os.environ['NEW'])) if 'NEW' in os.environ else {}; F=sys.argv[1]; C=int(os.environ.get('CYL',4)); print('cylinder',C); P=[]
zr=None
for s in ('piston','running'):
    z=np.load(f'{F}/{s}.npz'); M=json.loads(str(z['meta']))
    if s=='piston': i=next(k for k in range(len(z['part'])) if z['cyl'][k]==C and M[z['part'][k]]['name']=='piston_rod'); zr=z['T'][i][:3,3].astype(float); 
    for k,(p,T,c) in enumerate(zip(z['part'],z['T'].astype(float),z['cyl'])):
        n=M[p]['name']
        if c!=C or M[p]['material']=='oil' or (s=='running' and not re.match('crosshead_pin|crosshead_oil_arm|oil_arm_bolt|return_cup_bolt|toggle_wall_bearing$|swivel|toggle|pin_bore_plug|crosshead_shell|crosshead_white|crosshead_bearing_cap|cap_lifting|crosshead_cap_dowel|connecting_rod$|crosshead_oil_feed|feed_|piston_oil_return_cup|return_nozzle',n)): continue
        T=T.copy(); T[:3,3]-=zr; v,f=(NEW[n+'_v'],NEW[n+'_f']) if n+'_v' in NEW else (z[f'v{p}'],z[f'f{p}'])
        if n.startswith('toggle_link') and 'main_pipe' in n: AT[n]=T
        b=mf.Manifold(mf.Mesh(v.astype('f4'),f.astype('u4')))
        if n==os.environ.get('SHUT'): b=(mf.Manifold.cylinder(66,48,48,40)-mf.Manifold.cylinder(70,40.15,40.15,40).translate((0,0,-2))).rotate((-90,0,0)); print('PLANTED FAULT: closed ring in place of',n)
        b=b.transform(np.ascontiguousarray(T[:3])); P.append((n,b,b.bounding_box()))
print(len(P),'pieces; crosshead axis = z 0'); print({n:[round(v) for v in b] for n,_,b in P if n in ('crosshead_pin','piston_rod','oil_tube','crown_forging','drum_feed_sleeve','oil_tube_seat','return_spout','return_spout_flange','jet_drum_pan')})
def space(x0,x1,y0,y1,z0,z1,h):
    nx,ny,nz=[int((b-a)/h) for a,b in ((x0,x1),(y0,y1),(z0,z1))]; S=np.zeros((nz,ny,nx),bool)
    for k in range(nz):
        zc=z0+(k+.5)*h; im=Image.new('1',(nx,ny)); 
        A=np.zeros((ny,nx),bool)
        for n,b,bb in P:
            if bb[2]<zc<bb[5] and bb[0]<x1 and bb[3]>x0 and bb[1]<y1 and bb[4]>y0:
                pol=b.slice(zc).to_polygons()
                if not pol: continue
                im=Image.new('1',(nx,ny)); d=ImageDraw.Draw(im); ar=lambda q: .5*np.sum(q[:,0]*np.roll(q[:,1],-1)-q[:,1]*np.roll(q[:,0],-1))
                for q in sorted(pol,key=lambda q:-abs(ar(q))): d.polygon([((u-x0)/h-.5,(v-y0)/h-.5) for u,v in q],fill=int(ar(q)>0))
                A|=np.array(im)
        S[k]=A
    return S

t_=lambda n,x: (AT[n]@[x,0,26,1])[:3]; k1,k2='toggle_link_1_main_pipe','toggle_link_2_main_pipe'; L1,L2=980,590; near=lambda n,L,q: min((t_(n,x) for x in (150,L-150)),key=lambda p:np.hypot(*(p-q)[[0,2]]))
B=np.array([-505.,160,523]); a2=near(k2,L2,B); b2=t_(k2,150)+t_(k2,L2-150)-a2; a1=near(k1,L1,b2); b1=t_(k1,150)+t_(k1,L1-150)-a1
be=math.atan2(wall_x(424)-wall_x(4770),4770-424); W=np.array([-1253,540,3310-(zr[2])]); up=np.array([math.sin(be),0,math.cos(be)]); fe=W+up*200
bad=0
def way(name,p,q,out,m=70,h=2.,box=None,axis=None):
    global bad
    lo,hi=(np.minimum(np.minimum(p,q)-m,axis-[110,0,110]),np.maximum(np.maximum(p,q)+m,axis+[110,0,110])) if box is None else box; S=space(lo[0],hi[0],lo[1],hi[1],lo[2],hi[2],h); L,_=nd.label(nd.distance_transform_edt(~S)*h>3)
    def at(r):
        k=[int((a-o)/h) for a,o in zip(r[::-1],lo[::-1])]; a=L[k[0]-1:k[0]+2,k[1]-1:k[1]+2,k[2]-1:k[2]+2]; a=a[a>0]; return int(np.bincount(a).argmax()) if a.size else 0
    P_,Q_=at(p),at(q); e=5*h; cs=[np.array([x,y,z]) for x in (lo[0]+e,hi[0]-e) for y in (lo[1]+e,hi[1]-e) for z in (lo[2]+e,hi[2]-e)]; cs=[c for c in cs if at(c)]; big=[at(c) for c in cs]; O=max(set(big),key=big.count) if big else 0; out=cs[big.index(O)] if big else out; ok=P_>0 and P_==Q_; leak=O in (P_,Q_) and O>0; bad+=(not ok)+leak; print(f"{name} | from {np.round(p).astype(int).tolist()} to {np.round(q).astype(int).tolist()} | {'REACHED' if ok else 'NOT reached'} | crankcase {'REACHED: a leak' if leak else ('not reached' if O else 'point stands in metal')}",flush=True)
    if leak: path(S,L,h,lo,p,out)
def path(S,L,h,lo,p,out):
    from collections import deque
    F=L==L[tuple(int((a-o)/h) for a,o in zip(p[::-1],lo[::-1]))]; g=lambda r: tuple(int((a-o)/h) for a,o in zip(r[::-1],lo[::-1])); a,b=g(p),g(out); prev=np.zeros(F.shape,'i1'); D=[(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)]; q=deque([a]); prev[a]=9
    while q:
        c=q.popleft()
        if c==b: break
        for i,d in enumerate(D):
            n=tuple(x+y for x,y in zip(c,d))
            if all(0<=x<m for x,m in zip(n,F.shape)) and F[n] and not prev[n]: prev[n]=i+1; q.append(n)
    if not prev[b]: return print('no path')
    w=[b]
    while w[-1]!=a: d=D[prev[w[-1]]-1]; w.append(tuple(x-y for x,y in zip(w[-1],d)))
    print('leak path',[[int(c[j]*h+lo[2-j]) for j in (2,1,0)] for c in w[::-1][::12]])
way('rod tube, crosshead pin, arm, first hinge, inner pipe',np.array([0,0,600.]),np.array([-505,160,523])+(a2-B)*[1,1,1],np.array([-590,75,610.]),box=(np.array([min(-600.,a2[0]-60),60-70,-10]),np.array([60.,270,max(660,a2[2]+20)])))
ex=lambda n,q,L: min((((AT[n]@[x,0,0,1])[:3]) for x in (0,L)),key=lambda c:np.hypot(*(c-q)[[0,2]])); E_=ex(k1,a1,L1)[[0,2]]; way('inner pipe, elbow, outer pipe',b2,a1,np.minimum(b2,a1)-60,h=1.5,axis=np.array([*E_[:1],(b2[1]+a1[1])/2,E_[1]]))
way('outer pipe, wall hinge, feed pipe',b1,fe,np.array([max(b1[0],fe[0])+60,b1[1]-60,min(b1[2],fe[2])-60]),h=1.5,axis=W)
print('faults',bad); sys.exit(bad>0)
