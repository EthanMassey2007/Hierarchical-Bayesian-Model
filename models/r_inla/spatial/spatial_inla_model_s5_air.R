# =========================================================
# S5-air: S2 + air mobility using R-INLA
# =========================================================
# This script mirrors the non-spatial M5 feature set:
#   rainfall_lag + humidity_lag + temperature_lag + idhm + log_cases_lag
# and adds:
#   1. a BYM2 spatial random effect over connected municipalities,
#   2. an IID effect for municipalities isolated in the adjacency graph,
#   3. neighbor_log_cases_lag, the adjacency-based spatial lag of cases.
#   4. air_passenger_week_lag_log, a previous-month air passenger mobility covariate.

suppressPackageStartupMessages({
  library(INLA)
  library(arrow)
  library(data.table)
  library(Matrix)
})


# =========================================================
# Helpers
# =========================================================
`%||%` <- function(x, y) {
  if (is.null(x)) y else x
}


# =========================================================
# Configuration
# =========================================================
DATA_START_YEAR <- 2017
DATA_END_YEAR <- 2023

TRAIN_START_YEAR <- 2017
TRAIN_END_YEAR <- 2022
TEST_START_YEAR <- 2023
TEST_END_YEAR <- 2023

CASE_LAG_WEEKS <- 4
# Weather lag is loaded from config/manuscript_analysis.csv below.

RUN_TRAIN_TEST_EVALUATION <- TRUE
SAVE_OUTPUTS <- TRUE
INLA_NUM_THREADS <- "4:1"
inla.setOption(num.threads = INLA_NUM_THREADS)

BASE_COVARIATES <- c(
  "rainfall_lag",
  "humidity_lag",
  "temperature_lag",
  "idhm",
  "log_cases_lag",
  "neighbor_log_cases_lag",
  "air_passenger_week_lag_log"
)

LAGGED_WEATHER_COVARIATES <- c(
  "rainfall",
  "humidity",
  "temperature"
)


# =========================================================
# Paths
# =========================================================
script_arg <- commandArgs(trailingOnly = FALSE)
script_file_arg <- script_arg[grepl("^--file=", script_arg)]
if (length(script_file_arg) > 0) {
  SCRIPT_DIR <- dirname(normalizePath(sub("^--file=", "", script_file_arg[1])))
} else {
  SCRIPT_DIR <- getwd()
}
PROJECT_DIR_OVERRIDE <- Sys.getenv("HBM_PROJECT_DIR", "")
if (nzchar(PROJECT_DIR_OVERRIDE)) {
  BASE_DIR <- normalizePath(PROJECT_DIR_OVERRIDE)
} else if (dir.exists(file.path(getwd(), "data"))) {
  BASE_DIR <- normalizePath(getwd())
} else if (dir.exists(file.path(SCRIPT_DIR, "data"))) {
  BASE_DIR <- normalizePath(SCRIPT_DIR)
} else {
  candidates <- normalizePath(file.path(SCRIPT_DIR, c("..", "../..", "../../..")), mustWork = FALSE)
  matches <- candidates[dir.exists(file.path(candidates, "data"))]
  if (length(matches) == 0) {
    stop("Could not find project root. Run from the project root or set HBM_PROJECT_DIR.")
  }
  BASE_DIR <- matches[1]
}
DATA_DIR <- file.path(BASE_DIR, "data")
source(file.path(BASE_DIR, "scripts", "analysis", "model_config.R"))
OUTPUT_DIR <- file.path(BASE_DIR, "outputs")

COMBINED_FILE <- file.path(DATA_DIR, "complete_combined_datasets.csv")
MUNICIPIOS_FILE <- file.path(DATA_DIR, "municipios.csv")
HUB_FILE <- file.path(DATA_DIR, "hub_pop_density.csv")
ADJACENCY_FILE <- file.path(DATA_DIR, "adjacency_matrix_correct.parquet")
AIR_FILE <- file.path(DATA_DIR, "aero_anac_2017_2023.parquet")

GRAPH_FILE <- file.path(tempdir(), "rj_municipality_inla.graph")


# =========================================================
# General helpers
# =========================================================
clean_columns <- function(dt) {
  setnames(dt, trimws(tolower(names(dt))))
  dt
}

