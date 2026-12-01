import numpy as np
import pytest

from mfportfolio.optimize import erc_weights, mvo_weights, risk_contributions


def test_mvo_respects_budget_and_bounds():
    mu = np.array([0.10, 0.15, 0.20, 0.12])
    cov = np.diag([0.02, 0.04, 0.09, 0.03])
    w = mvo_weights(mu, cov, alpha=5.0, bounds=(0.02, 0.40))
    assert w.sum() == pytest.approx(1.0, abs=1e-8)
    assert (w >= 0.02 - 1e-9).all() and (w <= 0.40 + 1e-9).all()


def test_low_risk_aversion_chases_return_up_to_the_cap():
    mu = np.array([0.05, 0.30, 0.06])
    cov = np.eye(3) * 0.04
    w = mvo_weights(mu, cov, alpha=0.05, bounds=(0.02, 0.40))
    assert w[1] == pytest.approx(0.40, abs=1e-6)


def test_erc_equalises_risk_contributions():
    vols = np.array([0.10, 0.20, 0.40])
    cov = np.diag(vols**2)
    w = erc_weights(cov, bounds=(0.001, 0.999), starts=5, rng=np.random.default_rng(0))
    assert risk_contributions(w, cov) == pytest.approx(np.full(3, 1 / 3), abs=1e-4)
    # with uncorrelated assets, ERC weights are proportional to 1 / volatility
    expected = (1 / vols) / (1 / vols).sum()
    assert w == pytest.approx(expected, abs=1e-3)
