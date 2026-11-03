# Necessary manuscript changes

This guide applies to the pasted draft supplied on November 3. It preserves its structure and wording wherever consistent with the corrected analysis. Each numbered item gives the exact old passage and replacement. Skip the first data-source replacements if you already applied them, but use the revised Rainfall paragraph here, which also clarifies that six weeks had slightly lower RMSE.

The accompanying `paper_text_revision.tex` applies these text/table changes to a copy; your pasted original and model code were not modified. **This is not a submission-ready compiled paper:** the original figure filenames remain, the abstract is empty, and the citation checks below are outstanding. Do not submit the copy with old images.


## 1. Introduction: use the reporting-year description

**Find:**

```latex
from January 1st, 2017 to December 31st, 2023.
```

**Replace with:**

```latex
during epidemiological years 2017--2023.
```

## 2. Dengue Cases: replace the old download and January-only evaluation passage

**Find:**

```latex
API calls gathered this raw data into a CSV file for January 1st, 2010 through December 31st, 2025, given in our data section. For S6 and S11, predictive models were trained using observations from 2017–2022. Held-out evaluation used 365 municipality-week observations dated January 2–23, 2023. Test observations were retained only when their four-week lagged local and neighboring case counts preceded the start of the test period. 
```

**Replace with:**

```latex
API calls retrieved weekly municipal records for epidemiological years 2010--2023 on October 23, 2026. The analysis used observations from 2017--2023, retaining the source reporting dates for Sunday--Saturday epidemiological weeks. Forecast performance was evaluated across all 52 weeks of 2023 using 4,612 municipality-week observations shared by all eligible forecasting models. Model parameters and standardization were estimated using training observations available before the first forecast under an assumed 14-day reporting delay after each source week ended, and remained fixed throughout 2023. Lagged predictors were updated for each forecast using observations available under that assumption. No 2023 outcome was used as a model-fitting response.


```

## 3. Rainfall: replace the source description and lag-selection paragraph

**Find:**

```latex
We obtained raw rainfall data from Humanitarian Data Exchange (HDX) \cite{ReviewThirteen} for Jan 01, 1981 to
Oct 11, 2025, which provides data at a weekly, municipal level. We used same week rainfall as a covariate in earlier models, but transitioned to a lagged rainfall feature in later mdoels. To determine a suitable lag structure, we conducted a sensitivity analysis, comparing S2 model accuracy on shared climatic lag from 4 to 14 weeks while holding the dengue lag at a fixed 4 weeks. The 11- and 12-week lags tied for the lowest Weighted Absolute Percentage Error (WAPE) at the reported precision. The 12-week lag had a slightly lower Root Mean Square Error (RMSE), while the 11-week lag had lower WAIC and DIC. The 12-week lag was selected for the following models based on its lower RMSE. A model accuracy breakdown is provided in Table~\ref{tab:climate lag comparison}


```

**Replace with:**

```latex
We obtained municipal rainfall data from Humanitarian Data Exchange (HDX) \cite{ReviewThirteen}. Observed rainfall totals were provided for dekadal periods, covering days 1--10, 11--20, and 21 through the end of each month. Each total was distributed uniformly across the actual number of days in its period and then aggregated to the Sunday--Saturday dengue reporting weeks. These weekly rainfall values are therefore approximations derived from dekadal totals. Missing rainfall observations were retained as missing rather than replaced with zeros. Mesquita lacked usable rainfall observations in the downloaded source and was excluded from rainfall-dependent models, leaving 91 municipalities.

We used same-week rainfall as a covariate in earlier models and lagged rainfall in later models. To select a shared climatic lag, we compared S2 across lags of 4--20 weeks using annual validation periods in 2020--2022, while holding the dengue case lag at four weeks. Candidate lags were evaluated on shared observations, with training restricted to observations available before each validation period under the assumed reporting delay. The five-week lag had the lowest pooled validation WAPE and was selected for subsequent lagged-climate models. The six-week lag had slightly lower RMSE; the selection was based on WAPE. Outcomes from 2023 were excluded from lag selection. Results are provided in Table~\ref{tab:climate lag comparison}.


```

## 4. Replace the entire climate-lag table

**Find:**

```latex
\begin{table}[ht]
\centering
\caption{Climate lag sensitivity analysis using rolling-origin validation.}
\label{tab:climate lag comparison}
\begin{tabular}{ccccc}
\hline
Climate lag (weeks) & CV WAPE & CV RMSE & WAIC & DIC \\
\hline
10 & 0.5282 & 24.56 & 84988.54 & 84834.86 \\
11 & 0.5258 & 23.86 & 84976.73 & 84824.40 \\
12 & 0.5258 & 23.58 & 85010.24 & 84856.17 \\
13 & 0.5292 & 23.68 & 85011.83 & 84857.28 \\
14 & 0.5288 & 23.65 & 85012.06 & 84859.91 \\
\hline
\end{tabular}
\vspace{0.5em}
\begin{minipage}{0.92\linewidth}
\footnotesize
\textit{Note.} CV = cross-validation; WAPE = weighted absolute percentage error; 
RMSE = root mean squared error; WAIC = widely applicable information criterion; 
DIC = deviance information criterion.
\end{minipage}
\end{table}
```

**Replace with:**

```latex
\begin{table}[htbp]
\centering
\small
\caption{Climate lag sensitivity analysis using annual validation in 2020--2022.}
\label{tab:climate lag comparison}
\begin{tabular}{crrrr}
\hline
Climate lag (weeks) & CV WAPE & CV RMSE & WAIC & DIC \\
\hline
4 & 0.7709 & 8.03 & 56754.25 & 56625.89 \\
5 & 0.7584 & 7.71 & 56750.74 & 56628.38 \\
6 & 0.7693 & 7.71 & 56733.29 & 56626.74 \\
7 & 0.7731 & 8.03 & 56738.34 & 56638.47 \\
8 & 0.7757 & 8.08 & 56766.91 & 56640.00 \\
9 & 0.7751 & 7.97 & 56725.70 & 56592.95 \\
10 & 0.7740 & 8.04 & 56722.22 & 56595.19 \\
11 & 0.7787 & 8.23 & 56719.82 & 56607.86 \\
12 & 0.7847 & 8.49 & 56744.98 & 56633.06 \\
13 & 0.7897 & 8.69 & 56777.85 & 56668.63 \\
14 & 0.8070 & 9.13 & 56783.52 & 56663.03 \\
15 & 0.8151 & 9.25 & 56779.67 & 56664.84 \\
16 & 0.8129 & 9.15 & 56799.48 & 56678.81 \\
17 & 0.8032 & 8.85 & 56802.98 & 56682.96 \\
18 & 0.7955 & 8.72 & 56810.28 & 56685.98 \\
19 & 0.7893 & 8.65 & 56813.26 & 56685.25 \\
20 & 0.7778 & 8.46 & 56806.42 & 56678.93 \\
\hline
\end{tabular}
\par\smallskip
\begin{minipage}{0.98\linewidth}\footnotesize
CV = cross-validation; WAPE = weighted absolute percentage error; RMSE = root mean squared error. WAPE and RMSE pool errors across the three validation years on 12,330 shared validation observations. DIC and WAIC describe separate fits to the same 21,651 pre-2023 observations. Five weeks was selected by lowest pooled WAPE; six weeks had the lowest RMSE.
\end{minipage}
\end{table}
```

