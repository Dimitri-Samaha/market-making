"""Statistics of a simulated PnL, with confidence intervals.

Each statistic comes with its influence values: one number per path, whose average is
zero and whose standard deviation divided by sqrt(n) is the standard error of the
statistic. The same values give the error of a difference between two strategies run on
the same random numbers, which is much smaller than for independent runs.
"""

import numpy as np
import pandas as pd

Z95 = 1.959964


def _mean(x, gamma):
    m = x.mean()
    return m, x - m


def _std(x, gamma):
    m, s = x.mean(), x.std()
    return s, ((x - m) ** 2 - s**2) / (2 * s)


def _ce(x, gamma):
    top = (-gamma * x).max()
    u = np.exp(-gamma * x - top)
    return -(np.log(u.mean()) + top) / gamma, -(u / u.mean() - 1) / gamma


def _es5(x, gamma):
    """Expected shortfall: average PnL of the 5% worst paths."""
    v = np.quantile(x, 0.05)
    short = np.minimum(x - v, 0.0) / 0.05
    return v + short.mean(), short - short.mean()


STATS = {"mean": _mean, "std": _std, "CE": _ce, "ES5": _es5}


def summary(results: dict, gamma: float) -> pd.DataFrame:
    """One row per strategy: statistics and half widths of their 95% intervals."""
    rows = {}
    for name, r in results.items():
        row = {}
        for stat, f in STATS.items():
            value, infl = f(r.pnl, gamma)
            row[stat] = value
            row[stat + " ±"] = Z95 * infl.std() / np.sqrt(infl.size)
        z = (r.pnl - r.pnl.mean()) / r.pnl.std()
        row["skew"], row["kurtosis"] = (z**3).mean(), (z**4).mean() - 3
        row["P(loss)"] = (r.pnl < 0).mean()
        row["mean |q|"], row["std q_T"] = r.q_abs_mean.mean(), r.q_final.std()
        row["max |q| 99%"] = np.quantile(r.q_abs_max, 0.99)
        row["fills"], row["informed"] = r.fills.mean(), r.informed_fills.mean()
        rows[name] = row
    return pd.DataFrame(rows).T


def difference(a, b, gamma: float) -> pd.DataFrame:
    """Statistics of a minus those of b, with paired 95% intervals (same seed needed)."""
    rows = {}
    for stat, f in STATS.items():
        (va, ia), (vb, ib) = f(a.pnl, gamma), f(b.pnl, gamma)
        d, h = va - vb, Z95 * (ia - ib).std() / np.sqrt(ia.size)
        rows[stat] = {"difference": d, "low": d - h, "high": d + h}
    return pd.DataFrame(rows).T
