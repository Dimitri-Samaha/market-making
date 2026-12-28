import numpy as np
import pytest

from marketmaking import Grid, Market, Quotes, avellaneda_stoikov, evaluate, optimal, stationary
from marketmaking.theory import exact_quotes

GAMMA = 0.1


def test_avellaneda_stoikov_hand_computed():
    # q = 2, T - t = 1: reservation price 100 - 2*0.1*4 = 99.2
    # total spread 0.4 + 20 log(1 + 1/15) = 1.690770..., so bid 98.3546 and ask 100.0454
    g = Grid(n_steps=10, q_max=5)
    s = avellaneda_stoikov(GAMMA, 2.0, 1.5, g)
    j = 5 + 2
    assert 100 - s.bid[0, j] == pytest.approx(98.3546, abs=1e-4)
    assert 100 + s.ask[0, j] == pytest.approx(100.0454, abs=1e-4)
    assert np.isinf(s.bid[0, -1]) and np.isinf(s.ask[0, 0])


def test_control_has_the_same_spread_without_skew():
    g = Grid(n_steps=10, q_max=5)
    a, b = avellaneda_stoikov(GAMMA, 2, 1.5, g), avellaneda_stoikov(GAMMA, 2, 1.5, g, skew=False)
    inner = slice(1, -1)
    np.testing.assert_allclose((a.bid + a.ask)[:, inner], (b.bid + b.ask)[:, inner])
    np.testing.assert_allclose(b.bid[:, inner], b.ask[:, inner])


@pytest.mark.parametrize("n", [0, 1000, 1900])
def test_optimal_matches_matrix_exponential(n):
    # Two independent methods: dynamic programming in time steps, and the linear ODE.
    g = Grid(n_steps=2000, q_max=8)
    m = Market()
    s = optimal(GAMMA, m, g)
    bid, ask = exact_quotes(GAMMA, m, 8, g.T - (n + 1) * g.dt)
    np.testing.assert_allclose(s.bid[n, :-1], bid[:-1], atol=0.005)
    np.testing.assert_allclose(s.ask[n, 1:], ask[1:], atol=0.005)


def test_stationary_formula_close_to_optimum_far_from_the_end():
    g = Grid(n_steps=1000, q_max=30)
    s, o = stationary(GAMMA, 2, 1.5, 140, g), optimal(GAMMA, Market(), g)
    mid = slice(27, 34)
    np.testing.assert_allclose(s.bid[0, mid], o.bid[0, mid], atol=0.01)


def test_fee_only_shifts_the_optimal_quotes():
    # Quoting delta with fee f is quoting delta - f with A replaced by A exp(-k f).
    g, f = Grid(n_steps=400, q_max=10), 0.2
    with_fee = optimal(GAMMA, Market(fee=f), g)
    shifted = optimal(GAMMA, Market(A=140 * np.exp(-1.5 * f)), g)
    np.testing.assert_allclose(with_fee.bid[:, :-1], shifted.bid[:, :-1] + f, atol=1e-9)


@pytest.mark.parametrize("m", [
    Market(),
    Market(fee=0.1),
    Market(news_rate=20, news_std=1.0),
    Market(news_rate=50, news_std=1.0, informed=0.7),
])
def test_no_perturbation_beats_the_optimum(m):
    g = Grid(n_steps=1000, q_max=10)
    s = optimal(GAMMA, m, g)
    best = evaluate(s, m, g, GAMMA).ce
    tilt = 0.1 * np.sign(g.q)
    for db, da in ((0.1, 0.1), (-0.1, -0.1), (tilt, -tilt), (-tilt, tilt)):
        assert evaluate(Quotes(s.bid + db, s.ask + da), m, g, GAMMA).ce < best


def test_search_agrees_with_closed_form_when_information_vanishes():
    g = Grid(n_steps=300, q_max=5)
    m = Market(news_rate=20, news_std=1.0)
    a, b = optimal(GAMMA, m, g), optimal(GAMMA, Market(news_rate=20, news_std=1.0, informed=1e-9), g)
    # 0.02 is the step of the search; the rest is the time step
    np.testing.assert_allclose(a.bid[:, :-1], b.bid[:, :-1], atol=0.05)
