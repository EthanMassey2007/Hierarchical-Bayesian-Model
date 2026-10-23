> **Correction in progress:** Source data and R-INLA calendars corrected; all 13 adversarial forecast tests pass. Corrected-data lag selection and model reruns are pending. See `data_sources/rebuilt/manifest.json`.

> **Source audit update, 23 October 2026:** Nearby preparation scripts and matching source tables were located. The audit found use of long-term average rainfall (`rfh_avg`) and a case/rainfall week-calendar mismatch. Resolve these before publication. See [detailed findings](outputs/publication_audit/findings.md). Earlier statements below about missing preparation code are superseded in part; the full-history rainfall construction remains unverified.

# Publication readiness and remaining evidence

## Implemented and testable

- A declared full-year 2023 weekly forecast protocol with fixed training parameters.
- Identical scoring rows spanning all 52 weeks; exclusions are reported.
- Explicit source-week end dates and a 14-day assumed reporting delay.
- Training-only scaling, exact calendar lags, and all 2023 responses masked in INLA.
- Adversarial future-value tests for all 13 eligible models; independent score and provenance audit.
- Contemporaneous-weather models excluded from forecasting; unverified monthly-air inputs excluded.
- A four-week persistence benchmark and quarterly/weekly metrics.
- Descriptive DIC/WAIC and parameter maps separated from forecasting results.
- Existing joint-posterior intervals retained; temporal priors preserve calendar gaps.
- Per-run source/data fingerprints, source snapshots, package versions and reproducible commands.

## Cannot be certified from the supplied repository

1. **Historical data availability and revisions.** The panel is a later download.
   Issue-date data vintages and actual release dates are absent. Fourteen days is
   an assumption, not a verified reporting schedule. Acquire historical vintages
   for an operational validation, or disclose this limitation and present the
   results as retrospective forecasts conditional on availability assumptions.
2. **Rainfall approximation.** Source calendar alignment and reconstruction have
   been corrected. Rainfall is allocated uniformly within observed dekads, then
   aggregated to case weeks. Disclose this approximation; daily observed data
   would permit a stronger sensitivity analysis. Old model results are superseded
   and replacement fits must finish and pass their audits before manuscript use.
3. **Static inputs.** Confirm the source dates and historical applicability of
   IDHM, regions, geographic adjacency and road/fluvial connectivity. Treat S4 as
   a sensitivity analysis conditional on the supplied fixed network.
4. **Public redistribution.** Confirm source licenses and the origin/license of
   `data/RJ.json`, as already noted in DATA_AVAILABILITY.md. Add the author's
   chosen repository license and software citation before public release; a
   license cannot be chosen on behalf of upstream data owners.
5. **Validation history.** 2023 results had been inspected before this protocol
   was corrected. Disclose that chronology; do not label 2023 an untouched
   external test or claim prospective validation.

The implemented analysis can be reviewed and reproduced from the supplied panel.
These unresolved facts mean a blanket statement of “zero data leakage” or
“ready for public release with no remaining checks” is not justified.
