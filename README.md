# Market making under inventory risk

[![tests](https://github.com/Dimitri-Samaha/market-making/actions/workflows/tests.yml/badge.svg)](https://github.com/Dimitri-Samaha/market-making/actions/workflows/tests.yml)

**How should a market maker set its bid and ask when inventory builds up, and when does the theoretical answer stop working?**

The project takes the Avellaneda-Stoikov model (2008), solves it exactly, measures what its famous closed formulas lose, breaks its assumptions one by one, and confronts them with real order flow.

## Answer

1. **Skewing the quotes against inventory works.** At the same average spread as a naive rule, it halves the standard deviation of the PnL (14.95 to 7.15) for 6% less mean. A control shows that the gain comes from the skew, not from the spread ([comparison](docs/comparison.md)).
2. **The 2008 formula can fail even when all its assumptions hold.** It sizes the skew as if inventory were kept until the end of the session, while it is really unloaded within an *unwinding time* $\tau$. With its own parameters the initial skew is 7.7 times too large, and it falls below a naive rule when the horizon is long enough. An equally simple formula, from Guéant, Lehalle and Fernandez-Tapia (2013), keeps at least 99% of the best score at every horizon and volatility tested ([approximation](docs/approximation.md)).
3. **Not all broken assumptions matter.** Unexpected jumps and a wrong arrival rate $A$ cost less than 1%. A wrong fill decay $k$, ignored fees and informed traders are costly. Against informed traders, even an agent who knows how frequent they are cannot avoid most of the loss, except when news is extremely frequent ([stress tests](docs/stress-tests.md)).
4. **On real order flow, fills are informed.** On LTCUSDT (a crypto future, five days), the mid moves on average by 0.80 bp in the direction of a market order within 60 seconds, for a half spread of 0.72 bp: the gain at the best price is indistinguishable from zero before fees. Weighted by volume, the move is three times larger ([real data](docs/real-data.md)).

**In one sentence**: within the model, inventory is well controlled by a one line formula, if it is the right one; what the model leaves out, who is on the other side of the trade, costs more than any refinement of the skew.

## Results in figures

**The skew: formula against optimum.** The 2008 formula assumes that inventory is kept until the end.

![Skew through time](docs/figures/skew_through_time.png)

**The cost.** Share of the best possible score when the horizon grows, with every assumption satisfied.

![Share of the best CE](docs/figures/approximation.png)

**Adverse selection.** Same price process on both sides; only the presence of informed traders changes.

![Adverse selection](docs/figures/adverse_selection.png)

**Real data.** Average gain of a fill after 60 seconds, against what the model assumes.

![Gain per fill](docs/figures/edge_per_fill.png)

## Main table

Parameters of the 2008 paper, risk aversion 0.1. CE is the certainty equivalent: the sure amount as good as the random PnL for this agent ([metrics](docs/metrics.md)). ES 5% is the average of the 5% worst outcomes.

| Strategy | Mean | Std | ES 5% | CE |
|---|---|---|---|---|
| Fixed spread | 68.23 | 14.95 | 35.5 | −5.77 |
| Fixed spread with its best inventory limit | 63.98 | 10.19 | 42.0 | 58.47 |
| Avellaneda-Stoikov (2008 formulas) | 64.17 | 7.15 | 49.8 | 61.68 |
| **Stationary formula (2013)** | **67.47** | **8.05** | **51.2** | **64.29** |
| Exact optimum | 67.61 | 8.16 | 51.1 | 64.35 |

These profits belong to a stylised world where a market maker almost never loses. They are not a claim about real trading.

## What I would do with this in practice

1. Use the stationary skew $c\,q$, not $\gamma\sigma^2(T-t)\,q$.
2. Put the estimation effort on $k$, and refresh it often: measured hour to hour, it varies by about as much as the strategy can tolerate.
3. Add the fee to both quotes: it is the exact answer in the model.
4. Measure the markout before anything else. If it is as large as the half spread, no inventory rule will help.

## Method

Each tool has its page, with the intuition, an example, the mathematics and the reason for using it.

| Step | Tool | Why |
|---|---|---|
| Solve the model | [HJB equation, exact linear system, 2008 approximation](docs/theory.md) | To know the best possible quotes and separate what is exact from what is not |
| Score a strategy | [Backward recursion](docs/exact-evaluation.md) | Mean, variance and CE with no Monte Carlo noise |
| See the distribution | [Vectorised simulator](docs/simulator.md) | Tails, inventory, fills, and an independent check |
| Judge | [Certainty equivalent, expected shortfall, paired intervals](docs/metrics.md) | To use the score that the theory optimises, and know the error |
| Compare fairly | [Protocol](docs/protocol.md) | Rules written down before running the result notebooks, with what was already known at that point |
| Code | [Python libraries and design](docs/tools.md) | NumPy, SciPy, pandas, Matplotlib |
| Stay honest | [Decision log](docs/decisions.md) | Which choices were made after seeing results |

**Why trust the numbers.** The optimum is computed in two independent ways (dynamic programming and matrix exponential). Simulation and recursion agree within 1.9 standard errors over 36 comparisons. A second implementation that shares no code with the package gives the same results. A fixed spread matches its closed form. 42 tests run on every push. One line of the tables of the 2008 paper is **not** reproduced, and this is [documented](docs/simulator.md#check-4-the-tables-of-the-2008-paper).

## Limitations

- One asset, one unit per order, inventory valued at the mid at the end, assumptions broken one at a time.
- The main score depends on a risk aversion. The [frontier](docs/comparison.md#does-this-depend-on-the-risk-aversion) does not.
- Real data: one crypto future, five days, and the queue at the best price is ignored, which makes the measured gain optimistic.

## What I would do next

A signal on the direction of the next trades (order book imbalance), since adverse selection is where the money is lost. Then a model of the queue position, and other markets.

## Reproduce

```
python -m venv .venv
.venv\Scripts\activate          # Windows; on Linux or macOS: source .venv/bin/activate
pip install -e ".[dev]"
python -m marketmaking          # the main table, in a few seconds
pytest                          # 42 tests
```

Then open the [notebooks](notebooks/README.md). Seeds are fixed. Market data is downloaded by notebook 06 and is not in the repository.

```
src/marketmaking/   model, strategies, evaluate, simulate, metrics, experiments, marketdata
tests/              hand computed cases, simulator against theory
notebooks/          six executed notebooks
docs/               one page per tool and per result (index: docs/README.md)
```

## References

- M. Avellaneda and S. Stoikov, *High-frequency trading in a limit order book*, Quantitative Finance 8(3), 2008.
- O. Guéant, C.-A. Lehalle and J. Fernandez-Tapia, *Dealing with the inventory risk: a solution to the market making problem*, Mathematics and Financial Economics 7(4), 2013. [arXiv:1105.3115](https://arxiv.org/abs/1105.3115)

MIT license, see [LICENSE](LICENSE).
