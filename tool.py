"""Aggregate timestamped OHLCV observations to session-anchored intraday candles."""
import argparse
import json
from decimal import Decimal, InvalidOperation
from datetime import datetime, timezone


def dec(value, field, *, minimum=None, strict=False):
    if isinstance(value, bool) or not isinstance(value, (int, float, str, Decimal)):
        raise ValueError(f"{field}: expected decimal")
    try:
        n = Decimal(str(value))
    except (InvalidOperation, ValueError):
        raise ValueError(f"{field}: expected finite decimal") from None
    if not n.is_finite():
        raise ValueError(f"{field}: expected finite decimal")
    if minimum is not None and (n <= minimum if strict else n < minimum):
        raise ValueError(f"{field}: out of range")
    return n


def ts(value):
    try:
        d = datetime.fromisoformat(value[:-1] + "+00:00" if isinstance(value, str) and value.endswith("Z") else value)
        if d.tzinfo is None or d.utcoffset() is None:
            raise ValueError
        return d.astimezone(timezone.utc)
    except (TypeError, ValueError):
        raise ValueError("timestamp must be ISO-8601 with explicit timezone") from None


def side(value):
    if value not in ("BUY", "SELL"):
        raise ValueError("side must be BUY or SELL")
    return 1 if value == "BUY" else -1


def nonempty(value, field):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field}: expected nonempty string")
    return value

def analyze(payload):
    minutes=payload["minutes"]
    if isinstance(minutes,bool) or not isinstance(minutes,int) or minutes<=0:
        raise ValueError("minutes must be positive integer")
    from datetime import timedelta
    step=timedelta(minutes=minutes)
    sessions={}
    for x in payload["sessions"]:
        symbol=nonempty(x["symbol"],"symbol")
        start,end=ts(x["start"]),ts(x["end"])
        if start>=end: raise ValueError("session start must precede end")
        sessions.setdefault(symbol,[]).append((start,end))
    for ranges in sessions.values():
        ranges.sort()
        if any(ranges[i][1]>ranges[i+1][0] for i in range(len(ranges)-1)):
            raise ValueError("overlapping sessions")
    candles={}; seen=set(); outside=[]
    for row in sorted(payload["bars"],key=lambda x:(x["symbol"],ts(x["timestamp"]))):
        sym=nonempty(row["symbol"],"symbol");t=ts(row["timestamp"])
        if (sym,t) in seen: raise ValueError("duplicate bar")
        seen.add((sym,t))
        o,h,l,c=[dec(row[k],k,minimum=0,strict=True) for k in ("open","high","low","close")]
        v=dec(row["volume"],"volume",minimum=0)
        if not l<=min(o,c)<=max(o,c)<=h: raise ValueError("invalid OHLC")
        matching=next((r for r in sessions.get(sym,[]) if r[0]<=t<r[1]),None)
        if matching is None:
            outside.append({"symbol":sym,"timestamp":t.isoformat()});continue
        start,end=matching
        bucket=start+((t-start)//step)*step
        key=(sym,bucket)
        if key not in candles:
            candles[key]={"symbol":sym,"start":bucket.isoformat(),"end":min(bucket+step,end).isoformat(),
                          "open":o,"high":h,"low":l,"close":c,"volume":v,"observations":1}
        else:
            b=candles[key];b["high"]=max(b["high"],h);b["low"]=min(b["low"],l)
            b["close"]=c;b["volume"]+=v;b["observations"]+=1
    return {"candles":[candles[k] for k in sorted(candles)],"outside_session":outside}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", help="Path to a JSON input file")
    args = parser.parse_args()
    try:
        with open(args.input, encoding="utf-8") as f:
            payload = json.load(f, parse_float=Decimal)
        print(json.dumps(analyze(payload), indent=2, default=str, allow_nan=False))
    except (ValueError, TypeError, KeyError, OSError, ArithmeticError) as exc:
        parser.exit(2, f"error: {exc}\n")


if __name__ == "__main__":
    main()
