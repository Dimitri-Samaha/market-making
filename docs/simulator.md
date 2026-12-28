# The simulator and its checks

[Documentation index](README.md) | [Project README](../README.md) | Code: [simulate.py](../src/marketmaking/simulate.py) | Tests: [test_simulate.py](../tests/test_simulate.py) | Notebook: [02](../notebooks/02_simulator_checks.ipynb)

## Why we use it

The recursion of [exact-evaluation.md](exact-evaluation.md) gives moments. To see the whole distribution of the PnL, its bad tail, the inventory and the number of fills, paths are needed. The simulator also checks the recursion.

## Intuition

Time is cut into 1000 small steps. In each step, a biased coin decides whether someone sells to us, another whether someone buys from us, and then the mid moves a little. The coins depend on how far the quotes are from the mid.

**Example.** With $A=140$, $k=1.5$ and a half spread of 0.7, orders reach each side at a rate $140e^{-1.05}\approx49$ per unit of time. With $dt=0.001$ the probability of a fill per side and per step is 4.9%.

## Mathematics

**Poisson arrivals.** A Poisson process of intensity $\lambda$ has one arrival in $[t,t+dt]$ with probability $\lambda dt+o(dt)$ and two or more with probability $o(dt)$. A Bernoulli draw with probability $\lambda dt$ converges to it when $dt\to0$. This is the scheme of the 2008 paper.

**PnL without cash.** Marked at the mid, the PnL changes by $\delta$ at each fill (we trade $\delta$ better than the mid) and by $q\,dS$ when the mid moves. Summing these is the same as tracking cash and final inventory, and shows where the money comes from: **spread earned, plus or minus the inventory risk**.

**Order of events in a step**: fills, then news, then diffusion. The simulator and the recursion use the same order.

**Common random numbers.** All strategies receive the same uniform and Gaussian draws (same seed), hence the same price paths. The luck they share cancels in a difference, so differences are measured much better than with independent runs. It is the same idea as a paired test.

## Check 1: closed forms for a fixed spread

With a constant half spread $\delta$, buys and sells are independent Poisson variables of rate $r=Ae^{-k\delta}$, independent of the price, so
$$\mathbb E[\mathrm{PnL}]=2r\delta T,\qquad \mathrm{Var}=2r\delta^2T+\sigma^2\int_0^T\mathbb E[q_t^2]\,dt=2r\delta^2T+\sigma^2rT^2,$$
because $\mathbb E[q_t^2]=2rt$. The cross term is zero: the price is independent of the fills and has mean zero.

For $\delta=0.7$: mean 68.59 and standard deviation 15.62 in continuous time, 15.24 with 1000 steps. The simulation (50,000 paths) gives 68.47 and 15.35, with a standard error of 0.069 on the mean. The time step does not bias the mean and lowers the standard deviation by about 2%, equally small for all strategies.

## Check 2: simulation against recursion

Three strategies in four worlds (base, fee, jumps, informed traders), three statistics each: over 36 comparisons, the largest gap is 1.9 standard errors. The CE is compared at $\gamma=0.04$, for the reason explained in [exact-evaluation.md](exact-evaluation.md#where-monte-carlo-fails).

## Check 3: a second implementation

The package adds up marked gains. [test_independent.py](../tests/test_independent.py) simulates three strategies again without any code from the package, tracking cash, inventory and the price as a trader would. Its means are within 4 standard errors of the exact values and its standard deviations within 3%.

## Check 4: the tables of the 2008 paper

With the time step of the paper (0.005), 50,000 paths against their 1000. The column "time term" is explained below.

| $\gamma$ | Strategy | Time term | Mean | Mean, paper | Std | Std, paper |
|---|---|---|---|---|---|---|
| 0.1 | inventory | with | 64.91 | 62.94 | 6.57 | 5.89 |
| 0.1 | inventory | without | 64.22 | 62.94 | 6.07 | 5.89 |
| 0.1 | symmetric | without | 68.59 | 67.21 | 13.86 | 13.43 |
| 0.01 | inventory | with | 68.41 | 66.78 | 9.01 | 8.76 |
| 0.01 | symmetric | without | 68.66 | 67.36 | 13.81 | 13.40 |
| 0.5 | inventory | with | **48.56** | **33.92** | 5.91 | 4.72 |
| 0.5 | inventory | without | **23.90** | **33.92** | 5.09 | 4.72 |
| 0.5 | symmetric | without | 67.92 | 66.20 | 14.06 | 14.53 |

- The spreads printed in the paper (1.29, 1.33, 1.15) equal $\frac2\gamma\log(1+\frac\gamma k)$. They leave out the term $\gamma\sigma^2(T-t)$ of the paper's own formula (3.18). It is not stated which one was simulated, so both are shown.
- For $\gamma\le0.1$, and for the symmetric strategy, the means are 2 to 3% above the paper and the standard deviations agree within 12%.
- **The inventory strategy at $\gamma=0.5$ is not reproduced.** The paper lies between the two readings. Three variants of the details that the paper leaves open (intensity capped at $A$, quotes stopped at the mid, inventory updated one step later) did not explain it either. The cause is not known. Since the simulator agrees with closed forms and with the recursion, the rest of the project relies on it.
