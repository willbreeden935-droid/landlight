# Roadmap

## Built (v0.1)
- National county screen for solar, wind, storage with adjustable weights and explanations
- Map layers: large plants, retiring/retired fossil, dropped projects, planned projects
- Cancelled-project explorer with change signals and re-filing check
- 12-month change feed and browser-saved watchlist
- Economics simulator with sensitivity and two-site comparison (NREL ATB defaults)
- Local rules reader (AI extraction) and AI assistant with data tools
- Method, sources and limitations pages; installable desktop app

## Next (priority order)
1. Backtest (see VALIDATION_REPORT.md)
2. Berkeley Lab Queued Up interconnection data with withdrawal dates
3. Transmission and substations (HIFLD / OSM) to replace the plant proxy
4. Environmental layers (FEMA, NWI, PAD-US, CDL) as hard and conditional constraints
5. Case-study county with open parcel data; parcel-level screen with area in EPSG:5070
6. Automated monitoring of county agendas with source links and proposed/adopted/effective tracking
7. Server-side refresh job with email alerts for watchlist changes
8. Calibrated outcome model (gradient boosting + SHAP) once labelled outcomes exist
