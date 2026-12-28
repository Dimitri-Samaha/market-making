# Result 1: does controlling inventory pay?

[Documentation index](README.md) | [Project README](../README.md) | Protocol: [protocol.md](protocol.md) | Notebook: [03](../notebooks/03_comparison.ipynb)

Base world, parameters of the 2008 paper, $\gamma=0.1$. Mean, standard deviation and CE are exact. Expected shortfall and inventory come from 100,000 paths.

| Strategy | Mean | Std | CE | ES 5% | Mean abs. inventory | Fills |
|---|---|---|---|---|---|---|
| fixed | 68.23 | 14.95 | −5.77 | 35.5 | 4.94 | 91.5 |
| AS, no skew (control) | 68.02 | 14.68 | 7.40 | 36.0 | 4.81 | 91.8 |
| fixed + limit (best limit: 6) | 63.98 | 10.19 | 58.47 | 42.0 | 2.95 | 85.8 |
| AS | 64.17 | 7.15 | 61.68 | 49.8 | 1.10 | 98.0 |
| stationary | 67.47 | 8.05 | 64.29 | 51.2 | 1.87 | 104.0 |
| **optimal** | **67.61** | **8.16** | **64.35** | **51.1** | 1.93 | 104.2 |

![Distribution of the final PnL](figures/pnl_distribution.png)

## Reading

1. **Controlling inventory halves the risk.** At the same average quoted spread, AS cuts the standard deviation from 14.95 to 7.15 and gives up 6% of the mean.
2. **The gain comes from the skew.** The control with the same spread and no skew behaves like the fixed spread. Paired differences, AS minus its control: −7.45 on the standard deviation (95% interval −7.54 to −7.35) and −3.87 on the mean (−3.94 to −3.79).
3. **A simple inventory limit is a serious competitor.** It gets the same mean as AS. AS still wins on risk: 3.03 less standard deviation and 3.2 more CE. The limit was tuned for its CE in this very world, which favours it.
4. **Another closed formula does better than the famous one.** `stationary` earns 3.30 more than AS on average (95% interval 3.27 to 3.33) for 0.88 more standard deviation, and 2.6 more CE. It is within 0.1 of the exact optimum, so solving the full problem adds almost nothing to it. The 2008 formula pushes inventory out too hard, and pays for it: it holds 1.10 units on average where the optimum accepts 1.93.

## Does this depend on the risk aversion?

![Mean against standard deviation](figures/frontier.png)

Each curve moves the parameter of one family ($\gamma$ for AS and optimal, the half spread for the fixed rules). For $\gamma$ up to 0.05 the AS and optimal curves almost coincide. For low risk they separate: AS earns 47.4 at a standard deviation of 5.99, the optimum 62.7 at 6.23. Both are far to the left of the fixed rules.

## Limits

These numbers belong to the world of the paper, where a market maker almost never loses money. They say nothing about real profits. [real-data.md](real-data.md) shows how far this world is from an actual market.
