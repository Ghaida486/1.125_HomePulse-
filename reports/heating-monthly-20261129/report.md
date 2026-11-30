# Heating fuel and monthly calculation: experiment results

**Result: a modest improvement, not a validated accurate household estimator.**
Adding heating fuel and the revised seasonal adjustment reduced average absolute
error from **265.7 to 220.3 kWh per bill (17.1%)**. R² improved from **−0.609 to
−0.311**, but stayed negative. The app and deployed model were not changed.

This is a development retest of the previously examined Raleigh data, completed
November 29, 2026. All four methods were fixed before computing their scores.
The original unfavorable evaluation remains unchanged in
`../raleigh-billing-evaluation-20261129/`.

## Same cases, four methods

27 attached homes in two Raleigh developments; 135 real electricity bills,
January 2–May 30, 2013, with 27–34 days per bill. Each version covered all 135
bills. No homes, periods or outliers were removed. The source describes natural
gas heating in both developments. This is not a test of high-rise apartments.

| Method | MAE (kWh/bill) | RMSE (kWh) | Bias (kWh) | R² | Within ±20% |
|---|---:|---:|---:|---:|---:|
| Current method | 265.7 | 322.5 | +65.2 | -0.609 | 29.6% |
| + Heating fuel | 244.5 | 310.1 | -77.1 | -0.487 | 30.4% |
| + Monthly pattern | 266.1 | 322.7 | +67.9 | -0.610 | 29.6% |
| + Both changes | 220.3 | 291.1 | -124.8 | -0.311 | 37.8% |
| Unadjusted state-account baseline | 451.4 | 528.8 | +390.6 | -3.325 | 21.5% |


MAE is the average absolute miss. RMSE penalizes larger misses. Negative bias
means underprediction. R² = 1 − sum((actual − estimate)²) /
sum((actual − overall actual mean)²), across the 135 bills. A negative value means
squared errors exceed those of the single observed mean on these cases. That
observed mean is an evaluation reference, not a deployable forecast using future
labels. State-forecast R² is not involved in any household score here.

![Four-method comparison](method-comparison.png)

## What changed

1. **Heating fuel:** match type, size band and main fuel in the RECS reference
   households. Raleigh's added input was natural gas, taken from field metadata.
   No previous electricity bills were supplied to the prediction function.
2. **Monthly calculation:** replace the fixed annual profile multiplier with a
   month-dependent ratio. RECS peer groups supply weighted annual electrical
   heating, cooling and other-use shares. Published EIA monthly end-use curves
   distribute those components across months. The state's existing seasonal
   forecast remains the starting point.
3. **Timing:** align monthly predictions with each original bill's exact dates.
   Actual bill kWh is unchanged; no invented monthly labels are created.

The state method remains the three-prior-years seasonal mean, not XGBoost.
This tests the household adjustment where the earlier errors occurred.
Reference end-use amounts are EIA calibrated estimates for other survey homes;
they are not the evaluated home's usage inputs or separately metered components.

Adding fuel alone reduced MAE by 8.0%. Changing the monthly shape alone was
slightly worse (0.2%). The combined method reduced RMSE from 322.5 to 291.1 kWh.
19 of 27 homes had lower average absolute error; 8 had higher error.
Only 37.8% of combined predictions were within ±20% of actual usage, versus 29.6%
before. The combined method underpredicted by 124.8 kWh per bill on average.

## Where it helped—and where it did not

| Billing period | Current MAE | Combined MAE |
|---|---:|---:|
| Jan 2–29 | 343.6 | 145.1 |
| Jan 29–Feb 26 | 269.3 | 140.9 |
| Feb 26–Mar 27 | 177.0 | 160.9 |
| Mar 27–Apr 30 | 235.4 | 300.8 |
| Apr 30–May 30 | 303.2 | 354.0 |


All periods contain the same 27 homes. The improvement is concentrated in the
earlier winter bills. Performance worsens in the final two periods. Consequently,
the overall improvement does not establish a better year-round household method.

![Errors by period](errors-by-period.png)

![Estimated versus actual](actual-versus-estimated.png)

## Survey support and assumptions

- The unchanged minimum is 50 peers and Kish effective n of 30, with state,
  region, then national fallback. Survey weights come from EIA (NWEIGHT).
- Below 1,000 sq ft, the original South group has 84 homes. Only 31 South homes
  also match natural gas, so the fuel variant uses 122 national peers
  (effective n 93.7). This is broader geography, not more local information.
- At 1,000–1,499 sq ft, the original South group has 209 homes; fuel matching
  uses 89 South homes (effective n 69.5). Fuel effects therefore cannot be
  separated from changed peer composition by these four comparisons alone.
- The South heating curve contains a suppressed Q cell. The experiment uses
  the national heating curve instead; it does not invent that regional value.
  South cooling values are complete. A published asterisk for a rounded near-zero
  value is approximated by zero. Calendar adjustment accounts for 2020's leap day.
- The same regional component curves apply to peer and reference groups. Other
  electricity is assumed constant per day, so water-heating and occupancy
  seasonality are not separately modeled. The month-dependent ratio can change
  the final annual sum; it does not guarantee the old annual total is preserved.
- 2020 seasonal patterns applied to 2013 bills do not capture actual 2013 weather.
  The source lacks complete occupancy and per-unit solar histories. This remains
  a conditional retrospective case study, not a forecast available in 2013.

## Verification and decision

Ten focused tests passed, including existing bill-alignment tests, strict input
validation, unchanged predictions when later state records are altered, reference
join integrity, support fallback and component-shape normalization. The control
reproduced the original predictions and scores. Source and prediction hashes
were saved before this run loaded actual labels. 55 production files/database
artifacts remained unchanged. No parameter was fitted to Raleigh bills.

**Recommendation:** keep this as a documented candidate and keep the app
unchanged for now. The result supports further investigation of heating fuel,
but not a claim of accurate individual monthly estimates or a validated interval.
Further confirmation should include different homes, electric-heating cases and
summer observations. The existing 135 bills have now informed development and
cannot serve as a new independent final validation.

## Reproduce and inspect

Code and fixed protocol: `../../experiments/heating-monthly-20261129/`.
Run from the repository root in an environment with pandas, NumPy, openpyxl,
Plotly (existing imports), matplotlib and pytest:

```sh
PYTHONPATH=src python -m pytest experiments/heating-monthly-20261129/test_experiment.py tests/test_billing_evaluation.py -q
PYTHONPATH=src python experiments/heating-monthly-20261129/run_experiment.py --recs /path/to/recs2020_public_v7.csv --out /path/to/new-output-directory
```

The runner refuses to overwrite already scored results. Original source downloads
and earlier Raleigh intake files must be present at the paths specified in code.
The fixture's RECS path follows this workspace's existing data layout; for another
checkout, update the fixture path. `make_report.py` renders this saved report
directory without refitting or changing scores.

Evidence: `metrics.csv`, `bill-comparisons.csv`, `group-errors.csv`,
`survey-support.csv`, `monthly-contributions.csv`, `monthly-shapes.json`,
`inputs-receipt.json`, `prediction-freeze.json`, and `verification.json`.

Sources:
- [DOE Raleigh field study and actual utility bills](https://data.openei.org/submissions/5262)
- [EIA RECS 2020 microdata and codebook](https://www.eia.gov/consumption/residential/data/2020/index.php?view=microdata)
- [EIA monthly electricity end-use tables CE8.2 and CE8.3](https://www.eia.gov/consumption/residential/data/2020/index.php?view=consumption)