## 5. Throughout the paper: climate lag only

**Find:**

```latex
12-week / twelve-week / twelve weeks / Twelve-week / t-12
```

**Replace with:**

```latex
five-week / five-week / five weeks / Five-week / t-5. Do not change the four-week case lag, calendar dates, or unrelated numbers. Numerical tables are replaced separately.
```

## 6. Temperature and Humidity: correct the source period

**Find:**

```latex
from January 1st, 2010 through December 31st, 2025.
```

**Replace with:**

```latex
for epidemiological years 2010--2023, retrieved on October 23, 2026.
```

## 7. Temperature and Humidity: state the interpolation limit

**Find:**

```latex
In model M3, municipality-level linear temporal interpolation was used, given by:
```

**Replace with:**

```latex
In model M3, municipality-level linear temporal interpolation was used for internal gaps of up to eight weeks, given by:
```

## 8. Temperature and Humidity: missingness and standardization

**Find:**

```latex
In all non-interpolation models, observations with missing temperature and humidity values were excluded from the model input.
```

**Replace with:**

```latex
In all non-interpolation models, observations with missing required covariates were excluded from the model input. For forecasting, standardization used means and standard deviations estimated from the training observations only.
```

## 9. Other covariates: replace the first paragraph; remove unsupported shorter-lag and leakage claims

**Find:**

```latex
Log transformed lagged cases were introduced in M4, and was used then onwards, as a large accuracy increase was observed, shown in Tables~\ref{tab:nonspatial_baseline_results} and~\ref{tab:nonspatial_lagged_dengue_results}. The choice of this four-week lag is to account for recent transmission intensity, while avoiding an overly short lag that would primarily capture immediate case persistence. Though a decrease in dengue lag increases predictive results, the four-week lag was retained as a biologically and epidemiologically interpretable summary of any recent transmission at a municipal level over approximately one month, while reducing near contemporaneous leakage/persistance. Though introducing a lagged case feature greatly improved accuracy, it also affects the interpretation of climatic effects. In models including a lagged dengue incidence feature, climate coefficients represent associations with incidence conditional on recent transmission activity, provided by the lagged feature, rather than total climate-dengue association.


```

**Replace with:**

```latex
Log-transformed lagged cases were introduced in M4 and used thereafter. The four-week lag was retained as an epidemiologically interpretable measure of recent municipal transmission activity that also preceded the forecast issue under the assumed reporting delay. Introducing a lagged case feature affects the interpretation of climatic effects. In models including a lagged dengue incidence feature, climate coefficients represent associations with incidence conditional on recent transmission activity, provided by the lagged feature, rather than the total climate--dengue association.


```

## 10. Other covariates: qualify the static IDHM assumption

**Find:**

```latex
A development index does not substantially differ weekly, so a static value is sufficient for this socioeconomic covariate.
```

**Replace with:**

```latex
A static value was used to represent between-municipality socioeconomic differences, although it does not capture socioeconomic changes over the study period.
```

## 11. Other covariates: keep results and untested redundancy explanations out of the feature rationale

**Find:**

```latex
The inclusion of these mobility covariates did not substantially improve model fit. This may indicate that their information was partially redundant with existing socioeconomic and spatial model components, including IDHM, municipality-level random effects, lagged case counts, and Besag-York-Mollié 2 (BYM2) spatial structure. Instead, these covariates were used in models for sensitivity analysis rather than final model development. 
```

**Replace with:**

```latex
These mobility covariates were treated as sensitivity analyses. Their incremental contribution was evaluated separately from the climatic-effect heterogeneity models.


```

## 12. Model ladder: distinguish contemporaneous association from forecasting

**Find:**

```latex
M1 explores same week climatic and socioeconomic covariates, evaluating whether these contemporaneous variables improve predictive performance, providing insight on the necessity of lagging these features.
```

**Replace with:**

```latex
M1 explores same-week climatic and socioeconomic covariates as a descriptive association model. Because these contemporaneous weather observations are unavailable at the start of the target week, M1 was excluded from the forecasting comparison.
```

## 13. Model ladder: remove the outdated rationale for M2

**Find:**

```latex
Based on the small improvement by same week climatic features, M2 investigates the modeling improvement through lagged features, centered on a five-week lagged period.
```

**Replace with:**

```latex
M2 investigates lagged climatic features using the five-week lag selected in pre-2023 validation.
```

## 14. Model ladder: correct M3 to match the code

**Find:**

```latex
M3 used the same linear predictor structure as M2, but with interpolated humidity and temperature inputs where needed.
```

**Replace with:**

```latex
M3 used the same linear predictor structure as M1, with same-week climate covariates and interpolated humidity and temperature inputs where needed. M3 was retained as a descriptive missing-data sensitivity analysis and excluded from forecasting.
```

## 15. Model ladder: describe M4 and its forecast exclusion

**Find:**

```latex
Prior studies also show that a lagged cases feature may substantially improve modeling performance, motivating the inclusion of a four-week lagged dengue case feature in M4.
```

**Replace with:**

```latex
To account for recent transmission activity, M4 adds a four-week lagged dengue case feature to M1. Like M1, M4 uses contemporaneous climate covariates and was therefore excluded from forecasting.
```

## 16. Model ladder: describe the log transformation precisely

**Find:**

```latex
rogue outbreak weeks
```

**Replace with:**

```latex
large outbreak counts
```

## 17. Model ladder: correct what M5 contains

**Find:**

```latex
M5 then merges all M0-M4 features together, excluding interpolation, as it did not substantially improve modeling performance.
```

**Replace with:**

```latex
M5 combines lagged climate, IDHM, and lagged own-case incidence, without interpolation.
```

## 18. Model ladder: S1 replaces, rather than duplicates, the municipality effect

**Find:**

```latex
Building on M5, the spatial modeling workflow begins with S1, introducing a BYM2 spatial random effect, which acted as a benchmark for future spatial models.
```

**Replace with:**

```latex
Building on M5, the spatial modeling workflow begins with S1, replacing the municipality IID random effect with a BYM2 spatial effect for connected municipalities and an IID effect for isolated municipalities. S1 acted as a benchmark for subsequent spatial models.
```

## 19. S1 equation: subtract the M5 municipality IID effect

