# One cylinder out of fourteen: what was already known

Written before any run of this study, 24 December 2026.

**The question.** Which cylinder can this ship best afford to lose, how fast may she run afterwards, and is there a cheap change that makes any loss bearable? In particular: could taking the gear out of a *second*, healthy cylinder shake the ship less than leaving one gap?

## Read here, or by a colleague, from the page itself

| What | Where | What it leaves open |
|---|---|---|
| One of fourteen out: 96 % speed, 90 % power. Two out: 87 to 89 % and 67 to 70 % | RT-flex50-D Operation Manual 0580-1 p.7, read by eye by the sources lead (`sources/cylinder_out.md`) | same maker and family, 500 mm bore. Two tables, no word on how they differ |
| With all the gear out: contact the maker "for a case specific calculation of allowable output and possible barred speed range" | same, p.2 | that calculation is what we attempt here |
| "If 2 or more cylinders are misfiring, Contact WinGD immediately." | same, p.1 | so two out is not something a crew may choose alone |
| Which cylinder is worst to lose | looked for by the sources lead, **not found** | the first question |
| No limit in mm/s or MPa for a cylinder out | same | |
| Moment table of the healthy 14-cylinder engine | RT-flex96C-B installation manual, table 5.1 | the firing angles we use were inferred from it, not printed |

Our own repository had already computed four of the things asked here, and I had seen them before predicting: free force about 3000 kN and first-order moment 14 MNm (cylinder 5) or 34 MNm (cylinder 1) at 102 rpm; shaft over its continuous limit from about 100 rpm with cylinder 1 out (1.20 times at 102) and from 102 with cylinder 5 out (`faults.md` F2, F21, `validation/dynamics.md`).

## Search excerpts only, pages not opened

- IACS UR M68 rev. 2: torsional calculations must cover "any one cylinder misfiring (i.e. no injection but with compression)"; barred ranges with one cylinder misfiring must still "enable safe navigation" on a single-engine ship. It names a cylinder without fuel, not one without its gear.
- MAN B&W Operation 704-04, "Running with Cylinders or Turbochargers out of Operation": the same kind of cases as above. No speed table and no moments in the excerpt.
- RT-flex82C manual, 0540-1, "Operation with Running Gear Partially or Totally Removed". Nothing about vibration in the excerpt.
- *Model-based torsional vibration control of internal combustion engines* (2008) and an IFAC paper of 2014: fuel trimmed cylinder by cylinder against low-order shaft vibration, on running four-stroke power-plant engines of six and seven cylinders. *Active Torsional Vibration Control for Large Two Stroke Marine Diesel Engines*, SAE 981041 (title only). So **uneven fuel is a known remedy for the shaft**. I found nobody using it for a missing cylinder.
- Car engines: cylinders are switched off in opposed pairs so that they balance. Natural-gas compressors: pulling a piston and rod to retire a cylinder is ordinary, followed by rebalancing. So **the idea of a balancing second gap is not new in itself**. I found it nowhere for a ship's engine.

## How far I looked

Eleven web searches, in English only; the makers' documents on this disk (369-page K98 guide, 34 service letters read by the sources lead); a local index of about 970 000 passages of old engineering journals, 1911 to 1989 (thirteen queries, nothing on taking out a second cylinder). Full-text search at the Internet Archive timed out three times. The open catalogue of papers refused me all evening (rate limit), so **no systematic search of journals was done**. The class rules, the IMarEST transactions, the patents and the makers' operating manuals are on hosts closed to us.

So: "we did not find it", not "nobody has done it". The people who would know are the makers' vibration departments, who do this sum for each ship.
