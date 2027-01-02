"""voice.wav + timing.json -> out/mix.wav. Original music (MIDI, FluidR3 GM soundfont, MIT) + real CC0 Freesound recordings, each tied to something on screen."""
import json, subprocess, numpy as np, mido, soundfile as sf
from scipy.signal import butter, sosfilt, resample_poly
from edit import S, L, SHOT, DUR, cue, nope, still, dog1, baby1, run2, and2, one, qui, unt, BITE
SR = 48000; N = int((DUR+.05)*SR); mix = np.zeros((N, 2)); music = np.zeros((N, 2))
subprocess.run(["ffmpeg","-v","error","-y","-i","voice.wav","-af","highpass=f=75,equalizer=f=190:t=q:w=1:g=2,equalizer=f=420:t=q:w=1.2:g=-2,equalizer=f=3600:t=q:w=1:g=2,deesser=i=0.35,highshelf=f=9500:g=1.5,acompressor=threshold=-20dB:ratio=2.6:attack=8:release=140:makeup=1.6,alimiter=limit=0.89","-ar","48000","voice_studio.wav"], check=True)
v = sf.read("voice_studio.wav")[0][:N]; v = np.pad(v, (0, N-len(v))); v /= np.abs(v).max(); mix += v[:, None]*.8
def fx(name, a, b, t, db, hp=120, pan=0):
    x, sr = sf.read(f"sfx/{name}.wav", always_2d=True); x = x.mean(1)[int(a*sr):int(b*sr)]; x = resample_poly(x, SR, sr); x = sosfilt(butter(2, hp, "hp", fs=SR, output="sos"), x)
    x /= np.abs(x).max()+1e-9; n = min(len(x)//4, int(.03*SR)); x[:n//3] *= np.linspace(0, 1, n//3); x[-n:] *= np.linspace(1, 0, n)
    i = max(0, int(t*SR)); x = x[:N-i]*10**(db/20); mix[i:i+len(x)] += x[:, None]*np.array([1-pan, 1+pan]); print(f"{name} {t:.2f}s {db}dB")
def cry(t0, t1, src, db, fin=.04, fout=.08):                  # newborn cry; the end of the video runs into the start without a seam
    x, sr = sf.read("sfx/391181.wav", always_2d=True); x = resample_poly(x.mean(1)[int(src*sr):int((src+t1-t0)*sr)], SR, sr); x = sosfilt(butter(2, 180, "hp", fs=SR, output="sos"), x); x = x/PK*10**(db/20)
    a, b = int(fin*SR), int(fout*SR)
    if a: x[:a] *= np.linspace(0, 1, a)
    if b: x[-b:] *= np.linspace(1, 0, b)
    i = int(t0*SR); x = x[:N-i]; mix[i:i+len(x)] += x[:, None]; print(f"cry {t0:.2f}-{t1:.2f} {db}dB")
_x, _s = sf.read("sfx/391181.wav", always_2d=True); PK = np.abs(_x[int(4*_s):int(12*_s)].mean(1)).max()
C0 = 6.0
cry(0, S["tease"]+.1, C0, -11, 0, .25)                         # face full of crying
cry(S["tease"]+.1, S["tease"]+1.3, C0+2, -21, .1, .5)          # further away while we find the dog
cry(L["bottle"]["end"]-.25, S["hug"]+.05, 8.4, -13)            # bottle refused
cry(L["hug"]["end"]-.45, S["wait"]+.1, 10.2, -15, .05, .3)     # still crying on her shoulder
fx("118968", .74, 1.2, L["look"]["end"]+.14, -12, 250)         # the dog, straight into the camera
g0 = baby1+.12
for k, (a, b) in enumerate(((.12, .5), (1.4, 2.0))): fx("418853", a, b, g0+k*.62, -20, 90)      # bottle
fx("392154", 23.89, 24.05, BITE-.06, -7, 200)                      # the kiss, in silence
fx("392154", .36, .5, BITE+.38, -11, 200)
cry(unt, DUR+.05, C0-(DUR-unt), -11, .12, 0)                   # awake again -> continues in the first second
# music
saved = cue("payoff","dog"); ev = []; D = S["drink"]
def note(ch, p, t, d, vel): ev.extend([(t, 1, ch, p, vel), (t+d, 0, ch, p, 0)])
def seq(ch, t0, t1, ps, d, vel):
    b = (t1-t0)/len(ps)
    for i, p in enumerate(ps):
        if p: note(ch, p, t0+i*b, d*b, vel+(6 if i % 3 == 0 else 0))
def pad(t0, t1, ps, vel): [note(2, p, t0, t1-t0, vel) for p in ps]
def chord(t, d, ps, vel): [note(1, p, t+j*.055, d, vel-(j % 2)*4) for j, p in enumerate(ps)]
seq(3, S["tease"]+.75, S["bottle"], [79, 76, 72, 76], 1.6, 58)                              # music box appears with the dog
seq(0, S["bottle"], nope, [48, 64, 67, 72], .5, 58); note(0, 43, nope+.05, .25, 72)         # hopeful... nope
seq(0, S["hug"], still, [53, 65, 69, 72], .5, 58); note(0, 41, still+.05, .25, 72)
w = S["look"]; seq(1, S["wait"], w, [57,64,69,72, 53,60,65,69], 1.8, 48); seq(3, dog1, w, [84, 81, 77], 1.5, 46); pad(S["wait"], w, (57, 60, 64), 26)   # lonely
note(1, 55, w, 1.0, 46); note(1, 62, w+.05, 1.0, 44)                                       # one chord, then only the dog
seq(1, D, baby1, [48,55,60,64], 1.8, 50); seq(1, baby1, S["watch"], [53,60,65,69], 1.8, 50); pad(D, baby1, (55, 60, 64), 30); pad(baby1, S["watch"], (57, 60, 65), 32)
pad(S["watch"], BITE, (55, 62, 67), 44); seq(1, S["watch"], run2, [55,62,67,71], 1.6, 46)   # held breath until the kiss
p0 = S["payoff"]+.04; chord(p0, and2-p0, (41,53,60,65,69), 60); pad(p0, and2, (60, 65, 69), 46); chord(and2, saved-and2, (43,55,59,65,67), 62); pad(and2, saved, (59, 62, 67), 54)
chord(saved, 1.4, (36,48,60,64,67,72,76), 82); pad(saved, S["end"]+.05, (48, 60, 64, 67, 72), 66)
e = S["end"]+.05; seq(3, e, unt-.05, [76,79,84, 77,81,84, 79,74,71], 1.7, 60); chord(e, one-e, (45,57,60,64), 48); chord(one, qui-one, (41,53,57,60), 46); chord(qui, unt-qui-.1, (43,55,59,62), 42)   # lullaby
for p in (55, 60): note(2, p, e, unt-e-.1, 30)
mf = mido.MidiFile(ticks_per_beat=1000); tr = mido.MidiTrack(); mf.tracks.append(tr); tr.append(mido.MetaMessage("set_tempo", tempo=1000000))
for ch, pr in ((0, 45), (1, 0), (2, 48), (3, 10)): tr.append(mido.Message("program_change", channel=ch, program=pr)); tr.append(mido.Message("control_change", channel=ch, control=91, value=(50, 70, 80, 90)[ch]))
last = 0
for t_, on, ch, p, vel in sorted(ev): k = round(t_*1000); tr.append(mido.Message("note_on", channel=ch, note=p, velocity=vel, time=k-last)); last = k
mf.save("out/music.mid"); subprocess.run(["fluidsynth","-ni","-q","-g","0.7","-r",str(SR),"-F","out/music.wav","/usr/share/sounds/sf2/FluidR3_GM.sf2","out/music.mid"], check=True, stdout=subprocess.DEVNULL)
m = sf.read("out/music.wav", always_2d=True)[0][:N]; music[:len(m)] = m; music *= .62/np.abs(music).max()
env = np.convolve(np.abs(v), np.ones(int(.12*SR))/int(.12*SR), "same"); music *= (1-.5*np.clip(env/.06, 0, 1))[:, None]
hush = np.interp(np.arange(N)/SR, [L["look"]["end"]-.05, L["look"]["end"]+.12, D-.04, D, BITE-.14, BITE-.03, p0-.04, p0, unt-.08, unt], [1, .12, .12, 1, 1, 0, 0, 1, 1, 0]); mix += music*hush[:, None]
f = int(.03*SR); mix[-f:] *= np.linspace(1, 0, f)[:, None]; sf.write("out/raw.wav", mix/np.abs(mix).max()*.9, SR)
subprocess.run(["ffmpeg","-v","error","-y","-i","out/raw.wav","-af","loudnorm=I=-14:TP=-1.5:LRA=11","-ar","48000","out/mix.wav"], check=True)
