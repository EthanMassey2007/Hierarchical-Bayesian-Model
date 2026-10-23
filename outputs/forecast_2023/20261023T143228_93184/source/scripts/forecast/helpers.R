# Full-year retrospective forecasts. Sunday issue precedes the target week's
# observations; the horizon is the coming Sunday-Saturday week, not four weeks.
suppressPackageStartupMessages(library(data.table))

forecast_registry <- function(root) {
  paths <- c(
    M0 = 'baseline/base_model_r_m0.R', M2 = 'baseline/base_model_r_m2_lag_weather.R',
    M5 = 'baseline/base_model_r_m5_lag_weather_cases.R',
    S1 = 'spatial/spatial_inla_model_s1.R', S2 = 'spatial/spatial_inla_model_s2.R',
    S3 = 'spatial/spatial_inla_model_s3.R', S4 = 'spatial/spatial_inla_model_s4_road.R',
    S6 = 'spatial/spatial_inla_model_s6_rainfall_region.R',
    S7 = 'spatial/spatial_inla_model_s7_temperature_region.R',
    S8 = 'spatial/spatial_inla_model_s8_rainfall_municipality.R',
    S9 = 'spatial/spatial_inla_model_s9_temperature_municipality.R',
    S10 = 'spatial/spatial_inla_model_s10_rainfall_time.R',
    S11 = 'spatial/spatial_inla_model_s11_rainfall_spacetime.R')
  data.table(model = names(paths), script = file.path(root, 'models/r_inla', paths))
}

read_forecast_protocol <- function(root) {
  p <- fread(file.path(root, 'scripts/forecast/protocol.csv'))
  stopifnot(nrow(p) == 1L, p$protocol == 'weekly_2023_source_calendar_v2',
            p$target_start == '2023-01-01', p$target_end == '2023-12-24',
            p$issue_offset_days == 0L, p$case_reporting_delay_days == 14L,
            p$weather_reporting_delay_days == 14L,
            p$training_policy == 'frozen_before_first_issue',
            p$case_lag_weeks == 4L, p$weather_lag_weeks >= 4L, p$weather_lag_weeks <= 20L)
  p
}

# Load the existing model definitions in an isolated environment without running
# their descriptive main(). Nested S2/config sources stay in that environment.
# No model formulas or data-building functions are rewritten by this adapter.
load_forecast_model <- function(path, root) {
  e <- new.env(parent = globalenv())
  e$source <- function(file, ...) base::sys.source(file, envir = e)
  old <- Sys.getenv(c('INLA_RUN_MODEL', 'HBM_PROJECT_DIR'), unset = NA_character_)
  on.exit(for (key in names(old)) {
    if (is.na(old[[key]])) Sys.unsetenv(key) else do.call(Sys.setenv, setNames(list(old[[key]]), key))
  })
  Sys.setenv(INLA_RUN_MODEL = '0', HBM_PROJECT_DIR = root)
  exprs <- parse(path)
  for (expr in exprs) {
    if (is.call(expr) && identical(expr[[1]], as.name('main'))) next
    eval(expr, envir = e)
  }
  e
}

assert_panel <- function(dt) {
  stopifnot(nrow(dt) > 0L, !anyNA(dt$municipio), !anyNA(dt$date),
            !anyDuplicated(dt[, .(municipio, date)]),
            all(is.finite(dt$cases)), all(dt$cases >= 0), all(dt$cases == floor(dt$cases)))
  invisible(TRUE)
}

# Delay is an explicit assumed elapsed time AFTER the source week ends.
# Actual publication vintages are unavailable: this cannot certify real-time
# availability or remove retrospective revisions in the supplied input files.
available_date <- function(source_week, delay_days) as.Date(source_week) + 6L + delay_days

validate_predictor_availability <- function(dt, covariates, p) {
  if (any(c('rainfall', 'temperature', 'humidity') %in% covariates))
    stop('Contemporaneous weather is not eligible for forecasting.')
  if ('air_passenger_week_lag_log' %in% covariates)
    stop('Air passenger release dates are unverified; S5 is descriptive only.')
  checks <- list()
  for (field in c('cases_lag_source_date', 'neighbor_lag_source_date', 'distance_lag_source_date',
                  'weather_lag_source_date')) {
    if (!field %in% names(dt)) next
    weather <- field == 'weather_lag_source_date'
    expected <- dt$date - 7L * if (weather) p$weather_lag_weeks else p$case_lag_weeks
    if (anyNA(dt[[field]]) || any(as.Date(dt[[field]]) != expected)) stop('Incorrect source date: ', field)
    ready <- available_date(dt[[field]], if (weather) p$weather_reporting_delay_days else p$case_reporting_delay_days)
    if (any(ready >= dt$issue_date)) stop('Predictor unavailable before issue: ', field)
    checks[[field]] <- data.table(field = field, rows = nrow(dt),
       min_days_available_before_issue = min(as.integer(dt$issue_date - ready)))
  }
  rbindlist(checks)
}

