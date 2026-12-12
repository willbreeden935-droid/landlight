# Data sources

| Source | Used for | Resolution | Refresh | Licence | Limits |
|---|---|---|---|---|---|
| EIA-860 (annual) via PUDL `out_eia__yearly_generators` | Existing plants ≥20 MW, planned retirements, retirements since 2019 | Generator, plant lat/lon | Annual + monthly updates | EIA public domain; PUDL CC-BY-4.0 | Plant coordinates only; no substation or line data |
| EIA-860M via PUDL `core_eia860m__changelog_generators` | Planned projects, projects dropped without being built, start-date delays, new retirement dates, 12-month change feed | Generator, monthly, 2015-07 to latest | Monthly | Public domain / CC-BY-4.0 | Only projects far enough along to be reported to EIA; no withdrawal reasons; generator IDs can change on re-filing |
| Vibrant Clean Energy RARE via PUDL `out_vcerare__hourly_available_capacity_factor` | County average solar PV and onshore wind capacity factor (latest year, 2024) | County, hourly | Annual | CC-BY-4.0 | County averages hide within-county variation; no AK/HI |
| NREL ATB 2025 via PUDL `core_nrelatb__yearly_projected_cost_performance` | Capex, grid connection, fixed O&M defaults (moderate case, 2026) | National | Annual | CC-BY-4.0 | National averages; regional multipliers not applied |
| US Census 2010 DP1 via PUDL `out_censusdp1tract__counties` | Population, land area, internal point | County | Decennial | Public domain | 2010 population is dated; swap for 2020 / ACS |
| US Atlas 3 (`counties-albers-10m`) | Map outlines | 1:10m, pre-projected Albers | Static | ISC | Display only |

## Not yet integrated (priority order)
1. Berkeley Lab "Queued Up" and ISO/RTO queues – full withdrawal history.
2. HIFLD / OpenStreetMap transmission lines and substations.
3. FEMA NFHL, USFWS NWI, PAD-US, critical habitat, USDA CDL and SSURGO.
4. County parcel data for one case-study region (e.g. a North Carolina county with open GIS parcels).
5. County agendas, minutes and ordinances (collected with the Local rules reader, then automated).
6. USDA NASS land values for cost per acre.

## Gaps for geothermal, bioenergy and hydropower
- Geothermal: SMU heat flow, NREL temperature-at-depth and EGS supply curves, USGS hydrothermal assessments.
- Bioenergy: DOE Billion-Ton county feedstocks, USDA crop residue, EPA LMOP landfills and AgSTAR manure digesters.
- Hydropower: ORNL HydroSource non-powered dams and new stream-reach potential, USACE National Inventory of Dams.
Until these are added, the three technologies are scored with plant-proximity proxies (see METHODOLOGY.md).
