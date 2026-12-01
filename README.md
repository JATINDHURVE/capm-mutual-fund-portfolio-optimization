<div align="center">

# CAPM Portfolio Optimisation of Indian Mutual Funds

[![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![pandas](https://img.shields.io/badge/pandas-2.3-150458?logo=pandas&logoColor=white)](https://pandas.pydata.org/)
[![NumPy](https://img.shields.io/badge/NumPy-1.26-013243?logo=numpy&logoColor=white)](https://numpy.org/)
[![SciPy](https://img.shields.io/badge/SciPy-1.15-8CAAE6?logo=scipy&logoColor=white)](https://scipy.org/)
[![tests](https://img.shields.io/badge/tests-11%20passing-2EA44F?logo=pytest&logoColor=white)](tests/)
[![data](https://img.shields.io/badge/data-AMFI%20|%20Yahoo%20|%20FRED-B8860B)]()
[![status](https://img.shields.io/badge/status-complete-147D64)]()
[![license](https://img.shields.io/badge/license-MIT-64748B)](LICENSE)

</div>

Quarterly portfolio construction across eight Indian large-, mid- and small-cap mutual
funds, comparing CAPM-based mean-variance optimisation with historical-mean
optimisation, equal risk contribution, equal weighting and the Nifty indices.
Backtest: Q1 2019 to Q3 2025, ₹10 lakh invested, 71-month rolling estimation windows.

**Fund selection:** Sayali Patil · **Quantitative modelling, CAPM expected returns,
portfolio optimisation and backtesting:** Jatin Dhurve

![Equity curves](reports/figures/equity_curves.png)

## Results (corrected study, free public data)

| strategy | final value (₹ lakh) | CAGR % | volatility % | Sharpe | max drawdown % |
|---|---:|---:|---:|---:|---:|
| **CAPM MVO, aggressive** (α = 0.05, max 40% per fund) | **40.4** | **22.99** | 20.73 | 0.84 | −31.4 |
| Historical MVO, aggressive | 40.1 | 22.84 | 20.78 | 0.83 | −30.0 |
| Historical MVO, moderate (α = 5, max 25%) | 40.3 | 22.92 | 20.34 | **0.85** | −30.8 |
| CAPM MVO, moderate | 35.8 | 20.80 | 19.04 | 0.80 | −33.0 |
| Historical MVO, conservative (α = 10, max 20%) | 34.7 | 20.22 | 19.97 | 0.73 | −33.1 |
| CAPM MVO, conservative | 35.7 | 20.73 | 19.33 | 0.78 | −33.7 |
| Equal risk contribution | 34.8 | 20.27 | 19.92 | 0.73 | −34.9 |
| Equal weight (1/8 each) | 37.6 | 21.66 | 19.67 | 0.81 | −30.9 |
| Nifty 500 (price index) | 24.8 | 14.40 | 17.89 | 0.49 | −29.1 |
| Nifty 50 (price index) | 22.7 | 12.88 | 17.15 | 0.42 | −29.3 |

All rows cover the same 81 months (January 2019 to September 2025). Sharpe ratios use
the average risk-free rate over the same months.

## What the results say

1. **The best portfolio was CAPM MVO (aggressive): ₹10 lakh grew to ₹40.4 lakh, 23.0% a
   year, Sharpe 0.84.** It finished level with historical-mean MVO: the moderate
   historical portfolio had the highest Sharpe ratio (0.85).
2. **CAPM did not consistently beat historical means.** It was slightly better in the
   aggressive and conservative profiles and clearly worse in the moderate one.
3. **Optimisation added little over equal weighting.** Splitting the money 1/8 per fund
   returned 21.7% a year; no optimised portfolio beat it by more than about 1.3
   percentage points a year, which is in line with DeMiguel, Garlappi and Uppal (2009).
4. **Why the aggressive CAPM portfolio did best.** With α = 0.05, risk barely enters the
   objective, and a CAPM expected return rises with beta. The optimiser therefore loads
   the highest-beta funds (the small-cap funds) up to the 40% cap
   ([weights chart](reports/figures/capm_aggressive_weights.png)). It was, in effect, a
   small-cap bet, and small caps did very well from 2020 to 2024.
5. **Every fund portfolio beat the Nifty 500 by about 6–9 points a year, but this should not be
   read as skill.** The eight funds were chosen in 2025, knowing how they had performed,
   and the indices are price indices without dividends (see Limitations).

## Corrections to the original implementation

The project was first built in October 2025 on Bloomberg data. Rebuilding it on public
data, and reproducing the original numbers exactly, exposed six problems. The
`as_submitted` mode in `src/mfportfolio/study.py` keeps the original behaviour so every
number can be traced; the corrected study fixes all six.

| # | problem in the original | effect | fix |
|---|---|---|---|
| 1 | CAPM expected return combined an **annual** risk-free rate with a **monthly** market return: rf + β(Rm − rf) | Expected returns were wrong by an amount that depends on beta | Everything in annual units: rf + β × (average excess market return × 12) |
| 2 | The CAPM portfolio's covariance matrix was computed from the CAPM expected-return series, not from fund returns | Fund-specific risk was invisible to the optimiser | Covariance from realised fund returns, as the methodology describes |
| 3 | The CAPM backtest silently skipped Q1 2019 | CAPM portfolios were measured over 78 months, the others over 81 | Every strategy covers the same 81 months |
| 4 | Index benchmarks were measured from January 2013 (153 months) | Index CAGR of 13.1% was compared with portfolios measured from 2019 | Indices measured over the same 81 months: Nifty 500 returned 14.4%, not 13.1% |
| 5 | Dates stepped with calendar offsets (31 Dec → 30 Mar → 30 Jun …) | Some training windows lost a month-end that fell on the 31st | Month-end arithmetic; every window is exactly 71 months |
| 6 | Sharpe ratios used the 2013–2025 average risk-free rate | Mismatched with the 2019–2025 evaluation period | Risk-free rate averaged over the evaluation months |

**Original vs corrected, headline portfolio (CAPM MVO, aggressive):**

| | final value | CAGR | Sharpe | claim |
|---|---:|---:|---:|---|
| Original (Bloomberg data, as submitted) | ₹41.6 lakh | 24.50% | 0.85 | "best of all strategies, beat every benchmark" |
| Corrected (public data) | ₹40.4 lakh | 22.99% | 0.84 | tied with historical MVO; ~1.3 pp a year above equal weight |

Run on the original Bloomberg dataset (not included), the `as_submitted` mode
reproduces the original CAPM, equal-weight and index results to the rupee. The static
MVO figures agree within 0.6%, and equal risk contribution differs slightly because the
original used unseeded random starting points.

## Method

- **Data:** monthly returns, February 2013 to September 2025, from month-end NAVs.
- **Windows:** each quarter's weights are estimated on the 71 months ending the month
  before the quarter starts, then held for that quarter (27 quarters, Q1 2019 – Q3 2025).
- **Mean-variance:** maximise w′μ − (α/2) w′Σw, fully invested, every fund between 2%
  and the profile cap (40% / 25% / 20% for α = 0.05 / 5 / 10), solved with SLSQP.
- **Historical MVO:** μ = average monthly return × 12.
- **CAPM MVO:** μᵢ = rf + βᵢ × market risk premium, with βᵢ estimated against the
  Nifty 500 on the same window and the premium = average monthly excess return of the
  Nifty 500 × 12.
- **Equal risk contribution:** each fund contributes 1/8 of portfolio volatility
  (best of five seeded random starts).
- **Metrics:** CAGR, annualised volatility, Sharpe = (CAGR − rf) / volatility, maximum
  drawdown. No transaction costs, exit loads or taxes.

## Data

All inputs are free and public and are downloaded by `scripts/download_data.py`; no raw
data is stored in this repository.

| input | source | notes |
|---|---|---|
| Fund NAVs (Direct Plan – Growth) | AMFI, via [mfapi.in](https://www.mfapi.in/) | Identical to the original Bloomberg NAVs (0.000% difference on test dates) |
| Nifty 50, Nifty 500 | Yahoo Finance (`^NSEI`, `^CRSLDX`) | Price indices, matching the original |
| Risk-free rate | FRED `IRSTCI01INM156N` (India short-term interbank rate, OECD) | Replaces the Bloomberg 91-day T-bill: correlation 0.96, about 0.3 pp higher on average |

| fund | category | AMFI scheme code |
|---|---|---|
| HDFC Large Cap Fund | Large cap | 119018 |
| Nippon India Large Cap Fund | Large cap | 118632 |
| HDFC Mid Cap Fund | Mid cap | 118989 |
| Edelweiss Mid Cap Fund | Mid cap | 119869 → 140228 |
| Invesco India Mid Cap Fund | Mid cap | 120403 |
| Nippon India Small Cap Fund | Small cap | 118778 |
| Quant Small Cap Fund | Small cap | 120828 |
| Franklin India Small Cap Fund | Small cap | 118525 |

Edelweiss Mid Cap took over JPMorgan India Mid and Small Cap Fund in November 2016; its
history is the JPMorgan scheme (119869) to the merger and the Edelweiss scheme (140228)
after it.

## Limitations

- **Hindsight in fund selection.** The eight funds were selected in 2025, so the
  backtest only contains funds that are known to have survived and done well. This
  inflates every fund-based strategy relative to the indices.
- **Price indices vs total-return NAVs.** Growth-option NAVs include reinvested
  dividends; the Nifty price indices do not, which understates the indices by roughly
  their dividend yield (about 1–1.5% a year).
- **One period, one regime.** 2019–2025 includes an unusually strong small-cap run; the
  ranking of strategies may not hold in other periods.
- **No costs or taxes.** Rebalancing between funds can trigger exit loads and capital-
  gains tax, which are ignored.
- **Risk-free proxy.** The interbank rate is close to, but not the same as, the 91-day
  T-bill rate.

## Reproducing

Python 3.12.

```bash
pip install -r requirements.txt
python -m pytest -q                         # 11 tests, offline, about 2 seconds
python scripts/download_data.py             # fund NAVs, indices, risk-free rate
PYTHONPATH=src python -m mfportfolio.report # all tables in outputs/, figures in reports/figures/
```

Fund NAVs are not revised after publication, so a fresh download reproduces the fund
returns exactly. Yahoo Finance index history can change slightly over time.

## Repository structure

```
capm-mutual-fund-portfolio-optimization/
├── src/mfportfolio/
│   ├── config.py      funds, dates, risk profiles: every fixed choice
│   ├── data.py        download and load the monthly dataset
│   ├── capm.py        betas, corrected and as-submitted expected returns
│   ├── optimize.py    mean-variance and equal risk contribution
│   ├── backtest.py    quarterly schedule and rolling backtest
│   ├── metrics.py     CAGR, volatility, Sharpe, drawdown
│   ├── study.py       runs every strategy in either mode
│   └── report.py      writes all tables and figures
├── scripts/download_data.py
├── tests/             11 tests
├── outputs/           performance tables (corrected and as submitted), weights, monthly returns
└── reports/figures/   equity curves, CAPM weights
```

## License and credits

MIT. See [LICENSE](LICENSE).

Fund selection by **Sayali Patil**. Quantitative modelling, CAPM expected returns,
portfolio optimisation and backtesting by **Jatin Dhurve**.

References: Markowitz (1952); Sharpe (1964); Maillard, Roncalli and Teïletche (2010);
DeMiguel, Garlappi and Uppal (2009); Fama and French (2004).
