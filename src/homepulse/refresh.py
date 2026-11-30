"""Stage a complete seasonal snapshot; publish atomically only after validation.

No network credentials or household records enter the browser snapshot.
"""
import copy
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import sqlite3
import tempfile
import numpy as np
import pandas as pd

METHOD = 'same_month_three_year_mean'

def normalized_source_bytes(obs):
    """Stable, documented bytes for the active state-data provenance hash."""
    table = obs[['state', 'date', 'sales_mwh', 'customers']].copy()
    table['sales_mwh'] = table.sales_mwh.astype(float)
    table['customers'] = table.customers.astype('int64')
    return table.sort_values(['state', 'date']).to_csv(
        index=False, date_format='%Y-%m-%d', lineterminator='\n').encode()

def seasonal_metadata(metadata, obs):
    """Replace obsolete model/source descriptions without changing profile data."""
    result = copy.deepcopy(metadata)
    old_hash = result.pop('eia_source_sha256', None)
    if old_hash:
        result.setdefault('historical_study_eia_source_sha256', old_hash)
    result.update(
        forecast_method=METHOD,
        normalized_source_sha256=hashlib.sha256(normalized_source_bytes(obs)).hexdigest(),
        normalized_source_format='CSV: state,date,sales_mwh,customers; sorted state/date; ISO date; LF; UTF-8',
        method_decision='Seasonal mean selected using the documented historical comparison. Refreshing data is not predictive validation; evaluation reports describe separate checks.',
        limits=[
            'Home output is a planning scenario; state R2 does not measure household accuracy.',
            'Annual 2020 profile differences are assumed to hold in every target month.',
            'RECS primary residences and electricity customer accounts are different populations.',
            'Known on-site PV homes excluded; apartment solar not measured and RECS imputation remains.',
            'Latest revised EIA data used. Historical publication vintages not reconstructed.',
            'Seasonal forecasts average the prior three same-month sales values; accounts use target minus three months. XGBoost is an offline comparator.',
            'Annual household error evidence exists; monthly household accuracy and prediction intervals remain unvalidated.'
        ])
    return result

def read_workbook(path):
    raw = pd.read_excel(path, sheet_name='Monthly-States', header=None)
    if [str(raw.iloc[2,i]).strip() for i in (5,6)] != ['Megawatthours','Count'] or str(raw.iloc[0,4]).strip()!='RESIDENTIAL':
        raise ValueError('Expected residential sales in Megawatthours and customer Count.')
    rows=raw.iloc[3:,[0,1,2,3,5,6]].copy()
    rows.columns=['year','month','state','source_status','sales_mwh','customers']
    return rows

def validate_observations(rows, states, earliest_latest=None):
    required={'year','month','state','sales_mwh','customers'}
    if not required.issubset(rows.columns): raise ValueError('Source columns are missing.')
    g=rows.loc[rows.state.isin(states)].copy()
    if set(g.state)!=set(states): raise ValueError('Every state and D.C. must be present.')
    for c in ['year','month','sales_mwh','customers']:
        g[c]=pd.to_numeric(g[c],errors='raise')
        if not np.isfinite(g[c]).all(): raise ValueError('Missing or non-finite source value.')
    if not (g[['sales_mwh','customers']]>0).all().all(): raise ValueError('Sales and accounts must be positive.')
    if not ((g.customers%1==0)&(g.year%1==0)&(g.month%1==0)).all(): raise ValueError('Dates and accounts must be whole numbers.')
    g['date']=pd.to_datetime(dict(year=g.year,month=g.month,day=1),errors='raise')
    if g.duplicated(['state','date']).any(): raise ValueError('Duplicate state-month source row.')
    dates=pd.date_range(g.date.min(),g.date.max(),freq='MS')
    if len(dates)<39: raise ValueError('At least 39 complete historical months are required.')
    if earliest_latest and g.date.max()<pd.Timestamp(earliest_latest): raise ValueError('Source is older than the active snapshot.')
    for _,part in g.groupby('state'):
        if list(part.date.sort_values())!=list(dates): raise ValueError('Monthly coverage is incomplete or misaligned between states.')
    return g.sort_values(['state','date']).reset_index(drop=True)

