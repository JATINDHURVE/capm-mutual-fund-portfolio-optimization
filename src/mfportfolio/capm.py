"""CAPM betas and expected returns.

Two versions are kept on purpose:

* `as_submitted_expected_returns` reproduces the original project's monthly series,
  including its unit mismatch (an annual risk-free rate combined with a monthly
  market return), so the original results can be traced.
* `capm_expected_returns` is the corrected estimate used by the corrected backtest.
"""

from __future__ import annotations

import pandas as pd


def expanding_betas(fund_returns: pd.DataFrame, market: pd.Series) -> pd.DataFrame:
    """Beta of each fund on the market using all data from the start up to each month.

    beta_t = Cov(R_i, R_m) / Var(R_m) over months 1..t. The first month has no beta.
    """
    variance = market.expanding(min_periods=2).var()
    betas = {fund: fund_returns[fund].expanding(min_periods=2).cov(market) / variance for fund in fund_returns}
    return pd.DataFrame(betas)


def as_submitted_expected_returns(fund_returns: pd.DataFrame, market: pd.Series, rf_annual: pd.Series) -> pd.DataFrame:
    """Original monthly 'expected return' series: E(R) = rf + beta * (Rm - rf).

    rf is an annual rate and Rm a monthly return, exactly as in the original code.
    """
    betas = expanding_betas(fund_returns, market).iloc[1:]
    rf = rf_annual.reindex(betas.index)
    rm = market.reindex(betas.index)
    return betas.mul(rm - rf, axis=0).add(rf, axis=0)


def window_betas(fund_returns: pd.DataFrame, market: pd.Series) -> pd.Series:
    """Beta of each fund over one estimation window."""
    return fund_returns.apply(lambda r: r.cov(market)) / market.var()


def capm_expected_returns(fund_returns: pd.DataFrame, market: pd.Series, rf_annual: pd.Series) -> pd.Series:
    """Corrected annual CAPM expected returns from one estimation window.

    E(R_i) = rf + beta_i * E(Rm - rf), with
      * beta_i estimated on the window's monthly returns,
      * the market risk premium = average monthly excess market return x 12,
      * rf = the latest annual risk-free rate in the window.
    Everything is in annual units.
    """
    rf_monthly = rf_annual.reindex(market.index) / 12
    premium_annual = float((market - rf_monthly).mean() * 12)
    rf_now = float(rf_annual.reindex(market.index).iloc[-1])
    return rf_now + window_betas(fund_returns, market) * premium_annual
