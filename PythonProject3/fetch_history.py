import pandas as pd
from binance.client import Client
import time

# ===== CONFIG =====
API_KEY = "YOUR_BINANCE_API_KEY"
API_SECRET = "YOUR_BINANCE_SECRET_KEY"
SYMBOLS = ["BTCUSDT", "ETHUSDT", "BNBUSDT", "SOLUSDT"]
INTERVAL = Client.KLINE_INTERVAL_15MINUTE
LIMIT = 1000  # max per request
START_DATE = "1 Jan 2024"  # earliest date to fetch

client = Client(API_KEY, API_SECRET, testnet=False)

def fetch_ohlcv(symbol):
    print(f"Fetching {symbol}...")
    klines = client.futures_historical_klines(symbol, INTERVAL, START_DATE)
    df = pd.DataFrame(klines, columns=[
        "timestamp", "open", "high", "low", "close", "volume",
        "close_time", "quote_asset_volume", "trades", "taker_buy_base",
        "taker_buy_quote", "ignore"
    ])
    df["timestamp"] = pd.to_datetime(df["timestamp"], unit="ms")
    df = df[["timestamp", "open", "high", "low", "close", "volume"]]
    df.to_csv(f"history_{symbol}.csv", index=False)
    print(f"Saved {symbol} history → history_{symbol}.csv")

for sym in SYMBOLS:
    fetch_ohlcv(sym)
    time.sleep(1)  # avoid rate limits
