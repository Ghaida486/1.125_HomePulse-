# Validated data refresh and fallback

Updated November 29, 2026. The workflow supports **EIA API v2 and workbook inputs**.
The API client is implemented and tested with mocked HTTP responses; a personal
EIA key and a successful live retrieval are still required to verify the live
connection. This remains manually triggered. It does not run on a schedule or
publish a release automatically. The November 29 workbook download contains observations through September 2026.
It passed validation for 10,251 rows and creates October–December forecasts.
The previous through-August snapshot is retained as fallback. This verifies the
workbook route; it is not a live authenticated EIA API test.
[Download provenance and refresh receipt](../reports/state-forecast-evaluation-20261129/refresh-receipt.json).

## Run

After the Python dependencies and Node.js are installed, from the repository root:

```bash
# One-time setup: hidden input, ignored local file, no key in command history.
python scripts/configure_eia_key.py
# Preferred source after configuring the EIA key:
PYTHONPATH=src python scripts/refresh_snapshot.py --api
# Retained source options:
PYTHONPATH=src python scripts/refresh_snapshot.py --workbook data/sources/refresh-20261129/eia_monthly_state_sales.xlsx
# Or retrieve the official source before validating:
PYTHONPATH=src python scripts/refresh_snapshot.py --download
```

Use `--node /absolute/path/to/node` if Node is not on PATH. The source is
[EIA’s monthly state workbook](https://www.eia.gov/electricity/data/state/xls/861m/HS861M%202010-.xlsx).
Workbook downloads do not require an API key. API calls use `EIA_API_KEY` from the
environment or the ignored `.env.local` file. Obtain a free personal key from
[EIA registration](https://www.eia.gov/opendata/register.php). Do not paste it into
GitHub, browser code, screenshots or command-line arguments. The setup helper creates
the local file with owner-only permissions and never echoes its value.

## API contract

The fixed endpoint is `https://api.eia.gov/v2/electricity/retail-sales/data/`.
Requests explicitly select monthly frequency, residential sector `RES`, sales,
account counts, and the 50 states plus D.C. Default history starts in January 2010.
The requested end is the last closed calendar month, but the newest returned month
depends on EIA's publication schedule. Optional `--api-start` and `--api-end` flags
bound the request; source validation still requires adequate, complete history.

- Stable period/state sorting and offset pagination collect all rows. The client
  limits pages and verifies totals; duplicates or changed totals stop the refresh.
- Each response must match the monthly schema and requested scope. Sales units are
  checked explicitly: **million kWh × 1,000 = MWh**. Account counts must be positive
  integers. Unexpected units or missing values stop the refresh.
- Connection failures, HTTP 429 and server errors receive at most three attempts,
  with one- and two-second delays. Authentication/schema failures are not retried.
  Each HTTP attempt times out after 30 seconds. Redirects are refused.
- Fixed error codes/messages omit credential-bearing URLs and provider bodies.
  Raw API responses are not saved because a provider may echo request credentials.
- A date-stamped receipt records source mode, key-free endpoint, request bounds,
  page/retry counts, normalized-source hash and data cutoff. Run summaries are
  written to ignored `data/refresh-snapshots/run-log.jsonl`.

The [EIA technical documentation](https://www.eia.gov/opendata/documentation.php)
defines this endpoint and its request format. The browser never calls EIA directly
and never receives the API key. This is an external-data integration, not a public
HomePulse prediction API.

## Promotion rules

1. Verify the API schema/units or workbook residential headings; normalize to MWh and account counts.
2. Require all 50 states plus D.C., positive finite sales and integer account counts,
   unique state/month keys, complete contiguous coverage, and enough lag history.
3. Reject a source older than the active observation cutoff. Build three supported
   months using the prior three same-month observations; hold accounts at target−3 months.
4. Write a candidate SQLite observations/forecast database and aggregate JSON.
   Run SQLite integrity checks and the same JavaScript contract the browser uses.
5. Archive normalized source CSV, SQLite, JSON and a dated SHA-256 manifest under `data/refresh-snapshots/`.
   The candidate records a hash of canonical `state,date,sales_mwh,customers` CSV
   bytes; the earlier workbook hash is explicitly historical. Workbook provenance
   records the downloaded file hash separately. Keep the previous valid JSON as `homepulse-fallback.json`, then atomically replace
   the active JSON. Failed checks do not replace either published asset.
6. Run the web checks and review the candidate locally. Publishing is a separate
   deliberate deployment step; a successful local refresh does not update the live URL.

The browser validates the active snapshot before calculating. If it cannot load or
validate it, it tries the bundled fallback and shows a fallback notice. If both fail,
it withholds estimates. Both assets are hosted together, so this does not protect
against a complete hosting outage.

RECS factors are retained from the validated template. Refreshing monthly state data
does not refresh the 2020 survey or establish monthly household accuracy. Forecast
method, source cutoff and snapshot date travel with the result and downloads.

Tests: `tests/test_refresh.py` covers malformed sources, gaps, duplicates, invalid
counts, future-input independence, rejected candidates and successful promotion.
`web-app-20261116/scripts/verify-final.mjs` covers missing/corrupt active data,
valid fallback, failure of both assets, independent profiles and comparison reports.
`tests/test_eia_api.py` covers API filtering, units, pagination, retries, authentication,
safe errors, local key loading and a saved-data replay through the API boundary.

On API failure, retain the existing active snapshot; do not silently claim a fresh
API result from saved data. A partial latest month is rejected. The browser's
separate fallback still handles an unavailable or invalid active JSON asset.

## Verify a refreshed snapshot before publishing

The historical study files and predictions remain frozen. Use the current source
archive for production checks rather than overwriting the study evidence:

```bash
PYTHONPATH=src python scripts/check_refreshed_snapshot.py \
  --snapshot web-app-20261116/public/assets/homepulse-data.json \
  --source data/sources/refresh-20261129/monthly_residential_sales_2010_2026.csv \
  --fixtures web-app-20261116/scripts/parity-fixtures.json
cd web-app-20261116
pnpm test
```

This independently reconstructs 153 state forecasts from the source rows and makes
3,366 Python/browser arithmetic cases using the retained, previously audited RECS
factors. It is implementation verification, not new household accuracy evidence.
A fallback may offer fewer months than the newest snapshot; an unavailable month
must be rejected rather than silently using another month's forecast.
