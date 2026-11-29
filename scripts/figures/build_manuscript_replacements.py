"""Build the paper's exact figure filenames from verified existing results; no fits.
Run: python3 scripts/figures/build_manuscript_replacements.py
"""
from pathlib import Path
import os
import csv
import hashlib
import importlib.util
import json
import zipfile

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'outputs/manuscript_figures'
OUT.mkdir(parents=True, exist_ok=True)
os.environ.setdefault('MPLCONFIGDIR', str(OUT / '.mpl-cache'))
os.environ.setdefault('XDG_CACHE_HOME', str(OUT / '.cache'))
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def save_png(fig, stem):
    fig.savefig(Path(stem).with_suffix('.png'), dpi=400, bbox_inches='tight', facecolor='white')


def workflow():
    fig, ax = plt.subplots(figsize=(10, 10))
    ax.set(xlim=(0, 10), ylim=(0, 10)); ax.axis('off')
    def box(x, y, w, h, title, body, color='#edf3f7'):
        ax.add_patch(FancyBboxPatch((x,y), w,h, boxstyle='round,pad=0.04,rounding_size=0.04',
                                  linewidth=.8, facecolor=color, edgecolor='#67808d'))
        ax.text(x+w/2,y+h-.19,title,ha='center',va='top',weight='bold',fontsize=10)
        ax.text(x+w/2,y+h-.48,body,ha='center',va='top',fontsize=9,linespacing=1.25)
    def arrow(x, y, xx, yy):
        ax.annotate('',xy=(xx,yy),xytext=(x,y),arrowprops=dict(arrowstyle='->',color='#526674',lw=1))
    box(.15,8.85,9.7,.98,'Data integration: Rio de Janeiro, 2017-2023',
        'Weekly dengue cases, temperature and humidity; dekadal rainfall allocated to source weeks\nIDHM (2010), municipality boundaries, IBGE regions, adjacency and mobility data')
    arrow(5,8.81,5,8.5)
    box(.15,7.35,9.7,1.1,'Feature construction and pre-2023 lag selection',
        '92 municipalities in the source panel; 91 with usable rainfall\nAnnual validation in 2020-2022 selected a 5-week climate lag; case lag = 4 weeks\nLog-transform lagged cases; estimate forecast standardization from training data')
    arrow(5,7.31,5,7.0)
    box(.15,5.52,9.7,1.43,'Candidate model ladder: negative-binomial models fitted with R-INLA',
        'M0-M5: baseline, climate, missing-data sensitivity and recent local cases\nS1-S2: BYM2 spatial structure and lagged adjacent-municipality cases\nS3-S5: distance-based neighboring cases and road/fluvial/air mobility\nS6/S8/S10/S11: rainfall heterogeneity; S7/S9: temperature heterogeneity')
    arrow(3,5.48,2.5,5.13); arrow(7,5.48,7.5,5.13)
    box(.15,2.92,4.65,2.16,'Forecast evaluation: 2023',
        '13 eligible models + 4-week persistence\nTraining responses through 11 Dec 2022\nAssumed reporting delay: 14 days after week end\nParameters fixed; lagged inputs updated weekly\n52 weeks; 4,612 shared municipality-weeks\nMAE, RMSE, WAPE and R-squared', '#edf5f0')
    box(5.2,2.92,4.65,2.16,'Separate full-data fits: 2017-2023',
        'All 17 candidate models\nDIC/WAIC compared only for identical responses\nM2, M5 and S1-S11: 30,885 shared responses\nOther fits: different response samples\nS11 rainfall relative risks and credible intervals\nDescriptive associations conditional on recent cases', '#edf5f0')
    arrow(2.5,2.88,2.5,2.55)
    box(.15,1.25,4.65,1.25,'Post-hoc temporal sensitivity',
        'S10/S11 rainfall coefficient held at last training state\nSame 2023 observations; reported separately\nDeveloped after unstable forecasts were observed', '#faf1e6')
    box(5.2,1.25,4.65,1.25,'Forecast exclusions',
        'M1, M3 and M4: contemporaneous weather\nS5: historical air-data release dates unverified\nRetained in descriptive full-data assessment', '#faf1e6')
    ax.text(5,.65,'Retrospective evaluation using downloaded observations and assumed availability.\nFull-year evaluation was specified after earlier 2023 results were inspected; not prospective validation.',
            ha='center',va='center',fontsize=9,color='#444444',linespacing=1.5)
    fig.savefig(OUT/'workflow_final.pdf',bbox_inches='tight')
    save_png(fig,OUT/'workflow_final_preview'); plt.close(fig)


