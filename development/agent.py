"""python -m development.agent YYYY-MM-DD snapshot.csv

One row per domestic nonfinancial stock at market close. Use only information
public at that close. Columns: date,symbol,pbr,roe,assets,liabilities,rsi,
previous_rsi,volume,median_volume_20,return_20,sector_return_20,operating_profit,
prior_year_profit. Supply daily Wilder RSI(14) and preceding 20-day volume median.
"""
import argparse
import csv
import json
from product.strategy import evaluate


def screen(rows, date):
    results = []
    seen = set()
    for row in rows:
        if row["date"] != date:
            continue
        symbol = row["symbol"]
        if not symbol or symbol in seen:
            raise ValueError(f"Missing or duplicate symbol: {symbol}")
        seen.add(symbol)
        results.append({"symbol": symbol, **evaluate(row)})
    order = {"우선 검토": 0, "비교 관찰": 1, "제외": 2, "자료 확인": 3}
    return sorted(results, key=lambda r: (order[r["group"]], -(r["score"] or 0), r["symbol"]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("date")
    parser.add_argument("csv_file")
    args = parser.parse_args()
    with open(args.csv_file, encoding="utf-8-sig", newline="") as source:
        print(json.dumps(screen(csv.DictReader(source), args.date), ensure_ascii=False, indent=2))
