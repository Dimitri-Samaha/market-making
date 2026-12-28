"""Closed form results, used only to check the code."""

import numpy as np
from scipy.linalg import expm

from .model import Grid, Market
from .strategies import base_half_spread


def fixed_spread_moments(half: float, market: Market, T: float = 1.0):
    """Mean and std of the PnL of a fixed spread, without fees, news or inventory limit.

    With r = A exp(-k half) fills per unit of time on each side:
    mean = 2 r half T and variance = 2 r half^2 T + sigma^2 r T^2.
    """
    r = float(market.intensity(half))
    return 2 * r * half * T, float(np.sqrt(2 * r * half**2 * T + market.sigma**2 * r * T**2))


def fixed_spread_moments_discrete(half: float, market: Market, grid: Grid):
    """Same, for the time steps of the simulator (one fill at most per side and step)."""
    p, n = float(market.intensity(half)) * grid.dt, grid.n_steps
    var_step = 2 * p * (1 - p)                    # variance of buys minus sells in one step
    mean = 2 * n * p * half
    var = n * var_step * half**2 + market.sigma**2 * grid.dt * var_step * n * (n + 1) / 2
    return float(mean), float(np.sqrt(var))


def exact_quotes(gamma: float, market: Market, q_max: int, tau: float):
    """Optimal quotes with time tau left, from the linear system of Gueant et al. (2013).

    v' = -M v with M tridiagonal, v(T) = 1, and theta = log(v) / k.
    Returns (bid, ask) distances for q = -q_max..q_max.
    """
    k, q = market.k, np.arange(-q_max, q_max + 1)
    eta = market.A * (1 + gamma / k) ** (-(1 + k / gamma))
    M = np.diag(0.5 * k * gamma * market.sigma**2 * q.astype(float) ** 2)
    M -= eta * (np.eye(q.size, k=1) + np.eye(q.size, k=-1))
    theta = np.log(expm(-M * tau) @ np.ones(q.size)) / k
    bid, ask = np.full(q.size, np.inf), np.full(q.size, np.inf)
    bid[:-1] = theta[:-1] - theta[1:] + base_half_spread(gamma, k)
    ask[1:] = theta[1:] - theta[:-1] + base_half_spread(gamma, k)
    return bid, ask
