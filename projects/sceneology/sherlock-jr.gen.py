import json
O=dict(dream=1100,world=1185,bike=2184,train=2318,boom=2296,truck=2278,tank=899)
s=lambda at,c,t,a,b,**o:[at,c,round(t-O[c],3),a,b]+([o] if o else [])
J={"speed":1.06,"key":["movie","kill","neck","screen","lions","sea","snow","nobody","water","rail","x-ray","broken","buster","keaton","train","bike","xray"],
"shots":[
 s("hook","dream",1140.9,[.53,.46,1.9],[.525,.43,2.3]),
 s("hook.then","boom",2299.8,[.62,.5,1.0],[.6,.6,1.25],speed=1.25,punch=1),
 s("game","train",2324.3,[.62,.5,1],[.64,.45,1.1],whip=1),
 s("game.really","bike",2213.2,[.52,.5,1],[.52,.45,1.15],punch=1),
 s("game.can","world",1269.5,[.47,.32,1.76],[.47,.34,2.0]),
 s("game.which","world",1235.2,[.55,.32,1.76],[.56,.38,2.1],punch=1),
 s("sleep","dream",1150.1,[.5,.45,1],[.5,.38,1.3]),
 s("sleep.and","dream",1106.2,[.6,.5,1],[.56,.48,1.05],whip=1),
 s("sleep.he#2","dream",1166.4,[.6,.4,1.6],[.56,.36,1.76]),
 s("cut","world",1187.9,[.5,.32,1.76],[.49,.36,2.0]),
 s("list","world",1198.3,[.51,.32,1.76],[.52,.42,2.2],punch=1),
 s("list.a#2","world",1210.8,[.51,.32,1.76],[.53,.4,2.1],punch=1),
 s("list.lions","world",1234.6,[.55,.32,1.76],[.55,.4,2.2],punch=1),
 s("list.he","world",1282.7,[.45,.32,1.76],[.45,.35,1.95],punch=1),
 s("list.lands","world",1284.1,[.42,.32,1.76],[.4,.4,2.0]),
 s("bike","bike",2187.0,[.6,.5,1],[.6,.45,1.12],whip=1),
 s("bike.the#2","bike",2191.25,[.34,.55,1.25],[.37,.55,1.5]),
 s("bike.he#2","bike",2198.6,[.5,.5,1],[.5,.4,1.25]),
 s("ride","bike",2207.0,[.5,.5,1],[.5,.38,1.4],punch=1),
 s("ride$+.02","bike",2203.05,[.25,.5,1],[.5,.5,1.3]),
 s("guess","bike",2214.6,[.52,.5,1],[.52,.48,1.15],whip=-1),
 s("guess.the#2","world",1246.6,[.42,.32,1.76],[.42,.35,1.95],punch=1),
 s("guess.the#3","world",1235.5,[.56,.34,1.8],[.56,.4,2.3],punch=1),
 s("no","tank",923.6,[.53,.42,1.2],[.53,.38,1.5]),
 s("no.just","tank",925.85,[.53,.5,1],[.53,.55,1.1],speed=.8),
 s("tank","tank",926.2,[.53,.55,1.4],[.53,.7,2.0],speed=.5,punch=1),
 s("tank.he","tank",930.35,[.37,.62,1.3],[.3,.66,1.6]),
 s("xray","bike",2200.0,[.5,.36,1.4],[.5,.3,1.9]),
 s("xray.an","tank",925.95,[.53,.55,1.5],[.53,.68,2.1],speed=.45,neg=1,punch=1),
 s("end","bike",2236.2,[.5,.4,1.1],[.5,.34,1.4]),
],
"tracker":[["game","WHICH STUNT","BROKE HIS NECK?","y"],["bike","IS IT THIS ONE?","MOTORCYCLE","y"],["guess.the#2","IS IT THIS ONE?","TRAIN","y"],["guess.the#3","IS IT THIS ONE?","LIONS","y"],["no","THE ANSWER","WAIT...","r"],["no.just","THE ANSWER","WATER","r"]],
"tracker_end":"xray.an","track_y":250,
"look":{"sat":1.0,"gain":1.12,"warm":1.04,"cool":.93,"curve":.35},
"music":[["hook","END","tense"]],
"track":[["mischief",0,"hook","guess$"],["isolation",8,"tank","xray$"],["mischief",0,"end","END"]],
"lines":[
{"id":"hook","text":"This man walked into a movie. Then it tried to kill him.","after":.15},
{"id":"game","text":"One of these stunts really broke his neck. Can you spot which one?","after":.25},
{"id":"sleep","text":"He falls asleep at work, in a cinema. And in his dream, he climbs into the screen.","after":.12},
{"id":"cut","text":"But every time he moves, the movie changes.","after":.15},
{"id":"list","text":"A busy street. A cliff. Lions. He dives into the sea, and lands in snow.","after":.3},
{"id":"bike","text":"Later, he rides on the front of a motorcycle. The driver falls off. He doesn't notice.","after":.12},
{"id":"ride","text":"So nobody is driving.","after":.5},
{"id":"guess","text":"So, was it the bike? The train? The lions?","after":.35},
{"id":"no","text":"No. It was this. Just water.","after":1.2},
{"id":"tank","text":"It threw him down, and his neck hit the rail. He got up, and ran.","after":.3},
{"id":"xray","text":"He had no idea. Years later, an X-ray showed a broken neck.","after":.35},
{"id":"end","text":"His name was Buster Keaton. And about a hundred years ago,","after":.05}],
"sfx":[
["433611",0,.6,"hook.then-.05",-14],["417992",.4,.9,"hook.then+.05",-60],["332661",0,.5,"hook.then+.05",-3,40],
["179349",0,1.4,"game",-9],["331895",2,3.3,"game.really",-14],["222468",0,.8,"game.can",-20],["270383",3.2,4.3,"game.one#2+.2",-13],
["164832",0,7,"sleep",-16],["402238",0,.8,"sleep.he#2",-12],
["346692",0,1.1,"cut+1.0",-9,60],["26792",2.8,4.2,"list",-10],["187381",2.7,3.7,"list.a#2",-12],["270383",3.2,4.4,"list.lions",-6],["222468",0,1.5,"list.he",-9],["187381",0,.9,"list.lands+.5",-10],
["331895",3,8,"bike",-15],["346692",0,1.1,"bike.falls+.2",-8,60],["331895",10,14,"bike.he#2",-14],
["425170",4,5.2,"ride$",-12],["331895",2,3.2,"guess",-14],["9922x",0,0,0,0],["28167",5.8,7.4,"guess.train+.1",-14],["270383",3.2,4.4,"guess.lions+.3",-11],
["417545",0,1.25,"no.just+.75",-3,60],["417992",.4,2.2,"tank.rail+.15",-11,60],["332661",0,.5,"tank.rail+.1",-6,40],["heartbeat",0,1.7,"xray.x-ray-.3",-6,30]]}
J["sfx"]=[x for x in J["sfx"] if x[0]!="9922x" and x[4]>-50]
J["sfx"]=[[("heartbeat",0,1.7,"xray.an",-6,30)[i] for i in range(6)] if x[0]=="heartbeat" else x for x in J["sfx"]]
# last shot runs exactly into the first one: same scene, same camera, continuous film
T=json.load(open("out/sherlock-jr/timing.json")) if __import__("os").path.exists("out/sherlock-jr/timing.json") else None
if T:
  l=[x for x in T["lines"] if x["id"]=="end"][0]; a=[t for w,t in l["words"] if w.lower()=="and"][0]-.06
  J["shots"].append(s("end.and","dream",1140.9-(T["duration"]-a),[.53,.5,1.55],[.53,.46,1.9]))
json.dump(J,open("shorts/sherlock-jr.json","w"),indent=1)
