suppressPackageStartupMessages({library(data.table); library(INLA)})
root <- normalizePath(Sys.getenv('HBM_PROJECT_DIR', getwd()))
source(file.path(root, 'scripts/forecast/helpers.R'))
p <- read_forecast_protocol(root)
freeze <- Sys.getenv('FREEZE_TEMPORAL_SLOPE', '0') == '1'
out <- file.path(root, if (freeze) 'outputs/temporal_forecast_frozen_sensitivity' else 'outputs/temporal_forecast_diagnostic')
dir.create(out, recursive=TRUE, showWarnings=FALSE)
for (id in c('S10','S11')) {
  registry <- forecast_registry(root)
  e <- load_forecast_model(registry[model == id]$script, root)
  prepared <- prepare_forecast_data(e,id,p)
  if (freeze) {
    last_training_index <- max(prepared$train$rainfall_time_idx)
    stopifnot(max(prepared$train$date) < as.Date(p$target_start))
    prepared$test[, rainfall_time_idx := last_training_index]
  }
  formula <- forecast_formula(e,id)
  inference <- make_inference_data(prepared,formula)
  set.seed(271828)
  fit <- inla(formula, family='nbinomial', data=inference$data,
    control.predictor=list(compute=TRUE,link=1),
    control.compute=list(dic=FALSE,waic=FALSE,cpo=FALSE),num.threads='4:1')
  ix <- inference$prediction_rows
  result <- cbind(prepared$test[,.(municipio,date,cases,rainfall_lag_z,rainfall_time_idx)],
    as.data.table(fit$summary.fitted.values[ix,]),
    as.data.table(fit$summary.linear.predictor[ix,])[,.(eta_mean=mean,eta_sd=sd)])
  fwrite(result,file.path(out,paste0(id,'_prediction_distribution.csv')))
  fwrite(as.data.table(fit$summary.hyperpar,keep.rownames='parameter'),file.path(out,paste0(id,'_hyperparameters.csv')))
  fwrite(as.data.table(fit$summary.random$rainfall_time_idx),file.path(out,paste0(id,'_temporal_states.csv')))
  if (!freeze) saveRDS(fit,file.path(out,paste0(id,'_fit.rds')))
  print(result[order(-mean)][1:5])
}

# Score on the identical keys of the primary analysis, never on a favorable subset.
if (freeze) {
  primary <- readLines(file.path(root, 'outputs/forecast_2023/CURRENT'))
  keys <- fread(file.path(root, 'outputs/forecast_2023', primary, 'common_observations.csv'))
  keys[, date := as.Date(date)]
  metrics <- rbindlist(lapply(c('S10','S11'), function(id) {
    x <- fread(file.path(out,paste0(id,'_prediction_distribution.csv')))
    x[, date := as.Date(date)]
    x <- merge(keys[,.(municipio,date)],x,by=c('municipio','date'))
    stopifnot(nrow(x) == nrow(keys))
    x[, predicted_cases := mean]
    cbind(data.table(model=paste0(id,'_frozen_slope_posthoc')),forecast_metrics(x))
  }))
  fwrite(metrics,file.path(out,'metrics.csv'))
  print(metrics)
  writeLines(c('Post-hoc sensitivity: temporal rainfall coefficient held at its last training-period state.',
    'Original random-walk forecasts and primary rankings are retained.',
    'No 2023 response enters fitting or selects the frozen coefficient. Forecast rule proposed after inspecting 2023.',
    paste('Primary scoring keys:',primary)),file.path(out,'README.txt'))
}
