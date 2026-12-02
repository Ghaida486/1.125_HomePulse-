# State forecast evaluation and final demonstration

November 29, 2026

## 1. Which method do users receive?

**Use the prior three-year same-month average for every state.** It has lower overall error than XGBoost in the frozen January 2024–August 2026 comparison: MAE **133,306 vs 151,477 MWh**, WAPE **5.36% vs 6.09%**. It wins on MAE in **48 of 51** state/DC series. Maine, New Mexico and Oregon favour XGBoost in that period. We do not switch methods state by state after inspecting those results.

The decision was made after examining that historical test, so that comparison alone is not independent confirmation of the selection. R² pooled across states includes differences in their size. The principal results are error in MWh, percentage error and all state breakdowns.

![Historical errors in every state](../final-evaluation-20261129/state-errors.png)

[All historical state errors and household results](../final-evaluation-20261129/report.md)

## 2. Additional check using the newly available September observations

The official EIA workbook was downloaded on November 29 and now contains September 2026. We scored the **unchanged September forecasts already saved in the repository**, with no refitting, tuning, state exclusions or replacement of the original results. The download and forecast-file hashes are retained. The target month was absent from the original through-August source.

| Method | September MAE (MWh/state) | WAPE | Mean signed error (MWh) |
|---|---:|---:|---:|
| Seasonal average | 317,248 | 11.17% | -311,051 |
| XGBoost | 319,997 | 11.26% | -306,931 |

The seasonal method has lower absolute error in **26 of 51** series; XGBoost wins in 25. Both mostly underpredict this month. September error is higher than the longer historical comparison. Seasonal remains the uniform default, but this is **only one new target month**, not proof of consistent future superiority. The 51 states are not 51 independent time periods. No per-state R² is computed from a single observation. Source revisions can also affect comparisons with an older download.

![September state errors](september-state-errors.png)

[Exact state errors](september-state-errors.csv) · [Machine-readable scores and hashes](september-review.json)

## 3. Household evidence, uncertainty and weak support

The public estimate is still a **monthly planning scenario**. Its annual RECS type/size factor is applied to a monthly state/account forecast; that does not supply a validated monthly household error or prediction interval.

The annual diagnostic is visible by home type. Apartments in buildings with 5+ units have annual MAE **2,513 kWh**, median absolute error **2,008 kWh**, and 90th-percentile absolute error **4,915 kWh** in the supported historical evaluation group. The regional-median baseline MAE is **4,216 kWh/year**. These nationwide annual results do not establish accuracy for one Massachusetts renter or one month. The 90th-percentile error is descriptive, not a monthly prediction range.

The [annual audit](../annual-household-evaluation-20261129/report.md) retains all 3,571 evaluation homes in its accounting: 3,515 supported and 56 unsupported. State, region and national matching require at least 50 records and 30 effective observations. A wider group provides more survey support, not a measured confidence level. Unsupported profiles withhold both the estimate and the comparison difference.

**Monthly validation is still open.** The [freeze/score protocol](../../docs/monthly-household-validation.md) requires observed unit-level monthly bills, matched characteristics and separate calibration/evaluation households or buildings. It compares with an unadjusted state/account baseline, reports errors by type/geography/support and checks interval coverage. NEEA's RBSA is a candidate requiring access and meter-scope confirmation; no records or monthly accuracy results are claimed. Do not divide annual errors by twelve.

## 4. Reliable refresh and fallback

A real workbook download validated **10,251 state-month observations** from January 2010 through September 2026. It creates **153 seasonal forecasts for October–December 2026**. The RECS profile table is unchanged. The previous through-August public snapshot is retained as the fallback. The refresh builds a temporary SQLite/JSON candidate, checks both contracts, archives hashes and promotes only after checks pass.

[Refresh receipt](refresh-receipt.json) · [New source manifest](../../data/sources/refresh-20261129/manifest.json) · [Workflow and commands](../../docs/data-refresh.md)

This verifies the **workbook refresh route**. The EIA API adapter remains fixture-tested pending a personal EIA key and a successful authenticated request. Refresh is manually triggered; it is not scheduled. A bundled fallback handles a missing or corrupt data asset, not a complete hosting outage. Monthly household accuracy is not established by refreshing state data.

## 5. One renter's decision in the final demo

Use [the focused demonstration](../../docs/final-demo.md): compare two Massachusetts apartments for the same month, inspect the survey fallback and exact calculation, open annual error evidence, and explain the seasonal-method choice. Treat the displayed difference as a planning scenario, not guaranteed savings.

The [prospective-user study](../../docs/usability-test.md) is ready, with a [blank results sheet](../../docs/usability-results.csv). **Zero participants have been tested.** Actual users must complete the tasks before reporting findings. Automated checks and rehearsals are not a user study.

