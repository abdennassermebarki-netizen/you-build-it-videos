// node brand.mjs -> profile.png (800x800), banner.png (2560x1440), preview.png.  Font: Lilita One (OFL)
import { createRequire } from 'module'; import fs from 'fs'; const { chromium } = createRequire('/')('playwright');
const F = fs.readFileSync('LilitaOne.ttf').toString('base64');
const POT = '#b9431d', DARK = '#8f3012', CREAM = '#fff1dc', SUN = '#ffc52e', TEAL = '#14908c', INK = '#2b1510', WOOD = '#d99a5b', STEEL = '#cfd6d8';
// Each finger points up from (0,0) at the palm; len is where the skin-coloured handle ends.
const fin = (x, y, r, w, len, tip) => `<g transform="translate(${x} ${y}) rotate(${r})"><rect x="${-w/2}" y="${-len}" width="${w}" height="${len+70}" rx="14" fill="${CREAM}"/><g transform="translate(0 ${-len})">${tip}</g></g>`;
const pencil = `<path d="M-41 26V-70L0-150L41-70V26Z" fill="${SUN}"/><path d="M-41-70L0-150L41-70Q28-54 14-70Q0-54-14-70Q-28-54-41-70Z" fill="${CREAM}"/><path d="M-15-121L0-150L15-121Z" fill="${INK}"/>`;
const brush = `<rect x="-44" y="-44" width="88" height="70" fill="${STEEL}"/><rect x="-44" y="-22" width="88" height="10" fill="#97a3a6"/><path d="M-44-44C-62-110-24-140 6-186C14-140 60-112 44-44Z" fill="${TEAL}"/>`;
const chisel = `<rect x="-42" y="-10" width="84" height="36" fill="${SUN}"/><path d="M-30-10V-128L30-160V-10Z" fill="${STEEL}"/><path d="M-30-128L30-160V-134L-30-102Z" fill="#fff"/>`;
const driver = `<rect x="-36" y="-14" width="72" height="40" fill="${TEAL}"/><path d="M-13-14V-84L-24-104V-128H24V-104L13-84V-14Z" fill="${STEEL}"/>`;
const hand = `<g>${fin(288,400,-17,76,96,driver)}${fin(362,372,-6,84,128,chisel)}${fin(447,370,4,88,132,brush)}${fin(530,396,15,82,104,pencil)}
<path d="M242 400Q240 372 270 372H548Q576 372 574 400L570 470C598 446 640 404 668 396C704 388 720 424 700 450C664 496 610 566 566 616C530 660 486 684 418 684C316 684 262 628 254 540Z" fill="${CREAM}"/>
<path d="M330 470Q410 440 490 474M340 540Q400 516 462 536" fill="none" stroke="${POT}" stroke-width="15" stroke-linecap="round"/></g>`;
const css = `@font-face{font-family:L;src:url(data:font/ttf;base64,${F})}*{margin:0;box-sizing:border-box}body{background:${POT};overflow:hidden}svg{position:absolute}`;
const profile = `<style>${css}</style><svg viewBox="0 0 800 800" width="800" height="800"><rect width="800" height="800" fill="${POT}"/><g transform="translate(404 412) scale(.95) translate(-462 -390)">${hand}</g></svg>`;
// Simple objects, each about 200 wide, standing on y=0
const O = {
 vase: `<path d="M-34-200H34L28-168C80-140 84-60 44 0H-44C-84-60-80-140-28-168Z" fill="${CREAM}"/><path d="M-66-96Q0-74 66-96V-70Q0-48-66-70Z" fill="${TEAL}"/>`,
 lamp: `<path d="M-52-210H52L92-110H-92Z" fill="${SUN}"/><rect x="-9" y="-110" width="18" height="86" fill="${WOOD}"/><rect x="-56" y="-26" width="112" height="26" rx="8" fill="${WOOD}"/>`,
 chair: `<path d="M-66-220h24V0h-24zM42-110h24V0H42z" fill="${WOOD}"/><path d="M-66-122H76v28H-66zM-50-206H40v26H-50zM-50-166H40v22H-50z" fill="${CREAM}"/><path d="M40-220h22v112H40z" fill="${WOOD}"/>`,
 plant: `<path d="M0-96C-10-160-60-190-92-186C-92-140-50-104 0-96C0-170 22-214 60-230C80-180 50-120 0-96Z" fill="${TEAL}"/><path d="M-62-100H62L46 0H-46Z" fill="${CREAM}"/><rect x="-70" y="-108" width="140" height="28" rx="6" fill="${SUN}"/>`,
 house: `<rect x="-62" y="-140" width="124" height="140" fill="${CREAM}"/><path d="M-92-130L0-214L92-130L76-112L0-180L-76-112Z" fill="${TEAL}"/><circle cy="-82" r="25" fill="${INK}"/><rect x="-6" y="-46" width="12" height="26" rx="6" fill="${WOOD}"/>`,
 bench: `<path d="M-118-86H118v26H-118z" fill="${CREAM}"/><path d="M-118-168H118v22H-118zM-118-132H118v22H-118z" fill="${SUN}"/><path d="M-104-172h20V0h-20zM84-172h20V0H84z" fill="${WOOD}"/>`,
};
const row = (y, s, list) => `<rect x="0" y="${y}" width="2560" height="30" fill="${WOOD}"/><rect x="0" y="${y+30}" width="2560" height="14" fill="${DARK}"/>` + list.map(([k, x]) => `<g transform="translate(${x} ${y}) scale(${s})">${O[k]}</g>`).join('');
// Name and logo stay inside the centre 1235x338 that every device shows.
const banner = `<style>${css}.n{position:absolute;left:962px;top:596px;width:870px;font:200px/1 L;font-size:138px;color:${CREAM};white-space:nowrap}.s{position:absolute;left:968px;top:758px;font:45px/1.2 L;color:${SUN};white-space:nowrap}</style>
<svg viewBox="0 0 2560 1440" width="2560" height="1440"><rect width="2560" height="1440" fill="${POT}"/>
${row(395,1.12,[['vase',230],['bench',640],['lamp',1050],['plant',1420],['chair',1790],['house',2260]])}
${row(1260,1.12,[['house',300],['plant',700],['chair',1090],['vase',1480],['bench',1890],['lamp',2310]])}
<g transform="translate(330 868) scale(1.25)">${O.lamp}</g><g transform="translate(2270 868) scale(1.25)">${O.plant}</g><rect x="0" y="868" width="590" height="26" fill="${WOOD}"/><rect x="1990" y="868" width="570" height="26" fill="${WOOD}"/>
<g transform="translate(815 720) scale(.47) translate(-462 -390)">${hand}</g></svg><div class="n">Hands Did That</div><div class="s">Real people. Real builds. Every step explained.</div>`;
const b = await chromium.launch();
const shot = async (html, w, h, path) => { const p = await b.newPage({ viewport: { width: w, height: h } }); await p.setContent(html); await p.evaluate(() => document.fonts.ready); if (path === 'banner.png') console.log(await p.evaluate(() => [...document.querySelectorAll('.n,.s')].map(e => { const r = document.createRange(); r.selectNodeContents(e); const q = r.getBoundingClientRect(); return [q.left, q.right, q.top, q.bottom].map(Math.round); }))); await p.screenshot({ path }); await p.close(); };
await shot(profile, 800, 800, 'profile.png'); await shot(banner, 2560, 1440, 'banner.png');
const u = f => 'data:image/png;base64,' + fs.readFileSync(f).toString('base64');
await shot(`<style>*{margin:0}body{background:#ddd;font:600 22px Inter;padding:20px}img,div.c{display:block;margin:8px 0 18px}.c{background:url(${u('banner.png')}) center/1280px}</style>full (TV)<img src="${u('banner.png')}" width="960">desktop<div class="c" style="width:1280px;height:212px"></div>phone<div class="c" style="width:618px;height:169px"></div>profile sizes<div style="display:flex;gap:24px;align-items:center">${[240,96,48,28].map(s => `<img src="${u('profile.png')}" width="${s}" style="border-radius:50%">`).join('')}</div>`, 1320, 1420, 'preview.png');
await b.close();
