import csv
import hashlib
import importlib.util
from pathlib import Path
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[3]
spec = importlib.util.spec_from_file_location("verification", ROOT / "scripts/analysis/verify_evaluation.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

class ProvenanceTests(unittest.TestCase):
    def test_modified_artifact_is_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            folder = root / "outputs/evaluation_runs/run1"
            folder.mkdir(parents=True)
            out = root / "outputs"
            (out / "evaluation_status.csv").write_text("run_id,status\nrun1,complete\n")
            (out / "current_evaluation_run.txt").write_text("run1\n")
            for manifest, name in [("input_fingerprints.csv", "input.csv"),
                                   ("artifact_fingerprints.csv", "result.csv")]:
                path = out / name
                path.write_text("original")
                with (folder / manifest).open("w") as f:
                    writer = csv.writer(f)
                    writer.writerow(["path", "md5"])
                    writer.writerow([path, hashlib.md5(path.read_bytes()).hexdigest()])
            (root / "config").mkdir()
            (root / "config/manuscript_analysis.csv").write_text("weather_lag_weeks,case_lag_weeks\n8,4\n")
            selection = out / "lag_selection_pre2023"
            selection.mkdir()
            for name in ("s2_climate_lag_sensitivity.csv", "s2_climate_lag_sensitivity_folds.csv"):
                (selection / name).write_text("selected")
            checksum = hashlib.md5(b"selected").hexdigest()
            (selection / "selection_decision.csv").write_text(
                f"status,weather_lag_weeks,case_lag_weeks,summary_md5,folds_md5\ncomplete,8,4,{checksum},{checksum}\n")
            self.assertEqual(module.verify_evaluation(root, ["result.csv"]), "run1")
            (out / "result.csv").write_text("changed")
            with self.assertRaisesRegex(ValueError, "Stale or modified"):
                module.verify_evaluation(root, ["result.csv"])

if __name__ == "__main__":
    unittest.main()
