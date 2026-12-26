// The Toothbrush Who Was Scared of the Dark Cave: 40s, four connected 10s clips.
// Everything is a pure function of t. ?view=sheet draws the character reference sheet.
import { ExplainerStage } from "/core/runtime/stage.js";

const Q = new URLSearchParams(location.search);
// ?cut=short: 23s looping edit. cut-short.json maps story time -> screen time ([from, to, seconds on screen]).
const CUT = Q.get("cut") === "short" ? await (await fetch("./cut-short.json")).json() : null;
function storyTime(t) {
  if (!CUT) return t;
  t = ((t % CUT.duration) + CUT.duration) % CUT.duration;
  for (const [a, b, d] of CUT.segments) { if (t < d) return a + ((b - a) * t) / d; t -= d; }
  return CUT.segments.at(-1)[1];
}
const BIG = CUT ? 1.2 : 0.95; // Bristo's size outside the mouth
const INK = "#1b1029", TAU = Math.PI * 2;
const { sin, cos, abs, min, max, floor, exp, hypot, atan2, PI } = Math;
const clamp = (v, a = 0, b = 1) => min(b, max(a, v));
const lerp = (a, b, u) => a + (b - a) * u;
const sm = (u) => { u = clamp(u); return u * u * (3 - 2 * u); };
const seg = (t, a, b) => clamp((t - a) / (b - a));
const ramp = (t, a, b) => sm(seg(t, a, b));
const hash = (n) => { const s = sin(n * 127.1 + 311.7) * 43758.5453; return s - floor(s); };
const back = (u) => { u = clamp(u) - 1; return 1 + 2.7 * u * u * u + 1.7 * u * u; };
// damped wobble that starts at t0
const boing = (t, t0, f = 4, d = 5) => (t < t0 ? 0 : sin((t - t0) * f * TAU) * exp(-(t - t0) * d));
function kf(t, keys) {
  if (t <= keys[0][0]) return keys[0][1];
  for (let i = 1; i < keys.length; i++)
    if (t < keys[i][0]) return lerp(keys[i - 1][1], keys[i][1], sm(seg(t, keys[i - 1][0], keys[i][0])));
  return keys[keys.length - 1][1];
}
const kf2 = (t, keys) => [1, 2, 3].slice(0, keys[0].length - 1).map((j) => kf(t, keys.map((k) => [k[0], k[j]])));
function mix(a, b, u) {
  const p = (h) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16));
  const A = p(a), B = p(b); u = clamp(u);
  return `rgb(${A.map((v, i) => Math.round(lerp(v, B[i], u))).join(",")})`;
}

let c; // canvas context
function paint(fill, lw = 9) {
  if (fill) { c.fillStyle = fill; c.fill(); }
  if (lw) { c.strokeStyle = INK; c.lineWidth = lw; c.lineJoin = c.lineCap = "round"; c.stroke(); }
}
const ell = (x, y, rx, ry = rx, rot = 0) => { c.beginPath(); c.ellipse(x, y, max(0.1, rx), max(0.1, ry), rot, 0, TAU); };
const rr = (x, y, w, h, r) => { c.beginPath(); c.roundRect(x, y, w, max(0.1, h), r); };
const line = (pts, w, col) => {
  c.beginPath(); c.moveTo(...pts[0]);
  if (pts.length === 3) c.quadraticCurveTo(...pts[1], ...pts[2]); else pts.slice(1).forEach((p) => c.lineTo(...p));
  c.lineWidth = w; c.strokeStyle = col; c.lineCap = c.lineJoin = "round"; c.stroke();
};
const limb = (pts, w, col, o = 8) => { line(pts, w + o * 2, INK); line(pts, w, col); };
function at(x, y, rot, sx, sy, fn) { c.save(); c.translate(x, y); c.rotate(rot); c.scale(sx, sy); fn(); c.restore(); }
function star(x, y, r, n = 5, inner = 0.48, rot = -PI / 2) {
  c.beginPath();
  for (let i = 0; i < n * 2; i++) { const a = rot + (i * PI) / n, q = i % 2 ? r * inner : r; c.lineTo(x + cos(a) * q, y + sin(a) * q); }
  c.closePath();
}
function sparkle(x, y, r, col = "#ffffff") { if (r > 1) { star(x, y, r, 4, 0.28); paint(col, 5); } }
// union of circles with a single outline
function blobs(list, fill = "#ffffff", shade = "#bff3e2", o = 8) {
  c.fillStyle = INK; for (const [x, y, r] of list) { ell(x, y, r + o); c.fill(); }
  c.fillStyle = shade; for (const [x, y, r] of list) { ell(x, y, r); c.fill(); }
  c.fillStyle = fill; for (const [x, y, r] of list) { ell(x - r * 0.1, y - r * 0.16, r * 0.84); c.fill(); }
}
function bubble(x, y, r, a = 0.9) {
  c.save(); c.globalAlpha *= a; ell(x, y, r); c.fillStyle = "rgba(210,245,255,.35)"; c.fill();
  c.lineWidth = 5; c.strokeStyle = "#4aa9cf"; c.stroke();
  c.beginPath(); c.arc(x, y, r * 0.66, PI * 1.05, PI * 1.45); c.strokeStyle = "#fff"; c.lineWidth = r * 0.17; c.stroke(); c.restore();
}

/* ---------- BRISTO: origin at the feet, about 420 units tall ---------- */
function bristo(p) {
  const q = { x: 0, y: 0, s: 1, rot: 0, sq: 1, face: "worry", look: [0, 0], eye: 1, brow: 0, spread: 0, blow: 0,
    hl: [-88, -95], hr: [88, -95], fl: [-26, 0], fr: [26, 0], hat: 0, dizzy: 0, ...p };
  at(q.x, q.y, q.rot, q.s / Math.sqrt(q.sq), q.s * q.sq, () => {
    for (const [f, sx] of [[q.fl, -1], [q.fr, 1]]) {
      limb([[sx * 22, -78], [(sx * 26 + f[0]) / 2 + sx * 5, (f[1] - 78) / 2 - 10], [f[0], f[1] - 28]], 13, "#43b4f5", 6);
      c.beginPath(); c.moveTo(f[0] - 21, f[1] - 40); c.quadraticCurveTo(f[0] + sx * 48, f[1] - 40, f[0] + sx * 40, f[1] - 9); c.lineTo(f[0] - sx * 24, f[1] - 9); c.closePath(); paint("#f52f3f", 7);
      line([[f[0] - sx * 24, f[1] - 5], [f[0] + sx * 41, f[1] - 5]], 17, INK); line([[f[0] - sx * 24, f[1] - 5], [f[0] + sx * 41, f[1] - 5]], 7, "#fff");
    }
    // bristles, back row to front row
    for (let r = 0; r < 3; r++) for (let i = 0; i < 5; i++) {
      const u = (i - 2) / 2, x = u * 46, h = 88 - r * 26, bx = x + u * q.spread * 22 + q.blow * 26, y0 = -330 + r * 7;
      c.beginPath(); c.moveTo(x - 13, y0); c.lineTo(bx - 14, y0 - h + 10); c.quadraticCurveTo(bx, y0 - h - 10, bx + 14, y0 - h + 10); c.lineTo(x + 13, y0); c.closePath(); paint("#ffffff", 5);
      c.beginPath(); c.moveTo(bx - 14, y0 - h + 14); c.lineTo(bx - 14, y0 - h + 8); c.quadraticCurveTo(bx, y0 - h - 10, bx + 14, y0 - h + 10); c.lineTo(bx + 14, y0 - h + 14); c.closePath(); paint("#5fe8b6", 4);
    }
    rr(-67, -340, 134, 58, 25); paint("#2fa6ee", 8);
    // handle
    rr(-57, -305, 114, 240, 50); paint("#43b4f5", 0);
    c.save(); c.clip();
    c.fillStyle = "#2468d8"; c.fillRect(-60, -98, 120, 60);
    c.fillStyle = "#fff"; c.fillRect(-60, -133, 120, 26);
    c.fillStyle = "rgba(20,60,160,.20)"; c.fillRect(32, -310, 40, 300);
    c.fillStyle = "rgba(255,255,255,.55)"; rr(-46, -280, 11, 58, 6); c.fill();
    c.restore();
    rr(-57, -305, 114, 240, 50); paint(null, 9);
    // face
    c.fillStyle = "#ff9dbb"; for (const s of [-1, 1]) { ell(s * 40, -176, 13, 9); c.fill(); }
    for (const s of [-1, 1]) {
      const ex = s * 27, ey = -222;
      if (q.eye <= 0.12) { c.beginPath(); c.arc(ex, ey + 10, 19, PI * 1.12, PI * 1.88); c.lineWidth = 8; c.strokeStyle = INK; c.stroke(); }
      else {
        const big = q.eye > 1 ? q.eye : 1;
        ell(ex, ey, 27 * big, 33 * big * min(1, q.eye)); paint("#fff", 7); c.save(); c.clip();
        if (q.dizzy) { c.beginPath(); for (let a = 0; a < 15; a += 0.3) c.lineTo(ex + cos(a + q.dizzy) * a * 1.45, ey + sin(a + q.dizzy) * a * 1.5); c.lineWidth = 5; c.strokeStyle = "#5b2f16"; c.stroke(); }
        else {
          const lx = ex + q.look[0] * 11, ly = ey + q.look[1] * 13;
          ell(lx, ly, 17, 20); c.fillStyle = "#5b2f16"; c.fill(); ell(lx, ly, 9, 11); c.fillStyle = "#170a08"; c.fill();
          ell(lx - 6, ly - 8, 6.5); c.fillStyle = "#fff"; c.fill(); ell(lx + 6, ly + 8, 3); c.fill();
        }
        c.restore();
      }
      const by = ey - 44 - max(0, q.eye - 1) * 20; // brow > 0 worried, < 0 brave
      line([[ex - 15, by + s * q.brow * -9], [ex + 15, by + s * q.brow * 9]], 10, "#17337e");
    }
    const m = q.face; c.lineCap = "round";
    if (m === "worry") { c.beginPath(); c.moveTo(-20, -161); c.quadraticCurveTo(-10, -173, 0, -163); c.quadraticCurveTo(10, -153, 20, -165); c.lineWidth = 7; c.strokeStyle = INK; c.stroke(); }
    else if (m === "smile") { c.beginPath(); c.arc(0, -174, 19, 0.25, PI - 0.25); c.lineWidth = 7; c.strokeStyle = INK; c.stroke(); }
    else if (m === "oh") { ell(0, -160, 13, 17); paint("#8c1f3c", 6); }
    else if (m === "strain") { rr(-23, -174, 46, 22, 8); paint("#fff", 6); line([[-8, -173], [-8, -153]], 4, INK); line([[8, -173], [8, -153]], 4, INK); }
    else { c.beginPath(); c.moveTo(-28, -175); c.quadraticCurveTo(0, -168, 28, -175); c.quadraticCurveTo(22, -138, 0, -138); c.quadraticCurveTo(-22, -138, -28, -175); c.closePath(); paint("#8c1f3c", 6); c.save(); c.clip(); ell(0, -138, 17, 11); c.fillStyle = "#ff7d9a"; c.fill(); c.restore(); }
    // arms and gloves
    for (const [h, s] of [[q.hl, -1], [q.hr, 1]]) {
      const sx = s * 54, sy = -146, d = hypot(h[0] - sx, h[1] - sy);
      limb([[sx, sy], [(sx + h[0]) / 2 + s * max(0, 34 - d * 0.12), (sy + h[1]) / 2 + 16], h], 12, "#43b4f5", 6);
      const a = atan2(h[1] - sy, h[0] - sx);
      at(h[0], h[1], a, 1, 1, () => {
        for (let i = 0; i < 3; i++) { ell(20, (i - 1) * 13, 13, 8, (i - 1) * 0.35); paint("#fff", 6); }
        ell(3, -s * -17, 9, 7); paint("#fff", 6); ell(4, 0, 18, 17); paint("#fff", 6); ell(11, 0, 13, 13); c.fillStyle = "#fff"; c.fill();
      });
    }
    if (q.hat > 0) at(0, -398, 0, q.hat, q.hat, () => blobs([[-48, 6, 27], [48, 6, 27], [-22, -14, 32], [22, -14, 32], [0, 8, 30], [2, -46, 24]], "#fff", "#bff3e2", 7));
  });
}

