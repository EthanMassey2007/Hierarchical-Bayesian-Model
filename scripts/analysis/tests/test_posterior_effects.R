library(data.table)
source("scripts/analysis/posterior_effects.R")
# Perfectly negatively correlated components sum to a constant. Adding their
# marginal intervals or variances would wrongly report nonzero uncertainty.
x <- seq(-2, 2, length.out = 1000)
fit <- list(summary.fixed = data.frame(mean = 1, row.names = "rainfall_lag_z"),
            summary.random = list(slope = data.frame(ID = 1L, mean = 2)))
fit$.effect_draws <- rbind(x + 1, 2 - x)
rownames(fit$.effect_draws) <- c("rainfall_lag_z:1", "slope:1")
r <- summarize_joint_slopes(fit, data.table(slope = 1L), "rainfall", "slope")
stopifnot(abs(r$rainfall_effect_sd) < 1e-12,
          abs(r$rainfall_effect_q025 - 3) < 1e-12,
          abs(r$rainfall_effect_q975 - 3) < 1e-12)
# Exercise INLA's actual selected latent naming and fixed-term sampler.
suppressPackageStartupMessages(library(INLA))
y <- c(2,4,3,5,6,4,8,7,10,9)
z <- seq(-1,1,length.out=length(y))
toy <- inla(y ~ 1 + z, data=data.frame(y,z), family="poisson",
            control.compute=list(config=TRUE), num.threads="1:1")
draws <- draw_effect_components(toy, c("(Intercept)", "z"), n=50L)
stopifnot(all(c("(Intercept):1", "z:1") %in% rownames(draws)), ncol(draws)==50L)
draws_again <- draw_effect_components(toy, c("(Intercept)", "z"), n=50L)
stopifnot(isTRUE(all.equal(draws, draws_again, tolerance=1e-12)))
cat("Joint-effect covariance and INLA sampling checks passed.\n")
