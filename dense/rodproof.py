"""The connecting rod's whole way as ONE continuous proof on the solids of dense/out:  python3 dense/rodproof.py on 0 95 | off      (control that must fail: SHIFTZ=100 python3 dense/rodproof.py off; at 60 the way still has 21 mm)
Switches: CYL=position from the free end; WAY=file with on_pin and off_pin; PEDESTAL=stays|hung|outer|off; FLIGHT=stays|off (stair before the door at 14); ARCH=stands|drawn (position 7). What is taken away is printed; an unknown value or one that finds nothing ends the run.
At a pose the distance D between the rod (with its shells and studs) and everything that stands is measured on the exact triangles (manifold3d min_gap). No point of the rod travels farther than D before the next pose is measured, so nothing can be touched between two poses.
The rod moves only in the plane across the shaft. Both sides are stretched SY times along the shaft before measuring: that changes no distance in the plane and no movement, and keeps the constant narrow gaps beside webs and guide rails from making the steps tiny."""
import os,sys,re,json,math,collections,hashlib,time; import tempfile; os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); os.environ.setdefault('ORDER_MEMO',os.path.join(tempfile.gettempdir(),f'rodproof{os.getpid()}.npz')); sys.path[:0]=[os.path.abspath('dense/order'),os.path.abspath('dense')]
from calm import calm; calm()          # two cores for this process
import numpy as np, manifold3d as mf; from engine import Engine; from layout import *
c=int(os.environ.get("CYL","4")); SY=8.; CAP=60.; mode=sys.argv[1]; E=Engine(None,1); Y=float(CYL[c-1]); d=json.load(open(os.environ.get('WAY','dense/rodway.json'))); ON=[(0.,0.)]+[tuple(q) for q in d['on_pin']]; OFF=[(q[0],q[1]+float(os.environ.get('SHIFTZ','0')),q[2]) for q in d["off_pin"]]
print('files',{n:hashlib.sha256(open(f'dense/out/{n}.npz','rb').read()).hexdigest()[:12] for n in SUBS},flush=True)
sub=np.array([q.split('.')[0] for q in E.name])[E.k]; kn=np.array([q.split('.')[1] for q in E.name],object)[E.k]; mine=E.cyl==c; rx=lambda r:np.array([bool(re.match(r,q)) for q in kn]); E.turn(c,180); near=abs(E.c[:,1]-Y)<840; run=mine&(sub=='running'); st=np.ones(E.n,bool); gone=collections.OrderedDict()
def off(n,m): m=m&st; st[m]=False; gone[n]=int(m.sum())
import order as ORD          # what is off, what hangs and what moves is taken from the steps of dense/order/order.py, so proof and order cannot differ
def sets():
    o=ORD.Order(E,c); names=[q['id'] for q in ORD.UNIT]; w=lambda q: (lambda m,i: (m.__setitem__(i,True),m)[1])(np.zeros(E.n,bool),o.pick([k for k in q['pick'] if k[0] in ('running','piston')],q.get('leave')) if any(k[0] in ('running','piston') for k in q['pick']) else [])
    for q in ORD.UNIT[:names.index('rod_out')]:
        m=w(q)
        if q['id']=='crosshead_up': h=m
        elif m.any(): off('step '+q['id'],m)
        o.here&=~m
    return w(ORD.UNIT[names.index('rod_out')]),h
