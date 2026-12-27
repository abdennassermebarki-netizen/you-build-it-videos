#!/usr/bin/env python3
"""Score for The Boy Who Borrowed Time: the ticking music box of the short, stretched into a film score. Timed to vo.json -> music.wav"""
import json,os,re
P=os.path.dirname(os.path.abspath(__file__));src=open(P+'/../five-more-minutes/music.py').read()
exec(src[:src.index("groove(0,E(3)")].replace('D=E(18)+4.1','D=E(60)+3.6').replace('__file__',"P+'/x'"))  # same instruments and tune
def ticks(a,b,step=.5,g=.28):
    for i in range(int((b-a)/step)): put(a+i*step,tick(i%2==0),g,.4*(-1)**i)
def chords(a,b,seq,g=.38):
    n=max(1,round((b-a)/4.5));d=(b-a)/n
    for i in range(n): c=seq[i%len(seq)];put(a+i*d,pad([c[0]-12]+c,d+.6),g)
def lull(a,b,notes,step,g=.2):
    t=a;i=0
    while t<b-.4: 
        if notes[i%len(notes)]: put(t,box(notes[i%len(notes)],1.8),g,.25*(-1)**i)
        t+=step;i+=1
MAJ=[[60,64,67],[57,60,64],[53,57,60],[55,59,62]];MIN=[[57,60,64],[53,57,60],[50,57,65],[52,56,59]];SAD=[76,None,72,None,69,71,67,None,64,None,69,None,72,71,None,None]
lull(.4,L(1)-.3,[67,72,76,79],.45);groove(L(1),L(6)+1.9,.8)                 # the boy
ticks(L(7),L(11),.5);chords(L(9),L(11),[[57,60,64]],.25)                    # the alarm
put(L(11)+.8,box(84,1.8),.3);chords(L(12),L(14)-.1,[[65,69,72],[60,64,69]],.3);ticks(L(12),L(14)-.1,.5,.2)
groove(L(14),L(16),.8,0);groove(L(16),E(17)+.1,1.0,2,dense=True);groove(L(18),E(18)+.5,.8,0)
chords(L(19),L(23),MIN,.28);ticks(L(19),L(23),.45,.3)                       # the test
groove(L(23),L(25),.8);groove(L(25),L(27)-.15,1.0,2,dense=True)             # top marks, then the floor goes
chords(L(27)+.2,L(32),MIN,.42);ticks(L(28),L(32),1,.3);lull(L(28),L(32),SAD,.9,.13)
chords(L(32),L(35),MAJ,.3);lull(L(32),L(35),[67,72,76,72,79,76,72,None],.55,.2)   # grandpa's theme
groove(L(36),L(38)-.1,.75);chords(L(38),L(39)+.6,[[65,69,72]],.3)
ticks(L(40),L(47),1,.26);chords(L(41),L(47),MIN,.38);lull(L(42),L(47),SAD,.85,.17) # after the blink
chords(L(47),L(49),[[57,60,64],[53,57,60]],.36);lull(L(47),L(49),SAD,.8,.16);chords(L(49),E(49)+.4,[[52,56,59]],.32)
chords(L(51),L(53)-.2,[[53,57,60],[55,59,62]],.36);lull(L(51),L(53)-.2,[72,None,76,None,79,None,81,79],.7,.17)
T0=E(53)+.06;put(T0,pad([48,60,64,67,72],2.5),.35);chords(L(54)-.2,L(57)-.3,MAJ,.3);lull(T0,L(57)-.3,[67,72,76,72,79,76,72,74],.5,.22)
ticks(L(57),L(59),.5,.24);groove(L(59),D-1.6,.9,0,dense=True)
for m in(48,60,64,67,72,84): put(D-1.5,box(m,2.4),.24)
d=y.copy()
for s,g in((.19,.22),(.31,.15),(.47,.09)): k=int(s*SR);d[k:]+=y[:-k,::-1]*g
n=int(D*SR);d=d[:n];d[-int(.6*SR):]*=np.linspace(1,0,int(.6*SR))[:,None];sf.write(P+'/music.wav',d/np.percentile(np.abs(d),99.95)*2.2,SR,subtype='FLOAT');print(f'music.wav {D:.1f} s')
