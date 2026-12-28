# Tools: the Python libraries and why these

[Documentation index](README.md) | [Project README](../README.md) | [pyproject.toml](../pyproject.toml)

| Library | What it does | Why here | Where |
|---|---|---|---|
| NumPy | Arrays and operations on whole arrays in compiled code | One time step is applied to 100,000 paths at once. A Python loop over paths would be far slower | everywhere |
| `numpy.random.Generator` | Random numbers from an explicit seed | Same seed, same results. Two strategies with the same seed see the same market | [simulate.py](../src/marketmaking/simulate.py) |
| SciPy | Scientific functions | Normal distribution function in logarithm (`log_ndtr`), accurate far in the tail, for the jumps. Matrix exponential (`expm`), for the independent check of the optimum | [evaluate.py](../src/marketmaking/evaluate.py), [theory.py](../src/marketmaking/theory.py) |
| pandas | Labelled tables | Result tables, and reading the market data files | [experiments.py](../src/marketmaking/experiments.py), [marketdata.py](../src/marketmaking/marketdata.py) |
| Matplotlib | Figures | Static figures that display on GitHub | [plotting.py](../src/marketmaking/plotting.py) |
| pytest | Runs the tests | Each test is a plain function with `assert` | [tests/](../tests) |
| Jupyter | Notebooks | Text, code and results in one document | [notebooks/](../notebooks) |

From the standard library: `dataclasses` (small immutable objects for the market and the grid, so that a world cannot be changed by accident) and `concurrent.futures` (independent worlds computed in parallel processes).

## One design choice: a strategy is a table

Every strategy is stored as two arrays: the distance of the bid and of the ask to the mid, for each time step and each inventory. The simulator and the recursion only read the table and do not know which strategy it is. So all strategies are treated in the same way, and a new one needs no change elsewhere.

## Not used

Numba or C++ would speed up the simulator. It was not needed: the main table takes about 3 seconds. No reinforcement learning either: the optimum is known here, so there is nothing to learn that the recursion does not already give.
