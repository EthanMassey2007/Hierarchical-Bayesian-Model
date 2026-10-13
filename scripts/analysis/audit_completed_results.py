#!/usr/bin/env python3
"""Independently reproduce every aggregate metric from the saved row predictions."""
import csv
import json
import hashlib
import math
from pathlib import Path
from verify_evaluation import verify_evaluation

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "outputs"


def read(path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def main():
    run = verify_evaluation(ROOT, ["all_model_results_table.csv"])
    folder = OUT / "evaluation_runs" / run
    table = read(OUT / "all_model_results_table.csv")
    predictions = read(folder / "common_test_predictions.csv")
    reference = {(r["municipio"], r["date"]): float(r["cases"])
                 for r in read(folder / "common_test_observations.csv")}
    status = read(folder / "run_status.csv")
    if len(table) != 17 or len(status) != 17 or any(r["status"] != "ok" for r in status):
        raise ValueError("Incomplete model run.")
    for row in table:
        rows = [r for r in predictions if r["model"] == row["model"]]
        keys = [(r["municipio"], r["date"]) for r in rows]
        if len(set(keys)) != len(keys) or set(keys) != set(reference):
            raise ValueError("Unequal or duplicate prediction rows.")
        actual = [float(r["cases"]) for r in rows]
        fitted = [float(r["predicted_cases"]) for r in rows]
        if any(reference[k] != y for k, y in zip(keys, actual)):
            raise ValueError("Inconsistent response counts.")
        if any(not math.isfinite(p) or p < 0 for p in fitted):
            raise ValueError("Invalid prediction.")
        errors = [y-p for y,p in zip(actual,fitted)]
        n = len(rows)
        mean = sum(actual)/n
        ss = sum(e*e for e in errors)
        metrics = dict(mae=sum(abs(e) for e in errors)/n,
                       rmse=math.sqrt(ss/n),
                       wape=sum(abs(e) for e in errors)/sum(actual),
                       r2=1-ss/sum((y-mean)**2 for y in actual))
        for field, value in metrics.items():
            if not math.isclose(value, float(row[field]), rel_tol=1e-10, abs_tol=1e-10):
                raise ValueError(f"Incorrect {field}: {row['model']}")
    intervals = []
    for path in OUT.glob("*.csv"):
        if not any(s in path.name for s in ("full_effects", "s8_rainfall_municipality_effects", "s9_temperature_municipality_effects", "s10_rainfall_time_effects", "spacetime_time_effects", "spacetime_municipality_effects", "spacetime_combined_effects")):
            continue
        rows = read(path)
        for row in rows:
            for climate in ("rainfall", "temperature"):
                key = climate + "_effect_q025"
                if key not in row:
                    continue
                lo, hi = float(row[key]), float(row[climate+"_effect_q975"])
                if not math.isfinite(lo) or not math.isfinite(hi) or lo > hi:
                    raise ValueError(f"Invalid interval: {path}")
        intervals.append(path.name)
    effect_paths = sorted(set(OUT.glob("*_fixed_effects.csv")) |
                          set(OUT.glob("*_full_effects.csv")) |
                          {OUT / name for name in intervals})
    with (folder / "effect_artifact_fingerprints.csv").open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["path", "md5"])
        for path in effect_paths:
            writer.writerow([str(path), hashlib.md5(path.read_bytes()).hexdigest()])
    result = dict(run_id=run, models_checked=len(table), metrics_checked=4*len(table),
                  common_observations=len(reference), municipalities=len({k[0] for k in reference}),
                  dates=sorted({k[1] for k in reference}), interval_files_checked=intervals,
                  result="passed")
    (OUT / "completed_results_audit.json").write_text(json.dumps(result, indent=2)+"\n")
    print(json.dumps(result, indent=2))

if __name__ == "__main__":
    main()
