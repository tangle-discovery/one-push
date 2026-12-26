// Surfaces of the engine in the browser: the same family as dense/materials.py, true to scale, without a single picture file.
//
// HOW TO CALL (WebGL 2, millimetres, Z up, colours linear)
//   import * as SF from './surfaces.js'
//   SF.NAMES                      list of surfaces; a surface's number is its place in it
//   SF.cousin('sub.kind', 'steel') -> name to use: a liner gets its honing, a crank web its cutter tracks (same rules as the pictures). Unknown names give 'cast_paint'
//   SF.TABLE[name]                { base:[r,g,b], rough, metal, glow, steel, brass }   steel / brass: how a cut face through it looks (1 = bright metal)
//   SF.matTexture()               { w, h:2, data:Float32Array }: row 0 = base rgb, rough; row 1 = metal, glow, steel, brass  (what uMat wants)
//   SF.volume()                   { size, data:Uint8Array RGBA }: one block of noise with its own slopes. Upload once as TEXTURE_3D RGBA8, REPEAT on all three axes,
//                                 LINEAR_MIPMAP_LINEAR / LINEAR, generateMipmap, bind to `uniform sampler3D uVol`. Its mipmaps are what makes detail fade with distance: nothing shimmers
//   SF.measure(P, stride, I, at, nt, vb, lo, step) -> [cx, cy, cz, code]   axis of a turned kind, once per kind when it is unpacked; hand it to the shader as a flat varying
//   SF.GLSL                       put it into the fragment shader after the precision lines (needs `precision highp sampler3D`). It gives:
//       struct Surf { vec3 base; float rough; float metal; vec3 n; float ao; float coat; vec3 glow; };
//       vec4 surfAx;              set it to the four numbers of measure() before the call; left alone, the part counts as not turned
//       vec3 surfN;               world normal; left alone it is taken from the slope of pw on the screen
//       void surface(int mat, vec3 pl, vec3 nl, vec3 pw, float seed, float mmpp, inout Surf s)      pl, nl: the point and normal in the part's own frame; pw: in the world; seed 0..1 per piece; mmpp: millimetres per pixel there
//       vec3 surfWorld(vec3 dn, vec3 pl, vec3 pw)      turns a small change of the local normal into the world:   n = normalize(pN + surfWorld(s.n - nl, pL, pW));
//       s.coat: 0..1 wet oil or lacquer over it (add a sharp reflection of strength .04 * coat)
//   Cost: 4 to 6 reads of one 128 kB texture a pixel; with `#define SURF_LOW` before it, 3.
// Three.js: material(THREE, name) at the end gives a MeshStandardMaterial with the same programme inside (local units millimetres, or pass {unit: 1000} if the geometry is in metres).

