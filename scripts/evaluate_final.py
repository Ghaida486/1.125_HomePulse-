"""Re-evaluate the seasonal household pipeline on the frozen November 15 split.

No tuning, new split, or outcome-dependent row removal. Only aggregate evidence is
exported to the website. Original XGBoost evidence is retained unchanged.
"""
import argparse
import hashlib
import json
import math
import sqlite3
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

def scores(frame, column, weights=None):
    y, p = frame.actual_kwh.to_numpy(), frame[column].to_numpy()
    residual = p-y
    mean = np.average(y, weights=weights)
    variance = np.average((y-mean)**2, weights=weights)
    return dict(n=len(y), mae_kwh=float(np.average(abs(residual), weights=weights)),
                rmse_kwh=float(np.sqrt(np.average(residual**2, weights=weights))),
                r2=float(1-np.average(residual**2, weights=weights)/variance) if variance else None)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--household-results', type=Path, required=True)
    parser.add_argument('--database', type=Path, default=ROOT/'data/homepulse_monthly.sqlite')
    parser.add_argument('--output', type=Path, default=ROOT/'reports/final-evaluation-20261129')
    args = parser.parse_args()
    out = args.output; out.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(f'file:{args.database}?mode=ro', uri=True) as con:
        obs = pd.read_sql_query('SELECT state,date,sales_mwh,customers FROM monthly_observations', con)
    obs['date'] = pd.to_datetime(obs.date)
    assert not obs.duplicated(['state','date']).any()
    lookup = obs.set_index(['state','date'])
    rows=[]
    for state in sorted(obs.state.unique()):
        for date in pd.date_range('2020-01-01','2020-12-01',freq='MS'):
            cutoff = date-pd.DateOffset(months=3)
            lag_dates = [date-pd.DateOffset(years=k) for k in (1,2,3)]
            assert max(lag_dates) <= cutoff
            sales = float(np.mean([lookup.loc[(state,d),'sales_mwh'] for d in lag_dates]))
            accounts=float(lookup.loc[(state,cutoff),'customers'])
            assert sales>0 and accounts>0
            # Explicit lookup dates make all future rows irrelevant to this estimate.
            rows.append(dict(state=state,month=date.strftime('%Y-%m'),cutoff=cutoff.strftime('%Y-%m'),
                             seasonal_mwh=sales,held_accounts=accounts,account_kwh=sales*1000/accounts))
    months=pd.DataFrame(rows)
    months.to_csv(out/'seasonal-2020-state-months.csv',index=False)
    annual=months.groupby('state').account_kwh.sum()
    frames={}
    hashes={}
    # Freeze and write estimates without actual labels before scoring them.
    for split in ('calibration','evaluation'):
        path=args.household_results/f'{split}-predictions-with-labels.csv'
        hashes[path.name]=hashlib.sha256(path.read_bytes()).hexdigest()
        old=pd.read_csv(path)
        pred=old[['survey_id','state','region','home_type','supported','factor','fallback_level','profile_n','profile_effective_n']].copy()
        pred['seasonal_kwh']=pred.state.map(annual)*pred.factor
        pred.to_csv(out/f'{split}-seasonal-predictions-before-labels.csv',index=False)
        assert 'actual_kwh' not in pred
        frame=pred.merge(old[['survey_id','actual_kwh','weight','regional_median_kwh','hybrid_kwh']],on='survey_id',validate='one_to_one')
        frames[split]=frame
    assert not set(frames['calibration'].survey_id)&set(frames['evaluation'].survey_id)
    cal=frames['calibration'].loc[frames['calibration'].supported].copy()
    test=frames['evaluation'].loc[frames['evaluation'].supported].copy()
    errors=np.sort(abs(cal.seasonal_kwh-cal.actual_kwh))
    q=float(errors[min(len(errors),math.ceil((len(errors)+1)*.8))-1])
    test['covered']=(test.actual_kwh>=np.maximum(0,test.seasonal_kwh-q))&(test.actual_kwh<=test.seasonal_kwh+q)
    results=[]
    for group in ('overall','home_type','region','fallback_level'):
        groups=[('All',test)] if group=='overall' else test.groupby(group)
        for value,g in groups:
            for field,method in [('seasonal_kwh','Seasonal household estimate'),('regional_median_kwh','Regional median'),('hybrid_kwh','Previous XGBoost household estimate')]:
                results.append(dict(group=group,value=str(value),method=method,**scores(g,field),
                    weighted_mae_kwh=scores(g,field,g.weight.to_numpy())['mae_kwh'],
                    annual_interval_coverage=float(g.covered.mean()) if field=='seasonal_kwh' else None))
    table=pd.DataFrame(results);table.to_csv(out/'household-errors.csv',index=False)
    state=pd.read_csv(ROOT/'reports/monthly/test-state-metrics.csv')
    state=state.loc[state.model.isin(['same_month_three_year_mean','xgboost'])]
    state.to_csv(out/'state-errors.csv',index=False)
    pivot=state.pivot(index='state',columns='model',values='mae_mwh')
    total=pd.read_csv(ROOT/'reports/monthly/test-predictions.csv')
    state_summary=[]
    for field in ['same_month_three_year_mean','xgboost']:
        error=total[field]-total.sales_mwh
        state_summary.append(dict(method=field,n=len(total),mae_mwh=float(abs(error).mean()),
             wape=float(abs(error).sum()/total.sales_mwh.sum()),r2=float(1-(error**2).sum()/((total.sales_mwh-total.sales_mwh.mean())**2).sum())))
    main_score=scores(test,'seasonal_kwh');base=scores(test,'regional_median_kwh')
    improvement=100*(1-main_score['mae_kwh']/base['mae_kwh'])
    result=dict(protocol=json.loads((ROOT/'docs/final-evaluation-protocol.json').read_text()),
        selected_method='same_month_three_year_mean',state_summary=state_summary,
        seasonal_state_mae_wins=int((pivot.same_month_three_year_mean<pivot.xgboost).sum()),
        state_count=len(pivot),state_errors=state.to_dict('records'),
        household_summary={**main_score,'baseline_mae_kwh':base['mae_kwh'],'improvement_pct':improvement,
            'original_15pct_target_met':bool(improvement>=15),'supported':len(test),'unsupported':len(frames['evaluation'])-len(test)},
        household_groups=json.loads(table.to_json(orient='records')),
        annual_uncertainty=dict(nominal_coverage=.8,calibration_n=len(cal),half_width_kwh=q,
            evaluation_coverage=float(test.covered.mean()),monthly_interval_validated=False),
        source_sha256=hashes,
        limitations=['Historical follow-up on already explored 2020 records, not fresh external validation.',
                     'Annual errors and intervals do not measure monthly household accuracy.',
                     'Survey support counts measure evidence volume, not guaranteed accuracy.'])
    (out/'evaluation.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    print(json.dumps({k:result[k] for k in ['household_summary','annual_uncertainty','seasonal_state_mae_wins','state_count']},indent=2))

if __name__=='__main__': main()
