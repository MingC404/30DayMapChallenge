"""Day 29 / Raster: evidence-limited, fixed-grid static draft. Offline rendering."""
from pathlib import Path
import json,math,hashlib,sys
import numpy as np
import rasterio
from rasterio.transform import from_origin
from rasterio.warp import reproject,Resampling
from rasterio.features import rasterize
from pyproj import Transformer,Geod
from shapely.geometry import Polygon,LineString,mapping
from PIL import Image,ImageDraw,ImageFont

R=Path(__file__).resolve().parent;D=R/'data';S=D/'sources';O=R/'outputs';O.mkdir(exist_ok=True)
T=json.loads((D/'traces.json').read_text());G=json.loads((S/'mosaic_grid.json').read_text())
F=Transformer.from_crs(4326,32650,always_xy=True);B=Transformer.from_crs(32650,4326,always_xy=True)
# One north-up 26.4 x 26.4 km extent; 60 m cells retain visible discrete texture.
CX,CY=F.transform(118.786,32.048);X0=math.floor((CX-13200)/60)*60;Y1=math.ceil((CY+13200)/60)*60
N=440;RES=60;TF=from_origin(X0,Y1,RES,RES)
def mosaic_lonlat(p):
 x,y=p;xx=(G['x0']*256+x)/(256*2**G['z']);yy=(G['y0']*256+y)/(256*2**G['z'])
 return xx*360-180,math.degrees(math.atan(math.sinh(math.pi*(1-2*yy))))
def world(p):return F.transform(*mosaic_lonlat(p))
wall=Polygon([world(p) for p in T['wall']]);assert wall.is_valid
patches=[Polygon([world(p) for p in v['points']]) for v in T['built_patches']]
def mask(shapes):return rasterize([(mapping(g),1) for g in shapes],out_shape=(N,N),transform=TF,dtype='uint8')
ming=mask([wall]);republic=mask(patches)
review=D/'republic_revision_utm50n.geojson'
if review.exists():
 reviewed=json.loads(review.read_text(encoding='utf8'))['features']
 extra=rasterize([(f['geometry'],1) for f in reviewed if f['properties']['role']=='selected_built_up_patch'],out_shape=(N,N),transform=TF,dtype='uint8')
 republic=np.maximum(republic,extra)
with rasterio.open(S/'glad_2020_native.tif') as src:
 native=src.read(1);modern=np.zeros((N,N),np.uint8);water=np.zeros_like(modern);valid=np.zeros_like(modern)
 for a,b in [((native==250).astype('uint8'),modern),(((native==207)).astype('uint8'),water),(np.ones_like(native),valid)]:
  reproject(a,b,src_transform=src.transform,src_crs=src.crs,dst_transform=TF,dst_crs='EPSG:32650',resampling=Resampling.nearest)
 assert valid.all(), 'Source raster must cover every output cell'
 profile=dict(driver='GTiff',width=N,height=N,count=1,dtype='uint8',crs='EPSG:32650',transform=TF,compress='deflate')
 for name,a in [('ming_wall_enclosure',ming),('republic_selected_blocks',republic),('glad_builtup_2020',modern),('water_2020',water)]:
  layer_profile=profile.copy()
  if name=='republic_selected_blocks':layer_profile['nodata']=0
  with rasterio.open(D/f'{name}_60m.tif','w',**layer_profile) as dst:
   dst.write(a,1)
   dst.update_tags(measure=name,source_year='2020' if name in ['glad_builtup_2020','water_2020'] else '1932 revision / 1927 base' if name=='republic_selected_blocks' else 'c.1386 wall; alignment proxy 1932',interpretation='Selected positive evidence only; zero means untraced/unknown' if name=='republic_selected_blocks' else 'See README for evidence limitations')

W,H=2600,3350;P=1080;BG='#f4f0e7';INK='#353e38';MUTED='#70786e';WATER='#cbdcda';GRID='#e7e1d5'
COLORS=['#8a5745','#b18b52','#8a5745','#556c5e'];im=Image.new('RGB',(W,H),BG);d=ImageDraw.Draw(im)
def font(size,name='segoeui.ttf'):return ImageFont.truetype('C:/Windows/Fonts/'+name,round(size))
def text(p,s,size=30,c=INK,f='segoeui.ttf',anchor=None,halo=False):
 d.text(p,s,font=font(size,f),fill=c,anchor=anchor,stroke_width=4 if halo else 0,stroke_fill=BG)
