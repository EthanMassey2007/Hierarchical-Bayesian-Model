#!/usr/bin/env python3
"""Export replacement table fragments and narrowly scoped manuscript changes."""
import csv
from pathlib import Path
from verify_evaluation import verify_evaluation

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "outputs"


def read(path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def table(caption, label, headers, rows, note):
    return "\n".join([
        r"\begin{table}[htbp]", r"\centering", rf"\caption{{{caption}}}",
        rf"\label{{{label}}}", r"\begin{tabular}{l" + "r" * (len(headers)-1) + "}",
        r"\hline", " & ".join(headers) + r" \\", r"\hline",
        *[" & ".join(row) + r" \\" for row in rows], r"\hline", r"\end{tabular}",
        r"\par\smallskip", r"\begin{minipage}{0.98\linewidth}\footnotesize",
        r"\textit{Note.} " + note, r"\end{minipage}", r"\end{table}", ""
    ])


def main():
    run = verify_evaluation(ROOT, ["all_model_results_table.csv", "s8_rainfall_municipality_fixed_effects.csv", "s10_rainfall_time_fixed_effects.csv"])
    rows = read(OUT / "all_model_results_table.csv")
    models = {r["model"].replace("R_M", "M"): r for r in rows}
    lagrows = read(OUT / "lag_selection_pre2023/s2_climate_lag_sensitivity.csv")
    decision = read(OUT / "lag_selection_pre2023/selection_decision.csv")[0]
    lag = int(decision["weather_lag_weeks"])
    common = rows[0]
    note = (f"All models were evaluated on the same {common['test_n']} municipality-week observations "
            f"from {common['test_start']} to {common['test_end']}, after training on available "
            "2017--2022 observations. WAPE is a proportion; lower MAE, RMSE and WAPE indicate smaller errors. "
            "Training samples may differ between models.")
    sections = [
        ("Bayesian model comparison results.", "tab:model_comparison", ["M0", "M4"], False),
        ("Performance of baseline climatic and socioeconomic models.", "tab:nonspatial_baseline_results", [f"M{i}" for i in range(4)], False),
        ("Performance of models including lagged dengue cases.", "tab:nonspatial_lagged_dengue_results", ["M4", "M5"], False),
        ("Spatial and neighboring-case models.", "tab:spatial_neighboring_case_results", ["S1", "S2", "S3"], True),
        ("Mobility sensitivity models.", "tab:mobility_spatial_results", ["S2", "S4", "S5"], True),
        ("Climate-effect heterogeneity models.", "tab:climate_heterogeneity_results", ["S2"]+[f"S{i}" for i in range(6,12)], True),
    ]
    fragments = []
    for caption, label, names, criteria in sections:
        fields = (["dic", "waic"] if criteria else []) + ["mae", "rmse", "wape", "r2"]
        headers = ["Model"] + (["DIC", "WAIC"] if criteria else []) + ["MAE", "RMSE", "WAPE", "$R^2$"]
        if criteria and len({models[n]["fit_signature"] for n in names}) != 1:
            raise ValueError("Cannot put incomparable DIC/WAIC in one table.")
        values = [[name]+[f"{float(models[name][f]):.4f}" if f in ("wape","r2") else f"{float(models[name][f]):.2f}" for f in fields] for name in names]
        suffix = (" DIC and WAIC describe separate full-data fits on identical response observations." if criteria else
                  " DIC and WAIC are omitted because fitted response sets differ.")
        fragments.append(table(caption, label, headers, values, note+suffix))
    fragments.insert(0, table(
        "Climate lag sensitivity using pre-2023 validation.", "tab:climate lag comparison",
        ["Climate lag (weeks)", "CV WAPE", "CV RMSE"],
        [[r["climate_lag_weeks"], f"{float(r['cv_wape']):.4f}", f"{float(r['cv_rmse']):.2f}"]
         for r in sorted(lagrows, key=lambda r: int(r["climate_lag_weeks"]))],
        "Candidates used common municipality-week rows, annual training cutoffs and validation years 2020--2022. "
        "The model was refit annually; observed four-week lagged cases were updated through each validation year. "
        f"WAPE was pooled from absolute-error and case totals and was the selection criterion; {lag} weeks was selected. "
        "These CV errors are distinct from the January 2023 model-comparison errors."))
    (OUT / "manuscript_replacement_tables.tex").write_text("\n".join(fragments))
    winner_wape = min(models, key=lambda m: float(models[m]["wape"]))
    winner_rmse = min(models, key=lambda m: float(models[m]["rmse"]))
    comparable = [m for m in models if models[m]["fit_signature"] == models["S2"]["fit_signature"]]
    best_waic = min(comparable, key=lambda m: float(models[m]["waic"]))
    best_dic = min(comparable, key=lambda m: float(models[m]["dic"]))
    lines = ["# Manuscript changes after the corrected analysis", "", f"Verified model run: `{run}`.", "",
             "These are replacements for affected passages and tables, not a rewrite of the paper.", "",
             "1. **Lag selection.** Replace the previous 11/12-week comparison with:", "",
             f"> Shared climate lags of 4–20 weeks were compared using common municipality-week observations and validation years 2020–2022, with training restricted to preceding years. The dengue case lag remained four weeks. The {lag}-week climate lag had the lowest pooled validation WAPE and was selected for subsequent lagged-climate models. Models were refit annually and conditioned on observed lagged cases available during each validation year.", "",
             f"2. **Lag references.** Change climate-lag references in Methods, equations, model descriptions and captions to {lag} weeks (including t−{lag}). Do not change the four-week case lag. The candidate range is 4–20 weeks.", "",
             "3. **Predictive evaluation.** Use:", "",
             f"> Models were trained on available observations from 2017–2022 and compared on {common['test_n']} shared municipality-week observations from 2–23 January 2023. Case-lag predictors used observations preceding the evaluation origin. This short retrospective evaluation does not establish performance across the full 2023 epidemic or across seasons.", "",
             "4. **Tables.** Replace the corresponding tables with the fragments in `manuscript_replacement_tables.tex`; labels match the supplied manuscript. Do not retain old Accuracy (%) columns or old lag-selection DIC/WAIC values.", "",
             "5. **Predictive rankings and descriptive fit.** The recomputed winners are:", "",
             f"- Lowest January WAPE: {winner_wape}; lowest January RMSE: {winner_rmse}.",
             f"- Lowest WAIC within the S2 fitted-response group: {best_waic}; lowest DIC: {best_dic}.", "",
             "| Model | WAPE | RMSE | DIC | WAIC |", "|---|---:|---:|---:|---:|"]
    for name in ("S2", "S6", "S8", "S10", "S11"):
        r = models[name]
        lines.append(f"| {name} | {float(r['wape']):.4f} | {float(r['rmse']):.4f} | {float(r['dic']):.2f} | {float(r['waic']):.2f} |")
    lines += ["", "Use these numbers to revise the Results, Discussion, abstract and conclusion. Lower DIC/WAIC does not establish superior inference. Treat temporal rainfall variation as exploratory and acknowledge epidemic phase, serotype, interventions, reporting and omitted climate structure as possible contributors.", "",
              "6. **Uncertainty intervals.** Replace the interval-method description with:", "",
              "> Climate-effect credible intervals were calculated from 4,000 joint INLA posterior draws, summing fixed and varying-effect coefficients within each draw before taking the 2.5th and 97.5th percentiles. This preserves posterior dependence between the coefficients. Relative-risk point estimates are exponentiated posterior mean log effects, and interval endpoints are exponentiated quantiles.", "",
              "Recheck every claim that an interval excludes zero (log scale) or one (RR scale), using the regenerated effect CSVs. These are parameter intervals, not predictive intervals.", "",
              "The S10/S11 random walks now preserve actual calendar-week spacing, including weeks missing from the analytic observations. Describe a weekly random walk; do not compress missing weeks into adjacent time steps.", "",
              "7. **Figures and spatial units.** Replace model-comparison, fitted-value and rainfall-effect figures with their regenerated versions. Label S6/S7 geography as IBGE intermediate geographic regions, not mesoregions. Full-data fitted-value plots are descriptive and are not held-out forecasts. S11 temporal curves set the municipality-specific deviation to zero; they are not population-weighted statewide effects.", "",
              "8. **Limitations and transparency.** State that the validation procedure was corrected after 2023 results had been inspected; it is not a never-inspected external test set. Drainage, housing, vegetation, elevation, water storage and population density remain hypotheses unless directly tested. No causal mechanism is established by these models.", "",
              "9. **Residual diagnostics and correlations.** Replace any reported Moran's I statistics from `s2_morans_i_diagnostic.csv` and the correlation figure from `correlation_matrix_final_model_pearson_heatmap.png`. Do not reuse older numeric examples in the README or archived outputs.", ""]
    s6, s8, s11 = models["S6"], models["S8"], models["S11"]
    if all(float(s6[k]) < float(s8[k]) for k in ("wape", "rmse")):
        scale = "S6 had lower WAPE and RMSE than S8 on this January evaluation, consistent with more stable prediction at an intermediate spatial scale in this sample. This does not establish that regional slopes are generally superior to municipal slopes."
    elif all(float(s8[k]) < float(s6[k]) for k in ("wape", "rmse")):
        scale = "S8 had lower WAPE and RMSE than S6 on the corrected January evaluation. Remove the earlier claim that regional heterogeneity outperformed municipality-level heterogeneity; that spatial-scale conclusion is not supported by the corrected results."
    else:
        scale = "S6 and S8 traded off WAPE and RMSE in the corrected January evaluation. Do not claim that either spatial scale was uniformly superior."
    if all(float(models["S2"][k]) < float(s6[k]) for k in ("wape", "rmse")):
        scale += " However, S6 did not outperform the fixed-rainfall S2 model on these metrics, so this comparison does not establish a predictive benefit from adding regional rainfall slopes."
    lines += ["## Exact spatial-scale interpretation", "", scale, ""]
    if winner_wape in ("S10", "S11") or winner_rmse in ("S10", "S11"):
        lines += ["## Temporal-versus-spatial conclusion", "",
                  "Remove the earlier claim that spatial heterogeneity consistently generalized better than temporal heterogeneity: the corrected January comparison does not support it. Temporal associations remain exploratory because validation is short and unmeasured time-varying processes may contribute, not because temporal models necessarily predict worse.", ""]

    if winner_wape == winner_rmse == "S10" and best_dic == best_waic == "S11":
        lines += ["## Replacement principal-finding contrast", "",
                  "> S10 achieved the lowest WAPE and RMSE in the January 2023 evaluation, while S11 had the lowest DIC and WAIC on the common full-data fitting sample. Adding municipality-specific rainfall deviations to the temporal model improved information-criterion fit but did not improve prediction in this short evaluation window. Lower DIC and WAIC therefore do not establish superior inference or generalization. Time-varying rainfall associations remain conditional on the included covariates and may also reflect unmeasured epidemic and reporting processes.", ""]
    if not (winner_wape == "S6" and winner_rmse == "S6"):
        lines += ["**The earlier blanket claim that S6 was best predictively must change.** Name the metric-specific winners reported above, in the abstract, Results, Discussion and conclusion.", ""]
    lines += ["## Updated fixed rainfall coefficients", "",
              "S6's fixed coefficient is for the Rio de Janeiro reference region. For S8/S10/S11, it is the coefficient at zero varying-effect deviations.", "",
              "| Model | Mean log effect | 95% marginal credible interval | Exponentiated mean log effect |", "|---|---:|---:|---:|"]
    import math
    effect_files = {"S6": "spatial_inla_s6_rainfall_region_fixed_effects.csv",
                    "S8": "s8_rainfall_municipality_fixed_effects.csv",
                    "S10": "s10_rainfall_time_fixed_effects.csv",
                    "S11": "s11_rainfall_spacetime_fixed_effects.csv"}
    for model, filename in effect_files.items():
        effect = next(r for r in read(OUT / filename) if r["term"] == "rainfall_lag_z")
        lines.append(f"| {model} | {float(effect['mean']):.4f} | {float(effect['0.025quant']):.4f} to {float(effect['0.975quant']):.4f} | {math.exp(float(effect['mean'])):.4f} |")
    lines += ["", "## Updated S6 regional rainfall associations", "",
              "| Region | RR point estimate | Joint-posterior 95% credible interval |", "|---|---:|---:|"]
    for effect in read(OUT / "spatial_inla_s6_rainfall_region_full_effects.csv"):
        lines.append(f"| {effect['region']} | {float(effect['rainfall_relative_risk']):.4f} | {float(effect['rainfall_relative_risk_q025']):.4f} to {float(effect['rainfall_relative_risk_q975']):.4f} |")
    lines.append("")
    (OUT / "manuscript_changes.md").write_text("\n".join(lines))
    print(OUT / "manuscript_changes.md")

if __name__ == "__main__":
    main()
