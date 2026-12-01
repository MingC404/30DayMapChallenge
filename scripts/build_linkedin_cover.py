"""Compose owner-approved gallery pixels into a 4 x 6 LinkedIn cover."""
from pathlib import Path
from html.parser import HTMLParser
import json, hashlib
import sys
from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT=Path(__file__).resolve().parent.parent
WORK=ROOT/'.work/linkedin-cover'; WORK.mkdir(parents=True,exist_ok=True)
OUT=ROOT/'outputs/linkedin'; OUT.mkdir(parents=True,exist_ok=True)

class Gallery(HTMLParser):
    def __init__(self):super().__init__();self.cards=[];self.card=None
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=='article':self.card={'day':a['id'].removeprefix('day-'),'images':[],'links':[],'interactive':False}
        if self.card is not None:
            if tag=='img':self.card['images'].append(a['src'])
            if tag=='a':
                self.card['links'].append(a.get('href',''))
                if 'interactive' in a.get('aria-label','').lower():self.card['interactive']=True
    def handle_endtag(self,tag):
        if tag=='article' and self.card is not None:self.cards.append(self.card);self.card=None

g=Gallery();g.feed((ROOT/'docs/index.html').read_text(encoding='utf-8'))
cards=[c for c in g.cards if c['images']]
assert len(cards)==27, len(cards)
FONT='C:/Windows/Fonts/segoeui.ttf'

def choose(c):
    # Interactive work always uses its published static preview.
    pngs=[p for p in c['links'] if p.lower().endswith('.png') and not p.startswith('http')]
    if c['interactive'] and pngs:return pngs[0],None
    return c['images'][0],None

def load(p,frame=None):
    with Image.open(ROOT/'docs'/p) as im:
        if im.format=='GIF':
            durations=[]
            for i in range(im.n_frames):im.seek(i);durations.append(im.info.get('duration',100))
            if frame is None:
                holds=[i for i,d in enumerate(durations) if d>=max(300,max(durations)*.8)]
                frame=holds[-1] if holds else im.n_frames-1
            im.seek(frame);return im.convert('RGB'),frame,durations[frame]
        return im.convert('RGB'),None,None

