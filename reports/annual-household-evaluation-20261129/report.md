# Annual household evaluation — independently checked

November 29, 2026.

**Question:** How far can HomePulse's estimate miss for an apartment like mine?

We checked annual estimates against RECS 2020 annual household electricity (KWH). The earlier results reproduce from the original sources and frozen split IDs. This adds error-distribution evidence; it does not retrain the model, improve its score or claim a new independent test.

![Annual household errors](household-error-evidence.png)

## Apartment results

These are U.S.-wide results by building category, not a Massachusetts-specific accuracy guarantee. The category counts apartments in the building, not bedrooms in the home. All numbers below are **annual kWh**.

| Apartment building | Evaluated homes | HomePulse average miss | Regional median average miss | Lower MAE | Median miss | 90th-percentile miss |
|---|---:|---:|---:|---:|---:|---:|
| 2–4 apartments | 179 | 3,009 | 3,951 | 23.8% | 2,357 | 6,279 |
| 5+ apartments | 480 | 2,513 | 4,216 | 40.4% | 2,008 | 4,915 |

**How to explain this:** For apartments in buildings with five or more apartments, the average annual miss was about 2,513 kWh. Half of the sample had absolute errors below about 2,008 kWh; the empirical 90th-percentile error was about 4,915 kWh, so roughly one in ten had a larger miss. A 40.4% lower average error than the regional baseline does not mean 40.4% accuracy. These error percentiles describe this historical sample; they are not a prediction interval for a new home.

## What was tested, step by step

1. Read the original 18,496 RECS records. Retain the same 17,851 eligible homes after excluding 645 known solar homes; state electricity sales and solar self-generation measure different things. No homes were removed for large prediction errors.
2. Reuse the frozen household groups: 10,710 development, 3,570 calibration and 3,571 evaluation homes. Check that every ID is unique and the groups do not overlap.
3. Rebuild type/size factors and the regional-median baseline using development homes only. Both the numerator and denominator of each weighted factor exclude calibration/evaluation homes.
4. Reconstruct twelve 2020 state/account estimates. Each month's sales estimate uses the same month in the preceding three years; account counts come from three months before that target month. Sum the twelve estimates and multiply by the household factor.
5. Pass only home characteristics to the prediction function. Join actual annual KWH afterward. Independently compare every reconstructed factor, supported prediction and baseline with the saved evidence.
6. Score all 3,515 supported evaluation homes. Account separately for 56 unsupported cases. Report errors by home type, region and fallback geography, including home-type × region breakdowns in the CSV.

The historical procedure uses 2020 development households, so it is a retrospective household diagnostic, not an as-issued forecast made before 2020. The records have already been explored. Production survey profiles use all retained records; diagnostic profiles use development records only. The video's 17 Massachusetts → 149 Northeast support example should not be confused with evaluation sample counts.

## Baselines and success criterion

The primary baseline assigns every evaluated home the median annual KWH of development homes in its Census region. A second baseline uses the same annual state/account estimate without the home-type/size adjustment. Both were named in the original protocol. Every comparison uses the same supported evaluation homes.

| Method | Average absolute error, kWh/year |
|---|---:|
| HomePulse seasonal + household factor | 4,264 |
| Regional median baseline | 4,770 |
| State account average, without household factor | 4,703 |

Overall MAE improved by **10.6%** versus the regional median. The original **15% improvement target was not met**. The adjustment also beats the unadjusted state/account average overall. Better apartment subgroup results do not change the overall success criterion.

## All home types

| Home type | Supported / total | HomePulse MAE | Regional median MAE | State-account MAE | Signed bias |
|---|---:|---:|---:|---:|---:|
| Mobile home | 178 / 191 | 4,076 | 4,049 | 3,939 | +1,478 |
| Detached house | 2,347 / 2,347 | 4,822 | 5,104 | 4,909 | +280 |
| Attached house | 331 / 343 | 3,624 | 4,031 | 4,177 | -628 |
| Apartment: building with 2–4 apartments | 179 / 201 | 3,009 | 3,951 | 4,251 | -564 |
| Apartment: building with 5+ apartments | 480 / 489 | 2,513 | 4,216 | 4,510 | -253 |

MAE is the mean absolute difference between estimated and reference annual use. Positive bias means overestimation on average; negative means underestimation. Mobile homes do not outperform either simple baseline. No subgroup is suppressed because its result is worse.

## Weights, uncertainty and monthly limits

EIA supplies NWEIGHT; HomePulse uses it for profile means. Primary MAE treats each evaluated home equally. Survey-weighted MAE is 4,090 kWh/year and is a sensitivity check, not an official population estimate. Survey-design replicate-weight variance is not implemented.

The separate 3,524-home supported calibration sample gives a nominal 80% annual residual band of approximately ±6,435 kWh (lower endpoint clipped at zero). It covers 80.0% of supported evaluation outcomes overall. Coverage varies by home type and region; see the original evaluation report. This broad marginal band is not a guarantee for a particular apartment.

**What remains uncertain:** individual monthly household accuracy and monthly prediction intervals. We cannot divide annual error by twelve to validate a month. Annual errors can cancel when months are summed. State totals do not reveal individual apartment bills. Actual matched monthly household observations are required for that check. RECS annual KWH itself includes EIA estimation/imputation, and 2020 behavior may differ from current behavior.

## Evaluation findings

- Household evaluation first: audited the existing method before adding features.
- Show household errors alongside a simple comparison: all five home types and both named baselines are reported.
- Help a renter understand the miss: added apartment medians, larger-error percentiles and bias, plus type × region tables.
- Keep annual checks annual: every score is annual; monthly reliability remains an explicit open question.
- Preserve leakage safeguards: prediction rejects a target column; tests change held-out outcomes and later state records and verify predictions remain unchanged.

## Reproduce and inspect

First reproduce the [frozen household experiment](../../experiments/household-validation-20261115/README.md) and [seasonal follow-up](../final-evaluation-20261129/report.md). Install the chart extra with `python -m pip install '.[charts]'`, then:

```sh
PYTHONPATH=src python scripts/audit_annual_households.py \
  --recs data/raw/recs2020_public_v7.csv \
  --household-results experiments/household-validation-20261115/results
PYTHONPATH=src python -m pytest -q tests/test_annual_audit.py
```

- [Audit results and source hashes](audit.json)
- [Full error distribution by type, region, type × region and fallback](annual-error-distribution.csv)
- [Supported and unsupported counts](support-accounting.csv)
- [Reconstruction code](../../scripts/audit_annual_households.py)
- [Challenge tests](../../tests/test_annual_audit.py)

All exported evidence is aggregate. No new model was selected using these results.
