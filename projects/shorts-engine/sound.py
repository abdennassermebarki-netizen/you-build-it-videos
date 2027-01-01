"""python sound.py <name>  -> out/<name>/mix.wav. Studio voice chain + original music (MIDI, FluidR3 GM, MIT) + real CC0 Freesound recordings pinned to what is on screen.
JSON: music [[from, to, mood]], sfx [[file, a, b, when, dB, highpass]], amb [[file, from, to, dB]], track [[song, src sec, from, to, dB]] (real song from music/, replaces the MIDI music), hush [[from, to]] (music silent), key (semitones), bpm"""
import json, subprocess, sys, zlib, numpy as np, mido, soundfile as sf
from scipy.signal import butter, sosfilt, resample_poly
from short import J, DUR, OUT, HERE, NAME, at, D
import os
SR = 48000; N = int((DUR+.05)*SR); mix = np.zeros((N, 2))
subprocess.run(["ffmpeg","-v","error","-y","-i",f"{OUT}/voice.wav","-af","highpass=f=75,equalizer=f=190:t=q:w=1:g=2,equalizer=f=420:t=q:w=1.2:g=-2,equalizer=f=3600:t=q:w=1:g=2,deesser=i=0.35,highshelf=f=9500:g=1.5,acompressor=threshold=-20dB:ratio=2.6:attack=8:release=140:makeup=1.6,alimiter=limit=0.89","-ar","48000",f"{OUT}/studio.wav"], check=True)
v = sf.read(f"{OUT}/studio.wav")[0][:N]; v = np.pad(v, (0, N-len(v))); v /= np.abs(v).max(); mix += v[:, None]*.8
env = np.convolve(np.abs(v), np.ones(int(.12*SR))/int(.12*SR), "same")
FL = [{**next(s for s in J["lines"] if s["id"] == l["id"]), **l} for l in D["lines"] if "film" in l]   # the film's own sound, levelled against the narrator
for l in FL:
    a, b = l["film"]; x = sf.read(os.environ["FILM"], start=int((a-.12)*SR), stop=int((b+.2)*SR), always_2d=True)[0]
    if l.get("even"): e = np.sqrt(np.convolve((x**2).mean(1), np.ones(7200)/7200, "same"))+1e-5; x = x*np.clip((np.median(e)/e)**l["even"], .25, 4)[:, None]   # evens out a whisper against the film's loud music
    r = np.sqrt((x[np.abs(x).max(1) > np.abs(x).max()*.12]**2).mean()); x = np.clip(x*np.sqrt((v[env > .06]**2).mean())*.8*10**(J.get("film_db", 0)/20)/r, -.95, .95); f0, f1 = int(.12*SR), int(.2*SR); x[:f0] *= np.linspace(0, 1, f0)[:, None]; x[-f1:] *= np.linspace(1, 0, f1)[:, None]
    i = max(0, int((l["start"]-.12)*SR)); x = x[:N-i]; mix[i:i+len(x)] += x
def load(f, hp):
    x, sr = sf.read(f"{HERE}/sfx/{f}.wav", always_2d=True); x = resample_poly(x.mean(1), SR, sr); return sosfilt(butter(2, hp, "hp", fs=SR, output="sos"), x)
