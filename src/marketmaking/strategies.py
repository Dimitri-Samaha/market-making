"""Quoting rules. A rule is a table: distance of the bid and of the ask to the mid,
for every time step (rows) and inventory (columns). An infinite distance means no quote.
"""

from dataclasses import dataclass

import numpy as np

from .evaluate import log_tail, step_log
from .model import Grid, Market


@dataclass(frozen=True)
class Quotes:
    bid: np.ndarray  # mid minus bid price, shape (n_steps, 2 q_max + 1)
    ask: np.ndarray  # ask price minus mid


def _table(bid, ask, grid: Grid) -> Quotes:
    """Broadcast to the full grid; no bid at +q_max and no ask at -q_max."""
    shape = (grid.n_steps, 2 * grid.q_max + 1)
    bid, ask = (np.array(np.broadcast_to(x, shape), dtype=float) for x in (bid, ask))
    bid[:, -1] = np.inf
    ask[:, 0] = np.inf
    return Quotes(bid, ask)


def fixed_spread(half: float, grid: Grid) -> Quotes:
    """Naive rule: same distance on both sides, always."""
    return _table(half, half, grid)


def with_limit(quotes: Quotes, limit: int, grid: Grid) -> Quotes:
    """Same quotes, but stop buying at +limit and stop selling at -limit."""
    bid, ask = quotes.bid.copy(), quotes.ask.copy()
    bid[:, grid.q >= limit] = np.inf
    ask[:, grid.q <= -limit] = np.inf
    return Quotes(bid, ask)


def base_half_spread(gamma: float, k: float) -> float:
    """(1/gamma) log(1 + gamma/k): half spread of an agent with no inventory concern."""
    return float(np.log1p(gamma / k) / gamma)


def avellaneda_stoikov(gamma, sigma, k, grid: Grid, skew=True, time_term=True) -> Quotes:
    """Closed formulas (3.17) and (3.18) of Avellaneda and Stoikov (2008).

    reservation price = mid - q gamma sigma^2 (T - t)
    total spread      = gamma sigma^2 (T - t) + (2/gamma) log(1 + gamma/k)

    skew=False centres the same spread on the mid (control strategy).
    time_term=False drops the first term of the spread (see docs/simulator.md).
    """
    risk = gamma * sigma**2 * (grid.T - grid.times)[:, None]
    half = base_half_spread(gamma, k) + (0.5 * risk if time_term else 0.0)
    shift = grid.q[None, :] * risk if skew else 0.0
    return _table(half + shift, half - shift, grid)


def stationary(gamma, sigma, k, A, grid: Grid) -> Quotes:
    """Closed approximation of Gueant, Lehalle and Fernandez-Tapia (2013), far from T."""
    c = np.sqrt(sigma**2 * gamma / (2 * k * A) * (1 + gamma / k) ** (1 + k / gamma))
    half = base_half_spread(gamma, k) + 0.5 * c
    return _table(half + c * grid.q, half - c * grid.q, grid)


def optimal(gamma: float, market: Market, grid: Grid, delta_grid=None) -> Quotes:
    """Optimal quotes for exponential utility, by dynamic programming.

    L(q) = log E[exp(-gamma * future PnL)] is updated backwards. Without informed
    traders the best quote has a closed form given L. With them it does not, and it is
    searched on delta_grid.
    """
    q = grid.q.astype(float)
    L = np.zeros_like(q)
    bid = np.full((grid.n_steps, q.size), np.inf)
    ask = np.full((grid.n_steps, q.size), np.inf)
    base = base_half_spread(gamma, market.k) + market.fee
    search = market.informed > 0 and market.news_rate > 0
    if search:
        d = np.arange(-3.0, 8.0, 0.02) if delta_grid is None else delta_grid
        kernels = [_news_kernels(gamma, market, q, d, sign) for sign in (+1, -1)]
        p_fill = (market.intensity(d) * grid.dt)[None, :]
        p_news = market.news_rate * grid.dt
    for n in range(grid.n_steps - 1, -1, -1):
        # Cost, in log utility, of moving to the next inventory level.
        up, down = L[1:] - L[:-1], L[:-1] - L[1:]
        if not search:
            bid[n, :-1] = up / gamma + base
            ask[n, 1:] = down / gamma + base
        else:
            ask[n, 1:] = _best(d, p_fill, down, gamma, market, p_news, kernels[0], slice(1, None))
            bid[n, :-1] = _best(d, p_fill, up, gamma, market, p_news, kernels[1], slice(None, -1))
        L = step_log(L, q, market, gamma, bid[n], ask[n], grid.dt)
    return Quotes(bid, ask)


def _news_kernels(gamma, market, q, d, sign):
    """log E[.; J > d] without and with the informed trade, for every (q, d)."""
    x, s = np.maximum(d, 0.0)[None, :], market.news_std
    return (log_tail(-gamma * sign * q[:, None], x, s),
            log_tail(-gamma * (sign * q[:, None] - 1), x, s))


def _best(d, p_fill, dL, gamma, market, p_news, kernels, rows):
    """Distance that maximises the one step gain in utility on one side of the book."""
    fill = np.exp(np.clip(dL[:, None] - gamma * (d - market.fee), -700, 700))
    stay, hit = (np.exp(np.clip(x[rows], -700, 600)) for x in kernels)
    gain = p_fill * (1.0 - fill) - 0.5 * p_news * market.informed * (hit * fill - stay)
    return d[np.argmax(gain, axis=1)]
