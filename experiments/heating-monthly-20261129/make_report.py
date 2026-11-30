"""Visualize the fixed experiment without selecting or changing its methods."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT/'reports/heating-monthly-20261129'
LABELS = {'current':'Current method', 'fuel_only':'+ Heating fuel',
          'monthly_shape_only':'+ Monthly pattern', 'fuel_and_shape':'+ Both changes'}
ORDER = list(LABELS)
COLORS = ['#8193a3','#4784c0','#b2bbc3','#078b82']


def save(fig, name):
    fig.savefig(OUT/f'{name}.png', dpi=170, facecolor='white')
    fig.savefig(OUT/f'{name}.svg', facecolor='white')
    plt.close(fig)


def main():
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,
                         'axes.spines.top':False,'axes.spines.right':False,
                         'axes.titleweight':'bold','axes.labelcolor':'#344d60',
                         'text.color':'#193348','xtick.color':'#344d60','ytick.color':'#344d60'})
    m = pd.read_csv(OUT/'metrics.csv').set_index('method')
    b = pd.read_csv(OUT/'bill-comparisons.csv')
    g = pd.read_csv(OUT/'group-errors.csv')
    fig, axes = plt.subplots(1,2,figsize=(12,5.2), gridspec_kw={'width_ratios':[1.22,1]})
    y=np.arange(4)
    axes[0].barh(y,m.loc[ORDER].mae_kwh,color=COLORS,height=.58)
    axes[0].set_yticks(y,list(LABELS.values()))
    axes[0].invert_yaxis();axes[0].set_xlim(0,320)
    axes[0].set_title('Average error per bill\nLower is better',loc='left',pad=15)
    axes[0].set_xlabel('kWh'); axes[0].grid(axis='x',alpha=.15);axes[0].set_axisbelow(True)
    for i,method in enumerate(ORDER):
        axes[0].text(m.loc[method].mae_kwh+5,i,f'{m.loc[method].mae_kwh:.0f}',va='center',weight='bold')
    axes[1].barh(y,m.loc[ORDER].r2,color=COLORS,height=.58)
    axes[1].set_yticks(y,['']*4);axes[1].invert_yaxis();axes[1].set_xlim(-.8,.05)
    axes[1].set_title('R²\nHigher is better',loc='left',pad=15)
    axes[1].axvline(0,color='#344d60',lw=1)
    axes[1].grid(axis='x',alpha=.15);axes[1].set_axisbelow(True)
    for i,method in enumerate(ORDER):
        axes[1].text(m.loc[method].r2-.025,i,f'{m.loc[method].r2:.3f}',va='center',ha='right',weight='bold')
    fig.suptitle('HomePulse household experiment',x=.035,ha='left',fontsize=20,weight='bold',y=.98)
    fig.text(.035,.865,'Both changes reduced average error by 17.1%; R² remains negative.',fontsize=12)
    fig.text(.035,.04,'Same 135 bills · 27 gas-heated attached homes · Raleigh, Jan–May 2013\nDevelopment retest of previously examined data; app unchanged.',fontsize=10,color='#566c7c')
    fig.subplots_adjust(left=.19,right=.97,top=.69,bottom=.22,wspace=.24)
    save(fig,'method-comparison')

    periods=g[g.group.eq('period_start')].pivot(index='value',columns='method',values='mae_kwh')
    fig,ax=plt.subplots(figsize=(10.5,5.3))
    x=np.arange(len(periods))
    for method,color in [('current','#4784c0'),('fuel_and_shape','#078b82')]:
        ax.plot(x,periods[method],'-o',lw=2.8,ms=7,color=color,label=LABELS[method])
    ax.set_xticks(x,['Jan 2–29','Jan 29–Feb 26','Feb 26–Mar 27','Mar 27–Apr 30','Apr 30–May 30'])
    ax.set_ylim(0,410);ax.set_ylabel('Average absolute error (kWh per bill)')
    ax.set_title('Improvement was strongest in winter',loc='left',fontsize=18,pad=18)
    ax.legend(frameon=False,loc='upper left');ax.grid(axis='y',alpha=.18)
    fig.text(.11,.03,'27 homes in every billing period. The combined method was worse in the final two periods.',fontsize=10)
    fig.subplots_adjust(left=.11,right=.98,bottom=.19,top=.84)
    save(fig,'errors-by-period')

    fig,axes=plt.subplots(1,2,figsize=(11.7,5.7),sharex=True,sharey=True)
    limit=float(np.ceil(max(b.actual_kwh.max(),b.predicted_kwh.max())/200)*200)
    for ax,method,color in zip(axes,['current','fuel_and_shape'],['#4784c0','#078b82']):
        q=b[b.method.eq(method)]
        ax.scatter(q.actual_kwh,q.predicted_kwh,s=25,alpha=.55,color=color,edgecolor='none')
        ax.plot([0,limit],[0,limit],'--',color='#596c79',lw=1,label='Perfect prediction')
        ax.set_xlim(0,limit);ax.set_ylim(0,limit);ax.set_aspect('equal',adjustable='box')
        ax.set_title(f'{LABELS[method]}\nR² = {m.loc[method].r2:.3f}',fontsize=14)
        ax.set_xlabel('Actual bill electricity (kWh)');ax.grid(alpha=.13)
        ax.legend(frameon=False,fontsize=9,loc='upper left')
    axes[0].set_ylabel('Estimated bill electricity (kWh)')
    fig.suptitle('Estimated versus actual household bills',fontsize=18,weight='bold',x=.07,ha='left',y=.98)
    fig.text(.07,.02,'All 135 bills shown; no outliers removed. Points below the diagonal are underestimates.\nBills are 27–34 days long, not manufactured calendar-month actuals.',fontsize=10)
    fig.subplots_adjust(left=.08,right=.98,bottom=.19,top=.8,wspace=.18)
    save(fig,'actual-versus-estimated')

    home=g[g.group.eq('household_id')].pivot(index='value',columns='method',values='mae_kwh')
    improved=int((home.fuel_and_shape<home.current).sum())
    header='| Method | MAE (kWh/bill) | RMSE (kWh) | Bias (kWh) | R² | Within ±20% |\n|---|---:|---:|---:|---:|---:|\n'
    table=header
    for method in ORDER+['state_account_baseline']:
        r=m.loc[method]
        table+=f'| {LABELS.get(method,"Unadjusted state-account baseline")} | {r.mae_kwh:.1f} | {r.rmse_kwh:.1f} | {r.bias_kwh:+.1f} | {r.r2:.3f} | {100*r.within_20pct:.1f}% |\n'
    periodtable='| Billing period | Current MAE | Combined MAE |\n|---|---:|---:|\n'
    for dates,(_,r) in zip(['Jan 2–29','Jan 29–Feb 26','Feb 26–Mar 27','Mar 27–Apr 30','Apr 30–May 30'],periods.iterrows()):
        periodtable+=f'| {dates} | {r.current:.1f} | {r.fuel_and_shape:.1f} |\n'
    report=f'''# Heating fuel and monthly calculation: experiment results

**Result: a modest improvement, not a validated accurate household estimator.**
Adding heating fuel and the revised seasonal adjustment reduced average absolute
error from **265.7 to 220.3 kWh per bill (17.1%)**. R² improved from **−0.609 to
−0.311**, but stayed negative. The app and deployed model were not changed.

This is a development retest of the previously examined Raleigh data, completed
November 29, 2026. All four methods were fixed before computing their scores.
The original unfavorable evaluation remains unchanged in
`../raleigh-billing-evaluation-20261129/`.

## Same cases, four methods

27 attached homes in two Raleigh developments; 135 real electricity bills,
January 2–May 30, 2013, with 27–34 days per bill. Each version covered all 135
bills. No homes, periods or outliers were removed. The source describes natural
gas heating in both developments. This is not a test of high-rise apartments.

{table}

MAE is the average absolute miss. RMSE penalizes larger misses. Negative bias
means underprediction. R² = 1 − sum((actual − estimate)²) /
sum((actual − overall actual mean)²), across the 135 bills. A negative value means
squared errors exceed those of the single observed mean on these cases. That
observed mean is an evaluation reference, not a deployable forecast using future
labels. State-forecast R² is not involved in any household score here.

![Four-method comparison](method-comparison.png)

## What changed

1. **Heating fuel:** match type, size band and main fuel in the RECS reference
   households. Raleigh's added input was natural gas, taken from field metadata.
   No previous electricity bills were supplied to the prediction function.
2. **Monthly calculation:** replace the fixed annual profile multiplier with a
   month-dependent ratio. RECS peer groups supply weighted annual electrical
   heating, cooling and other-use shares. Published EIA monthly end-use curves
   distribute those components across months. The state's existing seasonal
   forecast remains the starting point.
3. **Timing:** align monthly predictions with each original bill's exact dates.
   Actual bill kWh is unchanged; no invented monthly labels are created.

The state method remains the three-prior-years seasonal mean, not XGBoost.
This tests the household adjustment where the earlier errors occurred.
Reference end-use amounts are EIA calibrated estimates for other survey homes;
they are not the evaluated home's usage inputs or separately metered components.

Adding fuel alone reduced MAE by 8.0%. Changing the monthly shape alone was
slightly worse (0.2%). The combined method reduced RMSE from 322.5 to 291.1 kWh.
{improved} of 27 homes had lower average absolute error; {27-improved} had higher error.
Only 37.8% of combined predictions were within ±20% of actual usage, versus 29.6%
before. The combined method underpredicted by 124.8 kWh per bill on average.

## Where it helped—and where it did not

{periodtable}

All periods contain the same 27 homes. The improvement is concentrated in the
earlier winter bills. Performance worsens in the final two periods. Consequently,
the overall improvement does not establish a better year-round household method.

![Errors by period](errors-by-period.png)

![Estimated versus actual](actual-versus-estimated.png)

## Survey support and assumptions

- The unchanged minimum is 50 peers and Kish effective n of 30, with state,
  region, then national fallback. Survey weights come from EIA (NWEIGHT).
- Below 1,000 sq ft, the original South group has 84 homes. Only 31 South homes
  also match natural gas, so the fuel variant uses 122 national peers
  (effective n 93.7). This is broader geography, not more local information.
- At 1,000–1,499 sq ft, the original South group has 209 homes; fuel matching
  uses 89 South homes (effective n 69.5). Fuel effects therefore cannot be
  separated from changed peer composition by these four comparisons alone.
- The South heating curve contains a suppressed Q cell. The experiment uses
  the national heating curve instead; it does not invent that regional value.
  South cooling values are complete. A published asterisk for a rounded near-zero
  value is approximated by zero. Calendar adjustment accounts for 2020's leap day.
- The same regional component curves apply to peer and reference groups. Other
  electricity is assumed constant per day, so water-heating and occupancy
  seasonality are not separately modeled. The month-dependent ratio can change
  the final annual sum; it does not guarantee the old annual total is preserved.
- 2020 seasonal patterns applied to 2013 bills do not capture actual 2013 weather.
  The source lacks complete occupancy and per-unit solar histories. This remains
  a conditional retrospective case study, not a forecast available in 2013.

## Verification and decision

Ten focused tests passed, including existing bill-alignment tests, strict input
validation, unchanged predictions when later state records are altered, reference
join integrity, support fallback and component-shape normalization. The control
reproduced the original predictions and scores. Source and prediction hashes
were saved before this run loaded actual labels. 55 production files/database
artifacts remained unchanged. No parameter was fitted to Raleigh bills.

**Recommendation:** keep this as a documented candidate and keep the app
unchanged for now. The result supports further investigation of heating fuel,
but not a claim of accurate individual monthly estimates or a validated interval.
Further confirmation should include different homes, electric-heating cases and
summer observations. The existing 135 bills have now informed development and
cannot serve as a new independent final validation.

## Reproduce and inspect

Code and fixed protocol: `../../experiments/heating-monthly-20261129/`.
Run from the repository root in an environment with pandas, NumPy, openpyxl,
Plotly (existing imports), matplotlib and pytest:

```sh
PYTHONPATH=src python -m pytest experiments/heating-monthly-20261129/test_experiment.py tests/test_billing_evaluation.py -q
PYTHONPATH=src python experiments/heating-monthly-20261129/run_experiment.py --recs /path/to/recs2020_public_v7.csv --out /path/to/new-output-directory
```

The runner refuses to overwrite already scored results. Original source downloads
and earlier Raleigh intake files must be present at the paths specified in code.
The fixture's RECS path follows this workspace's existing data layout; for another
checkout, update the fixture path. `make_report.py` renders this saved report
directory without refitting or changing scores.

Evidence: `metrics.csv`, `bill-comparisons.csv`, `group-errors.csv`,
`survey-support.csv`, `monthly-contributions.csv`, `monthly-shapes.json`,
`inputs-receipt.json`, `prediction-freeze.json`, and `verification.json`.

Sources:
- [DOE Raleigh field study and actual utility bills](https://data.openei.org/submissions/5262)
- [EIA RECS 2020 microdata and codebook](https://www.eia.gov/consumption/residential/data/2020/index.php?view=microdata)
- [EIA monthly electricity end-use tables CE8.2 and CE8.3](https://www.eia.gov/consumption/residential/data/2020/index.php?view=consumption)
'''
    (OUT/'report.md').write_text(report)
    print('Saved report and three figures (PNG and SVG).')


if __name__ == '__main__':
    main()
