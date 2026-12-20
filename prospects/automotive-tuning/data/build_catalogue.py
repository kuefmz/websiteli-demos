import json, csv, re, collections, pathlib, math, hashlib
import argparse
parser=argparse.ArgumentParser(description='Build versioned local data from the pinned upstream all.json and engines.csv')
parser.add_argument('input_dir',type=pathlib.Path,help='Folder containing upstream all.json and engines.csv')
parser.add_argument('output_dir',type=pathlib.Path,help='Destination for catalogue JSON chunks and index')
args=parser.parse_args()
root=args.input_dir
out=args.output_dir
out.mkdir(parents=True,exist_ok=True)
SOURCE="https://github.com/gor3a/vehicle-makes-models"
REV="ad1d97654d7ac50b393bfeafad3b8b21f5f15657"
src=json.loads((root/'all.json').read_text())
keys=['label','fuelType','cylinders','displacementCc','powerHp','torqueNm','transmission','drivetrain','zeroToHundredKmhS','topSpeedKmh','fuelEconomyCombinedL100','lengthMm','widthMm','heightMm','wheelbaseMm','curbWeightKg','validatedPowerPS','validatedTorqueNm','outputScope','qualityFlags','powerText','torqueText','oemSource']
stat=collections.Counter()
def val(text,unit):
 if not text:return None
 matches=re.findall(r'(?<![\d.,])([0-9]+(?:[,.][0-9]+)?)\s*'+unit+r'\b',str(text),re.I)
 numbers=[]
 for x in matches:
  try:
   if ',' in x:
    a,b=x.split(',');x=a+b if len(b)==3 and len(a)<=2 else a+'.'+b
   numbers.append(float(x))
  except ValueError:pass
 numbers=list(set(numbers))
 return numbers[0] if len(numbers)==1 else None
def sane(v,maxv):
 return isinstance(v,(int,float)) and math.isfinite(v) and 0<v<=maxv
def different(a,b):
 return abs(a-b)>max(3,0.025*max(a,b))
OEMS={
 'f90':'https://www.press.bmwgroup.com/switzerland/article/detail/T0280938DE/der-neue-bmw-m5-competition?language=de',
 'g90':'https://www.press.bmwgroup.com/global/article/detail/T0443252EN/the-all-new-bmw-m5',
 'f10':'https://www.press.bmwgroup.com/switzerland/article/detail/T0121853DE/der-neue-bmw-m5?language=de',
 'pista':'https://www.ferrari.com/content/dam/ferrari-fcom/old/pdf/cs_ferrari_488_pista_ginevra_ita.pdf#page=10'}
def normalized(mk,mo,g,e):
 specs=e.get('specs',{}); rawp=specs.get('ENGINE SPECS / Power'); rawt=specs.get('ENGINE SPECS / Torque')
 tp=specs.get('ENGINE SPECS / Total maximum power');tt=specs.get('ENGINE SPECS / Total maximum torque')
 scope='Combined system' if tp or tt else 'Combustion engine' if 'hybrid' in (e.get('fuelType') or '').lower() else 'Published peak'
 if tp or tt: rawp,rawt=tp,tt
 hp=val(rawp,'hp');nm=val(rawt,'nm');flags=[]
 if hp is None and rawp:
  kw=val(rawp,'kw')
  if sane(kw,1700):hp=round(kw/0.73549875,1)
 if hp is None and not rawp and scope!='Combined system':hp=e.get('powerHp')
 if nm is None and not rawt and scope!='Combined system':nm=e.get('torqueNm')
 lp=val(e.get('label'),'hp')
 if not sane(hp,2500):
  if hp is not None:flags.append('power_outlier')
  hp=None
 elif sane(lp,2500) and different(hp,lp):
  flags.append('power_label_conflict');hp=None
 if not sane(nm,3500):
  if nm is not None:flags.append('torque_outlier')
  nm=None
 if hp is None:flags.append('power_missing_or_ambiguous')
 if nm is None:flags.append('torque_missing_or_ambiguous')
 # Retain all raw fields, and disclose changed peak values.
 if hp is not None and sane(e.get('powerHp'),1e6) and different(hp,e['powerHp']):flags.append('power_normalized_from_explicit_source')
 if nm is not None and sane(e.get('torqueNm'),1e6) and different(nm,e['torqueNm']):flags.append('torque_normalized_from_explicit_source')
 oem=None;name=g['name'];label=e['label']
 if mk=='BMW' and mo=='M5':
  if '(2024)' in name and '727 HP' in label:
   hp,nm,scope,oem=727,1000,'Combined system',OEMS['g90']
  elif ('(2018)' in name or '(2020)' in name) and '625 HP' in label:
   hp,nm,oem=625,750,OEMS['f90']
  elif '(2017)' in name and '600 HP' in label:
   hp,nm,oem=600,750,OEMS['f90']
  elif ('(2011)' in name or '(2013)' in name) and '560 HP' in label:
   hp,nm,oem=560,680,OEMS['f10']
 if mk=='Ferrari' and mo=='488 Pista' and '720 HP' in label:
  hp,nm,oem=720,770,OEMS['pista']
 if oem:
  flags=[x for x in flags if x not in ('power_missing_or_ambiguous','torque_missing_or_ambiguous','power_outlier','torque_outlier','power_label_conflict')]
  flags.append('manufacturer_confirmed_peaks')
 stat['engineVariants']+=1
 stat['powerAvailable']+=hp is not None;stat['torqueAvailable']+=nm is not None;stat['bothAvailable']+=hp is not None and nm is not None
 for f in flags:stat[f]+=1
 return [e.get(k) for k in keys[:16]]+[hp,nm,scope,','.join(flags) or None,rawp,rawt,oem]
