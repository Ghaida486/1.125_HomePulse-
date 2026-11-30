# Raleigh external billing-period evaluation

Protocol set on November 29, 2026, after source inspection and before computing
HomePulse errors on these records. This is a separate billing-period case study;
it does not relax the calendar-month intake contract in
`monthly-household-validation.md`.

## Question and unchanged methods

Does the existing HomePulse home-type/size adjustment improve on its unadjusted
North Carolina residential-account forecast for these observed housing units?
Use `monthly.estimate_home`, `refresh.seasonal_rows`, and the existing RECS 2020
profile database, without training, tuning, selecting a model, or changing its
support thresholds using this study's outcomes. The production method is the
same-month, three-prior-years seasonal average, not XGBoost. The comparison is
the identical state-account estimate without the RECS home adjustment.

## Source and profiles

- DOE Building America, Raleigh Housing Authority Duct Sealing Evaluation,
  https://data.openei.org/submissions/5262, DOI 10.25984/2204238, CC BY 4.0.
- Actuals: the published `ba04adsutilitybillanalysis-12.20.13.xlsx`, electricity
  bills, not gas therms, weather-normalized cooling, or BEopt simulated outputs.
- Profiles: unit-specific field-study rows in Appendix B, printed pages 33–35
  (PDF pages 41–43), of `air_distribution_retrofit.pdf`. These take precedence
  over BEopt example-model floor areas, which differ for some units.
- State NC. Map the documented side-by-side duplexes, described and pictured as
  one- and two-story attached homes (printed pages 6–7), to HomePulse code 3,
  attached house/townhouse. These are not a sample of high-rise apartments.
- Use the study's unit identifiers to join sheets and field rows; public outputs
  use stable anonymous labels. Do not infer addresses or pair neighboring units
  into independent buildings. The two developments are the known sampling groups.
- The report describes unit utility bills and occupied retrofits, but does not
  provide a per-unit PV flag or a full occupancy timeline. Standard non-solar
  purchased-electricity scope is an explicit assumption, not a verified field.
  Thus the result remains a conditional external case study rather than passing
  the strict confirmed-non-solar monthly protocol.

## Dates and eligibility, chosen without prediction errors

Use every documented unit with a labeled electricity-bill block, explicit start
and end dates and numeric, finite, nonnegative kWh. Missing labels, missing date
boundaries, duplicate/conflicting/overlapping intervals, missing profiles and
unsupported predictions remain in the exclusion ledger. Do not remove outliers
or homes excluded by the original study because energy use increased.

The state database starts January 2010. The three-year seasonal baseline is
available starting January 2013. Restrict this first check to complete billing
intervals starting on or after January 1, 2013 and ending no later than the last
available bill. This is determined by input availability, not model performance.
Report the actual dates and the resulting household/period counts. Do not call
this a full-year or summer evaluation. Keep gaps; do not manufacture missing bills.
The source's 2013 bills are in its post-retrofit period. Household occupancy
changes remain a source limitation where not documented.

## Align predictions to bills, leave actual kWh untouched

Interpret intervals as `[start, end)`, consistent with the workbook's kWh/day
division by the difference between the meter-read dates. For each overlapping
calendar month m, use the unchanged HomePulse estimate for that month:

`bill_prediction = sum(month_prediction[m] * overlap_days[m] / days_in_month[m])`

Apply the same rule to the state-account baseline. This assumes uniform daily
use within each predicted calendar month. It is an adapter for predictions only;
the observed bill total is never divided into invented observed calendar months.
Save the monthly contributions and ensure they cover exactly the bill's days.
Use only prior state values needed by the production method: sales at 12, 24 and
36 months before each target month, customers at three months before it. Later
state records must not affect these predictions.

RECS 2020 profiles and subsequently revised state records make this retrospective,
not a claim about a forecast that could actually have been deployed in 2013.
Example kWh values were seen during schema inspection, but no estimator decision
uses them. Freeze profiles, periods, predictions and hashes before scoring all
the outcomes. There is no new fit/calibration split: both methods are fixed and
all eligible observations are test cases; no uncertainty interval is fitted.

## Measures and presentation

- Primary: mean household MAE, giving each unit equal weight. Also show ordinary
  pooled bill MAE, RMSE, signed bias (prediction minus actual), pooled R² and
  the share of bills within 20% of their actual positive use.
- Show both methods for the identical records. Retain the existing target of
  at least 15% MAE improvement, as a project comparison goal, not a universal
  definition of acceptable accuracy.
- Show errors by size band, number of stories, development and billing period,
  and a per-household error table. There is only one state and one mapped home
  type; do not manufacture subgroup evidence for other states/home types.
- Plot all eligible individual bills against the identity line, with a separate
  baseline comparison. An additional error-by-home chart exposes variation.
- Multiple bills from the same unit and units in the same development are not
  independent. Do not present 135 bill rows, if obtained, as 135 independent homes.
  No population confidence interval or calibrated prediction interval is claimed.
- No nationwide, current-year, Massachusetts, all-apartment or monthly uncertainty
  coverage claim follows from this selected historical retrofit sample.

Preserve input hashes, an exclusion ledger, the mapping and a frozen prediction
receipt. Raw source identifiers stay under ignored `data/external-monthly/`.
Do not deploy changes or publish household source records as part of this check.
