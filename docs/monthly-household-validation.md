# Individual monthly household check

**Status, November 29, 2026: a separate Raleigh billing-period case study is
complete: 27 homes, 135 bills; HomePulse MAE 265.7 kWh versus baseline 451.4 kWh,
R² −0.609.** See the [results and graphs](../reports/raleigh-billing-evaluation-20261129/report.md).
This is real external error evidence, but does not establish general monthly
household accuracy or validated monthly prediction ranges. Software tests use
explicitly synthetic fixtures and are separate from these observed-bill results.

The [source review](../reports/monthly-source-review-20261129/report.md) records
the access and measurement gaps found during the search. Its timestamp-completeness
audit is a data-quality check, not a household prediction result. Raleigh profiles
and dates are now matched under a [separate billing-period protocol](raleigh-billing-evaluation.md).
The app and estimator remain unchanged. Unconfirmed solar/occupancy fields,
retrospective inputs and limited sample coverage still constrain the conclusion.

## What this check will answer

For an independently observed home, does HomePulse's home-type/size adjustment
improve on the forecast state residential-account average? How large are the errors
in kWh, and which home types or support groups have the largest errors?

The existing annual RECS diagnostic cannot answer this monthly question. Dividing
annual KWH by twelve would manufacture a monthly target. EIA's published monthly
summary tables describe groups, not individual-home observations.

## Candidate data and access

### Direct public download found

