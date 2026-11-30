"""Match DOE Raleigh units, freeze unchanged HomePulse predictions, then score bills.

Run with PYTHONPATH=src. Requires the public source workbook and study report in
data/external-monthly/source-review/oedi-5262. Raw addresses stay in that ignored
directory. Outputs are a small historical case study, not national validation.
"""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import sqlite3

import numpy as np
import openpyxl
import pandas as pd
import pdfplumber

from homepulse.billing_evaluation import freeze_bill_predictions, bill_metrics

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data/external-monthly/source-review/oedi-5262"
WORKBOOK = "ba04adsutilitybillanalysis-12.20.13.xlsx"
PDF = "air_distribution_retrofit.pdf"
PROTOCOL = ROOT / "docs/raleigh-billing-evaluation.md"
DATABASE = ROOT / "data/homepulse_monthly.sqlite"
SOURCE_URL = "https://data.openei.org/submissions/5262"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def write_json(path, obj):
    path.write_text(json.dumps(obj, indent=2, allow_nan=False) + "\n")


def extract_profiles(source):
    rows = []
    pattern = (r"(\d{4}(?: #\d{3})?)\s+(Berkshire|Terrace Park|Winter Place)\s+"
               r"([BT])\s+([12])\s+(\d{3,4})\s+(\d+)\s+([HA])")
    with pdfplumber.open(source / PDF) as report:
        for page_index in (40, 41, 42):
            for match in re.finditer(pattern, report.pages[page_index].extract_text()):
                unit, street, dev, floors, area, volume, treatment = match.groups()
                rows.append(dict(source_unit=unit.replace(" #", "-"), source_street=street,
                    development=dev, stories=int(floors), area_sqft=int(area),
                    volume_ft3=int(volume), treatment=treatment, pdf_page=page_index+1,
                    state="NC", home_type=3))
    profiles = pd.DataFrame(rows).sort_values("source_unit").reset_index(drop=True)
    if len(profiles) != 40 or profiles.source_unit.duplicated().any():
        raise ValueError("The expected 40 unique field-study profiles were not extracted.")
    profiles["household_id"] = [f"R{i:02d}" for i in range(1, 41)]
    # Reported field areas, not the different BEopt example-model dimensions.
    checked = {"8405": 1025, "8401": 1122, "6701": 915, "6715": 978, "6602": 979}
    for unit, area in checked.items():
        if profiles.set_index("source_unit").loc[unit, "area_sqft"] != area:
            raise ValueError("Field-profile cross-check failed.")
    return profiles


def prepare(source, run):
    if run.exists():
        raise ValueError("Use a new run directory; do not overwrite a frozen run.")
    profiles = extract_profiles(source)
    workbook = openpyxl.load_workbook(source / WORKBOOK, read_only=True, data_only=True)
    sheet_lookup = {}
    for sheet in workbook.worksheets[2:]:
        unit = re.match(r"\d{4}(?:-\d{3})?", sheet.title)
        if not unit or unit.group() in sheet_lookup:
            raise ValueError("Unrecognized or ambiguous unit sheet.")
        sheet_lookup[unit.group()] = sheet
    requests, ledger = [], []
    for home in profiles.to_dict("records"):
        sheet = sheet_lookup.get(home["source_unit"])
        base = {k: home[k] for k in ["household_id", "state", "home_type", "area_sqft"]}
        if sheet is None:
            ledger.append(dict(household_id=home["household_id"], reason="no_workbook_sheet", records=0))
            continue
        # Only the explicitly labeled raw electricity-bill block; never therms,
        # normalized cooling, or an ambiguous unlabeled date/value series.
        header = [sheet.cell(3, c).value for c in (10, 11, 12)]
        if header != ["End Date", "Start Date", "kWHr"]:
            ledger.append(dict(household_id=home["household_id"],
                reason="no_explicit_electricity_start_end_kwh_block", records=0))
            continue
        earlier = 0
        for row in range(4, sheet.max_row+1):
            end, start = sheet.cell(row, 10).value, sheet.cell(row, 11).value
            # Do not retrieve actual kWh until the separate score step.
            if not isinstance(start, datetime) or not isinstance(end, datetime):
                continue
            if end <= start:
                ledger.append(dict(household_id=home["household_id"], reason="invalid_dates", records=1))
                continue
            if start < datetime(2013, 1, 1):
                earlier += 1
                continue
            requests.append(dict(**base, bill_id=f"{home['household_id']}-row-{row}",
                period_start=start.date().isoformat(), period_end=end.date().isoformat(),
                source_sheet=sheet.title, source_row=row))
        ledger.append(dict(household_id=home["household_id"],
            reason="before_three_year_history_available", records=earlier))
    workbook.close()
    requests = pd.DataFrame(requests).sort_values(["household_id", "period_start"])
    if requests.empty:
        raise ValueError("No matched billing periods.")
    run.mkdir(parents=True)
    profiles.to_csv(run/"private-home-mapping.csv", index=False)
    requests.to_csv(run/"private-periods.csv", index=False)
    pd.DataFrame(ledger).to_csv(run/"exclusions-before-scoring.csv", index=False)
    write_json(run/"source-manifest.json", dict(source_url=SOURCE_URL,
        license="CC BY 4.0", source_files={f: sha(source/f) for f in (PDF, WORKBOOK)},
        metadata_basis="Appendix B field-study rows, PDF pages 41–43",
        solar_status="Not explicitly recorded per unit; non-solar scope is assumed, not verified.",
        date_convention="[start,end), matching source kWh/day denominator",
        protocol_sha256=sha(PROTOCOL), prepared_at=datetime.now(timezone.utc).isoformat()))
    print(f"Matched {len(profiles)} profiles; {len(requests)} billing requests from {requests.household_id.nunique()} units.")


