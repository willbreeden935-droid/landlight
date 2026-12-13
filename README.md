# Landlight

Landlight (formerly the working title "TerraScout AI") is a renewable energy site-intelligence prototype. It ranks every US county for utility solar, onshore wind and battery storage, explains each score, re-surfaces cancelled projects whose surroundings have changed, tracks monthly changes in the federal project pipeline, and runs screening-level project economics.

Live app: https://willbreeden935-droid.github.io/landlight/

## New on the dev branch
- **Revive withdrawn projects**: Project Resurrection Engine for every state, on Berkeley Lab queue data (`pipeline/resurrect.py`, one file per state in `resurrect/`).
- **Odds of success**: tested completion model (`pipeline/model.py`, `model.json`, `docs/MODEL_CARD.md`).
- Docs for every master-plan deliverable are in `docs/`.

## What is in this folder
- Site files at the repo root: `index.html`, `data.json` (built data), `counties.json` (US Atlas county outlines), `lib/geo.js` (d3-array, d3-geo, topojson-client).
- `pipeline/` – Python that rebuilds `data.json` from public data:
  1. `vce.py` streams the Vibrant Clean Energy county capacity-factor file (4 GB parquet on PUDL's public S3) and averages the latest year per county.
  2. `prep.py` reads EIA-860/860M generator tables, Census counties and NREL ATB from PUDL, builds plants, retirements, planned and dropped projects, and county proximity metrics.
  3. `assemble.py` joins everything, adds "what changed nearby" context to dropped projects, builds the 12-month change feed, and writes `data.json`.

## Rebuild the data
```
pip install pandas pyarrow fsspec aiohttp
mkdir -p /tmp/data /tmp/build
# download the PUDL tables listed at the top of prep.py into /tmp/data, e.g.
curl -O https://s3.us-west-2.amazonaws.com/pudl.catalyst.coop/nightly/out_eia__yearly_generators.parquet
python vce.py && python prep.py && python assemble.py
```
Copy the resulting `data.json` next to `index.html`. PUDL nightly builds update as EIA publishes, so a monthly rebuild is the natural refresh cadence.

## Working with QGIS
`data.json` holds point records (plants, dropped and planned projects) with latitude and longitude in WGS84 (EPSG:4326). Export any array to CSV with a few lines of Python and load it as a delimited-text layer. For distance work, reproject to an equal-area or local projected CRS (for example EPSG:5070, CONUS Albers) before measuring.

## Live site
https://willbreeden935-droid.github.io/landlight/ (served from the `main` branch root by GitHub Pages). It installs as an app from Chrome or Edge ("Install app") or via "Add to Home Screen" on phones, and works offline after the first visit.
