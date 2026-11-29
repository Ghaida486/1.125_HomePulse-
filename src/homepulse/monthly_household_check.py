"""Frozen external monthly check; real labels are supplied only at scoring time.

This module does not train or tune the app. Fixture tests are not evidence of
household accuracy. Public UI uncertainty must not be enabled from these files.
"""
import hashlib
import math

import numpy as np
import pandas as pd

from .monthly import STATES, estimate_home, size_band
from .peer_matching import ProfileSupportError, SurveyProfileMatcher
from .refresh import seasonal_rows

PROFILE_COLUMNS = ["household_id", "cluster_id", "state", "home_type", "area_sqft", "month", "solar"]
LABEL_COLUMNS = ["household_id", "period_start", "period_end", "actual_kwh", "coverage_fraction", "basis"]
SEED = "HomePulse-external-monthly-20261129-v1"
MIN_CLUSTERS = 30


def digest(value):
    return hashlib.sha256((SEED + "|" + str(value)).encode()).hexdigest()


def validate_profiles(frame):
    if set(frame.columns) != set(PROFILE_COLUMNS) or frame.empty:
        raise ValueError("Use exactly the profile-template columns, without consumption labels.")
    g = frame.copy()
    if g.isna().any().any():
        raise ValueError("Profile fields cannot be missing; do not guess home characteristics.")
    for col in ["household_id", "cluster_id", "state", "month"]:
        g[col] = g[col].astype(str)
        if g[col].str.strip().ne(g[col]).any() or g[col].eq("").any():
            raise ValueError("Identifiers and categories must be nonempty, without surrounding spaces.")
    if not g.month.str.fullmatch(r"\d{4}-(0[1-9]|1[0-2])").all():
        raise ValueError("Month must be YYYY-MM.")
    if g.duplicated(["household_id", "month"]).any():
        raise ValueError("Duplicate household-month.")
    if not g.state.isin(STATES).all():
        raise ValueError("Use supported two-letter U.S. state codes.")
    for col in ["home_type", "area_sqft", "solar"]:
        if g[col].map(lambda x: isinstance(x, (bool, np.bool_))).any():
            raise ValueError("Numeric profile fields cannot be boolean.")
        g[col] = pd.to_numeric(g[col], errors="raise")
        if not np.isfinite(g[col]).all():
            raise ValueError("Numeric profile fields must be finite.")
    if not g.home_type.isin([1, 2, 3, 4, 5]).all() or not g.solar.isin([0, 1]).all():
        raise ValueError("Use documented house-type and solar codes.")
    g["home_type"] = g.home_type.astype(int)
    g.area_sqft.map(size_band)
    # A household denotes a stable unit/occupancy episode, not a moving person.
    static = ["cluster_id", "state", "home_type", "area_sqft", "solar"]
    if g.groupby("household_id")[static].nunique().gt(1).any().any():
        raise ValueError("Household identity has conflicting characteristics.")
    return g.sort_values(["household_id", "month"]).reset_index(drop=True)


def freeze_predictions(profiles, observations, survey_profiles):
    """Use the production estimator and past state inputs, without reading labels."""
    profiles = validate_profiles(profiles)
    obs = observations.copy()
    obs["date"] = pd.to_datetime(obs.date, format="ISO8601")
    if obs.duplicated(["state", "date"]).any():
        raise ValueError("Duplicate state-month inputs.")
    matcher = SurveyProfileMatcher(survey_profiles)
    forecast_cache = {}
    rows = []
    for r in profiles.to_dict("records"):
        split = "calibration" if int(digest(r["cluster_id"])[:16], 16) % 2 == 0 else "evaluation"
        result = dict(r, split=split, region=STATES[r["state"]]["region"], status="supported")
        if r["solar"]:
            rows.append(dict(result, status="solar_outside_app_population"))
            continue
        key = (r["state"], r["month"])
        if key not in forecast_cache:
            target = pd.Timestamp(r["month"])
            part = obs.loc[obs.state == r["state"]]
            try:
                forecast_cache[key] = pd.DataFrame(seasonal_rows(part, [target])) if not part.empty else None
            except KeyError:
                forecast_cache[key] = None
        forecasts = forecast_cache[key]
        if forecasts is None:
            rows.append(dict(result, status="missing_historical_state_inputs"))
            continue
        try:
            estimate = estimate_home({"profiles": survey_profiles, "forecasts": forecasts},
                r["state"], r["month"], r["home_type"], r["area_sqft"], matcher=matcher)
            result.update(predicted_kwh=estimate["estimate_kwh"], baseline_kwh=estimate["account_kwh"],
                factor=estimate["factor"], support_level=estimate["level"],
                support_n=estimate["sample_n"], support_effective_n=estimate["effective_n"],
                cutoff=estimate["latest_observation_month"])
        except ProfileSupportError:
            result["status"] = "insufficient_survey_support"
        rows.append(result)
    return pd.DataFrame(rows)


