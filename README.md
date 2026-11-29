# Hierarchical Bayesian Dengue Modeling in Rio de Janeiro

R-INLA models of weekly municipal dengue counts in Rio de Janeiro, with
non-spatial baselines, spatial dependence, mobility covariates, and varying
climate effects. The repository contains the analysis panel, model code,
validation tests, and recorded results. Python/PyMC implementations are earlier
prototypes; the current comparison uses R-INLA.

## Start here

- [Reproducibility](REPRODUCIBILITY.md): environment, checks, and execution order.
- [Review status](docs/review_status.md): verified results and remaining limitations.
- [Forecast protocol](scripts/forecast/PROTOCOL.md): prediction target, information cutoffs, and scoring.
- [Data availability](DATA_AVAILABILITY.md) and [reconstruction methods](data_sources/README.md): sources and processing.
- [Output index](outputs/README.md): current results and historical artifacts.

## Current analysis

The corrected panel uses InfoDengue Sunday reporting dates and observed dekadal
rainfall allocated to weekly intervals. The configured climate lag is **five
weeks**, selected on 2020–2022 validation; the case lag is **four weeks**.
Configuration is recorded in `config/manuscript_analysis.csv` and
`scripts/forecast/protocol.csv`.

The full-year retrospective forecast comparison evaluates 13 models and a
four-week persistence benchmark on 4,612 common municipality-week observations
across all 52 target weeks of 2023. Parameters and scalers are frozen before the
first forecast; available lagged predictors update each week. The prediction
horizon is one week. Reporting availability assumes a 14-day delay.

The current forecast run is identified by `outputs/forecast_2023/CURRENT`.
Its report contains metrics, coverage, and limitations. S10 and S11 produce
extreme forecasts and require scientific review; they remain in the comparison.
An arithmetic/provenance audit does not establish forecast plausibility.

Full-data association fits, coefficient maps, DIC/WAIC, and January-only
prediction diagnostics are a separate analysis. They must not be substituted
for the full-year forecast results. Historical data vintages are unavailable,
so this evaluation does not establish real-time forecasting performance.

## Repository layout

| Location | Contents |
| --- | --- |
| `config/` | Selected manuscript analysis settings. |
| `data/` | Analysis panel, geographic inputs, and covariate tables. |
| `data_sources/` | Reconstruction methods and manifest; raw downloads are local. |
| `models/r_inla/baseline/` | M0–M5 non-spatial models. |
| `models/r_inla/spatial/` | S1–S11, lag selection, diagnostics, and maps. |
| `models/pymc/` | Historical Python prototypes. |
| `scripts/data/` | Download, reconstruction, and validation code. |
| `scripts/forecast/` | Full-year forecast runner, protocol, audits, and tests. |
| `scripts/analysis/` | Shared analysis functions, descriptive evaluation, and tests. |
| `scripts/figures/` | Plotting and manuscript figure scripts. |
| `outputs/` | Recorded analyses and generated research artifacts. |
| `docs/` | Review status and historical development notes. |

`output/`, `tmp/`, and `local_only/` are local working areas, excluded from
Git archive exports. Research results use the plural `outputs/` directory.

## Review without refitting

Run from the repository root, with the required R packages installed:

```sh
make check
make forecast-check
make forecast-audit
python3 scripts/forecast/audit_stability.py
```

These commands check syntax, analysis invariants, leakage guards, and recorded
forecast results. The R tests include small synthetic fits. They do not rerun
the full study. See [reproducibility](REPRODUCIBILITY.md) for dependency setup,
data-source validation, and complete refitting commands.

## Model families

| Models | Purpose |
| --- | --- |
| M0–M5 | Non-spatial baseline and covariate/lag comparisons. |
| S1–S2 | Spatial structure and neighboring lagged cases. |
| S3–S5 | Distance, road/fluvial, and air-mobility sensitivity analyses. |
| S6–S9 | Regional or municipal rainfall/temperature effects. |
| S10–S11 | Temporal and additive municipal-plus-temporal rainfall effects. |

M1, M3, and M4 use contemporaneous weather and are excluded from forecast ranking.
S5 is excluded because air-passenger release dates are unverified. These models
remain available for descriptive analyses.

## Sharing and citation

Source citations are in [references.bib](references.bib). Redistribution terms
and some static-input provenance still need confirmation; no repository-wide
license has been assigned. Review access does not establish permission to
redistribute upstream datasets.

The [historical notes](docs/historical_notes.md) retain earlier model explanations
and development context. Their old results are not the current comparison.
