#!/usr/bin/env python3
"""Voices for Five More Minutes with Kokoro (local, Apache-2.0). voice.py MODEL_DIR -> voice.wav; then timing.py time . voice.wav"""
import sys,os,json,subprocess,numpy as np,soundfile as sf,sherpa_onnx as so
D=sys.argv[1].rstrip('/')+'/';P=os.path.dirname(os.path.abspath(__file__));SR=24000
T=so.OfflineTts(so.OfflineTtsConfig(model=so.OfflineTtsModelConfig(kokoro=so.OfflineTtsKokoroModelConfig(model=D+'model.onnx',voices=D+'voices.bin',tokens=D+'tokens.txt',data_dir=D+'espeak-ng-data',dict_dir=D+'dict',lexicon=D+'lexicon-gb-en.txt',lang='en-gb'),num_threads=4),max_num_sentences=1))
# who: (speaker id, speed, pitch in semitones, gain)
CAST={'N':(26,1.2,0,1),'mum':(21,1.08,1,1),'you':(23,1.1,5,1),'teacher':(20,1.0,-3.5,1),'grandpa':(27,.94,-2,1)}
SP={5:.95,8:1.0,9:1.08,12:.9,13:.95,14:1.08,15:1.08,16:.98,17:.88,18:.86}  # slower for the quiet lines
SAY={12:'You blink',6:'Times up. Pens down!',8:'Top marks!',10:"Seven o'clock. Grandpas at the door... with cake."}
def trim(x,th=.01): # speech, plus up to 0.2 s of natural tail: soft endings (-k, -d) ring into the gap, timing stays the same
    i=np.where(np.abs(x)>th)[0];a=max(0,i[0]-240);return x[a:i[-1]+1200],x[a:i[-1]+4800]
def pitch(x,n):
    if not n: return x
    r=2**(n/12);q=subprocess.run(['ffmpeg','-v','error','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-af',f'asetrate={SR*r:.0f},aresample={SR},atempo={1/r:.5f}','-f','f32le','-'],input=x.astype(np.float32).tobytes(),capture_output=True,check=True).stdout
    return np.frombuffer(q,np.float32)
L=json.load(open(P+'/script.json'))['lines'];o=[np.zeros(int(.05*SR))]
for i,l in enumerate(L):
    s,v,n,g=CAST[l['who']];a=T.generate(SAY.get(i,l['text']).replace('"',''),sid=s,speed=SP.get(i,v));c,f=trim(np.array(a.samples));x=pitch(c,n);k=.13*g/np.sqrt(np.mean(x[np.abs(x)>.02]**2));y=np.tanh(pitch(f,n)*k);y[-480:]*=np.linspace(1,0,480)
    print(i,l['who'],round(len(x)/SR,2),l['text']);n=len(x)+int(l.get('gap',.12)*SR);o+=[np.pad(y,(0,n))[:n]]
sf.write(P+'/voice.wav',np.concatenate(o+[np.zeros(SR//2)]),SR)