def contact():
    sheet=Image.new('RGB',(1500,6*300),'#eeeeee');d=ImageDraw.Draw(sheet)
    inventory=[]
    for i,c in enumerate(cards):
        p,f=choose(c);im,f,hold=load(p,f)
        im.save(WORK/f"day-{c['day']}-source.png")
        x=(i%5)*300;y=(i//5)*300
        thumb=ImageOps.contain(im,(288,260));sheet.paste(thumb,(x+(300-thumb.width)//2,y+25+(265-thumb.height)//2))
        d.text((x+8,y+5),f"D{c['day']} {im.size} f={f}",font=ImageFont.truetype(FONT,15),fill='black')
        inventory.append(dict(c,source=p,frame=f,hold_ms=hold,size=im.size))
    sheet.save(WORK/'all-27-contact.png')
    (WORK/'inventory.json').write_text(json.dumps(inventory,indent=2),encoding='utf8')

# (left, top, square side), chosen from the actual published pixels.
CROPS={
 '01':(80,130,720),'02':(1010,220,980),'03':(870,140,290),
 '04':(170,220,800),'05':(950,300,540),'06':(460,85,650),
 '08':(65,215,620),'09':(145,225,650),'10':(1500,500,2300),
 '11':(290,160,600),'12':(180,125,800),'14':(150,155,400),
 '15':(590,380,1600),'16':(80,300,850),'17':(800,550,1450),
 '19':(460,225,800),'20':(150,650,1600),'21':(650,345,490),
 '22':(340,30,730),'23':(200,210,900),'24':(100,320,780),
 '25':(420,175,900),'26':(550,460,500),'27':(0,280,900),
 '28':(115,160,850),'29':(260,290,1120),'30':(490,580,650),
}
OMITTED={
 '10':'Sparse heritage points and fine labels lose geographic legibility in a small square.',
 '16':'Thin disruption routes and large annotation areas are less legible; Day 24 retains a clearer network.',
 '17':'Dark navigation-light points and subtle coastlines are difficult to distinguish at phone tile size without changing the original colors.',
}

def compose():
    inventory=json.loads((WORK/'inventory.json').read_text())
    # Taiwan elevation is the first stable full landscape, before the population view.
    c=next(c for c in inventory if c['day']=='25')
    im,f,hold=load(c['source'],0);im.save(WORK/'day-25-source.png')
    c.update(frame=f,hold_ms=hold)
    # Preview every proposed crop before exclusion, at roughly phone tile scale.
    audit=Image.new('RGB',(5*180,6*205),'white');ad=ImageDraw.Draw(audit)
    selected=[];audit_records=[]
    for i,c in enumerate(inventory):
        day=c['day'];im=Image.open(WORK/f'day-{day}-source.png').convert('RGB')
        x,y,s=CROPS[day];box=(x,y,x+s,y+s)
        assert x>=0 and y>=0 and x+s<=im.width and y+s<=im.height,(day,box,im.size)
        crop=im.crop(box);thumb=crop.resize((176,176),Image.Resampling.LANCZOS)
        xx=(i%5)*180;yy=(i//5)*205;audit.paste(thumb,(xx,yy+24))
        ad.text((xx+4,yy+3),'D'+day+(' — omit' if day in OMITTED else ''),font=ImageFont.truetype(FONT,14),fill='black')
        record=dict(day=day,source='docs/'+c['source'],source_sha256=hashlib.sha256((ROOT/'docs'/c['source']).read_bytes()).hexdigest(),frame=c['frame'],hold_ms=c['hold_ms'],crop_box=box,omitted_reason=OMITTED.get(day))
        audit_records.append(record)
        if day not in OMITTED:selected.append((record,crop))
    audit.save(WORK/'all-27-square-review.png')
    assert len(selected)==24 and selected[-2][0]['day']=='29' and selected[-1][0]['day']=='30'
    canvas=Image.new('RGB',(2400,3660),'white');d=ImageDraw.Draw(canvas)
    title='30DayMapChallenge 2026 · Ming Cao'
    d.text((28,27),title,font=ImageFont.truetype(FONT,48),fill='#303a3a')
    label_font=ImageFont.truetype(FONT,30)
    for i,(record,crop) in enumerate(selected):
        tile=crop.resize((580,580),Image.Resampling.LANCZOS)
        xx=28+(i%4)*588;yy=112+(i//4)*588
        canvas.paste(tile,(xx,yy))
        patch=tile.crop((10,525,105,575)).resize((1,1));r,g,b=patch.getpixel((0,0))
        dark=.2126*r+.7152*g+.0722*b<120
        d.text((xx+14,yy+538),'D'+record['day'],font=label_font,fill='white' if dark else '#1d2929',stroke_width=1,stroke_fill='#152020' if dark else 'white')
        record.update(row=i//4+1,column=i%4+1)
    final=OUT/'30daymapchallenge_2026_ming_cao.png'
    from PIL import ImageCms
    profile=ImageCms.ImageCmsProfile(ImageCms.createProfile('sRGB')).tobytes()
    canvas.save(final,dpi=(300,300),icc_profile=profile,optimize=True)
    for w in [390,480]:canvas.resize((w,round(canvas.height*w/canvas.width)),Image.Resampling.LANCZOS).save(WORK/f'phone-{w}.png')
    report=dict(output=final.relative_to(ROOT).as_posix(),size=canvas.size,title=title,grid=[4,6],square_pixels=580,gutter_pixels=8,margin_pixels=28,selected_days=[r['day'] for r,_ in selected],omitted=OMITTED,artwork=audit_records,color_adjustments=False,gallery_modified=False)
    (OUT/'cover_manifest.json').write_text(json.dumps(report,indent=2),encoding='utf8')
    print(json.dumps(dict(output=str(final),size=canvas.size,selected_days=report['selected_days'],omitted=OMITTED),indent=2))

if __name__=='__main__':
    if '--compose' in sys.argv:
        if not (WORK/'inventory.json').exists():contact()
        compose()
    else:contact()
