"""voice.wav + timing.json -> out/mix.wav. Original music (MIDI, FluidR3 GM soundfont, MIT) + real CC0 Freesound recordings, each tied to something on screen."""
import json, subprocess, numpy as np, mido, soundfile as sf
from scipy.signal import butter, sosfilt, resample_poly
from edit import S, L, SHOT, DUR, cue
SR = 48000; N = int((DUR+.05)*SR); mix = np.zeros((N, 2)); music = np.zeros((N, 2))
subprocess.run(["ffmpeg","-v","error","-y","-i","voice.wav","-af","highpass=f=75,equalizer=f=190:t=q:w=1:g=2,equalizer=f=420:t=q:w=1.2:g=-2,equalizer=f=3600:t=q:w=1:g=2,deesser=i=0.35,highshelf=f=9500:g=1.5,acompressor=threshold=-20dB:ratio=2.6:attack=8:release=140:makeup=1.6,alimiter=limit=0.89","-ar","48000","voice_studio.wav"], check=True)
v = sf.read("voice_studio.wav")[0][:N]; v = np.pad(v, (0, N-len(v))); v /= np.abs(v).max(); mix += v[:, None]*.8
def out_t(clip, src, nth=0):                                   # when does this source moment appear on screen?
    return [a+(src-s0)/(s1-s0)*(min(b, DUR)-a) for a, b, c, s0, s1, *_ in SHOT if c == clip and s0 <= src <= s1][nth]
