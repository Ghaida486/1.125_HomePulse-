"""Synthetic fixtures test evaluator behavior, never household accuracy."""
import json
import sqlite3
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from homepulse.monthly import estimate_home
from homepulse.monthly_household_check import (
    digest, freeze_predictions, score_predictions, validate_labels, validate_profiles,
)

ROOT = Path(__file__).resolve().parents[1]


def profiles():
    return pd.DataFrame([dict(household_id="synthetic-01", cluster_id="building-01",
        state="MA", home_type=2, area_sqft=1800, month="2026-11", solar=0)])


def synthetic_score_inputs():
    rows = []
    labels = []
    for i in range(160):
        cluster = f"synthetic-building-{i}"
        split = "calibration" if int(digest(cluster)[:16], 16) % 2 == 0 else "evaluation"
        # Two homes in a building and two months must never count as four
        # independent clusters in the primary check.
        for unit in range(2):
            home = f"synthetic-{i}-{unit}"
            for month, end in [("2021-01", "2021-02-01"), ("2021-02", "2021-03-01")]:
                rows.append(dict(household_id=home, cluster_id=cluster, month=month,
                    split=split, status="supported", state="WA", region="West",
                    home_type=5, support_level="region", predicted_kwh=500.0,
                    baseline_kwh=600.0))
                labels.append(dict(household_id=home, period_start=month+"-01",
                    period_end=end, actual_kwh=500.0+(i % 25), coverage_fraction=1.0,
                    basis="metered_grid_import"))
    return pd.DataFrame(rows), pd.DataFrame(labels)


def test_freeze_matches_production_and_ignores_future_state_values():
    database = ROOT/"data/homepulse_monthly.sqlite"
    if not database.exists():
        pytest.skip("Rebuild local SQLite for the production-data integration check")
    with sqlite3.connect(f"file:{database}?mode=ro", uri=True) as con:
        obs = pd.read_sql_query("SELECT * FROM monthly_observations", con)
        survey = pd.read_sql_query("SELECT * FROM profiles", con)
    frozen = freeze_predictions(profiles(), obs, survey)
    row = frozen.iloc[0]
    assert row.status == "supported"
    target = pd.Timestamp("2026-11-01")
    dates = [target-pd.DateOffset(years=k) for k in [1, 2, 3]]
    values = obs.loc[obs.state.eq("MA") & pd.to_datetime(obs.date).isin(dates), "sales_mwh"]
    accounts = obs.loc[obs.state.eq("MA") & pd.to_datetime(obs.date).eq("2026-08-01"), "customers"].iloc[0]
    forecast = pd.DataFrame([dict(state="MA", month="2026-11", seasonal_mean_mwh=values.mean(),
        customer_count_assumption=accounts, latest_observation_month="2026-08", training_target_end="2026-08")])
    direct = estimate_home({"profiles": survey, "forecasts": forecast}, "MA", "2026-11", 2, 1800)
    assert row.predicted_kwh == pytest.approx(direct["estimate_kwh"])
    assert row.baseline_kwh == pytest.approx(direct["account_kwh"])
    # Add extreme later records; they must not influence a historical request.
    future = obs.loc[obs.state.eq("MA")].tail(1).copy()
    future["date"] = "2026-11-01"
    future[["sales_mwh", "customers"]] = 10**12
    pd.testing.assert_frame_equal(frozen, freeze_predictions(profiles(), pd.concat([obs, future]), survey))


@pytest.mark.parametrize("mode", ["answer_column", "duplicate", "conflicting_size", "unknown_solar", "building_area"])
def test_profiles_reject_ambiguous_or_answer_containing_inputs(mode):
    p = profiles()
    if mode == "answer_column":
        p["actual_kwh"] = 400
    if mode == "duplicate":
        p = pd.concat([p, p])
    if mode == "conflicting_size":
        other = p.copy(); other["area_sqft"] = 2000; other["month"] = "2026-10"
        p = pd.concat([p, other])
    if mode == "unknown_solar":
        p["solar"] = np.nan
    if mode == "building_area":
        p["area_sqft"] = 100000
    with pytest.raises(ValueError):
        validate_profiles(p)


@pytest.mark.parametrize("mode", ["negative", "annual_divided", "noncalendar", "duplicate", "future", "no_id"])
def test_labels_require_usable_observations(mode):
    _, labels = synthetic_score_inputs(); labels = labels.iloc[[0]].copy()
    if mode == "negative": labels["actual_kwh"] = -1
    if mode == "annual_divided": labels["basis"] = "annual_kwh_divided_by_twelve"
    if mode == "noncalendar": labels["period_start"] = "2021-01-15"
    if mode == "duplicate": labels = pd.concat([labels, labels])
    if mode == "future": labels["period_end"] = "2030-02-01"; labels["period_start"] = "2030-01-01"
    if mode == "no_id": labels["household_id"] = " "
    with pytest.raises(ValueError):
        validate_labels(labels, "2026-11-29")


def test_calibration_never_reads_evaluation_errors_and_cluster_counts_are_honest():
    p, labels = synthetic_score_inputs()
    report, _ = score_predictions(p, labels, "2026-11-29")
    n = p.loc[p.split.eq("evaluation"), "cluster_id"].nunique()
    assert report["primary"]["homepulse"]["rows"] == n
    assert report["secondary_all_evaluation_months"]["rows"] == n*4
    changed = labels.copy()
    test_ids = p.loc[p.split.eq("evaluation"), "household_id"]
    changed.loc[changed.household_id.isin(test_ids), "actual_kwh"] += 10000
    worse, _ = score_predictions(p, changed, "2026-11-29")
    assert report["monthly_interval"]["half_width_kwh"] == worse["monthly_interval"]["half_width_kwh"]
    assert worse["monthly_interval"]["evaluation"]["empirical_coverage"] == 0
    assert worse["primary"]["homepulse"]["mae_kwh"] > report["primary"]["homepulse"]["mae_kwh"]
    assert not report["monthly_interval"]["application_enabled"]
    assert not report["national_monthly_accuracy_established"]
    json.dumps(report, allow_nan=False)


