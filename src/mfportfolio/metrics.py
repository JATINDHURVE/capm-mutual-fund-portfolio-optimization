"""Performance metrics for a series of monthly returns."""

from __future__ import annotations

import numpy as np
import pandas as pd


def max_drawdown(monthly_returns: pd.Series) -> float:
    """Largest peak-to-trough fall of the cumulative value, as a negative fraction."""
    value = (1 + monthly_returns).cumprod()
    return float((value / value.cummax() - 1).min())


def summarise(monthly_returns: pd.Series, rf_annual: float, initial: float) -> dict:
    """Final value, CAGR, volatility, Sharpe ratio and max drawdown.

    Sharpe = (CAGR - rf) / annualised volatility, with rf an annual rate.
    """
    growth = float((1 + monthly_returns).prod())
    years = len(monthly_returns) / 12
    cagr = growth ** (1 / years) - 1
    volatility = float(monthly_returns.std() * np.sqrt(12))
    return {
        "months": len(monthly_returns),
        "first_month": monthly_returns.index[0].strftime("%Y-%m"),
        "last_month": monthly_returns.index[-1].strftime("%Y-%m"),
        "final_value_inr": initial * growth,
        "total_return_pct": (growth - 1) * 100,
        "cagr_pct": cagr * 100,
        "volatility_pct": volatility * 100,
        "sharpe": (cagr - rf_annual) / volatility,
        "max_drawdown_pct": max_drawdown(monthly_returns) * 100,
    }