const G = [.120, .216, .101];                                        // one tin of green for the whole engine
// name: base colour, rough, metal, family, and by family what follows
//   paint: { cast: sand skin under it, dirt, rail: rubbed by hands }      metal: { ring: turning marks, mill: cutter arcs, grain, tar: tarnish, tcol, film: oil, scale: forging skin, hatch, soot }
const M = {
  cast: [[.185, .176, .166], .52, 1, 'metal', { grain: 1, tar: .35, tcol: [.10, .07, .05] }], cast_paint: [G, .24, 0, 'paint', { cast: 1, dirt: 1 }], paint_grey: [[.36, .375, .365], .30, 0, 'paint', { dirt: .8 }], paint_green: [G, .22, 0, 'paint', { dirt: 1 }], paint_cream: [[.46, .435, .385], .27, 0, 'paint', { dirt: 1 }],
  paint_red: [[.36, .024, .016], .23, 0, 'paint', { dirt: .8 }], paint_yellow: [[.48, .185, .0035], .26, 0, 'paint', { dirt: .6 }], paint_white: [[.36, .335, .27], .27, 0, 'paint', { dirt: .9 }], rail_yellow: [[.48, .185, .0035], .26, 0, 'paint', { dirt: .6, rail: .55 }], rail_green: [G, .23, 0, 'paint', { dirt: 1, rail: .7 }],
  turned: [[.365, .355, .340], .36, 1, 'metal', { ring: 1, mill: 1, film: .45, tar: .2 }], ground: [[.40, .39, .372], .26, 1, 'metal', { ring: .5, film: .5, tar: .15 }], chrome: [[.50, .505, .515], .13, 1, 'metal', { ring: .1 }], forged: [[.155, .143, .128], .38, 1, 'metal', { ring: .6, mill: 1, film: .4, scale: .75 }], web_steel: [[.225, .213, .196], .42, 1, 'metal', { ring: .7, mill: 1, film: .28 }],
  steel: [[.29, .282, .272], .38, 1, 'metal', { film: .12, tar: .45, tcol: [.135, .118, .105] }], stainless: [[.44, .43, .41], .37, 1, 'metal', { ring: .25, tar: .2, tcol: [.26, .23, .19] }], stainless_hot: [[.33, .285, .235], .32, 1, 'metal', { tar: .5, tcol: [.20, .145, .10] }], galv: [[.33, .34, .345], .43, .84, 'zinc', {}], grating_galv: [[.33, .34, .345], .43, .84, 'zinc', { walk: 1 }],
  black_bolt: [[.052, .049, .048], .32, 1, 'metal', { film: .45, tar: .25, tcol: [.085, .045, .026] }], zinc_bolt: [[.43, .42, .375], .29, 1, 'metal', { tar: .55, tcol: [.215, .165, .095] }], liner: [[.250, .243, .232], .42, 1, 'metal', { ring: .7, film: .5, hatch: 1 }], crown_steel: [[.33, .315, .295], .35, 1, 'metal', { ring: .8, soot: 1, film: .2 }], nut_oiled: [[.150, .142, .132], .28, 1, 'metal', { ring: .6, film: .75, tar: .4, tcol: [.07, .048, .032] }], weld_steel: [[.19, .165, .14], .36, .92, 'metal', { grain: .5, tar: .6, tcol: [.105, .082, .066] }],
  brass: [[.58, .39, .145], .24, 1, 'metal', { ring: .3, tar: .7, tcol: [.20, .125, .048] }], bronze: [[.46, .275, .125], .28, 1, 'metal', { ring: .4, tar: .6, tcol: [.145, .085, .045] }], copper: [[.300, .135, .080], .32, 1, 'metal', { tar: .6, tcol: [.130, .057, .036] }], white_metal: [[.52, .51, .49], .35, 1, 'metal', { ring: .3, tar: .35, tcol: [.28, .265, .245] }],
  rubber: [[.022, .022, .023], .60, 0, 'dull', { chalk: .45 }], gasket: [[.10, .15, .13], .75, 0, 'dull', {}], cladding: [[.64, .643, .645], .25, 1, 'sheet', {}], lagging: [[.47, .43, .36], .70, 0, 'cloth', {}], glass: [[.10, .13, .13], .05, 0, 'plain', {}], dial: [[.80, .80, .77], .35, 0, 'dial', {}], plate_text: [[.60, .60, .59], .32, 1, 'plate', {}],
  cable_black: [[.019, .019, .021], .46, 0, 'dull', { chalk: .30 }], cable_grey: [[.21, .213, .215], .48, 0, 'dull', {}], hose: [[.30, .29, .28], .36, 1, 'braid', {}], plastic_red: [[.42, .020, .014], .34, 0, 'dull', {}], plastic_black: [[.027, .027, .029], .38, 0, 'dull', {}], cap_yellow: [[.24, .135, .024], .56, 0, 'dull', { chalk: .35 }],
  lamp_glow: [[1, .95, .86], .5, 0, 'plain', { glow: 3 }], hot_steel: [[.125, .102, .086], .44, .85, 'metal', { grain: .4, tar: .5, tcol: [.15, .075, .040] }], oil: [[.030, .016, .005], .06, 0, 'plain', { coat: 1 }], cutface_red: [[.200, .0090, .0062], .45, 0, 'plain', {}], cutface_steel: [[.41, .403, .39], .42, 1, 'metal', {}],
  cap_black: [[.082, .078, .074], .37, 1, 'metal', { film: .4, tar: .25, tcol: [.060, .042, .030] }], rod_ground: [[.44, .432, .418], .22, 1, 'metal', { ring: .25, film: .3 }], drawn: [[.47, .465, .45], .42, .95, 'metal', { tar: .22, tcol: [.32, .30, .27] }], cover_forged: [[.120, .114, .107], .44, 1, 'metal', { film: .25 }]
};
export const NAMES = Object.keys(M);
export const TABLE = Object.fromEntries(NAMES.map(n => { const [base, rough, metal, fam, p] = M[n], yellow = /brass|bronze|copper/.test(n); return [n, { base, rough, metal, glow: p.glow ?? 0, steel: metal > .5 && !yellow && n !== 'cladding' && !/^cast$/.test(n) ? 1 : 0, brass: yellow ? 1 : 0, family: fam, ...p }]; }));
const RULES = [[/^block\.cylinder_liner/, 'turned', 'liner'], [/^shaft\.crank_web/, 'forged', 'web_steel'], [/^piston\.crown_/, 'turned', 'crown_steel'], [/weld/, 'steel', 'weld_steel'], [/^(exhaust|turbo|valve)\..*bellows/, 'stainless', 'stainless_hot'], [/^cover\.(stud_cap|cock_guard)/, 'paint_yellow|cast_paint|paint_green|cap_yellow', 'cap_black'], [/^cover\.cylinder_cover/, 'forged', 'cover_forged'], [/^piston\.piston_rod$/, 'ground', 'rod_ground'], [/^(?!.*(flange|weld|collar|clip|cap|clamp|nut|seat|spacer|strut|slot_edge|circlip|tray|reducer|rivet|hose|screw)).*(pipe|tube|oil_[a-d]$|fuel_(return|supply)|steam_tracing|quill(?!_nonreturn))/, 'steel|stainless', 'drawn'], [/^cover\.(hydraulic_stud_nut|cover_stud|stud_washer)/, 'turned', 'nut_oiled'], [/^cover\.(cover_stud|stud_washer)/, 'ground', 'nut_oiled'], [/grating|tread/, 'galv', 'grating_galv'], [/rail/, 'paint_yellow', 'rail_yellow'], [/^gallery\..*rail/, 'paint_green', 'rail_green']];
export function cousin(piece, name) { for (const [re, a, b] of RULES) if (a.split('|').includes(name) && re.test(piece)) return b; return M[name] ? name : 'cast_paint'; }
export function matTexture() { const w = NAMES.length, data = new Float32Array(w * 8); NAMES.forEach((n, i) => { const t = TABLE[n]; data.set([...t.base, t.rough], i * 4); data.set([t.metal, t.glow, t.steel, t.brass], (w + i) * 4); }); return { w, h: 2, data }; }

