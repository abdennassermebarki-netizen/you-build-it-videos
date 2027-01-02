"""voice.wav + timing.json -> out/mix.wav. Original music (MIDI, FluidR3 GM soundfont, MIT) + real CC0 Freesound recordings, each tied to something on screen."""
import json, subprocess, numpy as np, mido, soundfile as sf
from scipy.signal import butter, sosfilt, resample_poly
from edit import S, L, SHOT, DUR, cue
SR = 48000; N = int((DUR+.05)*SR); mix = np.zeros((N, 2)); music = np.zeros((N, 2))
subprocess.run(["ffmpeg","-v","error","-y","-i","voice.wav","-af","highpass=f=75,equalizer=f=190:t=q:w=1:g=2,equalizer=f=420:t=q:w=1.2:g=-2,equalizer=f=3600:t=q:w=1:g=2,deesser=i=0.35,highshelf=f=9500:g=1.5,acompressor=threshold=-20dB:ratio=2.6:attack=8:release=140:makeup=1.6,alimiter=limit=0.89","-ar","48000","voice_studio.wav"], check=True)
v = sf.read("voice_studio.wav")[0][:N]; v = np.pad(v, (0, N-len(v))); v /= np.abs(v).max(); mix += v[:, None]*.8
def out_t(clip, src, nth=0):                                   # when does this source moment appear on screen?
    return [a+(src-s0)/(s1-s0)*(min(b, DUR)-a) for a, b, c, s0, s1, *_ in SHOT if c == clip and s0 <= src <= s1][nth]
