
def unrealized_pnl_long(entry: float, last: float, qty: float) -> float:
    return (last - entry) * qty

def fees_cost(price: float, qty: float, fee_rate: float) -> float:
    return price * qty * fee_rate
