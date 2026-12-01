"""Portfolio optimisers: mean-variance utility and equal risk contribution."""

from __future__ import annotations

import numpy as np
from scipy.optimize import minimize


def mvo_weights(mu: np.ndarray, cov: np.ndarray, alpha: float, bounds: tuple[float, float]) -> np.ndarray:
    """Maximise w'mu - (alpha / 2) w'Cov w, fully invested, each weight within bounds.

    mu and cov must be in the same (annual) units. Solved with SLSQP from equal weights.
    """
    n = len(mu)

    def negative_utility(w: np.ndarray) -> float:
        return -(w @ mu - alpha / 2 * w @ cov @ w)

    result = minimize(
        negative_utility,
        np.full(n, 1 / n),
        method="SLSQP",
        bounds=[bounds] * n,
        constraints={"type": "eq", "fun": lambda w: w.sum() - 1},
        options={"ftol": 1e-9},
    )
    if not result.success:
        raise RuntimeError(f"MVO did not converge: {result.message}")
    return result.x


def risk_contributions(w: np.ndarray, cov: np.ndarray) -> np.ndarray:
    """Share of total portfolio volatility contributed by each asset (sums to 1)."""
    portfolio_variance = w @ cov @ w
    return w * (cov @ w) / portfolio_variance


def erc_weights(cov: np.ndarray, bounds: tuple[float, float], starts: int, rng: np.random.Generator) -> np.ndarray:
    """Equal risk contribution: every asset contributes 1/n of portfolio volatility.

    Minimises the squared distance from equal contributions, keeping the best of
    several random starting points.
    """
    n = cov.shape[0]
    target = np.full(n, 1 / n)

    def objective(w: np.ndarray) -> float:
        return float(np.sum((risk_contributions(w, cov) - target) ** 2))

    best = None
    for _ in range(starts):
        result = minimize(
            objective,
            rng.dirichlet(np.ones(n)),
            method="SLSQP",
            bounds=[bounds] * n,
            constraints={"type": "eq", "fun": lambda w: w.sum() - 1},
            options={"maxiter": 1000, "ftol": 1e-9},
        )
        if best is None or result.fun < best.fun:
            best = result
    return best.x
