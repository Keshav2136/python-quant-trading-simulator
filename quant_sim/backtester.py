"""Long/flat backtester: signal at close t, executed at open t+1,
with transaction cost + slippage in basis points. Fractional shares."""
from __future__ import annotations
from .metrics import compute_metrics

def run_backtest(bars, positions, initial_cash=100_000.0, cost_bps=5.0, slippage_bps=2.0):
    if len(bars) != len(positions): raise ValueError("bars/positions length mismatch")
    if initial_cash <= 0: raise ValueError("initial_cash must be positive")
    cash, shares, equity, trades = float(initial_cash), 0.0, [], []
    entry_cost = None
    fee = (cost_bps + slippage_bps) / 10_000.0
    for i, bar in enumerate(bars):
        # execute yesterday's signal at today's open
        target = positions[i-1] if i > 0 else 0
        if target == 1 and shares == 0 and cash > 0:
            price = bar.open * (1 + fee)
            shares = cash / price; entry_cost = cash; cash = 0.0
            trades.append({"day": str(bar.day), "side": "BUY", "price": round(price,4),
                           "shares": round(shares,4), "pnl": 0.0})
        elif target == 0 and shares > 0:
            price = bar.open * (1 - fee)
            cash = shares * price
            trades.append({"day": str(bar.day), "side": "SELL", "price": round(price,4),
                           "shares": round(shares,4), "pnl": round(cash-entry_cost,2)})
            shares, entry_cost = 0.0, None
        equity.append(cash + shares * bar.close)
    # close any open position at the final close for honest metrics
    if shares > 0:
        price = bars[-1].close * (1 - fee); cash = shares * price
        trades.append({"day": str(bars[-1].day), "side": "SELL", "price": round(price,4),
                       "shares": round(shares,4), "pnl": round(cash-entry_cost,2)})
        equity[-1] = cash; shares = 0.0
    return {"equity": equity, "trades": trades,
            "metrics": compute_metrics(equity, trades, positions, initial_cash)}
