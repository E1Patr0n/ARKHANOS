
from statistics import pstdev

def detect_regime(candles):
    # candles: list of dicts with 'close'
    closes = [c['close'] for c in candles[-100:]] if len(candles) >= 100 else [c['close'] for c in candles]
    if len(closes) < 20:
        return {"trend":"neutral","vol":"low","w_trend":0.34,"w_mean":0.33,"w_break":0.33}
    sma_short = sum(closes[-20:]) / 20.0
    sma_long  = sum(closes[-50:]) / max(1.0, min(50.0, len(closes)))
    slope = sma_short - sma_long
    vol = pstdev(closes[-20:]) / max(1e-9, sum(closes[-20:]) / 20.0)
    trend = "up" if slope > 0 else ("down" if slope < 0 else "neutral")
    vol_state = "high" if vol > 0.02 else "low"
    if trend in ("up","down") and vol_state=="high":
        w=(0.6,0.2,0.2)
    elif trend in ("up","down") and vol_state=="low":
        w=(0.5,0.3,0.2)
    elif trend=="neutral" and vol_state=="high":
        w=(0.3,0.3,0.4)
    else:
        w=(0.25,0.45,0.30)
    return {"trend":trend,"vol":vol_state,"w_trend":w[0],"w_mean":w[1],"w_break":w[2]}
