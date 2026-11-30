"""Audit May 2012 timestamp completeness, without parsing electricity values."""
import argparse
import hashlib
import json
from pathlib import Path
import tarfile

import numpy as np
import pandas as pd

EXPECTED_SHA256 = "2a9cf561ca4201319cab400343ccd69ae7bf7b833819c0323d9b9e70fc7b8b86"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    args = parser.parse_args()
    digest = hashlib.sha256(args.archive.read_bytes()).hexdigest()
    if digest != EXPECTED_SHA256:
        raise ValueError("Archive differs from the reviewed source; inspect its provenance first.")
    arrays = []
    with tarfile.open(args.archive) as archive:
        for member in archive.getmembers():
            if (member.isfile() and member.size
                    and member.name.startswith("homeB-all/homeB-power/2012-May-")
                    and member.name.endswith(".csv")):
                # Do not extract paths or read the watt column into the analysis.
                with archive.extractfile(member) as stream:
                    values = pd.read_csv(stream, header=None, usecols=[0], dtype="int64")
                arrays.append(values.iloc[:, 0].to_numpy())
    if len(arrays) != 31:
        raise ValueError("Expected the 31 reviewed May daily files.")
    observed = np.concatenate(arrays)
    unique = np.unique(observed)
    start = int(pd.Timestamp("2012-05-01").timestamp())
    end = int(pd.Timestamp("2012-06-01").timestamp())
    inside = unique[(unique >= start) & (unique < end)]
    gaps = np.diff(inside)
    result = {
        "archive_sha256": digest,
        "files": len(arrays),
        "expected_seconds": end - start,
        "unique_observed_seconds": len(inside),
        "duplicate_timestamps": len(observed) - len(unique),
        "missing_seconds": end - start - len(inside),
        "timestamp_coverage_fraction": len(inside) / (end - start),
        "largest_timestamp_gap_seconds": int(gaps.max()),
        "gaps_above_one_second": int((gaps > 1).sum()),
        "usage_values_parsed": False,
        "accuracy_evaluated": False,
    }
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
