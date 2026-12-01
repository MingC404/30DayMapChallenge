"""6 x 4 cover from original unlabelled crops, with per-artwork color adjustments."""
from pathlib import Path
import json,hashlib
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageCms

ROOT=Path(__file__).resolve().parent.parent
OUT=ROOT/'outputs/linkedin';WORK=ROOT/'.work/linkedin-landscape';WORK.mkdir(parents=True,exist_ok=True)
manifest=json.loads((ROOT/'scripts/gallery_crop_sources.json').read_text())
records={r['day']:r for r in manifest['artwork']};days=manifest['selected_days']
assert len(days)==24 and days==sorted(days)
paper=(247,243,235)
canvas=Image.new('RGB',(1500,1050),paper)
draw=ImageDraw.Draw(canvas)
draw.text((12,19),'30DayMapChallenge 2026 · Ming Cao',font=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',26),fill='#293c39')

def adjust(im,day):
    rgb=np.asarray(im,dtype=np.float32)
    lum=rgb@np.array([.2126,.7152,.0722]);out=rgb.copy()
    if day in ['04','12']:
        # Keep ink-blue rather than neutralizing or lifting to pale gray-blue.
        t=np.clip((lum-8)/210,0,1)**.82
        base=np.array([36,65,83],dtype=np.float32)
        out=base+(np.array([242,241,229])-base)*t[...,None]+(rgb-lum[...,None])*.56
    elif day in ['20','29']:
        # Only soften deep forest/olive pixels; retain pale water and paper exactly.
        weight=np.clip((140-lum)/100,0,1)[...,None]
        out=rgb+weight*np.array([10,13,9],dtype=np.float32)
    elif day in ['08','23','28']:
        saturation=(rgb.max(axis=2)-rgb.min(axis=2))/np.maximum(rgb.max(axis=2),1)
        weight=np.clip((saturation-.40)/.45,0,1)[...,None]*.17
        out=rgb*(1-weight)+lum[...,None]*weight
    elif day in ['14','21','30']:
        weight=np.clip((lum-190)/65,0,1)[...,None]
        out=rgb-weight*np.array([0,2,6],dtype=np.float32)
    elif day in ['01','11','25']:
        # Expand the faint ink's contrast against its own paper, without darkening paper.
        background=np.percentile(rgb.reshape(-1,3),94,axis=0)
        factor={'01':1.24,'11':1.35,'25':1.32}[day]
        out=background+(rgb-background)*factor
    return Image.fromarray(np.uint8(np.clip(np.rint(out),0,255)))

for i,day in enumerate(days):
    record=records[day];source=ROOT/record['source']
    assert hashlib.sha256(source.read_bytes()).hexdigest()==record['source_sha256']
    with Image.open(source) as im:
        if record['frame'] is not None:im.seek(record['frame'])
        crop=im.convert('RGB').crop(record['crop_box'])
    tile=adjust(crop,day).resize((243,243),Image.Resampling.LANCZOS)
    # 6 equal square columns, 4 rows, 4 px warm-white gutters.
    canvas.paste(tile,(11+(i%6)*247,66+(i//6)*247))

target=OUT/'30daymapchallenge_2026_ming_cao_landscape.png'
canvas.save(target,optimize=True,icc_profile=ImageCms.ImageCmsProfile(ImageCms.createProfile('sRGB')).tobytes(),dpi=(144,144))
canvas.resize((450,315),Image.Resampling.LANCZOS).save(WORK/'phone-450.png')
with Image.open(target) as im:assert im.size==(1500,1050) and im.mode=='RGB'
assert target.stat().st_size<5_000_000
print(str(target),target.stat().st_size)
