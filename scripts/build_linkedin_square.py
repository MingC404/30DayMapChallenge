"""Reuse the approved 24 unlabelled crops in original color, 1080 px export."""
from pathlib import Path
import json,hashlib
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageCms

ROOT=Path(__file__).resolve().parent.parent
OUT=ROOT/'outputs/linkedin';WORK=ROOT/'.work/linkedin-square';WORK.mkdir(exist_ok=True,parents=True)
previous=json.loads((OUT/'cover_manifest.json').read_text())
records={r['day']:r for r in previous['artwork']}
days=previous['selected_days'];assert len(days)==24 and days[-2:]==['29','30']
paper=(247,243,235)
canvas=Image.new('RGB',(1080,1080),paper)
font=lambda size,bold=False:ImageFont.truetype('C:/Windows/Fonts/'+('seguisb.ttf' if bold else 'segoeui.ttf'),size)
cell,gap,margin=212,3,4
title=Image.new('RGB',(cell,cell),paper);d=ImageDraw.Draw(title)
d.text((16,34),'30DayMapChallenge',font=font(17,True),fill='#293c39')
d.text((14,58),'2026',font=font(40),fill='#293c39')
d.text((16,139),'Ming Cao',font=font(23),fill='#293c39')
canvas.paste(title,(margin,margin))
audit=[]
def grade(crop,day):
    """Retain original colors; only a minimal shadow lift for the wind field."""
    if day=='12':
        rgb=np.asarray(crop,dtype=np.float32)
        lum=rgb@np.array([.2126,.7152,.0722])
        out=rgb+2*np.clip(1-lum/65,0,1)[...,None]
        return Image.fromarray(np.uint8(np.clip(np.rint(out),0,255))),'deep blue retained; at most 2/255 shadow lift'
    return crop,'original color and contrast; no grading'

for i,day in enumerate(days,1):
    record=records[day];source=ROOT/record['source']
    assert hashlib.sha256(source.read_bytes()).hexdigest()==record['source_sha256']
    with Image.open(source) as im:
        if record['frame'] is not None:im.seek(record['frame'])
        crop=im.convert('RGB').crop(record['crop_box'])
    crop,adjustment=grade(crop,day)
    tile=crop.resize((cell,cell),Image.Resampling.LANCZOS)
    x=margin+(i%5)*(cell+gap);y=margin+(i//5)*(cell+gap)
    canvas.paste(tile,(x,y))
    audit.append(dict(day=day,source=record['source'],source_sha256=record['source_sha256'],frame=record['frame'],crop_box=record['crop_box'],adjustment=adjustment,row=i//5+1,column=i%5+1))
target=OUT/'30daymapchallenge_2026_ming_cao_square_v3.png'
profile=ImageCms.ImageCmsProfile(ImageCms.createProfile('sRGB')).tobytes()
canvas.save(target,optimize=True,icc_profile=profile,dpi=(144,144))
for width in [390,480]:canvas.resize((width,width),Image.Resampling.LANCZOS).save(WORK/f'phone-{width}.png')
assert target.stat().st_size<5_000_000
with Image.open(target) as im:assert im.size==(1080,1080) and im.mode=='RGB'
report=dict(output=target.relative_to(ROOT).as_posix(),size=[1080,1080],bytes=target.stat().st_size,grid=[5,5],title_cell=[1,1],cell_pixels=cell,gutter_pixels=gap,selected_days=days,day_labels=False,label_backgrounds=False,rebuilt_from_unlabelled_source_crops=True,source_crops_and_frames_unchanged=True,source_artwork_unchanged=True,artwork=audit)
(OUT/'square_cover_v3_manifest.json').write_text(json.dumps(report,indent=2),encoding='utf8')
print(json.dumps({k:v for k,v in report.items() if k!='artwork'},indent=2))
