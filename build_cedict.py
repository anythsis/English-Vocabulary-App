import urllib.request,gzip,re,json,pathlib,collections
url='https://www.mdbg.net/chinese/export/cedict/cedict_1_0_ts_utf-8_mdbg.txt.gz'
with urllib.request.urlopen(url,timeout=120) as r: raw=gzip.decompress(r.read()).decode('utf-8')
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
