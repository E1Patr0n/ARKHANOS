
def score_trend(candles):
    closes=[c['close'] for c in candles[-40:]]
    if len(closes)<30: return 0.0
    sma10=sum(closes[-10:])/10.0; sma30=sum(closes[-30:])/30.0
    return 1.0 if sma10 > sma30 else 0.0

def score_mean_revert(candles):
    closes=[c['close'] for c in candles[-20:]]
    if not closes: return 0.0
    mean=sum(closes)/len(closes)
    return 1.0 if (closes[-1] < mean*0.995) else 0.0

def score_breakout(candles):
    highs=[c['high'] for c in candles[-20:]]
    if len(highs)<2: return 0.0
    return 1.0 if highs[-1] >= max(highs[:-1]) else 0.0
