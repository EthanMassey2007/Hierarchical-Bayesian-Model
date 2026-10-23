import csv,hashlib,math,json
from pathlib import Path
root=Path.cwd(); other=root.parent/'fixing-data-files/data'
def read(p):
 with p.open() as f:return list(csv.DictReader(f))
def key(r):return (r['municipio'],int(r['year']),int(r['week']))
a=read(root/'data/complete_combined_datasets.csv'); b=read(other/'complete_combined_datasets.csv')
result={'panel_rows':len(a),'nearby_panel_rows':len(b),'byte_identical_panels':hashlib.sha256((root/'data/complete_combined_datasets.csv').read_bytes()).hexdigest()==hashlib.sha256((other/'complete_combined_datasets.csv').read_bytes()).hexdigest(),'columns':{}}
for col in ['cases','rainfall','temperature','humidity','idhm','population']:
 lookup={key(r):r[col] for r in read(other/(col+'.csv'))}; matched=missing=mismatch=0;examples=[]
 for r in a:
  if key(r) not in lookup:missing+=1;continue
  x=r[col]; y=lookup[key(r)]
  if col in ['temperature','humidity'] and y and float(y)==0:y=''
  equal=x==y or (x and y and math.isclose(float(x),float(y),rel_tol=1e-10,abs_tol=1e-10))
  if equal:matched+=1
  else:
   mismatch+=1
   if len(examples)<3:examples.append([key(r),x,y])
 result['columns'][col]={'matches':matched,'missing_keys':missing,'mismatches':mismatch,'examples':examples}
result['geojson_identical']= (root/'data/RJ.json').read_bytes()==(other/'RJ.json').read_bytes()
print(json.dumps(result,indent=2))
(root/'outputs/publication_audit/local_source_comparison.json').write_text(json.dumps(result,indent=2)+'\n')
