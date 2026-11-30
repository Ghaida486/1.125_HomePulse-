import json
import hashlib
from pathlib import Path
import numpy as np
import pandas as pd
import pytest
from homepulse.refresh import read_workbook,validate_observations,seasonal_rows,refresh
from homepulse.monthly import ROOT,STATES

@pytest.fixture(scope='module')
def obs():
    return validate_observations(read_workbook(ROOT/'data/sources/eia_monthly_state_sales.xlsx'),STATES)

def test_seasonal_forecast_is_independent_of_later_observations(obs):
    target=pd.Timestamp('2025-01-01');cutoff=target-pd.DateOffset(months=3)
    before=seasonal_rows(obs,[target])
    changed=obs.copy();changed.loc[changed.date>cutoff,['sales_mwh','customers']]*=100
    assert seasonal_rows(changed,[target])==before
    row=next(r for r in before if r['state']=='MA')
    reference=obs.loc[(obs.state=='MA')&obs.date.isin([target-pd.DateOffset(years=k) for k in [1,2,3]]),'sales_mwh'].mean()
    assert row['forecast_mwh']==pytest.approx(reference)

@pytest.mark.parametrize('mode',['missing_month','duplicate','negative','nonfinite','fractional_count','missing_state','older_source'])
def test_corrupt_input_rejected(obs,mode):
    x=obs.copy()
    if mode=='missing_month':x=x.drop(x.index[1])
    if mode=='duplicate':x=pd.concat([x,x.iloc[[0]]])
    if mode=='negative':x.loc[0,'sales_mwh']=-1
    if mode=='nonfinite':x.loc[0,'sales_mwh']=np.nan
    if mode=='fractional_count':
        x['customers']=x.customers.astype(float)
        x.loc[0,'customers']=100.5
    if mode=='missing_state':x=x.loc[x.state!='DC']
    if mode=='older_source':x=x.loc[x.date<'2026-08-01']
    with pytest.raises(ValueError):validate_observations(x,STATES,'2026-08')

def test_failed_refresh_keeps_active_and_fallback(tmp_path,obs):
    template=json.loads((ROOT/'web-app-20261116/public/assets/homepulse-data.json').read_text())
    template['metadata']['latest_eia_observation']='2026-08'
    payload=json.dumps(template).encode()
    active=tmp_path/'homepulse-data.json';active.write_bytes(payload)
    backup=tmp_path/'homepulse-fallback.json';backup.write_bytes(payload)
    def reject(path):raise ValueError('Candidate contract failed')
    with pytest.raises(ValueError):refresh(active,obs,tmp_path/'snapshots',reject)
    assert active.read_bytes()==payload and backup.read_bytes()==payload
    assert not list((tmp_path/'snapshots').glob('*/manifest.json'))

def test_successful_refresh_archives_and_atomically_promotes(tmp_path,obs):
    active=tmp_path/'homepulse-data.json'
    template=json.loads((ROOT/'web-app-20261116/public/assets/homepulse-data.json').read_text())
    template['metadata']['latest_eia_observation']='2026-08'
    old=json.dumps(template).encode();active.write_bytes(old)
    def validate(path):
        d=json.loads(path.read_text());assert len(d['forecasts'])==153
        assert all(r['forecast_method']=='same_month_three_year_mean' for r in d['forecasts'])
    receipt=refresh(active,obs,tmp_path/'snapshots',validate)
    assert receipt['status']=='validated'
    assert (tmp_path/'homepulse-fallback.json').read_bytes()==old
    archive=tmp_path/'snapshots'/receipt['snapshot']
    assert active.read_bytes()==(archive/'homepulse-data.json').read_bytes()
    assert (archive/'observations.sqlite').is_file()
    # Active provenance must describe this release, not the historical workbook
    # inherited from the template. The receipt and archived bytes must agree.
    current=json.loads(active.read_bytes())
    digest=hashlib.sha256((archive/'source-normalized.csv').read_bytes()).hexdigest()
    assert current['metadata']['normalized_source_sha256']==digest==receipt['normalized_source_sha256']
    assert 'eia_source_sha256' not in current['metadata']
    assert current['metadata']['historical_study_eia_source_sha256']
    assert all('production models refit' not in x for x in current['metadata']['limits'])
