# Test results

Run: `PUPPETEER=<path to puppeteer-core> node tests/smoke.js` (serves the repo on port 8770, headless Chrome at 1360 px and 390 px).

Last run: 2026-12-13T15:50:31.673Z 67 67. Every view at both widths opens with no sideways scroll (40 checks) plus the functional checks below.

| Check | Result | Detail |
|---|---|---|
| map draws county shapes | Pass | 3142 paths |
| top list for solar | Pass | Parmer County, TX |
| top list for wind | Pass | Parmer County, TX |
| top list for storage | Pass | Parmer County, TX |
| top list for geothermal | Pass | Storey County, NV |
| top list for bio | Pass | Surry County, VA |
| top list for hydro | Pass | Klickitat County, WA |
| county detail opens with a score | Pass | 75 |
| switching tech after selecting a county keeps the top list | Pass |  |
| cancelled projects table fills | Pass | 40 rows |
| state filter limits rows to that state | Pass |  |
| change feed fills | Pass | 40 items |
| revive list fills (default state Indiana) | Pass | 30 rows; first:  Solar+Battery · 800 MW |
| Indiana county map draws 92 counties | Pass | 92 |
| withdrawal reason shown as Unknown | Pass |  |
| technology filter keeps only wind | Pass |  |
| clicking a row selects it | Pass |  |
| forecast gives a percentage | Pass | 11% |
| changing technology changes the forecast | Pass | Solar 11% → Gas 38% |
| calibration chart draws | Pass | 8 groups |
| economics computes an NPV | Pass | −$44.3M |
| raising the power price raises NPV | Pass | −$44.3M → $29.3M |
| break-even price sits between the two tested prices | Pass | $70/MWh |
| Monte Carlo histogram draws | Pass | 26 bars |
| a loan adds owner return and loan coverage | Pass |  |
| [1360px] no script errors | Pass |  |
| [390px] no script errors | Pass |  |

## Model validation
See MODEL_CARD.md (time-split test set, 7,861 requests).

## Not covered by automated tests
- Pipeline scripts are checked by their printed summaries, not unit tests.
- Dark mode and screen readers were reviewed by eye only.
- The AI assistant (artifact version only) needs a live model and is not tested here.


## 2026-12-13 nationwide Revive
`tests/smoke.js`: 80 of 80 pass. New checks: state picker lists 48 states; switching to Texas loads its list and draws 254 counties; switching to California draws 58 counties.
