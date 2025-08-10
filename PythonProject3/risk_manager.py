from decimal import Decimal

def position_size(equity: float, risk_pct: float, stop_dist: float, leverage: float) -> float:
    """
    Calculate position size based on equity, risk percentage, stop loss distance, and leverage.
    """
    if stop_dist <= 0:
        return 0
    risk_amount = equity * (risk_pct / 100.0)
    position_value = risk_amount * leverage / stop_dist
    return position_value

def fees_cost(price: float, qty: float, fee_rate: float) -> float:
    """
    Calculate trading fees cost.
    """
    return price * qty * fee_rate
