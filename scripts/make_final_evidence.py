"""Render the dated evaluation tables and charts; never changes predictions."""
from pathlib import Path
import json
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import StrMethodFormatter
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'reports/final-evaluation-20261129'
j=json.loads((OUT/'evaluation.json').read_text())
h=pd.DataFrame(j['household_groups']);s=pd.DataFrame(j['state_errors'])
names={'1':'Mobile home','2':'Detached house','3':'Attached house','4':'Apartment, 2–4 units','5':'Apartment, 5+ units'}
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'axes.spines.top':False,'axes.spines.right':False,'figure.facecolor':'white'})
sub=h[(h.group=='home_type')&h.method.isin(['Seasonal household estimate','Regional median'])]
p=sub.pivot(index='value',columns='method',values='mae_kwh'); counts=sub[sub.method=='Seasonal household estimate'].set_index('value').n
fig,ax=plt.subplots(figsize=(10.8,5.6)); y=list(range(len(p)))
ax.barh([x-.19 for x in y],p['Regional median'],height=.34,color='#a8b7c6',label='Regional median baseline')
ax.barh([x+.19 for x in y],p['Seasonal household estimate'],height=.34,color='#008c92',label='HomePulse seasonal + profile')
ax.set_yticks(y,[f'{names[k]} (n={counts[k]:,})' for k in p.index]);ax.invert_yaxis();ax.set_xlabel('Mean absolute error · annual kWh (lower is better)');ax.set_xlim(0,6500);ax.xaxis.set_major_formatter(StrMethodFormatter('{x:,.0f}'));ax.legend(frameon=False,loc='lower right');ax.set_title('How far can the household estimate miss?',loc='left',weight='bold',pad=20)
fig.text(.03,.015,'3,515 supported RECS 2020 evaluation homes · annual follow-up, not monthly validation',fontsize=10,color='#53687a');fig.tight_layout(rect=(0,.04,1,1));fig.savefig(OUT/'household-errors.png',dpi=170);plt.close(fig)
p=s.pivot(index='state',columns='model',values='wape')*100
fig,axs=plt.subplots(1,2,figsize=(11,10),sharex=True);chunks=[p.iloc[:26],p.iloc[26:]]
for ax,chunk in zip(axs,chunks):
    for y,(state,row) in enumerate(chunk.iterrows()):
        ax.plot([row.same_month_three_year_mean,row.xgboost],[y,y],color='#c8d2da',linewidth=2)
    ax.scatter(chunk.same_month_three_year_mean,range(len(chunk)),color='#008c92',s=30,label='Seasonal average',zorder=3)
    ax.scatter(chunk.xgboost,range(len(chunk)),color='#b06518',marker='x',s=35,label='XGBoost',zorder=3)
    ax.set_yticks(range(len(chunk)),chunk.index);ax.invert_yaxis();ax.set_xlabel('WAPE (%) · lower is better');ax.grid(axis='x',alpha=.18)
