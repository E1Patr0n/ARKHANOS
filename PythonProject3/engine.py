# engine.py
import os, json, math, time
from typing import Dict, List

MODEL_PATH = os.path.join(os.path.dirname(__file__), "xgb_model.pkl")
MODEL = None
MODEL_KIND = "none"   # "xgb", "json", "none"
MODEL_MTIME = 0.0
HOT_RELOAD_SECS = 30  # check file mtime every N seconds

def _sigmoid(x: float) -> float:
    try: return 1/(1+math.exp(-x))
    except OverflowError: return 0.0 if x < 0 else 1.0

def _load_model_once():
    global MODEL, MODEL_KIND, MODEL_MTIME
    if not os.path.exists(MODEL_PATH):
        MODEL, MODEL_KIND, MODEL_MTIME = None, "none", 0.0
        return
    mtime = os.path.getmtime(MODEL_PATH)
    if MODEL is not None and abs(mtime - MODEL_MTIME) < 1e-6:
        return  # already current
    # try joblib first
    try:
        import joblib
        mdl = joblib.load(MODEL_PATH)
        if hasattr(mdl, "predict_proba") or hasattr(mdl, "predict"):
            MODEL, MODEL_KIND, MODEL_MTIME = mdl, "xgb", mtime
            return
    except Exception:
        pass
    # try JSON fallback
    try:
        with open(MODEL_PATH, "r", encoding="utf-8") as f:
            mdl = json.load(f)
        if isinstance(mdl, dict) and mdl.get("type") == "light_linear":
            MODEL, MODEL_KIND, MODEL_MTIME = mdl, "json", mtime
            return
    except Exception:
        pass
    MODEL, MODEL_KIND, MODEL_MTIME = None, "none", mtime

_last_check = 0.0
def _maybe_hot_reload():
    global _last_check
    now = time.time()
    if now - _last_check >= HOT_RELOAD_SECS:
        _load_model_once()
        _last_check = now

def _features_from_candles(candles: List[dict]):
    if not candles or len(candles) < 40: return None
    closes = [c["close"] for c in candles[-40:]]
    highs  = [c["high"]  for c in candles[-40:]]
    lows   = [c["low"]   for c in candles[-40:]]
    vols   = [c["volume"] for c in candles[-40:]]
    ret1 = (closes[-1]-closes[-2])/max(1e-9,closes[-2])
    sma10=sum(closes[-10:])/10.0; sma30=sum(closes[-30:])/30.0
    mac=sma10-sma30
    vol_chg=(vols[-1]-vols[-2])/max(1e-9,vols[-2])
    rng=(max(highs)-min(lows))/max(1e-9,closes[-1])
    mom=closes[-1]-closes[-10]
    bull=1.0 if closes[-1]>closes[-2] else 0.0
    return [ret1, mac, vol_chg, rng, mom, bull, 1.0, 0.5]  # 8 feats

def _predict_confidence(candles: List[dict]) -> float:
    _maybe_hot_reload()
    feats = _features_from_candles(candles)
    if feats is None: return 0.5
    if MODEL_KIND == "xgb":
        import numpy as np
        X = np.array([feats[:4]])  # match train_model features below
        if hasattr(MODEL,"predict_proba"):
            return float(MODEL.predict_proba(X)[0,1])
        return 0.7 if int(MODEL.predict(X)[0])==1 else 0.3
    if MODEL_KIND == "json":
        w = MODEL.get("weights",[]); b = MODEL.get("bias",0.0)
        s = sum(w[i]*feats[i] for i in range(min(len(w),len(feats)))) + b
        return _sigmoid(s)
    return 0.5

def decide(symbol: str, candles: List[dict], equity: float) -> Dict:
    conf = _predict_confidence(candles)
    regime = {"trend":"neutral","vol":"mixed"}
    action = "LONG" if conf > 0.50 else "FLAT"
    return {"action": action, "confidence": conf, "regime": regime}
