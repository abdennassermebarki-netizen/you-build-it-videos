// Cast, hallway set and caption overlay for the long film (same look as ../five-more-minutes).
import {INK,clamp,ease,rr} from '/studio/util.js';
import {S,P,plane,box,cyl,ball,mat,at,grp,blob,glow,tex} from '/studio/sets.js';
export const cast={
  milo_pj:{hair:'curls',hairCol:'#d9702b',top:'shirt',topCol:'#efb02f',pants:'#e0a024',shoes:'#fff1d6',freckles:true,scale:.8,seed:2},
  milo:{hair:'curls',hairCol:'#d9702b',top:'cardigan',topCol:'#3f9a5f',trim:'#fff1d6',pants:'#3b4a78',shoes:'#c8402c',freckles:true,scale:.8,seed:2},
  mum:{hair:'ponytail',hairCol:'#3a2230',top:'dress',topCol:'#8a3a78',trim:'#f3c6dc',pants:'#4a3a5e',shoes:'#e9a62c',lashes:true,seed:4},
  zoe:{hair:'buns',hairCol:'#2f2030',top:'dungarees',topCol:'#e8759a',trim:'#5b6fd0',pants:'#5b6fd0',lashes:true,skin:'#f3d3b8',scale:.78,seed:21},
  sam:{hair:'short',hairCol:'#e0b04a',top:'hoodie',topCol:'#7a4fb0',trim:'#fff1d6',pants:'#3a3d5e',scale:.82,seed:23},
  ada:{hair:'bob',hairCol:'#6b3a1e',top:'tee',topCol:'#2f8fc4',trim:'#ffd257',badge:1,lashes:true,scale:.77,seed:26},
  ben:{hair:'beanie',hat:'#e0452c',hairCol:'#2a1a20',top:'shirt',topCol:'#e9c23c',skin:'#e8bd98',scale:.8,seed:29},
  teacher:{hair:'bun',hairCol:'#a9a6b4',top:'shirt',topCol:'#1f8f96',pants:'#5a4a62',shoes:'#38355c',glasses:INK,seed:9,scale:1.02},
  grandpa:{hair:'cap',hairCol:'#f1eef2',hat:'#8a6a48',top:'plaid',topCol:'#b8442f',pants:'#6b5b4a',shoes:'#4a2f22',moustache:'#fbf8fb',browCol:'rgba(0,0,0,0)',build:1.1,seed:12,scale:1.03}
};
export const sets={
  hall:()=>{const w=4.4,d=4.4,h=2.75,W={top:'#f2d79a',low:'#2f7f86',ink:'#d98a3a',rail:1.1};
    const g=grp(plane(w,d,mat(S.planks(w,d,'#9c5a2c')),[0,0,0],{rot:[-Math.PI/2,0,0]}),plane(w,h,mat(S.wall(w,h,W)),[0,h/2,-2.2]),
      plane(d+2.4,h,mat(S.wall(d+2.4,h,W)),[-w/2,h/2,1.2],{rot:[0,Math.PI/2,0]}),plane(d+2.4,h,mat(S.wall(d+2.4,h,W)),[w/2,h/2,1.2],{rot:[0,-Math.PI/2,0]}),plane(w,d+2.4,mat('#c79a68'),[0,h,1.2],{rot:[Math.PI/2,0,0]}));
    for(const[y,q]of[[.06,.12],[1.1,.05]])g.add(box(w,q,.035,'#f2e2cc',[0,y,-2.185],{cast:false}));
    g.add(box(1.02,2.12,.05,'#f3e2c8',[.25,1.06,-2.19],{cast:false}),plane(.88,2.02,glow(tex(128,300,g=>{const l=g.createLinearGradient(0,0,0,300);l.addColorStop(0,'#5a3f9a');l.addColorStop(.6,'#f0785a');l.addColorStop(1,'#ffc97a');g.fillStyle=l;g.fillRect(0,0,128,300);g.fillStyle='#3b2560';g.fillRect(0,236,128,64);g.fillRect(8,180,44,60);g.fillRect(74,200,50,40);g.fillStyle='#ffe08a';for(const[x,y]of[[16,192],[34,192],[16,212],[86,212],[104,212]])g.fillRect(x,y,9,11);})),[.25,1.01,-2.16],{recv:false}),at(P.frame('boat',.5,.42,'#f0b334'),-.95,1.75,-2.17),at(P.plant(.95,5,'#2f62c9'),1.35,0,-1.75),plane(1.5,1,mat(S.patch('#e9a62c','#e0533a')),[.25,.009,-1.1],{rot:[-Math.PI/2,0,0]}));
    return{root:g,sun:{dir:[.7,.6,.75],holes:[[-.95,1.3,-2.2,1,1.4],[.6,0,.3,1.1,1.3]]}};}
};
// Kid tucked up in bed, seen from above: an upright mattress with the blanket in front of the puppet.
sets.bed=()=>{const g=grp(plane(6,6,mat(S.planks(6,6,'#8a5a3a')),[0,1,-.3]),box(1.75,2.75,.2,'#c99257',[0,.62,-.2],{r:.06}),box(1.6,2.6,.16,'#8fa8e8',[0,.6,-.1],{r:.08}),box(1.15,.72,.16,'#e8ecff',[0,1.03,-.02],{r:.08,rot:[0,0,.05]}),
  box(1.72,1.5,.1,mat(S.motif(1.72,1.5,'#2f62c9','#fff1d6','#f2b632')),[0,-.17,.26],{r:.05}),box(1.74,.17,.12,'#fff1d6',[0,.56,.28],{r:.05}));return{root:g,sun:{dir:[.55,.5,.8],holes:[[.35,1.15,0,1.3,1.1],[-.5,.05,.3,.9,.8]]}};};
