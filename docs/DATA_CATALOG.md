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

## Parcel services (queried live from the visitor's browser, nothing stored)
Land and owners page. Each lookup asks the state's official public service for one spot or for the largest parcels in a county. Owner names are shown as the public record lists them; mailing addresses and contact fields are never displayed.

| State | Service | Owner names |
|---|---|---|
| Arkansas | gis.arkansas.gov Planning_Cadastre layer 6 (Assessor Mapping Program) | Yes |
| Colorado | gis.colorado.gov Colorado_Public_Parcels | Yes |
| Florida | Florida GIO, Florida_Statewide_Cadastral (Dept. of Revenue tax roll) | Yes |
| Hawaii | geodata.hawaii.gov ParcelsZoning layer 25 | No (links to county qPublic) |
| Idaho | State of Idaho, Public_Idaho_Parcels_ layer 7 | Yes |
| Indiana | IndianaMap, Parcel_Boundaries_of_Indiana_Current | No |
| Minnesota | MnGeo open parcels (opt-in counties only) | Yes |
| Montana | gisservice.mt.gov msdi_cadastral_map_v1 layer 1 | Yes |
| Nebraska | gis.ne.gov StatewideParcelsExternal | No (ownership type only) |
| New Jersey | maps.nj.gov Framework/Cadastral layer 0 (MOD-IV) | Yes |
| North Carolina | NC OneMap NC1Map_Parcels | Yes |
| North Dakota | NDGISHUB_Parcels | No (ownership type only) |
| Ohio | Ohio DNR odnr_landbase_v2 layer 4 | Yes |
| Utah | UGRC UtahStatewideParcels | No (links to county record) |
| Vermont | VCGI parcels with grand list | Yes |
| Virginia | VGIN VA_Parcels | No |
| Wisconsin | Wisconsin DOA statewide parcels (V12, 2026) | Yes |

Other 33 states and DC: no free statewide service found. The page links to LandWatch (listings) and Regrid (third-party parcel map) for each county. "For sale" is always shown as Unknown: no free, lawful nationwide source of listing status exists.

## Derived files in the repository
| File | Built by | Contents |
|---|---|---|
| `data.json` | `pipeline/prep.py`, `assemble.py` | County metrics, plants, retirements, planned and dropped projects, change feed, ATB defaults |
| `resurrect/<ST>.json`, `resurrect/index.json` | `pipeline/resurrect.py ... ALL` | 19,217 withdrawn solar / wind / storage requests in 48 states (628 more have no state in the source and are left out), with evidence, barriers, before/after. Loaded one state at a time. |
| `model.json` | `pipeline/model.py` | Logistic coefficients, test metrics, calibration, county track records |

The raw LBNL workbook is not committed; only derived, cited fields are.

## Not yet included (required by the master plan)
Parcels in the 33 states without a free statewide service, HIFLD transmission lines and substations, FEMA NFHL flood zones, USFWS NWI wetlands, USGS PAD-US protected areas, USGS 3DEP slope, USDA NASS land values, ISO queue feeds (live), FERC eLibrary, Federal Register, county ordinances, 2020 Census.