A, B, C, E, F = "5125497", "5135468", "5135472", "5135473", "5135469"
def fx(name, a, b, t, db, hp=120, pan=0):
    x, sr = sf.read(f"sfx/{name}.wav", always_2d=True); x = x.mean(1)[int(a*sr):int(b*sr)]; x = resample_poly(x, SR, sr); x = sosfilt(butter(2, hp, "hp", fs=SR, output="sos"), x)
    x /= np.abs(x).max()+1e-9; n = min(len(x)//4, int(.03*SR)); x[:n//3] *= np.linspace(0, 1, n//3); x[-n:] *= np.linspace(1, 0, n)
    i = max(0, int(t*SR)); x = x[:N-i]*10**(db/20); mix[i:i+len(x)] += x[:, None]*np.array([1-pan, 1+pan]); print(f"{name} {t:.2f}s {db}dB")
chew = [2.2, 2.7, 3.17, 3.7, 4.2, 4.65, 5.1]                   # single bites inside the cucumber recording
one = lambda k, t, db, pan=0: fx("379345", chew[k]-.09, chew[k]+.22, t-.09, db, 150, pan)
fx("137084", 0, .3, out_t(A, .85), -13)                        # his hand stops the bite
fx("418513", 2.3, 3.35, cue("bro","pushes")+.05, -17)          # the plate slides away
fx("322404", 0, .4, cue("alone","plate"), -19)                 # his own plate
one(3, out_t(E, 2.5), -11)                                     # first bite by himself
for k, st in enumerate((6.05, 6.45, 6.85)): one(k, out_t(B, st), -18)
one(4, out_t(F, 3.2), -13, .25); one(5, out_t(F, 3.55), -13, -.25)   # both eat side by side
bite = out_t(C, 3.45); one(3, bite, -8, -.25)                  # Dad takes the bite, in silence
if bite+.4 < S["payoff"]-.05: one(5, bite+.4, -13, -.25)
one(4, L["payoff"]["end"]+.12, -13, -.25)                      # Dad chewing, close-up
# music
fed, turn = cue("payoff","fed"), cue("end","turn"); ev = []
def note(ch, p, t, d, vel): ev.extend([(t, 1, ch, p, vel), (t+d, 0, ch, p, 0)])
def pizz(t0, t1, seq, b):
    for i in range(int((t1-t0)/b+.3)):
        p = seq[i % len(seq)]
        if p: note(0, p, t0+i*b, .2, 62 if p < 56 else 52)
def chord(t, d, ps, vel):
    for j, p in enumerate(ps): note(1, p, t+j*.055, d, vel-(j % 2)*4)
CM, FM, GM = [48,None,64,67,None,64,60,None], [53,None,65,69,None,65,60,None], [55,None,67,71,None,67,62,None]
a = .1; b = (S["tease"]-a)/8; pizz(a, S["tease"]-.05, CM, b)                               # playful while he refuses
b = (S["bro"]-S["tease"])/8; pizz(S["tease"], S["bro"]-.4, [57,None,64,69,None,64,57,None], b)   # curious: who?
b = (S["face"]-S["bro"])/9; pizz(S["bro"], S["face"]-.05, FM, b)
note(0, 43, L["face"]["end"]+.05, .22, 72); note(0, 36, L["face"]["end"]+.27, .3, 76)      # "bom bom" on the face
b = (S["alone"]-S["mom"])/8; pizz(S["mom"], S["alone"]-.05, GM, b)
b = (S["dad"]-S["alone"])/10; t = S["alone"]                                              # piano once he eats by himself
for i, p in enumerate([48,64,67,72,67, 53,65,69,72,69]): note(1, p, t+i*b, .55, 58 if i % 5 == 0 else 50)
b = (S["give"]-S["dad"])/12; t = S["dad"]                                                 # calmer, Dad is here
for i, p in enumerate([57,60,64,69,64,60, 55,59,62,67,62,59]): note(1, p-12 if i % 6 == 0 else p, t+i*b, .7, 50)
for p in (57, 60, 64): note(2, p, S["dad"], 6*b, 30)
for p in (55, 59, 62): note(2, p, S["dad"]+6*b, 6*b, 34)
for p in (55, 62, 67): note(2, p, S["give"], bite-S["give"]+.1, 46)                        # held breath that stops the moment Dad bites
p0 = S["payoff"]+.07; h = (fed-p0)/2
chord(p0, h, (41,53,60,65,69), 54); chord(p0+h, h, (43,55,59,65,67), 60); chord(fed, 1.6, (36,48,60,64,67,72,76), 80)
for p in (60, 65, 69): note(2, p, p0, h, 42)
for p in (59, 62, 67): note(2, p, p0+h, h, 52)
for p in (48, 60, 64, 67, 72): note(2, p, fed, S["end"]-fed+.05, 66)
e = S["end"]+.07; chord(e, turn-e, (41,53,60,65,69), 56); chord(turn, DUR-turn, (43,55,59,62,65), 58)   # ends unresolved: the first note of the video resolves it
for p in (53, 60, 65): note(2, p, e, turn-e, 40)
for p in (55, 59, 65): note(2, p, turn, DUR-turn-.03, 42)
mf = mido.MidiFile(ticks_per_beat=1000); tr = mido.MidiTrack(); mf.tracks.append(tr); tr.append(mido.MetaMessage("set_tempo", tempo=1000000))
for ch, pr in ((0, 45), (1, 0), (2, 48)): tr.append(mido.Message("program_change", channel=ch, program=pr)); tr.append(mido.Message("control_change", channel=ch, control=91, value=(50, 70, 80)[ch]))
last = 0
for t_, on, ch, p, vel in sorted(ev): k = round(t_*1000); tr.append(mido.Message("note_on", channel=ch, note=p, velocity=vel, time=k-last)); last = k
mf.save("out/music.mid"); subprocess.run(["fluidsynth","-ni","-q","-g","0.7","-r",str(SR),"-F","out/music.wav","/usr/share/sounds/sf2/FluidR3_GM.sf2","out/music.mid"], check=True, stdout=subprocess.DEVNULL)
m = sf.read("out/music.wav", always_2d=True)[0][:N]; music[:len(m)] = m; music *= .62/np.abs(music).max()
env = np.convolve(np.abs(v), np.ones(int(.12*SR))/int(.12*SR), "same"); music *= (1-.5*np.clip(env/.06, 0, 1))[:, None]
hush = np.interp(np.arange(N)/SR, [bite-.12, bite-.02, S["payoff"]-.03, S["payoff"]], [1, 0, 0, 1]); mix += music*hush[:, None]
f = int(.03*SR); mix[-f:] *= np.linspace(1, 0, f)[:, None]; sf.write("out/raw.wav", mix/np.abs(mix).max()*.9, SR)
subprocess.run(["ffmpeg","-v","error","-y","-i","out/raw.wav","-af","loudnorm=I=-14:TP=-1.5:LRA=11","-ar","48000","out/mix.wav"], check=True)
