> **Predictive results superseded:** use the full-year forecast run named in `outputs/forecast_2023/CURRENT` and its `manuscript_changes.md` and `forecast_table.tex`. The January-only predictive rankings and evaluation wording below are historical. The full-data association corrections remain relevant.

# Manuscript changes after the corrected analysis

Verified model run: `20261013T125407_72383`.

These are replacements for affected passages and tables, not a rewrite of the paper.

1. **Lag selection.** Replace the previous 11/12-week comparison with:

> Shared climate lags of 4–20 weeks were compared using common municipality-week observations and validation years 2020–2022, with training restricted to preceding years. The dengue case lag remained four weeks. The 8-week climate lag had the lowest pooled validation WAPE and was selected for subsequent lagged-climate models. Models were refit annually and conditioned on observed lagged cases available during each validation year.

2. **Lag references.** Change climate-lag references in Methods, equations, model descriptions and captions to 8 weeks (including t−8). Do not change the four-week case lag. The candidate range is 4–20 weeks.

3. **Predictive evaluation.** Use:

> Models were trained on available observations from 2017–2022 and compared on 324 shared municipality-week observations from 2–23 January 2023. Case-lag predictors used observations preceding the evaluation origin. This short retrospective evaluation does not establish performance across the full 2023 epidemic or across seasons.

4. **Tables.** Replace the corresponding tables with the fragments in `manuscript_replacement_tables.tex`; labels match the supplied manuscript. Do not retain old Accuracy (%) columns or old lag-selection DIC/WAIC values.

5. **Predictive rankings and descriptive fit.** The recomputed winners are:

- Lowest January WAPE: S10; lowest January RMSE: S10.
- Lowest WAIC within the S2 fitted-response group: S11; lowest DIC: S11.

| Model | WAPE | RMSE | DIC | WAIC |
|---|---:|---:|---:|---:|
| S2 | 0.4612 | 11.7493 | 93026.61 | 93191.32 |
| S6 | 0.4649 | 11.8626 | 92912.36 | 93076.59 |
| S8 | 0.5497 | 14.4263 | 92404.88 | 92581.99 |
| S10 | 0.4366 | 9.9887 | 92321.70 | 92577.65 |
| S11 | 0.4639 | 11.2112 | 91791.88 | 92009.39 |

Use these numbers to revise the Results, Discussion, abstract and conclusion. Lower DIC/WAIC does not establish superior inference. Treat temporal rainfall variation as exploratory and acknowledge epidemic phase, serotype, interventions, reporting and omitted climate structure as possible contributors.

6. **Uncertainty intervals.** Replace the interval-method description with:

> Climate-effect credible intervals were calculated from 4,000 joint INLA posterior draws, summing fixed and varying-effect coefficients within each draw before taking the 2.5th and 97.5th percentiles. This preserves posterior dependence between the coefficients. Relative-risk point estimates are exponentiated posterior mean log effects, and interval endpoints are exponentiated quantiles.

Recheck every claim that an interval excludes zero (log scale) or one (RR scale), using the regenerated effect CSVs. These are parameter intervals, not predictive intervals.

The S10/S11 random walks now preserve actual calendar-week spacing, including weeks missing from the analytic observations. Describe a weekly random walk; do not compress missing weeks into adjacent time steps.

7. **Figures and spatial units.** Replace model-comparison, fitted-value and rainfall-effect figures with their regenerated versions. Label S6/S7 geography as IBGE intermediate geographic regions, not mesoregions. Full-data fitted-value plots are descriptive and are not held-out forecasts. S11 temporal curves set the municipality-specific deviation to zero; they are not population-weighted statewide effects.

8. **Limitations and transparency.** State that the validation procedure was corrected after 2023 results had been inspected; it is not a never-inspected external test set. Drainage, housing, vegetation, elevation, water storage and population density remain hypotheses unless directly tested. No causal mechanism is established by these models.

9. **Residual diagnostics and correlations.** Replace any reported Moran's I statistics from `s2_morans_i_diagnostic.csv` and the correlation figure from `correlation_matrix_final_model_pearson_heatmap.png`. Do not reuse older numeric examples in the README or archived outputs.

## Exact spatial-scale interpretation

S6 had lower WAPE and RMSE than S8 on this January evaluation, consistent with more stable prediction at an intermediate spatial scale in this sample. This does not establish that regional slopes are generally superior to municipal slopes. However, S6 did not outperform the fixed-rainfall S2 model on these metrics, so this comparison does not establish a predictive benefit from adding regional rainfall slopes.

## Temporal-versus-spatial conclusion

Remove the earlier claim that spatial heterogeneity consistently generalized better than temporal heterogeneity: the corrected January comparison does not support it. Temporal associations remain exploratory because validation is short and unmeasured time-varying processes may contribute, not because temporal models necessarily predict worse.

## Replacement principal-finding contrast

> S10 achieved the lowest WAPE and RMSE in the January 2023 evaluation, while S11 had the lowest DIC and WAIC on the common full-data fitting sample. Adding municipality-specific rainfall deviations to the temporal model improved information-criterion fit but did not improve prediction in this short evaluation window. Lower DIC and WAIC therefore do not establish superior inference or generalization. Time-varying rainfall associations remain conditional on the included covariates and may also reflect unmeasured epidemic and reporting processes.

**The earlier blanket claim that S6 was best predictively must change.** Name the metric-specific winners reported above, in the abstract, Results, Discussion and conclusion.

## Updated fixed rainfall coefficients

S6's fixed coefficient is for the Rio de Janeiro reference region. For S8/S10/S11, it is the coefficient at zero varying-effect deviations.

| Model | Mean log effect | 95% marginal credible interval | Exponentiated mean log effect |
|---|---:|---:|---:|
| S6 | 0.0803 | 0.0154 to 0.1442 | 1.0836 |
| S8 | 0.2520 | 0.1678 to 0.3343 | 1.2866 |
| S10 | 0.3769 | 0.3193 to 0.4346 | 1.4578 |
| S11 | 0.3786 | 0.2963 to 0.4600 | 1.4602 |

## Updated S6 regional rainfall associations

| Region | RR point estimate | Joint-posterior 95% credible interval |
|---|---:|---:|
| Campos dos Goytacazes | 1.3967 | 1.3029 to 1.4958 |
| Macaé - Rio das Ostras - Cabo Frio | 1.0162 | 0.9331 to 1.1071 |
| Petrópolis | 1.2022 | 1.1337 to 1.2782 |
| Rio de Janeiro | 1.0836 | 1.0168 to 1.1557 |
| Volta Redonda - Barra Mansa | 1.2527 | 1.1872 to 1.3229 |
