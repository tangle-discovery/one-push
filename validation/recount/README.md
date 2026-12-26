# Ten numbers, worked out a second time

This engine exists only as a digital model. Nothing of it was built or measured by us. The page about it is full of numbers, so somebody who had made neither the model nor the page took ten of them and worked them out again **by another route**: own formulas, a short program of its own (`recount.py`), and printed inputs looked up in the maker's papers themselves. Where the two routes differ, it says so here, largest difference first.

A second sum that agrees does not prove that a real engine would do the same. It shows that the number is not a slip of the pen or a fault of one program.

## The ten, largest miss first

| What the page said on 25 December 2026 | Second route | Page against second route | Verdict |
|---|--:|--:|---|
| Air: "167 kg of air a second" | 131 kg/s (124 to 150) | +28 % | **wrong** |
| Bearing at the crosshead: "about 700 tonnes at the worst moment" | 809 t (805 to 818) | -13.5 % | **wrong, too low** |
| Sideways push of the rod: "up to 115 tonnes" | 105 t (103 to 107) | +10 % | **wrong, too high** |
| Weight of the engine: "2300 tonnes" | 2188 t | +5 % | right as a quotation |
| One cylinder missing: "285 tonnes, once a turn" | 281 t | +1.6 % | right at 98 turns a minute, which the README does not say |
| "27 metres long" | 27.3 m | -1.1 % | right, rounded |
| Peak pressure: "146 bar" | 145 bar, printed | +0.8 % | right as a quotation, but no test |
| Weight of the crankshaft: "415 tonnes" | 413 t | +0.5 % | right |
| Fuel: "13.8 tonnes an hour" | 13.7 t/h | +0.5 % | right |
| Power: "80,080 kilowatts" | 80,105 kW | 0.0 % | right |

The numbers in brackets are how far the second route moves when the things it has to assume are changed.

Why these ten: power, length and weight are the first things anybody asks. Fuel and air are what she eats and breathes. The peak pressure stands on a gauge at every cylinder. The three forces and the crankshaft are what one tells a friend.

## How each was done again

**Air.** Fuel brings in heat. Part becomes work, part goes into cooling water, oil and the engine room, and the maker prints how much. The rest must leave with the gas, and a printed curve gives its temperature. So one can work out how much gas it takes. This is rough: the maker's heat figures are for a hot climate, and the curve is a specimen sheet with no engine number on it. What is certain is simpler: the page gave three different figures, 167 and 153 kilograms a second, and 590 tonnes an hour, which is 164. The first and the last come from an older state of our model. The file that the sentence itself names now says 153. The maker prints 171 as a design figure for hot climates.

**Bearing at the crosshead.** The gas pushes the piston down, and part of that push is used up in slowing the piston and turning it round. How much depends on the weight above the bearing. The page counted about five tonnes of the connecting rod into that weight, but the rod hangs below the bearing. My sum treats piston, crosshead and rod as three separate bodies with the weights the maker prints. Done the page's way, with the rod's weight on top, my sum gives 716 tonnes, which is the page's own figure. So the cause is shown. A later sum of the project itself has 818 tonnes.

**Sideways push.** Same cause, other direction. Done the page's way my sum gives 114 tonnes, done with three bodies 105. The project's later sum has 102.

**Weight of the engine.** The maker prints 2300 tonnes and calls it an estimate from drawings, without oil and water. The second route adds up the volume of every solid in our model, times the usual weight of its material. Many of those parts are our own design, so 5 % is a fair meeting and no more. Why ours is lighter is not known. This figure moves whenever parts are rebuilt.

**One cylinder missing.** One line: weight of piston, crosshead and rod, times the crank radius, times the speed of turning squared. The model counts 21 120 kilograms a cylinder, with oil and pipes, the maker prints 20 770. That is the difference. At full speed it would be 302 tonnes.

**Length.** Three printed lengths added: the bed and what stands out at each end.

**Peak pressure.** This cannot be worked out by another route, and we will not pretend. The engine keeps its peak where its timing sets it. We took the maker's 145 bar and set the model to it. Agreement proves nothing.

**Crankshaft.** The maker prints shafts for shorter engines. What two more cranks add there, half of it added once more, leads to 413 tonnes. Weighing our own solid shaft would be no test, because its webs were drawn to meet the printed weight.

**Fuel.** Printed fuel per kilowatt hour times printed power. My own cylinder sum, told only the peak and the power, comes out about 5 % higher than page and print: 181 grams for each kilowatt hour, 172 to 192 when its assumptions are changed. It is too rough to judge the half per cent.

**Power.** Mean pressure times the volume swept, times the speed, times fourteen cylinders. All four are printed.

## Also found

- **"It stops twice in every turn, with 716 tonnes on it"** (the crosshead bearing). Wrong. The pin stops swinging half way down and half way up, where about 200 and 125 tonnes press on it. The great load comes near the top, while the pin is swinging.
- **"You turn 2300 tonnes of engine by hand."** Wrong. The frame, the cylinders and the bed stand still. About 700 tonnes move: shaft, rods, crossheads and pistons.
- **"Down the rod: 1,054 tonnes"** is the gas on the piston. At the foot of the piston rod about 940 are left at the hardest moment.
- Ten statements on the cards are older than the file they name, such as 406 degrees before the turbine where the file now says 426. The program lists them.
- Right: top speed of the piston 14.6 metres a second, its mean speed 8.5, the rod's swing of 25 degrees, 160 grams of fuel a push, 1070 tonnes on a cylinder cover, 221 tonnes of starting air on a piston.

## What the second route shares with the first

It is not free of our model. The length of the connecting rod, the squeeze of the air and the moments when the exhaust valve moves are not printed; they were worked out or assumed by the project and used here too. The balance point of the connecting rod comes from our own solid. Friction, heat lost to the walls and the way the fuel burns are assumptions of this recount; each was changed in turn, and the brackets show what that did.

## Do it yourself

    python validation/recount/recount.py

It needs Python with numpy and takes less than a minute. It prints the table, says if a sentence is no longer on the page, and writes `recount.json`. Weights are taken from `dense/out/`, which has to be built first; if a group is missing there, its weight at the last run stands in and the program says so.