/* ---------- MOMO ---------- */
const SKIN = "#a87bf0", SKIN_D = "#8a5cd9", LILAC = "#dcc6ff", TOOTH_X = [-150, 0, 150];
const MY = -60; // head offset in the scene
const lipTop = 880, openMax = 460;
const mouthBottom = (o) => lipTop + 22 + openMax * o; // in head space
function momoBody() {
  ell(540, 1130, 370, 330); paint(SKIN, 11);
  c.beginPath(); c.moveTo(30, 1950); c.bezierCurveTo(-50, 1500, 110, 1120, 540, 1120); c.bezierCurveTo(970, 1120, 1130, 1500, 1050, 1950); c.closePath(); paint(SKIN, 11);
  ell(540, 1720, 340, 380); c.fillStyle = LILAC; c.fill();
}
function bib(y = 0) {
  at(540, 1310 + y, 0, 1, 1, () => {
    const pts = []; for (let i = 0; i <= 10; i++) { const a = PI * (i / 10); pts.push([cos(a) * 300, sin(a) * 215]); }
    c.fillStyle = INK; for (const p of pts) { ell(p[0], p[1], 48); c.fill(); }
    c.fillStyle = "#fff"; for (const p of pts) { ell(p[0], p[1], 39); c.fill(); }
    c.beginPath(); c.ellipse(0, 0, 300, 215, 0, 0, TAU); paint("#ffd82e", 8);
    c.save(); c.clip(); ell(0, -205, 285, 200); paint(SKIN, 8); c.restore(); star(0, 142, 52); paint("#ff8a1e", 8);
  });
}
function tooth(x, y, w, h, up, clean) {
  // up = lower tooth (rounded top); otherwise upper tooth (rounded bottom)
  const r = up ? [40, 40, 14, 14] : [14, 14, 40, 40];
  rr(x - w / 2, y, w, h, r); paint(mix("#f3dc83", "#ffffff", clean), 8);
  c.save(); rr(x - w / 2, y, w, h, r); c.clip();
  if (clean < 1) { c.globalAlpha = 1 - clean; c.fillStyle = "#dcbc54"; ell(x + 22, y + h * 0.35, 13, 9); c.fill(); ell(x - 25, y + h * 0.66, 16, 10); c.fill(); }
  c.globalAlpha = 0.8; c.fillStyle = "#fff"; rr(x - w / 2 + 14, y + 16, 12, h * 0.4, 6); c.fill();
  c.restore();
}
function candy(kind, x, y, s = 1, sq = 1) {
  at(x, y, 0, s / Math.sqrt(sq), s * sq, () => {
    if (kind === 0) { ell(0, 0, 38, 36); paint("#ff4fa0", 8); }
    if (kind === 1) { rr(-37, -35, 74, 70, 15); paint("#ffc21a", 8); }
    if (kind === 2) { c.beginPath(); c.moveTo(-42, 32); c.quadraticCurveTo(-42, -40, 0, -42); c.quadraticCurveTo(42, -40, 42, 32); c.quadraticCurveTo(0, 44, -42, 32); c.closePath(); paint("#3fd14a", 8); }
    c.fillStyle = "rgba(255,255,255,.8)"; ell(-13, -14, 10, 7, -0.6); c.fill();
  });
}
function momoHead(p, inside = () => {}, frontTeeth = () => {}) {
  const q = { dx: 0, dy: 0, rot: 0, o: 1, pl: 0, pr: 0, eye: 1, look: [0, 0], brow: 0, happy: 0, dark: 1, clean: [0, 0, 0, 0, 0, 0], ...p };
  at(540 + q.dx, 1000 + q.dy, q.rot, 1, 1, () => {
    c.translate(-540, -1000);
    for (const s of [-1, 1]) { const w = q.ear || 0; at(540 + s * 262, 392, s * (0.35 + w), 1, 1, () => { ell(0, 0, 72, 82); paint(SKIN, 10); ell(0, 6, 40, 48); c.fillStyle = "#ff9fc6"; c.fill(); }); }
    ell(540, 620, 345, 292); paint(SKIN, 11);
    ell(540, 880, 370, 205); paint(SKIN, 11);
    // jowls that inflate; the cranium overlaps them so the outline is continuous
    for (const [s, pf] of [[-1, q.pl], [1, q.pr]]) { ell(540 + s * (225 + pf * 45), 850 - pf * 5, 235 + pf * 78, 235 + pf * 70); paint(SKIN, 11); }
    ell(540, 620, 338, 286); c.fillStyle = SKIN; c.fill(); ell(540, 850, 300, 200); c.fill();
    c.save(); ell(540, 620, 338, 286); c.clip(); c.fillStyle = "rgba(255,255,255,.20)"; ell(430, 400, 160, 60, -0.35); c.fill(); c.restore();
    // eyes
    for (const s of [-1, 1]) {
      const ex = 540 + s * 128, ey = 545;
      if (q.happy > 0.5 || q.eye < 0.1) { c.beginPath(); if (q.happy > 0.5) c.arc(ex, ey + 38, 66, PI * 1.12, PI * 1.88); else c.arc(ex, ey - 24, 66, PI * 0.14, PI * 0.86); c.lineWidth = 15; c.strokeStyle = INK; c.lineCap = "round"; c.stroke(); }
      else {
        ell(ex, ey, 84, 100); paint("#fff", 10); c.save(); ell(ex, ey, 79, 95); c.clip();
        const lx = ex + q.look[0] * 30, ly = ey + q.look[1] * 38;
        ell(lx, ly, 52, 60); c.fillStyle = "#a8692a"; c.fill(); ell(lx, ly + 10, 42, 44); c.fillStyle = "#c98a3a"; c.fill(); ell(lx, ly, 30, 36); c.fillStyle = "#1c0d0a"; c.fill();
        ell(lx - 18, ly - 24, 18, 20); c.fillStyle = "#fff"; c.fill(); ell(lx + 18, ly + 22, 9); c.fill();
        if (q.eye < 1) { c.fillStyle = SKIN_D; c.fillRect(ex - 95, ey - 105, 190, 200 * (1 - q.eye)); c.fillStyle = INK; c.fillRect(ex - 95, ey - 105 + 200 * (1 - q.eye), 190, 9); }
        c.restore(); ell(ex, ey, 84, 100); paint(null, 10);
      }
      const by = 412 - (q.brow > 0 ? q.brow * 22 : 0);
      line([[ex - 46, by + s * q.brow * -16 + 8], [ex, by - 18], [ex + 46, by + s * q.brow * 16 + 8]], 17, "#4c2596");
    }
    // lower jaw
    const bot = mouthBottom(q.o), pw = (q.pl + q.pr) * 14;
    if (q.o > 0.04) {
      c.beginPath(); c.moveTo(150 - pw, 850); c.bezierCurveTo(140 - pw, bot + 30, 230, bot + 88, 540, bot + 88); c.bezierCurveTo(850, bot + 88, 940 + pw, bot + 30, 930 + pw, 850); c.closePath(); paint(LILAC, 11);
      const inner = () => { c.beginPath(); c.moveTo(212, 850); c.bezierCurveTo(205, bot - 40, 260, bot, 400, bot); c.lineTo(680, bot); c.bezierCurveTo(820, bot, 875, bot - 40, 868, 850); c.closePath(); };
      inner(); paint(mix("#d9486f", "#451a5e", q.dark), 0); c.save(); c.clip();
      ell(540, 930, 210, 150 * q.o); c.fillStyle = mix("#a82a58", "#2b0f42", q.dark); c.fill();
      ell(540, bot - 12, 268, 98); paint(mix("#ff86a6", "#c0588f", q.dark), 8);
      line([[540, bot - 82], [540, bot - 40]], 7, mix("#e8638a", "#9d3f78", q.dark));
      for (let i = 0; i < 3; i++) tooth(540 + TOOTH_X[i], 885, 128, 140, false, q.clean[i + 3]);
      inside(bot);
      for (let i = 0; i < 3; i++) tooth(540 + TOOTH_X[i], bot - 112, 134, 128, true, q.clean[i]);
      c.restore(); inner(); paint(null, 9);
    } else { c.beginPath(); c.moveTo(170 - pw, 860); c.bezierCurveTo(200, 1040, 880, 1040, 910 + pw, 860); c.closePath(); paint(LILAC, 11); }
    // upper muzzle
    c.beginPath(); c.moveTo(118 - pw, 800); c.bezierCurveTo(118 - pw, 640, 330, 650, 540, 672); c.bezierCurveTo(750, 650, 962 + pw, 640, 962 + pw, 800);
    c.bezierCurveTo(962 + pw, 930, 800, 940, 540, 915); c.bezierCurveTo(280, 940, 118 - pw, 930, 118 - pw, 800); c.closePath(); paint(LILAC, 11);
    for (const s of [-1, 1]) { ell(540 + s * 100, 745, 27, 36, s * 0.25); c.fillStyle = "#5b2f97"; c.fill(); ell(540 + s * 255, 720, 60, 17, s * 0.2); c.fillStyle = "rgba(255,255,255,.5)"; c.fill(); }
    for (const [s, pf] of [[-1, q.pl], [1, q.pr]]) {
      const kx = 540 + s * (352 + pf * 16), kr = 1 + pf * 0.45;
      ell(kx, 812, 50 * kr, 38 * kr); c.fillStyle = "#ff8fc0"; c.fill(); ell(kx - 16, 800, 12, 7, -0.4); c.fillStyle = "rgba(255,255,255,.7)"; c.fill();
    }
    if (q.nose) at(560, 690, 0, q.nose, q.nose, () => blobs([[-38, 8, 28], [0, -8, 38], [38, 8, 28], [6, 22, 30]]));
    frontTeeth(bot);
  });
}
function momoArm(s, hx, hy, finger = null, up = 0) {
  const sx = 540 + s * 470, sy = 1440;
  limb([[sx, sy], [(sx + hx) / 2 + s * 40 * (1 - up), (sy + hy) / 2 + 20], [hx, hy]], 104, SKIN, 10);
  if (finger != null) { const e = [hx + cos(finger) * 104, hy + sin(finger) * 104]; limb([[hx, hy], e], 40, SKIN, 9); }
  ell(hx, hy, 66, 60); paint(SKIN, 10); ell(hx + s * 30, hy - 6, 34, 50); c.fillStyle = SKIN; c.fill();
  if (finger == null) for (const k of [-1, 0, 1]) { ell(hx + k * 34, hy + 38 * (1 - up) - 6 * abs(k), 21, 25); paint(SKIN, 8); ell(hx + k * 34, hy + 46 * (1 - up) - 6 * abs(k), 10, 9); c.fillStyle = "#efe0ff"; c.fill(); }
  else line([[hx, hy], [hx + cos(finger) * 90, hy + sin(finger) * 90]], 38, SKIN);
}

