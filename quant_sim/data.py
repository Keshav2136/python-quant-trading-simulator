"""Synthetic market data: geometric Brownian motion with regime shifts."""
from __future__ import annotations
import math, random
from dataclasses import dataclass
from datetime import date, timedelta

@dataclass(frozen=True)
class Bar:
    day: date; open: float; high: float; low: float; close: float; volume: int

def generate_bars(days=750, start_price=100.0, seed=42, start=date(2023,1,2)):
    """Daily OHLCV bars. Drift/volatility switch regimes every ~120 days,
    so trend and mean-reversion strategies each get periods that suit them.
    Weekends skipped. This is invented data, not a real security."""
    if days < 10: raise ValueError("days must be >= 10")
    if start_price <= 0: raise ValueError("start_price must be positive")
    rng = random.Random(seed)
    regimes = [(0.0009,0.012),(-0.0006,0.020),(0.0001,0.008),(0.0012,0.016),(-0.0002,0.011)]
    bars, price, day = [], float(start_price), start
    for i in range(days):
        while day.weekday() >= 5: day += timedelta(days=1)
        drift, vol = regimes[(i//120) % len(regimes)]
        # mean-reverting wobble around a slow trend keeps RSI interesting
        shock = rng.gauss(drift, vol)
        open_ = price
        close = max(0.01, open_ * math.exp(shock))
        high = max(open_, close) * (1 + abs(rng.gauss(0, vol/2)))
        low = min(open_, close) * (1 - abs(rng.gauss(0, vol/2)))
        volume = int(500_000 * (1 + abs(shock)*40) * rng.uniform(0.6, 1.6))
        bars.append(Bar(day, round(open_,4), round(high,4), round(low,4), round(close,4), volume))
        price, day = close, day + timedelta(days=1)
    return bars

def closes(bars): return [b.close for b in bars]
