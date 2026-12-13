# Landlight audit (2026-12-13)

Scope: the live site at https://willbreeden935-droid.github.io/landlight/ (branch `main`, commit `b371a40`), its data pipeline (`pipeline/`) and docs. Audited against the Landlight section of the master development instructions.

## How this was checked
- Automated browser smoke test (`tests/smoke.js`, headless Chrome at 1360 px and 390 px). **48 of 48 checks passed** (`tests/last-run.json`): every view opens with no sideways scroll, the map draws 3,142 county shapes, each technology produces a ranked list, county detail scores, the dropped-project table and change feed fill, and the finance model responds to inputs (NPV −$44.3M at defaults, $29.3M at $80/MWh).
- Manual reading of `index.html`, `pipeline/*.py` and the docs.

## What exists and works (functional)
| Area | Status | Notes |
|---|---|---|
| County opportunity map, 6 technologies | Functional | Solar, wind, storage, geothermal, bioenergy, hydro. Percentile scores, adjustable weights, density hard exclusion. |
| County detail with factor breakdown | Functional | Shows each factor's percentile and raw measurement. |
| Dropped-project list ("Revisit") | Functional | 906 EIA-860M projects that were planned, never operated and vanished from the latest report. |
| Change feed | Functional | EIA-860M status changes 2015-07 to 2026-10. |
| Finance calculator | Functional | NPV, IRR, LCOE, payback, ±20% tornado, Site A/B. ATB 2025 costs. |
| Installable web app (PWA) | Functional | Manifest, service worker, icons. |
| AI assistant | Partial | Works only inside the Claude artifact version; disabled on the public site (needs a server-side key). |

## Findings (problems to fix)
1. **Scoring is dominated by non-resource factors.** Parmer County, TX ranks first for solar, wind *and* storage. Grid distance, land and density outweigh resource quality at default weights (30% resource). Fix: per-technology default weights and a visible "why this ranks high" panel.
2. **County project counts mix technologies.** `wd_mw` / `pp_mw` include gas projects when scoring renewables. Fix: filter by technology.
3. **No interconnection queue data.** EIA-860M only covers late-stage projects; most withdrawals happen earlier in ISO queues. LBNL "Queued Up" is the needed source (blocked from automated download; manual download requested).
4. **Missing layers required by the spec:** parcels, transmission lines, substations, FEMA flood zones, wetlands (NWI), protected areas (PAD-US), permitting/ordinances, industrial demand.
5. **Geothermal, bioenergy and hydro use proxies** (distance to and capacity of existing plants), not resource assessments. Labelled as proxies in Methodology but should be labelled on the map too.
6. **Colorblind accessibility:** map layer dots (copper, berry, teal, etc.) differ only by color. The loss bars in Site A/B use pink alone. Needs shapes, patterns and text labels.
7. **Population density is from the 2010 Census.** Should move to 2020 decennial data.
8. **Finance model is simplified:** no tax, debt, construction period, degradation, break-even price or uncertainty (Monte Carlo). Incentives are not modeled (correctly not assumed, but not optional either).
9. **No probability-of-success model.** The spec asks for logistic regression / gradient boosting / survival models with calibration.
10. **Navigation does not match the 10 required sections** (currently Home, Map, Revisit, Changes, Economics, Rules, Ask, Method).
11. **Static hosting only.** No backend, API endpoints, watchlists or alerts. Data refresh is manual.
12. **Value labelling:** values are not consistently tagged observed / estimated / forecast / assumption.

## Security and data-integrity review
- No secrets, keys or tokens in the repository (checked with `git grep -iE "key|token|secret"`: only UI text and the ATB "key" columns).
- No personal or landowner data is stored or displayed.
- External data is parsed as data only; no instructions from sources are executed.
- No fabricated values found: every number traces to EIA, NREL ATB, VCE (via PUDL) or Census.

## Priority order
1. Interconnection queue data plus the Project Resurrection Engine (flagship).
2. Colorblind fixes (shapes, patterns, labels).
3. Scoring fixes (findings 1 and 2).
4. Success-probability model with honest validation.
5. Finance upgrades (break-even, Monte Carlo, financing).
6. Navigation restructure and remaining layers.

## Status after Phase 2 (2026-12-13, `dev` branch)
| Finding | Status |
|---|---|
| 1. Scores dominated by non-resource factors | Open |
| 2. Project counts mix technologies | Open |
| 3. No queue data | **Fixed** (LBNL Queued Up loaded) |
| 4. Missing layers | **Partly fixed**: live parcels in 17 states; environmental and transmission layers still open |
| 5. Proxies for geothermal / bio / hydro | Open (labelled) |
| 6. Colorblind issues | **Fixed** for map layers and finance charts |
| 7. 2010 Census | Open |
| 8. Simplified finance | **Improved** (build time, loan, degradation, break-even, Monte Carlo; no taxes yet) |
| 9. No probability model | **Fixed** (MODEL_CARD.md) |
| 10. Navigation | **Partly fixed** (11 numbered sections incl. Land and owners; no Interconnection Intelligence page yet) |
| 11. No backend / alerts | Open |
| 12. Value labels | **Improved** on new pages (Observed, Model estimate, Simulated) |
