"""Retrospective bill alignment for fixed HomePulse predictions; no fitting.

Actual bill kWh is never prorated. Predictions assume uniform daily consumption
within each calendar month. This does not create exact monthly meter labels.
"""
import numpy as np
import pandas as pd

from .monthly import estimate_home
from .peer_matching import SurveyProfileMatcher, ProfileSupportError
from .refresh import seasonal_rows


def billing_segments(start, end):
    start, end = pd.Timestamp(start), pd.Timestamp(end)
    if pd.isna(start) or pd.isna(end) or start >= end:
        raise ValueError("Bill must have valid, increasing dates.")
    if start != start.normalize() or end != end.normalize():
        raise ValueError("Bill dates must be whole days.")
    result = []
    cursor = start
    while cursor < end:
        month = cursor.replace(day=1)
        stop = min(end, month + pd.offsets.MonthBegin(1))
        days = (stop - cursor).days
        result.append(dict(month=month.strftime("%Y-%m"), overlap_days=days,
                           days_in_month=month.days_in_month,
                           fraction=days / month.days_in_month))
        cursor = stop
    assert sum(r["overlap_days"] for r in result) == (end-start).days
    return result


def freeze_bill_predictions(requests, observations, survey_profiles):
    """Predict from home/date fields only and retain every request's status."""
    columns = {"bill_id", "household_id", "state", "home_type", "area_sqft",
               "period_start", "period_end"}
    if set(requests.columns) != columns or requests.empty or requests.isna().any().any():
        raise ValueError("Use only complete bill IDs, home details, and bill dates; no usage labels.")
    if requests.bill_id.duplicated().any():
        raise ValueError("Duplicate bill ID.")
    if requests.groupby("household_id")[["state", "home_type", "area_sqft"]].nunique().gt(1).any().any():
        raise ValueError("Conflicting characteristics for the same unit.")
    for _, part in requests.groupby("household_id"):
        part = part.sort_values("period_start")
        if (pd.to_datetime(part.period_start).iloc[1:].to_numpy() <
                pd.to_datetime(part.period_end).iloc[:-1].to_numpy()).any():
            raise ValueError("Overlapping bills for the same unit.")
    obs = observations.copy()
    obs["date"] = pd.to_datetime(obs.date)
    if obs.duplicated(["state", "date"]).any():
        raise ValueError("Duplicate state observations.")
    matcher = SurveyProfileMatcher(survey_profiles)
    cache, output, contributions = {}, [], []
    for r in requests.to_dict("records"):
        segments = billing_segments(r["period_start"], r["period_end"])
        row = dict(r, status="supported", predicted_kwh=0., baseline_kwh=0.,
                   billing_days=sum(s["overlap_days"] for s in segments))
        parts = []
        for segment in segments:
            month = segment["month"]
            key = (r["state"], month)
            if key not in cache:
                try:
                    cache[key] = pd.DataFrame(seasonal_rows(
                        obs.loc[obs.state.eq(r["state"])], [pd.Timestamp(month)]))
                except KeyError:
                    cache[key] = None
            if cache[key] is None or cache[key].empty:
                row["status"] = "missing_historical_state_inputs"
                break
            try:
                value = estimate_home({"profiles": survey_profiles, "forecasts": cache[key]},
                    r["state"], month, int(r["home_type"]), r["area_sqft"], matcher=matcher)
            except ProfileSupportError:
                row["status"] = "insufficient_survey_support"
                break
            home = value["estimate_kwh"] * segment["fraction"]
            base = value["account_kwh"] * segment["fraction"]
            row["predicted_kwh"] += home
            row["baseline_kwh"] += base
            row.update(factor=value["factor"], support_level=value["level"],
                support_n=value["sample_n"], support_effective_n=value["effective_n"],
                size_band=value["size_band"])
            parts.append(dict(bill_id=r["bill_id"], **segment,
                month_home_kwh=value["estimate_kwh"], month_account_kwh=value["account_kwh"],
                predicted_contribution_kwh=home, baseline_contribution_kwh=base,
                state_cutoff=value["latest_observation_month"]))
        if row["status"] != "supported":
            row.update(predicted_kwh=None, baseline_kwh=None)
        else:
            contributions.extend(parts)
        output.append(row)
    return pd.DataFrame(output), pd.DataFrame(contributions)


def bill_metrics(frame, column):
    if frame.empty:
        raise ValueError("No eligible bills.")
    y, p = frame.actual_kwh.to_numpy(float), frame[column].to_numpy(float)
    if not np.isfinite(y).all() or not np.isfinite(p).all() or (y < 0).any():
        raise ValueError("Actuals must be finite, nonnegative; predictions must be finite.")
    error = p-y
    denominator = float(np.square(y-y.mean()).sum())
    home_mae = pd.DataFrame({"household_id": frame.household_id.to_numpy(),
                            "absolute_error": abs(error)}).groupby("household_id").absolute_error.mean()
    return dict(bills=len(frame), homes=frame.household_id.nunique(),
        household_mean_mae_kwh=float(home_mae.mean()), mae_kwh=float(abs(error).mean()),
        rmse_kwh=float(np.sqrt(np.square(error).mean())), bias_kwh=float(error.mean()),
        r2=float(1-np.square(error).sum()/denominator) if denominator > 0 else None,
        within_20pct=float((abs(error[y>0])/y[y>0] <= .2).mean()) if (y>0).any() else None,
        mean_actual_kwh=float(y.mean()))
