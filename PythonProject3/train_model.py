import pandas as pd
import numpy as np
from datetime import datetime, timedelta, timezone
from binance.client import Client
import xgboost as xgb
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score
from features import extract_features
from config import Config

def fetch_historical(symbol: str, days: int = 90, interval: str = "1m") -> pd.DataFrame:
    """Fetch historical klines from Binance Testnet."""
    client = Client(Config.BINANCE_API_KEY, Config.BINANCE_API_SECRET, testnet=True)

    end_time = datetime.now(timezone.utc)
    start_time = end_time - timedelta(days=days)

    klines = client.futures_klines(
        symbol=symbol,
        interval=interval,
        startTime=int(start_time.timestamp() * 1000),
        endTime=int(end_time.timestamp() * 1000)
    )

    df = pd.DataFrame(klines, columns=[
        "timestamp", "open", "high", "low", "close", "volume",
        "close_time", "quote_asset_volume", "num_trades",
        "taker_buy_base", "taker_buy_quote", "ignore"
    ])
    df["timestamp"] = pd.to_datetime(df["timestamp"], unit="ms", utc=True)
    df = df.astype({
        "open": float, "high": float, "low": float, "close": float, "volume": float
    })
    return df

def prepare_dataset(symbols: list, days: int = 90) -> pd.DataFrame:
    """Combine features for all symbols."""
    all_data = []
    for sym in symbols:
        df = fetch_historical(sym, days)
        for _, row in df.iterrows():
            candle = {
                "symbol": sym,
                "open": row["open"],
                "high": row["high"],
                "low": row["low"],
                "close": row["close"],
                "volume": row["volume"],
                "timestamp": row["timestamp"]
            }
            feats = extract_features(candle)
            # Example label: next candle up or down
            feats["label"] = 1 if row["close"] > row["open"] else 0
            all_data.append(feats)
    return pd.DataFrame(all_data)

def train_model_from_symbols(symbols: list, days: int = 90):
    """Train XGBoost model from given symbols and return (model, accuracy)."""
    df = prepare_dataset(symbols, days)
    X = df.drop(columns=["label"])
    y = df["label"]

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, shuffle=True)

    model = xgb.XGBClassifier(
        n_estimators=200,
        learning_rate=0.05,
        max_depth=6,
        subsample=0.8,
        colsample_bytree=0.8,
        eval_metric="logloss",
        use_label_encoder=False
    )

    model.fit(X_train, y_train)
    preds = model.predict(X_test)
    acc = accuracy_score(y_test, preds) * 100

    return model, acc
