# Corrected common-sample evaluation

Run: `20261023T143743_64879`

Shared climate lag: **5 weeks**, selected by pooled WAPE using validation years 2020–2022. The case lag remains four weeks.

All 17 models were trained on available 2017–2022 observations and scored on the same **320 municipality-week observations** (80 municipalities), dated **2023-01-01 to 2023-01-22**.

The previous cross-model predictive metrics used unequal observation sets and must be replaced. Model-specific training samples still differ; this comparison evaluates fitted pipelines, rather than isolating the effect of a feature on an identical training cohort.

## Replacement predictive metrics

| Model | MAE | RMSE | WAPE | R² | N |
|---|---:|---:|---:|---:|---:|
| M0 | 6.5629 | 16.8344 | 0.6966 | 0.7067 | 320 |
| M1 | 6.6647 | 17.8834 | 0.7074 | 0.6690 | 320 |
| M2 | 6.7191 | 18.7435 | 0.7131 | 0.6364 | 320 |
| M3 | 6.6620 | 17.7662 | 0.7071 | 0.6733 | 320 |
| M4 | 4.7287 | 12.8546 | 0.5019 | 0.8290 | 320 |
| M5 | 4.2476 | 10.9460 | 0.4508 | 0.8760 | 320 |
| S1 | 4.2451 | 10.9368 | 0.4506 | 0.8762 | 320 |
| S2 | 4.0316 | 10.1207 | 0.4279 | 0.8940 | 320 |
| S3 | 4.2276 | 10.9111 | 0.4487 | 0.8768 | 320 |
| S4 | 4.0216 | 10.0860 | 0.4268 | 0.8947 | 320 |
| S5 | 4.0002 | 10.0323 | 0.4246 | 0.8958 | 320 |
| S6 | 4.1531 | 10.4062 | 0.4408 | 0.8879 | 320 |
| S7 | 4.2934 | 11.0290 | 0.4557 | 0.8741 | 320 |
| S8 | 4.3620 | 11.1352 | 0.4630 | 0.8717 | 320 |
| S9 | 4.4416 | 11.6522 | 0.4714 | 0.8595 | 320 |
| S10 | 4.0651 | 10.1764 | 0.4314 | 0.8928 | 320 |
| S11 | 4.2213 | 10.3429 | 0.4480 | 0.8893 | 320 |

Lowest common-sample WAPE: **S5**. Lowest common-sample RMSE: **S5**.

## Information-criterion comparison groups

DIC and WAIC came from separate full-data descriptive fits. Compare these criteria only within groups having identical fitted response observations.

- fit_1: R_M0; 33580 fitted observations.
- fit_2: R_M1; 31340 fitted observations.
- fit_3: R_M2, R_M5, S1, S2, S3, S4, S5, S6, S7, S8, S9, S10, S11; 30885 fitted observations.
- fit_4: R_M3; 31849 fitted observations.
- fit_5: R_M4; 30990 fitted observations.

## Sample exclusions

| Model | Eligible January rows | Shared rows | Excluded |
|---|---:|---:|---:|
| R_M0 | 368 | 320 | 48 |
| R_M1 | 320 | 320 | 0 |
| R_M2 | 360 | 320 | 40 |
| R_M3 | 320 | 320 | 0 |
| R_M4 | 320 | 320 | 0 |
| R_M5 | 360 | 320 | 40 |
| S1 | 360 | 320 | 40 |
| S2 | 360 | 320 | 40 |
| S3 | 360 | 320 | 40 |
| S4 | 360 | 320 | 40 |
| S5 | 360 | 320 | 40 |
| S6 | 360 | 320 | 40 |
| S7 | 360 | 320 | 40 |
| S8 | 360 | 320 | 40 |
| S9 | 360 | 320 | 40 |
| S10 | 360 | 320 | 40 |
| S11 | 360 | 320 | 40 |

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