A, B, C = "5125497", "5135468", "5135472"
def fx(name, a, b, t, db, hp=120, pan=0):
    x, sr = sf.read(f"sfx/{name}.wav", always_2d=True); x = x.mean(1)[int(a*sr):int(b*sr)]; x = resample_poly(x, SR, sr); x = sosfilt(butter(2, hp, "hp", fs=SR, output="sos"), x)
    x /= np.abs(x).max()+1e-9; n = min(len(x)//4, int(.03*SR)); x[:n//3] *= np.linspace(0, 1, n//3); x[-n:] *= np.linspace(1, 0, n)
    i = max(0, int(t*SR)); x = x[:N-i]*10**(db/20); mix[i:i+len(x)] += x[:, None]*np.array([1-pan, 1+pan]); print(f"{name} {t:.2f}s {db}dB")
chew = [2.2, 2.7, 3.17, 3.7, 4.2, 4.65, 5.1]                   # single bites inside the cucumber recording
one = lambda k, t, db, pan=0: fx("379345", chew[k]-.09, chew[k]+.22, t-.09, db, 150, pan)
fx("137084", 0, .3, cue("no","pushes")+.12, -15)               # his hand bats the bite away
fx("418513", 2.3, 3.35, cue("no","pushes",1)+.05, -17)         # the plate slides off
fx("322404", 0, .4, cue("alone","plate"), -19)                 # his own plate
one(3, out_t(B, 1.6), -11)                                     # his first bite
for k, st in enumerate((6.05, 6.45, 6.85)): one(k, out_t(B, st), -19)
bite = out_t(C, 3.45); one(3, bite, -8, -.25)                  # Dad takes the bite, in silence
for k, d in enumerate((.42, .84)): one((5, 0)[k], bite+d, -13, -.25) if bite+d < S["payoff"]-.05 else None
g = L["payoff"]["end"]
for k, d in enumerate((.1, .45)): one((4, 1)[k], g+d, -12, -.25)     # Dad chewing, close-up
one(3, out_t(B, 11.85), -14)
for k, d in enumerate((.12, .5)): one((5, 2)[k], L["end"]["end"]+d, -14, -.25)
# music
fed, turn = cue("payoff","fed"), cue("end","turn"); ev = []
def note(ch, p, t, d, vel): ev.extend([(t, 1, ch, p, vel), (t+d, 0, ch, p, 0)])
b = .29                                                       # playful pizzicato while he refuses
for i, p in enumerate([48,None,64,67,None,64,60,None, 53,None,65,69,None,65,60,None, 55,None,67,71]):
    if p and .1+i*b < S["face"]-.25: note(0, p, .1+i*b, .2, 62 if p < 56 else 52)
note(0, 43, L["face"]["end"]+.12, .25, 72); note(0, 36, L["face"]["end"]+.42, .3, 76)     # comic "bom bom" on the face
t = S["alone"]+.07
for i, p in enumerate([48,64,67,72,67,64, 53,65,69,72,69,65, 48,64,67,72,67,64, 55,67]):
    if t+i*b < S["give"]-.1: note(1, p, t+i*b, .55, 50 if i % 6 else 58); (note(0, p-12 if p > 60 else p, t+i*b, .2, 44) if i % 3 == 0 else None)
for p in (55, 62, 67): note(2, p, S["give"], bite-S["give"]+.1, 46)   # held breath that stops the moment Dad bites
def chord(t, d, ps, vel):
    for j, p in enumerate(ps): note(1, p, t+j*.055, d, vel-(j % 2)*4)
p0 = S["payoff"]+.07; h = (fed-p0)/2
chord(p0, h, (41,53,60,65,69), 54); chord(p0+h, h, (43,55,59,65,67), 60); chord(fed, 1.9, (36,48,60,64,67,72,76), 80)
for p in (60, 65, 69): note(2, p, p0, h, 42)
for p in (59, 62, 67): note(2, p, p0+h, h, 52)
for p in (48, 60, 64, 67, 72): note(2, p, fed, 1.75, 66)
e = S["end"]+.07; q = (turn-e)/3
chord(e, q, (45,57,60,64,72), 54); chord(e+q, q, (41,53,60,65,69), 54); chord(e+2*q, q, (43,55,59,62,71), 56); chord(turn, 2.2, (36,48,55,60,64,72), 64)
for i, ps in enumerate(((57,60,64),(53,60,65),(55,59,62))):
    for p in ps: note(2, p, e+i*q, q, 40)
for p in (48, 60, 64, 67): note(2, p, turn, 1.1, 46)
mf = mido.MidiFile(ticks_per_beat=1000); tr = mido.MidiTrack(); mf.tracks.append(tr); tr.append(mido.MetaMessage("set_tempo", tempo=1000000))
for ch, pr in ((0, 45), (1, 0), (2, 48)): tr.append(mido.Message("program_change", channel=ch, program=pr)); tr.append(mido.Message("control_change", channel=ch, control=91, value=(50, 70, 80)[ch]))
last = 0
for t_, on, ch, p, vel in sorted(ev): k = round(t_*1000); tr.append(mido.Message("note_on", channel=ch, note=p, velocity=vel, time=k-last)); last = k
mf.save("out/music.mid"); subprocess.run(["fluidsynth","-ni","-q","-g","0.7","-r",str(SR),"-F","out/music.wav","/usr/share/sounds/sf2/FluidR3_GM.sf2","out/music.mid"], check=True, stdout=subprocess.DEVNULL)
m = sf.read("out/music.wav", always_2d=True)[0][:N]; music[:len(m)] = m; music *= .62/np.abs(music).max()
env = np.convolve(np.abs(v), np.ones(int(.12*SR))/int(.12*SR), "same"); music *= (1-.5*np.clip(env/.06, 0, 1))[:, None]
hush = np.interp(np.arange(N)/SR, [bite-.12, bite-.02, S["payoff"]-.03, S["payoff"]], [1, 0, 0, 1]); mix += music*hush[:, None]
f = int(.35*SR); mix[-f:] *= np.linspace(1, 0, f)[:, None]; sf.write("out/raw.wav", mix/np.abs(mix).max()*.9, SR)
subprocess.run(["ffmpeg","-v","error","-y","-i","out/raw.wav","-af","loudnorm=I=-14:TP=-1.5:LRA=11","-ar","48000","out/mix.wav"], check=True)
