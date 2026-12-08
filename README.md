# Forged steel vs cast ductile iron crankshaft, as a reproducible computation

**Should an automotive crankshaft be forged steel or cast ductile iron?** This repository answers it as code:
parametric CAD (build123d), right-censored S–N fitting by maximum likelihood, a 3-D casting hot-spot search,
and a weighted decision with sensitivity analysis. 147 tests.

![Reference crankshaft model](figures/cover_render.png)

**Animated walkthrough (Turkish, ~10 min):** https://mematibas42.github.io/crankshaft-forged-vs-cast/

## Result

| | Forged steel | Cast ductile iron |
| --- | --- | --- |
| Moment amplitude at 10⁶ cycles (95 % interval) | **469 N·m** (435–505) | **308 N·m** (284–328) → ratio **1.52×** |
| Mass of an equally strong part | 3.80 kg | 3.73–3.81 kg (the iron's density advantage is used up) |
| Cost (1991 technical cost model, index) | 100 | **≈ 85**, about 15 % cheaper |
| Process energy, scrap to rough part | 107–136 MJ | **56–104 MJ** |

With Charpy toughness as a screen (steel is about 12× tougher), the choice flips at a fatigue weight of **≈ 0.35**:
forged steel for impact, overload or high output; fillet-rolled ductile iron for cost-driven engines with moderate loads.

![Decision analysis](figures/fig_decision.png)

All numbers come from `out/*.json`, written by the scripts in `calc/` and `cad/`; the report text is checked against
them by `build/assemble_cases.py`.

## Method

- **Parametric CAD** (`cad/`, build123d): a single-throw forged crankshaft rebuilt from the dimensioned drawing of a
  published study and checked against its weighed mass (1.7 % difference); an inline-4 model; an equal-strength
  redesign (crankpin growth with counterweight rebalancing); STEP/STL export.
- **Component S–N** (`calc/component_sn.py`): lines fitted directly to published component bending tests, with
  run-outs as right-censored lives (maximum likelihood, profile-likelihood intervals), compared with a notched-Basquin model.
- **Casting hot spots** (`cad/chvorinov.py`, `cad/hotspot.py`): Chvorinov moduli of eight regions plus a voxel /
  Euclidean-distance-transform search for the largest inscribed sphere; the crankpin next to the critical fillet is the hot spot.
- **Mass, cost, energy** (`calc/scenarios.py`, `calc/energy.py`): equal-strength mass, a 1991 cost model used as an index,
  and process energy on one boundary (scrap or charge to rough part).
- **Decision** (`calc/decision.py`): weighted scores, fatigue-weight crossover, 20 000 random weight sets, toughness as a screen.

## Run it

```bash
python -m venv .venv && source .venv/bin/activate     # Python 3.12
pip install -r requirements.txt
python build/run_all.py          # CAD, calculations, figures, drawing, report (HTML/PDF/DOCX) -> out/, figures/
pytest                           # 147 tests (collects *_cases.py, see pytest.ini)
```

Several tests read the files `build/run_all.py` writes to `out/` (about 1–2 minutes for the calculations; use
`--no-report` to stop before the report build, but the report tests then fail). WeasyPrint needs Pango; see its installation notes.
Single steps, for example `python cad/fig45.py --json out/fig45.json`, are described in each script's docstring.
`build/verify_notes.py` checks the short quotes in `sources/notes/` against a source text that you supply yourself.

## Data & sources

- `calc/inputs.csv`: every input value with source key, page or table, matching the 45 APA entries in `refs.json`.
- `calc/williams_table31.csv`: component fatigue tests from Table 3.1 of Williams & Fatemi (2007), Report I,
  The University of Toledo (published experimental data, attributed per row; see `calc/DATA_SOURCES.md`).
- `sources/notes/*.json`: per-paper notes (claim, limitation, page) with quotes cut to about one sentence.
  `sources/meta.json` lists the paper metadata.
- **Not redistributed:** publisher PDFs, full-text dumps, page scans, and the DOE and BEE reports used for the energy
  values (publisher or contractor copyright, or unclear terms). `sources/incoming/README.md` gives the references to fetch them.
  The paths `sources/txt/…` inside the notes point to where a local copy would go.
- The single-throw crankshaft geometry is read from a dimensioned figure of Montazersadgh & Fatemi (2007), Report II,
  Fig. 4.5 (`cad/fig45.py`). The dimensions are facts, the model and code are new, and the original figure is not reproduced.

## Honesty box

- This is a **course project** (ME361 Manufacturing Processes), not a validated engineering study or design advice.
- The inputs come from **published studies**, mostly one pair of small single-throw crankshafts tested in one programme
  (nine forged and eleven cast tests, failures at two load levels); lives beyond 4×10⁶ cycles are extrapolations.
- Other test programmes are known only from a secondary reproduction; cost data date from 1991 and refer to a heavier part;
  the energy boundary excludes charge-material production and the forging-plant value is an Indian audit average applied to a U.S. part.
- The equal-strength masses and the hot-spot map are beam-theory and geometric estimates, not FEA or casting simulation.
- The "Limitations" paragraph of the report's conclusions (`report/30_body3.md`) lists them in full.

## AI use

AI drafts, code computes, tests check. Generative AI helped with literature search, reading tables printed as images, setting up
the CAD and calculation code, and drafting text. Every number in the report is produced by code in this repository and covered by a
test, and the author checked the results. The statement is repeated in the report ("Use of AI tools").

## License

Code: [MIT](LICENSE), © 2026 Furkan Şahin. Report text (`report/`) and figures (`figures/`): [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
Third-party data and works keep their own terms; cite the original sources listed in `refs.json`.
