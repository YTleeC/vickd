"""60일 상승 중 5일 눌림. 입력은 거래일 순서의 (종가, 거래량) 쌍."""
from statistics import median


def pullback_score(history):
    if len(history) < 61:
        return None
    close, volume = history[-1]
    prior = history[-21:-1]
    if (history[-61][0] < close < history[-6][0]
            and close > history[-2][0]
            and volume >= 0.8 * median(v for _, v in prior)
            and median(p * v for p, v in prior) >= 1_000_000_000):
        return 1 - close / history[-6][0]
    return None


def exit_signal(entry, close, holding_days):
    """진입일을 1일로 계산. 신호 발생 다음 거래일 시가에 모의 청산."""
    if 100 * close >= 110 * entry:
        return "익절"
    if 100 * close <= 95 * entry:
        return "손절"
    if holding_days >= 15:
        return "만기"
    return "보유"
