# Joint posterior summaries for sums of fixed and varying climate coefficients.
# Marginal variances or marginal quantiles cannot be added to obtain intervals.
draw_effect_components <- function(fit, terms, n = 4000L, seed = 271828L) {
  set.seed(seed)  # INLA's seed alone does not seed R's hyperparameter sampling.
  selection <- setNames(rep(list(0L), length(terms)), terms)
  samples <- INLA::inla.posterior.sample(
    n, fit, selection = selection, seed = seed, num.threads = "1:1",
    parallel.configs = FALSE
  )
  draws <- vapply(samples, function(x) as.numeric(x$latent), numeric(length(samples[[1]]$latent)))
  rownames(draws) <- rownames(samples[[1]]$latent)
  if (any(!is.finite(draws))) stop("Non-finite joint posterior samples.")
  draws
}

summarize_effect_draws <- function(draws, point_mean) {
  if (!is.numeric(draws) || length(draws) < 2L || any(!is.finite(draws)))
    stop("Invalid effect draws.")
  qs <- quantile(draws, c(.025, .975), names = FALSE)
  c(effect_mean = point_mean, effect_sd = sd(draws),
    effect_q025 = qs[1], effect_q975 = qs[2],
    relative_risk = exp(point_mean),
    relative_risk_q025 = exp(qs[1]), relative_risk_q975 = exp(qs[2]))
}

summarize_joint_slopes <- function(fit, lookup, climate, indices) {
  fixed_term <- paste0(climate, "_lag_z")
  terms <- c(fixed_term, indices)
  draws <- fit$.effect_draws
  if (is.null(draws)) draws <- draw_effect_components(fit, terms)
  fixed_name <- paste0(fixed_term, ":1")
  if (!fixed_name %in% rownames(draws)) stop("Missing fixed-effect posterior draws.")
  values <- lapply(seq_len(nrow(lookup)), function(i) {
    summed <- draws[fixed_name, ]
    point <- fit$summary.fixed[fixed_term, "mean"]
    for (idx in indices) {
      id <- lookup[[idx]][i]
      component <- paste0(idx, ":", id)
      if (!component %in% rownames(draws)) stop("Missing random-effect posterior draws.")
      summed <- summed + draws[component, ]
      random <- fit$summary.random[[idx]]
      point <- point + random$mean[match(id, random$ID)]
    }
    summarize_effect_draws(summed, point)
  })
  result <- as.data.table(do.call(rbind, values))
  setnames(result, paste0(climate, "_", names(result)))
  cbind(copy(lookup), result)
}

summarize_joint_regions <- function(fit, climate, reference, regions, interactions) {
  fixed_term <- paste0(climate, "_lag_z")
  draws <- draw_effect_components(fit, c(fixed_term, interactions))
  other <- setdiff(regions, reference)
  result <- rbindlist(lapply(c(reference, other), function(region) {
    summed <- draws[paste0(fixed_term, ":1"), ]
    point <- fit$summary.fixed[fixed_term, "mean"]
    if (region != reference) {
      term <- interactions[match(region, other)]
      summed <- summed + draws[paste0(term, ":1"), ]
      point <- point + fit$summary.fixed[term, "mean"]
    }
    value <- as.data.table(as.list(summarize_effect_draws(summed, point)))
    setnames(value, paste0(climate, "_", names(value)))
    cbind(data.table(region = region), value)
  }))
  setorder(result, region)
  result
}
