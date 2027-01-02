"""Original 132 BPM beat + effects for index.html, on the same grid. Usage: music.py <out.wav>   (numpy, scipy)"""
import sys, numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io import wavfile
SR=48000; B=60/132; BAR=4*B; DUR=14*BAR; N=int(DUR*SR)+SR; rng=np.random.default_rng(7); bar=lambda n:n*BAR
bus={k:np.zeros((N,2)) for k in("drum","mus","fx")}
T=lambda d:np.arange(int(d*SR))/SR
def filt(x,kind,f,o=2): return sosfilt(butter(o,f,kind,fs=SR,output="sos"),x)
def add(b,t,x,g=1,pan=0):
    i=int(t*SR); x=x[:max(0,N-i)]; bus[b][i:i+len(x),0]+=x*g*np.sqrt((1-pan)/2)*1.414; bus[b][i:i+len(x),1]+=x*g*np.sqrt((1+pan)/2)*1.414
def kick(): t=T(.34); return np.tanh(2.2*np.sin(2*np.pi*(46*t+150*.035*(1-np.exp(-t/.035))))*np.exp(-t*9))
def clap(): t=T(.25); n=filt(rng.standard_normal(len(t)),"bandpass",[900,5200]); return n*(np.exp(-t*24)+.7*np.exp(-((t-.012)%.013)*300)*(t<.036))*.8
def hat(o=0): t=T(.2 if o else .05); return filt(rng.standard_normal(len(t)),"highpass",7500)*np.exp(-t*(18 if o else 75))
def bass(f,d): t=T(d); e=np.minimum(1,t*200)*np.exp(-t*2.2)*np.minimum(1,(d-t)*60); return np.tanh(3.2*np.sin(2*np.pi*f*t+.6*np.sin(2*np.pi*f*t)))*e
def bell(f,d=.34):  # cowbell-like lead
    t=T(d); s=lambda q:np.sign(np.sin(2*np.pi*q*t)); return filt(s(f)+.8*s(f*1.497),"bandpass",[f*.8,min(9000,f*7)])*np.exp(-t*11)*np.minimum(1,t*900)*.5
def boom(d=1.6,f=34): t=T(d); return np.tanh(2.6*np.sin(2*np.pi*(f*t+95*.09*(1-np.exp(-t/.09))))*np.exp(-t*2.6))+.5*filt(rng.standard_normal(len(t)),"lowpass",700)*np.exp(-t*5)
def riser(d):
    t=T(d); n=rng.standard_normal(len(t)); lo,hi=filt(n,"bandpass",[300,1200]),filt(n,"highpass",3500); q=t/d; return (lo*(1-q)+hi*q)*q**2+.35*np.sin(2*np.pi*np.cumsum(180*2**(q*2.6))/SR)*q**2
def whoosh(d): t=T(d); return filt(rng.standard_normal(len(t)),"bandpass",[250,3200])*np.sin(np.pi*t/d)**2
def strain(d): t=T(d); return filt(np.sign(np.sin(2*np.pi*(62*t+1.2*np.sin(2*np.pi*7*t)))),"lowpass",420)*(t/d)**1.5
note=lambda m:440*2**((m-69)/12)
RIFF=[(0,69),(1.5,69),(2,72),(3,71),(4,69),(5.5,64),(6,67),(7,68)]; RIFF2=[(0,69),(1,76),(1.5,74),(2,72),(3,71),(3.5,72),(4,71),(5,69),(5.5,67),(6,68),(7,64),(7.5,68)]; ROOT=[33,33,29,28]
def groove(a,b,lv):
    for n in range(a,b):
        t0=bar(n)
        for k in (0,1,2,3): add("drum",t0+k*B,kick(),.95)
        for k in (1,3): add("drum",t0+k*B,clap(),.5)
        for k in range(16 if lv>1 else 8): h=k*B/(4 if lv>1 else 2); add("drum",t0+h,hat(k%4==2),.16+.08*(k%2==0),.25*(-1)**k)
        for q,d in ((0,.7),(.75,.4),(1.5,.45),(2,.7),(2.75,.4),(3.5,.45)): add("mus",t0+q*B,bass(note(ROOT[n%4]),d*B*1.3),.5)
        for q,m in (RIFF if lv<2 else RIFF2): add("mus",t0+q*B/2,bell(note(m+(12 if lv>2 and n%2 else 0))),.42,.2)
