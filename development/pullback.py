"""월 첫 거래일 종가 기준 모의 선정. 다음 시가에 종목당 1/3 배분.
python -m development.pullback YYYY-MM-DD prices.csv
CSV columns: date (YYYY-MM-DD),symbol,close (KRW),volume (shares).
Supply one row per traded session per symbol, consistent adjusted prices.
"""
import argparse
import csv
import json
from collections import defaultdict
from datetime import date
from math import isfinite
from product.pullback import pullback_score


def select(rows, as_of):
    histories = defaultdict(dict)
    for row in rows:
        day = date.fromisoformat(row["date"])
        if day > as_of:
            continue
        symbol = row["symbol"].strip()
        close, volume = float(row["close"]), int(row["volume"])
        if not symbol or day in histories[symbol] or not isfinite(close) or close <= 0 or volume < 0:
            raise ValueError(f"Invalid daily bar: {symbol} {day}")
        if volume:
            histories[symbol][day] = (close, volume)
    candidates = []
    for symbol, bars in histories.items():
        if as_of in bars:
            score = pullback_score([bars[d] for d in sorted(bars)])
            if score is not None:
                candidates.append((-score, symbol))
    picks = [symbol for _, symbol in sorted(candidates)[:3]]
    return {"symbols": picks, "weight_each": 1 / 3, "cash_weight": (3 - len(picks)) / 3}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("date", type=date.fromisoformat)
    parser.add_argument("file")
    args = parser.parse_args()
    with open(args.file, encoding="utf-8-sig", newline="") as source:
        print(json.dumps(select(csv.DictReader(source), args.date)))
