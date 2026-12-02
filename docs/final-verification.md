# Current verification — December 1, 2026

See the [final quality-check report](final-quality-checks-20261201.md) for a clean
GitHub clone and fresh Python/Node dependency installation. The full Python suite
reported **91 passed, 15 skipped**; browser/API/build checks, 3,366 calculation
parity scenarios and temporary refresh checks passed. Actual browser JSON exports
were downloaded and inspected. Final PPTX/PDF/narration match the 13-scene video.
The Google Vids editor remains private until shared or exported for submission.

These are software and artifact checks. They do not change the household accuracy
results or claim a prospective-user study. The dated sections below are history.

---

# November 30 verification

The dated sections below are the development history, not the latest status.
See the [final audit](final-audit-20261130.md) and
[machine-readable receipt](../reports/final-audit-20261130/verification.json)
for current coverage. The Raleigh study now includes 135 real bills from 27 homes;
the heating/monthly experiment is a development retest, not independent validation.
The 540 saved variant predictions were reproduced exactly. Individual monthly
accuracy and monthly interval coverage remain unestablished; real-user feedback
has not been collected.

The website audit fixes were published as Sites version 10 from source revision
`2f021d09457363ef0f3b9b7a2373a1bd4147af50`. The production estimator is unchanged.

---

# November 29 verification

- Python suite in the existing HomePulse environment: **45 passed, 8 skipped**.
  Skips require optional saved legacy model artifacts; these are not reported as passes.
  The ignored legacy test database was prepared from the original RECS CSV for the
  two legacy database checks. This is not a fresh dependency-environment rebuild.
- JavaScript: **3,366** supported scenarios match regenerated Python seasonal references;
  **408** unsupported groups checked; **24** corrupt payloads rejected.
- New tests cover independent comparisons, missing/invalid inputs, download content,
  unavailable or corrupt active data, valid fallback and failure of both snapshots.
- Refresh integration reused the included official workbook: **10,200** rows validated,
  **153** forecast rows, dated hash archive and atomic promotion. No new EIA release
  or automatic publication is claimed.
- Browser: changed Home A while preserving Home B, invalidated A and confirmed no
  difference/download, restored it and inspected a downloaded comparison report.
  Responsive single-column and two-column layouts were checked. A browser automation
  check is not a prospective-user study.
- Annual evaluation is a follow-up using fixed historical splits. Software parity
  checks are not evidence of household predictive accuracy.

See `tests/test_refresh.py`, `web-app-20261116/scripts/verify-final.mjs` and the
[annual/state report](../reports/final-evaluation-20261129/report.md).

## External monthly validation preparation — later November 29 update

- Added a two-step freeze/score runner, provenance record, blank input templates
  and a [prespecified protocol](monthly-household-validation.md).
- **17 new tests passed**, including production-estimator parity, future-input
  independence, separation of calibration/evaluation buildings, incomplete-month
  accounting, retained zero usage, frozen-file tamper detection and the two-step CLI.
- Full Python suite after the addition: **62 passed, 8 skipped** in the existing
  environment. Skip reasons remain the optional legacy artifacts noted above.
- Submission check passed: **174 selected files**, 54 Python sources, 35 JSON files,
  180 local documentation links, and unchanged saved source/forecast evidence.
- Synthetic fixtures exercise evaluator behavior only. No external monthly
  household records were obtained and no monthly accuracy score was produced.
- Public estimates and published uncertainty remain unchanged by this preparation.

## EIA API adapter — later November 29 update

- Added an EIA v2 residential sales/account-count client with explicit units,
  bounded pagination and retries, local credential loading and safe error messages.
- **22 additional tests passed**. These cover mocked API requests, unit conversion,
  pagination, authentication/network failure, rejected records, a saved-workbook
  replay through the API boundary, and missing-key CLI fallback behavior.
