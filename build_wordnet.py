import gzip, urllib.request, xml.etree.ElementTree as ET, json, pathlib, collections
url="https://en-word.net/static/english-wordnet-2025.xml.gz"
with urllib.request.urlopen(url,timeout=120) as r: root=ET.fromstring(gzip.decompress(r.read()))
def tag(e): return e.tag.split('}')[-1]
syn={}
for e in root.iter():
 if tag(e)=='Synset':
  defs=[''.join(x.itertext()).strip() for x in e if tag(x)=='Definition']
  ex=[''.join(x.itertext()).strip() for x in e if tag(x)=='Example']
  if defs: syn[e.get('id')]={'definition':defs[0],'examples':ex}
bank=collections.defaultdict(list)
for e in root.iter():
 if tag(e)!='LexicalEntry': continue
 lemma=next((x for x in e if tag(x)=='Lemma'),None)
 if lemma is None: continue
 w=lemma.get('writtenForm','').lower()
 for x in e:
  if tag(x)=='Sense' and x.get('synset') in syn and w: bank[w].append(syn[x.get('synset')])
assert len(bank)>80000 and bank.get('rarely') and bank.get('remote')
groups=collections.defaultdict(dict)
for w,v in bank.items(): groups[w[:2].encode().hex()][w]=v
p=pathlib.Path('wordnet');p.mkdir(exist_ok=True)
for k,v in groups.items(): (p/(k+'.json')).write_text(json.dumps(v,ensure_ascii=False),encoding='utf8')
(p/'manifest.json').write_text(json.dumps({'words':len(bank),'source':url,'license':'CC BY 4.0','attribution':'Open English Wordnet Community, derived from Princeton WordNet'}))
print(len(bank),bank['rarely'])