**Find:**

```latex
\eta^{M5}_{i,t}
+
U_i,
```

**Replace with:**

```latex
\eta^{M5}_{i,t}
-
u_i
+
U_i,
```

## 20. S1 equation explanation

**Find:**

```latex
where \(U_i\) captures residual spatial structure.
```

**Replace with:**

```latex
where \(U_i\) replaces the municipality effect \(u_i\) in M5. For municipalities connected in the adjacency graph, it captures residual spatial structure.
```

## 21. S3: clarify replacement of the neighbor feature

**Find:**

```latex
S3 then incorporates a distance-weighted neighboring cases feature, as nearby municipalities may influence each other based on distance, rather than a shared border.
```

**Replace with:**

```latex
S3 replaces the adjacency-based neighboring-case feature with a distance-weighted neighboring-case feature, as nearby municipalities may influence each other based on distance rather than a shared border.
```

## 22. S5: clarify its reference model and forecast exclusion

**Find:**

```latex
S5 expands on this idea, introducing a lagged air-passenger mobility term, providing a more long-distance mobility feature.
```

**Replace with:**

```latex
S5 separately adds a previous-month air-passenger mobility term to S2, providing a longer-distance mobility feature. It was excluded from forecasting because historical release dates for the passenger data were unverified.
```

## 23. Effect summaries: match the reported joint-posterior inference

**Find:**

```latex
The variance of these municipality-specific rainfall slopes was used to quantify heterogeneity in rainfall sensitivity across municipalities.
```

**Replace with:**

```latex
Municipality-specific rainfall effects were summarized using joint posterior draws of the overall rainfall coefficient and municipality deviations.
```

## 24. Evaluation summary: distinguish the two validation procedures and remove the unverified updated Moran diagnostic claim

**Find:**

```latex
R-INLA approximates posterior marginal distributions using integrated nested Laplace approximations. Model fit was assessed using DIC and WAIC, predictive performance was evaluated using rolling-origin validation, and residual spatial autocorrelation was assessed using Moran's \(I\). The model ladder is shown in Table~\ref{tab:model_ladder}.
```

**Replace with:**

```latex
R-INLA approximates posterior marginal distributions using integrated nested Laplace approximations. Model fit was assessed using DIC and WAIC, compared only between fits using identical response observations. Climate-lag selection used annual validation in 2020--2022. Forecast performance was evaluated separately across all 52 weeks of 2023. The model ladder is shown in Table~\ref{tab:model_ladder}.
```

## 25. Model-ladder table: correct M3 row

**Find:**

```latex
M3 & Interpolated humidity and temperature & Missing-data sensitivity
```

**Replace with:**

```latex
M3 & Same-week climate; interpolated humidity and temperature & Descriptive missing-data sensitivity
```

## 26. Model-ladder table: clarify S1 row

**Find:**

```latex
S1 & BYM2 spatial random effect & Spatial random-effect benchmark
```

**Replace with:**

```latex
S1 & BYM2 replaces municipality IID effect; isolated IID retained & Spatial random-effect benchmark
```

## 27. End of Methods: replace the final evaluation paragraph and add the distinct temporal sensitivity

**Find:**

```latex
The final model evaluation compares spatially and temporally varying rainfall effects with a conventional fixed rainfall effect. Models are evaluated using DIC and WAIC alongside held-out predictive performance. 
S11 rainfall-effect estimates and its DIC and WAIC were obtained from a separate fit to all available observations from 2017–2023, whereas held-out predictive performance was evaluated using a model fitted to 2017–2022 data.


```

**Replace with:**

```latex
The final model evaluation compares spatially and temporally varying rainfall effects with a conventional fixed rainfall effect. Full-data association estimates and DIC and WAIC were obtained from separate fits using available observations from 2017--2023. The forecast comparison included M0, M2, M5, S1--S4, and S6--S11, together with a four-week persistence benchmark. M1, M3, and M4 were excluded because they require contemporaneous weather; S5 was excluded because historical release dates for monthly air-passenger totals were unverified.

Forecasts were issued at the start of each Sunday--Saturday reporting week, from January 1 through December 24, 2023, to predict that week's case count. Training responses ended with the week beginning December 11, 2022, under the assumed 14-day reporting delay. Parameters and training-derived standardization remained fixed, while lagged inputs were updated weekly. Predictions were posterior means of expected case counts. WAPE, RMSE, MAE, and $R^2$ were calculated on 4,612 shared municipality-week observations. The persistence benchmark used the observed count from four weeks earlier. Full-data fit criteria and held-out prediction metrics therefore refer to separate fits.

After extreme forecasts were identified for S10 and S11, a post-hoc sensitivity analysis held the temporal rainfall coefficient at its last training-period state throughout 2023, retaining uncertainty about that state but adding no future random-walk innovations. These sensitivity results were scored on the same observations and reported separately from the original forecasts. The forecast rule was developed after examining 2023 and was not treated as independent confirmatory validation.


```

## 28. Results: replace the baseline M0--M3 paragraph

**Find:**

```latex
This group begins with M0, a baseline hierarchical model composed of an
intercept, municipality-level random effects, week-of-year random effects, and year random effects. The inclusion of same-week climatic covariates and IDHM in M1 did not substantially improve predictive performance relative to M0. Replacing same-week climate variables with five-week lagged rainfall, humidity, and temperature in M2 lowered DIC and WAIC and slightly improved WAPE, but worsened RMSE and $R^2$ relative to M1. M3 evaluated interpolation of missing humidity and temperature values, but this did not meaningfully improve model performance. Thus, same-week climatic features and interpolation methods were not included in future models. Model comparison metrics are shown in Table~\ref{tab:nonspatial_baseline_results}


```

**Replace with:**

```latex
This group begins with M0, a baseline hierarchical model composed of an intercept, municipality-level random effects, week-of-year random effects, and year random effects. Replacing the absence of climatic predictors in M0 with five-week lagged climate and IDHM in M2 produced little improvement in full-year predictive performance: WAPE was 0.8568 for M0 and 0.8563 for M2, while RMSE was 95.56 and 95.47, respectively. M1 and M3 were retained as descriptive models because they used contemporaneous weather. Their DIC and WAIC cannot be compared directly with those of M0 or M2 because the fits used different observations. Model comparison metrics are shown in Table~\ref{tab:nonspatial_baseline_results}.


```

## 29. Results: replace the M4--M5 paragraph

**Find:**

```latex
This group introduces four-week lagged dengue cases, which substantially improved modeling performance, indicating strong temporal dependence in weekly dengue incidence. This group then merges all features that substantially improved modeling performance in M5, with results shown in Table~\ref{tab:nonspatial_lagged_dengue_results}


```

**Replace with:**

