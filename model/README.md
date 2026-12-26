# The cycle model

`cycle.js` computes the closed cycle of a uniflow two-stroke with its turbocharger: no dependencies, runs in node and in a page.
This folder stands alone. Copy it out and run `node model/examples/own-two-stroke.mjs` (Node 20 or later).

```js
import { engine, cycle } from './defaults.js';
import { loadParams, simulate, firstSigns } from './cycle.js';
const P = loadParams(engine, cycle);                // later tables win; pass your own objects of the same shape
const r = simulate(P, { load: 0.85 });              // propeller law unless you pass rpm
r.p[90];  r.summary.bsfc;                           // Pa, 90 deg after firing TDC; g/kWh
const b = simulate(P, { load: 0.85, faults: { valveLeak: 1 } });
firstSigns(r, b);                                   // what the gauges show, largest first
```

SI inside; angles in degrees, speed in 1/min, `bsfc` and `NOx_gkWh` in g/kWh. The first call for a set of parameters matches
the turbine and the injection timing (0.4 to 3 s measured, on a heavily loaded machine);
later calls took 20 to 65 ms, median, from 100 down to 25 % load.
For a slider pass `warm: previous.warm`.

## Your own two-stroke

`node model/examples/own-two-stroke.mjs` runs three engines: this one, a 50-bore ship engine and an 80 mm bench engine.

```js
const mine = scaleEngine(P, { bore: 0.50, stroke: 2.00, n_cyl: 6, n_turbochargers: 1, rpm: 124, bmep: 19.5e5, p_max: 155e5 });
simulate(mine, { load: 1 }).summary;
```

(`P` as above; `import { scaleEngine } from './cycle.js'` too.)

Give what you know; the rest is scaled by similarity. Then replace scaled guesses by your own numbers, in this order of effect:
`p_scav`, `compression_ratio_geom` with `exh_close`, `nozzle_area`, `exh_open`, `exhaust_valve_d`, `scav_port_open`,
`scav_port_width_frac`, `eta_c`, `eta_t`. No turbocharger: `blown: true` holds `p_scav` with a driven blower and charges its
work to the shaft. The bench engine uses combustion constants from an engine twelve times its bore: a sketch, not a prediction.

## Options

| option | meaning |
|---|---|
| `load`, `rpm` | share of rated power (0.05 to 1.15); speed |
| `faults` | `ring`, `valveLeak`, `injector`, `nozzleWear`, `scavFire`, `fouledTC`, `fouledCooler` (0 to 1); `injTiming` (deg, + late); `overFuel` (share); `misfire`; `nCut` (unfuelled cylinders); `coldLiner` (K); `waterCarryover` (kg/kg air); `scavAirT`, `ambientT` (K); `scope: 'all'`; `holdRack` (no governor) |
| `stepDeg`, `sub` | output step (1); finer internal steps (1 means 0.5 deg while gas or fuel flows) |
| `receivers`, `fuel` | hold receiver state or fuel per cycle, to compare with another code |

`summary.others` and `summary.cut` give the healthy and the unfuelled cylinders. Check `summary.converged`; `summary.indicativeOnly` is true below 15 %
load, where the auxiliary blowers carry the engine and the air flow curve is not smooth. Valve timing, valve size
and compression ratio live in `engine.json` only; `cycle.json` adds the rest. Load both.
`defaults.js` is a copy of the values from `params/`, where the source of each is given; after changing `params/` run
`node analysis/cycle/defaults.mjs --write`.

## What is inside

- **Gas**: air, stoichiometric products and water, NASA polynomials. Fuel energy, work, heat and flows balance to better than 1e-4 of the fuel energy at the default tolerance, 2e-7 when run to full convergence.
- **Injection**: rail pressure through the hole area, with a rate ramp. Peak-pressure rule: timing holds `p_max` down to `pmax_hold_load`, then stays.
- **Burning**: delay, then what was prepared burns quickly, then a rate set by the turbulence the spray itself makes. No Wiebe curve, so faults and load change the shape by themselves.
- **Scavenging**: the old gas leaves first; `scav_mix` is how much the fresh air stirs it. Compressible flow through ports and valve, receiver ripple from all cylinders.
- **Turbocharger**: turbine as stator and rotor in series, efficiencies against pressure ratio, compressor and turbine work balanced.
- **Walls**: Hohenberg's coefficient, checked against two makers' heat balances; surface temperatures from the mean flux and a wall resistance; swing at the surface. The valve cools through its seat, whose contact weakens with gas pressure.
- **Worn nozzles**: bigger holes, and part of the fuel in coarse drops that burn late. The hotter exhaust was put in to agree with a maker's manual; it is not a prediction.
- **Stuck ring**: gas leaking past heats the ring belt, the liner and the box below. The leak area and the share of heat left on the way are guesses: trust the direction of the signs, not their size.
- **NOx**: 24 parcels of burnt gas, Zeldovich kinetics.

## How far to trust it

`validation/cycle/results.md` lists every hit and miss. In short: specific consumption 2 to 4 g/kWh above the maker's curve
from 50 to 100 % load, and 4 to 7 below a shop-tested relative from another maker; the heat balance at full load within about a point of fuel
of the maker's, term by term (`heat_balance.md`); charge and compression pressure within 3.5 bar of two trials. Weak: friction, all metal temperatures (crown probably 50 to 100 K too cold, and 117 K below our own finite-element section; the valve cools below 75 % load where a maker's letter shows it heating),
NOx, surge margin, loads below about 15 %, and the fuel penalty of cut-out cylinders (`nCut`): 2 to 5 % where one test found about 3 to 15 (`validation/cycle/cutout.md`).

Checks: `analysis/cycle/check.mjs` (seconds, exits 1 on drift), `validate.mjs`, `convergence.mjs`, `faults.mjs`, `second_code.py`
(Cantera; run `export_point.mjs 1` first), `hand_calculation.md`.