def forecast_metrics():
    folder = ROOT/'outputs/forecast_2023/20261023T143228_93184'
    assert (folder/'STATUS').read_text().strip() == 'complete'
    for row in csv.DictReader((folder/'artifact_fingerprints.csv').open()):
        path=folder/row['path']
        assert hashlib.md5(path.read_bytes()).hexdigest()==row['md5'], path
    metrics = pd.read_csv(folder/'metrics.csv').set_index('model')
    preds = pd.read_csv(folder/'common_predictions.csv')
    assert len(metrics)==14 and (metrics['n']==4612).all()
    # Independently reconcile plotted scores to the shared row-level predictions.
    for name, group in preds.groupby('model'):
        obs=group.cases.to_numpy(); pred=group.predicted_cases.to_numpy(); err=pred-obs
        scores=[np.abs(err).mean(),np.sqrt(np.mean(err**2)),np.abs(err).sum()/obs.sum(),1-(err**2).sum()/((obs-obs.mean())**2).sum()]
        np.testing.assert_allclose(scores,metrics.loc[name,['mae','rmse','wape','r2']].to_numpy(float),rtol=1e-9)
    order=['M0','M2','M5','S1','S2','S3','S4','S6','S7','S8','S9','Persistence4']
    colors={'M0':'#6f7f8f','M2':'#6f7f8f','M5':'#b07b3f','S1':'#5f8f7a','S2':'#5f8f7a','S3':'#5f8f7a','S4':'#7b6fa6','Persistence4':'#222222'}
    fig,axs=plt.subplots(2,2,figsize=(12,9.5))
    x=np.array([0,1,3.5,6,7,8,10.5,13,14,15,16,19])
    groups=[(0,1,'Climate and\nsocioeconomic','#6f7f8f'),
            (2,2,'Temporal','#b07b3f'),(3,5,'Spatial','#5f8f7a'),
            (6,6,'Mobility','#7b6fa6'),(7,10,'Climate\nheterogeneity','#9a4f5c'),
            (11,11,'Benchmark','#222222')]
    for ax,metric,title in zip(axs.flat,['mae','rmse','wape','r2'],
                              ['Mean absolute error','Root mean squared error',
                               'Weighted absolute percentage error (%)','Coefficient of determination']):
        vals=metrics.loc[order,metric].copy()
        if metric=='wape': vals=100*vals
        ax.plot(x[:-1],vals.iloc[:-1],color='#555555',lw=1.1,zorder=1)
        ax.scatter(x,vals,c=[colors.get(m,'#9a4f5c') for m in order],s=35,
                   edgecolor='white',linewidth=.7,zorder=3)
        best=vals.idxmax() if metric=='r2' else vals.idxmin()
        ax.scatter([x[order.index(best)]],[vals[best]],s=90,facecolor='none',edgecolor='black',lw=1.2,zorder=4)
        ax.axhline(vals['Persistence4'],color='#999999',ls=':',lw=.8)
        ax.set_xticks(x,[m if m!='Persistence4' else 'P4' for m in order],fontsize=9)
        ax.set_ylabel(title,fontsize=10); ax.grid(axis='y',color='#d9d9d9',lw=.7)
        ax.spines[['top','right']].set_visible(False)
        ax.set_xlim(-.7,20)
        for first,last,label,color in groups:
            ax.plot([x[first]-.4,x[last]+.4],[-.16,-.16],transform=ax.get_xaxis_transform(),
                    color=color,lw=2.6,clip_on=False,solid_capstyle='butt')
            ax.text((x[first]+x[last])/2,-.27,label,transform=ax.get_xaxis_transform(),
                    ha='center',va='top',fontsize=8,color='#444444')
    fig.subplots_adjust(left=.075,right=.98,top=.98,bottom=.35,hspace=.85,wspace=.25)
    fig.text(.5,.20,'All scores: 4,612 shared observations across 52 weeks of 2023. Circle = best point score; P4 and dotted line = 4-week persistence.\nPost-hoc frozen-coefficient sensitivity is reported separately in Table 8.',ha='center',fontsize=9)
    save_png(fig,OUT/'model_comparison_heldout_metrics'); plt.close(fig)
    metrics.to_csv(OUT/'model_comparison_data.csv')


