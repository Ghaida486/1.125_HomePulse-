"""Render the complete, already-scored Raleigh case study; no model fitting."""
import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import StrMethodFormatter
import numpy as np
import pandas as pd

NAVY, TEAL, BLUE, MUTED = "#153447", "#00897E", "#477ED1", "#536C7C"


def main(folder):
    scores = json.loads((folder / "metrics.json").read_text())
    bills = pd.read_csv(folder / "bill-comparisons.csv")
    homes = pd.read_csv(folder / "errors-by-home.csv")
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11,
                         "text.color": NAVY, "axes.labelcolor": NAVY,
                         "axes.edgecolor": "#C9D5DD", "xtick.color": MUTED,
                         "ytick.color": MUTED, "savefig.facecolor": "white"})
    limit = np.ceil(bills[["actual_kwh", "predicted_kwh", "baseline_kwh"]].max().max()/200)*200
    fig, axes = plt.subplots(1, 2, figsize=(13.2, 6.9), sharex=True, sharey=True)
    fig.subplots_adjust(left=.08, right=.97, bottom=.19, top=.78, wspace=.22)
    fig.text(.08, .94, "HomePulse vs. real household electricity bills", fontsize=22, weight="bold")
    fig.text(.08, .885, "27 attached homes · 135 bills · Raleigh, North Carolina · January–May 2013",
             fontsize=12, color=MUTED)
    for ax, column, title, color, metric in [
        (axes[0], "predicted_kwh", "HomePulse: state forecast + home profile", TEAL, scores["homepulse"]),
        (axes[1], "baseline_kwh", "Baseline: state account forecast only", BLUE, scores["state_account_baseline"]),
    ]:
        ax.plot([0, limit], [0, limit], "--", color="#8294A1", lw=1.3, label="Perfect agreement")
        ax.scatter(bills.actual_kwh, bills[column], s=32, alpha=.7, color=color,
                   edgecolors="white", linewidths=.35, label="One household bill")
        ax.set(xlim=(0,limit), ylim=(0,limit), xlabel="Actual electricity (kWh per bill)",
               ylabel="Estimated electricity (kWh per bill)")
        ax.set_title(title, fontsize=12, weight="bold", pad=35)
        ax.set_aspect("equal", adjustable="box")
        ax.grid(alpha=.22); ax.set_axisbelow(True)
        ax.spines[["top", "right"]].set_visible(False)
        ax.xaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
        ax.yaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
        ax.text(0, 1.025, f"MAE  {metric['mae_kwh']:,.0f} kWh     |     R²  {metric['r2']:.3f}",
                transform=ax.transAxes, va="bottom", fontsize=12, weight="bold", color=color)
    fig.text(.08, .105, "Each dot is a bill. Distance from the dashed line shows prediction error; all 135 bills are included.",
             fontsize=11, color=MUTED)
    fig.text(.08, .065, "Predictions matched to 27–34-day billing periods; actual billed kWh unchanged. Small historical case study.",
             fontsize=10, color=MUTED)
    fig.text(.08, .028, "Source: DOE Building America / OEDI 5262 (CC BY 4.0). HomePulse fixed seasonal method; no tuning on these bills.",
             fontsize=9, color=MUTED)
    for suffix in ("png", "svg"):
        fig.savefig(folder / f"actual-vs-estimated.{suffix}", dpi=170)
    plt.close(fig)

    # Keep all households; use stable anonymous IDs, not error-based selection.
    homes = homes.sort_values("household_id")
    fig, ax = plt.subplots(figsize=(11, 10.3))
    fig.subplots_adjust(left=.16, right=.96, top=.84, bottom=.12)
    y = np.arange(len(homes))
    ax.barh(y-.18, homes.homepulse_mae_kwh, height=.34, color=TEAL, label="HomePulse")
    ax.barh(y+.18, homes.baseline_mae_kwh, height=.34, color=BLUE, label="State account baseline")
    ax.set_yticks(y, homes.household_id); ax.invert_yaxis()
    ax.set_xlabel("Average absolute error (kWh per bill) — lower is better")
    ax.grid(axis="x", alpha=.2); ax.set_axisbelow(True)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.legend(loc="lower right", frameon=False)
    fig.text(.08, .94, "How far did estimates miss for each home?", fontsize=21, weight="bold")
    fig.text(.08, .89, "Five observed bills per home. Every eligible home is shown.", fontsize=12, color=MUTED)
    fig.text(.08, .055, "Anonymous IDs · Raleigh attached homes · January–May 2013 · No outlier removal",
             fontsize=10, color=MUTED)
    fig.text(.08, .025, "Source: DOE Building America / OEDI 5262. Errors describe this sample, not a guaranteed prediction range.",
             fontsize=9, color=MUTED)
    fig.savefig(folder / "error-by-home.png", dpi=160)
    plt.close(fig)

    rows = []
    for group in scores["groups"]:
        a, b = group["homepulse"], group["baseline"]
        rows.append(dict(group=group["group"], value=group["value"], homes=a["homes"], bills=a["bills"],
                         homepulse_mae_kwh=a["mae_kwh"], baseline_mae_kwh=b["mae_kwh"],
                         homepulse_bias_kwh=a["bias_kwh"], homepulse_r2=a["r2"]))
    pd.DataFrame(rows).to_csv(folder / "errors-by-group.csv", index=False)
    print(f"Saved actual-vs-estimated.png, error-by-home.png and errors-by-group.csv in {folder}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report_dir", type=Path)
    main(parser.parse_args().report_dir)
