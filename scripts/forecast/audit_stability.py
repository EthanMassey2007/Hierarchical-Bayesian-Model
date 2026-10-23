"""Screen forecasts for extreme extrapolation; flags never alter predictions.

A prediction above 100 times the largest training count is a review trigger,
not a biological bound or an acceptance/calibration test. Historical outcomes
are not used to cap, tune, or replace a forecast.
"""
import json
from audit import completed_run, rows


def screen(predictions, training):
    maximum = max(float(r['cases']) for r in training)
    threshold = 100 * max(1, maximum)
    extreme = [r for r in predictions if float(r['predicted_cases']) > threshold]
    return dict(training_max=maximum, review_threshold=threshold,
                flagged_rows=len(extreme), max_prediction=max(float(r['predicted_cases']) for r in predictions),
                examples=sorted(extreme,key=lambda r:float(r['predicted_cases']),reverse=True)[:3])


def main():
    folder = completed_run()
    results = {}
    for record in rows(folder/'model_manifests.csv'):
        model = record['model']
        results[model] = screen(rows(folder/f'{model}_predictions.csv'),rows(folder/f'{model}_training_observations.csv'))
    flagged = [model for model,result in results.items() if result['flagged_rows']]
    result = dict(status='review_required' if flagged else 'no_extremes_flagged',flagged_models=flagged,
                  interpretation='Screening only; passing does not establish calibration, plausibility or real-time validity.',models=results)
    (folder/'stability_audit.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k!='models'},indent=2))
    return result

if __name__ == '__main__':main()
