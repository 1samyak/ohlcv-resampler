import unittest
from decimal import Decimal
from tool import analyze


class Tests(unittest.TestCase):
    def p(self):
        return {"minutes":5,"sessions":[{"symbol":"X","start":"2026-01-01T09:15:00Z","end":"2026-01-01T09:23:00Z"}],
                "bars":[{"symbol":"X","timestamp":"2026-01-01T09:16:00Z","open":10,"high":12,"low":9,"close":11,"volume":4},
                        {"symbol":"X","timestamp":"2026-01-01T09:18:00Z","open":11,"high":13,"low":10,"close":12,"volume":6}]}
    def test_aggregate(self):
        c=analyze(self.p())["candles"][0];self.assertEqual([c["open"],c["high"],c["low"],c["close"],c["volume"]],list(map(Decimal,[10,13,9,12,10])))
    def test_boundary(self):
        p=self.p();p["bars"][1]["timestamp"]="2026-01-01T09:20:00Z"
        self.assertEqual(analyze(p)["candles"][1]["end"],"2026-01-01T09:23:00+00:00")
    def test_outside(self):
        p=self.p();p["bars"][1]["timestamp"]="2026-01-01T09:23:00Z";self.assertEqual(len(analyze(p)["outside_session"]),1)
    def test_bad_ohlc(self):
        p=self.p();p["bars"][0]["low"]=13
        with self.assertRaises(ValueError): analyze(p)
    def test_duplicate(self):
        p=self.p();p["bars"]*=2
        with self.assertRaises(ValueError): analyze(p)
    def test_unsorted(self):
        p=self.p();p["bars"].reverse();self.assertEqual(analyze(p)["candles"][0]["open"],Decimal(10))
    def test_overlap(self):
        p=self.p();p["sessions"]*=2
        with self.assertRaises(ValueError): analyze(p)
