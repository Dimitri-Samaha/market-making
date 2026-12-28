import numpy as np
import pandas as pd
import pytest

from marketmaking.marketdata import fill_curve, fit_exponential, market_orders, markout, volatility


@pytest.fixture
def book():
    b = pd.DataFrame({"ms": [0, 1000, 3000], "bid": [99.0, 99.0, 100.0], "ask": [101.0, 101.0, 102.0]})
    return b.assign(t=b.ms / 1000, mid=(b.bid + b.ask) / 2)


def test_trades_of_one_order_are_grouped_and_use_the_mid_before(book):
    # One buy at 3000 ms eats 101 then 103. The mid before is 100, not the 101 of 3000 ms.
    trades = pd.DataFrame({"price": [99.0, 101.0, 103.0], "qty": [1.0, 2.0, 3.0],
                           "ms": [2000, 3000, 3000], "side": [-1, 1, 1]})
    o = market_orders(book, trades)
    assert o.side.tolist() == [-1, 1]
    np.testing.assert_allclose(o.depth, [100, 300])  # 1% and 3% in basis points
    np.testing.assert_allclose(o.half, [100, 100])
    assert o.qty.tolist() == [1, 5]


def test_markout_sign(book):
    orders = pd.DataFrame({"t": [2.0, 2.0], "side": [1, -1], "mid": [100.0, 100.0]})
    np.testing.assert_allclose(markout(book, orders, 1.0), [100, -100])


def test_exponential_is_recovered():
    rng = np.random.default_rng(0)
    orders = pd.DataFrame({"depth": rng.exponential(1 / 0.6, 200_000)})
    x = np.arange(0, 6, 0.5)
    A, k = fit_exponential(x, fill_curve(orders, x, seconds=1000.0))
    assert A == pytest.approx(100, rel=0.02) and k == pytest.approx(0.6, rel=0.02)


def test_volatility_of_a_random_walk():
    x = np.cumsum(np.random.default_rng(1).normal(0, 1e-4, 86_401))
    b = pd.DataFrame({"t": np.arange(86_401.0), "mid": 100 * np.exp(x)})
    assert volatility(b, 1) == pytest.approx(1.0, rel=0.02)
