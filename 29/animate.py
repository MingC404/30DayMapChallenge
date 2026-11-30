"""Offline single-map loop from the retained Day 29 grids and evidence geometry.

No downloads, projection changes, registration, or geometry interpolation.
"""
from pathlib import Path
import hashlib,json,math
import numpy as np
import rasterio
from pyproj import Transformer
from PIL import Image,ImageDraw,ImageFont,ImageChops

R=Path(__file__).resolve().parent;D=R/'data';O=R/'outputs';WORK=R/'.work/animation'
O.mkdir(exist_ok=True);WORK.mkdir(parents=True,exist_ok=True)
W,H=1600,2020;P=1440;ORIGIN=(80,390)
BG='#f4f0e7';INK='#353e38';MUTED='#70786e';WATER='#cbdcda'
HOLD=2000;STEP=50;STEPS=14
STAGES=[
 ('Six Dynasties Jiankang','317–589 · Eastern Jin & Southern Dynasties','SITES + INFERRED AXIS',
  'Approximate excavation locations; dashed axis after Zhang Xuefeng (2009).','#8a5745'),
 ('The Ming capital','c.1386 · Jingcheng / capital city wall','CITY-WALL ENCLOSURE',
  'Approximate Jingcheng circuit, traced from the later 1932 map; not built-up land.','#b18b52'),
 ('Republican Nanjing','1932 revision · 1927 War Office base map','SELECTED BUILT-UP PATCHES',
  'Selected legible blocks only; blank areas include untraced or uncertain evidence.','#8a5745'),
 ('Modern Nanjing','2020 · GLAD v2 built-up land','BUILT-UP LAND',
  '60 m display grid / ~30 m source; thin line: reconstructed Ming Jingcheng.','#556c5e')]

def font(size,name='segoeui.ttf'):return ImageFont.truetype('C:/Windows/Fonts/'+name,round(size))
def label(draw,p,s,size=24,color=INK,name='segoeui.ttf',anchor=None,halo=False):
 draw.text(p,s,font=font(size,name),fill=color,anchor=anchor,stroke_width=3 if halo else 0,stroke_fill=BG)
def tracked(draw,p,s,size):
 x,y=p;f=font(size,'seguisb.ttf')
 for c in s:draw.text((x,y),c,font=f,fill=INK);x+=draw.textlength(c,font=f)+size*.08
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

grids={};signature=None;inputs=[]
for name in ['ming_wall_enclosure','republic_selected_blocks','glad_builtup_2020','water_2020']:
 p=D/f'{name}_60m.tif';inputs.append(p)
 with rasterio.open(p) as src:
  sig=(src.crs.to_epsg(),tuple(src.bounds),tuple(src.transform),src.shape)
  assert signature is None or sig==signature
  signature=sig;grids[name]=src.read(1)
assert signature[0]==32650 and signature[3]==(440,440)
X0,Y0,X1,Y1=signature[1];F=Transformer.from_crs(4326,32650,always_xy=True)
evidence_path=D/'evidence_utm50n.geojson';inputs.append(evidence_path)
features=json.loads(evidence_path.read_text())['features']
wall=features[0]['geometry']['coordinates'][0]
axis=next(f['geometry']['coordinates'] for f in features if f['geometry']['type']=='LineString')
sites=[f['geometry']['coordinates'] for f in features if f['geometry']['type']=='Point']
def xy(p):return ((p[0]-X0)/(X1-X0)*P,(Y1-p[1])/(Y1-Y0)*P)
def llxy(p):return xy(F.transform(*p))
wallpx=[xy(p) for p in wall]
def dash(draw,points,color,width=3,on=13,off=9):
 for a,b in zip(points[:-1],points[1:]):
  a=np.array(a);v=np.array(b)-a;ln=np.linalg.norm(v)
  if ln==0:continue
  for t in np.arange(0,ln,on+off):draw.line([tuple(a+v*t/ln),tuple(a+v*min(t+on,ln)/ln)],fill=color,width=width)

