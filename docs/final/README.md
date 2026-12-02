# HomePulse final presentation

Ghaida Aljuhani · MIT 1.125 · Documentation updated December 2, 2026

- [Watch the final project video on YouTube (5:07)](https://www.youtube.com/watch?v=qIKdxZ_m0xw)
- [PowerPoint with speaker notes](HomePulse_Deliverable_3_Final.pptx)
- [Slides-only PDF](HomePulse_Deliverable_3_Final.pdf)
- [Timed script and demo cues](HomePulse_Final_5_Minute_Script.txt)
- [Narration only for Google Vids](HomePulse_Google_Vids_Narration.txt)
- [Owner’s Google Vids working video — currently private](https://docs.google.com/videos/d/1aq-23Ld7-bhldFLY1AtbsLngm-fU-iVIBPQoPTloxsI/edit)
- [Working app](https://homepulse-energy-planner.aljuhanighaida.chatgpt.site/)

**Published video duration: 5:07.4 (about 5:07), including the app demo.** There are 13 scenes.
The linked text scripts were revised on December 2 to add a scope clarification
in scene 10: the small historical billing study does not establish accuracy for
every apartment's monthly bill. That added sentence is not in the published video;
the revised scripts have not been recorded or retimed. Times below refer to the
unchanged published recording. The PowerPoint/PDF remain visual companions with
one slide per scene; the PowerPoint speaker notes retain the earlier 5:20 edit.
The moving avatars and app recording are in Google Vids, not embedded in these files.

**Final submission video:** [Watch the uploaded final recording on YouTube](https://www.youtube.com/watch?v=qIKdxZ_m0xw).
Use this link for the final project. The private Google Vids editor is retained as
an authoring reference; the separately labeled midpoint recording is an earlier deliverable.

| Video time (rounded) | Scene / companion slide |
|---|---|
| 0:00.0–0:15.1 | 1. Ghaida introduces HomePulse |
| 0:15.1–0:25.7 | 2. Meet Maya |
| 0:25.7–0:54.1 | 3. Why HomePulse? |
| 0:54.1–1:13.4 | 4. What improved since midpoint |
| 1:13.4–1:34.6 | 5. Two data sources |
| 1:34.6–2:05.9 | 6. Implemented architecture |
| 2:05.9–2:37.8 | 7. Three code decisions |
| 2:37.8–2:57.8 | 8. Inside the repository |
| 2:57.8–3:23.9 | 9. Forecast method choice |
| 3:23.9–4:04.9 | 10. Household evaluation |
| 4:04.4–4:38.0 | 11. Maya compares two apartments |
| 4:37.5–4:57.6 | 12. Refresh and public API |
| 4:57.6–5:07.4 | 13. Closing decision |

The scene spans overlap by 0.5 seconds at the dissolves into and out of scene 11;
they should not be added together as separate durations.

## Story and demo

Ghaida introduces herself and the project first. Maya is a **fictional renter**,
portrayed by a built-in AI avatar in scenes 2, 11 and 13; she is not a real user or
participant in a usability study. The narration contains approximately 690 words (hyphenated terms counted as one).

The app segment occupies **4:04.4–4:38.0**, approximately 34 seconds, already included
in the total. Show Massachusetts / December 2026 / a building with 5+ apartments.
Home A is 1,000 sq ft: approximately 429 kWh, using 149 Northeast survey homes.
Home B is 1,800 sq ft: approximately 519 kWh, using 91 U.S. survey homes.
The approximately 91 kWh difference is calculated before rounding. Inspect the
support trail and download the comparison. Do not add another minute after this clip.
The values are planning scenarios, not observed bills or guaranteed savings.

The revised demo uses real app captures with short crossfades and a visible
**choose a home → compare homes → save results** guide. Maya stays in a reserved
corner. This is an edited walkthrough, not a continuous live screen recording.
Her demo narration is aligned at 0.75x playback speed, with a final held frame.
A one-second tail before the demo and 0.5-second dissolves separate the scenes.
The evaluation lead-in introduces those three steps, and the closing now focuses
on Maya comparing apartments and saving results. Repetitive spoken disclaimers
were removed; calculation labels and the full evaluation evidence remain accurate.

## Consistency and evidence

Slide 6 follows the current README architecture: checked source data, seasonal
forecasts and weighted profiles, validated JSON releases, shared calculation,
browser and public API, with saved fallback data. Slide 8 shows the real repository.
Slide 9 reports why the seasonal method is selected rather than XGBoost.
Slide 10 gives annual household MAE by type and the separate, scoped Raleigh
billing-period comparison. All underlying metrics remain in the reports.

- [Final quality checks](../final-quality-checks-20261201.md)
- [State method comparison and follow-up](../../reports/state-forecast-evaluation-20261129/report.md)
- [Annual household reconstruction](../../reports/annual-household-evaluation-20261129/report.md)
- [Raleigh billing-period study](../../reports/raleigh-billing-evaluation-20261129/report.md)
- [Implemented architecture](../architecture.md)

The video focuses on measured comparisons and the working implementation.
The linked reports preserve the evaluation methods and scope. For interpreting
household outputs and data-refresh status, see the
[scope and data notes](../../README.md#6-scope-and-data-notes).
