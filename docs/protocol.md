# Protocol: how strategies are compared

[Documentation index](README.md) | [Project README](../README.md) | Code: [metrics.py](../src/marketmaking/metrics.py), [evaluate.py](../src/marketmaking/evaluate.py)

This page was committed before the result notebooks were run, but **after exploratory runs**. What those runs had already shown is stated at the end.

## The question

How should bid and ask be set when inventory builds up, and when does the theoretical answer stop working?

## Strategies

| Name | Rule | Role |
|---|---|---|
| `fixed` | constant half spread around the mid, equal to the time average of the Avellaneda-Stoikov (AS) half spread | naive rule, same average quoted spread |
| `fixed + limit` | same, but stops buying at $+L$ and selling at $-L$ | strong naive rule: $L$ is **chosen to maximise its own score** in the base world, which favours it |
| `AS, no skew` | AS spread at each time, centred on the mid | control: isolates the skew from the shape of the spread |
| `AS` | closed formulas of the 2008 paper | the strategy under study |
| `stationary` | closed formula of Guéant et al. (2013), far from the end | the simple alternative to AS (added to the main table after the first results) |
| `optimal` | exact solution of the same problem | upper bound, and test of the formulas |

In the stress tests, `AS` and `optimal` keep believing in the base model. A last one, `aware`, is the optimum of the stressed world: it is the best that could be done by an agent who knows what is going on.

## Scores

1. **Main score: certainty equivalent (CE)** at $\gamma=0.1$, the sure amount as good as the random PnL for the agent that the theory assumes: $\mathrm{CE} = -\frac1\gamma\log\mathbb E[e^{-\gamma\,\mathrm{PnL}}]$. It is close to mean $-\frac\gamma2$ variance, plus a penalty for bad tails. It is the quantity that the theory maximises, so it is the fair place to judge the theory.
2. Mean, standard deviation, expected shortfall at 5% (average of the 5% worst outcomes), inventory. A reader who does not like the exponential utility can use these.
3. The frontier mean against standard deviation when $\gamma$ or the fixed spread varies, which does not depend on one value of $\gamma$.

## When is a strategy "degraded"?

Three thresholds, for each broken assumption:

- **T1**: it loses 10% of the CE of the `aware` optimum in the same world;
- **T2**: it falls below `fixed + limit` in the same world;
- **T3**: its CE reaches zero: not trading would be as good.

## Statistical rules

- CE, mean and standard deviation are computed **exactly** by backward recursion. The distribution, the expected shortfall and the inventory come from Monte Carlo (100,000 paths, fixed seeds) with 95% confidence intervals.
- Every exact number of the main table is confirmed by the simulation.
- Differences between strategies use the same random numbers and paired intervals.
- In the stress tests every strategy has a hard inventory limit of 10. Without a limit the CE in a world with jumps is driven by paths too rare to ever be simulated.

## What was already known when this was written

Exploratory runs had shown, in the base world: exact optimum above AS above fixed. In one world with 40 news events: AS gets much worse when it is given the true total volatility. The experiment on the horizon (is the AS approximation itself valid?) was added because of that, so it is a consequence of a first look at results, not a blind test.