water_mask=Image.fromarray(grids['water_2020']*255).resize((P,P),Image.Resampling.NEAREST)
base=Image.new('RGB',(P,P),BG);base.paste(WATER,(0,0,P,P),water_mask)
views=[]
for i in range(4):
 im=base.copy()
 if i>0:
  maskname=['','ming_wall_enclosure','republic_selected_blocks','glad_builtup_2020'][i]
  mask=Image.fromarray(grids[maskname]*255).resize((P,P),Image.Resampling.NEAREST)
  im.paste(['','#e0ceb0','#b7856d','#637d6c'][i],(0,0,P,P),mask)
 dr=ImageDraw.Draw(im)
 if i==0:
  dash(dr,[xy(p) for p in axis],STAGES[i][4],4,16,11)
  for p in sites:
   x,y=xy(p);dr.rectangle((x-7,y-7,x+7,y+7),fill=STAGES[i][4],outline=BG,width=1)
 elif i==1:dash(dr,wallpx,STAGES[i][4],3,12,8)
 elif i==2:dash(dr,wallpx,'#b6a68d',2,10,8)
 else:
  dr.line(wallpx,fill=BG,width=5,joint='curve');dr.line(wallpx,fill='#8e603d',width=2,joint='curve')
 # Water is identical and unobscured throughout, including transitions.
 im.paste(WATER,(0,0,P,P),water_mask)
 views.append(im)

# Shared reference layer: the same coordinates, labels, scale and north arrow.
reference=Image.new('RGBA',(P,P));dr=ImageDraw.Draw(reference)
for p,name,offset in [((118.7905321,32.0440245),'Daxinggong',(18,23)),((118.7763483,32.0139815),'Zhonghua Gate',(-30,22))]:
 x,y=llxy(p);dr.ellipse((x-4,y-4,x+4,y+4),fill=BG,outline=MUTED,width=2)
 label(dr,(x+offset[0],y+offset[1]),name,23,MUTED,anchor='la' if offset[0]>0 else 'ra',halo=True)
label(dr,llxy((118.800,32.080)),'Xuanwu Lake',23,'#78938e',halo=True)
nx,ny=P-45,52;dr.rectangle((nx-18,ny-43,nx+18,ny+37),fill=BG);dr.line((nx,ny+29,nx,ny),fill=MUTED,width=2)
dr.polygon([(nx,ny-8),(nx-5,ny+6),(nx+5,ny+6)],fill=MUTED);label(dr,(nx,ny-25),'N',22,MUTED,anchor='mm')
bx,by=38,P-42;ln=P*5000/(X1-X0)
dr.rectangle((bx-14,by-42,bx+ln+19,by+22),fill=BG)
dr.line((bx,by,bx+ln,by),fill=INK,width=3)
for x in [bx,bx+ln]:dr.line((x,by-5,x,by+5),fill=INK,width=2)
label(dr,(bx,by-35),'0',23,MUTED);label(dr,(bx+ln,by-35),'5 km',23,MUTED,anchor='ra')

page=Image.new('RGB',(W,H),BG);dr=ImageDraw.Draw(page)
tracked(dr,(80,38),'DAY 29 / RASTER',W*.011)
label(dr,(77,76),'Nanjing, Layer by Layer',W*.028,name='georgia.ttf')
label(dr,(80,147),'Where was the core — and where did the city cross its old walls?',W*.012)
dr.line((80,201,1520,201),fill='#c9c4b8',width=1)
dr.line((80,1863,1520,1863),fill='#c9c4b8',width=1)
label(dr,(80,1880),'Shared water: GLAD 2020; historical shorelines are not reconstructed.',20,MUTED)
label(dr,(80,1915),'Same 26.4 km extent · WGS 84 / UTM 50N · 60 m grid · No area growth rates.',20,MUTED)
label(dr,(80,1960),'Sources, positioning and uncertainty: 29/README.md',20,MUTED)
label(dr,(1520,1955),'Ming Cao',23,anchor='ra')
def compose(mapim,stage):
 out=page.copy();out.paste(mapim,ORIGIN);out.paste(reference,ORIGIN,reference)
 dr=ImageDraw.Draw(out);title,date,kind,note,color=STAGES[stage]
 label(dr,(80,227),f'{stage+1:02d}',23,color,name='seguisb.ttf')
 label(dr,(130,218),title,36,name='georgia.ttf')
 label(dr,(80,274),date,24,MUTED)
 label(dr,(80,315),kind,22,color,name='seguisb.ttf')
 label(dr,(80,352),note,22,MUTED)
 return out

