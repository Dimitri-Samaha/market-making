"""python -m marketmaking: the main table of the project, computed exactly in a few seconds."""

from .experiments import BASE, FREE, base_strategies, unwinding_time, values

if __name__ == "__main__":
    print("PnL from zero inventory, parameters of Avellaneda and Stoikov (2008), risk aversion 0.1")
    print(values(base_strategies(), BASE, FREE).round(2).to_string())
    print(f"unwinding time: {unwinding_time():.3f} (horizon: {FREE.T:g})")
