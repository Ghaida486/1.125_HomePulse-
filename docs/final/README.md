# HomePulse final presentation

Ghaida Aljuhani · MIT 1.125 · Updated December 1, 2026

- [PowerPoint with speaker notes](HomePulse_Deliverable_3_Final.pptx)
- [Slides-only PDF](HomePulse_Deliverable_3_Final.pdf)
- [5:25 script and demo clicks](HomePulse_Final_5_Minute_Script.txt)
- [Narration only for Google Vids](HomePulse_Google_Vids_Narration.txt)
- [Working app](https://homepulse-energy-planner.aljuhanighaida.chatgpt.site/)

**Total plan: 5:25 including the app demo, with 5 seconds of buffer below 5:30.**
The slide 10 placeholder marks a **70-second screen recording, 3:40–4:50**.
Record slides and app separately if preferred, then join them at this cue. Speaker
notes contain narration, transitions, source links and what to show. Speaking speed
and clicks vary: rehearse once and check the merged video length.

| Video time | Screen |
|---|---|
| 0:00–0:10 | 1. Introduction |
| 0:10–0:30 | 2. Problem and audience |
| 0:30–0:50 | 3. Since the midpoint |
| 0:50–1:10 | 4. Data |
| 1:10–1:40 | 5. Architecture and technologies |
| 1:40–2:15 | 6. Code decisions |
| 2:15–2:35 | 7. GitHub and README overview |
| 2:35–3:05 | 8. Forecast method choice |
| 3:05–3:40 | 9. Household evidence |
| 3:40–4:50 | 10. Live app demo |
| 4:50–5:15 | 11. Refresh and public API |
| 5:15–5:25 | 12. Conclusion and limits |

## Google Vids and narration

The narration-only file contains spoken text grouped by slide. Copy each paragraph into your recording script or voiceover tool; headings and timing are not spoken. A small avatar can appear on the introduction and closing if available in your account. Keep the architecture, code, charts and live app unobstructed. The slide 10 demo replaces the slide for 70 seconds; it is included in the total duration.

Slide 7 shows the actual repository and explains the README, Python source, website and API folder, tests, reports and setup documentation.

## 70-second app segment

Before recording, open Estimate with Massachusetts and December 2026 selected.
Choose an apartment in a building with 5+ apartments and enter 1,000 sq ft. Reveal
approximately 429 kWh and its regional support trail, then click Compare this home.
Set Home B to the same state and type with 1,800 sq ft; show approximately 519 kWh
and its national support. Open the annual evidence and point to the print/download controls. Avoid opening a print dialog during the timed demo.
The script gives narration and timed click cues. The app uses visual home-type buttons; the removed photo-upload section is absent. Slide 10 includes a current December 1 comparison screenshot. These are snapshot-specific planning
scenarios, not observed bills or guaranteed savings from changing size.

## What changed since the midpoint

Slide 3 separates earlier work from final additions: seasonal forecast selection,
stronger household evidence including real bills, two-home comparison/export, and
validated refresh/fallback plus the public API. The earlier annual diagnostic was
independently reconstructed; it is not described as a new untouched test.

The architecture slide follows the current README: seasonal forecasts and weighted profiles, local validation/promotion, a separate publish step, and a shared calculation used locally in the browser and by the public API.

## Evidence and limits

- [State method comparison and follow-up](../../reports/john-final-review-20261129/report.md)
- [Annual household reconstruction](../../reports/abel-household-review-20261129/report.md)
- [Raleigh billing-period study](../../reports/raleigh-billing-evaluation-20261129/report.md)
- [Implemented architecture](../architecture.md)
- [Final audit](../final-audit-20261130.md)

Monthly household reliability and prediction ranges remain unestablished. The
heating/monthly-shape experiment is not deployed. Authenticated live EIA API retrieval
is not verified; workbook refresh and the public HomePulse API are separate working
capabilities. No prospective-user study was conducted. The final video has not yet
been recorded; the repository's existing YouTube link is the midpoint recording.
