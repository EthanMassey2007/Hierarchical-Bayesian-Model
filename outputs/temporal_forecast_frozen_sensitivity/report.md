# Temporal forecast diagnosis and sensitivity

The original frozen-fit random-walk forecasts remain the primary analysis. Their extreme posterior means reflect very wide latent-effect distributions after the training cutoff. No prediction has been clipped or replaced in the primary results.

The post-hoc sensitivity holds the temporal rainfall coefficient at the final training-period state throughout 2023. It retains uncertainty about that state but adds no future random-walk innovations. It assumes a constant future coefficient, not that uncertainty about actual future biology disappears. No 2023 outcomes enter fitting; the forecast rule was proposed after inspecting 2023 and is not independent confirmatory evidence.

| Model | Paraty March 26 mean | Median | WAPE | RMSE |
|---|---:|---:|---:|---:|
| S10 frozen-slope sensitivity | 227.1 | 158.1 | 0.4772 | 54.36 |
| S11 frozen-slope sensitivity | 183.4 | 122.9 | 0.4797 | 54.84 |

Both sensitivity models still perform worse than the primary S1/M5 benchmarks. Their reasonable point forecasts do not establish calibrated uncertainty. Report the original random-walk failure and this sensitivity separately; do not replace the original results or claim improved prospective validation.

Intervals in the distribution exports describe expected counts, not predictive intervals for future observed counts.

Reproduce: `Rscript scripts/forecast/diagnose_temporal.R` and `FREEZE_TEMPORAL_SLOPE=1 Rscript scripts/forecast/diagnose_temporal.R`. INLA numerical integration and optimization can vary on refitting, especially for the unstable extreme-tail means.