normalize_name <- function(x) {
  x <- as.character(x)
  x[is.na(x)] <- NA_character_
  x <- trimws(tolower(x))
  x <- gsub("/[a-z]{2}$", "", x)
  x <- stringi::stri_trans_general(x, "Latin-ASCII")
  x <- gsub("\\s+", " ", x)
  trimws(x)
}

epi_week_to_date <- function(year, week) {
  jan4 <- as.Date(sprintf("%d-01-04", year))
  week1_sunday <- jan4 - as.integer(format(jan4, "%w"))
  week1_sunday + (as.integer(week) - 1L) * 7L
}

month_start_date <- function(date) {
  as.Date(sprintf("%s-01", format(date, "%Y-%m")))
}

previous_month_start <- function(date) {
  current <- month_start_date(date)
  as.Date(format(current - 1L, "%Y-%m-01"))
}

compute_metrics <- function(y_true, y_pred) {
  y_true <- as.numeric(y_true)
  y_pred <- as.numeric(y_pred)

  mae <- mean(abs(y_true - y_pred))
  rmse <- sqrt(mean((y_true - y_pred)^2))
  wape <- sum(abs(y_true - y_pred)) / max(sum(abs(y_true)), 1e-9)

  sst <- sum((y_true - mean(y_true))^2)
  sse <- sum((y_true - y_pred)^2)
  r2 <- if (sst > 0) 1 - sse / sst else NA_real_

  data.table(
    mae = mae,
    rmse = rmse,
    wape = wape,
    r2 = r2
  )
}

standardize_train_test <- function(train_dt, test_dt, covariates) {
  means <- train_dt[, lapply(.SD, mean), .SDcols = covariates]
  sds <- train_dt[, lapply(.SD, sd), .SDcols = covariates]

  for (col in covariates) {
    mu <- means[[col]]
    sigma <- sds[[col]]
    if (is.na(sigma) || sigma == 0) {
      stop(sprintf("Cannot standardize %s because its training sd is zero/NA.", col))
    }
    scaled_col <- paste0(col, "_z")
    train_dt[, (scaled_col) := (get(col) - mu) / sigma]
    test_dt[, (scaled_col) := (get(col) - mu) / sigma]
  }

  list(train = train_dt, test = test_dt)
}

standardize_full <- function(dt, covariates) {
  for (col in covariates) {
    mu <- mean(dt[[col]])
    sigma <- sd(dt[[col]])
    if (is.na(sigma) || sigma == 0) {
      stop(sprintf("Cannot standardize %s because its sd is zero/NA.", col))
    }
    dt[, paste0(col, "_z") := (get(col) - mu) / sigma]
  }
  dt
}


# =========================================================
# Municipality lookup
# =========================================================
build_municipio_lookup <- function() {
  municipios <- fread(MUNICIPIOS_FILE)
  municipios <- clean_columns(municipios)

  if (!all(c("city", "ibgeid") %in% names(municipios))) {
    stop("municipios.csv must contain city and ibgeid columns.")
  }

  if ("state" %in% names(municipios)) {
    municipios[, state_code := toupper(as.character(state))]
  } else {
    municipios[, state_code := toupper(sub(".*\\/([A-Za-z]{2})$", "\\1", city))]
  }
  municipios[, municipio := normalize_name(city)]
  municipios[, ibge_code := as.integer(ibgeid)]
  municipios <- municipios[state_code == "RJ" & !is.na(ibge_code)]
  lookup <- unique(municipios[, .(municipio, ibge_code)])
  lookup <- lookup[!duplicated(municipio)]

  hub <- fread(HUB_FILE)
  hub <- clean_columns(hub)
  if (all(c("uf", "nm_municipio", "co_ibge") %in% names(hub))) {
    hub <- hub[toupper(as.character(uf)) == "RJ"]
    hub[, municipio := normalize_name(nm_municipio)]
    hub[, ibge_code := as.integer(co_ibge)]
    hub_lookup <- unique(hub[!is.na(ibge_code), .(municipio, ibge_code)])
    hub_lookup <- hub_lookup[!duplicated(municipio)]
    lookup <- rbindlist(
      list(
        lookup[, source_priority := 1L],
        hub_lookup[, source_priority := 2L]
      ),
      use.names = TRUE
    )
    setorder(lookup, municipio, source_priority)
    lookup <- lookup[!duplicated(municipio)]
    lookup[, source_priority := NULL]
  }

  ambiguous <- lookup[, .N, by = municipio][N > 1]
  if (nrow(ambiguous) > 0) {
    stop("Ambiguous municipality-to-IBGE lookup entries remain after RJ filtering.")
  }

  lookup
}


