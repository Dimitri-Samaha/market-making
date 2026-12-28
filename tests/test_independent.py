"""The main results again, with a second implementation that shares no code with the package.

It tracks cash, inventory and the price itself, as a trader would, instead of adding up
marked gains. An error of accounting in the package would show up here.
"""

import numpy as np
import pytest

from marketmaking.evaluate import evaluate
from marketmaking.experiments import BASE, FREE, GAMMA, base_strategies

G, S, K, A = 0.1, 2.0, 1.5, 140.0
MARGIN = np.log(1 + G / K) / G
SKEW = np.sqrt(G * S**2 / (2 * K * A) * (1 + G / K) ** (1 + K / G))


def quotes(rule, q, left):
    """Distances of the bid and of the ask, with `left` the time to the end."""
    if rule == "fixed + limit":
        half = MARGIN + 0.25 * G * S**2
        return np.where(q < 6, half, np.inf), np.where(q > -6, half, np.inf)
    risk = G * S**2 * left if rule == "AS" else SKEW
    return MARGIN + risk * (0.5 + q), MARGIN + risk * (0.5 - q)


@pytest.mark.parametrize("rule", ["fixed + limit", "AS", "stationary"])
def test_second_implementation_agrees(rule):
    rng, n, steps = np.random.default_rng(99), 20_000, 1000
    price, cash, q, dt = np.full(n, 100.0), np.zeros(n), np.zeros(n), 1 / steps
    for i in range(steps):
        bid, ask = quotes(rule, q, 1 - i * dt)
        buy = rng.random(n) < A * np.exp(-K * bid) * dt
        sell = rng.random(n) < A * np.exp(-K * ask) * dt
        cash[buy] -= (price - bid)[buy]
        cash[sell] += (price + ask)[sell]
        q += buy.astype(float) - sell
        price += S * np.sqrt(dt) * rng.standard_normal(n)
    pnl = cash + q * price
    exact = evaluate(base_strategies()[rule], BASE, FREE, GAMMA)
    assert abs(pnl.mean() - exact.mean) < 4 * pnl.std() / np.sqrt(n)
    assert pnl.std() == pytest.approx(exact.std, rel=0.03)
