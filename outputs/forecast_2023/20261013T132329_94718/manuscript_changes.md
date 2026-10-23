# Minimal manuscript changes for the full-year evaluation

This supersedes the earlier January-only predictive wording and tables. The full-data coefficient estimates, credible intervals, maps and DIC/WAIC were not refit by this forecast run.

1. **Methods: replace the January-only evaluation description with:**

> Retrospective weekly forecasts were evaluated across all 52 weeks of 2023. Each forecast was issued at the start of the target week to predict its coming seven days. A 14-day reporting delay after the end of each source week was assumed. Model parameters and standardization were estimated using eligible observations from 2017 through the week beginning 12 December 2022 and remained fixed throughout 2023. Four-week case and eight-week climate predictors were updated as they became available under this assumption. No 2023 outcome was used as a model-fitting response.

2. **Methods: explain excluded models:**

> M1, M3 and M4 were retained as retrospective association models because they use contemporaneous weather. S5 was excluded from the forecasting comparison because release dates for monthly air passenger data could not be verified. The remaining models and a four-week persistence benchmark were scored on identical municipality-week observations.

3. **Results: replace January-specific rankings and counts with:**

> The common evaluation sample comprised 4,661 municipality-week observations across all 52 weeks of 2023. Among the INLA models, S9 had the lowest WAPE (0.4212) and S9 had the lowest RMSE (37.5871). The four-week persistence benchmark had WAPE 0.4474 and RMSE 43.1027.

4. **Tables and figures:** use `forecast_table.tex` and `forecast_comparison.png` from this verified run for the predictive comparison. Remove January-only prediction columns from the earlier tables, or explicitly label them as a supplementary historical sensitivity analysis. Do not combine unavailable-predictor models with the forecast ranking. Keep descriptive DIC/WAIC in their own table with identical-response comparison groups.

5. **Discussion, abstract and conclusion:** use the full-year rankings above rather than the earlier S6 or January S10 winner. Compare S2/S6/S8 and S10/S11 using these results before making spatial-versus-temporal claims. A lowest DIC/WAIC does not establish superior inference or forecasting. The forecast ranking does not change the descriptive evidence for conditional associations. S9 is the municipal-temperature model; its WAPE advantage over M5 is small and should not be called statistically significant without a suitable uncertainty analysis. In this full-year comparison, S8 outperforms S6, and S6 outperforms S2, on both WAPE and RMSE. S10 and S11 perform worse than those rainfall-spatial models under the frozen-parameter protocol. These statements replace the corresponding January-only claims.

6. **Limitations: add:**

> This evaluation used retrospectively downloaded data rather than archived real-time vintages. The assumed reporting delay does not establish that final case counts or climate values were available at the corresponding issue dates; later revisions may affect performance. Static covariate availability and consistency of source week definitions also require confirmation. The full-year evaluation was specified after earlier 2023 results had been inspected and should not be considered an untouched external test.

7. **Unchanged:** the eight-week climate lag selected using pre-2023 validation, four-week case lag, corrected joint-posterior effect intervals, and cautions about untested mechanisms. The earlier lag-selection validation did not impose this additional reporting-delay embargo; do not claim it selected the optimal lag specifically under the new delay assumption.
