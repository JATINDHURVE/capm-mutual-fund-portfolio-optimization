"""Run every strategy in one of two modes.

* as_submitted=True  reproduces the original project's calculation.
* as_submitted=False is the corrected study (see README, "Corrections").
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from . import backtest, capm, config, metrics
from .data import Dataset
from .optimize import erc_weights, mvo_weights


def _mvo_fn(inputs: pd.DataFrame, profile: dict, as_submitted: bool, capm_inputs=None):
    """Weight function for mean-variance on a rolling window.

    `inputs` supplies the window used for mean and covariance. In the corrected CAPM
    strategy, `capm_inputs(window_start, window_end)` replaces the historical mean.
    """

    def weights(train_start, train_end):
        window = inputs.loc[train_start:train_end]
        if as_submitted and len(window) < 60:
            return None
        mu = window.mean().values * 12 if capm_inputs is None else capm_inputs(train_start, train_end)
        cov = window.cov().values * 12
        try:
            w = mvo_weights(mu, cov, profile["alpha"], profile["bounds"])
        except RuntimeError:
            if as_submitted:  # the original skipped quarters whose optimisation failed
                return None
            raise
        if as_submitted and abs(w.sum() - 1) > 0.01:
            w = w / w.sum()
        return w

    return weights


def run_study(data: Dataset, as_submitted: bool) -> tuple[pd.DataFrame, dict[str, pd.Series], dict[str, pd.DataFrame]]:
    """Return (metrics table, monthly returns by strategy, weights by strategy)."""
    funds = data.fund_returns
    market = data.index_returns[config.MARKET].reindex(funds.index)
    end = funds.index.max()

    def quarters(series_start):
        return backtest.schedule(config.FIRST_QUARTER_END, series_start, end, config.WINDOW_MONTHS, as_submitted)

    returns, weights = {}, {}

    for name, profile in config.PROFILES.items():
        # Static MVO: historical mean returns.
        fn = _mvo_fn(funds, profile, as_submitted)
        weights[f"static_mvo_{name}"], returns[f"static_mvo_{name}"] = backtest.run(quarters(funds.index.min()), fn, funds)

        # CAPM MVO.
        if as_submitted:
            er = capm.as_submitted_expected_returns(funds, market, data.risk_free)
            fn = _mvo_fn(er, profile, as_submitted)
            q = quarters(er.index.min())
        else:

            def capm_inputs(train_start, train_end):
                window = funds.loc[train_start:train_end]
                return capm.capm_expected_returns(window, market.loc[window.index], data.risk_free).values

            fn = _mvo_fn(funds, profile, as_submitted, capm_inputs)
            q = quarters(funds.index.min())
        weights[f"capm_mvo_{name}"], returns[f"capm_mvo_{name}"] = backtest.run(q, fn, funds)

    rng = np.random.default_rng(config.SEED)

    def erc(train_start, train_end):
        window = funds.loc[train_start:train_end]
        return erc_weights(window.cov().values * 12, config.ERC_BOUNDS, config.ERC_STARTS, rng)

    weights["equal_risk_contribution"], returns["equal_risk_contribution"] = backtest.run(quarters(funds.index.min()), erc, funds)

    equal = np.full(funds.shape[1], 1 / funds.shape[1])
    weights["equal_weight"], returns["equal_weight"] = backtest.run(quarters(funds.index.min()), lambda s, e: equal, funds)

    # Passive indices. The original measured them from January 2013, a longer and
    # different period from the portfolios; the corrected study uses the same months.
    backtest_months = returns["static_mvo_aggressive"].index
    for idx in config.INDEX_TICKERS:
        series = data.index_returns[idx].dropna()
        returns[idx.lower()] = series if as_submitted else series.loc[backtest_months[0] : backtest_months[-1]]

    if as_submitted:
        rf_for_sharpe = float(data.risk_free.mean())  # full 2013-2025 average, as in the original
    else:
        rf_for_sharpe = float(data.risk_free.loc[backtest_months[0] : backtest_months[-1]].mean())

    table = pd.DataFrame(
        {name: metrics.summarise(r, rf_for_sharpe, config.INITIAL_INVESTMENT) for name, r in returns.items()}
    ).T
    table.index.name = "strategy"
    return table, returns, weights