The [DOE Raleigh study](https://data.openei.org/submissions/5262) provides measured
individual electricity bills in an Excel workbook and home descriptions in its
report and HPXML files. This is the current priority because it requires neither
volunteers nor an account. The [source review](../reports/monthly-source-review-20261129/report.md)
records the verified downloads. The completed test uses field-report floor areas
and preserves actual billing totals, aligning predictions to those dates under
the separate protocol established before scoring. The frozen calendar-month
protocol below has **not** been changed to accept these billing cycles or assume
confirmed solar status. A small retrofit study cannot validate every home type
or establish national monthly accuracy.

### Previously considered, access-controlled source

Another candidate is NEEA's
[2022 Residential Building Stock Assessment datasets](https://neea.org/resource/2022-residential-building-stock-assessment-datasets/).
Its [methods report](https://neea.org/img/documents/2022-Residential-Building-Stock-Assessment-Methods-Report.pdf)
describes utility billing data requested for 2020–2021, home characteristics and
monthly values produced by calendarizing billing cycles. The monthly values are
not weather-normalized; annual normalized values must not be substituted for them.
The study covers Idaho, Montana, Oregon and Washington. It cannot establish
nationwide or Massachusetts apartment accuracy.

Access requires NEEA's form and acceptance of its terms. The form states that sharing
data requires prior permission. No form has been submitted and no permission is
assumed. Keep provider files, household IDs, labels and private runs in the ignored
`data/external-monthly/` directory. Obtain clarification before publishing provider
data or derived results. The code and blank templates can be public.

The methods report says individual metering was not collected for multifamily
units. **Apartment meter scope therefore needs independent confirmation.** A
building's electricity cannot be labeled as one apartment's use. If this cannot be
confirmed, exclude those units with documented counts and restrict conclusions to
the eligible home types. Monthly coverage, changes in occupancy, floor-area
definitions, solar status and links between billing and characteristics also need
inspection after the files arrive. Source cleaning may already have removed some
extreme records; document that selection rather than claiming a full population.

Suggested intended-use text for the form:

> Academic evaluation of HomePulse, an MIT course electricity planning prototype.
> I seek de-identified home characteristics and monthly electricity consumption
> to compare frozen estimates with observed billing records. Required fields are
> state, dwelling type, unit floor area, solar status, anonymous household/building
> IDs, monthly kWh, dates and coverage, and confirmation of individual meter scope.
> Please clarify permitted publication of aggregate error statistics and graphs.

The provider's [data user guide](https://neea.org/wp-content/uploads/2025/03/2022-RBSA-Data-User-Guide.pdf)
and data dictionary must be checked before writing an adapter. No provider-specific
column mapping has been invented. An alternative is voluntarily supplied bills
with confirmed home details; a handful of bills would be a small case study only.

## Frozen protocol — before viewing external outcomes

1. **Target:** purchased electricity in kWh for one calendar month and one stable
   residential unit. No solar homes, net-export targets, simulated energy or
   annual/12 labels. Retain true zero-consumption observations. Calendarized bills
   are accepted only with documented provider processing and are reported
   separately from exact calendar-month meter data. No new prorating is done here.
2. **Eligibility:** confirmed home type, state and unit floor area; confirmed meter
   scope and non-solar status; complete monthly coverage; no duplicate unit-months.
   Do not drop a home because its consumption or prediction error is large.
   Missing readings, unsupported profiles and missing historical state inputs
   remain visible in the exclusion accounting. Provider coverage must be verified,
   not set to 1 merely because a value is available.
3. **Method:** use the existing production `estimate_home` function. State sales
   are the mean of the same month in the previous three years; residential account
   counts are taken three months before the target. The frozen RECS profile matcher
   supplies the home adjustment. No tuning on external outcomes. These are
   retrospective diagnostics: RECS 2020 factors and revised historical state data
   do not recreate what was available to a user in every historical month.
4. **Baseline:** the same forecast state account average, without the household
   adjustment. This directly tests whether the adjustment adds value.
5. **Split:** deterministic 50/50 hash split at building/house cluster level using
   `HomePulse-external-monthly-20261129-v1`. Apartments in the same building stay
   together. A household ID denotes a stable unit/occupancy episode. Do not search
   different seeds. One deterministic home-month per independent cluster is the
   primary observation; all evaluation months are a secondary descriptive check.
6. **Measure:** primary MAE in kWh. Also report RMSE, signed bias, R² and proportion
   within 20% for positive observations; zero observations remain in MAE/RMSE.
   Show errors by home type, state/region, comparison-support level and label basis.
   Results are unweighted sample diagnostics. RECS weights remain inside the
   estimator; they must not be reused as weights for external homes.
7. **Decision criterion:** at least 15% lower primary MAE than the baseline is the
   prespecified improvement target. This is a project benchmark, not a proven
   renter tolerance or a guarantee of usefulness. Report failure as well as
   success. Groups with fewer than 30 independent clusters are flagged as small.
   Passing an overall target does not establish every subgroup's reliability.
8. **Uncertainty:** if both partitions contain at least 30 eligible clusters,
   calibrate an 80% nominal absolute-error band using only the calibration
   partition. Use the finite-sample residual quantile, then check empirical coverage
   and width on evaluation clusters and subgroups. Report descriptive Wilson bounds
   for coverage. Thirty is an operational floor, not proof of sufficient precision;
   exchangeability, sample selection and geographic transfer remain concerns.
   Never call an annual error band a monthly band.
9. **Release:** this runner never enables public prediction ranges. Review source
   permissions, representativeness, errors and coverage before deciding whether any
   evaluated population warrants a UI change. If a model is revised after scoring,
   this sample becomes development evidence; use new independent data to validate
   the revision.

## Reproduce the two-step check

Install the project's existing dependencies. Copy the blank templates into
`data/external-monthly/`, map the provider's fields from its documented schema and
complete the source record. All provenance confirmations default to false.

- [Profiles template](templates/monthly-household-profiles.csv): no actual usage.
- [Actuals template](templates/monthly-household-actuals.csv): held back until scoring.
- [Source record](templates/monthly-household-source.json): provenance and confirmations.

Home type codes: 1 mobile/manufactured, 2 detached, 3 attached/townhouse,
4 apartment in a building with 2–4 apartments, 5 apartment in a building with 5+.
Area is the individual unit's size in square feet, not building area. Dates use an
exclusive next-month end, e.g. January 1 through February 1.

```bash
PYTHONPATH=src python scripts/check_monthly_households.py freeze \
  --profiles data/external-monthly/profiles.csv \
  --source data/external-monthly/source.json \
  --out data/external-monthly/run-01

PYTHONPATH=src python scripts/check_monthly_households.py score \
  --run data/external-monthly/run-01 \
  --actuals data/external-monthly/actuals.csv
```

The first command cannot read an actual-consumption file. It saves predictions and
hashes of the inputs, database, estimator and protocol. The second verifies the
prediction/evaluation-code hashes, joins actual values and writes a report plus
private row accounting. Existing freezes and scored reports are not overwritten.
Hashes document the run; they are not a substitute for an independent data custodian.

No scores or validated ranges have been produced by this strict calendar-month
workflow yet. The completed Raleigh billing-period test is a separate conditional
case study with its own protocol, eligibility ledger and frozen prediction receipt.