/* ---------- GERMS (short cut only) ---------- */
const GERMS = [ // x, y from lip or jaw, colour, dark, caught at
  { x: 392, up: 1, r: 45, c: "#a6e01b", d: "#6ba30c", t: 34.62 }, { x: 540, up: 1, r: 49, c: "#ff8a2b", d: "#d25f0c", t: 34.2 }, { x: 690, up: 1, r: 45, c: "#ff5a86", d: "#cf2d5c", t: 33.8 },
  { x: 288, up: 0, r: 44, c: "#ff8a2b", d: "#d25f0c", t: 32.15 }, { x: 790, up: 0, r: 46, c: "#a6e01b", d: "#6ba30c", t: 33.15 },
];
function germ(x, y, r, g, t, k, scared) {
  const j = t * 13 + k * 1.9, sq = 1 + 0.12 * sin(j);
  at(x, y, 0.16 * sin(j * 0.5), r / 45 / Math.sqrt(sq), (r / 45) * sq, () => {
    for (let i = 0; i < 9; i++) { const a = (i / 9) * TAU + 0.12 * sin(j + i), q = 57 + 4 * sin(j * 1.3 + i * 2); line([[cos(a) * 34, sin(a) * 34], [cos(a) * q, sin(a) * q]], 18, INK); line([[cos(a) * 34, sin(a) * 34], [cos(a) * q, sin(a) * q]], 7, g.c); ell(cos(a) * q, sin(a) * q, 9); paint(g.c, 5); }
    ell(0, 0, 44, 42); paint(g.c, 7); ell(24, 22, 8, 6); c.fillStyle = g.d; c.fill(); ell(-27, 20, 5, 4); c.fill(); ell(-16, -26, 10, 5, -0.5); c.fillStyle = "rgba(255,255,255,.65)"; c.fill();
    for (const s of [-1, 1]) { ell(s * 15, -7, 13, scared ? 17 : 14); paint("#fff", 5); ell(s * 15 + (scared ? 0 : 4 * sin(t * 3 + k)), scared ? -7 : -4, scared ? 4 : 6, scared ? 5 : 8); c.fillStyle = INK; c.fill(); line([[s * 4, scared ? -30 : -18], [s * 27, scared ? -25 : -28]], 6, INK); }
    if (scared) { ell(0, 21, 9, 11); paint("#7a1431", 5); }
    else { c.beginPath(); c.moveTo(-19, 13); c.quadraticCurveTo(0, 18, 19, 13); c.quadraticCurveTo(12, 34, 0, 34); c.quadraticCurveTo(-12, 34, -19, 13); c.closePath(); paint("#7a1431", 5); c.beginPath(); c.moveTo(-9, 15); c.lineTo(-4, 24); c.lineTo(1, 16); c.closePath(); c.fillStyle = "#fff"; c.fill(); }
  });
}
const germY = (g, bot) => (g.up ? 978 : bot - 118);
function germsInMouth(t, bot) {
  if (!CUT) return;
  GERMS.forEach((g, k) => { if (t < g.t) germ(g.x, germY(g, bot) - abs(sin(t * 6.5 + k)) * 13, g.r, g, t, k, (t > 22.05 && t < 24.6) || t > 30.8); });
}
function germsCaught(t) {
  if (!CUT) return;
  GERMS.forEach((g, k) => {
    const u = seg(t, g.t, g.t + 1.75); if (u <= 0 || u >= 1) return;
    const s = g.x < 540 || (k === 1) ? -1 : 1, x = g.x + s * u * 360 + sin(t * 5 + k) * 18, y = germY(g, BOT - MY) + MY - u * u * 260 - u * 340 + sin(u * PI) * 60;
    germ(x, y, g.r * 0.95, g, t, k, true); bubble(x, y, 84 * back(seg(u, 0, 0.14)), 1);
  });
}

