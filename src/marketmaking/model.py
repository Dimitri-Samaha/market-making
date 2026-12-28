"""The world (Market) and the discretisation (Grid)."""

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class Market:
    """Everything the market maker does not control.

    The defaults are the parameters of Avellaneda and Stoikov (2008). The last four
    fields are zero in their model; each one breaks one assumption.
    """

    sigma: float = 2.0      # volatility of the mid (price units per sqrt(time))
    A: float = 140.0        # arrival rate of market orders for a quote at the mid
    k: float = 1.5          # how fast fills decay with the distance to the mid
    fee: float = 0.0        # paid per unit traded (negative: rebate)
    news_rate: float = 0.0  # news events per unit of time, each one is a price jump
    news_std: float = 0.0   # the jump is Normal(0, news_std^2)
    informed: float = 0.0   # probability that an informed trader acts just before it

    def intensity(self, delta):
        """Arrival rate of fills for a quote at distance delta from the mid."""
        return self.A * np.exp(np.minimum(-self.k * np.asarray(delta, dtype=float), 600.0))

    @property
    def total_sigma(self) -> float:
        """Volatility of the mid, diffusion and jumps together."""
        return float(np.sqrt(self.sigma**2 + self.news_rate * self.news_std**2))


@dataclass(frozen=True)
class Grid:
    """Time steps and inventory levels. Inventory lives in {-q_max, ..., q_max}."""

    T: float = 1.0
    n_steps: int = 1000
    q_max: int = 50

    @property
    def dt(self) -> float:
        return self.T / self.n_steps

    @property
    def times(self) -> np.ndarray:
        return np.arange(self.n_steps) * self.dt

    @property
    def q(self) -> np.ndarray:
        return np.arange(-self.q_max, self.q_max + 1)


def fill_probability(market: Market, delta, dt: float):
    """Probability of a fill during dt: lambda dt as in the paper, capped at 1.

    At most one fill per side and per step, so dt must be small compared to 1/lambda.
    """
    return np.minimum(market.intensity(delta) * dt, 1.0)
