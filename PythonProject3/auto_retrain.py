# auto_retrain.py
import pandas as pd
import joblib
import xgboost as xgb
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score
from utils.logger import logger

MODEL_FILE = "xgb_model.pkl"


def retrain_model(csv_path):
    df = pd.read_csv(csv_path)

    # Ensure numeric values
    for col in ["open", "high", "low", "close", "volume"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    # Feature engineering
    df["hl"] = df["high"] - df["low"]
    df["oc"] = df["close"] - df["open"]
    df = df.dropna()

    # Target: simple rule for training (price up = 1, down = 0)
    df["target"] = (df["close"].shift(-1) > df["close"]).astype(int)
    df = df.dropna()

    X = df[["open", "high", "low", "close", "volume", "hl", "oc"]]
    y = df["target"]

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, shuffle=False)

    model = xgb.XGBClassifier(
        n_estimators=200,
        max_depth=5,
        learning_rate=0.1,
        subsample=0.9,
        colsample_bytree=0.9,
        eval_metric="logloss"
    )

    model.fit(X_train, y_train)
    preds = model.predict(X_test)
    acc = accuracy_score(y_test, preds)

    logger.info(f"📈 Retrained model accuracy: {acc:.2%}")
    joblib.dump(model, MODEL_FILE)
    return model
