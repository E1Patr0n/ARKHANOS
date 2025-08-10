# data_fetcher.py
import requests
import time

BASE_URL = "https://testnet.binancefuture.com/fapi/v1/klines"


def fetch_klines(symbol, interval="1m", limit=500):
    """
    Fetches historical candlestick data for a given symbol and interval.
    Returns a list of dicts with OHLCV data.
    """
    url = f"{BASE_URL}?symbol={symbol}&interval={interval}&limit={limit}"
    resp = requests.get(url)
    data = resp.json()

    candles = []
    for c in data:
        candles.append({
            "open_time": c[0],
            "open": float(c[1]),
            "high": float(c[2]),
            "low": float(c[3]),
            "close": float(c[4]),
            "volume": float(c[5]),
            "close_time": c[6],
            "quote_asset_volume": float(c[7]),
            "number_of_trades": int(c[8]),
            "taker_buy_base_asset_volume": float(c[9]),
            "taker_buy_quote_asset_volume": float(c[10]),
        })
        time.sleep(0.05)  # avoid rate limit
    return candles
