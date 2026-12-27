// Shared cast for the Bristo & Momo series: helpers, Bristo, Momo and the germs. Pure functions of their arguments.
export const INK = "#1b1029", TAU = Math.PI * 2;
export const { sin, cos, abs, min, max, floor, exp, hypot, atan2, PI } = Math;
export const clamp = (v, a = 0, b = 1) => min(b, max(a, v));
export const lerp = (a, b, u) => a + (b - a) * u;
export const sm = (u) => { u = clamp(u); return u * u * (3 - 2 * u); };
export const seg = (t, a, b) => clamp((t - a) / (b - a));
export const ramp = (t, a, b) => sm(seg(t, a, b));
export const hash = (n) => { const s = sin(n * 127.1 + 311.7) * 43758.5453; return s - floor(s); };
export const back = (u) => { u = clamp(u) - 1; return 1 + 2.7 * u * u * u + 1.7 * u * u; };
// damped wobble that starts at t0
export const boing = (t, t0, f = 4, d = 5) => (t < t0 ? 0 : sin((t - t0) * f * TAU) * exp(-(t - t0) * d));
export function kf(t, keys) {
  if (t <= keys[0][0]) return keys[0][1];
  for (let i = 1; i < keys.length; i++)
    if (t < keys[i][0]) return lerp(keys[i - 1][1], keys[i][1], sm(seg(t, keys[i - 1][0], keys[i][0])));
  return keys[keys.length - 1][1];
}
export const kf2 = (t, keys) => [1, 2, 3].slice(0, keys[0].length - 1).map((j) => kf(t, keys.map((k) => [k[0], k[j]])));
export function mix(a, b, u) {
  const p = (h) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16));
  const A = p(a), B = p(b); u = clamp(u);
  return `rgb(${A.map((v, i) => Math.round(lerp(v, B[i], u))).join(",")})`;
}

export let c; // canvas context, set once per frame with setCtx
export function setCtx(ctx) { c = ctx; }
export function paint(fill, lw = 9) {
  if (fill) { c.fillStyle = fill; c.fill(); }
  if (lw) { c.strokeStyle = INK; c.lineWidth = lw; c.lineJoin = c.lineCap = "round"; c.stroke(); }
}
export const ell = (x, y, rx, ry = rx, rot = 0) => { c.beginPath(); c.ellipse(x, y, max(0.1, rx), max(0.1, ry), rot, 0, TAU); };
export const rr = (x, y, w, h, r) => { c.beginPath(); c.roundRect(x, y, w, max(0.1, h), r); };
export const line = (pts, w, col) => {
  c.beginPath(); c.moveTo(...pts[0]);
  if (pts.length === 3) c.quadraticCurveTo(...pts[1], ...pts[2]); else pts.slice(1).forEach((p) => c.lineTo(...p));
  c.lineWidth = w; c.strokeStyle = col; c.lineCap = c.lineJoin = "round"; c.stroke();
};
export const limb = (pts, w, col, o = 8) => { line(pts, w + o * 2, INK); line(pts, w, col); };
export function at(x, y, rot, sx, sy, fn) { c.save(); c.translate(x, y); c.rotate(rot); c.scale(sx, sy); fn(); c.restore(); }
export function star(x, y, r, n = 5, inner = 0.48, rot = -PI / 2) {
  c.beginPath();
  for (let i = 0; i < n * 2; i++) { const a = rot + (i * PI) / n, q = i % 2 ? r * inner : r; c.lineTo(x + cos(a) * q, y + sin(a) * q); }
  c.closePath();
}
export function sparkle(x, y, r, col = "#ffffff") { if (r > 1) { star(x, y, r, 4, 0.28); paint(col, 5); } }
// union of circles with a single outline
export function blobs(list, fill = "#ffffff", shade = "#bff3e2", o = 8) {
  c.fillStyle = INK; for (const [x, y, r] of list) { ell(x, y, r + o); c.fill(); }
  c.fillStyle = shade; for (const [x, y, r] of list) { ell(x, y, r); c.fill(); }
  c.fillStyle = fill; for (const [x, y, r] of list) { ell(x - r * 0.1, y - r * 0.16, r * 0.84); c.fill(); }
}
export function bubble(x, y, r, a = 0.9) {
  c.save(); c.globalAlpha *= a; ell(x, y, r); c.fillStyle = "rgba(210,245,255,.35)"; c.fill();
  c.lineWidth = 5; c.strokeStyle = "#4aa9cf"; c.stroke();
  c.beginPath(); c.arc(x, y, r * 0.66, PI * 1.05, PI * 1.45); c.strokeStyle = "#fff"; c.lineWidth = r * 0.17; c.stroke(); c.restore();
}

