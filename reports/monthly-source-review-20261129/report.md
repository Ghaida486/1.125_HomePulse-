# Monthly household validation: source review

**Subsequent result, November 29, 2026:** the
[Raleigh billing-period evaluation](../raleigh-billing-evaluation-20261129/report.md)
is now complete: 135 bills from 27 matched homes, HomePulse MAE 265.7 kWh versus
baseline 451.4 kWh; R² −0.609. This is a limited historical case study, not
general monthly accuracy or a validated prediction range. The original source
review below records what was known before that test; its pending items are
superseded by the evaluation report's accounting and remaining limitations.

Reviewed November 29, 2026, before scoring. **No score had been produced at this source-review stage.**
The existing freeze-then-score runner is ready. A newly verified public DOE study
provides actual individual utility bills and accompanying home descriptions, but
its eligibility mapping and billing-period alignment have not yet been completed.
Source archives remain in the ignored `data/external-monthly/` directory.

## New public source: Raleigh housing-unit utility bills

**Recommended next investigation:** the DOE Building America
[Raleigh Housing Authority Duct Sealing Evaluation](https://data.openei.org/submissions/5262),
DOI 10.25984/2204238. The public page provides a CC BY 4.0 license and a directly
downloadable [utility-bill Excel workbook](https://data.openei.org/files/5262/ba04adsutilitybillanalysis-12.20.13.xlsx).
The workbook was downloaded and opened successfully, without an account or a
request to participants. It contains measured bills, not just simulated BEopt results.

- Individual unit sheets include electricity bill start date, end date and kWh;
  gas bills and modeled analyses are separate and must not become electricity labels.
- The accompanying [study report](https://www1.eere.energy.gov/buildings/publications/pdfs/building_america/air_distribution_retrofit.pdf)
  describes one- and two-story duplexes in Raleigh, North Carolina. It provides
  building descriptions and floor-area information. Downloadable HPXML files
  provide detailed characteristics for selected units, including floor area,
  bedrooms and construction year. Do not assume each modeled archetype's dimensions
  apply to every unit in the workbook.
- The study treated 40 units and reports that only 18 had usable utility bills for
  its particular before/after savings analysis. Neither number is automatically
  the eligible HomePulse evaluation sample.
- A preliminary [structural audit](raleigh-workbook-audit.json) recognized 782 bill
  rows in 27 unit sheets using the common column layout. Dates span 2009–2013;
  bill duration ranges from 27 to 60 days, with a median of 30. This is a partial
  inventory, not a verified sample count or accuracy result. Some layouts differ.

### Remaining checks before scoring

1. Link each eligible billing unit to its actual floor area, dwelling category and
   building cluster. Confirm meter scope, solar status and stable occupancy.
2. Reconcile billing dates, missing or duplicate bills and retrofit dates. Keep
   before/after periods distinct. Retain an exclusion ledger independent of errors.
3. Check availability of the historical state inputs. The current state database
   starts in 2010; the production three-year seasonal baseline cannot be formed
   for every early bill without additional historical state data.
4. Preserve observed bill kWh. Do not label an April-to-May bill as an exact May
   observation, or divide annual consumption by twelve. A billing-period test would
   require a separately documented prediction adapter: align estimated energy to
   the actual bill dates, state its within-month assumptions, and score the original
   observed bill total. Do not silently relax the current calendar-month protocol.
5. Freeze the unchanged estimator and the simple state-account baseline before
   scoring. Source inspection has exposed example bill values, but no model has
   been tuned or selected using them. Retrospective use of RECS 2020 factors on
   these older homes is a historical diagnostic, not a real-time forecast backtest.

This is a promising **small external billing-period case study**, not evidence of
nationwide monthly accuracy, all apartment types, or validated prediction intervals.
No new HomePulse score has been calculated and the app has not been changed.

### Florida alternative inspected

The DOE [Phased Retrofits in Existing Homes in Florida](https://data.openei.org/submissions/5220)
page offers two accessible Excel files with home IDs, floor area, location,
construction year and equipment details. Both were downloaded. However, the linked
field-monitoring site, `www.infomonitors.com/pdr/`, failed DNS resolution during
this review. The page describes 62 monitored homes, but the actual meter series
were not obtained. Metadata alone does not qualify this source for scoring.

Downloaded originals and their SHA-256 manifest are kept in
`data/external-monthly/source-review/`; public report files contain no unit-level
electricity records. No raw household files were uploaded to GitHub.

## What was checked

| Candidate | What is available | Decision for this test |
|---|---|---|
| [NEEA 2022 RBSA](https://neea.org/resource/2022-residential-building-stock-assessment-datasets/) | Home-characteristics study with utility-billing analysis described in the methods report | Strong candidate, not yet eligible. Access requires the provider form. Confirm that linked monthly billing values are supplied, their calendarization, solar status and individual-unit meter scope. Apartment metering is not established by the methods report. |
| [UMass Smart* 2017 Home A and B](https://traces.cs.umass.edu/docs/traces/smartstar/) | Downloaded archives contain 2014–2016 power/circuit series and SUMMARY files | Not scored. The 2012 paper's home descriptions have not been confirmed for these later series. Multiple meter files also require a documented whole-home mapping before aggregation. |
| UMass Smart* original Home B | Downloaded archive has timestamps and watts for parts of April–July 2012; May contains all 31 daily files | Not scored. Timestamp audit found missing observations within May. Complete monthly energy is not established merely because every day has a file. Home-type metadata and historical state inputs also require resolution. |
| [MFRED, New York](https://pmc.ncbi.nlm.nih.gov/articles/PMC7652872/) | Published readings describe groups of 15 apartments | Not individual-home validation. Dividing a group total cannot recover each apartment's actual consumption or its prediction error. |
| [Seven-home US study](https://www.mdpi.com/1996-1073/17/11/2789) | Article presents monthly bill summaries and some home descriptions | Not scored. The reviewed descriptions did not establish all required meter, solar, calendar-period and home-type details. Apartment building size is not consistently provided. |

NEEA's [methods report](https://neea.org/wp-content/uploads/2025/03/2022-Residential-Building-Stock-Assessment-Methods-Report.pdf)
describes calendarized billing analysis. This does not itself prove that all needed
individual monthly fields are in the downloadable package. Its public dictionary
download returned HTTP 403 during this review; no column mapping was assumed.
The provider form also restricts redistribution. No form or external message was
submitted, and no publication permission has been assumed.

## Reproducible UMass completeness finding

The [timestamp audit receipt](umass-timestamp-audit.json) covers May 2012 only:

- 31 daily power files inspected; only timestamp columns parsed.
- Expected: 2,678,400 seconds; unique observed: 2,627,988 seconds.
- Missing: 50,412 seconds, approximately 14.0 hours; timestamp coverage 98.12%.
- Largest timestamp gap: 9,655 seconds. No duplicate timestamps found.

These numbers measure timestamp availability, **not energy coverage or model
accuracy**. Missing readings were not filled, extrapolated or treated as zero.
No usage total, prediction, R² or validated monthly interval was generated.
The FORMAT file calls the first column `TimestampLocal`; May has no daylight-saving
transition in Massachusetts. The audit treats the encoded timestamps as local
wall-clock seconds, without imposing a new timezone conversion.

Reproduce from the downloaded archive:

```bash
python reports/monthly-source-review-20261129/inspect_umass_timestamps.py \
  data/external-monthly/source-review/umass/homeB-all.tar.gz
```

## What is required to proceed

Use the [existing evaluation protocol](../../docs/monthly-household-validation.md)
and blank intake templates. Each eligible record needs:

1. An anonymous household ID and building/house cluster ID.
2. State, confirmed home type, and the individual unit's floor area in square feet.
3. Confirmation that the meter serves that unit and that solar generation does not
   distort the purchased-electricity target.
4. Observed kWh, exact dates and complete calendar-month coverage, or documented
   provider-calendarized billing values reported as a separate measurement basis.
5. Permission for the intended research use and clarification of what results may
   be published.

First freeze HomePulse's estimate and its unadjusted state-account baseline from
the home details. Only then join actual kWh and report MAE, RMSE, bias and subgroup
errors under the existing protocol. Keep unsupported and incomplete observations
in the accounting. A few volunteer homes can produce an explicitly small case
study; they cannot establish nationwide accuracy or apartment-specific coverage.

Actual usage is needed **only as the evaluation answer**, not as a new input that
ordinary HomePulse users must enter.

## Provider clarification text — prepared, not sent

> I am evaluating HomePulse, an academic electricity-planning prototype. Does the
> RBSA download include de-identified observed monthly electricity use linked to
> state, dwelling type, individual-unit floor area, solar status and anonymous
> household/building IDs? Please confirm the dates, completeness and calendarization
> of monthly values and whether apartment readings cover one unit rather than a
> whole building or common areas. We will compare already-frozen estimates against
> the observations. Please also clarify permission to publish aggregate errors and
> charts without redistributing household records.

Neither annual RECS labels, annual errors divided by twelve, state-level R² nor
successful software tests resolve this monthly evidence gap.