def validate_labels(frame, as_of):
    if set(frame.columns) != set(LABEL_COLUMNS) or frame.empty or frame.isna().any().any():
        raise ValueError("Use the nonempty actuals template with no missing fields.")
    g = frame.copy()
    g["household_id"] = g.household_id.astype(str)
    if g.household_id.eq("").any() or g.household_id.str.strip().ne(g.household_id).any():
        raise ValueError("Actuals require nonempty household IDs without surrounding spaces.")
    for c in ["period_start", "period_end"]:
        if not g[c].astype(str).str.fullmatch(r"\d{4}-\d{2}-\d{2}").all():
            raise ValueError("Period dates must use YYYY-MM-DD.")
        g[c] = pd.to_datetime(g[c], errors="raise")
    if not g.period_start.dt.is_month_start.all() or not (g.period_end == g.period_start + pd.offsets.MonthBegin(1)).all():
        raise ValueError("Use calendar months with an exclusive next-month end; do not prorate bills here.")
    if (g.period_end > pd.Timestamp(as_of)).any():
        raise ValueError("Actual periods cannot extend beyond the source retrieval date.")
    g["month"] = g.period_start.dt.strftime("%Y-%m")
    if g.duplicated(["household_id", "month"]).any():
        raise ValueError("Duplicate actual household-month.")
    for c in ["actual_kwh", "coverage_fraction"]:
        if g[c].map(lambda x: isinstance(x, (bool, np.bool_))).any():
            raise ValueError("Labels cannot be boolean.")
        g[c] = pd.to_numeric(g[c], errors="raise")
        if not np.isfinite(g[c]).all():
            raise ValueError("Actual usage and coverage must be finite.")
    if (g.actual_kwh < 0).any() or not g.coverage_fraction.between(0, 1).all():
        raise ValueError("Usage must be nonnegative and coverage must be between zero and one.")
    if not g.basis.isin(["metered_grid_import", "provider_calendarized_grid_import"]).all():
        raise ValueError("Labels must be observed imports or documented provider-calendarized imports; no annual/12 or simulated values.")
    return g


def metrics(frame, column):
    y = frame.actual_kwh.to_numpy(float)
    p = frame[column].to_numpy(float)
    error = p - y
    denominator = float(np.square(y-y.mean()).sum())
    return dict(rows=len(frame), households=frame.household_id.nunique(), clusters=frame.cluster_id.nunique(),
        mae_kwh=float(abs(error).mean()), rmse_kwh=float(np.sqrt(np.square(error).mean())),
        bias_kwh=float(error.mean()), r2=float(1-np.square(error).sum()/denominator) if denominator else None,
        within_20pct=float((abs(error[y > 0])/y[y > 0] <= .2).mean()) if (y > 0).any() else None,
        zero_actual_rows=int((y == 0).sum()))


def one_per_cluster(frame):
    """Choose a home-month per independent building/house before using its value."""
    return (frame.assign(_rank=[digest(f"{h}|{m}") for h, m in zip(frame.household_id, frame.month)])
            .sort_values(["cluster_id", "_rank"]).drop_duplicates("cluster_id"))


def interval_summary(frame, half_width):
    """Empirical coverage with a descriptive Wilson interval across clusters."""
    covered = ((frame.actual_kwh >= np.maximum(0, frame.predicted_kwh-half_width)) &
               (frame.actual_kwh <= frame.predicted_kwh+half_width))
    n = len(frame)
    rate = float(covered.mean())
    z = 1.959963984540054
    denom = 1 + z*z/n
    center = (rate + z*z/(2*n))/denom
    radius = z*math.sqrt(rate*(1-rate)/n + z*z/(4*n*n))/denom
    widths = frame.predicted_kwh+half_width-np.maximum(0, frame.predicted_kwh-half_width)
    return dict(clusters=n, empirical_coverage=rate,
                descriptive_95pct_wilson=[max(0, center-radius), min(1, center+radius)],
                mean_width_kwh=float(widths.mean()), small_sample=n < MIN_CLUSTERS)