# =========================================================
# Adjacency helpers
# =========================================================
read_model_adjacency <- function(model_ibge_codes) {
  adj <- as.data.table(read_parquet(ADJACENCY_FILE))

  if (!("co_muni_ori" %in% names(adj))) {
    stop("adjacency_matrix_correct.parquet must contain co_muni_ori.")
  }

  adj[, co_muni_ori := as.integer(co_muni_ori)]
  model_ibge_codes <- as.integer(model_ibge_codes)
  model_code_chr <- as.character(model_ibge_codes)

  missing_rows <- setdiff(model_ibge_codes, adj$co_muni_ori)
  missing_cols <- setdiff(model_code_chr, names(adj))
  if (length(missing_rows) > 0 || length(missing_cols) > 0) {
    stop("Adjacency matrix is missing one or more model municipalities.")
  }

  adj <- adj[match(model_ibge_codes, co_muni_ori)]
  adj_mat <- as.matrix(adj[, ..model_code_chr])
  storage.mode(adj_mat) <- "numeric"
  adj_mat[is.na(adj_mat)] <- 0
  adj_mat[adj_mat != 0] <- 1
  diag(adj_mat) <- 0

  # Keep adjacency symmetric for both BYM2 and the neighbor spatial lag.
  adj_mat <- ((adj_mat + t(adj_mat)) > 0) * 1
  rownames(adj_mat) <- model_code_chr
  colnames(adj_mat) <- model_code_chr

  edge_idx <- which(adj_mat > 0, arr.ind = TRUE)
  edges <- data.table(
    ibge_code = model_ibge_codes[edge_idx[, 1]],
    neighbor_ibge_code = model_ibge_codes[edge_idx[, 2]]
  )

  list(
    matrix = adj_mat,
    edges = edges,
    degree = rowSums(adj_mat)
  )
}


# =========================================================
# Air mobility helper
# =========================================================
build_air_mobility <- function(model_ibge_codes) {
  air <- as.data.table(read_parquet(AIR_FILE))

  required_cols <- c(
    "ano",
    "mes",
    "co_muni_ori",
    "co_muni_des",
    "aero_pass_week"
  )
  missing_cols <- setdiff(required_cols, names(air))
  if (length(missing_cols) > 0) {
    stop(sprintf(
      "aero_anac_2017_2023.parquet is missing required columns: %s",
      paste(missing_cols, collapse = ", ")
    ))
  }

  model_ibge_codes <- as.integer(model_ibge_codes)
  air[, year := suppressWarnings(as.integer(ano))]
  air[, month := suppressWarnings(as.integer(mes))]
  air[, co_muni_ori := suppressWarnings(as.integer(co_muni_ori))]
  air[, co_muni_des := suppressWarnings(as.integer(co_muni_des))]
  air[, aero_pass_week := suppressWarnings(as.numeric(aero_pass_week))]
  air <- air[
    year >= DATA_START_YEAR &
      year <= DATA_END_YEAR &
      month >= 1 &
      month <= 12 &
      !is.na(co_muni_ori) &
      !is.na(co_muni_des) &
      !is.na(aero_pass_week) &
      is.finite(aero_pass_week) &
      aero_pass_week > 0
  ]

  outbound <- air[
    co_muni_ori %in% model_ibge_codes,
    .(ibge_code = co_muni_ori, year, month, air_passenger_week_lag_raw = aero_pass_week)
  ]
  inbound <- air[
    co_muni_des %in% model_ibge_codes,
    .(ibge_code = co_muni_des, year, month, air_passenger_week_lag_raw = aero_pass_week)
  ]

  air_strength <- rbindlist(
    list(outbound, inbound),
    use.names = TRUE
  )[
    ,
    .(air_passenger_week_lag_raw = sum(air_passenger_week_lag_raw)),
    by = .(ibge_code, year, month)
  ]

  air_strength[, air_source_month := as.Date(sprintf("%04d-%02d-01", year, month))]
  air_strength[, c("year", "month") := NULL]
  air_strength[, air_passenger_week_lag_log := log1p(air_passenger_week_lag_raw)]

  if (any(is.na(air_strength$air_passenger_week_lag_log)) ||
      any(!is.finite(air_strength$air_passenger_week_lag_log))) {
    stop("Air mobility aggregation produced invalid values.")
  }
  if (nrow(air_strength) == 0 || sd(air_strength$air_passenger_week_lag_log) == 0) {
    stop("Air mobility has zero variance across model municipality-months.")
  }

  air_strength
}


