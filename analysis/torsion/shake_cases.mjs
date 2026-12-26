// What a person feels: normal, one cylinder without fuel, one with its running gear hung up; with and without lateral stays. mm/s.
import {P, cycle} from './load.mjs'; import {engine, shake} from '../../model/dynamics.js';
const f = x => (x * 1e3).toFixed(2);
for (const rpm of [102, 90, 80, 60]) { const c = cycle({load: (rpm / P.rpm) ** 3, rpm}), E = {normal: engine(P, c, {rpm}), 'no fuel in 5': engine(P, c, {rpm, cutCylinders: [5]}), 'gear out of 5': engine(P, c, {rpm, runningGearRemoved: [5]}), 'gear out of 1': engine(P, c, {rpm, runningGearRemoved: [1]})};
  for (const [n, e] of Object.entries(E)) for (const br of rpm === 102 && n === 'normal' ? [true, false] : [true]) { const S = shake(P, {before: e, bracing: br}).before, g = S.gallery;
    console.log(rpm, (n + (br ? '' : ', no stays')).padEnd(20), 'gallery rms XYZ', g.axes.map(a => f(a.rms)).join(' '), '| worst order', g.worstOrder, f(g.worstOrderPeak), 'zone', g.engineZone.slice(0, 3), '| deckhouse weighted XYZ', S.deckhouse.axes.map(a => f(a.weighted)).join(' '), 'rms', S.deckhouse.axes.map(a => f(a.rms)).join(' ')); } }
