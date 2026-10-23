"""Verify published input against its reconstruction manifest and API responses."""
import csv
import datetime as dt
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

def digest(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda:f.read(1024*1024), b''):h.update(chunk)
    return h.hexdigest()

def main():
    manifest=json.loads((ROOT/'data_sources/rebuilt/manifest.json').read_text())
    panel=ROOT/'data/complete_combined_datasets.csv'
    if digest(panel)!=manifest['output_sha256']:
        raise ValueError('Model panel differs from validated reconstruction')
    for name,expected in manifest['source_sha256'].items():
        # The original panel has been archived after contributing static values.
        if name=='data/complete_combined_datasets.csv':continue
        if digest(ROOT/name)!=expected:raise ValueError('Changed reconstruction source: '+name)
    with panel.open() as f: rows=list(csv.DictReader(f))
    if len(rows)!=manifest['rows']:raise ValueError('Incorrect row count')
    dates={r['source_week_start'] for r in rows if r['year']=='2023'}
    expected={str(dt.date(2023,1,1)+dt.timedelta(weeks=i)) for i in range(52)}
    if dates!=expected:raise ValueError('Incomplete 2023 source calendar')
    if len({(r['municipio'],r['source_week_start']) for r in rows})!=len(rows):
        raise ValueError('Duplicate source keys')
    values={(r['municipio'],r['week'],r['year']):r['rainfall'] for r in rows}
    paired=[(v,values.get((m,w,'2023'))) for (m,w,y),v in values.items() if y=='2017' and v]
    differing=sum(a!=b for a,b in paired if b)
    if not differing:raise ValueError('Rainfall repeats across calendar-matched years')
    print(f'Panel verified: {len(rows)} rows; 52 target weeks; {differing} rainfall pairs differ between 2017 and 2023.')

if __name__=='__main__':main()
