"""Render the saved September comparison; never train or change forecasts."""
from pathlib import Path
import json
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "reports/state-forecast-evaluation-20261129"
rows = pd.read_csv(OUT / "september-state-errors.csv").set_index("state")
scores = json.loads((OUT / "september-review.json").read_text())
plt.rcParams.update({"font.family":"DejaVu Sans", "font.size":10,
                     "axes.spines.top":False,"axes.spines.right":False})
fig, axes = plt.subplots(1, 2, figsize=(11, 10), sharex=True)
for ax, chunk in zip(axes, [rows.iloc[:26], rows.iloc[26:]]):
    a = chunk.seasonal_mean_mwh_absolute_error_mwh / chunk.sales_mwh * 100
    b = chunk.xgboost_mwh_absolute_error_mwh / chunk.sales_mwh * 100
    for i, (x, y) in enumerate(zip(a, b)): ax.plot([x,y],[i,i],color="#cdd5dd",lw=2)
    ax.scatter(a,range(len(a)),color="#008c92",s=28,label="Seasonal average",zorder=3)
    ax.scatter(b,range(len(b)),color="#b06518",marker="x",s=35,label="XGBoost",zorder=3)
    ax.set_yticks(range(len(chunk)),chunk.index); ax.invert_yaxis()
    ax.set_xlabel("Absolute percentage error · lower is better");ax.grid(axis="x",alpha=.18)
axes[0].legend(frameon=False,loc="lower right")
fig.suptitle("One new month: September 2026",x=.06,ha="left",weight="bold",fontsize=18)
fig.text(.06,.94,"Unchanged saved forecasts vs newly downloaded EIA observations · all 51 state/DC series",color="#53687a")
fig.text(.06,.017,"One observation per state: no per-state R² and no household accuracy claim.",color="#53687a")
fig.tight_layout(rect=(0,.04,1,.93));fig.savefig(OUT/"september-state-errors.png",dpi=170);plt.close(fig)

lines = ["# State forecast evaluation and final demonstration", "", "November 29, 2026", "",
"## 1. Which method do users receive?", "",
"**Use the prior three-year same-month average for every state.** It has lower overall error than XGBoost in the frozen January 2024–August 2026 comparison: MAE **133,306 vs 151,477 MWh**, WAPE **5.36% vs 6.09%**. It wins on MAE in **48 of 51** state/DC series. Maine, New Mexico and Oregon favour XGBoost in that period. We do not switch methods state by state after inspecting those results.", "",
"The decision was made after examining that historical test, so that comparison alone is not independent confirmation of the selection. R² pooled across states includes differences in their size. The principal results are error in MWh, percentage error and all state breakdowns.", "",
"![Historical errors in every state](../final-evaluation-20261129/state-errors.png)", "",
"[All historical state errors and household results](../final-evaluation-20261129/report.md)", "",
"## 2. Additional check using the newly available September observations", "",
"The official EIA workbook was downloaded on November 29 and now contains September 2026. We scored the **unchanged September forecasts already saved in the repository**, with no refitting, tuning, state exclusions or replacement of the original results. The download and forecast-file hashes are retained. The target month was absent from the original through-August source.", "",
"| Method | September MAE (MWh/state) | WAPE | Mean signed error (MWh) |", "|---|---:|---:|---:|"]
for r in scores["metrics"]:
    lines.append(f'| {r["method"]} | {r["mae_mwh"]:,.0f} | {r["wape"]:.2%} | {r["bias_mwh"]:,.0f} |')