// one block of smooth noise, 32 steps a side, that repeats without a seam. r: height, gba: its slope along x, y, z
let vol; export function volume() {
  if (vol) return vol; const N = 32, R = new Float32Array(N * N * N); let s = 7; const rnd = () => (s = Math.imul(s ^ s >>> 15, 0x2c1b3c6d) + 0x9e3779b9 | 0, ((s ^ s >>> 13) >>> 0) / 4294967296);
  for (const [c, amp] of [[8, 1], [16, .45]]) { const L = new Float32Array(c * c * c).map(rnd), q = N / c, at = (x, y, z) => L[(x % c) + (y % c) * c + (z % c) * c * c]; let i = 0; for (let z = 0; z < N; z++) for (let y = 0; y < N; y++) for (let x = 0; x < N; x++, i++) { const X = x / q | 0, Y = y / q | 0, Z = z / q | 0, f = t => t * t * (3 - 2 * t), u = f(x / q - X), v = f(y / q - Y), w = f(z / q - Z), l = (a, b, t) => a + (b - a) * t; R[i] += amp * (l(l(l(at(X, Y, Z), at(X + 1, Y, Z), u), l(at(X, Y + 1, Z), at(X + 1, Y + 1, Z), u), v), l(l(at(X, Y, Z + 1), at(X + 1, Y, Z + 1), u), l(at(X, Y + 1, Z + 1), at(X + 1, Y + 1, Z + 1), u), v), w) - .5); } }
  let dev = 0; for (const x of R) dev += x * x; dev = Math.sqrt(dev / R.length); const data = new Uint8Array(N * N * N * 4), id = (x, y, z) => ((x + N) % N) + ((y + N) % N) * N + ((z + N) % N) * N * N, b = x => Math.max(0, Math.min(255, Math.round(x)));
  for (let z = 0, i = 0; z < N; z++) for (let y = 0; y < N; y++) for (let x = 0; x < N; x++, i++) { data[i * 4] = b(127.5 + R[i] / dev * .17 * 255); [[1, 0, 0], [0, 1, 0], [0, 0, 1]].forEach((d, k) => { data[i * 4 + 1 + k] = b(127.5 + (R[id(x + d[0], y + d[1], z + d[2])] - R[id(x - d[0], y - d[1], z - d[2])]) / 2 / dev * .17 * N / 16 * 255); }); }
  return vol = { size: N, data };                                    // height = r, mean .5, spread .17; slope per period = (g - .5) * 16
}

