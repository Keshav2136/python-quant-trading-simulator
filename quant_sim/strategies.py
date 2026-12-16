"""Strategies return a target position per bar: 1 = long, 0 = flat.
Signal at bar t uses data up to t only; the backtester executes at t+1,
so there is no lookahead."""
from __future__ import annotations

def sma(values, window):
    out, total = [], 0.0
    for i, v in enumerate(values):
        total += v
        if i >= window: total -= values[i-window]
        out.append(total/window if i >= window-1 else None)
    return out

def rsi(values, window=14):
    out = [None]*len(values)
    if len(values) <= window: return out
    gains = losses = 0.0
    for i in range(1, window+1):
        d = values[i]-values[i-1]
        gains += max(d,0); losses += max(-d,0)
    gains/=window; losses/=window
    out[window] = 100.0 if losses==0 else 100-100/(1+gains/losses)
    for i in range(window+1, len(values)):
        d = values[i]-values[i-1]
        gains = (gains*(window-1)+max(d,0))/window
        losses = (losses*(window-1)+max(-d,0))/window
        out[i] = 100.0 if losses==0 else 100-100/(1+gains/losses)
    return out

def ma_crossover(prices, fast=10, slow=30):
    if fast >= slow: raise ValueError("fast window must be < slow window")
    f, s = sma(prices,fast), sma(prices,slow)
    return [1 if (f[i] is not None and s[i] is not None and f[i] > s[i]) else 0
            for i in range(len(prices))]

def rsi_mean_reversion(prices, window=14, oversold=30, overbought=55):
    """Buy when RSI dips under oversold, hold until it recovers past overbought."""
    r, pos, out = rsi(prices,window), 0, []
    for v in r:
        if v is not None:
            if pos==0 and v < oversold: pos=1
            elif pos==1 and v > overbought: pos=0
        out.append(pos)
    return out

def price_mean_reversion(prices, window=20, entry_z=-1.5, exit_z=0.0):
    """Buy when price is entry_z std-devs below its moving average."""
    import statistics
    pos, out = 0, []
    for i in range(len(prices)):
        if i+1 >= window:
            w = prices[i-window+1:i+1]
            mu, sd = statistics.fmean(w), statistics.pstdev(w)
            z = (prices[i]-mu)/sd if sd else 0.0
            if pos==0 and z < entry_z: pos=1
            elif pos==1 and z > exit_z: pos=0
        out.append(pos)
    return out

def buy_and_hold(prices): return [1]*len(prices)

STRATEGIES = {
    "ma-crossover": ma_crossover,
    "rsi-mean-reversion": rsi_mean_reversion,
    "price-mean-reversion": price_mean_reversion,
    "buy-and-hold": buy_and_hold,
}
