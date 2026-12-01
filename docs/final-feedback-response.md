# Response to Abel and John — final development

Updated December 1, 2026. These changes follow the midpoint feedback. They do not claim all
remaining validation questions have been solved.

**Abel-first review:** the [annual reconstruction and apartment error report](../reports/abel-household-review-20261129/report.md)
independently rebuilds the calculation from the raw household records, monthly
workbook and frozen IDs. It verifies development-only factors and all saved supported
estimates, adds the unadjusted state/account baseline, and shows the spread of
apartment errors. Annual average error is 3,009 kWh for the 2–4-apartment building
category and 2,513 kWh for the 5+-apartment category. This addresses his request for
annual household evidence; it does not close the monthly validation question.

| Feedback | Action and evidence | Status |
|---|---|---|
| Abel: household evaluation first | Reused frozen development/calibration/evaluation IDs; calculated estimates before joining actual annual KWH; compared with development-only regional median. See the [report](../reports/final-evaluation-20261129/report.md). | Implemented; annual follow-up, not fresh external validation |
| Abel: errors by home type, simple comparison | Annual MAE, RMSE, R², weighted MAE, sample counts and coverage by type, region and fallback geography. The app exposes type-level annual MAE next to planning results. | Implemented |
| Abel: keep annual checks annual | Annual MAE 4,264 kWh versus 4,770 baseline; no conversion into a monthly accuracy claim. 56 unsupported evaluation homes retained in the accounting. | Implemented; monthly validation remains open |
| John: baseline central; choose method for users | Seasonal mean chosen consistently for all states: MAE 133,306 vs 151,477 MWh, better in 48/51 series. Both methods and all state errors remain visible in repository evidence. | Implemented; an additional September check uses unchanged saved forecasts. Seasonal WAPE 11.17% vs 11.26%, 26/51 wins; only one new month |
| John: planning estimate and weak support | Existing state→region→US trail retained; comparison shows sample/effective counts and refuses unsupported cases. Annual calibration range and subgroup coverage documented separately. | Implemented; no validated monthly household interval |
| Both: establish individual monthly reliability | [Observed billing-period check](../reports/raleigh-billing-evaluation-20261129/report.md): 27 attached Raleigh homes, 135 actual bills, exact dates; MAE 265.7 vs 451.4 kWh/bill for the state-account baseline; R² −0.609. [Heating/monthly experiment](../reports/heating-monthly-20261129/report.md): MAE 220.3, R² −0.311 on the same inspected bills. | Tested in a narrow historical cohort; individual monthly reliability and monthly interval coverage remain unestablished. Research variant not deployed |
| John: side-by-side comparison | Two independent profiles, common month, linked chart, evidence trail, downloadable JSON report. | Implemented and browser checked |
| John: reliable refresh/fallback | API/workbook source checks, staged SQLite/JSON, dated hashes, atomic promotion, bundled fallback. API tests replay saved data through mocked HTTP responses. | Real EIA workbook download checked through September; saved fallback retained. API live verification pending personal key; no scheduling |
| John: prospective user feedback | [Short study kit](usability-test.md) and [blank sheet](usability-results.csv) retained. No participants or responses recorded. | **Not performed; omitted from the final scope at the project owner's request.** No user findings claimed |

**John-focused evidence:** [detailed response with all state errors](../reports/john-final-review-20261129/report.md),
[new source/refresh receipt](../reports/john-final-review-20261129/refresh-receipt.json),
and [one renter’s final demonstration](final-demo.md).
Software and transparency requests are implemented. Observed household bills have now
been tested, with unfavorable accuracy results reported. General monthly reliability
and monthly interval coverage remain unresolved. Prospective-user testing was omitted
from the final scope; it is an unfulfilled feedback item, not a completed study.
The heating experiment is a development retest, not a new independent validation.

See the [final-readiness audit](final-readiness.md) for the corrected setup, remaining
evidence gates and safe final-demo claims.

## Final demonstration focus

Show a renter comparing two Massachusetts apartments. Trace one estimate from state
forecast to account average to the survey factor. Explain the regional fallback and
show the annual apartment error. Then show why the seasonal method was selected and
how a rejected data update preserves the previous snapshot. End with the still-open
monthly household validation question. No prospective-user findings are part of this
demonstration.

A strong state-level score is not evidence that one apartment's monthly use is equally
accurate. The purpose is a transparent planning comparison, not a bill guarantee.

## December 1 documentation reconciliation

The README and architecture now show the deployed seasonal method, verified workbook
refresh, fixture-tested EIA API alternative, shared browser/Worker calculation and
separate publish step. The app keeps visual home-type buttons; photo upload was removed.
Annual error evidence remains available in the app. The monthly real-bill card was
removed from the customer interface, while its results remain in the repository.
These interface and documentation changes do not change the evaluation results.
