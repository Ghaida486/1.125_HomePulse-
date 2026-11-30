# Final app and code audit — November 30, 2026

This audit checks Abel's and John's requests against the implementation and saved
results. Software completion, predictive evidence and real-user feedback are
separate. It is not a grade guarantee or a claim that every uncertainty is resolved.

## Feedback coverage

| Request | Verified evidence | Final status |
|---|---|---|
| Abel: evaluate households before adding features | Annual held-out diagnostic, independent reconstruction and the real Raleigh bill study; all home types and both simple baselines reported | Addressed with evidence, including unfavorable results |
| Abel: show renter/apartment errors | 5+ apartment category: annual MAE 2,513 vs 4,216 kWh for regional median; 2–4 category: 3,009 vs 3,951 | Addressed annually. These are national category errors, not monthly Massachusetts apartment errors |
| Abel: annual observations stay annual | Annual UI error labels use kWh/year; billing-period labels use kWh/bill; no annual error divided by twelve | Addressed |
| John: choose the method for users; baseline central | Three-year same-month seasonal mean is the production method. Historical MAE 133,306 vs 151,477 MWh; all 51 state/DC error series reported | Addressed. XGBoost remains an evaluated comparator |
| John: report state variation | Historical state tables and the unchanged September forecast check, WAPE 11.17% vs 11.26%, seasonal wins 26/51 that month | Addressed; one new month, not a universal method win |
| Both: monthly household evidence | 135 dated bills, 27 attached gas-heated Raleigh homes; current method MAE 265.7 vs baseline 451.4 kWh/bill, R² −0.609 | Tested; substantial errors remain. Individual monthly reliability is not established |
| John: uncertainty and weak support | State→region→U.S. trail, minimum 50 peers/effective n 30; unsupported profiles withheld; no invented monthly interval | Support handling implemented. Monthly interval coverage unresolved |
| John: compare two homes | Independent profiles, shared month, linked charts, different-geography warning, JSON comparison report | Implemented and tested |
| John: reliable refresh/fallback | Validated EIA workbook/API adapter, staged database/JSON, dated provenance, atomic promotion, retained fallback | Workbook path verified. Authenticated EIA API connection still needs a locally configured key; public HomePulse API is separate and live |
| John: prospective users understand limits | Neutral study kit and blank results sheet | Not completed: zero observed participants. No simulated testimonials or invented results |
| Both: explain the engineering | Documented calculation, preprocessing/model split, source dates, code tests, API contract and focused demonstration | Implemented; final video still to record |

## Fixes from this audit

1. **Graceful evidence failure.** A missing annual evaluation file previously
   stopped the entire website. Missing, malformed or inconsistent evidence now
   produces an explicit unavailable notice while valid planning estimates continue.
   The renderer clears stale numbers and never replaces missing evidence with zeros.
2. **Current monthly evidence in the app.** “How it works” now shows the real-bill
   study, baseline, limits and a downloadable anonymous aggregate summary. The
   current method and the undeployed research candidate are clearly distinguished.
3. **Reproducible evidence.** A standard-library checker recomputes saved errors
   and confirms the same 135 bills in all variants. A portable replay reconstructs
   all four variants without the local SQLite or private address crosswalk.
4. **Corrected final documentation.** README, architecture, feedback response,
   readiness, demo and setup no longer imply that no real bills were tested.
   They also do not confuse a completed test with demonstrated accuracy.
5. **Submission completeness.** The selected-file manifest includes anonymous
   experiment results, code, graphs and EIA monthly-shape sources. Private unit
   mappings, credentials and provider intake files remain excluded.

## Decision on the heating-fuel experiment

Keep the deployed calculation unchanged. The candidate improved MAE by 17.1%
(265.7→220.3 kWh/bill) on the previously inspected Raleigh cases, but R² remained
negative (−0.311) and errors worsened in the final two billing periods. These
are development results, not independent proof that renters receive better estimates.
More reliable individual monthly prediction cannot be achieved by relabeling scores,
removing inconvenient cases, or importing a state-level R² into the household output.

## Verification

See the [machine-readable audit receipt](../reports/final-audit-20261130/verification.json)
and [portable replay instructions](reproduce-household-evidence.md).
Tests check software behavior and reproducibility; they do not count as user research.

## Remaining work before recording

- Use the current app and report the tested monthly errors briefly alongside the
  annual apartment evidence. Retain the planning scope; no household accuracy guarantee.
- If feasible, run the prepared understanding test with real prospective users and
  record their actual feedback. Otherwise state that this check is incomplete.
- Configure an EIA key and perform a live authenticated refresh only if the final
  demonstration claims that upstream API connection was verified. The checked
  workbook route and saved fallback already work without a key.
- Record the final concise video connecting one renter's comparison to the data,
  calculation, method decision and limitations. Submit the working code and README.
