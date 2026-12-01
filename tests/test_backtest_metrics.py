import numpy as np
import pandas as pd
import pytest

from mfportfolio import backtest, metrics

START, END = pd.Timestamp("2013-02-28"), pd.Timestamp("2025-09-30")


def test_corrected_schedule_is_out_of_sample_with_full_windows():
    quarters = backtest.schedule("2019-03-31", START, END, 71)
    assert quarters[0].label == "Q1 2019" and quarters[-1].label == "Q3 2025"
    assert len(quarters) == 27
    for q in quarters:
        assert q.train_end == q.hold_start - pd.offsets.MonthEnd(1)  # window ends the month before
        months = pd.date_range(q.train_start, q.train_end, freq="ME")
        assert len(months) == 71


def test_as_submitted_schedule_reproduces_date_drift_and_skip():
    quarters = backtest.schedule("2019-03-31", START, END, 71, as_submitted=True)
    q2 = next(q for q in quarters if q.label == "Q2 2019")
    assert q2.train_end == pd.Timestamp("2019-03-30")  # the 31 March month-end falls outside
    later_start = backtest.schedule("2019-03-31", pd.Timestamp("2013-03-31"), END, 71, as_submitted=True)
    assert later_start[0].label == "Q2 2019"  # Q1 2019 silently skipped


def test_run_holds_weights_for_their_calendar_quarter_only():
    idx = pd.date_range("2018-01-31", "2019-06-30", freq="ME")
    rets = pd.DataFrame({"a": 0.01, "b": 0.03}, index=idx)
    quarters = backtest.schedule("2019-03-31", pd.Timestamp("2018-01-31"), idx[-1], 12)
    table, monthly = backtest.run(quarters, lambda s, e: np.array([0.5, 0.5]), rets)
    assert list(table.index) == ["Q1 2019", "Q2 2019"]
    assert list(monthly.index) == list(pd.date_range("2019-01-31", "2019-06-30", freq="ME"))
    assert monthly.iloc[0] == pytest.approx(0.02)


def test_metrics_on_a_known_path():
    idx = pd.date_range("2020-01-31", periods=24, freq="ME")
    flat = pd.Series(0.01, idx)
    s = metrics.summarise(flat, rf_annual=0.0, initial=1_000_000)
    assert s["final_value_inr"] == pytest.approx(1_000_000 * 1.01**24)
    assert s["cagr_pct"] == pytest.approx((1.01**12 - 1) * 100)
    path = pd.Series([0.10, -0.50, 0.20], pd.date_range("2020-01-31", periods=3, freq="ME"))
    assert metrics.max_drawdown(path) == pytest.approx(-0.50)
