# Full-year 2023 retrospective forecast results

**FORECAST STABILITY REVIEW REQUIRED:** S10, S11 produced extreme predictions. The numerical audit verifies arithmetic, not forecast stability. Retain these failures in the primary comparison; do not interpret them as acceptable forecasts.

Verified run: `20261023T143228_93184`. Independent audit: **passed**.

All models use the same **4,612 municipality-week observations**, spanning **52 weeks** and 91 municipalities. Weekly coverage ranges from 80 to 91 municipalities. Missing covariates exclude some rows.

Among INLA models, **S1 has the lowest WAPE** and **S1 the lowest RMSE**. Including the persistence benchmark, the lowest WAPE is achieved by **S1**.

| Model | Description | WAPE | RMSE | MAE | R² |
|---|---|---:|---:|---:|---:|
| S1 | M5 plus spatial structure | 0.4335 | 42.1781 | 9.6025 | 0.8510 |
| M5 | M2 plus lagged cases | 0.4338 | 42.2732 | 9.6093 | 0.8504 |
| S9 | Municipal temperature slopes | 0.4407 | 43.5583 | 9.7629 | 0.8411 |
| Persistence4 | Four-week persistence benchmark | 0.4470 | 43.3276 | 9.9013 | 0.8428 |
| S7 | Regional temperature slopes | 0.4648 | 47.0343 | 10.2964 | 0.8148 |
| S8 | Municipal rainfall slopes | 0.4683 | 48.6934 | 10.3732 | 0.8015 |
| S6 | Regional rainfall slopes | 0.4730 | 50.6911 | 10.4788 | 0.7849 |
| S3 | Distance-weighted case lag | 0.4761 | 47.9214 | 10.5477 | 0.8077 |
| S2 | S1 plus neighbor case lag | 0.4806 | 55.8112 | 10.6472 | 0.7392 |
| S4 | Road/fluvial connectivity sensitivity | 0.4862 | 57.6756 | 10.7705 | 0.7215 |
| M2 | Lagged climate and IDHM | 0.8563 | 95.4690 | 18.9695 | 0.2369 |
| M0 | Intercept and municipality/week/year effects | 0.8568 | 95.5592 | 18.9806 | 0.2354 |
| S10 | Temporal rainfall slope | 19.8966 | 23294.6494 | 440.7631 | -45433.4770 |
| S11 | Municipal and temporal rainfall slopes | 22.5045 | 24786.4199 | 498.5336 | -51438.9787 |

Forecasts are issued at the beginning of each target week for its coming seven days. Parameters and scalers remain frozen; training responses end on the week beginning 2022-12-11 under the assumed 14-day reporting delay. Lagged inputs update weekly. Climate and case lags are 5 and four weeks respectively.

M1, M3 and M4 use contemporaneous weather and are excluded from forecast ranking. S5 is excluded because the release dates of monthly air passenger totals are unverified. Their full-data association analyses remain separate.

**Limitations:** The input data were downloaded after 2023, without historical release vintages. The 14-day reporting delay and availability of static covariates are assumptions. This is retrospective validation, not proof of zero real-time leakage. The original source rainfall totals are allocated uniformly within dekads and aggregated to verified source reporting weeks. 2023 had already been inspected before this expanded evaluation was specified.

The ranks describe observed errors in this evaluation; they do not establish statistically significant superiority. Full-data DIC/WAIC describe separate fits and are not forecast scores. Previously generated January-only rankings and figures must not be presented as these full-year results.

[Quarterly metrics](quarterly_metrics.csv) · [Coverage audit](coverage.csv) · [Independent audit](independent_audit.json)
