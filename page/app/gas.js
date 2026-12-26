// The gas inside one cylinder as it was solved (flow/view/cycle.bin): grains carried by the solved velocity, in step with the crank. Nothing is invented here: without the file the page does not offer this view.
// File: 4 bytes length of the head, the head (JSON, padded to 4), then one array per frame and field, x fastest: [frame][field][z][y][x]. Head: grid {lo, step, n} in mm about the cylinder axis, deg: crank angles after this cylinder's top dead centre, fields [{name, unit, type, scale, offset}], solver, mesh, says.
// frame: 'workshop' (dense/layout.py, a mirror image; also when nothing is said) or 'true' (dense/real.py). T = 0 marks a cell without gas.
const TYPES = { u8: Uint8Array, i8: Int8Array, i16: Int16Array, u16: Uint16Array, f32: Float32Array };
export function readGas(buffer) {
  const size = new DataView(buffer).getUint32(0, true), H = JSON.parse(new TextDecoder().decode(new Uint8Array(buffer, 4, size)).trim()), [X, Y, Z] = H.grid.n, N = X * Y * Z, F = {}; let off = 4 + size;
  H.deg.forEach((_, t) => H.fields.forEach(f => { const A = TYPES[f.type], bytes = N * A.BYTES_PER_ELEMENT, raw = new A(buffer.slice(off, off + bytes)); off += bytes; (F[f.name] ??= [])[t] = { raw, scale: f.scale ?? 1, offset: f.offset ?? 0 }; }));
  for (const f of ['vx', 'vy', 'vz', 'T']) if (!F[f]) throw new Error('cycle.bin has no ' + f); return { H, F, N, hand: H.frame === 'true' ? 1 : -1 };
}
export function grains(gas, count = 2600, random = Math.random) {
  const { H, F, N, hand } = gas, { lo, step, n: [X, Y, Z] } = H.grid, D = H.deg, P = new Float32Array(count * 3), life = new Float32Array(count), trail = new Float32Array(count * 9), out = new Float32Array(count * 32), cells = [], sample = [0, 0, 0, 0, 0]; let was = null, k = 0, u = 0, k1 = 0;
  const when = deg => { const d = ((deg - D[0]) % 360 + 360) % 360 + D[0]; k = D.length - 1; while (k > 0 && D[k] > d) k--; k1 = (k + 1) % D.length; const gap = ((D[k1] - D[k]) % 360 + 360) % 360 || 360; u = Math.min(1, (d - D[k]) / gap); };
  const filled = t => cells[t] ??= (() => { const f = F.T[t], a = []; for (let i = 0; i < N; i++) if (f.raw[i] * f.scale + f.offset > 1) a.push(i); return a; })();
  const look = (x, y, z) => { // eight neighbours, two moments; cells without gas do not count
    const a = (x - lo[0]) / step[0], b = (y - lo[1]) / step[1], c = (z - lo[2]) / step[2], i = Math.floor(a), j = Math.floor(b), l = Math.floor(c); let W = 0; sample.fill(0);
    for (let q = 0; q < 8; q++) { const xx = i + (q & 1), yy = j + (q >> 1 & 1), zz = l + (q >> 2); if (xx < 0 || yy < 0 || zz < 0 || xx >= X || yy >= Y || zz >= Z) continue; const o = xx + X * (yy + Y * zz), w0 = (q & 1 ? a - i : 1 - a + i) * (q & 2 ? b - j : 1 - b + j) * (q & 4 ? c - l : 1 - c + l); for (const [t, v] of [[k, 1 - u], [k1, u]]) { const T = F.T[t].raw[o] * F.T[t].scale + F.T[t].offset, w = w0 * v; if (T <= 1 || w <= 0) continue; W += w; ['vx', 'vy', 'vz'].forEach((f, d) => { sample[d] += (F[f][t].raw[o] * F[f][t].scale + F[f][t].offset) * w; }); sample[3] += T * w; if (F.fresh) sample[4] += (F.fresh[t].raw[o] * F.fresh[t].scale + F.fresh[t].offset) * w; } }
    if (W < .05) return false; for (let d = 0; d < 5; d++) sample[d] /= W; return true; };
  const sow = i => { const c = filled(u < .5 ? k : k1); if (!c.length) return; const o = c[random() * c.length | 0]; P[i * 3] = lo[0] + step[0] * (o % X + random() - .5); P[i * 3 + 1] = lo[1] + step[1] * ((o / X | 0) % Y + random() - .5); P[i * 3 + 2] = lo[2] + step[2] * ((o / X / Y | 0) + random() - .5); life[i] = .4 + random(); for (let q = 0; q < 3; q++) trail.set(P.subarray(i * 3, i * 3 + 3), i * 9 + q * 3); };
  /** deg: this cylinder's own angle; rpm: true speed of the engine, so that the gas moves as far in a degree as it was solved; place: [x, y, z] of the cylinder axis in the true frame. Returns [Float32Array of x y z half-width r g b a, how many] */
  return (deg, rpm, place) => {
    const go = was == null ? 0 : ((deg - was) % 360 + 540) % 360 - 180; when(deg); const jump = was == null || go < 0 || go > 25; was = deg; const dt = jump ? 0 : go / 6 / rpm; let m = 0; // seconds of the engine's own time
    for (let i = 0; i < count; i++) { if (jump) sow(i); life[i] -= go > 0 ? go / 60 : 0; let in_ = look(P[i * 3], P[i * 3 + 1], P[i * 3 + 2]); if (!in_ || life[i] < 0) { sow(i); in_ = look(P[i * 3], P[i * 3 + 1], P[i * 3 + 2]); if (!in_) continue; }
      const far = Math.hypot(sample[0], sample[1], sample[2]) * dt * 1000, parts = Math.min(8, Math.ceil(far / step[0])); for (let q = 0; q < parts; q++) { for (let d = 0; d < 3; d++) P[i * 3 + d] += sample[d] * dt * 1000 / parts; if (q < parts - 1 && !look(P[i * 3], P[i * 3 + 1], P[i * 3 + 2])) break; }
      if (far) { trail.copyWithin(i * 9 + 3, i * 9, i * 9 + 6); trail.set(P.subarray(i * 3, i * 3 + 3), i * 9); }
      const f = F.fresh ? Math.min(1, Math.max(0, sample[4])) : 0, h = Math.min(1, Math.max(0, (sample[3] - 400) / 1500)), a = Math.min(1, life[i] * 6), c = [.16 * f + (1 - f) * (.45 + .55 * h), .55 * f + (1 - f) * (.16 + .5 * h * h), .9 * f + (1 - f) * .08];
      for (let q = 0; q < 3; q++) { const o = m++ * 8, t = i * 9 + q * 3; out[o] = trail[t] + place[0]; out[o + 1] = trail[t + 1] * hand + place[1]; out[o + 2] = trail[t + 2] + place[2]; out[o + 3] = 11 - q * 3; out[o + 4] = c[0]; out[o + 5] = c[1]; out[o + 6] = c[2]; out[o + 7] = a * (q ? .45 / q : .95); } }
    return [out, m]; };
}
