import urllib.request,gzip,re,json,pathlib,collections
url='https://www.mdbg.net/chinese/export/cedict/cedict_1_0_ts_utf-8_mdbg.txt.gz'
urls=[url,'https://www.mdbg.net/chinese/export/cedict/cedict_1_0_ts_utf-8_mdbg.zip','https://raw.githubusercontent.com/cc-cedict/cc-cedict/master/cedict_ts.u8']
import zipfile,io
for u in urls:
 try:
  with urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=120) as r: data=r.read()
  if data[:2]==b'\x1f\x8b': data=gzip.decompress(data)
  elif data[:2]==b'PK':
   z=zipfile.ZipFile(io.BytesIO(data));data=z.read(next(n for n in z.namelist() if n.endswith(('.u8','.txt'))))
  raw=data.decode('utf-8-sig')
  if len(raw)<1000000: raise ValueError('Incomplete dictionary')
  url=u
  break
 except Exception as e: print(u,e)
else: raise RuntimeError('All dictionary downloads failed')
bank=collections.defaultdict(set)
for line in raw.splitlines():
 m=re.match(r'^([^ ]+) ([^ ]+) \[.*?\] /(.*)/$',line)
 if not m: continue
 trad, simp, gloss=m.groups()
 for g in gloss.split('/'):
  g=g.strip().lower()
  if g.startswith('to '): g=g[3:]
  if re.fullmatch(r'[a-z][a-z -]*',g): bank[g].add(trad)
assert len(bank)>10000
p=pathlib.Path('cedict');p.mkdir(exist_ok=True)
groups=collections.defaultdict(dict)
for w,v in bank.items(): groups[w[:2].encode().hex()][w]=sorted(v)
for k,v in groups.items(): (p/(k+'.json')).write_text(json.dumps(v,ensure_ascii=False),encoding='utf8')
(p/'LICENSE.txt').write_text('CC-CEDICT, CC BY-SA 4.0. Reverse index adapted from original Chinese-English glosses. Source: '+url+'\nhttps://creativecommons.org/licenses/by-sa/4.0/\n')
