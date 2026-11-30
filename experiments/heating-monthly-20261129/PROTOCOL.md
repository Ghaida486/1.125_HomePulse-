# Heating fuel and monthly household calculation: fixed development experiment

Written before computing the four variants' errors. Date: November 29, 2026.
This follows inspection of the earlier Raleigh errors. It is a **development
retest**, not a new independent test set. Do not change the app in this experiment.

## Question and comparison

On the same 27 Raleigh attached homes and 135 observed bills, does matching main
heating fuel, changing the monthly profile factor, or both reduce household error?
The field study's Table 2 documents natural-gas heating in both developments.
Add FUELHEAT=1 from that description, not from electricity bills. Do not ask users
for previous usage. This tests a survey-based household adjustment, not retraining
the state XGBoost model. Keep the production three-year seasonal state forecast.

Four fixed variants, no outcome-driven tuning:

1. Current: type + size; constant annual profile factor.
2. Fuel only: type + size + main heating fuel; constant annual factor.
3. Monthly shape only: original type + size group; month-varying profile factor.
4. Fuel + monthly shape: fuel-matched group; month-varying factor.

## Matching and sources

Use the same eligible RECS 2020 production reference records, IDs, weights and
solar exclusion. Join FUELHEAT, KWHSPH and KWHCOL by DOEID. End-use consumption is
used only in these reference households, never in an evaluated home's inputs.
KWHSPH includes main and secondary electrical space heating; KWHCOL is electrical
cooling. These are EIA calibrated end-use estimates, not separate meter readings.
Other electricity = KWH - KWHSPH - KWHCOL, without clipping invalid records.
Fail if the join or totals are inconsistent.

For each variant keep the existing state -> region -> US fallback, minimum 50
peers and Kish effective n >= 30. Fuel variants filter the numerator group on
the supplied fuel but keep all eligible homes in the geographic denominator.
Do not lower support thresholds to make a result appear. Save every matching
attempt and any unsupported request. Peer geography may change with fuel.

Monthly component shapes come from EIA's published RECS 2020 monthly electricity
tables CE8.2 (space heating) and CE8.3 (cooling), physical-unit sheets. Normalize
monthly totals, which are in billion kWh, to fractions; use the target state's
Census region. If any regional value is Q (suppressed) or otherwise nonnumeric,
use the complete national row for that component, not an invented regional value.
An asterisk (rounds to zero at the published precision) is approximated by zero;
record this approximation. Convert the 2020 monthly fractions to daily rates,
adjust to the target year's calendar, and normalize again. Other uses are assumed
constant per day. Water heating and other behavioral variation are not modeled
separately. No weather or occupancy measurements for these homes are available.

## Calculation

For peer group g, calculate survey-weighted annual total T_g, electric heating
H_g, cooling C_g and other O_g. Do the same for all reference homes r in its
selected geography. Let h_m and c_m be the published normalized monthly shapes
and d_m the fraction of the target year's days in month m.

    q_g,m = (H_g*h_m + C_g*c_m + O_g*d_m) / T_g
    q_r,m = (H_r*h_m + C_r*c_m + O_r*d_m) / T_r
    current/fuel-only = state_account_forecast_m * (T_g/T_r)
    revised monthly = state_account_forecast_m * (T_g/T_r) * (q_g,m/q_r,m)

This changes the household-to-average ratio by month while preserving the fixed
state forecast. The component shapes sum to one. Because state forecasts have
their own pattern, the resulting annual sum need not equal the old annual sum.
These transferred 2020 seasonal shapes are an assumption, not actual 2013 weather.

## Evaluation contract

Use original fixed billing periods [start,end), unchanged actual bill kWh and
the original overlap-days/calendar-days adapter. No outlier removal, label
rescaling, month selection or model search. Freeze all candidate predictions
before loading actual labels for this run. Reproduce original predictions first.
Compare all variants on identical supported bills, report coverage for every
variant and explain exclusions if any. Primary metric: MAE in kWh per bill;
also RMSE, bias, R², within-20% fraction, errors by home and billing period.
Show the unadjusted state-account baseline too. A candidate is promising here
only if MAE improves and RMSE does not worsen; that does not establish general
reliability. No target R² is promised and no prediction interval is inferred.

The sample is two developments, one state, attached natural-gas-heated homes,
winter/spring 2013, with five bills per home. Bills within homes are correlated.
It cannot validate apartments generally, electric heating, summer or all states.
2020 survey information and revised state records make this retrospective, not
an as-issued 2013 backtest. Any future confirmation needs new data or a genuinely
untouched sample. Preserve the original unfavorable result and all four variants.

Sources:
- https://data.openei.org/submissions/5262
- https://www.eia.gov/consumption/residential/data/2020/index.php?view=microdata
- https://www.eia.gov/consumption/residential/data/2020/index.php?view=consumption
