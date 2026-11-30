# Public HomePulse API v1

Updated November 29, 2026. This read-only API lets another website or application
request the same household planning estimate as HomePulse.

[Interactive playground](https://homepulse-energy-planner.aljuhanighaida.chatgpt.site/developers)
· [OpenAPI 3.1](https://homepulse-energy-planner.aljuhanighaida.chatgpt.site/api/openapi.json)
· [Health](https://homepulse-energy-planner.aljuhanighaida.chatgpt.site/api/v1/health)

## Two different APIs

- **HomePulse API (outgoing service):** other apps send home details to HomePulse and
  receive an estimate. Public, no key required, uses bundled validated snapshots.
- **EIA API (incoming data):** the offline Python refresh client retrieves updated
  source observations. This needs the owner's EIA key, which is never sent to clients.
  Live EIA retrieval remains pending key configuration; fixture tests are not live evidence.

## Endpoints

| Method and path | Purpose |
|---|---|
| `GET /api/v1/options` | Supported state codes, saved months, home types and size bands |
| `GET /api/v1/estimate` | Four query parameters → estimate and evidence |
| `POST /api/v1/estimate` | Same four inputs as JSON; no profile is saved |
| `GET /api/v1/health` | Active/fallback snapshot availability, not a freshness guarantee |
| `GET /api/openapi.json` | Machine-readable contract |

Base URL: `https://homepulse-energy-planner.aljuhanighaida.chatgpt.site`.
CORS allows other browser origins, without cookies or credentials. API version is 1.0.0.

## Inputs

| Field | Meaning |
|---|---|
| `state` | Uppercase state code, or DC; read `/options` |
| `month` | A saved forecast month; presently 2026-09, 2026-10 or 2026-11 |
| `home_type` | 1 mobile; 2 detached; 3 attached/townhouse; 4 apartment building with 2–4 units; 5 apartment building with 5+ units |
| `area_sqft` | Number between 200 and 15,000 for the individual unit, not the building |

All four are required. Extra fields, repeated query parameters, invalid types and
unsupported profiles are rejected. POST numbers must be JSON numbers, not strings.
Do not send names, addresses, utility account numbers or bills.

## Try it

```bash
curl 'https://homepulse-energy-planner.aljuhanighaida.chatgpt.site/api/v1/estimate?state=MA&month=2026-11&home_type=5&area_sqft=1000'
```

```javascript
const response = await fetch(
  'https://homepulse-energy-planner.aljuhanighaida.chatgpt.site/api/v1/estimate',
  {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({state:'MA', month:'2026-11', home_type:5, area_sqft:1000})
  }
);
const result = await response.json();
if (!response.ok) throw new Error(result.error.message);
console.log(result.estimate.monthly_kwh, result.support, result.provenance);
```

```python
import json
from urllib.request import urlopen
url = ('https://homepulse-energy-planner.aljuhanighaida.chatgpt.site'
       '/api/v1/estimate?state=MA&month=2026-11&home_type=5&area_sqft=1000')
with urlopen(url, timeout=20) as response:
    result = json.load(response)
print(result['estimate']['rounded_monthly_kwh'])
```

This saved example gives **338 kWh/month**, with 149 Northeast survey homes. The
response includes the full precision value and a rounded display value. Always read
`/options` before offering a future month; unsupported months do not silently extrapolate.

## Reading responses

- `estimate`: monthly and state-account kWh, `purpose: planning_estimate`,
  `prediction_interval: null`.
- `support`: type, size band, geography, raw/effective survey count and matching attempts.
- `calculation`: state MWh × 1,000 ÷ accounts × weighted annual RECS profile factor.
- `provenance`: source/snapshot dates, method, cutoff, checksum and active/fallback label.
- `limitations`: preserve these explanations in downstream user interfaces.
- `request_id`: matches the `X-Request-Id` header for troubleshooting.

A state score does not validate a home's monthly estimate. Annual 2020 survey factors
are assumed to apply across months. Monthly household accuracy and uncertainty ranges
remain unestablished; the API does not change that. Exact floor area selects a band,
not a continuously varying consumption curve.

## Errors and reliability

Errors have an `error` object with `code`, `message`, optional `details`, and a request ID.

| Status | Meaning |
|---|---|
| 400 | Malformed UTF-8 JSON |
| 404 / 405 | Unknown API route / unsupported method |
| 413 / 415 | Body over 4 KB / wrong content type |
| 422 | Invalid field, unavailable month or insufficient survey support |
| 503 | Neither active nor fallback data passes validation |
| 500 | Unexpected internal failure; no internal details disclosed |

Snapshot validation occurs once per Worker isolate. A failed active snapshot uses the
previous valid fallback and returns `snapshot_source: fallback`; health becomes
`degraded`. If both fail, no estimate is generated. Health `ok` means data is available,
not current or statistically validated. Updating data requires a checked build and
publication. No on-demand EIA requests or training occur.

The API application does not persist submitted profiles; platform request logs may
contain metadata. It is a public academic prototype with no uptime commitment or
application-level per-client quota. Clients should use timeouts and bounded backoff
for temporary 429/5xx responses. Do not put sensitive information in requests.

## Local setup and verification

From the repository root, with Node 22.13+ and pnpm 11.25.0:

```bash
cd web-app-20261116
pnpm install --frozen-lockfile
pnpm setup:local
pnpm test
pnpm build
pnpm start
```

Open `http://127.0.0.1:8787/developers.html`. In a second terminal from the same directory:

```bash
node scripts/verify-http.mjs http://127.0.0.1:8787
```

The ignored local hosting configuration contains no credentials or hosted project ID.
The public server uses the same source as the browser. `public/` replaces the former
static `dist/` source directory; `dist/` now contains generated build output.

The 22 API tests check GET/POST parity, all state/type/size combinations, invalid
requests, CORS, payload limits and both fallback outcomes. Existing checks cover 3,366
Python/browser estimate cases, 408 unsupported groups and 24 corrupt payloads. The
11 HTTP smoke checks exercise actual routing, GET, POST, preflight, errors, health,
schema and static pages. These are software checks, not predictive-accuracy results.