def track(p,s,size=29):
 x,y=p;ft=font(size,'seguisb.ttf')
 for c in s:d.text((x,y),c,font=ft,fill=INK);x+=d.textlength(c,font=ft)+.08*size
def xy(ll,origin):
 x,y=F.transform(*ll);return origin[0]+(x-X0)/(RES*N)*P,origin[1]+(Y1-y)/(RES*N)*P
def pworld(p,origin):return origin[0]+(p[0]-X0)/(RES*N)*P,origin[1]+(Y1-p[1])/(RES*N)*P
def dash(points,color,width=3,on=12,off=8):
 for a,b in zip(points[:-1],points[1:]):
  a=np.array(a,float);v=np.array(b)-a;length=np.linalg.norm(v)
  if not length:continue
  v=v/length
  for s in np.arange(0,length,on+off):d.line([tuple(a+v*s),tuple(a+v*min(s+on,length))],fill=color,width=width)
def leader(origin,ll,label,offset,color=INK):
 p=xy(ll,origin);q=(p[0]+offset[0],p[1]+offset[1]);end=(q[0]-10 if offset[0]>0 else q[0]+10,q[1]+20)
 d.line([p,end],fill=color,width=2);d.ellipse((p[0]-5,p[1]-5,p[0]+5,p[1]+5),fill=color,outline=BG,width=1)
 text(q,label,26,color,anchor='la' if offset[0]>0 else 'ra',halo=True)
def source_ll(px):return mosaic_lonlat(px)

track((140,78),'DAY 29 / RASTER',28.6)
text((136,131),'Nanjing, Layer by Layer',72.8,f='georgia.ttf')
text((140,246),'Where was the core — and where did the city cross its old walls?',31.2)
d.line((140,324,2460,324),fill='#c9c4b8',width=2)
text((140,353),'FOUR VIEWS  /  ONE EXTENT  /  DIFFERENT KINDS OF EVIDENCE',27,MUTED,f='seguisb.ttf')
origins=[(140,535),(1380,535),(140,1905),(1380,1905)]
heads=[('01','Six Dynasties Jiankang','317–589 · Eastern Jin & Southern Dynasties'),('02','The Ming capital','c.1386 · Jingcheng / capital city wall'),('03','Republican Nanjing','1932 revision · War Office NANKING map'),('04','Modern Nanjing','2020 · GLAD built-up land')]