def seasonal_rows(obs, targets):
    lookup=obs.set_index(['state','date']); result=[]
    for target in targets:
        target=pd.Timestamp(target); cutoff=target-pd.DateOffset(months=3)
        for state in sorted(obs.state.unique()):
            lag_dates=[target-pd.DateOffset(years=k) for k in (1,2,3)]
            if max(lag_dates)>cutoff: raise ValueError('A seasonal input is after the cutoff.')
            value=float(np.mean([lookup.loc[(state,d),'sales_mwh'] for d in lag_dates]))
            accounts=int(lookup.loc[(state,cutoff),'customers'])
            result.append(dict(state=state,month=target.strftime('%Y-%m'),forecast_mwh=value,
                seasonal_mean_mwh=value,forecast_method=METHOD,customer_count_assumption=accounts,
                latest_observation_month=cutoff.strftime('%Y-%m'),training_target_end=cutoff.strftime('%Y-%m')))
    return result

def build_snapshot(template, source):
    obs=validate_observations(source, template['states'], template['metadata']['latest_eia_observation'])
    latest=obs.date.max(); targets=pd.date_range(latest+pd.DateOffset(months=1),periods=3,freq='MS')
    data=copy.deepcopy(template)
    data.update(schema_version=3,snapshot_date=datetime.now(timezone.utc).date().isoformat())
    data['forecasts']=seasonal_rows(obs,targets)
    history=obs.groupby('state',group_keys=False).tail(24)[['state','date','sales_mwh']].copy()
    history['date']=history.date.dt.strftime('%Y-%m-%d')
    data['history']=history.to_dict('records')
    data['metadata']=seasonal_metadata(data['metadata'],obs)
    data['metadata'].update(forecast_method=METHOD,latest_eia_observation=latest.strftime('%Y-%m'),
        estimate_months=[d.strftime('%Y-%m') for d in targets],state_month_records=len(obs),forecast_rows=len(data['forecasts']),
        household_accuracy_validated=False,
        refresh_mode='Manually triggered, validated snapshot; last valid snapshot retained on failure')
    return data,obs

def refresh(template_path, source, snapshots_dir, validator, *, provenance=None):
    """Validator must check the complete candidate. Failure never overwrites active JSON."""
    active=Path(template_path); snapshots=Path(snapshots_dir); snapshots.mkdir(parents=True,exist_ok=True)
    previous=active.read_bytes(); template=json.loads(previous)
    candidate,obs=build_snapshot(template,source)
    if provenance:
        candidate['metadata']['refresh_source']=copy.deepcopy(provenance)
    run=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
    with tempfile.TemporaryDirectory(dir=snapshots) as staging:
        staging=Path(staging); db=staging/'observations.sqlite'
        with sqlite3.connect(db) as con:
            obs.to_sql('monthly_observations',con,index=False)
            pd.DataFrame(candidate['forecasts']).to_sql('forecasts',con,index=False)
            con.execute('CREATE UNIQUE INDEX state_month ON monthly_observations(state,date)')
            if con.execute('PRAGMA integrity_check').fetchone()[0]!='ok': raise ValueError('SQLite integrity check failed.')
        candidate['source_db_sha256']=hashlib.sha256(db.read_bytes()).hexdigest()
        payload=json.dumps(candidate,allow_nan=False,separators=(',',':')).encode()
        path=staging/'homepulse-data.json'; path.write_bytes(payload)
        validator(path)
        digest=hashlib.sha256(payload).hexdigest()
        archive=snapshots/f'{run}-{digest[:10]}'
        archive.mkdir(); (archive/'homepulse-data.json').write_bytes(payload)
        (archive/'observations.sqlite').write_bytes(db.read_bytes())
        source_csv=normalized_source_bytes(obs)
        (archive/'source-normalized.csv').write_bytes(source_csv)
        receipt=dict(status='validated',snapshot=archive.name,sha256=digest,
            latest_observation=candidate['metadata']['latest_eia_observation'],method=METHOD,
            source_rows=len(obs),forecast_rows=len(candidate['forecasts']),
            source=provenance or {'provider':'EIA','mode':'workbook'},
            normalized_source_sha256=hashlib.sha256(source_csv).hexdigest())
        (archive/'manifest.json').write_text(json.dumps(receipt,indent=2)+'\n')
        # Readers see either the old complete snapshot or the new complete snapshot.
        backup=active.with_name('homepulse-fallback.json')
        atomic_write(backup,previous)
        atomic_write(active,payload)
    return receipt

def atomic_write(path, payload):
    with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as stream:
        temp=Path(stream.name); stream.write(payload); stream.flush(); os.fsync(stream.fileno())
    try: os.replace(temp,path)
    finally: temp.unlink(missing_ok=True)
