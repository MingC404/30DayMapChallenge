"""Offline full-bleed pixel reveals, using the original Day 29 evidence only."""
from pathlib import Path
from collections import deque
import hashlib,json,math,heapq
import numpy as np
import rasterio
from pyproj import Transformer
from PIL import Image,ImageDraw,ImageFont,ImageFilter

R=Path(__file__).resolve().parent;D=R/'data';O=R/'outputs';WORK=R/'.work/animation'
WORK.mkdir(parents=True,exist_ok=True)
W=H=P=1600;N=440;HOLD=3000;DT=100
BG='#f4f0e7';INK='#353e38';MUTED='#626e65';WATER='#cbdcda'
STAGES=[('Six Dynasties Jiankang','317–589 · Eastern Jin & Southern Dynasties','SITES + INFERRED AXIS','Zhang (2009): approximate sites and inferred axis. No settlement boundary.','#8a5745',453,10),
 ('The Ming capital','c.1386 · Jingcheng / capital city wall','CITY WALL · NOT BUILT-UP LAND','Later-map alignment proxy for the Ming circuit; enclosure is not built-up land.','#997444',1386,14),
 ('Republican Nanjing','1932 revision · 1927 base; landmarks dated individually','Documented built-up areas and landmarks','Selected built-up patches; roads, wharves and park facilities are lines / points.','#a16e55',1932,14),
 ('Modern Nanjing','2020 · GLAD v2 built-up land','BUILT-UP LAND · 2020','60 m display / ~30 m source; thin ochre line: Ming Jingcheng.','#556c5e',2020,20)]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
rgbsha=lambda a:hashlib.sha256(a.tobytes()).hexdigest()
inputs={};grids={};signature=None
for name in ['ming_wall_enclosure','republic_selected_blocks','glad_builtup_2020','water_2020']:
 p=D/f'{name}_60m.tif';inputs[p.relative_to(R).as_posix()]=sha(p)
 with rasterio.open(p) as s:
  sig=(s.crs.to_epsg(),tuple(s.bounds),tuple(s.transform),s.shape)
  assert signature is None or sig==signature
  signature=sig;grids[name]=s.read(1).astype(bool)
assert signature[0]==32650 and signature[3]==(N,N)
X0,Y0,X1,Y1=signature[1];F=Transformer.from_crs(4326,32650,always_xy=True)
p=D/'evidence_utm50n.geojson';inputs[p.relative_to(R).as_posix()]=sha(p)
features=json.loads(p.read_text())['features'];wall=features[0]['geometry']['coordinates'][0]
axis=next(f['geometry']['coordinates'] for f in features if f['geometry']['type']=='LineString')
sites=[f['geometry']['coordinates'] for f in features if f['geometry']['type']=='Point']
revision_path=D/'republic_revision_utm50n.geojson'
review_features=json.loads(revision_path.read_text(encoding='utf8'))['features'] if revision_path.exists() else []
if review_features:
 inputs[revision_path.relative_to(R).as_posix()]=sha(revision_path)
 inputs['data/republic_revision.json']=sha(D/'republic_revision.json')
def xy(p,size=P):return ((p[0]-X0)/(X1-X0)*size,(Y1-p[1])/(Y1-Y0)*size)
def llxy(ll):return xy(F.transform(*ll))

# Historical landmarks are separate vector evidence, never added to the built-up mask.
review_overlay=Image.new('RGBA',(P,P));rd=ImageDraw.Draw(review_overlay);review_labels=[]
def reference_line(points,dashed=False):
 for a,b in zip(points[:-1],points[1:]):
  aa=np.array(a);vv=np.array(b)-aa;length=np.linalg.norm(vv)
  if not length:continue
  for start in np.arange(0,length,14 if dashed else length+1):
   end=min(length,start+(8 if dashed else length))
   pair=[tuple(aa+vv*start/length),tuple(aa+vv*end/length)]
   rd.line(pair,fill=BG,width=5);rd.line(pair,fill='#466b71',width=2)
