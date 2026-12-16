# Python Quant Trading Simulator

A backtesting simulator for classic systematic strategies, written in pure
Python (standard library only, no dependencies). It generates synthetic
market data, runs strategies against it, and reports portfolio metrics.

**Simulation only.** There is no broker connection, no live data feed, no
real orders and no real money. The price series is invented, so results say
nothing about how these strategies would do in a real market. This is a
learning project, not investment advice.

## What it does

- **Synthetic data** (`quant_sim/data.py`): daily OHLCV bars from geometric
  Brownian motion with regime shifts (drift and volatility change every
  ~120 days), so trend-following and mean-reversion each get periods that
  suit them. Seeded, so runs are reproducible.
- **Strategies** (`quant_sim/strategies.py`), long/flat target positions:
  - `ma-crossover`: long when the 10-day SMA is above the 30-day SMA.
  - `rsi-mean-reversion`: buy when 14-day RSI drops under 30, sell when it
    recovers past 55.
  - `price-mean-reversion`: buy when price is 1.5 standard deviations
    below its 20-day mean, sell back at the mean.
  - `buy-and-hold`: benchmark.
- **Backtester** (`quant_sim/backtester.py`): signal at close *t* executes
  at open *t+1* (no lookahead), fractional shares, transaction cost and
  slippage in basis points, open positions closed at the final bar.
- **Metrics** (`quant_sim/metrics.py`): total return, CAGR, volatility,
  Sharpe, Sortino, max drawdown, closed trades, win rate, profit factor,
  market exposure.
- **Report** (`quant_sim/report.py`): text summary with an ASCII equity
  sparkline, plus CSV equity-curve and JSON metrics/trades export.

## Run it

```bash
python3 main.py                                  # compare all strategies
python3 main.py --strategy ma-crossover          # one strategy
python3 main.py --days 1000 --seed 7 --cash 50000
python3 main.py --cost-bps 10 --slippage-bps 5   # harsher trading costs
python3 main.py --csv equity.csv --json report.json
python3 -m unittest discover -s tests -v         # tests
```

Requires Python 3.10+. Nothing to install.

## Example output

```text
== ma-crossover ==
period 2023-01-02 .. 2025-11-14  (750 bars)
final equity      101,203.72
total return           1.20%
Sharpe                 0.111
max drawdown         -34.42%
...
ranking by Sharpe: buy-and-hold > ma-crossover > ...
```

(Numbers depend on seed/days; synthetic data, not a real security.)

## Layout

```text
main.py                 CLI
quant_sim/data.py       synthetic OHLCV generator
quant_sim/strategies.py SMA, RSI, three strategies + benchmark
quant_sim/backtester.py long/flat execution with costs
quant_sim/metrics.py    Sharpe, drawdown, win rate, ...
quant_sim/report.py     text report, sparkline, CSV/JSON export
tests/test_quant.py     unit tests
```

## Honest limits

- Invented data with hand-picked regimes; strategies are not validated
  against any real market and past simulated performance means nothing.
- Long/flat only: no shorting, leverage, options, or multiple assets.
- Fills assume the next open with fixed bps cost/slippage; no partial
  fills, liquidity limits, taxes, or corporate actions.
- Parameters (10/30 SMA, RSI 30/55, z -1.5) are textbook defaults, not
  optimised; tuning them on the same synthetic series would overfit.
