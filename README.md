# HomePulse

**Household electricity planning · Final project**  
Ghaida Aljuhani · MIT 1.125: Architecting and Engineering Software Systems  
Updated December 1, 2026

[Open the working app](https://homepulse-energy-planner.aljuhanighaida.chatgpt.site/) · [Installation and reproduction](docs/setup.md) · [Detailed architecture](docs/architecture.md) · [Supporting documents](docs/README.md)

### Project videos

- [Midpoint check-in (4:57)](https://www.youtube.com/watch?v=nplYGP2KTqo)
- [Final project demonstration (5:07)](https://www.youtube.com/watch?v=qIKdxZ_m0xw)

### What improved since the midpoint

| Area | At the midpoint | Final implementation |
|---|---|---|
| Forecast choice | XGBoost prototype; seasonal baseline reported | Seasonal average selected for users, with state errors and a new-month check |
| Household evidence | Initial annual diagnostic and support trail | Independent reconstruction of the annual diagnostic, subgroup errors, and a separate real-bill study |
| Customer workflow | One-home estimate and state-average chart | Two-home comparison, illustrated choices, printable results and JSON download |
| Data and delivery | Saved research snapshot | Validated refresh/fallback workflow and a public API sharing the browser calculation |

**Current release:** state observations through September 2026, with October–December
planning scenarios and a saved-data fallback. Explore the [public API](docs/public-api.md)
or follow the [final app demonstration](docs/final-demo.md).

Measured state and household comparisons are summarized in
[Evaluation and software verification](#d-evaluation-and-software-verification).
The [supporting documentation](docs/README.md) contains the complete evaluation reports.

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
profiles**. Users can compare monthly planning estimates in kWh and inspect the
data, calculation and comparison group behind each result.

## 3. Technology — tools, data and system architecture

### Technologies implemented

| Technology | What it does | Where / when it runs |
|---|---|---|
| **Python** | Runs the data preparation, training, evaluation, database-building and export scripts | On the development machine when preparing a research snapshot |
| **pandas** | Reads and checks the EIA and RECS files; creates past-sales features, size bands and survey comparison groups | In the Python data pipeline |
| **scikit-learn** | Encodes state/month categories, combines preprocessing with XGBoost in one saved pipeline, and calculates mean absolute error and root mean squared error | During model training and evaluation |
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

This calculation applies relative differences from annual RECS 2020 profiles to
the selected month. Residential accounts and occupied homes are different
populations; the output is a **household planning scenario**. See the
[scope and data notes](#6-scope-and-data-notes) for how to interpret it.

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

**State forecasting — the same 1,632 historical test observations:**

**XGBoost state forecasting — predicted versus actual electricity sales**

XGBoost achieved a **pooled test R² of 0.990 (approximately 0.99)** across
**1,632 state-month observations** from **January 2024 through August 2026**,
covering all **50 states and Washington, D.C.** Each point compares recorded EIA
residential electricity sales with the XGBoost prediction for one state and month.
The axes are measured in **million MWh**.

![XGBoost state forecasting: predicted versus actual monthly residential electricity sales; pooled R² 0.990](reports/monthly/overall-xgboost-predicted-vs-actual.png)

*This R² evaluates state-level residential electricity sales. It is not a measure
of an individual home's electricity-estimate accuracy. The pooled score also
reflects differences in state size; the state-by-state errors below provide further context.*

| Metric | XGBoost | Prior three-year same-month mean |
|---|---:|---:|
| MAE, MWh per state-month | 151,477 | 133,306 |
| WAPE | 6.09% | 5.36% |

MAE is the average absolute difference between predicted and recorded use. WAPE is
total absolute error divided by total recorded sales. Lower values are better.
The **seasonal average is selected for the app** because it had lower overall error
and performed better in 48 of the 51 historical state/DC series. Maine, New Mexico
and Oregon favored XGBoost; HomePulse uses the same selected method across states.

![Historical errors by state](reports/final-evaluation-20261129/state-errors.png)

**September follow-up:** unchanged saved forecasts were checked against a newly
available month. Seasonal MAE was **317,248 MWh**, versus **319,997 MWh** for XGBoost;
WAPE was **11.17%** versus **11.26%**. Seasonal performed better in 26 of 51 series.
These results show how performance changes by state and month.
[State results, predicted-versus-recorded graphs and source details](reports/state-forecast-evaluation-20261129/report.md).

**Annual household comparison:** across **3,515 supported evaluation homes**,
HomePulse's MAE was **4,264 kWh/year**, compared with **4,770 kWh/year** for a
regional-median baseline—**10.6% lower average error**. The prespecified improvement
goal was 15%; the report retains all 56 additional homes without sufficient support.
These are historical annual diagnostics using frozen household groups.

![Annual household error by home type](reports/final-evaluation-20261129/household-errors.png)

| Apartment building category | HomePulse annual MAE | Regional-median annual MAE |
|---|---:|---:|
| 2–4 apartments | 3,009 kWh/year | 3,951 kWh/year |
| 5+ apartments | 2,513 kWh/year | 4,216 kWh/year |

The [annual reconstruction](reports/annual-household-evaluation-20261129/report.md)
includes every home type, regional breakdowns, the distribution of errors, survey
weighting and a second baseline. It reproduces the earlier diagnostic from source
data; it is not a new independent test.

**Observed billing-period comparison:** the [Raleigh case study](reports/raleigh-billing-evaluation-20261129/report.md)
matched **135 bills from 27 attached homes** to their home details and exact billing
dates. HomePulse's MAE was **265.7 kWh per bill**, versus **451.4 kWh per bill** for
the unadjusted state-account baseline. This comparison applies to that historical
cohort and those billing periods.

[Complete evaluation report](reports/final-evaluation-20261129/report.md) ·
[Reproduce the household evidence](docs/reproduce-household-evidence.md)

**Software verification:** Python tests cover matching, calculations and refresh
promotion. JavaScript checks cover 3,366 supported Python/browser scenarios, 408
unsupported groups, 24 corrupted payloads, independent comparisons and fallback loading.
See [verification evidence](docs/final-verification.md) for the executed checks.
Software checks establish implementation consistency separately from predictive accuracy.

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

The public API serves the same calculation as the website. The offline EIA data
connection is a separate part of the refresh workflow.

## 6. Scope and data notes

- **Use:** HomePulse supports electricity planning and comparison. Individual monthly
  household accuracy and monthly prediction ranges have not been established;
  annual household results and state forecast results measure different tasks.
- **Data dates:** household profiles come from RECS 2020, while the state snapshot
  contains newer monthly observations. Both dates remain visible with the results.
- **Comparison support:** matching expands from state to region to national groups
  when needed. Profiles without sufficient survey support receive no estimate.
- **Refresh:** the verified workbook workflow checks updates and retains a valid
  fallback. The EIA API adapter is tested with saved HTTP fixtures; authenticated
  live retrieval awaits a personal key. Publication is a separate manual step.

[Evaluation methodology](docs/evaluation.md) · [Refresh workflow](docs/data-refresh.md)

## 7. Final implementation

The completed workflow includes data preparation, seasonal state forecasting,
survey-weighted household profiles, evaluation, two-home comparison, downloadable
results, checked refresh/fallback and the public HomePulse API.

The [final demonstration](docs/final/README.md) follows a renter comparing two
apartments and includes an approximately 34-second app demo within the 5:07 video.
The project videos are linked at the top of this README.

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
connects the implementation evidence to the project review recommendations.
