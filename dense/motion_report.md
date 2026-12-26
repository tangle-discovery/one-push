# Turning cylinder 3: what runs into what

24 positions spread over one revolution, 835 moving pieces against 8198 still ones and against each other, 23129 volumes cut, 17:11 UTC. Made by `dense/turn.py`; poses from `dense/motion.py`.
Angles are this cylinder's own, after top dead centre. Depth: narrowest width of the shared volume. Under 1 mm is not listed (flat facets, bearing fits). Places in layout millimetres.

## running

| moving | runs into | depth | long | cm3 | at | where (x, y, z) | positions |
|---|---|--:|--:|--:|--:|---|--:|
| running.crosshead_nut_m80 (rod) | running.swivel_cover (toggle_2) | 2.1 | 7 | 0 | 297 | -445, 3647, 3705 | 1 of 24 |

## fuel: supply unit, measured as stored

| pump | at Y | roller stands off its cam by | gap between tappet and plunger |
|---|--:|--:|--:|
| 1 | 9640 | 0.3 mm | -18.0 mm |
| 2 | 9640 | 0.3 mm | -18.0 mm |
| 3 | 9990 | 0.3 mm | -18.0 mm |
| 4 | 9990 | 0.3 mm | -18.0 mm |
| 5 | 10440 | 0.3 mm | -18.0 mm |
| 6 | 10440 | 0.3 mm | -18.0 mm |
| 7 | 10790 | 0.3 mm | -18.0 mm |
| 8 | 10790 | 0.3 mm | -18.0 mm |

Negative: the plunger foot sits inside the hollow end of the tappet. Tappet, plunger and spring follow the cam together.