rod,hang=sets(); capside=rod&(E.c[:,2]<-1250-20)          # crank 180: the parting of the bottom end lies at -1250; what is below it belongs to the bearing cap and left with it, whatever its name
if capside.any(): off('of the bearing cap, named by rod_out by mistake: '+', '.join(sorted({E.name[E.k[i]] for i in np.flatnonzero(capside)})),capside); rod&=~capside
rod|=run&rx('lifting_hole_plug')&(E.c[:,2]>-1230)          # the rod's own plugs: the order's step bottom_end_cap names them with the cap's
show=lambda m: dict(collections.Counter(E.name[E.k[i]] for i in np.flatnonzero(m)))
print('moves as one piece:',show(rod)); print('hangs above:',show(hang)); print('of this cylinder\'s running parts and piston still stands:',show(mine&st&~rod&~hang&((sub=='running')|(sub=='piston'))))
off('door on the fuel side with clamps and gasket',near&(sub=='frame')&rx('(door|relief|oil_mist)')&(E.c[:,0]<-1000)); off('grating in the crankcase',(sub=='bedplate')&rx('.*grating|grating_clip')&near)
R=np.flatnonzero(rod); st[R]=False
FL,AR=os.environ.get('FLIGHT','stays'),os.environ.get('ARCH','stands')
if FL not in ('stays','off') or AR not in ('stands','drawn'): sys.exit('FLIGHT: stays or off; ARCH: stands or drawn')
if FL=='off': off('stair before the door, one flight with its 8 bolts M16',(sub=='gallery')&rx('stair|tread|step_')&(E.lo[:,1]<Y+720)&(E.hi[:,1]>Y-720)&(E.c[:,0]<-1500)&(E.lo[:,2]<2600)&(E.c[:,2]<4500)); sys.exit('FLIGHT=off finds no stair before this door') if not gone['stair before the door, one flight with its 8 bolts M16'] else None
print('taken away before:',dict(gone),'| everything else stands; the rod with',len(R),'pieces')
Z={}
def solid(i):
    n=E.name[E.k[i]]
    if n not in Z:
        s,q=n.split('.',1); f=Z.setdefault(('file',s),None) or Z.update({('file',s):np.load(f'dense/out/{s}.npz')}) or Z[('file',s)]; m=Z.setdefault(('meta',s),None) or Z.update({('meta',s):{w['name']:j for j,w in enumerate(json.loads(str(f['meta'])))}}) or Z[('meta',s)]; v,t=f[f'v{m[q]}'],f[f'f{m[q]}']
        b=mf.Manifold(mf.Mesh(v.astype('f4'),t.astype('u4'))); Z[n]=b if b.status()==mf.Error.NoError and b.num_tri()>0 else None; Z[n,'v']=(v,t)
    return Z[n]
if AR=='drawn':        # position 7: the supply unit's bracket as the maker's sheet draws it (P1 p. 16-139, traced by its owner, 15 mm either way) in place of ours: front plate, plate on the wall, top plate; the two ribs stand 230 outside the rod
    i=int(np.flatnonzero((sub=='fuel')&(kn=='supply_bracket'))[0]); y0=9340.; Q=lambda p: mf.CrossSection([[(float(a),float(b)) for a,b in p]])
    pr=Q([(9340,2230),(9451,2230),(9681,2675),(9802,2726),(10350,2726),(10471,2675),(10701,2230),(10820,2230),(10820,2985),(9340,2985)]); al=mf.Manifold.extrude(pr,1200).transform(np.array([[0,0,1,-2425],[1,0,0,0],[0,1,0,0]],float))
    wl=mf.Manifold.extrude(Q([(-wall_x(2230)-59,2230),(-wall_x(2230)-33,2230),(-wall_x(2985)-33,2985),(-wall_x(2985)-59,2985)]),1480).transform(np.array([[1,0,0,0],[0,0,-1,10820],[0,1,0,0]],float))
    dr=(al^mf.Manifold.cube((33,1480,800)).translate((-2425,y0,2200)))+(al^wl)+mf.Manifold.cube((2425-wall_x(2985)-33,1480,44)).translate((-2425,y0,2941)); solid(i); Z['fuel.supply_bracket']=dr.transform(np.linalg.inv(E.T[i].astype(float))[:3].copy(order='C')); print('bracket as drawn, in the engine',[round(v) for v in dr.bounding_box()],round(dr.volume()/1e6),'dm3')
def place(i,T): t=T.astype(float).copy(); t[1,3]-=Y; return solid(i).transform(np.ascontiguousarray(t[:3])).scale((1,SY,1))
E.turn(c,180); body=mf.Manifold.batch_boolean([place(i,E.T[i]) for i in R],mf.OpType.Add).translate((0,0,1250))          # in the rod's own frame: crank pin's centre at 0, upright
V=body.to_mesh().vert_properties[:,:3]; RMAX=float(np.hypot(V[:,0],V[:,2]).max()); print('farthest point of the rod from the crank pin',round(RMAX),'triangles',body.num_tri(),flush=True)
def at(x,z,l): return body.rotate((0,l,0)).translate((x,0,z))
def outline(P):                                    # box round the whole way, to choose what can come near
    Q=np.array([(x+V[:,0].astype(float)*math.cos(math.radians(l))+V[:,2]*math.sin(math.radians(l)),z-V[:,0]*math.sin(math.radians(l))+V[:,2]*math.cos(math.radians(l))) for x,z,l in P]); return Q[:,0].min()-150,Q[:,0].max()+150,Q[:,1].min()-150,Q[:,1].max()+150
