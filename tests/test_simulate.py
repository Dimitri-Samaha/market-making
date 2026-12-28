import numpy as np
import pytest

from marketmaking import (
    Grid,
    Market,
    avellaneda_stoikov,
    evaluate,
    fixed_spread,
    optimal,
    simulate,
    with_limit,
)
from marketmaking.metrics import STATS, difference, summary

GAMMA = 0.1
WORLDS = {
    "base": Market(),
    "fee": Market(fee=0.2),
    "jumps": Market(news_rate=10, news_std=1.0),
    "informed": Market(news_rate=40, news_std=1.0, informed=0.6),
    "all informed": Market(news_rate=40, news_std=1.0, informed=1.0),
}


@pytest.mark.parametrize("world", WORLDS)
@pytest.mark.parametrize("rule", ["AS", "limit"])
def test_simulator_matches_exact_evaluation(world, rule):
    # All moments within 4 standard errors of the exact values. Inventory is capped at 10:
    # without a cap, the exact certainty equivalent with jumps depends on paths so rare
    # that no simulation can see them.
    m, g = WORLDS[world], Grid(n_steps=250, q_max=10)
    s = (avellaneda_stoikov(GAMMA, 2.0, 1.5, g) if rule == "AS"
         else with_limit(fixed_spread(0.7, g), 5, g))
    r, v = simulate(s, m, g, 40_000, seed=1), evaluate(s, m, g, GAMMA)
    for stat, exact in (("mean", v.mean), ("std", v.std), ("CE", v.ce)):
        value, infl = STATS[stat](r.pnl, GAMMA)
        assert abs(value - exact) < 4 * infl.std() / np.sqrt(infl.size), stat


def test_accounting_on_recorded_paths():
    # Rebuild the PnL from cash and final inventory, with no volatility trick.
    g = Grid(n_steps=100, q_max=20)
    r = simulate(fixed_spread(0.5, g), Market(sigma=0.0), g, 200, seed=2)
    np.testing.assert_allclose(r.pnl, 0.5 * r.fills)


def test_seed_and_limit():
    g = Grid(n_steps=100, q_max=20)
    s = with_limit(fixed_spread(0.5, g), 3, g)
    a, b = (simulate(s, Market(), g, 500, seed=3) for _ in range(2))
    np.testing.assert_array_equal(a.pnl, b.pnl)
    assert a.q_abs_max.max() == 3


def test_same_price_path_for_every_strategy_and_information_level():
    g = Grid(n_steps=50, q_max=20)
    m0, m1 = Market(news_rate=20, news_std=1), Market(news_rate=20, news_std=1, informed=1)
    a = simulate(fixed_spread(0.5, g), m0, g, 20, seed=4, record=20)
    b = simulate(optimal(GAMMA, Market(), g), m1, g, 20, seed=4, record=20)
    np.testing.assert_array_equal(a.paths["mid"], b.paths["mid"])


def test_standard_errors_agree_with_bootstrap():
    g = Grid(n_steps=100, q_max=20)
    r = simulate(fixed_spread(0.7, g), Market(), g, 4000, seed=5)
    rng = np.random.default_rng(0)
    for name, f in STATS.items():
        infl = f(r.pnl, 0.02)[1]
        boot = [f(rng.choice(r.pnl, r.pnl.size), 0.02)[0] for _ in range(400)]
        assert infl.std() / np.sqrt(infl.size) == pytest.approx(np.std(boot), rel=0.2), name


def test_paired_difference_is_tighter():
    g = Grid(n_steps=200, q_max=20)
    a = simulate(avellaneda_stoikov(0.1, 2, 1.5, g), Market(), g, 5000, seed=6)
    b = simulate(optimal(0.1, Market(), g), Market(), g, 5000, seed=6)
    d = difference(a, b, 0.1).loc["mean"]
    t = summary({"a": a, "b": b}, 0.1)["mean ±"]
    assert (d.high - d.low) / 2 < np.hypot(t["a"], t["b"])
