Sys.setenv(LAG_SENSITIVITY_RUN = "0")
source("models/r_inla/spatial/lag_sensitivity_climate_s2.R")
expect_error <- function(expr) {
  err <- tryCatch({ force(expr); NULL }, error = identity)
  stopifnot(inherits(err, "error"))
}
stopifnot(DATA_END_YEAR == 2022L, all(VALIDATION_YEARS < 2023L))
expect_error(parse_lag_values("4,invalid,8", 4:20, "lags"))
expect_error(parse_lag_values("4,8.5", 4:20, "lags"))
f <- CJ(climate_lag_weeks = c(4L, 8L), validation_year = 2020:2022)
f[, `:=`(train_year_end = validation_year - 1L, train_rows = 20L,
         test_rows = 2L, test_cases_sum = 10, test_abs_error_sum = 4,
         test_sq_error_sum = 10, test_r2 = .5)]
validate_fold_grid(f, c(4L, 8L), 2020:2022)
expect_error(validate_fold_grid(f[-1], c(4L, 8L), 2020:2022))
expect_error(validate_fold_grid(rbind(f, f[1]), c(4L, 8L), 2020:2022))
bad <- copy(f); bad[1, train_year_end := validation_year]
expect_error(validate_fold_grid(bad, c(4L, 8L), 2020:2022))
bad <- copy(f); bad[1, test_cases_sum := 11]
expect_error(validate_fold_grid(bad, c(4L, 8L), 2020:2022))
bad <- copy(f); bad[1, test_sq_error_sum := Inf]
expect_error(validate_fold_grid(bad, c(4L, 8L), 2020:2022))
cat("Lag-selection configuration and incomplete/comparable-fold guards passed.\n")