for f in review_features:
 if f['properties']['role']!='landmark':continue
 geom=f['geometry'];props=f['properties']
 if geom['type']=='Point':
  pos=xy(geom['coordinates']);xx,yy=pos
  rd.ellipse((xx-6,yy-6,xx+6,yy+6),fill=BG,outline='#466b71',width=3)
 else:
  parts=geom['coordinates'] if geom['type']=='MultiLineString' else [geom['coordinates']]
  for part in parts:reference_line([xy(p) for p in part],dashed=geom['type']=='MultiLineString')
  pos=xy(props['label_world'])
 off=props['label_offset'];q=(pos[0]+off[0],pos[1]+off[1]);anchor='ra' if off[0]<0 else 'la'
 end=(q[0]+8 if off[0]<0 else q[0]-8,q[1]+12)
 rd.line((pos,end),fill=BG,width=4);rd.line((pos,end),fill='#466b71',width=1)
 review_labels.append((q,props['label'],anchor))

# Evidence audit: metadata is not an available drawable slice.
decision=dict(added_slices=[],retained=['317–589','c.1386','1932 revision','2020'],
 southern_tang='Cached article discusses Yang-Wu/Southern Tang waterways, but no independent, dated and positioned Southern Tang geometry is retained.',
 late_qing='Cached catalogue/WMTS lists 1898, 1903 and 1910 maps; none of their map pixels or traced geometry is retained. Catalogue bounds alone are not historical evidence geometry.',
 modern='Only glad_2020_native.tif is retained: one band, 2020 source URL. Other GLAD years are mentioned in metadata, not present as raster data.',
 comparison='1932 selected block envelopes and 2020 classified pixels are not a complete comparable time series. Their intersection is a display seed only; newly revealed 2020 cells are not dated additions.')
(O/'slice_review.json').write_text(json.dumps(decision,indent=2),encoding='utf8')

def line_ranks(coords,dashed=False):
 """Rank only cells actually touched by a source line, never interpolate shapes."""
 result=np.full((N,N),np.inf);pts=[np.array(xy(p,N)) for p in coords]
 lengths=[np.linalg.norm(b-a) for a,b in zip(pts[:-1],pts[1:])];total=sum(lengths);offset=0
 for a,b,ln in zip(pts[:-1],pts[1:],lengths):
  for t in np.linspace(0,1,max(2,math.ceil(ln*3))):
   dist=offset+t*ln
   if dashed and dist%8>5:continue
   x,y=np.floor(a+(b-a)*t).astype(int)
   if 0<=x<N and 0<=y<N:result[y,x]=min(result[y,x],dist/total)
  offset+=ln
 return result

def component_ranks(target,seeds=None):
 """Constrained geodesic expansion; disconnected patches start in place.

 Every visited cell belongs to the target mask. No path crosses missing cells.
 Non-seeded components begin at a representative cell of their own component.
 """
 seen=np.zeros_like(target);rank=np.full(target.shape,np.inf);components=[]
 seedmask=np.zeros_like(target) if seeds is None else seeds&target
 for y,x in zip(*np.where(target)):
  if seen[y,x]:continue
  q=deque([(int(y),int(x))]);seen[y,x]=True;cells=[]
  while q:
   yy,xx=q.popleft();cells.append((yy,xx))
   for ny,nx in [(yy-1,xx),(yy+1,xx),(yy,xx-1),(yy,xx+1)]:
    if 0<=ny<N and 0<=nx<N and target[ny,nx] and not seen[ny,nx]:seen[ny,nx]=True;q.append((ny,nx))
  components.append(cells)
 for ci,cells in enumerate(sorted(components,key=lambda c:-len(c))):
  starts=[p for p in cells if seedmask[p]];has_seed=bool(starts)
  if not starts:
   center=np.mean(cells,axis=0);starts=[min(cells,key=lambda p:(p[0]-center[0])**2+(p[1]-center[1])**2)]
  allowed=set(cells);dist={p:0 for p in starts};queue=[(0,*p) for p in starts];heapq.heapify(queue)
  while queue:
   current,yy,xx=heapq.heappop(queue)
   if current!=dist[(yy,xx)]:continue
   for dy,dx in [(-1,0),(1,0),(0,-1),(0,1),(-1,-1),(-1,1),(1,-1),(1,1)]:
    p=(yy+dy,xx+dx)
    if p not in allowed:continue
    if dy and dx and ((yy+dy,xx) not in allowed or (yy,xx+dx) not in allowed):continue
    # Fixed small cell-cost variations soften the reveal front, without moving
    # a single data cell or allowing diagonal shortcuts through missing land.
    cost=.9+.25*((p[0]*73856093 ^ p[1]*19349663)&255)/255
    candidate=current+math.hypot(dy,dx)*cost
    if candidate<dist.get(p,float('inf')):dist[p]=candidate;heapq.heappush(queue,(candidate,*p))
  maxdist=max(dist.values()) or 1
  delay=0 if has_seed else min(.42,.10+.035*math.log1p(ci))
  for p,v in dist.items():rank[p]=0 if has_seed and v==0 else delay+(1-delay)*v/maxdist
 return rank,len(components)

