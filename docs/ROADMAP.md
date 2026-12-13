# Landlight roadmap (updated 2026-12-13)

Status words: **Functional** (works on real data), **Partial**, **Simulated** (illustrative), **Blocked** (needs data, a key or a decision).

## Phase 1: audit (done)
AUDIT.md, smoke test (48/48 passing), this roadmap, competitive analysis.

## Phase 2: flagship (done on `dev`, awaiting approval to go live)
1. **Project Resurrection Engine: nationwide.**
   - Done: Indiana pilot (526 requests), then every state: 19,217 withdrawn requests in 48 states (2026-12-13). Next: withdrawal reasons from ISO documents where public.
   - Each candidate: original details, withdrawal date, reason or "Unknown", what changed since (EIA retirements and new builds nearby, ATB cost trend), remaining barriers, data confidence, due-diligence checklist. Ranked by evidence, never by "guaranteed viability".
2. **Project Success Forecast.** Done (AUC 0.65; see MODEL_CARD.md). Logistic regression and gradient boosting on LBNL outcomes, time-based split (train on earlier queue entry years), censoring handled, calibration curve, Brier score. MODEL_CARD.md.
3. **Accessibility pass.** Done for map layers and finance charts. Shapes, patterns and text labels on every map layer and chart.

## Phase 3: depth
- Scoring fixes: per-technology default weights; technology-filtered project counts.
- Finance: done (construction period, loan, degradation, break-even, Monte Carlo). Next: taxes and depreciation.
- Navigation restructured into the 10 required sections.
- Layers: HIFLD transmission and substations, FEMA NFHL, NWI wetlands, PAD-US, 2020 Census.
- Parcel pilot for one Indiana county using public county GIS only (no owner contact data).

## Phase 4: platform
- Backend (DuckDB/PostGIS + small API): `/api/v1/projects/withdrawn`, `/opportunities/resurrection`, `/suitability/calculate`, `/project-finance/simulate`, `/parcels/search`.
- Scheduled monthly refresh (PUDL, LBNL, ISO queues) with change alerts and watchlists.
- Permitting assistant with cited ordinance passages (server-side AI key).
- (ERCOT now included in the nationwide Revive data.)

## Needs from will
- Optional free keys later: NREL, EIA, USDA NASS (see API_SETUP.md).
- Approval before any change goes to the live site.
