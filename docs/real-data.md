# Result 4: the assumptions against real order flow

[Documentation index](README.md) | [Project README](../README.md) | Code: [marketdata.py](../src/marketmaking/marketdata.py) | Tests: [test_marketdata.py](../tests/test_marketdata.py) | Notebook: [06](../notebooks/06_real_data.ipynb)

## Why

The stress tests say what would hurt. Only data can say what is actually there. The aim is **not** to backtest a strategy: it is to measure the parameters and to look at the two assumptions that matter, the exponential fill rate and fills without information.

## Data

LTCUSDT perpetual future on Binance, 15 to 19 January 2024: every change of the best bid and ask, and every trade, with millisecond times. Source: [data.binance.vision](https://data.binance.vision), public and free. The symbol and the five week days were chosen before looking at the data, for the size of the files. The project downloads them and does not redistribute them.

**Definitions.** Trades with the same millisecond and side form one market order. Its *depth* is the distance from the mid just before it to the worst price it paid. A quote at distance $\delta$ is counted as reached if the depth is at least $\delta$. One basis point (bp) is 0.01%.

| Average over 5 days | Value |
|---|---|
| Market orders per day | 104,787 |
| Half spread | 0.72 bp (almost always one tick) |
| Orders that stop at the best price | 95% |
| Volatility | 1.09 bp per square root of a second |
| $A$, $k$ (fit from 1 to 10 bp) | 0.04 per second, 0.59 per bp |

## Finding 1: the exponential is a rough description

![Fill rate against distance](figures/fill_rate.png)

$\lambda(\delta)=Ae^{-k\delta}$ would be a straight line. The data shows a wall at the best price, steps at each tick, and a tail that decreases more slowly. The fitted $k$ depends on the range used: 0.76 (1 to 5 bp), 0.54 (1 to 10), 0.36 (3 to 15), on the five days together. It is not a constant of nature.

It also moves in time. Fitted hour by hour, the ratio of $k$ to its value one hour earlier lies between 0.67 and 1.58 in 80% of the cases. The stress tests found that 10% of the CE is lost when $k$ is wrong by a factor outside 0.72 to 1.50 (AS) or 0.65 to 1.65 (optimal). **An estimate one hour old is often at the edge of what the strategy tolerates**, and $k$ is the parameter that matters most. Part of this variation is estimation noise, which is not separated here.

## Finding 2: fills are informed

**Measure.** The markout: how far the mid has moved, in the direction of the market order, some time later. In the model it is zero on average.

- 60 seconds after a market order, the mid has moved **0.80 bp** in its direction. The half spread is 0.72 bp.
- A quote at the best price, filled by every order, therefore gains −0.07 ± 0.09 bp per fill before fees: **the adverse move takes the whole half spread**. At 10 seconds: −0.09 ± 0.06.
- **Large orders are much more informed.** Weighted by the size of the orders, the move after 60 seconds is 2.56 bp instead of 0.80. The equal weights above suit a small quote of fixed size. A market maker who takes a share of the volume faces the larger number.
- With a maker fee of 2 bp (base rate for regular users given in the [Binance FAQ](https://www.binance.com/support/faq/360033544231); large market makers pay less or receive a rebate), the result is about −2.1 bp per fill.
- Quoting further away does not show a gain either: the estimates are negative at every distance from 1 to 5 bp, but beyond 1 bp the intervals include zero, so nothing can be said with confidence.

![Gain per fill](figures/edge_per_fill.png)

The intervals group fills by hour, because fills close in time are not independent. Part of the move is mechanical: an order that empties the best price moves the mid by itself.

## Finding 3: the real regime is hostile to the 2008 formula

The number $k\sigma/\sqrt A$ measures how far the price moves between two orders, in units of the distance over which clients disappear. It is 0.25 in the paper and **3.12** here: about 12 times riskier per client.

| $\gamma$ (per bp) | Unwinding time | Optimal skew per unit | 2008 skew, one hour left | Ratio |
|---|---|---|---|---|
| 0.001 | 212 s | 0.25 bp | 4.3 bp | 17 |
| 0.01 | 67 s | 0.81 bp | 43 bp | 53 |
| 0.1 | 22 s | 2.65 bp | 432 bp | 163 |

$\gamma$ is not observed, so three values are shown. For all of them, using the 2008 formula with a horizon of one hour would oversize the skew by an order of magnitude or more.

## Limits

- Being "reached" is not being filled: the queue at the best price is ignored. A real order there is filled less often, and more often when the price is about to go through it. The measured gain is therefore optimistic.
- One symbol, five days, one venue, one market type. No claim about other markets.
- The mean of five daily fits (table) and the fit of the pooled curve (finding 1) give slightly different $A$ and $k$.
