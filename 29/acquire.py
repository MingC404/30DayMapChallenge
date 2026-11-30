"""Fetch source windows only. Run from the repository with a geo Python environment."""
from pathlib import Path
import concurrent.futures, math, json, hashlib, zipfile, xml.etree.ElementTree as ET
import requests, numpy as np, rasterio
from rasterio.windows import from_bounds
from PIL import Image
R=Path(__file__).resolve().parent; D=R/'data/sources'; D.mkdir(parents=True,exist_ok=True)
CACHE=R/'.work/tiles';CACHE.mkdir(parents=True,exist_ok=True)
URL='https://storage.googleapis.com/earthenginepartners-hansen/GLCLU2000-2020/v2/2020/40N_110E.tif'

def modern():
    # Range requests retain the original native pixels and affine.
    with rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',CPL_VSIL_CURL_ALLOWED_EXTENSIONS='.tif',GDAL_HTTP_TIMEOUT='60'):
        with rasterio.open(URL) as src:
            win=from_bounds(118.56,31.86,119.03,32.26,src.transform).round_offsets().round_lengths()
            a=src.read(1,window=win); profile=src.profile.copy()
            profile.update(width=a.shape[1],height=a.shape[0],transform=src.window_transform(win),compress='deflate')
            with rasterio.open(D/'glad_2020_native.tif','w',**profile) as out:out.write(a,1)
            print('GLAD',a.shape,np.unique(a,return_counts=True),flush=True)

def historical():
    z=14; n=2**z
    def tile(lon,lat):return ((lon+180)/360*n,(1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*n)
    x0,y0=map(math.floor,tile(118.68,32.14));x1,y1=map(math.floor,tile(118.89,31.99))
    im=Image.new('RGB',((x1-x0+1)*256,(y1-y0+1)*256),'white')
    def one(p):
        x,y=p; path=CACHE/f'1932_{z}_{x}_{y}.png'
        url=f'https://gis.sinica.edu.tw/nanjing/file-exists.php?img=Nanking_25K_1932-png-{z}-{x}-{y}'
        if not path.exists():
            r=requests.get(url,timeout=50);r.raise_for_status();path.write_bytes(r.content)
        a=Image.open(path).convert('RGB');return x,y,a
    for x,y,a in concurrent.futures.ThreadPoolExecutor(6).map(one,[(x,y) for x in range(x0,x1+1) for y in range(y0,y1+1)]):im.paste(a,((x-x0)*256,(y-y0)*256))
    im.save(D/'nanking_1932_mosaic.jpg',quality=95)
    (D/'mosaic_grid.json').write_text(json.dumps(dict(z=z,x0=x0,y0=y0,width=im.width,height=im.height)))
    print('historical',im.size,flush=True)

if __name__=='__main__':
    with concurrent.futures.ThreadPoolExecutor(2) as pool:
        fs=[pool.submit(modern),pool.submit(historical)]
        for f in fs:f.result()
