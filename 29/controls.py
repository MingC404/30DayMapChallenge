from pathlib import Path
import xml.etree.ElementTree as E,json
D=Path(__file__).resolve().parent/'data/sources'
records=[]
for p in D.glob('osm_*.osm'):
 r=E.parse(p).getroot(); nodes={n.attrib['id']:[float(n.attrib['lon']),float(n.attrib['lat'])] for n in r.findall('node')}
 for e in r:
  t={a.attrib['k']:a.attrib['v'] for a in e.findall('tag')};name=t.get('name','')
  if any(n in name for n in ['中华门','中山门','仪凤门','六朝博物馆','南京图书馆','总统府','镇淮桥']):
   if e.tag=='node':coord=nodes[e.attrib['id']]
   elif e.tag=='way':
    pts=[nodes[n.attrib['ref']] for n in e.findall('nd') if n.attrib['ref'] in nodes];coord=[sum(a[i] for a in pts)/len(pts) for i in range(2)] if pts else None
   else:continue
   records.append(dict(type=e.tag,id=e.attrib['id'],name=name,tags=t,lonlat=coord,source=p.name))
(D/'landmark_candidates.json').write_text(json.dumps(records,ensure_ascii=False,indent=2),encoding='utf8')
for a in records:print(json.dumps(a,ensure_ascii=True))
