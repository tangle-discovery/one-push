// The drawing programs. One texture holds every corner of every shape; a draw call is a list of (piece, chunk of 8, 32 or 128 triangles).
import * as SF from './surfaces.js';
export const surfaces = SF;
export const HEAD = `#version 300 es
#define EXPO 2.2
precision highp float; precision highp int; precision highp usampler2D; precision highp sampler2D; precision highp sampler2DShadow; precision highp sampler3D;
`;
const PLACE = `
layout(location=0) in uvec2 aI;
uniform usampler2D uGeo; uniform sampler2D uPiece, uKind, uPose, uPath; uniform mat4 uVP; uniform vec2 uStep; uniform int uAny; // 2: something is lit or dimmed, 4: she is being taken apart
vec3 turn(vec4 q, vec3 v){ return v+2.*cross(q.xyz, cross(q.xyz, v)+q.w*v); }
uniform int uWhole; // one bit per cylinder: its running gear is left whole by a cut
vec3 vLp, vLn, vWp, vWn; int gPiece, gKind; float gKeep; vec4 gK1; float gCyl;
void place(){
  gPiece = int(aI.x); ivec2 pc = ivec2((gPiece&511)*4, gPiece>>9);
  vec4 q = texelFetch(uPiece, pc, 0), t = texelFetch(uPiece, pc+ivec2(1,0), 0), o = texelFetch(uPiece, pc+ivec2(2,0), 0);
  gKind = int(t.w); int code = int(o.w), pose = code&2047, mir = (code>>11)&1, cyl = (code>>12)&15; gCyl = float(cyl);
  int id = gl_VertexID; if(mir==1){ int r = id%3; id += r==1 ? 1 : r==2 ? -1 : 0; }
  int c = int(aI.y)+id; uvec4 g = texelFetch(uGeo, ivec2(c&4095, c>>12), 0);
  ivec2 kc = ivec2((gKind%682)*3, gKind/682); vec4 k0 = texelFetch(uKind, kc, 0); gK1 = texelFetch(uKind, kc+ivec2(1,0), 0);
  gKeep = gK1.w>.5 && gK1.w<1.5 || gK1.w>1.5 && ((uWhole>>cyl)&1)==1 ? 1. : 0.;
  vLp = k0.xyz+vec3(g.xyz)*k0.w;
  vec2 e = vec2(float(g.w&255u), float(g.w>>8))/255.*2.-1.; vLn = vec3(e, 1.-abs(e.x)-abs(e.y)); if(vLn.z<0.) vLn.xy = (1.-abs(vLn.yx))*vec2(vLn.x<0.?-1.:1., vLn.y<0.?-1.:1.); vLn = normalize(vLn);
  vec3 p = vLp, n = vLn; if(mir==1){ p.x = -p.x; n.x = -n.x; }
  vWp = turn(q, p)+t.xyz; vWn = turn(q, n);
  vec4 z = (uAny&4)!=0 ? texelFetch(uPiece, pc+ivec2(3,0), 0) : vec4(0.); bool off = z.y>0. && uStep.x>z.x; if(off){ gKeep = 1.; if(pose>0) pose += int(z.w); } // once off, never cut, and in the pose it had
  if(pose>0){ ivec2 po = ivec2((pose>>10)*3, pose&1023); vec4 a = texelFetch(uPose, po, 0), b = texelFetch(uPose, po+ivec2(1,0), 0), d = texelFetch(uPose, po+ivec2(2,0), 0); vec4 w = vec4(vWp,1.); vWp = vec3(dot(a,w), dot(b,w), dot(d,w)); vWn = vec3(dot(a.xyz,vWn), dot(b.xyz,vWn), dot(d.xyz,vWn)); }
  if(off){ int r = int(z.z); ivec2 w = ivec2((r&255)*4, r>>8); float u = smoothstep(z.x,z.y,uStep.x), a0 = 0.; vec3 d0 = vec3(0.), d = d0; for(int j=0;j<4;j++){ vec4 a = texelFetch(uPath, w+ivec2(j,0), 0); if(u<=a.w || j==3){ d = a.w>a0 ? mix(d0,a.xyz,min(1.,(u-a0)/(a.w-a0))) : a.xyz; break; } a0 = a.w; d0 = a.xyz; } float e = smoothstep(z.y, z.y+abs(uStep.y), uStep.x); if(uStep.y<0.){ gKeep = 1.+e; e = 0.; } vWp += mix(d, o.xyz, e); } // one cylinder: set aside in the air; the whole engine: carried away, it fades
}
`;
const GONE = `
uniform vec4 uCut[2]; // a point is taken away when it lies beyond both planes
bool gone(vec3 p){ return dot(uCut[0].xyz,p)>uCut[0].w && dot(uCut[1].xyz,p)>uCut[1].w; }
`;
export const mainV = () => HEAD+PLACE+`
uniform sampler2D uLit; out highp vec3 pW; out vec3 pN; out highp vec3 pL; out vec3 pLn; flat out int fMat; flat out float fSeed, fKeep; flat out vec4 fLit, fAx;
void main(){ place(); fAx = texelFetch(uKind, ivec2((gKind%682)*3+2, gKind/682), 0); pW = vWp; pN = vWn; pL = vLp; pLn = vLn; fMat = int(gK1.x); fSeed = fract(float(gPiece)*.61803399); if(gK1.w>.5 && gK1.w<1.5) fSeed = -fSeed-.001; fKeep = gKeep; fLit = (uAny&2)==0 ? vec4(0.,0.,0.,.498) : texelFetch(uLit, ivec2((gKind%1024), gKind/1024*16+int(gCyl)), 0); gl_Position = uVP*vec4(vWp,1.); }
`;
export const LIGHT = `
uniform sampler2D uEnv; uniform sampler3D uAmb; uniform highp sampler2DShadow uShade; uniform mat4 uLamp; uniform vec3 uSH[9]; uniform vec4 uKeyD, uKeyC, uAmbM; uniform vec3 uAmbO, uAmbS;
// light comes from a panorama of the engine room (env.py, taken in the workshop frame: hence -d.y in src), blurred for every roughness; one strong lamp casts the shadow
vec3 room(vec3 d, float r){ vec2 q = vec2(atan(d.x,-d.y)*.15915494+.5, acos(clamp(d.z,-1.,1.))*.31830989); return textureLod(uEnv, q, clamp(r,0.,1.)*5.).rgb; }
vec3 dull(vec3 n){ return max(vec3(0.), uSH[0]+uSH[1]*n.y+uSH[2]*n.z+uSH[3]*n.x+uSH[4]*(n.x*n.y)+uSH[5]*(n.y*n.z)+uSH[6]*(3.*n.z*n.z-1.)+uSH[7]*(n.x*n.z)+uSH[8]*(n.x*n.x-n.y*n.y)); }
vec3 film(vec3 c){ // AgX, as the renders use
  c *= EXPO;
  c = mat3(.842479062253094,.0423282422610123,.0423756549057051,.0784335999999992,.878468636469772,.0784336,.0792237451477643,.0791661274605434,.879142973793104)*max(c,1e-7);
  vec3 x = clamp((log2(c)+12.47393)/16.5, 0., 1.), x2 = x*x, x4 = x2*x2; x = 15.5*x4*x2-40.14*x4*x+31.96*x4-6.868*x2*x+.4298*x2+.1191*x-.00232;
  float l = dot(x, vec3(.2126,.7152,.0722)); x = pow(max(x,0.), vec3(1.32)); x = l+1.08*(x-l);
  return clamp(mat3(1.19687900512017,-.0528968517574562,-.0529716355144438,-.0980208811401368,1.15190312990417,-.0980434501171241,-.0990297440797205,-.0989611768448433,1.15107367264116)*x, 0., 1.); }
vec4 around(vec3 p, vec3 n){ vec3 q = (p+n*170.-uAmbO)*uAmbS, e = clamp((abs(q-.5)-.485)*66.,0.,1.); vec4 a = texture(uAmb, q); a.xyz = a.xyz*2.-1.; return mix(a, vec4(0.,0.,0.,1.), max(e.x,max(e.y,e.z))); } // xyz: from where light can come, w: how much of the room is seen
float lamp(vec3 p, vec3 n){
  vec3 q = (uLamp*vec4(p+n*uAmbM.z,1.)).xyz*.5+.5; if(q.x<0.||q.y<0.||q.x>1.||q.y>1.||q.z>1.) return 1.; float s = 0., e = uAmbM.y; q.z -= .0004;
  s += texture(uShade, vec3(q.xy+vec2(-e,-.4*e),q.z)); s += texture(uShade, vec3(q.xy+vec2(.4*e,-e),q.z)); s += texture(uShade, vec3(q.xy+vec2(e,.4*e),q.z)); s += texture(uShade, vec3(q.xy+vec2(-.4*e,e),q.z)); return s*.25; }
vec3 lit(vec3 base, float rough, float metal, vec3 n, vec3 v, vec3 p, float ao, float near, float coat, vec3 glow){ // near: 1 where a cut has just let the light in
  float nv = max(dot(n,v),.02), r = clamp(rough,.05,1.); vec3 f0 = mix(vec3(.04), base, metal), rd = reflect(-v,n); vec4 a = around(p,n);
  float see = clamp(a.w+.667*dot(a.xyz,n),0.,1.), seeR = clamp(a.w+dot(a.xyz,rd),0.,1.); float k = max(near,uAmbM.x); see = mix(see,1.,k*.85)*ao; seeR = mix(seeR,1.,k*.8)*ao; see = .04+.96*see*sqrt(see); seeR = .06+.94*mix(seeR,see,r*.6);
  vec4 t = r*vec4(-1.,-.0275,-.572,.022)+vec4(1.,.0425,1.04,-.04); float g = min(t.x*t.x, exp2(-9.28*nv))*t.x+t.y; vec2 ab = vec2(-1.04,1.04)*g+t.zw;
  vec3 c = base*(1.-metal)*dull(n)*see+room(rd,r)*(f0*ab.x+ab.y)*seeR; if(coat>0.) c = c*(1.-coat*.06)+room(rd,.08)*seeR*coat*(.045+.7*pow(1.-nv,5.));
  float nl = dot(n,uKeyD.xyz); if(nl>0.){ float s = lamp(p,n); if(s>0.){ vec3 h = normalize(uKeyD.xyz+v); float nh = max(dot(n,h),0.), al = max(r*r,.02), d = nh*nh*(al*al-1.)+1., D = al*al/(3.14159*d*d), V = .25/mix(nl*nv*2.,nl+nv,al); vec3 F = f0+(1.-f0)*pow(1.-max(dot(h,v),0.),5.); c += uKeyC.rgb*nl*s*(base*(1.-metal)*.3183+min(D*V,24.)*F); } }
  return c+glow;
}
`;
const SURF = SF.GLSL ? '#define FULL\n'+SF.GLSL : `
struct Surf { vec3 base; float rough; float metal; vec3 n; float ao; float coat; vec3 glow; };
void surface(int mat, vec3 pl, vec3 nl, vec3 pw, float seed, float mmpp, inout Surf s){ s.base *= .93+.14*seed; }
`;
export const mainF = low => HEAD+(low ? '#define SURF_LOW\n' : '')+GONE+LIGHT+`
uniform sampler2D uNoise, uMat; uniform vec3 uEye; uniform float uPx; uniform vec2 uDim; uniform int uCream, uClad; uniform vec4 uFire[14]; uniform int uBurn; // per cylinder: its Y, crown height, brightness
in highp vec3 pW; in vec3 pN; in highp vec3 pL; in vec3 pLn; flat in int fMat; flat in float fSeed, fKeep; flat in vec4 fLit, fAx; out vec4 o;
`+SURF+`
void main(){
  if(fKeep<.5 && gone(pW) || fKeep>1.001 && fract(52.9829189*fract(dot(floor(gl_FragCoord.xy),vec2(.06711056,.00583715))))<fKeep-1.) discard; vec3 v = uEye-pW; float dist = length(v); v /= dist; vec4 m = texelFetch(uMat, ivec2(fMat,0), 0), m2 = texelFetch(uMat, ivec2(fMat,1), 0);
  Surf s; s.base = m.rgb; s.rough = m.a; s.metal = m2.r; s.n = normalize(pLn); s.ao = 1.; s.coat = 0.; s.glow = m.rgb*m2.g; vec3 n0 = s.n;
  vec3 n = normalize(pN);
#ifdef FULL
  surfAx = fAx; surfN = n;
#endif
  if(fSeed<0.){ if(fMat==uCream) s.base = vec3(.62,.635,.545); s.rough += .1; } // the room is painted once, without wear
  else { surface(fMat, pL, n0, pW, fSeed, dist*uPx, s);
  if(fMat==uClad) s.base = mix(s.base, vec3(.8,.81,.82), .4); // galvanised sheet
#ifdef FULL
  n = normalize(n+surfWorld(s.n-n0, pL, pW));
#endif
  }
  float near = 0.; if(uCut[0].w<1e8 && fSeed>=0.){ float e = max(uCut[0].w-dot(uCut[0].xyz,pW), uCut[1].w-dot(uCut[1].xyz,pW)); near = exp(-max(e,0.)/900.); }
  vec3 c = lit(s.base, s.rough, s.metal, n, v, fSeed<0. ? vec3(1e6) : pW, s.ao, near, s.coat, s.glow);
  if(uBurn>0 && pW.z>5000. && abs(pW.x)<900.) for(int i=0;i<14;i++) if(uFire[i].z>0.){ vec3 q = pW-vec3(0.,uFire[i].x,max(uFire[i].y+260.,8560.)); float r = length(q.xy); if(r<640. && pW.z>uFire[i].y-120. && pW.z<9050.){ float e = uFire[i].z/(1.+dot(q,q)/60000.)*smoothstep(640.,470.,r); c += (s.base+.12)*vec3(9.,3.1,.75)*e*(.35+.65*max(0.,dot(n,normalize(-q)))); } }
  if(fLit.a>.5) c = mix(c, c*.5+fLit.rgb*(.35+.9*pow(1.-max(dot(n,v),0.),2.)), min(1.,(fLit.a-.5)*2.)); else c = mix(c, vec3(dot(c,vec3(.3,.6,.1)))*.35+.06, uDim.x*(1.-fLit.a*2.));
  o = vec4(film(c), fSeed<0. ? 0. : 1.); // the room takes no soft shade afterwards
}
`;
export const shadeV = () => HEAD+PLACE+`out highp vec3 pW; flat out float fKeep; void main(){ place(); fKeep = gKeep; pW = vWp; gl_Position = uVP*vec4(vWp,1.); }`;
export const shadeF = HEAD+GONE+`in highp vec3 pW; flat in float fKeep; void main(){ if(fKeep<.5 && gone(pW)) discard; }`;
// the panorama blurred for one roughness
export const blurF = HEAD+`uniform sampler2D uCol; uniform float uR; in vec2 uv; out vec4 o;
vec3 src(vec3 d, float l){ vec2 q = vec2(atan(d.x,-d.y)*.15915494+.5, acos(clamp(d.z,-1.,1.))*.31830989); vec3 e = textureLod(uCol,q,l).rgb; e *= e; return e/(1.0039-e); }
void main(){ float a = (uv.x-.5)*6.2831853, b = uv.y*3.14159265; vec3 n = vec3(sin(a)*sin(b), cos(a)*sin(b), cos(b)); if(uR<.01){ o = vec4(src(n,0.),1.); return; } vec3 t = normalize(cross(abs(n.z)<.9?vec3(0,0,1):vec3(1,0,0),n)), u = cross(n,t), c = vec3(0); float w = 0., al = uR*uR; for(int i=0;i<96;i++){ float e = (float(i)+.5)/96., ph = float(i)*2.399963, ct = sqrt((1.-e)/(1.+(al*al-1.)*e)), st = sqrt(1.-ct*ct); vec3 h = t*cos(ph)*st+u*sin(ph)*st+n*ct, l = 2.*ct*h-n; float nl = dot(n,l); if(nl>0.){ c += min(src(l, 1.+uR*4.), vec3(40.))*nl; w += nl; } } o = vec4(c/max(w,1e-4),1.); }`;
export const pickV = () => HEAD+PLACE+`flat out uint fP; flat out float fKeep; out highp vec3 pW; flat out highp vec3 fN; void main(){ place(); fKeep = gKeep; pW = vWp; fN = vWn; fP = uint(gPiece); gl_Position = uVP*vec4(vWp,1.); }`;
export const pickF = () => HEAD+GONE+`flat in uint fP; flat in float fKeep; in highp vec3 pW; flat in highp vec3 fN; uniform vec3 uEye; layout(location=0) out highp uvec4 o; void main(){ if(fKeep<.5 && gone(pW)) discard; vec3 n = normalize(cross(dFdx(pW),dFdy(pW))); if(dot(n,uEye-pW)<0.) n = -n; o = uvec4(fP+1u, floatBitsToUint(distance(pW,uEye)), uint((n.x*.5+.5)*1023.)|uint((n.y*.5+.5)*1023.)<<10|uint((n.z*.5+.5)*1023.)<<20, 0u); }`;
// the same without anything else: which piece is in front
export const whoV = () => HEAD+PLACE+`flat out uint fP; flat out float fKeep; out highp vec3 pW; void main(){ place(); fKeep = gKeep; pW = vWp; fP = uint(gPiece)+1u; gl_Position = uVP*vec4(vWp,1.); }`;
export const whoF = () => HEAD+GONE+`flat in uint fP; flat in float fKeep; in highp vec3 pW; out highp uvec4 o; void main(){ if(fKeep<.5 && gone(pW)) discard; o = uvec4(fP&255u, (fP>>8)&255u, fP>>16, 255u); }`;
// cut faces: only pieces that cross the plane are drawn, back faces add and front faces subtract; what is left over is inside a solid
export const capV = () => HEAD+PLACE+`uniform sampler2D uMat; out highp vec3 pW; flat out vec4 fC; void main(){ place(); pW = vWp; float h = 1.+floor(fract(float(gPiece)*.7548776662)*7.); fC = vec4(1., texelFetch(uMat, ivec2(int(gK1.x),1),0).ba, h); gl_Position = uVP*vec4(vWp,1.); }`;
export const capF = () => HEAD+`uniform vec4 uPlane; in highp vec3 pW; flat in vec4 fC; out vec4 o; void main(){ if(dot(uPlane.xyz,pW)>uPlane.w) discard; o = gl_FrontFacing ? -fC : fC; }`;
export const quadV = HEAD+`out vec2 uv; void main(){ vec2 p = vec2((gl_VertexID<<1)&2, gl_VertexID&2); uv = p; gl_Position = vec4(p*2.-1.,0.,1.); }`;
export const faceF = () => HEAD+LIGHT+`
uniform sampler2D uCap, uNoise; uniform vec4 uPlane, uOther; uniform mat4 uVP; uniform vec3 uEye, uRx, uRy, uRz; uniform vec2 uRes; uniform float uPx; in vec2 uv; out vec4 o;
void main(){
  vec4 c = texelFetch(uCap, ivec2(gl_FragCoord.xy), 0); if(c.r<.5) discard; vec3 d = uRz+uRx*(uv.x*2.-1.)+uRy*(uv.y*2.-1.); float t = (uPlane.w-dot(uPlane.xyz,uEye))/dot(uPlane.xyz,d); if(t<=0.) discard; vec3 p = uEye+d*t; if(dot(uOther.xyz,p)<=uOther.w) discard;
  vec4 h = uVP*vec4(p,1.); gl_FragDepth = clamp(h.z/h.w*.5+.5,0.,1.); float e = 0.; ivec2 q = ivec2(gl_FragCoord.xy); for(int i=0;i<4;i++){ vec4 b = texelFetch(uCap, clamp(q+ivec2(i==0?1:i==1?-1:0, i==2?1:i==3?-1:0), ivec2(0), ivec2(uRes)-1), 0); e += step(.5, abs(b.a-c.a)+abs(b.r-c.r)); }
  float st = clamp(c.g/c.r,0.,1.), br = clamp(c.b/c.r,0.,1.), mm = t*length(d)*uPx; vec3 u = abs(uPlane.x)>.7 ? p.yzx : abs(uPlane.y)>.7 ? p.xzy : p.xyz; float w = .5+.5*sin((u.x+u.y)*6.2832/9.), hatch = mix(.5, w, clamp(1.5-mm/2.5,0.,1.)); vec4 z = texture(uNoise, u.xy/900.), z2 = texture(uNoise, u.xy/90.);
  vec3 base = mix(vec3(.34,.036,.024)*(.88+.24*z.r), vec3(.60,.60,.59)*(.86+.2*hatch), st); base = mix(base, vec3(.72,.45,.20), br); float metal = max(st,br), rough = mix(.52+.12*z2.g, .30+.12*z.g, metal);
  vec3 n = uPlane.xyz, v = -normalize(d); vec3 k = lit(base, rough, metal*.85, n, v, p, .95, 1., 0., vec3(0)); k *= 1.-.17*min(e,3.); o = vec4(film(k),1.);
}`;
export const backF = HEAD+LIGHT+`uniform mat4 uVP; uniform sampler2D uNoise; uniform vec3 uEye, uRx, uRy, uRz; uniform float uPx, uHall; in vec2 uv; out vec4 o;
void main(){ vec3 d = normalize(uRz+uRx*(uv.x*2.-1.)+uRy*(uv.y*2.-1.)); vec3 c = room(d, uHall>.5 ? .3 : .8); gl_FragDepth = 1.;
  if(uHall>.5 && d.z<0. && uEye.z>-1860.){ float t = (-1860.-uEye.z)/d.z; vec3 p = uEye+d*t; vec2 h = step(abs(p.xy-vec2(0.,11850.)), vec2(2300.,13950.)); bool pit = h.x*h.y>.5; if(pit){ t = (-2700.-uEye.z)/d.z; p = uEye+d*t; }
    if(p.x>-9200. && p.x<12200. && p.y>-9600. && p.y<31500.){ // the deck: green paint worn to steel where people walk, plates 1.2 by 2.4 m
      vec4 z = texture(uNoise, p.xy/2600.), z2 = texture(uNoise, p.xy/310.); vec2 g = p.xy/vec2(1200.,2400.), j = (.5-abs(fract(g)-.5))*vec2(1200.,2400.); float mm = t*uPx, plate = fract(sin(dot(floor(g),vec2(12.9,78.2)))*43758.5), seam = (1.-smoothstep(2.,3.+mm,min(j.x,j.y)))*min(1.,5./mm), wear = smoothstep(.52,.72,z.r*.55+z2.g*.45)*.6;
      vec3 b = mix(vec3(.085,.150,.115), vec3(.070,.125,.098), plate); b = mix(b, vec3(.30,.295,.285), wear); b *= 1.-.75*seam; if(pit) b = vec3(.10,.035,.022)*(.6+z.r); vec4 q = uVP*vec4(p,1.); gl_FragDepth = clamp(q.z/q.w*.5+.5,0.,1.); c = lit(b, .34+.25*z2.r+.0002*mm, wear*.8, vec3(0.,0.,1.), -d, p, pit ? .35 : 1., 0., 0., vec3(0.)); } }
  o = vec4(film(c),1.); }`;