def dump(v):return json.dumps(v,ensure_ascii=False,separators=(',',':'))
# Use model-grain pieces to keep downloads small. Each piece contains model hierarchy and all engine CSV columns,
# plus original structured/raw peak values, validated display values, and source notes.
brands=collections.OrderedDict()
for group in src:
 for make in group['makes']:
  brand=make['name']; assert brand not in brands; ml=[]
  for m in make['models']:
   gens=[]
   for g in m.get('generations',[]):
    engines=[normalized(brand,m['name'],g,e) for e in g.get('engines',[])]
    gens.append([g['name'],g.get('yearStart'),g.get('yearEnd'),g.get('bodyType'),engines])
    stat['generations']+=1
   ml.append([m['name'],m.get('yearStart'),m.get('yearEnd'),gens])
   stat['models']+=1
  brands[brand]=ml
stat['makes']=len(brands)
assert stat['engineVariants']==31520 and stat['models']==3640 and stat['generations']==8102 and stat['makes']==216,stat
# Partition chunks by approximate UTF-8 size; one model hierarchy can span chunks only if it exceeds limit (not expected).
limit=230000
pieces=[];current=[];size=2
index={brand:[] for brand in brands}
def emit():
 global current,size
 if not current:return
 name=f'catalogue-{len(pieces)+1:03}.json'
 (out/name).write_text(dump(current),encoding='utf-8')
 for brand,model in current:
  if name not in index[brand]:index[brand].append(name)
 pieces.append(name);current=[];size=2
for brand,models in brands.items():
 for m in models:
  item=[brand,m];n=len(dump(item).encode())+1
  if current and size+n>limit:emit()
  if n>limit:print('Large model',brand,m[0],n)
  current.append(item);size+=n
emit()
manifest={'schemaVersion':1,'upstream':SOURCE,'revision':REV,'sourceCsvSha256':hashlib.sha256((root/'engines.csv').read_bytes()).hexdigest(),'licence':'ODbL-1.0','licenceUrl':'https://opendatacommons.org/licenses/odbl/1-0/','sourceAttribution':'vehicle-makes-models, compiled from autoevolution.com; this is a modified dataset.','counts':dict(stat),'engineColumns':keys,'modelColumns':['name','yearStart','yearEnd','generations'],'generationColumns':['name','yearStart','yearEnd','bodyType','engines'],'chunks':pieces,'brands':[{'name':b,'files':index[b],'models':len(ml),'variants':sum(len(g[4]) for m in ml for g in m[3])} for b,ml in brands.items()]}
(out/'index.json').write_text(dump(manifest),encoding='utf-8')
print(json.dumps(stat,indent=2));print('Chunks:',len(pieces),'Bytes',sum(f.stat().st_size for f in out.glob('*.json')),'Max',max(f.stat().st_size for f in out.glob('catalogue-*.json')))
