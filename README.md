# HomePulse

**Household electricity planning · Final project**  
Ghaida Aljuhani · MIT 1.125: Architecting and Engineering Software Systems  
Updated December 1, 2026

[Open the working app](https://homepulse-energy-planner.aljuhanighaida.chatgpt.site/) · [Installation and reproduction](docs/setup.md) · [Detailed architecture](docs/architecture.md) · [Supporting documents](docs/README.md)

**[Watch the final project video (5:07)](https://www.youtube.com/watch?v=qIKdxZ_m0xw)** — includes the app demonstration.

**Final presentation:** [PowerPoint with speaker notes](docs/final/HomePulse_Deliverable_3_Final.pptx) · [Slides-only PDF](docs/final/HomePulse_Deliverable_3_Final.pdf) · [Timed narration and demo clicks](docs/final/HomePulse_Final_5_Minute_Script.txt) · [Narration only for Google Vids](docs/final/HomePulse_Google_Vids_Narration.txt).
The final Google Vids edit is **5:07.4 total, including the approximately 34-second app demo at 4:04.4–4:38.0**, with 13 scenes. [Watch the final recording on YouTube](https://www.youtube.com/watch?v=qIKdxZ_m0xw). The separate recording below is clearly labeled as the midpoint check-in. [Final quality checks](docs/final-quality-checks-20261201.md) record the clean installation, tests, exports and access check.

**Latest video revision:** the demo now follows **choose → compare → download**, with Maya
in a reserved corner, short screen crossfades and smoother scene transitions. The
linked text scripts contain the current narration; PPTX speaker notes retain the
earlier edit. See the [current scene timing and demo guide](docs/final/README.md).

### What improved since the midpoint

| Area | At the midpoint | Final implementation |
|---|---|---|
| Forecast choice | XGBoost prototype; seasonal baseline reported | Seasonal average selected for users, with state errors and a new-month check |
| Household evidence | Initial annual diagnostic and support trail | Independent reconstruction of the annual diagnostic, subgroup errors, and a separate real-bill study |
| Customer workflow | One-home estimate and state-average chart | Two-home comparison, illustrated choices, printable results and JSON download |
| Data and delivery | Saved research snapshot | Validated refresh/fallback workflow and a public API sharing the browser calculation |

The annual diagnostic already existed at midpoint; the later reconstruction checks it rather than creating a new untouched test. The final work improves the evidence and workflow, while individual monthly household reliability remains unestablished.

**Household evaluation first:** [Abel's annual household review](reports/abel-household-review-20261129/report.md)
reconstructs predictions from source data and frozen household groups. For apartments
in buildings with 2–4 apartments, annual MAE is **3,009 kWh** versus **3,951** for a
regional-median baseline; for buildings with 5+ apartments, it is **2,513** versus
**4,216**. The report shows the larger misses, all home types and unsupported cases.
These are historical annual results, not validated monthly error ranges.

**John's final review:** [method decision, state errors and new-month check](reports/john-final-review-20261129/report.md).
Users receive the seasonal average: it beat XGBoost in 48/51 historical state/DC series.
Unchanged September forecasts were also checked against the newly downloaded observations:
WAPE **11.17% seasonal vs 11.26% XGBoost**, with seasonal winning in 26/51 series.
One new month is useful monitoring evidence, not a household accuracy result.
The app now uses state data through **September 2026**, with October–December scenarios
and the prior snapshot as fallback. [Focused final demo](docs/final-demo.md).

**Monthly household evidence:** the [real-bill case study](reports/raleigh-billing-evaluation-20261129/report.md) tested 135 bills from 27 attached Raleigh homes. The current method had **265.7 kWh/bill MAE** versus **451.4** for the state-account baseline, but **R² −0.609** and substantial individual errors. A [heating/monthly-shape experiment](reports/heating-monthly-20261129/report.md) reduced MAE to **220.3**, with R² still negative; it is research, not the deployed calculation. These exact billing periods are not a nationwide calendar-month validation. [Final audit and remaining gaps](docs/final-audit-20261130.md) · [Reproduce the household evidence](docs/reproduce-household-evidence.md).

**New public API:** [Try a request](https://homepulse-energy-planner.aljuhanighaida.chatgpt.site/developers) · [API documentation](docs/public-api.md). Other apps can request the same estimate, with provenance and survey support; no HomePulse key is required.

### Instructor feedback status

| Request | Current evidence and status |
|---|---|
| Abel: household errors, simple comparison and annual scope | Annual errors by home type/region, named baselines and unsupported-case counts are reported. Annual evidence remains annual. |
| John: justify the method and show state errors | Seasonal average selected for users; XGBoost comparison, all-state errors and a separate new-month check are published. |
| John: comparison and reliable refresh/fallback | Two-home comparison and the workbook refresh/fallback route are implemented and checked. The EIA API adapter is fixture-tested; authenticated live retrieval is pending. |
| Individual monthly household reliability | Real bills were tested, but individual errors remain large. Reliable monthly accuracy and monthly interval coverage are **not established**. |
| Prospective-user feedback | **Not performed; omitted from the final scope at the project owner's request.** The prepared test kit is retained without any claimed participant findings. |

[Full feedback response](docs/final-feedback-response.md) · [Current readiness](docs/final-readiness.md) · [Evaluation and graphs](reports/final-evaluation-20261129/report.md)

The [midpoint README](docs/midpoint/README-at-midpoint.md) and recording remain archived.
Automated checks and demonstration scenarios are software evidence, not user feedback.

**[Watch the midpoint check-in video (4:57)](https://www.youtube.com/watch?v=nplYGP2KTqo)**

**Midpoint recording materials:** [PowerPoint with speaker notes](docs/midpoint/HomePulse_Deliverable_2_Final.pptx),
[slides-only PDF](docs/midpoint/HomePulse_Deliverable_2_Final.pdf) and
[4–5-minute script with live-demo cues](docs/midpoint/video-script.md).
The recorded midpoint video runs **4:57**. The deck and supporting script are
aligned with the recording, including the risks on slide 11 and next steps on slide 12.
Speaker-note timings remain a 4:50 rehearsal guide, not exact video chapter timestamps.

## 1. Introduction — what I built

HomePulse is a working web prototype for **renters and homebuyers across the United
States** who want to explore electricity use before moving into a home. A user
selects a **state, month, home type and floor area** to obtain a monthly electricity
planning estimate and compare it with the forecast average per residential account
in that state.

The implementation connects a Python data and modelling pipeline to an interactive
web interface. It includes data preparation, SQLite storage, state forecasting,
survey-based household comparisons, model evaluation, maps and charts.

## 2. Pitch — the problem and intended users

Someone considering a house or apartment may know its location, type and size but
have no electricity history for that property. HomePulse makes those familiar details
useful for comparing possible homes and exploring seasonal electricity patterns.
Its intended users are U.S. renters, homebuyers and people comparing home
profiles for early planning.

The approach combines **state electricity forecasts** with **historical household
profiles**. The user receives an exploratory estimate in kWh/month. The state forecast
and household adjustment have separate evaluation evidence; individual monthly
household accuracy remains an open part of the project.

## 3. Technology — tools, data and system architecture

### Technologies implemented

| Technology | What it does | Where / when it runs |
|---|---|---|
| **Python** | Runs the data preparation, training, evaluation, database-building and export scripts | On the development machine when preparing a research snapshot |
| **pandas** | Reads and checks the EIA and RECS files; creates past-sales features, size bands and survey comparison groups | In the Python data pipeline |
| **scikit-learn** | Encodes state/month categories, combines preprocessing with XGBoost in one saved pipeline, and calculates R², MAE and RMSE | During model training and evaluation |
| **XGBoost** | Trained and evaluated comparator for monthly state residential sales; the seasonal average is now selected for the public app | Offline research and evaluation |
| **Seasonal average** | Mean of the same month in the previous three years, calculated separately for each state | Offline snapshot build and refresh |
| **SQLite** | Stores prepared observations, saved forecast values, household profiles, evaluation results and build metadata | In the offline pipeline and local prototype; exported to aggregate JSON for the public app |
| **EIA API v2 + Python HTTP client** | Retrieves residential state sales/account counts with pagination, unit checks and bounded retries; saved snapshots survive failures | Offline refresh; implementation tested with HTTP fixtures, live connection pending personal key |
| **HomePulse API v1 · Vinext/Vite + Cloudflare Worker** | Validates HTTP requests, calls the shared calculation, returns JSON with survey support and provenance; uses saved fallback data | Public server; no per-request EIA fetch or model training |
| **JavaScript** | Validates the four user inputs, looks up a saved forecast and profile factor, calculates the home estimate and creates the downloadable JSON report | In the user's browser |
| **Plotly** | Draws the clickable U.S. map, state electricity outlook and state-average/home-profile comparison bars | In the public browser app; also used in the local prototype and evaluation charts |
| **HTML + CSS** | Define the form, navigation, explanatory panels and responsive dark-theme layout | In the public browser app |
| **Streamlit** | Provides the local Python development interface for inspecting estimates and charts | In the local prototype launched with `app.py` |

**Two different stages:** Python and pandas build the selected seasonal forecasts
and survey summaries before publication. Scikit-learn and XGBoost support the offline
comparison and evaluation; XGBoost is not the deployed forecasting method. The
published website uses JavaScript to look up saved values and apply the household
adjustment. The public API reuses the same calculation in its Worker. Streamlit is
the local prototype; HTML, CSS and JavaScript power the shareable website.

### Data used

| Dataset | Data in the project | Purpose |
|---|---|---|
| [EIA monthly state electricity data](https://www.eia.gov/electricity/data/state/) | Frozen study: 10,200 observations through August 2026. Refreshed public snapshot: 10,251 through September 2026. Both cover 50 states plus D.C., residential sales and accounts | Evaluate state forecasts; refresh the current seasonal forecast and average per account |
| [RECS 2020 public microdata](https://www.eia.gov/consumption/residential/data/2020/index.php?view=microdata) | 18,496 surveyed households with home characteristics, annual electricity use and survey weights | Build home-type/size comparison factors and investigate household prediction errors |

**Included data files:** [original EIA Excel workbook](data/sources/eia_monthly_state_sales.xlsx)
and [cleaned residential sales CSV](data/sources/monthly_residential_sales_2010_2026.csv).
The CSV contains all 10,200 historical observations used by the state study. The [November 29 source archive](data/sources/refresh-20261129/manifest.json) preserves the newer workbook/CSV used by the public app. See the
[data guide](data/README.md) for fields, coverage and checksums. The RECS household
CSV is downloaded separately by the supplied source script.

RECS stands for **Residential Energy Consumption Survey**. State electricity sales
mean electricity quantity in **MWh**, not sales revenue. The app converts to **kWh**
for the household scenario. Only the residential sector is used for the state forecast.

### Implemented architecture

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

**Model development happens offline.** The pipeline prepares and evaluates forecasts,
then saves the results in SQLite. An exporter creates the compact aggregate snapshot
used by the public app. The browser looks up a forecast and applies the household
factor when inputs change. Individual survey records and fitted models are not loaded
into the public interface. Technical XGBoost evaluation charts stay in the repository.

**How this evolved from the proposal:** data preparation and SQLite storage remain.
Model training is now an offline comparison step; the deployed seasonal method serves
saved forecasts instead of a fitted XGBoost model. The public interface uses JavaScript
and shares its calculation with the HomePulse API. Streamlit remains the local prototype.

The diagram distinguishes the verified workbook refresh from the fixture-tested EIA
API adapter. Updates are manually triggered; local promotion and website publication
are separate steps. A rejected source or candidate keeps the previous data available.
The browser planner calculates locally; it does not call the public API to estimate.

## 4. Code — what has been implemented

For the important functions, engineering decisions and tests, see the
[code walkthrough](docs/code-walkthrough.md).

### A. Data preparation and validation

The state preparation code confirms the source columns represent **residential sales
in MWh**, converts numeric fields and dates, checks every state/month pair, and verifies
a complete monthly sequence. All **10,200 state observations** are retained. No valid
state observations or outliers were removed, and no missing values required imputation.

For the household profile calculation, 645 identified solar homes are excluded,
leaving **17,851 records**. This documented rule distinguishes purchased electricity
from total household use. Survey weights are retained so households contribute to
comparison means according to their representation in RECS.

Relevant code: [state preparation](experiments/state-forecast-20261113/run_experiment.py)
and [database builder](scripts/build_monthly.py).

### B. Historical features and model training

**Current forecast:** for a state and target month, average sales in that same month
one, two and three years earlier. For November 2026, those are November 2025, 2024
and 2023. The residential account count is held at August 2026. This method is selected
for users because its historical error was lower. The state and month select the
saved forecast; home type and size select the survey factor.

**XGBoost research comparator:** XGBoost predicts the total electricity sold
to **all residential accounts in one state during one month**, measured in MWh.
The pipeline builds its inputs automatically from the EIA historical state data:

| Forecast input | What the model uses it to learn |
|---|---|
| **State** | Differences in electricity-use patterns between states |
| **Target month and year** | Recurring seasonal patterns and changes over time; the code also includes days in the month and cyclic month encodings |
| **Past residential electricity sales** | Sales from 3, 4, 5, 6, 12, 13, 14, 15, 24 and 36 months earlier, expressed relative to the recent 12-month average |
| **Typical recent use** | The recent 12-month average, supplied in logarithmic form |
| **Growth and variability** | Changes in 12-month and three-month averages compared with the corresponding earlier year, plus variation around the recent average |

These historical inputs come from the dataset; users do not enter them. The app's
**state and month** select the saved forecast. **Home type and floor area** are used
later in the household adjustment described in section 4C.

**Historical cutoff:** for a target month, all electricity-use inputs are at least
**three months old**. For example, the November 2026 forecast uses observations
through August 2026. The recent 12-month average ends at that cutoff:

```python
g["recent_mean"] = y.shift(3).rolling(12).mean()
```

Categorical encoding and XGBoost are fitted together in a scikit-learn pipeline.
The selected model learns a log ratio relative to recent annual-average sales;
predictions are converted back to MWh before evaluation. The current app uses the seasonal forecasts instead.

| Stage | Target months | Role |
|---|---|---|
| Training | January 2013–September 2021 | Fit candidate models; earlier observations supply lag history |
| Validation | January 2022–September 2023 | Choose among six prespecified XGBoost settings using mean state WAPE |
| Refit | Through September 2023 | Fit the selected configuration before the historical test |
| Test | January 2024–August 2026 | Compare predictions with actual sales for 1,632 later state-month records |

The target month's actual electricity sales are excluded from prediction inputs.
Saved-model predictions, metrics and cutoff rules are independently checked. The test
uses updated lag histories for each month and revised historical source data; it is
not a single forecast made 32 months in advance.

Relevant code: [training pipeline](experiments/state-forecast-20261113/run_experiment.py)
and [independent verification](experiments/state-forecast-20261113/verify_and_report.py).

### C. Household calculation and app integration

**How does a state forecast become a home estimate?** The app combines the saved
state forecast with a survey-based home-profile factor in four steps:

1. **Look up the state forecast.** Use the selected state and month to retrieve the
   saved seasonal forecast of residential electricity sales in MWh.
2. **Calculate the state average per account.** Multiply by **1,000** to convert MWh
   to kWh, then divide by the assumed number of residential electricity accounts.
   The account count is held at the latest observation allowed by the three-month
   cutoff; it is not separately forecast.
3. **Find a comparable home profile.** Use the selected home type and floor-area
   band to find similar RECS 2020 homes. Calculate their survey-weighted mean annual
   electricity use and divide it by the weighted mean for all retained survey homes
   in the same comparison geography. This produces a unitless adjustment factor.
4. **Apply the factor.** Multiply the forecast monthly state average per account by
   that factor to obtain the monthly household planning estimate in kWh.

The implemented formulas are:

```text
Monthly household scenario (kWh)
  = forecast state residential sales (MWh)
  × 1,000
  ÷ assumed residential account count
  × survey-weighted home-profile factor

Home-profile factor
  = survey-weighted annual mean for the selected home type and size band
  ÷ survey-weighted annual mean for all retained homes in the same geography
```

**Worked example from the current app:** Massachusetts, December 2026, an apartment
in a building with 5+ apartments, and 1,000 sq ft:

| Calculation | Value (rounded) |
|---|---:|
| Forecast state residential sales | 1,768,520 MWh |
| Assumed residential accounts | 2,914,008 |
| State average: forecast × 1,000 ÷ accounts | 606.90 kWh/account for the month |
| RECS home-profile factor | 0.7066 |
| Home estimate: state average × factor | **429 kWh for the month** |

The factor uses **149 Northeast survey homes** in the selected type and size band.
Matching tries the state, then region, then national sample. A comparison needs at
least **50 survey records** and an **effective sample size of 30**; unsupported
profiles receive no estimate. Floor area is grouped into bands, so homes with the
same type, geography and size band receive the same adjustment.

This calculation assumes that relative differences between annual RECS 2020 home
profiles also apply to the selected forecast month. Residential accounts and
occupied homes are different populations. The result is a **household planning
scenario** whose individual monthly accuracy requires separate validation; the
state forecast's R² does not establish that accuracy.

The comparison engine now records the rejected and selected geography attempts,
validates the survey records and caches weighted group summaries. Browser checks
reject inconsistent forecasts, factors or support decisions before displaying an
estimate. See [matching and validation details](docs/code-walkthrough.md).

Relevant code: [survey matcher](src/homepulse/peer_matching.py),
[Python calculation](src/homepulse/monthly.py),
[SQLite-to-web export](web-app-20261116/scripts/export_snapshot.py),
[browser calculation](web-app-20261116/public/model.js)
and [public interface](web-app-20261116/public/app.js).

### D. Evaluation and software verification

**State forecasting — same 1,632 test observations:**

| Metric | XGBoost | Prior three-year same-month mean |
|---|---:|---:|
| MAE, MWh per state-month | 151,477 | 133,306 |
| WAPE | 6.09% | 5.36% |
| Pooled R² (secondary) | 0.9902 | 0.9924 |

R² measures how well predictions explain variation in the actual values. MAE is the
average absolute error; WAPE is total absolute error divided by total actual sales.
The seasonal baseline performs better overall. Pooled R² also reflects differences
in state size; median within-state XGBoost R² is 0.852. All per-state results are kept
in the [state metrics](reports/monthly/test-state-metrics.csv).

**State-by-state evidence:** the seasonal method wins in 48/51 historical series;
Maine, New Mexico and Oregon favour XGBoost. The same method is used for all users.

![Historical errors by state](reports/final-evaluation-20261129/state-errors.png)

**New-month check:** September 2026 was not in that historical test. Saved forecasts,
without retraining, have MAE 317,248 MWh for seasonal versus 319,997 for XGBoost.
Both underpredict substantially; the seasonal method wins in 26/51 series.
[All September state results, source hashes and limitations](reports/john-final-review-20261129/report.md).

![Predicted and actual state electricity sales](reports/monthly/overall-xgboost-predicted-vs-actual.png)

*The graph evaluates state electricity sales. Its score does not measure individual
household accuracy. See the [state evaluation report](reports/monthly/accuracy-check-20261114/accuracy-review.md).*

**Current annual household follow-up:** 3,515 supported evaluation homes, MAE
**4,264 kWh/year** versus **4,770** for a development-only regional median: **10.6%**
improvement. R² is **0.279**. The original 15% improvement criterion was not met;
56 more homes lacked support. Weighted MAE is 4,090 kWh/year. This is a follow-up
on previously explored 2020 observations, not fresh external validation.

![Annual household error by home type](reports/final-evaluation-20261129/household-errors.png)

The [independent annual reconstruction](reports/abel-household-review-20261129/report.md)
also reports median and 90th-percentile absolute errors, signed bias, home-type ×
region results, and a second baseline without the household adjustment. All saved
supported estimates and subgroup MAEs reproduce; no outcomes were trimmed to improve scores.

![State forecast errors for both methods](reports/final-evaluation-20261129/state-errors.png)

The [full report](reports/final-evaluation-20261129/report.md) includes subgroup errors,
calibration coverage and limitations. Annual results do not establish monthly
household accuracy. A seasonal state model does not materially improve the household
error relative to the earlier XGBoost-based household calculation.

**Software verification:** Python tests cover matching, calculations and refresh
promotion. JavaScript checks cover 3,366 supported Python/browser scenarios, 408
unsupported groups, 24 corrupted payloads, independent comparisons and fallback loading.
See [verification evidence](docs/final-verification.md) for the executed checks and limits.

These checks establish implementation consistency separately from predictive accuracy.

## 5. Demo — current guide and historical screenshots

**November 30 interface update:** illustrated home choices, example profiles, a direct “Compare this home” action, and a printable comparison. [Changes and verification](docs/customer-experience-20261130.md). Existing calculations and evidence are unchanged.

**Final demonstration:** follow the [current December walkthrough](docs/final-demo.md)
and [readiness audit](docs/final-readiness.md). Current observations end September;
October–December are available. The images in 5.1–5.6 below are dated midpoint
examples, retained as historical evidence. Their months and numbers are not the
current final-demo instructions.

[Open HomePulse](https://homepulse-energy-planner.aljuhanighaida.chatgpt.site/) to try
the planner. These historical screenshots were captured from the published app on
November 17, 2026. The example uses **Massachusetts, November 2026, a 1,000 sq ft
apartment in a building with 5+ apartments**.

### 5.1 Choose a location and month

![HomePulse location map with Massachusetts selected and November 2026 chosen](docs/images/demo/01-location.jpg)

Click a state on the interactive **Plotly U.S. map**, or select it from the dropdown.
The selected state is highlighted in mint. Choose an available month from
**September–November 2026**. These choices load the corresponding saved state forecast
and update the estimate and charts. The screenshot shows Massachusetts and November.

### 5.2 Describe the home and check its comparison group

![Apartment type and 1,000 square foot input alongside the supporting survey group](docs/images/demo/02-home-details.jpg)

Choose a home type and enter the floor area of the **individual home or apartment**,
then click **Update my estimate**. “5+ apartments” means the number of apartments in
the building, not bedrooms; 1,000 sq ft refers to this apartment alone. The support
panel shows **149 comparable Northeast survey homes**. A regional group is used
because the matching Massachusetts sample is too small. Survey weights are applied
when calculating the comparison factor.

### 5.3 Read the estimate and compare it with the state average

![Monthly apartment estimate of 338 kWh compared with the state account average of 479 kWh](docs/images/demo/03-estimate.jpg)

This example produces approximately **338 kWh for the selected month**, compared
with **479 kWh per residential account** in the state. The Plotly bars show the
forecast state average in blue and the adjusted home profile in mint—about **29%
below** the state average. Both values are estimates. The household result is a
planning scenario based on a state forecast and historical survey profiles; it is
not a measured bill or a validated prediction for this individual apartment.

### 5.4 Explore the state's electricity outlook

![Massachusetts residential electricity outlook with recorded sales and a labeled forecast boundary](docs/images/demo/04-electricity-outlook.jpg)

The blue line shows **recorded monthly residential electricity sales** for the whole
state. The mint dashed line shows the saved **September–November 2026 forecasts**.
August connects to September with a dashed segment, and **Forecast begins** marks
the first forecast month. Hover over the Plotly chart to inspect monthly values.
The vertical axis is **MWh for all residential accounts in the state**, whereas the
home estimate above is **kWh for one home profile**.

### 5.5 Understand the calculation and save the result

![HomePulse How it works page explaining the location, home profile and household scenario formula](docs/images/demo/05-how-it-works.jpg)

The **How it works** page explains the three user steps and the calculation:
state forecast × 1,000 ÷ residential accounts × home-profile factor. It also provides
data-source links and explains the research snapshot and comparison rules. Return
to **Estimate** and choose **Download this estimate** to save a JSON report containing
the selected profile, calculation results, snapshot date and source links. Planner
entries stay in the browser. API playground requests are sent to the HomePulse server; the application does not persist them.

### 5.6 Inspect the calculation and geographic fallback

![Calculation and matching evidence in the November 18 local preview](docs/images/demo/06-calculation-evidence.png)

Expand **See the calculation & matching evidence** below the estimate. Four steps
show the state forecast, the account average, the survey factor and the final kWh.
The decision table explains why Massachusetts' **17 matching homes** fail the support
rules and the **149 Northeast homes** are used instead. Its effective count also
checks whether a few large survey weights dominate the sample. The download includes
this decision trail and the database checksum. This image was captured from the
tested local November 18 update; the earlier walkthrough images show the November 17 release.

To run the same prepared interface locally:

```bash
python3 -m http.server 8767 --directory web-app-20261116/public
```

Open `http://127.0.0.1:8767/`. This serves the planner only, without API routes. The prepared web snapshot does not require an ML package
installation. For the website plus API, follow the Node setup in [API documentation](docs/public-api.md). Full build and verification commands are in [setup instructions](docs/setup.md).

### 5.7 Compare two homes

Open **Compare two homes**. Each card has its own state, home type and unit floor area;
the month is shared. For **December 2026** in the current snapshot, Massachusetts apartments in
5+ unit buildings at 1,000 and 1,800 sq ft give roughly **429 and 519 kWh/month**.
The approximately 91 kWh difference (calculated before rounding) compares planning
scenarios, not guaranteed savings. The screenshot below was captured from the clean
local build on December 1, using the same checked snapshot as the public app. Each card
shows its support geography; the larger profile expands to national survey support.
Open annual accuracy evidence and download both profiles with their assumptions.

![Final two-apartment comparison with December results and support trails](docs/images/demo/08-final-comparison.png)

### Visual home-type selection

Choose an illustrated button for a detached house, townhouse, apartment or
manufactured/mobile home. The apartment options distinguish buildings containing
**2–4** and **5+ apartments**; enter the floor area of your own unit. The selected
type updates the illustration and planning estimate. **Compare this home** carries
the state, month, home type and size into Home A, and both comparison cards retain
their home-type selectors and illustrations. Photo uploads and automatic image
recognition have been removed from the app.

### 5.8 Use the public API from another application

Open the [API playground](https://homepulse-energy-planner.aljuhanighaida.chatgpt.site/developers),
choose a profile and click **Send request**. The response includes monthly kWh,
comparison-group support, the calculation and data dates. GET and POST use the same
`public/model.js` calculation as the planner. Unsupported months or weak survey support
return a structured error, not a made-up estimate. See the [API guide](docs/public-api.md)
for curl, Python and JavaScript examples, OpenAPI, errors and the local server setup.

This API exposes the existing planning calculation; it does not establish new monthly
household accuracy. The offline EIA API adapter refreshes source data separately.

## 6. Risks and evidence limits

- **Household monthly accuracy:** RECS labels are annual. The separate Raleigh study
  supplies actual billing-period evidence, with substantial errors; it does not
  establish nationwide monthly accuracy. Annual MAE is not monthly error, and a
  state forecast score does not validate one home's result.
- **Changing data and behavior:** the household factors come from 2020; source releases
  are delayed. Monthly state refreshes do not update the household survey.
- **Weak comparison support:** some profiles require broader geography; unsupported
  cases receive no estimate. Counts alone are not proof of accuracy.

The [refresh workflow](docs/data-refresh.md) accepts EIA API v2 or workbook inputs,
validates candidates before local promotion and preserves the last valid snapshot.
The API client is implemented and tested with HTTP fixtures; live verification awaits
a personal key. Automatic scheduling/publication and monthly household intervals are not implemented.

## 7. Final status and evidence limits

**Implemented:** state data preparation and forecasting, weighted household profiles,
annual evaluation, the Raleigh billing-period study, two-home comparison, checked
refresh/fallback, and the public HomePulse estimate API. The [final materials](docs/final/README.md)
connect those changes to a renter's decision and include an approximately 34-second app demo within the 5:07.4 video.

**What the evidence does and does not establish:**

- The seasonal method has lower historical state error overall. Its small advantage
  in the new September check is one-month monitoring evidence, not proof for every state.
- Annual household errors are reported by type and region against named baselines.
  The independent reconstruction uses frozen historical groups; it is not a new
  untouched validation sample.
- The completed [Raleigh case study](reports/raleigh-billing-evaluation-20261129/report.md)
  contains 135 bills from 27 homes. It improves on the state-account comparison in
  average absolute error, but individual misses remain substantial. Exact bill
  periods and a narrow local sample do not establish nationwide calendar-month
  reliability or a validated monthly prediction interval.
- A live workbook refresh and saved-data fallback were verified. The EIA API adapter
  is implemented and fixture-tested, but authenticated live EIA retrieval awaits a
  personal key. Automatic scheduling/publication is not implemented. This is
  separate from the working public HomePulse API.
- No prospective-user study was conducted; it was omitted from the final scope at
  the project owner's request. No participant findings are claimed.

**Final video handoff:** the [synchronized script](docs/final/HomePulse_Final_5_Minute_Script.txt)
matches 13 scenes and the 5:07.4 Google Vids edit. Scene 11 contains the app demo
from approximately 4:04.4 to 4:38.0. [Watch the final submission video](https://www.youtube.com/watch?v=qIKdxZ_m0xw).
The earlier YouTube recording remains separately labeled as the midpoint check-in.

Further development would test untouched state periods and broader monthly household
observations, including uncertainty and weak-support cases. These are future validation
opportunities, not completed results or prerequisites claimed to be finished.

## Repository guide

| Location | Contents |
|---|---|
| `README.md` | Project purpose, completed work, technology, code, demo, results and next steps |
| `data/` | Original EIA state workbook, cleaned residential sales CSV and provenance |
| `docs/` | Final and midpoint presentations, architecture, data/cleaning, evaluation, setup, feedback and RECS codebook |
| `scripts/` | Source download, SQLite build, chart generation and repository checks |
| `src/homepulse/` | Python calculation, data utilities and Streamlit prototype |
| `experiments/` | Selected state, household and apartment investigations |
| `reports/` | Evaluation graphs, metrics, test predictions and audit evidence |
| `tests/` | Python tests for implementation behavior |
| `web-app-20261116/` | Public web app, aggregate snapshot and browser/Python checks |

The [file manifest](docs/github-upload-files.txt) lists the selected repository contents.
The complete [architecture description](docs/architecture.md) explains storage,
execution paths, units and model artifacts. [Final instructor feedback response](docs/final-feedback-response.md)
connect the implementation evidence to Abel and John's suggestions.
