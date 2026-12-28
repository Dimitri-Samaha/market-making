import numpy as np
import pytest

from marketmaking import Grid, Market, evaluate, fixed_spread
from marketmaking.evaluate import log_tail
from marketmaking.theory import fixed_spread_moments, fixed_spread_moments_discrete


def test_one_step_by_hand():
    # One step, no volatility, fill probability 1/2 on each side, half spread 1:
    # PnL is 0, 1, 1 or 2 with probability 1/4 each. Mean 1, variance 1/2.
    m = Market(sigma=0.0, A=0.5 * np.exp(1.0), k=1.0)
    g = Grid(T=1.0, n_steps=1, q_max=3)
    v = evaluate(fixed_spread(1.0, g), m, g, gamma=0.5)
    assert v.mean == pytest.approx(1.0)
    assert v.std == pytest.approx(np.sqrt(0.5))
    assert v.ce == pytest.approx(-2 * np.log(0.25 + 0.5 * np.exp(-0.5) + 0.25 * np.exp(-1.0)))


def test_fixed_spread_matches_closed_form_of_the_steps():
    m, g = Market(), Grid(n_steps=200, q_max=70)
    v = evaluate(fixed_spread(0.7, g), m, g, 0.1)
    mean, std = fixed_spread_moments_discrete(0.7, m, g)
    assert v.mean == pytest.approx(mean, rel=1e-6)
    assert v.std == pytest.approx(std, rel=1e-4)


def test_steps_converge_to_continuous_time():
    # The mean has no bias at all; the error of the std is of order dt.
    m = Market()
    mean, std = fixed_spread_moments(0.7, m)
    err = []
    for n in (250, 1000, 4000):
        mean_n, std_n = fixed_spread_moments_discrete(0.7, m, Grid(n_steps=n))
        assert mean_n == pytest.approx(mean)
        err.append(abs(std_n - std))
    assert err[1] < 0.3 * err[0] and err[2] < 0.3 * err[1]


def test_small_gamma_gives_mean_variance():
    m, g = Market(), Grid(n_steps=200, q_max=60)
    v = evaluate(fixed_spread(0.7, g), m, g, 1e-4)
    assert v.ce == pytest.approx(v.mean - 0.5e-4 * v.std**2, rel=1e-6)


def test_log_tail_by_numerical_integration():
    x = np.linspace(0.5, 15, 400_001)
    y = np.exp(0.3 * x) * 2 * np.exp(-x**2 / (2 * 1.2**2)) / (1.2 * np.sqrt(2 * np.pi))
    integral = ((y[1:] + y[:-1]) / 2).sum() * (x[1] - x[0])
    assert np.exp(log_tail(0.3, 0.5, 1.2)) == pytest.approx(integral, rel=1e-6)
