"""Write verified forecast tables, minimal manuscript edits and a figure."""
import argparse
import csv
import sys
from pathlib import Path
from audit import ROOT, audit, completed_run, rows
from audit_stability import main as audit_stability

DESCRIPTIONS = {
    'M0':'Intercept and municipality/week/year effects',
    'M2':'Lagged climate and IDHM', 'M5':'M2 plus lagged cases',
    'S1':'M5 plus spatial structure', 'S2':'S1 plus neighbor case lag',
    'S3':'Distance-weighted case lag', 'S4':'Road/fluvial connectivity sensitivity',
    'S6':'Regional rainfall slopes', 'S7':'Regional temperature slopes',
    'S8':'Municipal rainfall slopes', 'S9':'Municipal temperature slopes',
    'S10':'Temporal rainfall slope', 'S11':'Municipal and temporal rainfall slopes',
    'Persistence4':'Four-week persistence benchmark',
}

def generate(plot=False):
    result = audit()
    stability = audit_stability()
    folder = completed_run()
    metrics = rows(folder/'metrics.csv')
    protocol = rows(folder/'protocol.csv')[0]
    weather_lag = protocol['weather_lag_weeks']
    training_end = max(r['training_end'] for r in rows(folder/'model_manifests.csv'))
    model_metrics = [r for r in metrics if r['model'] != 'Persistence4']
    wape_winner = min(model_metrics,key=lambda r:float(r['wape']))['model']
    rmse_winner = min(model_metrics,key=lambda r:float(r['rmse']))['model']
    overall_winner = min(metrics,key=lambda r:float(r['wape']))['model']
    keys = rows(folder/'common_observations.csv')
    municipalities = len({r['municipio'] for r in keys})
    counts = [sum(r['date']==date for r in keys) for date in sorted({r['date'] for r in keys})]
    index = {r['model']:r for r in metrics}
    md = ['# Full-year 2023 retrospective forecast results', '',
          f"Verified run: `{folder.name}`. Independent audit: **passed**.", '',
          f"All models use the same **{len(keys):,} municipality-week observations**, spanning "
          f"**52 weeks** and {municipalities} municipalities. Weekly coverage ranges from "
          f"{min(counts)} to {max(counts)} municipalities. Missing covariates exclude some rows.", '',
          f"Among INLA models, **{wape_winner} has the lowest WAPE** and **{rmse_winner} the lowest RMSE**. "
          f"Including the persistence benchmark, the lowest WAPE is achieved by **{overall_winner}**.", '',
          '| Model | Description | WAPE | RMSE | MAE | R² |',
          '|---|---|---:|---:|---:|---:|']
    for r in metrics:
        md.append(f"| {r['model']} | {DESCRIPTIONS[r['model']]} | {float(r['wape']):.4f} | "
                  f"{float(r['rmse']):.4f} | {float(r['mae']):.4f} | {float(r['r2']):.4f} |")
    md += ['', 'Forecasts are issued at the beginning of each target week for its coming seven days. '
           'Parameters and scalers remain frozen; training responses end on the week beginning '
           f'{training_end} under the assumed 14-day reporting delay. Lagged inputs update weekly. '
           f'Climate and case lags are {weather_lag} and four weeks respectively.', '',
           'M1, M3 and M4 use contemporaneous weather and are excluded from forecast ranking. '
           'S5 is excluded because the release dates of monthly air passenger totals are unverified. '
           'Their full-data association analyses remain separate.', '',
           '**Limitations:** The input data were downloaded after 2023, without historical release '
           'vintages. The 14-day reporting delay and availability of static covariates are assumptions. '
           'This is retrospective validation, not proof of zero real-time leakage. The original source '
           'rainfall totals are allocated uniformly within dekads and aggregated to verified source reporting weeks. '
           '2023 had already been inspected before this expanded evaluation was specified.', '',
           'The ranks describe observed errors in this evaluation; they do not establish statistically significant superiority. '
           'Full-data DIC/WAIC describe separate fits and are not forecast scores. Previously generated '
           'January-only rankings and figures must not be presented as these full-year results.', '',
           '[Quarterly metrics](quarterly_metrics.csv) · [Coverage audit](coverage.csv) · '
           '[Independent audit](independent_audit.json)']
    if stability['flagged_models']:
        md[2:2] = ['**FORECAST STABILITY REVIEW REQUIRED:** ' + ', '.join(stability['flagged_models']) +
                   ' produced extreme predictions. The numerical audit verifies arithmetic, not forecast stability. '
                   'Retain these failures in the primary comparison; do not interpret them as acceptable forecasts.', '']
    (folder/'report.md').write_text('\n'.join(md)+'\n')
    latex = [r'\begin{table}[htbp]',r'\centering',
      r'\caption{Retrospective forecasts across all 52 weeks of 2023, evaluated on '+f'{len(keys):,}'+r' shared municipality-week observations. Lower WAPE, RMSE and MAE indicate smaller errors.}',
      r'\label{tab:full_year_forecasts}',r'\begin{tabular}{lrrrr}',r'\hline',
      r'Model & WAPE & RMSE & MAE & $R^2$ \\',r'\hline']
    for r in metrics:
        latex.append(f"{r['model']} & {float(r['wape']):.4f} & {float(r['rmse']):.4f} & {float(r['mae']):.4f} & {float(r['r2']):.4f}"+r' \\')
    latex += [r'\hline',r'\end{tabular}',r'\par\smallskip',
      r'\begin{minipage}{0.95\linewidth}\footnotesize',
      r'Forecasts cover the coming week and assume a 14-day reporting delay after source weeks end. '
      r'Parameters are fixed before the first forecast; lagged inputs update weekly. '
      r'Persistence4 uses the count observed four weeks earlier. '
      r'M1, M3 and M4 require contemporaneous weather; S5 lacks verified air-data release dates. '
      r'These models are excluded from forecast ranking. Retrospective data revisions and historical '
      r'availability are unverified. DIC/WAIC belong to a separate descriptive analysis.',
      r'\end{minipage}',r'\end{table}']
    if stability['flagged_models']:
        latex.insert(-2, r' S10 and S11 exhibit extreme extrapolation and require stability review; arithmetic verification does not establish forecast adequacy.')
    (folder/'forecast_table.tex').write_text('\n'.join(latex)+'\n')
    guide = ['# Minimal manuscript changes for the full-year evaluation','',
      'This supersedes the earlier January-only predictive wording and tables. The full-data '
      'coefficient estimates, credible intervals, maps and DIC/WAIC were not refit by this forecast run.', '',
      '1. **Methods: replace the January-only evaluation description with:**','',
      '> Retrospective weekly forecasts were evaluated across all 52 weeks of 2023. Each forecast '
      'was issued at the start of the target week to predict its coming seven days. A 14-day '
      'reporting delay after the end of each source week was assumed. Model parameters and '
      'standardization were estimated using eligible observations from 2017 through the week '
      f'beginning {training_end} and remained fixed throughout 2023. Four-week case and {weather_lag}-week '
      'climate predictors were updated as they became available under this assumption. No 2023 '
      'outcome was used as a model-fitting response.', '',
      '2. **Methods: explain excluded models:**','',
      '> M1, M3 and M4 were retained as retrospective association models because they use '
      'contemporaneous weather. S5 was excluded from the forecasting comparison because release '
      'dates for monthly air passenger data could not be verified. The remaining models and a '
      'four-week persistence benchmark were scored on identical municipality-week observations.', '',
      '3. **Results: replace January-specific rankings and counts with:**', '',
      f'> The common evaluation sample comprised {len(keys):,} municipality-week observations across '
      f'all 52 weeks of 2023. Among the INLA models, {wape_winner} had the lowest WAPE '
      f"({float(index[wape_winner]['wape']):.4f}) and {rmse_winner} had the lowest RMSE "
      f"({float(index[rmse_winner]['rmse']):.4f}). The four-week persistence benchmark had WAPE "
      f"{float(index['Persistence4']['wape']):.4f} and RMSE {float(index['Persistence4']['rmse']):.4f}.", '',
      '4. **Tables and figures:** use `forecast_table.tex` and `forecast_comparison.png` from this '
      'verified run for the predictive comparison. Remove January-only prediction columns from '
      'the earlier tables, or explicitly label them as a supplementary historical sensitivity '
      'analysis. Do not combine unavailable-predictor models with the forecast ranking. Keep '
      'descriptive DIC/WAIC in their own table with identical-response comparison groups.', '',
      '5. **Discussion, abstract and conclusion:** use the full-year rankings above rather than '
      'the earlier S6 or January S10 winner. Compare S2/S6/S8 and S10/S11 using these results '
      'before making spatial-versus-temporal claims. A lowest DIC/WAIC does not establish superior '
      'inference or forecasting. Reassess all spatial and temporal interpretations using the corrected '
      'data and the newly fitted descriptive models; old coefficient maps and rankings are superseded.', '',
      '6. **Limitations: add:**','',
      '> This evaluation used retrospectively downloaded data rather than archived real-time '
      'vintages. The assumed reporting delay does not establish that final case counts or climate '
      'values were available at the corresponding issue dates; later revisions may affect '
      'performance. Static covariate availability and original provenance '
      'also require confirmation. The full-year evaluation was specified after earlier 2023 '
      'results had been inspected and should not be considered an untouched external test.', '',
      '7. **Data correction:** rainfall now uses observed rfh totals rather than climatology. '
      'Weekly values assume uniform rainfall within each dekad. Missing source observations remain missing. '
      'Calendar alignment uses API reporting dates. Lag selection must be repeated on these inputs.']
    if stability['flagged_models']:
        guide[2:2] = ['**Review required:** ' + ', '.join(stability['flagged_models']) +
                      ' exhibit extreme extrapolation. Diagnose posterior uncertainty before finalizing their interpretation. '
                      'Any modified forecast rule assessed after seeing 2023 is a post-hoc sensitivity analysis.', '']
    (folder/'manuscript_changes.md').write_text('\n'.join(guide)+'\n')
    if plot:
        import matplotlib
        matplotlib.use('Agg')
        import matplotlib.pyplot as plt
        fig, axes = plt.subplots(1,2,figsize=(12,6.4),layout='constrained')
        for ax, metric, label in zip(axes,['wape','rmse'],['WAPE','RMSE']):
            ordered = sorted(metrics,key=lambda r:float(r[metric]))
            ax.barh([r['model'] for r in ordered],[float(r[metric]) for r in ordered],
                    color=['#777777' if r['model']=='Persistence4' else '#246b89' for r in ordered])
            ax.invert_yaxis(); ax.set_xlabel(label+' (lower is better)')
            ax.spines[['top','right']].set_visible(False)
        fig.suptitle(f'Full-year 2023 retrospective forecasts · 52 weeks · n = {len(keys):,}')
        fig.savefig(folder/'forecast_comparison.png',dpi=240)
        fig.savefig(folder/'forecast_comparison.pdf')
        plt.close(fig)
    print(folder/'report.md')

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--plot',action='store_true')
    generate(parser.parse_args().plot)
