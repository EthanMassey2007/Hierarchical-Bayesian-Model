"""Independent, standard-library audit of all full-year prediction outputs."""
import csv
import datetime as dt
import hashlib
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MODELS = {'M0', 'M2', 'M5', 'S1', 'S2', 'S3', 'S4', 'S6', 'S7', 'S8', 'S9', 'S10', 'S11'}

def rows(path):
    with path.open(newline='') as f:
        return list(csv.DictReader(f))

def completed_run(root=ROOT):
    parent = root / 'outputs/forecast_2023'
    run_id = (parent / 'CURRENT').read_text().strip()
    if not run_id or any(c not in '0123456789T_' for c in run_id):
        raise ValueError('Invalid forecast run ID')
    folder = parent / run_id
    if (folder / 'STATUS').read_text().strip() != 'complete':
        raise ValueError('Incomplete forecast run')
    for name, base in [('input_fingerprints.csv', root), ('artifact_fingerprints.csv', folder)]:
        for record in rows(folder / name):
            path = (base / record['path']).resolve()
            if not path.is_relative_to(base.resolve()):
                raise ValueError('Fingerprint path escapes the repository/run')
            if hashlib.md5(path.read_bytes()).hexdigest() != record['md5']:
                raise ValueError(f'Stale or modified input/output: {path}')
    return folder

def calculate(records):
    y = [float(r['cases']) for r in records]
    pred = [float(r['predicted_cases']) for r in records]
    if not records or any(not math.isfinite(v) or v < 0 for v in y + pred):
        raise ValueError('Nonfinite/negative outcomes or predictions')
    error = [a-b for a,b in zip(y,pred)]
    squared = sum(v*v for v in error)
    total = sum(y)
    sst = sum((v-total/len(y))**2 for v in y)
    return dict(n=len(y), cases_sum=total, mae=sum(map(abs,error))/len(y),
                rmse=math.sqrt(squared/len(y)), wape=sum(map(abs,error))/total,
                r2=1-squared/sst if sst else None)

def audit(root=ROOT):
    folder = completed_run(root)
    protocol = rows(folder / 'protocol.csv')[0]
    observed = rows(folder / 'common_observations.csv')
    keys = {(r['municipio'],r['date']):float(r['cases']) for r in observed}
    if len(keys) != len(observed):
        raise ValueError('Duplicate scoring keys')
    dates = {dt.date.fromisoformat(k[1]) for k in keys}
    expected_dates = {dt.date(2023,1,1) + dt.timedelta(weeks=i) for i in range(52)}
    if dates != expected_dates:
        raise ValueError('Not all 52 target weeks are represented')
    predictions = rows(folder / 'common_predictions.csv')
    if {r['model'] for r in predictions} != MODELS:
        raise ValueError('Missing or extra models')
    scored = {r['model']:r for r in rows(folder / 'metrics.csv')}
    if set(scored) != MODELS | {'Persistence4'}:
        raise ValueError('Incomplete metrics')
    checks = 0
    for model in sorted(scored):
        records = (rows(folder / 'persistence_predictions.csv') if model == 'Persistence4'
                   else [r for r in predictions if r['model'] == model])
        actual_keys = {(r['municipio'],r['date']):float(r['cases']) for r in records}
        if len(records) != len(keys) or actual_keys != keys:
            raise ValueError(f'Unequal observations: {model}')
        required_sources = [] if model == 'M0' else ['weather_lag_source_date']
        if model not in ('M0','M2'):
            required_sources.append('cases_lag_source_date')
        if model.startswith('S') and model != 'S1':
            required_sources.append('distance_lag_source_date' if model == 'S3' else 'neighbor_lag_source_date')
        for row in records:
            if any(not row.get(field) for field in required_sources):
                raise ValueError(f'Missing predictor provenance: {model}')
            target = dt.date.fromisoformat(row['date'])
            issue = dt.date.fromisoformat(row['issue_date'])
            if issue != target:
                raise ValueError('Incorrect issue date')
            for field in ('cases_lag_source_date','neighbor_lag_source_date',
                          'distance_lag_source_date','weather_lag_source_date'):
                if not row.get(field):
                    continue
                source = dt.date.fromisoformat(row[field])
                lag = int(protocol['weather_lag_weeks']) if field == 'weather_lag_source_date' else int(protocol['case_lag_weeks'])
                if source != target-dt.timedelta(weeks=lag) or source+dt.timedelta(days=20) >= issue:
                    raise ValueError(f'Unavailable predictor: {model} {field}')
            if model == 'Persistence4' and float(row['predicted_cases']) != float(row['cases_lag']):
                raise ValueError('Incorrect persistence benchmark')
        for name,value in calculate(records).items():
            if not math.isclose(value,float(scored[model][name]),rel_tol=1e-10,abs_tol=1e-10):
                raise ValueError(f'Incorrect {model} {name}')
            checks += 1
    manifests = rows(folder / 'model_manifests.csv')
    if len(manifests) != len(MODELS) or {r['model'] for r in manifests} != MODELS:
        raise ValueError('Incomplete model manifests')
    for row in manifests:
        if int(row['training_responses_2023']) != 0 or row['latest_training_available_date'] >= row['first_issue']:
            raise ValueError('Unavailable training responses')
        train = rows(folder / f"{row['model']}_training_observations.csv")
        if len(train) != int(row['n_train']) or max(r['date'] for r in train) != row['training_end']:
            raise ValueError('Training manifest mismatch')
        if int(row['masked_test_responses']) != int(row['eligible_n']):
            raise ValueError('Test response masking failed')
    result = dict(status='passed',run_id=folder.name,models=len(MODELS),benchmarks=1,
                  weeks=52,common_observations=len(keys),metric_values_recomputed=checks,
                  real_time_vintages_verified=False,
                  scope='Calendar availability under assumed 14-day delay; final revised input data')
    (folder / 'independent_audit.json').write_text(json.dumps(result,indent=2)+'\n')
    return result

if __name__ == '__main__':
    print(json.dumps(audit(),indent=2))
