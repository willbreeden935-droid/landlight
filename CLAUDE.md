# CLAUDE.md – Landlight

Keep this seven-pillar framework in view for every change.

1. Underutilized information – EIA-860M month-to-month history (drops, delays, new retirement dates) is the first such source in use. Next: county agendas and minutes, zoning amendments, Berkeley Lab queue withdrawals, assessor data.
2. Corporate demand – Developers spend heavily on early screening and on projects that later die in interconnection or permitting. Landlight targets the "why now, why here" question, not just cheap land.
3. Artificial intelligence – Today: Claude-powered assistant with tool calls into Landlight data, and a document extractor for local rules. Next: calibrated outcome models trained on historical project success and failure.
4. Product development – Static web app (no server) with open data, so it runs for free. Next: PostGIS / DuckDB Spatial backend, MapLibre vector tiles, parcel layers for one case-study region.
5. Autonomous intelligence – Monthly rebuild from PUDL; change feed and watchlist. Next: scheduled job plus alerts.
6. Competitive advantage – Dynamic opportunity detection (changes around failed projects, retirements, local rules), not static screening alone.
7. Financial and environmental value – Screening-level NPV/IRR/LCOE with sensitivity; environmental layers are the biggest gap.

## Rules
- Never fabricate parcels, owners, prices, grid capacity, legal status or financial results. Show "unknown" instead.
- Nearness to plants is a grid proxy, never evidence of interconnection capacity.
- Scores are relative percentiles, not probabilities, until a model is trained and calibrated on outcomes.
- Keep every dataset in DATA_SOURCES.md with licence, resolution and refresh rate.
- Don't show parcel-level precision where only county-level data exists.