```latex
This group introduces four-week lagged dengue cases to account for temporal dependence in weekly dengue incidence. M5, which combines lagged climatic variables and recent dengue incidence, substantially improved forecasting relative to M2: WAPE decreased from 0.8563 to 0.4338 and RMSE from 95.47 to 42.27. M4 remained a descriptive model because it included contemporaneous weather. Results are shown in Table~\ref{tab:nonspatial_lagged_dengue_results}.


```

## 30. Results: replace the spatial-structure paragraph

**Find:**

```latex
This group first introduces a BYM2 spatial random effect in S1, which did not improve the reported model performance relative to M5. Adjacency-based lagged neighboring cases and distance-weighted neighboring features were introduced, with the adjacency-based feature proving a modest improvement, in contrast to the distance-weighted neighboring feature, which did not substantially improve the modeling performance. This may suggest that cross-boundary movement and shared local environmental conditions captured via municipality adjacency provides more transmission related information than geographic distance-based weighting. The modeling comparison metrics are shown in Table~\ref{tab:spatial_neighboring_case_results}

```

**Replace with:**

```latex
This group first introduces a BYM2 spatial random effect in S1. S1 had the lowest full-year WAPE and RMSE, but its performance was nearly identical to M5: WAPE was 0.4335 versus 0.4338 and RMSE was 42.18 versus 42.27. Adding adjacency-based lagged neighboring cases in S2 did not improve full-year forecasting relative to S1. S3, using distance-weighted neighboring cases, performed better than S2 on WAPE and RMSE but remained worse than S1. These comparisons do not establish a causal role for cross-boundary movement or shared environmental conditions. Model comparison metrics are shown in Table~\ref{tab:spatial_neighboring_case_results}.


```

## 31. Results: replace the mobility paragraph

**Find:**

```latex
This group introduces two mobility datasets of this study: fluvial/road connectivity and flight information. Road/fluvial connectivity was introduced in S4, but did not improve modeling performance, and instead acts as a mobility sensitivity model. Similarly, a lagged flight feature did not improve modeling performance either, which suggests that the human mobility features provided limited incremental information after accounting for existing spatial and temporal structure. The modeling comparison metrics are shown in Table~\ref{tab:mobility_spatial_results} 

```

**Replace with:**

```latex
This group introduces road/fluvial connectivity in S4 and previous-month air-passenger information in S5. Their full-data DIC and WAIC were close to those of S2. S4 did not improve full-year predictive performance relative to S2. S5 was excluded from forecasting because historical air-data release dates could not be verified. These models were retained as mobility sensitivity analyses. Model comparison metrics are shown in Table~\ref{tab:mobility_spatial_results}.


```

## 32. Results: replace the overall S11 rainfall paragraph

**Find:**

```latex
In the combined rainfall heterogeneity model, S11, the average rainfall association was positive. A one-standard-deviation increase in five-week lagged rainfall was associated with a 37\% increase in expected dengue incidence \((RR = 1.37; 95\% \ \mathrm{CrI}: 1.25, 1.51)\), conditional on recent dengue activity, other climatic and socioeconomic covariates, temporal effects, and spatial structure. Because these models included four-week lagged dengue incidence, this rainfall association should be interpreted as the association between rainfall and dengue incidence conditional on recent transmission activity, rather than the total climate-dengue association, as described earlier\\

```

**Replace with:**

```latex
In the combined rainfall heterogeneity model, S11, the overall rainfall coefficient was positive. A one-standard-deviation increase in five-week lagged rainfall corresponded to a relative risk of 1.18 (95\% CrI: 1.10, 1.27) for the overall coefficient, conditional on recent dengue activity, other climatic and socioeconomic covariates, temporal effects, and spatial structure. This coefficient represents the overall component of the rainfall association; municipality-specific and time-specific deviations modify it. Because these models included four-week lagged dengue incidence, this association should be interpreted conditional on recent transmission activity rather than as the total or causal effect of rainfall.


```

## 33. Results: replace the municipal rainfall paragraph, including the old top-municipality list

**Find:**

```latex
The municipality-specific rainfall effects showed substantial geographic heterogeneity. Municipality-level rainfall relative risks ranged from 0.85 to 2.72. Evidence for a positive rainfall association was observed in 54 of 92 municipalities, while 38 municipalities had credible intervals that included the null value of 1. No municipality showed clear evidence of a negative rainfall association. The strongest estimated rainfall sensitivities were observed in Varre-Sai \((RR = 2.72)\), Tangua \((RR = 2.54)\), Mendes \((RR = 2.47)\), Conceicao de Macabu \((RR = 2.37)\), and Cambuci \((RR = 2.29)\). These results indicate that there is no geographical uniformity in rainfall sensitivity across municipalities. \\

```

**Replace with:**

```latex
The municipality-specific rainfall effects showed geographic heterogeneity. Municipality-level rainfall relative risks ranged from 0.85 to 1.87. Evidence for a positive rainfall association was observed in 39 of 91 municipalities, while 52 municipalities had credible intervals that included the null value of 1. No municipality showed clear evidence of a negative rainfall association. These summaries combine the overall coefficient and municipality deviation; they do not include the additional time-specific deviation.


```

## 34. Results: replace the temporal rainfall paragraph and remove the old peak/trough dates

**Find:**

```latex
Rainfall sensitivity also varied over time. Across 337 modeled weeks, 174 weeks showed a positive rainfall association, 16 weeks showed a negative association, and 147 weeks were not clearly different from the null. Time-specific rainfall relative risks ranged from 0.34 to 3.14. The largest rainfall association appeared around week 31 of 2019, \((RR = 3.14)\), whereas the smallest association appeared during weeks 50-52 of 2023, when the relative risk dropped below 0.40. This suggests substantial temporal variation in the fitted rainfall association, but does not establish a repeating seasonal pattern. 

```

**Replace with:**

```latex
Rainfall sensitivity also varied over time. Across 347 modeled weeks, 104 weeks showed a positive rainfall association, 20 weeks showed a negative association, and 223 weeks were not clearly different from the null. Time-specific rainfall relative risks ranged from 0.60 to 2.99. These summaries combine the overall coefficient and temporal deviation, without the municipality deviation. This suggests temporal variation in the fitted rainfall association, but does not establish a repeating seasonal pattern or stable extrapolation to future periods.


```

## 35. Results: correct the S11 versus S8/S10 comparison

**Find:**

```latex
S11 had lower DIC and WAIC, but its held-out predictive performance was worse than S8 and better than S10,
```

**Replace with:**

```latex
S11 had lower DIC and WAIC, but its original held-out forecasts were unstable and had larger errors than both S8 and S10,
```

## 36. Replace results table: tab:nonspatial_baseline_results

**Find:**