def stands(m,P):
    x0,x1,z0,z1=outline(P); w=np.flatnonzero(m&(E.lo[:,0]<x1)&(E.hi[:,0]>x0)&(E.lo[:,2]<z1)&(E.hi[:,2]>z0)&(abs(E.c[:,1]-Y)<np.maximum(450+(E.hi[:,1]-E.lo[:,1])/2,0)+CAP)); L=[]; bad=[]
    for i in w: (L if solid(i) is not None else bad).append(i)
    print('  stand near the way:',len(L),dict(collections.Counter(sub[L])),'| not closed solids, not measured:',dict(collections.Counter(E.name[E.k[i]] for i in bad)),flush=True); return L,[place(i,E.T[i]) for i in L]
def need(n,what):
    if not n: sys.exit(f'nothing taken away: {what} finds no piece in the solids that stand')
PED=os.environ.get('PEDESTAL','stays')          # working pedestal before positions 6 to 8: hung = outer piece swung down on its hinges as dense/order/order.py does it; outer = outer piece taken away; off = outer and inner piece taken away; stays
if PED not in ('stays','hung','outer','off'): sys.exit(f'PEDESTAL={PED}: stays, hung, outer or off')
if PED!='stays':
    g=(sub=='gallery')&(E.c[:,0]<-3150)&(E.c[:,0]>-4700)&(E.c[:,1]>8870-50)&(E.c[:,1]<13425+50); off('guards at the ends of the pedestal',g&rx('(guard_bar_1240|guard_post|stanchion_bolt|nut_m16)$')&(E.c[:,2]<3400)&((E.c[:,1]<8915)|(E.c[:,1]>13380)))
    d=g&st&rx('(grating_|kick_strip|runner_|panel_bolt|nut_m|pedestal_beam|swing_lug)')&(E.c[:,2]<2925)&(E.c[:,2]>2500); need(d.sum(),'outer piece')
    if PED=='hung':
        M_=np.eye(4); M_[:3,:3]=[[0,0,1],[0,1,0],[-1,0,0]]; q=np.array([-4440.,0,2835.]); M_[:3,3]=q-M_[:3,:3]@q; w=np.flatnonzero(d); E.T[w]=M_@E.T[w]; E.boxes(w); print('outer piece of the pedestal hangs:',len(w),'pieces, X',E.lo[w,0].min().round(),E.hi[w,0].max().round(),'Z',E.lo[w,2].min().round(),E.hi[w,2].max().round())
    else: off('outer piece of the pedestal',d)
    if PED=='off': off('inner piece of the pedestal',(sub=='gallery')&(E.c[:,0]>-3240)&(E.c[:,0]<-2395)&(E.c[:,2]>2580)&(E.c[:,2]<2965)&(E.c[:,1]>8870)&(E.c[:,1]<14080)&rx('(grating_|kick_strip|runner_|panel_bolt|nut_m|pedestal_|arm_bolt|latch_)')); need(gone['inner piece of the pedestal'],'inner piece')
    print('taken away besides:',{k:v for k,v in gone.items() if 'pedestal' in k})
low={}
def gap(b,L,S,box,where):
    """smallest distance in stretched space, capped; box sorts out what is too far"""
    q=b.bounding_box(); D=CAP; who=None
    for i,s,o in zip(L,S,box):
        if o[0]>q[3]+D or o[3]<q[0]-D or o[1]>q[4]+D or o[4]<q[1]-D or o[2]>q[5]+D or o[5]<q[2]-D: continue
        g=s.min_gap(b,D)
        if g<D: D=g; who=i
    if who is not None and D<low.get(E.name[E.k[who]],(1e9,))[0]: low[E.name[E.k[who]]]=(round(D,1),where)      # only the piece that is really the nearest at this pose
    return D,who
def walk(name,P,pose,far,L,S):
    """P: list of parameters, evenly run between them; pose(p) -> (x,z,lean); far(a,b) = how far any point can travel from a to b"""
    box=[s.bounding_box() for s in S]; n=0; best=(1e9,None,None); t0=time.time()
    for k,(a,b) in enumerate(zip(P[:-1],P[1:])):
        a,b=np.array(a,float),np.array(b,float); g=far(a,b); t=0.
        while True:
            p=a+(b-a)*t; q=pose(p); D,w=gap(at(*q),L,S,box,[round(float(v),1) for v in (*p,*q)]); n+=1
            if D<best[0]: best=(D,[round(float(v),1) for v in (*p,*q)],w)
            if D<.3: print(name,'STOP: touches',E.name[E.k[w]],'at',[round(float(v),1) for v in (*p,*q)],flush=True); return False
            if t>=1: break
            t=min(1.,t+(D-.1)/max(g,1e-6)*.98)
        if k%12==0: print('   ',name,'part',k,'of',len(P)-1,'poses',n,'smallest so far',round(best[0],1),E.name[E.k[best[2]]] if best[2] is not None else None,round(time.time()-t0),'s',flush=True)
    print('PROVEN',name,':',n,'poses, no gap between them; smallest room in the plane',round(best[0],1),'(60 = as much or more) at',best[1],'to',E.name[E.k[best[2]]] if best[2] is not None else None,'piece at',[int(v) for v in (E.c[best[2]]-[0,Y,0])] if best[2] is not None else None,flush=True); return True
