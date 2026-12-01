# Customer interface update — November 30, 2026

HomePulse now makes the main planning task more visual while retaining the existing forecast and survey calculations.

## What changed

- A clearer introduction explains the U.S. electricity planning use case.
- Five illustrated home choices show detached houses, townhouses, small and large apartment buildings, and manufactured homes. Apartment counts still refer to the building; users enter their own unit’s floor area.
- Example apartment and house buttons let visitors explore without signing up. They preserve the selected state and month.
- The estimate card changes its illustration with the selected home type. The planning limitation remains visible beside the estimate; annual accuracy details and calculation evidence remain accessible.
- **Compare this home** carries the selected state, month, home type and size into Home A. Home B remains independently editable.
- The comparison can be printed using the browser’s print dialog, or downloaded as the existing JSON report. The print layout includes the comparison month, snapshot date, both home profiles, estimates and limitations.
- Responsive layouts, focus indicators, descriptive labels and reduced-motion support are retained.

## What did not change

No model, forecast, survey factor, matching threshold or accuracy result changed in this interface update. The production forecast remains the seasonal-average method. Monthly household estimates remain planning scenarios; the interface redesign does not validate their accuracy. There are no fabricated user reviews or user-study findings.

## Verification

- Existing web checks passed: 3,366 browser/Python parity cases, 408 unsupported cases, 24 corrupt-payload cases, comparison/fallback checks, 22 API tests and four annual-evidence tests.
- Browser checks confirmed that a Massachusetts 900 sq ft apartment estimate (349 kWh for December 2026) transfers unchanged to Home A; the existing Home B stays independent.
- Invalid floor area disables comparison printing and report download without corrupting the other home’s result.
- A mobile-home selection updates the description, illustration and estimate; its profile also transfers correctly.
- Desktop and narrow-screen layouts were inspected. The narrow viewport had no horizontal page overflow.
- The native print dialog is provided by the visitor’s browser; printer-specific output was not tested.

Source: `web-app-20261116/public/` (`index.html`, `styles.css`, `app.js`, `compare.js`, `home-visuals.js`).
