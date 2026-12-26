"""free width of the oil way in the toggle's hinges, at any angle, from the built shapes: cut through the middle of the port, square to the pin; the widest ball that still rolls from the pipe's bore to the bore of the pin. python3 hinge.py FOLDER"""
import sys,json,math,numpy as np,manifold3d as mf; from scipy import ndimage as nd; from PIL import Image,ImageDraw
z=np.load(sys.argv[1]+'/running.npz'); M=json.loads(str(z['meta'])); N=[q['name'] for q in M]; h=.25; R=110; n=int(2*R/h); Y0=315.
def body(k): v,f=z[f'v{k}'],z[f'f{k}']; return mf.Manifold(mf.Mesh(v.astype('f4'),f.astype('u4')))
def inst(name,cyl,near=None):
    o=[(z['T'][i].astype(float),z['part'][i]) for i in range(len(z['part'])) if N[z['part'][i]]==name and z['cyl'][i]==cyl]; return o if near is None else min(o,key=lambda q:np.hypot(*(q[0][[0,2],3]-near[[0,2]]))+abs(q[0][1,3]-near[1]))
def raster(S,rot):
    im=Image.new('1',(n,n)); d=ImageDraw.Draw(im); a=math.radians(rot); c,s=math.cos(a),math.sin(a); P=[p@np.array([[c,s],[-s,c]]) for p in S]; ar=lambda q:.5*np.sum(q[:,0]*np.roll(q[:,1],-1)-q[:,1]*np.roll(q[:,0],-1))
    for q in sorted(P,key=lambda q:-abs(ar(q))): d.polygon([((u+R)/h-.5,(w+R)/h-.5) for u,w in q],fill=int(ar(q)>0))
    return np.array(im)
def cut(k,T,c,y):      # section at height y (engine), about c, axes X and Z
    b=body(k).transform(np.ascontiguousarray(T[:3])).translate((-c[0],-y,-c[2])).rotate((90,0,0)); return b.slice(0.).to_polygons()    # (x,y,z)->(x,-z,y)
def width(S,p,q):
    D=nd.distance_transform_edt(~S)*h; at=lambda r:tuple(int((v+R)/h) for v in r[::-1]); lo,hi=0.,40.
    while hi-lo>.1:
        m=(lo+hi)/2; L,_=nd.label(D>m/2); a,b=L[at(p)],L[at(q)]
        if a and a==b: lo=m
        else: hi=m
    return lo
f=lambda p:(p[0],-p[1])
A={}
for c in range(1,15): T=[q for q in inst('toggle_link_1_main_pipe',c)][0][0]; d=T[:3,0]; A[c]=round(math.degrees(math.atan2(d[2],d[0])),1)
print('outer pipe from the wall, degrees over the horizontal, by cylinder',A)
c0=1; TP,kp=inst('swivel_pin_long',c0)[0]; ax=TP[:3,3]; y=TP[1,3]+35; Tl,_=inst('toggle_link_1_main_pipe',c0)[0]
E=min((q for n_ in ('toggle_link_eye','toggle_link_eye_far') for q in inst(n_,c0)),key=lambda q:np.hypot(*(q[0][[0,2],3]-ax[[0,2]]))); Bu=inst('toggle_joint_bush',c0,np.array([ax[0],y-33,ax[2]]))
sp,se,sb=cut(kp,TP,ax,y),cut(E[1],E[0],ax,y),cut(Bu[1],Bu[0],ax,y); t0=math.radians(A[c0]); d=np.array([math.cos(t0),math.sin(t0)]); m=np.array([-d[1],d[0]]); 
port=95*d+26*m; pin=raster(sp,0); res={}
for a in range(0,360,10):      # the arm turned by a from where it stands in cylinder 1; the pin still. In the cut the second axis is -Z
    S=pin|raster(se,-a)|raster(sb,-a); r=math.radians(a); p=np.array([port[0]*math.cos(r)-port[1]*math.sin(r),port[0]*math.sin(r)+port[1]*math.cos(r)]); res[round((A[c0]+a+180)%360-180)]=round(width(S,f(p),(0,0)),1)
print('outer pipe to pin, free width by angle',dict(sorted(res.items()))); print('smallest over the whole turn',min(res.values()))
y2=TP[1,3]+260; Bw=inst('swivel_bush_wide',c0)[0]; W=inst('toggle_wall_bearing',c0)[0]; S=pin*0|raster(cut(kp,TP,ax,y2),0)|raster(cut(Bw[1],Bw[0],ax,y2),0)|raster(cut(W[1],W[0],ax,y2),0)
wx=lambda: None
for deg in (80,85,90,95): r=math.radians(deg); print('pin to the bore of the wall bearing (still), way out at',deg,'degrees:',round(width(S,f((85*math.cos(r),85*math.sin(r))),(0,0)),1))
