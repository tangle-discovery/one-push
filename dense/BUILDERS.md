# For every builder

We rebuild a Wärtsilä RT-flex96C, 14 cylinders, 960 mm bore, as a DENSE machine: 12 000 or more separate pieces in all.

**You own one file, `dense/subs/NAME.py`, and nobody else's.** Read first: `dense/layout.py` (every dimension, axis, port; never edit it, never invent another number for something that is in it), `dense/kit.py` (docstring and signatures; it has bolts, studs, hydraulic nuts, flange pairs with their bolts, pipes with clamps, valves with handwheels, gauges, thermometers, data plates, cables, weld beads), `dense/LOOK.md` (what real ones look like; it grows during the first minutes, read it again before your second round).

**05:33: this box is short of processor and memory. From now on:**
- `bash dense/look.sh NAME ...` is now a quick software picture (about 5 s of work, no Blender): use it for all judging of form. `--cut 'y>5040'` slices truly, `--cut 'x=0;y>3360'` twice; `--only`, `--skip`, `--box` as before.
- A real render: the same command with `--cycles` (or `--rich`). ONE runs at a time for the whole crew, so ask for one or two in all, late, small, with a `--box`. Never call blender directly.
- Build your file with `bash dense/build.sh NAME`; other heavy geometry with `bash dense/build.sh --run python3 ...`. Two run at a time.
- Test one cylinder or one part, not the whole engine. One process of yours at a time; wait for it. Nothing in the background.
- `dense/report.md` (the checker, about every ten minutes) has a section for your subsystem: overlaps, floating pieces, ports that miss. Fix the big ones.

**05:38, integration comes next:** read `dense/JOINTS.md`: who meets whom, and how to declare and find joints (`s.port`, `ports()` in the kit).

**05:54: geometry places are scarce** (13 jobs waited at once). Hold a place for a minute at most; build your own file and look at it; leave overlap tests to the checker, whose first true report (cylinder 3, one turbocharger, both ends) comes in `dense/report.md` at about 06:10. If you need your own test, test ONE joint, two parts, a few seconds.

**05:58: `bash dense/build.sh NAME` now goes to the front of the queue**, ahead of everybody's tests. So put your ports and parts into subs/NAME.py and build with it; scripts of your own with `--run` come after all builds.

**Freeze at 06:45 UTC for the large pictures:** by then your file in dense/out must be whole, with its joints. Then send your report and stop, so that the processor is free for the large pictures; whoever is needed again gets a message.

Rules
1. Every part is a **closed solid that does a job**. Name every kind for what it is (`exhaust_flange_nut`, not `cyl3`). Build a repeated part once, place it many times: `s.part` once, `s.put` in loops over CYL, PLANES, bolt circles. Use `with s.frame(at=(0, CYL[i], 0), cyl=i+1)` for everything that belongs to one cylinder: the cutaway and the exploded view need it.
2. **Rough and complete within 10 minutes** (whole envelope filled, saved, looked at), then make it dense, round after round. Save often: the picture-maker and the checker load `dense/out/NAME.npz` all the time, so never leave a broken file behind.
3. **Density with reasons.** Middle full, three or four layers deep, hardware seen through gaps in other hardware. No plain cylinders, no blank boxes: ribs, bosses, machined pads, weld beads, chamfers, lifting eyes, inspection covers with their bolts, data plates. No pipe without clamps. No flange without bolts. No hole without what goes in it. Any cut must convince, so model the inside too: walls with thickness, bores, seals, shells.
4. **Fit.** Nothing floats: every piece touches or is bolted to something. Pieces do not run through each other, except where the joint grips: a shrink fit, a press fit and a thread are drawn at their true sizes, so the two solids share the interference, and `dense/contacts.json` names the pair and the reason. A running or sliding fit is drawn with its true play, a face that only bears with none. The ranges and their sources are in `tolerances/fits.md`. (The older rule, 0.3 to 1 mm of air between all fitted faces, was wrong: 24 of 58 fits missed by it.) Stay inside your envelope in the layout. Meet the ports exactly: where the layout names your flange, its face, bolt circle and holes are given. If a neighbour's part stands in your way, look at `dense/out/` or `dense/subs/` of theirs, and shape yours around it.
5. Keep it light: fine facets only on big or near things; a bolt under 1000 triangles; all your unique meshes together under about 400k triangles, unless your subject is the hero of a close-up. Threads only on studs above 30 mm that are seen.
6. True scale. The person who looks is 1.8 m tall; so is the door. Material names come from the list in kit.py; paint and bare metal as in LOOK.md.
7. **Look at your own pictures, as a stranger would, every round**: `bash dense/look.sh NAME --cam x,y,z --at x,y,z --box ...` (see shot.py; about 30 s; it queues). Look at the PNG with the Read tool. Compare it with a real photograph in your mind: what looks fake? Fix that first. Look at one or two cylinders with `--box`, not all fourteen, and once a round at the whole.
8. Never invent a published fact. In the comments write *published*, *calculated* or *assumed* behind a number that matters. No personal names, addresses or account names in any file.
9. Run `. ~/shop/env.sh` first (python with numpy, manifold3d, trimesh, shapely). Only your own python scripts and `look.sh`; nothing heavier: eighteen of us share eight cores. Scratch in `~/scratch/NAME/`, never /tmp. No git: the lead commits every ten minutes. Do not touch `page/`, `analysis/`, `cad/`. `old('...')` in the kit gives the committed CAD shape of a part when its form is right and only needs dressing.
10. Do not start further helpers. Stop only programs you started yourself, by their id.
11. Report once, when your file is dense and looks right (aim 40 to 50 minutes from the start, at most 70), in under 150 words: pieces, kinds, what is weakest, what you had to assume. The checker's and the stranger's findings will then come back to you.
