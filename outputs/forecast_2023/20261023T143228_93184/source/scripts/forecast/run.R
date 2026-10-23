suppressPackageStartupMessages({library(data.table); library(INLA)})
root <- normalizePath(Sys.getenv('HBM_PROJECT_DIR', getwd()))
source(file.path(root, 'scripts/forecast/helpers.R'))
p <- read_forecast_protocol(root)
decision <- fread(file.path(root, 'outputs/lag_selection_pre2023/selection_decision.csv'))
stopifnot(nrow(decision) == 1L, decision$status == 'complete',
          decision$weather_lag_weeks == p$weather_lag_weeks,
          decision$panel_md5 == unname(tools::md5sum(file.path(root, 'data/complete_combined_datasets.csv'))))
registry <- forecast_registry(root)
run_id <- paste0(format(Sys.time(), '%Y%m%dT%H%M%S'), '_', Sys.getpid())
folder <- file.path(root, 'outputs/forecast_2023', run_id)
dir.create(folder, recursive = TRUE)
writeLines('running', file.path(folder, 'STATUS'))
options(error = function() {writeLines('failed', file.path(folder, 'STATUS')); quit(status = 1L)})
raw <- fread(file.path(root, 'data/complete_combined_datasets.csv'))
stopifnot(!anyDuplicated(raw[, .(municipio, year, week)]),
          all(is.na(raw$cases) | (is.finite(raw$cases) & raw$cases >= 0 & raw$cases == floor(raw$cases))),
          all(raw$week >= 1 & raw$week <= 53))

fingerprints <- function() {
  files <- unique(c(registry$script,
    file.path(root, 'scripts/forecast', c('helpers.R', 'run.R', 'protocol.csv')),
    file.path(root, 'scripts/analysis/model_config.R'),
    file.path(root, 'config/manuscript_analysis.csv'),
    file.path(root, 'outputs/lag_selection_pre2023/selection_decision.csv'),
    list.files(file.path(root, 'data'), full.names = TRUE)))
  files <- sort(files[file.info(files)$isdir == FALSE])
  data.table(path = substring(files, nchar(root) + 2L), md5 = unname(tools::md5sum(files)))
}
inputs <- fingerprints()
fwrite(inputs, file.path(folder, 'input_fingerprints.csv'))
fwrite(p, file.path(folder, 'protocol.csv'))
writeLines(capture.output(sessionInfo()), file.path(folder, 'R_session.txt'))
# Snapshot the sources for review even when the working tree later changes.
for (path in inputs$path[!startsWith(inputs$path, 'data/')]) {
  destination <- file.path(folder, 'source', path)
  dir.create(dirname(destination), recursive = TRUE, showWarnings = FALSE)
  file.copy(file.path(root, path), destination)
}
all_predictions <- list()
all_manifests <- list()
for (i in seq_len(nrow(registry))) {
  id <- registry$model[i]
  cat('\nForecasting', id, format(Sys.time()), '\n'); flush.console()
  e <- load_forecast_model(registry$script[i], root)
  stopifnot(e$WEATHER_LAG_WEEKS == p$weather_lag_weeks, e$CASE_LAG_WEEKS == p$case_lag_weeks)
  prepared <- prepare_forecast_data(e, id, p)
  formula <- forecast_formula(e, id)
  inference <- make_inference_data(prepared, formula)
  stopifnot(all(is.na(inference$data$cases[inference$prediction_rows])),
            sum(!is.na(inference$data$cases)) == nrow(prepared$train))
  set.seed(271828)
  fit <- inla(formula, family = 'nbinomial', data = inference$data,
    control.predictor = list(compute = TRUE, link = 1),
    control.compute = list(dic = FALSE, waic = FALSE, cpo = FALSE),
    num.threads = '4:1', verbose = FALSE)
  columns <- intersect(c('municipio', 'date', 'issue_date', 'cases', 'cases_lag',
    'cases_lag_source_date', 'neighbor_lag_source_date', 'distance_lag_source_date',
    'weather_lag_source_date'), names(prepared$test))
  prediction <- copy(prepared$test[, ..columns])
  prediction[, `:=`(model = id, predicted_cases = fit$summary.fitted.values$mean[inference$prediction_rows])]
  forecast_metrics(prediction)
  fwrite(prediction, file.path(folder, paste0(id, '_predictions.csv')))
  fwrite(prepared$scaler, file.path(folder, paste0(id, '_scaler.csv')))
  fwrite(prepared$availability, file.path(folder, paste0(id, '_availability.csv')))
  fwrite(prepared$train[, .(municipio, date, cases)], file.path(folder, paste0(id, '_training_observations.csv')))
  all_predictions[[id]] <- prediction
  all_manifests[[id]] <- data.table(model = id, n_train = nrow(prepared$train),
    training_start = min(prepared$train$date), training_end = max(prepared$train$date),
    latest_training_available_date = max(available_date(prepared$train$date, p$case_reporting_delay_days)),
    eligible_n = nrow(prediction), eligible_weeks = uniqueN(prediction$date),
    first_issue = min(prediction$issue_date), last_issue = max(prediction$issue_date),
    training_responses_2023 = sum(prepared$train$year == 2023L),
    masked_test_responses = sum(is.na(inference$data$cases[inference$prediction_rows])))
  fwrite(rbindlist(all_manifests), file.path(folder, 'model_manifests.csv'))
  rm(fit, inference, prepared, e); gc()
}
keys <- Reduce(function(a,b) merge(a,b,by=c('municipio','date')),
               lapply(all_predictions, function(x) x[, .(municipio,date)]))
