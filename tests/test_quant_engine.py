import unittest
from ml.quant_engine import evaluate, quote_metrics, pair_zscore, breakout_confirmed

class QuantTests(unittest.TestCase):
    def test_gates(self):
        args=dict(capital=100000,daily_pnl=0,entry=100,stop=95,lot_size=25,
                  probability=.6,reward=10,cost=1,age_seconds=1,spread_bps=5)
        self.assertEqual(evaluate(**args)["quantity"],75)
        for change in (dict(daily_pnl=-1000),dict(age_seconds=6),
                       dict(probability=.1),dict(capital=100),dict(spread_bps=31),
                       dict(probability=float("nan"))):
            self.assertEqual(evaluate(**(args|change))["decision"],"WAIT")
    def test_metrics(self):
        self.assertAlmostEqual(quote_metrics(99,101,30,10)["imbalance"],.5)
        self.assertIsNone(pair_zscore([1]*30,2))
        self.assertGreater(pair_zscore(list(range(30)),40),0)
        self.assertFalse(breakout_confirmed(100,[101,99]))
        self.assertTrue(breakout_confirmed(100,[101,102]))

if __name__=="__main__":
    unittest.main()
