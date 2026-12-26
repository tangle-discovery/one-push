// Cylinder liner and ring wear of a two-stroke with cylinder oil: rubbing (Archard) + cold corrosion (acid condensation against alkaline oil).
// Dependency-free ES module, SI inside. Input is one operating point from cycle.js simulate(); parameters are engine.json + dynamics.json via readParams().
//
//   import {wear} from './wear.js'
//   wear(P, point, {feed: 1.0 /* g/kWh */, BN: 70, sulphur: 0.027, catFines: 0, stuckRing: 0, dTliner: 0})
//     -> {z[], rubbing[], corrosion[], total[] (diametral mm per 1000 h), max, hoursToLimit, ring, acid:{...}, risks[]}
//
// Two constants are calibrated (params/dynamics.json: wear_archard, wear_neutral_kappa); see analysis/wear/calibrate.mjs. One more, wear_corrosion_limit, is assumed: see its note. The rest follows from the cycle.
const A2 = 98.08 / 32.06, FE = 55.85 / 98.08, KOH = 56.1 * 2 / 98.08;     // acid per sulphur, iron per acid, KOH per acid (by mass)

/** Saturation concentration ratio of acid over a wall at T against dew point Td (Clausius-Clapeyron, about 80 kJ/mol). */
const sat = (T, Td) => T >= Td ? 1 : Math.exp(-80e3 / 8.314 * (1 / T - 1 / Td));

export function wear(P, pt, o = {}) {
  const s = pt.summary, cyc = 60 / s.rpm, perH = 3600 / cyc, kW = s.power_kW, nz = s.linerHeights.length, dz = P.stroke / nz, area = Math.PI * P.bore * dz;
  const feed = o.feed ?? P.wear_feed, BN = o.BN ?? P.wear_BN, S = o.sulphur ?? P.wear_sulphur, dT = o.dTliner ?? 0, stuck = o.stuckRing ?? 0, cat = o.catFines ?? 0;
  const conv = P.wear_so3_conv, mGas = s.trapped, Y = s.fuelPerCycle * S * conv * A2 / mGas;            // acid mass fraction in the burnt charge
  const shift = 12 * Math.log(Math.max(S * conv, 1e-7) / (0.027 * 0.03));                                  // dew point moves about 12 K per e-fold of SO3
  const N = pt.theta.length, H = P.wear_hardness, ring = P.wear_ring_height, res = {z: [], rubbing: [], corrosion: [], total: [], acidDeposit: [], wallT: [], dewT: [], waterDewT: []};
  const alkaliTotal = feed * kW * BN / 1e3 / 1e3 / KOH;                                                    // kg acid per hour the oil can take
  let acidSum = 0;
  for (let i = 0; i < nz; i++) {
    const z = s.linerHeights[i], Tw = s.linerSurfaceT[i] + dT, a = s.acid[i], dew = a.acidDewT + shift, wdew = a.waterDewT;
    // rubbing: each ring passes twice a turn at the pressure of that moment; film collapses where the piston is slow
    let rub = 0;
    for (const half of [0, 1]) {
      let best = 0, bd = 1e9; for (let j = half ? N / 2 : 0; j < (half ? N : N / 2); j++) { const d = Math.abs(pt.x[j] - z); if (d < bd) { bd = d; best = j; } }
      const j2 = (best + 1) % N, v = Math.abs(pt.x[j2] - pt.x[best]) / (cyc / N), pr = pt.p[best];
      const film = P.wear_film_floor + (1 - P.wear_film_floor) * Math.exp(-v / P.wear_film_speed), dry = Math.min(1, film * (1 + 6 * stuck) * Math.sqrt(P.wear_feed / Math.max(feed, 0.05)));
      rub += P.wear_archard * (pr * (1 + 0.45 + 0.25 + 0.15)) * ring * dry / H;                            // pressure falls ring by ring through the pack
    }
    rub *= (1 + cat / 20) * perH * 1000 * 1e3;                                                             // mm radial per 1000 h; cat fines in mg/kg at the engine
    // corrosion: acid carried to the wall with the heat (heat/mass analogy), less what stays vapour, less what the oil neutralises
    const gasEq = pt.heatWall.liner[i] * cyc / (1100 * 900), dep = Y * gasEq * Math.max(0, 1 - sat(Tw, dew)) * perH;   // kg/h
    const alk = alkaliTotal / nz * (i === 0 ? P.wear_top_oil_share : 1), free = dep > 0 ? dep * Math.exp(-P.wear_neutral_kappa * Math.sqrt(alk / dep)) : 0;
    const raw = free * FE / 7200 / area * 1000 * 1e3, cmax = P.wear_corrosion_limit / 2, cor = cmax * (1 - Math.exp(-raw / cmax));   // the iron can only dissolve so fast
    acidSum += dep; res.z.push(z); res.rubbing.push(2 * rub); res.corrosion.push(2 * cor); res.total.push(2 * (rub + cor)); res.acidDeposit.push(dep / perH * 1e6); res.wallT.push(Tw); res.dewT.push(dew); res.waterDewT.push(wdew);
  }
  res.max = Math.max(...res.total); res.limit = P.wear_limit_frac * P.bore * 1e3; res.hoursToLimit = res.limit / res.max * 1000;
  res.acid = {mgPerCycle: acidSum / perH * 1e6, kgPerHour: acidSum, alkaliRatio: alkaliTotal / Math.max(acidSum, 1e-9)};
  const rw = P.wear_ring_rate * res.rubbing[0] / P.wear_rub_ref * (1 + 3 * stuck); res.ring = {radialPer1000h: rw, life: P.wear_ring_coating * 1e3 * 0.85 / rw * 1000};
  res.risks = [];
  if (Math.min(...res.wallT.map((T, i) => T - res.waterDewT[i])) < -10) res.risks.push('liner below the water dew point: wet corrosion, lacquer, oil film washed');
  if (res.acid.alkaliRatio < 2) res.risks.push('cylinder oil nearly spent: brown, clover-leaf corrosion between the oil quills');
  if (res.wallT[0] > 273.15 + 260) res.risks.push('oil film at the top ring burning off: scuffing within hours');
  if (feed < 0.55) res.risks.push('feed below what the rings need to stay wet');
  if (stuck > 0.3) res.risks.push('stuck ring: gas blows past, film burnt in a stripe, scavenge box warms');
  return res;
}
