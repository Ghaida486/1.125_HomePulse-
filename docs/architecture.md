# HomePulse implemented architecture

Updated December 1, 2026. The public interface is HTML/CSS/JavaScript; Streamlit
remains a local development prototype. Python prepares forecasts and survey groups
before publication. No model is fitted in the browser. This diagram matches the
[main README](../README.md#implemented-architecture); arrows describe data flow,
while dashed lines distinguish research, an unverified live source route, and shared code.

The current production refresh was verified using an EIA workbook. The EIA API adapter
is implemented and fixture-tested, but an authenticated live retrieval is still pending.
A manual publish step follows a successful local refresh; no scheduled deployment is
implied. The public HomePulse estimate API is a separate, deployed service.

```mermaid
flowchart TD
  subgraph OFFLINE["Offline preparation and evaluation"]
    E["EIA workbook: verified current refresh source"] --> V["pandas: dates, units and monthly coverage"]
    API["EIA API adapter: fixture-tested; live key pending"] -. "alternative source" .-> V
    V --> F["Selected forecast: three-year same-month mean"]
    F --> SQL[("SQLite observations and forecasts")]
    R["RECS 2020 household records"] --> P["Survey-weighted type and size groups"]
    P --> MATCH["Support checks: state, region, then US"]
    SQL --> J["Aggregate JSON candidate"]
    MATCH --> J
    V -. "historical research" .-> EVAL["Seasonal vs XGBoost: overall and per-state errors"]
    R -. "frozen household partitions" .-> HE["Annual household evaluation vs simple baselines"]
  end
  subgraph RELEASE["Checked release"]
    J --> C["Python and JavaScript candidate validation"]
    C -->|"pass"| A["Dated archive and hashes; atomic local promotion"]
    C -->|"fail"| KEEP["Retain last valid saved data"]
    A --> DEPLOY["Separate publish step"]
    DEPLOY --> ASSETS["Published active snapshot and previous fallback"]
  end
  subgraph PUBLIC["Public app and API"]
    ASSETS --> B["Browser: validate snapshot or load fallback"]
    ASSETS --> W["Worker: validate snapshot or load fallback"]
    U["State, month, visual home type, unit floor area"] --> B
    B --> BC["Local home calculation and two-home comparison"]
    EXT["Other apps: GET or POST /api/v1/estimate"] --> W
    W --> WC["Server-side home calculation"]
    SHARED["Shared model.js: state MWh x 1000 / accounts x survey factor"] -. "used in browser" .-> BC
    SHARED -. "used in Worker" .-> WC
    BC --> VIEW["Planning estimates, Plotly charts, support trail and downloads"]
    WC --> RESP["JSON estimate, support, provenance and limits"]
    HE -. "annual error evidence" .-> VIEW
  end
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

The current published snapshot uses **10,251 monthly state observations through
September 2026**, with 153 October–December forecast rows across 50 states and D.C.
The historical research database contains 10,200 observations through August 2026,
153 earlier forecast rows, 17,851 retained household profiles and state-test evidence.
Refresh archives contain observations and forecast tables; aggregate profile summaries
are retained in JSON. SQLite is an offline artifact, not a browser dependency.

State sales are MWh for all residential accounts. Divide by the held account count
and multiply by 1,000 for kWh per account. Multiply that by the weighted household
profile factor for a monthly planning scenario. A residential account is not always
one occupied home. The factor uses annual survey patterns and assumes those relative
differences transfer to a month; that assumption remains unvalidated at household level.

The public JSON includes aggregate counts and factors, not individual RECS records.
Users select a home type with visual buttons and enter their own unit's floor area;
there is no photo upload or image-recognition service. Planner inputs remain in the
browser; downloads are generated locally. API requests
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
It never substitutes zeros or a state score for household evidence. The monthly
real-bill case-study card was removed from the customer interface on December 1;
its results, graphs and reproduction instructions remain in the repository. The
current method's bill-level errors do not establish individual monthly reliability.
The heating-fuel/monthly-shape experiment stays outside the production pipeline.