prepare_forecast_data <- function(e, model, p) {
  df <- e$build_model_dataframe()
  assert_panel(df)
  if (any(!is.finite(as.matrix(df[, e$BASE_COVARIATES, with = FALSE])))) stop('Non-finite covariates.')
  # Calendar and identities are predetermined, never encoded from outcome values.
  df[, `:=`(week_idx = as.integer(week), year_idx = as.integer(year) - 2016L)]
  if (startsWith(model, 'S')) {
    lookup <- unique(df[, .(municipio, ibge_code)])
    setorder(lookup, municipio)
    graph <- e$write_inla_graph(lookup$ibge_code, e$GRAPH_FILE)
    lookup <- merge(lookup, graph$lookup, by = 'ibge_code', all.x = TRUE, sort = FALSE)
    lookup[, isolated_idx := NA_integer_]
    lookup[is_isolated == TRUE, isolated_idx := seq_len(.N)]
    df <- merge(df, lookup, by = c('municipio', 'ibge_code'), all.x = TRUE)
    if (model == 'S8') df <- e$add_municipality_slope_index(df)$df
    if (model == 'S9') df <- e$add_municipality_slope_index(df)$df
    if (model == 'S11') df <- e$add_spacetime_slope_indices(df)$df
    if (model %in% c('S10', 'S11'))
      df[, rainfall_time_idx := as.integer(date - as.Date('2017-01-01')) %/% 7L + 1L]
  }
  df[, issue_date := date - p$issue_offset_days]
  test <- df[date >= as.Date(p$target_start) & date <= as.Date(p$target_end)]
  first_issue <- as.Date(p$target_start) - p$issue_offset_days
  train <- df[date < first_issue & available_date(date, p$case_reporting_delay_days) < first_issue]
  if (!nrow(train) || !nrow(test)) stop('Empty training or evaluation sample.')
  if (any(train$year >= 2023L)) stop('2023 responses entered training.')
  availability <- validate_predictor_availability(test, e$BASE_COVARIATES, p)
  scaled <- e$standardize_train_test(copy(train), copy(test), e$BASE_COVARIATES)
  if (model == 'S6') scaled <- lapply(scaled, e$add_rainfall_region_interactions)
  if (model == 'S7') scaled <- lapply(scaled, e$add_temperature_region_interactions)
  scaler <- rbindlist(lapply(e$BASE_COVARIATES, function(x)
    data.table(covariate = x, mean = mean(train[[x]]), sd = sd(train[[x]]))))
  list(train = scaled$train, test = scaled$test, availability = availability, scaler = scaler)
}

forecast_formula <- function(e, model) {
  f <- if (model %in% c('M0', 'M2', 'M5')) e$build_formula() else if (model %in% c('S8', 'S9', 'S10', 'S11')) {
    e[[paste0('build_', tolower(model), '_formula')]](e$GRAPH_FILE)
  } else e$build_inla_formula(e$GRAPH_FILE)
  if (model %in% c('S10', 'S11')) {
    # Fix the RW1 domain from the declared calendar, independent of missing
    # observations and of future feature values. This is part of the prior.
    text <- paste(deparse(f, width.cutoff = 500L), collapse = ' ')
    text <- gsub('seq_len(max(rainfall_time_idx))', 'forecast_time_values', text, fixed = TRUE)
    env <- new.env(parent = environment(f))
    env$forecast_time_values <- seq_len(as.integer(as.Date('2023-12-24') - as.Date('2017-01-01')) %/% 7L + 1L)
    f <- as.formula(text, env = env)
  }
  f
}

make_inference_data <- function(prepared, formula) {
  train <- copy(prepared$train)
  test <- copy(prepared$test)
  test[, cases := NA_real_]
  required <- intersect(unique(all.vars(formula)), names(train))
  if (!'cases' %in% required) stop('Formula lacks response.')
  # Only the response and actual model predictors enter INLA. Raw test outcomes
  # and unrelated current/future climate variables never enter the fit object.
  list(data = rbindlist(list(train[, ..required], test[, ..required])),
       prediction_rows = nrow(train) + seq_len(nrow(test)), n_train = nrow(train))
}

forecast_metrics <- function(dt) {
  if (!nrow(dt) || any(!is.finite(dt$predicted_cases)) || any(dt$predicted_cases < 0))
    stop('Invalid predictions; failed rows cannot be dropped.')
  err <- dt$cases - dt$predicted_cases
  sst <- sum((dt$cases - mean(dt$cases))^2)
  data.table(n = nrow(dt), cases_sum = sum(dt$cases), mae = mean(abs(err)),
    rmse = sqrt(mean(err^2)), wape = if (sum(dt$cases) > 0) sum(abs(err))/sum(dt$cases) else NA_real_,
    r2 = if (sst > 0) 1 - sum(err^2)/sst else NA_real_)
}