axs[0].legend(frameon=False,loc='lower right');fig.suptitle('State-by-state forecast error',x=.07,ha='left',weight='bold',fontsize=18)
fig.text(.07,.94,'Same 32 target months per state/DC · Jan 2024–Aug 2026',color='#53687a')
fig.text(.07,.015,'Historical test already inspected; seasonal average has lower MAE in 48 of 51 series.',fontsize=10)
fig.tight_layout(rect=(0,.03,1,.93));fig.savefig(OUT/'state-errors.png',dpi=170);plt.close(fig)
# Markdown report uses stored scores, no re-fitting.
lines=['# HomePulse evaluation — November 29, 2026','','This is a follow-up on previously explored historical data. The method decision was made after inspecting the state test. It is not a fresh external validation.','','## State forecast decision','','Use the **prior three-year same-month mean** consistently for all states. XGBoost remains a research comparator. The seasonal method has lower MAE in **48/51** series (50 states and Washington, D.C.).','','| Method | State-month MAE (MWh) | WAPE | Pooled R² |','|---|---:|---:|---:|']
for row in j['state_summary']:lines.append(f"| {row['method']} | {row['mae_mwh']:,.0f} | {row['wape']:.2%} | {row['r2']:.4f} |")
lines+=['','Both methods use the same 1,632 state-month observations from January 2024 through August 2026. Pooled R² includes differences in state size. Use all-state errors below rather than treating that score as evidence for one state or home. Lag histories update each month; this is not one 32-month-ahead forecast. Historical source revisions and release timing remain limitations.','','![Errors by state](state-errors.png)','','## Annual household diagnostic','','The current calculation was reconstructed for 2020 using earlier same-month state sales and lagged account counts, then summed over twelve months. The household factor and regional-median baseline come only from the original development households. Calibration and evaluation IDs and support rules are unchanged. Predictions are written without the actual KWH column before labels are joined for scoring. The factors were learned from 2020 development homes: this is a held-out-household diagnostic, not an entirely pre-2020 forecast.','','| Quantity | Result |','|---|---:|']
a=j['household_summary'];u=j['annual_uncertainty']
for k,v in [('Supported evaluation homes',f"{a['supported']:,}"),('Unsupported evaluation homes',str(a['unsupported'])),('HomePulse annual MAE',f"{a['mae_kwh']:,.0f} kWh"),('Regional median MAE',f"{a['baseline_mae_kwh']:,.0f} kWh"),('MAE improvement',f"{a['improvement_pct']:.1f}%"),('Annual RMSE',f"{a['rmse_kwh']:,.0f} kWh"),('Annual R²',f"{a['r2']:.3f}"),('Original 15% improvement criterion','Not met')]: lines.append(f'| {k} | {v} |')
lines+=['','The previous XGBoost-based household calculation had annual MAE 4,259 kWh. The seasonal update does not materially improve individual household error. Choosing the better state method does not remove household variation.','','![Annual error by home type](household-errors.png)']
for group,title in [('home_type','Home types'),('region','Regions'),('fallback_level','Comparison geography')]:
    lines+=['',f'### {title}','','| Group | n | HomePulse MAE (kWh/year) | Median baseline MAE | Weighted HomePulse MAE | Annual interval coverage |','|---|---:|---:|---:|---:|---:|']
    sel=h[(h.group==group)&(h.method=='Seasonal household estimate')]
    for _,row in sel.iterrows():
        base=h[(h.group==group)&(h.value==row.value)&(h.method=='Regional median')].iloc[0]
        label=names[row.value] if group=='home_type' else row.value
        lines.append(f'| {label} | {row.n:,} | {row.mae_kwh:,.0f} | {base.mae_kwh:,.0f} | {row.weighted_mae_kwh:,.0f} | {row.annual_interval_coverage:.1%} |')
lines+=['','The mobile-home subgroup does not beat the simple baseline. Subgroup results are descriptive and have different sample sizes; neither the number of peers nor a broad regional match guarantees individual accuracy.','','## Weights and uncertainty','','EIA supplies NWEIGHT. HomePulse applies it to survey profile means and reports weighted MAE as a sensitivity check. Primary MAE is unweighted error per evaluated household. Overall weighted MAE is 4,090 kWh/year (baseline 4,767). The fixed split and support filters mean these scores are not official population estimates; replicate-weight survey variance is not implemented.','','A separate calibration sample of 3,524 supported homes gives an 80% nominal annual residual band of approximately ±6,435 kWh, with the lower endpoint clipped at zero. Coverage is 80.0% across supported evaluation homes, but varies by type/region (see above). This broad, marginal annual range is not a guarantee for a specific home and does not account for post-2020 shifts.','','**No monthly household interval is validated.** Dividing annual MAE or the annual band by twelve would not establish monthly accuracy. Suitable matched monthly household observations are still needed; so is uncertainty for the difference between two profiles. Current outputs remain planning scenarios.','','## Reproduce','','Run the [historical household experiment](../../experiments/household-validation-20261115/README.md) to create frozen prediction/factor files and prepare the monthly SQLite database as in [setup](../../docs/setup.md). Then:','','```bash','PYTHONPATH=src python scripts/evaluate_final.py --household-results /path/to/household/results','python scripts/make_final_evidence.py','```','','The chart script needs matplotlib. The [protocol](../../docs/final-evaluation-protocol.json) and [JSON scores](evaluation.json) record criteria, source hashes and limitations. Aggregate CSVs are [household errors](household-errors.csv) and [state errors](state-errors.csv). Generated household-level prediction extracts remain local. The public site receives only aggregate evidence; its production profiles use all retained records, unlike the development-only diagnostic.','','## All state/DC results','','| State | Seasonal MAE, MWh | XGBoost MAE, MWh | Seasonal WAPE | XGBoost WAPE | Seasonal R² | XGBoost R² |','|---|---:|---:|---:|---:|---:|---:|']
for state,g in s.groupby('state'):
    x=g[g.model=='xgboost'].iloc[0];b=g[g.model=='same_month_three_year_mean'].iloc[0]
    lines.append(f'| {state} | {b.mae_mwh:,.0f} | {x.mae_mwh:,.0f} | {b.wape:.2%} | {x.wape:.2%} | {b.r2:.3f} | {x.r2:.3f} |')
(OUT/'report.md').write_text('\n'.join(lines)+'\n')
print('Rendered two evidence charts and complete evaluation report.')