```latex
\begin{table}[ht]
\centering
\caption{Performance of baseline climatic and socioeconomic models}
\label{tab:nonspatial_baseline_results}
\begin{tabular}{lrrrrrr}
\hline
Model & DIC & WAIC & MAE & RMSE & WAPE & $R^2$ \\
\hline
M0 & 109000.87 & 109095.94 & 6.51 & 16.87 & 0.699 & 0.702 \\
M1 & 104129.10 & 104221.50 & 6.59 & 17.84 & 0.708 & 0.667 \\
M2 & 98268.55 & 98365.31 & 6.72 & 20.04 & 0.722 & 0.580 \\
M3 & 105301.68 & 105395.00 & 6.60 & 17.80 & 0.708 & 0.668 \\
\hline
\end{tabular}

\vspace{0.5em}
\begin{minipage}{\linewidth}
\footnotesize
\textit{Note.} Predictive metrics were calculated on the same
324 municipality-week observations from January 2--23, 2023.
DIC and WAIC were calculated from separate full-data fits using
different observation sets and should not be compared directly
across these four models.
\end{minipage}
\end{table}
```

**Replace with:**

```latex
\begin{table}[htbp]
\centering
\small
\caption{Performance of baseline climatic and socioeconomic models}
\label{tab:nonspatial_baseline_results}
\begin{tabular}{lrrrrrr}
\hline
Model & DIC & WAIC & MAE & RMSE & WAPE & $R^2$ \\
\hline
M0 & 109114.00 & 109208.99 & 18.98 & 95.56 & 0.8568 & 0.235 \\
M1 & 103438.15 & 103530.35 & -- & -- & -- & -- \\
M2 & 101080.48 & 101172.29 & 18.97 & 95.47 & 0.8563 & 0.237 \\
M3 & 104577.27 & 104670.20 & -- & -- & -- & -- \\
\hline
\end{tabular}
\par\smallskip
\begin{minipage}{0.98\linewidth}\footnotesize
\textit{Note.} DIC and WAIC describe separate full-data fits. Forecast metrics use the same 4,612 observations across all 52 weeks of 2023. WAPE is a proportion, not accuracy. These four full-data fits used different response samples; their DIC and WAIC must not be ranked against one another. Dashes indicate models excluded from forecasting because they require contemporaneous weather.
\end{minipage}
\end{table}
```

## 37. Replace results table: tab:nonspatial_lagged_dengue_results

**Find:**

```latex
\begin{table}[ht]
\centering
\caption{Performance of temporal-dependence models}
\label{tab:nonspatial_lagged_dengue_results}
\begin{tabular}{lrrrrrr}
\hline
Model & DIC & WAIC & MAE & RMSE & WAPE & $R^2$ \\
\hline
M4 & 95277.21 & 95469.46 & 4.56 & 12.43 & 0.489 & 0.838 \\
M5 & 91356.48 & 91525.42 & 4.31 & 11.60 & 0.463 & 0.859 \\
\hline
\end{tabular}

\vspace{0.5em}
\begin{minipage}{\linewidth}
\footnotesize
\textit{Note.} Predictive metrics were calculated on the same
324 municipality-week observations from January 2--23, 2023.
DIC and WAIC were calculated from separate full-data fits using
different observation sets and should not be compared directly
between M4 and M5.
\end{minipage}
\end{table}
```

**Replace with:**

```latex
\begin{table}[htbp]
\centering
\small
\caption{Performance of temporal-dependence models}
\label{tab:nonspatial_lagged_dengue_results}
\begin{tabular}{lrrrrrr}
\hline
Model & DIC & WAIC & MAE & RMSE & WAPE & $R^2$ \\
\hline
M4 & 94770.36 & 94936.95 & -- & -- & -- & -- \\
M5 & 93932.39 & 94231.83 & 9.61 & 42.27 & 0.4338 & 0.850 \\
\hline
\end{tabular}
\par\smallskip
\begin{minipage}{0.98\linewidth}\footnotesize
\textit{Note.} DIC and WAIC describe separate full-data fits. Forecast metrics use the same 4,612 observations across all 52 weeks of 2023. WAPE is a proportion, not accuracy. M4 and M5 used different full-data response samples; their DIC and WAIC must not be compared directly. Dashes indicate models excluded from forecasting because they require contemporaneous weather.
\end{minipage}
\end{table}
```

## 38. Replace results table: tab:spatial_neighboring_case_results

**Find:**

```latex
\begin{table}[ht]
\centering
\caption{Performance of spatial-structure models}
\label{tab:spatial_neighboring_case_results}
\begin{tabular}{lrrrrrr}
\hline
Model & DIC & WAIC & MAE & RMSE & WAPE & $R^2$ \\
\hline
S1 & 91356.45 & 91525.71 & 4.33 & 11.67 & 0.464 & 0.857 \\
S2 & 91142.08 & 91303.99 & 4.14 & 10.86 & 0.445 & 0.877 \\
S3 & 91189.47 & 91361.22 & 4.30 & 11.64 & 0.461 & 0.858 \\
\hline
\end{tabular}

\vspace{0.5em}
\begin{minipage}{\linewidth}
\footnotesize
\textit{Note.} Predictive metrics were calculated on the same
324 municipality-week observations from January 2--23, 2023.
DIC and WAIC were calculated from full-data fits using the same
30,302 observations and are comparable across these models.
\end{minipage}
\end{table}
```

**Replace with:**

```latex
\begin{table}[htbp]
\centering
\small
\caption{Performance of spatial-structure models}
\label{tab:spatial_neighboring_case_results}
\begin{tabular}{lrrrrrr}
\hline
Model & DIC & WAIC & MAE & RMSE & WAPE & $R^2$ \\
\hline
S1 & 93929.84 & 94275.95 & 9.60 & 42.18 & 0.4335 & 0.851 \\
S2 & 93722.29 & 93883.21 & 10.65 & 55.81 & 0.4806 & 0.739 \\
S3 & 93769.25 & 93936.54 & 10.55 & 47.92 & 0.4761 & 0.808 \\
\hline
\end{tabular}
\par\smallskip
\begin{minipage}{0.98\linewidth}\footnotesize
\textit{Note.} DIC and WAIC describe separate full-data fits. Forecast metrics use the same 4,612 observations across all 52 weeks of 2023. WAPE is a proportion, not accuracy. DIC and WAIC use the same 30,885 response observations and are comparable within this table.
\end{minipage}
\end{table}
```

## 39. Replace results table: tab:mobility_spatial_results

**Find:**

```latex
\begin{table}[ht]
\centering
\caption{Performance of mobility-augmented spatial models}
\label{tab:mobility_spatial_results}
\begin{tabular}{lrrrrrr}
\hline
Model & DIC & WAIC & MAE & RMSE & WAPE & $R^2$ \\
\hline
S4 & 91142.23 & 91303.40 & 3.98 & 10.43 & 0.461 & 0.873 \\
S5 & 91140.75 & 91303.48 & 3.97 & 10.40 & 0.460 & 0.874 \\
\hline
\end{tabular}
\end{table}
```

