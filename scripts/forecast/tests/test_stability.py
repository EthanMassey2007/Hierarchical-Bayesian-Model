import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from audit_stability import screen

class StabilityTests(unittest.TestCase):
    def test_extreme_is_flagged_without_clipping(self):
        predictions=[{'predicted_cases':'1500000'},{'predicted_cases':'163'}]
        result=screen(predictions,[{'cases':'228'}])
        self.assertEqual(result['flagged_rows'],1)
        self.assertEqual(predictions[0]['predicted_cases'],'1500000')
    def test_zero_training_counts(self):
        self.assertEqual(screen([{'predicted_cases':'200'}],[{'cases':'0'}])['flagged_rows'],1)

if __name__=='__main__':unittest.main()