# 1. day 1: muffled, unsure
for n in (0,1):
    for q,m in RIFF: add("mus",bar(n)+q*B/2,filt(bell(note(m-12)),"lowpass",800),.5)
    for k in (0,2): add("drum",bar(n)+k*B,filt(kick(),"lowpass",140),.5)
add("fx",1.1,strain(1.6),.22); add("fx",2.95,boom(.5,52),.55); add("fx",bar(2)-.6,riser(.6),.35)
groove(2,4,1); groove(4,6,2); groove(6,8,3); groove(8,10,3)
for a,g in ((2,.5),(4,.7),(6,.8),(8,.9)): add("fx",bar(a),boom(),g); add("fx",bar(a)-.22,whoosh(.4),.5)
for i in range(4): t=bar(2)+i*2*B; add("fx",t+.55*2*B*1.1,filt(rng.standard_normal(int(.09*SR)),"bandpass",[1500,6000])*np.exp(-T(.09)*45),.35,.5)  # loose things land
for i in range(8):
    add("fx",bar(4)+(i+.62)*B,boom(.35,44),.5); add("fx",bar(6)+(i+.62)*B,boom(.4,38),.55)
# 2. the hold: the beat drops away, everything strains
add("fx",bar(10),riser(BAR-.12),.75); add("fx",bar(10),strain(BAR-.12),.42)
for k in range(8): add("drum",bar(10)+BAR*(1-.5**(k/2.2)),filt(kick(),"lowpass",180),.55)
for i in range(6): t=T(.12); add("fx",bar(9)+i*2*B/3*2,np.sin(2*np.pi*(880 if i%2 else 1174)*t)*np.minimum(1,(.12-t)*60),.13)
# 3. the push, the pass, the landing
add("fx",bar(11),boom(2.4,28),1.25); add("fx",bar(11),clap(),.8); add("fx",bar(11)+.02,whoosh(1.0)*np.linspace(1,.5,len(T(1.0))),1.1,-.2); add("fx",bar(11)+1.44,boom(.6,46),.7)
for i,m in enumerate((69,73,76,81,85,88)): t=T(1.1); add("mus",bar(12)+i*B/4,(np.sin(2*np.pi*note(m)*t)+.3*np.sin(4*np.pi*note(m)*t))*np.exp(-t*3.6),.26,(i-2.5)/5)
groove(13,14,1); t=T(.5); f=620+260*np.sin(np.pi*np.minimum(1,t/.42)); add("fx",bar(13)-.5,filt(np.sign(np.sin(2*np.pi*np.cumsum(f)/SR)),"bandpass",[600,3400])*np.sin(np.pi*np.minimum(1,t/.5))**.7,.24,.4)  # the cat
add("fx",bar(13),boom(.8,48),.6)
duck=np.ones(N)  # everything breathes with the kick
for n in list(range(2,10))+[13]:
    for k in range(4): i=int((bar(n)+k*B)*SR); L=int(.2*SR); duck[i:i+L]=np.minimum(duck[i:i+L],.35+.65*np.linspace(0,1,L)**.8)
ir=rng.standard_normal((int(.9*SR),2))*np.exp(-T(.9)*6)[:,None]; wet=np.stack([fftconvolve(bus["mus"][:,c]+.5*bus["fx"][:,c],ir[:,c])[:N] for c in(0,1)],1); wet*=.09/np.sqrt((wet**2).mean()+1e-9)*.5
x=bus["drum"]+bus["mus"]*duck[:,None]+bus["fx"]*.9+wet; x=np.tanh(x*.8); M=int(DUR*SR); x=x[:M]; x[-int(.05*SR):]*=np.linspace(1,0,int(.05*SR))[:,None]
wavfile.write(sys.argv[1],SR,(x/np.abs(x).max()*.9*32767).astype(np.int16)); print("music",round(M/SR,2),"s")
