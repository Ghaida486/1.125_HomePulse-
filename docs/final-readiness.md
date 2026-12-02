# Final-readiness audit — HomePulse

Updated December 1, 2026 (America/New_York). This audit distinguishes working
software, predictive evidence and feedback that still needs observations. It is
not a grade prediction or a statement that every instructor request is complete.

## Decision

The current release can demonstrate a working **electricity-planning prototype**:
a selected seasonal state forecast, transparent household adjustment, two-home
comparison, public API, annual error evidence and validated refresh/fallback.
It cannot yet demonstrate validated **individual monthly household accuracy**.
Prospective-user research was **not performed and is omitted from the final scope**
at the project owner's request. This remains an unfulfilled suggestion, with no
participant findings claimed. Further features are not needed to describe the work
accurately; the final demonstration must preserve these distinctions.

## Household evaluation requirements

| Request | Evidence | Assessment |
|---|---|---|
| Put household evaluation before another feature | [Independent annual reconstruction](../reports/annual-household-evaluation-20261129/report.md), frozen IDs and development-only profile factors | Addressed with historical annual evidence; not a new external test |
| Show how far an apartment estimate misses | Apartment categories have annual MAE, median/p90 error and signed bias; all five home types and regions retained | Addressed; nationwide category errors, not a Massachusetts monthly guarantee |
| Compare with a simple method | Regional median and unadjusted state/account baseline, scored on the same supported households | Addressed; overall 4,264 vs 4,770 kWh/year MAE, a 10.6% improvement. Original 15% target was not met |
| If observations are annual, keep the check annual | App labels annual evidence and API returns no monthly prediction interval | Addressed. Monthly accuracy remains unestablished, as the evidence limitation requires |
| Preserve information available at prediction time | [Annual challenge tests](../tests/test_annual_audit.py), [state cutoff tests](../tests/test_refresh.py); change held-out outcomes/later records without changing earlier predictions | Implemented and tested |

For apartments in buildings with 5+ units, 480 supported evaluation homes have
annual MAE **2,513** versus **4,216 kWh** for the regional median. The 90th-percentile
absolute miss is **4,915 kWh/year**. These are descriptive historical errors; they
are not a prediction range for the apartment in the demo. The overall study accounts
for all 3,571 evaluation homes: 3,515 supported and 56 unsupported. Mobile homes do
not beat the simple baselines. No subgroup is hidden to improve the narrative.

## Forecasting and product requirements

| Request | Evidence | Assessment |
|---|---|---|
| Make the baseline central and choose the user-facing method | Seasonal three-year same-month mean is the uniform public default. Historical MAE 133,306 vs XGBoost 151,477 MWh; all state errors are published | Addressed. No per-state winner selection after viewing test errors |
| Report errors by state, not mainly pooled R² | [Historical and September state comparison](../reports/state-forecast-evaluation-20261129/report.md), both complete state CSVs/charts | Addressed. New September WAPE 11.17% vs 11.26%; seasonal wins 26/51, a small advantage over one new month |
| Keep household results as planning estimates | Formula, data dates, annual assumption and no validated monthly range shown in planner/API/downloads | Addressed framing; predictive monthly evidence remains open |
| Handle uncertainty and weak support | State → region → national trail; minimum 50 records and effective count 30; unsupported cases withheld; different-geography comparison notice | Implemented. Annual calibrated coverage is separate; no monthly uncertainty claim |
| Compare two homes | Independent profiles, shared month, linked chart, support evidence and downloadable JSON report | Implemented and checked |
| Reliable data refresh and fallback | Real EIA workbook download, full source checks, staged SQLite/JSON, atomic promotion, dated hashes, retained fallback | Implemented and tested. Authenticated EIA API retrieval is still pending a personal key; the working workbook route requires none |
| Ask prospective users whether they understand the estimate | [Neutral test kit](usability-test.md), [blank results sheet](usability-results.csv) | **Not performed; omitted from final scope by the project owner. Zero observed participants.** Automated checks and rehearsal do not substitute |
| Connect one decision to the calculation and limits | [Final demonstration guide](final-demo.md): renter comparing two Massachusetts apartments | Prepared and matched to the current release |