def test_exclusions_and_zero_usage_are_accounted_for_without_error_trimming():
    p, labels = synthetic_score_inputs()
    p.loc[0, "status"] = "insufficient_survey_support"
    labels.loc[1, "coverage_fraction"] = .9
    labels = labels.drop(2)
    labels["actual_kwh"] = 0
    report, accounting = score_predictions(p, labels, "2026-11-29")
    assert report["accounting"]["insufficient_survey_support"] == 1
    assert report["accounting"]["incomplete_month"] == 1
    assert report["accounting"]["actual_missing"] == 1
    assert sum(report["accounting"].values()) == len(p) == len(accounting)
    primary = report["primary"]["homepulse"]
    assert primary["zero_actual_rows"] == primary["rows"]
    assert primary["mae_kwh"] == 500
    assert primary["r2"] is None and primary["within_20pct"] is None


def test_no_range_for_small_sample_and_unknown_actuals_rejected():
    p, labels = synthetic_score_inputs()
    ids = p.loc[p.split.eq("evaluation"), "household_id"].unique()[:4]
    smallp = p.loc[p.household_id.isin(ids)]
    smalllabels = labels.loc[labels.household_id.isin(ids)]
    report, _ = score_predictions(smallp, smalllabels, "2026-11-29")
    assert report["monthly_interval"]["status"] == "insufficient_calibration_or_evaluation_clusters"
    assert "half_width_kwh" not in report["monthly_interval"]
    with pytest.raises(ValueError, match="absent"):
        score_predictions(smallp, labels, "2026-11-29")


def test_cluster_cannot_leak_between_calibration_and_evaluation():
    p, labels = synthetic_score_inputs()
    cluster = p.loc[p.split.eq("calibration"), "cluster_id"].iloc[0]
    p.loc[p.cluster_id.eq(cluster) & p.month.eq("2021-02"), "split"] = "evaluation"
    with pytest.raises(ValueError, match="must not share"):
        score_predictions(p, labels, "2026-11-29")


def test_two_step_cli_freezes_without_actuals_and_rejects_tampering(tmp_path):
    """An entirely synthetic local database exercises CLI files and checksums."""
    database = tmp_path/"synthetic.sqlite"
    survey = pd.DataFrame([dict(survey_id=i, state="MA", region="Northeast",
        home_type=2, size_band="1,500–1,999 sq ft", weight=1, kwh=6000) for i in range(80)])
    obs = pd.DataFrame([dict(state="MA", date=str(d), sales_mwh=1000, customers=1000)
        for d in pd.date_range("2017-01-01", "2021-01-01", freq="MS")])
    with sqlite3.connect(database) as con:
        survey.to_sql("profiles", con, index=False)
        obs.to_sql("monthly_observations", con, index=False)
    p = profiles(); p["month"] = "2021-01"
    cluster = next(f"synthetic-building-{i}" for i in range(100)
        if int(digest(f"synthetic-building-{i}")[:16], 16) % 2 == 1)
    p["cluster_id"] = cluster
    profile_path = tmp_path/"profiles.csv"; p.to_csv(profile_path, index=False)
    source = dict(provider="SYNTHETIC SOFTWARE TEST ONLY", url="https://example.invalid",
        permission_or_license="Synthetic fixture", geographic_scope="Synthetic MA",
        retrieved_on="2026-11-29", calendarization_notes="No real bills used",
        external_households_not_used_in_recs_profile_build=True,
        outcomes_not_used_to_select_this_model=True, unit_metering_confirmed=True)
    source_path = tmp_path/"source.json"; source_path.write_text(json.dumps(source))
    run = tmp_path/"run"
    def command(*args):
        return subprocess.run([sys.executable, "scripts/check_monthly_households.py", *map(str, args)],
            cwd=ROOT, capture_output=True, text=True)
    frozen = command("freeze", "--profiles", profile_path, "--source", source_path,
                     "--database", database, "--out", run)
    assert frozen.returncode == 0, frozen.stderr
    manifest = json.loads((run/"freeze-manifest.json").read_text())
    assert manifest["labels_read"] is False and not (run/"report.json").exists()
    labels = pd.DataFrame([dict(household_id="synthetic-01", period_start="2021-01-01",
        period_end="2021-02-01", actual_kwh=800, coverage_fraction=1, basis="metered_grid_import")])
    actuals = tmp_path/"actuals.csv"; labels.to_csv(actuals, index=False)
    pred = run/"predictions-before-actuals.csv"
    original = pred.read_bytes(); pred.write_bytes(original+b"\n")
    tampered = command("score", "--run", run, "--actuals", actuals)
    assert tampered.returncode != 0 and "Frozen predictions were changed" in tampered.stderr
    pred.write_bytes(original)
    scored = command("score", "--run", run, "--actuals", actuals)
    assert scored.returncode == 0, scored.stderr
    report = json.loads((run/"report.json").read_text())
    assert report["primary"]["homepulse"]["mae_kwh"] == pytest.approx(200)
    assert not report["monthly_interval"]["application_enabled"]
    repeat = command("score", "--run", run, "--actuals", actuals)
    assert repeat.returncode != 0 and "already been scored" in repeat.stderr
