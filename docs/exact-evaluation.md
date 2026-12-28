# Exact evaluation by backward recursion

[Documentation index](README.md) | [Project README](../README.md) | Code: [evaluate.py](../src/marketmaking/evaluate.py) | Tests: [test_evaluate.py](../tests/test_evaluate.py) | Notebook: [02](../notebooks/02_simulator_checks.ipynb)

## Why we use it

Monte Carlo gives noisy answers, and the differences studied here are sometimes smaller than the noise. For the risk averse score it can even be badly wrong (last section). But the simulated world is simple enough for the mean, the variance and the certainty equivalent to be computed with **no random number at all**. The project has two independent answers for each number, and each one checks the other.

## Intuition

Consider the last time step. For each inventory level, all the possible events (no fill, one buy, one sell, both) and their probabilities are known, so the average outcome is a short sum. One step earlier, each event leads to an inventory level whose value has just been computed. Going back to time 0, one gets the exact expectation over all paths without drawing any.

**Example.** One step, no volatility, half spread 1, fill probability 1/2 on each side: the PnL is 0, 1, 1 or 2 with probability 1/4 each. The mean is 1 and the variance 1/2. This is a unit test.

## Mathematics

A rule is a table $\delta^b(t,q),\delta^a(t,q)$. The mid enters the PnL only through $q\,dS$, so the state is reduced to $(t,q)$.

**Certainty equivalent.** Let $w(t,q)=\mathbb E[e^{-\gamma R}\mid q_t=q]$, where $R$ is the PnL still to come. Each step of the simulator is made of independent events, applied backwards from $w(T,\cdot)=1$:

- diffusion: $w\leftarrow w\,e^{\frac12\gamma^2\sigma^2q^2\,dt}$, the Laplace transform of a Gaussian;
- fills, with $p^b=\lambda(\delta^b)dt$ and $p^a=\lambda(\delta^a)dt$:
$$w(q)\leftarrow(1-p^b)(1-p^a)w(q)+p^b(1-p^a)e^{-\gamma\delta^b}w(q+1)+p^a(1-p^b)e^{-\gamma\delta^a}w(q-1)+p^ap^be^{-\gamma(\delta^a+\delta^b)}w(q);$$
- news (stress tests only): the same idea, with $\mathbb E[e^{aJ}\mathbf 1_{J>d}]=2e^{a^2s^2/2}\,\Phi(as-d/s)$ for the size $J=|\mathcal N(0,s^2)|$ of a jump.

Then $\mathrm{CE}=-\frac1\gamma\log w(0,0)$. The code stores $\log w$, because $w$ overflows for large inventories.

**Mean and variance** follow the same recursion on $\mathbb E[R]$ and $\mathbb E[R^2]$, using $\mathbb E[(g+R')^2]=\mathbb E[g^2]+2\mathbb E[g]\,\mathbb E[R']+\mathbb E[R'^2]$ for a gain $g$ independent of the rest.

"Exact" means exact for the simulator with its time step, not for continuous time. The error of the time step is measured in [simulator.md](simulator.md).

## The optimum uses the same recursion

`optimal` goes backwards too, and at each step picks the best quotes given the values just computed (dynamic programming). Without informed traders the best quote has the closed form of [theory.md](theory.md). With them, it is searched on a grid of distances with a step of 0.02. Tests check that moving the quotes away from this optimum lowers the CE in four different worlds.

## Where Monte Carlo fails

In a world with informed traders where the strategy underestimates volatility, 60,000 paths give:

| $\gamma$ | CE exact | CE simulated | share of the expected utility carried by the 10 worst paths |
|---|---|---|---|
| 0.02 | 56.89 | 56.74 | 0.1% |
| 0.04 | 53.13 | 52.90 | 0.7% |
| 0.06 | 48.56 | 48.00 | 5% |
| 0.10 | 29.28 | 26.65 | 70% |

At $\gamma=0.1$ a few paths carry most of $\mathbb E[e^{-\gamma\,\mathrm{PnL}}]$, and other seeds give very different values. The simulated CE and its confidence interval cannot be trusted there; the recursion has no such problem. This is why the CE always comes from the recursion.
