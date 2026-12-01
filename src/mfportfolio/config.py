"""Every fixed choice of the study in one place."""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "data"
OUTPUT_DIR = ROOT / "outputs"
FIGURE_DIR = ROOT / "reports" / "figures"

# Study period. Monthly data starts January 2013, when Direct plans began.
DATA_START = "2013-01-31"
DATA_END = "2025-09-30"

# Backtest: first rebalancing quarter is Q1 2019, then every quarter to Q3 2025.
FIRST_QUARTER_END = "2019-03-31"
WINDOW_MONTHS = 71

INITIAL_INVESTMENT = 1_000_000  # INR 10 lakh

# The eight funds (all Direct Plan - Growth). Codes are AMFI scheme codes.
# Edelweiss Mid Cap took over JPMorgan India Mid and Small Cap in Nov 2016, so its
# history is the JPMorgan scheme up to the merger and the Edelweiss scheme after it.
FUNDS: dict[str, dict] = {
    "HDFC_LARGE": {"name": "HDFC Large Cap Fund", "category": "Large cap", "codes": [119018]},
    "NIPPON_LARGE": {"name": "Nippon India Large Cap Fund", "category": "Large cap", "codes": [118632]},
    "HDFC_MID": {"name": "HDFC Mid Cap Fund", "category": "Mid cap", "codes": [118989]},
    "EDELWEISS_MID": {"name": "Edelweiss Mid Cap Fund", "category": "Mid cap", "codes": [119869, 140228]},
    "INVESCO_MID": {"name": "Invesco India Mid Cap Fund", "category": "Mid cap", "codes": [120403]},
    "NIPPON_SMALL": {"name": "Nippon India Small Cap Fund", "category": "Small cap", "codes": [118778]},
    "QUANT_SMALL": {"name": "Quant Small Cap Fund", "category": "Small cap", "codes": [120828]},
    "FRANKLIN_SMALL": {"name": "Franklin India Small Cap Fund", "category": "Small cap", "codes": [118525]},
}

INDEX_TICKERS = {"NIFTY_500": "^CRSLDX", "NIFTY_50": "^NSEI"}  # price indices (Yahoo Finance)
MARKET = "NIFTY_500"  # market proxy for beta

# Risk-free proxy: India short-term interbank rate (OECD, via FRED), % per year.
RISK_FREE_SERIES = "IRSTCI01INM156N"

# Three risk profiles: risk aversion alpha and per-fund weight bounds.
PROFILES: dict[str, dict] = {
    "aggressive": {"alpha": 0.05, "bounds": (0.02, 0.40)},
    "moderate": {"alpha": 5.0, "bounds": (0.02, 0.25)},
    "conservative": {"alpha": 10.0, "bounds": (0.02, 0.20)},
}

ERC_BOUNDS = (0.001, 0.999)
ERC_STARTS = 5
SEED = 42
