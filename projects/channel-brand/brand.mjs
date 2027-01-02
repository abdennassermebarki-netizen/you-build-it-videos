// node brand.mjs -> profile.png (800x800), banner.png (2560x1440), preview.png
import { createRequire } from 'module'; const { chromium } = createRequire('/')('playwright');
const ring = (cx, cy, rx, ry, w) => { let d = ''; for (let i = 0; i <= 66; i++) { const a = -1.9 + i * .1; d += (i ? 'L' : 'M') + (cx + rx * (1 + .05 * Math.sin(i * .21)) * Math.cos(a)).toFixed(1) + ' ' + (cy + ry * (1 + .04 * Math.cos(i * .17)) * Math.sin(a)).toFixed(1); } return `<path d="${d}" fill="none" stroke="#ff3434" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round"/>`; };
const eye = (x, y, r, dx = 0) => `<circle cx="${x}" cy="${y}" r="${r * 1.9}" fill="url(#g)"/><circle cx="${x}" cy="${y}" r="${r}" fill="#ffe98a"/><ellipse cx="${x + dx}" cy="${y}" rx="${r * .4}" ry="${r * .66}" fill="#0a0d18"/><circle cx="${x + dx + r * .2}" cy="${y - r * .3}" r="${r * .14}" fill="#fff"/>`;
const defs = `<defs><clipPath id="c"><ellipse cx="400" cy="405" rx="318" ry="306"/></clipPath><radialGradient id="g"><stop offset=".35" stop-color="#ffd628" stop-opacity=".5"/><stop offset="1" stop-color="#ffd628" stop-opacity="0"/></radialGradient></defs>`;
const css = `*{margin:0;box-sizing:border-box}body{background:#0a0d18;font-family:Inter;overflow:hidden}svg{position:absolute;inset:0}`;
const head = (x, y, s) => `<g transform="translate(${x} ${y}) scale(${s})"><path d="M-230 330C-225 80-200-40-178-92L-160-196Q-150-222-126-204L-62-150Q0-166 62-150L126-204Q150-222 160-196L178-92C200-40 225 80 230 330L-230 330Z" fill="#1c2338"/>${eye(-78, -14, 52, 8)}${eye(78, -14, 52, 8)}</g>`;
const profile = `<style>${css}</style><svg viewBox="0 0 800 800" width="800" height="800">${defs}<rect width="800" height="800" fill="#0a0d18"/><g clip-path="url(#c)">${head(400, 425, 1.12)}</g>${ring(400, 405, 318, 306, 40)}</svg>`;
// Text and circle stay in the centre 1235x338 area that every device shows.
const banner = `<style>${css}.t{position:absolute;left:1075px;top:569px;width:930px;color:#fff;font-weight:900;letter-spacing:-.035em;font-size:116px;line-height:.96}.t b{color:#ffd628;font-weight:900}.s{font:600 36px Inter;letter-spacing:-.005em;color:#c9cede;margin-top:20px}.f{position:absolute;left:0;right:0;bottom:0;height:420px;background:linear-gradient(#0a0d1800,#141a2c)}</style><div class="f"></div>
<svg viewBox="0 0 2560 1440" width="2560" height="1440">${defs}
${[[210,430,15],[2290,380,19],[2120,1080,13],[420,1130,18],[560,300,10],[1880,240,11]].map(([x,y,r])=>`<g opacity=".5">${eye(x,y,r,3)}${eye(x+r*3,y,r,3)}</g>`).join('')}
<svg x="722" y="551" width="338" height="338" viewBox="0 0 800 800" style="position:static"><g clip-path="url(#c)">${head(400, 425, 1.12)}</g>${ring(400, 405, 318, 306, 40)}</svg></svg>
<div class="t">Wait,<br>look <b>behind</b><div class="s">Real clips. The part you missed.</div></div>`;
const b = await chromium.launch();
const shot = async (html, w, h, path) => { const p = await b.newPage({ viewport: { width: w, height: h } }); await p.setContent(html); await p.evaluate(() => document.fonts.ready); await p.screenshot({ path }); await p.close(); };
await shot(profile, 800, 800, 'profile.png'); await shot(banner, 2560, 1440, 'banner.png');
const fs = await import('fs'); const u = f => 'data:image/png;base64,' + fs.readFileSync(f).toString('base64');
await shot(`<style>*{margin:0}body{background:#ddd;font:600 22px Inter;padding:20px}img,div.c{display:block;margin:8px 0 18px}.c{background:url(${u('banner.png')}) center/1280px;}</style>full (TV)<img src="${u('banner.png')}" width="960">desktop<div class="c" style="width:1280px;height:212px"></div>phone<div class="c" style="width:618px;height:169px"></div>profile sizes<div style="display:flex;gap:24px;align-items:center">${[240, 96, 48, 28].map(s => `<img src="${u('profile.png')}" width="${s}" style="border-radius:50%">`).join('')}</div>`, 1320, 1420, 'preview.png');
await b.close();
