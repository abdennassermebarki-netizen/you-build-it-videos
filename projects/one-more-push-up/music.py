#!/usr/bin/env python3
"""Score for One More Push-Up, timed to vo.json -> music.wav. One theme that gains an instrument every chapter and drops out for the silence."""
import json,os,re
P=os.path.dirname(os.path.abspath(__file__));src=open(P+'/../five-more-minutes/music.py').read()
exec(src[:src.index("groove(0,E(3)")].replace('D=E(18)+4.1','D=E(97)+2.8').replace('__file__',"P+'/x'"))  # shared instruments
def drum(g=1): t=np.arange(int(.22*SR))/SR;return np.sin(2*np.pi*(46*t+9*(1-np.exp(-t*30))/1))*np.exp(-t*16)*g
def beat(a,b,g=.5,every=2):
    t=a;i=0
    while t<b-.05: put(t,drum(),g*(1 if i%2==0 else .65));t+=B*every/2;i+=1
def chords(a,b,seq,g=.36,step=4.4):
    n=max(1,round((b-a)/step));d=(b-a)/n
    for i in range(n): c=seq[i%len(seq)];put(a+i*d,pad([c[0]-12]+c,d+.6),g)
def lull(a,b,notes,step=.55,g=.2):
    t=a;i=0
    while t<b-.4:
        if notes[i%len(notes)]: put(t,box(notes[i%len(notes)],1.8),g,.25*(-1)**i)
        t+=step;i+=1
MAJ=[[60,64,67],[57,60,64],[53,57,60],[55,59,62]];MIN=[[57,60,64],[53,57,60],[50,57,65],[52,56,59]]
SAD=[76,None,72,None,69,71,67,None,64,None,69,None,72,71,None,None];ONE=[72,None,76,None,79,None,84,None,79,None,76,None]
# the bridge: drums under a dark chord, then the theme on the title
beat(.1,L(4)-.1,.75);chords(.1,L(4),MIN,.5,2.5);chords(L(4),E(5),[[57,60,64]],.4);groove(E(5)+.15,L(6)-.05,1.1,dense=True)
# zero
lull(L(6),L(8),[67,None,71,72],.5,.2);groove(L(8),L(9),.6,mel=False);chords(L(9),L(12),MIN,.32);groove(L(12),E(12)+.2,.8)
chords(L(13),W0:=L(15),MIN,.34);lull(L(13)+.4,L(15),SAD);beat(L(15),E(15)-1.0,.35);chords(L(15),E(15),[[53,57,60],[55,59,62]],.4,3)
put(E(15)-.4,box(84,1.8),.3);groove(L(17),L(19)-.2,.75)
# one more
groove(L(19),L(24)-.2,.95);groove(L(24),L(25)+.9,.6,mel=False);chords(L(25)+1,L(27),MAJ,.34);lull(L(26)-.1,L(27),ONE,.4)
chords(L(27),E(27),[[55,59,62]],.3);lull(L(28),E(28)+.8,[72,76,79],.3,.26)
# the floor
beat(L(29),E(30),.45);chords(L(29),L(31),MIN,.36);chords(L(33),L(37)-.2,MAJ,.34);lull(L(33),L(37)-.4,ONE)
groove(L(37),L(39),.75,mel=False);chords(L(39),L(40),MIN,.32);chords(L(40)+.2,L(42)-.1,[[53,57,60],[55,59,62]],.36,3)
groove(L(42),L(43),.7);chords(L(43),W0b:=L(43)+3,MIN,.3);groove(L(43)+3,E(43)+.6,1.0,dense=True)
# too strong
groove(L(44),L(49)-.3,1.0,2,dense=True);groove(L(49),L(51)-.1,.9,2);chords(L(51),L(53),MIN,.34);lull(L(51)+.2,L(53),SAD);groove(L(53),E(53)+.6,1.0,2,dense=True)
# the silence: the tune leaves with her
chords(L(54),L(57),MIN,.36);lull(L(54)+.4,L(57),SAD);chords(L(57),E(57)+.3,[[57,60,64]],.24)
chords(L(63),E(65)+.8,MAJ,.38);lull(L(63)+.3,E(65)+.8,ONE,.5,.24)
# the last one
groove(L(66),L(69)-.1,1.05,4,dense=True);chords(L(69),L(70),[[57,60,64]],.34);beat(L(71),L(74),.85,1);chords(L(71),L(74),MIN,.5,2.4)
chords(L(74),L(77),[[57,60,64],[53,57,60]],.42,3.5);beat(L(76),L(77),.6);beat(L(77),L(78)-.6,.8,1);chords(L(77),L(78)-.4,MIN,.5,3)
chords(L(79),L(81)-.1,MIN,.38);beat(L(79),L(81)-.3,.4,4)
# the last push: silence, then everything
chords(L(83)-.1,E(83)+.1,[[55,59,62]],.35);beat(E(83),E(83)+2.7,.9,1);chords(E(83),E(83)+2.7,[[53,57,60],[55,59,62]],.6,1.35);groove(E(83)+2.6,E(84)+.4,1.15,4,dense=True);beat(E(83)+2.6,E(84)+.3,.6)
chords(L(85),L(87),MAJ,.36);lull(L(85)+.2,L(86)+2,ONE)
# one
put(L(88)+.35,box(84,1.8),.3);chords(L(89),L(94)-.2,MAJ,.36);lull(L(89)+.3,L(94)-.4,ONE,.6)
chords(L(94),E(95)+.4,[[57,60,64],[53,57,60]],.3);groove(L(96)-.7,E(97)+.1,.95,dense=True);put(E(97)+.15,pad([48,60,64,67,72],2.4),.5);put(E(97)+.15,box(84,2.2),.35)
d=y.copy()
for s,g in((.19,.22),(.31,.15),(.47,.09)): k=int(s*SR);d[k:]+=y[:-k,::-1]*g
n=int(D*SR);d=d[:n];d[-int(.6*SR):]*=np.linspace(1,0,int(.6*SR))[:,None];sf.write(P+'/music.wav',d/np.percentile(np.abs(d),99.95)*2.2,SR,subtype='FLOAT');print(f'music.wav {D:.1f} s')