/* ---------- BRISTO: origin at the feet, about 420 units tall ---------- */
export function bristo(p) {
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
export const SKIN = "#a87bf0", SKIN_D = "#8a5cd9", LILAC = "#dcc6ff", TOOTH_X = [-150, 0, 150];
export const MY = -60; // head offset in the scene
export const lipTop = 880, openMax = 460;
export const mouthBottom = (o) => lipTop + 22 + openMax * o; // in head space
export function momoBody() {
  ell(540, 1130, 370, 330); paint(SKIN, 11);
  c.beginPath(); c.moveTo(30, 1950); c.bezierCurveTo(-50, 1500, 110, 1120, 540, 1120); c.bezierCurveTo(970, 1120, 1130, 1500, 1050, 1950); c.closePath(); paint(SKIN, 11);
  ell(540, 1720, 340, 380); c.fillStyle = LILAC; c.fill();
}
export function bib(y = 0) {
  at(540, 1310 + y, 0, 1, 1, () => {
    const pts = []; for (let i = 0; i <= 10; i++) { const a = PI * (i / 10); pts.push([cos(a) * 300, sin(a) * 215]); }
    c.fillStyle = INK; for (const p of pts) { ell(p[0], p[1], 48); c.fill(); }
    c.fillStyle = "#fff"; for (const p of pts) { ell(p[0], p[1], 39); c.fill(); }
    c.beginPath(); c.ellipse(0, 0, 300, 215, 0, 0, TAU); paint("#ffd82e", 8);
    c.save(); c.clip(); ell(0, -205, 285, 200); paint(SKIN, 8); c.restore(); star(0, 142, 52); paint("#ff8a1e", 8);
  });
}
export function tooth(x, y, w, h, up, clean) {
  // up = lower tooth (rounded top); otherwise upper tooth (rounded bottom)
  const r = up ? [40, 40, 14, 14] : [14, 14, 40, 40];
  rr(x - w / 2, y, w, h, r); paint(mix("#f3dc83", "#ffffff", clean), 8);
  c.save(); rr(x - w / 2, y, w, h, r); c.clip();
  if (clean < 1) { c.globalAlpha = 1 - clean; c.fillStyle = "#dcbc54"; ell(x + 22, y + h * 0.35, 13, 9); c.fill(); ell(x - 25, y + h * 0.66, 16, 10); c.fill(); }
  c.globalAlpha = 0.8; c.fillStyle = "#fff"; rr(x - w / 2 + 14, y + 16, 12, h * 0.4, 6); c.fill();
  c.restore();
}
export function candy(kind, x, y, s = 1, sq = 1) {
  at(x, y, 0, s / Math.sqrt(sq), s * sq, () => {
    if (kind === 0) { ell(0, 0, 38, 36); paint("#ff4fa0", 8); }
    if (kind === 1) { rr(-37, -35, 74, 70, 15); paint("#ffc21a", 8); }
    if (kind === 2) { c.beginPath(); c.moveTo(-42, 32); c.quadraticCurveTo(-42, -40, 0, -42); c.quadraticCurveTo(42, -40, 42, 32); c.quadraticCurveTo(0, 44, -42, 32); c.closePath(); paint("#3fd14a", 8); }
    c.fillStyle = "rgba(255,255,255,.8)"; ell(-13, -14, 10, 7, -0.6); c.fill();
  });
}
export function momoHead(p, inside = () => {}, frontTeeth = () => {}) {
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
export function momoArm(s, hx, hy, finger = null, up = 0) {
  const sx = 540 + s * 470, sy = 1440;
  limb([[sx, sy], [(sx + hx) / 2 + s * 40 * (1 - up), (sy + hy) / 2 + 20], [hx, hy]], 104, SKIN, 10);
  if (finger != null) { const e = [hx + cos(finger) * 104, hy + sin(finger) * 104]; limb([[hx, hy], e], 40, SKIN, 9); }
  ell(hx, hy, 66, 60); paint(SKIN, 10); ell(hx + s * 30, hy - 6, 34, 50); c.fillStyle = SKIN; c.fill();
  if (finger == null) for (const k of [-1, 0, 1]) { ell(hx + k * 34, hy + 38 * (1 - up) - 6 * abs(k), 21, 25); paint(SKIN, 8); ell(hx + k * 34, hy + 46 * (1 - up) - 6 * abs(k), 10, 9); c.fillStyle = "#efe0ff"; c.fill(); }
  else line([[hx, hy], [hx + cos(finger) * 90, hy + sin(finger) * 90]], 38, SKIN);
}

/* ---------- GERMS ---------- */
export function germ(x, y, r, g, t, k, scared) {
  const j = t * 13 + k * 1.9, sq = 1 + 0.12 * sin(j);
  at(x, y, 0.16 * sin(j * 0.5), r / 45 / Math.sqrt(sq), (r / 45) * sq, () => {
    for (let i = 0; i < 9; i++) { const a = (i / 9) * TAU + 0.12 * sin(j + i), q = 57 + 4 * sin(j * 1.3 + i * 2); line([[cos(a) * 34, sin(a) * 34], [cos(a) * q, sin(a) * q]], 18, INK); line([[cos(a) * 34, sin(a) * 34], [cos(a) * q, sin(a) * q]], 7, g.c); ell(cos(a) * q, sin(a) * q, 9); paint(g.c, 5); }
    ell(0, 0, 44, 42); paint(g.c, 7); ell(24, 22, 8, 6); c.fillStyle = g.d; c.fill(); ell(-27, 20, 5, 4); c.fill(); ell(-16, -26, 10, 5, -0.5); c.fillStyle = "rgba(255,255,255,.65)"; c.fill();
    for (const s of [-1, 1]) { ell(s * 15, -7, 13, scared ? 17 : 14); paint("#fff", 5); ell(s * 15 + (scared ? 0 : 4 * sin(j * 0.25)), scared ? -7 : -4, scared ? 4 : 6, scared ? 5 : 8); c.fillStyle = INK; c.fill(); line([[s * 4, scared ? -30 : -18], [s * 27, scared ? -25 : -28]], 6, INK); }
    if (scared) { ell(0, 21, 9, 11); paint("#7a1431", 5); }
    else { c.beginPath(); c.moveTo(-19, 13); c.quadraticCurveTo(0, 18, 19, 13); c.quadraticCurveTo(12, 34, 0, 34); c.quadraticCurveTo(-12, 34, -19, 13); c.closePath(); paint("#7a1431", 5); c.beginPath(); c.moveTo(-9, 15); c.lineTo(-4, 24); c.lineTo(1, 16); c.closePath(); c.fillStyle = "#fff"; c.fill(); }
  });
}

/* ---------- PAWS: clean open hand, h = {x, y, r, s: -1 screen-left | 1 screen-right} ---------- */
export function paw(h, scale = 1.25) {
  const s = h.s, parts = [[-52, -84, 31, 50, -0.26], [0, -98, 32, 54, 0], [52, -84, 31, 50, 0.26], [-s * 88, -14, 28, 46, -s * 0.95], [0, 0, 86, 82, 0]];
  at(h.x, h.y, h.r, scale, scale, () => {
    c.fillStyle = INK; for (const [x, y, a, b, r] of parts) { ell(x, y, a + 9, b + 9, r); c.fill(); }
    c.fillStyle = SKIN; for (const [x, y, a, b, r] of parts) { ell(x, y, a, b, r); c.fill(); }
    c.fillStyle = "#e6d4ff"; ell(0, 10, 55, 48); c.fill(); for (const [x, y, a, b, r] of parts.slice(0, 4)) { ell(x * 1.03, y * 1.06, a * 0.58, b * 0.5, r); c.fill(); }
  });
}
export function pawArm(h, sx, sy, bend = 60) {
  const w = [h.x - 72 * sin(h.r) * 1, h.y + 72 * cos(h.r)];
  limb([[sx, sy], [(sx + w[0]) / 2 + h.s * bend, (sy + w[1]) / 2 + bend], w], 88, SKIN, 10);
}
