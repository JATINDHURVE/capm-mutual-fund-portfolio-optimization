"""Quarterly rolling-window backtest.

For each quarter from Q1 2019, weights are estimated on a 71-month window that ends
the month before the quarter starts, then held fixed for that calendar quarter.

`schedule(..., as_submitted=True)` reproduces the original date arithmetic, which
stepped with calendar offsets (`DateOffset(months=3)`). Two side effects follow:

* quarter-end dates drift (31 Dec -> 30 Mar -> 30 Jun ...), and a training window
  ending on the 30th silently drops a month-end that falls on the 31st;
* a quarter whose window would start before the first available month is skipped,
  so a series that starts one month later loses its first quarter.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Optional

import numpy as np
import pandas as pd


@dataclass(frozen=True)
class Quarter:
    label: str
    hold_start: pd.Timestamp  # first month-end of the calendar quarter held
    hold_end: pd.Timestamp  # last month-end of the calendar quarter held
    train_start: pd.Timestamp
    train_end: pd.Timestamp


def schedule(
    first_quarter_end: str,
    data_start: pd.Timestamp,
    data_end: pd.Timestamp,
    window_months: int,
    as_submitted: bool = False,
) -> list[Quarter]:
    quarters = []
    q_end = pd.Timestamp(first_quarter_end)
    while q_end <= data_end:
        if as_submitted:
            train_end = q_end - pd.DateOffset(months=3)
            train_start = train_end - pd.DateOffset(months=window_months - 1)
            step = pd.DateOffset(months=3)
        else:
            train_end = q_end - pd.offsets.MonthEnd(3)
            train_start = train_end - pd.offsets.MonthEnd(window_months - 1)
            step = pd.offsets.MonthEnd(3)
        if train_start < data_start:
            if not as_submitted:
                raise ValueError(f"Not enough history for the quarter ending {q_end.date()}")
            q_end = q_end + step
            continue
        period = q_end.to_period("Q")
        quarters.append(
            Quarter(
                label=f"Q{period.quarter} {period.year}",
                hold_start=(period.start_time + pd.offsets.MonthEnd(0)).normalize(),
                hold_end=period.end_time.normalize(),
                train_start=train_start,
                train_end=train_end,
            )
        )
        q_end = q_end + step
    return quarters


# Given (train_start, train_end), return weights, or None to skip the quarter.
WeightFn = Callable[[pd.Timestamp, pd.Timestamp], Optional[np.ndarray]]


def run(quarters: list[Quarter], weight_fn: WeightFn, fund_returns: pd.DataFrame) -> tuple[pd.DataFrame, pd.Series]:
    """Estimate weights per quarter and apply them to that quarter's realised returns.

    Returns (weights by quarter, monthly portfolio returns).
    """
    weights, monthly = {}, []
    for q in quarters:
        w = weight_fn(q.train_start, q.train_end)
        if w is None:
            continue
        weights[q.label] = w
        held = fund_returns.loc[q.hold_start : q.hold_end]
        monthly.append(held @ w)
    weight_table = pd.DataFrame(weights, index=fund_returns.columns).T
    return weight_table, pd.concat(monthly)
