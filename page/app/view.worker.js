// Decodes text, blocks of shapes and normals away from the page's own thread.
import { measure } from './surfaces.js';
import { ambient, samples, GRID } from './view.ambient.js';
import { MeshoptDecoder as D } from '../vendor/meshopt_decoder.module.js';
// Long work is written as generators that offer to stop now and then. In a worker nobody needs the pause; in a post, where no worker is allowed, the page draws in between.
const bell = INPAGE ? new MessageChannel() : null, wake = []; if (INPAGE) bell.port1.onmessage = () => wake.shift()(); const rest = () => new Promise(r => { wake.push(r); bell.port2.postMessage(0); });
const drive = async g => { let t = performance.now(); for (;;) { const r = g.next(); if (r.done) return r.value; if (INPAGE && performance.now() - t > 5) { await rest(); t = performance.now(); } } };
function* de91(s) { const T = new Uint8Array(128); let k = 0; for(let c=33;c<127;c++)if(![34,45,47,58,60,61,64,92,95,126].includes(c)) T[c] = k++; let i = 0, e = s.length; while (i < e && s.charCodeAt(i) < 33) i++; while (e > i && s.charCodeAt(e - 1) < 33) e--; const o = new Uint8Array(((e - i) * 7 >> 3) + 8); let b = 0, n = 0, p = 0; for (; i < e; i += 2) { if (!(i & 131070)) yield; if (i + 1 >= e) { b |= T[s.charCodeAt(i)] << n; o[p++] = b; break; } const v = T[s.charCodeAt(i)] + T[s.charCodeAt(i + 1)]*84; b |= v << n; n += (v&4095)>=2960?12:13; while (n > 7) { o[p++] = b & 255; b >>>= 8; n -= 8; } } return o.subarray(0, p); }
const gunzip = async u => { if (u[0] !== 31 || u[1] !== 139) return u; const len = u.length; try { return new Uint8Array(await new Response(new Blob([u]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()); } catch (e) { for (const cut of [1, 2]) try { return new Uint8Array(await new Response(new Blob([u.subarray(0, len - cut)]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()); } catch { } throw e; } };
const parse = u => { const dv = new DataView(u.buffer, u.byteOffset), h = dv.getUint32(0, true); return [JSON.parse(new TextDecoder().decode(u.subarray(4, 4 + h))), u.subarray(4 + h)]; };
const un = (a, stride) => { const n = a.length / stride, o = new Uint8Array(a.length); for (let s = 0; s < stride; s++) for (let i = 0; i < n; i++) o[i * stride + s] = a[s * n + i]; return o; };
// edges sharper than this stay edges, by level: the rougher the shape, the further round it is smoothed
const COSES = [33, 42, 58].map(a => Math.cos(a * Math.PI / 180)); let kinds; const fog = []; // chunks of 8 triangles are the smallest thing drawn
let head = new Int32Array(4096), next = new Int32Array(8192);
function* shape(P, I, at, nt, nv, vb, step, lo, out, w, COS) { // corners with normals; edges sharper than 33 degrees stay edges
  const fn = new Float32Array(nt * 3), fa = new Float32Array(nt), par = new Int32Array(nt * 3); for (let i = 0; i < par.length; i++) par[i] = i; const find = i => { while (par[i] !== i) { par[i] = par[par[i]]; i = par[i]; } return i; };
  for (let t = 0; t < nt; t++) { const a = I[at + t * 3] * 4, b = I[at + t * 3 + 1] * 4, c = I[at + t * 3 + 2] * 4, ax = P[b] - P[a], ay = P[b + 1] - P[a + 1], az = P[b + 2] - P[a + 2], bx = P[c] - P[a], by = P[c + 1] - P[a + 1], bz = P[c + 2] - P[a + 2], x = ay * bz - az * by, y = az * bx - ax * bz, z = ax * by - ay * bx, l = Math.hypot(x, y, z) || 1; fn[t * 3] = x / l; fn[t * 3 + 1] = y / l; fn[t * 3 + 2] = z / l; fa[t] = l; }
  yield; if (head.length < nv) head = new Int32Array(nv * 2); if (next.length < nt * 3) next = new Int32Array(nt * 6); head.fill(-1, 0, nv); // which edges leave each corner point
  for (let t = 0; t < nt; t++) for (let e = 0; e < 3; e++) { const i = t * 3 + e, j = t * 3 + (e + 1) % 3, a = I[at + i] - vb, b = I[at + j] - vb; for (let o = head[b]; o >= 0; o = next[o]) { const u = o / 3 | 0, k = u * 3 + (o - u * 3 + 1) % 3; if (I[at + k] - vb !== a) continue; if (fn[t * 3] * fn[u * 3] + fn[t * 3 + 1] * fn[u * 3 + 1] + fn[t * 3 + 2] * fn[u * 3 + 2] > COS) { par[find(i)] = find(k); par[find(j)] = find(o); } break; } next[i] = head[a]; head[a] = i; }
  yield; const sn = new Float32Array(nt * 9); for (let i = 0; i < nt * 3; i++) { const r = find(i) * 3, t = i / 3 | 0; for (let d = 0; d < 3; d++) sn[r + d] += fn[t * 3 + d] * fa[t]; }
  yield; for (let i = 0; i < nt * 3; i++) { const v = I[at + i] * 4, r = find(i) * 3; let x = sn[r], y = sn[r + 1], z = sn[r + 2]; const l = Math.abs(x) + Math.abs(y) + Math.abs(z) || 1; x /= l; y /= l; if (z < 0) { const q = (1 - Math.abs(y)) * (x < 0 ? -1 : 1); y = (1 - Math.abs(x)) * (y < 0 ? -1 : 1); x = q; } out[w] = P[v]; out[w + 1] = P[v + 1]; out[w + 2] = P[v + 2]; out[w + 3] = Math.round((x * .5 + .5) * 255) | Math.round((y * .5 + .5) * 255) << 8; w += 4; }
  return w;
}
// kinds[k]: sub, name, material, count, lo xyz, hi xyz, step, triangles, corners, error, triangles 1, error 1, triangles 2, error 2
const NT = [11, 14, 16], ER = [13, 15, 17];
function* block(b, body, off) {
  const PB = new Uint8Array(b.nv * 8); D.decodeVertexBuffer(PB, b.nv, 8, body.subarray(off, off += b.p)); const P = new Uint16Array(PB.buffer), I = []; for (let k = 0; k < b.i.length; k++) { yield; const l = b.i[k], o = new Uint8Array(b.nt[k] * 12); if (l) D.decodeIndexBuffer(o, b.nt[k] * 3, 4, body.subarray(off, off += l)); I.push(new Uint32Array(o.buffer)); }
  let total = 0; for (let k = b.from; k < b.from + b.n; k++) for (const c of NT) total += Math.ceil(kinds[k][c] / 8) * 24;
  const out = new Uint16Array(Math.ceil(total / 4096) * 4096 * 4), info = [], at = [0, 0, 0]; let w = 0, vb = 0;
  for (let k = b.from; k < b.from + b.n; k++) {
    const K = kinds[k], step = K[10]; if (!K[3]) continue; let ax = [0, 0, 0, 3];
    for (let l = 0; l < 3; l++) { const t = K[NT[l]]; if (!t) continue; const start = w / 4; yield; yield* shape(P, I[l], at[l], t, K[12], vb, step, K, out, w, COSES[l]); if (!l) ax = measure(P, 4, I[0], at[0], t, 0, [K[4], K[5], K[6]], step); info.push(k, l, start, t, K[ER[l]], ...ax); if (l === 2 || !K[NT[l + 1]]) fog[k] ??= samples(P, I[l], at[l], t, K, step); at[l] += t * 3; w = (start + Math.ceil(t / 8) * 24) * 4; } // the rest of a chunk of eight stays at zero: triangles without area
    vb += K[12]; }
  return [out, info];
}
let q = Promise.resolve(); onmessage = e => { q = q.then(() => run(e.data)).catch(x => postMessage({ error: String(x?.stack ?? x) })); };
async function run({ cmd, data, id }) {
  await D.ready; if (cmd === 'fog') { const t0 = performance.now(), [a, seen] = await drive(ambient(kinds, fog, id)); return postMessage({ fog: a, seen, grid: GRID, ms: performance.now() - t0 }, [a.buffer, seen.buffer]); }
  if (!INPAGE && cmd === 'stream') { // the larger delivery: shapes.bin beside the page, drawn while it arrives
    const r = (await fetch(data)).body.pipeThrough(new DecompressionStream('gzip')).getReader(); let u = new Uint8Array(0); const more = async n => { const parts = [u]; let have = u.length; while (have < n) { const { value, done } = await r.read(); if (done) throw new Error('shapes.bin is cut short'); parts.push(value); have += value.length; } const o = new Uint8Array(have); let p = 0; for (const a of parts) { o.set(a, p); p += a.length; } u = o; };
    await more(4); const h = new DataView(u.buffer).getUint32(0, true); await more(4 + h); const L = JSON.parse(new TextDecoder().decode(u.subarray(4, 4 + h))).blocks; u = u.slice(4 + h);
    for (let i = 0; i < L.length; i++) { const b = L[i], n = b.p + b.i.reduce((x, y) => x + y, 0); await more(n); const [geo, info] = await drive(block(b, u, 0)); u = u.slice(n); postMessage({ geo, info, block: i, done: (i + 1) / L.length }, [geo.buffer]); } return; }
  const [head, body] = parse(await gunzip(typeof data === 'string' ? await drive(de91(data)) : new Uint8Array(data))); let off = 0;
  if (cmd === 'places') { kinds = head.kinds; const st = [2, 1, 2, 1, 8, 12, 6, 1, 8], a = head.pieces.map((l, i) => { const p = un(body.subarray(off, off + l), st[i]); off += l; return p; }); let light = null; if (head.light) { const [X, Y, Z] = head.light.n, M = X * Y * Z, d = body.subarray(off, off + M * 4); light = new Uint8Array(M * 4); for (let c = 0; c < 4; c++) for (let i = 0, v = 0; i < M; i++) { v = (i % X ? v : 0) + d[c * M + i] & 255; light[i * 4 + c] = Math.min(255, v * 4); } }
    return postMessage({ head, pieces: a, light }, a.map(x => x.buffer)); }
  for (let i = 0; i < head.blocks.length; i++) { const b = head.blocks[i], [geo, info] = await drive(block(b, body, off)); off += b.p + b.i.reduce((x, y) => x + y, 0); postMessage({ geo, info, block: i, done: (i + 1) / head.blocks.length }, [geo.buffer]); await new Promise(r => setTimeout(r)); }
}