stills=[compose(v,i) for i,v in enumerate(views)]
preview=O/'nanjing_layer_by_layer_modern.png';stills[3].save(preview,dpi=(300,300))
# Train one global palette on all keyframes and transition midpoints so text,
# river and page colors never pulse between independently quantized frames.
samples=stills+[compose(Image.blend(views[i],views[i+1],.5),i+1) for i in range(3)]+[compose(base,0)]
atlas=Image.new('RGB',(400*4,505*2),BG)
for i,s in enumerate(samples):atlas.paste(s.resize((400,505),Image.Resampling.NEAREST),((i%4)*400,(i//4)*505))
palette=atlas.quantize(colors=256,method=Image.Quantize.MEDIANCUT)
frames=[];durations=[];timeline=[]
def add(rgb,duration,record):
 frames.append(rgb.quantize(palette=palette,dither=Image.Dither.NONE));durations.append(duration)
 timeline.append(dict(start_ms=sum(durations[:-1]),duration_ms=duration,**record))
for i in range(4):
 add(stills[i],HOLD,dict(kind='hold',stage=i,label_stage=i))
 for step in range(1,STEPS+1):
  t=step/STEPS;target=(i+1)%4
  if i<3:
   # Blend entire fixed-position maps; coordinates and masks never change.
   mp=Image.blend(views[i],views[target],t)
   phase=i if t<.5 else target
   rec=dict(kind='crossfade',source=i,target=target,t=t,label_stage=phase)
  else:
   # 350 ms to common base, then 350 ms to the opening evidence layer.
   mp=Image.blend(views[3],base,2*t) if t<=.5 else Image.blend(base,views[0],2*t-1)
   phase=3 if t<.5 else 0
   rec=dict(kind='loop_via_base',source=3,target=0,t=t,label_stage=phase)
  add(compose(mp,phase),STEP,rec)
gif=O/'nanjing_layer_by_layer.gif'
frames[0].save(gif,save_all=True,append_images=frames[1:],duration=durations,loop=0,optimize=False,disposal=1)

# Retained diagnostic contact sheet and exact expected quantized holds.
sheet=Image.new('RGB',(800,1010),BG)
for i,s in enumerate(stills):
 s.resize((400,505),Image.Resampling.LANCZOS).save(WORK/f'phase_{i+1}.png')
 s.quantize(palette=palette,dither=Image.Dither.NONE).convert('RGB').save(WORK/f'expected_{i}.png')
 sheet.paste(s.resize((400,505),Image.Resampling.LANCZOS),((i%2)*400,(i//2)*505))
sheet.save(WORK/'contact_sheet.png')
compose(base,0).quantize(palette=palette,dither=Image.Dither.NONE).convert('RGB').save(WORK/'expected_base.png')
views[3].crop((P//2-200,P//2-200,P//2+200,P//2+200)).save(WORK/'modern_pixel_detail.png')

report=dict(canvas=[W,H],map_rect=[80,390,1520,1830],projection='EPSG:32650',bounds=list(signature[1]),grid_shape=[440,440],resolution_m=60,
 periods=[dict(name=s[0],date=s[1],evidence=s[2]) for s in STAGES],hold_ms=HOLD,transition_ms=STEP*STEPS,loop_via_base=True,
 duration_ms=sum(durations),intended_frames=len(frames),label_behavior='Hard switch at transition midpoint; text is drawn after map blending',
 geometry_behavior='Only RGB opacity blend of fixed-position map layers; no coordinate interpolation',water_behavior='Same 2020 water mask composited above all four periods',
 gif_sha256=sha(gif),preview_sha256=sha(preview),inputs={p.relative_to(R).as_posix():sha(p) for p in inputs},timeline=timeline)
quantized_stills=[np.array(s.quantize(palette=palette,dither=Image.Dither.NONE).convert('RGB')) for s in stills]
report['hold_rgb_sha256']=[hashlib.sha256(a.tobytes()).hexdigest() for a in quantized_stills]
report['label_rgb_sha256']=[hashlib.sha256(a[218:385].tobytes()).hexdigest() for a in quantized_stills]
base_array=np.array(compose(base,0).quantize(palette=palette,dither=Image.Dither.NONE).convert('RGB'))
report['base_map_rgb_sha256']=hashlib.sha256(base_array[390:1830,80:1520].tobytes()).hexdigest()
(O/'animation_report.json').write_text(json.dumps(report,indent=2),encoding='utf8')
print(json.dumps({k:v for k,v in report.items() if k not in ['timeline','inputs']},indent=2))

if __name__=='__main__':
 import subprocess,sys
 subprocess.run([sys.executable,str(R/'verify_animation.py')],check=True)
