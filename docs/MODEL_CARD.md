# Model card: Project Success Forecast ("Odds of success")

**Status:** Functional, experimental. Trained 2026-12-13 by `pipeline/model.py`. Output file: `model.json`.

## Question it answers
For an interconnection request entering a US queue, how often did similar requests reach commercial operation **within 6 years** of their queue date?

## Data
- Lawrence Berkeley National Laboratory, *Queued Up* (Rand et al.), queue data through end of 2025, file `LBNL_Ix_Queue_Data_File_thru2025.xlsx` (sha256 `794582d3…6a08b6`). 38,201 requests.
- Cohorts used: queue years 2005–2019, so every request has a full 6-year window before the data ends (no right-censoring).
- Train: 2005–2015 (10,001 requests). Test: 2016–2019 (7,861 requests), never seen in training.

## Label
1 if the request is operational and its operation date is within 6 years of its queue date; otherwise 0 (withdrawn, still pending, suspended, or built later).
- 856 operational requests had no operation date; their **proposed online date** is used instead (for requests with both dates, the median gap is 0 years).
- 161 had neither date and were dropped (80 NYISO, 39 West, 25 Southeast, 17 other). This biases NYISO estimates down.
- An earlier version that dropped all undated completions removed every ISO-NE completion and is not used.

## Features (all known on the queue date; no look-ahead)
Region (9 values), technology group (Solar, Wind, Battery, Solar+Battery, Gas, Hydro, Other), service type (NRIS / ERIS / other), log capacity, hybrid flag, and the county's track record: number of requests resolved **before** the queue date, their completion share (shrunk toward 20% when history is thin), and number of requests filed earlier.
Not used: interconnection study phase or IA date (those are look-ahead), developer, land, permits, study costs.

## Models
- Logistic regression (L2, standardized numerics). Used in the app because it can be computed in the browser and explained.
- Gradient boosting (scikit-learn HistGradientBoosting) for comparison.

## Results on the test years (2016–2019)
| Metric | Logistic | Gradient boosting |
|---|---|---|
| AUC | 0.65 | 0.66 |
| Brier score | 0.099 | 0.098 |
| Brier, always predicting the training average | 0.108 | 0.108 |
| Precision at 50% cut-off | 46% | 49% |
| Recall at 50% cut-off | 8% | 8% |

Base rate: 11.7% of test-year requests reached operation in 6 years, versus 18.8% in training years (drift).

Calibration (logistic, test years): predicted 6% → observed 7%; 14% → 12%; 24% → 15%; 35% → 30%; 45% → 41%; 55% → 57%; 65% → 50% (36 requests); 72% → 0% (24 requests). The model is over-confident in the 20–30% band and the small top group failed entirely.

By technology (observed vs predicted): Solar 10.1% vs 10.1%; Wind 12.3% vs 15.6%; Battery 7.0% vs 10.0%; Solar+Battery 5.0% vs 11.4%; Gas 30.7% vs 34.1%; Hydro 48.7% vs 44.1%. It over-predicts hybrids and batteries, which were rare in training years.

## Intended use
Screening context: "how often do requests like this get built?" Not for investment decisions or for judging a specific project.

## Limits and risks
- Weak discrimination (AUC 0.65). The biggest drivers of outcome (land, permits, upgrade costs, offtake, developer) are not in the data.
- Strong drift: requests filed after 2019 face reformed cluster processes and far larger queues. Estimates for new projects are extrapolations.
- Hybrid and battery requests barely existed in training years.
- Operation dates partly imputed from proposed dates.

## How to retrain
```
python3 -I pipeline/lbnl_load.py LBNL_Ix_Queue_Data_File_thru2025.xlsx /tmp/queue.parquet
python3 -I pipeline/model.py /tmp/queue.parquet model.json
```
When a new Queued Up release appears, keep the old file (releases are snapshots) and compare metrics release to release.
