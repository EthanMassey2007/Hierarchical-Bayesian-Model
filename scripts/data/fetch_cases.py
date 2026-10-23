"""Cache source responses without replacing missing records with zeros."""
import concurrent.futures,csv,json,time,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'data_sources/raw/infodengue';OUT.mkdir(parents=True,exist_ok=True)
with (ROOT/'data/rj_ibge_intermediate_regions.csv').open() as f:
 municipalities=[{'id':int(r['ibge_code']),'nome':r['municipio']} for r in csv.DictReader(f)]
assert len(municipalities)==92
def fetch(m):
 path=OUT/f"{m['id']}.json"
 url=f"https://info.dengue.mat.br/api/alertcity?geocode={m['id']}&disease=dengue&format=json&ew_start=1&ew_end=53&ey_start=2010&ey_end=2023"
 if path.exists():return m['id'],len(json.loads(path.read_text()))
 for attempt in range(3):
  try:
   raw=subprocess.check_output(['curl','--fail','--location','--silent','--show-error','--max-time','90',url])
   rows=json.loads(raw)
   if not isinstance(rows,list) or not rows: raise ValueError('Empty source response')
   for r in rows:
    if any(k not in r for k in ['SE','data_iniSE','casos','tempmed','umidmed']): raise ValueError('Incomplete source schema')
   path.write_bytes(raw);return m['id'],len(rows)
  except Exception:
   if attempt==2:raise
   time.sleep(2)
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
  for code,n in pool.map(fetch,municipalities):print(code,n,flush=True)
 print('All 92 source responses cached.',flush=True)