for i,(origin,(num,title,period)) in enumerate(zip(origins,heads)):
 x,y=origin;color=COLORS[i]
 text((x,y-127),num,30,color,f='seguisb.ttf');text((x+65,y-139),title,47,f='georgia.ttf')
 text((x,y-65),period,29,MUTED)
 a=np.full((N,N,3),[244,240,231],dtype=np.uint8);a[water==1]=Image.new('RGB',(1,1),WATER).getpixel((0,0))
 layer=ming if i==1 else republic if i==2 else modern if i==3 else np.zeros_like(modern)
 fill='#e0ceb0' if i==1 else '#b7856d' if i==2 else '#637d6c'
 a[layer==1]=Image.new('RGB',(1,1),fill).getpixel((0,0))
 # Contemporary water remains a shared orientation aid, not a historical shoreline.
 im.paste(Image.fromarray(a).resize((P,P),Image.Resampling.NEAREST),origin)
 d=ImageDraw.Draw(im)
 # Five-kilometre quiet ticks, no implied historical survey grid.
 d.rectangle((x,y,x+P,y+P),outline='#cec9bd',width=2)
 for step in range(0,25001,5000):
  pos=x+step/(N*RES)*P;d.line((pos,y+P-6,pos,y+P),fill=MUTED,width=2)
 # Reference landmarks are the same modern locations in all four panels.
 for ll in [(118.7905321,32.0440245),(118.7763483,32.0139815),(118.822118,32.0408223)]:
  px,py=xy(ll,origin);d.ellipse((px-4,py-4,px+4,py+4),fill=BG,outline='#7f8176',width=2)
 for ll,name,off in [((118.7905321,32.0440245),'Daxinggong',(15,15)),((118.7763483,32.0139815),'Zhonghua Gate',(-25,24))]:
  px,py=xy(ll,origin);text((px+off[0],py+off[1]),name,23,MUTED,anchor='la' if off[0]>0 else 'ra',halo=True)
 # Modern lake name and common north arrow / scale bar.
 text(xy((118.800,32.080),origin),'Xuanwu Lake',23,'#7b9795',halo=True)
 nx,ny=x+P-48,y+60;d.line((nx,ny+34,nx,ny),fill=MUTED,width=2);d.polygon([(nx,ny-7),(nx-5,ny+6),(nx+5,ny+6)],fill=MUTED);text((nx,ny-22),'N',23,MUTED,anchor='mm')
 bx,by=x+38,y+P-49;ln=P*5000/(N*RES);d.rectangle((bx-12,by-37,bx+ln+20,by+26),fill=BG)
 d.line((bx,by,bx+ln,by),fill=INK,width=4)
 for px in (bx,bx+ln):d.line((px,by-6,px,by+6),fill=INK,width=2)
 text((bx,by-34),'0',23,MUTED);text((bx+ln,by-34),'5 km',23,MUTED,anchor='ra')
 if i==0:
  # Source explicitly describes the reconstructed spine, not a measured boundary.
  start=(118.7774,32.0165);ex,ey=F.transform(*start);angle=math.radians(25)
  end=B.transform(ex+math.sin(angle)*5100,ey+math.cos(angle)*5100)
  dash([xy(start,origin),xy(end,origin)],color,4,14,10)
  for ll in [(118.7899,32.04265),(118.7905321,32.0440245)]:
   px,py=xy(ll,origin);d.rectangle((px-6,py-6,px+6,py+6),fill=color,outline=BG,width=1)
  leader(origin,(118.7905321,32.0440245),'Daxinggong excavation sites',(100,-90),color)
  leader(origin,(118.7774,32.0165),'Zhuque crossing: inferred',(-80,70),color)
  text((x+42,y+74),'A core beneath the present city',32,INK,f='georgiai.ttf')
  text((x+42,y+126),'Solid squares: approximate excavation locations',26,MUTED)
  text((x+42,y+167),'Dashed line: Zhang’s inferred NE–SW axis',26,MUTED)
  text((x+42,y+208),'No city-wide settlement boundary is claimed.',26,MUTED)
 elif i==1:
  pts=[pworld(p,origin) for p in wall.exterior.coords];dash(pts,color,4,10,6)
  leader(origin,source_ll((1580,1610)),'Ming Palace',(120,-100),color)
  leader(origin,(118.7763483,32.0139815),'Jubao / Zhonghua Gate',(-80,76),color)
  text((x+42,y+74),'The capital wall, one of four circuits',32,INK,f='georgiai.ttf')
  text((x+42,y+126),'Tint: approximate area enclosed by Jingcheng',26,MUTED)
  text((x+42,y+167),'Alignment traced from the later 1932 map.',26,MUTED)
  text((x+42,y+208),'Enclosure includes gardens and open ground.',26,MUTED)
 elif i==2:
  dash([pworld(p,origin) for p in wall.exterior.coords],'#b6a68d',2,8,6)
  leader(origin,source_ll((710,860)),'Xiaguan',(80,-60),color)
  leader(origin,source_ll((540,790)),'Pukou',(-68,-76),color)
  leader(origin,source_ll((1210,1790)),'Southern city blocks',(100,170),color)
  text((x+42,y+74),'A dense south and a river-facing edge',32,INK,f='georgiai.ttf')
  text((x+42,y+126),'Raster: selected, legible built-up patches',26,MUTED)
  text((x+42,y+167),'Blank areas include untraced / uncertain evidence.',26,MUTED)
  text((x+42,y+208),'1927 base map; minor corrections in 1932.',26,MUTED)
 elif i==3:
  # Double stroke keeps the historic wall visible above the built-up texture.
  pts=[pworld(p,origin) for p in wall.exterior.coords];d.line(pts,fill=BG,width=5,joint='curve');d.line(pts,fill='#8e603d',width=2,joint='curve')
  for ll,label,off in [((118.704,32.109),'Across the Yangtze',(-45,-85)),((118.723,32.008),'SW · Hexi',(-80,70)),((118.827,31.969),'S · Jiangning',(90,95)),((118.908,32.108),'E · toward Xianlin',(-50,-110))]:leader(origin,ll,label,off)
  text((x+42,y+P-155),'60 m display grid · ~30 m source pixels',25,INK,halo=True)
 captions=[('SITES + INFERRED AXIS','Zhang Xuefeng, 2009 · reconstruction discussed in Fig. 10'),('CITY-WALL ENCLOSURE','Jingcheng, c.1386 · later-map alignment, not settlement'),('SELECTED BUILT-UP PATCHES','War Office, 1932 revision · conservative manual tracing'),('BUILT-UP LAND','GLAD v2, 2020 · thin line: reconstructed Ming Jingcheng')]
 text((x,y+P+24),captions[i][0],27,color,f='seguisb.ttf');text((x,y+P+68),captions[i][1],25,MUTED)

