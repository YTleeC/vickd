import unittest
from development.agent import screen
from product.strategy import evaluate


class StrategyTests(unittest.TestCase):
    row = dict(date="2026-01-02", symbol="TEST", pbr=25, roe=10, assets=100,
               liabilities=50, rsi=75, previous_rsi=69, volume=120,
               median_volume_20=100, return_20=3, sector_return_20=2,
               operating_profit=20, prior_year_profit=10)

    def test_rsi_boundaries(self):
        for old, new, expected in [(69,75,3),(75,74,-1),(39,40,1),(39,42,2),
                                   (40,43,0),(70,73,2),(72,72,0)]:
            with self.subTest(old=old, new=new):
                result = evaluate(dict(self.row, previous_rsi=old, rsi=new))
                self.assertEqual(result["points"]["RSI"], expected)
        self.assertIsNone(evaluate(dict(self.row, rsi=76))["score"])

    def test_groups_and_score(self):
        self.assertEqual(evaluate(self.row)["score"], 6)
        for debt, group in [(50,"우선 검토"),(51,"비교 관찰"),(100,"제외")]:
            self.assertEqual(evaluate(dict(self.row, liabilities=debt))["group"], group)

    def test_snapshot(self):
        self.assertEqual(screen([self.row], "2025-12-31"), [])
        self.assertEqual(screen([self.row], self.row["date"])[0]["symbol"], "TEST")
        with self.assertRaises(ValueError):
            screen([self.row, self.row], self.row["date"])
