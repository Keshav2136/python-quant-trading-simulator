#!/usr/bin/env python3
"""CLI: backtest strategies on synthetic data and print a comparison report.

Examples:
  python3 main.py
  python3 main.py --strategy ma-crossover --days 1000 --seed 7
  python3 main.py --all --csv equity.csv --json report.json
"""
import argparse, sys
from quant_sim.data import generate_bars, closes
from quant_sim.strategies import STRATEGIES
from quant_sim.backtester import run_backtest
from quant_sim.report import format_report, export_csv, export_json

def main(argv=None):
    p = argparse.ArgumentParser(description="Quant trading simulator (synthetic data, no real trading)")
    p.add_argument("--strategy", choices=sorted(STRATEGIES), default=None,
                   help="single strategy (default: compare all)")
    p.add_argument("--all", action="store_true", help="compare all strategies + buy-and-hold")
    p.add_argument("--days", type=int, default=750)
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--cash", type=float, default=100_000.0)
    p.add_argument("--cost-bps", type=float, default=5.0)
    p.add_argument("--slippage-bps", type=float, default=2.0)
    p.add_argument("--csv", metavar="PATH", help="export daily equity curves to CSV")
    p.add_argument("--json", metavar="PATH", help="export metrics + trades to JSON")
    args = p.parse_args(argv)

    bars = generate_bars(days=args.days, seed=args.seed)
    prices = closes(bars)
    names = [args.strategy] if args.strategy and not args.all else sorted(STRATEGIES)
    results = {}
    for name in names:
        positions = STRATEGIES[name](prices)
        results[name] = run_backtest(bars, positions, initial_cash=args.cash,
                                     cost_bps=args.cost_bps, slippage_bps=args.slippage_bps)
        print(format_report(name, results[name], bars)); print()
    if len(results) > 1:
        ranked = sorted(results, key=lambda n: results[n]["metrics"]["sharpe"], reverse=True)
        print("ranking by Sharpe: " + " > ".join(ranked))
    if args.csv: export_csv(args.csv, bars, results); print(f"wrote {args.csv}")
    if args.json: export_json(args.json, results); print(f"wrote {args.json}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
