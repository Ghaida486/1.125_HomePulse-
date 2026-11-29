"""Challenge annual diagnostic boundaries; synthetic data never measures accuracy."""
import importlib.util
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

spec = importlib.util.spec_from_file_location("annual_audit", Path(__file__).resolve().parents[1]/"scripts/audit_annual_households.py")
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)


def development():
    return pd.DataFrame(dict(survey_id=range(160), state=["MA"]*160,
        region=["Northeast"]*160, home_type=[5]*80+[2]*80,
        area_sqft=[1100]*80+[2200]*80, weight=[1.0]*160,
        kwh=[6000.0]*80+[12000.0]*80))


def inputs():
    return pd.DataFrame([dict(survey_id=999, state="MA", region="Northeast", home_type=5, area_sqft=1100)])


def test_prediction_rejects_the_answer_and_agrees_with_production_matcher():
    from homepulse.monthly import profile_adjustment, size_band
    dev = development()
    result = audit.predict_without_labels(dev, inputs(), {"MA": 9000})
    profiles = dev.assign(size_band=dev.area_sqft.map(size_band))
    production = profile_adjustment(profiles, "MA", 5, 1100)
    assert result.iloc[0].factor == pytest.approx(production["factor"])
    assert result.iloc[0].seasonal_kwh == pytest.approx(6000)
    with pytest.raises(ValueError, match="characteristics only"):
        audit.predict_without_labels(dev, inputs().assign(actual_kwh=6000), {"MA": 9000})


def test_no_heldout_labels_or_rows_can_enter_development_matching():
    source = pd.concat([development().assign(split="development"),
        inputs().assign(split="evaluation", kwh=1.0, weight=1.0)], ignore_index=True)
    def predict(frame):
        return audit.predict_without_labels(frame.loc[frame.split.eq("development")],
            frame.loc[frame.split.eq("evaluation"), audit.INPUTS], {"MA": 9000})
    before = predict(source)
    source.loc[source.split.eq("evaluation"), ["kwh", "weight"]] = 1e9
    pd.testing.assert_frame_equal(before, predict(source))


def test_future_state_records_do_not_change_annual_estimate():
    dates = pd.date_range("2017-01-01", "2021-12-01", freq="MS")
    obs = pd.DataFrame(dict(date=dates, state="MA", sales_mwh=100, customers=100))
    before = audit.seasonal_annual(obs)
    # The last allowed account count is September 2020; sales use 2017–2019.
    obs.loc[obs.date > "2020-09-01", ["sales_mwh", "customers"]] = 1e9
    assert audit.seasonal_annual(obs) == before == {"MA": 12000.0}
    obs.loc[obs.date.eq("2017-01-01"), "sales_mwh"] = 200
    assert audit.seasonal_annual(obs)["MA"] > before["MA"]


def test_unsupported_is_retained_and_large_errors_are_not_trimmed():
    other = inputs().assign(survey_id=1000, home_type=1)
    pred = audit.predict_without_labels(development(), pd.concat([inputs(), other]), {"MA": 9000})
    assert list(pred.supported) == [True, False]
    assert np.isnan(pred.iloc[1].seasonal_kwh)
    test = pd.concat([pred.iloc[[0]]]*2, ignore_index=True).assign(actual_kwh=[6000, 106000], weight=1)
    summary = audit.summarize(test)
    row = summary.loc[summary.group.eq("overall") & summary.method.eq("HomePulse")].iloc[0]
    assert row.n == 2 and row.mae_kwh == 50000
    assert row.p90_absolute_error_kwh == 90000
    assert row.bias_kwh == -50000