def score_predictions(predictions, labels, as_of):
    actuals = validate_labels(labels, as_of)
    keys = ["household_id", "month"]
    extra = actuals.merge(predictions[keys], on=keys, how="left", indicator=True)
    if extra._merge.ne("both").any():
        raise ValueError("Actuals include households or months absent from the frozen predictions.")
    g = predictions.merge(actuals[keys+["actual_kwh", "coverage_fraction", "basis"]],
                          on=keys, how="left", validate="one_to_one")
    g["check_status"] = g.status
    supported = g.status.eq("supported")
    g.loc[supported & g.actual_kwh.isna(), "check_status"] = "actual_missing"
    # No completion of missing days or exclusion based on the size of an error.
    g.loc[supported & g.actual_kwh.notna() & g.coverage_fraction.ne(1), "check_status"] = "incomplete_month"
    eligible = g.loc[g.check_status.eq("supported")].copy()
    if eligible.empty:
        raise ValueError("No complete, supported months; no accuracy result can be produced.")
    if not np.isfinite(eligible[["predicted_kwh", "baseline_kwh"]]).all().all():
        raise ValueError("Frozen predictions must be finite.")
    cal = one_per_cluster(eligible.loc[eligible.split.eq("calibration")])
    test_all = eligible.loc[eligible.split.eq("evaluation")]
    test = one_per_cluster(test_all)
    if test.empty:
        raise ValueError("No evaluation clusters; do not search for a more favorable split.")
    if set(cal.cluster_id) & set(test.cluster_id):
        raise ValueError("Calibration and evaluation must not share buildings/house clusters.")
    primary = {name: metrics(test, col) for name, col in
               [("homepulse", "predicted_kwh"), ("state_account_baseline", "baseline_kwh")]}
    base_mae = primary["state_account_baseline"]["mae_kwh"]
    improvement = 1-primary["homepulse"]["mae_kwh"]/base_mae if base_mae else None
    grouped = []
    for field in ["home_type", "state", "region", "support_level", "basis"]:
        for value, part in test.groupby(field):
            grouped.append(dict(group=field, value=str(value),
                homepulse=metrics(part, "predicted_kwh"), baseline=metrics(part, "baseline_kwh"),
                small_sample=part.cluster_id.nunique() < MIN_CLUSTERS))
    interval = dict(status="insufficient_calibration_or_evaluation_clusters", nominal_coverage=.8,
                    calibration_clusters=len(cal), evaluation_clusters=len(test), application_enabled=False)
    if min(len(cal), len(test)) >= MIN_CLUSTERS:
        residual = np.sort(abs(cal.predicted_kwh-cal.actual_kwh))
        q = float(residual[min(len(cal), math.ceil((len(cal)+1)*.8))-1])
        interval.update(status="empirically_checked_in_this_sample", half_width_kwh=q,
                        evaluation=interval_summary(test, q), subgroups=[
                            dict(group=field, value=str(value), **interval_summary(part, q))
                            for field in ["home_type", "state", "region", "support_level", "basis"]
                            for value, part in test.groupby(field)])
    report = dict(status="external_retrospective_diagnostic", primary_sampling="one label-blind home-month per building/house cluster",
        accounting={str(k): int(v) for k, v in g.check_status.value_counts().items()},
        primary=primary, primary_small_sample=len(test) < MIN_CLUSTERS,
        relative_mae_improvement=improvement,
        prespecified_15pct_improvement_met=bool(improvement is not None and improvement >= .15),
        subgroup_errors=grouped, monthly_interval=interval,
        secondary_all_evaluation_months=metrics(test_all, "predicted_kwh"),
        national_monthly_accuracy_established=False,
        limitations=["Sample results do not establish nationwide or present-day accuracy.",
          "Calendarized bills are not exact calendar-month meter readings.",
          "RECS 2020 characteristics and later state revisions make this retrospective, not a vintage-correct historical deployment.",
          "These are unweighted sample diagnostics, not survey-weighted population estimates. Wilson bounds are descriptive, not survey-design intervals.",
          "Intervals assume comparable independent clusters; coverage must be reviewed by subgroup before any UI use."])
    return report, g