expected_weeks <- seq(as.Date(p$target_start), as.Date(p$target_end), by = 'week')
if (!setequal(keys$date, expected_weeks)) stop('Common evaluation does not cover all 52 weeks.')
aligned <- lapply(all_predictions, function(x) merge(keys,x,by=c('municipio','date'),sort=TRUE))
reference <- aligned[[1]]$cases
if (!all(vapply(aligned, function(x) identical(x$cases,reference), logical(1)))) stop('Outcomes disagree.')
long <- rbindlist(aligned, fill = TRUE)
fwrite(long, file.path(folder, 'common_predictions.csv'))
fwrite(aligned[[1]][, .(municipio,date,cases)], file.path(folder, 'common_observations.csv'))
coverage <- rbindlist(lapply(names(all_predictions), function(id)
  data.table(model=id, eligible_n=nrow(all_predictions[[id]]), common_n=nrow(keys),
             excluded_n=nrow(all_predictions[[id]])-nrow(keys))))
fwrite(coverage, file.path(folder, 'coverage.csv'))
metrics <- long[, forecast_metrics(.SD), by = model]
# Persistence is an actual out-of-sample benchmark, not an INLA fitted value.
persistence <- copy(aligned[['M5']])
persistence[, `:=`(model = 'Persistence4', predicted_cases = cases_lag)]
fwrite(persistence, file.path(folder, 'persistence_predictions.csv'))
metrics <- rbindlist(list(metrics, persistence[, forecast_metrics(.SD), by = model]))
setorder(metrics, wape, rmse)
fwrite(metrics, file.path(folder, 'metrics.csv'))
long[, quarter := paste0('Q', (as.integer(format(date,'%m'))-1L)%/%3L+1L)]
fwrite(long[, forecast_metrics(.SD), by=.(model,quarter)], file.path(folder,'quarterly_metrics.csv'))
fwrite(long[, forecast_metrics(.SD), by=.(model,date)], file.path(folder,'weekly_metrics.csv'))
if (!identical(inputs, fingerprints())) stop('Code/data changed while forecasts were running.')
artifacts <- list.files(folder, pattern = '[.]csv$', full.names = TRUE)
fwrite(data.table(path=basename(artifacts),md5=unname(tools::md5sum(artifacts))),
       file.path(folder,'artifact_fingerprints.csv'))
writeLines('complete', file.path(folder, 'STATUS'))
writeLines(run_id, file.path(root, 'outputs/forecast_2023/CURRENT'))
print(metrics)
cat('\nCompleted forecast run:', folder, '\n')
