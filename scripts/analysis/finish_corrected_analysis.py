"""Finish the corrected analysis after the already-running lag selection.

No model is silently skipped. Every stage writes a persistent log; failures stop
execution and leave STATUS failed. Run with --wait-for-selection only when the
corrected selection process is already running. Otherwise this starts selection.
"""
import argparse
import datetime as dt
import json
import os
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'outputs/corrected_analysis'

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--wait-for-selection', action='store_true')
    args = parser.parse_args()
    OUT.mkdir(exist_ok=True)
    env = dict(os.environ, HBM_PROJECT_DIR=str(ROOT))
    status = {'started':dt.datetime.now(dt.timezone.utc).isoformat(), 'status':'running'}
    def record(stage, state='running'):
        status.update(stage=stage, status=state, updated=dt.datetime.now(dt.timezone.utc).isoformat())
        (OUT/'STATUS.json').write_text(json.dumps(status, indent=2)+'\n')
        print(stage, state, flush=True)
    def run(stage, cmd):
        record(stage)
        with (OUT/(stage+'.log')).open('w') as log:
            subprocess.run(cmd, cwd=ROOT, env=env, stdout=log, stderr=subprocess.STDOUT, check=True)
    try:
        if args.wait_for_selection:
            record('waiting_for_corrected_lag_selection')
            deadline = time.monotonic() + 12*3600
            marker = ROOT/'outputs/lag_selection_pre2023/s2_climate_lag_sensitivity_table.csv'
            while not marker.exists():
                if time.monotonic() > deadline:
                    raise TimeoutError('Lag selection did not produce its final table within 12 hours')
                time.sleep(10)
        else:
            run('lag_selection', ['Rscript','models/r_inla/spatial/lag_sensitivity_climate_s2.R'])
        run('verify_and_apply_lag', [sys.executable,'scripts/analysis/finalize_lag_selection.py','--apply'])
        run('source_validation', [sys.executable,'scripts/data/validate_panel.py'])
        run('code_checks', ['make','check'])
        run('forecast_leakage_checks', ['make','forecast-check'])
        run('forecast_fits_and_audit', ['make','forecast-2023'])
        run('descriptive_fits', ['make','descriptive-results'])
        run('descriptive_report', ['make','descriptive-evaluation-report'])
        record('analysis_complete', 'complete')
    except Exception as exc:
        status['error'] = str(exc)
        record(status.get('stage','initialization'),'failed')
        raise

if __name__ == '__main__':
    main()
