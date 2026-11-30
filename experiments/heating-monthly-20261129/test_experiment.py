from pathlib import Path
import sqlite3
import numpy as np
import pandas as pd
import pytest
from experiment import (enrich_profiles, ReferenceMatcher, household_shape,
                        published_curve, predict_variants)

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT.parents[1]/'homepulse/data/raw/recs2020_public_v7.csv'
SHAPES = ROOT/'data/external-monthly/source-review/eia-monthly-shapes-20261129'


@pytest.fixture(scope='module')
def source():
    with sqlite3.connect(f'file:{ROOT}/data/homepulse_monthly.sqlite?mode=ro', uri=True) as con:
        p = pd.read_sql('select * from profiles', con)
        obs = pd.read_sql('select * from monthly_observations', con)
    raw = pd.read_csv(RAW, usecols=['DOEID','FUELHEAT','KWHSPH','KWHCOL','KWH'])
    req = pd.read_csv(ROOT/'data/external-monthly/raleigh-run-20261129/private-periods.csv')
    req = req.drop(columns=['source_sheet','source_row']).head(1)
    req['heating_fuel'] = 1
    return enrich_profiles(p, raw), obs, req, p, raw


def test_reference_join_rejects_wrong_labels(source):
    _, _, _, p, raw = source
    bad = raw.copy()
    bad.loc[bad.DOEID.eq(p.iloc[0].survey_id), 'KWH'] += 100
    with pytest.raises(AssertionError):
        enrich_profiles(p, bad)


def test_fuel_matching_preserves_support_thresholds(source):
    profiles, *_ = source
    matcher = ReferenceMatcher(profiles)
    old = matcher.match('NC', 3, 950)
    fuel = matcher.match('NC', 3, 950, 1)
    assert old['geography'] == 'South'
    assert fuel['geography'] == 'United States'
    assert fuel['attempts'][1]['n'] == 31
    assert not fuel['attempts'][1]['selected']
    assert fuel['n'] >= 50 and fuel['effective_n'] >= 30


def test_suppressed_shape_uses_complete_national_curve():
    heat, audit = published_curve(SHAPES/
        'CE8.2.M.2020.TotalSpaceHeatingElectricityConsumption.xlsx', 'South', 2013)
    assert audit['source_geography'] == 'All homes'
    assert audit['rejected'][0]['geography'] == 'South'
    assert audit['rounded_zero_months'] == [8]
    assert np.isfinite(heat).all() and np.all(heat >= 0)
    assert heat.sum() == pytest.approx(1)


def test_shapes_preserve_annual_component_totals_and_daily_baseload():
    heat = np.array([1,0,0,0,0,0,0,0,0,0,0,0])
    cool = np.roll(heat, 6)
    means = dict(kwh=1000., heating_kwh=200., cooling_kwh=100., other_kwh=700.)
    shape = household_shape(means, heat, cool, 2013)
    assert shape.sum() == pytest.approx(1)
    assert shape[0] == pytest.approx(.2 + .7*31/365)
    assert shape[1] == pytest.approx(.7*28/365)
    assert np.allclose(shape/household_shape(means,heat,cool,2013), 1.)


def test_actual_bills_rejected_and_future_state_records_do_not_change_predictions(source):
    p, obs, req, *_ = source
    with pytest.raises(ValueError, match='not labels'):
        predict_variants(req.assign(actual_kwh=500), obs, p, SHAPES)
    a, *_ = predict_variants(req, obs, p, SHAPES)
    modified = obs.copy()
    future = pd.to_datetime(modified.date) >= pd.Timestamp(req.iloc[0].period_start).replace(day=1)
    modified.loc[future, ['sales_mwh','customers']] *= 9
    b, *_ = predict_variants(req, modified, p, SHAPES)
    np.testing.assert_allclose(a.predicted_kwh, b.predicted_kwh, rtol=1e-12)
