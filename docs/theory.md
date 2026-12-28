# Theory: the Avellaneda-Stoikov model and its exact solution

[Documentation index](README.md) | [Project README](../README.md) | Code: [strategies.py](../src/marketmaking/strategies.py), [theory.py](../src/marketmaking/theory.py) | Tests: [test_strategies.py](../tests/test_strategies.py) | Notebook: [01](../notebooks/01_model_and_quotes.ipynb)

## Why we need it

The project asks how to move quotes when inventory builds up. A rule of thumb would say "lower both prices when you are long", but not by how much. A model gives the amount, says what it depends on, and, because it can be solved exactly, tells us how good any other rule is.

## Intuition

A market maker shows a price to buy (bid) and a price to sell (ask) around the **mid** $S$. Selling 0.75 above the mid and buying 0.75 below earns 1.50 per round trip. But orders do not alternate nicely: after several buys in a row, the market maker holds stock and is exposed to the price. Two levers exist:

- the **spread**: wider earns more per trade, and trades less often;
- the **skew**: when long, lower both quotes. The ask becomes attractive and the bid does not, so inventory goes back to zero.

The price around which the quotes are centred is the **reservation price**: the price at which the agent does not care whether it holds one more unit.

**Example** with the parameters of the paper ($\gamma=0.1$, $\sigma=2$, $k=1.5$, time left 1). Flat, the quotes are 99.15 and 100.85 around a mid of 100. With 2 units, the reservation price drops to $100-2\times0.1\times2^2=99.20$ and the quotes to 98.35 and 100.05.

## The model

- Mid: $dS_t=\sigma\,dW_t$ (arithmetic Brownian motion, no drift).
- The agent posts $S_t-\delta^b$ and $S_t+\delta^a$, for one unit each. Buy and sell orders reach a quote at distance $\delta$ as Poisson processes of intensity $\lambda(\delta)=A e^{-k\delta}$, independent of $W$.
- Cash $X$ and inventory $q$ change at each fill. At time $T$ the inventory is valued at the mid.
- Objective: maximise $\mathbb E\left[-e^{-\gamma(X_T+q_TS_T)}\right]$, where $\gamma$ is the risk aversion.

Each line hides an assumption that can fail: no jumps, fills that carry no information about the future price, no fee, known parameters, no cost to liquidate at $T$. The [stress tests](stress-tests.md) break the first four.

## Derivation

**Step 1, remove cash and price.** With exponential utility, wealth only multiplies the utility, so we look for the value function as
$$u(t,x,q,S)=-\exp\big(-\gamma\,(x+qS+\theta(t,q))\big).$$
$\theta(t,q)$ is the value, in money, of being at the table with inventory $q$ and time $T-t$ left. The Hamilton-Jacobi-Bellman (HJB) equation says that, under the best quotes, the expected change of $u$ is zero. Substituting:
$$\partial_t\theta-\tfrac12\gamma\sigma^2q^2+\sup_{\delta^b}\tfrac{A e^{-k\delta^b}}{\gamma}\Big(1-e^{-\gamma(\delta^b+\theta(t,q+1)-\theta(t,q))}\Big)+\sup_{\delta^a}\tfrac{A e^{-k\delta^a}}{\gamma}\Big(1-e^{-\gamma(\delta^a+\theta(t,q-1)-\theta(t,q))}\Big)=0,$$
with $\theta(T,q)=0$. The second term is the cost of holding risk. The last two are the gains from trading.

**Step 2, best quotes given $\theta$.** Let $z=\theta(t,q)-\theta(t,q+1)$, the loss of value caused by one more unit. We maximise $e^{-k\delta}(1-e^{-\gamma(\delta-z)})$. Setting the derivative to zero gives $e^{-\gamma(\delta-z)}=\frac{k}{k+\gamma}$, so
$$\boxed{\delta^{b}=\theta(t,q)-\theta(t,q+1)+\tfrac1\gamma\log\!\big(1+\tfrac\gamma k\big)},\qquad \delta^{a}=\theta(t,q)-\theta(t,q-1)+\tfrac1\gamma\log\!\big(1+\tfrac\gamma k\big).$$
The derivative is positive before this point and negative after it, so it is the maximum. The last term is a margin: when $\gamma\to0$ it tends to $1/k$, the distance that maximises $\delta e^{-k\delta}$, as for a monopolist facing an exponential demand.