**Replace with:**

```latex
\begin{table}[htbp]
\centering
\small
\caption{Performance of mobility sensitivity models}
\label{tab:mobility_spatial_results}
\begin{tabular}{lrrrrrr}
\hline
Model & DIC & WAIC & MAE & RMSE & WAPE & $R^2$ \\
\hline
S4 & 93722.46 & 93882.49 & 10.77 & 57.68 & 0.4862 & 0.721 \\
S5 & 93721.86 & 93882.81 & -- & -- & -- & -- \\
\hline
\end{tabular}
\par\smallskip
\begin{minipage}{0.98\linewidth}\footnotesize
\textit{Note.} DIC and WAIC describe separate full-data fits. Forecast metrics use the same 4,612 observations across all 52 weeks of 2023. WAPE is a proportion, not accuracy. DIC and WAIC use the same 30,885 response observations as S2. S5 has no forecast score because historical air-data release dates were unverified.
\end{minipage}
\end{table}
```

## 40. Replace results table: tab:climate_heterogeneity_results

**Find:**

```latex
\begin{table}[!t]
\centering
\caption{Performance of climate-effect heterogeneity models}
\label{tab:climate_heterogeneity_results}
\begin{tabular}{lrrrrrr}
\hline
Model & DIC & WAIC & MAE & RMSE & WAPE & $R^2$ \\
\hline
S6  & 91062.57 & 91226.28 & 3.92 & 10.22 & 0.454 &  0.878 \\
S7  & 91118.81 & 91284.39 & 4.01 & 10.62 & 0.464 &  0.868 \\
S8  & 90483.32 & 90669.30 & 3.95 & 10.30 & 0.458 &  0.876 \\
S9  & 90775.52 & 90966.54 & 4.14 & 11.12 & 0.480 &  0.856 \\
S10 & 90356.11 & 90736.70 & 4.50 & 12.34 & 0.521 &  0.822 \\
S11 & 89767.22 & 90155.08 & 4.28 & 11.38 & 0.496 &  0.849 \\
\hline
\end{tabular}
\end{table}
```

**Replace with:**

```latex
\begin{table}[htbp]
\centering
\small
\caption{Performance of climate-effect heterogeneity models}
\label{tab:climate_heterogeneity_results}
\begin{tabular}{lrrrrrr}
\hline
Model & DIC & WAIC & MAE & RMSE & WAPE & $R^2$ \\
\hline
S6 & 93656.40 & 93817.44 & 10.48 & 50.69 & 0.4730 & 0.785 \\
S7 & 93562.21 & 93852.32 & 10.30 & 47.03 & 0.4648 & 0.815 \\
S8 & 93292.26 & 93506.86 & 10.37 & 48.69 & 0.4683 & 0.801 \\
S9 & 93140.58 & 93422.96 & 9.76 & 43.56 & 0.4407 & 0.841 \\
S10 & 92996.89 & 93463.33 & 440.76 & 23294.65 & 19.8966 & -45433.477 \\
S11 & 92542.71 & 93031.92 & 498.53 & 24786.42 & 22.5045 & -51438.979 \\
\hline
\end{tabular}
\par\smallskip
\begin{minipage}{0.98\linewidth}\footnotesize
\textit{Note.} DIC and WAIC describe separate full-data fits. Forecast metrics use the same 4,612 observations across all 52 weeks of 2023. WAPE is a proportion, not accuracy. DIC and WAIC use the same 30,885 response observations. Original S10 and S11 forecasts exhibit extreme extrapolation; their large errors are retained, not clipped or replaced by sensitivity results.
\end{minipage}
\end{table}
```

## 41. Results: add the persistence benchmark and separate post-hoc sensitivity table

**Find:**

```latex
The combined held-out predictive performance results are shown
```

**Replace with:**

```latex
The four-week persistence benchmark had WAPE 0.4470, RMSE 43.33, MAE 9.90, and $R^2$ 0.843. S1 and M5 outperformed this benchmark on both WAPE and RMSE. S9 outperformed it on WAPE but had slightly higher RMSE. Differences in the reported point scores do not establish statistically significant superiority.

The original S10 and S11 forecasts produced extreme posterior means, consistent with wide uncertainty when the temporal rainfall coefficient was extrapolated beyond training. A separate post-hoc sensitivity analysis held that coefficient at its last training-period state. This removed the extreme forecasts, but both sensitivity models remained worse than S1 and M5 (Table~\ref{tab:temporal_sensitivity}).

\begin{table}[htbp]
\centering
\small
\caption{Post-hoc temporal forecast sensitivity using a coefficient held at its last training-period state.}
\label{tab:temporal_sensitivity}
\begin{tabular}{lrrrr}
\hline
Model & MAE & RMSE & WAPE & $R^2$ \\
\hline
S10 & 10.57 & 54.36 & 0.4772 & 0.753 \\
S11 & 10.63 & 54.84 & 0.4797 & 0.748 \\
\hline
\end{tabular}
\par\smallskip
\begin{minipage}{0.98\linewidth}\footnotesize
The sensitivity uses the same 4,612 scoring observations. The revised forecast rule was developed after inspecting 2023. These results supplement, rather than replace, the original random-walk forecast results.
\end{minipage}
\end{table}

The combined held-out predictive performance results are shown
```

## 42. Results: replace the final two interpretation paragraphs

**Find:**

```latex
Thus, the model comparisons provided stronger support for spatial rainfall heterogeneity: S6 and S8 achieved better held-out predictive performance than S10 and S11, although S11 had the lowest DIC and WAIC.\\
Overall, the heterogeneity models indicate that rainfall sensitivity was not fully captured by a single fixed rainfall coefficient, but is instead varies across municipalities, with an overall positive average rainfall association but meaningful spatial variation in the magnitude and certainty of that association. These findings suggest a local dependency of rainfall-related dengue risk, rather than simply operating as a uniform effect across space. 


```

**Replace with:**

```latex
Thus, the model comparisons supported spatial variation in fitted rainfall associations, while S6 and S8 did not outperform the simpler S1 and M5 models in full-year forecasting. S11 had the lowest DIC and WAIC among models fitted to the same observations, but its original temporal extrapolation was unstable. Geographic and temporal variation in fitted associations therefore did not translate into superior forecasting performance.


```

## 43. Discussion: replace Principal findings

**Find:**

