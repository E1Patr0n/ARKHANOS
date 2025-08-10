
import os, time
from utils.logger import logger
try:
    import config as CFG
except Exception:
    import importlib.util
    spec = importlib.util.spec_from_file_location("config", os.path.join(os.path.dirname(__file__), "config.py"))
    CFG = importlib.util.module_from_spec(spec); spec.loader.exec_module(CFG)

from synthetic import candles as synth_candles
from engine import decide
from risk import position_size, should_halt
from portfolio import unrealized_pnl_long, fees_cost

def main():
    equity = CFG.BASE_CAPITAL
    peak   = equity
    positions = {}  # symbol -> dict(entry, qty, stop, take)
    loop=0
    logger.info(f"ARKHANOS_ONE DRY_RUN. Symbols={','.join(CFG.SYMBOLS)}")
    while True:
        loop+=1
        for sym in CFG.SYMBOLS:
            cs = synth_candles(sym)
            last = cs[-1]["close"]
            d = decide(sym, cs, equity)
            # open
            if d["action"]=="LONG" and sym not in positions and len(positions)<CFG.MAX_POSITIONS:
                stop_dist = last*0.01
                qty = (position_size(equity, CFG.PER_TRADE_RISK_PCT, stop_dist, CFG.MAX_LEVERAGE) / max(1.0, last))
                if qty > 0:
                    positions[sym] = {"entry": last, "qty": qty, "stop": last-stop_dist, "take": last+2*stop_dist}
                    logger.info(f"[OPEN-DRY] {sym} qty={qty:.6f} entry={last:.2f} conf={d['confidence']:.2f} regime={d['regime']}")
            # manage
            if sym in positions:
                pos = positions[sym]
                if last <= pos["stop"] or last >= pos["take"]:
                    fee = fees_cost(last, pos["qty"], CFG.FEE_RATE) * 2
                    pnl = (last - pos["entry"]) * pos["qty"] - fee
                    equity += pnl
                    peak = max(peak, equity)
                    logger.info(f"[CLOSE-DRY] {sym} pnl={pnl:.2f} eq={equity:.2f}")
                    del positions[sym]
                    dd = max(0.0, (peak - equity)/max(1.0, peak)*100.0)
                    if should_halt(dd, CFG.MAX_DRAWDOWN_PCT):
                        logger.warning(f"[HALT] drawdown {dd:.2f}% >= {CFG.MAX_DRAWDOWN_PCT}%")
                        return
        if loop % CFG.PRINT_EVERY_N == 0:
            u=0.0
            for sym, pos in positions.items():
                # Refresh last from synthetic again for display
                last = synth_candles(sym)[-1]["close"]
                u += unrealized_pnl_long(pos["entry"], last, pos["qty"])
            logger.info(f"[STATUS] eq={equity+u:.2f} realized={equity-CFG.BASE_CAPITAL:.2f} unrealized={u:.2f} open={len(positions)}")
        time.sleep(CFG.LOOP_SECONDS)

if __name__=="__main__":
    main()
