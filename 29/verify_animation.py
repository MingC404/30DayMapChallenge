"""Decode the actual GIF and check timing, loop seam and stationary furniture."""
from pathlib import Path
import json,hashlib
import numpy as np
from PIL import Image,ImageSequence
import rasterio

R=Path(__file__).resolve().parent;O=R/'outputs';WORK=R/'.work/animation'
report=json.loads((O/'animation_report.json').read_text(encoding='utf8'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
for p,h in report['inputs'].items():assert sha(R/p)==h,p
gif=O/'nanjing_layer_by_layer.gif';png=O/'nanjing_layer_by_layer_modern.png'
assert sha(gif)==report['gif_sha256'] and sha(png)==report['preview_sha256']
assert report['bounds']==[655380.,3534000.,681780.,3560400.]
assert [s['date'] for s in report['periods']]==['317–589 · Eastern Jin & Southern Dynasties','c.1386 · Jingcheng / capital city wall','1932 revision · 1927 War Office base map','2020 · GLAD v2 built-up land']
rgb_sha=lambda a:hashlib.sha256(a.tobytes()).hexdigest()
with rasterio.open(R/'data/water_2020_60m.tif') as src:
 assert src.crs.to_epsg()==32650 and src.shape==(440,440)
 water=np.array(Image.fromarray(src.read(1)*255).resize((1440,1440),Image.Resampling.NEAREST))>0
with Image.open(png) as preview:
 assert preview.size==(1600,2020)
 modern=np.array(preview.convert('RGB'))
durations=[];held=[0]*4;label_ok=True;fixed_ok=True;water_ok=True;pure_base=False;time=0;last=None;first=None;modern_hold=None
with Image.open(gif) as anim:
 assert anim.info['loop']==0 and anim.size==(1600,2020)
 for frame in ImageSequence.Iterator(anim):
  a=np.array(frame.convert('RGB'));ms=frame.info['duration'];durations.append(ms)
  if first is None:first=a.copy()
  # Pixel equality across actual decoded frames, not just a metadata promise.
  fixed_ok &= np.array_equal(a[:202],first[:202]) and np.array_equal(a[1863:],first[1863:])
  fixed_ok &= np.array_equal(a[1747:1810,105:409],first[1747:1810,105:409])
  fixed_ok &= np.array_equal(a[399:480,1457:1494],first[399:480,1457:1494])
  water_ok &= np.array_equal(a[390:1830,80:1520][water],first[390:1830,80:1520][water])
  timeline=next(v for v in report['timeline'] if v['start_ms']<=time<v['start_ms']+v['duration_ms'])
  label=timeline['label_stage']
  label_ok &= rgb_sha(a[218:385])==report['label_rgb_sha256'][label]
  for i,h in enumerate(report['hold_rgb_sha256']):
   if rgb_sha(a)==h:
    held[i]+=ms
    if i==3:modern_hold=a.copy()
  pure_base |= rgb_sha(a[390:1830,80:1520])==report['base_map_rgb_sha256']
  time+=ms;last=a
assert fixed_ok and water_ok and label_ok,dict(fixed=bool(fixed_ok),water=bool(water_ok),labels=bool(label_ok))
assert all(v>=2000 for v in held),held
assert pure_base,'Loop must actually pass through the unmodified common base'
assert time==10800 and all(ms%10==0 for ms in durations)
assert np.array_equal(first,last),'Final frame must meet opening frame without a jump'
assert modern_hold is not None and np.abs(modern.astype(int)-modern_hold.astype(int)).mean()<2
result=dict(status='pass',decoded_frames=len(durations),total_duration_ms=time,full_opacity_hold_ms=held,transition_ms=700,
 stationary_title_footer_scale=True,stationary_water=True,single_clear_period_label=True,loop_seam_pixel_identical=True,loop_contains_pure_common_base=True,
 inputs_unchanged=True,modern_preview_matches_quantized_hold=True,dates_verified=True,gif_bytes=gif.stat().st_size)
(O/'animation_validation.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