def freeze(run):
    if (run/"freeze-manifest.json").exists():
        raise ValueError("Predictions are already frozen.")
    periods = pd.read_csv(run/"private-periods.csv")
    with sqlite3.connect(f"file:{DATABASE}?mode=ro", uri=True) as con:
        observations = pd.read_sql_query("SELECT state,date,sales_mwh,customers FROM monthly_observations", con)
        survey = pd.read_sql_query("SELECT * FROM profiles", con)
    requests = periods.drop(columns=["source_sheet", "source_row"])
    predicted, contributions = freeze_bill_predictions(requests, observations, survey)
    predicted.to_csv(run/"predictions-before-actuals.csv", index=False)
    contributions.to_csv(run/"monthly-prediction-contributions.csv", index=False)
    files = ["monthly.py", "peer_matching.py", "refresh.py", "billing_evaluation.py"]
    write_json(run/"freeze-manifest.json", dict(
        frozen_at=datetime.now(timezone.utc).isoformat(), method="same_month_three_year_mean_plus_RECS_profile",
        database_sha256=sha(DATABASE), protocol_sha256=sha(PROTOCOL),
        implementation_sha256={f: sha(ROOT/"src/homepulse"/f) for f in files},
        runner_sha256=sha(__file__),
        source_manifest_sha256=sha(run/"source-manifest.json"),
        private_mapping_sha256=sha(run/"private-home-mapping.csv"),
        private_periods_sha256=sha(run/"private-periods.csv"),
        predictions_sha256=sha(run/"predictions-before-actuals.csv"),
        contributions_sha256=sha(run/"monthly-prediction-contributions.csv"),
        household_consumption_used_as_input=False, model_tuned_on_source=False,
        earlier_source_inspection_exposed_example_labels=True))
    print("Frozen predictions:", predicted.status.value_counts().to_dict())


