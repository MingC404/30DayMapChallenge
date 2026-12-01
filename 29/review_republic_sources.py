"""Acquire and retain the specific sources for the Republican-frame review."""
from pathlib import Path
import requests,json,hashlib,concurrent.futures,math
from PIL import Image
R=Path(__file__).resolve().parent;S=R/'data/sources/republic_review';S.mkdir(parents=True,exist_ok=True)
C=R/'.work/republic_review';C.mkdir(parents=True,exist_ok=True)
URLS={
 'bl_hsiakwan.html':'https://searcharchives.bl.uk/catalog/040-003310973',
 'pukou_gazetteer.html':'https://dfz.nanjing.gov.cn/gzdt/202508/t20250807_5623498.html',
 'xuanwu_old_maps.html':'https://dfz.nanjing.gov.cn/gzdt/202603/t20260303_5799227.html',
 'zhongshan_harbour_history.html':'https://historyzh.sysu.edu.cn/article/387',
 'zhongshan_road_gazetteer.pdf':'https://dfz.nanjing.gov.cn/ztzl/njzj/szcs/201003/P020210517531284843988.pdf',
 'wharf_1936_research.html':'https://jsnews.jschina.com.cn/kjwt/201801/t20180111_1336085.shtml'
}
def fetch(item):
 name,url=item;p=(C if name.endswith('.pdf') else S)/name
 try:
  if not p.exists():
   q=requests.get(url,timeout=(15,90));q.raise_for_status();p.write_bytes(q.content)
  print(name,p.stat().st_size,flush=True)
  return dict(file=str(p.relative_to(R)),url=url,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
 except Exception as e:return dict(url=url,error=str(e))
def citymap():
 g=json.loads((R/'data/sources/mosaic_grid.json').read_text());z=g['z'];x0=g['x0'];y0=g['y0']
 im=Image.new('RGB',(g['width'],g['height']),'white');cache=C/'tiles1930';cache.mkdir(exist_ok=True)
 def tile(p):
  x,y=p;path=cache/f'{z}_{x}_{y}.png';url=f'https://gis.sinica.edu.tw/nanjing/file-exists.php?img=Nanjing_10K_1930-png-{z}-{x}-{y}'
  if not path.exists():
   q=requests.get(url,timeout=(15,50));q.raise_for_status();path.write_bytes(q.content)
  return x,y,Image.open(path).convert('RGB')
 def txy(lon,lat):return (math.floor((lon+180)/360*2**z),math.floor((1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*2**z))
 xa,ya=txy(118.7344906,32.1099472);xb,yb=txy(118.8344905,31.9980069)
 with concurrent.futures.ThreadPoolExecutor(8) as pool:
  for x,y,a in pool.map(tile,[(x,y) for x in range(xa,xb+1) for y in range(ya,yb+1)]):im.paste(a,((x-x0)*256,(y-y0)*256))
 im.save(S/'nanjing_1930_mosaic.jpg',quality=96);(S/'1930_mosaic_grid.json').write_text(json.dumps(g))
 print('1930 map assembled',flush=True)
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(2) as pool:
  a=pool.submit(citymap)
  with concurrent.futures.ThreadPoolExecutor(6) as sub:records=list(sub.map(fetch,URLS.items()))
  a.result()
 (S/'retrieval.json').write_text(json.dumps(records,indent=2))
