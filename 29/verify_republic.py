"""Validate provenance, additive masks, years, labels and the before/after output."""
from pathlib import Path
import json,hashlib,math
import numpy as np,rasterio
from rasterio.features import rasterize
from shapely.geometry import Polygon,mapping,shape
from pyproj import Transformer
from PIL import Image,ImageDraw,ImageFont
R=Path(__file__).resolve().parent;D=R/'data';O=R/'outputs'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
review=json.loads((D/'republic_revision.json').read_text(encoding='utf8'))
geo=json.loads((D/'republic_revision_utm50n.geojson').read_text(encoding='utf8'))
g=json.loads((D/'sources/mosaic_grid.json').read_text());old=json.loads((D/'traces.json').read_text())
F=Transformer.from_crs(4326,32650,always_xy=True)
def world(p):
 x,y=p;lon=(g['x0']*256+x)/(256*2**g['z'])*360-180
 lat=math.degrees(math.atan(math.sinh(math.pi*(1-2*(g['y0']*256+y)/(256*2**g['z'])))))
 return F.transform(lon,lat)
polys=[f for f in geo['features'] if f['properties']['role']=='selected_built_up_patch']
marks=[f for f in geo['features'] if f['properties']['role']=='landmark']
assert len(polys)==9 and len(marks)==6
assert all(shape(f['geometry']).is_valid for f in geo['features'])
for f in polys:assert f['properties']['source']=='WO1932' and '1932' in f['properties']['year']
for f in marks:
 p=f['properties'];assert p['year']<=1932
 assert all(s in review['sources'] for s in p['source'])
assert len(review['excluded_later_features'])==3
with rasterio.open(D/'republic_selected_blocks_60m.tif') as s:
 a=s.read(1);tf=s.transform;assert s.crs.to_epsg()==32650 and s.shape==(440,440) and s.nodata==0
 assert tuple(s.bounds)==(655380,3534000,681780,3560400)
 geometries=[mapping(Polygon([world(p) for p in v['points']])) for v in old['built_patches']]+[f['geometry'] for f in polys]
 expected=rasterize([(p,1) for p in geometries],out_shape=s.shape,transform=tf,dtype='uint8')
 assert np.array_equal(a,expected),'Points/lines must not become built-up raster cells'
 baseline=rasterize([(p,1) for p in geometries[:8]],out_shape=s.shape,transform=tf,dtype='uint8')
 assert np.all(a[baseline==1]==1)
 assert ((a==1)&(baseline==0)).sum()==186
font=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',18);draw=ImageDraw.Draw(Image.new('RGB',(1600,1600)))
for f in marks:
 p=f['properties'];w=f['geometry']['coordinates'] if f['geometry']['type']=='Point' else p['label_world']
 q=((w[0]-655380)/26400*1600+p['label_offset'][0],(3560400-w[1])/26400*1600+p['label_offset'][1])
 box=draw.textbbox(q,p['label'],font=font,anchor='ra' if p['label_offset'][0]<0 else 'la',stroke_width=3)
 assert min(box)>=0 and box[2]<=1600 and box[3]<=1600,(p['id'],box)
for name,size in [('nanjing_republic_before.png',(1600,1600)),('nanjing_layer_by_layer_republic.png',(1600,1600)),('nanjing_republic_comparison.png',(3200,1710))]:
 with Image.open(O/name) as im:assert im.size==size
assert not np.array_equal(np.array(Image.open(O/'nanjing_republic_before.png')),np.array(Image.open(O/'nanjing_layer_by_layer_republic.png')))
anim=json.loads((O/'animation_validation.json').read_text());assert anim['status']=='pass' and anim['duration_ms']==17800
# Separate revision manifest, without rewriting the first draft's source manifest.
paths=[D/'republic_revision.json',D/'republic_revision_utm50n.geojson',O/'nanjing_republic_before.png']
paths+=sorted(p for p in (D/'sources/republic_review').iterdir() if p.is_file())
manifest=dict(records=[dict(path=p.relative_to(R).as_posix(),sha256=sha(p),bytes=p.stat().st_size) for p in paths],
 archival_caveats=['BL map catalogued ca1930; no readable digitised sheet, no cadastral parcels treated as buildings.','1930 city map inset used only for topology; not directly georeferenced.','Some official sites returned HTTP403 to direct downloads; web-readable source content was used; see retrieval.json.'])
(O/'republic_review_manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf8')
result=dict(status='pass',added_patches=9,landmark_features=6,known_years_at_or_before_1932=True,post_1932_buildings_excluded=True,
 labels_within_canvas=True,frame_extent_unchanged=True,point_lines_not_filled=True,added_cells=186,comparison_same_extent=True,
 before_sha256=sha(O/'nanjing_republic_before.png'),revised_sha256=sha(O/'nanjing_layer_by_layer_republic.png'),comparison_sha256=sha(O/'nanjing_republic_comparison.png'))
(O/'republic_review_validation.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