const DEPTH = `uniform sampler2D uDep; uniform vec2 uRes, uNF; uniform float uTan; float dz(vec2 p){ float d = textureLod(uDep,p,0.).r*2.-1.; return 2.*uNF.x*uNF.y/(uNF.y+uNF.x-d*(uNF.y-uNF.x)); }\n`;
// soft shade in the hollows, from depth alone, at half size; the turning of its samples repeats every 4 by 4 points and is averaged away afterwards
export const aoF = HEAD+DEPTH+`in vec2 uv; out vec4 o; void main(){ vec2 full = vec2(textureSize(uDep,0)), at = (floor(gl_FragCoord.xy)*2.+.5)/full; float z = dz(at), a = 0.; if(z<uNF.y*.9){ ivec2 g = ivec2(gl_FragCoord.xy)&3; float r0 = float(((g.x+g.y*4)*7)&15)/16.*6.2832; vec2 px = 2./full; float iz = 1./z, r = 1./dz(at+vec2(px.x,0.))-iz, l = iz-1./dz(at-vec2(px.x,0.)), u = 1./dz(at+vec2(0.,px.y))-iz, d = iz-1./dz(at-vec2(0.,px.y)); float zx = abs(r)<abs(l)?r:l, zy = abs(u)<abs(d)?u:d;
  for(int i=0;i<AOS;i++){ float k = (float(i)+.5)/float(AOS), an = r0+float(i)*2.399963, R = 2.+uRes.y*.05*k*k; vec2 of = floor(vec2(cos(an),sin(an))*R+.5); float s = 1./max(iz+zx*of.x+zy*of.y,1e-7)-dz(at+of*px), w = z*uTan*2./uRes.y*R+z*.0012; a += clamp(s/w-.1,0.,1.)*clamp(2.-s/w*.55,0.,1.); } a /= float(AOS); } o = vec4(1.-clamp(a*1.6,0.,.88), 0., 0., 1.); }`;
