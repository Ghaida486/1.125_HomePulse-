> **December 1 feedback review:** [request-by-request response](final-feedback-response.md),
> [current readiness](final-readiness.md), and [updated implemented architecture](architecture.md).
> Monthly household reliability is still unestablished; prospective-user testing was omitted.
> The current app uses visual home-type selection without photo upload.

> **Customer interface update:** [illustrated home selection and comparison flow](customer-experience-20261130.md).

> **November 30 audit:** [code/app audit](final-audit-20261130.md) and [reproduce the household evidence](reproduce-household-evidence.md).
> **November 29 update:** see the [final feedback response](final-feedback-response.md),
> [current annual and state evaluation](../reports/final-evaluation-20261129/report.md),
> [refresh workflow](data-refresh.md), and [user test kit](usability-test.md).
> Historical reports below describe earlier releases. The public default is now seasonal.

# HomePulse supporting documentation

The [project README](../README.md) is the main explanation of completed work,
technologies, architecture, code, demo, risks and next steps.

| Document | Purpose |
|---|---|
| [Final quality checks](final-quality-checks-20261201.md) | Clean clone, fresh dependencies, software checks, real browser downloads, slide/PDF review and video access status |
| [Final presentation and five-minute recording guide](final/README.md) | Editable PowerPoint with notes, slides-only PDF and timed script; current text scripts match the 13-scene, 5:07.4 Google Vids edit with its approximately 34-second demo; PPTX notes retain the earlier edit |
| [Midpoint presentation and video script](midpoint/video-script.md) | Deck and notes aligned with the 4:57 recording; slide 11 risks and slide 12 final-project plan |
| [Visual app walkthrough](../README.md#5-demo--what-currently-works) | Dated midpoint screenshots and a link to the current December walkthrough, with explanations of the inputs, estimate, forecast chart and calculation |
| [Code walkthrough](code-walkthrough.md) | Forecast feature safeguards, survey matching, browser contracts and their challenge tests |
| [System architecture](architecture.md) | Offline model development, SQLite storage, export and public/local app execution |
| [Data sources and cleaning](data-and-cleaning.md) | Variables, cleaning checks, exclusions, units, survey weights and source hashes |
| [Model evaluation](evaluation.md) | XGBoost graph, baseline comparisons, test periods, subgroup errors and household limitations |
| [External monthly household check](monthly-household-validation.md) | Strict calendar-month protocol and templates; separate completed Raleigh billing-period case study with remaining limits |
| [Raleigh billing-period protocol](raleigh-billing-evaluation.md) | Fixed methods, matched home details, bill-date alignment and eligibility chosen before scoring |
| [Course alignment](course-alignment.md) | Relevant lecture concepts demonstrated by the implementation and remaining priorities |
| [Installation and reproduction](setup.md) | Run the public app, rebuild data/models and execute checks |
| [Final response to instructor feedback](final-feedback-response.md) | Current evidence for each project review requirement, unresolved monthly reliability and omitted user study |
| [Historical midpoint feedback response](feedback-response-20261114.md) | November 14 baseline, leakage, tuning, weights and uncertainty work |
| [Household validation protocol](household-validation-plan-20261114.md) | Preserved design required to reproduce the historical household investigation |
| [Fresh-build evidence, November 14](setup-verification-20261114.md) | Historical verification of installation and full model/data rebuilding |
| [Selected file manifest](github-upload-files.txt) | Exact files prepared for the implementation repository |

## Data and reference documents

- [Included U.S. electricity-sales data](../data/README.md): original EIA Excel
  workbook, cleaned 10,200-row residential sales CSV and source manifest.
- [RECS 2020 codebook](references/recs2020_codebook_v7.xlsx): unchanged reference
  copy used to interpret household categories, response codes, annual KWH and weights.
- [Official RECS microdata page](https://www.eia.gov/consumption/residential/data/2020/index.php?view=microdata).
- [EIA microdata weighting guide](https://www.eia.gov/consumption/residential/data/2020/pdf/microdata-guide.pdf).

The project uses final survey weights for profile means. It does not claim to
implement the guide's full replicate-weight uncertainty procedure.

## Current final demonstration

- [Final-readiness audit](final-readiness.md): each instructor request, evidence and remaining gates.

- [One renter’s decision: click-by-click demo](final-demo.md).
- [State evaluation: model choice, all-state errors and a new September check](../reports/state-forecast-evaluation-20261129/report.md).
- [Live workbook refresh provenance](../reports/state-forecast-evaluation-20261129/refresh-receipt.json).
- [Prepared user-test instructions](usability-test.md); no prospective-user study was conducted, and it is omitted from final scope at the project owner's request.

## Evaluation evidence

- [External household bills: results and graphs](../reports/raleigh-billing-evaluation-20261129/report.md): 27 Raleigh attached homes, 135 bills, HomePulse MAE 265.7 kWh versus baseline 451.4 kWh; conditional historical case study, not national monthly validation.
- [Monthly household source review](../reports/monthly-source-review-20261129/report.md): inspected candidates, missing-data audit and a link to the completed billing-period evaluation.
- [Annual household evaluation](../reports/annual-household-evaluation-20261129/report.md): independent reconstruction, apartment error distribution, named baselines and all home types.
- [State forecast report](../reports/monthly/accuracy-check-20261114/accuracy-review.md)
- [Overall XGBoost graph](../reports/monthly/overall-xgboost-predicted-vs-actual.png)
- [Household historical report](../reports/household-validation-20261115/household-validation-report.md)
- [Apartment input experiment](../reports/apartment-inputs-20261116/apartment-input-report.md)

The current final presentation and five-minute recording guide are under `docs/final/`.
The midpoint presentation and recording guide remain archived under `docs/midpoint/`.
Older recording drafts, the course handout and duplicate figure formats are excluded.

- [Public HomePulse API](public-api.md): endpoints, input contract, examples, fallback and verification.

- [Heating fuel and monthly calculation experiment](../reports/heating-monthly-20261129/report.md): four fixed variants, all cases retained, development retest only; no production method change.