// axis of a turned part, for the three directions of its own frame only (all kinds in the kit are built so). -> centre and code: 0, 1, 2 = turned about x, y, z; 3 = not turned; plus size / 20000
export function measure(P, stride, I, at, nt, vb = 0, lo = [0, 0, 0], step = 1) {
  const n = Math.min(nt, 260), F = [], g = (i, d) => lo[d] + P[(I[at + i] - vb) * stride + d] * step, a = [Infinity, Infinity, Infinity], b = [-Infinity, -Infinity, -Infinity];
  for (let k = 0; k < n; k++) { const t = Math.floor((k + .5) * nt / n) * 3, p = [0, 1, 2].map(j => [g(t + j, 0), g(t + j, 1), g(t + j, 2)]), u = p[1].map((x, d) => x - p[0][d]), v = p[2].map((x, d) => x - p[0][d]), w = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]], l = Math.hypot(...w); for (const q of p) for (let d = 0; d < 3; d++) { if (q[d] < a[d]) a[d] = q[d]; if (q[d] > b[d]) b[d] = q[d]; } if (l > 1e-9) F.push([(p[0][0] + p[1][0] + p[2][0]) / 3, (p[0][1] + p[1][1] + p[2][1]) / 3, (p[0][2] + p[1][2] + p[2][2]) / 3, w[0] / l, w[1] / l, w[2] / l, l]); }
  const size = Math.max(b[0] - a[0], b[1] - a[1], b[2] - a[2], 1), mid = [0, 1, 2].map(d => (a[d] + b[d]) / 2); let best = [...mid, 3], top = .55;
  for (let k = 0; k < 3; k++) { const i = (k + 1) % 3, j = (k + 2) % 3, W = F.filter(f => Math.abs(f[3 + k]) < .985), all = W.reduce((s, f) => s + f[6], 0), tot = F.reduce((s, f) => s + f[6], 0); if (W.length < 6 || all < .04 * tot) continue; let c = [mid[i], mid[j]];
    for (let r = 0; r < 4; r++) { let A = 0, B = 0, C = 0, D = 0, E = 0; for (const f of W) { const ni = f[3 + i], nj = f[3 + j], e = Math.abs((f[i] - c[0]) * nj - (f[j] - c[1]) * ni) / size, w = f[6] / (r ? .003 + e : 1), h = f[i] * nj - f[j] * ni; A += w * nj * nj; B -= w * nj * ni; C += w * ni * ni; D += w * nj * h; E -= w * ni * h; } const q = A * C - B * B; if (Math.abs(q) < 1e-9 * (A + C) * (A + C)) { c = null; break; } c = [(D * C - E * B) / q, (A * E - B * D) / q]; }
    if (!c) continue; let ok = 0; for (const f of W) if (Math.abs((f[i] - c[0]) * f[3 + j] - (f[j] - c[1]) * f[3 + i]) < .012 * size && Math.abs(f[3 + i] * f[3 + j]) >= 0) ok += f[6]; const flat = new Set(W.map(f => Math.round(f[3 + i] * 5) + 20 * Math.round(f[3 + j] * 5))).size < 7; if (!flat && ok / all > top) { top = ok / all; best = [...mid, k]; best[i] = c[0]; best[j] = c[1]; } }
  best[3] += Math.min(.95, size / 20000); return best;
}

