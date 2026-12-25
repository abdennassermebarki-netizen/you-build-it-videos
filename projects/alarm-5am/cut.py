"""Cuts chosen takes into out/voice.wav + timeline.json. Usage: cut.py <takes dir> (files <line id>_<take>.wav) <picks.json {id: take}>"""
import json,sys,pathlib,subprocess,tempfile,os
import numpy as np, soundfile as sf, pyworld as pw
def lively(a,sr,EXP,UP):
    x=a.astype(np.float64); f0,t=pw.harvest(x,sr,f0_floor=70,f0_ceil=700); sp=pw.cheaptrick(x,f0,t,sr); ap=pw.d4c(x,f0,t,sr); v=f0>0; m=np.median(np.log(f0[v])); f0[v]=np.clip(UP*np.exp(m+0.02+(np.log(f0[v])-m)*EXP),65,750); return pw.synthesize(f0,sp,ap,sr).astype(np.float32)
# CAST = size, pitch swing, tempo, note (raises the voice without shrinking the mouth)
here=pathlib.Path(__file__).parent; D=pathlib.Path(sys.argv[1]); picks=json.load(open(sys.argv[2])); CAST={"clock":(1.0,1.15,1.12,1.0),"max":(1.1,1.5,1.2,1.38),"blanket":(1.0,1.4,1.14,1.12)}; sr=24000; t=.6; out=np.zeros(sr*90,np.float32); L=[]
for ln in json.loads((here/"script.json").read_text()):
    p,EXP,TEMPO,UP=CAST[ln["who"]]; tmp=os.path.join(tempfile.gettempdir(),f"cut_{os.getpid()}.wav")
    subprocess.run(["ffmpeg","-v","error","-y","-i",str(D/f"{ln['id']}_{picks[ln['id']]}.wav"),"-af",f"asetrate={int(sr*p)},aresample={sr},atempo={TEMPO/p:.4f},silenceremove=stop_periods=-1:stop_duration=0.16:stop_silence=0.10:stop_threshold=-38dB,highpass=f=90,equalizer=f=3200:t=q:w=1:g=2.5,acompressor=threshold=-22dB:ratio=3:attack=4:release=90:makeup=2",tmp],check=True)
    a=sf.read(tmp,dtype="float32")[0]; os.remove(tmp); a=lively(a,sr,EXP,UP); l=np.where(abs(a)>.015)[0]; a=a[max(0,l[0]-200):l[-1]+1200]; a*=.13/np.sqrt((a[abs(a)>.015]**2).mean()); s=int(t*sr); out[s:s+len(a)]+=a
    n=sr//30; e=[float(np.sqrt(np.mean(a[i:i+n]**2))) for i in range(0,len(a),n)]; hi=np.percentile(e,92)
    L.append(dict(id=ln["id"],who=ln["who"],text=ln["text"],start=round(t,3),end=round(t+len(a)/sr,3),mouth=[round(min(1,x/hi),2) for x in e])); t+=len(a)/sr+ln["gap"]
(here/"out").mkdir(exist_ok=True); sf.write(here/"out/voice.wav",np.clip(out[:int(t*sr)],-.98,.98),sr)
(here/"timeline.json").write_text('{"duration": %.2f, "lines": [\n%s\n]}\n'%(t,",\n".join(json.dumps(x) for x in L)))
print(round(t,2),[(x["id"],x["start"],x["end"]) for x in L])
