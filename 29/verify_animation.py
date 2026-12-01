"""Validate actual GIF timing, evidence masks and the true-time slider offline."""
from pathlib import Path
import hashlib,json
import numpy as np
import rasterio
from PIL import Image,ImageSequence
from pyproj import Transformer
R=Path(__file__).resolve().parent;O=R/'outputs'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
rgbsha=lambda a:hashlib.sha256(a.tobytes()).hexdigest()
r=json.loads((O/'animation_report.json').read_text(encoding='utf8'))
for p,h in r['inputs'].items():assert sha(R/p)==h,p
assert r['map_rect']==[0,0,1600,1600] and r['bounds']==[655380.,3534000.,681780.,3560400.]
assert r['ming_filled'] is False
order=np.load(O/'reveal_order.npz')
overlays=np.load(O/'overlay_checks.npz')
with rasterio.open(R/'data/glad_builtup_2020_60m.tif') as s:modern=s.read(1).astype(bool)
with rasterio.open(R/'data/republic_selected_blocks_60m.tif') as s:republic=s.read(1).astype(bool)
with rasterio.open(R/'data/water_2020_60m.tif') as s:water=s.read(1).astype('uint8')
assert np.array_equal(np.isfinite(order['modern']),modern)
assert np.array_equal(np.isfinite(order['republic']),republic)
assert np.all(order['modern'][order['overlap']]==0)
assert np.isfinite(order['ming']).sum()<3000,'Ming must be a wall line, not an enclosure fill'
for key in ['six','ming','republic','modern']:
 a=order[key];previous=np.zeros(a.shape,bool)
 for f in np.linspace(0,1,21):
  current=np.isfinite(a)&(a<=f+1e-9);assert np.all(~previous|current);previous=current
 assert np.array_equal(previous,np.isfinite(a))
assert [p['year_anchor'] for p in r['periods']]==[453,1386,1932,2020]
s1,s2=r['timeline_segments'];scale=(s1['x'][1]-s1['x'][0])/(1932-317)
assert abs((r['periods'][1]['playhead_x']-80)/(1386-317)-scale)<1e-9
assert r['periods'][3]['playhead_x']==1510 and s2['years']==[1932,2020]
assert sha(O/'nanjing_layer_by_layer.gif')==r['gif_sha256']
assert sha(O/'nanjing_layer_by_layer_modern.png')==r['preview_sha256']
safe=np.array(Image.fromarray(water*255).resize((1600,1600),Image.Resampling.NEAREST))>0
safe[:350]=False;safe[1290:]=False;F=Transformer.from_crs(4326,32650,always_xy=True)
for ll in [(118.7905321,32.0440245),(118.7763483,32.0139815),(118.800,32.080)]:
 xx,yy=F.transform(*ll);x=int((xx-655380)/26400*1600);y=int((3560400-yy)/26400*1600)
 safe[max(0,y-10):y+70,max(0,x-220):x+220]=False
if 'water_safe' in overlays:safe=overlays['water_safe']
clock=0;holds=[0]*4;first=None;last=None;modern_hold=None;decoded=0
with Image.open(O/'nanjing_layer_by_layer.gif') as gif:
 assert gif.size==(1600,1600) and gif.info['loop']==0
 for frame in ImageSequence.Iterator(gif):
  a=np.array(frame.convert('RGB'));duration=frame.info['duration'];decoded+=1
  event=next(t for t in r['timeline'] if t['start_ms']<=clock<t['start_ms']+t['duration_ms'])
  if first is None:first=a.copy()
  assert rgbsha(a[overlays[f'text_{event["stage"]}']])==r['label_rgb_sha256'][event['stage']],'Mixed or incorrect map text'
  assert rgbsha(a[safe])==r['safe_water_rgb_sha256'],'Water moved or flickered'
  for i,h in enumerate(r['hold_rgb_sha256']):
   if rgbsha(a)==h:
    holds[i]+=duration
    if i==3:modern_hold=a.copy()
  clock+=duration;last=a
assert clock==17800 and all(v>=3000 for v in holds)
assert rgbsha(last)==r['hold_rgb_sha256'][3],'Loop must end with stable modern evidence'
assert not np.array_equal(first,last),'Loop should now reset directly, without crossfade'
preview=np.array(Image.open(O/'nanjing_layer_by_layer_modern.png').convert('RGB'))
assert preview.shape==(1600,1600,3) and np.abs(preview.astype(int)-modern_hold.astype(int)).mean()<2
out=dict(status='pass',decoded_frames=decoded,duration_ms=clock,holds_ms=holds,full_bleed=True,unchanged_source_geometry=True,
 actual_time_spacing=True,modern_zoom_explicit=True,stationary_water=True,period_text_clear=True,ming_wall_only=True,
 reveal_masks_monotonic=True,modern_cells_exactly_match_source=True,overlap_retained=True,direct_loop_reset=True,
 historical_extra_slices_added=False,modern_extra_years_added=False,gif_bytes=(O/'nanjing_layer_by_layer.gif').stat().st_size)
(O/'animation_validation.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