const FAM = { plain: 0, paint: 1, metal: 2, sheet: 3, zinc: 4, cloth: 5, braid: 6, dull: 7, dial: 8, plate: 9 }, f = x => { const s = (+x).toFixed(3); return s; }, arr = (type, list) => `${type}[${list.length}](${list.join(',')})`, T = NAMES.map(n => TABLE[n]);
export const GLSL = `
struct Surf { vec3 base; float rough; float metal; vec3 n; float ao; float coat; vec3 glow; };
uniform sampler3D uVol; vec4 surfAx = vec4(0.,0.,0.,3.); vec3 surfN = vec3(0.); vec3 sfTilt;
const int sfFam[${T.length}] = ${arr('int', T.map(t => FAM[t.family]))};
const vec4 sfA[${T.length}] = ${arr('vec4', T.map(t => `vec4(${[t.ring ?? 0, t.mill ?? 0, t.grain ?? t.cast ?? 0, t.tar ?? 0].map(f)})`))}; // rings, cutter arcs, sand grain, tarnish
const vec4 sfB[${T.length}] = ${arr('vec4', T.map(t => `vec4(${[t.film ?? t.dirt ?? t.chalk ?? 0, t.scale ?? t.rail ?? t.walk ?? 0, t.hatch ?? 0, t.soot ?? t.coat ?? 0].map(f)})`))}; // oil or dirt, scale or rubbing, honing, soot
const vec3 sfC[${T.length}] = ${arr('vec3', T.map(t => `vec3(${(t.tcol ?? t.base.map(x => x * .45)).map(f)})`))};
const mat3 sfR = mat3(0.481835,0.789286,-0.380608,-0.586384,0.613199,0.529283,0.651145,-0.031845,0.758285);                       // the block of noise stands askew to every wall, so that its repeat never lines up
vec4 sfV(vec3 p, float size){ return texture(uVol, sfR*(p/(size*8.))); }                                    // noise with lumps of that size, mm
vec4 sfBump(vec3 p, float size, float high){ vec4 t = sfV(p, size); sfTilt += high*2./size*((t.gba-.5)*sfR); return t; }  // the same, and raises the surface by it (mm)
float sfLine(float s, vec3 dir, float size, float high, float row){ vec4 t = texture(uVol, vec3(s/(size*8.), row, .37)); sfTilt += dir*(high*2./size*(t.g-.5)); return t.r; } // strokes across dir
float sfHash(float x){ return fract(sin(x*12.9898)*43758.547); }
vec3 surfWorld(vec3 d, vec3 pl, vec3 pw){ vec3 a = dFdx(pl), b = dFdy(pl); float aa = dot(a,a), bb = dot(b,b), ab = dot(a,b), q = aa*bb-ab*ab; if(q < 1e-12*aa*bb+1e-30) return vec3(0.); float x = dot(d,a), y = dot(d,b); return dFdx(pw)*((x*bb-y*ab)/q)+dFdy(pw)*((y*aa-x*ab)/q); }
void surface(int mat, vec3 pl, vec3 nl, vec3 pw, float seed, float mmpp, inout Surf s){
  int fam = sfFam[mat]; vec4 A = sfA[mat], B = sfB[mat]; vec3 tc = sfC[mat], base = s.base; sfTilt = vec3(0.); vec3 q = pl+seed*vec3(6170.,2330.,9710.); if(dot(surfN,surfN)<.5) surfN = normalize(cross(dFdx(pw),dFdy(pw)));
  float up = surfN.z, wall = 1.-abs(up); int ax = int(surfAx.w); bool round_ = ax<3; float size = fract(surfAx.w)*20000.; vec3 a = ax==0 ? vec3(1.,0.,0.) : ax==1 ? vec3(0.,1.,0.) : vec3(0.,0.,1.), d = pl-surfAx.xyz; float h = dot(d,a); vec3 rv = d-a*h; float r = length(rv);
  if(fam==0){ s.coat = B.w; if(s.glow.r>0.) return; if(B.w>0.){ sfBump(q, 40., .5); s.n = normalize(nl-(sfTilt-dot(sfTilt,nl)*nl)); } return; }
  vec4 L = sfV(pw, 260.), M = sfV(q, 28.); float big = L.r, med = M.r; // the size of a hand and the size of a thumb
  if(fam==1){ // enamel, brushed on many times
#ifdef SURF_LOW
    float fine = sfV(q, 9.).r;
#else
    float fine = sfBump(q, 6., A.z*.20+.02).r; if(mmpp<1.6) sfBump(q, A.z>0. ? 1.7 : 2.6, A.z*.09+.022);
#endif
    s.base = base*(1.-.24*seed)*mix(vec3(1.), vec3(.80,.77,.68), smoothstep(.40,.72,big)*.45); s.base *= 1.-.06*smoothstep(.42,.75,med);
    vec4 P = sfBump(q, 120., A.z>0. ? 1. : .5); float tu = smoothstep(.655,.665, P.r+(fine-.5)*.10+(med-.5)*.08); s.base = mix(s.base, base*(base.g>base.r*1.2 ? vec3(.78,.90,.80) : vec3(.88,.85,.77)), tu*.8); // another tin
    float al = pw.x*.83+pw.y*1.07; vec4 R = texture(uVol, vec3(al/210., al/571.+.3, pw.z/2900.+al/4700.)); float oil = smoothstep(.72,.96,R.r+(med-.5)*.25)*smoothstep(.52,.74,big)*wall*B.x; s.base = mix(s.base, s.base*vec3(.34,.27,.16), oil);
    float ch = smoothstep(.965,.98, fine*.55+med*.40+big*.35)*B.x; s.base = mix(s.base, vec3(.19,.050,.026), ch*.9);                                                       // knocked through to red primer
    float spat = smoothstep(.80,.86,fine)*smoothstep(.5,.62,big)*B.x; s.base = mix(s.base, vec3(.05,.034,.018), spat*.4);
    float dust = smoothstep(.72,.97,up)*(.12+.34*smoothstep(.40,.66,med*.6+big*.5))*B.x; if(B.y>0.){ float w = smoothstep(.62,.74, up*.18+big*.5+med*.4)*B.y; s.base = mix(s.base, vec3(.24,.20,.155), w*.8); s.metal = w*.5; dust *= .3; }
    s.base = mix(s.base, vec3(.150,.135,.112), dust); s.rough += dust*.6+(med-.5)*.16+(big-.5)*.18-oil*.10-tu*.05; s.coat = oil*.6;
  } else if(fam==2){ // bare metal
    s.base = base*(1.-.24*seed); float k = 0., rgh = (med-.5)*.22;
    if(A.x+A.y>0.){
      if(round_){ vec3 dir = a+(r>.01 ? rv/r : vec3(0.))*1.37; float t = h+1.37*r; k = (sfLine(t, dir, 7., .006*A.x, .2+seed)-.5)*A.x; if(mmpp<1.4){ float f = (sfLine(t, dir, .55, .004*A.x, .6)-.5)*clamp(2.-mmpp*1.4,0.,1.)*A.x; s.base *= 1.+f*.55; rgh += f*.18; } }
      else if(A.y>0.){ vec3 n = abs(nl); vec2 u = n.x>n.y&&n.x>n.z ? d.yz : n.z>n.y ? d.xy : d.xz; float w = clamp(size*.24,14.,170.), v = u.y/w, i = floor(v), e = v-i-.5, t = u.x+w*(sqrt(max(.36-e*e,0.))+i*7.3); vec4 z = texture(uVol, vec3(t/(w*.35), .2, .7)), y = texture(uVol, vec3(t/(w*2.), .6, .1)); k = ((z.r-.5)*.8+(y.r-.5)*.5+(sfHash(i+seed*91.)-.5)*.30)*A.y; if(mmpp<1.4){ float f = (texture(uVol, vec3(t/(w*.07), .7, .4)).r-.5)*clamp(2.-mmpp*1.4,0.,1.)*A.y; s.base *= 1.+f*.5; rgh += f*.15; } }
      else { vec3 n = abs(nl); float v = n.z>.7 ? d.y : d.z; k = (sfLine(v+dot(d,vec3(.004)), n.z>.7?vec3(0.,1.,0.):vec3(0.,0.,1.), 5., .003*A.x, .4)-.5)*A.x; }
      s.base *= 1.-.55*max(k,-.25); rgh += k*.30; }
    if(A.z>0.){ float g = sfBump(q, 14., .55*A.z).r; if(mmpp<2.) sfBump(q, 1.9, .10*A.z); s.base *= 1.-.45*smoothstep(.45,.75,g)*A.z; }
    if(B.y>0.){ float c = smoothstep(.46,.56, big*.6+med*.4)*B.y; s.base = mix(s.base, mix(vec3(.040,.038,.040), vec3(.085,.058,.042), smoothstep(.40,.66,med)), c); rgh += .14*c; sfBump(q, 3., .05*c); }
    if(B.z>0. && round_ && dot(rv,nl)<0.){ float th = atan(rv.x+rv.y*step(1.5,float(2-ax)), ax==2 ? rv.y : rv.z)*r, g1 = sfLine(h*.9+th*.43, a, 2.2, 0., .3), g2 = sfLine(h*.9-th*.43, a, 2.2, 0., .8); s.base *= .72+.56*smoothstep(.30,.50,min(g1,g2)); }
    if(mmpp<1.5 && A.x+A.y+A.z<.05){ float f = (sfBump(q, 1.3, .012).r-.5)*clamp(2.-mmpp*1.3,0.,1.); s.base *= 1.+f*.35; rgh += f*.15; }
    float tn = clamp(smoothstep(.36,.76, big*.6+med*.4)*A.w*1.1,0.,1.); s.base = mix(s.base, tc, tn); rgh += tn*.16;
    float oil = clamp(smoothstep(.40,.68, med*.4+big*.6)*B.x,0.,1.); s.base = mix(s.base, vec3(.070,.046,.026), oil*.55); s.coat = oil*.7;
    if(B.w>0. && nl.z>.3 && surfAx.w>=2.){ float so = clamp(smoothstep(.3,.8,nl.z)*(.5+.6*med),0.,1.)*B.w; s.base = mix(s.base, mix(vec3(.020,.017,.015), vec3(.12,.10,.08), smoothstep(.55,.75,med)), so); rgh += .35*so; s.metal *= 1.-.6*so; }
    float dust = smoothstep(.80,.98,up)*.22; s.base = mix(s.base, vec3(.150,.135,.112), dust); s.rough += rgh+dust*.7; s.metal *= 1.-dust;
  } else if(fam==3){ // aluminium sheet round the insulation: smooth, a few broad hollows, laps
    sfBump(q, 430., 1.); float hol = smoothstep(.72,.84, texture(uVol, q/1500.).r); s.base = base*(1.-.16*seed)*(1.-.10*smoothstep(.45,.75,big)); float lap = 0., st = 0.;
    if(round_){ float len = size, sm = 0.; if(len>1500.){ float P = 950., fx = fract(h/P+seed)*P; lap = 1.-smoothstep(1.2,1.2+max(1.6,mmpp),fx); lap *= clamp(2.4/max(mmpp,.8),0.,1.); st = smoothstep(90.,0.,fx); vec2 k = vec2(fx-20., (fract(atan(ax==0?rv.y:rv.x, ax==2?rv.y:rv.z)*r/120.)-.5)*120.); float rv_ = 1.-smoothstep(3.6,4.6+mmpp,length(k)); s.base *= 1.-.35*rv_*clamp(3./max(mmpp,1.),0.,1.); } else st = smoothstep(110.,0., min(size*.5-abs(h), 200.)); }
    st *= smoothstep(.34,.80,med*.7+big*.3); s.base = mix(s.base, vec3(.14,.092,.050), st*.6); s.base *= 1.-.85*lap; float dust = smoothstep(.55,.98,up)*(.08+.10*smoothstep(.38,.70,med)); s.base = mix(s.base, vec3(.150,.135,.112), dust); s.metal = 1.-max(dust,st*.2); s.rough += (med-.5)*.05+dust*.5+st*.14+hol*.04;
  } else if(fam==4){ // zinc: crystals
    float c = sfV(q*1.7, 5.).r; s.base = base*mix(.84,1.13,smoothstep(.34,.66,c))*(1.-.24*smoothstep(.40,.74,big)); float bl = smoothstep(.62,.92,med*.6+big*.4)*.35; s.base = mix(s.base, vec3(.46,.46,.445), bl); s.metal -= bl*.6; float dust = smoothstep(.75,1.,up)*.28; s.base = mix(s.base, vec3(.150,.135,.112), dust); s.rough += (c-.5)*.25+bl*.2;
    if(B.y>0.){ float w = smoothstep(.7,.98,up)*smoothstep(.42,.60,big)*B.y; s.base = mix(s.base, vec3(.56,.55,.53), w); s.rough -= .20*w; }
  } else if(fam==5){ // glass-cloth mattress: quilted in squares of 100 mm
    float wv = clamp(1.-mmpp/.9,0.,1.); vec3 u = sin(q*3.); s.base = base*(1.+.10*(u.x+u.y+u.z)*wv*.5)*mix(vec3(1.10),vec3(.80,.75,.67),smoothstep(.36,.74,big*.7+med*.3)); vec2 z; vec3 e1, e2;
    if(round_){ e1 = a; e2 = r>.01 ? cross(a,rv/r) : vec3(0.); float R = max(size*.25, r), n = max(3., floor(r/15.915+.5)); z = vec2(h*.01, atan(ax==0?rv.y:rv.x, ax==2?rv.y:rv.z)*n*.159155); if(ax!=1) e2 = -e2; } else { vec3 n = abs(nl); if(n.x>n.y&&n.x>n.z){ e1=vec3(0.,1.,0.); e2=vec3(0.,0.,1.); } else if(n.z>n.y){ e1=vec3(1.,0.,0.); e2=vec3(0.,1.,0.); } else { e1=vec3(1.,0.,0.); e2=vec3(0.,0.,1.); } z = vec2(dot(d,e1),dot(d,e2))*.01; }
    z += (med-.5)*.10; vec2 sw = (fract(z)-.5)*2., ab = abs(sw), p4 = ab*ab*ab*ab, pil = 1.-p4*ab; float fade = clamp(1.6-mmpp/16.,0.,1.); sfTilt -= (e1*(p4.x*sign(sw.x)*pil.y)+e2*(p4.y*sign(sw.y)*pil.x))*.50*fade;
    vec2 ln = smoothstep(vec2(.94-mmpp*.02),vec2(.985),ab); float seam = max(ln.x,ln.y)*fade; s.base = mix(s.base, vec3(.17,.135,.095), seam*.6); s.base = mix(s.base, vec3(.20,.13,.07), smoothstep(.60,.84,big*.75+med*.25)*.45); s.base = mix(s.base, vec3(.150,.135,.112), smoothstep(.5,1.,up)*.3);
  } else if(fam==6){ float wv = clamp(1.6-mmpp/1.2,0.,1.); vec3 u = q*1.1; float w = max(sin(u.x+u.y+u.z), sin(u.x-u.y+u.z)); s.base = mix(base*.8, mix(vec3(.035,.033,.030), base*1.35, smoothstep(-.2,.7,w)), wv); s.rough += (med-.5)*.2; }
  else if(fam==7){ s.base = base*(1.-.35*smoothstep(.40,.72,med)); s.base = mix(s.base, vec3(.105,.100,.095), smoothstep(.45,.72,med*.5+big*.5)*B.x); float dust = smoothstep(.55,1.,up)*(.14+.3*med); s.base = mix(s.base, vec3(.150,.135,.112), dust); s.rough += (med-.5)*.16+dust*.2; }
  else if(fam==8){ vec2 u = ax==0 ? d.yz : ax==1 ? vec2(-d.x,d.z) : d.xy; float R = size*.5, k = length(u)/R, t = fract(atan(-u.x,-u.y)/6.28319+1.), g = (t-.125)/.75, on = step(-.004,g)*step(g,1.004), soft = mmpp/R; vec2 b = vec2(abs(fract(g*10.+.5)-.5)/10., abs(fract(g*50.+.5)-.5)/50.)*4.71*k;
    float ink = max((1.-smoothstep(.022,.022+soft,b.x))*step(.66,k)*step(k,.86), (1.-smoothstep(.010,.010+soft,b.y))*step(.77,k)*step(k,.86))*on; s.base = mix(base, vec3(.55,.02,.015), step(.87,k)*step(k,.94)*step(.82,g)*on); float da = (g-(.28+.42*seed))*4.712, nd = (1.-smoothstep(.014+.03*(1.-k),.014+.03*(1.-k)+soft,abs(k*sin(da))))*step(0.,cos(da))*step(k,.78); s.base = mix(s.base, vec3(.012), max(max(ink,nd),1.-smoothstep(.10,.10+soft,k))); s.coat = .8; }
  else if(fam==9){ vec3 n = abs(nl); vec2 u = n.x>n.y&&n.x>n.z ? d.yz : n.z>n.y ? d.xy : vec2(-d.x,d.z); float W = max(size,20.); vec2 z = u/W; float rows = fract(z.y*14.), row = floor(z.y*14.), let_ = step(.42, sfHash(floor(z.x*74.)+row*17.+floor(z.y*84.)*3.1+seed*99.)), wd = step(.26, sfHash(floor(z.x*13.)+row*7.7+seed*31.)); float ink = step(.28,rows)*step(rows,.74)*step(abs(z.x),.43)*wd*mix(.55,let_,clamp(1.5-mmpp*74./W*1.5,0.,1.)); s.base = mix(base, vec3(.015), ink*.95); s.metal = 1.-ink; s.rough += (med-.5)*.14; }
  s.rough = clamp(s.rough,.05,1.); sfTilt -= dot(sfTilt,nl)*nl; float tl = length(sfTilt); if(tl>.35) sfTilt *= .35/tl; s.n = normalize(nl-sfTilt);
}
`;

