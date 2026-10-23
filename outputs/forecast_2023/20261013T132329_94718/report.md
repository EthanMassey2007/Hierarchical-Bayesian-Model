# Full-year 2023 retrospective forecast results

Verified run: `20261013T132329_94718`. Independent audit: **passed**.

All models use the same **4,661 municipality-week observations**, spanning **52 weeks** and 92 municipalities. Weekly coverage ranges from 81 to 92 municipalities. Missing covariates exclude some rows.

Among INLA models, **S9 has the lowest WAPE** and **S9 the lowest RMSE**. Including the persistence benchmark, the lowest WAPE is achieved by **S9**.

| Model | Description | WAPE | RMSE | MAE | R² |
|---|---|---:|---:|---:|---:|
| S9 | Municipal temperature slopes | 0.4212 | 37.5871 | 9.2389 | 0.8805 |
| M5 | M2 plus lagged cases | 0.4286 | 39.4796 | 9.4029 | 0.8682 |
| S1 | M5 plus spatial structure | 0.4289 | 39.5593 | 9.4081 | 0.8676 |
| S8 | Municipal rainfall slopes | 0.4416 | 40.7203 | 9.6877 | 0.8597 |
| Persistence4 | Four-week persistence benchmark | 0.4474 | 43.1027 | 9.8151 | 0.8429 |
| S7 | Regional temperature slopes | 0.4504 | 40.5811 | 9.8803 | 0.8607 |
| S6 | Regional rainfall slopes | 0.4542 | 42.7134 | 9.9635 | 0.8457 |
| S2 | S1 plus neighbor case lag | 0.4648 | 46.1038 | 10.1975 | 0.8202 |
| S4 | Road/fluvial connectivity sensitivity | 0.4657 | 46.3631 | 10.2163 | 0.8182 |
| S3 | Distance-weighted case lag | 0.4664 | 42.3934 | 10.2316 | 0.8480 |
| S11 | Municipal and temporal rainfall slopes | 0.5472 | 59.6455 | 12.0043 | 0.6991 |
| S10 | Temporal rainfall slope | 0.7994 | 113.0724 | 17.5369 | -0.0815 |
| M2 | Lagged climate and IDHM | 0.8566 | 95.6133 | 18.7916 | 0.2267 |
| M0 | Intercept and municipality/week/year effects | 0.8574 | 95.0818 | 18.8086 | 0.2353 |

Forecasts are issued at the beginning of each target week for its coming seven days. Parameters and scalers remain frozen; training responses end on the week beginning 12 December 2022 under the assumed 14-day reporting delay. Lagged inputs update weekly. Climate and case lags remain eight and four weeks respectively.

M1, M3 and M4 use contemporaneous weather and are excluded from forecast ranking. S5 is excluded because the release dates of monthly air passenger totals are unverified. Their full-data association analyses remain separate.

**Limitations:** The input data were downloaded after 2023, without historical release vintages. The 14-day reporting delay and availability of static covariates are assumptions. This is retrospective validation, not proof of zero real-time leakage. The original source week convention and raw-data construction also require provenance confirmation. 2023 had already been inspected before this expanded evaluation was specified.

The ranks describe observed errors in this evaluation; they do not establish statistically significant superiority. Full-data DIC/WAIC describe separate fits and are not forecast scores. Previously generated January-only rankings and figures must not be presented as these full-year results.

[Quarterly metrics](quarterly_metrics.csv) · [Coverage audit](coverage.csv) · [Independent audit](independent_audit.json)
