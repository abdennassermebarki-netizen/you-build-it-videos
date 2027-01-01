import sys,json,subprocess,cv2,numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt
from PIL import Image,ImageDraw,ImageFont
SR=48000;A0=51/24;L=145/12;R0=A0+L;D=R0+43/24;N=int(D*SR);X=np.zeros(N);V=np.zeros(N);g=np.random.default_rng(2)
T=lambda d:np.arange(int(d*SR))/SR
bp=lambda x,a,b:sosfilt(butter(2,[a,b],"band",fs=SR,output="sos"),x)
def add(B,x,t,k=1):
    i=int(t*SR);x=x[:max(0,N-i)];B[i:i+len(x)]+=x*k
def whoosh(d=.16,a=600,b=4000):t=T(d);return bp(g.normal(size=len(t)),a,b)*np.sin(np.pi*t/d)**2
def squelch(d=.3,f=260):t=T(d);return (bp(g.normal(size=len(t)),150,1300)*(.5+.5*np.sin(2*np.pi*(26-30*t)*t))+.5*np.sin(2*np.pi*(f*t-250*t*t)))*np.exp(-t*9)
def tap():t=T(.06);return np.sin(2*np.pi*190*t)*np.exp(-t*70)+bp(g.normal(size=len(t)),300,1500)*np.exp(-t*90)*.5
def pluck(f,d=.35):t=T(d);return (np.sin(2*np.pi*f*t)+.4*np.sin(4*np.pi*f*t)*np.exp(-t*10))*np.exp(-t*11)
def boing():t=T(.5);return np.sin(2*np.pi*(170*t+9*np.sin(2*np.pi*13*t)*np.exp(-t*4)+160*t*t))*np.exp(-t*6)
c=lambda t:A0+t
# light plucked tune that stops for the jokes
for k,(b,f) in enumerate([(b*.3,[262,330,392,330,294,349,440,349][b%8]) for b in range(40)]):
    if b<3.0 or 9.4<b<12: add(X,pluck(f),c(b),.10)
for k in range(12):add(X,whoosh(),c(3.1+k/6),.55);add(X,tap(),c(3.16+k/6),.25)
for k in range(8):add(X,tap(),c(3.1+k*.25),.5)
add(X,squelch(.18,330),c(0),.5);add(X,tap(),c(2.05),.5);add(X,tap(),c(2.2),.4)
t=T(1.15);add(X,np.sin(2*np.pi*(300*t+260*t*t))*np.sin(np.pi*t/1.15)*.5,c(6.35),.25);add(X,whoosh(.5,300,2500),c(6.35),.7)
add(X,squelch(.45,210),c(7.48),1.5);t=T(.3);add(X,np.sin(2*np.pi*(75*t-50*t*t))*np.exp(-t*11),c(7.48),1.1)
t=T(.75);add(X,bp(g.normal(size=len(t)),500,2200)*(.6+.4*np.sin(2*np.pi*31*t))*np.sin(np.pi*t/.75)*.8+np.sin(2*np.pi*(700*t-380*t*t))*.18,c(8.0),.4);add(X,tap(),c(8.75),1)
add(X,boing(),c(8.95),.55)
for k in range(5):add(X,pluck(1500+220*(k%3),.25),c(9.05+k*.13),.12)
for k in range(5):add(X,tap(),c(9.72+k*.17),.5)
add(X,tap(),c(11.2),.5);add(X,tap(),c(11.4),.4)
for n,s in json.load(open("times.json")).items():add(V,sf.read(f"vo/{n}.wav")[0],c(s))
for f,s in(("../ex/cut/cat-parrot_1_REAL_start.mp4",0),("../ex/r3.mp4",R0)):
    subprocess.run(["ffmpeg","-v","error","-y","-i",f,"-ac","1","-ar","48000","r.wav"]);a=sf.read("r.wav")[0];a=a/max(1e-3,abs(a).max())*.4;k=min(len(a),2400);a[-k:]*=np.linspace(1,0,k);add(X,a[:int((A0 if s==0 else 9)*SR)],s)
env=np.convolve((abs(V)>.02).astype(float),np.ones(7200)/7200,"same");sf.write("m.wav",np.tanh(V*1.1+X*.6*(1-.5*np.clip(env*2,0,1))),SR);subprocess.run("ffmpeg -v error -y -i m.wav -af loudnorm=I=-14:TP=-1.5 -ar 48000 mn.wav",shell=True)
if "sound" in sys.argv:sys.exit()
W,H=720,1280;F=ImageFont.truetype("/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",34)
SUB=[(.5,1.6,"That is my food."),(2.1,3.05,"Our food."),(3.1,4.2,"Hold still!"),(5.25,6.3,"Are you done?"),(6.4,7.45,"Flying cat attack!"),(9.8,10.9,"Fine. Our food."),(11.25,12.5,"Good cat.")]
def vid(f):
    v=cv2.VideoCapture(f);o=[]
    while 1:
        k,a=v.read()
        if not k:return o
        o.append(a)
a=vid("../ex/cut/cat-parrot_1_REAL_start.mp4");b=vid("../ex/r3.mp4");m=[]
for i in range(145):
    q=cv2.resize(cv2.imread(f"fr/{i:03d}.png"),(W,H),interpolation=cv2.INTER_LANCZOS4);q=cv2.addWeighted(q,1.35,cv2.GaussianBlur(q,(0,0),1.4),-.35,0);m+=[q,q]
p=subprocess.Popen(f"ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r 24 -i - -i mn.wav -vf scale=1080:1920:flags=lanczos -c:v libx264 -preset medium -crf 17 -pix_fmt yuv420p -c:a aac -b:a 192k -shortest -movflags +faststart clay.mp4".split(),stdin=subprocess.PIPE)
for i,q in enumerate(a+m+b):
    t=i/24-A0
    for s,e,x in SUB:
        if s<=t<e:
            I=Image.fromarray(q[...,::-1]);ImageDraw.Draw(I).text((W/2,H*.775),x,font=F,fill="white",stroke_width=3,stroke_fill="black",anchor="mm");q=np.array(I)[...,::-1]
    p.stdin.write(np.ascontiguousarray(q).tobytes())
p.stdin.close();p.wait();print("frames",len(a),len(m),len(b))
