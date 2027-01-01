import os;os.environ["U2NET_HOME"]="u2"
from rembg import remove,new_session
from PIL import Image,ImageDraw,ImageFilter,ImageEnhance
import numpy as np,json
W,H=576,1024;S=new_session("isnet-general-use")
def cut(i): return remove(Image.open(f"ref/{i}.jpg").convert("RGB"),session=S,post_process_mask=True)
def room(y=.62,dark=1,warm=1):
    im=Image.new("RGB",(W,H),(236,228,214));d=ImageDraw.Draw(im);yy=int(H*y)
    d.rectangle((0,yy,W,yy+50),fill=(112,40,28));d.rectangle((0,yy+50,W,H),fill=(122,112,52))
    for k in range(9): d.line((k*80-60,H,k*80+90,yy+55),fill=(96,88,38),width=7)
    im=im.filter(ImageFilter.GaussianBlur(5)); return ImageEnhance.Brightness(im).enhance(dark)
def put(bg,c,w,cx,cy,rot=0,flip=False):
    b=c.getbbox();c=c.crop(b)
    if flip:c=c.transpose(Image.FLIP_LEFT_RIGHT)
    c=c.resize((w,int(c.height*w/c.width)),Image.LANCZOS)
    if rot:c=c.rotate(rot,expand=True,resample=Image.BICUBIC)
    bg=bg.copy();bg.paste(c,(int(cx-c.width/2),int(cy-c.height/2)),c);return bg
def harness(im,pts):
    d=ImageDraw.Draw(im);d.line(pts,fill=(222,80,120),width=16,joint="curve");d.line(pts,fill=(250,215,225),width=4);return im
put(room(.7),cut(29286051),700,300,700).save("c_up.png")
put(room(.8),cut(29235334),900,270,690).save("c_shock.png")
im=put(room(.66,.8),cut(29235336),600,288,740);im.save("c_scared.png")
# leap: recolour ginger to calico, golden burst behind
c=cut(39211992);a=np.array(c).astype(float);h=c.height
Y,X=np.mgrid[:a.shape[0],:a.shape[1]];bb=c.getbbox();u=(X-bb[0])/(bb[2]-bb[0]);v=(Y-bb[1])/(bb[3]-bb[1])
g=a[...,:3].mean(-1,keepdims=True);r=a[...,:3].copy()
def blend(m,t):
    global r
    m=np.clip(m,0,1)[...,None];r=r*(1-m)+t*m
blend(1.2*np.exp(-((u-.55)**2/.05+(v-.45)**2/.03)),np.clip(g*1.6+70,0,250))
blend(np.exp(-((u-.8)**2/.03+(v-.52)**2/.02)),g*.45);blend(np.exp(-((u-.35)**2/.03+(v-.72)**2/.01)),g*.45)
c=Image.fromarray(np.dstack([r,a[...,3]]).clip(0,255).astype("uint8"),"RGBA")
yy,xx=np.mgrid[:H,:W];ang=np.arctan2(yy-430,xx-288);rad=np.hypot(yy-430,xx-288)
ray=(np.sin(ang*14)>.2)*.25+.75;f=np.clip(1-rad/900,0,1)
bgA=np.dstack([255*np.clip(f*ray+.25,0,1),205*np.clip(f*ray+.1,0,1),110*np.clip(f*ray,0,1)]).astype("uint8")
put(Image.fromarray(bgA),c,430,288,520).save("c_leap.png")
# eye
e=Image.open("ref/33825917.jpg").convert("RGB");s=H/e.height;e=e.resize((int(e.width*s),H));x=max(0,min(e.width-W,int(e.width*.57-W/2)));e=e.crop((x,0,x+W,H));
n=np.array(e).astype(float);g=n.mean(-1);yy,xx=np.mgrid[:H,:W];m=np.clip(1.25-((xx-275)/190)**2-((yy-430)/150)**2,0,1);m=(m>.25).astype(float)
am=np.dstack([g*1.55+25,g*1.0,g*.25]);fu=np.dstack([g*.85,g*.55,g*.35]);n=am*m[...,None]+fu*(1-m[...,None]);e=Image.fromarray(n.clip(0,255).astype("uint8"));e.save("c_eye.png");print(e.size)
K="small calico tabby kitten, orange and dark brown patches, white muzzle and chest, amber eyes, "
j=[["k_up",K+"looking up, determined, white wall, olive blanket"],["k_shock","close-up, "+K+"shocked wide eyes, tiny pupils, white wall"],["k_scared",K+"scared, looking up, dark shadow, white wall, olive blanket"],["k_leap",K+"leaping in mid-air, paws raised high, mouth open battle cry, golden light rays"],["k_eye","extreme close-up of one amber orange cat eye, dark brown and orange fur"]]
json.dump([[n,"c_"+n[2:]+".png",0,0,p,.62,.7,7] for n,p in j],open("j4.json","w"))