```latex
This study developed and evaluated a Bayesian hierarchical model ladder for weekly municipal-level dengue incidence in Rio de Janeiro state from 2017 to 2023. Across the proposed models, introducing recent dengue incidence produced the greatest improvement in predictive performance, while adding adjacency-based lagged neighboring cases provided a smaller additional improvement. Later models that included lagged dengue incidence, adjacent municipal incidence, and BYM2 spatial random effects performed substantially better than those limited to climatic, socioeconomic, and seasonal features. 

Rainfall had an overall positive association with dengue incidence, but this association was spatially nonuniform. The later climate-effect heterogeneity models showed that rainfall sensitivity varies across space, with some municipalities or regions experiencing a stronger rainfall-associated increase in expected dengue incidence than other areas. This suggests that there is a local dependency of rainfall-related dengue risk, and a modeling strategy should not assume that this association can rely on a single statewide effect.



```

**Replace with:**

```latex
This study developed and evaluated a Bayesian hierarchical model ladder for weekly municipal-level dengue incidence in Rio de Janeiro state from 2017 to 2023. Introducing recent dengue incidence substantially improved predictive performance. S1 and M5 achieved nearly identical, best full-year predictive performance, while adding adjacency-based lagged neighboring cases did not provide further improvement.

Rainfall had a positive overall coefficient in S11, and its fitted association was spatially nonuniform. The climate-effect heterogeneity models described geographic differences in rainfall associations. However, allowing rainfall effects to vary did not improve forecasting over the simpler S1 and M5 benchmarks.


```

## 44. Discussion: avoid claiming a demonstrated biological mechanism

**Find:**

```latex
Although rainfall can create or replenish breeding grounds for dengue-infected mosquitoes, this effect is unlikely to be uniform across municipalities, as shown in our study.
```

**Replace with:**

```latex
Although rainfall can create or replenish mosquito breeding habitats, the fitted associations suggest that its relationship with dengue incidence differs across municipalities.
```

## 45. Discussion: qualify the mechanism explanation

**Find:**

```latex
The municipality-specific rainfall features can then account for these spatial deviations, pivoting from a statewide feature.
```

**Replace with:**

```latex
The municipality-specific rainfall terms describe these spatial deviations, but do not establish which mechanisms produced them.
```

## 46. Delete the standalone letter a in the Discussion

**Find:**

```latex

a


```

**Replace with:**

```latex



```

## 47. Discussion: replace Predictive performance versus inferential fit

**Find:**

```latex
The comparison between S6 and S11 highlights a distinction between held-out predictive performance and information-criterion support. S6 provided the most accurate predictive performance across all models, indicating that a regionally varying rainfall feature captured an important unexplained structure, despite an increase in model complexity. In contrast, S11 achieved the strongest information-criterion support, as it allowed a spatiotemporally varying rainfall effect. This supports that S11 has a better representation of some aspects of the full fitted data structure, despite its added features not translating to an increase in predictive performance. 

This difference is important when interpreting final model results. The superior predictive performance in S6 suggests that only varying rainfall spatially may be more stable for forecasting future dengue incidence, while S11 provides information on the heterogeneity in the rainfall-dengue relationship, allowing rainfall to vary through both space and time. Therefore, S6 had the strongest held-out predictive performance, while S11 better described aspects of the fitted data. Its lower DIC and WAIC do not establish superior inference, and its additional temporal flexibility may partly reflect overfitting or unmeasured time-varying processes. 

S6 also slightly outperformed S8 on held-out prediction, suggesting that regional rainfall effects may capture generalizable spatial heterogeneity more stably than municipality-specific slopes. However, this difference was small, and the models differed in both spatial scale and coefficient specification: S6 used fixed regional interactions, whereas S8 used municipality-specific random slopes. The comparison therefore does not establish that regional effects are universally preferable.

```

**Replace with:**

```latex
The comparison between S1/M5 and S11 highlights a distinction between held-out predictive performance and information-criterion support. S1 and M5 provided nearly identical, best predictive performance, whereas S11 achieved the lowest DIC and WAIC among models fitted to the same observations. S11 therefore described aspects of the full fitted data more closely, but its lower information criteria do not establish superior inference or forecasting.

The original S10 and S11 forecasts were unstable when their time-varying rainfall coefficients were extrapolated beyond the training period. Wide uncertainty in these coefficients was amplified by the exponential link, producing extreme posterior mean counts. Holding the temporal coefficient at its last training-period state removed these extreme forecasts in a post-hoc sensitivity analysis, but did not improve performance beyond S1 or M5. This modified forecast rule was developed after examining 2023 and should not be treated as independent validation.

S8 slightly outperformed S6 on full-year WAPE and RMSE, so the corrected comparison does not support the earlier claim that regional rainfall effects were more stable predictively than municipality-specific slopes. The models differed in both spatial scale and coefficient specification: S6 used fixed regional interactions, whereas S8 used municipality-specific random slopes. Their comparison therefore does not isolate spatial scale alone.

The time-varying rainfall coefficient may also capture unmeasured epidemic context, including epidemic phase, serotype changes, interventions, reporting changes, or nonlinear climatic relationships. Its temporal variation should not be interpreted solely as a change in biological rainfall sensitivity.


```

## 48. Limitations: correct missingness and remove unsupported interpolation comparison

**Find:**

```latex
Missing humidity and temperature values may also limit accuracy, though interpolation did not substantially help.
```

**Replace with:**

```latex
Missing rainfall, humidity, and temperature observations restricted the common evaluation sample and may affect representativeness. Mesquita was excluded from rainfall-dependent models because usable rainfall observations were absent.
```

## 49. Limitations: replace the four-week evaluation limitation

**Find:**

```latex
Held-out evaluation of S6 and S11 was limited to four weeks in January 2023, so their comparative predictive performance across full annual cycles, epidemic peaks, and other years remains uncertain.
```

**Replace with:**

```latex
Held-out evaluation covered all 52 weeks of 2023, but performance in other years and geographic settings remains uncertain.
```

## 50. Limitations: add rainfall approximation, availability, analysis-history, and calibration limitations

**Find:**

```latex
\subsection*{Future work}
```

**Replace with:**

```latex
Weekly rainfall was approximated by distributing dekadal totals uniformly across their actual days. This does not capture the timing of individual rainfall events within each dekad. The analysis also used retrospectively downloaded observations rather than archived real-time releases. The assumed 14-day reporting delay does not establish when finalized case counts or climate values were actually available, and later revisions may affect performance. Historical availability and original provenance of static inputs also remain incompletely verified.

The full-year evaluation was specified after earlier 2023 results had been inspected, and the frozen-coefficient sensitivity was developed after the temporal forecast instability was observed. The analysis should therefore not be described as an untouched external test or as prospectively validated. Predictive-interval coverage and calibration were not established by the point-prediction comparison.

\subsection*{Future work}
```

## 51. Future work: update the model comparison without promising improvement

**Find:**

```latex
The contrasting performance between S6 and S11 also motivates an alternative structure that improves predictive performance while retaining the interpretable rainfall heterogeneity.
```

**Replace with:**

