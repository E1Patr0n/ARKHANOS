
def position_size(equity: float, per_trade_risk_pct: float, stop_distance: float, leverage: float=1.0):
    risk_amount = equity * (per_trade_risk_pct/100.0)
    if stop_distance <= 0: stop_distance = 1e-6
    size = (risk_amount / stop_distance) * leverage
    return max(0.0, size)

def should_halt(current_dd_pct: float, max_dd_pct: float) -> bool:
    return current_dd_pct >= max_dd_pct
