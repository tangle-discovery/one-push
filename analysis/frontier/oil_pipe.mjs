// 1949: a cylinder lubricator that finished its stroke 30 degrees before bottom centre delivered its oil about 20 degrees later, and on another engine there was
// "at best a continuous dribble". Why should a pump push at one moment and the oil arrive at another? Ask it of our cylinder's oil dose.
// Compare the dose for one quill with the oil the pipe takes up just by being squeezed. Assumed: pipe 5 m long, 6 mm bore, 40 bar to open the quill, bulk modulus 1.6 GPa, rigid pipe.
// Run: node analysis/frontier/oil_pipe.mjs
import { json } from '../cycle/lib.mjs'; import { P } from '../torsion/load.mjs';
const e = json('params/engine.json'), feed = 1.0, quills = 16, rho = 0.93, L = 5, d = 6e-3, K = 1.6e9, dp = 40e5;
const g = feed * P.power_cyl / 1e3 / (P.rpm * 60) / quills, dose = g / rho, pipe = Math.PI / 4 * d * d * L * 1e6, taken = pipe * dp / K, wave = L / Math.sqrt(K / (rho * 1e3)), deg = P.rpm * 6;
console.log(JSON.stringify({ dose_per_quill_per_turn_mm3: +(dose * 1e3).toFixed(0), oil_standing_in_the_pipe_mm3: Math.round(pipe * 1e3), pipe_takes_up_when_squeezed_mm3: +(taken * 1e3).toFixed(0), turns_of_dose_lost_in_the_squeeze: +(taken / dose).toFixed(1), pressure_wave_down_the_pipe_deg_of_crank: +(wave * deg).toFixed(1), turns_for_oil_to_travel_the_pipe: Math.round(pipe / dose) }, null, 1));
