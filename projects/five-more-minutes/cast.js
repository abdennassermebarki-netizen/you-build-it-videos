// Cast, hallway set and caption overlay shared by story.js and looks.js.
import {INK,clamp,ease,rr} from '/studio/util.js';
import {S,P,plane,box,cyl,mat,at,grp,blob} from '/studio/sets.js';
export const cast={
  you_pj:{hair:'curls',hairCol:'#d9702b',top:'shirt',topCol:'#efb02f',pants:'#e0a024',shoes:'#fff1d6',freckles:true,scale:.8,seed:2},
  you:{hair:'curls',hairCol:'#d9702b',top:'cardigan',topCol:'#3f9a5f',trim:'#fff1d6',pants:'#3b4a78',shoes:'#c8402c',freckles:true,scale:.8,seed:2},
  mum:{hair:'ponytail',hairCol:'#3a2230',top:'dress',topCol:'#8a3a78',trim:'#f3c6dc',pants:'#4a3a5e',shoes:'#e9a62c',lashes:true,seed:4},
  teacher:{hair:'bun',hairCol:'#a9a6b4',top:'shirt',topCol:'#1f8f96',pants:'#5a4a62',shoes:'#38355c',glasses:INK,seed:9,scale:1.02},
  grandpa:{hair:'cap',hairCol:'#f1eef2',hat:'#8a6a48',top:'plaid',topCol:'#b8442f',pants:'#6b5b4a',shoes:'#4a2f22',moustache:'#fbf8fb',browCol:'rgba(0,0,0,0)',build:1.1,seed:12,scale:1.03}
};
export const sets={
  hall:()=>{const w=4.4,d=4.4,h=2.75,W={top:'#f2d79a',low:'#2f7f86',ink:'#d98a3a',rail:1.1};
    const g=grp(plane(w,d,mat(S.planks(w,d,'#9c5a2c')),[0,0,0],{rot:[-Math.PI/2,0,0]}),plane(w,h,mat(S.wall(w,h,W)),[0,h/2,-2.2]),
      plane(d+2.4,h,mat(S.wall(d+2.4,h,W)),[-w/2,h/2,1.2],{rot:[0,Math.PI/2,0]}),plane(d+2.4,h,mat(S.wall(d+2.4,h,W)),[w/2,h/2,1.2],{rot:[0,-Math.PI/2,0]}),plane(w,d+2.4,mat('#c79a68'),[0,h,1.2],{rot:[Math.PI/2,0,0]}));
    for(const[y,q]of[[.06,.12],[1.1,.05]])g.add(box(w,q,.035,'#f2e2cc',[0,y,-2.185],{cast:false}));
    g.add(at(P.door('#c8482f'),.25,0,-2.17),at(P.frame('boat',.5,.42,'#f0b334'),-.95,1.75,-2.17),at(P.plant(.95,5,'#2f62c9'),1.35,0,-1.75),plane(1.5,1,mat(S.patch('#e9a62c','#e0533a')),[.25,.009,-1.1],{rot:[-Math.PI/2,0,0]}));
    return{root:g,sun:{dir:[.7,.6,.75],holes:[[-.95,1.3,-2.2,1,1.4],[.6,0,.3,1.1,1.3]]}};}
};
// Captions: short chunks in the speaker's colour, kept clear of the Shorts/Reels buttons.
const NAME={mum:['MUM','#a3478f'],teacher:['TEACHER','#1f8f96'],grandpa:['GRANDPA','#c04a33'],you:['YOU','#2f8a50'],you_pj:['YOU','#d98a10']};
export const overlays={cap(g,W,H,t,o,sh,st){const abs=sh.start+t,l=[...st.s.lines].reverse().find(l=>abs>=l.start-.05);if(!l||abs>l.end+.35)return;
  const C=[[]];for(const w of l.words){const c=C[C.length-1];c.push(w);if(/[.?!,]$/.test(w[0])&&c.length>1||c.length>=5)C.push([]);}
  if(!C[C.length-1].length)C.pop();if(C.length>1&&C[C.length-1].length===1&&C[C.length-2].length>3)C[C.length-1].unshift(C[C.length-2].pop());
  const c=[...C].reverse().find(c=>abs>=c[0][1]-.05)||C[0],who=NAME[l.who],s=.9+.1*ease.back(clamp((abs-c[0][1]+.05)/.16)),fs=W*.07;
  g.translate(W/2,H*.735);g.scale(s,s);g.font=`800 ${fs}px Poppins`;g.textAlign='center';g.textBaseline='middle';g.lineJoin='round';
  const R=[''];for(const[w]of c){const q=R[R.length-1];if(q&&g.measureText(q+' '+w).width>W*.8)R.push(w);else R[R.length-1]=q?q+' '+w:w;}
  R.forEach((r,i)=>{const y=i*fs*1.18;g.strokeStyle=INK;g.lineWidth=fs*.3;g.strokeText(r,0,y);g.fillStyle='#fff';g.fillText(r,0,y);});
  if(who){g.font=`800 ${fs*.5}px Poppins`;const w=g.measureText(who[0]).width+fs*.7,y=-fs*1.12;rr(g,-w/2,y-fs*.4,w,fs*.8,fs*.4);g.fillStyle=who[1];g.strokeStyle=INK;g.lineWidth=fs*.1;g.stroke();g.fill();g.fillStyle='#fff';g.fillText(who[0],0,y+fs*.03);}}};