## Reproduce the new-month comparison

```bash
PYTHONPATH=src python scripts/review_saved_state_forecasts.py \
  --forecasts reports/monthly/state-forecasts.csv \
  --observations data/sources/refresh-20261129/monthly_residential_sales_2010_2026.csv \
  --snapshot web-app-20261116/public/assets/homepulse-data.json \
  --month 2026-09 --out reports/state-forecast-evaluation-20261129
python scripts/make_state_review.py
```

The chart renderer requires the optional `charts` dependencies. Evaluation does not retrain any model or rewrite saved predictions.

## September: all states and D.C.

| State/DC | Actual MWh | Seasonal absolute error MWh | XGBoost absolute error MWh | Lower error |
|---|---:|---:|---:|---|
| AK | 145,006 | 2,466 | 2,454 | XGBoost |
| AL | 3,464,772 | 530,423 | 531,652 | Seasonal average |
| AR | 2,220,924 | 481,909 | 488,424 | Seasonal average |
| AZ | 4,404,217 | 251,437 | 181,839 | XGBoost |
| CA | 9,041,182 | 496,520 | 494,655 | XGBoost |
| CO | 1,857,778 | 138,067 | 143,813 | Seasonal average |
| CT | 955,504 | 6,964 | 16,427 | Seasonal average |
| DC | 209,206 | 7,107 | 3,000 | XGBoost |
| DE | 491,776 | 55,002 | 56,707 | Seasonal average |
| FL | 14,071,159 | 456,685 | 536,498 | Seasonal average |
| GA | 6,343,272 | 1,029,627 | 1,018,562 | XGBoost |
| HI | 249,624 | 9,678 | 8,502 | XGBoost |
| IA | 1,265,926 | 138,525 | 140,822 | Seasonal average |
| ID | 652,540 | 8,126 | 30,577 | Seasonal average |
| IL | 4,781,712 | 1,161,839 | 1,133,917 | XGBoost |
| IN | 3,134,159 | 482,035 | 475,923 | XGBoost |
| KS | 1,571,314 | 338,077 | 332,778 | XGBoost |
| KY | 2,570,221 | 501,767 | 498,165 | XGBoost |
| LA | 3,627,024 | 353,996 | 359,559 | Seasonal average |
| MA | 1,815,839 | 169,001 | 163,296 | XGBoost |
| MD | 2,182,070 | 123,586 | 151,219 | Seasonal average |
| ME | 347,235 | 34,636 | 35,644 | Seasonal average |
| MI | 2,672,913 | 110,477 | 128,839 | Seasonal average |
| MN | 1,824,872 | 76,850 | 65,547 | XGBoost |
| MO | 3,636,590 | 731,237 | 724,536 | XGBoost |
| MS | 2,160,787 | 285,001 | 306,263 | Seasonal average |
| MT | 393,208 | 6,003 | 4,029 | XGBoost |
| NC | 5,958,298 | 1,059,224 | 1,089,224 | Seasonal average |
| ND | 324,061 | 3,883 | 11,088 | Seasonal average |
| NE | 908,041 | 73,649 | 70,177 | XGBoost |
| NH | 372,373 | 17,334 | 15,810 | XGBoost |
| NJ | 2,453,503 | 127,842 | 88,246 | XGBoost |
| NM | 709,605 | 76,275 | 73,854 | XGBoost |
| NV | 1,452,162 | 109,748 | 133,142 | Seasonal average |
| NY | 4,607,382 | 226,611 | 262,497 | Seasonal average |
| OH | 4,537,794 | 520,756 | 574,508 | Seasonal average |
| OK | 2,833,125 | 647,097 | 656,361 | Seasonal average |
| OR | 1,225,299 | 92,010 | 110,020 | Seasonal average |
| PA | 4,372,669 | 336,515 | 328,764 | XGBoost |
| RI | 246,464 | 7,748 | 8,267 | Seasonal average |
| SC | 3,294,603 | 557,842 | 549,124 | XGBoost |
| SD | 402,681 | 20,243 | 21,567 | Seasonal average |
| TN | 4,863,144 | 942,098 | 976,220 | Seasonal average |
| TX | 19,809,203 | 2,470,414 | 2,312,462 | XGBoost |
| UT | 1,146,772 | 154,835 | 139,070 | XGBoost |
| VA | 3,812,110 | 504,528 | 528,497 | Seasonal average |
| VT | 154,996 | 3,754 | 5,310 | Seasonal average |
| WA | 2,455,384 | 4,634 | 125,789 | Seasonal average |
| WI | 1,831,742 | 93,549 | 75,976 | XGBoost |
| WV | 808,952 | 124,959 | 117,536 | XGBoost |
| WY | 200,921 | 17,043 | 12,686 | XGBoost |
