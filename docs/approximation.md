# Result 2: when does the 2008 formula itself stop working?

[Documentation index](README.md) | [Project README](../README.md) | Theory: [theory.md](theory.md#when-do-the-two-agree-the-unwinding-time) | Notebook: [04](../notebooks/04_approximation.ipynb)

This is the main finding of the project. **Nothing is broken here**: every assumption of the model holds and every parameter is known. Only the approximation behind the closed formulas is tested.

## Intuition

You hold one unit too many. How much discount should you accept to get rid of it? It depends on how long you would keep it otherwise. The 2008 formula answers "until the end of the day". But orders arrive all the time, and the unit would be gone much sooner. The formula pays for a risk that will not be taken.

![Skew through time](figures/skew_through_time.png)

The time that matters is the **unwinding time** $\tau=c/(\gamma\sigma^2)$, 0.129 with the parameters of the paper, against a horizon of 1. The 2008 skew at the start is 7.7 times the optimal one.

## Result

CE as a share of the best possible, when the horizon grows:

| Horizon $T$ | $T/\tau$ | AS | stationary | fixed + limit |
|---|---|---|---|---|
| 0.1 | 0.8 | 100% | 99% | 99% |
| 0.5 | 3.9 | 99% | 100% | 93% |
| 1 (paper) | 7.7 | 96% | 100% | 91% |
| 2 | 15.5 | 89% | 100% | 87% |
| 3 | 23.2 | 83% | 100% | 83% |
| 4 | 30.9 | 77% | 100% | 78% |

![Share of the best CE](figures/approximation.png)

- AS loses 10% of the best CE at $T=1.89$ (T1), about 15 unwinding times, and falls below the naive rule with a limit at $T=3.42$ (T2).
- Raising the volatility instead of the horizon does the same damage, faster: at $\sigma=8$ AS keeps 34%. So $T/\tau$ says when to worry, but **it does not determine the loss alone**: at the same ratio of 15.5, AS keeps 89% when the horizon was moved and 80% when the volatility was.
- The `stationary` rule, also a closed formula, keeps at least 99% everywhere. The fix costs nothing: replace $\gamma\sigma^2(T-t)$ by the constant $c$.

## Consequence for practice

A market maker works in a regime where $T/\tau$ is large: inventory turns over many times a day. With parameters measured on real order flow ([real-data.md](real-data.md)), one hour is 17 to 163 unwinding times, depending on $\gamma$. This is the regime where the 2008 formula should not be used with $T$ equal to the end of the session.

## Limits

- Judged with the CE at $\gamma=0.1$. On the frontier of [comparison.md](comparison.md), the gap is small for low $\gamma$.
- The limit of the naive rule was tuned at $T=1$ and not again for each horizon.
- The idea is not new: the exact solution and its long horizon limit are due to Guéant, Lehalle and Fernandez-Tapia (2013). The contribution here is to measure the loss.