/* ---------- SET ---------- */
function room(t) {
  c.fillStyle = "#1fc4c4"; c.fillRect(-1700, -500, 4500, 2600);
  for (let j = -4; j < 16; j++) for (let i = -14; i < 22; i++) {
    const w = (i + j) & 1; rr(i * 135 + 6, j * 135 + 6, 123, 123, 24); c.fillStyle = w ? "#e9fffb" : "#4fdcd6"; c.fill();
    c.fillStyle = w ? "rgba(120,220,220,.22)" : "rgba(255,255,255,.28)"; rr(i * 135 + 20, j * 135 + 18, 46, 13, 7); c.fill();
  }
  // window
  ell(165, 215, 158); paint("#ffb52e", 11); ell(165, 215, 126); paint("#8fe3ff", 9); c.save(); c.clip();
  ell(120, 170, 54); c.fillStyle = "#fff27a"; c.fill(); ell(195, 262, 46, 22); c.fillStyle = "#fff"; c.fill(); ell(232, 250, 34, 24); c.fill(); ell(120, 350, 120, 50); c.fillStyle = "#6fd84b"; c.fill(); c.restore();
  line([[165, 92], [165, 338]], 13, "#ffb52e"); line([[42, 215], [288, 215]], 13, "#ffb52e");
  c.save(); c.globalAlpha = 0.16 + 0.03 * sin(t * 0.8); c.fillStyle = "#fff2a0"; c.beginPath(); c.moveTo(60, 180); c.lineTo(290, 150); c.lineTo(1250, 1500); c.lineTo(420, 1700); c.closePath(); c.fill(); c.restore();
  // sun and moon tile
  const gs = max(0.0, back(seg(t, 38.15, 38.45)) * (t > 38.15)), gm = max(0, back(seg(t, 38.6, 38.9)) * (t > 38.6));
  at(925, 195, 0, 1 + 0.06 * (gs + gm), 1 + 0.06 * (gs + gm), () => {
    for (const [g, s, col] of [[gs, -1, "#fff04d"], [gm, 1, "#dfe6ff"]]) if (g > 0) for (let i = 0; i < 7; i++) { const a = s * (PI / 2) - PI / 2 + (i - 3) * 0.42 + (0), r = 146 + 8 * sin(t * 9 + i); line([[cos(a) * r, sin(a) * r], [cos(a) * (r + 34 * g), sin(a) * (r + 34 * g)]], 23, INK); line([[cos(a) * r, sin(a) * r], [cos(a) * (r + 34 * g), sin(a) * (r + 34 * g)]], 11, col); }
    ell(0, 0, 122); paint("#fff", 10); c.save(); ell(0, 0, 105); c.clip();
    c.fillStyle = mix("#7fd4f5", "#5fe0ff", gs); c.fillRect(-110, -110, 110, 220); c.fillStyle = mix("#4d4aa8", "#3a37c9", gm); c.fillRect(0, -110, 110, 220);
    for (let i = 0; i < 7; i++) { const a = PI / 2 + (i / 6) * PI; line([[cos(a) * 66 - 6, sin(a) * 66], [cos(a) * 86 - 6, sin(a) * 86]], 9, "#ffb61f"); }
    c.beginPath(); c.arc(-3, 0, 54, PI / 2, PI * 1.5); c.closePath(); paint(mix("#ffd23b", "#fff04d", gs), 7);
    c.beginPath(); c.arc(3, 0, 54, -PI / 2, PI / 2); c.quadraticCurveTo(34, 0, 3, -54); c.closePath(); paint(mix("#d8dcf5", "#ffffff", gm), 7);
    ell(-24, -10, 5, 7); c.fillStyle = INK; c.fill(); c.beginPath(); c.arc(-20, 8, 13, 0.4, PI * 0.8); c.lineWidth = 5; c.strokeStyle = INK; c.stroke();
    c.beginPath(); c.arc(41, -8, 8, 0.2, PI - 0.2); c.lineWidth = 4; c.stroke();
    star(76, -48, 10); c.fillStyle = "#fff7b0"; c.fill(); star(68, 52, 8); c.fill(); c.restore(); line([[0, -104], [0, 104]], 6, INK); ell(0, 0, 105); paint(null, 7);
  });
  for (let i = 0; i < 9; i++) { const sp = 34 + hash(i) * 30, y = 1500 - ((t * sp + hash(i + 9) * 1500) % 1500); bubble(-120 + hash(i + 3) * 1320 + sin(t * 0.9 + i) * 22, y, 14 + hash(i + 5) * 20, 0.75); }
}
function counter() {
  c.beginPath(); c.rect(-1700, 1560, 4500, 700); paint("#ffffff", 11);
  const g = c.createLinearGradient(0, 1560, 0, 1860); g.addColorStop(0, "#d9eefa"); g.addColorStop(1, "#ffffff"); c.fillStyle = g; c.fillRect(-1700, 1566, 4500, 300);
  c.fillStyle = "rgba(255,255,255,.95)"; for (const [x, w] of [[90, 210], [360, 60], [700, 150], [-500, 260], [1250, 240]]) { rr(x, 1606, w, 13, 7); c.fill(); }
  c.beginPath(); c.rect(-1700, 1862, 4500, 400); paint("#b9d9ec", 10);
}
const shadow = (x, y, w, a = 0.2) => { ell(x, y, w, w * 0.2); c.fillStyle = `rgba(50,60,120,${a})`; c.fill(); };
function cup(x, y, rot, water) {
  if (y > 1700) shadow(x, y + 2, 82);
  at(x, y, rot, 1, 1, () => {
    const path = () => { c.beginPath(); c.moveTo(-72, -185); c.lineTo(72, -185); c.lineTo(56, -10); c.quadraticCurveTo(0, 8, -56, -10); c.closePath(); };
    path(); paint("rgba(110,190,255,.55)", 0); c.save(); c.clip(); c.rotate(-rot); c.fillStyle = "#2f9cf0"; c.fillRect(-200, -185 + 160 * (1 - water) + 35, 400, 400); c.restore();
    path(); paint(null, 9); ell(0, -185, 72, 14); paint("rgba(220,245,255,.65)", 8); rr(-46, -150, 13, 82, 7); c.fillStyle = "rgba(255,255,255,.8)"; c.fill();
  });
}
function tube(x, y, sq, cap) {
  shadow(x, y + 2, 100);
  at(x, y, 0, 1 / Math.pow(sq, 0.55), sq, () => {
    c.beginPath(); c.moveTo(-84, 0); c.lineTo(84, 0); c.lineTo(80, -32); c.bezierCurveTo(100, -150, 90, -215, 34, -240); c.lineTo(-34, -240); c.bezierCurveTo(-90, -215, -100, -150, -80, -32); c.closePath(); paint("#4fe3ad", 10);
    c.save(); c.clip(); c.fillStyle = "rgba(0,110,90,.18)"; c.fillRect(44, -260, 70, 300); c.fillStyle = "#fff"; c.beginPath(); c.moveTo(-120, -92); c.quadraticCurveTo(0, -150, 120, -92); c.lineTo(120, -124); c.quadraticCurveTo(0, -182, -120, -124); c.closePath(); c.fill(); c.fillStyle = "rgba(255,255,255,.65)"; rr(-66, -205, 15, 48, 8); c.fill(); c.restore();
    line([[-82, -30], [82, -30]], 7, INK); rr(-30, -262, 60, 26, 6); paint("#d7fff0", 8);
    if (cap) { rr(-44, -314, 88, 58, 13); paint("#fff", 9); for (const k of [-20, 0, 20]) line([[k, -300], [k, -272]], 5, "#b8cdd8"); }
  });
}

/* ---------- STORY ---------- */
// lower-teeth candy anchor points in scene space (mouth fully open)
const BOT = mouthBottom(1) + MY, CANDY = [[390, BOT - 104], [540, BOT - 108], [690, BOT - 106]], TONGUE = BOT - 66;
const HOPS = [ // t, x, y : where Bristo lands while bouncing
  [12.05, 690, TONGUE], [12.6, 540, BOT - 146], [13.2, 690, BOT - 146], [13.75, 690, BOT - 146], [14.35, 690, BOT - 146],
  [14.9, 400, BOT - 146], [15.25, 300, 1080], [15.62, 540, BOT - 146], [15.98, 780, 1075], [16.34, 690, BOT - 146], [16.7, 310, 1070], [17.02, 540, BOT - 146], [17.34, 770, 1080], [17.66, 400, BOT - 146], [18.1, 540, BOT - 112],
];
const waveH = (t) => kf(t, [[23.5, 0], [24.3, 60], [25.6, 470], [28, 500], [29.7, 470], [30.9, 380], [31.9, 60], [32.8, 0]]);
const waveX = (t) => kf(t, [[24, 880], [26, 760], [28, 780], [29.8, 540], [40, 540]]);
const crest = (t, x) => 1830 - waveH(t) * exp(-(((x - waveX(t)) / 330) ** 2));

