from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import requests,concurrent.futures
R=Path(__file__).resolve().parent;D=R/'data/sources'
def get(item):
 n,u=item
 try:
  r=requests.get(u,timeout=30);r.raise_for_status();(D/n).write_bytes(r.content);print(n,len(r.content),flush=True)
 except Exception as e:print(n,str(e),flush=True)
if __name__=='__main__':
 urls=[('zhang_2009_republication.html','https://www.thepaper.cn/newsDetail_forward_31120700'),('ming_citywall_official.html','https://wlj.nanjing.gov.cn/ztzl/mcq/njmcq/'),('ming_yuan.pdf','https://img.dpm.org.cn/Uploads/pdf/2203/T00044_00.pdf'),('nanjing_catalogue.html','https://gis.sinica.edu.tw/nanjing/'),('glad_official.html','https://www.glad.geog.umd.edu/dataset/GLCLUC2020')]
 with concurrent.futures.ThreadPoolExecutor(5) as p:list(p.map(get,urls))
 im=Image.open(D/'nanking_1932_mosaic.jpg').convert('RGB');d=ImageDraw.Draw(im)
 for x in range(0,im.width,100):d.line((x,0,x,im.height),fill='#c85b57');d.text((x+2,240),str(x),fill='red',font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',20))
 for y in range(300,im.height,100):d.line((0,y,im.width,y),fill='#c85b57');d.text((170,y+2),str(y),fill='red',font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',20))
 (R/'.work').mkdir(exist_ok=True);im.save(R/'.work/trace_grid.jpg')
