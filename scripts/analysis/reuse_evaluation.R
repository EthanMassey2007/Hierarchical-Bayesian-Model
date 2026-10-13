# Reuse only model bundles whose fitting inputs and implementation are unchanged.
# Changes to shared model helpers, configuration or data require a full refit.
required_refits <- function(previous, current, registry, base_dir) {
  compared <- merge(previous, current, by = "path", all = TRUE, suffixes = c("_old", "_new"))
  changed <- compared[is.na(md5_old) | is.na(md5_new) | md5_old != md5_new, path]
  orchestration <- file.path(base_dir, "scripts", "analysis",
                             c("run_all_models_collect_results.R", "reuse_evaluation.R"))
  fitting_changes <- setdiff(changed, orchestration)
  if (length(setdiff(fitting_changes, registry$script_path))) return(registry$model)
  needed <- registry[script_path %in% fitting_changes, model]
  # These four scripts source S2's data preparation, scaling and fitting helpers.
  if ("S2" %in% needed) needed <- union(needed, intersect(registry$model, c("S8", "S9", "S10", "S11")))
  needed
}

prepare_reuse <- function(old_run, new_dir, rerun_models) {
  if (!grepl("^[A-Za-z0-9_-]+$", old_run)) stop("Invalid reuse run ID.")
  old_dir <- file.path(OUTPUT_DIR, "evaluation_runs", old_run)
  old_status <- fread(file.path(old_dir, "run_status.csv"))
  if (!setequal(old_status$model, model_registry$model) || any(old_status$status != "ok") ||
      !file.exists(file.path(old_dir, "results_table.csv"))) stop("Reuse requires a complete prior run.")
  previous <- fread(file.path(old_dir, "input_fingerprints.csv"))
  needed <- required_refits(previous, input_fingerprints(), model_registry, BASE_DIR)
  if (length(setdiff(needed, rerun_models)))
    stop("Requested partial rerun omits models affected by changed fitting inputs: ", paste(setdiff(needed, rerun_models), collapse=", "))
  # Verify the previous run's published artifacts before any new model overwrites them.
  artifacts <- fread(file.path(old_dir, "artifact_fingerprints.csv"))
  if (any(!file.exists(artifacts$path)) ||
      !identical(artifacts$md5, unname(tools::md5sum(artifacts$path))))
    stop("Prior artifacts changed; cannot reuse unverified outputs.")
  reused <- setdiff(model_registry$model, rerun_models)
  for (id in reused) {
    manifest_file <- file.path(old_dir, paste0(id, "_manifest.csv"))
    prediction_file <- file.path(old_dir, paste0(id, "_predictions.csv"))
    manifest <- fread(manifest_file)
    if (nrow(manifest) != 1L || manifest$model != id || manifest$run_id != old_run ||
        manifest$prediction_md5 != unname(tools::md5sum(prediction_file)))
      stop("Invalid prior bundle for reuse: ", id)
    manifest[, source_run_id := if ("source_run_id" %in% names(manifest)) source_run_id else old_run]
    manifest[, run_id := basename(new_dir)]
    if (!file.copy(prediction_file, new_dir)) stop("Failed to copy verified predictions.")
    fwrite(manifest, file.path(new_dir, paste0(id, "_manifest.csv")))
  }
  fwrite(data.table(model = reused, source_run_id = old_run, reason = "unchanged_fitting_inputs"),
         file.path(new_dir, "reused_models.csv"))
  reused
}