function brushAt(t) { // tooth-cleaning path: bristle target point
  const wob = [cos(t * 26) * 20, sin(t * 26) * 13];
  if (t < 33.45) return { x: lerp(370, 712, seg(t, 31.9, 33.3)) + wob[0], y: BOT - 74 + wob[1], rot: 2.45 };
  return { x: lerp(712, 370, seg(t, 33.65, 34.85)) + wob[0], y: 975 + wob[1], rot: 0.16 * sin(t * 5) };
}
const clean = (i, t) => (i < 3 ? ramp(t, 32.05 + i * 0.5, 32.4 + i * 0.5) : ramp(t, 33.75 + (5 - i) * 0.42, 34.1 + (5 - i) * 0.42));

function bristoState(t) {
  const walk = (ph, amp = 26, h = 24) => ({ fl: [-26 + sin(ph) * amp, -max(0, cos(ph)) * h], fr: [26 - sin(ph) * amp, -max(0, -cos(ph)) * h] });
  if (t < 2.1) {
    const k = 1 + 0.12 * back(seg(t, 0.15, 0.4)), a = 7;
    return { x: 400 + sin(t * 68) * a, y: 1770, s: BIG, rot: sin(t * 53) * 0.025, eye: k + 0.08, look: [0.6, -0.8], brow: 1, spread: 0.7 + 0.6 * ramp(t, 0.1, 0.3), face: "worry", hl: [-46, -178 + sin(t * 60) * 4], hr: [46, -178 - sin(t * 60) * 4], fl: [-20 + sin(t * 50) * 6, 0], fr: [20 + sin(t * 50) * 6, 0] };
  }
  if (t < 5) {
    const u = seg(t, 2.25, 3.6), ph = u * TAU * 3.5, mv = u > 0 && u < 1, seen = t > 3.95;
    const st = { x: lerp(400, 205, u), y: 1770 - (mv ? abs(sin(ph)) * 16 : 0), s: BIG, rot: mv ? -0.09 : 0.03 * seen, brow: 1, spread: 0.3, look: seen ? [1, -0.75] : mv ? [-1 + 1.7 * (sin(t * 7) > 0.6), 0] : [-0.8, 0], face: seen ? (t < 4.4 ? "oh" : "worry") : "worry", eye: seen && t < 4.4 ? 1.12 : 1, hl: [-78, -190], hr: [70, -190] };
    if (mv) Object.assign(st, walk(ph, 24, 34)); if (seen) Object.assign(st, { hl: [-60, -120], hr: [40, -150] });
    return st;
  }
  if (t < 6.65) {
    const b = ramp(t, 5, 5.35) * (1 - ramp(t, 5.4, 5.55)), u = seg(t, 5.5, 6.6), ph = u * TAU * 3, mv = u > 0;
    return { x: lerp(CUT ? 400 : 205, 460, u), y: 1770 - abs(sin(ph)) * 20 * mv, s: BIG, sq: 1 + b * 0.16, rot: mv ? 0.1 * sin(ph) : 0, brow: -1, look: [0.6, -0.5], face: b > 0.4 ? "oh" : "strain", ...(mv ? walk(ph, 32, 58) : {}), hl: mv ? [-85, -140 + sin(ph) * 55] : [-72, -90], hr: mv ? [85, -140 - sin(ph) * 55] : [72, -90] };
  }
  if (t < 7.6) { // hop to the lip, slip, windmill, tumble in
    const u = seg(t, 6.65, 7.1), lipY = BOT + 18, a = t * 24;
    if (t < 7.1) return { x: lerp(460, 500, u), y: lerp(1770, lipY, u) - sin(u * PI) * 170, s: lerp(BIG, 0.64, u), rot: 0.12, face: "strain", brow: -1, look: [0.2, -0.8], hl: [-85, -240], hr: [85, -240], fl: [-34, -20], fr: [34, -10] };
    const f = seg(t, 7.35, 7.6);
    return { x: 500 + 20 * f, y: lerp(lipY, TONGUE + 16, f) - sin(f * PI) * 80, s: 0.64, rot: sin(t * 22) * 0.28 * (1 - f), face: "oh", eye: 1.15, brow: 1, look: [0, 0], hl: [-60 + cos(a) * 45, -190 + sin(a) * 60], hr: [60 + cos(a) * 45, -190 - sin(a) * 60], fl: [-26 + sin(a) * 28, 0], fr: [26 - sin(a) * 28, -8] };
  }
  if (t < 8.45) { // sit and bounce on the tongue
    const u = t - 7.6, h = abs(sin(u * 9)) * exp(-u * 4.5) * 90, stand = ramp(t, 8.15, 8.45);
    return { x: 520, y: TONGUE + 16 * (1 - stand) - h, s: 0.64, sq: 1 - 0.2 * exp(-u * 6) * cos(u * 18), face: t < 8 ? "oh" : "smile", eye: 1.05, brow: 0.6, look: [0, -0.2], fl: [lerp(-68, -26, stand), lerp(-34, 0, stand)], fr: [lerp(68, 26, stand), lerp(-34, 0, stand)], hl: [-85, -80], hr: [85, -80] };
  }
  if (t < 12.05) {
    const reach = ramp(t, 8.6, 9), pull = ramp(t, 9.15, 9.9), hard = ramp(t, 10, 11.8), jig = t > 10 ? sin(t * 38) * 7 : 0;
    const st = { x: 520 + pull * 65 + hard * 100 + jig, y: TONGUE, s: 0.64, rot: 0.02 - reach * 0.16 * (1 - pull) + pull * 0.17 + hard * 0.16 + jig * 0.003, look: t > 9.45 && t < 10 ? [0, 0] : [-1, 0.2], brow: t > 10 ? -1 : 0.9, face: t < 9.15 ? "smile" : t < 10 ? "worry" : "strain", eye: t > 9.15 && t < 10 ? 1.12 : 1, hr: t > 10 ? [-30, -120] : [80, -110] };
    if (t > 10) { const ph = t * 24; st.fl = [-34 + sin(ph) * 20, 0]; st.fr = [34 - sin(ph) * 20, 0]; }
    // hand on the gummy (scene point -> local space)
    const g = [lerp(lerp(470, CANDY[0][0] + 32, reach), st.x - 82, pull), lerp(TONGUE - 60, lerp(CANDY[0][1] - 4, TONGUE - 88, pull), reach)];
    const dx = (g[0] - st.x) / st.s, dy = (g[1] - st.y) / st.s; st.hl = [dx * cos(-st.rot) - dy * sin(-st.rot), dx * sin(-st.rot) + dy * cos(-st.rot)]; st.stick = reach >= 1 ? g : null;
    return st;
  }
  if (t < 18.1) {
    let i = 0; while (i < HOPS.length - 2 && t >= HOPS[i + 1][0]) i++;
    const A = HOPS[i], B = HOPS[i + 1], d = B[0] - A[0], u = seg(t, A[0], B[0]), spin = [1, 0, 0, 0, -1, -1, 1, 1, -1, -1, 1, 1, -1, 1][i], land = min(u, 1 - u) * d;
    const y = lerp(A[2], B[2], u) - sin(u * PI) * min(85, d * 130), a = t * 17;
    // rotate about the body middle so spins stay inside the mouth
    const rot = -spin * TAU * sm(u) * -1, s = 0.6, mid = 190 * s;
    return { x: lerp(A[1], B[1], u) + sin(rot) * -mid * -1 * -1, y: y - mid + cos(rot) * mid, s, rot, sq: 1 - 0.28 * exp(-land * 28), face: ["oh", "grin", "worry", "oh"][i % 4], eye: 1.12, brow: 1, look: [sin(i * 2), cos(i * 3)], dizzy: t > 16.3 ? t * 9 : 0, hl: [-90, -190 + sin(a) * 50], hr: [90, -190 - sin(a) * 50], fl: [-42, -10 + sin(a) * 14], fr: [42, -10 - sin(a) * 14] };
  }
  if (t < 22.1) {
    const dz = t < 19.1, sh = ramp(t, 18.7, 19.6) * 5 + ramp(t, 20, 21.9) * 7, hug = ramp(t, 20, 20.4), b = t - 18.1;
    return { x: 540 + sin(t * 63) * sh + (dz ? sin(t * 7) * 16 : 0), y: mouthBottom(mouthO(t)) + MY - 112 + sin(t * 47) * sh * 0.4, s: 0.56, sq: 1 - 0.25 * exp(-b * 7) * cos(b * 20), rot: dz ? sin(t * 7) * 0.16 : sin(t * 41) * 0.02, dizzy: dz ? t * 7 : 0, stars: dz, face: dz ? "worry" : t < 20.2 ? "oh" : "strain", eye: dz ? 1 : t > 20.6 ? 0.55 : 1.18, brow: 1, look: [0, -1], spread: dz ? 0.2 : 1, hl: [lerp(-85, 32, hug), lerp(-110, -125, hug)], hr: [lerp(85, -32, hug), lerp(-110, -108, hug)] };
  }
  if (t < 23.35) { // laugh launch: big arc towards camera, then onto the tube
    const u = seg(t, 22.1, 23.35), s = u < 0.45 ? lerp(0.56, 1.3, sm(u / 0.45)) : lerp(1.3, BIG, sm((u - 0.45) / 0.55)), rot = TAU * 2 * u, mid = 190 * s;
    const mx = lerp(540, 880, Math.pow(u, 1.3)), my = lerp(BOT - 218, 1390, u) - sin(u * PI) * 620, a = t * 26;
    return { x: mx - sin(rot) * mid, y: my + cos(rot) * mid, s, rot, front: 1, face: "oh", eye: 1.18, brow: 1, blow: -1, spread: 1, hl: [-95, -190 + sin(a) * 60], hr: [95, -190 - sin(a) * 60], fl: [-46, -14 + sin(a) * 20], fr: [46, -14 - sin(a) * 20] };
  }
  if (t < 28) {
    const u = t - 23.35, up = ramp(t, 24.1, 25.6), sit = 1 - ramp(t, 24.4, 24.9), x = lerp(880, waveX(t), up), wob = ramp(t, 24.6, 25) * (1 - ramp(t, 26.2, 26.8)), joy = t > 26.75;
    const jump = joy ? abs(sin((t - 26.75) * 7)) * 34 * (1 - ramp(t, 27.6, 27.9)) : 0;
    return { x, y: lerp(1770 - 262 * tubeSq(t) + 14, crest(t, x) + 6, up) - jump, s: BIG, sq: 1 - 0.3 * exp(-u * 6) * cos(u * 17), rot: wob * sin(t * 8.5) * 0.24, front: 1, face: t < 26.1 ? "oh" : joy ? "grin" : "smile", eye: t < 26.1 ? 1.16 : 1, brow: t < 26.1 ? 1 : -0.3, look: t < 25 ? [0, -0.4] : t < 26.1 ? [-0.3, 1] : [-0.5, -0.5], spread: 0.4 * wob, hl: joy ? [-88, -275] : [-105, -175 + wob * sin(t * 17) * 60], hr: joy ? [88, -275] : [105, -175 - wob * sin(t * 17) * 60], fl: [lerp(-34, -64, sit), -26 * sit], fr: [lerp(34, 64, sit), -26 * sit] };
  }
  if (t < 31.9) { // surfing on the cap
    const inn = ramp(t, 30, 30.9), out = ramp(t, 28.2, 29.9), done = ramp(t, 31.2, 31.6);
    const x = lerp(waveX(t), 500, inn), y = lerp(crest(t, x) - 26, TONGUE - 4, inn);
    return { x, y: y + sin(t * 5) * 9 * (1 - inn), s: lerp(lerp(BIG, 0.76, out), 0.6, inn), rot: -0.17 * ramp(t, 28, 28.4) * (1 - done) + sin(t * 6) * 0.05, front: t < 30.65, board: inn < 0.95, inFoam: inn, face: "grin", brow: -0.25, look: [-0.5, -0.5], blow: 0.8 * (1 - done), hl: [-125, -205], hr: [98, -118], fl: [-50, 0], fr: [46, 0] };
  }
  if (t < 35) {
    const b = brushAt(t), go = ramp(t, 31.9, 32.15), sw = ramp(t, 33.4, 33.65), rot = t < 33.4 ? b.rot * go : lerp(2.45, b.rot, sw), s = 0.6;
    const L = 412 * s, tgt = t < 33.45 ? [b.x, b.y] : [lerp(712, b.x, sw), lerp(BOT - 74, b.y, sw)];
    const fx = tgt[0] - sin(rot) * L, fy = tgt[1] + cos(rot) * L;
    return { x: lerp(500, fx, go), y: lerp(TONGUE - 4, fy, go), s, rot, over: 1, face: "grin", brow: -0.5, look: [0, -1], spread: 0.35 + 0.3 * sin(t * 26), hl: [-88, -165 + sin(t * 26) * 14], hr: [88, -165 - sin(t * 26) * 14] };
  }
  if (t < 35.6) {
    const u = seg(t, 35, 35.55);
    return { x: lerp(370, 745, u), y: lerp(1215, 1775, u) - sin(u * PI) * 260, s: lerp(0.6, BIG, u), rot: u * TAU, front: 1, face: "grin", hl: [-90, -240], hr: [90, -240] };
  }
  if (t > 40.25) { // loop gag: one germ is left
    const hop = seg(t, 40.45, 40.75), k = ramp(t, 40.4, 40.5), sh = t > 40.75 ? sin(t * 68) * 6 : 0;
    return { x: 745 + sh, y: 1775 - sin(hop * PI) * 70, s: BIG, front: 1, face: "oh", eye: 1 + 0.2 * k, brow: 1, look: [-1, 0.4], spread: k, hat: 1 - ramp(t, 40.4, 40.7), hl: [lerp(-66, -46, k), lerp(-112, -178, k)], hr: [lerp(66, 46, k), lerp(-112, -178, k)] };
  }
  const land = t - 35.55, pt = ramp(t, 38, 38.2) * (1 - ramp(t, 38.95, 39.1)), j = seg(t, 39.08, 39.64), jump = j > 0 && j < 1 ? sin(j * PI) : 0, hf = ramp(t, 39.08, 39.25) * (1 - ramp(t, 39.45, 39.65)), end = ramp(t, 39.6, 39.75), wow = t > 37.35;
  return { x: 745, y: 1775 - jump * 105, s: BIG, sq: 1 - 0.22 * exp(-land * 7) * cos(land * 18) - 0.12 * boing(t, 39.64, 3, 7), rot: 0.05 * sin(t * 4) * wow + 0.07 * pt, front: 1, face: wow ? "grin" : "smile", eye: end ? 0 : t > 37.35 && t < 38 ? 1.12 : 1, brow: 0, look: pt > 0.4 ? [0.7, -1] : t < 37.35 ? [-0.6, -0.9] : jump ? [0.6, -1] : [-0.4, -0.7],
    hl: end ? [-66, -112] : wow && t < 38 ? [-70, -205] : [-80, -108], hr: end ? [66, -112] : hf > 0.01 ? [lerp(80, 84, hf), lerp(-108, -290, hf)] : wow && t < 38 ? [70, -205] : [lerp(84, 112, pt), lerp(-108, -262, pt)], hat: t > 39.5 ? back(seg(t, 39.5, 39.66)) : 0 };
}
const tubeSq = (t) => (t < 23.35 ? 1 : 0.42 + 0.16 * boing(t, 23.35, 3, 5) + 0.1 * ramp(t, 24.2, 26));

