# HomePulse — installation and reproduction

Run commands from the repository root unless a step says otherwise. The public
planner uses a saved seasonal snapshot; reproducing the historical XGBoost study
is a separate task. See [architecture](architecture.md) and [final readiness](final-readiness.md).

## 1. Open the prepared planner

```bash
python3 -m http.server 8767 --directory web-app-20261116/public
```

Open `http://127.0.0.1:8767/`. No Python ML packages, source download or training is
needed. The current snapshot contains observations through **September 2026** and
**October–December 2026** planning months. This static preview does not serve API routes.

## 2. Run the website and public API together

Use Node 22.13+ and pnpm 11.25.0:

```bash
cd web-app-20261116
pnpm install --frozen-lockfile
pnpm setup:local
pnpm test
pnpm build
pnpm start
```

Open `http://127.0.0.1:8787/` or `/developers.html`. In another terminal in this same
web directory, `pnpm test:http` checks the running server. Return to the repository
root for Python commands. [API details](public-api.md).

## 3. Verify the included snapshot without retraining

```bash
python3 scripts/check_submission.py
python3 scripts/check_household_evidence.py
node web-app-20261116/scripts/verify.mjs
node web-app-20261116/scripts/verify-contracts.mjs
node web-app-20261116/scripts/verify-final.mjs
node --test web-app-20261116/tests/api.test.mjs web-app-20261116/tests/household-evidence.test.mjs
```

These inspect selected files, source hashes, saved scores, Python/browser reference
cases, invalid data, independent comparison profiles and fallback behavior. They
verify implementation, not individual household predictive accuracy.

## 4. Prepare Python for data and evaluation work

Python 3.12 is the tested version. Use a virtual environment:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-lock.txt
python -m pip install -e . --no-deps
python -m pip check
```

Current pipeline tests that need no local legacy model/database:

```bash
python -m pytest -q tests/test_peer_matching.py tests/test_refresh.py tests/test_eia_api.py tests/test_annual_audit.py tests/test_saved_forecast_review.py tests/test_monthly_household_check.py
```

To run the complete discovered suite:

```bash
python -m pytest -q -rs
```

The December 1 clean-clone check produced **91 passed, 15 skipped**. Skips are
historical integration tests that need separately generated SQLite databases,
trained models or raw source data. They are reported as skipped, not passed;
follow section 6 to build the relevant historical artifacts. Split/imputation unit
tests use explicit synthetic fixtures, which test behavior rather than accuracy.
The current public website/API uses its included aggregate snapshot and is checked
separately. [Executed checks and limits](final-quality-checks-20261201.md).
Tests are not real-user feedback.
On macOS, XGBoost may need an installed OpenMP runtime (`libomp`).

## 5. Rebuild the current seasonal snapshot safely

The included release already works. To check the refresh without changing it, copy
the web files to a temporary location and build from the included September source:

```bash
check_dir=$(mktemp -d)
mkdir -p "$check_dir/web/scripts" "$check_dir/web/public"
cp -R web-app-20261116/public/. "$check_dir/web/public/"
cp web-app-20261116/package.json "$check_dir/web/"
cp web-app-20261116/scripts/validate-payload.mjs "$check_dir/web/scripts/"
python scripts/refresh_snapshot.py --workbook data/sources/refresh-20261129/eia_monthly_state_sales.xlsx --web-root "$check_dir/web" --snapshots "$check_dir/archive"
python scripts/check_refreshed_snapshot.py --snapshot "$check_dir/web/public/assets/homepulse-data.json" --source data/sources/refresh-20261129/monthly_residential_sales_2010_2026.csv --fixtures "$check_dir/parity.json"
```

The refresh validates all 10,251 state-month rows, stages SQLite and JSON, validates
the browser contract and retains the previous snapshot. It uses the included,
audited aggregate RECS profiles; it does not need raw household records or an API
key. A live source refresh and an authenticated EIA API request are different from
this offline reproduction. See [data refresh](data-refresh.md) for both routes.
Publishing a new snapshot is a separate step after review and checks.

## 6. Reproduce historical models and household diagnostics

Use a **separate clean copy of the repository** for this section. It reconstructs
the original through-August state experiment and local Streamlit prototype, not
the current public release. Do not run historical exports into the live web folder.

```bash
python scripts/download_monthly_sources.py
python experiments/state-forecast-20261113/run_experiment.py
python experiments/state-forecast-20261113/verify_and_report.py --checks-only
python scripts/build_monthly.py --source-project . --output-project .
python -m pytest -q tests/test_peer_matching.py tests/test_monthly.py tests/test_monthly_map.py
streamlit run app.py --server.address 127.0.0.1
```

The source installer verifies fixed SHA-256 values. It uses the included historical
state workbook and downloads the large official RECS CSV separately; optionally
supply `--cache-project /path/to/previous/HomePulse` to reuse verified local data.
No original trained binaries are needed. The six prespecified XGBoost candidates
are selected on validation data and evaluated on later months. Reproduction does
not turn a previously explored test into a new independent test. The experiment
and database builder refuse to overwrite their evaluated outputs.

For annual household evidence, follow the [frozen household study](../experiments/household-validation-20261115/README.md),
[seasonal follow-up](../reports/final-evaluation-20261129/report.md) and
[independent annual audit](../reports/annual-household-evaluation-20261129/report.md).
Install optional static chart dependencies with `python -m pip install '.[charts]'`.
Annual errors must not be presented as monthly validation.

The historical aggregate exporter now **requires an isolated empty directory**:

```bash
historical_dir=$(mktemp -d)
python web-app-20261116/scripts/export_snapshot.py --project . --output-dir "$historical_dir"
```

It refuses an occupied destination or the active web root. An optional
`--database /path/to/homepulse_monthly.sqlite` chooses the historical source.
It exports aggregate evidence only. Use the refresh workflow in section 5 for the
current release; do not copy historical output over it.

## Reproduce the final household investigations

See [the portable replay instructions](reproduce-household-evidence.md). The reported
monthly comparisons can be checked with the standard library alone, and the four
variants can be recalculated from public RECS data without a local database or
private unit/address mapping. The frozen original run remains unchanged.
