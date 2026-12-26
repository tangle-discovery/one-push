"""does oil get from the crosshead pin's bore up the tube to the crown and back to the return spout, by one unbroken way that no gap under GAP mm can fake? python3 oilway.py FOLDER. A ball of GAP/2 is rolled through the space between the solids of cylinder 4."""
import sys,json,re,numpy as np,manifold3d as mf; sys.path.insert(0,__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'..','..')); from calm import calm; calm(3)
from layout import *; from scipy import ndimage as nd; from PIL import Image,ImageDraw
F=sys.argv[1]; C=4; P=[]
zr=None
for s in ('piston','running'):
    z=np.load(f'{F}/{s}.npz'); M=json.loads(str(z['meta']))
    if s=='piston': i=next(k for k in range(len(z['part'])) if z['cyl'][k]==C and M[z['part'][k]]['name']=='piston_rod'); zr=z['T'][i][:3,3].astype(float); 
    for k,(p,T,c) in enumerate(zip(z['part'],z['T'].astype(float),z['cyl'])):
        n=M[p]['name']
        if c!=C or M[p]['material']=='oil' or (s=='running' and not re.match('crosshead_pin|crosshead_oil_arm|piston_oil_return_cup|return_nozzle',n)): continue
        T=T.copy(); T[:3,3]-=zr; b=mf.Manifold(mf.Mesh(z[f'v{p}'].astype('f4'),z[f'f{p}'].astype('u4'))).transform(np.ascontiguousarray(T[:3])); P.append((n,b,b.bounding_box()))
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
def flood(S,h,gap,seed,org,stop=None):
    free=nd.distance_transform_edt(~S)*h>gap/2
    if stop is not None: free&=~stop
    L,n=nd.label(free); k=tuple(int((s-o)/h) for s,o in zip(seed[::-1],org[::-1])); a=L[k[0]-3:k[0]+4,k[1]-3:k[1]+4,k[2]-3:k[2]+4]; a=a[a>0]
    return L==np.bincount(a).argmax() if len(a) else None
def look(t,box,h,gap,seed,targets):
    box=box[:6]; S=space(*box,h); org=box[0::2]; r=flood(S,h,gap,seed,org); 
    if r is None: print(t,'seed stands in metal'); return
    out=[]
    for n,p in targets.items():
        k=[int((s-o)/h) for s,o in zip(p[::-1],org[::-1])]; q=r[max(0,k[0]-3):k[0]+4,max(0,k[1]-3):k[1]+4,max(0,k[2]-3):k[2]+4]; out.append(f"{n} {'REACHED' if q.any() else 'not reached'}")
    print(t,f'| ball {gap} mm | from',seed,'|',' ; '.join(out),flush=True)
import math
c,s=math.cos(math.radians(15)),math.sin(math.radians(15))
# rod: supply up in the tube, return round it
for g in (6,): 
    look('foot, supply',(-420,130,-130,260,60,900,2.5),2.5,g,(0,0,700),{'bore of the crosshead pin':(0,0,150),'arm, 727 up':(0,140,727),'return annulus':(48,0,700),'spout':(-358,0,375)})
    look('foot, return',(-420,130,-130,260,60,900,2.5),2.5,g,(48,0,700),{'spout, open end':(-358,0,375),'tube':(0,0,700)})
    look('shaft of the rod, supply',(-64,64,-64,64,600,3900,2.),2.,g,(0,0,650),{'top of the tube':(0,0,3890),'annulus':(48,0,3000)})
    look('shaft of the rod, return',(-64,64,-64,64,600,3900,2.),2.,g,(48,0,650),{'annulus on top':(48,0,3880),'tube':(0,0,3000)})
B=(-20,420,-20,420,3850,4400,1.25); T={'drum':(120*c,120*s,4100),'chamber under the outer jet plate':(360*c,360*s,4095),'chamber over the outer jet plate':(350*c,350*s,4135),'space under the crown':(100,60,4180),'hole back through the ring':(290*c,290*s,4175),'annulus round the tube':(48,3,3880)}
for g in (2.8,8.): look('crown',B[:6],B[6],g,(0,0,3900),T)
look('crown, return side',B[:6],B[6],8.,(48,3,3880),{**T,'tube':(0,0,3900)})