six=line_ranks(axis,True)*.75+.25
for j,p in enumerate(sites):
 x,y=np.floor(xy(p,N)).astype(int);six[max(0,y-1):y+2,max(0,x-1):x+2]=.02+j*.08
ming=line_ranks(wall)
republic,nrep=component_ranks(grids['republic_selected_blocks'])
overlap=grids['republic_selected_blocks']&grids['glad_builtup_2020']
modern,nmodern=component_ranks(grids['glad_builtup_2020'],overlap)
ranks=[six,ming,republic,modern]
for rank in ranks:assert np.isfinite(rank).any()
assert np.array_equal(np.isfinite(modern),grids['glad_builtup_2020'])
assert np.array_equal(np.isfinite(republic),grids['republic_selected_blocks'])
np.savez_compressed(O/'reveal_order.npz',six=six,ming=ming,republic=republic,modern=modern,overlap=overlap)
water_mask=Image.fromarray(grids['water_2020'].astype('uint8')*255).resize((P,P),Image.Resampling.NEAREST)
base=Image.new('RGB',(P,P),BG);base.paste(WATER,(0,0,P,P),water_mask)

TEXTMASKS={};CAPTURE=None
def font(size,name='segoeui.ttf'):return ImageFont.truetype('C:/Windows/Fonts/'+name,round(size))
def text(d,p,s,size=24,c=INK,f='segoeui.ttf',anchor=None):
 d.text(p,s,font=font(size,f),fill=c,anchor=anchor,stroke_width=3,stroke_fill=BG)
 if CAPTURE is not None:ImageDraw.Draw(CAPTURE).text(p,s,font=font(size,f),fill=255,anchor=anchor,stroke_width=3,stroke_fill=255)
def axis_x(year):
 return 80+(year-317)/(1932-317)*1020 if year<=1932 else 1240+(year-1932)/(2020-1932)*270
HEADS=[axis_x(s[5]) for s in STAGES]

