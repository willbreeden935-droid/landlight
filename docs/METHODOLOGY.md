# Methodology

## Unit of analysis
US counties (3,143 in the 50 states and DC). Points (plants, projects) keep their own coordinates. Distances use the haversine formula on WGS84 (mean Earth radius 6,371 km), which is accurate to about 0.5% at these scales.

## Factors (each turned into a 0–100 percentile across counties)
| Factor | Metric | Direction |
|---|---|---|
| Resource | VCE average capacity factor, solar or onshore wind (not used for storage) | higher better |
| Grid nearness (proxy) | 0.6 × percentile of distance to nearest ≥100 MW plant (closer better) + 0.4 × percentile of ≥100 MW plant capacity within 50 km | higher better |
| Open land | people per km² | lower better |
| Reuse potential | fossil MW within 80 km retired since 2019 or with a planned retirement date | higher better (0 if none) |
| Less crowded | MW currently planned in county (EIA-860M) | lower better |
| Second look | MW of planned projects in county that dropped off EIA-860M without being built | higher better (0 if none) |

Hard exclusion: counties over 1,000 people per km². Counties without resource data are grey for solar and wind.

Score = weighted mean of factor percentiles, with user weights (default 30/25/20/10/10/5). The map colours counties by rank of that score.

## Dropped ("cancelled") projects
A generator counts as dropped when it appeared in EIA-860M with a planned status (P, L, T, U, V, TS, OT), never reached an operating, standby or retired status, and is absent from the latest report. 906 projects (plant × technology) qualify; 729 are solar, wind or storage (65.7 GW).
- Re-filing check: flagged when the same plant ID has operating or currently planned units of the same fuel (46 cases), to avoid double counting.
- Change signals: same-technology capacity that entered service within 50 km after the project was last listed; fossil retirements within 80 km; currently planned capacity within 50 km.

## Change feed
Month-to-month comparison of EIA-860M over the last 12 months: new planned entries, dropped entries, planned start dates pushed back more than 5 months, and new or changed fossil retirement dates.

## Economics
Annual cash flows over the project life: revenue = MWh × price (escalated), with degradation (0.5%/yr solar, 0.2%/yr wind) and curtailment; storage revenue = $/kW-yr. Costs = fixed O&M (2.5%/yr escalation) + land lease (2%/yr). Up-front = capex + grid upgrade + development, less any tax credit on capex. Outputs: NPV, IRR (bisection), LCOE (PV of costs ÷ PV of MWh), simple payback, ±20% sensitivity. No taxes, depreciation or debt; screening only.

## AI components
- Assistant: Claude, called through the artifact's `sample` capability, with five tool functions over Landlight's data. Instructed never to invent numbers and to name missing data.
- Local rules reader: Claude extracts jurisdiction, date, status (proposed / adopted / in effect …), affected technologies, requirements, implications and a verbatim quote from pasted text. Not legal review.

## Geothermal, bioenergy and hydropower (added 2026-12-12)
No county resource dataset for these three was reachable, so their resource factor is a proxy built from EIA-860 operating plants:
- Geothermal: 60% percentile of distance to the nearest operating geothermal plant (closer is better) + 40% geothermal MW within 100 km.
- Bioenergy: 50% bioenergy MW (wood, landfill gas, municipal solid waste, other waste biomass) within 80 km + 50% count of those plants.
- Hydropower: 60% hydro MW within 50 km + 40% hydro plants within 25 km.
Because these projects need a proven resource, the final score is multiplied by 0.25 + 0.75 × resource percentile. Economics defaults: NREL ATB 2025 moderate, 2026 — hydrothermal binary geothermal, dedicated biopower (with fuel cost), and non-powered-dam class 2 hydropower.
