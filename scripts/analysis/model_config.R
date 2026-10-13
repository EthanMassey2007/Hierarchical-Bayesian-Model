# One manuscript configuration shared by every R-INLA model.
config_file <- file.path(BASE_DIR, "config", "manuscript_analysis.csv")
analysis_config <- data.table::fread(config_file)
if (nrow(analysis_config) != 1L ||
    !all(c("weather_lag_weeks", "case_lag_weeks", "selection_metric", "selection_years") %in% names(analysis_config)))
  stop("Invalid manuscript analysis configuration.")
for (field in c("weather_lag_weeks", "case_lag_weeks")) {
  value <- analysis_config[[field]]
  if (length(value) != 1L || !is.finite(value) || value < 1 || value != as.integer(value))
    stop("Lag settings must be positive integer weeks.")
}
WEATHER_LAG_WEEKS <- as.integer(analysis_config$weather_lag_weeks)
CASE_LAG_WEEKS <- as.integer(analysis_config$case_lag_weeks)
