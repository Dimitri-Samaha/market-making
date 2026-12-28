"""The experiments of the project, as functions that return tables."""

from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace

import numpy as np
import pandas as pd

from .evaluate import evaluate
from .model import Grid, Market
from .strategies import avellaneda_stoikov, base_half_spread, fixed_spread, optimal, stationary, with_limit

GAMMA = 0.1
BASE = Market()
FREE = Grid(q_max=50)      # practically no inventory limit
CAPPED = Grid(q_max=10)    # common hard limit of the stress tests
NAIVE_LIMIT = 6            # best limit of the fixed spread in the base world, see best_limit


def matched_half_spread(gamma=GAMMA, market=BASE, grid=FREE) -> float:
    """Time average of the AS half spread, given to the fixed strategies."""
    risk = gamma * market.sigma**2 * (grid.T - grid.times)
    return base_half_spread(gamma, market.k) + 0.5 * float(risk.mean())


def naive(grid: Grid, limit: int = NAIVE_LIMIT):
    return with_limit(fixed_spread(matched_half_spread(), grid), limit, grid)


def best_limit(limits=range(1, 21)) -> pd.Series:
    """CE of the fixed spread for each inventory limit, in the base world."""
    return pd.Series({n: evaluate(naive(FREE, n), BASE, FREE, GAMMA).ce for n in limits})


def base_strategies(grid: Grid = FREE) -> dict:
    s, k = BASE.sigma, BASE.k
    return {
        "fixed": fixed_spread(matched_half_spread(), grid),
        "AS, no skew": avellaneda_stoikov(GAMMA, s, k, grid, skew=False),
        "fixed + limit": naive(grid),
        "AS": avellaneda_stoikov(GAMMA, s, k, grid),
        "stationary": stationary(GAMMA, s, k, BASE.A, grid),
        "optimal": optimal(GAMMA, BASE, grid),
    }


def values(strategies: dict, market: Market, grid: Grid, gamma=GAMMA) -> pd.DataFrame:
    return pd.DataFrame({n: vars(evaluate(s, market, grid, gamma))
                         for n, s in strategies.items()}).T


def frontier(gammas, halves, grid: Grid = FREE) -> pd.DataFrame:
    """Mean and std of the PnL of each family when its own parameter moves."""
    rows = []
    for g in gammas:
        for name, s in (("AS", avellaneda_stoikov(g, BASE.sigma, BASE.k, grid)),
                        ("optimal", optimal(g, BASE, grid))):
            v = evaluate(s, BASE, grid, GAMMA)
            rows.append((name, g, v.mean, v.std))
    for h in halves:
        for name, s in (("fixed", fixed_spread(h, grid)),
                        ("fixed + limit", with_limit(fixed_spread(h, grid), NAIVE_LIMIT, grid))):
            v = evaluate(s, BASE, grid, GAMMA)
            rows.append((name, h, v.mean, v.std))
    return pd.DataFrame(rows, columns=["strategy", "parameter", "mean", "std"])


def unwinding_time(gamma=GAMMA, m: Market = BASE) -> float:
    """tau = c / (gamma sigma^2), with c the stationary optimal skew per unit of inventory.

    AS skews as if the inventory were kept until T; the optimum as if it were kept for tau.
    """
    c = np.sqrt(m.sigma**2 * gamma / (2 * m.k * m.A) * (1 + gamma / m.k) ** (1 + m.k / gamma))
    return float(c / (gamma * m.sigma**2))


def horizon(Ts, market: Market = BASE) -> pd.DataFrame:
    """Is the AS approximation itself valid? Everything known, only the horizon moves."""
    rows = {}
    for T in Ts:
        g = Grid(T=T, n_steps=max(200, int(round(1000 * T))), q_max=CAPPED.q_max)
        half = base_half_spread(GAMMA, market.k) + 0.25 * GAMMA * market.sigma**2 * T
        rows[T] = {
            "AS": evaluate(avellaneda_stoikov(GAMMA, market.sigma, market.k, g), market, g, GAMMA).ce,
            "stationary": evaluate(stationary(GAMMA, market.sigma, market.k, market.A, g),
                                   market, g, GAMMA).ce,
            "fixed + limit": evaluate(with_limit(fixed_spread(half, g), NAIVE_LIMIT, g), market, g, GAMMA).ce,
            "aware": evaluate(optimal(GAMMA, market, g), market, g, GAMMA).ce,
        }
    return pd.DataFrame(rows).T.rename_axis("T")


