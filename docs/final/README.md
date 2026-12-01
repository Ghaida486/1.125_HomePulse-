# HomePulse final presentation

Ghaida Aljuhani · MIT 1.125 · Prepared November 30, 2026

- [PowerPoint with speaker notes](HomePulse_Deliverable_3_Final.pptx)
- [Slides-only PDF](HomePulse_Deliverable_3_Final.pdf)
- [Five-minute script and demo clicks](HomePulse_Final_5_Minute_Script.txt)
- [Working app](https://homepulse-energy-planner.aljuhanighaida.chatgpt.site/)

**Total plan: 5:00 including the app demo, not five minutes plus a demo.**
The slide 9 placeholder marks a **60-second screen recording, 3:20–4:20**.
Record slides and app separately if preferred, then join them at this cue. Speaker
notes contain narration, transitions, source links and what to show. Speaking speed
and clicks vary: rehearse once and check the merged video length.

| Video time | Screen |
|---|---|
| 0:00–0:10 | 1. Introduction |
| 0:10–0:30 | 2. Problem and audience |
| 0:30–0:55 | 3. Since the midpoint |
| 0:55–1:15 | 4. Data |
| 1:15–1:40 | 5. Architecture and technologies |
| 1:40–2:15 | 6. Code decisions |
| 2:15–2:40 | 7. Forecast method choice |
| 2:40–3:20 | 8. Household evidence |
| 3:20–4:20 | 9. Live app demo |
| 4:20–4:45 | 10. Refresh and public API |
| 4:45–5:00 | 11. Conclusion and limits |

## One-minute app segment

Before recording, open Estimate with Massachusetts and December 2026 selected.
Choose an apartment in a building with 5+ apartments and enter 1,000 sq ft. Reveal
approximately 429 kWh and its regional support trail, then click Compare this home.
Set Home B to the same state and type with 1,800 sq ft; show approximately 519 kWh
and its national support. Open the annual evidence and download the comparison.
The script gives exact narration and click cues. These are snapshot-specific planning
scenarios, not observed bills or guaranteed savings from changing size.

## What changed since the midpoint

Slide 3 separates earlier work from final additions: seasonal forecast selection,
stronger household evidence including real bills, two-home comparison/export, and
validated refresh/fallback plus the public API. The earlier annual diagnostic was
independently reconstructed; it is not described as a new untouched test.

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
