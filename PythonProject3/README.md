
# ARKHANOS_ONE (from scratch, all-in-one)

This bundle is a precise, self-contained trading system scaffold:
- ✅ DRY_RUN engine (safe default)
- ✅ Binance Futures TESTNET async (websocket klines + market orders)
- ✅ Strategy ensemble: ML-lite + trend + mean-revert + breakout, with regime detection
- ✅ Risk manager (position sizing by risk %, leverage, drawdown kill-switch)
- ✅ Portfolio tracking (realized/unrealized PnL with fees)
- ✅ Backtester using the same feature pipeline as live
- ✅ Simple "trainer" that refreshes a lightweight JSON model (no external data needed)
- ✅ Logging via loguru
- ✅ Dockerfile + clear config

> LIVE trading is **intentionally not wired by default**. Validate on TESTNET thoroughly before any live usage.

## Quick Start (DRY_RUN)
```bash
pip install -r requirements.txt
python runner.py
```

## Testnet
```bash
cp config.py config.py
# Edit config.py -> set DRY_RUN=False, TESTNET=True
export BINANCE_API_KEY=YOUR_KEY
export BINANCE_API_SECRET=YOUR_SECRET
python runner_testnet.py
```

## Backtest (CSV with: timestamp,open,high,low,close,volume)
```bash
python backtester.py --csv data.csv --symbol BTCUSDT
```

## Retrain demo model (lightweight JSON, safe and portable)
```bash
python train_model.py
```

## Docker
```bash
docker build -t arkhanos_one .
docker run --rm -it arkhanos_one
```
