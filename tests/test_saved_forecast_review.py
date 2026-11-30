"""Challenge the post-snapshot comparison; synthetic examples test logic, not accuracy."""
import importlib.util
from pathlib import Path
import pandas as pd
import pytest

spec = importlib.util.spec_from_file_location("review", Path(__file__).parents[1] / "scripts/review_saved_state_forecasts.py")
review = importlib.util.module_from_spec(spec)
spec.loader.exec_module(review)


def inputs():
    saved = pd.DataFrame(dict(state=["MA", "TX"], month=["2026-09"]*2,
        latest_observation_month=["2026-06"]*2, seasonal_mean_mwh=[100., 200.], xgboost_mwh=[140., 260.]))
    obs = pd.DataFrame(dict(state=["TX", "MA"], date=["2026-09-01"]*2, sales_mwh=[240., 120.]))
    return saved, obs


def test_matches_by_state_not_row_and_keeps_saved_predictions():
    saved, obs = inputs(); before = saved.copy(deep=True)
    rows, scores = review.score_month(saved, obs, "2026-09", ["MA", "TX"])
    assert list(rows.sales_mwh) == [120., 240.]
    assert scores[0]["mae_mwh"] == 30
    assert scores[0]["wape"] == pytest.approx(60/360)
    pd.testing.assert_frame_equal(saved, before)


@pytest.mark.parametrize("mode", ["missing", "duplicate", "leakage", "nonfinite"])
def test_no_silent_drops_or_invalid_scoring(mode):
    saved, obs = inputs()
    if mode == "missing": obs = obs.iloc[:1]
    if mode == "duplicate": obs = pd.concat([obs, obs.iloc[:1]])
    if mode == "leakage": saved.loc[0, "latest_observation_month"] = "2026-09"
    if mode == "nonfinite": obs.loc[0, "sales_mwh"] = float("nan")
    with pytest.raises(ValueError): review.score_month(saved, obs, "2026-09", ["MA", "TX"])
