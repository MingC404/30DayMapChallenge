from pathlib import Path
import requests,concurrent.futures,json,xml.etree.ElementTree as E
S=Path(__file__).resolve().parent/'data/sources/republic_review'
boxes=[(118.724,32.085,118.744,32.095),(118.739,32.075,118.759,32.086),(118.755,32.060,118.781,32.076),(118.774,32.039,118.783,32.063),(118.783,32.037,118.824,32.047),(118.709,32.094,118.722,32.103)]
def fetch(item):
 i,b=item;p=S/f'osm_corridor_{i}.osm';url='https://www.openstreetmap.org/api/0.6/map?bbox='+','.join(map(str,b))
 if not p.exists():
  r=requests.get(url,timeout=(15,60));r.raise_for_status();p.write_bytes(r.content)
 root=E.parse(p).getroot();nodes={n.attrib['id']:[float(n.attrib['lon']),float(n.attrib['lat'])] for n in root.findall('node')};out=[]
 for w in root.findall('way'):
  t={a.attrib['k']:a.attrib['v'] for a in w.findall('tag')}
  if t.get('name') in ['中山北路','中山路','中山东路','中山码头','浦口火车站','浦口码头']:
   out.append(dict(id=w.attrib['id'],tags=t,lonlat=[nodes[n.attrib['ref']] for n in w.findall('nd') if n.attrib['ref'] in nodes],source=p.name))
 return out
with concurrent.futures.ThreadPoolExecutor(6) as pool:records=sum(pool.map(fetch,enumerate(boxes)),[])
(S/'modern_alignment_controls.json').write_text(json.dumps(records,ensure_ascii=False,indent=2),encoding='utf8')
print('retained modern alignment reference ways',len(records))
