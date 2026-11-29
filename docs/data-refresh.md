# Validated data refresh and fallback

Implemented November 29, 2026. This is a **manual, checked workbook workflow**.
It downloads EIA’s public monthly workbook; it does not call the EIA API, run on a
schedule, or publish a release automatically. The deployed snapshot still contains
observations through August 2026. The local integration check reused the included
workbook; it is not evidence of a newer release.

## Run

After the Python dependencies and Node.js are installed, from the repository root:

```bash
PYTHONPATH=src python scripts/refresh_snapshot.py --workbook data/sources/eia_monthly_state_sales.xlsx
# Or retrieve the official source before validating:
PYTHONPATH=src python scripts/refresh_snapshot.py --download
```

Use `--node /absolute/path/to/node` if Node is not on PATH. The source is
[EIA’s monthly state workbook](https://www.eia.gov/electricity/data/state/xls/861m/HS861M%202010-.xlsx).
No API key is required. A download error leaves the active file untouched.

## Promotion rules

1. Verify residential-sector headings, MWh and account-count units; parse dates/numbers.
2. Require all 50 states plus D.C., positive finite sales and integer account counts,
   unique state/month keys, complete contiguous coverage, and enough lag history.
3. Reject a source older than the active observation cutoff. Build three supported
   months using the prior three same-month observations; hold accounts at target−3 months.
4. Write a candidate SQLite observations/forecast database and aggregate JSON.
   Run SQLite integrity checks and the same JavaScript contract the browser uses.
5. Archive a dated snapshot and SHA-256 manifest under `data/refresh-snapshots/`.
   Keep the previous valid JSON as `homepulse-fallback.json`, then atomically replace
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