# =========================================================
# M5 + spatial-lag + air-mobility feature construction
# =========================================================
build_model_dataframe <- function() {
  df <- fread(COMBINED_FILE)
  df <- clean_columns(df)

  required <- c("municipio", "year", "week", "cases", "idhm", LAGGED_WEATHER_COVARIATES)
  missing_cols <- setdiff(required, names(df))
  if (length(missing_cols) > 0) {
    stop(sprintf("Missing required columns: %s", paste(missing_cols, collapse = ", ")))
  }

  df[, municipio := normalize_name(municipio)]
  numeric_cols <- c("year", "week", "cases", "idhm", LAGGED_WEATHER_COVARIATES)
  for (col in numeric_cols) {
    df[, (col) := as.numeric(get(col))]
  }

  original_rows <- nrow(df)
  df <- df[!is.na(municipio) & !is.na(year) & !is.na(week) & !is.na(cases)]
  df[, year := as.integer(year)]
  df[, week := as.integer(week)]
  df <- df[year >= DATA_START_YEAR & year <= DATA_END_YEAR]
  if (!"source_week_start" %in% names(df)) stop("Rebuild the source-aligned panel first.")
  df[, date := as.Date(source_week_start)]
  if (anyNA(df$date) || any(df$date != epi_week_to_date(df$year, df$week)))
    stop("Source reporting dates disagree with epidemiological week keys.")
  df <- df[!is.na(date)]

  lookup <- build_municipio_lookup()
  df <- merge(df, lookup, by = "municipio", all.x = TRUE)
  missing_ibge <- sort(unique(df[is.na(ibge_code), municipio]))
  if (length(missing_ibge) > 0) {
    stop(sprintf(
      "Municipios missing IBGE lookup: %s",
      paste(missing_ibge, collapse = ", ")
    ))
  }
  df[, ibge_code := as.integer(ibge_code)]

  setorder(df, municipio, date)

  weather_lookup <- df[, c("municipio", "date", LAGGED_WEATHER_COVARIATES), with = FALSE]
  setnames(
    weather_lookup,
    LAGGED_WEATHER_COVARIATES,
    paste0(LAGGED_WEATHER_COVARIATES, "_lag")
  )
  weather_lookup[, date := date + WEATHER_LAG_WEEKS * 7L]
  weather_lookup[, weather_lag_source_date := date - WEATHER_LAG_WEEKS * 7L]
  df <- merge(df, weather_lookup, by = c("municipio", "date"), all.x = TRUE)

  expected_weather_source_date <- df$date - WEATHER_LAG_WEEKS * 7L
  bad_weather_lag <- df[
    !is.na(weather_lag_source_date) &
      (weather_lag_source_date != expected_weather_source_date |
         weather_lag_source_date >= date)
  ]
  if (nrow(bad_weather_lag) > 0) {
    stop("Weather lag leakage check failed.")
  }

  case_lookup <- df[, .(municipio, date, cases_lag = cases)]
  case_lookup[, date := date + CASE_LAG_WEEKS * 7L]
  case_lookup[, cases_lag_source_date := date - CASE_LAG_WEEKS * 7L]
  df <- merge(df, case_lookup, by = c("municipio", "date"), all.x = TRUE)

  expected_case_source_date <- df$date - CASE_LAG_WEEKS * 7L
  bad_case_lag <- df[
    !is.na(cases_lag) &
      (cases_lag_source_date != expected_case_source_date |
         cases_lag_source_date >= date)
  ]
  if (nrow(bad_case_lag) > 0) {
    stop("Case lag leakage check failed.")
  }

  df[, log_cases_lag := log1p(cases_lag)]

  df[, row_id := .I]
  adjacency <- read_model_adjacency(sort(unique(df$ibge_code)))
  edge_dt <- adjacency$edges

  neighbor_targets <- df[, .(
    row_id,
    ibge_code,
    date,
    neighbor_lag_source_date = date - CASE_LAG_WEEKS * 7L
  )]
  neighbor_candidates <- merge(
    neighbor_targets,
    edge_dt,
    by = "ibge_code",
    all.x = TRUE,
    allow.cartesian = TRUE
  )

  neighbor_source <- df[, .(
    neighbor_ibge_code = ibge_code,
    neighbor_lag_source_date = date,
    neighbor_cases = cases
  )]
  neighbor_candidates <- merge(
    neighbor_candidates,
    neighbor_source,
    by = c("neighbor_ibge_code", "neighbor_lag_source_date"),
    all.x = TRUE
  )

  neighbor_summary <- neighbor_candidates[
    !is.na(neighbor_cases),
    .(
      neighbor_cases_lag = mean(neighbor_cases),
      neighbor_lag_n = .N
    ),
    by = row_id
  ]
  df <- merge(df, neighbor_summary, by = "row_id", all.x = TRUE, sort = FALSE)
  df[is.na(neighbor_cases_lag), neighbor_cases_lag := 0]
  df[is.na(neighbor_lag_n), neighbor_lag_n := 0L]
  df[, neighbor_lag_source_date := date - CASE_LAG_WEEKS * 7L]
  df[, neighbor_log_cases_lag := log1p(neighbor_cases_lag)]

  bad_neighbor_lag <- df[
    neighbor_lag_n > 0 &
      (neighbor_lag_source_date >= date)
  ]
  if (nrow(bad_neighbor_lag) > 0) {
    stop("Neighbor case lag leakage check failed.")
  }

  air_strength <- build_air_mobility(sort(unique(df$ibge_code)))
  df[, air_source_month := previous_month_start(date)]
  df <- merge(df, air_strength, by = c("ibge_code", "air_source_month"), all.x = TRUE, sort = FALSE)
  df[is.na(air_passenger_week_lag_raw), air_passenger_week_lag_raw := 0]
  df[is.na(air_passenger_week_lag_log), air_passenger_week_lag_log := 0]
  if (any(is.na(df$air_passenger_week_lag_log))) {
    stop("Air mobility is missing for one or more model rows.")
  }
  bad_air_lag <- df[air_source_month >= month_start_date(date)]
  if (nrow(bad_air_lag) > 0) {
    stop("Air mobility lag leakage check failed.")
  }

  df[, cases := pmax(as.integer(round(cases)), 0L)]

  rows_before_drop <- nrow(df)
  df <- df[complete.cases(df[, ..BASE_COVARIATES])]

  cat("M5/S5-air dataframe built\n")
  cat("Original rows:", original_rows, "\n")
  cat("Model rows:", nrow(df), "\n")
  cat("Dropped missing S5-air covariates:", rows_before_drop - nrow(df), "\n")
  cat("Municipios:", uniqueN(df$municipio), "\n")
  cat("Years:", paste(sort(unique(df$year)), collapse = ", "), "\n")
  cat("Rows with at least one neighbor lag value:", sum(df$neighbor_lag_n > 0), "\n")
  cat("Rows with zero previous-month air mobility:", sum(df$air_passenger_week_lag_raw == 0), "\n")

  df[, row_id := NULL]
  setorder(df, municipio, date)
  df
}


