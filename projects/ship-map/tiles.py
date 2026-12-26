import math,io,os,urllib.request,concurrent.futures as cf,numpy as np,time
from PIL import Image
U="https://gibs.earthdata.nasa.gov/wmts/epsg3857/best/BlueMarble_ShadedRelief_Bathymetry/default/GoogleMapsCompatible_Level8/{}/{}/{}.jpeg"
os.makedirs("t",exist_ok=True)
def tx(lon,z):return (lon+180)/360*2**z
def ty(lat,z):
    r=math.radians(lat);return (1-math.asinh(math.tan(r))/math.pi)/2*2**z
def get(a):
    z,x,y=a;f=f"t/{z}_{x}_{y}.jpg"
    if os.path.exists(f):return 
    for i in range(4):
        try:
            d=urllib.request.urlopen(U.format(z,y,x),timeout=20).read();Image.open(io.BytesIO(d)).load();open(f,"wb").write(d);return
        except Exception as e: err=e;time.sleep(1+i)
    return (a,str(err))
R={"world":(5,0,0,31,31)}
for n,z,a,b,c,d in [("eu7",7,-8,32,25,58),("as7",7,68,158,5,58),("it8",8,3,21,34,49),("jk8",8,119,147,28,45)]:
    R[n]=(z,int(tx(a,z)),int(ty(d,z)),int(tx(b,z)),int(ty(c,z)))
jobs=[(z,x,y) for z,a,b,c,d in R.values() for x in range(a,c+1) for y in range(b,d+1)]
print(len(jobs));
with cf.ThreadPoolExecutor(16) as p: bad=[r for r in p.map(get,jobs) if r]
print("bad",len(bad),bad[:3])
import json;meta={}
for n,(z,a,b,c,d) in R.items():
    im=Image.new("RGB",((c-a+1)*256,(d-b+1)*256))
    for x in range(a,c+1):
        for y in range(b,d+1): im.paste(Image.open(f"t/{z}_{x}_{y}.jpg"),((x-a)*256,(y-b)*256))
    np.save(n+".npy",np.asarray(im)[:,:,::-1]);meta[n]=dict(x0=a/2**z,y0=b/2**z,ppw=256*2**z);print(n,im.size)
json.dump(meta,open("map.json","w"))
