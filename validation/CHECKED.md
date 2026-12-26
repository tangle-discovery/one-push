# What is checked, what was fitted, what misses

This engine was drawn and calculated from published papers. **Nobody built it, and nobody measured it.** Below, its figures stand beside the ones its maker printed. "Fitted" means we turned a knob until a figure agreed, so that agreement proves nothing. Made by `python analysis/engine/checked.py` from the latest results.

## What misses, worst first

| What | Ours | Printed | Off | Why |
|---|---|---|---|---|
| Sideways twisting of the engine, three times a turn | 3182 kN m | 4577 | -30 % | The push of the gas and the swing of the pistons nearly cancel here, so a small error in either shows large. Only a pressure curve measured on this engine would tell which. We changed nothing to hide it. |
| Load on main bearing 3, engine stopped | 572 kN | 350 to 550 | 22 over | The shaft line behind the engine belongs to the ship, and ours is assumed. With its first bearing 9 m off: 572 kN; 7 m off: 550. The maker's own simple model, with the same assumed line, gives 599. |
| air flow (RT-flex96C-B manual, 14 cylinders, tropical (Table 7.1, listed maxima)) | 6.55 kg/kWh | 7.69 | -14.8 % | the print lists the most a yard must allow for, so ours should be lower; how much lower is not known. The width of our scavenge ports is assumed and may be too small |
| Fuel burnt at 25 % (7K98MC shop trial) | 179.2 g/kWh | 186.4 | -3.9 % | measured on a similar engine of another maker, run through our model; it burns too little there, and we do not know why |
| exhaust before turbine at 25 % (7K98MC shop trial) | 633 K | 577 | +9.8 % | measured on a similar engine of another maker, run through our model with our exhaust valve and ports, because its own are not known |
| crown 5 mm below the surface (Crown temperature, 50-bore research engine (DTU thesis, Heat Transfer in Large Two-Stroke Marine Diesel Engines, 3.1.3: "in the order of 400 C")) | 286 degC | 400 | -28.6 % | another engine, printed as "in the order of". Our cooling of the crown by oil is assumed; this is not to be read as a real temperature |
| Fuel burnt at 75 % (7K98MC shop trial) | 170.5 g/kWh | 176.1 | -3.2 % | measured on a similar engine of another maker, run through our model; it burns too little there, and we do not know why |
| air flow (RTA96C manual, tropical heat balance (listed maxima)) | 6.63 kg/kWh | 7.38 | -10.1 % | the print lists the most a yard must allow for, so ours should be lower; how much lower is not known. The width of our scavenge ports is assumed and may be too small |
| Fuel burnt at 100 % (7K98MC shop trial) | 172.8 g/kWh | 178 | -2.9 % | measured on a similar engine of another maker, run through our model; it burns too little there, and we do not know why |
| exhaust before turbine at 50 % (7K98MC shop trial) | 642 K | 600 | +7.1 % | measured on a similar engine of another maker, run through our model with our exhaust valve and ports, because its own are not known |
| charge-air cooler heat / power (RTA96C manual, tropical heat balance (listed maxima)) | 27.8 % | 34.1 | -18.4 % | the print lists the most a yard must allow for, so ours should be lower; how much lower is not known |
| Fuel burnt at 50 % (7K98MC shop trial) | 175 g/kWh | 179.6 | -2.6 % | measured on a similar engine of another maker, run through our model; it burns too little there, and we do not know why |
| compression pressure at 50 % (7K98MC shop trial) | 64.6 bar | 72.1 | -10.4 % | measured on a similar engine of another maker, run through our model with our exhaust valve and ports, because its own are not known |
| compression pressure at 75 % (7K98MC shop trial) | 93.4 bar | 99.7 | -6.3 % | measured on a similar engine of another maker, run through our model with our exhaust valve and ports, because its own are not known |
| heat to walls and friction / power (RTA96C manual, tropical heat balance (listed maxima)) | 22.5 % | 27.5 | -18.2 % | the print lists the most a yard must allow for, so ours should be lower; how much lower is not known |
| exhaust before turbine at 75 % (7K98MC shop trial) | 644 K | 614 | +4.8 % | measured on a similar engine of another maker, run through our model with our exhaust valve and ports, because its own are not known |
| exhaust before turbine at 100 % (7K98MC shop trial) | 693 K | 664 | +4.4 % | measured on a similar engine of another maker, run through our model with our exhaust valve and ports, because its own are not known |

## What was not fitted, and how near it comes

