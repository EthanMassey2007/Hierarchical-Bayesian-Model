"""Check month boundaries and missing-value semantics without model fitting."""
import datetime as dt
import unittest
from rebuild_panel import interval, number

class ReconstructionTests(unittest.TestCase):
    def test_dekad_boundaries(self):
        for year, month, expected in [(2020,2,9),(2019,2,8),(2023,4,10),(2023,1,11)]:
            self.assertEqual(interval(dt.date(year,month,21)),expected)
            self.assertEqual(interval(dt.date(year,month,1)),10)
            self.assertEqual(interval(dt.date(year,month,11)),10)
    def test_missing_not_zero(self):
        for value in [None,'','NaN','Inf']:
            self.assertIsNone(number(value))
        self.assertEqual(number('0'),0)

if __name__ == '__main__':
    unittest.main()