# =========================================================
# INLA graph construction
# =========================================================
write_inla_graph <- function(model_ibge_codes, graph_file = GRAPH_FILE) {
  adj <- as.data.table(read_parquet(ADJACENCY_FILE))

  if (!("co_muni_ori" %in% names(adj))) {
    stop("adjacency_matrix_correct.parquet must contain co_muni_ori.")
  }

  adj[, co_muni_ori := as.integer(co_muni_ori)]
  model_ibge_codes <- as.integer(model_ibge_codes)
  model_code_chr <- as.character(model_ibge_codes)

  missing_rows <- setdiff(model_ibge_codes, adj$co_muni_ori)
  missing_cols <- setdiff(model_code_chr, names(adj))
  if (length(missing_rows) > 0 || length(missing_cols) > 0) {
    stop("Adjacency matrix is missing one or more model municipalities.")
  }

  adj <- adj[match(model_ibge_codes, co_muni_ori)]
  adj_mat <- as.matrix(adj[, ..model_code_chr])
  storage.mode(adj_mat) <- "numeric"
  adj_mat[is.na(adj_mat)] <- 0
  adj_mat[adj_mat != 0] <- 1
  diag(adj_mat) <- 0

  # Keep the graph symmetric for the BYM2 spatial effect.
  adj_mat <- ((adj_mat + t(adj_mat)) > 0) * 1

  degree <- rowSums(adj_mat)
  connected_mask <- degree > 0
  connected_codes <- model_ibge_codes[connected_mask]
  connected_mat <- adj_mat[connected_mask, connected_mask, drop = FALSE]

  n <- nrow(connected_mat)
  graph_obj <- inla.matrix2graph(Matrix(connected_mat, sparse = TRUE))
  inla.write.graph(graph_obj, filename = graph_file, mode = "ascii")
  graph <- inla.read.graph(graph_file)

  cat("INLA graph written:", graph_file, "\n")
  cat("Connected graph nodes:", n, "\n")
  cat("Connected graph edges:", sum(connected_mat) / 2, "\n")
  cat("Isolated municipalities:", sum(!connected_mask), "\n")

  list(
    graph = graph,
    graph_file = graph_file,
    lookup = data.table(
      ibge_code = model_ibge_codes,
      degree = degree,
      is_isolated = !connected_mask,
      spatial_idx = ifelse(
        connected_mask,
        match(model_ibge_codes, connected_codes),
        NA_integer_
      )
    )
  )
}


