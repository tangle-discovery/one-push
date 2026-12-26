# Uneven fuel for a shaft with one cylinder missing: what was already known

Written before any run of this study, 24 December 2026.

**The question.** One cylinder's running gear is out and thirteen run. Can they share the fuel unevenly, at the same total power, so that the shaft twists as little as it did with fourteen? How uneven, at what cost, and does it help the ship too?

## The idea is not ours

Every page below was on a host closed to us. These are **search excerpts, pages not opened**.

| Source | What the excerpt says | What it leaves open |
|---|---|---|
| European patent EP 0447697, Mitsubishi Jukogyo, priority 1990, "Apparatus for suppressing torsional vibration of a crank shaft of a diesel engine" | "adjusts a fuel injection timing and a fuel injection period (injection amount) for each cylinder in the vicinity of a resonant point of torsional vibration"; the example is "a diesel engine for a ship having six cylinders" | all cylinders running |
| "Model-based torsional vibration control of internal combustion engines", IET Control Theory and Applications, 2008 | fuel corrected cylinder by cylinder on a six-cylinder 6 MW power-plant engine; vibration "well below admissible levels" | all cylinders running; no figure for the size of the corrections in the excerpt |
| US patent 6 820 593, "Regulation of true running for diesel engines" | "the injection quantity must be corrected individually for each cylinder if a resultant based on the low-frequency vibration fractions is not equal to zero"; the factors come from a run in which cylinders are cut out one at a time | a failed cylinder is mentioned as something that distorts the speed curve; we could not read whether the rest are then trimmed for it |
| "Power Balancing of Internal Combustion Engines", IFAC 2014, a seven-cylinder 3.5 MW engine | power balancing "does not imply the elimination of vibration frequency components when applied to an engine with flexible crankshaft" | a warning: equal cylinders are not the same as a quiet shaft |
| "Active Torsional Vibration Control for Large Two Stroke Marine Diesel Engines", SAE 981041, 1998, on a Sulzer 6RTA62 | a pilot injection and delayed combustion at the same mean pressure lowers the dangerous harmonic | works on every cylinder alike |

So uneven fuel against shaft twist is old, for ships' engines too. **We did not find it used to fill the gap of a cylinder whose gear is out.** That is a statement about a short search, not about the world.

**How far may one cylinder be trimmed?** No maker's rule found. What we do have, opened by the sources lead (`sources/cylinder_out.md`): on this engine an alarm sounds if one cylinder's exhaust is 50 °C off the others, with a slow-down at 70 °C off; and no cylinder may pass 515 °C.

**How far I looked.** Thirteen web searches in English, one query to OSTI, one to the Internet Archive's full text, thirteen queries to the local index of old engineering journals (1902 to 1989). The journals gave nothing on this. Fourteen hosts refused; they are in the list of hosts wanted.

## What our own files had already told me

This prediction is not blind. From `analysis/edge2` I knew, at 98 rpm:
- shaft at about 0.12 of its limit with fourteen, 0.87 to 1.00 with one gap (cylinder 1: 0.87 to 0.92);
- with fuel uneven by up to 10 %, 0.53 to 0.67; by up to 5 %, 0.70 to 0.83. That run scaled the gas force in a straight line with fuel and computed no cost;
- 10 % more fuel means about 35 K hotter exhaust;
- almost all of the twist with a gap is the once-a-turn part;
- the best pattern for cylinder 8, so I had seen that it is nearly all or nothing.

New here: how far one must go to get right back, a real cycle for every fuel setting, the cost, the ship, and whether a trim worked out on one shaft helps on another.
