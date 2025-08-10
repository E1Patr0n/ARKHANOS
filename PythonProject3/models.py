
import os, json, math
from typing import Dict, List

MODEL_PATH = os.path.join(os.path.dirname(__file__), "xgb_model.pkl")

def _sigmoid(x: float) -> float:
    try: return 1.0/(1.0+math.exp(-x))
    except OverflowError: return 0.0 if x<0 else 1.0

def load_model():
    with open(MODEL_PATH, "r", encoding="utf-8") as f:
        return json.load(f)

def features_from_candles(candles: List[dict]) -> List[float]:
    # Expect last 40 candles for stability
    if len(candles) < 40:
        candles = candles + [candles[-1]]*(40-len(candles))
    closes=[c['close'] for c in candles[-40:]]
    highs =[c['high']  for c in candles[-40:]]
    lows  =[c['low']   for c in candles[-40:]]
    vols  =[c['volume'] for c in candles[-40:]]
    ret1 = (closes[-1]-closes[-2])/max(1e-9, closes[-2])
    sma10=sum(closes[-10:])/10.0; sma30=sum(closes[-30:])/30.0
    mac = sma10 - sma30
    vol_chg = (vols[-1]-vols[-2])/max(1e-9, vols[-2])
    rng = (max(highs)-min(lows))/max(1e-9, closes[-1])
    mom = closes[-1]-closes[-10]
    bull = 1.0 if closes[-1] > closes[-2] else 0.0
    return [ret1, mac, vol_chg, rng, mom, bull, 1.0, 0.5]

def predict_long_confidence(model: Dict, feats: List[float]) -> float:
    if model.get("type") == "light_linear":
        w = model["weights"]; b = model.get("bias", 0.0)
        s = sum(w[i]*feats[i] for i in range(min(len(w), len(feats)))) + b
        return _sigmoid(s)
    return 0.5
