# Full-year 2023 retrospective forecast protocol

This protocol was specified before running the new full-year evaluation, but after
January and other historical 2023 results had been inspected. It is not a pristine
external validation or a prospectively registered analysis.

## Forecast question

At the beginning of each Sunday from 1 January through 24 December 2023, predict
the count in that coming Sunday–Saturday week. The horizon is one weekly period.
It is **not** a four-week-ahead forecast and not a January-issued annual forecast.
The four-week case lag is a predictor choice, not the forecasting horizon.

Parameters, hyperparameters and standardization are fit once using only responses
available before the first issue. We assume case and climate observations are
available 14 days after their source week ends. Consequently, training responses
end on the week beginning 11 December 2022. The model is frozen during 2023, while
four-week case/spatial-case and selected-lag climate inputs update every week. No
2023 outcome is a likelihood response; a prior 2023 case count may legitimately
be a later forecast's lagged predictor once its assumed availability date passes.
This frozen-fit policy isolates the model comparison without fitting 52 times per
model or changing parameters after inspecting 2023 outcomes.

Climate lags of 4–20 weeks are compared on common observations in 2020–2022,
without 2023 responses. Annual training ends before the first validation issue
under the same assumed 14-day case delay. The winning pooled WAPE candidate
(with RMSE and shorter lag as tie breakers) is recorded in the configuration.
The old eight-week selection is superseded by the corrected-data rerun.

## Eligible models and information

M0, M2, M5, S1–S4 and S6–S11 retain their existing model formulas and covariates.
M1/M3/M4 use contemporaneous weather and are excluded from the forecast ranking.
M3 also interpolates within the test period. Those models remain descriptive
comparisons, not operational forecasting benchmarks. S5 is excluded because its
previous-month passenger totals have no verified release dates; the code must not
assume those totals were available at each forecast issue.

Static IDHM, geography, regions and connectivity are treated as fixed external
information. Their historical availability is an assumption, especially for S4's
road/fluvial network. There are no target-derived features from these sources.
S4 should be described as a connectivity sensitivity analysis, not as validated
real-time mobility forecasting.

Climate and case lags use exact calendar dates, never row offsets. Climate inputs
receive no temporal interpolation in the eligible forecast models. Scaling uses
only each model's training observations. Regional interactions use those scaled
values. S10/S11 retain actual weekly spacing, with a predetermined RW1 state grid
from 2017-01-01 to 2023-12-24, including weeks without observations. Appending masked
prediction rows is a batch computation of a frozen posterior; no future outcome
is used to update a temporal state. The year-2023 random effect is also unobserved.

## Scoring

The primary metric is pooled WAPE; RMSE, MAE and R-squared are also reported. Every
model is scored on the identical intersection of eligible municipality-week keys.
Every one of the 52 weeks must be represented; missing covariates can still exclude
some municipalities in some weeks. Coverage and exclusions are exported. Quarter
and week summaries accompany the annual result. A four-week persistence benchmark
predicts the observed count from four weeks earlier on the same scoring keys.
Training samples may differ with model covariate availability; full-data DIC/WAIC
are a separate descriptive analysis, not forecast metrics.

## What is and is not verified

The code checks calendar availability, masks all target outcomes, records source
and issue dates, fits scalers on training data, and rejects stale or partial runs.
Adversarial tests change future case/climate values and verify that earlier model
predictors and training scalers are unchanged for every eligible model. An
independent Python audit recomputes the prediction metrics and checks common keys,
training cutoffs, source dates, masks, and input/output hashes.

The supplied input panel was downloaded after 2023. It has no issue-date snapshots
or revision history. A 14-day reporting delay is a transparent assumption, not a
verified provider release schedule. Finalized/revised counts and weather may differ
from what was actually available. Therefore **zero real-time data leakage cannot
be certified from these files**. Report this as retrospective, conditional on the
specified availability assumptions. Real-time validation requires archived data
vintages and release dates.

The rebuilt panel retains API `data_iniSE` Sunday reporting dates, checked against
all epidemiological keys. Observed final `rfh` dekadal totals are allocated
uniformly over each actual dekad's days and summed over Sunday–Saturday weeks.
This is an approximation, not observed daily rainfall. Missing records remain
missing; Mesquita has no usable rainfall in the downloaded source. Raw source
hashes and coverage are in `data_sources/rebuilt/manifest.json`. Final-product
release timing and retrospective revisions are not represented by the assumed
14-day delay; results remain conditional retrospective predictions.

Forecast design follows the distinction between information available at forecast
issue and ex-post predictors described in [Forecasting: Principles and Practice](https://otexts.com/fpp3/forecasting-regression.html).
