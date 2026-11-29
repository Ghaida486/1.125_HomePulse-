"""Two-step external monthly evaluation: freeze predictions, then reveal actuals."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from importlib.metadata import version
from pathlib import Path
import sqlite3

import pandas as pd

from homepulse.monthly_household_check import freeze_predictions, score_predictions, SEED

ROOT = Path(__file__).resolve().parents[1]


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="action", required=True)
    freeze = sub.add_parser("freeze")
    freeze.add_argument("--profiles", type=Path, required=True)
    freeze.add_argument("--source", type=Path, required=True)
    freeze.add_argument("--database", type=Path, default=ROOT/"data/homepulse_monthly.sqlite")
    freeze.add_argument("--out", type=Path, required=True)
    score = sub.add_parser("score")
    score.add_argument("--run", type=Path, required=True)
    score.add_argument("--actuals", type=Path, required=True)
    args = p.parse_args()
    if args.action == "freeze":
        source = json.loads(args.source.read_text())
        for key in ["provider", "url", "permission_or_license", "geographic_scope", "retrieved_on", "calendarization_notes"]:
            if not isinstance(source.get(key), str) or not source[key].strip():
                raise ValueError(f"Complete source provenance: {key}")
        for key in ["external_households_not_used_in_recs_profile_build", "outcomes_not_used_to_select_this_model", "unit_metering_confirmed"]:
            if source.get(key) is not True:
                raise ValueError(f"Source must establish {key}; do not assume it.")
        retrieved = pd.Timestamp(source["retrieved_on"])
        if pd.isna(retrieved) or retrieved.date() > datetime.now(timezone.utc).date():
            raise ValueError("Use the actual source retrieval date, not a future date.")
        if args.out.exists():
            raise ValueError("Use a new run directory; existing freezes cannot be overwritten.")
        with sqlite3.connect(f"file:{args.database}?mode=ro", uri=True) as con:
            obs = pd.read_sql_query("SELECT state,date,sales_mwh,customers FROM monthly_observations", con)
            survey = pd.read_sql_query("SELECT * FROM profiles", con)
        profiles = pd.read_csv(args.profiles, dtype={"household_id": str, "cluster_id": str})
        predictions = freeze_predictions(profiles, obs, survey)
        args.out.mkdir(parents=True)
        dest = args.out/"predictions-before-actuals.csv"
        predictions.to_csv(dest, index=False)
        manifest = dict(frozen_at=datetime.now(timezone.utc).isoformat(), split_seed=SEED,
            source=source, source_sha256=sha(args.source), profiles_sha256=sha(args.profiles),
            database_sha256=sha(args.database), predictions_sha256=sha(dest),
            estimator_sha256={f: sha(ROOT/"src/homepulse"/f) for f in
                ["monthly.py", "peer_matching.py", "refresh.py", "monthly_household_check.py", "states.json"]},
            packages={name: version(name) for name in ["pandas", "numpy"]},
            protocol_sha256=sha(ROOT/"docs/monthly-household-validation.md"),
            labels_read=False, accuracy_evaluated=False)
        (args.out/"freeze-manifest.json").write_text(json.dumps(manifest, indent=2)+"\n")
        print(f"Frozen {len(predictions)} requests. No actual consumption labels were read.")
    else:
        dest = args.run/"predictions-before-actuals.csv"
        manifest = json.loads((args.run/"freeze-manifest.json").read_text())
        if sha(dest) != manifest["predictions_sha256"]:
            raise ValueError("Frozen predictions were changed.")
        if sha(ROOT/"src/homepulse/monthly_household_check.py") != manifest["estimator_sha256"]["monthly_household_check.py"]:
            raise ValueError("Evaluation code changed after freezing; investigate before scoring.")
        if sha(ROOT/"docs/monthly-household-validation.md") != manifest["protocol_sha256"]:
            raise ValueError("Evaluation protocol changed after freezing; investigate before scoring.")
        if (args.run/"report.json").exists():
            raise ValueError("This freeze has already been scored; preserve its original result.")
        predictions = pd.read_csv(dest, dtype={"household_id": str, "cluster_id": str})
        labels = pd.read_csv(args.actuals, dtype={"household_id": str})
        report, accounting = score_predictions(predictions, labels, manifest["source"]["retrieved_on"])
        report.update(source=manifest["source"], actuals_sha256=sha(args.actuals),
                      predictions_sha256=sha(dest), scored_at=datetime.now(timezone.utc).isoformat())
        (args.run/"report.json").write_text(json.dumps(report, indent=2, allow_nan=False)+"\n")
        accounting.to_csv(args.run/"private-row-accounting.csv", index=False)
        print(json.dumps({"primary": report["primary"], "interval": report["monthly_interval"]}, indent=2))


if __name__ == "__main__":
    main()
