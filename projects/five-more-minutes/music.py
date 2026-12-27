#!/usr/bin/env python3
"""Original score for Five More Minutes, synthesised and timed to vo.json -> music.wav
Ticking music box: bright while minutes are free, drained after the blink, warm again on "Ten."."""
import json,os,numpy as np,soundfile as sf
P=os.path.dirname(os.path.abspath(__file__));V=json.load(open(P+'/vo.json'))['lines'];L=lambda i:V[i]['start'];E=lambda i:V[i]['end']
SR=48000;D=E(18)+4.1;y=np.zeros((int((D+3)*SR),2));B=60/132;hz=lambda m:440*2**((m-69)/12)
def put(t,w,g,pan=0):
    i=int(t*SR)
    if i<0 or i>=len(y): return
    w=w[:len(y)-i];y[i:i+len(w),0]+=w*g*(1-max(0,pan));y[i:i+len(w),1]+=w*g*(1+min(0,pan))
def box(m,d=1.1): t=np.arange(int(d*SR))/SR;f=hz(m);return(np.sin(2*np.pi*f*t)*np.exp(-t*4)+.35*np.sin(2*np.pi*f*4*t)*np.exp(-t*14)+.12*np.sin(2*np.pi*f*9.8*t)*np.exp(-t*30))*np.minimum(1,t/.002)
def bass(m,d=.32): t=np.arange(int(d*SR))/SR;f=hz(m);return(np.sin(2*np.pi*f*t)+.3*np.sin(4*np.pi*f*t))*np.exp(-t*7)*np.minimum(1,t/.005)
def pad(ms,d):
    t=np.arange(int(d*SR))/SR;e=np.minimum(1,np.minimum(t/.7,(d-t)/.7)).clip(0);return sum(np.sin(2*np.pi*hz(m)*t+.4*np.sin(2*np.pi*.7*t+m))+.2*np.sin(4*np.pi*hz(m)*t) for m in ms)*e/len(ms)
R=np.random.default_rng(5)
def tick(hi): t=np.arange(int(.03*SR))/SR;return(np.sin(2*np.pi*(2600 if hi else 1900)*t)+.4*R.standard_normal(len(t)))*np.exp(-t*220)
CH=[[60,64,67],[57,60,64],[65,69,72],[67,71,74]];MEL=[76,None,79,76,84,None,83,79, 81,None,79,76,72,None,74,76, 77,None,81,84,86,None,84,81, 79,None,83,79,74,76,74,71]
def groove(a,b,g=1,tr=0,mel=True,dense=False):
    n=0;t=a
    while t<b-.03:
        c=CH[(n//8)%4]
        if n%2==0: put(t,bass(c[0]-24+tr if n%4==0 else c[2]-24+tr),.5*g)
        else:
            for m in c: put(t,box(m+tr,.35),.13*g,-.25)
        if mel and MEL[n%32]: put(t,box(MEL[n%32]+tr),.3*g,.25)
        if dense: put(t+B/4,box(c[n%3]+24+tr,.3),.12*g,.4)
        put(t,tick(n%2==0),.16*g,.3 if n%2 else -.3);t+=B/2;n+=1
groove(0,E(3)+.1)                                   # hook
groove(L(4),L(5)-.05,1.05,2,dense=True)             # greed climbs a tone
put(L(5),pad([62,66,69,74],E(5)-L(5)+.5),.35);[put(L(5)+i*.2,box(m),.22) for i,m in enumerate([74,78,81,86,81,78])]
groove(L(6)-.4,E(8)+.15,.9,2)
put(L(9),pad([45,52,57,60],L(10)-L(9)),.55)          # the catch
for i in range(int((L(10)-L(9))/.5)): put(L(9)+i*.5,tick(i%2==0),.3,.4*(-1)**i)
groove(L(10),L(12)-.1,.85,0)                          # party
put(L(12),pad([65,69,72,76],.9),.35)
for i in range(int((L(16)-L(13))/1)): put(L(13)+i,tick(i%2==0),.28,.4*(-1)**i)
for a,b,c in((L(13),L(14),[57,60,64]),(L(14),L(15),[53,57,60]),(L(15),L(16),[50,57,65]),(L(16),L(17),[52,56,59])): put(a,pad([c[0]-12]+c,b-a+.5),.4)
for k,m in enumerate([76,72,69,71,67,64]): put(L(14)+k*.7,box(m,1.6),.2)
for k,m in enumerate([72,71,69,68]): put(L(16)+k*.45,box(m,1.6),.2)
put(L(18)-.1,box(67,1.5),.22);T0=E(18)+.06  # near silence while the clock is stuck; "Ten." lands alone, then the tune comes back
groove(T0,D-1.0,1.05,0,dense=True);put(T0,pad([48,60,64,67,72],D-T0),.3)
for m in(48,60,64,67,72,84): put(D-1.0+.3,box(m,2),.24)
d=y.copy()
for s,g in((.19,.22),(.31,.15),(.47,.09)): k=int(s*SR);d[k:]+=y[:-k,::-1]*g
n=int(D*SR);d=d[:n];d[-int(.25*SR):]*=np.linspace(1,0,int(.25*SR))[:,None];sf.write(P+'/music.wav',d/np.abs(d).max()*2.8,SR,subtype='FLOAT');print(f'music.wav {D:.1f} s')
