# training.py
import pandas as pd
import joblib
import xgboost as xgb
from datetime import datetime, timedelta
from data_fetcher import fetch_klines  # must be async

# ====== Feature Engineering ======
def prepare_features(df: pd.DataFrame):
    df = df.copy()
    df["return"] = df["close"].pct_change()
    df["ma_5"] = df["close"].rolling(5).mean()
    df["ma_20"] = df["close"].rolling(20).mean()
    df["rsi"] = compute_rsi(df["close"], 14)
    df = df.dropna()
    df["target"] = (df["close"].shift(-1) > df["close"]).astype(int)
    X = df[["return", "ma_5", "ma_20", "rsi"]]
    y = df["target"]
    return X, y


def compute_rsi(series, period=14):
    delta = series.diff()
    gain = (delta.where(delta > 0, 0)).rolling(period).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(period).mean()
    rs = gain / loss
    return 100 - (100 / (1 + rs))


# ====== Async Training ======
async def train_model_from_symbols(symbols, lookback_days=90):
    start_time = datetime.utcnow() - timedelta(days=lookback_days)
    end_time = datetime.utcnow()

    dfs = []
    for sym in symbols:
        print(f"[TRAIN] Fetching {sym} for last {lookback_days} days...")
        df = await fetch_klines(sym, interval="1m", start_time=start_time, end_time=end_time)
        if not df.empty:
            df["symbol"] = sym
            dfs.append(df)

    if not dfs:
        raise ValueError("No data fetched for training!")

    full_df = pd.concat(dfs, ignore_index=True)
    X, y = prepare_features(full_df)

    model = xgb.XGBClassifier(
        n_estimators=200,
        max_depth=5,
        learning_rate=0.05,
        subsample=0.8,
        colsample_bytree=0.8,
        eval_metric="logloss"
    )
    model.fit(X, y)

    joblib.dump(model, "xgb_model.pkl")
    print(f"✅ Model trained on {len(symbols)} symbols and saved to xgb_model.pkl")
