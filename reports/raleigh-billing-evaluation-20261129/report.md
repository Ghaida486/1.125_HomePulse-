# HomePulse tested against real household electricity bills

Completed November 29, 2026. **External historical case study: 27 attached homes,
135 observed utility bills, Raleigh, North Carolina.** Billing periods span
January 2–May 30, 2013 and last 27–34 days. These are individual billed kWh,
not simulations, state totals or annual consumption divided by twelve.

**Result:** HomePulse reduced average absolute error by **41.1%** compared with
the unadjusted state-account forecast, but individual errors remain substantial.
Its **R² is −0.609**, and only **29.6%** of bills were within 20% of actual use.
This is useful evidence about the estimator's limits, not proof of accurate
individual monthly predictions. The app and its production calculation were
not changed or tuned for this test.

## Observed errors

| Measure | HomePulse, including home profile | State-account baseline |
|---|---:|---:|
| Mean absolute error, kWh per bill | **265.7** | 451.4 |
| Root mean squared error, kWh per bill | 322.5 | 528.8 |
| Mean signed error, estimate minus actual, kWh per bill | +65.2 | +390.6 |
| R² across the 135 bills | **−0.609** | −3.325 |
| Bills within 20% of actual positive use | 29.6% (40/135) | 21.5% (29/135) |

The actual average was 676.2 kWh per bill. The primary measure gives each home
equal weight by averaging its five absolute errors, then averaging across homes.
Because all homes have five bills, this equals pooled bill MAE. RECS survey
weights remain inside the profile calculation; they are not applied to these
external homes as if this convenience sample represented the U.S. population.

Negative R² means squared errors exceed those of a constant equal to this test
sample's actual mean. That mean uses the answers and is not a deployable forecast;
R² is a diagnostic, not a percentage of correct predictions. Beating the much
less specific state-account baseline does not imply precise household estimates.

The prespecified 15% relative-MAE-improvement goal was met. It is a project
comparison criterion, not evidence that renters consider this error acceptable.
HomePulse improved MAE for 26 of the 27 homes. Its median absolute bill error
was 246.6 kWh; the 90th percentile was 515.4 kWh. These are sample descriptions,
not calibrated prediction ranges for a new home.

![Actual versus estimated electricity for all bills](actual-vs-estimated.png)

Each dot is one bill. The dashed diagonal is perfect agreement. Horizontal
bands reflect shared predictions for homes in the same size category and billing
period; the current app does not distinguish their occupants or behavior.

## Match the homes, then align the dates

1. Extract the 40 unit-specific field measurements in Appendix B of the study
   report (PDF pages 41–43), rather than reuse dimensions from BEopt example models.
2. Join the report's unit identifiers to workbook sheet identifiers. Save the
   source mapping privately and use stable anonymous IDs R01–R40 in results.
3. Enter North Carolina, attached house/townhouse (code 3), and the individual
   unit's recorded floor area into the existing `estimate_home` calculation.
   The study describes side-by-side duplexes; they are not high-rise apartments.
4. Use the production seasonal method: mean state residential sales for the
   same month in the preceding three years, divided by residential accounts from
   three months before the target, converting MWh to kWh.
5. Apply the unchanged survey-weighted RECS type/size factor. State survey support
   was too small, so both groups used the South region under the existing rule:

| App size category | External homes | RECS peers | Effective peer count | Profile factor |
|---|---:|---:|---:|---:|
| 200–999 sq ft | 14 | 84 | 64.5 | 0.6448 |
| 1,000–1,499 sq ft | 13 | 209 | 163.2 | 0.7490 |

External unit sizes actually range from **915 to 1,122 sq ft**. The larger
category labels above are the app's matching bins, not the study's size range.
The RECS peer counts are different from the number of tested homes.

6. Match the prediction to each bill's exact start/end dates. For a January 29
   to February 26 bill, use **3/31 of the January prediction + 25/28 of the
   February prediction**. The end date is exclusive, matching the workbook's
   kWh/day denominator. This assumes uniform daily use within each forecast month.
   Leave actual billed kWh unchanged; do not invent observed calendar-month values.
7. Freeze all 135 predictions and file hashes before joining the electricity
   labels from the workbook's explicitly marked raw kWh column. Earlier schema
   inspection exposed example values, but no method was fitted, selected or tuned
   on them. Actual electricity use was never an input to the estimator.

This evaluates the **current seasonal HomePulse calculation**, not XGBoost.
State-level model scores are not used as household accuracy evidence.

## Eligibility and exclusions

- 40 field-study profiles were identified.
- 36 had unit sheets in the workbook; four did not.
- 27 had an explicit electricity block with start date, end date and kWh.
  Nine other sheets lacked this complete, unambiguous electricity layout and
  were not guessed from unlabeled series or gas columns.
- 657 dated intervals in those 27 sheets preceded January 2013 and were excluded
  before reading their labels: the state history starts in 2010, so the existing
  three-year seasonal method cannot cover them. This count is dated intervals,
  not a claim that all older labels were usable electricity observations.
- The remaining 135 intervals had valid observed kWh and supported predictions.
  No additional exclusions occurred at scoring, and no outliers were removed.

The original report retained 18 homes for its different before/after savings
analysis and excluded some whose energy use increased. We did not copy those
outcome-based exclusions. Our count is for matched 2013 bill predictions, not
for reproducing the report's retrofit-savings study.