```latex
The contrast between the simpler forecasting benchmarks and S11 motivates evaluating alternative temporal structures that retain interpretable rainfall heterogeneity while providing stable forecasts. Such alternatives should be assessed using additional validation periods.
```

## 52. Conclusion: replace the paragraph

**Find:**

```latex
This study developed a hierarchical Bayesian modeling framework for weekly municipal dengue incidence in the state of Rio de Janeiro. Lagged local incidence provided the greatest improvement in predictive performance, while later models supported spatial heterogeneity in rainfall associations conditional on recent dengue transmission, with temporal rainfall variation remaining exploratory. Regional rainfall heterogeneity, model S6, produced the strongest held-out predictive performance, while the municipal and time-varying rainfall model, model S11, produced the lowest DIC and WAIC. This contrasting performance illustrates the importance of separating the evaluation of predictive performance and model fit. The findings provide stronger support for spatial rainfall heterogeneity than for temporal heterogeneity, while further geographic and temporal validation is needed before applying this framework to forecasting. 

```

**Replace with:**

```latex
This study developed a hierarchical Bayesian modeling framework for weekly municipal dengue incidence in the state of Rio de Janeiro. Lagged local incidence substantially improved predictive performance. S1 and M5 achieved nearly identical, best full-year predictive performance, while S11 produced the lowest DIC and WAIC among models fitted to the same observations. Rainfall associations showed spatial variation in the fitted data, but additional rainfall heterogeneity did not outperform the simpler forecasting benchmarks. The temporal rainfall models exhibited unstable extrapolation; a post-hoc frozen-coefficient sensitivity reduced this instability without outperforming S1 or M5. These findings illustrate the importance of separating fitted associations from forecasting performance, with further temporal and geographic validation needed before operational use.


```

## 53. LaTeX cleanup: remove the early bibliography, premature appendix, duplicate maketitle and empty abstract section

**Find:**

```latex
\bibliographystyle{plain}
\bibliography{references}

\appendix










\maketitle
\section{abstract}



```

**Delete this passage.**

## Remaining figure and source checks (not solved by changing prose)

1. **Workflow:** keep the figure only if it shows pre-2023 lag selection, separate full-data and full-year forecast fits, and the post-hoc sensitivity as a distinct analysis. Update any old dates or lag values.
2. **Region map:** the five-region geography can stay. The study area still contains 92 municipalities; do not globally replace 92 with 91. Confirm the boundary source/license.
3. **Correlation matrix:** regenerate using the corrected panel and five-week lag. Its old image is not made current by a caption change.
4. **Weekly incidence:** regenerate from the corrected Sunday reporting dates and source counts. Specify whether the plot includes all 92 municipalities; it is separate from the common forecast cohort.
5. **S11 heterogeneity:** regenerate the composite from corrected full-data effect exports. Update any displayed relative risks and denominators. For the caption use: `Spatial and temporal heterogeneity in the fitted S11 rainfall association. Relative risks describe a one-standard-deviation increase in five-week lagged rainfall. Municipality summaries combine the overall and municipality effects; temporal summaries combine the overall and temporal effects. Full-data estimates describe conditional associations rather than held-out forecasts.` Retain the additive-structure explanation; S11 is not a municipality-specific space-time interaction.
6. **Model-comparison figure:** regenerate from the verified full-year forecast run, include the persistence benchmark, and display original S10/S11 failures transparently. Show the frozen-coefficient sensitivity separately, not as a silent replacement. Caption: `Full-year 2023 retrospective forecast performance on 4,612 shared municipality-week observations. Lower WAPE and RMSE indicate smaller errors. Original temporal-model forecasts exhibit extreme extrapolation; post-hoc sensitivity results are reported separately.`
7. **Observed-versus-predicted plot:** the old figure is labeled as fitted predictions, not held-out forecasts. Either regenerate and retain that explicit full-data-fit label, or replace it with a held-out comparison using the corrected forecast outputs. Do not relabel a fitted plot as a forecast. If showing S6/S11 full-data fits, keep their names and say: `Observed and fitted dengue case counts for S6 and S11 using the corrected full-data fits. These are in-sample fitted values, not held-out forecasts.` If changing models to S1/M5, update both the narrative and caption to match the actual plotted series.

## Citation, model-prior, and formatting checks

- The Introduction's Brazilian extreme-wet/drought sentence currently cites `Bhatt2013`, which is also used for the global burden estimate. Verify the intended Brazilian hydrometeorological study and use its correct bibliography key. Do not reuse the global burden citation as evidence for that separate claim. The manuscript bibliography containing these keys was not supplied; the repository bibliography does not contain `Bhatt2013` or `Lowe2021`, so no citation key was silently substituted.
- Confirm all manuscript citation keys resolve in the actual `references.bib`, including `ReviewTwelve`, `ReviewThirteen`, and the static/mobility sources. Update the actual source access dates; the repository's older access-date placeholders are not verified.
- The stated default prior parameters were checked against R-INLA 25.10.19, matching the run environment: fixed-effect precision 0.001, flat intercept, log-gamma precision parameters (1, 0.00005) for IID/RW1, BYM2 PC parameters (1, 0.01) and (0.5, 0.5), and negative-binomial PC.mgamma parameter 7. Keep those numbers. Change `All models were fit using R-INLA.` to `All models were fit using R-INLA version 25.10.19.` Change `corresponding to precision \(0.001\).` to `where the second Normal parameter is the variance, corresponding to precision \(0.001\).` Both edits are applied in the text copy.
- The claim that Moran's I was assessed was removed from the text revision because a newly recomputed diagnostic was not established by these results. If retaining it, rerun it on the corrected fitted model and report its method and result.
- The abstract is still empty. Write it after the results/figures are settled; it must reflect S1/M5 forecasting, conditional rainfall associations, and the temporal-model limitation.
- Replace `Paper Title` and `Author`. Keep one `\maketitle`, one abstract, and one bibliography at the end. Use `\appendix` only before actual appendices. The copy removes the accidental early appendix and duplicate title/abstract commands.
- The table of contents is a submission-format choice; remove it only if the target journal does not want one. Check the wide model-ladder table and results tables after compiling; their layout was not rendered here.

## Results sources used

- `outputs/lag_selection_pre2023/s2_climate_lag_sensitivity.csv`
- `outputs/forecast_2023/20261023T143228_93184/metrics.csv`
- `outputs/all_model_criteria.csv`
- `outputs/s11_rainfall_spacetime_average_rainfall_effect.csv`
- `outputs/s11_rainfall_spacetime_municipality_effects.csv`
- `outputs/s11_rainfall_spacetime_time_effects.csv`
- `outputs/temporal_forecast_frozen_sensitivity/metrics.csv`

The primary S10/S11 forecast failures are retained. The sensitivity is explicitly post-hoc. No result has been improved by clipping predictions or treating a modified forecast rule as the original analysis.
