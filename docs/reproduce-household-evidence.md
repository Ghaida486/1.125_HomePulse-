# Reproduce the household evidence

The annual held-out diagnostic, the Raleigh external case study and the subsequent
heating experiment answer different questions. Their results must remain separate.

## Check the saved bill-level scores without dependencies

From the repository root:

```bash
python3 scripts/check_household_evidence.py
```

This recalculates MAE, RMSE, signed bias and R² from all 135 bills, checks the baseline
and all four experiment variants on the same cases, verifies matching dates/IDs and
checks the anonymous aggregate summary published with the website. It neither fits a
model nor proves that the dataset represents other homes.

## Recalculate all four variants

Install the project in an isolated environment as described in [setup](setup.md).
Download the official [RECS 2020 v7 CSV](https://www.eia.gov/consumption/residential/data/2020/csv/recs2020_public_v7.csv).
Then, from the repository root:

```bash
PYTHONPATH=src python experiments/heating-monthly-20261129/reproduce.py \
  --recs /absolute/path/to/recs2020_public_v7.csv \
  --out /tmp/homepulse-household-replay
```

Choose a new output folder. The runner refuses an existing one. It checks the RECS
source hash, rebuilds the 17,851 reference profiles, reads the included original EIA
state workbook with sales **and account counts**, and checks the two included
monthly end-use workbooks against their source manifest. Anonymous home/date/fuel
requests are the only evaluated-household inputs. Predictions are written before
actual bills are joined. All 540 predictions (four variants × 135 bills) must match
the preserved run. No local SQLite database or unit/address mapping is required.
This is a reproducibility replay of inspected data, not a new independent test.

The original frozen protocol and run scripts are preserved. The new portable
runner does not replace their original timestamps or receipts. Historical receipts
contain source paths from the development machine; those are provenance, not
required installation locations.

## Source and scope

- [DOE/OpenEI study 5262](https://data.openei.org/submissions/5262), DOI
  10.25984/2204238: published field report and utility-bill workbook. The source
  is CC BY 4.0. Derived anonymous results retain this attribution. Unit/address
  crosswalks and original provider files are not part of the upload.
- EIA RECS 2020 reference microdata, final survey weights and annual end-use fields.
- Included EIA CE8.2/CE8.3 monthly electricity tables in
  `data/sources/recs-monthly-2020/`, with official URLs and SHA-256 values in
  `source-manifest.json`. Suppressed regional heating values trigger the documented
  national-shape fallback; rounded asterisks are treated as zero in the experiment.

Only 27 attached gas-heated Raleigh homes have eligible, explicitly dated electricity
bills. The 135 bills last 27–34 days between January and May 2013. They do not test
large apartment buildings, all seasons, or all states. Reference profiles from 2020
are applied retrospectively, so this is not an as-issued 2013 forecast.

## Decision

The current household calculation remains in the app. The fuel/monthly-shape
candidate reduced MAE from 265.7 to 220.3 kWh/bill on this development retest, but
R² remained negative and errors increased in the final two periods. A new independent
cohort is needed before selecting it for production. No monthly prediction interval
has been validated. See the [complete report and plots](../reports/heating-monthly-20261129/report.md)
and the [unchanged original case study](../reports/raleigh-billing-evaluation-20261129/report.md).
