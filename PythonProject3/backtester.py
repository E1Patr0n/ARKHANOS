
import csv, argparse
from engine import decide

def load_csv(path):
    rows=[]
    with open(path, newline='') as f:
        r=csv.DictReader(f)
        for row in r:
            rows.append({k: float(row[k]) if k!='timestamp' else row[k] for k in row})
    return rows

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--csv", required=True)
    ap.add_argument("--symbol", default="BTCUSDT")
    ap.add_argument("--fee", type=float, default=0.0004)
    ap.add_argument("--risk", type=float, default=1.0)
    args=ap.parse_args()
    candles=load_csv(args.csv)
    equity=10000.0; positions={}; trades=0; wins=0; losses=0
    for i in range(40, len(candles)):
        window=candles[:i]
        last=window[-1]["close"]
        d=decide(args.symbol, window, equity)
        if d["action"]=="LONG" and args.symbol not in positions:
            stop_dist=last*0.01
            qty=((equity*(args.risk/100.0))/stop_dist)/last
            positions[args.symbol]={"qty":qty,"entry":last,"stop":last-stop_dist,"take":last+2*stop_dist}
        if args.symbol in positions:
            pos=positions[args.symbol]
            if last <= pos["stop"] or last >= pos["take"]:
                pnl=(last - pos["entry"])*pos["qty"] - (last*pos["qty"]*args.fee*2)
                equity += pnl; trades+=1
                if pnl>=0: wins+=1
                else: losses+=1
                del positions[args.symbol]
    wr=(wins/max(1,trades))*100.0
    print(f"Backtest: trades={trades} winrate={wr:.1f}% pnl={equity-10000.0:.2f} eq={equity:.2f}")

if __name__=="__main__":
    main()