| What | Ours | Printed | Off | Likely reason |
|---|---|---|---|---|
| Weight of a connecting rod | 7.6 t | 7.9 | -3.7 % | sizes read off small printed sections, details of our own |
| Weight of a piston with its rod | 5.2 t | 5.5 | -4.7 % | sizes read off small printed sections, details of our own |
| Weight of a crosshead with its shoes | 7.4 t | 7.5 | -0.7 % | sizes read off small printed sections, details of our own |
| Turning inertia of the whole engine, flywheel in | 609 t m2 | 566 | +7.7 % | the shapes of webs, counterweights and flywheel are our own, and more of their weight lies far from the axis |
| Fuel burnt at full load | 171.8 g/kWh | 171 | +0.5 % | gas exchange or burning; print cannot tell which |
| Fuel burnt at 50 % | 170 g/kWh | 167.5 | +1.5 % | gas exchange or burning; print cannot tell which |
| Fuel burnt at 60 % | 168.6 g/kWh | 165.8 | +1.7 % | gas exchange or burning; print cannot tell which |
| Fuel burnt at 70 % | 167.7 g/kWh | 165.2 | +1.6 % | gas exchange or burning; print cannot tell which |
| Fuel burnt at 80 % | 167.9 g/kWh | 165.4 | +1.5 % | gas exchange or burning; print cannot tell which |
| Fuel burnt at 90 % | 169.6 g/kWh | 166.8 | +1.7 % | gas exchange or burning; print cannot tell which |
| How far one crank throw gives when pushed along the crank | 1.22 mm per million newtons | 1.14 | +7.7 % | the shape of our webs is our own; the printed figure is that of the plain bar in the maker's simple model |
| Load on main bearing 2, engine stopped | 502 kN | 350 to 550 | inside | |
| Opening of the webs of cylinder 1 when it is turned | +0.39 mm | -0.27 to +0.44 | inside | |

Over all, 27 of 42 predictions of the pressure and heat model fall inside limits that we chose ourselves.

## What was fitted

- **The crank angles.** The maker prints no firing order for 14 cylinders. We found angles that reproduce his table of shaking forces. So the first-order shaking (14 and 17 kN, 47 and 54 kN m; printed 15, 15, 44, 46) is fitted to that same table. What it does test is the weights. Which end cylinder 1 is at in that order remains an assumption.
- **The weight of the crankshaft** (412 t; printed 414.6): the thickness of its webs is not printed, so they were drawn to come near that weight, and the total proves nothing. The two halves do test it: driving half 211.3 t (printed 214.6), 3.3 t too light; free half 200.5 t (printed 200.0). By length: driving half 13.99 m (printed 13.99), free half 12.95 m (printed 12.95), 0.00 m too short. Ours are the forged pieces alone; the manual does not say whether its figure takes in wheels, bolts or counterweights, 11.2 t here. Printed: RT-flex96C-B Marine Installation Manual, version a2, p. 18-3.
- **Small counterweights** on four throws: computed from the same table.
- **When the exhaust valve closes** (262.2 degrees): set so that the pressure before firing, measured against the air pressure at the ports, agreed with a trial sheet. It was not set again when the drawn valve and ports went in; now that ratio is 2.4 % too low. The compression ratio (18.37) follows from our drawing; print allows anything from 15 to 22.
- **The highest pressure in the cylinder**: a setting of the engine, taken from print.
- **How easily air passes ports and valve**: set on one trial of a similar engine of another maker, when both openings in the model were still larger than drawn. It was not set again after they were put right.
- **The height of the first shaft bearing behind the engine**: set so that main bearing 1 carries 75 kN, in the maker's range of 10 to 140.

## What nothing checks

- **The width of the scavenge ports** is our assumption; their number and height are read off the maker's section. The engine takes in less air than the maker prints, and this may be part of the reason.
- **Oil films and the strength of the crankshaft's fillets** are not given at all: see `dense/LIMITS.md`.
- **The twisting speeds of the shaft line:** no printed figure for 14 cylinders was found. The propeller and its shaft are assumed.
- **The press fits that hold the crankshaft together.** Interference and friction are assumed. With every cylinder firing the joints hold 1.44 times the largest twist. In the worst case the maker allows, all gear of one cylinder out, ours hold 0.92 times: too little. A real engine is allowed to run so; see `validation/engine/crank_train.md`.

More: `validation/cycle/results.md` and `holdout.md` (pressure, fuel, heat), `validation/engine/crank_train.md` (forces, twisting, one cylinder out), `dense/LIMITS.md` (known limits).
