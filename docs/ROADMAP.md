# Landlight roadmap (updated 2026-12-13)

Status words: **Functional** (works on real data), **Partial**, **Simulated** (illustrative), **Blocked** (needs data, a key or a decision).

## Phase 1: audit (done)
AUDIT.md, smoke test (48/48 passing), this roadmap, competitive analysis.

## Phase 2: flagship (in progress)
1. **Project Resurrection Engine, pilot: Indiana + MISO + PJM.**
   - Input: LBNL Queued Up (data through 2025). Blocked until the file is downloaded by hand (the site refuses automated downloads).
   - Fallback already available: EIA-860M dropped projects (906), labelled as such.
   - Each candidate: original details, withdrawal date, reason or "Unknown", what changed since (EIA retirements and new builds nearby, ATB cost trend), remaining barriers, data confidence, due-diligence checklist. Ranked by evidence, never by "guaranteed viability".
2. **Project Success Forecast.** Logistic regression and gradient boosting on LBNL outcomes, time-based split (train on earlier queue entry years), censoring handled, calibration curve, Brier score. MODEL_CARD.md.
3. **Accessibility pass.** Shapes, patterns and text labels on every map layer and chart.

## Phase 3: depth
- Scoring fixes: per-technology default weights; technology-filtered project counts.
- Finance: construction period, debt, degradation, break-even price, Monte Carlo; optional (not default) incentives.
- Navigation restructured into the 10 required sections.
- Layers: HIFLD transmission and substations, FEMA NFHL, NWI wetlands, PAD-US, 2020 Census.
- Parcel pilot for one Indiana county using public county GIS only (no owner contact data).

## Phase 4: platform
- Backend (DuckDB/PostGIS + small API): `/api/v1/projects/withdrawn`, `/opportunities/resurrection`, `/suitability/calculate`, `/project-finance/simulate`, `/parcels/search`.
- Scheduled monthly refresh (PUDL, LBNL, ISO queues) with change alerts and watchlists.
- Permitting assistant with cited ordinance passages (server-side AI key).
- ERCOT pilot.

## Needs from will
- Download the LBNL file into Downloads (unblocks Phase 2).
- Optional free keys later: NREL, EIA, USDA NASS (see API_SETUP.md).
- Approval before any change goes to the live site.
