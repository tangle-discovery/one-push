# What was already known before we ran anything

Search done 24 Dec 2026. "Opened" means we read the document. "Excerpt" means we saw only the text a search
engine returned and did not open the page; treat those as leads, not as proof.

## The question we were given is badly posed

"At what slow load does the liner fall below the acid's dew point?" has an old answer: **at every load**, somewhere on
the stroke. A Danish thesis models acid condensing on a 50-bore engine at full load as well as at quarter load, with peak
acid dew points of "typically more than 200 °C" against assumed liner temperatures of 210 °C and 170 °C
([DTU thesis S185, 2015, pp. 53-61](https://backend.orbit.dtu.dk/ws/files/118855740/S185_Rasmus_Faurskov_Cordtz.pdf), opened).
Load changes how much of the liner, how much acid, and how dilute it is. Those are the useful questions.

## Ways out: what is already answered

| Way out | Prior answer | Status |
|---|---|---|
| Hotter liner (bypass, insulated bores, 120-130 °C liner water) | The makers' standard cure. Reported wall gain 15-25 K for the simple bypass, 30-40 K for load-dependent cooling. | Excerpts of maker service papers, not opened |
| Turbocharger cut-out | **Makes corrosion worse in the field.** The maker reported cold corrosion at the liner top in cut-out mode and blamed raised scavenge pressure; the CIMAC WG8 guideline (2017) adds that cylinders near the closed turbocharger are starved of air and corrode more. | Excerpts, not opened |
| Turbocharger cut-out, fuel | Saves fuel at 10-50 % load; model study on a 7K98MC with three turbochargers ([Energies 8(6) 5738, 2015](https://doi.org/10.3390/en8065738), opened). The maker claims up to 6 g/kWh ([brochure](https://www.man-es.com/docs/default-source/document-sync/turbocharger-cut-out-eng.pdf), opened). Neither computes acid. | Opened |
| Less sulphur | Acid condensation proportional to fuel sulphur ([J. Mar. Sci. Technol. 2017](https://doi.org/10.1007/s00773-017-0455-9), abstract opened); nearly quadratic in the earlier thesis (p. 62). The same group disagrees with itself because the liner profile changed. | Opened |
| Drier air | Saturated intake air raises the peak dew point about 15 °C and roughly doubles deposited acid (thesis pp. 54, 61). | Opened |
| Water without acid | A motored test engine wore fastest at high water vapour, "where the influence of H2SO4 is comparably low" ([Lubrication Science 2022](https://doi.org/10.1002/ls.1575), abstract opened). So low sulphur alone may not end it. | Opened |
| More or stronger oil | Works. In one ship test, half the engine on BN 100 oil needed about 35 % less feed than the BN 70 half; feed 0.2-0.4 g/kWh per % S, never under 0.6 g/kWh ([DTU thesis 2019, pp. 37, 52-53](https://backend.orbit.dtu.dk/ws/files/183627527/PhD_Thesis_Kasper_Hartvig_Lejre_May2019.pdf), opened). | Opened |
| **Fewer cylinders at higher load each** | **We found no acid or liner-temperature evaluation of it for a crosshead engine.** | Open, as far as we looked |

So turbocharger cut-out is settled in direction, and we do not claim it. Cylinder cut-out is the gap.

Added 24 Dec, after the study, from the history lead's excerpts in `sources/history/`: hot cooling water "especially when running at lower speeds", with the
flow tied to the fuel lever, was already in print in 1949 (`hot-water-when-slow-1949.txt`). The liner-water cure is that old. And a maker says some corrosion
is wanted, because it keeps the graphite in the iron open (`a-little-acid-2018.txt`), so least acid is not the same as least wear.

## Measured inputs we can lean on

- Share of fuel sulphur becoming SO3: measured 0.5-2.4 % in a medium-speed engine at 1050-1500 rpm (thesis S185, p. 85 and p. 91). Modelled 3-5 % for the slow two-stroke. Nobody we found has measured it in the cylinder of a slow two-stroke.
- Liner temperature 5 mm under the surface of a 50-bore test engine at full load: T = 523 - 180 z + 40 z² (K, z in m from the cover) ([Appl. Therm. Eng. 2021](https://doi.org/10.1016/j.applthermaleng.2021.117075), p. 9, opened).
- RTA96C at full rating: 285 °C maximum, 240 °C at the top ring's dead-centre position (excerpt of a maker's review; not opened).

## How far we looked, and where we could not

OpenAlex: ten queries, about 25 titles read for each of the first five and 12 for the rest. Web search: about a dozen queries, three of them on cylinder
cut-out or skip firing in slow two-strokes. Opened: three DTU theses/papers in full text, parts of others, one MDPI paper, three maker's letters.

Out of reach, **not read**: the CIMAC WG8 guideline itself; two Japanese society papers of 2014 on low-load wear and slow
steaming (JIME 49(1), pp. 52 and 100); the 2016 CIMAC paper on ship operation and lubrication; the maker's 2014 service experience paper.
Any of these could contain a sentence on cylinder cut-out. Our "not found" is weaker than "not done" until they are read. No German or Russian search was made.
