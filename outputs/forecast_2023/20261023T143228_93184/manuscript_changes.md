# Minimal manuscript changes for the full-year evaluation

**Review required:** S10, S11 exhibit extreme extrapolation. Diagnose posterior uncertainty before finalizing their interpretation. Any modified forecast rule assessed after seeing 2023 is a post-hoc sensitivity analysis.

This supersedes the earlier January-only predictive wording and tables. The full-data coefficient estimates, credible intervals, maps and DIC/WAIC were not refit by this forecast run.

1. **Methods: replace the January-only evaluation description with:**

> Retrospective weekly forecasts were evaluated across all 52 weeks of 2023. Each forecast was issued at the start of the target week to predict its coming seven days. A 14-day reporting delay after the end of each source week was assumed. Model parameters and standardization were estimated using eligible observations from 2017 through the week beginning 2022-12-11 and remained fixed throughout 2023. Four-week case and 5-week climate predictors were updated as they became available under this assumption. No 2023 outcome was used as a model-fitting response.

2. **Methods: explain excluded models:**

> M1, M3 and M4 were retained as retrospective association models because they use contemporaneous weather. S5 was excluded from the forecasting comparison because release dates for monthly air passenger data could not be verified. The remaining models and a four-week persistence benchmark were scored on identical municipality-week observations.

3. **Results: replace January-specific rankings and counts with:**

> The common evaluation sample comprised 4,612 municipality-week observations across all 52 weeks of 2023. Among the INLA models, S1 had the lowest WAPE (0.4335) and S1 had the lowest RMSE (42.1781). The four-week persistence benchmark had WAPE 0.4470 and RMSE 43.3276.

4. **Tables and figures:** use `forecast_table.tex` and `forecast_comparison.png` from this verified run for the predictive comparison. Remove January-only prediction columns from the earlier tables, or explicitly label them as a supplementary historical sensitivity analysis. Do not combine unavailable-predictor models with the forecast ranking. Keep descriptive DIC/WAIC in their own table with identical-response comparison groups.

5. **Discussion, abstract and conclusion:** use the full-year rankings above rather than the earlier S6 or January S10 winner. Compare S2/S6/S8 and S10/S11 using these results before making spatial-versus-temporal claims. A lowest DIC/WAIC does not establish superior inference or forecasting. Reassess all spatial and temporal interpretations using the corrected data and the newly fitted descriptive models; old coefficient maps and rankings are superseded.

6. **Limitations: add:**

> This evaluation used retrospectively downloaded data rather than archived real-time vintages. The assumed reporting delay does not establish that final case counts or climate values were available at the corresponding issue dates; later revisions may affect performance. Static covariate availability and original provenance also require confirmation. The full-year evaluation was specified after earlier 2023 results had been inspected and should not be considered an untouched external test.

7. **Data correction:** rainfall now uses observed rfh totals rather than climatology. Weekly values assume uniform rainfall within each dekad. Missing source observations remain missing. Calendar alignment uses API reporting dates. Lag selection must be repeated on these inputs.
