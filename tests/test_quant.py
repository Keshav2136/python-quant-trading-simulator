import math, os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from quant_sim.data import generate_bars, closes, Bar
from quant_sim.strategies import sma, rsi, ma_crossover, rsi_mean_reversion, price_mean_reversion, STRATEGIES
from quant_sim.backtester import run_backtest
from quant_sim.metrics import max_drawdown, compute_metrics
from quant_sim.report import sparkline, format_report
from datetime import date, timedelta

def flat_bars(prices):
    return [Bar(date(2024,1,1)+timedelta(days=i), p, p, p, p, 1000) for i,p in enumerate(prices)]

class DataTest(unittest.TestCase):
    def test_deterministic_and_valid_ohlc(self):
        a, b = generate_bars(200, seed=1), generate_bars(200, seed=1)
        self.assertEqual(a, b)
        for bar in a:
            self.assertLessEqual(bar.low, min(bar.open, bar.close))
            self.assertGreaterEqual(bar.high, max(bar.open, bar.close))
            self.assertLess(bar.day.weekday(), 5)
    def test_seed_changes_data(self):
        self.assertNotEqual(generate_bars(50, seed=1), generate_bars(50, seed=2))

class StrategyTest(unittest.TestCase):
    def test_sma_and_rsi(self):
        self.assertEqual(sma([1,2,3,4],2), [None,1.5,2.5,3.5])
        up = rsi(list(range(1,40)))
        self.assertEqual(up[-1], 100.0)
    def test_ma_crossover_trend(self):
        pos = ma_crossover([float(i) for i in range(1,60)], fast=5, slow=20)
        self.assertEqual(pos[-1], 1); self.assertEqual(pos[0], 0)
        with self.assertRaises(ValueError): ma_crossover([1,2], fast=30, slow=10)
    def test_mean_reversion_buys_dip(self):
        prices = [100.0]*30 + [80.0] + [100.0]*10
        self.assertIn(1, rsi_mean_reversion(prices))
        self.assertIn(1, price_mean_reversion(prices))
    def test_no_lookahead_prefix_stable(self):
        prices = closes(generate_bars(300, seed=3))
        for fn in STRATEGIES.values():
            full, prefix = fn(prices), fn(prices[:200])
            self.assertEqual(full[:200], prefix)

class BacktestTest(unittest.TestCase):
    def test_buy_and_hold_matches_price_move(self):
        bars = flat_bars([100.0, 110.0, 121.0])
        r = run_backtest(bars, [1,1,1], initial_cash=1000, cost_bps=0, slippage_bps=0)
        # signal day0 executes day1 open=110, final close 121 -> +10%
        self.assertAlmostEqual(r["metrics"]["final_equity"], 1100.0, places=2)
        self.assertEqual(r["metrics"]["trades"], 1)
    def test_costs_reduce_equity(self):
        bars = flat_bars([100.0]*10)
        free = run_backtest(bars,[1]*10,1000,0,0)["metrics"]["final_equity"]
        costly = run_backtest(bars,[1]*10,1000,50,50)["metrics"]["final_equity"]
        self.assertLess(costly, free)
    def test_flat_strategy_keeps_cash(self):
        r = run_backtest(flat_bars([100.0,50.0,200.0]), [0,0,0], 5000)
        self.assertEqual(r["metrics"]["final_equity"], 5000)
        self.assertEqual(r["metrics"]["max_drawdown_pct"], 0.0)
    def test_metrics_drawdown_and_sharpe(self):
        self.assertAlmostEqual(max_drawdown([100,120,60,90]), -0.5)
        m = compute_metrics([100,101,102,103], [], [1,1,1,1], 100)
        self.assertGreater(m["sharpe"], 0); self.assertEqual(m["exposure_pct"], 100.0)
    def test_full_run_all_strategies(self):
        bars = generate_bars(750, seed=42); prices = closes(bars)
        for name, fn in STRATEGIES.items():
            r = run_backtest(bars, fn(prices))
            self.assertEqual(len(r["equity"]), 750)
            self.assertTrue(math.isfinite(r["metrics"]["sharpe"]), name)
            self.assertIn(name, format_report(name, r, bars))
    def test_sparkline(self):
        self.assertLessEqual(len(sparkline(list(range(1000)))), 64)
        self.assertTrue(sparkline([5,5,5]))

if __name__ == "__main__":
    unittest.main()