Up to here **everything is exact**. The only unknown is $\theta$.

## Two ways to get $\theta$

### Exact: a change of variable makes the problem linear

This is the result of Guéant, Lehalle and Fernandez-Tapia (2013). Put the best quotes back in the HJB equation. Each supremum equals $\frac{\eta}{k}e^{k(\theta(t,q\pm1)-\theta(t,q))}$, with $\eta=A\,(1+\frac\gamma k)^{-(1+\frac k\gamma)}$. Now set $v=e^{k\theta}$. The equation becomes
$$\partial_t v(t,q)=\alpha q^2\,v(t,q)-\eta\,\big(v(t,q+1)+v(t,q-1)\big),\qquad \alpha=\tfrac{k\gamma\sigma^2}{2},\quad v(T,q)=1.$$
With inventory limited to $|q|\le Q$, this is a finite linear system, solved by a matrix exponential. The project solves the problem by dynamic programming and checks the result against this matrix exponential.

### Approximate: the 2008 formulas

Avellaneda and Stoikov expand $\theta$ in powers of $q$ and replace the order arrival terms by a first order approximation. The dependence of the *gains from trading* on inventory disappears, and what is left is $\theta(t,q)\approx-\frac12\gamma\sigma^2(T-t)q^2$ plus a term that does not depend on $q$. The boxed formula then gives
$$r=S-q\,\gamma\sigma^2(T-t),\qquad \delta^a+\delta^b=\gamma\sigma^2(T-t)+\tfrac2\gamma\log\!\big(1+\tfrac\gamma k\big).$$

This $\theta$ is exactly that of an agent who **never trades again** and carries $q$ until $T$. In other words, the formula sizes the skew as if the inventory could not be unloaded later. A real market maker unloads it all the time.

## When do the two agree? The unwinding time

Far from $T$, the exact skew stops growing. If $q$ is treated as continuous, the leading eigenvector of the linear system is $v\propto e^{-\frac12\sqrt{\alpha/\eta}\,q^2}$, which gives a constant skew per unit of inventory
$$c=\sqrt{\frac{\gamma\sigma^2}{2kA}\Big(1+\frac\gamma k\Big)^{1+k/\gamma}},\qquad \delta^{b}\approx\tfrac1\gamma\log\!\big(1+\tfrac\gamma k\big)+\tfrac{2q+1}{2}\,c .$$
This is the `stationary` rule. The 2008 formula uses $\gamma\sigma^2(T-t)$ in place of $c$. They are equal when the time left is
$$\tau=\frac{c}{\gamma\sigma^2}.$$
**The optimal agent skews as if each unit were held for a time $\tau$, the 2008 formula as if it were held until $T$.** With the parameters of the paper $\tau=0.13$ while $T=1$: at the start, the 2008 skew is 7.7 times too large. What this costs is measured in [approximation.md](approximation.md).

## What is exact and what is not

| Statement | Status |
|---|---|
| Best quotes as a function of $\theta$ (boxed formula) | exact in the model |
| $\theta$ from the linear system | exact in the model, with an inventory limit |
| Reservation price $S-q\gamma\sigma^2(T-t)$ | exact for an agent who holds $q$ until $T$ without trading, approximate for a market maker |
| Total spread independent of $q$ | consequence of the approximation; the exact spread depends on $q$ |
| Formulas independent of $A$ | consequence of the approximation; the exact skew falls when $A$ grows |
| `stationary` rule | approximate, good far from $T$ and for moderate $q$ |
| $\lambda(\delta)=Ae^{-k\delta}$, Brownian mid, uninformed fills | modelling assumptions, not results |

One more oddity to know: with a large inventory the formulas can put the ask *below* the mid. In the model this is allowed, and the intensity simply exceeds $A$.

## References

- M. Avellaneda and S. Stoikov, *High-frequency trading in a limit order book*, Quantitative Finance 8(3), 2008. [PDF](https://people.orie.cornell.edu/sfs33/LimitOrderBook.pdf)
- O. Guéant, C.-A. Lehalle and J. Fernandez-Tapia, *Dealing with the inventory risk: a solution to the market making problem*, Mathematics and Financial Economics 7(4), 2013. [arXiv:1105.3115](https://arxiv.org/abs/1105.3115)
