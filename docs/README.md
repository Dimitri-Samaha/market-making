# Documentation index

[Project README](../README.md)

Each page gives the intuition, an example, the mathematics, and the reason why the tool is used here.

**In 10 minutes**: the [project README](../README.md), then [approximation.md](approximation.md) and [real-data.md](real-data.md).

| Page | Question it answers | Notebook |
|---|---|---|
| [theory.md](theory.md) | What does the model say, and what is exact in it? | [01](../notebooks/01_model_and_quotes.ipynb) |
| [exact-evaluation.md](exact-evaluation.md) | How can a strategy be scored without simulation? | [02](../notebooks/02_simulator_checks.ipynb) |
| [simulator.md](simulator.md) | How does the simulator work, and why trust it? | [02](../notebooks/02_simulator_checks.ipynb) |
| [metrics.md](metrics.md) | What are the scores, and how precise are they? | [03](../notebooks/03_comparison.ipynb) |
| [protocol.md](protocol.md) | What was fixed before running the comparisons? | |
| [comparison.md](comparison.md) | Result 1: does controlling inventory pay? | [03](../notebooks/03_comparison.ipynb) |
| [approximation.md](approximation.md) | Result 2: when does the 2008 formula itself fail? | [04](../notebooks/04_approximation.ipynb) |
| [stress-tests.md](stress-tests.md) | Result 3: which assumptions matter? | [05](../notebooks/05_stress_tests.ipynb) |
| [real-data.md](real-data.md) | Result 4: do they hold on real order flow? | [06](../notebooks/06_real_data.ipynb) |
| [tools.md](tools.md) | Which libraries, and why? | |
| [decisions.md](decisions.md) | Which choices were made after seeing results? | |

## Notation

| Symbol | Meaning |
|---|---|
| $S$, $\sigma$ | mid price and its volatility |
| $q$ | inventory (positive: long) |
| $\delta^b,\delta^a$ | distance of the bid and of the ask to the mid |
| $\lambda(\delta)=Ae^{-k\delta}$ | rate of market orders that reach a quote at distance $\delta$ |
| $\gamma$ | risk aversion |
| $T$, $\tau$ | horizon, unwinding time |
| $c$ | optimal skew per unit of inventory, far from the end |
| CE | certainty equivalent, the main score |
