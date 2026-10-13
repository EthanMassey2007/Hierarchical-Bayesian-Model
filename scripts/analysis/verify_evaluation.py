"""Refuse to regenerate manuscript artifacts from stale or mixed model runs."""
import csv
import hashlib
from pathlib import Path


def verify_evaluation(root: Path, required_artifacts=()):
    output = root / "outputs"
    with (output / "evaluation_status.csv").open() as f:
        status = list(csv.DictReader(f))
    if len(status) != 1 or status[0]["status"] != "complete":
        raise ValueError("A complete evaluation run is required.")
    run_id = status[0]["run_id"]
    if (output / "current_evaluation_run.txt").read_text().strip() != run_id:
        raise ValueError("Evaluation pointer disagrees with completed run.")
    folder = output / "evaluation_runs" / run_id
    paths = set()
    manifests = ["input_fingerprints.csv", "artifact_fingerprints.csv"]
    if (folder / "effect_artifact_fingerprints.csv").exists():
        manifests.append("effect_artifact_fingerprints.csv")
    for name in manifests:
        with (folder / name).open() as f:
            entries = list(csv.DictReader(f))
        if not entries:
            raise ValueError(f"Empty provenance: {name}")
        for row in entries:
            path = Path(row["path"])
            if not path.is_file() or hashlib.md5(path.read_bytes()).hexdigest() != row["md5"]:
                raise ValueError(f"Stale or modified evaluation input/output: {path}")
            paths.add(path.resolve())
    for name in required_artifacts:
        if (output / name).resolve() not in paths:
            raise ValueError(f"Artifact was not recorded in this run: {name}")
    selection_dir = output / "lag_selection_pre2023"
    with (selection_dir / "selection_decision.csv").open() as f:
        decision = list(csv.DictReader(f))
    with (root / "config/manuscript_analysis.csv").open() as f:
        config = list(csv.DictReader(f))
    if len(decision) != 1 or decision[0]["status"] != "complete" or len(config) != 1:
        raise ValueError("Completed lag selection is required.")
    if any(decision[0][key] != config[0][key] for key in ("weather_lag_weeks", "case_lag_weeks")):
        raise ValueError("Model lag differs from validated lag selection.")
    for name, field in [("s2_climate_lag_sensitivity.csv", "summary_md5"),
                        ("s2_climate_lag_sensitivity_folds.csv", "folds_md5")]:
        if hashlib.md5((selection_dir / name).read_bytes()).hexdigest() != decision[0][field]:
            raise ValueError("Lag-selection results changed after validation.")
    return run_id