raise_=lambda h: (E.T.__setitem__((h,2,3),E.T[h,2,3]+3720-E.c[np.flatnonzero(run&rx('crosshead_pin$'))[0]][2]),E.boxes(h)); h=np.flatnonzero(hang&st)
pin=lambda a:(-1250*math.sin(math.radians(a)),-1250*math.cos(math.radians(a)))
own=(sub=='shaft')&near
if mode=='on':
    a,b=int(sys.argv[2]),int(sys.argv[3]); U=[ON[0]]
    for q in ON[1:]: U.append((U[-1][0]+((q[0]-U[-1][0]+180)%360)-180,q[1]))                # crank angle without a jump
    U=U[a:b+1]; print('crank from',U[0],'to',U[-1]); raise_(h); f=lambda p:(*pin(p[0]),p[1]); L,S=stands(st&~own,[f(np.array(u)) for u in U])
    ok=walk('on the pin, everything but the crank it rides on',U,f,lambda a,b:math.radians(abs(b[0]-a[0]))*1250+math.radians(abs(b[1]-a[1]))*RMAX,L,S)
    # against its own crank: there it only turns about the pin; the pin itself and what lies on it are the fit
    E.turn(c,180); m=own&~rx('crankpin'); P=[(0.,-1250.,l) for l in range(-26,181,6)]; L,S=stands(m,P); r=[u[1]-u[0] for u in U]; ok&=walk('on the pin, against its own webs and journals (turn against the crank)',[(v,) for v in r],lambda p:(0.,-1250.,p[0]),lambda a,b:math.radians(abs(b[0]-a[0]))*RMAX,L,S)
else:
    LE=OFF[0][2]; AE=ON[-1][0]; x,z=pin(AE); OFF=[(x+300*math.sin(math.radians(LE)),z+300*math.cos(math.radians(LE)),LE)]+OFF[1:]      # first straight along the rod's own axis, 300
    keep=E.T[R].copy(); E.turn(c,(180+AE)%360); raise_(h); l=LE; P=[(x,z,l)]+OFF; pinp=np.flatnonzero(own&rx('crankpin')&(np.hypot(E.c[:,0]-x,E.c[:,2]-z)<30)); print('crank pin stands at',E.c[pinp].round().tolist(),'expected',round(x),round(z))
    w=st.copy(); w[pinp]=False; L,S=stands(w,P); u=np.array([OFF[0][0]-x,OFF[0][1]-z]); g=float(np.hypot(*u)); u/=g; print('first leg',round(g),'direction',u.round(4),'along the rod',round(math.sin(math.radians(l)),4),round(math.cos(math.radians(l)),4))
    # the crank pin itself on the first straight leg: exact sweep
    t=math.radians(l); Q=np.eye(4); Q[:3,:3]=[[math.cos(t),0,math.sin(t)],[0,1,0],[-math.sin(t),0,math.cos(t)]]; Q[:3,3]=np.array([x,Y,z])-Q[:3,:3]@np.array([0,Y,-1250.]); E.T[R]=[Q@q for q in keep]; E.boxes(R); v=np.zeros(E.n,bool); v[pinp]=True
    r=E.path(R,v,[(float(u[0]),0,float(u[1]),g)]); print('crank pin on the first leg, exact sweep:','FREE' if not r else [(E.name[E.k[i]],E.name[E.k[j]],round(a,2),round(b,2)) for i,j,leg,a,b,p in r][:6],flush=True)
    ok=walk('off the pin, through the door, to the lying place',P,lambda p:tuple(p),lambda a,b:float(np.hypot(*(b[:2]-a[:2])))+math.radians(abs(b[2]-a[2]))*RMAX,L,S)
for k,v in sorted(low.items(),key=lambda q:q[1][0])[:14]: print('   nearest',k,v[0],'at',v[1])
print('WHOLE PART PROVEN' if ok else 'NOT PROVEN')
