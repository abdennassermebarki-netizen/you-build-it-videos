// "The Boy Who Borrowed Time": 1920x1080, a storyteller in the third person. Every cut hangs on vo.json.
import {cast,sets,overlays,props,smoke} from '/project/cast.js';
import {inserts} from '/project/inserts.js';
export default function(vo){
  const PJ=[2,10,15],lines=vo.lines.map(l=>PJ.includes(l.i)?{...l,who:'milo_pj'}:l),L=i=>lines[i].start,E=i=>lines[i].end;
  const W=(i,w,n=0)=>{const q=lines[i].words.filter(q=>q[0].toLowerCase().replace(/[^a-z']/g,'').startsWith(w));if(!q[n])throw Error(`line ${i}: no word ${w}`);return q[n][1];};
  const C=.05,dur=E(60)+3.6,R='rewind',S=[],add=(start,s)=>S.push({...s,start:Math.max(0,start-(start?C:0))});
  const NT={amb:1.8,tint:'#e2daf6',wash:'rgba(50,30,150,.12)'},EYE={milo:.98,milo_pj:.98,mum:1.27,teacher:1.29,grandpa:1.3,zoe:.95,sam:1,ada:.94,ben:.98};
  // one person on camera: d = distance, dx = camera to the side, p = how far it creeps in
  const solo=(id,set,x,z,d,act,o={})=>{const h=EYE[id]+(o.y||0)-(o.low||0),{p=.12,dx=.12,y,low,side=[],...r}=o;return{set,dof:d<1.4?7:d<2?5:2,cam:[{t:0,pos:[x+dx,h+.1,z+d],at:[x+(o.look||0),h-(d>1.8?.18:.02),z],fov:36,roll:o.roll||0},{pos:[x+dx*.8,h+.08,z+d*(1-p)],at:[x+(o.look||0),h-(d>1.8?.16:0),z],fov:36,roll:o.roll||0}],actors:[{id,pos:[x,z],...(y!=null?{y}:{}),act},...side],...r};};
  const bed=(act,o={})=>{const{d=2.15,p=.1,roll=-3,jump,...r}=o;return{set:'bed',light:{amb:1.7,pow:2.6,sky:'#e6e8ff'},hand:.15,cam:[{t:0,pos:[.05,.84,d],at:[0,.84,0],fov:36,roll},{pos:[.03,.88,d*(1-p)],at:[0,.88,0],fov:36,roll}],actors:act?[{id:'milo_pj',pos:[0,.12],noBlob:true,act}]:[],...r};};
  const plea=[{t:0,pose:'behind',face:'closed',tilt:-8},{t:.1,face:'smug',tilt:5,pose:'pointUp',hR:[27,-70],hL:[-20,-52],gL:'relax'}];
  const badge=(text,t=-1,x=.86,y=.15,col)=>({type:'badge',t,text,x,y,col});
  const cakeAt=(o={})=>({type:'cake',id:'ck',args:[6],pos:[0,.8,.4],...o}),crumbs={type:'crumbs',pos:[0,.8,.4]},wall=(id,h,m,pos,o={})=>({type:'wclock',id,args:[h,m],pos,...o});
  const ring=[0,.22,.44,.66,.88].map(t=>({t,n:'ding',g:.8}));

  // ---- THE BOY
  add(0,{id:'sleeper',...bed([{t:0,pose:'behind',face:'relief',tilt:-6},{t:2,tilt:5,pop:1}],{d:2.5,p:.22,over:[{type:'fade',t:0,d:.5},{type:'zzz'}]})});
  add(E(0)-.05,{id:'title',insert:'title',sfx:[{t:0,n:'pop'},{t:.2,n:'pop'},{t:.5,n:'sparkle',g:.8}]});
  S[S.length-1].start=W(0,'got')+C;                                        // title lands on "got exactly what he wanted"
  add(L(1)-.1,{id:'name',...solo('milo','street',-.2,.3,2.7,[{t:0,pose:'idle',face:'flat',yaw:.3},{t:.3,pose:'wave',face:'sweet',yaw:0},{t:W(1,'he')-L(1),pose:'hips',face:'smug'}])});
  add(W(1,'and'),{id:'three words',...solo('milo','street',-.2,.3,1.5,[{t:0,pose:'hips',face:'smug'},{t:.5,pose:'pointUp',hR:[24,-70]}],{dx:-.1})});
  add(L(2),{id:'five more',...bed(plea,{d:1.75}),sfx:[{t:.1,n:'pop'}]});
  add(L(3),{id:'in bed',...bed([{t:0,pose:'behind',face:'relief',tilt:7}],{d:2.3,roll:3})});
  add(L(4),{id:'tv',set:'living',mood:'dusk',cam:[{t:0,pos:[.35,1.45,2.3],at:[-.3,1.0,-1.4],fov:38},{pos:[.25,1.4,2.0],at:[-.32,1.0,-1.4],fov:38}],actors:[{id:'milo',pos:[-.38,-.1],act:[{t:0,pose:'idle',back:true}]},{id:'mum',pos:[.75,-.7],act:[{t:0,pose:'hips',face:'flat',yaw:-.6},{t:1.1,pose:'crossed',tilt:-4}]}]});
  add(W(5,'more'),{id:'football',set:'yard',mood:'night',light:{amb:1.75,tint:'#d8d2f4'},cam:[{t:0,pos:[.3,1.1,4.2],at:[.2,.85,-.6],fov:38},{pos:[.3,1.1,3.7],at:[.2,.85,-.6],fov:38}],props:[{type:'ball',id:'fb',pos:[.35,0,.35],act:[{t:.7,pos:[2.6,1.5,-3],pop:.7}]}],actors:[{id:'milo',pos:[0,0],act:[{t:0,pose:'walk',yaw:.5,face:'happy',pace:12},{t:.6,feet:'kick',pose:'armsOut'},{t:1.2,pose:'cheer',face:'happy',feet:'stand'}]}],sfx:[{t:.68,n:'thud'}]});
  S[S.length-1].start=L(5)-C;
  add(L(6),{id:'nobody',...solo('mum','living',.3,-.7,2.1,[{t:0,pose:'crossed',face:'flat',yaw:-.12},{t:.7,yaw:.2,face:'closed',pop:.35},{t:1.3,yaw:-.15,pop:.35}],{mood:'dusk'})});
  add(W(6,'until')-.1,{id:'tuesday',insert:'page',at:W(6,'one')-W(6,'until'),sfx:[{t:W(6,'one')-W(6,'until'),n:'whoosh'}]});

  // ---- THE GIFT
  add(L(7),{id:'alarm',insert:'flip',from:420,to:420,ring:true,sfx:ring});
  add(W(7,'and'),{id:'screaming',...bed([{t:0,pose:'behind',face:'closed'},{t:.25,face:'angry',hL:[-23,-72],hR:[23,-72],gL:'open',gR:'open',tilt:-5}],{d:1.8,shake:[{t:0,a:.02,d:1.8}]}),sfx:ring.slice(0,4)});
  add(L(8),{id:'mum in',set:'bedroom',dof:4,shake:[{t:.05,a:.03,d:.6}],cam:[{t:0,pos:[.4,1.05,2.0],at:[.1,1.15,-.6],fov:38,roll:3},{t:.25,pos:[.3,1.1,1.4],at:[.1,1.2,-.6],fov:38,roll:3,ease:'out'}],actors:[{id:'mum',pos:[.1,-.6],act:[{t:0,pose:'panic',face:'yell'},{t:W(8,"you'll")-L(8),pose:'hips',face:'angry',lean:4}]}],sfx:[{t:0,n:'door'}]});
  add(L(9),{id:'blanket',...bed([{t:0,pose:'behind',face:'flat',jump:0},{t:.35,jump:-.17,pop:.4,hL:[-14,-50],hR:[14,-50],gL:'fist',gR:'fist',face:'closed'}],{d:2.2}),sfx:[{t:.4,n:'whoosh',g:.4}]});
  add(W(9,'and'),{id:'as always',...bed([{t:0,pose:'behind',jump:-.12,face:'closed'},{t:.6,face:'smug',tilt:5}],{d:1.6,roll:2})});
  add(L(10),{id:'plea',...bed(plea,{d:1.5}),sfx:[{t:.1,n:'pop'}]});
  add(L(11),{id:'yes',insert:'flip',from:420,to:420,eyes:true,bg:['#4fb7c9','#66c6d6'],sfx:[{t:W(11,'yes')-L(11),n:'ding'}]});
  add(L(12),{id:'rollback',insert:'flip',from:420,to:415,at:.15,step:.3,bg:['#4fb7c9','#66c6d6'],sfx:[{t:.15,n:R,g:.6}]});
  add(W(12,'his'),{id:'undo',set:'bedroom',dof:2,cam:[{t:0,pos:[.6,1.2,2.3],at:[.5,1.0,-.6],fov:38},{pos:[.6,1.2,2.6],at:[.6,1.0,-.6],fov:38}],actors:[{id:'mum',pos:[-.1,-.6],move:[{t:.5,pos:[2.5,-.8],pop:1.9,ease:'in'}],act:[{t:0,pose:'panic',face:'yell'},{t:.4,pose:'walk',face:'scared',yaw:-.7,pace:22}]}],over:[{type:R,t:.3,d:2.2}],sfx:[{t:.3,n:R,g:.7},{t:1.1,n:R,g:.5}]});
  add(W(12,'and')+.1,{id:'five to seven',insert:'flip',from:415,to:415,bg:['#4fb7c9','#66c6d6'],sfx:[{t:.3,n:'tick'}]});
  add(L(13),{id:'still',...bed([{t:0,pose:'behind',face:'worried'},{t:1.0,look:[1.4,0]}],{d:1.7,roll:0,p:.05})});
  add(W(13,'he'),{id:'looks',...bed([{t:0,pose:'behind',face:'worried',look:[1.4,0],yaw:.1},{t:.3,yaw:.45}],{d:1.35,roll:0})});
  add(W(13,'the',1),{id:'clock looks',insert:'flip',from:415,to:415,eyes:true,bg:['#4fb7c9','#66c6d6']});
  add(L(14),{id:'scientist',...bed([{t:0,pose:'think',face:'flat',yaw:.2},{t:1.2,face:'smug',pose:'pointUp',hR:[26,-70],yaw:0}],{d:1.9}),sfx:[{t:1.2,n:'ding',g:.7}]});
  add(L(15),{id:'again',...bed(plea,{d:1.45,roll:3,over:[badge('×2',.1)]}),sfx:[{t:.1,n:'pop'}]});
  const BG=[['#ffb23e','#ffc765'],['#4fb7c9','#66c6d6'],['#e8759a','#f08cac'],['#8f7be0','#a190ea'],['#7bbf5a','#90cd70']];
  const clk=(i,d,x)=>({id:'m-clock',insert:'flip',from:420,to:415,at:0,step:d/6,bg:BG[i%5],over:[badge('×'+x)],sfx:[{t:0,n:'tick',g:1.3}]});
  const mum=(i,x)=>({id:'m-mum',set:'bedroom',dof:4,cam:{pos:[.3,1.1,1.4],at:[.1,1.2,-.6],fov:38,roll:i%2?4:-4},actors:[{id:'mum',pos:[.1,-.6],act:[{t:0,pose:i%2?'panic':'hips',face:'yell'}]}],over:[badge('×'+x)],sfx:[{t:0,n:'snap',g:.6}]});
  const kid=(i,x)=>({id:'m-bed',...bed([{t:0,pose:'pointUp',hR:[27,-70],gL:'none',face:'smug',tilt:i%2?8:-8,talk:.7}],{d:1.6-i*.03,roll:i%2?5:-5,over:[badge('×'+x)]}),sfx:[{t:0,n:'pop'}]});
  add(L(16),clk(0,W(16,'and')-L(16),3));add(W(16,'and'),mum(0,3));add(W(16,'and')+.55,kid(0,4));add(W(16,'and',1),clk(1,.6,5));add(W(16,'and',1)+.45,kid(1,5));
  {const a=L(17),b=W(17,'eleven',1),N=9;let t=a,x=6;const w=[...Array(N)].map((_,i)=>Math.pow(.9,i)),s=w.reduce((p,q)=>p+q);for(let i=0;i<N;i++){const d=w[i]/s*(b-a);add(t,[clk,mum,kid][i%3](...(i%3===0?[2+i/3,d,x]:[i,x])));if(i%2)x++;t+=d;}}
  add(W(17,'eleven',1),{id:'wound',set:'bedroom',dof:2,cam:{pos:[.6,1.2,2.5],at:[.6,1.0,-.6],fov:38},actors:[{id:'mum',pos:[-1.1,-.6],move:[{t:.02,pos:[2.6,-.8],pop:2.1,ease:'lin'}],act:[{t:0,pose:'walk',face:'scared',yaw:-.7,pace:26}]}],over:[{type:R,t:0,d:2.6},badge('×11')],sfx:[{t:0,n:R,g:.6},{t:.9,n:R,g:.5}]});
  add(W(17,'she',1),{id:'never noticed',...solo('mum','bedroom',.1,-.6,1.7,[{t:0,pose:'idle',face:'sweet'},{t:.7,pose:'shrug',face:'smile',tilt:5}])});
  add(L(18),{id:'breakfast',set:'kitchen',cam:[{t:0,pos:[.9,1.6,3.0],at:[.05,.9,-.2],fov:38},{pos:[.6,1.5,2.6],at:[.05,.92,-.2],fov:38}],props:[{type:'plate',id:'p1',pos:[0,.8,.35],args:['#e9a62c']}],actors:[{id:'milo',pos:[0,-.35],y:.33,act:[{t:0,pose:'sit',face:'smug'}]},{id:'mum',pos:[1.15,-.5],act:[{t:0,pose:'hips',face:'sweet',yaw:-.5}]}]});
  add(W(18,'he')-.05,{id:'plus 55',...solo('milo','kitchen',0,-.35,1.8,[{t:0,pose:'sit',face:'smug'},{t:W(18,'fifty')-W(18,'he'),pose:'sit',hR:[22,-62],gR:'thumb',face:'happy'}],{y:.33,low:.17,over:[badge('+55 min',W(18,'fifty')-W(18,'he'),.8,.2,'#2f8a50')],sfx:[{t:W(18,'fifty')-W(18,'he'),n:'pop'}]})});
  add(W(18,'and'),{id:'secret',...solo('milo','kitchen',0,-.35,1.3,[{t:0,pose:'sit',face:'smug',look:[-1.3,0]},{t:.8,look:[1.3,0]},{t:1.6,look:[0,0]}],{y:.33,low:.17})});

  // ---- THE TEST
  const wr={pose:'phone',face:'flat',look:[0,1.5],tilt:4};
  const kids=(f,f2=f)=>[['zoe',-.8,-.95],['milo',.8,-.95],['ben',-2.2,-.95],['ada',2.2,-.95]].map(([id,x,z],i)=>({id,pos:[x,z],act:id==='milo'?[{t:0,...wr}]:[{t:0,...f},...(f2===f?[]:[{t:.35+i*.06,...f2}])]}));
  const room=(z0,z1,actors,o={})=>({set:'classroom',cam:[{t:0,pos:[.5,1.75,z0],at:[0,.95,-.9],fov:47},{pos:[.4,1.7,z1],at:[0,.95,-.9],fov:47}],actors,...o});
  add(L(19),{id:'class',...room(3.5,3.0,[{id:'teacher',pos:[0,-2.0],act:[{t:0,pose:'crossed',face:'flat'}]},...kids(wr)]),sfx:[{t:0,n:'ding'},{t:.25,n:'ding'}]});
  const M=(d,act,o={})=>solo('milo','classroom',.8,-.95,d,act,{dx:.05,...o});
  add(L(20),{id:'not studied',...M(1.75,[{t:0,...wr},{t:.7,pose:'idle',face:'worried',look:[0,0]}],{dx:.35})});
  add(W(20,'milo',1),{id:'forgotten',...M(1.25,[{t:0,pose:'idle',face:'flat'},{t:.6,face:'scared',sweat:1}],{roll:2})});
  add(L(21),{id:'pens down',...solo('teacher','classroom',0,-1.9,1.9,[{t:0,pose:'pointUp',hR:[28,-74],face:'flat'},{t:W(21,'pens')-L(21),pose:'pointR',face:'angry'}]),sfx:[{t:W(21,'pens')-L(21),n:'thud',g:.7}]});
  add(L(22),{id:'stopped',...room(3.0,2.8,[{id:'teacher',pos:[0,-2.0],act:[{t:0,pose:'hips',face:'flat'}]},...kids(wr,{pose:'cheer',face:'flat',gL:'open',gR:'open'})]),sfx:[{t:.4,n:'pop'}]});
  add(W(22,'everybody',1),{id:'except',...M(1.6,[{t:0,...wr},{t:.45,face:'smug',pose:'think',look:[0,0]}])});
  add(L(23),{id:'plea 12',...M(1.3,[{t:0,pose:'idle',face:'smug'},{t:.1,pose:'pointUp',hR:[25,-70],hL:[-13,-46],tilt:5}],{over:[badge('×12',.1)],sfx:[{t:.1,n:'pop'}]})});
  add(L(24),{id:'class undo',...room(2.8,3.2,[{id:'teacher',pos:[0,-2.0],act:[{t:0,pose:'pointR',face:'angry'},{t:.5,pose:'crossed',face:'flat'}]},...kids({pose:'cheer',face:'flat',gL:'open',gR:'open'},wr)],{over:[{type:R,t:0,d:1.6}],sfx:[{t:0,n:R,g:.6},{t:.7,n:R,g:.4}]})});
  add(W(24,'and'),{id:'finishes',...M(1.45,[{t:0,...wr},{t:1.2,face:'smile',look:[0,1.2]}],{dx:-.25})});
  add(L(25),{id:'top marks',insert:'exam',sfx:[{t:0,n:'whoosh'},{t:.3,n:'thud'}]});
  add(W(25,'the'),{id:'first',...M(1.8,[{t:0,pose:'cheer',face:'happy'}],{sfx:[{t:0,n:'sparkle',g:.8}]})});
  add(L(26),{id:'walk home',set:'street',cam:[{t:0,pos:[-.6,1.2,3.9],at:[-1.0,.95,0],fov:38},{pos:[1.0,1.2,3.9],at:[.7,.95,0],fov:38,ease:'lin'}],actors:[{id:'milo',pos:[-1.4,.3],move:[{t:.02,pos:[1.0,.3],pop:3.4,ease:'lin'}],act:[{t:0,pose:'walk',yaw:.6,face:'smug',pace:8}]}],sfx:[0,.45,.9,1.35,1.8,2.25].map(t=>({t:t+.2,n:'step',g:.6}))});
  add(W(26,'he',1),{id:'free time',...solo('milo','street',.6,.3,2.2,[{t:0,pose:'armsOut',face:'happy'}])});
  add(W(26,'real'),{id:'real',...solo('milo','street',.6,.3,1.4,[{t:0,pose:'clasp',face:'sweet'},{t:W(26,'free',1)-W(26,'real'),face:'happy',pose:'cheer'}],{sfx:[{t:W(26,'free',1)-W(26,'real'),n:'sparkle',g:.7}]})});
  add(L(27),{id:'no such thing',set:'street',mood:'gloom',hand:.1,cam:[{t:0,pos:[.7,1.05,2.4],at:[.6,.9,.3],fov:36},{pos:[.7,1.5,5.2],at:[.6,1.05,.3],fov:36,ease:'out'}],actors:[{id:'milo',pos:[.6,.3],act:[{t:0,pose:'cheer',face:'happy'},{t:.5,pose:'idle',face:'worried'},{t:1.7,look:[1.3,-.5]}]}],sfx:[{t:0,n:'heart',g:.9}]});

  // ---- THE CATCH
  add(L(28),{id:'the day',insert:'day',tags:false,z0:[960,540,.96],z1:[960,540,1.05],zd:6,sfx:[{t:0,n:'whoosh',g:.5}]});
  const none=99,q1=W(29,'five')-L(29);
  add(L(29),{id:'first tile',insert:'day',tags:true,out:[q1+1.4,...Array(11).fill(none)],z0:[330,540,1.7],z1:[1500,540,1.7],zt:q1+.2,zd:1.1,sfx:[{t:q1+1.4,n:'whoosh'}]});
  {const a=L(30),b=W(30,'once')-a;add(a,{id:'tiles',insert:'day',out:[-9,...[...Array(10)].map((_,i)=>.1+i*.13),b],z0:[960,540,1.05],z1:[960,540,1.0],sfx:[0,.26,.52,.78,1.04].map(t=>({t:.1+t,n:'whoosh',g:.45})).concat([{t:b,n:'whoosh',g:.7}])});}
  add(L(31),{id:'the hour',insert:'day',tag:'?',out:Array(12).fill(-9),z0:[1500,540,1.3],z1:[1609,520,2.3],zd:2.6,sfx:[{t:.1,n:'heart'},{t:1.6,n:'heart'}]});

  // ---- THE VISIT
  const door={type:'hdoor',pos:[-.18,0,-2.12]},open={type:'hdoor',pos:[-.18,0,-2.12],rot:[0,-1.85,0]};
  add(L(32),{id:'closed door',set:'hall',mood:'golden',cam:[{t:0,pos:[.9,1.3,2.6],at:[.25,1.3,-2.1],fov:38},{pos:[.6,1.35,1.8],at:[.25,1.35,-2.1],fov:38}],props:[door,wall('c6',6,50,[1.1,1.9,-2.15])],sfx:[{t:.6,n:'tick'},{t:1.6,n:'tick'}]});
  add(L(33),{id:'grandpa',...solo('grandpa','street',0,.2,2.9,[{t:0,pose:'idle',face:'smile',yaw:.2},{t:W(33,'who')-L(33),pose:'wave',face:'happy',yaw:0}],{props:[{type:'bag',id:'bg',args:['#8a5a3a'],pos:[.62,0,.25]}]})});
  add(W(33,'he'),{id:'twice',insert:'year',at:W(33,'twice')-W(33,'he'),sfx:[{t:W(33,'twice')-W(33,'he'),n:'pop'},{t:W(33,'twice')-W(33,'he')+.3,n:'pop'}]});
  add(L(34),{id:'cap',...solo('grandpa','hall',.25,-1.2,1.35,[{t:0,pose:'idle',face:'smile'},{t:.8,hR:[19,-80],gR:'fist',face:'happy',tilt:5}],{mood:'golden'})});
  add(W(34,'he',1),{id:'same cake',set:'hall',mood:'golden',cam:[{t:0,pos:[.45,1.35,.35],at:[.25,1.05,-1.4],fov:36},{pos:[.4,1.3,.1],at:[.25,1.03,-1.4],fov:36}],props:[open,cakeAt({pos:[.25,.79,-1.36],size:.85})],actors:[{id:'grandpa',pos:[.25,-1.6],act:[{t:0,hL:[-14,-46],hR:[14,-46],gL:'relax',gR:'relax',face:'happy'}]}]});
  add(W(34,'and'),{id:'promises',...solo('grandpa','living',.3,-.7,1.9,[{t:0,pose:'pointUp',hR:[25,-72],face:'sweet'},{t:1.1,face:'happy',pose:'armsOut'}],{mood:'dusk'})});
  add(W(34,'story')-.1,{id:'goat?',insert:'goat',sfx:[{t:.1,n:'ding',g:.8}]});
  add(L(35),{id:'seven',set:'hall',mood:'golden',cam:[{t:0,pos:[.6,1.3,1.6],at:[.35,1.4,-2.1],fov:38},{pos:[.5,1.3,1.1],at:[.3,1.4,-2.1],fov:38}],props:[door,wall('c7',7,0,[1.1,1.9,-2.15])],shake:[0,.25,.5].map(t=>({t:W(35,'knock')-L(35)+t,a:.012,d:.15})),sfx:[0,.25,.5].map(t=>({t:W(35,'knock')-L(35)+t,n:'thud',g:.7}))});
  add(L(36),{id:'hello',set:'hall',mood:'golden',dof:2,cam:[{t:0,pos:[-.2,1.45,1.9],at:[.15,1.05,-1.1],fov:38},{pos:[-.1,1.4,1.5],at:[.17,1.07,-1.1],fov:38}],props:[open],actors:[{id:'grandpa',pos:[.6,-1.3],act:[{t:0,pose:'armsOut',hL:[-31,-52],hR:[31,-52],face:'happy',yaw:-.25},{t:W(36,'we')-L(36),pose:'pointUp',hR:[23,-70],face:'happy',yaw:-.3}]},{id:'milo',pos:[-.3,-.3],act:[{t:0,pose:'idle',back:true},{t:.5,pose:'cheer',back:true,armsOver:true}]}],sfx:[{t:0,n:'door'}]});
  const table=(mood,gp,mm,ml,ps,o={})=>({set:'kitchen',mood,cam:[{t:0,pos:[.35,1.6,3.3],at:[.02,.98,-.2],fov:38},{pos:[.25,1.55,2.95],at:[.02,1.0,-.2],fov:38}],props:ps,actors:[{id:'grandpa',pos:[.62,-.42],y:.12,act:gp},{id:'mum',pos:[-.95,-.45],y:.12,act:mm},{id:'milo',pos:[-.15,-.35],y:.33,act:ml}],...o});
  const w7=wall('k7',7,0,[-.24,2.12,-2.14]),w8=(o={})=>wall('k8',8,0,[-.24,2.12,-2.14],o);
  add(L(37),{id:'table',...table('dusk',[{t:0,pose:'sit',face:'smile',yaw:-.3}],[{t:0,pose:'sit',face:'sweet',yaw:.3}],[{t:0,pose:'sit',face:'happy',yaw:.2}],[cakeAt(),w7])});
  add(W(37,'the',1),{id:'candles',set:'kitchen',mood:'dusk',cam:[{t:0,pos:[.25,1.2,1.5],at:[0,.98,.4],fov:36},{pos:[.15,1.15,1.25],at:[0,.98,.4],fov:36}],props:[cakeAt()],actors:[{id:'grandpa',pos:[.62,-.42],y:.12,act:[{t:0,pose:'sit',face:'happy',yaw:-.3}]}],sfx:[{t:.1,n:'sparkle',g:.7}]});
  add(W(37,'and'),{id:'leans in',...solo('grandpa','kitchen',.4,-.42,1.6,[{t:0,pose:'sit',face:'smile',yaw:-.2},{t:.7,lean:-5,hR:[19,-64],gR:'open',face:'sweet',yaw:-.35}],{y:.12,low:.16,mood:'dusk',p:.2})});
  const pov=[{t:0,pos:[-.05,1.42,2.3],at:[-.05,1.12,-.3],fov:40},{pos:[-.05,1.4,2.12],at:[-.05,1.12,-.3],fov:40}];
  const gp=(face,o={})=>({id:'grandpa',pos:[-.05,-.42],y:.12,act:[{t:0,pose:'sit',face,...o}]}),mm=(face,o={})=>({id:'mum',pos:[-1.15,-.45],y:.12,act:[{t:0,pose:'sit',face,yaw:.4,...o}]});
  const gt=W(38,'did')-L(38),bk=W(39,'blinked')-L(39);
  add(L(38),{id:'the goat',set:'kitchen',mood:'dusk',cam:pov,props:[cakeAt(),w7],actors:[{...gp('sweet'),act:[{t:0,pose:'sit',face:'smile'},{t:gt,hL:[-28,-56],hR:[28,-56],gL:'open',gR:'open',face:'happy'}]},mm('smile')]});
  add(L(39),{id:'blink',set:'kitchen',mood:'dusk',cam:pov[1],props:[cakeAt(),w7],actors:[gp('happy',{hL:[-28,-56],hR:[28,-56],gL:'open',gR:'open'}),mm('smile')],over:[{type:'lids',t:bk+.42,sp:.2,close:true}],sfx:[{t:bk+.75,n:'heart',g:1.2}]});
  add(L(40)-.85,{id:'after',set:'kitchen',mood:'night',light:NT,cam:pov[1],props:[crumbs,w8()],actors:[{...gp('happy'),act:[{t:0,pose:'sit',face:'happy',hL:[-28,-56],hR:[28,-56],gL:'open',gR:'open'},{t:W(40,'well')-L(40)+.85,pose:'sit',hR:[27,-70],gR:'open',face:'sweet'}]},{...mm('happy'),act:[{t:0,pose:'sit',face:'happy',hR:[6,-60],gR:'fist',tear:1,yaw:.3}]}],over:[{type:'lids',t:0,sp:.5}],sfx:[{t:.05,n:'whoosh'}]});
  add(L(41),{id:'crumbs',set:'kitchen',mood:'night',light:NT,cam:[{t:0,pos:[.12,1.35,1.2],at:[0,.8,.4],fov:36},{pos:[.08,1.28,1.05],at:[0,.8,.4],fov:36}],props:[crumbs],sfx:[{t:0,n:'thud',g:.5}]});
  add(W(41,'the',1),{id:'smoke',set:'kitchen',mood:'night',light:NT,cam:[{t:0,pos:[.05,.98,1.3],at:[0,.95,.4],fov:34},{pos:[.05,.98,1.15],at:[0,.95,.4],fov:34}],props:[{type:'candle',pos:[0,.8,.4],size:1.25,motion:smoke}],sfx:[{t:0,n:'whoosh',g:.4}]});
  add(W(41,'the',2),{id:'window',set:'kitchen',mood:'night',light:NT,cam:[{t:0,pos:[.5,1.75,.6],at:[.52,1.85,-2.1],fov:36},{pos:[.5,1.78,.2],at:[.52,1.85,-2.1],fov:36}]});
  add(L(42),{id:'mum laughs',...solo('mum','kitchen',-.6,-.45,1.7,[{t:0,pose:'sit',face:'happy',tear:1,hR:[8,-62],gR:'fist'},{t:1.6,hR:[2,-46],tilt:6}],{y:.12,low:.16,mood:'night',light:NT})});
  add(W(42,'she'),{id:'milo lost',...solo('milo','kitchen',0,-.35,1.7,[{t:0,pose:'sit',face:'worried',look:[-1.2,0]},{t:1.2,look:[1.2,0]}],{y:.33,low:.17,mood:'night',light:NT})});
  add(L(43),{id:'looks up',...solo('milo','kitchen',0,-.35,1.3,[{t:0,pose:'sit',face:'worried'},{t:.3,look:[-.6,-2],tilt:-5}],{y:.33,low:.17,mood:'night',light:NT})});
  add(W(43,'it'),{id:'eight',set:'kitchen',mood:'night',light:NT,cam:[{t:0,pos:[-.2,1.95,-.6],at:[-.24,2.12,-2.1],fov:34},{pos:[-.2,2.0,-.95],at:[-.24,2.12,-2.1],fov:34}],props:[w8()],sfx:[{t:0,n:'tick'},{t:1,n:'tick'}]});
  add(L(44),{id:'thinks',...solo('milo','kitchen',0,-.35,1.55,[{t:0,pose:'sit',face:'worried',look:[0,1.2]},{t:1.2,hL:[-9,-52],hR:[9,-52],gL:'open',gR:'point'}],{y:.33,low:.17,mood:'night',light:NT,hand:.12})});
  add(L(45),{id:'sum',insert:'day',tag:'Grandpa',tags:false,sum:.15,hour:W(45,'one')-L(45)+C,z0:[960,540,1.0],z1:[1420,540,1.75],zd:.7,sfx:[...[...Array(12)].map((_,i)=>({t:.15+i*.06,n:'tick',g:1.1})),{t:W(45,'one')-L(45)+C,n:'pop'}]});
  add(L(46),{id:'had not',...solo('milo','kitchen',0,-.35,1.25,[{t:0,pose:'sit',face:'worried'},{t:1.3,face:'sad',pop:.4}],{y:.33,low:.17,mood:'night',light:NT,hand:.1})});
  add(W(46,'on')-.1,{id:'pillow',...bed(null,{d:2.0,roll:-3,mood:'night',light:NT}),sfx:[{t:.1,n:'heart',g:.9}]});

  // ---- THE ASK
  const bag=(o={})=>({type:'bag',id:'bg',args:['#8a5a3a'],pos:[1.03,.42,-1.2],...o});
  add(L(47),{id:'leaving',set:'hall',mood:'night',light:NT,cam:[{t:0,pos:[-.5,1.4,2.7],at:[.2,1.05,-1.4],fov:38},{pos:[-.4,1.35,2.3],at:[.22,1.05,-1.4],fov:38}],props:[open,bag()],actors:[{id:'grandpa',pos:[.6,-1.5],act:[{t:0,pose:'idle',back:true}]},{id:'mum',pos:[-.95,-1.3],act:[{t:0,pose:'wave',face:'sweet',yaw:.4}]}]});
  add(L(48)-.15,{id:'wait',set:'hall',mood:'night',light:NT,dof:2,shake:[{t:.1,a:.012,d:.5}],cam:[{t:0,pos:[-.25,1.35,2.0],at:[.2,1.0,-1.3],fov:38},{pos:[-.15,1.3,1.6],at:[.2,1.0,-1.3],fov:38}],props:[open,bag()],actors:[{id:'grandpa',pos:[.6,-1.5],act:[{t:0,pose:'idle',back:true},{t:W(48,'wait')-L(48)+.3,back:false,pose:'idle',face:'worried',yaw:-.3}]},{id:'milo',pos:[-1.2,.5],move:[{t:.02,pos:[-.4,-.25],pop:.5,ease:'out'}],act:[{t:0,pose:'walk',back:true,pace:20},{t:.5,pose:'idle',hR:[30,-58],gR:'open',back:true,armsOver:true}]}],sfx:[.05,.2,.35].map(t=>({t,n:'step'}))});
  const H=(d,act,o={})=>solo('milo','hall',-.3,-.1,d,act,{mood:'night',light:NT,hand:.12,...o});
  add(W(48,'five'),{id:'please',...H(1.5,[{t:0,pose:'clasp',face:'sad'},{t:.7,tilt:5,pop:.5}])});
  add(L(49),{id:'eyes shut',...H(1.7,[{t:0,pose:'clasp',face:'sad'},{t:.4,face:'closed',hL:[-6,-44],hR:[6,-44],lift:1.5},{t:2.2,tilt:-4,pop:.6}],{p:.25})});
  add(E(49)+.35,{id:'waiting',insert:'flip',from:480,to:480,still:true,ap:'PM',mood:'night',col:'#6a5a9a',bg:['#2f2a72','#37317f'],sfx:[{t:.15,n:'tick'},{t:1.15,n:'tick'},{t:2.15,n:'tick'}]});
  add(E(50)+.15,{id:'opens eyes',...H(1.35,[{t:0,pose:'clasp',face:'closed'},{t:.35,face:'sad',pop:.3}])});
  add(L(51),{id:'never the one',set:'hall',mood:'night',light:NT,hand:.1,cam:[{t:0,pos:[.1,1.25,2.6],at:[.12,.98,-1],fov:38},{pos:[.1,1.2,2.1],at:[.12,1.0,-1],fov:38}],props:[open,bag({pos:[1.05,.42,-.9]})],actors:[{id:'grandpa',pos:[.6,-1.1],act:[{t:0,pose:'idle',face:'sweet',yaw:-.35}]},{id:'milo',pos:[-.35,-.9],act:[{t:0,pose:'idle',face:'sad',yaw:.1},{t:1.8,yaw:.5,look:[.5,-1],pop:.5}]}]});
  add(L(52),{id:'road',set:'hall',mood:'night',light:NT,dof:3,cam:[{t:0,pos:[.35,1.45,.5],at:[.45,1.27,-1.3],fov:36},{pos:[.36,1.45,.3],at:[.45,1.28,-1.3],fov:36}],props:[open],actors:[{id:'grandpa',pos:[.5,-1.3],act:[{t:0,pose:'idle',face:'flat',yaw:.5},{t:W(52,'he')-L(52)-.1,yaw:-.45,face:'sweet',pop:.4}]}]});
  add(W(52,'and')+.1,{id:'bag down',set:'hall',mood:'golden',cam:[{t:0,pos:[.95,.55,.75],at:[.85,.3,-.9],fov:36},{pos:[.95,.5,.6],at:[.85,.28,-.9],fov:36}],props:[open,bag({pos:[1.0,.45,-.85],act:[{t:.45,pos:[1.0,0,-.85],pop:.3}]})],actors:[{id:'grandpa',pos:[.6,-1.0],act:[{t:0,pose:'idle',face:'smile'},{t:.35,hR:[22,-14],lean:8},{t:.95,pose:'idle'}]}],sfx:[{t:.7,n:'thud'}]});
  add(L(53)-.15,{id:'for you',set:'hall',mood:'golden',dof:6,cam:[{t:0,pos:[.4,1.42,.3],at:[.5,1.25,-1.3],fov:36},{pos:[.4,1.42,.1],at:[.5,1.26,-1.3],fov:36}],props:[open],actors:[{id:'grandpa',pos:[.5,-1.3],act:[{t:0,pose:'idle',face:'sweet',yaw:-.3},{t:.25,tilt:6}]}]});
  add(W(53,'ten'),{id:'ten',set:'hall',mood:'golden',cam:[{t:0,pos:[.1,1.15,2.3],at:[.12,.95,-.9],fov:38},{pos:[.1,1.15,2.0],at:[.12,.95,-.9],fov:38}],props:[open,bag({pos:[1.0,0,-.75]})],actors:[{id:'grandpa',pos:[.5,-1.0],act:[{t:0,pose:'idle',hL:[-24,-44],gL:'open',face:'happy',yaw:-.4}]},{id:'milo',pos:[-.35,-.8],act:[{t:0,pose:'idle',face:'sad',yaw:.4},{t:.4,face:'scared',pop:.12},{t:.8,pose:'cheer',face:'happy',yaw:.15}]}],sfx:[{t:.85,n:'sparkle'}]});
  const tick=r=>(o,t)=>{o.userData.M.rotation.z=-Math.min(1,t/6)*Math.PI/30*10-r;};
  add(L(54),{id:'ordinary',...table('golden',[{t:0,pose:'sit',face:'happy',yaw:-.3},{t:1.4,hL:[-28,-56],gL:'open'}],[{t:0,pose:'sit',face:'sweet',yaw:.3}],[{t:0,pose:'sit',face:'sweet',yaw:.3},{t:1.6,face:'happy',tilt:5}],[crumbs,w8({motion:tick(0)})])});
  add(W(54,'they',1),{id:'forward',insert:'flip',from:480,to:485,at:.15,step:.62,snap:true,ap:'PM',sfx:[0,1,2,3,4].map(i=>({t:.15+i*.62,n:'snap',g:.6}))});
  add(W(54,'and'),{id:'gone',insert:'flip',from:489,to:490,at:.5,step:.3,snap:true,ap:'PM',sfx:[{t:.5,n:'snap',g:.6}]});
  add(L(55),{id:'was there',...solo('milo','kitchen',-.15,-.35,1.55,[{t:0,pose:'sit',face:'sweet',yaw:.25},{t:1.5,face:'happy',tilt:6}],{y:.33,low:.17,mood:'golden',p:.2})});
  add(L(56),{id:'this goat',...solo('grandpa','kitchen',.4,-.42,1.6,[{t:0,pose:'sit',face:'smile',yaw:-.3},{t:.5,hR:[24,-66],gR:'point',face:'happy',yaw:-.3}],{y:.12,low:.16,mood:'golden'})});
  add(E(56)+.1,{id:'goat!',insert:'goat',talk:true,sfx:[{t:.1,n:'pop'}]});
  add(E(56)+1.15,{id:'laughing',...table('golden',[{t:0,pose:'sit',face:'happy',hL:[-30,-60],hR:[30,-60],gL:'open',gR:'open'}],[{t:0,pose:'sit',face:'happy',tilt:-7}],[{t:0,pose:'sit',face:'happy',tilt:8},{t:.4,tilt:-6}],[crumbs,w8({motion:tick(.6)})])});
  add(L(57),{id:'next day',insert:'flip',from:420,to:420,ring:false,sfx:[]});
  add(W(57,'the',1),{id:'rings',insert:'flip',from:420,to:420,ring:true,sfx:ring.slice(0,4)});
  add(L(58),{id:'looks at clock',...bed([{t:0,pose:'behind',face:'flat'},{t:.4,yaw:.45}],{d:1.8})});
  add(W(58,'he'),{id:'considers',...bed([{t:0,pose:'pointUp',hR:[27,-70],hL:[-20,-52],face:'smug',tilt:4},{t:.75,pose:'behind',face:'flat',tilt:0},{t:1.1,face:'smile'}],{d:1.45})});
  add(L(59),{id:'got up',...bed(null,{d:2.2}),sfx:[{t:0,n:'whoosh'}]});
  add(E(59)-.1,{id:'stretch',...solo('milo_pj','bedroom',.1,-.4,2.4,[{t:0,pose:'cheer',face:'closed',lift:3},{t:.6,pose:'hips',face:'happy'}]),sfx:[{t:0,n:'sparkle',g:.7}]});
  add(L(60),{id:'by the way',...solo('milo','street',-.2,.3,1.9,[{t:0,pose:'hips',face:'smug'},{t:1,pose:'pointUp',hR:[24,-70],face:'smile'}])});
  add(W(60,'but'),{id:'to people',insert:'phone',name:'Grandpa',sleeve:'#3f9a5f',msgs:[{text:'Five more minutes?',me:true,t:.3},{text:'For you? Ten.',t:1.3},{text:'P.S. The goat says hi.',t:2.1}],sfx:[.3,1.3,2.1].map(t=>({t,n:'pop',g:.7}))});
  add(W(60,'never'),{id:'never clocks',insert:'flip',from:420,to:421,at:1.4,step:.3,snap:true,eyes:true,sad:true,over:[{type:'fade',t:dur-W(60,'never')-.75,d:.7,out:true}],sfx:[{t:1.45,n:'snap'},{t:1.5,n:'ding',g:.7}]});
  // snap cuts to 1 ms before a frame: a cut exactly on one can give shot time -1e-16, which has no pose
  for(const q of S)q.start=q.start?Math.round(q.start*25)/25-.001:0;
  // Grandpa's half-shut 'smile' reads as stern under the cap: always the open, warm face
  for(const q of S)for(const p of q.actors||[])if(p.id==='grandpa')p.act=p.act.map(k=>k.face==='smile'?{...k,face:'sweet'}:k);
  return{title:'The Boy Who Borrowed Time',dur,lines,cast,sets,props,inserts,overlays,shots:S};
}
