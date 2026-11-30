from pathlib import Path
import requests,concurrent.futures
D=Path(__file__).resolve().parent/'data/sources'
urls=[('jiankang_fig10.jpg','https://imagecloud.thepaper.cn/thepaper/image/352/12/96.jpg'),('jiankang_fig10_alt.jpg','https://imagecloud.thepaper.cn/image/352/12/96.jpg'),('osm_zhonghua.osm','https://www.openstreetmap.org/api/0.6/map?bbox=118.772,32.010,118.779,32.016'),('osm_daxinggong.osm','https://www.openstreetmap.org/api/0.6/map?bbox=118.790,32.039,118.802,32.049'),('osm_yifeng.osm','https://www.openstreetmap.org/api/0.6/map?bbox=118.741,32.090,118.751,32.097'),('osm_zhongshan.osm','https://www.openstreetmap.org/api/0.6/map?bbox=118.817,32.037,118.824,32.043')]
def f(item):
 n,u=item
 try:
  r=requests.get(u,timeout=(15,40));r.raise_for_status()
  if len(r.content)<1000:raise ValueError('Small/error response')
  (D/n).write_bytes(r.content);print(n,len(r.content),flush=True)
 except Exception as e:print(n,str(e),flush=True)
with concurrent.futures.ThreadPoolExecutor(6) as p:list(p.map(f,urls))