## Remaining evidence limits

1. **Monthly household reliability:** actual bills have now been tested. The
   [Raleigh case study](../reports/raleigh-billing-evaluation-20261129/report.md)
   contains 135 bills from 27 attached homes: MAE 265.7 kWh/bill and R² −0.609.
   The [fuel/monthly-shape retest](../reports/heating-monthly-20261129/report.md)
   reduced MAE to 220.3, but R² remained negative and later periods worsened.
   Keep that candidate out of production. It needs independent, broader evidence
   before replacing the current method. No individual monthly prediction range
   has validated coverage; these gas-heated Raleigh homes do not establish
   accuracy for Massachusetts apartments or other populations.
2. **Live EIA API, if claimed in the final video:** configure the personal key locally,
   complete an authenticated retrieval and candidate checks, and retain the safe
   receipt. Until then describe it as an implemented, fixture-tested adapter. The
   separately deployed public HomePulse API is already live and verified.

Monthly reliability cannot be established by changing the displayed score or adding
features. Retain the planning scope and report both annual and observed billing-period
results. Having tested real bills is progress; the results do not establish reliable
monthly predictions for an individual home. No additional user-study task is included
in the final scope; the prepared kit remains archived without results.

## Corrections made during this audit

- Updated current setup and examples to September observations / October–December
  scenarios; kept midpoint screenshots explicitly historical.
- Separated historical training/export from the current production refresh.
  The exporter now refuses to overwrite an occupied directory or the active web root.
- Corrected stale snapshot metadata about XGBoost refitting and state-source hashes.
  Current state data now has a reproducible canonical-source hash; the earlier EIA
  workbook hash is labeled historical. Forecast values, survey factors, history and
  the fallback data were not changed. [Metadata receipt](../reports/final-readiness-20261129/metadata-review.json).
- Added regression assertions for active-source provenance and a safe refresh recipe
  that writes to an isolated temporary directory.

See [verification results](final-verification.md), [setup](setup.md) and
[architecture](architecture.md). Tests establish software behavior within their
scope; neither test counts nor pooled state R² establish household accuracy.

## Safe final-demo claims

- “HomePulse is a working planning tool with a transparent data-to-estimate calculation.”
- “I compared XGBoost with a seasonal baseline and deployed the baseline because it
  had lower historical error. I also report the new-month check and state variation.”
- “I evaluated household estimates annually on held-out records and separately
  tested real household bills. The bill-level errors remained large, so I retain
  the planning scope and do not claim validated individual monthly accuracy.”
- “The app reveals weak survey support instead of hiding it.”

Do not claim: 99% household accuracy, that app outputs are measured bills, guaranteed savings,
completed user research, automatic/live EIA refresh, or that every feedback item is
100% complete. A final recording should show the current release and the evidence
above, with remaining limitations stated briefly and clearly.

## November 30 audit and corrections

See the [final code/app audit](final-audit-20261130.md) for the supporting-evidence
load failure fix, current billing evidence, portable experiment replay, tests and
remaining boundaries. Earlier November 29 corrections above remain historical.

## December 1 documentation and interface status

The [README](../README.md) and [architecture](architecture.md) use the same current
diagram. It separates the selected seasonal forecast from XGBoost research, manual
workbook refresh from the fixture-tested EIA API route, and the browser calculation
from the public API Worker. The public UI retains manual visual home-type selection;
photo upload is removed. Annual error evidence stays in the app, while monthly
real-bill results remain in the repository after the customer-facing card was removed.
Historical audit reports and presentation materials retain their dates; this review
does not claim they were regenerated or that predictive accuracy has improved.