lines += ["", "The seasonal method has lower absolute error in **26 of 51** series; XGBoost wins in 25. Both mostly underpredict this month. September error is higher than the longer historical comparison. Seasonal remains the uniform default, but this is **only one new target month**, not proof of consistent future superiority. The 51 states are not 51 independent time periods. No per-state R² is computed from a single observation. Source revisions can also affect comparisons with an older download.", "",
"![September state errors](september-state-errors.png)", "",
"[Exact state errors](september-state-errors.csv) · [Machine-readable scores and hashes](september-review.json)", "",
"## 3. Household evidence, uncertainty and weak support", "",
"The public estimate is still a **monthly planning scenario**. Its annual RECS type/size factor is applied to a monthly state/account forecast; that does not supply a validated monthly household error or prediction interval.", "",
"The annual diagnostic is visible by home type. Apartments in buildings with 5+ units have annual MAE **2,513 kWh**, median absolute error **2,008 kWh**, and 90th-percentile absolute error **4,915 kWh** in the supported historical evaluation group. The regional-median baseline MAE is **4,216 kWh/year**. These nationwide annual results do not establish accuracy for one Massachusetts renter or one month. The 90th-percentile error is descriptive, not a monthly prediction range.", "",
"The [annual audit](../annual-household-evaluation-20261129/report.md) retains all 3,571 evaluation homes in its accounting: 3,515 supported and 56 unsupported. State, region and national matching require at least 50 records and 30 effective observations. A wider group provides more survey support, not a measured confidence level. Unsupported profiles withhold both the estimate and the comparison difference.", "",
"**Monthly validation is still open.** The [freeze/score protocol](../../docs/monthly-household-validation.md) requires observed unit-level monthly bills, matched characteristics and separate calibration/evaluation households or buildings. It compares with an unadjusted state/account baseline, reports errors by type/geography/support and checks interval coverage. NEEA's RBSA is a candidate requiring access and meter-scope confirmation; no records or monthly accuracy results are claimed. Do not divide annual errors by twelve.", "",
"## 4. Reliable refresh and fallback", "",
"A real workbook download validated **10,251 state-month observations** from January 2010 through September 2026. It creates **153 seasonal forecasts for October–December 2026**. The RECS profile table is unchanged. The previous through-August public snapshot is retained as the fallback. The refresh builds a temporary SQLite/JSON candidate, checks both contracts, archives hashes and promotes only after checks pass.", "",
"[Refresh receipt](refresh-receipt.json) · [New source manifest](../../data/sources/refresh-20261129/manifest.json) · [Workflow and commands](../../docs/data-refresh.md)", "",
"This verifies the **workbook refresh route**. The EIA API adapter remains fixture-tested pending a personal EIA key and a successful authenticated request. Refresh is manually triggered; it is not scheduled. A bundled fallback handles a missing or corrupt data asset, not a complete hosting outage. Monthly household accuracy is not established by refreshing state data.", "",
"## 5. One renter's decision in the final demo", "",
"Use [the focused demonstration](../../docs/final-demo.md): compare two Massachusetts apartments for the same month, inspect the survey fallback and exact calculation, open annual error evidence, and explain the seasonal-method choice. Treat the displayed difference as a planning scenario, not guaranteed savings.", "",
"The [prospective-user study](../../docs/usability-test.md) is ready, with a [blank results sheet](../../docs/usability-results.csv). **Zero participants have been tested.** Actual users must complete the tasks before reporting findings. Automated checks and rehearsals are not a user study.", "",
"## Reproduce the new-month comparison", "", "```bash",
"PYTHONPATH=src python scripts/review_saved_state_forecasts.py \\",
"  --forecasts reports/monthly/state-forecasts.csv \\",
"  --observations data/sources/refresh-20261129/monthly_residential_sales_2010_2026.csv \\",
"  --snapshot web-app-20261116/public/assets/homepulse-data.json \\",
"  --month 2026-09 --out reports/state-forecast-evaluation-20261129",
"python scripts/make_state_review.py", "```", "",
"The chart renderer requires the optional `charts` dependencies. Evaluation does not retrain any model or rewrite saved predictions.", "",
"## September: all states and D.C.", "",
"| State/DC | Actual MWh | Seasonal absolute error MWh | XGBoost absolute error MWh | Lower error |", "|---|---:|---:|---:|---|"]
for state,r in rows.iterrows():
    lines.append(f'| {state} | {r.sales_mwh:,.0f} | {r.seasonal_mean_mwh_absolute_error_mwh:,.0f} | {r.xgboost_mwh_absolute_error_mwh:,.0f} | {r.lower_absolute_error} |')
(OUT/"report.md").write_text("\n".join(lines)+"\n")
print("Rendered September chart and state forecast evaluation report.")
