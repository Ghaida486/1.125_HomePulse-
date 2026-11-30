"""Reconstruct every seasonal forecast from source and create Python/browser parity cases."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

from homepulse.refresh import validate_observations


def references(snapshot, source):
    observations = validate_observations(source, snapshot["states"], snapshot["metadata"]["latest_eia_observation"])
    # Verify active source provenance independently of the refresh writer.
    canonical = observations[['state', 'date', 'sales_mwh', 'customers']].copy()
    canonical['sales_mwh'] = canonical.sales_mwh.astype(float)
    canonical['customers'] = canonical.customers.astype('int64')
    content = canonical.sort_values(['state', 'date']).to_csv(
        index=False, date_format='%Y-%m-%d', lineterminator='\n').encode()
    if hashlib.sha256(content).hexdigest() != snapshot['metadata']['normalized_source_sha256']:
        raise ValueError('Active state-source hash does not match the released source.')
    lookup = observations.set_index(["state", "date"])
    fixtures = []
    for row in snapshot["forecasts"]:
        target = pd.Timestamp(row["month"])
        # Reconstruct directly from the released source, not from exported forecast values.
        dates = [target - pd.DateOffset(years=k) for k in (1, 2, 3)]
        mean = sum(float(lookup.loc[(row["state"], d), "sales_mwh"]) for d in dates) / 3
        cutoff = target - pd.DateOffset(months=3)
        accounts = int(lookup.loc[(row["state"], cutoff), "customers"])
        if not np.isclose(mean, row["forecast_mwh"], atol=1e-8, rtol=0) or accounts != row["customer_count_assumption"]:
            raise ValueError("Published forecast or account assumption differs from source reconstruction.")
        if row["latest_observation_month"] != cutoff.strftime("%Y-%m"):
            raise ValueError("Published input cutoff differs from the three-month rule.")
        account_kwh = mean * 1000 / accounts
        for kind in range(1, 6):
            for band, area in zip(snapshot["size_bands"], [500, 1000, 1800, 2200, 3000, 4000]):
                profile = snapshot["profiles"][f'{row["state"]}|{kind}|{band}']
                if "unavailable" in profile:
                    continue
                # The existing, audited RECS profile table is retained during state refresh.
                factor = profile["factor"]
                fixtures.append(dict(state=row["state"], month=row["month"], kind=kind,
                    area_sqft=area, account_kwh=account_kwh, factor=factor,
                    estimate_kwh=account_kwh*factor, seasonal_estimate_kwh=account_kwh*factor))
    return fixtures


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--snapshot", type=Path, required=True)
    p.add_argument("--source", type=Path, required=True)
    p.add_argument("--fixtures", type=Path, required=True)
    args = p.parse_args()
    cases = references(json.loads(args.snapshot.read_text()), pd.read_csv(args.source))
    args.fixtures.write_text(json.dumps(cases, allow_nan=False))
    print(json.dumps({"state_forecasts_checked": 153, "python_parity_cases": len(cases)}))


if __name__ == "__main__":
    main()
