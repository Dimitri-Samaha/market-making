# Scores and confidence intervals

[Documentation index](README.md) | [Project README](../README.md) | Code: [metrics.py](../src/marketmaking/metrics.py) | Tests: [test_simulate.py](../tests/test_simulate.py)

## Certainty equivalent (CE)

**Intuition.** Would you prefer a sure 62, or a random amount with mean 68 and large swings? The certainty equivalent is the sure amount that makes you indifferent. A higher CE is better, and the number is in money.

**Example.** PnL of 60 or 80 with probability 1/2 each, $\gamma=0.1$. The mean is 70. $\mathrm{CE}=-10\log\frac{e^{-6}+e^{-8}}2\approx65.7$: the agent gives up 4.3 to remove the risk.

**Mathematics.** $\mathrm{CE}=-\frac1\gamma\log\mathbb E[e^{-\gamma\,\mathrm{PnL}}]$. For a Gaussian PnL it is exactly mean $-\frac\gamma2$ variance.

**Why here.** It is what the theory maximises. If the theoretical strategy loses on this score, the reason cannot be that the judge was unfair. **Its weakness**: with fat tails it is ruled by the very worst paths. The fixed spread without a limit has a mean of 68.23 and a CE of −5.77, caused by paths with a huge inventory that a simulation almost never shows. This is why other scores are always reported too.

## Expected shortfall at 5%

The average PnL of the 5% worst paths. It reads more easily than the CE and does not depend on $\gamma$. It looks at how bad the bad days are, whereas a quantile only says where they start.

## Standard errors from influence values

**Intuition.** The error of a mean is easy: standard deviation over $\sqrt n$. Other statistics can be brought back to that case by asking how much each path moves the statistic. These contributions are the influence values.

**Mathematics.** If a statistic satisfies $\hat T-T\approx\frac1n\sum_i\psi(x_i)$ with $\mathbb E[\psi]=0$, its standard error is $\mathrm{sd}(\psi)/\sqrt n$. For the mean, $\psi=x-m$. For the standard deviation, $\psi=\frac{(x-m)^2-s^2}{2s}$. For the CE, $\psi=-\frac1\gamma\left(\frac{e^{-\gamma x}}{\mathbb E[e^{-\gamma x}]}-1\right)$, by the delta method.

**Why here.** It is instantaneous on 100,000 paths, where a bootstrap would be slow, and gives the error of a **paired difference** directly: $\mathrm{sd}(\psi_A-\psi_B)/\sqrt n$. A test checks that it agrees with a bootstrap.
