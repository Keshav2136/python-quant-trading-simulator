"""Text report + ASCII equity sparkline + CSV/JSON export."""
from __future__ import annotations
import csv, json

def sparkline(equity, width=64):
    if not equity: return ""
    step = max(1, len(equity)//width)
    pts = equity[::step][:width]
    lo, hi = min(pts), max(pts)
    blocks = "▁▂▃▄▅▆▇█"
    if hi == lo: return blocks[0]*len(pts)
    return "".join(blocks[min(7, int((p-lo)/(hi-lo)*8))] for p in pts)

def format_report(name, result, bars):
    m = result["metrics"]
    lines = [f"== {name} ==",
             f"period {bars[0].day} .. {bars[-1].day}  ({len(bars)} bars)",
             f"final equity   {m['final_equity']:>12,.2f}",
             f"total return   {m['total_return_pct']:>11.2f}%",
             f"CAGR           {m['cagr_pct']:>11.2f}%",
             f"volatility     {m['volatility_pct']:>11.2f}%",
             f"Sharpe         {m['sharpe']:>12.3f}",
             f"Sortino        {m['sortino']:>12.3f}",
             f"max drawdown   {m['max_drawdown_pct']:>11.2f}%",
             f"closed trades  {m['trades']:>12d}",
             f"win rate       {m['win_rate_pct']:>11.1f}%",
             f"profit factor  {m['profit_factor']:>12}",
             f"exposure       {m['exposure_pct']:>11.1f}%",
             f"equity curve   {sparkline(result['equity'])}"]
    return "\n".join(lines)

def export_csv(path, bars, results):
    names = list(results)
    with open(path, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["day","close"] + [f"equity_{n}" for n in names])
        for i, bar in enumerate(bars):
            w.writerow([bar.day, bar.close] + [round(results[n]["equity"][i],2) for n in names])

def export_json(path, results):
    payload = {n: {"metrics": r["metrics"], "trades": r["trades"]} for n, r in results.items()}
    with open(path, "w") as fh: json.dump(payload, fh, indent=2, default=str)
