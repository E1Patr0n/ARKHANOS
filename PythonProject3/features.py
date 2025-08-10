import numpy as np

def extract_features(candle: dict) -> dict:
    """
    Extracts features from a single candle dictionary.
    Keys required: open, high, low, close, volume
    """
    o = float(candle["open"])
    h = float(candle["high"])
    l = float(candle["low"])
    c = float(candle["close"])
    v = float(candle["volume"])

    # Prevent division by zero
    hl_range = max(h - l, 1e-8)
    oc_range = max(o, 1e-8)

    return {
        "return": (c - o) / oc_range,                # % change in candle
        "high_low_range": hl_range / o,              # Volatility
        "upper_shadow": (h - max(c, o)) / hl_range,  # Wick above
        "lower_shadow": (min(c, o) - l) / hl_range,  # Wick below
        "volume": v                                  # Raw volume
    }

def features_to_array(features: dict):
    """Convert features dict to a numpy array in fixed order."""
    return np.array([
        features["return"],
        features["high_low_range"],
        features["upper_shadow"],
        features["lower_shadow"],
        features["volume"]
    ], dtype=float)