- Full Python suite: **84 passed, 8 skipped** in the existing environment. JavaScript
  parity, payload contracts, comparison behavior and fallback checks also passed.
- Submission check passed for **178 selected files**, 57 Python sources, 35 JSON
  files and 181 local documentation links; included data hashes and saved forecast
  evidence remain unchanged.
- No personal EIA key has been configured and no live API retrieval is claimed.
  Fixture replay is not a new data release. The public snapshot remains unchanged.
- This connects HomePulse to an external data API. It does not create or deploy a
  public HomePulse prediction endpoint.


## Public HomePulse API — November 29, 2026

- Public Sites version 7, source revision `9bf35d6ea294e6eafbafee3cc255a72a9493f47f`.
- 22 API tests passed: GET/POST parity with the shared browser function, supported
  state/type/size combinations, strict input validation, CORS, error statuses,
  bounded request bodies, active/fallback validation and no snapshot mutation.
- Existing JavaScript checks passed: 3,366 Python/browser scenarios, 408 unsupported
  groups, 24 corrupt payloads, independent two-home profiles and report consistency.
- Python suite: 84 passed, 8 skipped. The skipped artifact-dependent checks are not
  counted as passing predictive validation.
- The GitHub-source copy installed with the frozen pnpm lockfile and built successfully
  using the documented local configuration. The deployment artifact built successfully.
- 11 real HTTP checks passed locally and against the public HTTPS site, without a
  sign-in or API credential: GET/POST, options, CORS preflight, invalid month, unknown
  route, health, OpenAPI, homepage, developer page and shared module delivery.
- Browser playground verified HTTP 200 for MA, November 2026, apartment building
  with 5+ units, 1,000 sq ft: 338.4509602279417 kWh (338 rounded), 149 Northeast homes.
- These checks establish API operation and implementation consistency. They do not
  establish monthly household predictive accuracy or live EIA source connectivity.

