# Deployment

## Today (free)
- Static site on GitHub Pages: repository `willbreeden935-droid/landlight`, branch `main`, root folder. URL https://willbreeden935-droid.github.io/landlight/
- Installable web app (manifest + service worker `sw.js`; bump the cache name when files change).
- No server, no keys, no cost.

## Branches
- `dev`: work in progress. Not published.
- `main`: live site. Merge `dev` into `main` only after will approves.

## Run locally
```
cd landlight
python3 -m http.server 8000      # then open http://localhost:8000
```
Tests: `npm i puppeteer-core` somewhere, then `PUPPETEER=$(pwd)/node_modules/puppeteer-core node tests/smoke.js /path/to/chrome`.

## Rebuild data
```
# 1. PUDL tables (see README) -> data.json
python3 pipeline/vce.py && python3 pipeline/prep.py && python3 pipeline/assemble.py
# 2. LBNL workbook downloaded by hand -> parquet
python3 -I pipeline/lbnl_load.py LBNL_Ix_Queue_Data_File_thru2025.xlsx /tmp/queue.parquet
# 3. Revive engine and model
python3 -I pipeline/resurrect.py /tmp/queue.parquet core_eia860m__changelog_generators.parquet data.json resurrect.json IN
python3 -I pipeline/model.py /tmp/queue.parquet model.json
```

## Later: backend (needs approval before any paid resource)
Proposed endpoints: `GET /api/v1/projects/withdrawn`, `GET /api/v1/opportunities/resurrection`, `POST /api/v1/suitability/calculate`, `POST /api/v1/project-finance/simulate`, `GET /api/v1/parcels/search`. A small Python service (FastAPI + DuckDB) would serve them and hold API keys server-side. Free tiers exist on several hosts; check current pricing and limits before choosing, and get will's approval for anything paid. Monthly refresh could run as a scheduled GitHub Action at no cost for a public repository (subject to GitHub's current Actions terms).

## Credentials needed
None today. See API_SETUP.md for optional free keys and the one paid option (AI assistant).
