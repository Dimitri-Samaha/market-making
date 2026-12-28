"""Monte Carlo simulator, vectorised over paths."""

from dataclasses import dataclass

import numpy as np

from .model import Grid, Market, fill_probability
from .strategies import Quotes


@dataclass(frozen=True)
class Result:
    """One value per path."""

    pnl: np.ndarray
    q_final: np.ndarray
    q_abs_mean: np.ndarray      # time average of |inventory|
    q_abs_max: np.ndarray
    fills: np.ndarray           # ordinary fills
    informed_fills: np.ndarray
    paths: dict | None = None   # mid, inventory, bid and ask of the first paths


def simulate(quotes: Quotes, market: Market, grid: Grid, n_paths: int, seed: int,
             record: int = 0) -> Result:
    """Simulate the final PnL of a quoting rule, starting flat with no cash.

    The same seed gives the same random numbers to every strategy, so two strategies can
    be compared path by path. The final inventory is valued at the mid.
    """
    rng = np.random.default_rng(seed)
    dt, sq = grid.dt, market.sigma * np.sqrt(grid.dt)
    p_bid = fill_probability(market, quotes.bid, dt)
    p_ask = fill_probability(market, quotes.ask, dt)
    gain_bid = np.where(np.isfinite(quotes.bid), quotes.bid, 0.0) - market.fee
    gain_ask = np.where(np.isfinite(quotes.ask), quotes.ask, 0.0) - market.fee
    p_news = market.news_rate * dt

    i = np.full(n_paths, grid.q_max)  # column of the current inventory
    pnl, mid = np.zeros(n_paths), np.zeros(n_paths)
    q_sum, q_top = np.zeros(n_paths), np.zeros(n_paths, dtype=int)
    fills, informed = np.zeros(n_paths, dtype=int), np.zeros(n_paths, dtype=int)
    rec = {key: np.empty((grid.n_steps, record)) for key in ("mid", "q", "bid", "ask")}

    for n in range(grid.n_steps):
        if record:
            j = i[:record]
            rec["mid"][n], rec["q"][n] = mid[:record], j - grid.q_max
            rec["bid"][n] = mid[:record] - quotes.bid[n, j]
            rec["ask"][n] = mid[:record] + quotes.ask[n, j]
        # 1. ordinary market orders
        buy = rng.random(n_paths) < p_bid[n, i]    # our bid is hit, we buy
        sell = rng.random(n_paths) < p_ask[n, i]   # our ask is lifted, we sell
        pnl += buy * gain_bid[n, i] + sell * gain_ask[n, i]
        i = i + buy - sell
        fills += buy.astype(int) + sell
        # 2. news: informed trader first, then the jump
        if market.news_rate > 0:
            news = rng.random(n_paths) < p_news
            jump = rng.normal(0.0, market.news_std, n_paths) * news
            acts = news & (rng.random(n_paths) < market.informed)
            hit_ask = acts & (jump > 0) & (jump > quotes.ask[n, i])
            hit_bid = acts & (jump < 0) & (-jump > quotes.bid[n, i])
            pnl += hit_ask * gain_ask[n, i] + hit_bid * gain_bid[n, i]
            i = i + hit_bid - hit_ask
            informed += hit_ask.astype(int) + hit_bid
            pnl += (i - grid.q_max) * jump
            mid += jump
        # 3. diffusion
        move = sq * rng.standard_normal(n_paths)
        q = i - grid.q_max
        pnl += q * move
        mid += move
        q_sum += np.abs(q)
        q_top = np.maximum(q_top, np.abs(q))

    return Result(pnl, i - grid.q_max, q_sum / grid.n_steps, q_top, fills, informed,
                  rec if record else None)
