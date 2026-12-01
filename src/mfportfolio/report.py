"""Run both study modes on the downloaded data and write every table and figure.

    python -m mfportfolio.report      (from the src/ folder, or with src on PYTHONPATH)
"""

from __future__ import annotations

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

from . import config  # noqa: E402
from .data import load_dataset  # noqa: E402
from .study import run_study  # noqa: E402

LABELS = {
    "capm_mvo_aggressive": "CAPM MVO, aggressive",
    "static_mvo_moderate": "Historical MVO, moderate",
    "equal_weight": "Equal weight (1/8)",
    "nifty_500": "Nifty 500",
}


def _equity_curve(returns: dict[str, pd.Series]) -> None:
    fig, ax = plt.subplots(figsize=(9, 5))
    for key, label in LABELS.items():
        value = config.INITIAL_INVESTMENT * (1 + returns[key]).cumprod() / 1e5
        ax.plot(value.index, value, label=label, linewidth=2 if key == "capm_mvo_aggressive" else 1.4)
    ax.set_ylabel("Portfolio value (INR lakh)")
    ax.set_title("Corrected backtest, Q1 2019 to Q3 2025 (INR 10 lakh invested)")
    ax.grid(alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig(config.FIGURE_DIR / "equity_curves.png", dpi=150)
    plt.close(fig)


def _weights_chart(weights: pd.DataFrame) -> None:
    fig, ax = plt.subplots(figsize=(10, 5))
    (weights * 100).plot.bar(stacked=True, ax=ax, width=0.85, colormap="tab20")
    ax.set_ylabel("Weight (%)")
    ax.set_title("CAPM MVO (aggressive): fund weights by quarter, corrected")
    ax.legend(bbox_to_anchor=(1.01, 1), loc="upper left", fontsize=8)
    fig.tight_layout()
    fig.savefig(config.FIGURE_DIR / "capm_aggressive_weights.png", dpi=150)
    plt.close(fig)


def main() -> None:
    config.OUTPUT_DIR.mkdir(exist_ok=True)
    config.FIGURE_DIR.mkdir(parents=True, exist_ok=True)
    data = load_dataset()

    for as_submitted, tag in ((True, "as_submitted"), (False, "corrected")):
        table, returns, weights = run_study(data, as_submitted)
        table.to_csv(config.OUTPUT_DIR / f"performance_{tag}.csv", float_format="%.4f")
        if not as_submitted:
            pd.DataFrame(returns).to_csv(config.OUTPUT_DIR / "monthly_returns_corrected.csv", float_format="%.6f")
            long = pd.concat(weights, names=["strategy", "quarter"]).round(4)
            long.to_csv(config.OUTPUT_DIR / "weights_corrected.csv")
            _equity_curve(returns)
            _weights_chart(weights["capm_mvo_aggressive"])
    print(f"Wrote tables to {config.OUTPUT_DIR} and figures to {config.FIGURE_DIR}")


if __name__ == "__main__":
    main()