export const postF = HEAD+DEPTH+`
uniform sampler2D uCol, uCap; uniform float uAO, uGrain; in vec2 uv; out vec4 o;
void main(){
  vec4 c = texture(uCol,uv); if(uAO>0.){ vec2 e = 2./uRes; float a = textureLod(uCap,uv+e*vec2(-1.,-1.),0.).r+textureLod(uCap,uv+e*vec2(1.,-1.),0.).r+textureLod(uCap,uv+e*vec2(-1.,1.),0.).r+textureLod(uCap,uv+e*vec2(1.,1.),0.).r; c.rgb *= mix(1., a*.25, uAO*c.a); }
  float n = fract(52.98*fract(dot(gl_FragCoord.xy+uGrain,vec2(.0671,.00584)))); c.rgb += (n-.5)/255.; vec2 q = uv-.5; c.rgb *= 1.-.22*dot(q,q); o = vec4(c.rgb,1.);
}`;
export const markV = HEAD+`layout(location=0) in vec4 aP; layout(location=1) in vec4 aC; uniform mat4 uVP; uniform vec3 uRx, uRy; uniform float uMin; out vec2 q; out vec4 c; void main(){ q = vec2(gl_VertexID&1, gl_VertexID>>1)*2.-1.; vec4 h = uVP*vec4(aP.xyz,1.); float r = max(aP.w, uMin*h.w); gl_Position = uVP*vec4(aP.xyz+(normalize(uRx)*q.x+normalize(uRy)*q.y)*r,1.); c = aC; }`;
export const markF = HEAD+`in vec2 q; in vec4 c; uniform float uGhost; out vec4 o; void main(){ float r = dot(q,q); if(r>1.) discard; float z = sqrt(1.-r); vec3 k = c.rgb*(.55+.6*z)+.35*pow(max(0.,dot(normalize(vec3(q,z)),normalize(vec3(-.4,.6,.7)))),14.); o = vec4(k, c.a*uGhost*smoothstep(1.,.75,r)); }`;
