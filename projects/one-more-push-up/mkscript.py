#!/usr/bin/env python3
"""The script. Writes script.md (to read) and script.json (for voice.py). number after | = silence after the line, in seconds"""
import json,os
P=os.path.dirname(os.path.abspath(__file__))
T='''# THE BRIDGE
N: The bridge is falling. |.35
N: There are two hundred people on it. |.3
N: And you are underneath, with both hands flat on the concrete. |.35
N: Everybody else is running the other way. |.6
N: Don't worry. You have been practising for this for ten years. |.3
N: You just didn't know it was a bridge. |1.6
# ZERO
N: Ten years earlier, you cannot do one push-up. |.25
N: Not ten. Not five. One. |.35
coach: Push-ups! Begin! |.3
N: Your arms shake. Your nose touches the floor. And that is where you stay. |.4
coach: Zero. |.4
N: He writes it next to your name. Then he underlines it. |.3
N: Rex does forty. Rex laughs so hard that he has to lie down again. |.7
N: So that night, on your bedroom floor, you try again, with nobody looking. |.35
N: In a push-up, you lift about two thirds of your own body. Yours does not want to go. |.4
N: It takes four minutes. It is the ugliest push-up in history. But it is one. |.5
N: And then, from under the floor. |2.0
N: That is Mrs Oak, downstairs, with her broom. She is mostly cardigan, and she hates noise. |.4
N: So you make a rule. Tomorrow, two. The day after, three. One more, every day, and you never miss. |.6
# ONE MORE
N: Day ten. Ten push-ups. Mrs Oak knocks. |.5
N: Day thirty. Thirty push-ups. Mrs Oak knocks. |.5
N: Day forty-one. That is one more than Rex. And nobody knows. |.4
N: Day ninety. You are at a wedding. You do ninety, under the cake. |.5
N: Now, real muscles need days off. They grow while you rest. But you are nine, and nobody has told you. |.4
N: Day two hundred. You notice something strange. Mrs Oak is not knocking because she is angry. |.35
N: She knocks once for every push-up. |.4
N: She is counting. |.9
N: So the next night, you stop one short, just to see what happens. |1.8
N: One more. |.8
# THE FLOOR
N: Day three hundred and sixty-four. The night before the school test. |.3
N: Three hundred and sixty-one. Three hundred and sixty-two. Three hundred and sixty-three. |.3
N: And the floor says no. |1.7
oak: Three hundred and sixty-three. You owe me one. |.4
N: You do it on her rug. She counts it. Then she makes you a cup of tea. |.4
you: Tomorrow, I am going to show everybody! |.35
oak: Then they will clap. And the day they stop clapping, you will stop too. |.5
oak: Don't do it for the clapping. Do it for one more. |.7
N: The next morning. The same gym. The same clipboard. |.3
coach: Last year, zero. Begin! |.35
N: You could do three hundred and sixty-five. Your arms are begging you. |.4
N: You do one. |.3
N: One slow, perfect push-up. And then you stand up. |.35
rex: One! A whole year, for one! |.4
N: Everybody laughs. You laugh too. And that night, you go home, and you do the other three hundred and sixty-four. |.8
# TOO STRONG
N: Year three. Day one thousand. That is half a million push-ups so far. |.3
N: And now you have a problem. You open a jar, and there is no jar. |.5
N: You close a door, and you are holding the door. |.5
N: Your mum asks you to move the sofa. You forget that your uncle is on it. |.5
N: So you buy a very big hoodie, and you learn to be careful. |.6
N: Year five. Day one thousand, eight hundred and twenty-five. |.3
rexb: Let's arm wrestle! Come on, One! |.3
N: That is your name now. One. |.4
N: You let Rex win. It takes nine seconds, and it is the hardest thing you have done all day. |.4
N: And you have already done one thousand, eight hundred and twenty-five push-ups. |.8
# THE SILENCE
N: Year eight. Day two thousand, nine hundred. |.3
oak: My daughter has a spare room, across the river. It has no stairs. |.5
N: You carry her boxes down. All of them. At the same time. |.6
N: And that night, you lie down on your floor, and you listen. |2.0
N: Nothing. |.7
N: Nobody is counting. |.5
N: You look at the floor. You look at the bed. And you think, who would know? |1.0
N: And at ten o'clock, the telephone rings. |1.2
oak: Well? I'm waiting. |.6
N: You put the phone on the floor, and you begin. |.35
N: She counts every single one, until three hundred and twelve. And then she is snoring. |.5
N: You do not hang up. And you do not stop. |1.0
# THE LAST ONE
N: Day three thousand, six hundred and fifty. Ten years. |.35
N: By noon, you have done three thousand, six hundred and forty-nine. And then you stop. |.35
N: Because Mrs Oak is coming to count the last one herself. She is on the number nine bus. |.4
N: And the number nine bus goes over the old bridge. |.7
N: First, one bolt. |.5
N: Then, all of them. |.6
N: The road drops. Two hundred people scream. And everybody underneath starts to run. |.3
N: Rex runs. Coach runs. |.3
N: You take off your hoodie. |1.0
rexb: One! Get out of there! |.4
N: You walk under the bridge, and you put both hands flat on the concrete. |.4
N: In a push-up, you push the world away from you. This time, the world is on top. |1.0
N: It stops. |1.0
N: Your elbows shake. Your shoes sink into the ground. It is not going down. But it is not going up. |.4
N: You have six million push-ups in your arms, and they are not enough. |.8
N: And then, above your head, right through the concrete, you hear it. |2.0
oak: One more. |.8
N: So you do one more. |3.2
N: The bus rolls. The cars roll. Two hundred people, all the way to the other side. |.4
N: And only then, very gently, you put it down. |1.2
# ONE
N: Nobody says anything. Then Coach finds his voice. |.3
coach: How many can you do? |.6
big: One. |1.0
N: He finds a pen. He writes it next to your name. And then he underlines it. |.5
N: Rex does not laugh. He lies down on the grass, right there, and he starts from one. |.7
oak: Three thousand, six hundred and fifty. That is ten years. You can stop now. |.5
N: You think about it. You really do. |.8
N: And that night, on a bedroom floor. |.4
big: Three thousand, six hundred and fifty-one. |.5
N: And on the other end of the phone, somebody knocks. |1.8
N: You don't need ten years to start. You don't even need two. |.4
N: You need one. |.5'''
NAME={'N':'NARRATOR','oak':'MRS OAK','rexb':'REX','big':'YOU'};L=[];md=['# What If You Did 1 More Push-Up Every Day for 10 Years?\n']
for r in T.split('\n'):
    if r[0]=='#': md.append('\n#'+r);sec=r[2:];continue
    w,t=r.split(': ',1);t,g=t.rsplit(' |',1);L.append(dict(i=len(L),who=w,text=t,gap=float(g),sec=sec));md.append(f'{NAME.get(w,w.upper())}: {t}')
json.dump(dict(lines=L),open(P+'/script.json','w'),indent=1);open(P+'/script.md','w').write('\n'.join(md)+'\n');print(len(L),'lines',sum(len(l['text'].split()) for l in L),'words')
