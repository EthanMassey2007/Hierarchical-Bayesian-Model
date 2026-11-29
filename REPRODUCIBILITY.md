# Reproducing the manuscript analyses

The publication comparison uses R-INLA for the non-spatial and spatial models.
Python/PyMC files are historical prototypes, not the current manuscript pipeline.

## Full-year forecasts

From the repository root, with R and Python 3.10 or later installed:

```sh
make setup-r
make forecast-check
make forecast-2023
make forecast-audit
make manuscript-report
```

The audit and text/table report use only the Python standard library. R packages
are INLA, data.table, arrow, Matrix, stringi, sf and ggplot2. The installer installs
missing packages; it does not recreate exact historical versions. Compare with
`outputs/forecast_2023/<run>/R_session.txt` and `R_package_versions.csv` before
interpreting small numerical differences between platforms or INLA releases.

Optional plotting requires matplotlib:

```sh
python3 scripts/forecast/report.py --plot
```

Each run creates a new directory under `outputs/forecast_2023/`. `CURRENT` advances
only after all 13 models succeed, common scoring covers all 52 weeks, and source
and data hashes remain unchanged. A failed or partial run is not a valid result.
The independent audit rejects changed source/data and changed prediction outputs.
Do not manually edit result CSVs. Re-run the analysis after fitting inputs change.

The directory includes the protocol, source snapshot, training observations,
training-only scalers, source/issue-date checks, per-model predictions, identical
common scoring rows, coverage exclusions, quarterly/weekly results, and a
four-week persistence benchmark. No 2023 outcome is an INLA fitting response.
Training responses end on the week beginning 11 December 2022 under the explicit availability policy.
The year is processed in a batch because parameters are frozen; it is equivalent
to evaluating the fixed posterior with each week's available lagged predictors.
It is not weekly parameter refitting or a January-issued annual forecast.

## Descriptive fits and lag selection

The five-week climate lag was selected using 2020–2022 validation and is frozen
for the full-year comparison. The four-week case lag is unchanged. To reproduce
the lag-selection analysis and apply its verified winner before fitting:

```sh
make lag-sensitivity
python3 scripts/analysis/finalize_lag_selection.py --apply
```

The corrected selection uses the same assumed 14-day case-reporting delay.
Changing the selected configuration requires rerunning the forecast and
descriptive analyses; existing manifests reject changed inputs.

`make descriptive-results` runs the earlier 17-model full-data fits and their
January-only diagnostic evaluation. These outputs do not replace full-year
forecast scores. DIC/WAIC are compared only within identical fitted-response
samples. Full-data coefficient intervals and maps are descriptive, not forecasts.

## Limits to reproducibility and release

[The forecast protocol](scripts/forecast/PROTOCOL.md) specifies the information
cutoffs and assumptions. [Data availability](DATA_AVAILABILITY.md) lists sources.
[Review status](docs/review_status.md) records remaining provenance and release
questions. Reconstruction scripts are included, but raw downloads are not
bundled. `make rebuild-data` fetches case inputs and builds a candidate panel;
it also requires the HDX rainfall source described in `data_sources/README.md`.
It does not replace `data/complete_combined_datasets.csv` automatically. Current
provider responses can differ from the recorded October 2026 download.

With the original raw files available, validate the recorded reconstruction:

```sh
python3 scripts/data/validate_panel.py
```

## Environment and review checks

`requirements.txt` pins the Python prototype dependencies. It is not a lockfile
for the recorded R-INLA analysis. The current forecast directory contains
`R_session.txt` and `R_package_versions.csv`; `outputs/analysis_python_versions.json`
records a separate Python environment. These records do not replace a tested
clean-machine environment restoration.

Before refitting, run:

```sh
make check
make forecast-check
make forecast-audit
python3 scripts/forecast/audit_stability.py
```

`make check` covers Python/R parsing, descriptive-analysis tests, and panel
reconstruction unit tests. `make forecast-check` adds forecast leakage and audit
tests. The stability screen reports extreme predictions without changing them.
A `review_required` status is a scientific issue to resolve or report, even when
the independent numerical audit passes.