def score(source, run, out):
    if out.exists():
        raise ValueError("Use a new report directory; retain previous results.")
    manifest = json.loads((run/"freeze-manifest.json").read_text())
    provenance = json.loads((run/"source-manifest.json").read_text())
    checks = [(PROTOCOL, manifest["protocol_sha256"]),
        (run/"predictions-before-actuals.csv", manifest["predictions_sha256"]),
        (run/"private-periods.csv", manifest["private_periods_sha256"]),
        (run/"private-home-mapping.csv", manifest["private_mapping_sha256"]),
        (run/"source-manifest.json", manifest["source_manifest_sha256"]),
        (run/"monthly-prediction-contributions.csv", manifest["contributions_sha256"]),
        (Path(__file__), manifest["runner_sha256"])]
    checks += [(source/f, h) for f, h in provenance["source_files"].items()]
    checks += [(ROOT/"src/homepulse"/f, h) for f, h in manifest["implementation_sha256"].items()]
    if any(sha(p) != h for p, h in checks):
        raise ValueError("Frozen input or implementation changed; investigate before scoring.")
    pred = pd.read_csv(run/"predictions-before-actuals.csv")
    periods = pd.read_csv(run/"private-periods.csv")
    profiles = pd.read_csv(run/"private-home-mapping.csv")
    workbook = openpyxl.load_workbook(source/WORKBOOK, read_only=True, data_only=True)
    actuals = []
    for r in periods.to_dict("records"):
        sheet = workbook[r["source_sheet"]]
        value = sheet.cell(r["source_row"], 12).value
        if not isinstance(value, (int, float)) or isinstance(value, bool) or not np.isfinite(value) or value < 0:
            actuals.append(dict(bill_id=r["bill_id"], actual_kwh=None, label_status="invalid_or_missing_label"))
        else:
            actuals.append(dict(bill_id=r["bill_id"], actual_kwh=float(value), label_status="observed_bill"))
    workbook.close()
    detail = pred.merge(pd.DataFrame(actuals), on="bill_id", validate="one_to_one")
    detail = detail.merge(profiles[["household_id", "stories", "development", "treatment"]],
        on="household_id", validate="many_to_one")
    detail["eligible"] = detail.status.eq("supported") & detail.label_status.eq("observed_bill")
    good = detail.loc[detail.eligible].copy()
    if good.empty:
        raise ValueError("No eligible observations; cannot produce an accuracy claim.")
    good["homepulse_error_kwh"] = good.predicted_kwh-good.actual_kwh
    good["baseline_error_kwh"] = good.baseline_kwh-good.actual_kwh
    home = bill_metrics(good, "predicted_kwh")
    base = bill_metrics(good, "baseline_kwh")
    improvement = 1-home["household_mean_mae_kwh"]/base["household_mean_mae_kwh"]
    groups = []
    for field in ["size_band", "stories", "development", "support_level", "period_end"]:
        for value, part in good.groupby(field):
            groups.append(dict(group=field, value=str(value),
                homepulse=bill_metrics(part,"predicted_kwh"), baseline=bill_metrics(part,"baseline_kwh")))
    household_rows = []
    for household_id, part in good.groupby("household_id"):
        a, b = bill_metrics(part,"predicted_kwh"), bill_metrics(part,"baseline_kwh")
        household_rows.append(dict(household_id=household_id, area_sqft=int(part.area_sqft.iloc[0]),
            stories=int(part.stories.iloc[0]), development=part.development.iloc[0],
            bills=len(part), actual_mean_kwh=a["mean_actual_kwh"],
            predicted_mean_kwh=float(part.predicted_kwh.mean()), homepulse_mae_kwh=a["mae_kwh"],
            baseline_mae_kwh=b["mae_kwh"], homepulse_bias_kwh=a["bias_kwh"]))
    report = dict(status="conditional_external_historical_billing_period_case_study",
        source_url=SOURCE_URL, study_profiles=len(profiles), requests=len(pred),
        eligible_homes=good.household_id.nunique(), eligible_bills=len(good),
        period_start=good.period_start.min(), period_end=good.period_end.max(),
        billing_days=sorted(int(x) for x in good.billing_days.unique()),
        homepulse=home, state_account_baseline=base, relative_mae_improvement=improvement,
        prespecified_15pct_improvement_met=bool(improvement >= .15),
        groups=groups, support_counts=good.groupby("support_level").household_id.nunique().to_dict(),
        scoring_exclusions=int((~detail.eligible).sum()),
        no_model_training_or_tuning=True, household_usage_input=False,
        validated_monthly_prediction_interval=False, national_monthly_accuracy_established=False,
        limitations=[
            "One historical North Carolina retrofit study, two developments, one mapped home type.",
            "Early-2013 billing periods only; not an annual or summer evaluation.",
            "Actual kWh is unchanged; date-aligned predictions assume uniform use within each month.",
            "Individual solar status and complete occupancy histories are not provided.",
            "No independent new meter audit; labels are the study workbook's reported utility totals.",
            "RECS 2020 profile factors and revised state history make this retrospective, not a vintage-correct backtest.",
            "Repeated bills and neighboring units are correlated; no population confidence interval is estimated.",
            "This is not evidence for Massachusetts or all apartment types, and does not establish monthly interval coverage."
        ], freeze_manifest=manifest)
    out.mkdir(parents=True)
    write_json(out/"metrics.json", report)
    good.to_csv(out/"bill-comparisons.csv", index=False)
    pd.DataFrame(household_rows).to_csv(out/"errors-by-home.csv", index=False)
    detail.to_csv(run/"scoring-accounting.csv", index=False)
    metadata_cols = ["household_id", "state", "home_type", "area_sqft", "stories", "development", "pdf_page"]
    profiles[metadata_cols].to_csv(out/"matched-home-details.csv", index=False)
    (out/"exclusions-before-scoring.csv").write_bytes((run/"exclusions-before-scoring.csv").read_bytes())
    write_json(out/"freeze-receipt.json", manifest)
    print(json.dumps({k:report[k] for k in ["eligible_homes","eligible_bills","homepulse","state_account_baseline","relative_mae_improvement"]}, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["prepare", "freeze", "score"])
    parser.add_argument("--source", type=Path, default=SOURCE)
    parser.add_argument("--run", type=Path, required=True)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    if args.action == "prepare": prepare(args.source,args.run)
    elif args.action == "freeze": freeze(args.run)
    else:
        if args.out is None: parser.error("score requires --out")
        score(args.source,args.run,args.out)


if __name__ == "__main__":
    main()
