"""Join the per-scene takes into voice.wav and write timeline.json (word times + sound cues).
usage: timeline.py <dir with takes, pick.json and asr_*.json>"""
import json,re,sys,subprocess,difflib,wave,os
import numpy as np
D,HERE=sys.argv[1],os.path.dirname(os.path.abspath(__file__)); SR=48000
marks=re.compile('[\u064b-\u0652\u0670\u0640]')
plain=lambda s:marks.sub('',s)
norm=lambda s:re.sub('[أإآ]','ا',re.sub('[^\u0621-\u064a0-9]','',plain(s))).replace('ة','ه').replace('ى','ي')
pick=json.load(open(f'{D}/pick.json')); GAP=.13; TEMPO=1.05; t=.04; scenes=[]; audio=[np.zeros(int(SR*t),'f4')]
YEARS=[(['ألفين','وستة','وعشرين'],'2026'),(['ألفين','وثلاثة','وعشرين'],'2023'),(['ألفين','وأربعة','وعشرين'],'2024')]
for s in json.load(open(f'{HERE}/narration.json')):
    k=pick[s['id']]; a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f"{D}/{s['id']}_{k}.wav",'-af',f'highpass=f=60,atempo={TEMPO}','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,'f4')
    e=np.convolve(np.abs(a),np.ones(960)/960,'same'); on=np.where(e>.012)[0]; i0,i1=max(0,on[0]-1500),min(len(a),on[-1]+4500); a=a[i0:i1].copy(); a*=.16/np.sqrt(np.mean(a[np.abs(a)>.01]**2))
    f=960; a[:f]*=np.linspace(0,1,f); a[-f:]*=np.linspace(1,0,f); off=i0/SR; dur=len(a)/SR
    src=[plain(x) for x in s['text'].split()]; asr=[(norm(w),x/TEMPO-off,y/TEMPO-off) for w,x,y in json.load(open(f"{D}/asr_{k}.json"))[s['id']]]
    # character-level alignment: every script letter takes the time of the matching heard letter
    A=''.join(norm(w) for w in src); B=''.join(w for w,_,_ in asr); tb=[x+(y-x)*j/len(w) for w,x,y in asr for j in range(len(w))]
    ka=[(0,0.)]+[(b.a+j,tb[b.b+j]) for b in difflib.SequenceMatcher(None,A,B,autojunk=False).get_matching_blocks() for j in range(b.size)]+[(len(A),dur-.08)]
    xs,ys=zip(*sorted(dict(ka).items())); pos=0; words=[]
    for w in src:
        n=len(norm(w)); words.append({'text':w,'start':round(t+float(np.interp(pos,xs,ys)),3),'end':round(t+float(np.interp(pos+n,xs,ys)),3)}); pos+=n
    for seq,y in YEARS:
        for i in range(len(words)-len(seq)+1):
            if [re.sub('[،.؟]','',x['text']) for x in words[i:i+len(seq)]]==seq:
                p=re.sub('[^،.؟]','',words[i+len(seq)-1]['text']); words[i:i+len(seq)]=[{'text':y+p,'start':words[i]['start'],'end':words[i+len(seq)-1]['end']}]; break
    scenes.append({'id':s['id'],'start':round(t,3),'end':round(t+dur,3),'words':words}); audio+=[a,np.zeros(int(SR*GAP),'f4')]; t+=len(a)/SR+int(SR*GAP)/SR
audio.append(np.zeros(int(SR*.02),'f4')); v=np.concatenate(audio); dur=round(len(v)/SR,2)
with wave.open(f'{HERE}/voice.wav','wb') as o: o.setnchannels(1);o.setsampwidth(2);o.setframerate(SR);o.writeframes((np.clip(v,-1,1)*32767).astype('<i2').tobytes())
sc={s['id']:s for s in scenes}
def at(i,w): return next(x['start'] for x in sc[i]['words'] if w in x['text'])
E=[(0.0,'sub_drop',.55),(0.05,'whoosh',.35),(at('hook','ممر'),'marker',.35),(at('hook','يهز'),'whoosh',.45),(at('hook','تجارة'),'radar_ping',.35),
 (at('where','قناة'),'pop',.4),(at('where','تمر')+.2,'whoosh',.45),(at('where','اليمن'),'pop',.4),(at('where','وجيبوتي'),'pop',.4),
 (at('island','جزيرة')-.5,'whoosh',.45),(at('island','جزيرة'),'stamp',.4),(at('island','تنازع'),'sub_drop',.45),(at('island','الحوثيون'),'pop',.4),(at('island','والقوات'),'pop',.4),
 (sc['bases']['start'],'whoosh',.4)]+[(at('bases',x),'pop',.42) for x in('أمريكا','وفرنسا','والصين','واليابان','وإيطاليا')]+[
 (at('oil','تسعة'),'stamp',.4),(at('oil','هجمات'),'sub_drop',.6),(at('oil','فهبط'),'data_tick',.4),(at('cape','حول')-.5,'whoosh',.5),(at('cape','حول')+.75,'shutter',.4),(at('cape','وقود'),'pop',.4),(at('cape','وكلفة'),'pop',.4),
 (sc['egypt']['start'],'whoosh',.45),(at('egypt','قناة')+.2,'shutter',.35),(at('egypt','سبعة'),'sub_drop',.5),(sc['now']['start'],'whoosh',.4),(at('now','أعلى'),'chime',.35),(at('now','لكنها'),'marker',.3),
 (sc['end']['start'],'whoosh',.45),(at('end','لا'),'sub_drop',.45),(at('end','اليمن'),'stamp',.4),(at('end','والقوى'),'stamp',.4),(at('end','والعالم'),'stamp',.5),(at('end','وإذا'),'whoosh',.45)]
json.dump({'duration':dur,'scenes':scenes,'events':[{'t':round(max(0,a),2),'sfx':b,'gain':c} for a,b,c in E]},open(f'{HERE}/timeline.json','w'),ensure_ascii=False,indent=1)
tpl=open(f'{HERE}/template.html',encoding='utf8').read(); open(f'{HERE}/index.html','w',encoding='utf8').write(tpl.replace('/*TIMELINE*/',open(f'{HERE}/timeline.json').read()))
print(dur,[(s['id'],s['start']) for s in scenes])
