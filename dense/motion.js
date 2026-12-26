// What moves, and how, for the page: the same formulas as dense/motion.py, fed by the same dense/motion.json (checked against each other by `python dense/motion.py --js`).
//   import { createMotion } from './motion.js';  const M = createMotion(json)          // json = the parsed motion.json (only `numbers` and `kinds` are needed)
//   M.pose(group, cyl, deg, out)     out = 16 numbers, column by column as three.js and WebGL want them: new place = pose * stored matrix, in millimetres, axes of the layout
//   M.moving                         groups that need a new matrix every frame; everything in group 'still' never needs one
//   M.perCylinder(group)             true: one matrix for each of the 14 cylinders; false: one for the whole engine
//   M.group(sub, kind, n)            group of the n-th piece of a kind, in the order of out/SUB.npz
//   M.lift(cyl, deg), M.crossheadZ(cyl, deg), M.crankpin(cyl, deg), M.angle(cyl, deg)  for gauges, notes and flames
// deg: crank angle of cylinder 1 after top dead centre. Let it run on beyond 360; the wheels and turbochargers need that. For a turbocharger at another load or shut off: M.setTurbo(turns per turn of the crankshaft, angle now)
export function createMotion(json) {
  const N = json.numbers, K = json.kinds || {}, D = Math.PI / 180, { sin, cos, sqrt, atan2, hypot, abs, min, max } = Math, s = N.stored, T = N.turn, J = N.toggle, V = N.valve, C = N.cam, Q = N.quantity;
  const mod = (a, b) => ((a % b) + b) % b, low = C.centre * .5 + C.nose + C.roller;
  let tcRatio = T.turbo.ratio, tcDeg = s, tcAngle = 0;
  const angle = (c, d) => d - s + N.deg[c - 1];
  const crankpin = (c, d) => { const a = angle(c, d) * D; return [N.swing * N.crank * sin(a), N.crank * cos(a)]; };
  const crossheadZ = (c, d) => { const [x, z] = crankpin(c, d); return z + sqrt(N.rod * N.rod - x * x); };
  const cross = (c, d) => [J.B[0], J.B[1] + crossheadZ(c, d)];
  const elbow = (c, d) => { const [ax, az] = J.A, [bx, bz] = cross(c, d), dx = bx - ax, dz = bz - az, L = hypot(dx, dz), m = (J.L1 ** 2 - J.L2 ** 2 + L * L) / (2 * L), h = sqrt(J.L1 ** 2 - m * m); return [ax + dx / L * m - dz / L * h, az + dz / L * m + dx / L * h]; };
  const smooth = y => y * y * (3 - 2 * y);
  const liftAt = a => { a = mod(a, 360); return V.lift * smooth(min(1, max(0, min((a - V.opens) / V.rise, (V.shuts - a) / V.fall)))); };
  const camRadius = q => { const d = abs(mod(q + 60, 120) - 60), r = C.nose + C.roller, tip = atan2(r * sqrt(.75), C.centre + r / 2) / D; return d <= tip ? C.centre * cos(d * D) + sqrt(r * r - (C.centre * sin(d * D)) ** 2) : low / cos((60 - d) * D); };
  const pumpRadius = (k, d) => { const p = N.pumps[k]; return camRadius(atan2(p.dir[1], p.dir[0]) / D - p.lobe + T.supply.ratio * (d - s)); };
  const own = (c, d) => mod(angle(c, d) + 180, 360) - 180;
  const injected = a => a <= Q.start || a >= Q.back[1] ? 0 : a < Q.end ? (a - Q.start) / (Q.end - Q.start) : a < Q.back[0] ? 1 : 1 - smooth((a - Q.back[0]) / (Q.back[1] - Q.back[0]));
  const open = (c, d) => { const a = own(c, d); return a > Q.start && a < Q.end ? 1 : 0; };
  const shift = (o, x, y, z) => { o[0] = o[5] = o[10] = o[15] = 1; o[1] = o[2] = o[3] = o[4] = o[6] = o[7] = o[8] = o[9] = o[11] = 0; o[12] = x; o[13] = y; o[14] = z; return o; };
  const turn = (o, p, u, d) => {
    const a = (d % 360) * D, c = cos(a), n = sin(a), k = 1 - c, [x, y, z] = u; o[3] = o[7] = o[11] = 0; o[15] = 1;
    o[0] = c + x * x * k; o[4] = x * y * k - z * n; o[8] = x * z * k + y * n; o[1] = y * x * k + z * n; o[5] = c + y * y * k; o[9] = y * z * k - x * n; o[2] = z * x * k - y * n; o[6] = z * y * k + x * n; o[10] = c + z * z * k;
    for (let i = 0; i < 3; i++) o[12 + i] = p[i] - o[i] * p[0] - o[4 + i] * p[1] - o[8 + i] * p[2]; return o;
  };
  const Y = [0, 1, 0], O = [0, 0, 0];
  const bar = (o, p0, q0, p1, q1) => { turn(o, O, Y, (atan2(q1[0] - p1[0], q1[1] - p1[1]) - atan2(q0[0] - p0[0], q0[1] - p0[1])) / D); o[12] = p1[0] - o[0] * p0[0] - o[8] * p0[1]; o[13] = 0; o[14] = p1[1] - o[2] * p0[0] - o[10] * p0[1]; return o; };
  function pose(g, c, d, o = new Float64Array(16)) {
    if (g === 'turbo') return turn(o, T.turbo.at, T.turbo.axis, tcAngle + tcRatio * (d - tcDeg));
    if (T[g]) return turn(o, T[g].at, T[g].axis, T[g].ratio * (d - s));
    switch (g) {
      case 'still': case undefined: return shift(o, 0, 0, 0);
      case 'rod': return bar(o, crankpin(c, s), [0, crossheadZ(c, s)], crankpin(c, d), [0, crossheadZ(c, d)]);
      case 'crosshead': return shift(o, 0, 0, crossheadZ(c, d) - crossheadZ(c, s));
      case 'toggle_1': return bar(o, J.A, elbow(c, s), J.A, elbow(c, d));
      case 'toggle_2': return bar(o, elbow(c, s), cross(c, s), elbow(c, d), cross(c, d));
      case 'valve': return shift(o, 0, 0, d === s ? 0 : V.stored[c - 1] - liftAt(angle(c, d)));
      case 'valve_drive': return shift(o, 0, 0, d === s ? 0 : N.valve_drive.ratio * (liftAt(angle(c, d)) - V.stored[c - 1]));
      case 'quantity': return shift(o, 0, 0, d === s ? 0 : Q.stroke * injected(own(c, d)));
    }
    const i = g.lastIndexOf('_'), n = g.slice(0, i), k = +g.slice(i + 1) - 1;
    if (n === 'needle' || n === 'needle_spring') {
      const l = d === s ? 0 : N.needle.lift * open(c, d), u = N.needle.dir[k]; if (n === 'needle') return shift(o, l * u[0], l * u[1], l * u[2]);
      const p = N.needle.spring[k], f = l / p.long, t = [p.at[0], p.at[1] + N.cyl_y[c - 1], p.at[2]], h = t[0] * u[0] + t[1] * u[1] + t[2] * u[2]; shift(o, 0, 0, 0);
      for (let i = 0; i < 3; i++) { for (let j = 0; j < 3; j++) o[4 * j + i] -= f * u[i] * u[j]; o[12 + i] = f * u[i] * h; } return o;
    }
    const p = N.pumps[k], u = p.dir, l = pumpRadius(k, d) - p.q;
    if (n === 'pump' || n === 'plunger') return shift(o, u[0] * l, 0, u[1] * l);
    if (n === 'pump_spring') { const f = -l / p.spring_long, tx = T.supply.at[0] + u[0] * p.spring_top, tz = T.supply.at[2] + u[1] * p.spring_top; shift(o, 0, 0, 0); o[0] += f * u[0] * u[0]; o[8] = f * u[0] * u[1]; o[2] = f * u[0] * u[1]; o[10] += f * u[1] * u[1]; o[12] = tx - o[0] * tx - o[8] * tz; o[14] = tz - o[2] * tx - o[10] * tz; return o; }
    throw new Error('no such motion group: ' + g);
  }
  const each = new Set(['rod', 'crosshead', 'toggle_1', 'toggle_2', 'valve', 'valve_drive', 'quantity', 'needle_1', 'needle_2', 'needle_3', 'needle_spring_1', 'needle_spring_2', 'needle_spring_3']);
  const moving = [...each, ...Object.keys(T), ...N.pumps.flatMap((_, i) => ['pump', 'plunger', 'pump_spring'].map(n => n + '_' + (i + 1)))];
  return { pose, moving, numbers: N, angle, crankpin, crossheadZ, elbow, perCylinder: g => each.has(g), lift: (c, d) => liftAt(angle(c, d)), group: (sub, kind, n = 0) => { const a = K[sub]?.[kind]; return a === undefined ? 'still' : typeof a === 'string' ? a : a[n] ?? 'still'; }, setTurbo(ratio, d) { tcAngle += tcRatio * (d - tcDeg); tcDeg = d; tcRatio = ratio; } };
}
