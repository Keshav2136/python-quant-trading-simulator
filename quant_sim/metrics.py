"""Portfolio performance metrics from a daily equity curve."""
from __future__ import annotations
import math, statistics
TRADING_DAYS = 252

def daily_returns(equity):
    return [equity[i]/equity[i-1]-1 for i in range(1,len(equity)) if equity[i-1] > 0]

def max_drawdown(equity):
    peak, worst = -math.inf, 0.0
    for v in equity:
        peak = max(peak, v)
        if peak > 0: worst = min(worst, v/peak-1)
    return worst

def compute_metrics(equity, trades, positions, initial_cash):
    rets = daily_returns(equity)
    total = equity[-1]/initial_cash - 1 if equity else 0.0
    years = max(len(equity)/TRADING_DAYS, 1e-9)
    cagr = (equity[-1]/initial_cash) ** (1/years) - 1 if equity and equity[-1] > 0 else 0.0
    vol = statistics.pstdev(rets)*math.sqrt(TRADING_DAYS) if len(rets) > 1 else 0.0
    mean = statistics.fmean(rets) if rets else 0.0
    sd = statistics.pstdev(rets) if len(rets) > 1 else 0.0
    sharpe = mean/sd*math.sqrt(TRADING_DAYS) if sd else 0.0
    downside = [min(r,0) for r in rets]
    dsd = math.sqrt(statistics.fmean([d*d for d in downside])) if downside else 0.0
    sortino = mean/dsd*math.sqrt(TRADING_DAYS) if dsd else 0.0
    closed = [t for t in trades if t["side"] == "SELL"]
    wins = [t for t in closed if t["pnl"] > 0]
    gross_win = sum(t["pnl"] for t in wins)
    gross_loss = -sum(t["pnl"] for t in closed if t["pnl"] < 0)
    return {
        "final_equity": round(equity[-1],2) if equity else initial_cash,
        "total_return_pct": round(total*100,2),
        "cagr_pct": round(cagr*100,2),
        "volatility_pct": round(vol*100,2),
        "sharpe": round(sharpe,3),
        "sortino": round(sortino,3),
        "max_drawdown_pct": round(max_drawdown(equity)*100,2),
        "trades": len(closed),
        "win_rate_pct": round(100*len(wins)/len(closed),1) if closed else 0.0,
        "profit_factor": round(gross_win/gross_loss,3) if gross_loss else (float("inf") if gross_win else 0.0),
        "exposure_pct": round(100*sum(positions)/len(positions),1) if positions else 0.0,
    }
