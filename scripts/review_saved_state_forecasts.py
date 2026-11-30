"""Score unchanged saved forecasts against a newly available state month; no training."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

METHODS = {"Seasonal average": "seasonal_mean_mwh", "XGBoost": "xgboost_mwh"}


def score_month(saved, observations, month, states):
    forecasts = saved.loc[saved.month.eq(month)].copy()
    actual = observations.loc[observations.date.str[:7].eq(month)].copy()
    for frame in (forecasts, actual):
        if frame.state.duplicated().any() or set(frame.state) != set(states):
            raise ValueError("Require exactly one row per state/DC in each input; no dropping states.")
    if not (forecasts.latest_observation_month < month).all():
        raise ValueError("Saved forecast input cutoff must precede the target month.")
    joined = forecasts.merge(actual[["state", "sales_mwh"]], on="state", validate="one_to_one")
    values = joined[["sales_mwh", *METHODS.values()]].to_numpy(float)
    if not np.isfinite(values).all() or (values < 0).any() or values[:, 0].sum() <= 0:
        raise ValueError("Require finite nonnegative electricity quantities and a positive actual total.")
    metrics = []
    for method, column in METHODS.items():
        error = joined[column] - joined.sales_mwh
        joined[column + "_absolute_error_mwh"] = abs(error)
        metrics.append(dict(method=method, n=len(joined), mae_mwh=float(abs(error).mean()),
                            wape=float(abs(error).sum() / joined.sales_mwh.sum()),
                            bias_mwh=float(error.mean())))
    joined["lower_absolute_error"] = np.where(
        joined.seasonal_mean_mwh_absolute_error_mwh < joined.xgboost_mwh_absolute_error_mwh,
        "Seasonal average", np.where(
            joined.seasonal_mean_mwh_absolute_error_mwh == joined.xgboost_mwh_absolute_error_mwh,
            "Tie", "XGBoost"))
    return joined.sort_values("state"), metrics


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--forecasts", type=Path, required=True)
    p.add_argument("--observations", type=Path, required=True)
    p.add_argument("--snapshot", type=Path, required=True)
    p.add_argument("--month", required=True)
    p.add_argument("--out", type=Path, required=True)
    args = p.parse_args()
    snapshot = json.loads(args.snapshot.read_text())
    rows, metrics = score_month(pd.read_csv(args.forecasts), pd.read_csv(args.observations),
                               args.month, snapshot["states"])
    args.out.mkdir(parents=True, exist_ok=True)
    rows.to_csv(args.out / "september-state-errors.csv", index=False)
    result = {"target_month": args.month, "metrics": metrics,
              "wins": rows.lower_absolute_error.value_counts().to_dict(),
              "saved_forecasts_sha256": hashlib.sha256(args.forecasts.read_bytes()).hexdigest(),
              "observations_sha256": hashlib.sha256(args.observations.read_bytes()).hexdigest(),
              "rows_excluded": 0, "retrained": False,
              "limits": "One new target month, 51 related state/DC observations; not 51 independent time periods. No per-state R2 from one observation. Not household validation."}
    (args.out / "september-review.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
