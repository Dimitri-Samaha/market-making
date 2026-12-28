# Decision log

[Documentation index](README.md) | [Project README](../README.md)

Every choice, and **whether it was made before or after seeing results**. A choice made after a look at results is less trustworthy, so it is marked.

| Decision | Alternatives | Choice | Fixed | Details |
|---|---|---|---|---|
| Parameters of the base world | own values | those of the 2008 paper | before | [theory.md](theory.md) |
| Exact solution as a reference | only the 2008 formulas | added | before | [theory.md](theory.md) |
| Fair comparison | same number of fills | same average quoted spread, as in the paper, plus the frontier | before | [protocol.md](protocol.md) |
| Control without skew | none | added | before | [comparison.md](comparison.md) |
| Main score | mean over standard deviation | certainty equivalent | before the stress tests | [metrics.md](metrics.md) |
| Fill probability per step | $1-e^{-\lambda dt}$ | $\lambda dt$, no bias on the mean | **after** a test failed because of the time step | [simulator.md](simulator.md) |
| Inventory limit of 10 in the stress tests | none | added for all strategies | **after** seeing that the CE with jumps depended on paths of negligible probability | [protocol.md](protocol.md) |
| Limit of the naive rule | arbitrary | 6, the value that maximises its CE in the base world | rule before, value computed (a first run had used 5) | [comparison.md](comparison.md) |
| Experiment on the horizon | none | added | **after** seeing AS get worse with the true volatility | [approximation.md](approximation.md) |
| Volatility moved instead of the horizon | none | added, and it showed that $T/\tau$ is not enough | with the horizon experiment | [approximation.md](approximation.md) |
| Model of adverse selection | price impact after each fill | informed trader before an exogenous jump | before the stress tests; with price impact, the agent could move the price in its own favour | [stress-tests.md](stress-tests.md) |
| Strategies told the total volatility | not told | both shown | **after** a first look | [stress-tests.md](stress-tests.md) |
| CE checked by simulation at $\gamma=0.04$ | 0.1 | 0.04, with the failure at 0.1 shown and explained | **after** a gap of 5 standard errors | [exact-evaluation.md](exact-evaluation.md) |
| `stationary` in the main table | only in the horizon experiment | added | **after**, on a final review: it is the rule the project recommends | [comparison.md](comparison.md) |
| Markout weighted by volume | equal weights only | both reported | **after**, on a final review | [real-data.md](real-data.md) |
| Symbol and days | larger symbol | LTCUSDT, 15 to 19 January 2024 | before looking at the data | [real-data.md](real-data.md) |
| Range of the exponential fit | 1 to 5, 3 to 15 bp | 1 to 10 bp, others shown | **after** a first look | [real-data.md](real-data.md) |
| Gain at the best price | fixed distance of 0.5 bp | the actual half spread at each time | **after** noticing that 0.5 bp is inside the spread, where nobody can quote | [real-data.md](real-data.md) |

## Known weaknesses

- The main score uses one risk aversion. The frontier is the only result free of it.
- Thresholds are interpolated between a few tested values.
- One line of the 2008 tables is not reproduced ([simulator.md](simulator.md)).
