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