const mouthO = (t) => kf(t, [[2.4, 1], [2.9, 0.86], [4.8, 0.86], [5.2, 1], [18.2, 1], [19.2, 0.94], [22, 0.92], [22.15, 1.06], [24.6, 1.02], [25.3, 0.62], [26, 0.62], [26.5, 0.86], [28.2, 0.8], [28.8, 1], [35.05, 1], [35.45, 0.3], [36.05, 0.24], [36.2, 0], [36.85, 0], [36.95, 0.17], [37.15, 0.17], [37.35, 0.5], [40, 0.5]]);
function momoState(t, b) {
  const blink = [0.7, 1.15, 4.3, 7.0, 11.0, 14, 19.0, 27.4, 29.5, 38.95].reduce((m, k) => max(m, 1 - abs(t - k) / 0.1), 0);
  const laugh = ramp(t, 22.05, 22.2) * (1 - ramp(t, 24.8, 25.3)), tick = ramp(t, 15, 16.5) * (1 - ramp(t, 18.2, 18.6)), hold = ramp(t, 18.6, 19.8) * (t < 22.1), fin = ramp(t, 39.5, 39.65);
  let o = mouthO(t);
  o += laugh * sin(t * 28) * 0.05 + tick * sin(t * 31) * 0.02;
  const puff = kf(t, [[18.4, 0], [19.9, 0.8], [21.8, 1.08], [22.12, 0]]), sw = seg(t, 36.15, 36.25) * (1 - seg(t, 36.82, 36.9)), w = sin((t - 36.15) * 16);
  const wb = hold * sin(t * 24) * 0.09 + tick * sin(t * 26) * 0.07;
  const nod = t > 38.85 && t < 39.15 ? sin(seg(t, 38.85, 39.15) * PI) * 26 : 0;
  const look = t > 38.1 && t < 38.85 ? [0.9, -0.8] : t > 30.9 && t < 35 ? [0, 0.7] : t > 35.4 && t < 37.2 ? [-0.2, 0.8] : [clamp((b.x - 540) / 330, -1, 1), clamp((b.y - 200 - 560) / 520, -0.9, 0.95)];
  return { dx: hold * sin(t * 57) * 5 + tick * sin(t * 40) * 4, dy: MY + laugh * sin(t * 28) * 13 + fin * sin(t * 30) * 7 + nod + sin(t * 2.1) * 0, rot: laugh * sin(t * 14) * 0.02 + ramp(t, 32, 32.3) * (1 - ramp(t, 34.6, 35)) * sin(t * 5) * 0.012, o,
    pl: max(0, puff + wb + tick * 0.12 + sw * max(0, w) * 0.8), pr: max(0, puff - wb + tick * 0.12 + sw * max(0, -w) * 0.8),
    eye: (t > 32 && t < 34.9 ? 0.55 : 1) * (1 - clamp(blink * 1.3)), happy: laugh > 0.4 || (t > 32.2 && t < 34.8) || (fin > 0.3) ? 1 : 0,
    brow: t > 2.6 && t < 5 ? 1 : hold ? 1.2 : tick > 0.3 ? 0.8 : t > 25.3 && t < 28 ? 0.5 : 0, look, ear: 0.12 * boing(t, 1.1, 3, 4) + laugh * sin(t * 28) * 0.12,
    dark: 1 - ramp(t, 27.8, 29.8), clean: [0, 1, 2, 3, 4, 5].map((i) => clean(i, t)), nose: (t > 25.9 ? back(seg(t, 25.9, 26.1)) : 0) * (1 - ramp(t, 35.7, 36)) };
}
const CAM = [[0, 540, 960, 1], [4.8, 540, 965, 1.01], [7.2, 535, 1010, 1.16], [8.6, 540, 1030, 1.4], [10, 540, 1035, 1.48], [17.8, 540, 1035, 1.48], [19.8, 540, 960, 0.98], [21.9, 540, 960, 0.94], [22.3, 540, 960, 1], [27.8, 540, 965, 1], [29.9, 540, 1020, 1.16], [31.0, 540, 1060, 1.3], [34.6, 540, 1040, 1.36], [35.5, 540, 960, 1], [40, 540, 960, 1]];

