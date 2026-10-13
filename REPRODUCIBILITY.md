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
Training responses end on 12 December 2022 under the explicit availability policy.
The year is processed in a batch because parameters are frozen; it is equivalent
to evaluating the fixed posterior with each week's available lagged predictors.
It is not weekly parameter refitting or a January-issued annual forecast.

## Descriptive fits and lag selection

The eight-week climate lag was selected using 2020–2022 validation and is frozen
for the full-year comparison. The four-week case lag is unchanged. To reproduce
that separate lag-selection analysis use `make lag-sensitivity`; see its recorded
selection decision and data hashes. It did not impose the new reporting-delay
embargo, so do not claim it optimized the lag for this exact delay assumption.

`make descriptive-results` runs the earlier 17-model full-data fits and their
January-only diagnostic evaluation. These outputs do not replace full-year
forecast scores. DIC/WAIC are compared only within identical fitted-response
samples. Full-data coefficient intervals and maps are descriptive, not forecasts.

## Limits to reproducibility and release

[The forecast protocol](scripts/forecast/PROTOCOL.md) specifies the information
cutoffs and assumptions. [Data availability](DATA_AVAILABILITY.md) lists sources.
[Publication readiness](PUBLICATION_READINESS.md) records the unresolved source
calendar, data-vintage and redistribution questions. The raw extraction/merge
pipeline is not included; the analysis-ready CSV is a fixed input. Do not claim
an end-to-end recreation from original provider releases or zero real-time
revision leakage without those additional records.
