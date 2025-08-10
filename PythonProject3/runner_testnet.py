import asyncio
import joblib
import logging
from datetime import datetime, timedelta
from binance_futures import BinanceFutures
from training import train_model_from_symbols  # You already have this

API_KEY = "YOUR_KEY"
API_SECRET = "YOUR_SECRET"
BASE_URL = "https://testnet.binancefuture.com"  # Testnet URL

INTERVAL = "1m"
SYMBOLS = ["BTCUSDT", "ETHUSDT", "BNBUSDT", "SOLUSDT"]
QTY = 0.01  # Lot size for each trade
SL_PERCENT = 0.5  # Stop loss %
TP_PERCENT = 1.0  # Take profit %
RETRAIN_HOURS = 6  # Retrain every 6 hours

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")

# Load model initially
def load_model():
    try:
        model = joblib.load("xgb_model.pkl")
        logging.info("✅ Loaded model from file.")
        return model
    except Exception as e:
        logging.error(f"❌ Failed to load model: {e}")
        return None

async def retrain_periodically():
    while True:
        try:
            logging.info(f"🔄 Retraining model with last 90 days of data for {SYMBOLS}...")
            train_model_from_symbols(SYMBOLS, lookback_days=90)
            logging.info("✅ Retraining complete. Reloading model...")
        except Exception as e:
            logging.error(f"❌ Retrain failed: {e}")
        await asyncio.sleep(RETRAIN_HOURS * 3600)

async def trade_symbol(symbol, fut):
    model = load_model()
    async for candle in fut.kline_stream(symbol, INTERVAL):
        try:
            close_price = float(candle["close"])
            open_price = float(candle["open"])
            high_price = float(candle["high"])
            low_price = float(candle["low"])

            # Build features (replace with your feature logic)
            features = [[close_price, open_price, high_price, low_price]]

            prediction = model.predict(features)[0]
            prob = model.predict_proba(features)[0]

            logging.info(f"[{symbol}] Price={close_price} | ↑Conf={prob[1]:.2f} | ↓Conf={prob[0]:.2f}")

            if prediction == 1 and prob[1] > 0.6:  # Long signal
                await fut.open_long(symbol, QTY)
            elif prediction == 0 and prob[0] > 0.6:  # Short signal
                await fut.open_short(symbol, QTY)

        except Exception as e:
            logging.error(f"[{symbol}] ❌ Error in trade loop: {e}")

async def main():
    fut = BinanceFutures(API_KEY, API_SECRET, BASE_URL, sl_percent=SL_PERCENT, tp_percent=TP_PERCENT)

    tasks = [trade_symbol(symbol, fut) for symbol in SYMBOLS]
    tasks.append(retrain_periodically())

    await asyncio.gather(*tasks)

if __name__ == "__main__":
    asyncio.run(main())
