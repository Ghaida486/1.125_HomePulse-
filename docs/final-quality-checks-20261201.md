# Final quality checks — December 1, 2026

This review used a **new clone of the GitHub repository**, starting at
`bec3c4456b037d68b3dcb4b03a50c32e4cf10462`, with fresh dependencies. It checks the
working software, documentation and final presentation. It does not change the
forecasting method, household calculation, published snapshot or accuracy results.
Timestamps after midnight UTC still fall on December 1 in America/New_York.

## Executed software checks

| Check | Observed result |
|---|---|
| Python setup | Python 3.12.16; new isolated environment; locked dependencies and editable package installed; `pip check` passed |
| Full Python suite | **91 passed, 15 skipped**; skips require optional historical raw data, trained models or generated SQLite stores |
| Website setup | Node 24.22.3 / pnpm 11.25.0; fresh frozen-lockfile install and local setup succeeded |
| JavaScript contracts | **3,366** supported Python/JavaScript scenarios, **408** unsupported groups and **24** corrupt payload cases checked |
| Browser model behavior | Independent comparison profiles, invalid-input suppression, report consistency and missing/corrupt snapshot fallback checks passed |
| API tests | **22 passed**; includes GET/POST parity, validation, unsupported cases, request limits, fallback and unavailable-data response |
| Household evidence display | **4 tests passed** for complete evidence, rejected corrupt evidence and unavailable evidence behavior |
| Repository and evidence | 321 manifest files, 339 local documentation links, 153 saved forecasts and all 135 original household bills checked; saved metrics unchanged |
| Production build | `pnpm build` succeeded |
| Local HTTP | **11 checks passed** against the freshly built website/API |
| Published HTTP | **11 checks passed** against the public HomePulse site; estimate matched the local calculation |
| Temporary workbook refresh | Included September source: **10,251** observations validated, **153** forecasts produced, **3,366** parity cases checked; release files left unchanged |

The source for the refresh test was the included November 29 workbook, not a new
EIA download. Its SHA-256 is
`ac60d38ab6d0ab28093b123e11a696f3f62ecb8d68d3adcba000f797ef6a3ed6`.
Authenticated live EIA API retrieval is not claimed. The HomePulse public API is a
separate working endpoint.

### Clean-checkout test fixes

Two split/imputation unit tests now use an explicit synthetic fixture instead of
requiring an ignored local household database. Six historical Streamlit/database
checks now explain their missing artifact prerequisite and skip when that artifact
is absent. Existing artifact-dependent tests account for the other skips. None of
the skips is counted as a pass; no predictive-accuracy test is replaced by a
synthetic accuracy score. [Setup and reproduction instructions](setup.md) explain
how to rebuild the historical data and models.

## Actual browser checks

The clean local website was opened in a browser. The demonstration inputs were:

- Massachusetts, December 2026, apartment in a building with 5+ apartments.
- Home A: 1,000 sq ft → **429 kWh**, supported by **149 Northeast** survey homes.
- Home B: 1,800 sq ft → **519 kWh**, supported by **91 U.S.** survey homes.
- The difference rounds to **91 kWh**, calculated from unrounded values.

“Compare this home” carried the first profile into the comparison. Both the
single-home and two-home **JSON downloads were saved and parsed**. They contained
the displayed values, source date, calculation and support trail. The single-home
raw value was 428.8151970507402 kWh, matching the public HTTP result.

![Verified two-apartment comparison](images/demo/08-final-comparison.png)

The native print dialog was not verified in this run: the browser-control action
timed out. The download route was verified; the final video uses that route.
These checks are an engineering walkthrough, not prospective-user feedback.

## Presentation, PDF and video — initial verification snapshot

**Later video revision:** the Google Vids editor was subsequently verified at
**5:07.4**, with a shorter, smoother demo and revised narration in scenes 10, 11
and 13. The current [timing and text scripts](final/README.md) supersede the video
timing below. The following checks and machine-readable receipt describe the
earlier 5:20.1 revision; they have not been rewritten as new test results.
The PPTX/PDF binaries and their earlier speaker notes were not regenerated in
this README/script update. App code and measured results are unchanged.

- The deck and script now contain **13 slides/scenes**, matching the final story:
  Ghaida's introduction, fictional renter Maya, problem, progress, data,
  architecture, code, GitHub, state evaluation, household evaluation, demo,
  refresh/API and conclusion.
- Speaker notes are present on all 13 slides. The narration contains **691 spoken
  words**. Slides and script describe the approximately **46-second** demo in scene
  11, from **4:02.6 to 4:48.1**; it is already included in the video.
- The Google Vids editor showed **Saved to Drive** and **5:20.1** total. The household
  slide contains the scoped Raleigh MAE comparison, with annual and monthly tasks
  kept separate. The static deck's three missing technology logos were repaired
  with embedded PNGs.
- The PPTX passed package, native chart/workbook, font and geometry validation.
  Its two native charts and five native tables remain editable. The table-fit
  warning on slide 4 was visually reviewed; the table text is visible without
  clipping. All 13 slide renders and all PDF pages were visually reviewed.
- The PDF is slides-only. Moving avatars and the app recording remain in Google
  Vids rather than being embedded in the PPTX/PDF. Maya is explicitly fictional.

**Delivery update — December 2, 2026:** The finished recording is available as the
[final project video (5:07)](https://www.youtube.com/watch?v=qIKdxZ_m0xw).
The [midpoint video](https://www.youtube.com/watch?v=nplYGP2KTqo) remains separately
labeled. The final YouTube page was checked and shows an unlisted video with a
5:07 duration. Google Vids is the private editing copy, not the submission link.

The initial verification pass documented above did not re-listen to the complete
soundtrack, certify name pronunciation, or inspect a newly exported final MP4.
Its original duration was the editor's displayed duration at that time.

## Rubric coverage and evidence limits

| Rubric dimension | Concrete evidence in this submission |
|---|---|
| Scope and sophistication | State forecasting, weighted household matching and comparison, with a justified simpler production method |
| Design and technical quality | Offline preparation separated from delivery; shared browser/API calculation; validated release and fallback workflow |
| Functionality and reliability | Fresh installation/build, automated checks, public HTTP tests and inspected browser downloads |
| User experience | Illustrated home choices, clickable map, two-home comparison, visible survey support and exports |
| Documentation and reproducibility | README, architecture, source provenance, locked dependencies, setup commands, reports and dated verification |
| Presentation | 13-scene story linking a renter's decision to the data, code, evidence and demonstration |
| Effort and craftsmanship | Documented experiments, method choice, review of errors, code fixes and consistent final artifacts |

These are evidence mappings, not a grade prediction. The measured household
limitations remain material: the annual diagnostic is historical; the Raleigh
study covers 27 attached homes and 135 bills; nationwide monthly accuracy and
calibrated monthly intervals are unestablished. The complete reports retain all
metrics, including negative household R². No prospective-user study was conducted.

[Final materials and timing](final/README.md) · [Instructor feedback response](final-feedback-response.md)

[Machine-readable receipt](../reports/final-quality-checks-20261201/verification.json) · [Python test output](../reports/final-quality-checks-20261201/python-tests.log) · [Web test output](../reports/final-quality-checks-20261201/web-tests.log)
