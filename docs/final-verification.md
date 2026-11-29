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
