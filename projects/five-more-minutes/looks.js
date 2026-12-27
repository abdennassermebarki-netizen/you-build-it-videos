// Look check: one still per character. render.py PROJECT stills ... --story looks.js --size 1080x1920
import {cast,sets,overlays} from '/project/cast.js';
export default()=>{const q=[
  ['you_pj','Five more minutes.','bedroom','sweet',{pose:'idle',tilt:7,hR:[8,-60],gR:'fist',face:'closed',mouth:'small'},.8,0,'day'],
  ['mum',"Up! You'll be late!",'bedroom','yell',{pose:'hips',face:'yell'},1,0,'day'],
  ['teacher',"Time's up. Pens down!",'classroom','flat',{pose:'pointUp',face:'flat'},1.02,0,'day'],
  ['you','Five more minutes.','classroom','smug',{pose:'shrug',face:'smug'},.8,0,'day'],
  ['grandpa','There you are!','hall','happy',{pose:'wave',hR:[25,-68],face:'happy'},1.03,.25,'golden']];
  return{dur:10,cast,sets,overlays,lines:q.map(([who,text],i)=>({who,text,start:i*2,end:i*2+1.9,words:text.split(' ').map((w,k)=>[w,i*2,i*2+1.9])})),
  shots:q.map(([id,,set,,a,s,x,mood],i)=>({id,dur:2,set,mood,dof:3,cam:{pos:[x+(set==='classroom'?.05:.25),1.2*s+.15,-.6+2.75*s],at:[x,.72*s,-.6],fov:46},actors:[{id,pos:[x,-.6],act:[{t:0,...a}]}],over:[{type:'cap'}]}))};};
