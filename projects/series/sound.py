"""Music + effects, ducked under the voice. Usage: sound.py <events.json> <voice.wav> <music.wav> <duration> <out.wav>   (numpy, scipy, soundfile). Music: 125.4 BPM, looped on the bar."""
import sys, json, numpy as np, soundfile as sf
from scipy.signal import resample_poly
SR=48000; D=float(sys.argv[4]); N=int(D*SR); BAR=240/125.4
NONE=sys.argv[3]=="none"   # "none" = voice and effects only
m,r=(np.random.default_rng(1).normal(0,.1,48000*60),48000) if NONE else sf.read(sys.argv[3]); m=m.mean(1) if m.ndim>1 else m; m=resample_poly(m,SR//np.gcd(SR,r),r//np.gcd(SR,r)); c=int(20*BAR*SR); a=int(4*BAR*SR); x=int(.03*SR); f=np.linspace(0,1,x)
mus=m[:c+x].copy()
while len(mus)<N+x: seg=m[a:c+x].copy(); mus[-x:]*=1-f; seg[:x]*=f; mus=np.concatenate([mus[:-x],mus[-x:]+seg[:x],seg[x:]])
mus=mus[:N]/np.sqrt((m**2).mean()); fx=np.zeros(N)
import pathlib; FX=pathlib.Path(__file__).parent/"fx"   # sounds made with earshot; each one's peak lands on the cut
def fxs(n): x,r=sf.read(FX/f"{n}.wav"); x=x.mean(1) if x.ndim>1 else x; x=resample_poly(x,SR//np.gcd(SR,r),r//np.gcd(SR,r)); return x/np.abs(x).max()
G={"whoosh":.17,"hit":.4,"pop":.3,"good":.22,"win":.26,"rep":.24,"bad":.16,"soft":.2,"drop":.3,"cheer":.3}
EV=json.load(open(sys.argv[1])); lev=np.ones(N)   # a script line can set "music": 0..1 to turn the music down (or back up) from there on
for e in sorted((e for e in EV if e["s"]=="music"),key=lambda e:e["t"]): lev[int(e["t"]*SR):]=e["g"]
w=int(.5*SR); c_=np.cumsum(np.pad(lev,(w,w),mode="edge")); mus*=((c_[2*w:]-c_[:-2*w])/(2*w))[:N]
for e in (e for e in EV if e["s"]!="music"):
    x=fxs(e["s"]); p=int(np.argmax(np.abs(x))) if e["s"]!="cheer" else 0; i=int(e["t"]*SR)-p; x=x[max(0,-i):]; i=max(0,i); x=x[:N-i]; fx[i:i+len(x)]+=x*G[e["s"]]
v,r=sf.read(sys.argv[2]); v=resample_poly(v,SR//np.gcd(SR,r),r//np.gcd(SR,r))[:N]; v=np.pad(v,(0,N-len(v))); k=int(.16*SR); env=np.convolve(np.abs(v)>.02,np.ones(k)/k,"same"); duck=1-.6*np.clip(env*2,0,1)
o=v+mus*(0 if NONE else .075)*duck+fx*.6*(1-.35*np.clip(env*2,0,1)); o=np.tanh(o*1.1); k=int(.12*SR); o[-k:]*=np.linspace(1,.2,k); sf.write(sys.argv[5],o/np.abs(o).max()*.9,SR)