const CAMS = [[0, 540, 1165, 1.24], [5.5, 540, 1165, 1.24], [7.2, 535, 1080, 1.34], [8.6, 540, 1070, 1.58], [10, 540, 1070, 1.62], [17.8, 540, 1070, 1.62], [19.8, 540, 1010, 1.12], [21.9, 540, 1010, 1.05], [22.4, 540, 1000, 1.04], [27.8, 540, 1010, 1.06], [29.9, 540, 1050, 1.24], [31, 540, 1070, 1.5], [34.6, 540, 1050, 1.52], [35.5, 540, 1010, 1.06], [37.2, 540, 1010, 1.06], [37.7, 540, 990, 1.12], [38.2, 540, 960, 1], [40, 540, 960, 1], [40.4, 540, 1165, 1.24]];
function foamWave(t) {
  if (waveH(t) < 4) return; const L = [];
  for (let i = 0; i <= 26; i++) { const x = -140 + i * 52; const y = crest(t, x); if (y > 1822) continue; const r = 42 + 16 * hash(i) + 5 * sin(t * 6 + i * 1.7); L.push([x + sin(t * 3 + i) * 7, y + r * 0.85, r]); for (let yy = y + r * 1.9, k = 0; yy < 1850; yy += 74, k++) L.push([x + 24 * (hash(i * 7 + k) - 0.5), yy, 52]); }
  if (L.length) blobs(L); c.save(); c.globalAlpha = 0.9;
  for (let i = 0; i < 9; i++) { const x = waveX(t) - 300 + i * 74, y = crest(t, x); if (y < 1700) { c.beginPath(); c.arc(x, y + 120 + 60 * hash(i), 24, PI * 0.15, PI * 0.85); c.lineWidth = 7; c.strokeStyle = "#8fe6cb"; c.stroke(); } } c.restore();
}
function fountain(t) {
  const L = [], M = [];
  for (let i = 0; i < 44; i++) { const t0 = 23.42 + (i / 44) * 1.5, u = t - t0; if (u < 0 || u > 1.35) continue; const vx = -330 + hash(i) * 480, vy = -1500 - hash(i + 50) * 520; const x = 880 + vx * u, y = 1650 + vy * u + 1450 * u * u; if (y > 1850) continue; (i % 3 ? L : M).push([x, y, (22 + 30 * hash(i + 99)) * min(1, u * 9)]); }
  if (L.length) blobs(L); if (M.length) blobs(M, "#8ff0cd", "#45d3a2");
}