def decorate(im,stage,head):
 global CAPTURE
 CAPTURE=Image.new('L',(P,P),0)
 d=ImageDraw.Draw(im);name,date,kind,note,color,year,steps=STAGES[stage]
 text(d,(55,35),'DAY 29 / RASTER',18,f='seguisb.ttf')
 text(d,(52,72),'Nanjing, Layer by Layer',45,f='georgia.ttf')
 text(d,(55,133),'Where was the core — and where did the city cross its old walls?',21)
 text(d,(55,184),name,34,f='georgia.ttf');text(d,(55,232),date,24,c=MUTED)
 # Small direct map legend, no surrounding panel or outer margins.
 if stage==0:
  d.rectangle((58,282,70,294),fill=color);d.line((86,288,110,288),fill=color,width=3)
 elif stage==1:d.line((58,288,110,288),fill=color,width=3)
 else:d.rectangle((58,280,79,296),fill=color,outline=BG,width=2)
 text(d,(125 if stage<2 else 96,274),kind,21,c=color,f='seguisb.ttf')
 text(d,(55,311),note,20,c=MUTED)
 for ll,label,off in [((118.7905321,32.0440245),'Daxinggong',(18,23)),((118.7763483,32.0139815),'Zhonghua Gate',(-30,24)),((118.800,32.080),'Xuanwu Lake',(0,0))]:
  x,y=llxy(ll);text(d,(x+off[0],y+off[1]),label,22,c=MUTED,anchor='ra' if off[0]<0 else 'la')
 if stage==2:
  for pos,label,anchor in review_labels:text(d,pos,label,18,c='#466b71',anchor=anchor)
 # Fixed north arrow, scale and signature are overlaid directly on the map.
 d.line((1530,104,1530,67),fill=BG,width=8);d.line((1530,104,1530,67),fill=INK,width=2)
 d.polygon([(1530,58),(1524,74),(1536,74)],fill=INK);text(d,(1530,32),'N',22,anchor='ma')
 bx,by=58,1333;ln=P*5000/(X1-X0)
 d.line((bx,by,bx+ln,by),fill=BG,width=9);d.line((bx,by,bx+ln,by),fill=INK,width=3)
 for x in [bx,bx+ln]:d.line((x,by-6,x,by+6),fill=INK,width=3)
 text(d,(bx,by-35),'0',22);text(d,(bx+ln,by-35),'5 km',22,anchor='ra')
 text(d,(1540,1320),'Ming Cao',25,anchor='ra')
 # Piecewise linear timeline; the modern interval is explicitly magnified.
 text(d,(80,1382),'317–1932 · linear time',20,c=MUTED)
 text(d,(1510,1382),'1932–2020 · enlarged ×4.9',20,c=MUTED,anchor='ra')
 yy=1450
 for xa,xb in [(80,1100),(1240,1510)]:
  d.line((xa,yy,xb,yy),fill=BG,width=11);d.line((xa,yy,xb,yy),fill=MUTED,width=3)
 text(d,(1170,1434),'//',26,c=MUTED,anchor='ma')
 # The first slice is a range, so both endpoints and its span are visible.
 d.line((axis_x(317),yy,axis_x(589),yy),fill='#8a5745',width=7)
 for yr in [317,589,1386,1932,2020]:
  xx=axis_x(yr);d.ellipse((xx-5,yy-5,xx+5,yy+5),fill=BG,outline=MUTED,width=2)
  text(d,(xx,yy+21),'c.1386' if yr==1386 else str(yr),22,anchor='ma')
 d.line((1240,yy-5,1240,yy+5),fill=MUTED,width=2);text(d,(1240,yy+21),'1932',18,c=MUTED,anchor='ma')
 d.ellipse((head-11,yy-11,head+11,yy+11),fill=color,outline=BG,width=3)
 d.polygon([(head,yy-19),(head-6,yy-30),(head+6,yy-30)],fill=color,outline=BG,width=2)
 text(d,(55,1524),'Pixel reveal is schematic; dates refer to the source evidence, not annual expansion.',20)
 text(d,(55,1555),'Shared water: 2020 · 26.4 km extent · UTM 50N · Sources: 29/README.md',19,c=MUTED)
 TEXTMASKS[stage]=np.array(CAPTURE)==255;CAPTURE=None
 return im

def render(stage,fraction=1,head=None):
 im=base.copy();mask=np.isfinite(ranks[stage])&(ranks[stage]<=fraction+1e-9)
 fullmask=Image.fromarray(mask.astype('uint8')*255).resize((P,P),Image.Resampling.NEAREST)
 im.paste(STAGES[stage][4],(0,0,P,P),fullmask)
 if stage==3:
  pts=[xy(p) for p in wall];d=ImageDraw.Draw(im);d.line(pts,fill=BG,width=5,joint='curve');d.line(pts,fill='#997444',width=2,joint='curve')
 im.paste(WATER,(0,0,P,P),water_mask)
 if stage==2:im.alpha_composite(review_overlay) if im.mode=='RGBA' else im.paste(review_overlay,(0,0),review_overlay)
 return decorate(im,stage,HEADS[stage] if head is None else head)

stills=[render(i) for i in range(4)]
preview=O/'nanjing_layer_by_layer_modern.png';stills[3].save(preview,dpi=(300,300))
stills[2].save(O/'nanjing_layer_by_layer_republic.png',dpi=(300,300))
if (O/'nanjing_republic_before.png').exists():
 comparison=Image.new('RGB',(3200,1710),BG);cd=ImageDraw.Draw(comparison)
 cd.text((55,20),'Before · selected patches',font=font(35,'georgia.ttf'),fill=INK)
 cd.text((1655,20),'Revised · documented patches + landmarks',font=font(35,'georgia.ttf'),fill=INK)
 cd.text((55,69),'Identical extent, scale and water reference · source audit: 29/REPUBLIC_REVIEW.md',font=font(22),fill=MUTED)
 comparison.paste(Image.open(O/'nanjing_republic_before.png').convert('RGB'),(0,110));comparison.paste(stills[2],(1600,110))
 comparison.save(O/'nanjing_republic_comparison.png',dpi=(300,300))
