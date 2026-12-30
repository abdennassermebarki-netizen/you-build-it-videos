const {chromium}=require('playwright'),fs=require('fs');
const b64=f=>fs.readFileSync(f).toString('base64');
const F=`@font-face{font-family:LG;src:url(data:font/woff2;base64,${b64('node_modules/@fontsource/league-gothic/files/league-gothic-latin-400-normal.woff2')})}@font-face{font-family:IN;src:url(data:font/woff2;base64,${b64('node_modules/@fontsource/inter/files/inter-latin-600-normal.woff2')})}`;
const INK='#15110f',AMB='#ffb81c',CRM='#fff3d9',RED='#e2371f';
// the mark: an eye whose iris is a film reel
const mark=(()=>{let h='';for(let i=0;i<5;i++){const a=(-90+i*72)*Math.PI/180;h+=`<circle cx="${Math.cos(a)*92}" cy="${Math.sin(a)*92}" r="36" fill="${AMB}"/>`}
return `<path d="M-345 0C-235 -170 -115 -232 0 -232S235 -170 345 0C235 170 115 232 0 232S-235 170 -345 0Z" fill="${CRM}"/><circle r="172" fill="${INK}"/>${h}<circle r="30" fill="${RED}"/>`})();
const avatar=`<svg xmlns="http://www.w3.org/2000/svg" width="1024" height="1024" viewBox="-512 -512 1024 1024"><rect x="-512" y="-512" width="1024" height="1024" fill="${AMB}"/><g transform="scale(1.16)">${mark.replace('fill="'+CRM+'"/>','fill="'+CRM+'" stroke="'+INK+'" stroke-width="30" stroke-linejoin="round"/>')}</g></svg>`;
// cover 2560x1440; everything that matters sits in the centre 1546x423 (x 507-2053, y 508-931)
let holes='';for(let x=-20;x<2600;x+=96)for(const y of [58,1318])holes+=`<rect x="${x}" y="${y}" width="50" height="64" rx="12" fill="${AMB}"/>`;
const cover=`<svg xmlns="http://www.w3.org/2000/svg" width="2560" height="1440"><rect width="2560" height="1440" fill="${INK}"/>
<path d="M725 600L2560 -80V1520L725 840Z" fill="${AMB}"/>
<rect width="2560" height="180" fill="${INK}"/><rect y="1260" width="2560" height="180" fill="${INK}"/>${holes}<g transform="translate(725 720) scale(.58)">${mark}</g>
<text x="988" y="800" font-family="LG" font-size="282" letter-spacing="4" fill="${INK}" textLength="1010" lengthAdjust="spacingAndGlyphs">SCENEOLOGY</text>
<text x="994" y="872" font-family="IN" font-weight="600" font-size="46" fill="${INK}">The true story behind the scene</text></svg>`;
(async()=>{const b=await chromium.launch();
const shot=async(svg,w,h,o)=>{const p=await b.newPage({viewport:{width:w,height:h}});await p.setContent(`<style>${F}*{margin:0}svg{display:block}</style>${svg}`);await p.evaluate(()=>document.fonts.ready);await p.screenshot({path:o});await p.close()};
await shot(avatar,1024,1024,'sceneology-profile.png');await shot(cover,2560,1440,'sceneology-cover.png');
const i=f=>'data:image/png;base64,'+b64(f);
await shot(`<body style="background:#fff;padding:20px;width:1160px"><div style="display:flex;gap:30px;align-items:center">${[300,98,48,28].map(s=>`<img src="${i('sceneology-profile.png')}" style="width:${s}px;border-radius:50%">`).join('')}</div><img src="${i('sceneology-cover.png')}" style="width:900px;margin-top:20px;display:block"><div style="width:1100px;height:301px;margin-top:20px;background:url(${i('sceneology-cover.png')}) center/1821px"></div></body>`,1200,1200,'preview.png');await b.close()})();
