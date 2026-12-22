import unittest
from datetime import date, timedelta
from development.pullback import select
from product.pullback import exit_signal


class PullbackTest(unittest.TestCase):
    def test_selection(self):
        start = date(2020, 1, 1)
        prices = [90] + [100]*54 + [110] + [100]*4 + [101]
        rows = [dict(date=(start+timedelta(days=i)).isoformat(), symbol="A",
                     close=p, volume=10_000_000) for i,p in enumerate(prices)]
        self.assertEqual(select(rows, start+timedelta(days=60))["symbols"], ["A"])
        self.assertEqual(select(rows, start+timedelta(days=59))["cash_weight"], 1)

    def test_exit(self):
        for close, day, expected in [(110,1,"익절"),(95,2,"손절"),(100,14,"보유"),(100,15,"만기")]:
            self.assertEqual(exit_signal(100,close,day),expected)
