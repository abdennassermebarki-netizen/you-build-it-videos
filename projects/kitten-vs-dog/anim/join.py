import cv2,numpy as np,subprocess,sys
from PIL import Image,ImageDraw,ImageFont
import importlib.util
W,H=1080,1920;G="/tmp/claude-0/s/750820633923/scratchpad/"
def R(f,x):return cv2.resize(cv2.imread(f"src/{int(f):03d}.png")[:,int(x):int(x)+608],(W,H),interpolation=cv2.INTER_LANCZOS4)
ez=lambda x:(lambda v:v*v*(3-2*v))(min(1,max(0,x)))
F=ImageFont.truetype("/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",52)
p=subprocess.Popen(f"ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r 24 -i - -i mixn.wav -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p -c:a aac -b:a 192k -shortest -movflags +faststart film.mp4".split(),stdin=subprocess.PIPE)
for i in range(698):
    t=i/24
    if t<1.8:a=R(round(48+t/1.8*53),round(430+ez(t/1.8)*520))
    elif t<27.4:
        a=cv2.imread(f"{G}fr/{i:04d}.jpg");k=ez((t-1.8)/.32)
        if k<1:a=cv2.addWeighted(R(101,950),1-k,a,k,0)
    else:
        a=R(min(228,210+int((t-27.4)*30/2.6)),500)
        if t<27.8:
            m=Image.fromarray(a[...,::-1]);ImageDraw.Draw(m).text((W/2,H*.885),"He fled. I win.",font=F,fill="white",stroke_width=4,stroke_fill="black",anchor="ms");a=np.array(m)[...,::-1]
    p.stdin.write(np.ascontiguousarray(a).tobytes())
p.stdin.close();p.wait()