d.line((140,3140,2460,3140),fill='#c9c4b8',width=2)
text((140,3164),'Water in every panel: GLAD 2020 permanent water, used only for orientation. Historical shorelines are not reconstructed.',25,MUTED)
text((140,3206),'Same 26.4 km square · WGS 84 / UTM 50N · 60 m grid · Evidence types differ; no area growth rates are calculated.',25,MUTED)
text((140,3246),'Sources, controls and limitations: 29/README.md   •   Static draft 01',25,MUTED)
text((2460,3246),'Ming Cao',29,INK,anchor='ra')
out=O/'nanjing_layer_by_layer_draft.png';im.save(out,dpi=(300,300))
work=R/'.work';work.mkdir(exist_ok=True);im.resize((1040,1340),Image.Resampling.LANCZOS).save(work/'preview.png')
# Georeferenced evidence remains inspectable without the poster layout.
features=[dict(type='Feature',properties={'name':'Jingcheng circuit','evidence':'later-map proxy for Ming wall alignment'},geometry=mapping(wall))]
features.extend(dict(type='Feature',properties={'name':v['name'],'evidence':'selected 1932 building/block hatching'},geometry=mapping(g)) for v,g in zip(T['built_patches'],patches))
axis_start=F.transform(118.7774,32.0165);axis_end=(axis_start[0]+math.sin(math.radians(25))*5100,axis_start[1]+math.cos(math.radians(25))*5100)
features.append(dict(type='Feature',properties={'name':'Jiankang inferred axis','evidence':'Zhang 2009 text and Fig.10; schematic extent; not an excavated road length'},geometry=mapping(LineString([axis_start,axis_end]))))
for name,ll in [('L: Xinpu Xinjishiji site vicinity',(118.7899,32.04265)),('M: Nanjing Library site vicinity',(118.7905321,32.0440245))]:
 features.append(dict(type='Feature',properties={'name':name,'evidence':'Zhang 2009 excavation description; modern-address proxy, not trench coordinates'},geometry={'type':'Point','coordinates':F.transform(*ll)}))
(D/'evidence_utm50n.geojson').write_text(json.dumps(dict(type='FeatureCollection',crs={'type':'name','properties':{'name':'EPSG:32650'}},features=features),indent=2))
controls=[];geod=Geod(ellps='WGS84')
modern_ll={'Zhonghua Gate':(118.7763483,32.0139815),'Zhongshan Gate':(118.82211796,32.04082231),'Yifeng Gate':(118.74235258,32.09370948)}
for name,px in T['control_pixels'].items():
 ll=mosaic_lonlat(px);dist=geod.inv(*ll,*modern_ll[name])[2];controls.append(dict(name=name,pixel=px,historical_lonlat=ll,modern_lonlat=modern_ll[name],distance_m=round(dist,1)))
report=dict(title='Nanjing, Layer by Layer',canvas=[W,H],projection='EPSG:32650',grid_shape=[N,N],resolution_m=RES,transform=list(TF)[:6],bounds=[X0,Y1-N*RES,X0+N*RES,Y1],modern_year=2020,source_class=250,water_class=207,resampling='nearest',historical_boundary_completeness=False,controls=controls,area_growth_rates=None,sha256=hashlib.sha256(out.read_bytes()).hexdigest())
(O/'render_report.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