for f, a, b, w, db, *hp in J.get("sfx", []):
    x = load(f, hp[0] if hp else 120)[int(a*SR):int(b*SR)].copy(); x /= np.abs(x).max()+1e-9; n = min(len(x)//4, int(.04*SR)); x[:n//8+1] *= np.linspace(0, 1, n//8+1); x[-n:] *= np.linspace(1, 0, n)
    t = at(w); i = max(0, int(t*SR)); x = x[:N-i]*10**(db/20); mix[i:i+len(x)] += x[:, None]; print(f"  {f} {t:.2f}s {db}dB")
for f, w0, w1, db in J.get("amb", []):
    x = load(f, 150); a, b = int(at(w0)*SR), min(N, int(at(w1)*SR)); x = np.tile(x, (b-a)//len(x)+1)[:b-a].copy(); x *= 10**(db/20)/(np.sqrt((x**2).mean())*4+1e-9); n = min(len(x)//3, int(.25*SR)); x[:n] *= np.linspace(0, 1, n); x[-n:] *= np.linspace(1, 0, n); mix[a:b] += (x*(1-.4*np.clip(env[a:b]/.06, 0, 1)))[:, None]
ev = []; KEY, BEAT = J.get("key_shift", 0), 60/J.get("bpm", 96); R = np.random.RandomState(zlib.crc32(NAME.encode()))
def note(ch, p, t, d, vel, end): 
    if t < end-.02: ev.extend([(t, 1, ch, p+(0 if ch == 9 else KEY), int(np.clip(vel+R.randint(-4, 5), 1, 120))), (min(t+d, end+.25), 0, ch, p+(0 if ch == 9 else KEY), 0)])
MAJ = [(48,60,64,67),(43,59,62,67),(45,60,64,69),(41,60,65,69)]; MIN = [(45,57,60,64),(41,57,60,65),(48,55,60,64),(43,55,59,62)]
# channels: 0 pizzicato, 1 piano, 2 strings, 3 music box, 4 bass, 5 marimba, 6 muted guitar, 9 drums
def section(t0, t1, mood):
    b = BEAT; bar = 0; t = t0
    if mood in ("lonely", "tender", "warm"): b *= 1.15
    while t < t1-.05:
        ch = (MIN if mood in ("lonely", "tense") else MAJ)[bar % 4]; r, c = ch[0], ch[1:]
        if mood == "lonely": [note(1, p, t+k*b, 2.6*b, 44, t1) for k, p in enumerate((r, c[0], c[1], c[2]))]; [note(2, p, t, 4*b, 22, t1) for p in c[:2]]
        if mood == "tender": [note(1, p, t+k*b/2, 1.5*b, 50, t1) for k, p in enumerate((r, c[0], c[1], c[2], c[1]+12, c[2], c[1], c[0]))]; [note(2, p, t, 4*b, 30, t1) for p in c]
        if mood == "warm":
            [note(1, p, t+k*.03, 4*b, 74-k*2, t1) for k, p in enumerate((r-12, r, *c, c[0]+12))]; [note(2, p, t, 4*b, 58, t1) for p in (r, *c)]; [note(1, p+12, t+k*b, 1.6*b, 58, t1) for k, p in ((1, c[1]), (2, c[2]), (3, c[1]))]
        if mood == "playful":
            [note(0, p, t+k*b, .35*b, 66, t1) for k, p in ((0, r), (1, c[1]), (2, r+(7 if r < 45 else -5)), (3, c[2]))]; [note(5, p+12, t+k*b, .3*b, 50, t1) for k, p in ((.5, c[0]), (1.5, c[2]), (2.5, c[1]), (3.25, c[2]), (3.5, c[1]))]
            [note(9, 42, t+k*b, .1, 30, t1) for k in (.5, 1.5, 2.5, 3.5)]; [note(9, 37, t+k*b, .1, 40, t1) for k in (1, 3)]
        if mood == "drive":
            [note(9, 36, t+k*b, .1, 92, t1) for k in (0, 1.5, 2)]; [note(9, 39, t+k*b, .1, 66, t1) for k in (1, 3)]; [note(9, 42, t+k*b/2, .1, 48 if k % 2 else 34, t1) for k in range(8)]
            [note(4, r-12, t+k*b, .4*b, 84, t1) for k in (0, .75, 1.5, 2.5, 3.25)]; [note(6, p, t+k*b, .3*b, 52, t1) for k, p in ((0, c[0]), (.5, c[2]), (1.5, c[1]), (2, c[0]), (2.75, c[2]), (3.5, c[1]))]
        if mood == "tense":
            [note(2, p, t, 4*b, 40, t1) for p in (r-12, r)]; [note(0, r+(0 if k % 4 else 12), t+k*b/2, .2*b, 48+k*2, t1) for k in range(8)]
        t += 4*b; bar += 1
for a, b, m in J["music"]: section(at(a), at(b), m)
mf = mido.MidiFile(ticks_per_beat=1000); tr = mido.MidiTrack(); mf.tracks.append(tr); tr.append(mido.MetaMessage("set_tempo", tempo=1000000))
for ch, pr, rv in ((0,45,50),(1,0,70),(2,48,80),(3,10,90),(4,33,10),(5,12,50),(6,28,40)): tr.append(mido.Message("program_change", channel=ch, program=pr)); tr.append(mido.Message("control_change", channel=ch, control=91, value=rv))
last = 0
for t_, on, ch, p, vel in sorted(ev): k = round(max(t_, 0)*1000); tr.append(mido.Message("note_on", channel=ch, note=p, velocity=vel, time=k-last)); last = k
mf.save(f"{OUT}/m.mid"); subprocess.run(["fluidsynth","-ni","-q","-g","0.7","-r",str(SR),"-F",f"{OUT}/m.wav","/usr/share/sounds/sf2/FluidR3_GM.sf2",f"{OUT}/m.mid"], check=True, stdout=subprocess.DEVNULL)
m = np.zeros((N, 2)); T = np.arange(N)/SR; loud = v[env > .06]*.8; vr = np.sqrt((loud**2).mean())
if J.get("track"):
    for f, src, a, b, *db in J["track"]:   # each song: level set against the voice, start snapped to the nearest beat hit
        x, sr = sf.read(f"{HERE}/music/{f}.ogg", always_2d=True); x = resample_poly(x, SR, sr, axis=0); x = x if x.shape[1] == 2 else np.repeat(x, 2, 1)
        h = 480; e = np.abs(x.mean(1)[:len(x)//h*h]).reshape(-1, h).mean(1); o = np.maximum(np.diff(e, prepend=e[0]), 0); c = int(src*100); lo = max(0, c-40); k = (lo+int(np.argmax(o[lo:c+40])))*h-h if src else 0
        i, j = max(0, int(at(a)*SR)), min(N, int(at(b)*SR)); y = x[max(k, 0):max(k, 0)+j-i].copy(); y *= vr*10**((-6+(db[0] if db else 0))/20)/np.sqrt((y**2).mean()); n = int(.25*SR); y[:240] *= np.linspace(0, 1, 240)[:, None]
        if j < N: y[-n:] *= np.linspace(1, 0, n)[:, None]
        m[i:i+len(y)] += y; print(f"  song {f} from {k/SR:.1f}s at {i/SR:.2f}-{j/SR:.2f}s")
    duck = np.convolve(np.clip(env/.06, 0, 1), np.ones(int(.15*SR))/int(.15*SR), "same"); m *= (1-.45*duck)[:, None]
else: q = sf.read(f"{OUT}/m.wav", always_2d=True)[0][:N]; m[:len(q)] = q; m *= .5/np.abs(m).max(); m *= (1-.5*np.clip(env/.06, 0, 1))[:, None]
for l in FL: m *= np.interp(T, [l["start"]-.3, l["start"], l["end"]-.1, l["end"]+.25], [1, J.get("film_music", .1), J.get("film_music", .1), 1])[:, None]
for a, b in J.get("hush", []): m *= np.interp(T, [at(a)-.12, at(a), at(b)-.02, at(b)+.02], [1, 0, 0, 1])[:, None]
mix += m*10**(J.get("music_db", 0)/20); f = int(.02*SR); mix[-f:] *= np.linspace(1, 0, f)[:, None]; sf.write(f"{OUT}/raw.wav", mix/np.abs(mix).max()*.9, SR)
subprocess.run(["ffmpeg","-v","error","-y","-i",f"{OUT}/raw.wav","-af","loudnorm=I=-14:TP=-1.5:LRA=11","-ar","48000",f"{OUT}/mix.wav"], check=True); print("sound ok", NAME)
