# HomePulse website and public API

The public planner and versioned JSON API share `public/model.js`. A Cloudflare
Worker, built with Vinext/Vite, handles API requests; HTML/CSS/JavaScript and Plotly
provide the existing browser planner. Python/SQLite preparation remains offline.

[Open the planner](https://homepulse-energy-planner.aljuhanighaida.chatgpt.site/)
· [API playground](https://homepulse-energy-planner.aljuhanighaida.chatgpt.site/developers)
· [OpenAPI contract](https://homepulse-energy-planner.aljuhanighaida.chatgpt.site/api/openapi.json)

## Run locally

Use Node.js 22.13+ and pnpm 11.25.0. From this directory:

```sh
pnpm install --frozen-lockfile
pnpm setup:local
pnpm test
pnpm build
pnpm start
```

Open `http://127.0.0.1:8787/` and `/developers.html`. In another terminal run
`pnpm test:http -- http://127.0.0.1:8787` (or `node scripts/verify-http.mjs http://127.0.0.1:8787`).
The setup command creates an ignored, credential-free local hosting config and never
replaces an existing config. `dist/` is generated build output. `public/` is source.
For a planner-only static preview, use `python3 -m http.server 8767 --directory public`;
that static server does not implement API routes.

## API contract

- `GET /api/v1/options`: supported states, saved months, home types and size bands.
- `GET` or `POST /api/v1/estimate`: state, month, home_type, area_sqft → monthly kWh,
  comparison support, calculation, data provenance and limitations.
- `GET /api/v1/health`: validated active/fallback availability, not data freshness.
- `GET /api/openapi.json`: machine-readable OpenAPI 3.1 specification.

No HomePulse API key is required. CORS allows browser applications to read responses.
POST JSON is limited to 4 KB. Invalid input/unsupported survey profiles return 422;
unavailable active and fallback snapshots return 503. Both GET and POST are read-only.
The API application does not persist request profiles. Hosting access logs may contain
request metadata; do not send personal identifiers or bills. This academic prototype
has no uptime guarantee or application-level per-client quota. Handle 429/5xx with
bounded backoff. The EIA API credential belongs only to the separate offline refresh.

## Calculation and evidence

State forecast MWh × 1,000 ÷ assumed residential accounts × RECS home-profile factor.
The selected seasonal baseline averages same-month state sales from the previous
three years. RECS factors use weighted annual home-type/size groups with state →
region → national fallback, minimum 50 records and effective count 30.

The bundled snapshot is dated November 29, 2026; EIA observations end September 2026,
and saved estimate months are October–December 2026. API requests do not retrieve
fresh EIA data or retrain models. Updating and redeploying a checked snapshot updates
both API and planner. Invalid active data falls back to the previous valid snapshot;
the response identifies which source was used. No raw survey records are exposed.

The API reproduces the existing **planning estimate**, not a newly validated household
prediction. Annual RECS factors are assumed to apply monthly. Monthly household error
and prediction ranges remain unestablished; `prediction_interval` is null. The high
state R² does not validate one home's estimate. XGBoost is an offline comparator;
the seasonal baseline performed better in the historical state comparison.

## Implementation guide

- `public/index.html`, `styles.css`, `app.js`: planner, map and outlook.
- `public/model.js`: shared validated calculation used in browser and Worker.
- `public/compare.js`, `household-check.js`: two-home comparison, fallback and annual evidence.
- `public/developers.*`: interactive API examples and documentation.
- `public/openapi.json`: versioned request/response schema.
- `lib/public-api.mjs`: validation, calculation response, errors, CORS and fallback.
- `lib/api-runtime.ts`: bundle and validate the two saved snapshots once per Worker isolate.
- `app/api/[...path]/route.ts`: HTTP route adapter; `app/route.ts` serves the planner.
- `worker/`, `scripts/vite/`, `scripts/run-framework.mjs`: hosting/build adapter.
- `tests/api.test.mjs`: 22 API tests including parity, invalid input and fallback.
- `scripts/verify*.mjs`: Python/browser parity, corrupt payloads and live HTTP checks.
- `scripts/export_snapshot.py`: historical SQLite exporter; requires a new empty `--output-dir`. Current releases use the validated refresh.
- `evidence/model-results.json`: historical state evaluation, excluded from public assets.

The supplied framework adapter retains its Sites build integration. It does not add
an LLM, database service or authentication requirement to estimate requests.

## Refresh and publication

Use the repository's `scripts/refresh_snapshot.py` to validate source data, archive
dated snapshots and promote `public/assets/homepulse-data.json` locally. Its previous
valid data becomes the fallback. Run the JS and API checks, build, then publish the
same source revision and artifact. Runtime source fetch failures never replace the
bundled saved data. EIA live retrieval still requires the owner's personal key.

## Sources

[EIA monthly state electricity data](https://www.eia.gov/electricity/data/state/) and
[RECS 2020](https://www.eia.gov/consumption/residential/data/2020/index.php?view=microdata).
Plotly.js retains its MIT license header. U.S. boundary data are bundled from Plotly.
HomePulse is Ghaida Aljuhani's MIT 1.125 project, not an EIA product.

## Photo-assisted home selection

The Estimate form and both comparison cards accept an exterior photo. The server-only
`POST /api/home-type` route uses OpenAI Responses with `gpt-4.1-mini` and a strict
category schema. A suggestion needs the visitor’s confirmation before changing the
home-type input. Apartment photos require a separate choice of 2–4 or 5+ apartments
in the building. Interiors and unclear photos leave selection manual. Classification
does not infer size, state or electricity use, and does not validate the energy estimate.

`GET /api/home-type` returns only whether the service has a configured key. If it is
not connected, the UI keeps reference-photo uploads and manual type selection usable.
The deployed recognition service needs `OPENAI_API_KEY` configured as a **server
secret** and an API account with available credits. Adding a local file does not
configure production. A real successful classification remains to be verified after
hosted configuration and credit activation; automated tests use mocked provider responses.

For local development, put `OPENAI_API_KEY` in the ignored `.env.local`, protect it
with file permissions `600`, and run `pnpm dev`. Do not prefix it with `VITE_` or
`NEXT_PUBLIC_`. For hosting, configure the same key through the hosting platform’s
secret settings and redeploy. Never upload `.env.local` to GitHub or public assets.

The browser resizes and re-encodes uploads before sending them; HomePulse does not
persist the images. The upstream request uses `store: false`; this does not override
the provider’s abuse-monitoring/data-retention policy. The UI discloses the upload.
The handler rejects cross-origin requests, remote image URLs, oversized images and
invalid image signatures; bounds request time/output; and returns safe errors.
Its 6-per-client / 60-total-per-hour limiter is **per Worker isolate**, so it is a
best-effort abuse control, not a global cost cap. Configure provider project limits
and monitoring before broad use. No photos are included in JSON reports.

Code: `public/home-photo.js`, `lib/home-type-recognition.mjs`,
`app/api/home-type/route.ts`. Tests: `tests/home-type-recognition.test.mjs` and
`tests/home-photo.test.mjs` (19 checks including confirmation, unit-band selection,
unknown results, validation, throttling and failure fallback).
