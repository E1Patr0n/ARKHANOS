# config.py
class Config:
    # ===== Binance API (TESTNET keys) =====
    BINANCE_API_KEY    = "a07d4cb3e7f454cb5fc05d768f997adeac02f39d983e5e474e7d7ccf0ac73223"
    BINANCE_API_SECRET = "9d8ff660f0ec7a985f1248c01a20c0f19db249cab1544bf3e84d1e19c8e0dca3"

    # ===== Environment =====
    TESTNET = True        # keep True while testing
    DRY_RUN = False       # runner_testnet places Testnet orders when False

    # ===== Symbols & Market Data =====
    SYMBOLS = ["BTCUSDT", "ETHUSDT", "BNBUSDT", "SOLUSDT"]
    KLINE_INTERVAL = "1m"   # used by kline_poll

    # ===== Capital & Risk =====
    BASE_CAPITAL = 1000        # your starting equity baseline (USDT)
    PER_TRADE_RISK_PCT = 2.0    # % of equity risked per trade for sizing
    MAX_LEVERAGE = 5
    MAX_POSITIONS = 4
    FEE_RATE = 0.0004           # 4 bps typical taker fee

    # ===== Order Safety =====
    REDUCE_ONLY = True          # exits are reduce-only to avoid accidental flips

    # ===== Loop / Logging =====
    LOOP_SECONDS = 5
    PRINT_EVERY_N = 2
    LOG_LEVEL = "INFO"