export const props={
  hdoor:()=>grp(box(.86,2,.055,'#c8482f',[.43,1,0]),box(.6,.66,.02,'#a93a28',[.43,1.42,.035],{cast:false}),box(.6,.6,.02,'#a93a28',[.43,.56,.035],{cast:false}),ball(.035,'#f0b334',[.76,.98,.06])),
  wclock:(h,m)=>{const g=grp(cyl(.2,.2,.05,'#c8482f',[0,0,0],{rot:[Math.PI/2,0,0]}),cyl(.165,.165,.06,'#fff8e6',[0,0,0],{rot:[Math.PI/2,0,0]}));for(let i=0;i<12;i++){const a=i*Math.PI/6;g.add(box(.012,i%3?.02:.036,.01,INK,[Math.sin(a)*.135,Math.cos(a)*.135,.035],{r:0,rot:[0,0,-a],cast:false}));}
    const hand=(a,l,w)=>{const q=grp(box(w,l,.01,INK,[0,l/2,0],{r:0,cast:false}));q.position.z=.042;q.rotation.z=-a;return q;};const H=hand((h+m/60)*Math.PI/6,.075,.022),M=hand(m*Math.PI/30,.115,.014);g.add(H,M);g.userData.M=M;return g;},
  crumbs:()=>{const g=grp(cyl(.25,.25,.02,'#fff',[0,.01,0]));for(let i=0;i<22;i++){const a=i*2.4,r=.04+(i*37%17)/17*.17;g.add(ball(.008+(i%4)*.005,i%5?'#6a3320':'#fbe3c8',[Math.cos(a)*r,.028,Math.sin(a)*r]));}
    [['#ef5b7a',.3],['#3fb7d9',1.5],['#ffc83d',2.5]].forEach(([c,a],i)=>g.add(cyl(.009,.009,.11,c,[-.08+i*.08,.03,.02*i],{rot:[Math.PI/2,0,a]})));return g;},
  candle:()=>{const g=grp(cyl(.012,.012,.13,'#ffc83d',[0,.065,0]),cyl(.003,.003,.025,INK,[0,.14,0]),cyl(.05,.06,.05,'#6a3320',[0,.0,0]));g.userData.s=[];for(let i=0;i<9;i++){const b=ball(.012,glow('#e9e2f4',{transparent:true,opacity:.4,depthWrite:false}),[0,.16,0],{cast:false,recv:false});g.userData.s.push(b);g.add(b);}return g;}
};
export const smoke=(o,t)=>o.userData.s.forEach((b,i)=>{const u=(t*.55+i/9)%1;b.position.set(Math.sin(u*7+t)*.03*u,.155+u*.34,0);b.scale.setScalar(.5+u*2);b.material.opacity=.45*(1-u);});
export const overlays={
  zzz:(g,W,H,t,o)=>{for(let i=0;i<4;i++){const u=(t*.4+i/4)%1;g.save();g.translate(W*((o.x??.62)+u*.12+Math.sin(u*6)*.015),H*(.32-u*.26));g.rotate(.15);g.globalAlpha=Math.min(1,u*5,(1-u)*3);g.font=`800 ${H*(.05+u*.09)}px Poppins`;g.lineJoin='round';g.strokeStyle=INK;g.lineWidth=H*.018;g.strokeText('Z',0,0);g.fillStyle='#fff';g.fillText('Z',0,0);g.restore();}},
  // eyelids that stay shut until the cut (sp = seconds to move)
  lids:(g,W,H,t,o)=>{const u=ease.io(clamp(t/o.sp)),k=o.close?1-u:u;if(k>=1)return;g.fillStyle='#0d0620';for(const s of[-1,1]){const e=H/2+s*H*.62*k,m=H/2+s*H*(1.3*k-(k<.02?.01:0));g.beginPath();g.moveTo(0,s<0?0:H);g.lineTo(0,e);g.quadraticCurveTo(W/2,m,W,e);g.lineTo(W,s<0?0:H);g.fill();}}
};
