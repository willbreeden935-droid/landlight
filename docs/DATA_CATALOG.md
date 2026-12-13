# Data catalog

Every dataset Landlight uses, with what it feeds, resolution, refresh and licence. "Observed" = taken from the source; "Estimated", "Forecast", "Assumption" and "Simulated" are labelled in the app.

| Dataset | Used for | Resolution | As of | Refresh | Licence / terms | How obtained |
|---|---|---|---|---|---|---|
| LBNL *Queued Up* queue data (`03. Complete Queue Data`) | Revive withdrawn projects; Odds of success model | One row per interconnection request; county + point of interconnection (no coordinates) | Data through end of 2025; file dated 2026-05-07 | Annual (spring) | Public LBNL dataset under DOE contract; cite Rand et al., *Queued Up* | Manual download from https://emp.lbl.gov/queues (site blocks automated downloads) |
| EIA-860M generator changelog (via PUDL `core_eia860m__changelog_generators`) | Before/after county conditions, retirements, change feed, cancelled projects | Generator | 2026-10 | Monthly | Public domain (EIA); PUDL CC-BY-4.0 | PUDL public S3 |
| EIA-860 generators (via PUDL `out_eia__yearly_generators`) | Existing plants, proxies for grid, geothermal, bio, hydro | Generator | 2026-01 | Annual | Public domain; PUDL CC-BY-4.0 | PUDL public S3 |
| Vibrant Clean Energy RARE profiles (via PUDL) | Solar and wind capacity factor by county | County, hourly averaged to 2024 | 2024 | Annual | CC-BY-4.0 | PUDL public S3 (streamed) |
| NREL Annual Technology Baseline 2025 (via PUDL) | Cost defaults in Run the numbers | National | ATB 2025 | Annual | CC-BY-4.0 | PUDL public S3 |
| US Census 2010 DP1 (via PUDL) | Population density | County | 2010 | Decennial (upgrade to 2020 pending) | Public domain | PUDL public S3 |
| US Atlas counties-albers-10m | Map shapes | 1:10m | 2017 boundaries | Static | ISC / public domain | npm `us-atlas` |

## Derived files in the repository
| File | Built by | Contents |
|---|---|---|
| `data.json` | `pipeline/prep.py`, `assemble.py` | County metrics, plants, retirements, planned and dropped projects, change feed, ATB defaults |
| `resurrect.json` | `pipeline/resurrect.py` | 526 withdrawn Indiana solar / wind / storage requests with evidence, barriers, before/after |
| `model.json` | `pipeline/model.py` | Logistic coefficients, test metrics, calibration, county track records |

The raw LBNL workbook is not committed; only derived, cited fields are.

## Not yet included (required by the master plan)
Parcels (county GIS / Regrid), HIFLD transmission lines and substations, FEMA NFHL flood zones, USFWS NWI wetlands, USGS PAD-US protected areas, USGS 3DEP slope, USDA NASS land values, ISO queue feeds (live), FERC eLibrary, Federal Register, county ordinances, 2020 Census.
