# HomePulse evaluation — November 29, 2026

This is a follow-up on previously explored historical data. The method decision was made after inspecting the state test. It is not a fresh external validation.

## State forecast decision

Use the **prior three-year same-month mean** consistently for all states. XGBoost remains a research comparator. The seasonal method has lower MAE in **48/51** series (50 states and Washington, D.C.).

| Method | State-month MAE (MWh) | WAPE | Pooled R² |
|---|---:|---:|---:|
| same_month_three_year_mean | 133,306 | 5.36% | 0.9924 |
| xgboost | 151,477 | 6.09% | 0.9902 |

Both methods use the same 1,632 state-month observations from January 2024 through August 2026. Pooled R² includes differences in state size. Use all-state errors below rather than treating that score as evidence for one state or home. Lag histories update each month; this is not one 32-month-ahead forecast. Historical source revisions and release timing remain limitations.

![Errors by state](state-errors.png)

## Annual household diagnostic

The current calculation was reconstructed for 2020 using earlier same-month state sales and lagged account counts, then summed over twelve months. The household factor and regional-median baseline come only from the original development households. Calibration and evaluation IDs and support rules are unchanged. Predictions are written without the actual KWH column before labels are joined for scoring. The factors were learned from 2020 development homes: this is a held-out-household diagnostic, not an entirely pre-2020 forecast.

| Quantity | Result |
|---|---:|
| Supported evaluation homes | 3,515 |
| Unsupported evaluation homes | 56 |
| HomePulse annual MAE | 4,264 kWh |
| Regional median MAE | 4,770 kWh |
| MAE improvement | 10.6% |
| Annual RMSE | 5,851 kWh |
| Annual R² | 0.279 |
| Original 15% improvement criterion | Not met |

The previous XGBoost-based household calculation had annual MAE 4,259 kWh. The seasonal update does not materially improve individual household error. Choosing the better state method does not remove household variation.

![Annual error by home type](household-errors.png)

### Home types

| Group | n | HomePulse MAE (kWh/year) | Median baseline MAE | Weighted HomePulse MAE | Annual interval coverage |
|---|---:|---:|---:|---:|---:|
| Mobile home | 178 | 4,076 | 4,049 | 4,114 | 79.8% |
| Detached house | 2,347 | 4,822 | 5,104 | 4,758 | 74.9% |
| Attached house | 331 | 3,624 | 4,031 | 3,650 | 86.7% |
| Apartment, 2–4 units | 179 | 3,009 | 3,951 | 3,047 | 91.6% |
| Apartment, 5+ units | 480 | 2,513 | 4,216 | 2,478 | 96.2% |

### Regions

| Group | n | HomePulse MAE (kWh/year) | Median baseline MAE | Weighted HomePulse MAE | Annual interval coverage |
|---|---:|---:|---:|---:|---:|
| Midwest | 745 | 4,523 | 4,909 | 4,222 | 78.1% |
| Northeast | 684 | 3,547 | 3,986 | 3,544 | 88.7% |
| South | 1,245 | 4,746 | 5,378 | 4,642 | 75.3% |
| West | 841 | 3,903 | 4,383 | 3,404 | 81.5% |

### Comparison geography

| Group | n | HomePulse MAE (kWh/year) | Median baseline MAE | Weighted HomePulse MAE | Annual interval coverage |
|---|---:|---:|---:|---:|---:|
| Region | 2,767 | 4,331 | 4,791 | 4,151 | 79.1% |
| State | 504 | 4,058 | 4,811 | 3,864 | 82.7% |
| United States | 244 | 3,926 | 4,437 | 4,099 | 84.4% |

The mobile-home subgroup does not beat the simple baseline. Subgroup results are descriptive and have different sample sizes; neither the number of peers nor a broad regional match guarantees individual accuracy.

## Weights and uncertainty

EIA supplies NWEIGHT. HomePulse applies it to survey profile means and reports weighted MAE as a sensitivity check. Primary MAE is unweighted error per evaluated household. Overall weighted MAE is 4,090 kWh/year (baseline 4,767). The fixed split and support filters mean these scores are not official population estimates; replicate-weight survey variance is not implemented.

A separate calibration sample of 3,524 supported homes gives an 80% nominal annual residual band of approximately ±6,435 kWh, with the lower endpoint clipped at zero. Coverage is 80.0% across supported evaluation homes, but varies by type/region (see above). This broad, marginal annual range is not a guarantee for a specific home and does not account for post-2020 shifts.

**No monthly household interval is validated.** Dividing annual MAE or the annual band by twelve would not establish monthly accuracy. Suitable matched monthly household observations are still needed; so is uncertainty for the difference between two profiles. Current outputs remain planning scenarios.

## Reproduce

Run the [historical household experiment](../../experiments/household-validation-20261115/README.md) to create frozen prediction/factor files and prepare the monthly SQLite database as in [setup](../../docs/setup.md). Then:

```bash
PYTHONPATH=src python scripts/evaluate_final.py --household-results /path/to/household/results
python scripts/make_final_evidence.py
```

The chart script needs matplotlib. The [protocol](../../docs/final-evaluation-protocol.json) and [JSON scores](evaluation.json) record criteria, source hashes and limitations. Aggregate CSVs are [household errors](household-errors.csv) and [state errors](state-errors.csv). Generated household-level prediction extracts remain local. The public site receives only aggregate evidence; its production profiles use all retained records, unlike the development-only diagnostic.

## All state/DC results

