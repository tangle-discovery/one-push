// Two constants, two numbers, at full load on 2.7 % S, 1.0 g/kWh, BN 70 (both numbers assumed inside published bands): rubbing takes 0.030 mm per 1000 h (diametral) at the top ring,
// where the wall is hotter than the acid dew point, and corrosion takes at most 0.010 mm lower down. Writes wear_archard, wear_neutral_kappa, wear_rub_ref with --write. The other cases are predictions.
import {readFileSync, writeFileSync} from 'node:fs'; import {P, cycle} from '../torsion/load.mjs'; import {wear} from '../../model/wear.js';
const c1 = cycle({load: 1}), Q = {...P}, rub = 0.030, cor = 0.010;
Q.wear_archard *= rub / wear(Q, c1).rubbing[0]; let lo = 0, hi = 60; for (let i = 0; i < 60; i++) { Q.wear_neutral_kappa = (lo + hi) / 2; Math.max(...wear(Q, c1).corrosion) > cor ? lo = Q.wear_neutral_kappa : hi = Q.wear_neutral_kappa; } Q.wear_rub_ref = rub;
const f = new URL('../../params/dynamics.json', import.meta.url), d = JSON.parse(readFileSync(f)); let drift = 0;
for (const k of ['wear_archard', 'wear_neutral_kappa', 'wear_rub_ref']) { drift = Math.max(drift, Math.abs(d[k].value / Q[k] - 1)); d[k].value = +Q[k].toPrecision(4); }
if (process.argv.includes('--write')) writeFileSync(f, JSON.stringify(d, null, 1)); else console.log('drift of stored constants', drift.toExponential(1));
const show = (n, w) => console.log(n.padEnd(34), 'top', w.total[0].toFixed(3), '= rub', w.rubbing[0].toFixed(3), '+ corr', w.corrosion[0].toFixed(3), '| most corr', Math.max(...w.corrosion).toFixed(3), 'at', w.z[w.corrosion.indexOf(Math.max(...w.corrosion))].toFixed(2), 'm', '| max', w.max.toFixed(3), 'mid', w.total[8].toFixed(4), '| h to 0.7 %', Math.round(w.hoursToLimit), '| acid mg/cycle', w.acid.mgPerCycle.toFixed(1), 'alkali x', w.acid.alkaliRatio.toFixed(1), w.risks.length);
console.log('kappa', Q.wear_neutral_kappa.toFixed(2), 'archard', Q.wear_archard.toExponential(2)); show('100 % load', wear(Q, c1));
const c25 = cycle({load: .25}), c50 = cycle({load: .5});
show('50 % load', wear(Q, c50)); show('25 % load', wear(Q, c25)); show('25 %, 3.5 % S', wear(Q, c25, {sulphur: .035})); show('25 %, 0.5 % S, BN 25', wear(Q, c25, {sulphur: .005, BN: 25})); show('100 %, 0.5 % S, BN 25', wear(Q, c1, {sulphur: .005, BN: 25}));
show('100 %, feed 0.6', wear(Q, c1, {feed: .6})); show('25 %, liner +35 K', wear(Q, c25, {dTliner: 35})); show('100 %, stuck ring', wear(Q, c1, {stuckRing: 1})); show('100 %, cat fines 15 ppm', wear(Q, c1, {catFines: 15}));