function scene(t) {
  const b = bristoState(t), m = momoState(t, b), drawB = () => {
    if (b.board) at(b.x, b.y + 14, b.rot, b.s, b.s, () => { rr(-92, -14, 184, 36, 17); paint("#fff", 9); for (let k = -60; k <= 60; k += 24) line([[k, -4], [k, 12]], 5, "#b8cdd8"); });
    bristo(b);
    if (b.stars) for (let i = 0; i < 4; i++) { const a = t * 6 + (i * TAU) / 4; star(b.x + cos(a) * 92, b.y - 262 + sin(a) * 22, 17); paint("#ffe23d", 5); }
  };
  const inMouth = t >= 7.45 && t < 22.1 || (t >= 30.65 && t < 31.95);
  room(t); momoBody(); bib();
  // candy and mouth contents are drawn in head space (scene y = head y + m.dy)
  const wobC = (i) => 1 + 0.1 * sin(t * 5 + i * 2) + HOPS.reduce((s, h) => s + (abs(h[1] - CANDY[i][0]) < 30 && h[2] === BOT - 146 ? -0.38 * exp(-abs(t - h[0]) * 12) + 0.25 * boing(t, h[0], 5, 6) : 0), 0);
  const slide = (i) => seg(t, 30.95 + i * 0.22, 31.55 + i * 0.22), dest = [[260, 1790], [420, 1800], [590, 1792]];
  const candies = (bot) => {
    for (let i = 0; i < 3; i++) if (slide(i) <= 0) {
      const cy = bot - 104; if (i === 0 && b.stick) {
        const g = [b.stick[0] - m.dx, b.stick[1] - m.dy], w = max(16, 50 - hypot(g[0] - CANDY[0][0], g[1] - cy) * 0.11);
        limb([[CANDY[0][0], cy], [(CANDY[0][0] + g[0]) / 2, (cy + g[1]) / 2 + 12], g], w, "#ff4fa0", 7); ell(...g, 25); paint("#ff4fa0", 7); candy(0, CANDY[0][0], cy, 1, 0.92);
      } else candy(i, CANDY[i][0], cy, 1, clamp(wobC(i), 0.5, 1.4));
    }
    const fo = (1 - ramp(t, 35.9, 36.3)); // tooth foam
    if (t > 30.6 && fo > 0 && m.o > 0.05) for (let i = 0; i < 6; i++) {
      const wash = i < 3 ? back(seg(t, 30.6 + i * 0.12, 30.9 + i * 0.12)) * 0.8 : 0, br = i < 3 ? 0 : back(seg(t, 33.75 + (5 - i) * 0.42, 34.0 + (5 - i) * 0.42)) * (t > 33.75 + (5 - i) * 0.42), k = max(wash, br) * fo * (i < 3 ? lerp(1, 0.75, clean(i, t)) : 0.7);
      if (k > 0.05) { const x = 540 + TOOTH_X[i % 3], y = i < 3 ? bot - 20 : 925; blobs([-50, -18, 18, 50].map((d, j) => [x + d, y + 6 * sin(t * 8 + j + i), (25 + 10 * hash(i * 5 + j)) * k]), "#fff", "#bff3e2", 6); }
    }
    if (b.over) { c.save(); c.translate(-m.dx, -m.dy); drawB(); for (let i = 0; i < 7; i++) { const br = brushAt(t), u = (t * 1.7 + i / 7) % 1, a = i * 2.4; bubble(br.x + cos(a) * (25 + u * 90), br.y + sin(a) * 40 - u * 80, 9 + 9 * hash(i), 1 - u); } c.restore(); }
  };
  momoHead(m, (bot) => { germsInMouth(t, bot); if (inMouth) { c.save(); c.translate(-m.dx, -m.dy); drawB(); c.restore(); } }, candies);
  counter();
  // hands
  const cu = [kf(t, [[35.1, 105], [35.35, 150], [35.75, 405], [36.15, 405], [36.4, 330], [36.8, 400], [37.2, 400], [37.6, 150], [37.9, 105]]), kf(t, [[35.1, 1570], [35.35, 1640], [35.75, 1010], [36.15, 1010], [36.4, 1330], [36.8, 1190], [37.2, 1190], [37.6, 1640], [37.9, 1570]])];
  const hold = ramp(t, 18.7, 19.3) * (1 - ramp(t, 22.1, 22.5)), grab = t > 35.35 && t < 37.6, pf = 80 * (m.pl + m.pr) / 2;
  const lh = t > 35.1 && t < 37.9 ? cu : [lerp(105, 130 - pf * 0.4, hold), lerp(1570, 985, hold)];
  const point = ramp(t, 2.7, 3.2) * (1 - ramp(t, 4.7, 5.1)), five = ramp(t, 38.95, 39.3) * (1 - ramp(t, 39.6, 39.85) * 0.3), tap = ramp(t, 32, 32.3) * (1 - ramp(t, 34.7, 35)) * abs(sin(t * 13)) * 16;
  const rh = [lerp(lerp(lerp(975, 950 + pf * 0.4, hold), 905 + 8 * sin(t * 9), point), 905, five), lerp(lerp(lerp(1570 - tap, 985, hold), 1160, point), 1235, five)];
  const cupPose = grab ? [cu[0] - 5, cu[1] + 95, t < 36.3 ? 0.75 * ramp(t, 35.6, 35.85) * (1 - ramp(t, 36.12, 36.35)) : 0] : [150, 1745, 0], water = kf(t, [[35.7, 0.85], [36.1, 0.35], [36.95, 0.35], [37.2, 0.7]]);
  if (!grab) cup(...cupPose, water);
  tube(890, 1770, tubeSq(t), t < 23.4);
  if (grab) cup(...cupPose, water);
  momoArm(-1, ...lh, null, max(hold, grab ? 1 : 0)); momoArm(1, ...rh, point > 0.3 ? PI + 0.02 : five > 0.2 ? PI * 0.62 : null, max(hold, point));
  if (t > 36.92 && t < 37.2) { const u = seg(t, 36.92, 37); limb([[465, 893], [430, 900], [400, 893 + 212 * u]], 20, "#7fd0ff", 6); for (let i = 0; i < 5; i++) bubble(400 + 60 * (hash(i) - 0.5), 1105 - 40 * hash(i + 4), 10, 0.9); }
  for (let i = 0; i < 3; i++) { const u = slide(i); if (u > 0) { const d = dest[i], A = [CANDY[i][0], CANDY[i][1]]; if (u >= 1) shadow(d[0], d[1] + 34, 46); candy(i, lerp(A[0], d[0], u), lerp(A[1], d[1], u * u) - sin(u * PI) * 90, 1, u >= 1 ? 1 - 0.4 * exp(-(t - 31.55 - i * 0.22) * 6) * cos((t - 31.55 - i * 0.22) * 20) : 1); } }
  // laugh puff
  if (t > 22.08 && t < 23) { const u = seg(t, 22.08, 23); c.save(); c.globalAlpha = 1 - u; for (let i = 0; i < 6; i++) { const a = -2.6 + i * 0.42, r = 150 + u * 560; c.beginPath(); c.arc(540 + cos(a) * r, 1090 + sin(a) * r, 34 + 40 * u, 0, PI * 1.6); c.lineWidth = 13; c.strokeStyle = "#fff"; c.stroke(); } c.restore(); }
  if (t > 23.38 && t < 24.6) { const u = seg(t, 23.38, 24.6); at(890 + 130 * u - 260 * u * u, 1560 - sin(u * PI) * 780 + 200 * u, u * 14, 0.8, 0.8, () => { rr(-44, -29, 88, 58, 13); paint("#fff", 9); }); }
  germsCaught(t);
  if (CUT && t > 40.05) { const u = back(seg(t, 40.05, 40.35)); germ(262, 1738 - 46 * u, 58 * max(0.05, u), GERMS[0], t, 0, false); }
  fountain(t);
  if (b.front) { if (!b.board && t < 24.2 || t > 35.5) { if (!(t > 22 && t < 24.2)) shadow(b.x, 1778, 62 * b.s); } if (t >= 23.35 && t < 31) { drawB(); foamWave(t); } else { foamWave(t); drawB(); } }
  else { if (t < 7.45) { if (t < 6.7) shadow(b.x, 1773, 62); drawB(); } foamWave(t); }
  if (t > 25.4 && t < 25.95) { const u = seg(t, 25.4, 25.95); blobs([[lerp(780, 560, u), lerp(1300, 632, u) - sin(u * PI) * 160, 34]]); }
  // trembling lines
  if (t < 2.1) for (const s of [-1, 1]) for (let i = 0; i < 3; i++) { const x = b.x + s * (104 + 6 * sin(t * 40 + i)), y = 1770 - 150 - i * 75; line([[x, y], [x + s * 10, y - 14], [x, y - 28]], 7, "#ffffff"); }
  // impact pops
  for (const h of HOPS.slice(1)) { const u = seg(t, h[0], h[0] + 0.28); if (u > 0 && u < 1) for (let i = 0; i < 6; i++) { const a = (i / 6) * TAU + h[0], r = 40 + 60 * u; line([[h[1] + cos(a) * r, h[2] + sin(a) * r * 0.8], [h[1] + cos(a) * (r + 24 * (1 - u)), h[2] + sin(a) * (r + 24 * (1 - u)) * 0.8]], 8, "#fff27a"); } }
  // foam sparkle, tooth sparkle, high five
  if (t > 26.8 && t < 28.3) for (let i = 0; i < 6; i++) sparkle(b.x + cos(i * 1.05 + t) * 190, b.y - 190 + sin(i * 1.05 + t) * 215, 24 * max(0, sin(t * 6 + i * 1.4)), "#c8ffea");
  if (t > 37.4) { const top = 905 + m.dy + 60, low = mouthBottom(m.o) + m.dy - 55; for (let i = 0; i < 6; i++) { const u = seg(t, 37.42 + i * 0.1, 37.95 + i * 0.1); if (u > 0 && u < 1) sparkle(540 + TOOTH_X[i % 3] + 34, i < 3 ? top : low, 66 * sin(u * PI)); } if (t > 38.9) for (let i = 0; i < 3; i++) sparkle(420 + i * 130, 940, 30 * max(0, sin(t * 7 + i * 2))); }
  if (t > 39.36 && t < 39.68) { const u = seg(t, 39.36, 39.68); for (let i = 0; i < 8; i++) { const a = (i / 8) * TAU, r = 30 + 95 * u; line([[848 + cos(a) * r, 1395 + sin(a) * r], [848 + cos(a) * (r + 34 * (1 - u)), 1395 + sin(a) * (r + 34 * (1 - u))]], 11, "#ffe23d"); } }
  if (t > 39.3 && t < 39.52) { const u = seg(t, 39.3, 39.52); blobs([[lerp(900, 745, u), lerp(1150, 1310, u) - sin(u * PI) * 150, 36], [lerp(930, 770, u), lerp(1165, 1325, u) - sin(u * PI) * 150, 26]]); }
  if (t > 38) for (let i = 0; i < 12; i++) { const u = clamp((t - 38 - hash(i) * 0.7) / 2); if (u > 0) bubble((i % 2 ? 965 : 30) + hash(i * 3 + 20) * 90, 1500 - u * 1000 * (0.35 + hash(i * 5 + 2)), 16 + 22 * hash(i + 7), 1 - u * 0.4); }
}

function sheet() {
  c.fillStyle = "#fff6e0"; c.fillRect(-1700, -500, 4500, 2900);
  at(540, 470, 0, 0.84, 0.84, () => { // Momo, full body
    c.translate(-540, -560);
    shadow(540, 1490, 400);
    for (const s of [-1, 1]) { rr(540 + s * 190 - 115, 1290, 230, 195, 80); paint(SKIN, 11); for (const k of [-1, 0, 1]) { ell(540 + s * 190 + k * 60, 1462, 29, 22); paint("#eadcff", 7); } }
    ell(540, 1110, 420, 320); paint(SKIN, 11); ell(540, 1170, 285, 235); c.fillStyle = LILAC; c.fill();
    at(540, 1010, 0, 0.92, 0.92, () => { c.translate(-540, -1330); bib(0); });
    for (const s of [-1, 1]) { limb([[540 + s * 370, 1010], [540 + s * 500, 1060], [540 + s * 510, 1150]], 104, SKIN, 10); ell(540 + s * 512, 1160, 64, 58); paint(SKIN, 10); }
    at(540, 570, 0, 0.84, 0.84, () => { c.translate(-540, -700); momoHead({ o: 0.5, dark: 0, look: [0, 0.1], clean: [1, 1, 1, 1, 1, 1] }); });
  });
  shadow(540, 1842, 60); bristo({ x: 540, y: 1838, s: 1.05, face: "smile", brow: 0.5, look: [0, 0], fl: [-16, 0], fr: [16, 0], hr: [104, -235], hl: [-78, -98] });
}

const isSheet = Q.get("view") === "sheet";
const stage = new ExplainerStage({ id: "toothbrush-dark-cave", title: "The Toothbrush Who Was Scared of the Dark Cave", duration: CUT ? CUT.duration : 40, fps: 30, aspect: "9:16", chapters: [], captions: [], events: [] });
stage.start((screenT, st) => {
  const t = storyTime(screenT);
  c = st.ctx; c.clearRect(0, 0, st.W, st.H); c.save();
  const [x, y, z] = isSheet ? [540, 960, 1] : kf2(t, CUT ? CAMS : CAM), base = st.isPortrait ? 1 : 0.6;
  c.translate(st.W / 2, st.H / 2); c.scale(z * base, z * base); c.translate(-x, -y);
  if (isSheet) sheet(); else scene(t);
  c.restore();
});
