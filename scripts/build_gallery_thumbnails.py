"""Unmodified-color static square crops for every publicly illustrated gallery work."""
from pathlib import Path
from html.parser import HTMLParser
import json,hashlib
from PIL import Image,ImageCms

ROOT=Path(__file__).resolve().parent.parent
class Titles(HTMLParser):
    def __init__(self):super().__init__();self.day=None;self.in_title=False;self.titles={};self.text=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=='article':self.day=a.get('id','').removeprefix('day-')
        if tag=='h2' and self.day:self.in_title=True;self.text=[]
    def handle_data(self,data):
        if self.in_title:self.text.append(data)
    def handle_endtag(self,tag):
        if tag=='h2' and self.in_title:self.titles[self.day]=''.join(self.text);self.in_title=False
        if tag=='article':self.day=None

titles=Titles();titles.feed((ROOT/'docs/index.html').read_text(encoding='utf8'))
records=json.loads((ROOT/'outputs/linkedin/cover_manifest.json').read_text())['artwork']
OUT=ROOT/'docs/assets/thumbnails';OUT.mkdir(parents=True,exist_ok=True)
profile=ImageCms.ImageCmsProfile(ImageCms.createProfile('sRGB')).tobytes()
result=[]
for record in records:
    day=record['day'];source=ROOT/record['source']
    assert hashlib.sha256(source.read_bytes()).hexdigest()==record['source_sha256']
    with Image.open(source) as im:
        if record['frame'] is not None:im.seek(record['frame'])
        crop=im.convert('RGB').crop(record['crop_box']).resize((420,420),Image.Resampling.LANCZOS)
    target=OUT/f'day-{day}.webp'
    crop.save(target,format='WEBP',quality=85,method=6,icc_profile=profile)
    result.append(dict(day=day,title=titles.titles[day],path=target.relative_to(ROOT/'docs').as_posix(),width=420,height=420,bytes=target.stat().st_size,source=record['source'],source_sha256=record['source_sha256'],frame=record['frame'],crop_box=record['crop_box']))
assert len(result)==27 and len({r['day'] for r in result})==27
(OUT/'index.json').write_text(json.dumps(dict(thumbnails=result,original_colors=True,animated=False),indent=2)+'\n',encoding='utf8')
print(f"Generated {len(result)} original-color static thumbnails: {sum(r['bytes'] for r in result):,} bytes total.")
