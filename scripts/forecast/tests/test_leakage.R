suppressPackageStartupMessages(library(data.table))
root <- normalizePath(Sys.getenv('HBM_PROJECT_DIR', getwd()))
source(file.path(root, 'scripts/forecast/helpers.R'))
p <- read_forecast_protocol(root)
expect_error <- function(expr) stopifnot(inherits(tryCatch({force(expr); NULL}, error = identity), 'error'))
# An unavailable source week and any same-week weather must be rejected.
row <- data.table(date=as.Date('2023-04-03'), issue_date=as.Date('2023-04-03'),
                  cases_lag_source_date=as.Date('2023-03-06'))
stopifnot(validate_predictor_availability(row,'log_cases_lag',p)$min_days_available_before_issue == 8L)
row[, cases_lag_source_date := date]
expect_error(validate_predictor_availability(row,'log_cases_lag',p))
expect_error(validate_predictor_availability(row,'temperature',p))
expect_error(validate_predictor_availability(row,'air_passenger_week_lag_log',p))
# Actual-data adversarial test: changing all responses and climate observations
# from the forecast issue onward must not change earlier model predictors or
# training scalers. This covers own, neighbor and distance case lags, interactions
# and municipal/time slope indices in every eligible model.
raw <- fread(file.path(root,'data/complete_combined_datasets.csv'))
cutoff <- as.Date('2023-07-03')
poison_path <- tempfile(fileext='.csv')
registry <- forecast_registry(root)
for (id in registry$model) {
  cat('Leakage test:',id,'\n')
  e <- load_forecast_model(registry[model == id]$script, root)
  original <- prepare_forecast_data(e,id,p)
  formula <- forecast_formula(e,id)
  original_inference <- make_inference_data(original,formula)
  masked <- original
  masked$test <- copy(original$test)
  masked$test[, cases := cases + 99999]
  stopifnot(isTRUE(all.equal(original_inference, make_inference_data(masked,formula), tolerance = 0)))
  poisoned <- copy(raw)
  dates <- e$iso_week_to_date(poisoned$year, poisoned$week)
  idx <- which(dates >= cutoff)
  for (col in c('cases','rainfall','humidity','temperature')) {
    poisoned[idx, (col) := fifelse(is.na(get(col)), NA_real_, get(col) + 99999)]
  }
  fwrite(poisoned,poison_path)
  e$COMBINED_FILE <- poison_path
  changed <- prepare_forecast_data(e,id,p)
  stopifnot(isTRUE(all.equal(original$scaler,changed$scaler,tolerance=1e-12)))
  fields <- setdiff(intersect(all.vars(formula), names(original$test)), 'cases')
  a <- original$test[date <= cutoff, c('municipio','date',fields), with=FALSE]
  b <- changed$test[date <= cutoff, c('municipio','date',fields), with=FALSE]
  setorder(a,municipio,date); setorder(b,municipio,date)
  stopifnot(isTRUE(all.equal(a,b)), isTRUE(all.equal(original$train,changed$train,tolerance=1e-12)))
  stopifnot(all(is.na(original_inference$data$cases[original_inference$prediction_rows])),
    max(available_date(original$train$date,p$case_reporting_delay_days)) < as.Date(p$target_start),
    uniqueN(original$test$date) == 52L)
}
unlink(poison_path)
cat('All 13 actual-data forecast leakage tests passed.\n')
