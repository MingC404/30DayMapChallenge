"""Check delivery contracts and retained evidence hashes, offline."""
from pathlib import Path
import json,hashlib,sys,datetime
import numpy as np,rasterio
from PIL import Image
from shapely.geometry import shape
from rasterio.features import geometry_mask
R=Path(__file__).resolve().parent;D=R/'data';O=R/'outputs'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
urls={
 'glad_2020_native.tif':'https://storage.googleapis.com/earthenginepartners-hansen/GLCLU2000-2020/v2/2020/40N_110E.tif',
 'glad_download.html':'https://storage.googleapis.com/earthenginepartners-hansen/GLCLU2000-2020/v2/download.html',
 'glad_official.html':'https://www.glad.geog.umd.edu/dataset/GLCLUC2020',
 'glad_index.html':'https://gladxfer.umd.edu/users/Potapov/GLCLUC2020/Built-up_change_2000_2020/',
 'legend.xlsx':'https://storage.googleapis.com/earthenginepartners-hansen/GLCLU2000-2020/legend.xlsx',
 'wmts.xml':'https://gis.sinica.edu.tw/nanjing/wmts?SERVICE=WMTS&REQUEST=GetCapabilities',
 'nanjing_catalogue.html':'https://gis.sinica.edu.tw/nanjing/',
 'nanking_1932_mosaic.jpg':'https://gis.sinica.edu.tw/nanjing/ (Nanking_25K_1932 tiles, assembled without geometric changes)',
 'zhang_2009_republication.html':'https://www.thepaper.cn/newsDetail_forward_31120700',
 'ming_yuan.pdf':'https://img.dpm.org.cn/Uploads/pdf/2203/T00044_00.pdf',
 'osm_zhonghua.osm':'https://www.openstreetmap.org/api/0.6/map?bbox=118.772,32.010,118.779,32.016',
 'osm_daxinggong.osm':'https://www.openstreetmap.org/api/0.6/map?bbox=118.790,32.039,118.802,32.049',
 'osm_yifeng.osm':'https://www.openstreetmap.org/api/0.6/map?bbox=118.741,32.090,118.751,32.097',
 'osm_zhongshan.osm':'https://www.openstreetmap.org/api/0.6/map?bbox=118.817,32.037,118.824,32.043'
}
manifest_path=O/'source_manifest.json'
if '--record-sources' in sys.argv:
 records=[]
 for p in sorted((D/'sources').iterdir()):
  if not p.is_file():continue
  url=urls.get(p.name)
  if p.name.startswith('1932_') and p.suffix=='.png':
   _,z,x,y=p.stem.split('_');url=f'https://gis.sinica.edu.tw/nanjing/file-exists.php?img=Nanking_25K_1932-png-{z}-{x}-{y}'
  records.append(dict(path=p.relative_to(R).as_posix(),url=url or 'Derived metadata; see generating script',sha256=sha(p),bytes=p.stat().st_size,retrieved_or_created_utc=datetime.datetime.fromtimestamp(p.stat().st_mtime,datetime.timezone.utc).isoformat()))
 for name in ['traces.json']:
  p=D/name;records.append(dict(path=p.relative_to(R).as_posix(),url='Manual source-image tracing; see README',sha256=sha(p),bytes=p.stat().st_size))
 manifest_path.write_text(json.dumps(dict(records=records,source_access_notes=['Thepaper Fig.10 image host returned an HTML error; no usable image is retained. Figure metadata and location discussion available in cached article HTML.','Nanjing official city-wall page fetched through web research; direct archival request returned HTTP 403. The Palace Museum PDF is retained.','Overpass endpoints timed out / rate limited; direct OSM API windows succeeded.']),indent=2),encoding='utf8')
manifest=json.loads(manifest_path.read_text(encoding='utf8'))
for r in manifest['records']:assert sha(R/r['path'])==r['sha256'],r['path']
files=['ming_wall_enclosure','republic_selected_blocks','glad_builtup_2020','water_2020'];arrays={};signatures=[]
for name in files:
 with rasterio.open(D/f'{name}_60m.tif') as src:
  assert src.crs.to_epsg()==32650
  assert src.shape==(440,440)
  assert src.res==(60,60)
  a=src.read(1);assert set(np.unique(a))=={0,1};assert np.any(a)
  signatures.append((tuple(src.bounds),tuple(src.transform)))
  arrays[name]=a
  if name=='republic_selected_blocks':assert src.nodata==0
assert all(s==signatures[0] for s in signatures)
with rasterio.open(D/'sources/glad_2020_native.tif') as src:
 assert src.crs.to_epsg()==4326 and abs(src.res[0]-.00025)<1e-10
 assert src.count==1
 assert 255 not in np.unique(src.read(1))
report=json.loads((O/'render_report.json').read_text());png=O/'nanjing_layer_by_layer_draft.png'
assert sha(png)==report['sha256']
with Image.open(png) as im:
 assert im.size==(2600,3350) and im.mode=='RGB' and im.format=='PNG'
 assert abs(im.info['dpi'][0]-300)<1
assert report['modern_year']==2020 and report['source_class']==250 and report['water_class']==207
assert report['area_growth_rates'] is None and not report['historical_boundary_completeness']
assert len(report['controls'])==3 and max(c['distance_m'] for c in report['controls'])<300
geo=json.loads((D/'evidence_utm50n.geojson').read_text());assert len(geo['features'])==12
assert all(shape(f['geometry']).is_valid for f in geo['features'])
# The question asks whether the modern footprint crosses the enclosure: verify
# positive evidence exists outside it in every map quadrant, without area ratios.
outside=(arrays['glad_builtup_2020']==1)&(arrays['ming_wall_enclosure']==0)
quadrants=[outside[:220,:220],outside[:220,220:],outside[220:,:220],outside[220:,220:]]
assert all(np.any(q) for q in quadrants)
result=dict(status='pass',source_hashes_checked=len(manifest['records']),grid='EPSG:32650 / 440 x 440 / 60m',same_grid=True,native_resolution_degrees=.00025,modern_year=2020,known_native_nodata_pixels=0,modern_positive_evidence_outside_wall_all_quadrants=True,controls_m=[c['distance_m'] for c in report['controls']],historical_complete_footprints=False,area_growth_rates=None,png_dimensions=[2600,3350],png_sha256=sha(png))
(O/'validation.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
