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

## Abel-first household evaluation audit — November 29, 2026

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

See the [report and reproduction instructions](../reports/abel-household-review-20261129/report.md).
