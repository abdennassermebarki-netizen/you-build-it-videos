import numpy as np,soundfile as sf,subprocess
from scipy.signal import butter,sosfilt
SR=48000;D=29.1;N=int(SR*D);M=np.zeros(N);X=np.zeros(N);V=np.zeros(N);rng=np.random.default_rng(3)
def T(d):return np.arange(int(SR*d))/SR
def bp(x,a,b):return sosfilt(butter(2,[a,b],"band",fs=SR,output="sos"),x)
def add(B,x,t,g=1):
    i=int(t*SR);n=min(len(x),N-i);B[i:i+n]+=x[:n]*g
def taiko(f=62,d=.9):
    t=T(d);return np.sin(2*np.pi*(f*t+14*(1-np.exp(-t*22))/22*4))*np.exp(-t*5)+bp(rng.normal(size=len(t)),200,1500)*np.exp(-t*50)*.6
def whoosh(d=.25,a=500,b=3500):
    t=T(d);return bp(rng.normal(size=len(t)),a,b)*np.sin(np.pi*t/d)**2
def pof():
    t=T(.1);return bp(rng.normal(size=len(t)),150,900)*np.exp(-t*45)*1.6+np.sin(2*np.pi*170*t)*np.exp(-t*50)*.4
def pluck(f,d=.6):
    t=T(d);n=int(SR/f);b=rng.uniform(-1,1,n);o=np.zeros(len(t))
    for i in range(len(t)):
        o[i]=b[i%n];b[i%n]=.497*(b[i%n]+b[(i+1)%n])
    return o
def flute(f,d):
    t=T(d);e=np.minimum(1,t/.05)*np.minimum(1,(d-t)/.08);v=1+.006*np.sin(2*np.pi*5.5*t)*np.minimum(1,t/.25)
    p=2*np.pi*np.cumsum(f*v)/SR;return (np.sin(p)+.25*np.sin(2*p)+.08*np.sin(3*p)+bp(rng.normal(size=len(t)),f*.9,f*3)*.12)*e
# --- transition 1: whoomp + shimmer
t=T(.5);add(X,np.sin(2*np.pi*(90*t-50*t*t))*np.exp(-t*6),1.78,.7);add(X,whoosh(.6,800,6000),1.55,.5)
for k,f in enumerate((1319,1568,1976,2637)):t=T(.7);add(X,np.sin(2*np.pi*f*t)*np.exp(-t*6),1.8+k*.06,.12)
# wind + drum
t=T(2.3);add(X,bp(rng.normal(size=len(t)),200,700)*(.5+.5*np.sin(2*np.pi*.5*t))*np.minimum(1,(2.3-t)/.3),2.0,.25)
add(M,taiko(),2.9,.9);add(M,taiko(50),3.6,.5);add(M,taiko(50),4.25,1)
# storm 6.3-9.2
for k in range(12):add(M,taiko(75 if k%3 else 55,.35),6.3+k*.24,.45 if k*.24>1.7 else .2)
for k,n in enumerate([147,175,196,220,196,175]*4):add(M,pluck(n*2,.3),6.3+k*.12,.3)
for k in range(24):q=.18 if 6.95+k*.092<7.95 else 1;add(X,pof(),6.95+k*.092,.6*q);add(X,whoosh(.1,900,5000),6.92+k*.092,.3*q)
# heartbeat
for b in (11.45,12.05,12.6,13.05):add(X,taiko(48,.25),b,.8);add(X,taiko(44,.25),b+.17,.55)
# leap build
t=T(3.1);add(M,sum(np.sin(2*np.pi*f*t*(1+.02*t)) for f in(147,220,294,440))*np.minimum(1,t/3)**1.5*.12,13.4)
for k in range(16):add(M,taiko(55+k,.3),13.5+3.0*(1-(1-k/16)**1.0),.2+.035*k)
add(X,whoosh(.7,400,5000),13.4,.8);add(X,whoosh(.5,800,7000),16.1,.9)
# boop
t=T(.16);add(X,np.sin(2*np.pi*(620*t+900*t*t))*np.sin(np.pi*t/.16),16.95,.5)
# cricket
for c in (18.3,18.95):
    for k in range(4):t=T(.035);add(X,np.sin(2*np.pi*4300*t)*np.sin(np.pi*t/.035),c+k*.06,.13)
# rumble
t=T(2.4);add(X,(bp(rng.normal(size=len(t)),40,160)*2+np.sin(2*np.pi*46*t)*.5)*(t/2.4)**1.3,20.0,.8)
# lick
t=T(.75);add(X,bp(rng.normal(size=len(t)),300,1800)*(.5+.5*np.sin(2*np.pi*(18+20*t)*t))*np.sin(np.pi*t/.75),22.75,1.3)
t=T(.3);add(X,np.sin(2*np.pi*(250*t+900*t*t))*np.sin(np.pi*t/.3)**2,23.2,.35);add(X,pof(),24.3,1.6)
# victory flute
for f,s,d in((587,24.75,.18),(587,24.95,.18),(587,25.15,.18),(784,25.35,.55),(740,25.95,.25),(784,26.25,.25),(988,26.55,.8)):add(M,flute(f,d),s,.2)
# voices
S=dict(k1=2.25,d1=5.05,k2=6.4,d2=9.5,k3=11.7,k4=13.6,k5=14.95,k6=20.5,d3=23.45,k7=25.7)
for n,s in S.items():add(V,sf.read(f"vo/{n}.wav")[0],s,1.0)
# real room sound
subprocess.run("ffmpeg -v error -y -ss 1.6 -t 1.95 -i ../c/p9400102.mp4 -ac 1 -ar 48000 r1.wav; ffmpeg -v error -y -ss 5.9 -t 1.7 -i ../c/p9400102.mp4 -ac 1 -ar 48000 r2.wav",shell=True)
for f,s in(("r1.wav",0),("r2.wav",27.4)):
    a=sf.read(f)[0];a=a/max(1e-3,abs(a).max())*.3;n=int(.15*SR);a[-n:]*=np.linspace(1,0,n);add(X,a,s)
env=np.convolve((abs(V)>.02).astype(float),np.ones(9600)/9600,"same");duck=1-.55*np.clip(env*2,0,1)
mus=M*.42*duck;mus[int(27.4*SR):]=0
o=np.tanh((V*1.15+X*.5*(1-.3*np.clip(env*2,0,1))+mus)*1.0)
sf.write("mix.wav",o,SR);subprocess.run("ffmpeg -v error -y -i mix.wav -af loudnorm=I=-14:TP=-1.5 -ar 48000 mixn.wav",shell=True);print("ok",abs(o).max())
