"""Quant trading simulator: synthetic data, strategies, backtester, metrics.
Simulation only - no broker connection, no real orders, no real money."""
from .data import Bar, generate_bars, closes
from .strategies import STRATEGIES, ma_crossover, rsi_mean_reversion, price_mean_reversion
from .backtester import run_backtest
__all__ = ["Bar","generate_bars","closes","STRATEGIES","ma_crossover",
           "rsi_mean_reversion","price_mean_reversion","run_backtest"]
