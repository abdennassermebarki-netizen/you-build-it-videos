// What If You Did 1 More Push-Up Every Day for 10 Years? 1920x1080. Every cut hangs on vo.json.
import {cast,sets,overlays,props,pu,PU,broom,cup,board,recv} from '/project/cast.js';
import {inserts} from '/project/inserts.js';
export default function(vo){
  const lines=vo.lines,L=i=>lines[i].start,E=i=>lines[i].end;
  const W=(i,w,n=0)=>{const q=lines[i].words.filter(q=>q[0].toLowerCase().replace(/[^a-z']/g,'').startsWith(w));if(!q[n])throw Error(`line ${i}: no word ${w}`);return q[n][1];};
  const dur=E(97)+2.8,S=[],add=(start,s)=>S.push({...s,start:Math.max(0,start-(start?.05:0))});
  const EYE=id=>1.235*(cast[id].scale||1);
  const solo=(id,set,x,z,d,act,o={})=>{const h=EYE(id)+(o.y||0)-(o.low||0),{p=.1,dx=.12,y,low,side=[],lk=0,roll=0,...r}=o,a=d>1.8?.2:.03;return{set,dof:d<1.4?6:d<2.1?4:1.5,cam:[{t:0,pos:[x+dx,h+.08,z+d],at:[x+lk,h-a,z],fov:36,roll},{pos:[x+dx*.8,h+.06,z+d*(1-p)],at:[x+lk,h-a,z],fov:36,roll}],actors:[{id,pos:[x,z],...(y!=null?{y}:{}),act},...side],...r};};
  const cam=(p,a,p2,a2,fov=38,o={})=>[{t:0,pos:p,at:a,fov},{pos:p2||p,at:a2||a,fov,...o}];
  // push-ups seen from the front: the body sinks through the floor line while the hands stay put
  const fp=(id,x,z,{per=1.2,n=30,t0=0,face='flat',lowest=.08,stay}={})=>{const s=cast[id].scale*.0162,sh=.52*1.62*cast[id].scale,hi=.285*cast[id].scale/.74,k=(h,t,pop,f)=>{const j=h-sh,u=-(0.03-j)/s;return{t,pop,pose:'armsOut',jump:j,hL:[-26,u],hR:[26,u],gL:'open',gR:'open',lift:0,...(f?{face:f}:{})};};
    const act=[k(hi,0,.01,face)];if(stay)act[0]=k(stay,0,.01,face);else for(let i=0;i<n;i++)act.push(k(lowest,t0+i*per+.02,per*.42),k(hi,t0+(i+.5)*per,per*.42));return{id,pos:[x,z],act};};
  const low=(set,x,z,d,o={})=>({set,dof:3,cam:cam([x+.25,.34,z+d],[x,.42,z],[x+.2,.32,z+d*.9],[x,.42,z],38),...o});
  const side=(who,pos,per,o={})=>({type:'pushup',id:o.id||'pu'+who,args:[who,o.face||'flat'],pos,motion:pu(o.d||PU(per,o.t0||0)),...(o.rot?{rot:o.rot}:{})});
  const beats=(ts,n='thud',g=.8)=>ts.map(t=>({t,n,g})),day=n=>({type:'dayc',t:0,n});
  const NT={amb:1.8,tint:'#e2daf6',wash:'rgba(50,30,150,.12)'},N={mood:'night',light:NT};
  const house=(per,ts,o={})=>({set:'house',light:{amb:1.7,pow:2.6},cam:cam([.3,2.25,o.z||7.4],[0,2.15,0],[.3,2.25,(o.z||7.4)*.95],[0,2.15,0],36),props:[side(o.who||'you',[.45,2.25,.45],per,{d:o.d})],actors:[{id:'oak',pos:[.45,.35],act:o.oak||[{t:0,pose:'idle',face:'flat',hR:[14,-78],gR:'fist',prop:broom},...ts.flatMap(t=>[{t:t-.12,hR:[14,-94],pop:.09},{t:t+.02,hR:[14,-80],pop:.12}])]}],sfx:beats(ts,'thud',.75),over:[{type:'knock',t:0,at:ts,x:.5+.088*7.4/(o.z||7.4),y:.5+.055*7.4/(o.z||7.4),up:true},...(o.over||[])]});
  const deck=(y,o={})=>({type:'deck',id:'dk',pos:[0,y,0],...o}),HANDS={hL:[-24,-99],hR:[24,-99],gL:'open',gR:'open',feet:'stand'},DY=1.74;
  const hold=(d,act,o={})=>({set:'under',hand:.2,cam:cam([.35,1.0,d],[0,1.12,0],[.3,.98,d*.93],[0,1.14,0],38),props:[deck(DY)],actors:[{id:'big',pos:[0,0],act:act.map((k,i)=>({...(i?{}:HANDS),...k}))}],...o});
  const ringN=[0,.09,.18,.27,.36,.45,.54,.63].map(t=>({t,n:'ding',g:.45}));

  // ---- THE BRIDGE
  add(0,{id:'falling',insert:'bridge',scared:true,y0:0,y:[[.1,44,.7]],tilt:.03,quake:7,fall:true,zoom:[1.15,1.3],at:[0,-20],sfx:[{t:.1,n:'crack',g:1.2},{t:.5,n:'crunch'},{t:1.0,n:'thud'}]});
  add(L(1),{id:'two hundred',insert:'bridge',scared:true,y0:44,y:[[0,54,2]],tilt:.03,quake:6,zoom:[2.1,2.25],at:[-60,-110],fall:true,sfx:[{t:.2,n:'crack',g:.8}]});
  add(L(2),{id:'underneath',insert:'bridge',scared:true,y0:54,y:[[.0,58,.3]],quake:5,zoom:[1.3,2.3],at:[0,30],hero:{},dust:.05,sfx:[{t:.1,n:'thud',g:1}]});
  add(W(2,'both'),{id:'palms',insert:'palms',shake:3,sfx:[{t:0,n:'crunch',g:.7}]});
  add(L(3),{id:'running',set:'under',hand:.8,cam:cam([0,.9,4.6],[0,.95,0],[0,.9,4.3]),props:[deck(DY+.5)],actors:[['coach',3.4,.6,-4.6],['zoe',-1.6,1.0,4.8],['rexb',-3.8,.4,3.6],['mum',1.2,-.2,-4.8]].map(([id,x,z,x1])=>({id,pos:[x,z],move:[{t:.05,pos:[x1,z+.6],pop:3.0,ease:'lin'}],act:[{t:0,pose:'panic',feet:'walk',face:'scared',yaw:Math.sign(x1)*.7,pace:20}]})),sfx:[0,.18,.36,.54,.72,.9].map(t=>({t,n:'step',g:.8}))});
  add(L(4),{id:"don't worry",...hold(2.9,[{t:0,face:'closed'},{t:W(4,'you')-L(4),face:'smug'}])});
  add(W(4,'for',1),{id:'ten years',...hold(1.55,[{t:0,face:'smug'}],{dof:5,cam:cam([.12,1.35,1.55],[0,1.26,0],[.1,1.33,1.4],[0,1.27,0],36)})});
  add(L(5),{id:'a bridge',...hold(1.55,[{t:0,face:'smug'},{t:W(5,'bridge')-L(5),face:'flat',look:[0,-2]}],{dof:5,cam:cam([-.12,1.3,1.75],[0,1.27,0],[-.1,1.28,1.6],[0,1.28,0],36)})});
  add(E(5)+.15,{id:'title',insert:'count',from:0,to:3650,d:.9,top:'1 MORE PUSH-UP',sub:'EVERY DAY. 10 YEARS.',sfx:[0,.12,.24,.36,.48,.6,.72,.84].map(t=>({t,n:'tick',g:1.2})).concat([{t:.92,n:'pop',g:1.2}])});

  // ---- ZERO
  const G=(act,o={})=>solo('you','gym',0,.2,2.6,act,o);
  add(L(6),{id:'you, nine',...G([{t:0,pose:'behind',face:'worried'},{t:1.2,look:[1.3,0]}])});
  add(W(6,'cannot'),{id:'flat out',...low('gym',0,.3,2.0),actors:[fp('you',0,.3,{stay:.03,face:'worried'})]});
  add(L(7),{id:'not ten',insert:'count',from:10,to:1,at:.1,d:W(7,'one')-L(7)-.1,bg:['#e0402f','#e8553f'],sfx:[{t:W(7,'not')-L(7),n:'pop'},{t:W(7,'not',1)-L(7),n:'pop'},{t:W(7,'one')-L(7),n:'thud',g:.7}]});
  const line=(o={})=>[['rex',-1.3],['zoe',1.15],['ada',2.3],['sam',-2.45]].map(([id,x],i)=>({id,pos:[x,-.6+(i%2)*.15],act:[{t:0,pose:i%2?'idle':'hips',face:i?'flat':'smug'},...(o.act?[o.act(i)]:[])]}));
  add(L(8),{id:'begin',...solo('coach','gym',.4,-.7,2.3,[{t:0,pose:'hips',face:'flat'},{t:.15,pose:'pointR',face:'yell',lean:4}],{shake:[{t:W(8,'begin')-L(8),a:.02,d:.4}],sfx:[{t:0,n:'ding'}]})});
  add(L(9),{id:'shake',...low('gym',0,.3,1.9),shake:[{t:.1,a:.012,d:1.2}],actors:[fp('you',0,.3,{stay:.2,face:'yell'})]});
  add(W(9,'your',1),{id:'nose',...low('gym',0,.3,1.6,{roll:3}),actors:[{...fp('you',0,.3,{face:'closed',lowest:-.04,n:1,per:1.6})}],sfx:[{t:.6,n:'thud',g:.6}]});
  S[S.length-1].actors[0].act.pop();
  add(W(9,'and'),{id:'where you stay',set:'gym',cam:cam([.3,1.3,3.9],[0,.5,-.2],[.3,1.3,4.3]),props:[side('you',[.15,0,.7],1,{d:()=>.02})],actors:line()});
  add(L(10),{id:'zero',...solo('coach','gym',.4,-.7,1.4,[{t:0,pose:'idle',face:'flat',hL:[-17,-33],gL:'fist',prop:board}])});
  add(L(11)-.1,{id:'clipboard 0',insert:'clip',val:'0',w:.2,under:W(11,'underlines')-L(11)+.1,sfx:[{t:.2,n:'crunch',g:.35},{t:W(11,'underlines')-L(11)+.1,n:'whoosh',g:.6}]});
  add(L(12),{id:'rex forty',set:'gym',cam:cam([-1,.7,2.7],[-1,.45,0],[-1,.68,2.4]),props:[side('rex',[-1,0,.2],.45,{face:'smug'})],over:[{type:'num',t:.25,v:40,x:.76,y:.27}],sfx:[{t:.25,n:'pop'}]});
  add(W(12,'laughs'),{id:'laughs',...solo('rex','gym',-1,.2,1.7,[{t:0,pose:'hips',face:'happy',tilt:-7,talk:.8},{t:.35,tilt:7},{t:.7,tilt:-7},{t:1.05,tilt:7}])});
  add(W(12,'lie')-.15,{id:'lies down',set:'gym',cam:cam([0,1.1,3.7],[-.2,.55,0]),props:[side('rex',[-1.1,0,.6],1,{d:()=>0,face:'happy'})],actors:line().slice(1).map(a=>({...a,act:[{t:0,pose:'hips',face:'happy'}]})).concat([{id:'you',pos:[.3,.1],act:[{t:0,pose:'behind',face:'sad'}]}]),sfx:[{t:.05,n:'thud',g:.6}]});
  add(L(13),{id:'that night',set:'bedroom',...N,cam:cam([.7,1.5,3.2],[.1,.7,-.2],[.6,1.4,2.9],[.1,.65,-.2]),actors:[{id:'you',pos:[.2,.1],act:[{t:0,pose:'hips',face:'flat',look:[0,1.6]}]}]});
  add(W(13,'you'),{id:'nobody looking',...low('bedroom',.2,.3,1.8,N),actors:[fp('you',.2,.3,{stay:.06,face:'angry'})]});
  add(L(14),{id:'two thirds',set:'bedroom',...N,cam:cam([.2,.6,2.5],[.2,.35,.2],[.2,.55,2.2],[.2,.35,.2]),props:[side('you',[.2,0,.3],1,{d:t=>.12+.06*Math.sin(t*22)*Math.min(1,t)})],over:[{type:'num',t:W(14,'two')-L(14),v:'2/3 of you',s:120,x:.72,y:.2,col:'#ffc629'}],sfx:[{t:W(14,'two')-L(14),n:'pop'}]});
  add(W(14,'yours'),{id:'does not want',...low('bedroom',.2,.3,1.35,N),shake:[{t:0,a:.01,d:2}],actors:[fp('you',.2,.3,{stay:.12,face:'yell'})]});
  add(L(15),{id:'four minutes',set:'bedroom',...N,cam:cam([.35,1.1,3.0],[.1,.5,0],[.3,1.0,2.7],[.1,.45,0]),props:[side('you',[.2,0,.3],1,{d:t=>Math.min(1,.1+t*.3)+.03*Math.sin(t*26),face:'angry'})]});
  add(W(15,'but'),{id:'it is one',insert:'one',sfx:[{t:0,n:'pop'},{t:.1,n:'sparkle',g:.8}]});
  const k16=[.35,.75,1.15];
  add(L(16),{id:'under the floor',...low('bedroom',.2,.3,1.3,N),actors:[{...fp('you',.2,.3,{stay:.05,face:'relief'})}]});
  add(E(16)+.1,{id:'knocks',...low('bedroom',.2,.3,1.3,N),actors:[{id:'you',pos:[.2,.3],act:[{...fp('you',.2,.3,{stay:.05,face:'scared'}).act[0]},{t:.9,look:[0,1.8]}]}],shake:k16.map(t=>({t:t-.1,a:.02,d:.2})),sfx:beats(k16.map(t=>t-.1))});
  add(L(17),{id:'house',...house(1.6,[.5,.95,1.4],{who:'you',d:()=>.05,over:[]})});
  add(W(17,'she'),{id:'mostly cardigan',...solo('oak','flat',.1,-.5,2.3,[{t:0,pose:'crossed',face:'flat'}])});
  add(W(17,'and'),{id:'hates noise',...solo('oak','flat',.1,-.5,1.3,[{t:0,pose:'crossed',face:'flat',look:[0,-2]},{t:.5,face:'angry'}])});
  add(L(18),{id:'the rule',insert:'rule',t:[W(18,'so')-L(18)+.2,W(18,'two')-L(18),W(18,'three')-L(18),W(18,'one')-L(18)],sfx:[W(18,'two'),W(18,'three'),W(18,'one')].map(t=>({t:t-L(18),n:'pop'})).concat([1,2,3,4,5,6].map(i=>({t:W(18,'one')-L(18)+i*.14,n:'tick',g:1})))});
  add(W(18,'never')-.15,{id:'never miss',...solo('you','bedroom',.2,.2,1.4,[{t:0,pose:'hips',face:'flat'},{t:.3,face:'smug',pose:'pointUp'}],N)});

  // ---- ONE MORE
  const kn=i=>{const a=W(i,'knocks')-.05;return[a,a+.22];};
  add(L(19),{id:'day ten',...low('bedroom',.2,.3,1.9,{over:[day(10)]}),actors:[fp('you',.2,.3,{per:.9,face:'worried'})],sfx:[{t:0,n:'pop'}]});
  add(W(19,'mrs'),(()=>{const t0=W(19,'mrs')-.05;return{id:'knock 10',...house(.9,kn(19).map(t=>t-t0),{over:[day(10)]})};})());
  add(L(20),{id:'day thirty',...low('bedroom',.2,.3,1.6,{over:[day(30)]}),mood:'golden',actors:[fp('you',.2,.3,{per:.75,face:'flat'})],sfx:[{t:0,n:'pop'}]});
  add(W(20,'mrs'),(()=>{const t0=W(20,'mrs')-.05;return{id:'knock 30',...house(.75,kn(20).map(t=>t-t0),{z:6.4,over:[day(30)]})};})());
  add(L(21),{id:'forty-one',set:'bedroom',mood:'dusk',cam:cam([.2,.75,2.7],[.15,.4,.2],[.2,.7,2.4]),props:[side('you',[.2,0,.3],.65)],over:[day(41)],sfx:[{t:0,n:'pop'}]});
  add(W(21,'that'),{id:'more than rex',insert:'count',from:40,to:41,at:.5,d:.1,top:'REX: 40',sub:'YOU',bg:['#7a3fb0','#8649bd'],sfx:[{t:.6,n:'ding'}]});
  add(W(21,'and'),{id:'nobody knows',...solo('you','classroom',.8,-.95,1.35,[{t:0,pose:'idle',face:'flat',look:[-1.2,0]},{t:.5,look:[1.2,0]},{t:.9,look:[0,0],face:'smug'}])});
  add(L(22),{id:'wedding',set:'party',cam:cam([.4,1.4,4.2],[0,1.0,-.4],[.3,1.35,3.9]),props:[{type:'cakeTable',id:'ct',pos:[0,0,-.3]}],actors:[{id:'mum',pos:[-1.75,-.9],act:[{t:0,pose:'idle',face:'happy',yaw:.3}]},{id:'uncle',pos:[1.75,-.9],act:[{t:0,pose:'cheer',face:'happy',yaw:-.3}]},{id:'zoe',pos:[2.4,.2],act:[{t:0,pose:'idle',face:'sweet',yaw:-.4}]}],over:[day(90)],sfx:[{t:0,n:'pop'}]});
  add(W(22,'you',1),{id:'under the cake',set:'party',cam:cam([.1,.45,2.4],[0,.42,-.3],[.1,.42,2.1]),props:[{type:'cakeTable',id:'ct',pos:[0,0,-.3],act:[0,1,2,3,4].flatMap(i=>[{t:i*.6+.01,pos:[0,.015,-.3],pop:.06},{t:i*.6+.12,pos:[0,0,-.3],pop:.1}])},side('you',[0,0,-.25],.6)],over:[day(90)],sfx:[0,.6,1.2].map(t=>({t,n:'step'}))});
  add(L(23),{id:'days off',...solo('you','bedroom',.2,.2,2.4,[{t:0,pose:'hips',face:'flat'},{t:.6,hL:[-28,-66],hR:[28,-66],gL:'fist',gR:'fist',face:'smug'}],{over:[]})});
  add(W(23,'they'),{id:'grow at rest',set:'bed',light:{amb:1.7,pow:2.6,sky:'#e6e8ff'},hand:.15,cam:cam([.05,.84,2.1],[0,.84,0],[.04,.86,1.9],[0,.86,0],36),actors:[{id:'you',pos:[0,.12],noBlob:true,act:[{t:0,pose:'behind',face:'relief',tilt:-6}]}],over:[{type:'zzz',t:0,x:.6}]});
  add(W(23,'but'),{id:'you are nine',...low('bedroom',.2,.3,1.5),actors:[fp('you',.2,.3,{per:.7,face:'smug'})]});
  add(L(24),{id:'day 200',set:'bedroom',mood:'dusk',cam:cam([.35,.9,2.9],[.1,.45,.1],[.3,.8,2.5],[.1,.4,.1]),props:[side('you',[.2,0,.3],.8)],over:[day(200)],sfx:[{t:0,n:'pop'}]});
  add(W(24,'you'),{id:'something strange',...low('bedroom',.2,.3,1.25,{mood:'dusk'}),actors:[{id:'you',pos:[.2,.3],act:[{...fp('you',.2,.3,{stay:.275,face:'worried'}).act[0]},{t:.4,look:[1.3,1.4]}]}]});
  add(W(24,'mrs'),{id:'not angry',...solo('oak','flat',.1,-.5,1.7,[{t:0,pose:'idle',face:'flat',look:[0,-2],hR:[16,-60],gR:'fist',prop:broom},{t:1.2,face:'sweet'}],{mood:'dusk'})});
  {const a=L(25),p=.62,n=Math.ceil((E(25)+.35-a)/p),ts=[...Array(n)].map((_,i)=>.28+i*p);add(a,{id:'one each',...house(p,ts,{z:6.6,d:t=>.5-.5*Math.cos((t-.28)/p*6.283),over:[day(200)]})});}
  add(L(26)-.05,{id:'counting',...solo('oak','flat',.1,-.5,1.15,[{t:0,pose:'idle',face:'sweet',look:[0,-2],talk:0},{t:.7,face:'smile',tilt:4}],{mood:'dusk',hand:.1})});
  add(L(27),{id:'one short',...low('bedroom',.2,.3,1.7,{over:[day(201)]}),mood:'dusk',actors:[fp('you',.2,.3,{per:.8,n:1,face:'flat'})]});
  add(W(27,'just'),{id:'to see',...low('bedroom',.2,.3,1.25),mood:'dusk',hand:.08,actors:[{id:'you',pos:[.2,.3],act:[{...fp('you',.2,.3,{stay:.275,face:'smug'}).act[0]},{t:.9,look:[0,1.8]}]}]});
  add(E(27)+.45,{id:'one knock',...house(1,[.5],{d:()=>1,z:6.6,oak:[{t:0,pose:'hips',face:'flat',look:[0,-2],hR:[14,-78],gR:'fist',prop:broom},{t:.38,hR:[14,-94],pop:.09},{t:.52,hR:[14,-80],pop:.12}]})});
  add(L(28),{id:'one more',...low('bedroom',.2,.3,1.35,{mood:'dusk'}),actors:[fp('you',.2,.3,{per:1.3,n:1,t0:.35,face:'smile'})],sfx:[{t:1.0,n:'pop'}]});

  // ---- THE FLOOR
  add(L(29),{id:'one year',insert:'cal',from:200,to:364,d:1.6,sfx:[0,.2,.4,.6,.8,1,1.2,1.4].map(t=>({t,n:'tick',g:1}))});
  add(W(29,'the'),{id:'night before',set:'bedroom',...N,cam:cam([.7,1.4,3.2],[.1,.5,0],[.6,1.2,2.8],[.1,.45,0]),props:[side('you',[.2,0,.3],.7)],over:[day(364)]});
  add(L(30),{id:'361',...low('bedroom',.2,.3,1.8,N),actors:[fp('you',.2,.3,{per:1.5})],over:[{type:'num',t:0,v:361}],sfx:[{t:.02,n:'thud',g:.4}]});
  add(W(30,'three',1),{id:'362',...low('bedroom',.2,.3,1.5,{...N,roll:2}),actors:[fp('you',.2,.3,{per:1.5})],over:[{type:'num',t:0,v:362}],sfx:[{t:.2,n:'crack',g:.5}]});
  add(W(30,'three',2),{id:'363',...low('bedroom',.2,.3,1.2,N),actors:[{...fp('you',.2,.3,{per:1.6,n:1})}],shake:[{t:.4,a:.02,d:1}],over:[{type:'num',t:0,v:363}],sfx:[{t:.5,n:'crack',g:.8},{t:1.0,n:'crack',g:1}]});
  add(L(31),{id:'floor says no',set:'bedroom',...N,cam:cam([.2,.5,1.4],[.2,.45,.3],[.2,.45,1.15],[.2,.42,.3],36),actors:[{id:'you',pos:[.2,.3],act:[{...fp('you',.2,.3,{stay:.275,face:'flat'}).act[0]},{t:.6,face:'scared',pop:.1}]}]});
  add(E(31),{id:'crash',set:'flat',cam:[{t:0,pos:[.3,1.35,3.4],at:[.1,1.5,-.2],fov:40},{t:.35,pos:[.3,1.3,3.3],at:[.1,1.0,-.2],fov:40,ease:'in'},{pos:[.3,1.25,3.1],at:[.1,.85,-.2],fov:40}],shake:[{t:0,a:.03,d:.3},{t:.34,a:.07,d:.7}],props:[{type:'hole',id:'ho',pos:[.1,2.58,-.1]},{type:'rubble',id:'ru',pos:[.1,2.3,0],act:[{t:.04,pos:[.1,0,0],pop:.36}]},{...side('you',[.1,2.2,.25],1,{d:t=>t<.36?1:Math.max(0,.0)}),act:[{t:.02,pos:[.1,.02,.25],pop:.34}]}],actors:[{id:'oak',pos:[-1.2,-.35],act:[{t:0,pose:'idle',face:'scared',hR:[12,-50],gR:'fist',prop:cup},{t:.8,face:'flat',yaw:.3}]}],sfx:[{t:0,n:'crunch',g:1.4},{t:.05,n:'crack',g:1.3},{t:.34,n:'thud',g:1.5},{t:.5,n:'crunch',g:.6}]});
  add(L(32),{id:'you owe me one',...solo('oak','flat',-1.0,-.3,1.5,[{t:0,pose:'idle',face:'flat',yaw:.25,look:[.9,1.3],hR:[12,-50],gR:'fist',prop:cup}])});
  add(W(32,'you'),{id:'look up',set:'flat',cam:cam([.2,.55,1.9],[.1,.4,.1],[.2,.5,1.7]),props:[{type:'rubble',id:'ru',pos:[.1,0,0]}],actors:[fp('you',.1,.25,{stay:.05,face:'worried'})]});
  add(L(33),{id:'on her rug',set:'flat',cam:cam([.2,1.0,3.3],[-.1,.7,-.1],[.2,.95,3.0]),props:[{type:'rubble',id:'ru',pos:[.1,0,-.2]},{type:'hole',id:'ho',pos:[.1,2.58,-.1]},side('you',[.3,0,.5],1.1)],actors:[{id:'oak',pos:[-1.0,-.35],act:[{t:0,pose:'pointUp',face:'smile',yaw:.3}]}],sfx:[{t:.9,n:'pop'}]});
  add(W(33,'then'),{id:'tea',set:'flat',cam:cam([.1,1.15,2.8],[-.1,.85,-.5],[.1,1.1,2.6]),actors:[{id:'oak',pos:[-.6,-.6],act:[{t:0,pose:'idle',face:'sweet',yaw:.25,hR:[10,-50],gR:'fist',prop:cup}]},{id:'you',pos:[.45,-.4],act:[{t:0,pose:'idle',face:'sweet',yaw:-.2,hR:[10,-50],gR:'fist',prop:cup}]}]});
  add(L(34),{id:'show everybody',...solo('you','flat',.45,-.4,1.7,[{t:0,pose:'idle',face:'smug'},{t:.5,pose:'cheer',face:'happy'}])});
  add(L(35),{id:'they will clap',...solo('oak','flat',-.6,-.6,2.0,[{t:0,pose:'idle',face:'flat',yaw:.2,hR:[10,-50],gR:'fist',prop:cup},{t:1.4,face:'sweet'}])});
  add(W(35,'and'),{id:'clap stops',set:'flat',dof:2,cam:cam([-.95,1.35,1.0],[.4,.85,-.5],[-.9,1.3,.85],[.42,.86,-.5],38),actors:[{id:'oak',pos:[-.75,-.1],act:[{t:0,pose:'idle',back:true}]},{id:'you',pos:[.45,-.8],act:[{t:0,pose:'behind',face:'happy',yaw:-.2},{t:1.0,face:'worried',look:[-.8,-.8]}]}]});
  add(L(36),{id:'for one more',...solo('oak','flat',-.6,-.6,1.2,[{t:0,pose:'idle',face:'sweet',yaw:.15,hands:0},{t:W(36,'do')-L(36),tilt:4}],{hand:.1,p:.14})});
  add(L(37),{id:'same gym',set:'gym',cam:cam([.5,1.6,4.6],[0,.95,-.6],[.4,1.5,4.2]),actors:[...line(),{id:'you',pos:[-.05,-.1],act:[{t:0,pose:'behind',face:'flat'}]},{id:'coach',pos:[3.1,-.2],act:[{t:0,pose:'hips',face:'flat',yaw:-.5}]}],over:[day(365)]});
  add(W(37,'the',2),{id:'same clipboard',insert:'clip',val:'',w:99,old:'0'});
  add(L(38),{id:'begin again',...solo('coach','gym',.4,-.7,1.6,[{t:0,pose:'idle',face:'flat',hL:[-17,-33],gL:'fist',prop:board},{t:W(38,'begin')-L(38),face:'yell',pose:'pointR',prop:null}])});
  add(L(39),{id:'could do 365',...G([{t:0,pose:'behind',face:'flat'}],{p:.2}),over:[{type:'num',t:W(39,'three')-L(39),v:365,x:.8,y:.26,col:'#ffc629'}],sfx:[{t:W(39,'three')-L(39),n:'pop'}]});
  add(W(39,'your'),{id:'begging',...low('gym',0,.3,1.4),shake:[{t:0,a:.006,d:2}],actors:[fp('you',0,.3,{stay:.275,face:'worried'})]});
  add(L(40),{id:'do one',...low('gym',0,.3,1.9),actors:[fp('you',0,.3,{per:2.6,n:1,t0:.5,face:'closed'})]});
  add(L(41),{id:'perfect',set:'gym',hand:.1,cam:cam([.1,.55,2.7],[.1,.42,.2],[.1,.52,2.4]),props:[side('you',[.1,0,.3],2.6,{t0:.05})]});
  add(W(41,'and'),{id:'stand up',...G([{t:0,pose:'crouch',face:'flat'},{t:.3,pose:'idle',face:'smug',feet:'stand',drop:0}],{d:0})});
  add(L(42),{id:'rex one',...solo('rex','gym',-1.3,-.6,1.5,[{t:0,pose:'pointR',face:'happy'},{t:1.0,pose:'cheer',tilt:7}])});
  add(L(43),{id:'everybody laughs',set:'gym',cam:cam([.2,1.3,3.7],[0,.85,-.4],[.2,1.25,3.5]),actors:[...line().map((a,i)=>({...a,act:[{t:0,pose:i%2?'cheer':'hips',face:'happy',tilt:i%2?6:-6,talk:.6},{t:.4,tilt:i%2?-6:6},{t:.8,tilt:i%2?6:-6}]})),{id:'you',pos:[-.05,.1],act:[{t:0,pose:'behind',face:'flat'}]}]});
  add(W(43,'you'),{id:'you laugh too',...G([{t:0,pose:'behind',face:'flat'},{t:.35,face:'happy',pose:'idle'}]),});
  add(W(43,'and'),{id:'go home',set:'bedroom',...N,cam:cam([.6,1.3,3.1],[.1,.5,0],[.5,1.1,2.7],[.1,.42,0]),props:[side('you',[.2,0,.3],.42)]});
  add(W(43,'the'),{id:'other 364',...low('bedroom',.2,.3,1.6,N),actors:[fp('you',.2,.3,{per:.42,face:'smug'})],over:[{type:'num',t:0,v:t=>Math.min(364,1+Math.floor(t*190)),x:.8,y:.25,col:'#ffc629'}],sfx:[0,.2,.4,.6,.8,1,1.2,1.4,1.6].map(t=>({t,n:'tick',g:1.1}))});

  // ---- TOO STRONG
  add(L(44),{id:'day 1000',...low('bedroom',.2,.3,2.1,{over:[day('1,000')]}),actors:[fp('mid',.2,.3,{per:.55,face:'smug'})],sfx:[{t:0,n:'pop'}]});
  add(W(44,'that'),{id:'half a million',insert:'count',from:66795,to:500500,d:1.3,top:'SO FAR',sfx:[0,.15,.3,.45,.6,.75,.9,1.05,1.2].map(t=>({t,n:'tick',g:1.1})).concat([{t:1.3,n:'ding'}])});
  add(L(45),{id:'a problem',...solo('mid','kitchen',0,-.35,1.7,[{t:0,pose:'idle',face:'flat',hL:[-8,-46],hR:[8,-46]}],{props:[{type:'jug',id:'jg',pos:[.3,.8,-.02]}]})});
  add(W(45,'you',1),{id:'jar',insert:'jar',at:W(45,'and',1)-W(45,'you',1)+.12,sfx:[{t:W(45,'and',1)-W(45,'you',1)+.12,n:'crack',g:1.2},{t:W(45,'and',1)-W(45,'you',1)+.14,n:'pop'}]});
  add(E(45)+.0,{id:'no jar',...solo('mid','kitchen',0,-.35,1.4,[{t:0,pose:'shrug',face:'worried'}],{})});
  add(L(46),{id:'door',set:'flat',mood:'golden',cam:cam([.35,1.2,3.2],[.1,1.0,-.6],[.35,1.2,3.0]),props:[{type:'frame0',id:'f0',pos:[.35,0,-1.2]},{type:'leaf',id:'lf',pos:[.35,0,-1.12],act:[{t:W(46,'holding')-L(46)-.25,pos:[.62,.12,.0],rot:[0,-.2,-.12],pop:.2}]}],actors:[{id:'mid',pos:[-.35,-.5],act:[{t:0,pose:'pointR',gR:'fist',face:'flat'},{t:W(46,'holding')-L(46),pose:'pointR',hR:[30,-50],gR:'fist',face:'worried'}]}],sfx:[{t:.5,n:'door'},{t:W(46,'holding')-L(46)-.25,n:'crunch',g:1}]});
  add(L(47),{id:'move the sofa',set:'living',cam:cam([.3,1.45,3.4],[-.1,.95,-.6],[.3,1.4,3.2]),actors:[{id:'mum',pos:[-1.3,-.9],act:[{t:0,pose:'pointR',face:'sweet',yaw:.4}]},{id:'mid',pos:[.5,-.8],act:[{t:0,pose:'hips',face:'smug',yaw:-.2}]}]});
  add(W(47,'you',1),{id:'uncle on it',set:'living',cam:cam([.2,1.5,4.7],[.1,1.5,-.7],[.2,1.45,4.4],[.1,1.52,-.7],42),props:[{type:'sofa',id:'sf',pos:[.2,1.12,-.6]}],actors:[{id:'mid',pos:[.2,-.55],act:[{t:0,...HANDS,hL:[-32,-96],hR:[32,-96],drop:10,face:'smug'},{t:W(47,'uncle')-W(47,'you',1),face:'worried',look:[0,-2]}]},{id:'uncle',pos:[.2,-.5],y:1.36,size:.82,noBlob:true,act:[{t:0,pose:'sit',face:'scared'}]},{id:'mum',pos:[-1.75,-.8],act:[{t:0,pose:'panic',face:'scared',yaw:.4}]}],sfx:[{t:0,n:'whoosh'},{t:W(47,'uncle')-W(47,'you',1),n:'pop'}]});
  add(L(48),{id:'hoodie',...solo('midh','street',0,.2,2.7,[{t:0,pose:'armsOut',face:'smug'},{t:1.0,pose:'behind'}])});
  add(W(48,'and'),{id:'careful',...solo('midh','kitchen',0,-.35,1.7,[{t:0,pose:'idle',face:'closed',hR:[8,-52],gR:'point',prop:cup},{t:.8,face:'worried'}])});
  add(L(49),{id:'day 1825',insert:'count',from:1000,to:1825,d:1.1,top:'DAY',bg:['#e8894a','#f09a5c'],sfx:[0,.15,.3,.45,.6,.75,.9].map(t=>({t,n:'tick',g:1.1})).concat([{t:1.1,n:'pop'}])});
  const arm=(a,b,o={})=>({set:'yard',cam:cam([.1,1.35,o.z||2.9],[0,1.0,-.2],[.1,1.3,(o.z||2.9)*.93],[0,1.0,-.2]),props:[{type:'desk2',id:'d2',pos:[0,0,.12]}],actors:[{id:'rexb',pos:[-.5,-.2],size:.92,act:a},{id:'midh',pos:[.5,-.2],act:b},...(o.more||[{id:'zoe',pos:[-1.5,-1.3],act:[{t:0,pose:'cheer',face:'happy'}]},{id:'sam',pos:[1.55,-1.3],act:[{t:0,pose:'idle',face:'flat'}]}])],...o.x});
  add(L(50),{id:'arm wrestle',...arm([{t:0,pose:'hips',face:'smug',yaw:.3},{t:.4,pose:'idle',hR:[26,-58],gR:'fist'}],[{t:0,pose:'behind',face:'flat',yaw:-.2}])});
  add(L(51),{id:'your name',...solo('midh','yard',.62,-.2,1.5,[{t:0,pose:'behind',face:'flat'},{t:W(51,'one')-L(51),face:'smile'}])});
  add(L(52),{id:'let rex win',...arm([{t:0,pose:'idle',face:'angry',hR:[31,-58],gR:'fist',yaw:.2},{t:1.4,hR:[33,-53],pop:1.5}],[{t:0,pose:'idle',face:'closed',hL:[-31,-60],gL:'fist',yaw:-.2,talk:0},{t:1.4,hL:[-29,-54],pop:1.5}],{z:2.4,x:{shake:[{t:0,a:.008,d:2}]}})});
  add(W(52,'and'),{id:'hardest thing',...solo('midh','yard',.62,-.2,1.25,[{t:0,pose:'behind',face:'worried',sweat:1},{t:1.0,face:'closed'}],{shake:[{t:0,a:.006,d:3}]})});
  add(L(53),{id:'already done',...low('bedroom',.2,.3,1.9,{over:[day('1,825')]}),actors:[fp('mid',.2,.3,{per:.4,face:'smug'})]});
  add(W(53,'one'),{id:'1825 so far',...low('bedroom',.2,.3,1.4),actors:[fp('mid',.2,.3,{per:.4,face:'smug'})],over:[{type:'num',t:0,v:t=>Math.min(1825,Math.floor(t*900)).toLocaleString('en-GB'),x:.86,y:.18,s:130,col:'#ffc629'}],sfx:[0,.2,.4,.6,.8,1,1.2,1.4,1.6,1.8].map(t=>({t,n:'tick',g:1.1}))});

  // ---- THE SILENCE
  add(L(54),{id:'day 2900',...solo('oak','flat',-.4,-.5,2.5,[{t:0,pose:'idle',face:'sad',yaw:.1}],{mood:'dusk',over:[day('2,900')],props:[{type:'boxes',id:'bx',pos:[.75,0,-.7]}]})});
  add(L(55),{id:'no stairs',set:'flat',mood:'dusk',cam:cam([.35,1.35,3.0],[0,.95,-.5],[.3,1.3,2.7]),props:[{type:'boxes',id:'bx',pos:[1.35,0,-1.0]}],actors:[{id:'oak',pos:[-.5,-.5],act:[{t:0,pose:'idle',face:'sweet',yaw:.3}]},{id:'midh',pos:[.5,-.4],act:[{t:0,pose:'behind',face:'flat',yaw:-.3},{t:1.2,face:'worried'}]}]});
  add(W(55,'it'),{id:'oak alone',...solo('oak','flat',-.5,-.5,1.3,[{t:0,pose:'clasp',face:'sad'},{t:.8,face:'sweet'}],{mood:'dusk',hand:.1})});
  add(L(56),{id:'boxes',set:'street',mood:'golden',cam:cam([.1,1.5,4.6],[0,1.5,0],[.1,1.45,4.3]),props:[{type:'boxes',id:'bx',pos:[-1.2,1.62,.3],act:[{t:.02,pos:[.7,1.62,.3],pop:E(56)-L(56)+.8}]}],actors:[{id:'midh',pos:[-1.2,.25],move:[{t:.02,pos:[.7,.25],pop:E(56)-L(56)+.8}],act:[{t:0,...HANDS,feet:'walk',pace:8,face:'flat'}]},{id:'oak',pos:[1.75,-.2],act:[{t:0,pose:'behind',face:'flat',yaw:-.4},{t:W(56,'all')-L(56),face:'scared'}]}],sfx:[.2,.6,1,1.4,1.8].map(t=>({t,n:'step'}))});
  add(L(57),{id:'you listen',set:'bedroom',...N,hand:.1,cam:cam([.4,1.4,3.3],[.1,.4,0],[.3,1.1,2.8],[.1,.35,0]),props:[side('mid',[.2,0,.3],1,{d:()=>0})]});
  add(W(57,'and',1),{id:'ear to floor',...low('bedroom',.2,.3,1.3,{...N,hand:.05}),actors:[{id:'mid',pos:[.2,.3],act:[{...fp('mid',.2,.3,{stay:-.02,face:'flat'}).act[0]},{t:.8,look:[0,1.8]}]}]});
  add(E(57)+.6,{id:'empty flat',set:'house',hand:.05,mood:'night',light:{amb:1.3},cam:cam([.3,2.25,7.2],[0,2.15,0],[.3,2.0,6.2],[0,1.75,0],36),props:[side('mid',[.45,2.25,.45],1,{d:()=>0})]});
  add(L(59),{id:'nobody counting',...low('bedroom',.2,.3,1.15,{...N,hand:.05}),actors:[fp('mid',.2,.3,{stay:-.02,face:'sad'})]});
  add(L(60),{id:'the floor',...solo('mid','bedroom',.2,.1,2.3,[{t:0,pose:'idle',face:'flat',look:[0,1.8]}],{...N,over:[day('2,901')]})});
  add(W(60,'you',1),{id:'the bed',set:'bedroom',...N,cam:cam([-.3,1.25,1.9],[-1.95,.5,-.9],[-.6,1.2,1.4],[-1.95,.5,-.9]),});
  add(W(60,'and'),{id:'who would know',...solo('mid','bedroom',.2,.1,1.2,[{t:0,pose:'think',face:'flat',look:[-1.2,.3]},{t:.9,face:'worried',look:[0,1.4]}],{...N,hand:.08})});
  add(L(61),{id:'ten o\'clock',...solo('mid','bedroom',.2,.1,1.6,[{t:0,pose:'behind',face:'closed'},{t:W(61,'telephone')-L(61),face:'scared',look:[1.2,1]}],{...N})});
  add(W(61,'telephone')+.1,{id:'phone rings',set:'bedroom',...N,cam:cam([.45,.55,1.75],[.35,.12,.5],[.42,.45,1.45],[.35,.12,.5],36),props:[{type:'tele',id:'te',pos:[.35,0,.5],act:[0,.12,.24,.36,.48,.6,.72,1.2,1.32,1.44,1.56].map((t,i)=>({t:t+.01,rot:[0,.3,i%2?.07:-.07],pos:[.35,.02,.5],pop:.06}))}],sfx:[...ringN,...ringN.map(q=>({...q,t:q.t+1.15}))]});
  add(L(62)-.1,{id:"I'm waiting",...solo('oak','living',.4,-.7,1.7,[{t:0,pose:'hips',face:'flat',hR:[17,-68],gR:'fist',prop:recv},{t:.9,face:'smug'}],{...N})});
  add(L(63),{id:'phone on floor',set:'bedroom',...N,cam:cam([.2,.7,2.6],[.05,.35,.2],[.2,.6,2.3]),props:[{type:'tele',id:'te',pos:[-.95,0,.4]},side('mid',[.35,0,.3],1.0,{t0:.9,face:'smile'})],sfx:[{t:.2,n:'step'}]});
  add(L(64),{id:'she counts',...solo('oak','living',.4,-.7,1.9,[{t:0,pose:'idle',face:'sweet',hR:[17,-68],gR:'fist',prop:recv,talk:.4},{t:.5,talk:.1},{t:.9,talk:.5},{t:1.3,talk:0}],{...N,over:[{type:'num',t:.2,v:t=>Math.min(312,Math.floor(t*150)),x:.8,y:.24,col:'#ffc629'}]})});
  add(W(64,'and'),{id:'snoring',...solo('oak','living',.4,-.7,1.35,[{t:0,pose:'idle',face:'relief',tilt:10,hR:[17,-64],gR:'fist',prop:recv}],{...N,over:[{type:'zzz',t:0,x:.63}]})});
  add(L(65),{id:'do not hang up',set:'bedroom',...N,hand:.08,cam:cam([-.5,.5,1.75],[-.35,.25,.3],[-.35,.42,1.6],[-.1,.27,.3]),props:[{type:'tele',id:'te',pos:[-.95,0,.4]},side('mid',[.4,0,.2],1.1,{face:'smile'})]});
  add(W(65,'and'),{id:'do not stop',set:'bedroom',...N,hand:.08,cam:cam([.3,1.2,3.0],[.05,.45,0],[.3,1.4,3.7],[.05,.6,0]),props:[{type:'tele',id:'te',pos:[-.95,0,.4]},side('mid',[.4,0,.2],1.1,{face:'smile'})],over:[{type:'num',t:.5,v:'2,901',x:.8,y:.24,col:'#ffc629'}],sfx:[{t:.5,n:'pop',g:.8}]});

  // ---- THE LAST ONE
  add(L(66),{id:'3650',insert:'count',from:2901,to:3650,d:1.5,top:'DAY',sub:'10 YEARS',sfx:[0,.15,.3,.45,.6,.75,.9,1.05,1.2,1.35].map(t=>({t,n:'tick',g:1.1})).concat([{t:1.5,n:'ding'}])});
  add(L(67),{id:'by noon',...low('bedroom',.2,.3,2.2,{}),actors:[fp('big',.2,.3,{per:.4,face:'smug'})],over:[{type:'num',t:.3,v:t=>Math.min(3649,1200+Math.floor(t*1150)).toLocaleString('en-GB'),x:.84,y:.2,s:150,col:'#ffc629'}],sfx:[.3,.5,.7,.9,1.1,1.3,1.5,1.7,1.9,2.1].map(t=>({t,n:'tick',g:1.1}))});
  add(W(67,'and'),{id:'you stop',...low('bedroom',.2,.3,1.6,{}),actors:[fp('big',.2,.3,{stay:.375,face:'smile'})]});
  add(L(68),{id:'oak on the bus',set:'bus',cam:cam([.35,1.25,1.7],[0,1.05,-.8],[.3,1.2,1.5]),actors:[{id:'oak',pos:[0,-.62],y:.1,act:[{t:0,pose:'sit',face:'sweet'}]},{id:'zoe',pos:[-1.45,-.65],y:.2,act:[{t:0,pose:'sit',face:'flat'}]},{id:'uncle',pos:[1.5,-.65],y:.04,act:[{t:0,pose:'sit',face:'flat'}]}]});
  add(W(68,'she'),{id:'number nine',insert:'bridge',cracks:false,zoom:[2.3,2.4],at:[-165,-190],sky:['#3f97e8','#d9f0fa']});
  add(L(69),{id:'old bridge',insert:'bridge',cracks:false,zoom:[1.12,1.2],at:[0,-20]});
  add(L(70),{id:'one bolt',insert:'bolt',pop:W(70,'one')-L(70)+.3,sfx:[{t:0,n:'crack',g:.6},{t:W(70,'one')-L(70)+.35,n:'snap',g:1.3}]});
  add(L(71),{id:'all bolts',insert:'bolt',many:true,pop:.25,sfx:[.3,.46,.62,.78].map(t=>({t,n:'snap',g:1.2})).concat([{t:.9,n:'crunch',g:1.2}])});
  add(L(72),{id:'drops',insert:'bridge',scared:true,y0:0,y:[[.1,34,.3]],tilt:.03,quake:14,qe:1.6,fall:true,zoom:[1.15,1.25],at:[0,-20],shake:1,sfx:[{t:.1,n:'crack',g:1.3},{t:.42,n:'thud',g:1.4}]});
  add(W(72,'two'),{id:'scream',set:'bus',hand:1,shake:[{t:0,a:.03,d:2}],cam:cam([.2,1.2,1.9],[0,1.05,-.8],[.2,1.15,1.7],[0,1.05,-.8],40),actors:[{id:'oak',pos:[0,-.62],y:.1,act:[{t:0,pose:'sit',face:'flat'}]},{id:'zoe',pos:[-1.2,-.65],y:.2,act:[{t:0,pose:'panic',face:'yell'}]},{id:'uncle',pos:[1.2,-.65],y:.04,act:[{t:0,pose:'panic',face:'yell'}]}]});
  add(W(72,'and'),{id:'run',insert:'bridge',scared:true,y0:34,y:[[0,46,1.6]],tilt:.02,quake:6,fall:true,run:true,zoom:[1.45,1.55],at:[0,60],sfx:[0,.15,.3,.45,.6,.75,.9].map(t=>({t,n:'step',g:.9}))});
  const runner=(id,x)=>({set:'under',hand:.8,cam:cam([0,1.05,2.9],[0,1.05,0]),props:[deck(2.6)],actors:[{id,pos:[-x,0],move:[{t:.02,pos:[x,.2],pop:1.5,ease:'lin'}],act:[{t:0,pose:'panic',feet:'walk',face:'scared',yaw:Math.sign(x)*.7,pace:22}]}],sfx:[0,.18,.36,.54].map(t=>({t,n:'step',g:.9}))});
  add(L(73),{id:'rex runs',...runner('rexb',1.7)});add(W(73,'coach'),{id:'coach runs',...runner('coach',-1.7)});
  add(L(74),{id:'hoodie still on',...solo('bigh','under',0,.6,2.3,[{t:0,pose:'behind',face:'flat',look:[0,-2]},{t:.5,hL:[-14,-36],hR:[14,-36],gL:'fist',gR:'fist',look:[0,0]}],{hand:.15})});
  add(W(74,'hoodie')+.15,{id:'arms',...solo('big','under',0,.6,2.0,[{t:0,pose:'cheer',face:'closed',pop:.1},{t:.3,pose:'idle',hL:[-22,-32],hR:[22,-32],gL:'fist',gR:'fist',face:'flat'}],{hand:.12,p:.16,over:[{type:'flash',t:0,d:.18}],sfx:[{t:0,n:'whoosh',g:1.2},{t:.1,n:'thud',g:.8}]})});
  add(L(75),{id:'get out',...solo('rexb','under',2.4,1.0,1.6,[{t:0,pose:'panic',face:'yell',yaw:-.4},{t:.6,pose:'pointR',yaw:.2}],{hand:.6})});
  add(L(76),{id:'walk under',set:'under',cam:cam([.5,.7,4.4],[0,1.2,0],[.4,.65,3.7],[0,1.25,0],40),props:[deck(2.75,{act:[{t:.3,pos:[0,2.35,0],pop:1.8}]})],actors:[{id:'big',pos:[.1,2.2],move:[{t:0.02,pos:[0,0],pop:2.0,ease:'lin'}],act:[{t:0,pose:'walk',back:true,pace:7}]}],sfx:[.1,.55,1,1.45].map(t=>({t,n:'step',g:1})).concat([{t:.6,n:'crack',g:.6}])});
  add(W(76,'and'),{id:'hands up',set:'under',shake:[{t:.75,a:.02,d:.5}],cam:cam([.35,.95,2.7],[0,1.2,0],[.3,.95,2.5],[0,1.22,0]),props:[deck(2.1,{act:[{t:.3,pos:[0,DY,0],pop:.45}]})],actors:[{id:'big',pos:[0,0],act:[{t:0,pose:'idle',face:'flat',look:[0,-2]},{t:.25,...HANDS,face:'closed'}]}],sfx:[{t:.75,n:'thud',g:1.2}]});
  add(L(77),{id:'push the world',set:'bedroom',light:{amb:2},cam:cam([.2,.6,2.5],[.2,.4,.2],[.2,.55,2.2]),props:[side('big',[.2,0,.3],1.6)]});
  add(W(77,'this'),{id:'world on top',insert:'bridge',scared:true,y0:58,quake:3,tilt:0,hero:{},zoom:[3.4,1.2],at:[0,20],sfx:[{t:.1,n:'whoosh',g:.6}]});
  add(L(78)-.35,{id:'it stops',insert:'bridge',scared:true,y0:58,quake:9,qe:.35,hero:{},dust:.02,zoom:[1.9,2.0],at:[0,10],sfx:[{t:.02,n:'thud',g:1.6}]});
  add(L(79),{id:'elbows',...hold(1.9,[{t:0,face:'yell'}],{shake:[{t:0,a:.01,d:2},{t:.6,a:.01,d:2}]})});
  add(W(79,'your',1),{id:'shoes sink',set:'under',cam:cam([.3,.4,1.5],[0,.15,0],[.28,.36,1.35],[0,.13,0],36),actors:[{id:'big',pos:[0,0],act:[{t:0,...HANDS,face:'yell'},{t:.4,jump:-.05,pop:.9}]}],sfx:[{t:.3,n:'crunch',g:.9}]});
  add(W(79,'it'),{id:'not down',insert:'bridge',scared:true,y0:58,quake:3,hero:{},zoom:[1.3,1.36],at:[0,0]});
  add(W(79,'but'),{id:'not up',...hold(1.35,[{t:0,face:'closed',sweat:1}],{dof:5,cam:cam([.1,1.33,1.35],[0,1.27,0],[.08,1.32,1.2],[0,1.28,0],36),shake:[{t:0,a:.008,d:3}]})});
  add(L(80),{id:'six million',insert:'count',from:500500,to:6663074,d:1.4,top:'PUSH-UPS SO FAR',bg:['#2f2a72','#383287'],sfx:[0,.15,.3,.45,.6,.75,.9,1.05,1.2,1.35].map(t=>({t,n:'tick',g:1}))});
  add(W(80,'and'),{id:'not enough',...hold(1.5,[{t:0,face:'sad',sweat:1},{t:.9,face:'closed',tilt:5}],{dof:5,cam:cam([-.1,1.3,1.5],[0,1.25,0],[-.08,1.29,1.38],[0,1.25,0],36),shake:[{t:0,a:.008,d:3}],props:[deck(DY,{act:[{t:.5,pos:[0,DY-.05,0],pop:1}]})]})});
  add(L(81),{id:'you hear',...hold(1.3,[{t:0,face:'closed',sweat:1,tilt:5}],{dof:6,hand:.06,cam:cam([.05,1.3,1.3],[0,1.25,0],[.04,1.3,1.1],[0,1.26,0],36)})});
  const k81=[.45,.85,1.25];
  add(E(81)+.2,{id:'three knocks',set:'bus',hand:.2,cam:cam([.25,.75,1.3],[.05,.55,-.8],[.22,.72,1.15],[.05,.55,-.8],36),actors:[{id:'oak',pos:[0,-.62],y:.1,act:[{t:0,pose:'sit',face:'flat',hR:[15,-40],gR:'fist',prop:(g,q)=>{const[x,y]=q.hR;g.save();g.lineCap='round';for(const[c,w]of[['#2b096a',4],['#8a5230',2.5]]){g.strokeStyle=c;g.lineWidth=w;g.beginPath();g.moveTo(x-3,y-4);g.lineTo(x,y);g.lineTo(x+1,y+36);g.stroke();}g.restore();}},...k81.flatMap(t=>[{t:t-.33,hR:[15,-45],pop:.1},{t:t-.2,hR:[15,-37],pop:.06}])]}],shake:k81.map(t=>({t:t-.2,a:.012,d:.15})),sfx:beats(k81.map(t=>t-.2),'thud',1.1)});
  add(E(81)+1.45,{id:'eyes open',...hold(1.1,[{t:0,face:'closed',sweat:1,tilt:5},{t:.15,face:'sweet',tilt:0,pop:.1,look:[0,-1.6]}],{dof:6,hand:.06,cam:cam([0,1.3,1.15],[0,1.25,0],[0,1.3,1.05],[0,1.26,0],36)})});
  add(L(82),{id:'oak one more',set:'bus',hand:.1,dof:4,cam:cam([.12,1.25,.85],[0,1.12,-.8],[.1,1.24,.65],[0,1.13,-.8],36),actors:[{id:'oak',pos:[0,-.62],y:.1,act:[{t:0,pose:'sit',face:'sweet',look:[0,1.2]}]}]});
  add(L(83)-.1,{id:'you do',...hold(1.7,[{t:0,face:'angry',look:[0,-1]}],{dof:4,hand:.1,cam:cam([.1,1.1,1.8],[0,1.2,0],[.08,1.08,1.6],[0,1.22,0],36)})});
  add(E(83)-.02,{id:'push',set:'under',shake:[{t:.1,a:.03,d:1.4}],cam:[{t:0,pos:[.35,.8,2.6],at:[0,1.25,0],fov:38},{pos:[.4,.5,3.6],at:[0,1.45,0],fov:42}],props:[deck(DY-.08,{act:[{t:.02,pos:[0,DY+.45,0],pop:1.0}]})],actors:[{id:'big',pos:[0,0],act:[{t:0,...HANDS,hL:[-26,-94],hR:[26,-94],face:'yell',drop:6},{t:.1,hL:[-22,-113],hR:[22,-113],drop:0,pop:1.25}]}],over:[{type:'lines',t:.1,d:1.1}],sfx:[{t:.1,n:'crunch',g:1.2},{t:.6,n:'crack',g:.8}]});
  add(E(83)+1.4,{id:'bridge rises',insert:'bridge',scared:true,y0:58,y:[[.05,0,1.15]],quake:7,qe:1.2,hero:{p:{hL:[-20,-124],hR:[20,-124],gL:'open',gR:'open',eyes:'wide',mouth:'shout',brow:[0,18,0,18]}},zoom:[1.9,1.3],at:[0,0],sfx:[{t:.05,n:'whoosh',g:1.2},{t:1.2,n:'thud',g:1.5},{t:1.25,n:'sparkle'}]});
  {const D={drop:15,hL:[-22,-88],hR:[22,-88],gL:'open',gR:'open',eyes:'wide',mouth:'shout',brow:[0,18,0,18]};S[S.length-1].hero={p:D,rise:[.05,1.15]};}
  add(L(84),{id:'rolls',insert:'bridge',y0:0,roll:[.05,E(84)-L(84)+.2],zoom:[1.25,1.15],at:[0,-20],hero:{lift:1},sfx:[{t:.1,n:'whoosh',g:.6},{t:W(84,'cars')-L(84),n:'whoosh',g:.6}]});
  S[S.length-1].hero={p:{hL:[-20,-124],hR:[20,-124],gL:'open',gR:'open',eyes:'closed',mouth:'grit'}};
  add(W(84,'all'),{id:'other side',set:'bus',mood:'golden',cam:cam([.35,1.2,1.7],[0,1.05,-.8],[.3,1.15,1.5]),actors:[{id:'oak',pos:[0,-.62],y:.1,act:[{t:0,pose:'sit',face:'relief'}]},{id:'zoe',pos:[-1.2,-.65],y:.2,act:[{t:0,pose:'cheer',face:'happy'}]},{id:'uncle',pos:[1.2,-.65],y:.04,act:[{t:0,pose:'cheer',face:'happy'}]}]});
  add(L(85),{id:'put it down',set:'under',mood:'golden',cam:cam([.4,.9,3.6],[0,1.15,0],[.4,.9,3.9],[0,1.05,0]),props:[deck(DY+.37,{act:[{t:.5,pos:[0,.0,-1.6],pop:2.4}]})],actors:[{id:'big',pos:[0,.6],act:[{t:0,hL:[-22,-122],hR:[22,-122],gL:'open',gR:'open',feet:'stand',face:'closed'},{t:.5,hL:[-20,-30],hR:[20,-30],pop:2.0},{t:2.4,face:'smile'}]}],sfx:[{t:2.6,n:'step',g:1.2}]});

  // ---- ONE
  const crowd=(face,face2)=>[['zoe',-1.9,-.6],['mum',-1.25,-.9],['ada',1.3,-.8],['uncle',2.0,-.7],['sam',2.75,-.4]].map(([id,x,z],i)=>({id,pos:[x,z],act:[{t:0,pose:'behind',face,yaw:-Math.sign(x)*.3},...(face2?[{t:face2,pose:'cheer',face:'happy'}]:[])]}));
  add(L(86),{id:'nobody says',set:'bank',cam:cam([.3,1.5,4.6],[0,1.0,-.3],[.3,1.4,4.2]),actors:[...crowd('scared'),{id:'big',pos:[0,.1],act:[{t:0,pose:'behind',face:'flat'}]}]});
  add(W(86,'then'),{id:'finds his voice',...solo('coach','bank',-.5,0,1.7,[{t:0,pose:'behind',face:'scared'},{t:.9,pose:'think',face:'worried'}])});
  add(L(87),{id:'how many',...solo('coach','bank',-.5,0,1.35,[{t:0,pose:'shrug',face:'worried',yaw:.2}])});
  add(L(88)-.25,{id:'One.',...solo('big','bank',.3,0,1.35,[{t:0,pose:'behind',face:'flat'},{t:.25,face:'smile'}],{hand:.08})});
  add(L(89),{id:'clipboard 1',insert:'clip',val:'1',old:'0',rex:'100',bg:'#f2a65e',w:W(89,'writes')-L(89),under:W(89,'underlines')-L(89),sfx:[{t:W(89,'writes')-L(89),n:'crunch',g:.35},{t:W(89,'underlines')-L(89),n:'whoosh',g:.6}]});
  add(L(90),{id:'rex',...solo('rexb','bank',1.0,0,1.6,[{t:0,pose:'behind',face:'sad'},{t:1.0,face:'flat'}])});
  add(W(90,'he'),{id:'starts from one',set:'bank',cam:cam([.7,.75,3.0],[.6,.45,0],[.7,.7,2.7]),props:[side('rexb',[.6,0,.3],2.4,{face:'worried',d:t=>t<1.1?.05:Math.min(1,.05+(t-1.1)*.7)})],actors:[{id:'zoe',pos:[-.7,-.8],act:[{t:0,pose:'behind',face:'sweet',yaw:.3}]}],over:[{type:'num',t:Math.max(.5,W(90,'one')-W(90,'he')),v:1,x:.8,y:.25,col:'#ffc629'}],sfx:[{t:Math.max(.5,W(90,'one')-W(90,'he')),n:'pop'}]});
  add(L(91),{id:'3650 done',set:'bank',cam:cam([.2,1.3,3.0],[-.1,1.0,0],[.2,1.25,2.7]),actors:[{id:'oak',pos:[-.6,0],act:[{t:0,pose:'idle',face:'sweet',yaw:.3}]},{id:'big',pos:[.45,0],act:[{t:0,pose:'behind',face:'smile',yaw:-.25}]}]});
  add(W(91,'that'),{id:'you can stop',...solo('oak','bank',-.6,0,1.3,[{t:0,pose:'idle',face:'sweet',yaw:.15,tear:1},{t:1.0,face:'smile'}],{hand:.1})});
  add(L(92),{id:'think about it',...solo('big','bank',.45,0,1.6,[{t:0,pose:'think',face:'flat',look:[-1,-1.4]}],{hand:.1})});
  add(W(92,'you',1),{id:'really do',...solo('big','bank',.45,0,1.15,[{t:0,pose:'think',face:'flat',look:[1,-1.4]},{t:1.0,face:'smug',look:[0,0]}],{hand:.1})});
  add(L(93),{id:'that night',set:'bedroom',...N,hand:.08,cam:cam([.5,1.3,3.5],[.05,.5,0],[.4,1.0,2.9],[.05,.42,0]),props:[{type:'tele',id:'te',pos:[-1.0,0,.4]}],actors:[]});
  S[S.length-1].props.push(side('big',[.45,0,.2],1,{d:()=>1,face:'flat'}));
  add(L(94)-.1,{id:'3651',...low('bedroom',.2,.3,1.8,N),actors:[fp('big',.2,.3,{per:2.6,n:1,t0:.3,face:'smile'})],over:[{type:'dayc',t:0,n:'3,651'}]});
  add(L(95),{id:'the phone',set:'bedroom',...N,hand:.08,cam:cam([-.9,.5,1.75],[-.95,.14,.4],[-.92,.42,1.35],[-.97,.13,.4],36),props:[{type:'tele',id:'te',pos:[-1.0,0,.4]}]});
  const k95=[.45,.85];
  add(E(95)+.05,{id:'she knocks',...solo('oak','living',.4,-.7,1.6,[{t:0,pose:'idle',face:'smile',hR:[17,-68],gR:'fist',prop:recv,hL:[-22,-52],gL:'fist'},...k95.flatMap(t=>[{t:t-.17,hL:[-22,-56],pop:.1},{t:t-.05,hL:[-23,-46],pop:.06}])],{...N,over:[{type:'knock',t:0,at:k95.map(t=>t-.05),x:.36,y:.8}],sfx:beats(k95.map(t=>t-.05),'thud',1)})});
  add(L(96),{id:'to start',...low('bedroom',.2,.3,2.0,{mood:'golden'}),actors:[fp('you',.2,.3,{stay:.275,face:'flat'})]});
  add(W(96,'you',1),{id:'even two',...low('bedroom',.2,.3,1.5,{mood:'golden'}),actors:[fp('you',.2,.3,{per:2,n:1,face:'smug'})]});
  add(L(97)-.05,{id:'need one',insert:'one',over:[{type:'fade',t:dur-L(97)-.7,d:.7,out:true}],sfx:[{t:W(97,'one')-L(97),n:'pop',g:1.2},{t:W(97,'one')-L(97)+.05,n:'sparkle',g:.8}]});
  for(const q of S)q.start=q.start?Math.round(q.start*25)/25-.001:0;  // 1 ms before a frame: see the note in five-more-minutes-long
  S.sort((a,b)=>a.start-b.start);
  return{title:'What If You Did 1 More Push-Up Every Day for 10 Years?',dur,lines,cast,sets,props,inserts,overlays,shots:S};
}
