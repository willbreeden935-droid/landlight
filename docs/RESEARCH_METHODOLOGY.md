# Research methodology

County scoring is described in `METHODOLOGY.md`. This file covers the two Phase 2 features.

## 1. Project Resurrection Engine (all states)

**Update 2026-12-13: now nationwide.** The same method below runs for every state (`python3 pipeline/resurrect.py ... ALL`): 19,217 withdrawn solar, wind and storage requests across 48 states, 10,803 with 3 or more evidence points. 628 withdrawn requests have no state in the LBNL file and are left out. Same-POI evidence also counts requests across a state line at the same connection point. The Indiana description below was the pilot and is kept for reference; the numbers in it are Indiana only.

**Population.** Every LBNL queue request located in Indiana with status *withdrawn* and technology Solar, Solar+Battery, Wind, Wind+Battery, Battery or Other Storage: **526 requests** (283 solar, 127 wind, 116 storage; MISO 324, PJM 199, LG&E-KU 3). Indiana was chosen because it sits in both MISO and PJM and has a large fossil retirement wave.

**Reference date.** The withdrawal date (recorded for 98%). If missing, the queue entry date is used and the record is marked lower confidence.

**Evidence signals** (each observed in public data, counted as points):
| Signal | Points | Test | Source |
|---|---|---|---|
| Same technology built in the county since | 3 | EIA-860M generators in the same county and technology family with an operating date after the reference date | EIA-860M 2026-10 |
| Later requests advanced | 2 | Later LBNL requests, same county and technology, that signed an interconnection agreement or became operational | LBNL |
| Activity at the same interconnection point | 2 | Later requests at the same point-of-interconnection name that are active or operational | LBNL |
| Fossil retirements | 2 | Coal, gas or oil units in the county retired after the reference date, or with a future planned retirement date | EIA-860M |
| Possible re-filing | 1 | Later request, same county and technology, size within ±25% | LBNL |

Points are a **count of signals**, not a probability. Ranking is by points, then confidence, then size.

**Barriers shown:** active MW now competing at the same connection point; counties where ≥80% of at least 5 resolved requests of that technology were withdrawn; local zoning always listed as "not checked".

**Before / after:** county MW of the same technology operating, and county MW pending in the queue, on the reference date versus now.

**Withdrawal reason:** always "Unknown". LBNL does not publish reasons, and Landlight does not guess.

**Confidence:** High when withdrawal date, connection point and county are all recorded; Medium with two; Low with fewer.

**Known limits.** County-level only (LBNL gives no coordinates). Point-of-interconnection names are matched as text, so spelling differences can miss matches. EIA county names are matched to FIPS by name (1 generator unmatched in Indiana). A fossil retirement is a hypothesis for freed grid capacity, never proof.

## 2. Project Success Forecast
See `MODEL_CARD.md`: fixed 6-year horizon to avoid censoring, features restricted to what was known on the queue date, time-based train/test split, calibration and Brier score reported.

## 3. Finance simulator
Unlevered project cash flows: build cost (NREL ATB 2025 moderate) spread evenly over the construction years, then annual revenue minus operating, land and variable costs; output declines by the stated %/yr. Outputs: NPV, IRR, LCOE, payback, break-even power price (bisection for NPV = 0). Optional loan: share of build cost, annuity repayment; shows owners' return after loan payments and the lowest debt-service coverage. No income tax, depreciation or tax credits unless the user enters a credit. Monte Carlo: 1,000 runs with Landlight-assumed spreads (build ±10%, grid upgrade lognormal σ 0.35, operating ±10%, output ±7%, price ±15%); labelled Simulated.

## Value labels used in the app
Observed (from a source), Model estimate (forecast), Assumption (editable input), Simulated (Monte Carlo).
