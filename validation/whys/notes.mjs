// The other notes: reasons that our own model can try.   node validation/whys/notes.mjs   (about 20 s)   -> notes.json
// Each entry: the effect with the named cause, and without it. What was put in by hand is said in "what".
import { C, D, Q, base, params, run, f, keep, save, eng } from './lib.mjs';
const PI = Math.PI, h = run(base, { load: 1 }), s = h.summary, A = PI * base.bore ** 2 / 4, pp = a => Math.max(...a) - Math.min(...a), Es = 206e9;

{ const i = Math.round(s.evo ?? 120), p = h.p[i], d = eng.exhaust_valve_d.value / 1e3; keep('exhaust_valve', 'gas under the valve when it has to open; the opening angle is assumed', { opens_deg: f(i), gas_bar: f(p / 1e5), force_kN: f((p - s.pexh) * PI * d ** 2 / 4 / 1e3), tonnes: f((p - s.pexh) * PI * d ** 2 / 4 / 9810) }); }

{ const n = run(base, { load: 1, fuel: s.fuelPerCycle, faults: { holdRack: true, scavAirT: 308 }, receivers: { pS: 1.04e5, pE: 1.013e5 } }).summary; keep('turbo_rotor', 'air left in a cylinder with 1.04 bar instead of the turbochargers\' pressure; some push is needed or none goes in at all', { with_kg: f(s.trapped), without_kg: f(n.trapped), share: f(n.trapped / s.trapped), with_bar: f(s.pscav / 1e5) }); }

{ const small = (k, v) => run(params({ [k]: base[k] / v }), { load: 1 }), g = r => ({ exhaust_swing_bar: f(pp(r.pExhRec) / 1e5), air_swing_bar: f(pp(r.pScavRec) / 1e5) });
  keep('receivers', 'swing of the pressure in the two big pipes, and with a tenth of their room; the rooms are our estimate', { as_drawn: { exhaust_m3: base.V_exh_rec, air_m3: base.V_scav_rec, ...g(h) }, exhaust_pipe_a_tenth: g(small('V_exh_rec', 10)), air_pipe_a_tenth: g(small('V_scav_rec', 10)) }); }

{ const no = run(params({ seat_contact_share: .5, R_valve: base.R_valve * 4 }), { load: 1 }).summary; keep('valve_seat', 'valve temperature, and with a contact that lets a quarter of the heat through; how well the seat takes heat is assumed', { with_C: f(s.valveTemp - 273.15), poor_contact_C: f(no.valveTemp - 273.15) }); }

{ const H = run(params({ T_cool_liner: base.T_cool_liner - 50 }), { load: 1 }).summary, g = x => ({ wall_top_C: f(x.acid[0].wallT - 273.15), margin_to_acid_K: x.acid.map(a => f(a.margin)), margin_to_water_K: x.acid.map(a => f(a.waterMargin)) }); keep('acid', 'how far the liner wall is above the point where acid settles, from the top down (less than nothing: acid settles), at full load, and with the cooling water 50 degrees colder', { heights: s.acid.map(a => f(a.height)), normal: g(s), colder_water: g(H) }); }

{ const J0 = Q.J_ends - Q.J_front, chain = o => D.torsion(Q, o).modes.filter(m => m.cpm > 1).slice(0, 4).map(m => f(m.cpm, 4)); keep('flywheel', 'own swinging speeds of the shaft, a minute, with this wheel, none, and one eight times as heavy; and how unevenly the engine would push without it', { as_is: chain({}), none: chain({ J_flywheel: J0 * .01 }), eight_times: chain({ J_flywheel: J0 * 8 }) }); }

{ const E = D.engine(Q, h, { rpm: 102 }), keys = Object.keys(Q).filter(k => /balanc|m_unb/.test(k)); const g = o => { const e = D.engine(o, h, { rpm: 102 }); return { M1v_MNm: f(e.external.M1v / 1e6), M1h_MNm: f(e.external.M1h / 1e6), F1v_kN: f(e.external.F1v / 1e3) }; }; keep('counterweight', 'end-over-end pull of the whole engine once a turn', { fields: keys, external: Object.keys(E.external), as_is: g(Q) }); }

{ const w0 = 15 * PI / 30, J = D.shaftLine(Q, {}).J.reduce((a, b) => a + b, 0), Tf = s.engine_kW * 1e3 * (1 / s.etaMech - 1) / (102 * PI / 30); const low = base.fmep_a * A * base.stroke * 14 / (2 * PI) * (base.fmep_a < 5 ? 1e5 : 1); keep('starting', 'power to bring her to 15 turns in 5 seconds, against the 22 kW of the turning motor; friction at that speed is the load-independent part', { energy_kJ: f(J * w0 ** 2 / 2e3), mean_power_kW: f(J * w0 ** 2 / 2e3 / 5 + low * w0 / 2 / 1e3), friction_at_15_rpm_kW: f(low * w0 / 1e3) }); }

{ const eps = eng.compression_ratio_geom.value, Vs = A * base.stroke, Vc = Vs / (eps - 1); let v = 0; const at = 340, k = D.kinematics(Q, at, 102), rate = Math.abs(k.v) * A; const hole = PI * .05 ** 2 / 4, dp = 200e5, out = .7 * hole * Math.sqrt(2 * dp / 1000);
  keep('water', 'room left over the piston at the top, and how fast water could leave through a relief valve of 50 mm (our size) at 200 bar against how fast the piston comes, 20 degrees before the top', { room_litres: f(Vc * 1e3), piston_pushes_litres_per_s: f(rate * 1e3), valve_lets_out_litres_per_s: f(out * 1e3) }); }

{ const bolt = (L, stress, set) => ({ length_mm: L, stretched_mm: f(stress / Es * L), left_after_settling: f(1 - set / (stress / Es * L)) }), S = 250e6; keep('long_bolts', 'pull left when the joint settles by a tenth of a millimetre: the stud as long as it is, and one a tenth as long; 250 MPa of pull is ours', { cover_stud: bolt(2773, S, .1), short: bolt(277, S, .1), main_stud: bolt(771, S, .1), main_stud_short: bolt(154, S, .1) }); }

{ const t = 1; keep('skins', 'stiffness in bending goes with the third power of the thickness, strength against pressure with the first', { three_thin_against_one_thick: f(3 / 27) }); }
save('notes.json');
