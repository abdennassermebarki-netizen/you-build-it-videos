"""Workout beat + effects, ducked under the coach. Usage: sound.py <events.json> <voice.wav|-> <duration> <out.wav>   (numpy, scipy)"""
import sys, json, numpy as np
from scipy.signal import butter, sosfilt, resample_poly
from scipy.io import wavfile
SR=48000; B=60/112; BAR=4*B; D=float(sys.argv[3]); N=int(D*SR); rng=np.random.default_rng(3); T=lambda d:np.arange(int(d*SR))/SR
beat,fx=np.zeros(N),np.zeros(N)
def add(b,t,x,g=1):
    i=int(max(0,t)*SR); x=x[:max(0,N-i)]; b[i:i+len(x)]+=x*g
F=lambda x,k,f:sosfilt(butter(2,f,k,fs=SR,output="sos"),x)
def kick(): t=T(.3); return np.sin(2*np.pi*(48*t+4.6*(1-np.exp(-t/.03))))*np.exp(-t*10)
def snap(): t=T(.2); return F(rng.standard_normal(len(t)),"bandpass",[1200,6000])*np.exp(-t*30)
def hat(): t=T(.05); return F(rng.standard_normal(len(t)),"highpass",8000)*np.exp(-t*80)
def bass(f,d): t=T(d); return np.tanh(2*np.sin(2*np.pi*f*t))*np.exp(-t*3)*np.minimum(1,(d-t)*50)*np.minimum(1,t*200)
def pluck(f): t=T(.5); return (np.sin(2*np.pi*f*t)+.4*np.sin(4*np.pi*f*t)+.15*np.sin(6*np.pi*f*t))*np.exp(-t*8)*np.minimum(1,t*500)
nt=lambda m:440*2**((m-69)/12)
for n in range(int(D/BAR)+1):
    t0=n*BAR; r=[33,33,36,31][n%4]
    for k in (0,1.5,2): add(beat,t0+k*B,kick(),.8)
    for k in (1,3): add(beat,t0+k*B,snap(),.35)
    for k in range(8): add(beat,t0+k*B/2,hat(),.1+.06*(k%2))
    for q in (0,.75,1.5,2.5,3.25): add(beat,t0+q*B,bass(nt(r+12),.3),.32)
    for q,m in ((0,0),(.5,7),(1.5,10),(2,12),(3,7),(3.5,3)): add(beat,t0+q*B,pluck(nt(r+36+m)),.13)
def noise(d,lo,hi): t=T(d); return F(rng.standard_normal(len(t)),"bandpass",[lo,hi])
def fxs(s):
    if s=="whistle": t=T(.42); return .5*np.sin(2*np.pi*np.cumsum(2850+140*np.sign(np.sin(2*np.pi*34*t)))/SR)*np.minimum(1,t*80)*np.minimum(1,(.42-t)*20)
    if s=="bad": t=T(.36); return .7*F(np.sign(np.sin(2*np.pi*150*t))+np.sign(np.sin(2*np.pi*159*t)),"lowpass",1300)*np.exp(-t*7)*(np.sin(2*np.pi*5.6*t)>-.2)
    if s=="good": return np.concatenate([pluck(nt(76))[:int(.09*SR)],pluck(nt(83))])*1.1
    if s=="win": return np.concatenate([pluck(nt(m))[:int(.09*SR)] for m in (72,76,79)]+[pluck(nt(84))])*1.1
    if s=="rep": t=T(.12); return (pluck(nt(79))[:len(t)]+.6*np.sin(2*np.pi*90*t)*np.exp(-t*30))*np.minimum(1,(.12-t)*60)
    t=T(.34); return noise(.34,400,3500)*np.sin(np.pi*t/.34)**2*.6
for e in json.load(open(sys.argv[1])): x=fxs(e["s"]); add(fx,e["t"],x/np.abs(x).max(),{"bad":.3,"whistle":.2,"whoosh":.3}.get(e["s"],.32))
v=np.zeros(N); duck=np.ones(N)
if sys.argv[2]!="-":
    sr,a=wavfile.read(sys.argv[2]); a=a.astype(float)/(32768 if a.dtype==np.int16 else 1); a=resample_poly(a,SR//np.gcd(SR,sr),sr//np.gcd(SR,sr))[:N]; v[:len(a)]=a
    k=int(.18*SR); env=np.convolve(np.abs(v)>.02,np.ones(k)/k,"same"); duck=1-.62*np.clip(env*2,0,1)
x=v*1.0+beat*.2*duck+fx*.75; x=np.tanh(x*1.15); f=int(.25*SR); x[-f:]*=np.linspace(1,0,f); wavfile.write(sys.argv[4],SR,(x/np.abs(x).max()*.9*32767).astype(np.int16))