// ------------------------------------------------------------------ the same for three.js
export function material(THREE, name, { unit = 1, axis = null, low = false } = {}) {
  name = M[name] ? name : 'cast_paint'; const t = TABLE[name], m = new THREE.MeshStandardMaterial({ color: new THREE.Color().setRGB(...t.base), roughness: t.rough, metalness: t.metal, emissive: new THREE.Color().setRGB(...t.base), emissiveIntensity: t.glow }), id = NAMES.indexOf(name);
  if (!material.vol) { const v = volume(), x = new THREE.Data3DTexture(v.data, v.size, v.size, v.size); x.wrapS = x.wrapT = x.wrapR = THREE.RepeatWrapping; x.minFilter = THREE.LinearMipmapLinearFilter; x.magFilter = THREE.LinearFilter; x.generateMipmaps = true; x.needsUpdate = true; material.vol = x; }
  m.onBeforeCompile = s => {
    s.uniforms.uVol = { value: material.vol }; s.uniforms.uSfAx = { value: new THREE.Vector4(...(axis ?? [0, 0, 0, 3])) };
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying highp vec3 sfPl; varying vec3 sfNl; varying highp vec3 sfPw; varying float sfSeed;').replace('#include <begin_vertex>', `#include <begin_vertex>\nsfPl = position*${unit.toFixed(1)}; sfNl = normal; mat4 sfM = modelMatrix;\n#ifdef USE_INSTANCING\nsfM = modelMatrix*instanceMatrix;\n#endif\nsfPw = (sfM*vec4(position,1.)).xyz*${unit.toFixed(1)}; sfPw = vec3(sfPw.x,-sfPw.z,sfPw.y); sfSeed = fract(dot(sfM[3].xyz,vec3(.618,.377,.271)));`);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nprecision highp sampler3D;${low ? '\n#define SURF_LOW' : ''}\nvarying highp vec3 sfPl; varying vec3 sfNl; varying highp vec3 sfPw; varying float sfSeed; uniform vec4 uSfAx;\n${GLSL}\nSurf sf;`)
      .replace('#include <color_fragment>', `#include <color_fragment>\n{ vec3 nl = normalize(sfNl); sf = Surf(diffuseColor.rgb, roughness, metalness, nl, 1., 0., vec3(0.)); surfAx = uSfAx; surface(${id}, sfPl, nl, sfPw, sfSeed, max(length(dFdx(sfPl)),length(dFdy(sfPl))), sf); diffuseColor.rgb = sf.base; }`)
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = sf.rough;').replace('#include <metalnessmap_fragment>', 'float metalnessFactor = sf.metal;').replace('#include <normal_fragment_maps>', '#include <normal_fragment_maps>\n{ vec3 d = surfWorld(sf.n-normalize(sfNl), sfPl, -vViewPosition); normal = normalize(normal+d); }');
  };
  m.customProgramCacheKey = () => 'sf' + id + low; return m;
}
