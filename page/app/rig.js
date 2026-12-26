// The visitor's eye and hand: walking round, coming closer. Millimetres; X to the exhaust side, Y along the shaft from cylinder 1 at the driving end, Z up.
const D = Math.PI / 180, clamp = (x, a, b) => Math.min(b, Math.max(a, x));
export const add = (a, b, k = 1) => [a[0] + b[0] * k, a[1] + b[1] * k, a[2] + b[2] * k], sub = (a, b) => add(a, b, -1), dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], len = a => Math.hypot(...a), mix3 = (a, b, t) => a.map((x, i) => x + (b[i] - x) * t);
import { L, box } from 'virtual:facts'; const Y = L.CYL.at(-1), all = l => [0, 1, 2].map(d => { const a = Math.min(...l.map(k => box[k]?.[d] ?? 1e9)), b = Math.max(...l.map(k => box[k]?.[d + 3] ?? -1e9)); return d === 1 ? [Y - b, Y - a] : [a, b]; }); // measured by facts.py, turned to the true frame
export const HOME = { pos: [-3600, Y + 4500, L.Z_TOP + 1675], at: [400, Y - 6500, L.Z_TOP - 2025] };
/** how far a cut can travel: the engine without the tips of what sticks out of her */
export const BOX = all(['bedplate', 'frame', 'shaft', 'block', 'cover', 'valve', 'fuel', 'turbo', 'air', 'exhaust']).map(([a, b], d) => d === 1 ? [a - 200, b + 200] : [a, b]), LONG = (([a, b]) => b - a)(all(['bedplate', 'shaft', 'block'])[1]), HIGH = (([a, b]) => b - a)(all(['bedplate', 'exhaust', 'valve', 'turbo'])[2]);
const hull = all(['bedplate', 'frame', 'shaft', 'block']), CORE = [[-L.BED_X + 340, L.SCAV.x[1]], hull[1], [L.Z_BED0, L.Z_TOP]];                            // here the eye would be inside iron
const hall = all(['hall']), ROOM = [[hall[0][0] - 2800, hall[0][1] + 2800], [hall[1][0] - 5000, hall[1][1] + 3700], [L.Z_FLOOR + 210, hall[2][1] + 1700]], FAR = [[-70000, 70000], [-57250, 82750], [-9000, 60000]];
const basis = (yaw, pitch) => { const cp = Math.cos(pitch), f = [Math.sin(yaw) * cp, Math.cos(yaw) * cp, Math.sin(pitch)], r = [Math.cos(yaw), -Math.sin(yaw), 0], u = [-Math.sin(yaw) * Math.sin(pitch), -Math.cos(yaw) * Math.sin(pitch), cp]; return { f, r, u }; };
const angles = (pos, at) => { const d = sub(at, pos); return [Math.atan2(d[0], d[1]), Math.atan2(d[2], Math.hypot(d[0], d[1]))]; };

