# Changelog

## 2026-12-13 (nationwide Revive)
- Revive withdrawn projects now covers every state: 19,217 withdrawn requests in 48 states, with a state picker and per-state county maps (data loads one state at a time). 628 requests with no state in the source are left out and disclosed.
- Service worker cache v6.

## 2026-12-13 (later, dev branch)
- **New: Land and owners page** (Parcel Explorer). Click any spot in a county to see the parcel boundary, owner of record, size, value and land use, straight from the state's official public parcel service. 17 states covered (owner names in 11). Largest-parcel search per county. Sale status always "Unknown" with LandWatch and Regrid links. Mailing addresses and contact details are never shown.
- Links to the land page from county details and from each revive candidate.
- Smoke test: 75 of 75.

## 2026-12-13 (dev branch, not yet live)
- **New: Revive withdrawn projects** (Project Resurrection Engine), Indiana pilot on LBNL queue data through 2025: 526 withdrawn solar, wind and battery requests, before/after county panels, cited evidence points, barriers, confidence and due-diligence lists, Indiana county map with counts.
- **New: Odds of success** model page: logistic regression trained on 2005–2015 requests, tested on 2016–2019 (AUC 0.65, Brier 0.099 vs 0.108 baseline), calibration chart, limits. Each revive candidate shows a model estimate.
- **Finance:** construction time, output decline, optional loan (owners' return, loan coverage), break-even price, 1,000-run Monte Carlo range.
- **Accessibility:** map layers now use distinct shapes (dot, ring, diamond, cross, triangles, squares) with names in the legend; loss bars use stripes instead of pink; tornado uses striped vs solid.
- Navigation renumbered to 10 sections; home page links the new features.
- Docs: AUDIT, ROADMAP, COMPETITIVE_ANALYSIS, MODEL_CARD, DATA_CATALOG, API_SETUP, RESEARCH_METHODOLOGY, TEST_RESULTS, DEPLOYMENT, `.env.example`.
- Browser smoke test (`tests/smoke.js`): 67 of 67 checks pass.

## 2026-12-12
- Geothermal, bioenergy and hydropower added. New pin-and-sunrise logo. Public GitHub Pages site and installable app. Redesign.
