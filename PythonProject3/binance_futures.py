import aiohttp
import hmac
import hashlib
import time
import json

class BinanceFutures:
    def __init__(self, api_key, api_secret, base_url, sl_percent=0.5, tp_percent=1.0):
        self.api_key = api_key
        self.api_secret = api_secret.encode()
        self.base_url = base_url
        self.sl_percent = sl_percent / 100  # Convert % to decimal
        self.tp_percent = tp_percent / 100
        self.session = None

    async def _init_session(self):
        if self.session is None:
            self.session = aiohttp.ClientSession()

    async def _sign(self, params):
        query_string = "&".join([f"{k}={v}" for k, v in params.items()])
        signature = hmac.new(self.api_secret, query_string.encode(), hashlib.sha256).hexdigest()
        params["signature"] = signature
        return params

    async def _request(self, method, path, params=None, signed=False):
        await self._init_session()
        headers = {"X-MBX-APIKEY": self.api_key}
        url = f"{self.base_url}{path}"
        if params is None:
            params = {}
        if signed:
            params["timestamp"] = int(time.time() * 1000)
            params = await self._sign(params)
        async with self.session.request(method, url, params=params, headers=headers) as resp:
            data = await resp.text()
            try:
                return json.loads(data)
            except:
                return data

    async def kline_stream(self, symbol, interval):
        url = f"wss://fstream.binance.com/ws/{symbol.lower()}@kline_{interval}"
        async with aiohttp.ClientSession() as session:
            async with session.ws_connect(url) as ws:
                async for msg in ws:
                    data = json.loads(msg.data)
                    if "k" in data:
                        yield {
                            "open_time": data["k"]["t"],
                            "open": float(data["k"]["o"]),
                            "high": float(data["k"]["h"]),
                            "low": float(data["k"]["l"]),
                            "close": float(data["k"]["c"]),
                            "volume": float(data["k"]["v"]),
                            "close_time": data["k"]["T"]
                        }

    async def open_long(self, symbol, qty):
        order = await self._request(
            "POST", "/fapi/v1/order",
            params={"symbol": symbol, "side": "BUY", "type": "MARKET", "quantity": qty},
            signed=True
        )
        if "fills" in order:
            entry_price = float(order["fills"][0]["price"])
            await self._place_sl_tp(symbol, qty, entry_price, long=True)
        return order

    async def open_short(self, symbol, qty):
        order = await self._request(
            "POST", "/fapi/v1/order",
            params={"symbol": symbol, "side": "SELL", "type": "MARKET", "quantity": qty},
            signed=True
        )
        if "fills" in order:
            entry_price = float(order["fills"][0]["price"])
            await self._place_sl_tp(symbol, qty, entry_price, long=False)
        return order

    async def _place_sl_tp(self, symbol, qty, entry_price, long=True):
        if long:
            stop_loss = round(entry_price * (1 - self.sl_percent), 2)
            take_profit = round(entry_price * (1 + self.tp_percent), 2)
            side_tp = "SELL"
            side_sl = "SELL"
        else:
            stop_loss = round(entry_price * (1 + self.sl_percent), 2)
            take_profit = round(entry_price * (1 - self.tp_percent), 2)
            side_tp = "BUY"
            side_sl = "BUY"

        # Take-Profit
        await self._request(
            "POST", "/fapi/v1/order",
            params={
                "symbol": symbol,
                "side": side_tp,
                "type": "TAKE_PROFIT_MARKET",
                "stopPrice": take_profit,
                "closePosition": True
            },
            signed=True
        )

        # Stop-Loss
        await self._request(
            "POST", "/fapi/v1/order",
            params={
                "symbol": symbol,
                "side": side_sl,
                "type": "STOP_MARKET",
                "stopPrice": stop_loss,
                "closePosition": True
            },
            signed=True
        )

    async def close_position(self, symbol):
        pos_info = await self._request("GET", "/fapi/v2/positionRisk", signed=True)
        for pos in pos_info:
            if pos["symbol"] == symbol:
                qty = float(pos["positionAmt"])
                if qty > 0:
                    return await self.open_short(symbol, abs(qty))
                elif qty < 0:
                    return await self.open_long(symbol, abs(qty))
        return None

    async def close(self):
        if self.session:
            await self.session.close()
            self.session = None