# =========================================================
# Model fitting
# =========================================================
build_inla_formula <- function(graph_file) {
  z_covariates <- paste0(BASE_COVARIATES, "_z")
  formula <- as.formula(paste(
    "cases ~ 1 +",
    paste(z_covariates, collapse = " + "),
    "+ f(week_idx, model = 'iid')",
    "+ f(year_idx, model = 'iid')",
    "+ f(spatial_idx, model = 'bym2', graph = graph_file, scale.model = TRUE)",
    "+ f(isolated_idx, model = 'iid')"
  ))
  environment(formula) <- environment()
  formula
}

fit_spatial_inla <- function(train_dt, graph_file) {
  formula <- build_inla_formula(graph_file)

  inla(
    formula,
    family = "nbinomial",
    data = train_dt,
    control.predictor = list(compute = TRUE),
    control.compute = list(dic = TRUE, waic = TRUE, cpo = TRUE, config = TRUE),
    num.threads = INLA_NUM_THREADS,
    verbose = FALSE
  )
}

predict_inla_mean <- function(fit, new_dt) {
  z_covariates <- paste0(BASE_COVARIATES, "_z")
  pred_dt <- copy(new_dt)
  pred_dt[, cases := NA_integer_]

  # INLA prediction is done by appending rows with missing response.
  fit_dt <- rbindlist(
    list(fit$.model_data, pred_dt),
    use.names = TRUE,
    fill = TRUE
  )

  formula <- fit$.formula
  result <- inla(
    formula,
    family = "nbinomial",
    data = fit_dt,
    control.predictor = list(compute = TRUE, link = 1),
    control.compute = list(dic = FALSE, waic = FALSE, cpo = FALSE),
    num.threads = INLA_NUM_THREADS,
    verbose = FALSE
  )

  pred_rows <- (nrow(fit$.model_data) + 1L):nrow(fit_dt)
  result$summary.fitted.values$mean[pred_rows]
}


