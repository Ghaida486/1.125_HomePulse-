import numpy as np
import pandas as pd
import pytest

from homepulse.billing_evaluation import billing_segments, freeze_bill_predictions, bill_metrics


def inputs():
    dates = pd.date_range("2010-01-01", "2013-12-01", freq="MS")
    obs = pd.DataFrame(dict(state="NC", date=dates, sales_mwh=310., customers=1000))
    # A sufficiently supported attached-home group; a second group changes
    # the geography mean, allowing a nontrivial adjustment test.
    survey = pd.DataFrame([dict(state="NC",region="SOUTH",home_type=t,
        size_band="1,000–1,499 sq ft",weight=1.,kwh=val)
        for t,val in [(3,6000.),(2,12000.)] for _ in range(60)])
    request = pd.DataFrame([dict(bill_id="b",household_id="h",state="NC",home_type=3,
        area_sqft=1025,period_start="2013-01-29",period_end="2013-02-26")])
    return request,obs,survey


def test_month_boundary_and_leap_day():
    s = billing_segments("2012-02-28","2012-03-02")
    assert [v["overlap_days"] for v in s] == [2,1]
    assert [v["days_in_month"] for v in s] == [29,31]
    assert sum(v["overlap_days"] for v in s) == 3
    full = billing_segments("2013-04-01","2013-05-01")
    assert full[0]["fraction"] == 1


def test_alignment_and_future_state_invariance():
    request,obs,survey = inputs()
    p,c = freeze_bill_predictions(request,obs,survey)
    expected_base = 310*(3/31 + 25/28)
    assert p.iloc[0].baseline_kwh == pytest.approx(expected_base)
    assert p.iloc[0].predicted_kwh == pytest.approx(expected_base*2/3)
    assert sum(c.overlap_days) == 28
    changed = obs.copy()
    changed.loc[changed.date > "2012-11-01",["sales_mwh","customers"]] = 999999
    p2,_ = freeze_bill_predictions(request,changed,survey)
    pd.testing.assert_frame_equal(p,p2)


def test_labels_are_rejected_and_overlaps_fail():
    request,obs,survey = inputs()
    with pytest.raises(ValueError,match="no usage labels"):
        freeze_bill_predictions(request.assign(actual_kwh=700),obs,survey)
    second = request.assign(bill_id="other",period_start="2013-02-01")
    with pytest.raises(ValueError,match="Overlapping"):
        freeze_bill_predictions(pd.concat([request,second]),obs,survey)


def test_missing_history_is_not_filled():
    request,obs,survey = inputs()
    p,c = freeze_bill_predictions(request,obs.loc[obs.date != "2010-01-01"],survey)
    assert p.iloc[0].status == "missing_historical_state_inputs"
    assert pd.isna(p.iloc[0].predicted_kwh)
    assert c.empty


def test_metric_direction_and_household_weighting():
    data = pd.DataFrame(dict(household_id=["a","a","b"],actual_kwh=[100.,100.,300.],
                             prediction=[120.,120.,200.]))
    m = bill_metrics(data,"prediction")
    assert m["household_mean_mae_kwh"] == 60
    assert m["mae_kwh"] == pytest.approx(140/3)
    assert m["bias_kwh"] == -20
    assert m["within_20pct"] == pytest.approx(2/3)
    assert np.isfinite(m["r2"])