def main():
    verify=module('verify','scripts/analysis/verify_evaluation.py')
    run=verify.verify_evaluation(ROOT,['s11_rainfall_spacetime_combined_effects.csv','s11_rainfall_spacetime_time_effects.csv','s11_rainfall_spacetime_municipality_effects.csv','spatial_inla_s6_rainfall_region_full_predictions.csv','s11_rainfall_spacetime_full_predictions.csv'])
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'pdf.fonttype':42})
    workflow(); forecast_metrics()
    rain=module('rain','scripts/figures/plot_s11_rainfall_effect_heterogeneity.py')
    rain.configure_matplotlib(OUT); rain.save_all_formats=save_png
    combined,time,muni=rain.load_s11_effects(ROOT)
    assert len(time)==347 and len(muni)==91
    spatial,time,heat,order=rain.prepare_effect_tables(combined,time,muni,rain.load_region_lookup(ROOT/'data'))
    rain.plot_figure(ROOT,OUT,spatial,time,heat,order,False,output_name='s11_rainfall_effect_heterogeneity_2024_spaced',include_2024_tick=True,spacious_panel_c=True)
    time.to_csv(OUT/'s11_temporal_plot_data.csv',index=False)
    fitted=module('fitted','scripts/figures/plot_observed_predicted_s6_s11.py')
    fitted.configure_matplotlib(OUT); fitted.save_all_formats=save_png
    predictions=fitted.load_predictions(ROOT)
    a=predictions[predictions.model=='S6'].set_index(['municipio','date']).cases.sort_index()
    b=predictions[predictions.model=='S11'].set_index(['municipio','date']).cases.sort_index()
    pd.testing.assert_series_equal(a,b); assert len(a)==30885
    fitted.plot_observed_predicted(predictions,OUT,False)
    weeklymod=module('weekly','scripts/figures/plot_weekly_dengue_cases.py')
    weekly=weeklymod.load_weekly_incidence(ROOT/'data/complete_combined_datasets.csv',2017,2023)
    assert len(weekly)==365 and (weekly.municipalities==92).all()
    weekly.to_csv(OUT/'weekly_dengue_incidence_rj_state.csv',index=False)
    fig,ax=plt.subplots(figsize=(8,3.6),layout='constrained')
    ax.plot(weekly.date,weekly.incidence_per_100k,color='#666666',lw=1,label='Weekly incidence')
    ax.plot(weekly.date,weekly.rolling_4wk_incidence_per_100k,color='#8b1e2d',lw=1.7,label='4-week centered rolling mean')
    ax.set(xlabel='Year',ylabel='Weekly incidence per 100,000 residents',xlim=(pd.Timestamp('2017-01-01'),pd.Timestamp('2023-12-31')))
    ax.legend(frameon=False);ax.grid(axis='y',alpha=.25);ax.spines[['top','right']].set_visible(False)
    save_png(fig,OUT/'weekly_dengue_incidence_rj_state');plt.close(fig)
    corrmod=module('corr','scripts/analysis/correlation_matrix.py')
    data=corrmod.add_basic_lags(corrmod.load_combined_data(ROOT/'data',2017,2023),5,4)
    data=data.dropna(subset=corrmod.CORRELATION_VARIABLES)
    # Correlations describe the same full-data responses as M5/S11.
    assert set(zip(data.municipio,data.date))=={(corrmod.normalize_name(m),d) for m,d in a.index}
    corr=data[corrmod.CORRELATION_VARIABLES].corr()
    corr.to_csv(OUT/'correlation_matrix.csv')
    fig,ax=plt.subplots(figsize=(5.2,4.4),layout='constrained')
    img=ax.imshow(corr,vmin=-1,vmax=1,cmap='RdBu_r')
    labels=['Rainfall\n(5-week lag)','Humidity\n(5-week lag)','Temperature\n(5-week lag)','IDHM','Log cases\n(4-week lag)']
    ax.set_xticks(range(5),labels,rotation=45,ha='right');ax.set_yticks(range(5),labels)
    for i in range(5):
        for j in range(5):
            v=corr.iloc[i,j]; ax.text(j,i,f'{v:.2f}',ha='center',va='center',color='white' if abs(v)>.6 else '#222222')
    fig.colorbar(img,ax=ax,shrink=.8,label="Pearson's r")
    ax.set_title('Full-data model covariates (n = 30,885)',fontsize=10)
    save_png(fig,OUT/'correlation_matrix');plt.close(fig)
    regions=module('regions','scripts/figures/plot_rj_intermediate_regions_map.py')
    # Geographic context is unchanged by the corrected model evaluation.
    regions_lookup=regions.load_region_lookup(ROOT/'data')
    assert regions_lookup.ibge_code.nunique()==92 and regions_lookup[regions.REGION_FIELD].nunique()==5
    import shutil
    shutil.copy2(ROOT/'outputs/descriptive_figures/rj_intermediate_regions_journal_map.png',OUT/'rj_intermediate_regions_journal_map.png')
    files=['workflow_final.pdf','rj_intermediate_regions_journal_map.png','correlation_matrix.png','weekly_dengue_incidence_rj_state.png','s11_rainfall_effect_heterogeneity_2024_spaced.png','model_comparison_heldout_metrics.png','observed_predicted_s6_s11.png']
    manifest={'full_data_run':run,'forecast_run':'20261023T143228_93184','figure_files':{name:hashlib.sha256((OUT/name).read_bytes()).hexdigest() for name in files},'checks':{'fitted_rows_per_model':len(a),'correlation_rows':len(data),'weekly_incidence_weeks':len(weekly),'rainfall_weeks':len(time),'rainfall_municipalities':len(muni)}}
    (OUT/'provenance.json').write_text(json.dumps(manifest,indent=2)+'\n')
    (OUT/'README.txt').write_text('Upload the seven figure files to Overleaf, replacing the existing files with these same names.\nFor the extensionless correlation_matrix reference, remove any older correlation_matrix.pdf or .jpg so LaTeX selects the new PNG.\nNo Bayesian models were refitted. Figure 2 (geographic context) is retained unchanged; the other six figures were rebuilt.\nFigure 5 panel (a) averages combined rainfall RR across observed weeks, not the municipality-only RR described in the text.\nFigure 7 contains full-data fitted values, not forecasts; its aggregate covers the available analytic sample.\nFigure 6 omits the embedded S10/S11 table; original scores remain in the manuscript results table and frozen-coefficient sensitivity remains in manuscript Table 8.\n')
    with zipfile.ZipFile(OUT/'paper_figure_replacements.zip','w',zipfile.ZIP_DEFLATED) as z:
        for name in files+['README.txt','provenance.json']:z.write(OUT/name,name)
    print(json.dumps(manifest,indent=2))

if __name__=='__main__':main()