atlas=Image.new('RGB',(800,800),BG)
for i,s in enumerate(stills):atlas.paste(s.resize((400,400),Image.Resampling.NEAREST),((i%2)*400,(i//2)*400))
palette=atlas.quantize(colors=256,method=Image.Quantize.MEDIANCUT)
def quant(im):return im.quantize(palette=palette,dither=Image.Dither.NONE)
frames=[];durations=[];timeline=[];clock=0
for stage,s in enumerate(STAGES):
 for k in range(s[6]):
  fraction=k/s[6];head=HEADS[stage] if stage==0 else HEADS[stage-1]+(HEADS[stage]-HEADS[stage-1])*fraction
  if stage==3 and fraction>0:head=1240+270*fraction  # skip the explicitly broken axis gap
  frames.append(quant(render(stage,fraction,head)));durations.append(DT)
  timeline.append(dict(start_ms=clock,duration_ms=DT,kind='pixel_reveal',stage=stage,fraction=fraction,playhead_x=head));clock+=DT
 frames.append(quant(stills[stage]));durations.append(HOLD)
 timeline.append(dict(start_ms=clock,duration_ms=HOLD,kind='hold',stage=stage,fraction=1,playhead_x=HEADS[stage]));clock+=HOLD
gif=O/'nanjing_layer_by_layer.gif'
frames[0].save(gif,save_all=True,append_images=frames[1:],duration=durations,loop=0,optimize=False,disposal=1)
atlas.save(WORK/'contact_sheet.png')
for i,s in enumerate(stills):s.resize((800,800),Image.Resampling.LANCZOS).save(WORK/f'phase_{i+1}.png')
expected=[np.array(quant(s).convert('RGB')) for s in stills]
labelhash=[rgbsha(a[TEXTMASKS[i]]) for i,a in enumerate(expected)]
# Ignore UI overlays when checking stationary geographical water pixels.
safe_water=np.array(water_mask)>0;safe_water[:350]=False;safe_water[1290:]=False
for ll in [(118.7905321,32.0440245),(118.7763483,32.0139815),(118.800,32.080)]:
 x,y=map(int,llxy(ll));safe_water[max(0,y-10):y+70,max(0,x-220):x+220]=False
safe_water &= np.array(review_overlay.getchannel('A'))==0
safe_water &= np.array(Image.fromarray(TEXTMASKS[2].astype('uint8')*255).filter(ImageFilter.MaxFilter(9)))==0
np.savez_compressed(O/'overlay_checks.npz',water_safe=safe_water,**{f'text_{i}':m for i,m in TEXTMASKS.items()})
np.save(WORK/'water_check_mask.npy',safe_water)
report=dict(canvas=[W,H],map_rect=[0,0,W,H],projection='EPSG:32650',bounds=list(signature[1]),grid_shape=[440,440],resolution_m=60,
 periods=[dict(name=s[0],date=s[1],evidence=s[2],year_anchor=s[5],playhead_x=HEADS[i]) for i,s in enumerate(STAGES)],
 hold_ms=HOLD,reveal_durations_ms=[s[6]*DT for s in STAGES],duration_ms=clock,loop_behavior='Hold modern, then direct reset to opening; no loop crossfade',
 geometry_behavior='Binary target-cell reveals only; never morph or connect disconnected components',ming_filled=False,
 modern_reveal='Constrained weighted 8-neighbour geodesic order from intersecting 1932 positive evidence; no diagonal corner cutting; independent components seeded within themselves; schematic only',
 modern_components=nmodern,republic_components=nrep,timeline_segments=[dict(years=[317,1932],x=[80,1100]),dict(years=[1932,2020],x=[1240,1510],magnification=4.86)],
 inputs=inputs,gif_sha256=sha(gif),preview_sha256=sha(preview),hold_rgb_sha256=[rgbsha(a) for a in expected],label_rgb_sha256=labelhash,
 safe_water_rgb_sha256=rgbsha(expected[0][safe_water]),safe_water_mask_shape=[W,H],timeline=timeline)
(O/'animation_report.json').write_text(json.dumps(report,indent=2),encoding='utf8')
print(json.dumps(dict(gif=str(gif),duration_ms=clock,components=nmodern,inputs_unchanged=True),indent=2))
if __name__=='__main__':
 import subprocess,sys
 subprocess.run([sys.executable,str(R/'verify_animation.py')],check=True)
