"""Exact evaluation of a quoting rule, without any random number.

One time step of the simulator is three independent events, in this order:
  1. ordinary market orders may fill the bid and the ask,
  2. news may arrive: an informed trader may hit a quote, then the mid jumps,
  3. the mid diffuses.
Going backwards in time, the expectation of the future is updated through each event.
This gives the mean, the variance and the certainty equivalent of the final PnL of the
simulator itself, so simulation and evaluation can be compared with no bias at all.
"""

from dataclasses import dataclass

import numpy as np
from scipy.special import log_ndtr, ndtr

from .model import Grid, Market, fill_probability


@dataclass(frozen=True)
class Value:
    """Exact moments of the final PnL from zero inventory at time 0."""

    mean: float
    std: float
    ce: float  # certainty equivalent for the risk aversion passed to evaluate


def _shift(x, up: bool, fill):
    """x at inventory q+1 (up) or q-1, with `fill` outside the grid."""
    out = np.full_like(x, fill)
    if up:
        out[:-1] = x[1:]
    else:
        out[1:] = x[:-1]
    return out


def _gain(delta, fee):
    """Gain of a fill, with 0 for a missing quote (its probability is 0 anyway)."""
    return np.where(np.isfinite(delta), delta, 0.0) - fee


def _logsum(*terms):
    """log(sum(exp(terms))) for (log, weight) pairs, stable for large values."""
    with np.errstate(divide="ignore"):
        logs = np.stack([a + np.log(w) for a, w in terms])
        top = logs.max(axis=0)
        shift = np.where(np.isfinite(top), top, 0.0)  # all terms can be log(0)
        return shift + np.log(np.exp(logs - shift).sum(axis=0))


def log_tail(a, d, s):
    """log E[exp(a J) 1{J > d}] for J = |Normal(0, s^2)| and d >= 0."""
    return np.log(2.0) + 0.5 * (a * s) ** 2 + log_ndtr(a * s - d / s)


def news_log(L, q, market: Market, gamma, bid, ask):
    """Update of L = log E[exp(-gamma PnL)] through a news event that does happen."""
    s, pi, fee = market.news_std, market.informed, market.fee

    def side(quote, sign):
        # sign +1: jump up, the ask is hit, inventory falls; -1: jump down, bid is hit.
        d = np.maximum(quote, 0.0)
        after = _shift(L, up=sign < 0, fill=-np.inf)
        zero = np.zeros_like(d)
        nothing = _logsum(
            (L + log_tail(-gamma * sign * q, zero, s), 1.0 - pi),
            (L + _log_body(-gamma * sign * q, d, s), pi),
        )
        hit = after - gamma * _gain(quote, fee) + log_tail(-gamma * (sign * q - 1), d, s)
        return _logsum((nothing, 1.0), (hit, pi))

    return _logsum((side(ask, +1), 0.5), (side(bid, -1), 0.5))


def _log_body(a, d, s):
    """log E[exp(a J) 1{J <= d}], the complement of log_tail."""
    p = ndtr(d / s - a * s) - ndtr(-a * s)
    with np.errstate(divide="ignore"):
        return np.log(2.0) + 0.5 * (a * s) ** 2 + np.log(np.maximum(p, 0.0))


def step_log(L, q, market: Market, gamma, bid, ask, dt):
    """One backward step for L(q) = log E[exp(-gamma * future PnL) | inventory q]."""
    L = L + 0.5 * (gamma * market.sigma * q) ** 2 * dt
    if market.news_rate > 0:
        p = market.news_rate * dt
        L = _logsum((L, 1.0 - p), (news_log(L, q, market, gamma, bid, ask), p))
    pb = fill_probability(market, bid, dt)
    pa = fill_probability(market, ask, dt)
    gb, ga = _gain(bid, market.fee), _gain(ask, market.fee)
    return _logsum(
        (L, (1 - pb) * (1 - pa)),
        (_shift(L, True, -np.inf) - gamma * gb, pb * (1 - pa)),
        (_shift(L, False, -np.inf) - gamma * ga, pa * (1 - pb)),
        (L - gamma * (ga + gb), pa * pb),
    )


def _mix(cases):
    """Mean and second moment after a random gain; cases are (prob, E g, E g^2, m1, m2).

    E g and E g^2 already include the probability of the case.
    """
    m1 = sum(g + p * a for p, g, _, a, _ in cases)
    m2 = sum(g2 + 2 * g * a + p * b for p, g, g2, a, b in cases)
    return m1, m2


def step_moments(m1, m2, q, market: Market, bid, ask, dt):
    """One backward step for the mean and second moment of the future PnL."""
    m2 = m2 + (market.sigma * q) ** 2 * dt
    if market.news_rate > 0:
        s, pi, fee = market.news_std, market.informed, market.fee
        p_news = market.news_rate * dt
        cases = [(1 - p_news, 0.0, 0.0, m1, m2)]
        for quote, sign in ((ask, +1), (bid, -1)):
            x = np.maximum(quote, 0.0) / s
            finite = np.where(np.isfinite(x), x, 0.0)
            pdf = np.where(np.isfinite(x), np.exp(-0.5 * finite**2) / np.sqrt(2 * np.pi), 0.0)
            t0 = 2 * ndtr(-x)                          # P(J > d)
            t1 = 2 * s * pdf                           # E[J; J > d]
            t2 = 2 * s**2 * (finite * pdf + ndtr(-x))  # E[J^2; J > d]
            e1 = s * np.sqrt(2 / np.pi)
            w, g = 0.5 * p_news, _gain(quote, fee)
            a, c = sign * q, sign * q - 1
            cases.append((w * (1 - pi * t0), w * a * (e1 - pi * t1),
                          w * a**2 * (s**2 - pi * t2), m1, m2))
            cases.append((w * pi * t0, w * pi * (g * t0 + c * t1),
                          w * pi * (g**2 * t0 + 2 * g * c * t1 + c**2 * t2),
                          _shift(m1, sign < 0, 0.0), _shift(m2, sign < 0, 0.0)))
        m1, m2 = _mix(cases)
    pb = fill_probability(market, bid, dt)
    pa = fill_probability(market, ask, dt)
    gb, ga = _gain(bid, market.fee), _gain(ask, market.fee)
    cases = []
    for p, g, a, b in (
        ((1 - pb) * (1 - pa), 0.0, m1, m2),
        (pb * (1 - pa), gb, _shift(m1, True, 0.0), _shift(m2, True, 0.0)),
        (pa * (1 - pb), ga, _shift(m1, False, 0.0), _shift(m2, False, 0.0)),
        (pa * pb, ga + gb, m1, m2),
    ):
        cases.append((p, p * g, p * g**2, a, b))
    return _mix(cases)


def evaluate(quotes, market: Market, grid: Grid, gamma: float) -> Value:
    """Exact mean, standard deviation and certainty equivalent of the final PnL.

    The certainty equivalent is the sure amount that an agent with utility
    -exp(-gamma x) finds as good as the random PnL: -log(E exp(-gamma PnL)) / gamma.
    """
    q = grid.q.astype(float)
    L, m1, m2 = np.zeros_like(q), np.zeros_like(q), np.zeros_like(q)
    for n in range(grid.n_steps - 1, -1, -1):
        b, a = quotes.bid[n], quotes.ask[n]
        L = step_log(L, q, market, gamma, b, a, grid.dt)
        m1, m2 = step_moments(m1, m2, q, market, b, a, grid.dt)
    i = grid.q_max
    return Value(float(m1[i]), float(np.sqrt(m2[i] - m1[i] ** 2)), float(-L[i] / gamma))
