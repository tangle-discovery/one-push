# Fault signs, direction by direction

Written by `node analysis/cycle/signs.mjs --write`; do not edit. The manual is the RT-flex50-D Operation Manual, a smaller sister engine; it gives directions, no sizes, "at the same load indication".
Changes are ours at 85 and 50 % load.

**24 of 26 directions agree, 0 in part, 2 disagree.** 2 more were set from this very list and prove nothing.
8 of the 24 carry a star: there the manual names a cause of smoke or surging, not a gauge and a direction, and the gauge is our reading of it.

| fault in the manual | how we model it | gauge | manual | ours | verdict | page |
|---|---|---|---|--:|---|---|
| piston rings leaking | ring 1 | piston cooling oil | rises | +43.2 / +37.9 kW | agrees | 0840-1 |
| piston rings leaking | ring 1 | jacket water | rises | +33.6 / +30.3 kW | agrees | 0840-1 |
| piston rings leaking | ring 1 | piston underside | rises | +11.5 / +16.7 K | agrees | 0840-1 |
| piston rings leaking | ring 1 | compression pressure | falls | -1.31 / -0.999 bar | agrees | 0820-1 p.2 * |
| exhaust valve leaking | valveLeak 1 | exhaust, that cylinder | rises | +43.9 / +59.9 K | agrees | 0820-1 p.1 |
| exhaust valve leaking | valveLeak 1 | compression pressure | falls | -5.42 / -3.9 bar | agrees | 0820-1 p.2 * |
| injection nozzles worn, one cylinder | nozzleWear 1 | exhaust, that cylinder | rises | +12.7 / +13.3 K | set from the manual | 0820-1 p.1 |
| injection nozzles worn, all | nozzleWear 1, all | exhaust before turbocharger | rises | +10.8 / -3.77 K | set from the manual | 0820-1 p.1 |
| nozzle in poor condition, tip broken | injector 1: dribble and coarse spray, same fuel | exhaust, that cylinder | falls | +14.8 / +13.9 K | **disagrees** | 0820-1 p.1 |
| less fuel to one cylinder | overFuel -0.1 | exhaust, that cylinder | falls | -37.4 / -36.4 K | agrees | 0820-1 p.1 |
| cylinder fails (no injection) | misfire | distance from surging | falls | -0.377 / -0.448 points | agrees | 0820-1 p.5 |
| fire under the piston | scavFire 1 | exhaust, that cylinder | rises | +177 / +328 K | agrees | 0450-1, 0820-1 p.1 |
| fire under the piston | scavFire 1 | piston underside | rises | +122 / +259 K | agrees | 0450-1 |
| fire under the piston | scavFire 1 | distance from surging | falls | -0.52 / -1.2 points | agrees | 0450-1 |
| turbocharger fouled | fouledTC 1 | scavenge pressure | falls | -0.355 / -0.163 bar | agrees | 0820-1 p.1 |
| turbocharger fouled | fouledTC 1 | exhaust before turbocharger | rises | +99 / +97.6 K | agrees | 0820-1 p.1 |
| turbocharger fouled | fouledTC 1 | air per fuel (smoke when it falls) | falls | -0.187 / -0.123  | agrees | 0820-1 p.2 * |
| turbocharger fouled | fouledTC 1 | distance from surging | falls | -18.4 / -13.7 points | agrees | 0820-1 p.5 * |
| air cooler fouled on the air side | fouledCooler 1 | scavenge pressure | falls | +0.152 / +0.0888 bar | **disagrees** | 0820-1 p.1 |
| air cooler fouled on the air side | fouledCooler 1 | exhaust before turbocharger | rises | +23.3 / +17.6 K | agrees | 0820-1 p.1 |
| air cooler fouled on the air side | fouledCooler 1 | air per fuel (smoke when it falls) | falls | -0.101 / -0.0967  | agrees | 0820-1 p.2 * |
| air cooler fouled on the air side | fouledCooler 1 | distance from surging | falls | -4.02 / -4.4 points | agrees | 0820-1 p.5 * |
| hot air at the turbocharger intake | ambientT 318 K | scavenge pressure | falls | -0.168 / -0.0954 bar | agrees | 0820-1 p.1 |
| hot air at the turbocharger intake | ambientT 318 K | exhaust before turbocharger | rises | +26.9 / +34.4 K | agrees | 0820-1 p.1 |
| turbocharger nozzle ring partly choked | turbine area -10 % | scavenge pressure | rises | +0.272 / +0.232 bar | agrees | 0820-1 p.1 |
| scavenge ports dirty, all | port area -20 % | exhaust before turbocharger | rises | +20.2 / +37.9 K | agrees | 0820-1 p.1 |
| scavenge ports dirty, all | port area -20 % | air per fuel (smoke when it falls) | falls | -0.0995 / -0.102  | agrees | 0820-1 p.2 * |
| auxiliary blowers off at part load | blower off, 25 % load | air per fuel (smoke when it falls) | falls | -0.106  | agrees | 0820-1 p.2 * |

## Reading it

- **Worn nozzles.** The model used to cool the exhaust, because it only made the holes bigger. Now part of the fuel leaves as coarse drops that burn on into the expansion
  (`worn_coarse_share`, `worn_drop_time`, both assumed). We put that in after reading this manual, so the direction is the manual's, not a prediction. What happens to peak
  pressure is open: bigger holes push it up, coarse drops pull it down, and with our guess they nearly cancel down to half load. Below that the drops win.
- **Nozzle tip broken: we do not have that fault.** The manual lists nozzles in both columns: worn, the exhaust rises; "in poor condition, nozzle tip broken", it falls. Our
  nearest fault is an injector that dribbles after closing and sprays coarsely with all its fuel, which burns late and heats the exhaust.
- **Cooler fouled on the air side: ours is mostly the wrong fault.** We add resistance and 25 K warmer air. The resistance alone lowers scavenge pressure, as the
  manual says; the warmer air raises it, by heating the exhaust that drives the turbine, and wins. Read our `fouledCooler` as a cooler fouled on the water side.
- **A dead cylinder and surging.** The manual warns of it. Our compressor sees only averages over the turn, and the average hardly moves. The gulp and pause of one missing cylinder is not in it.
- "Agrees" means the direction, nothing more. The faults were built by people who knew roughly what they do, so this is a check for mistakes, not a test of prediction.
- Not in the model, so not in the table: failed air flaps, a fouled exhaust boiler, a valve that does not open, broken thermometers, water leaks.
- Ours, with no list in the pages we opened, so unchecked here: injection early or late, scavenge air too cold, water carried over from the cooler, liner coolant too cold. Too much fuel
  to one cylinder is not listed either; only the opposite is.
