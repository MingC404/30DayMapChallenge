"""Prepare the evidence-reviewed Republican additions on the unchanged grid."""
from pathlib import Path
import json,math,hashlib
import numpy as np,rasterio
from rasterio.features import rasterize
from pyproj import Transformer
from shapely.geometry import Polygon,LineString,mapping
from PIL import Image,ImageDraw,ImageSequence
R=Path(__file__).resolve().parent;D=R/'data';O=R/'outputs'
v=json.loads((D/'republic_revision.json').read_text(encoding='utf8'));old=json.loads((D/'traces.json').read_text());g=json.loads((D/'sources/mosaic_grid.json').read_text())
F=Transformer.from_crs(4326,32650,always_xy=True)
def world(p):
 x,y=p;lon=(g['x0']*256+x)/(256*2**g['z'])*360-180
 lat=math.degrees(math.atan(math.sinh(math.pi*(1-2*(g['y0']*256+y)/(256*2**g['z'])))))
 return F.transform(lon,lat)
def feature(geom,props):return dict(type='Feature',properties=props,geometry=geom)
features=[]
for p in v['additional_patches']:
 geom=Polygon([world(a) for a in p['pixel_points']]);assert geom.is_valid
 features.append(feature(mapping(geom),dict(p,role='selected_built_up_patch')))
for l in v['landmarks']:
 props=dict(l,role='landmark')
 if l['type']=='point':geom=dict(type='Point',coordinates=world(l['pixel']) if 'pixel' in l else F.transform(*l['lonlat']))
 elif l['type']=='line':geom=mapping(LineString([world(p) for p in l['pixel_points']]))
 else:
  ways=json.loads((D/'sources/republic_review/modern_alignment_controls.json').read_text(encoding='utf8'));seen=set();parts=[]
  for w in ways:
   if w['id'] in seen or w['tags'].get('highway') not in ['primary','secondary','tertiary']:continue
   if w['tags'].get('tunnel')=='yes':continue
   seen.add(w['id']);line=LineString([F.transform(*p) for p in w['lonlat']]).simplify(45)
   if line.length>40:parts.append(list(line.coords))
  assert parts;geom=dict(type='MultiLineString',coordinates=parts)
 if 'label_pixel' in l:props['label_world']=world(l['label_pixel'])
 if 'label_lonlat' in l:props['label_world']=F.transform(*l['label_lonlat'])
 features.append(feature(geom,props))
revision_path=D/'republic_revision_utm50n.geojson'
revision_path.write_text(json.dumps(dict(type='FeatureCollection',crs={'type':'name','properties':{'name':'EPSG:32650'}},features=features),indent=2),encoding='utf8')
p=D/'republic_selected_blocks_60m.tif'
with rasterio.open(p) as src:profile=src.profile.copy();tf=src.transform;shape=src.shape
base=[mapping(Polygon([world(a) for a in p['points']])) for p in old['built_patches']]
prior=rasterize([(a,1) for a in base],out_shape=shape,transform=tf,dtype='uint8')
addition=rasterize([(f['geometry'],1) for f in features if f['properties']['role']=='selected_built_up_patch'],out_shape=shape,transform=tf,dtype='uint8')
revised=np.maximum(prior,addition)
with rasterio.open(p,'w',**profile) as out:
 out.write(revised,1);out.update_tags(measure='selected documented built-up patches',source_year='1932 revision / 1927 base',revision='republic_revision.json; landmarks remain points/lines, not filled',interpretation='zero means untraced/unknown')
before=O/'nanjing_republic_before.png'
if not before.exists():
 gif=R/'.work/republic_review/nanjing_layer_by_layer.gif'
 with Image.open(gif) as im:
  count=0
  for frame in ImageSequence.Iterator(im):
   if frame.info['duration']>=3000:
    if count==2:frame.convert('RGB').save(before,dpi=(300,300));break
    count+=1
 assert before.exists(),'A pre-revision Republican hold is required for the comparison'
# Inspectable raw-map review overlay; linework only, preserving the raw image.
im=Image.open(D/'sources/nanking_1932_mosaic.jpg').convert('RGB');draw=ImageDraw.Draw(im)
for p in old['built_patches']:draw.line([tuple(a) for a in p['points']]+[tuple(p['points'][0])],fill='#956c42',width=3)
for p in v['additional_patches']:
 draw.line([tuple(a) for a in p['pixel_points']]+[tuple(p['pixel_points'][0])],fill='#ba2d36',width=3)
 draw.text(tuple(p['pixel_points'][0]),p['id'],fill='#ba2d36',stroke_width=1,stroke_fill='white')
im.crop((350,550,1400,1230)).save(O/'republic_source_trace_audit.jpg',quality=96)
report=dict(original_patch_count=len(base),added_patch_count=len(v['additional_patches']),landmarks=len(v['landmarks']),prior_positive_cells=int(prior.sum()),added_positive_cells=int(((revised==1)&(prior==0)).sum()),revised_positive_cells=int(revised.sum()),grid_unchanged=True,all_additions_documented_by_1932=True,post_1932_buildings_excluded=v['excluded_later_features'],before_sha256=hashlib.sha256(before.read_bytes()).hexdigest())
(O/'republic_review_report.json').write_text(json.dumps(report,indent=2),encoding='utf8');print(json.dumps(report,indent=2))
