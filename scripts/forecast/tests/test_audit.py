import csv
import hashlib
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from audit import calculate, completed_run

class ForecastAuditTests(unittest.TestCase):
    def test_independent_metrics(self):
        result = calculate([dict(cases='0',predicted_cases='1'),dict(cases='4',predicted_cases='3')])
        self.assertEqual(result['n'],2)
        self.assertEqual(result['mae'],1)
        self.assertEqual(result['rmse'],1)
        self.assertEqual(result['wape'],.5)
        self.assertEqual(result['r2'],.75)

    def test_invalid_prediction_rejected(self):
        for value in ('nan','inf','-1'):
            with self.assertRaises(ValueError):
                calculate([dict(cases='1',predicted_cases=value)])

    def test_changed_input_output_and_incomplete_run_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            parent = root/'outputs/forecast_2023'
            folder = parent/'20230101T000000_1'
            folder.mkdir(parents=True)
            (parent/'CURRENT').write_text(folder.name)
            (folder/'STATUS').write_text('complete')
            (root/'input.csv').write_text('source\n')
            (folder/'prediction.csv').write_text('result\n')
            for manifest,path,base in [('input_fingerprints.csv',root/'input.csv',root),
                                       ('artifact_fingerprints.csv',folder/'prediction.csv',folder)]:
                with (folder/manifest).open('w',newline='') as f:
                    w=csv.DictWriter(f,fieldnames=['path','md5']); w.writeheader()
                    w.writerow(dict(path=str(path.relative_to(base)),md5=hashlib.md5(path.read_bytes()).hexdigest()))
            self.assertEqual(completed_run(root),folder)
            for path in (root/'input.csv',folder/'prediction.csv'):
                original=path.read_bytes();path.write_text('tampered')
                with self.assertRaises(ValueError):completed_run(root)
                path.write_bytes(original)
            (folder/'STATUS').write_text('running')
            with self.assertRaises(ValueError):completed_run(root)

if __name__ == '__main__':
    unittest.main()
