"""Reconstruct the annual household diagnostic from sources and frozen split IDs.

No fitting on held-out outcomes, tuning, split changes or outlier removal. This
follow-up audits the current seasonal calculation, not monthly predictive accuracy.
Run with --help for source paths. Only aggregate evidence is exported.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
INPUTS = ["survey_id", "state", "region", "home_type", "area_sqft"]
EDGES = [200, 1000, 1500, 2000, 2500, 3500, 15001]
NAMES = {1: "Mobile home", 2: "Detached house", 3: "Attached house",
         4: "Apartment: building with 2–4 apartments",
         5: "Apartment: building with 5+ apartments"}


def seasonal_annual(observations):
    """Sum twelve historical monthly estimates, with explicit allowed dates."""
    data = observations.copy()
    data["date"] = pd.to_datetime(data.date)
    if data.duplicated(["state", "date"]).any():
        raise ValueError("Duplicate state-month observations")
    lookup = data.set_index(["state", "date"])
    result = {}
    for state in sorted(data.state.unique()):
        total = 0.0
        for date in pd.date_range("2020-01-01", "2020-12-01", freq="MS"):
            lags = [date - pd.DateOffset(years=k) for k in (1, 2, 3)]
            cutoff = date - pd.DateOffset(months=3)
            sales = np.mean([lookup.loc[(state, d), "sales_mwh"] for d in lags])
            accounts = lookup.loc[(state, cutoff), "customers"]
            if not np.isfinite([sales, accounts]).all() or min(sales, accounts) <= 0:
                raise ValueError("Invalid state sales or account count")
            total += sales * 1000 / accounts
        result[state] = float(total)
    return result


def predict_without_labels(development, inputs, annual):
    """Independent direct implementation of development-only weighted matching.

    Deliberately does not reuse cached factors or accept the target home's KWH.
    Same state→region→nation fallback, size bands and 50/30 support policy.
    """
    if set(inputs.columns) != set(INPUTS):
        raise ValueError("Prediction receives household characteristics only")
    dev = development.copy()
    dev["band"] = pd.cut(dev.area_sqft, EDGES, right=False, labels=False)
    medians = dev.groupby("region").kwh.median()
    cache, rows = {}, []
    for home in inputs.itertuples(index=False):
        band = pd.cut(pd.Series([home.area_sqft]), EDGES, right=False, labels=False).iloc[0]
        if pd.isna(band):
            raise ValueError("Home area is outside the supported input domain")
        key = (home.state, home.region, home.home_type, int(band))
        if key not in cache:
            match = dict(supported=False, factor=np.nan, fallback_level="Unsupported")
            for level, reference in [("State", dev.loc[dev.state.eq(home.state)]),
                                     ("Region", dev.loc[dev.region.eq(home.region)]),
                                     ("United States", dev)]:
                peers = reference.loc[reference.home_type.eq(home.home_type) & reference.band.eq(band)]
                w = peers.weight.to_numpy()
                neff = float(w.sum() ** 2 / (w @ w)) if len(w) else 0.0
                if len(peers) < 50 or neff < 30:
                    continue
                factor = np.average(peers.kwh, weights=w) / np.average(reference.kwh, weights=reference.weight)
                match = dict(supported=True, factor=float(factor), fallback_level=level,
                             profile_n=len(peers), profile_effective_n=neff)
                break
            cache[key] = match
        base = annual[home.state]
        rows.append({**home._asdict(), **cache[key], "state_only_kwh": base,
                     "regional_median_kwh": float(medians[home.region]),
                     "seasonal_kwh": base * cache[key]["factor"]})
    return pd.DataFrame(rows)


def summarize(frame):
    """Compare all methods on exactly the same supported households."""
    rows = []
    groups = [("overall", "All homes", frame)]
    groups += [("home_type", NAMES[int(v)], g) for v, g in frame.groupby("home_type")]
    groups += [("region", str(v), g) for v, g in frame.groupby("region")]
    groups += [("home_type_region", f"{NAMES[int(t)]} · {r}", g)
               for (t, r), g in frame.groupby(["home_type", "region"])]
    groups += [("fallback_level", str(v), g) for v, g in frame.groupby("fallback_level")]
    for group, label, g in groups:
        for method, column in [("HomePulse", "seasonal_kwh"),
                               ("Regional median", "regional_median_kwh"),
                               ("State account average", "state_only_kwh")]:
            error = g[column] - g.actual_kwh
            absolute = error.abs()
            rows.append(dict(group=group, label=label, method=method, n=len(g),
                mae_kwh=float(absolute.mean()), median_absolute_error_kwh=float(absolute.median()),
                p90_absolute_error_kwh=float(absolute.quantile(.9)), bias_kwh=float(error.mean()),
                weighted_mae_kwh=float(np.average(absolute, weights=g.weight))))
    return pd.DataFrame(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--recs", type=Path, required=True)
    parser.add_argument("--household-results", type=Path, required=True)
    parser.add_argument("--observations", type=Path, default=ROOT/"data/sources/eia_monthly_state_sales.xlsx")
    parser.add_argument("--existing-evaluation", type=Path, default=ROOT/"reports/final-evaluation-20261129")
    parser.add_argument("--output", type=Path, default=ROOT/"reports/annual-household-evaluation-20261129")
    args = parser.parse_args()
    raw = pd.read_csv(args.recs, usecols=["DOEID", "state_postal", "REGIONC", "TYPEHUQ", "TOTSQFT_EN", "NWEIGHT", "KWH", "SOLAR"])
    source = raw.loc[raw.SOLAR.ne(1)].rename(columns={"DOEID": "survey_id", "state_postal": "state",
        "REGIONC": "region", "TYPEHUQ": "home_type", "TOTSQFT_EN": "area_sqft", "NWEIGHT": "weight", "KWH": "kwh"}).copy()
    source["region"] = source.region.str.title()
    ids_path = args.household_results/"household-split-ids.csv"
    ids = pd.read_csv(ids_path)
    assert not ids.survey_id.duplicated().any() and not source.survey_id.duplicated().any()
    assert set(ids.survey_id) == set(source.survey_id)
    assert set(ids.split) == {"development", "calibration", "evaluation"}
    assert np.isfinite(source[["kwh", "weight", "area_sqft"]]).all().all()
    assert (source[["kwh", "weight"]] > 0).all().all()
    source = source.merge(ids[["survey_id", "split"]], on="survey_id", validate="one_to_one")
    dev = source.loc[source.split.eq("development")]
    from homepulse.refresh import read_workbook, validate_observations
    states = json.loads((ROOT/"src/homepulse/states.json").read_text())
    observations = validate_observations(read_workbook(args.observations), states)
    annual = seasonal_annual(observations)
    predictions = {}
    for split in ("calibration", "evaluation"):
        inputs = source.loc[source.split.eq(split), INPUTS].sort_values("survey_id")
        prediction = predict_without_labels(dev, inputs, annual)
        saved = pd.read_csv(args.existing_evaluation/f"{split}-seasonal-predictions-before-labels.csv").sort_values("survey_id")
        assert list(prediction.survey_id) == list(saved.survey_id)
        assert list(prediction.supported) == list(saved.supported)
        for field in ["factor", "seasonal_kwh", "profile_n", "profile_effective_n"]:
            np.testing.assert_allclose(prediction[field], saved[field], rtol=1e-11, equal_nan=True)
        supported = prediction.supported
        assert list(prediction.loc[supported, "fallback_level"]) == list(saved.loc[saved.supported, "fallback_level"])
        # Reference outcomes enter only after independent predictions are complete.
        predictions[split] = prediction.merge(source[["survey_id", "kwh", "weight"]], on="survey_id", validate="one_to_one").rename(columns={"kwh": "actual_kwh"})
    test_all = predictions["evaluation"]
    test = test_all.loc[test_all.supported]
    summary = summarize(test)
    previous = pd.read_csv(args.existing_evaluation/"household-errors.csv")
    for group, column in [("overall", None), ("home_type", "home_type"), ("region", "region"), ("fallback_level", "fallback_level")]:
        groups = [("All", test)] if column is None else test.groupby(column)
        for value, g in groups:
            for old_method, field in [("Seasonal household estimate", "seasonal_kwh"), ("Regional median", "regional_median_kwh")]:
                old = previous.loc[previous.group.eq(group) & previous.value.eq(str(value)) & previous.method.eq(old_method)].iloc[0]
                np.testing.assert_allclose([old.mae_kwh, old.weighted_mae_kwh],
                    [abs(g[field]-g.actual_kwh).mean(), np.average(abs(g[field]-g.actual_kwh), weights=g.weight)], rtol=1e-11)
    # Verify the independent calibration range too; never estimate it on test errors.
    cal = predictions["calibration"].loc[lambda f: f.supported]
    errors = np.sort(abs(cal.seasonal_kwh-cal.actual_kwh))
    q = float(errors[min(len(errors), int(np.ceil((len(errors)+1)*.8)))-1])
    coverage = float(((test.actual_kwh >= np.maximum(0, test.seasonal_kwh-q)) & (test.actual_kwh <= test.seasonal_kwh+q)).mean())
    old_interval = json.loads((args.existing_evaluation/"evaluation.json").read_text())["annual_uncertainty"]
    np.testing.assert_allclose([q, coverage], [old_interval["half_width_kwh"], old_interval["evaluation_coverage"]])
    audit = dict(status="passed", historical_followup_not_new_external_test=True,
        all_factors_baselines_and_predictions_reconstructed=True,
        same_frozen_splits=True, fitted_on_development_only=True,
        heldout_target_not_passed_to_prediction=True, no_error_based_exclusions=True,
        raw_homes=len(raw), known_solar_excluded=len(raw)-len(source),
        split_counts=ids.split.value_counts().to_dict(), supported_evaluation=len(test),
        unsupported_evaluation=len(test_all)-len(test),
        supported_calibration=len(cal), annual_half_width_kwh=q, annual_coverage=coverage,
        monthly_accuracy_established=False,
        source_sha256={"recs": hashlib.sha256(args.recs.read_bytes()).hexdigest(),
            "split_ids": hashlib.sha256(ids_path.read_bytes()).hexdigest(),
            "monthly_observations": hashlib.sha256(args.observations.read_bytes()).hexdigest()},
        quantiles="Linear empirical quantiles of absolute evaluation errors; not prediction intervals")
    args.output.mkdir(parents=True, exist_ok=True)
    summary.to_csv(args.output/"annual-error-distribution.csv", index=False)
    accounting = test_all.groupby("home_type").supported.agg(["size", "sum"]).rename(columns={"size": "evaluation_total", "sum": "supported"})
    accounting["unsupported"] = accounting.evaluation_total-accounting.supported
    accounting.to_csv(args.output/"support-accounting.csv")
    (args.output/"audit.json").write_text(json.dumps(audit, indent=2, allow_nan=False)+"\n")
    # Store no household-level observations in this public report directory.
    render(summary, args.output)
    write_report(summary, accounting, audit, args.output)
    print(json.dumps(audit, indent=2))
    print(summary.loc[summary.group.eq("home_type"), ["label", "method", "n", "mae_kwh", "p90_absolute_error_kwh"]].to_string(index=False))


def render(summary, out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.ticker import StrMethodFormatter
    types = summary.loc[summary.group.eq("home_type")]
    hp = types.loc[types.method.eq("HomePulse")].set_index("label")
    base = types.loc[types.method.eq("Regional median")].set_index("label")
    fig, axes = plt.subplots(1, 2, figsize=(14, 6.5), gridspec_kw={"width_ratios": [1.1, 1]})
    plt.rcParams.update({"font.family": "DejaVu Sans"})
    y = np.arange(len(hp))
    axes[0].barh(y-.18, base.loc[hp.index].mae_kwh, .33, color="#b3c2d0", label="Regional median baseline")
    axes[0].barh(y+.18, hp.mae_kwh, .33, color="#008c92", label="HomePulse")
    axes[0].set_yticks(y, [f'{label.replace("Apartment: building with", "Apartment building:")}\n(n={n:,})' for label, n in zip(hp.index, hp.n)])
    axes[0].invert_yaxis()
    axes[0].set_title("Average absolute miss", loc="left", fontweight="bold")
    axes[0].legend(loc="lower right", frameon=False, fontsize=9)
    apartments = hp.loc[[NAMES[4], NAMES[5]]]
    for i, (_, row) in enumerate(apartments.iterrows()):
        axes[1].plot([row.median_absolute_error_kwh, row.p90_absolute_error_kwh], [i, i], color="#b3c2d0", lw=4)
    axes[1].scatter(apartments.median_absolute_error_kwh, [0, 1], s=65, color="#008c92", label="Median absolute miss", zorder=3)
    axes[1].scatter(apartments.p90_absolute_error_kwh, [0, 1], s=65, color="#b2671c", marker="D", label="90th percentile miss", zorder=3)
    for i, (_, row) in enumerate(apartments.iterrows()):
        for x in [row.median_absolute_error_kwh, row.p90_absolute_error_kwh]:
            axes[1].annotate(f"{x:,.0f}", (x, i), xytext=(0, 12), textcoords="offset points", ha="center", fontsize=11)
    axes[1].set_yticks([0, 1], ["2–4 apartments", "5+ apartments"])
    axes[1].set_ylim(1.6, -.6)
    axes[1].set_title("Apartment errors vary", loc="left", fontweight="bold")
    axes[1].legend(loc="lower right", frameon=False, fontsize=9)
    for ax in axes:
        ax.set_xlabel("Annual electricity error (kWh/year)")
        ax.set_xlim(left=0)
        ax.xaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
        ax.spines[["top", "right"]].set_visible(False)
        ax.grid(axis="x", alpha=.14)
        ax.set_axisbelow(True)
    fig.suptitle("How far can a household estimate miss?", x=.03, ha="left", fontsize=21, fontweight="bold")
    fig.text(.03, .91, "RECS 2020 · fixed evaluation homes · annual diagnostic", color="#516677", fontsize=12)
    fig.text(.03, .035, "All 3,515 supported evaluation homes included; 56 unsupported. Apartment results pool U.S. regions.\nError percentiles describe this sample; they are not monthly prediction intervals or guarantees for a particular home.", color="#516677", fontsize=10)
    fig.tight_layout(rect=(0, .105, 1, .9), w_pad=3)
    fig.savefig(out/"household-error-evidence.png", dpi=160)
    plt.close(fig)


def write_report(summary, accounting, audit, out):
    def pick(group, label, method="HomePulse"):
        return summary.loc[summary.group.eq(group) & summary.label.eq(label) & summary.method.eq(method)].iloc[0]
    hp = pick("overall", "All homes")
    baseline = pick("overall", "All homes", "Regional median")
    account = pick("overall", "All homes", "State account average")
    improvement = 100*(1-hp.mae_kwh/baseline.mae_kwh)
    lines = ["# Annual household evaluation — independently checked", "", "November 29, 2026.", "",
        "**Question:** How far can HomePulse's estimate miss for an apartment like mine?", "",
        "We checked annual estimates against RECS 2020 annual household electricity (KWH). "
        "The earlier results reproduce from the original sources and frozen split IDs. "
        "This adds error-distribution evidence; it does not retrain the model, improve its score or claim a new independent test.", "",
        "![Annual household errors](household-error-evidence.png)", "",
        "## Apartment results", "",
        "These are U.S.-wide results by building category, not a Massachusetts-specific accuracy guarantee. "
        "The category counts apartments in the building, not bedrooms in the home. All numbers below are **annual kWh**.", "",
        "| Apartment building | Evaluated homes | HomePulse average miss | Regional median average miss | Lower MAE | Median miss | 90th-percentile miss |",
        "|---|---:|---:|---:|---:|---:|---:|"]
    for kind in (4, 5):
        row = pick("home_type", NAMES[kind]); base = pick("home_type", NAMES[kind], "Regional median")
        label = "2–4 apartments" if kind == 4 else "5+ apartments"
        lines.append(f"| {label} | {row.n:,} | {row.mae_kwh:,.0f} | {base.mae_kwh:,.0f} | {100*(1-row.mae_kwh/base.mae_kwh):.1f}% | {row.median_absolute_error_kwh:,.0f} | {row.p90_absolute_error_kwh:,.0f} |")
    lines += ["", "**How to explain this:** For apartments in buildings with five or more apartments, "
        "the average annual miss was about 2,513 kWh. Half of the sample had absolute errors below about 2,008 kWh; "
        "the empirical 90th-percentile error was about 4,915 kWh, so roughly one in ten had a larger miss. "
        "A 40.4% lower average error than the regional baseline does not mean 40.4% accuracy. "
        "These error percentiles describe this historical sample; they are not a prediction interval for a new home.", "",
        "## What was tested, step by step", "",
        "1. Read the original 18,496 RECS records. Retain the same 17,851 eligible homes after excluding 645 known solar homes; state electricity sales and solar self-generation measure different things. No homes were removed for large prediction errors.",
        "2. Reuse the frozen household groups: 10,710 development, 3,570 calibration and 3,571 evaluation homes. Check that every ID is unique and the groups do not overlap.",
        "3. Rebuild type/size factors and the regional-median baseline using development homes only. Both the numerator and denominator of each weighted factor exclude calibration/evaluation homes.",
        "4. Reconstruct twelve 2020 state/account estimates. Each month's sales estimate uses the same month in the preceding three years; account counts come from three months before that target month. Sum the twelve estimates and multiply by the household factor.",
        "5. Pass only home characteristics to the prediction function. Join actual annual KWH afterward. Independently compare every reconstructed factor, supported prediction and baseline with the saved evidence.",
        "6. Score all 3,515 supported evaluation homes. Account separately for 56 unsupported cases. Report errors by home type, region and fallback geography, including home-type × region breakdowns in the CSV.", "",
        "The historical procedure uses 2020 development households, so it is a retrospective household diagnostic, "
        "not an as-issued forecast made before 2020. The records have already been explored. "
        "Production survey profiles use all retained records; diagnostic profiles use development records only. "
        "The video's 17 Massachusetts → 149 Northeast support example should not be confused with evaluation sample counts.", "",
        "## Baselines and success criterion", "",
        "The primary baseline assigns every evaluated home the median annual KWH of development homes in its Census region. "
        "A second baseline uses the same annual state/account estimate without the home-type/size adjustment. "
        "Both were named in the original protocol. Every comparison uses the same supported evaluation homes.", "",
        "| Method | Average absolute error, kWh/year |", "|---|---:|",
        f"| HomePulse seasonal + household factor | {hp.mae_kwh:,.0f} |",
        f"| Regional median baseline | {baseline.mae_kwh:,.0f} |",
        f"| State account average, without household factor | {account.mae_kwh:,.0f} |", "",
        f"Overall MAE improved by **{improvement:.1f}%** versus the regional median. The original **15% improvement target was not met**. "
        "The adjustment also beats the unadjusted state/account average overall. Better apartment subgroup results do not change the overall success criterion.", "",
        "## All home types", "",
        "| Home type | Supported / total | HomePulse MAE | Regional median MAE | State-account MAE | Signed bias |",
        "|---|---:|---:|---:|---:|---:|"]
    for kind, label in NAMES.items():
        row = pick("home_type", label); base = pick("home_type", label, "Regional median"); state = pick("home_type", label, "State account average")
        n = accounting.loc[kind]
        lines.append(f"| {label} | {n.supported:,} / {n.evaluation_total:,} | {row.mae_kwh:,.0f} | {base.mae_kwh:,.0f} | {state.mae_kwh:,.0f} | {row.bias_kwh:+,.0f} |")
    lines += ["", "MAE is the mean absolute difference between estimated and reference annual use. "
        "Positive bias means overestimation on average; negative means underestimation. "
        "Mobile homes do not outperform either simple baseline. No subgroup is suppressed because its result is worse.", "",
        "## Weights, uncertainty and monthly limits", "",
        f"EIA supplies NWEIGHT; HomePulse uses it for profile means. Primary MAE treats each evaluated home equally. "
        f"Survey-weighted MAE is {hp.weighted_mae_kwh:,.0f} kWh/year and is a sensitivity check, not an official population estimate. "
        "Survey-design replicate-weight variance is not implemented.", "",
        f"The separate {audit['supported_calibration']:,}-home supported calibration sample gives a nominal 80% annual residual band "
        f"of approximately ±{audit['annual_half_width_kwh']:,.0f} kWh (lower endpoint clipped at zero). "
        f"It covers {audit['annual_coverage']:.1%} of supported evaluation outcomes overall. "
        "Coverage varies by home type and region; see the original evaluation report. This broad marginal band is not a guarantee for a particular apartment.", "",
        "**What remains uncertain:** individual monthly household accuracy and monthly prediction intervals. "
        "We cannot divide annual error by twelve to validate a month. Annual errors can cancel when months are summed. "
        "State totals do not reveal individual apartment bills. Actual matched monthly household observations are required for that check. "
        "RECS annual KWH itself includes EIA estimation/imputation, and 2020 behavior may differ from current behavior.", "",
        "## Evaluation findings", "",
        "- Household evaluation first: audited the existing method before adding features.",
        "- Show household errors alongside a simple comparison: all five home types and both named baselines are reported.",
        "- Help a renter understand the miss: added apartment medians, larger-error percentiles and bias, plus type × region tables.",
        "- Keep annual checks annual: every score is annual; monthly reliability remains an explicit open question.",
        "- Preserve leakage safeguards: prediction rejects a target column; tests change held-out outcomes and later state records and verify predictions remain unchanged.", "",
        "## Reproduce and inspect", "",
        "First reproduce the [frozen household experiment](../../experiments/household-validation-20261115/README.md) "
        "and [seasonal follow-up](../final-evaluation-20261129/report.md). Install the chart extra with `python -m pip install '.[charts]'`, then:", "",
        "```sh", "PYTHONPATH=src python scripts/audit_annual_households.py \\",
        "  --recs data/raw/recs2020_public_v7.csv \\",
        "  --household-results experiments/household-validation-20261115/results",
        "PYTHONPATH=src python -m pytest -q tests/test_annual_audit.py", "```", "",
        "- [Audit results and source hashes](audit.json)",
        "- [Full error distribution by type, region, type × region and fallback](annual-error-distribution.csv)",
        "- [Supported and unsupported counts](support-accounting.csv)",
        "- [Reconstruction code](../../scripts/audit_annual_households.py)",
        "- [Challenge tests](../../tests/test_annual_audit.py)", "",
        "All exported evidence is aggregate. No new model was selected using these results."]
    (out/"report.md").write_text("\n".join(lines)+"\n")


if __name__ == "__main__":
    main()