# =========================================================
# Main
# =========================================================
main <- function() {
  source(file.path(BASE_DIR, "scripts", "analysis", "common_evaluation.R"))
  df <- build_model_dataframe()

  week_levels <- sort(unique(df$week))
  year_levels <- sort(unique(df$year))

  df[, week_idx := match(week, week_levels)]
  df[, year_idx := match(year, year_levels)]

  spatial_lookup <- unique(df[, .(municipio, ibge_code)])
  setorder(spatial_lookup, municipio)

  graph_info <- write_inla_graph(spatial_lookup$ibge_code)
  spatial_lookup <- merge(
    spatial_lookup,
    graph_info$lookup,
    by = "ibge_code",
    all.x = TRUE,
    sort = FALSE
  )
  spatial_lookup[, isolated_idx := NA_integer_]
  isolated_rows <- which(spatial_lookup$is_isolated)
  if (length(isolated_rows) > 0) {
    spatial_lookup[isolated_rows, isolated_idx := seq_along(isolated_rows)]
  }

  df <- merge(df, spatial_lookup, by = c("municipio", "ibge_code"), all.x = TRUE)
  setorder(df, municipio, date)

  full_dt <- standardize_full(copy(df), BASE_COVARIATES)
  full_fit <- fit_spatial_inla(full_dt, GRAPH_FILE)
  full_fit$.model_data <- full_dt
  full_fit$.formula <- build_inla_formula(GRAPH_FILE)

  cat("\nS5-air full-data fixed effects:\n")
  print(full_fit$summary.fixed)

  criteria <- data.table(
    model = "S5",
    dic = full_fit$dic$dic,
    waic = full_fit$waic$waic
  )
  cat("\nS5-air full-data model criteria:\n")
  print(criteria)
  dir.create(OUTPUT_DIR, showWarnings = FALSE, recursive = TRUE)
  fwrite(criteria, file.path(OUTPUT_DIR, "spatial_inla_s5_air_model_criteria.csv"))
  cat("Criteria:", file.path(OUTPUT_DIR, "spatial_inla_s5_air_model_criteria.csv"), "\n")

  if (RUN_TRAIN_TEST_EVALUATION) {
    train_dt <- df[year >= TRAIN_START_YEAR & year <= TRAIN_END_YEAR]
    test_dt <- df[year >= TEST_START_YEAR & year <= TEST_END_YEAR]

    test_start_date <- min(test_dt$date)
    test_rows_before_lag_filter <- nrow(test_dt)
    test_dt <- test_dt[
      cases_lag_source_date < test_start_date &
        neighbor_lag_source_date < test_start_date
    ]
    dropped_test_lag_rows <- test_rows_before_lag_filter - nrow(test_dt)

    test_dt <- restrict_evaluation_window(test_dt)
    scaled <- standardize_train_test(copy(train_dt), copy(test_dt), BASE_COVARIATES)
    train_dt <- scaled$train
    test_dt <- scaled$test

    train_fit <- fit_spatial_inla(train_dt, GRAPH_FILE)
    train_fit$.model_data <- train_dt
    train_fit$.formula <- build_inla_formula(GRAPH_FILE)

    train_pred <- train_fit$summary.fitted.values$mean
    test_pred <- predict_inla_mean(train_fit, test_dt)

    write_evaluation_bundle("S5", train_dt, test_dt, test_pred, full_dt,
      OUTPUT_DIR, criteria, TRAIN_START_YEAR, TRAIN_END_YEAR)
    train_metrics <- compute_metrics(train_dt$cases, train_pred)
    train_metrics[, split := "train"]
    test_metrics <- compute_metrics(test_dt$cases, test_pred)
    test_metrics[, split := "test"]
    metrics <- rbindlist(list(train_metrics, test_metrics), use.names = TRUE)
    metrics[, model := "S5"]
    metrics <- annotate_model_metrics(metrics, train_dt, test_dt)
    setcolorder(metrics, c("model", "split", "mae", "rmse", "wape", "r2"))

    cat("\nTrain/test evaluation split:\n")
    cat("Train rows:", nrow(train_dt), "\n")
    cat("Test rows:", nrow(test_dt), "\n")
    cat("Dropped test rows with own/neighbor lagged cases inside test period:", dropped_test_lag_rows, "\n")
    cat("No-leakage policy: scaler fit on training data only.\n")
    cat("No-leakage policy: test own-case and neighbor-case lags must come from before test start.\n")

    cat("\nS5-air train/test metrics:\n")
    print(metrics)

    cat("\nS5-air train-fit fixed effects:\n")
    print(train_fit$summary.fixed)

    if (SAVE_OUTPUTS) {
      dir.create(OUTPUT_DIR, showWarnings = FALSE, recursive = TRUE)
      fwrite(metrics, file.path(OUTPUT_DIR, "spatial_inla_s5_air_train_test_metrics.csv"))
      output <- copy(test_dt[, .(municipio, year, week, date, cases)])
      output[, predicted_cases := test_pred]
      fwrite(output, file.path(OUTPUT_DIR, "spatial_inla_s5_air_test_predictions.csv"))
    }
  }
}

if (Sys.getenv("INLA_RUN_MODEL", "1") == "1") {
  main()
}
