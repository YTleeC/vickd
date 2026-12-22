"""국내 비금융주 장 마감 스냅샷 평가. ROE는 퍼센트 단위."""
from decimal import Decimal


def evaluate(row):
    names = ("pbr", "roe", "assets", "liabilities", "rsi", "previous_rsi",
             "volume", "median_volume_20", "return_20", "sector_return_20",
             "operating_profit", "prior_year_profit")
    try:
        v = {key: Decimal(str(row[key])) for key in names}
        if not all(value.is_finite() for value in v.values()):
            raise ValueError()
    except (ValueError, ArithmeticError, KeyError):
        return {"group": "자료 확인", "score": None}

    equity = v["assets"] - v["liabilities"]
    rsi = v["rsi"]
    previous = v["previous_rsi"]
    if (equity <= 0 or v["liabilities"] < 0 or not 0 < v["pbr"] <= 25
            or v["roe"] > 10 or not 40 <= rsi <= 75 or not 0 <= previous <= 100):
        return {"group": "제외", "score": None}

    change = rsi - previous
    direction = 0
    if rsi <= 42 or rsi >= 73:
        direction = 1 + int(change // 3) if change > 0 else -1
    points = {
        "거래량": 1 if v["volume"] > v["median_volume_20"] else -1,
        "상대강도": 1 if v["return_20"] > v["sector_return_20"] else -1,
        "영업이익": 1 if v["operating_profit"] > v["prior_year_profit"] else -1,
        "RSI": direction,
    }
    return {"group": "우선 검토" if v["liabilities"] <= equity else "비교 관찰",
            "debt_assets_pct": str(100 * v["liabilities"] / v["assets"]),
            "debt_equity_pct": str(100 * v["liabilities"] / equity),
            "points": points, "score": sum(points.values())}
