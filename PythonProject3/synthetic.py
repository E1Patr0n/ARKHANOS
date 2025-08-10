
import time, random
def candles(symbol: str, n=200):
    random.seed(hash(symbol)%2**32)
    out=[]; p=30000*(0.8+0.4*random.random())
    for _ in range(n):
        drift=(random.random()-0.5)*0.01
        vol=100+50*random.random()
        o=p; c=max(1e-6, p*(1.0+drift))
        h=max(o,c)*(1.0+random.random()*0.003)
        l=min(o,c)*(1.0-random.random()*0.003)
        out.append({"open":o,"high":h,"low":l,"close":c,"volume":vol,"ts":int(time.time()*1000), "closed": True})
        p=c
    return out
