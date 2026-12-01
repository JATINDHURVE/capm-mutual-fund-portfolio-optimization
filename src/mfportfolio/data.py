"""Download and load the monthly dataset from free public sources.

* Fund NAVs: AMFI data via the public mfapi.in endpoint.
* Nifty 50 / Nifty 500: Yahoo Finance via yfinance (price indices).
* Risk-free proxy: India short-term interbank rate from FRED.

Raw downloads are cached as CSV in data/ and are not part of the repository.
"""

from __future__ import annotations

import io
import json
import urllib.request
from dataclasses import dataclass

import pandas as pd

from . import config

MFAPI_URL = "https://api.mfapi.in/mf/{code}"
FRED_URL = "https://fred.stlouisfed.org/graph/fredgraph.csv?id={series}"


@dataclass
class Dataset:
    """Monthly data, indexed by month-end dates."""

    fund_returns: pd.DataFrame  # simple monthly returns, one column per fund
    index_returns: pd.DataFrame  # NIFTY_500 and NIFTY_50 simple monthly returns
    risk_free: pd.Series  # annual rate as a decimal (0.065 = 6.5% a year)


def _get(url: str) -> bytes:
    request = urllib.request.Request(url, headers={"User-Agent": "research-script"})
    with urllib.request.urlopen(request, timeout=60) as response:
        return response.read()


def _scheme_navs(code: int) -> pd.Series:
    payload = json.loads(_get(MFAPI_URL.format(code=code)))
    navs = {pd.to_datetime(row["date"], dayfirst=True): float(row["nav"]) for row in payload["data"]}
    return pd.Series(navs).sort_index()


def download_fund_navs() -> pd.DataFrame:
    """Daily NAVs for every fund, stitching merged schemes in date order."""
    columns = {}
    for key, fund in config.FUNDS.items():
        pieces = [_scheme_navs(code) for code in fund["codes"]]
        series = pieces[0]
        for later in pieces[1:]:
            series = pd.concat([series, later[later.index > series.index[-1]]])
        columns[key] = series
    return pd.DataFrame(columns)


def download_indices() -> pd.DataFrame:
    import yfinance as yf

    closes = {}
    for key, ticker in config.INDEX_TICKERS.items():
        frame = yf.download(ticker, start="2012-12-01", progress=False, auto_adjust=False)
        closes[key] = frame["Close"].squeeze()
    return pd.DataFrame(closes)


def download_risk_free() -> pd.Series:
    frame = pd.read_csv(io.BytesIO(_get(FRED_URL.format(series=config.RISK_FREE_SERIES))))
    frame.columns = ["date", "rate"]
    frame["date"] = pd.to_datetime(frame["date"]) + pd.offsets.MonthEnd(0)
    return frame.set_index("date")["rate"].astype(float) / 100


def download_all() -> None:
    """Fetch everything and cache it in data/."""
    config.DATA_DIR.mkdir(exist_ok=True)
    download_fund_navs().to_csv(config.DATA_DIR / "fund_navs_daily.csv")
    download_indices().to_csv(config.DATA_DIR / "index_close_daily.csv")
    download_risk_free().to_csv(config.DATA_DIR / "risk_free_monthly.csv")


def _month_end_returns(daily: pd.DataFrame, start: str) -> pd.DataFrame:
    monthly = daily.resample("ME").last()
    monthly = monthly.loc[start : config.DATA_END]
    return monthly.pct_change().iloc[1:]


def load_dataset() -> Dataset:
    """Load the cached downloads as a monthly Dataset (run download_all first)."""
    navs = pd.read_csv(config.DATA_DIR / "fund_navs_daily.csv", index_col=0, parse_dates=True)
    indices = pd.read_csv(config.DATA_DIR / "index_close_daily.csv", index_col=0, parse_dates=True)
    rf = pd.read_csv(config.DATA_DIR / "risk_free_monthly.csv", index_col=0, parse_dates=True).squeeze("columns")

    fund_returns = _month_end_returns(navs, config.DATA_START)[list(config.FUNDS)]
    # Index returns start one month earlier (January 2013), as in the original study.
    index_returns = _month_end_returns(indices, "2012-12-31")[list(config.INDEX_TICKERS)]
    risk_free = rf.loc[config.DATA_START : config.DATA_END]
    return Dataset(fund_returns=fund_returns, index_returns=index_returns, risk_free=risk_free)
