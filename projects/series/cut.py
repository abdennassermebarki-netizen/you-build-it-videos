"""Places the chosen takes on the beat: out/voice-<cut>.wav + timeline-<cut>.json. Usage: cut.py <project folder> <takes dir> <picks.json>. The voice is never pitch-shifted."""
import json,sys,pathlib,subprocess,math
import numpy as np, soundfile as sf
here=pathlib.Path(sys.argv[1]); D=pathlib.Path(sys.argv[2]); picks=json.load(open(sys.argv[3])); sr=24000; BEAT=60/125.4; PH=.098; H=BEAT/2; TEMPO=dict(short=1.06,minute=1.0,long=1.0); (here/"out").mkdir(exist_ok=True)
def take(i,cut):
    r=subprocess.run(["ffmpeg","-v","error","-i",str(D/f"{i}_{picks[i]}.wav"),"-af",f"atempo={TEMPO[cut]},silenceremove=stop_periods=-1:stop_duration={'0.42' if cut=='long' else '0.2'}:stop_silence={'0.34' if cut=='long' else '0.12'}:stop_threshold=-40dB,highpass=f=80,equalizer=f=3200:t=q:w=1:g=2,acompressor=threshold=-20dB:ratio=2.5:attack=5:release=90:makeup=2","-f","f32le","-ar",str(sr),"-ac","1","-"],capture_output=True,check=True).stdout
    a=np.frombuffer(r,np.float32).copy(); l=np.where(abs(a)>.015)[0]; a=a[max(0,l[0]-150):l[-1]+1000]; return a*.13/np.sqrt((a[abs(a)>.015]**2).mean())
S=json.loads((here/"script.json").read_text())
for cut in (sys.argv[4:] or ("short","minute")):
    lines=[l for l in S if cut!="short" or l.get("short")]; out=np.zeros(sr*(600 if cut=="long" else 100),np.float32); L=[]; scene=0.
    for i,l in enumerate(lines):
        a=take(l["id"],cut); s=scene+(.06 if i else .04); k=int(s*sr); out[k:k+len(a)]+=a; end=s+len(a)/sr; n=math.ceil((end+.08+l.get("hold" if cut!="short" else "short_hold",0)-PH)/H-1e-6)*H+PH
        if cut=="short" and "to" in l: n=next((q["scene"] for q in L if q["id"]==l["to"][0]),scene)+l["to"][1]; assert end<=n+.02,f'{l["id"]} is {end-n:.2f}s too long'   # "to": [line, seconds] = ends exactly that long after that line starts (real-time clocks)
        L.append(dict(id=l["id"],text=l["text"],scene=round(scene,3),start=round(s,3),end=round(end,3),next=round(n,3),**({"music":l["music"]} if "music" in l else {}))); scene=n
    dur=round(math.floor((scene+.2)*30)/30,4); sf.write(here/f"out/voice-{cut}.wav",np.clip(out[:int(dur*sr)],-.98,.98),sr); json.dump(dict(duration=dur,beat=BEAT,phase=PH,lines=L),open(here/f"timeline-{cut}.json","w"),indent=1); print(cut,dur)