export class Rig {
  constructor(el, { pick, tap, touch, calm, sign = () => { } }) {
    this.el = el; this.pickAt = pick; this.tap = tap; this.touch = touch; this.calm = calm; this.sign = sign;               // calm: the visitor prefers little motion
    this.pos = [...HOME.pos]; this.fov = 37; [this.yaw, this.pitch] = angles(this.pos, HOME.at);
    this.vy = this.vp = this.vz = 0; this.pivot = null; this.flight = null; this.idle = 0; this.wide = false; this.keys = new Set(); this.up = new Map(); this.fingers = new Map(); this.listen();
  }
  get basis() { return basis(this.yaw, this.pitch); }
  view() { const { f } = this.basis; return { pos: this.pos, at: add(this.pos, f, 5000), fov: this.fov, seconds: 0 }; }
  fly({ pos, at, fov = this.fov, seconds = 2.2, arc = 0 }) {
    const [y1, p1] = angles(pos, at); let y0 = this.yaw; while (y1 - y0 > Math.PI) y0 += 2 * Math.PI; while (y1 - y0 < -Math.PI) y0 -= 2 * Math.PI;
    this.vy = this.vp = this.vz = 0; this.pivot = at.slice(); this.flight = { t: 0, T: this.calm() ? .01 : seconds, p0: this.pos.slice(), p1: pos, y0, y1, h0: this.pitch, h1: p1, f0: this.fov, f1: fov, arc };
  }
  turn(dy, dp) {                                                                                           // round the pivot, so what you touched stays under the finger
    const P = this.pivot ?? add(this.pos, this.basis.f, 5000), b = this.basis, o = sub(this.pos, P), c = [dot(o, b.r), dot(o, b.u), dot(o, b.f)]; const np = clamp(this.pitch + dp, -88 * D, 80 * D); this.yaw += dy; this.pitch = np;
    const n = this.basis; this.pos = this.keep([0, 1, 2].map(i => P[i] + n.r[i] * c[0] + n.u[i] * c[1] + n.f[i] * c[2]));
  }
  keep(p) { const B = this.wide ? FAR : ROOM; return p.map((x, i) => clamp(x, B[i][0], B[i][1])); }
  closer(k, P) {                                                                                           // k > 0 nearer. Near a wall we go on through it: the cut runs ahead of the eye
    const { f } = this.basis, v = P ? sub(P, this.pos) : f, d = P ? len(v) : 4000, dir = P && d > 1 ? v.map(x => x / d) : f, go = k > 0 ? Math.max(d * k, Math.min(700, 5200 * k)) : Math.min(d, 9000) * k - (d < 3000 ? 500 * -k : 0);
    this.pos = this.keep(add(this.pos, dir, go)); if (this.pivot && dot(sub(this.pivot, this.pos), f) < 500) this.pivot = add(this.pos, f, 1200);
  }
  slide(dx, dy) { const { r, u } = this.basis, d = this.pivot ? Math.max(900, len(sub(this.pivot, this.pos))) : 4000, k = 2 * d * Math.tan(this.fov * D / 2) / innerHeight; this.pos = this.keep(add(add(this.pos, r, -dx * k), u, dy * k)); }
  let(k) { if (this.keys.has(k)) this.up.set(k, .16); }                                                        // a short press still takes one step
  step(dt) {
    this.idle += dt; const F = this.flight;
    if (F) { F.t = Math.min(1, F.t + dt / F.T); const e = F.t * F.t * (3 - 2 * F.t); this.pos = mix3(F.p0, F.p1, e); this.pos[2] += F.arc * Math.sin(Math.PI * e); this.yaw = F.y0 + (F.y1 - F.y0) * e; this.pitch = F.h0 + (F.h1 - F.h0) * e; this.fov = F.f0 + (F.f1 - F.f0) * e; if (F.t >= 1) this.flight = null; this.idle = 0; return true; }
    const K = this.keys, on = k => K.has(k) ? 1 : 0, yk = on('ArrowRight') - on('ArrowLeft'), pk = on('ArrowUp') - on('ArrowDown'), zk = (on('+') || on('=')) - on('-');
    if (yk || pk) this.turn(-yk * dt * .9, -pk * dt * .6 * (this.pitch < -80 * D && pk > 0 ? 0 : 1)); if (zk) this.closer(zk * dt * 1.1, this.centre()); if (yk || pk || zk) { this.idle = 0; for (const [k, t] of this.up) if (t - dt <= 0) { K.delete(k); this.up.delete(k); } else this.up.set(k, t - dt); }
    if (!this.fingers.size && (Math.abs(this.vy) + Math.abs(this.vp) > 1e-4)) { this.turn(this.vy * dt, this.vp * dt); const q = Math.exp(-dt * 5); this.vy *= q; this.vp *= q; this.idle = 0; }
    if (Math.abs(this.vz) > .002) { const s = this.vz * (1 - Math.exp(-dt * 9)); this.vz -= s; this.closer(s, this.aim); this.idle = 0; }
    return this.idle < .2;
  }
  centre() { if (!this._c || performance.now() - this._ct > 350) { this._c = this.pickAt(innerWidth / 2, innerHeight / 2)?.point; this._ct = performance.now(); } return this._c; }
  listen() {
    const e = this.el, fs = this.fingers; let start = null, last = null, pinch = null, moved = 0;
    // Finding the piece under a finger can take seconds on a slow computer. So the sign that the touch was taken is drawn first, the piece is looked for one picture later, and how long the finger lay is told by the times of the two events, never by our own waiting.
    let ask = null; const look = () => { if (!ask) return; const [x, y] = ask; ask = null; const h = this.pickAt(x, y); this.under = h; if (h) this.pivot = h.point; }, soon = f => requestAnimationFrame(() => setTimeout(f, 0));
    const two = () => { const [a, b] = [...fs.values()]; return { d: Math.hypot(a.x - b.x, a.y - b.y), x: (a.x + b.x) / 2, y: (a.y + b.y) / 2 }; };
    e.addEventListener('pointerdown', ev => { e.setPointerCapture?.(ev.pointerId); fs.set(ev.pointerId, { x: ev.clientX, y: ev.clientY }); this.flight = null; this.vy = this.vp = this.vz = 0; this.idle = 0; this.touch?.();
      if (fs.size === 1) { start = { x: ev.clientX, y: ev.clientY, t: ev.timeStamp, slide: ev.button === 2 || ev.shiftKey }; last = { ...start }; moved = 0; this.under = null; this.pivot = add(this.pos, this.basis.f, 5000); this.sign(ev.clientX, ev.clientY); ask = [ev.clientX, ev.clientY]; soon(look); } else if (fs.size === 2) { pinch = two(); start = null; ask = null; this.sign(); const h = this.pickAt(pinch.x, pinch.y); this.aim = h?.point ?? null; } });
    e.addEventListener('pointermove', ev => { if (!fs.has(ev.pointerId)) return; fs.set(ev.pointerId, { x: ev.clientX, y: ev.clientY }); this.idle = 0;
      if (fs.size >= 2 && pinch) { const n = two(); this.closer(clamp(Math.log(n.d / pinch.d) * .95, -.4, .4), this.aim); this.slide(n.x - pinch.x, n.y - pinch.y); pinch = n; moved = 99; return; }
      if (!start) return; const dx = ev.clientX - last.x, dy = ev.clientY - last.y, dt = Math.max(8, ev.timeStamp - last.t); moved += Math.hypot(dx, dy); if (moved < 7) return; this.sign();
      if (start.slide) this.slide(dx, dy); else { const k = 3.4 / Math.min(innerWidth, 900); this.turn(-dx * k, dy * k * .8); if (!this.calm()) { this.vy = .5 * this.vy + .5 * -dx * k / dt * 1000; this.vp = .5 * this.vp + .5 * dy * k * .8 / dt * 1000; } } last = { x: ev.clientX, y: ev.clientY, t: ev.timeStamp }; });
    const up = ev => { if (!fs.delete(ev.pointerId)) return; pinch = null; if (start && moved < 7 && ev.timeStamp - start.t < 600 && ev.type === 'pointerup') { const x = ev.clientX, y = ev.clientY, done = () => { look(); this.tap(x, y, this.under); this.sign(); }; if (ask) soon(done); else done(); } else this.sign(); if (last && ev.timeStamp - last.t > 90) this.vy = this.vp = 0; start = null; };
    e.addEventListener('pointerup', up); e.addEventListener('pointercancel', up); e.addEventListener('contextmenu', ev => ev.preventDefault());
    e.addEventListener('wheel', ev => { ev.preventDefault(); this.touch?.(); this.flight = null; this.idle = 0; const now = performance.now(); if (!this.wt || now - this.wt > 260) { const h = this.pickAt(ev.clientX, ev.clientY); this.aim = h?.point ?? null; if (h) this.pivot = h.point; } this.wt = now; const s = ev.deltaY * (ev.deltaMode === 1 ? 30 : ev.deltaMode === 2 ? 400 : 1); this.vz = clamp(this.vz - s * (ev.ctrlKey ? .012 : .0016), -.9, .9); }, { passive: false });
  }
  // Walls the eye has passed through are cut away. The plane lies square to the axis we look along and runs a little ahead, further the deeper we stand.
  through() {
    if (this.clear && Math.hypot(...sub(this.pos, this.clear)) < 60) return this.last = null; // a view chosen because nothing stands before it
    const { f } = this.basis, p = this.pos, a = Math.abs(f[0]) * 1.05 > Math.abs(f[1]) ? (Math.abs(f[0]) > Math.abs(f[2]) ? 0 : 2) : (Math.abs(f[1]) > Math.abs(f[2]) ? 1 : 2), s = Math.sign(f[a]) || 1; if (this.ax !== a && this.axT && performance.now() - this.axT < 400 && this.ax !== undefined) return this.last;
    for (let i = 0; i < 3; i++) if (p[i] < CORE[i][0] - (i === a ? 0 : 900) || p[i] > CORE[i][1] + (i === a ? 0 : 900)) return this.last = null;
    this.ax = a; this.axT = performance.now(); const deep = Math.max(0, s > 0 ? p[a] - CORE[a][0] : CORE[a][1] - p[a]); let at = p[a] + s * (300 + Math.min(900, deep * 1.1)); const n = [0, 0, 0]; n[a] = -s; return this.last = { normal: n, d: -s * at, axis: a, at };
  }
}
export const near = p => [p[0] < 850 ? -1 : 1, p[1] < (hull[1][0] + hull[1][1]) / 2 ? -1 : 1, p[2] < 4000 ? -1 : 1];                                      // which side of her the eye stands on
