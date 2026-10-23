"""Reconstruct source-aligned weekly data; never impute absent observations as zero.

Rainfall is a uniform daily allocation of observed dekadal totals, aggregated to
InfoDengue weeks. It is an approximation, not a measured daily/weekly product.
"""
import calendar
import csv
import datetime as dt
import hashlib
import json
import math
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / 'data_sources/raw'
OUT = ROOT / 'data_sources/rebuilt'

def normalize(value):
    return ' '.join(''.join(c for c in unicodedata.normalize('NFKD', value.lower()) if not unicodedata.combining(c)).split())

def number(value):
    if value is None or value == '':
        return None
    value = float(value)
    return value if math.isfinite(value) else None

def interval(start):
    end = start.replace(day=11 if start.day == 1 else 21) if start.day < 21 else start + dt.timedelta(days=calendar.monthrange(start.year, start.month)[1] - 20)
    return (end - start).days

def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()

def main():
    OUT.mkdir(parents=True, exist_ok=True)
    with (ROOT / 'data/rj_ibge_intermediate_regions.csv').open() as f:
        municipalities = {r['ibge_code']: normalize(r['municipio']) for r in csv.DictReader(f)}
    static = {}
    with (ROOT / 'data/complete_combined_datasets.csv').open() as f:
        for r in csv.DictReader(f):
            key = normalize(r['municipio'])
            values = (r['idhm'], r['population'])
            if key in static and static[key] != values:
                raise ValueError('Static covariates vary: ' + key)
            static[key] = values
    daily = {code: {} for code in municipalities}
    n_dekads = 0
    with (RAW / 'bra-rainfall-subnat-full.csv').open() as f:
        for r in csv.DictReader(f):
            code = r['PCODE'][2:]
            if code not in daily or r['adm_level'] != '2' or r['version'] != 'final':
                continue
            date = dt.date.fromisoformat(r['date'])
            if not 2009 <= date.year <= 2024:
                continue
            total = number(r['rfh'])
            if total is None:
                continue
            if total < 0:
                raise ValueError('Negative rainfall')
            days = interval(date)
            for i in range(days):
                day = date + dt.timedelta(days=i)
                if day in daily[code]:
                    raise ValueError('Duplicate rainfall interval')
                daily[code][day] = total / days
            assert math.isclose(sum([total / days] * days), total, rel_tol=1e-12, abs_tol=1e-12)
            n_dekads += 1
    rows = []
    keys = set()
    hashes = {}
    for code, name in municipalities.items():
        path = RAW / 'infodengue' / (code + '.json')
        records = json.loads(path.read_text())
        if not records:
            raise ValueError('Empty case response: ' + code)
        hashes[str(path.relative_to(ROOT))] = digest(path)
        for r in records:
            date = dt.datetime.fromtimestamp(r['data_iniSE'] / 1000, dt.timezone.utc).date()
            se = int(r['SE']); year, week = divmod(se, 100)
            if not 2010 <= year <= 2023:
                continue
            jan4 = dt.date(year, 1, 4)
            expected = jan4 - dt.timedelta(days=(jan4.weekday() + 1) % 7) + dt.timedelta(weeks=week - 1)
            if date != expected or date.weekday() != 6:
                raise ValueError(f'Invalid source calendar: {code} {se} {date}')
            key = (code, date)
            if key in keys:
                raise ValueError('Duplicate source week')
            keys.add(key)
            cases = number(r['casos'])
            if cases is not None and (cases < 0 or not cases.is_integer()):
                raise ValueError('Invalid case count')
            rainfall = [daily[code].get(date + dt.timedelta(days=i)) for i in range(7)]
            idhm, population = static[name]
            rows.append(dict(municipio=name, year=year, week=week, cases=cases,
                humidity=number(r['umidmed']), idhm=idhm, population=population,
                rainfall=sum(rainfall) if all(v is not None for v in rainfall) else None,
                temperature=number(r['tempmed']), source_week_start=str(date)))
    rows.sort(key=lambda r: (r['municipio'], r['source_week_start']))
    with (OUT / 'complete_combined_datasets.csv').open('w') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    for path in [RAW / 'bra-rainfall-subnat-full.csv', ROOT / 'data/complete_combined_datasets.csv', Path(__file__)]:
        hashes[str(path.relative_to(ROOT))] = digest(path)
    manifest = dict(created_utc=dt.datetime.now(dt.timezone.utc).isoformat(), rows=len(rows), municipalities=len(municipalities),
        rainfall_dekads=n_dekads, missing={k:sum(r[k] is None for r in rows) for k in ['cases','rainfall','temperature','humidity']},
        rainfall_method='Observed final rfh dekadal totals uniformly allocated over actual interval days, then summed over source Sunday-Saturday weeks.',
        limitation='Retrospective current-vintage data; historical real-time availability is not established. Static covariate provenance remains unverified.',
        source_sha256=hashes, output_sha256=digest(OUT / 'complete_combined_datasets.csv'))
    (OUT / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
    print(json.dumps({k:v for k,v in manifest.items() if k != 'source_sha256'}, indent=2))

if __name__ == '__main__':
    main()