## Differences across homes and billing periods

| Group | Homes | Bills | HomePulse MAE | Baseline MAE |
|---|---:|---:|---:|---:|
| 200–999 sq ft category / development T | 14 | 70 | 249.5 | 480.5 |
| 1,000–1,499 sq ft category / development B | 13 | 65 | 283.1 | 420.2 |
| One story | 15 | 75 | 272.5 | 470.2 |
| Two stories | 12 | 60 | 257.2 | 428.0 |

All MAEs are kWh per bill. Size group and development coincide in this sample;
their differences cannot be attributed to size independently.

| Billing interval, exclusive end | HomePulse MAE | Baseline MAE |
|---|---:|---:|
| Jan 2–Jan 29 | 343.6 | 749.2 |
| Jan 29–Feb 26 | 269.3 | 617.1 |
| Feb 26–Mar 27 | 177.0 | 405.7 |
| Mar 27–Apr 30 | 235.4 | 247.2 |
| Apr 30–May 30 | **303.2** | **237.9** |

The adjustment did not improve every period: the unadjusted baseline was better
for the last interval. The study describes gas-heated homes; HomePulse currently
does not condition this calculation on heating fuel. Applying one annual profile
factor to every month may miss such seasonal differences. This is a hypothesis
to investigate, not a demonstrated cause or a reason to remove those bills.

![Average error for each of the 27 homes](error-by-home.png)

## What this establishes, and what it does not

This is a real comparison against independently published household billing
records. It demonstrates that the type/size adjustment helps relative to the
state average in this sample, while exposing large remaining individual errors.
It provides concrete evidence for the instructors' request to examine household
accuracy alongside a simple comparison.

It is a **conditional retrospective case study**, with the following limits:

- One home type, two North Carolina developments, early 2013 after duct-sealing
  retrofits. It does not cover summer, a full year, Massachusetts or all apartments.
- The report supplies unit bills, but no new independent meter audit, explicit
  per-unit solar flag or complete occupancy history. Non-solar scope is assumed,
  not confirmed. The stricter calendar-month intake requirements remain unmet.
- RECS 2020 profile factors and revised state history were used for 2013. This
  does not recreate information available to an app operating in 2013.
- Prediction prorating assumes uniform daily use within each month. Actual bill
  totals remain intact, so these are billing-period errors, not exact calendar-month
  errors.
- Repeated bills and neighboring homes are correlated. No population confidence
  interval or validated monthly prediction interval was fitted or claimed.

**Decision:** retain the planning-estimate framing. Do not advertise precise
individual monthly accuracy or use pooled state R² to describe these home estimates.
Any revision based on these errors makes this sample development evidence and
requires different independent observations for a new validation claim.

## Files and reproduction

- [All bill estimates, actuals and signed errors](bill-comparisons.csv)
- [Error for every home](errors-by-home.csv)
- [Group error table](errors-by-group.csv)
- [Matched, anonymized home details](matched-home-details.csv)
- [Eligibility ledger](exclusions-before-scoring.csv)
- [Full numerical results](metrics.json) and [frozen prediction receipt](freeze-receipt.json)
- [Protocol set before scoring](../../docs/raleigh-billing-evaluation.md)
- Implementation: `src/homepulse/billing_evaluation.py`,
  `scripts/evaluate_raleigh_bills.py`, `scripts/plot_raleigh_bills.py`.
- Tests: `tests/test_billing_evaluation.py`; [verification receipt](verification.json) records additional
  checks against the source cells, independent calculations and frozen hashes.

Install pandas, numpy, plotly, openpyxl, pdfplumber, matplotlib and pytest in an
isolated Python environment. Download the source workbook and report into
`data/external-monthly/source-review/oedi-5262/`, preserving their filenames.
From the repository root, choose new output names to preserve this run:

```bash
PYTHONPATH=src python -m pytest tests/test_billing_evaluation.py -q
PYTHONPATH=src python scripts/evaluate_raleigh_bills.py prepare --run data/external-monthly/raleigh-new-run
PYTHONPATH=src python scripts/evaluate_raleigh_bills.py freeze --run data/external-monthly/raleigh-new-run
PYTHONPATH=src python scripts/evaluate_raleigh_bills.py score --run data/external-monthly/raleigh-new-run --out reports/raleigh-new-report
python scripts/plot_raleigh_bills.py reports/raleigh-new-report
```

Raw source identifiers, source files and monthly prediction contributions remain
under ignored `data/external-monthly/`. These report files are local; nothing was
uploaded or deployed for this evaluation.

Source: Dentz, J., Conlin, F., Podorson, D., Varshney, K., and Holloway, P.
*Raleigh Housing Authority Duct Sealing Evaluation* (2016), DOE Building America,
OEDI, [DOI 10.25984/2204238](https://data.openei.org/submissions/5262), CC BY 4.0.
[Utility workbook](https://data.openei.org/files/5262/ba04adsutilitybillanalysis-12.20.13.xlsx);
[study report](https://www1.eere.energy.gov/buildings/publications/pdfs/building_america/air_distribution_retrofit.pdf).
HomePulse analysis and figures are derived from those sources; they are not source
authors' performance claims.
