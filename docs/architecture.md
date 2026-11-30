# HomePulse implemented architecture

Updated November 29, 2026. The public interface is HTML/CSS/JavaScript; Streamlit
remains a local development prototype. Python prepares forecasts and survey groups
before publication. No model is fitted in the browser.

```mermaid
flowchart TD
  API[EIA API v2: residential sales and accounts] --> CLIENT[Python client: pagination, units, bounded retries]
  CLIENT --> V[pandas: dates, units, complete coverage]
  E[EIA workbook: retained source option] --> V
  CLIENT -->|request fails| KEEP[Keep last valid saved snapshot]
  V --> EXP[Offline chronological evaluation: seasonal baseline and XGBoost]
  EXP --> REPORT[Repository: overall and per-state errors]
  V --> F[Chosen method: prior three-year same-month mean]
  F --> SQL[(SQLite observations and forecasts)]
  R[RECS 2020 household records] --> P[Weighted type and size groups; support thresholds]
  P --> MATCH[State → region → US matching evidence]
  MATCH --> J[Aggregate JSON candidate]
  SQL --> J
  J --> C[Python + JavaScript validation]
  C --> ARCH[Timestamped snapshot and hash manifest]
  ARCH --> A[Active snapshot + previous valid fallback]
  A --> B[Browser validates active; falls back if necessary]
  A --> W[Worker validates active; falls back if necessary]
  EXT[Other apps: GET or POST /api/v1/estimate] --> W
  W --> CALC
  CALC --> JSON[API response: estimate, support, provenance and limitations]
  U[State, month, home type, unit floor area] --> UI[Estimate or Compare two homes]
  B --> UI
  UI --> CALC[State MWh × 1000 ÷ accounts × survey factor]
  CALC --> VIEW[Monthly planning scenarios, Plotly charts, support trail, download]
  HE[Annual held-out household diagnostic] --> AE[Annual error evidence by home type]
  AE --> VIEW
```

## Method selection and execution boundaries

The seasonal mean is the November 29 default because it has lower MAE on the already
inspected historical state test. XGBoost remains a trained, evaluated comparator in
`experiments/state-forecast-20261113/`, not the default public estimate. Selecting the
baseline after reviewing the test is a deployment decision; the reported scores are
historical comparison evidence, not a new independent confirmation.

- `src/homepulse/refresh.py`: source validation, dated lag lookups, snapshot creation,
  immutable archive and atomic local promotion. Forecasts use same-month sales at
  lags 12, 24 and 36; account count comes from target−3 months.
- `src/homepulse/eia_api.py`: narrow EIA API v2 client; explicit residential/state
  filters, paginated retrieval, units, bounded retries and safe errors. Live retrieval
  awaits a configured personal key; HTTP fixtures verify the implementation.
- `scripts/refresh_snapshot.py`: API or workbook → validated candidate. Saved data
  remains available on failure; public deployment is a separate step.
- `scripts/configure_eia_key.py`: hidden local credential setup; no browser/GitHub key.
- `src/homepulse/peer_matching.py`: validated records, weighted groups, minimum 50
  records and effective sample size 30, cached decision trail.
- `web-app-20261116/scripts/export_snapshot.py`: historical database → isolated schema-3 aggregate
  JSON and reference fixtures. The exporter selects the seasonal column from the
  database; XGBoost evaluation data remain in repository evidence.
- `public/model.js`: strict snapshot/input checks and household calculation.
- `public/household-check.js`: validated fallback loading and annual error evidence.
- `public/compare.js`: independent Home A/B profiles, common month, linked bars and JSON
  comparison report. A missing/invalid estimate suppresses the difference and download.
- `public/app.js`: map, form, outlook, provenance, navigation and integration.
- `scripts/evaluate_final.py`: the annual follow-up using frozen development-derived
  profile factors, calibration/evaluation IDs, baseline and support rules.

## Data and units

The historical app database contains 10,200 monthly state records (2010-01 to 2026-08),
153 forecast rows, 17,851 retained household profiles and state-test evidence. Fresh
refresh archives contain observations and forecast tables; the aggregate profile
summaries are retained in JSON. SQLite is an offline artifact, not a browser dependency.

State sales are MWh for all residential accounts. Divide by the held account count
and multiply by 1,000 for kWh per account. Multiply that by the weighted household
profile factor for a monthly planning scenario. A residential account is not always
one occupied home. The factor uses annual survey patterns and assumes those relative
differences transfer to a month; that assumption remains unvalidated at household level.

The public JSON includes aggregate counts and factors, not individual RECS records.
Planner inputs remain in the browser; downloads are generated locally. API requests
(including the developer playground) send the four fields to the public Worker; the
application does not persist profiles. Hosting request logs may contain metadata. The shared month
updates both comparison homes; each home's location, type and size remain independent.

## Validation and uncertainty

[The annual evaluation](../reports/final-evaluation-20261129/report.md) keeps
calibration separate from evaluation and reports errors by home type, region and
fallback geography. It uses development-only factors; the production snapshot uses
all retained survey records. Annual error evidence is displayed separately from the
monthly result. No annual error or interval is divided by twelve and presented as a
validated monthly range. Two-home differences also have no validated savings interval.

The public method and date are visible; invalid snapshots and unsupported profiles
fail without invented estimates. [Refresh details](data-refresh.md) describe exactly
what remains available when a source or candidate fails.

## Public HomePulse API

Other applications send HTTP GET or POST requests to `/api/v1/estimate`. The route
adapter calls `lib/public-api.mjs`, which validates four fields and uses the exact
same `public/model.js` function as the website. Both use the bundled aggregate data;
the Worker validates active/fallback snapshots once when its isolate starts.

Responses contain monthly kWh, support geography/counts, calculation and provenance.
No raw household rows or EIA credential are published. Unsupported input or weak
support returns 422; loss of both snapshots returns 503. CORS permits browser clients,
POST bodies are bounded at 4 KB, and unexpected errors hide implementation details.
No database writes, external EIA fetches, model training or request-profile storage
occur in the estimate route. App-level per-client quotas are not implemented.

`public/` is now the canonical browser source directory; `dist/` is generated Worker
and static build output. Vinext/Vite supplies routing and Cloudflare Worker packaging.
The Sites build adapter is retained. The [API guide](public-api.md) documents usage,
verification and the distinction between the HomePulse API and the EIA source API.

## Supporting evidence availability

The annual evaluation file is independent of the validated forecast snapshot. If
that evidence file is missing, malformed, or lacks a matched baseline, the website
continues using its checked snapshot and displays an evidence-unavailable notice.
It never substitutes zeros or a state score for household evidence. The published
monthly case-study summary is generated and checked against saved bill-level
results by `scripts/check_household_evidence.py`; it does not change the estimator.
The heating-fuel/monthly-shape experiment stays outside the production pipeline.