[Public API playground](https://homepulse-energy-planner.aljuhanighaida.chatgpt.site/developers)
· [Contract and usage](public-api.md).

## Annual household evaluation audit — November 29, 2026

- Reconstructed annual seasonal estimates directly from the original monthly
  workbook, raw RECS records and frozen split IDs. Independently rebuilt weighted
  type/size factors and regional medians using 10,710 development households only.
- All supported calibration/evaluation predictions, support decisions, factors,
  peer counts, saved type/region/fallback MAEs, weighted MAEs and annual calibration
  range/coverage reproduce. All 3,571 evaluation records remain accounted for:
  3,515 supported, 56 unsupported. No error-based exclusions or tuning.
- Added aggregate median and 90th-percentile absolute errors, signed bias, the
  unadjusted state/account comparator and type × region breakdowns. Household-level
  reference records are not added to the public evidence directory.
- Four new challenge tests passed. Together with matching and the existing
  future-input check, the focused suite passed **18 tests**. Checks cover rejection
  of a target input, production matching parity, held-out label changes, future
  state-record changes, unsupported cases and retention of large errors.
- This is a follow-up audit of already explored historical observations. It adds
  verification and clearer error evidence, not a new accuracy improvement or a
  monthly household validation result.

See the [report and reproduction instructions](../reports/annual-household-evaluation-20261129/report.md).

## State forecast review, source refresh and comparison — November 29, 2026

- Full Python suite: **93 passed, 8 skipped** in the existing environment. The eight
  optional legacy-artifact checks remain skips, not passing model validation.
- Scored unchanged saved September 2026 forecasts against the newly downloaded EIA
  workbook. All 51 state/DC series retained, no refitting or retuning. Seasonal
  WAPE 11.17%, XGBoost 11.26%; seasonal wins in 26/51 series for this one month.
  Historical and new-period results are both reported, including weaker cases.
- A real public-workbook download contains **10,251** monthly observations through
  September. Validated staged SQLite/JSON, independently recomputed all **153**
  October–December forecast rows from their eligible prior-year observations, and
  retained the unchanged RECS profile factors. Workbook and normalized-source hashes
  are archived in `data/sources/refresh-20261129/manifest.json`.
- Refreshed **3,366** Python/browser parity cases; **408** unsupported groups, **24**
  corrupt payload cases, independent profiles, comparison-report geography labels,
  rejected invalid inputs and missing/corrupt snapshot fallback checks all passed.
  The previous actual snapshot is now the bundled fallback; requests for a month
  absent from it are rejected rather than substituted with another month.
- **22 public-API unit tests passed** after the refresh. Local browser checks
  confirmed December apartment estimates of **429 and 519 kWh**, different
  Northeast/U.S. support groups, annual error evidence and disabled downloads for
  invalid profiles. Browser checks are not prospective-user research.
- Official publishing build passed. Updated the pnpm pin to 11.25.0 and regenerated
  its frozen lockfile with older allowed cross-spawn/baseline-browser-mapping
  versions. Reviewed native build steps are allowlisted; supply-chain policies
  remain enabled. Direct Node test commands passed after the dependency repair.
- Published **Sites version 8**, source `7c2ffb7cd063636ffb7e235a704f7934c28f6881`.
  Live browser confirmed the September source date, October–December choices and
  the same December comparison values and evidence message.
- The EIA API adapter still needs a personal key and live verification. This release
  uses the verified workbook route; it is not an automatic scheduled refresh.
- Monthly household validation and actual prospective-user testing remain pending.
  No monthly household error range or participant findings are invented.

See [State forecast report](../reports/state-forecast-evaluation-20261129/report.md), the
[refresh receipt](../reports/state-forecast-evaluation-20261129/refresh-receipt.json), and the
[focused final demonstration](final-demo.md).

- Post-publication: **11 live HTTP checks passed**, including GET/POST estimation,
  CORS, validation, health, OpenAPI and homepage. December MA apartment result
  was 428.8151970507402 kWh from the active November 29 snapshot.
- Final submission check: **247 selected files**, 63 Python sources, 41 JSON
  files, 236 local documentation links and all 153 refreshed forecast rows passed.


## Final-readiness audit — November 29 (local time)

- Corrected stale forecast-month/setup descriptions and active snapshot provenance.
  The historical EIA workbook hash is now explicitly historical; the active source
  has a separately verified canonical CSV hash. Seasonal metadata no longer claims
  XGBoost production refits. Forecasts, profiles, history and fallback values are unchanged.
- Python regression suite: **93 passed, 8 skipped** in the existing environment.
  Skips are optional legacy artifacts; no new household accuracy is inferred.
- A temporary copy containing only the **249 selected repository files** passed
  **70 current-pipeline tests**, with **1 optional SQLite integration skipped**.
  This reused installed dependencies; it is not a fresh dependency-install claim.
- That isolated copy rebuilt **10,251** source rows into a staged SQLite/JSON release.
  Independent source reconstruction checked all **153 forecasts** and generated
  **3,366** Python/browser reference cases. The repository's active release was untouched.
- Browser calculations passed **3,366** parity cases; **408** unsupported groups,
  **24** corrupt snapshots, independent comparisons and fallback behavior were checked.
  All **22 public API tests** passed. The historical exporter refused the active web
  directory and its hash remained unchanged.
- Official Worker build and Sites **version 9** publication succeeded. All **11 live
  HTTPS checks** passed. The published active snapshot matches repository bytes;
  the December Massachusetts 1,000-sq-ft apartment estimate remains **428.815 kWh**.
- No new participant feedback, monthly household labels or authenticated EIA request
  was available. The two predictive/user-evidence gaps remain explicit.

[Machine-readable verification](../reports/final-readiness-20261129/verification.json)
· [Metadata/publication receipt](../reports/final-readiness-20261129/metadata-review.json)
· [Instructor request-by-request readiness](final-readiness.md).
