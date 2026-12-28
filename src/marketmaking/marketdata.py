"""Real order flow: does the model describe it, and with which parameters?

Source: public files of Binance USDT-margined futures, https://data.binance.vision
(best bid and ask after each change, and every trade, with millisecond times).
"""

import urllib.request
from pathlib import Path

import numpy as np
import pandas as pd

RAW = Path(__file__).resolve().parents[2] / "data" / "raw"
SYMBOL = "LTCUSDT"
DAYS = [f"2024-01-{d}" for d in range(15, 20)]
URL = "https://data.binance.vision/data/futures/um/daily/{kind}/{symbol}/{name}"


def path(kind: str, day: str, symbol: str = SYMBOL) -> Path:
    return RAW / f"{symbol}-{kind}-{day}.zip"


def download(days=DAYS, symbol: str = SYMBOL) -> None:
    """Download the missing files (about 35 MB per day)."""
    RAW.mkdir(parents=True, exist_ok=True)
    for day in days:
        for kind in ("bookTicker", "trades"):
            target = path(kind, day, symbol)
            if not target.exists():
                url = URL.format(kind=kind, symbol=symbol, name=target.name)
                part = target.with_suffix(".part")
                urllib.request.urlretrieve(url, part)
                part.rename(target)


def load_day(day: str, symbol: str = SYMBOL):
    """Quotes (time in seconds, bid, ask) and trades (time, price, quantity, side) of one day."""
    t0 = pd.Timestamp(day).value // 10**6
    book = pd.read_csv(path("bookTicker", day, symbol),
                       usecols=["best_bid_price", "best_ask_price", "transaction_time"])
    book.columns = ["bid", "ask", "ms"]
    trades = pd.read_csv(path("trades", day, symbol), usecols=["price", "qty", "time", "is_buyer_maker"])
    trades.columns = ["price", "qty", "ms", "seller"]
    if not book.ms.is_monotonic_increasing:
        book = book.sort_values("ms", kind="stable")
    if (book.bid <= 0).any() or (book.ask <= book.bid).any():
        raise ValueError(f"crossed or empty quotes on {day}")
    book = book.assign(t=(book.ms - t0) / 1000, mid=(book.bid + book.ask) / 2)
    trades = trades.assign(t=(trades.ms - t0) / 1000, side=np.where(trades.seller, -1, 1))
    return book, trades


def market_orders(book: pd.DataFrame, trades: pd.DataFrame) -> pd.DataFrame:
    """One row per market order, with its depth in basis points.

    Trades with the same millisecond and side are taken as one order. Its depth is the
    distance from the mid just before it to the worst price it paid: a quote posted
    closer than that would have been reached. `half` is the half spread at that time.
    """
    last = trades.groupby(["ms", "side"], sort=True).agg(
        max=("price", "max"), min=("price", "min"), qty=("qty", "sum")).reset_index()
    worst = np.where(last.side > 0, last["max"], last["min"])
    i = np.searchsorted(book.ms.to_numpy(), last.ms.to_numpy(), side="left") - 1
    ok = i >= 0
    mid = book.mid.to_numpy()[i[ok]]
    side = last.side.to_numpy()[ok]
    half = ((book.ask - book.bid) / 2).to_numpy()[i[ok]] / mid * 1e4
    ms0 = book.ms.iloc[0] - book.t.iloc[0] * 1000
    return pd.DataFrame({"t": (last.ms.to_numpy()[ok] - ms0) / 1000, "side": side, "mid": mid,
                         "depth": side * (worst[ok] - mid) / mid * 1e4,
                         "half": half, "qty": last.qty.to_numpy()[ok]})


def fill_curve(orders: pd.DataFrame, deltas, seconds: float) -> np.ndarray:
    """Market orders per second and per side that reach a quote at distance delta (bp)."""
    depth = np.sort(orders.depth.to_numpy())
    return (depth.size - np.searchsorted(depth, deltas, side="left")) / (2 * seconds)


def fit_exponential(deltas, rates):
    """A and k of rate = A exp(-k delta), by least squares on log(rate)."""
    slope, intercept = np.polyfit(deltas, np.log(rates), 1)
    return float(np.exp(intercept)), float(-slope)


def mid_at(book: pd.DataFrame, times) -> np.ndarray:
    """Last mid at or before each time."""
    i = np.searchsorted(book.t.to_numpy(), times, side="right") - 1
    return book.mid.to_numpy()[np.maximum(i, 0)]


def volatility(book: pd.DataFrame, step: float, start=0.0, end=86400.0) -> float:
    """Volatility of the mid in bp per sqrt(second), sampled every `step` seconds."""
    x = np.log(mid_at(book, np.arange(start, end + step / 2, step))) * 1e4
    return float(np.sqrt((np.diff(x) ** 2).mean() / step))


def markout(book: pd.DataFrame, orders: pd.DataFrame, horizon: float) -> np.ndarray:
    """Move of the mid in the direction of each order after `horizon` seconds, in bp."""
    later = mid_at(book, orders.t.to_numpy() + horizon)
    return orders.side.to_numpy() * (later / orders.mid.to_numpy() - 1) * 1e4