def _score(args) -> dict:
    """CE of each strategy in one world (top level function, needed by processes)."""
    world, b, grid = args
    return {
        "AS": evaluate(avellaneda_stoikov(GAMMA, b.sigma, b.k, grid), world, grid, GAMMA).ce,
        "optimal": evaluate(optimal(GAMMA, b, grid), world, grid, GAMMA).ce,
        "fixed + limit": evaluate(naive(grid), world, grid, GAMMA).ce,
        "aware": evaluate(optimal(GAMMA, world, grid), world, grid, GAMMA).ce,
    }


def stress(worlds: dict, believed: Market = BASE, total_vol: bool = False,
           grid: Grid = CAPPED) -> pd.DataFrame:
    """CE of each strategy in each world; AS and optimal act as if `believed` were true.

    total_vol=True tells them the true total volatility of the mid, and nothing else.
    """
    jobs = [(w, replace(believed, sigma=w.total_sigma) if total_vol else believed, grid)
            for w in worlds.values()]
    with ProcessPoolExecutor(min(8, len(jobs))) as pool:  # the worlds are independent
        rows = dict(zip(worlds, pool.map(_score, jobs), strict=True))
    return pd.DataFrame(rows).T


def misestimation(parameter: str, factors, grid: Grid = CAPPED) -> pd.DataFrame:
    """The world is the base one; the strategies use parameter * factor."""
    fixed_ce = evaluate(naive(grid), BASE, grid, GAMMA).ce
    aware = evaluate(optimal(GAMMA, BASE, grid), BASE, grid, GAMMA).ce
    rows = {}
    for f in factors:
        b = replace(BASE, **{parameter: getattr(BASE, parameter) * f})
        rows[f] = {
            "AS": evaluate(avellaneda_stoikov(GAMMA, b.sigma, b.k, grid), BASE, grid, GAMMA).ce,
            "optimal": evaluate(optimal(GAMMA, b, grid), BASE, grid, GAMMA).ce,
            "fixed + limit": fixed_ce, "aware": aware,
        }
    return pd.DataFrame(rows).T.rename_axis(f"{parameter} factor")


def tolerance(table: pd.DataFrame, name: str, loss: float = 0.1):
    """Range of factors around 1 where the strategy keeps (1 - loss) of the best CE."""
    y = (table[name] - (1 - loss) * table["aware"]).to_numpy()
    x = np.log(table.index.to_numpy(dtype=float))
    i = int(np.argmin(np.abs(x)))
    high = crossing(x[i:], y[i:])
    low = -crossing(-x[i::-1], y[i::-1])
    return float(np.exp(low)), float(np.exp(high))


def crossing(x, y, level=0.0):
    """First x where y crosses level from above, by linear interpolation (nan if never)."""
    x, y = np.asarray(x, dtype=float), np.asarray(y, dtype=float) - level
    if y[0] <= 0:
        return float(x[0])
    for i in range(1, x.size):
        if y[i] <= 0:
            return float(x[i - 1] + (x[i] - x[i - 1]) * y[i - 1] / (y[i - 1] - y[i]))
    return float("nan")


def thresholds(table: pd.DataFrame) -> pd.DataFrame:
    """T1, T2 and T3 of docs/protocol.md for a stress that grows along the index."""
    rows = {}
    for name in ("AS", "optimal", "fixed + limit"):
        if name in table:
            y = table[name]
            rows[name] = {
                "T1: loses 10% of aware": crossing(table.index, y - 0.9 * table["aware"]),
                "T2: below fixed + limit": crossing(table.index, y - table["fixed + limit"])
                if name != "fixed + limit" else np.nan,
                "T3: CE = 0": crossing(table.index, y),
            }
    return pd.DataFrame(rows).T
