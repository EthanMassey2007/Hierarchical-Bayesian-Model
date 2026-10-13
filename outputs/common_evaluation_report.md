# Corrected common-sample evaluation

Run: `20261013T125407_72383`

Shared climate lag: **8 weeks**, selected by pooled WAPE using validation years 2020–2022. The case lag remains four weeks.

All 17 models were trained on available 2017–2022 observations and scored on the same **324 municipality-week observations** (81 municipalities), dated **2023-01-02 to 2023-01-23**.

The previous cross-model predictive metrics used unequal observation sets and must be replaced. Model-specific training samples still differ; this comparison evaluates fitted pipelines, rather than isolating the effect of a feature on an identical training cohort.

## Replacement predictive metrics

| Model | MAE | RMSE | WAPE | R² | N |
|---|---:|---:|---:|---:|---:|
| M0 | 6.5127 | 16.8963 | 0.6992 | 0.7011 | 324 |
| M1 | 6.5820 | 17.7422 | 0.7066 | 0.6704 | 324 |
| M2 | 6.7913 | 19.8798 | 0.7291 | 0.5862 | 324 |
| M3 | 6.5953 | 17.7689 | 0.7080 | 0.6694 | 324 |
| M4 | 4.5614 | 12.4368 | 0.4897 | 0.8381 | 324 |
| M5 | 4.4813 | 12.4469 | 0.4811 | 0.8378 | 324 |
| S1 | 4.5572 | 12.7587 | 0.4892 | 0.8296 | 324 |
| S2 | 4.2961 | 11.7493 | 0.4612 | 0.8555 | 324 |
| S3 | 4.4965 | 12.5033 | 0.4827 | 0.8363 | 324 |
| S4 | 4.2455 | 11.5662 | 0.4558 | 0.8599 | 324 |
| S5 | 4.2702 | 11.6738 | 0.4584 | 0.8573 | 324 |
| S6 | 4.3305 | 11.8626 | 0.4649 | 0.8527 | 324 |
| S7 | 4.4084 | 11.9415 | 0.4733 | 0.8507 | 324 |
| S8 | 5.1204 | 14.4263 | 0.5497 | 0.7821 | 324 |
| S9 | 4.4849 | 12.1120 | 0.4815 | 0.8464 | 324 |
| S10 | 4.0664 | 9.9887 | 0.4366 | 0.8955 | 324 |
| S11 | 4.3213 | 11.2112 | 0.4639 | 0.8684 | 324 |

Lowest common-sample WAPE: **S10**. Lowest common-sample RMSE: **S10**.

## Information-criterion comparison groups

DIC and WAIC came from separate full-data descriptive fits. Compare these criteria only within groups having identical fitted response observations.

- fit_1: R_M0; 33488 fitted observations.
- fit_2: R_M1; 31588 fitted observations.
- fit_3: R_M2, R_M5, S1, S2, S3, S4, S5, S6, S7, S8, S9, S10, S11; 30761 fitted observations.
- fit_4: R_M3; 32111 fitted observations.
- fit_5: R_M4; 31143 fitted observations.

## Sample exclusions

| Model | Eligible January rows | Shared rows | Excluded |
|---|---:|---:|---:|
| R_M0 | 368 | 324 | 44 |
| R_M1 | 324 | 324 | 0 |
| R_M2 | 364 | 324 | 40 |
| R_M3 | 324 | 324 | 0 |
| R_M4 | 324 | 324 | 0 |
| R_M5 | 364 | 324 | 40 |
| S1 | 364 | 324 | 40 |
| S2 | 364 | 324 | 40 |
| S3 | 364 | 324 | 40 |
| S4 | 364 | 324 | 40 |
| S5 | 364 | 324 | 40 |
| S6 | 364 | 324 | 40 |
| S7 | 364 | 324 | 40 |
| S8 | 364 | 324 | 40 |
| S9 | 364 | 324 | 40 |
| S10 | 364 | 324 | 40 |
| S11 | 364 | 324 | 40 |

## Manuscript implications

- Replace all predictive metrics and rankings using the table above.
- Replace lag-selection claims and all affected climate-lag references; see manuscript_changes.md and manuscript_replacement_tables.tex.
- Effect credible intervals use joint posterior draws, preserving covariance between coefficients; they are not predictive intervals.
- Report the evaluation correction transparently: 2023 outcomes had already been inspected before the protocol was corrected.
- Describe a four-week January 2023 evaluation, not a full-year or two-year holdout.
- Do not compare DIC/WAIC across different fitted-response groups.
- Keep full-data rainfall-effect maps and fitted-value figures distinct from held-out prediction.
- Models using contemporaneous weather condition on observed weather; this is not an operational weather forecast evaluation.
- Broader seasonal and epidemic generalization requires a separate rolling-origin evaluation.
