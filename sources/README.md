# Sources: what was opened, what was not

Every number in `params/engine.json` names its document and page. Documents are the makers' and are not copied here; the links are.

## Opened

| Document | Used for |
|---|---|
| Wartsila, RT-flex96C and RTA96C Technology Review (24 pages, all read) | ratings, pressures, fuel curves, materials, crosshead oil lift |
| Sulzer RTA96C Marine Installation Manual (412 pages; engine, vibration, mass, alignment chapters read, rest searched) | main dimensions, 6-12 cylinder moments, masses, a trial sheet with drawn curves |
| Wartsila RT-flex96C-B Marine Installation Manual 2012, two parts (728 pages; data tables, dynamics, alignment read, rest searched) | everything for 14 cylinders: heat balance, inertia, split crankshaft, turbochargers, moments |
| WinGD RT-flex50-D Operation Manual (628 pages; fault and abnormal-running chapters read) | faults, first signs, remedies. Same maker and family, smaller bore |
| WinGD Guide for judging piston-running components, 2021 | rings, liners, crowns |
| Wartsila Technical Journal 02.2010, two articles | cylinder oil, slow steaming |
| MAN service letters, 34 fetched and searched, not all read through, 2009 to 2024 | failures on the rival maker's engines |
| CIMAC 2019 paper 437 (part read) | background only, not cited |

The older sources, 1912 to 1961, and the research papers behind the open questions belong to `frontier.jsonl`. Each row has its page, its words and what was not opened in `sources/history/`; `check_rows.py` checks them.

## Still open, and what would settle it

| Unknown | State | What would settle it |
|---|---|---|
| Exhaust valve lift and timing | assumed | the engine's own operation manual, or a measured lift curve |
| Compression ratio | assumed, as a pair with the exhaust closing angle; only the pair is fixed, by the trial sheet. The section drawing gives 23 to 28, too coarse | same manual, or a cylinder pressure trace |
| Number of piston rings | assumed 4 | the maintenance manual for this engine |
| 14-cylinder firing order | computed from the maker's moment table; end-for-end and reversed forms fit equally | one printed order |
| Shop test with stated rating | the trial sheet in `validation/data` has its rating blank | a real acceptance report, or the 2005 service-experience paper |
| Part-load scavenge pressure below 79 rpm | none found | the same |

## Not opened

- German federal report 236/20, a fire in the scavenge air duct of a ship with a 14RT-flex96C. Known only from search excerpts; its host is blocked here. It is the most valuable missing document, and nothing in this repository quotes it.
- British, Danish, Canadian, Australian and US accident reports, P&I club circulars and Japanese society papers: hosts blocked. So the fault items in `knowledge.json` come from makers' documents, which tell failures politely.
- MAN service letters from before 2009: their contents list runs back to 1968, but the files I asked for are gone from the site. Several later ones, on crankcase explosions among them, returned a server error.
- The RT-flex50-D Maintenance Manual: the archived copy is cut short after its contents pages.

## Checks

- `check_quotes.py` compares every quotation in `knowledge.json` with the page it cites.
- `measure_section.py`, `digitise_tr.py`, `digitise_mim_perf.py` turn drawings and printed curves into numbers, with their reading errors.
- `crosshead_lift.py` is a hand check of one maker's claim, that the crosshead pin leaves its lower shell once a turn. For each speed it gives the scavenge pressure above which the pin stays down. It has no turbocharger in it, and its answer moves with the assumed exhaust closing angle.
