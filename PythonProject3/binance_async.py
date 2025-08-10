# binance_async.py
import asyncio
from datetime import datetime
from binance import AsyncClient, BinanceSocketManager

class BinanceFutures:
    def __init__(self, api_key, api_secret, testnet=False):
        self.api_key = api_key
        self.api_secret = api_secret
        self.testnet = testnet
        self.client = None
        self.bsm = None

    async def __aenter__(self):
        self.client = await AsyncClient.create(
            self.api_key,
            self.api_secret,
            testnet=self.testnet
        )
        self.bsm = BinanceSocketManager(self.client)
        return self

    async def __aexit__(self, exc_type, exc, tb):
        if self.client:
            await self.client.close_connection()

    async def fetch_ohlcv(self, symbol, interval="1m", limit=100):
        """Fetch OHLCV kline data from Binance Futures."""
        try:
            klines = await self.client.futures_klines(
                symbol=symbol,
                interval=interval,
                limit=limit
            )
            return klines
        except Exception as e:
            print(f"⚠️ fetch_ohlcv error for {symbol}: {e}")
            return []

    async def get_last_price(self, symbol):
        """Fetch last price."""
        try:
            ticker = await self.client.futures_symbol_ticker(symbol=symbol)
            return float(ticker["price"])
        except Exception as e:
            print(f"⚠️ get_last_price error for {symbol}: {e}")
            return None

    async def kline_poll(self, symbol, interval="1m", limit=1, sleep_s=60):
        """Continuously poll OHLCV and yield the latest candle."""
        while True:
            try:
                candles = await self.fetch_ohlcv(symbol, interval=interval, limit=limit)
                if candles:
                    last_candle = candles[-1]
                    yield {
                        "ts": int(last_candle[0]),  # timestamp in ms
                        "open": float(last_candle[1]),
                        "high": float(last_candle[2]),
                        "low": float(last_candle[3]),
                        "close": float(last_candle[4]),
                        "volume": float(last_candle[5])
                    }
            except Exception as e:
                print(f"⚠️ Error polling {symbol}: {e}")
            await asyncio.sleep(sleep_s)