| State | Seasonal MAE, MWh | XGBoost MAE, MWh | Seasonal WAPE | XGBoost WAPE | Seasonal R² | XGBoost R² |
|---|---:|---:|---:|---:|---:|---:|
| AK | 6,171 | 6,907 | 3.56% | 3.99% | 0.900 | 0.896 |
| AL | 133,323 | 158,238 | 4.77% | 5.66% | 0.906 | 0.879 |
| AR | 83,124 | 95,442 | 5.20% | 5.98% | 0.913 | 0.897 |
| AZ | 226,337 | 262,002 | 6.64% | 7.68% | 0.951 | 0.924 |
| CA | 434,843 | 448,465 | 6.05% | 6.24% | 0.869 | 0.842 |
| CO | 77,091 | 97,179 | 4.42% | 5.57% | 0.898 | 0.824 |
| CT | 65,855 | 77,931 | 5.90% | 6.98% | 0.866 | 0.802 |
| DC | 15,888 | 16,410 | 7.61% | 7.86% | 0.772 | 0.752 |
| DE | 30,496 | 33,064 | 6.84% | 7.42% | 0.819 | 0.799 |
| FL | 531,835 | 584,886 | 4.50% | 4.95% | 0.921 | 0.898 |
| GA | 281,890 | 367,835 | 5.32% | 6.94% | 0.890 | 0.827 |
| HI | 8,816 | 9,863 | 3.90% | 4.36% | 0.716 | 0.649 |
| IA | 51,584 | 64,919 | 4.12% | 5.19% | 0.869 | 0.833 |
| ID | 42,066 | 46,520 | 5.08% | 5.62% | 0.880 | 0.851 |
| IL | 228,980 | 251,109 | 5.96% | 6.54% | 0.886 | 0.870 |
| IN | 143,195 | 159,244 | 5.02% | 5.58% | 0.886 | 0.875 |
| KS | 72,702 | 80,883 | 6.12% | 6.80% | 0.914 | 0.884 |
| KY | 124,240 | 146,862 | 5.49% | 6.49% | 0.879 | 0.851 |
| LA | 97,944 | 121,265 | 3.71% | 4.60% | 0.955 | 0.939 |
| MA | 114,082 | 134,631 | 6.55% | 7.72% | 0.740 | 0.676 |
| MD | 144,771 | 168,108 | 6.16% | 7.16% | 0.856 | 0.819 |
| ME | 24,423 | 19,584 | 6.02% | 4.83% | 0.634 | 0.753 |
| MI | 122,007 | 144,907 | 4.24% | 5.04% | 0.904 | 0.875 |
| MN | 85,297 | 93,895 | 4.44% | 4.88% | 0.821 | 0.803 |
| MO | 148,082 | 158,944 | 4.86% | 5.22% | 0.917 | 0.910 |
| MS | 63,881 | 82,916 | 4.02% | 5.21% | 0.944 | 0.918 |
| MT | 26,252 | 26,487 | 5.46% | 5.51% | 0.872 | 0.866 |
| NC | 365,216 | 427,381 | 6.78% | 7.94% | 0.825 | 0.789 |
| ND | 23,271 | 29,060 | 5.50% | 6.87% | 0.910 | 0.877 |
| NE | 51,468 | 56,418 | 5.78% | 6.34% | 0.863 | 0.850 |
| NH | 25,189 | 28,197 | 5.99% | 6.71% | 0.806 | 0.764 |
| NJ | 174,039 | 235,322 | 6.78% | 9.17% | 0.912 | 0.838 |
| NM | 29,288 | 28,789 | 4.75% | 4.67% | 0.934 | 0.912 |
| NV | 82,357 | 114,352 | 6.70% | 9.31% | 0.946 | 0.865 |
| NY | 200,694 | 253,037 | 4.58% | 5.78% | 0.898 | 0.852 |
| OH | 232,902 | 277,242 | 5.20% | 6.20% | 0.883 | 0.853 |
| OK | 135,222 | 144,528 | 6.55% | 7.00% | 0.904 | 0.882 |
| OR | 84,620 | 76,878 | 5.17% | 4.70% | 0.872 | 0.884 |
| PA | 246,353 | 261,292 | 5.29% | 5.61% | 0.878 | 0.863 |
| RI | 16,358 | 19,804 | 6.16% | 7.46% | 0.864 | 0.818 |
| SC | 179,174 | 215,770 | 6.35% | 7.65% | 0.862 | 0.816 |
| SD | 18,071 | 21,561 | 4.10% | 4.90% | 0.901 | 0.848 |
| TN | 214,097 | 251,079 | 5.68% | 6.66% | 0.875 | 0.832 |
| TX | 730,423 | 760,113 | 5.14% | 5.35% | 0.940 | 0.923 |
| UT | 59,389 | 66,666 | 5.88% | 6.60% | 0.897 | 0.852 |
| VA | 258,134 | 286,879 | 6.58% | 7.31% | 0.845 | 0.821 |
| VT | 7,670 | 8,438 | 4.11% | 4.53% | 0.887 | 0.853 |
| WA | 136,506 | 139,148 | 4.23% | 4.32% | 0.934 | 0.927 |
| WI | 68,345 | 78,293 | 3.60% | 4.12% | 0.900 | 0.870 |
| WV | 60,570 | 70,868 | 6.60% | 7.72% | 0.887 | 0.866 |
| WY | 14,095 | 15,709 | 5.72% | 6.38% | 0.866 | 0.843 |
