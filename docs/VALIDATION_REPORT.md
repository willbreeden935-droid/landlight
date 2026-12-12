# Validation report (status: prototype checks only)

## Done
- Data integrity: county percentile functions unit-tested; distances checked against known pairs; LA County correctly ranks low for open land (934 people/km²) and high for nearby large plants.
- Descriptive check on dropped projects: of 729 dropped solar, wind and storage projects, 557 (76%) have same-technology capacity built within 50 km after they were dropped. This shows dropped projects tend to sit in areas where development continued, which supports revisiting them. It is not evidence that any specific site is viable.
- UI tested at 1360 px and 390 px widths in headless Chrome.

## Not done yet (planned backtest)
1. Freeze inputs at date T (for example 2019-01), using only EIA-860M reports published before T (the changelog's `report_date` and `valid_until_date` make this possible without look-ahead).
2. Score counties four ways: (a) resource + land only; (b) + grid proxy; (c) + local rules (needs regulatory data); (d) full dynamic model.
3. Outcome: MW of the technology reaching operation in each county between T and T+5 years; and share of planned MW that was later dropped.
4. Metrics: precision@k and recall@k of top-ranked counties, rank correlation with built MW, false-positive rate, and how many dropped projects the model flags before they drop.
5. Separate correlation with where projects already cluster from genuine predictive signal by holding out counties with no prior projects.

Until that backtest is run, scores are presented as relative rankings, not probabilities.
