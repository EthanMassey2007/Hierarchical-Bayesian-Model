# Research outputs

## Current results

| Artifact | Role |
| --- | --- |
| `forecast_2023/CURRENT` | Identifier of the completed full-year forecast run. |
| `forecast_2023/<run>/report.md` | Forecast results, coverage, and interpretation limits. |
| `forecast_2023/<run>/independent_audit.json` | Recomputed metrics and provenance checks. |
| `forecast_2023/<run>/stability_audit.json` | Extreme-forecast screen; inspect S10 and S11. |
| `current_evaluation_run.txt` | Identifier of the descriptive evaluation run. |
| `evaluation_runs/<run>/` | Descriptive comparison provenance and predictions. |
| `lag_selection_pre2023/selection_decision.csv` | Completed climate-lag selection. |
| `corrected_analysis/STATUS.json` | Status of the corrected analysis pipeline. |

Run identifiers are pointers, not guarantees: rerun the appropriate audits before
using results. Numerical CSVs and provenance manifests should be regenerated
through their scripts, not edited manually.

## Figures and historical runs

Figure subdirectories contain descriptive maps, comparisons, rainfall-effect
plots, and manuscript working figures. Check each figure's data source against
the current run before submission. A figure's presence or filename does not
establish that it reflects the corrected analysis.

Older run directories and root-level summaries are retained for traceability.
January-only metrics and figures do not represent full-year forecast performance.
Local `archives/` snapshots are ignored by Git. The singular `../output/` and
`../tmp/` directories contain working documents and previews, not authoritative
model outputs.
