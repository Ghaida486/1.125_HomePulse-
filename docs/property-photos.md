# Photo-assisted home selection — December 1, 2026

## Workflow

1. Choose a state and month, then upload a JPG, PNG or WebP exterior photo (up to 10 MiB).
2. When the service is configured, the browser resizes it to at most 1,400 pixels and sends a JPEG without copying original EXIF metadata.
3. The same-origin server endpoint calls OpenAI and validates a structured category response.
4. Confirm the suggested type to update the estimate. For apartments, confirm the building’s unit band separately. Unclear photos remain manual.
5. Enter the floor area of your own home or apartment. Compare this home carries its photo to Home A; Home B has a separate image.

## Architecture

```mermaid
flowchart LR
  U[Exterior photo upload] --> B[Browser resize and metadata removal]
  B --> S[Server: POST /api/home-type]
  S --> O[OpenAI Responses API: structured category]
  O --> V[Server validates allowed category]
  V --> C[Visitor confirms type / apartment unit band]
  C --> E[Existing HomePulse planning calculation]
```

The photograph does not train the energy model or supply an electricity target. Only the confirmed home-type field changes; state, month and unit size remain user inputs. A type suggestion is not a certified property classification. No classification accuracy score has been established.

## Secrets and privacy

- `OPENAI_API_KEY` lives in ignored `.env.local` locally (mode 600); production requires the hosting service’s secret settings and a redeployment.
- No key is embedded in browser JavaScript, source control, images or the Sites manifest. Never create a `VITE_`/`NEXT_PUBLIC_` variant.
- The UI discloses that recognition sends the resized image to OpenAI. Avoid uploading photos you do not have permission to use.
- HomePulse does not persist photos or log provider payloads. Previews clear on reload; exported JSON excludes them. The printable comparison includes visible thumbnails.
- Requests specify `store: false`. Provider retention/abuse-monitoring policies still apply; do not claim zero retention by the provider.

## Bounded service

`lib/home-type-recognition.mjs` accepts only same-origin JSON uploads, validates MIME/base64 and image signatures, caps decoded images at 2 MiB, rejects arbitrary URLs and extra prompt fields, sets a 25-second upstream timeout and 200-token output limit, and normalizes model output to fixed categories. Invalid/provider/refusal responses never silently choose a home type.

A per-isolate limiter allows at most six requests per client and sixty total per hour. It is best-effort: Worker restarts, multiple isolates or spoofed non-browser callers can evade it. Origin checks are not authentication. Provider project limits and monitoring remain necessary for broader public use; no hard global spending cap is claimed.

## Verification and current status

- 19 new automated checks pass: categories, confirmation before selection, apartment unit-band clarification, unknown-photo handling, malformed and oversized input, cross-origin rejection, rate limiting, safe provider errors, and removal.
- Existing data/API checks pass, including 3,366 Python parity cases, 408 unsupported groups, 22 public API tests and four household-evidence tests.
- A local browser upload displayed its photo and left the existing estimate and manual controls usable when recognition failed.
- The live OpenAI smoke test reached the service but returned a credit-exhaustion error. This is **not** a successful real classification or a classification-accuracy evaluation.
- Hosted secret configuration is pending. The deployed form reports recognition as not connected until a server key is configured. Local `.env.local` does not automatically configure production.

## Files

- `web-app-20261116/public/home-photo.js`: upload, preview, request, confirmation and error UI.
- `web-app-20261116/lib/home-type-recognition.mjs`: provider request, constraints and safe results.
- `web-app-20261116/app/api/home-type/route.ts`: server-only Cloudflare/Vinext route.
- `web-app-20261116/tests/home-type-recognition.test.mjs`: server checks with mocked provider results.
- `web-app-20261116/tests/home-photo.test.mjs`: confirmation and apartment-choice behavior.

## Setup

1. Configure `OPENAI_API_KEY` in ignored `.env.local` for development; never paste it into a README or commit it.
2. For public deployment, add that name as a secret in the hosting environment and redeploy the saved source.
3. Ensure API billing has available credit and configure project usage limits.
4. Run `pnpm test`, build and perform a real exterior-photo smoke test. Keep manual correction available.

Documentation: [OpenAI image input](https://developers.openai.com/api/docs/guides/images-vision), [structured outputs](https://developers.openai.com/api/docs/guides/structured-outputs), and [provider data controls](https://platform.openai.com/docs/guides/your-data).
