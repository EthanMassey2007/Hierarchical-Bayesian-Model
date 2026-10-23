#!/usr/bin/env python3
"""Validate a completed pre-2023 sensitivity run and record its decision."""
import csv
import hashlib
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "outputs/lag_selection_pre2023"


def read(path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def main(apply=False):
    summary_path = OUT / "s2_climate_lag_sensitivity.csv"
    folds_path = OUT / "s2_climate_lag_sensitivity_folds.csv"
    rows, folds = read(summary_path), read(folds_path)
    snapshot = OUT / "source_snapshot/data_fingerprints.csv"
    if snapshot.exists():
        for entry in read(snapshot):
            if hashlib.md5(Path(entry["path"]).read_bytes()).hexdigest() != entry["md5"]:
                raise ValueError("Input data changed during lag selection.")
    candidates = set(range(4, 21))
    expected = {(lag, year) for lag in candidates for year in range(2020, 2023)}
    actual = [(int(r["climate_lag_weeks"]), int(r["validation_year"])) for r in folds]
    if set(actual) != expected or len(actual) != len(expected):
        raise ValueError("Incomplete pre-2023 sensitivity grid.")
    if len(rows) != len(candidates) or {int(r["climate_lag_weeks"]) for r in rows} != candidates:
        raise ValueError("Incomplete candidate summaries.")
    for row in rows:
        if row["validation_years"] != "2020,2021,2022" or row.get("error", ""):
            raise ValueError("Invalid selection period or failed candidate.")
        fs = [f for f in folds if f["climate_lag_weeks"] == row["climate_lag_weeks"]]
        for f in fs:
            if f.get("error", "") or int(f["train_year_end"]) >= int(f["validation_year"]):
                raise ValueError("Failed or leaking validation fold.")
        n = sum(int(f["test_rows"]) for f in fs)
        cases = sum(float(f["test_cases_sum"]) for f in fs)
        wape = sum(float(f["test_abs_error_sum"]) for f in fs) / cases
        rmse = math.sqrt(sum(float(f["test_sq_error_sum"]) for f in fs) / n)
        if not math.isclose(wape, float(row["cv_wape"]), rel_tol=1e-10) or not math.isclose(rmse, float(row["cv_rmse"]), rel_tol=1e-10):
            raise ValueError("Summary does not reproduce from fold error totals.")
    for year in range(2020, 2023):
        fs = [f for f in folds if int(f["validation_year"]) == year]
        for field in ("train_rows", "test_rows", "test_cases_sum"):
            if len({f[field] for f in fs}) != 1:
                raise ValueError("Unequal candidate validation samples.")
    best = min(rows, key=lambda r: (float(r["cv_wape"]), float(r["cv_rmse"]), int(r["climate_lag_weeks"])))
    config = read(ROOT / "config/manuscript_analysis.csv")[0]
    if int(config["case_lag_weeks"]) != 4:
        raise ValueError("Case lag differs from the four-week selection protocol.")
    if apply:
        config["weather_lag_weeks"] = best["climate_lag_weeks"]
        with (ROOT / "config/manuscript_analysis.csv").open("w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=config)
            writer.writeheader(); writer.writerow(config)
        protocol_path = ROOT / "scripts/forecast/protocol.csv"
        protocol = read(protocol_path)[0]
        protocol["weather_lag_weeks"] = best["climate_lag_weeks"]
        with protocol_path.open("w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=protocol)
            writer.writeheader(); writer.writerow(protocol)
    if int(best["climate_lag_weeks"]) != int(config["weather_lag_weeks"]):
        raise ValueError(f"Selected {best['climate_lag_weeks']} weeks; update config and rerun models.")
    decision = dict(weather_lag_weeks=best["climate_lag_weeks"], case_lag_weeks=4,
                    validation_years="2020,2021,2022", selection_metric="cv_wape",
                    cv_wape=best["cv_wape"], cv_rmse=best["cv_rmse"], status="complete",
                    summary_md5=hashlib.md5(summary_path.read_bytes()).hexdigest(),
                    folds_md5=hashlib.md5(folds_path.read_bytes()).hexdigest(),
                    panel_md5=hashlib.md5((ROOT / "data/complete_combined_datasets.csv").read_bytes()).hexdigest())
    with (OUT / "selection_decision.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=decision)
        writer.writeheader()
        writer.writerow(decision)
    print(f"Verified fresh pre-2023 selection: {best['climate_lag_weeks']} weeks.")

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--apply", action="store_true", help="Apply the verified pre-2023 winner to both configurations")
    main(parser.parse_args().apply)
