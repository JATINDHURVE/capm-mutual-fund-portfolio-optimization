import numpy as np
import pandas as pd
import pytest

from mfportfolio import capm


def _months(n):
    return pd.date_range("2015-01-31", periods=n, freq="ME")


def test_expanding_beta_matches_explicit_loop():
    rng = np.random.default_rng(0)
    idx = _months(40)
    market = pd.Series(rng.normal(0.01, 0.05, 40), idx)
    funds = pd.DataFrame({"A": 1.3 * market + rng.normal(0, 0.02, 40)}, idx)
    betas = capm.expanding_betas(funds, market)
    assert np.isnan(betas["A"].iloc[0])
    for t in (1, 10, 39):
        f, m = funds["A"].iloc[: t + 1], market.iloc[: t + 1]
        assert betas["A"].iloc[t] == pytest.approx(f.cov(m) / m.var())


def test_window_beta_recovers_known_beta():
    rng = np.random.default_rng(1)
    idx = _months(600)
    market = pd.Series(rng.normal(0.01, 0.05, 600), idx)
    funds = pd.DataFrame({"low": 0.6 * market + rng.normal(0, 0.005, 600), "high": 1.5 * market + rng.normal(0, 0.005, 600)}, idx)
    betas = capm.window_betas(funds, market)
    assert betas["low"] == pytest.approx(0.6, abs=0.02)
    assert betas["high"] == pytest.approx(1.5, abs=0.02)


def test_corrected_capm_is_in_annual_units():
    idx = _months(24)
    rf = pd.Series(0.06, idx)  # 6% a year
    market = pd.Series(0.06 / 12 + 0.005, idx)  # excess return 0.5% a month = 6% a year
    market.iloc[::2] += 0.01  # give the market some variance
    market.iloc[1::2] -= 0.01
    funds = pd.DataFrame({"beta2": 2 * market - 0.06 / 12}, idx)  # beta exactly 2
    er = capm.capm_expected_returns(funds, market, rf)
    # E(R) = rf + beta * premium = 6% + 2 * 6% = 18% a year
    assert er["beta2"] == pytest.approx(0.18, abs=1e-9)


def test_as_submitted_formula_mixes_annual_rf_with_monthly_market_return():
    idx = _months(3)
    market = pd.Series([0.0, 0.02, 0.02], idx)
    funds = pd.DataFrame({"A": [0.0, 0.04, 0.04]}, idx)  # expanding beta = 2 from month 2
    rf = pd.Series(0.06, idx)
    er = capm.as_submitted_expected_returns(funds, market, rf)
    # rf + beta * (Rm - rf) with rf annual (0.06) and Rm monthly (0.02): 0.06 + 2 * (-0.04)
    assert er["A"].iloc[0] == pytest.approx(-0.02)
