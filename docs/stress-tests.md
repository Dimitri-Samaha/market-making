# Result 3: breaking the assumptions one by one

[Documentation index](README.md) | [Project README](../README.md) | Protocol: [protocol.md](protocol.md) | Notebook: [05](../notebooks/05_stress_tests.ipynb)

`AS` and `optimal` keep believing in the base model. `aware` knows the true world: the gap to it is the price of being wrong. All rules have a hard inventory limit of 10. T1, T2 and T3 are defined in the [protocol](protocol.md).

| Broken assumption | Does it hurt? | Threshold |
|---|---|---|
| Volatility wrong | optimal: hardly. AS: yes, if overestimated | AS loses 10% when $\hat\sigma/\sigma>1.38$; optimal still keeps 96% at a factor of 4 |
| $k$ wrong | **yes, both** | 10% lost outside 0.65 to 1.65 (optimal), 0.72 to 1.50 (AS) |
| $A$ wrong | no | less than 1% lost for factors from 0.25 to 4 |
| Fee ignored | yes | 10% lost at a fee of 0.21 (AS) or 0.25 (optimal), nothing left at 0.65 |
| Jumps, same total variance | no | less than 1% lost by AS and optimal, even if all the variance is jumps |
| Informed traders | **yes, and knowing about them does not repair it** | see section 4 |

## 1. Wrong parameters

**Intuition.** $\sigma$ sets the price of risk, $k$ the price of a client. The second drives the revenue, so an error on $k$ is paid on every trade.

![Misestimated parameters](figures/misestimation.png)

- **$k$ is the parameter to estimate well.** If it is underestimated by half, the CE falls from 64.35 to 48.39: the quotes are too wide and clients disappear.
- **The optimum forgives errors on $\sigma$ and $A$**, because its skew depends on $\sigma$ in a linear way and on $A$ through a square root. The AS skew grows with $\sigma^2$.
- **AS does better with a volatility that is too low**: 64.03 with $\hat\sigma=\sigma/2$ against 61.67 with the truth. Two errors cancel out, since the formula skews too much. A backtest that tunes $\sigma$ to maximise the score would find this value and hide the real problem.
- $A$ does not appear in the AS formulas, so its line is flat by construction.

## 2. Fees

**Mathematics.** With a fee $f$ per fill, quoting $\delta$ earns $\delta-f$. Writing $\delta'=\delta-f$, the intensity becomes $Ae^{-kf}e^{-k\delta'}$: the same problem with a smaller $A$. So **the exact answer to a fee is to add it to both quotes**, plus a small effect through $A$. A test checks this identity.

![Fees](figures/fees.png)

A strategy that ignores the fee has nothing left at $f\approx0.65$, slightly below its average half spread (0.745). The aware one keeps a positive CE at $f=1$ (13.87), with far fewer trades. Above a fee of 0.23 the naive rule beats AS, and above 0.30 it beats optimal (T2). It is not smarter: it trades less (86 fills in the base world against 98 and 104), so it pays the forgotten fee less often.

## 3. Jumps

**Intuition.** For a small inventory that turns over quickly, ten small moves or one big move with the same variance cost nearly the same. A jump hurts if $\gamma\,|q|\,\times$ (size of the jump) is of order 1.

**Result.** Total variance fixed at $\sigma^2=4$. Even with all the variance in a single jump per period on average, AS goes from 61.67 to 61.60 and the optimum from 64.35 to 64.05. **Jumps that nobody anticipates are only variance.** This would change for a more risk averse agent or for larger inventories. What makes a jump dangerous is the next section: someone who knew.

## 4. Adverse selection

**Intuition.** A client who knows that good news is coming buys from you just before. You sold at 100.75 something worth 101.50. You lose exactly when you are filled.

**Model.** News arrives at some rate and moves the mid by $\mathcal N(0,1)$. Just before, with some probability, an informed trader takes the quote that the jump will make profitable. **The price process does not depend on the presence of informed traders**, so comparing worlds with and without them isolates information from volatility. The strategies know the true total volatility.

![Adverse selection](figures/adverse_selection.png)

Decomposition of the CE of the optimal rule:

| News events | Lost to price risk | Lost to information, unavoidable | Lost by ignoring who is informed | Left |
|---|---|---|---|---|
| 0 | 0 | 0 | 0 | 64.35 |
| 10 | 2.16 | 3.26 | 0.13 | 58.80 |
| 40 | 5.68 | 11.08 | 1.73 | 45.87 |
| 160 | 13.07 | 26.95 | 19.80 | 4.52 |

- **Most of the damage cannot be avoided by better quotes.** At 40 news events, about 16% of the fills are informed. Even the `aware` agent, who knows how often news comes and how often it is preceded by an informed trader (but not when), loses 11 to information. This knowledge recovers only 1.7, by quoting a half spread of 0.88 instead of 0.73 when flat.
- Ignoring informed traders becomes costly when news is very frequent. The optimal rule loses 10% to `aware` (T1) at 62 events.
- **AS collapses when it is told the true volatility**: at 40 events it keeps 22.64, against 41.20 with the old, wrong, volatility. This is the failure of [approximation.md](approximation.md) again: the total volatility goes from 2 to 6.6, and its skew grows with the square. AS loses 10% (T1) at 4.6 events.
- The optimal rule shows the opposite: it needs the right volatility (45.87 against 12.92).
- The naive rule reaches a CE of zero (T3) at 40 events.

## Limits

- One assumption is broken at a time. Real markets break them together, and the losses need not add up.
- The jumps have one size (standard deviation 1, about 1.3 half spreads). Jumps smaller than the half spread would not trigger informed trades.
- The informed trader takes one unit. A larger size would hurt more.
